"""Read and check the backlog in docs/plan/BACKLOG.md."""

import re

HOURS_BY_SIZE = {"S": 5, "M": 10, "L": 20}
LONGEST_TASK_HOURS = 3.5
MILESTONE_BY_EPIC = {
    "E1": "Release 1: PWA",
    "E2": "Release 1: PWA",
    "E3": "Release 1: PWA",
    "E4": "Release 2: Reports",
    "E5": "Release 3: Native",
}

EPIC = re.compile(r"^## (E\d+) ([^\n]+)\n(.*?)(?=^## )", re.MULTILINE | re.DOTALL)
STORY = re.compile(r"^### (S\d+) ([^\n]+)\n(.*?)(?=^### |^\*\*Gate |\Z)", re.MULTILINE | re.DOTALL)
SIZE = re.compile(r"^Size (\w), (\d+) hours.*?Needs: (.+)\.$", re.MULTILINE)
CRITERION = re.compile(r"^- (AC\d+: .+)$", re.MULTILINE)
TASK = re.compile(r"^- \[[ x]\] (S\d+-T\d+) \(([\d.]+) h\) (.+)$", re.MULTILINE)
GATE = re.compile(r"^\*\*(Gate G\d:)\*\* (.+)$", re.MULTILINE)
OVERVIEW_HOURS = re.compile(r"^\| (E\d+) .*\| (\d+) \|", re.MULTILINE)
TOTALS = re.compile(r"hold (\d+) stories, (\d+) tasks, and (\d+) hours")


def read_backlog(path):
    text = path.read_text(encoding="utf-8")
    epics = [read_epic(match) for match in EPIC.finditer(text)]
    check_backlog(text, epics)
    return epics


def read_epic(match):
    epic_id, title, body = match.groups()
    summary = body.split("\n### ", 1)[0].strip()
    gate = GATE.search(body)
    if gate is None:
        raise SystemExit(f"{epic_id} has no gate")
    return {
        "id": epic_id,
        "title": title,
        "summary": summary,
        "gate": f"{gate[1]} {gate[2]}",
        "milestone": MILESTONE_BY_EPIC[epic_id],
        "stories": [read_story(story) for story in STORY.finditer(body)],
    }


def read_story(match):
    story_id, title, body = match.groups()
    size = SIZE.search(body)
    if size is None:
        raise SystemExit(f"{story_id} has no size line")
    introduction = body[size.end():].split("**Acceptance criteria**", 1)[0].strip()
    return {
        "id": story_id,
        "title": title,
        "size": size[1],
        "hours": int(size[2]),
        "needs": re.findall(r"S\d+", size[3]),
        "story": introduction,
        "criteria": CRITERION.findall(body),
        "tasks": [
            {"id": task_id, "hours": float(hours), "text": text}
            for task_id, hours, text in TASK.findall(body)
        ],
    }


def check_backlog(text, epics):
    errors = []
    seen = set()
    stories = [story for epic in epics for story in epic["stories"]]
    for story in stories:
        errors += check_story(story, seen)
        seen.add(story["id"])

    errors += check_totals(text, epics, stories)
    if errors:
        raise SystemExit("The backlog has errors:\n- " + "\n- ".join(errors))


def check_story(story, earlier_ids):
    name = story["id"]
    task_hours = sum(task["hours"] for task in story["tasks"])
    expected_tasks = [f"{name}-T{number}" for number in range(1, len(story["tasks"]) + 1)]
    expected_criteria = [f"AC{number}" for number in range(1, len(story["criteria"]) + 1)]
    checks = {
        "appears twice": name in earlier_ids,
        "has no criteria or no tasks": not story["criteria"] or not story["tasks"],
        f"states {story['hours']} hours, but its tasks take {task_hours:g}": task_hours != story["hours"],
        f"exceeds size {story['size']}": story["hours"] > HOURS_BY_SIZE[story["size"]],
        "needs a story that comes later": not set(story["needs"]) <= earlier_ids,
        "has a gap in its task numbers": [task["id"] for task in story["tasks"]] != expected_tasks,
        "has a gap in its criteria numbers": [
            criterion.split(":")[0] for criterion in story["criteria"]
        ] != expected_criteria,
        "has a task that is too long": any(
            task["hours"] > LONGEST_TASK_HOURS for task in story["tasks"]
        ),
    }
    return [f"{name} {problem}" for problem, is_found in checks.items() if is_found]


def check_totals(text, epics, stories):
    errors = []
    stated_by_epic = {epic_id: int(hours) for epic_id, hours in OVERVIEW_HOURS.findall(text)}
    for epic in epics:
        hours = sum(story["hours"] for story in epic["stories"])
        if stated_by_epic.get(epic["id"]) != hours:
            errors.append(f"{epic['id']} takes {hours} hours, but the overview states another number")

    actual = (
        len(stories),
        sum(len(story["tasks"]) for story in stories),
        sum(story["hours"] for story in stories),
    )
    stated = TOTALS.search(text)
    if stated is None or tuple(map(int, stated.groups())) != actual:
        errors.append("the first paragraph must state {} stories, {} tasks, and {} hours".format(*actual))
    return errors
