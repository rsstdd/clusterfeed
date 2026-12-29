"""Create or update the GitHub issues from docs/plan/BACKLOG.md.

Check:    python3 tools/backlog/create_issues.py
Create:   python3 tools/backlog/create_issues.py --repo OWNER/clusterfeed --create
Update:   python3 tools/backlog/create_issues.py --repo OWNER/clusterfeed --create --update

--create skips an issue whose [ID] already exists.
--update also replaces the title, text, size, and milestone of existing issues.
It keeps the checkmarks of finished tasks. Notes belong in comments, because it replaces the text.
"""

import argparse
import json
import re
import subprocess
from pathlib import Path

from backlog import read_backlog

BACKLOG_PATH = Path(__file__).resolve().parents[2] / "docs" / "plan" / "BACKLOG.md"

LABELS = {
    "epic": "5319E7",
    "story": "1D76DB",
    "size:S": "C2E0C6",
    "size:M": "FEF2C0",
    "size:L": "F9D0C4",
}


def run_gh(*arguments, text_input=None):
    result = subprocess.run(
        ["gh", *arguments],
        input=text_input,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"gh {arguments[0]} {arguments[1]} failed: {result.stderr.strip()}")
    return result.stdout.strip()


def create_labels(repo):
    for name, color in LABELS.items():
        run_gh("label", "create", name, "--color", color, "--force", "--repo", repo)


def create_milestones(repo, titles):
    path = f"repos/{repo}/milestones"
    existing = json.loads(run_gh("api", f"{path}?state=all&per_page=100"))
    existing_titles = {milestone["title"] for milestone in existing}
    for title in titles:
        if title not in existing_titles:
            run_gh("api", path, "-f", f"title={title}")


def find_issues(repo):
    output = run_gh(
        "issue", "list", "--repo", repo, "--state", "all", "--limit", "1000",
        "--json", "number,title,body,labels",
    )
    issues = json.loads(output)
    return {match[1]: issue for issue in issues if (match := re.match(r"\[([ES]\d+)\]", issue["title"]))}


def keep_checkmarks(new_body, old_body):
    finished = re.findall(r"^- \[[xX]\] (\*\*S\d+-T\d+\*\*|#\d+)", old_body, re.MULTILINE)
    for item in finished:
        new_body = re.sub(rf"^- \[ \] {re.escape(item)}(?!\d)", f"- [x] {item}", new_body, flags=re.MULTILINE)
    return new_body


def update_issue(repo, issue, title, body, labels, milestone):
    old_sizes = [
        label["name"]
        for label in issue["labels"]
        if label["name"].startswith("size:") and label["name"] not in labels
    ]
    removals = ["--remove-label", ",".join(old_sizes)] if old_sizes else []
    run_gh(
        "issue", "edit", str(issue["number"]), "--repo", repo, "--title", title, "--body-file", "-",
        "--add-label", ",".join(labels), "--milestone", milestone, *removals,
        text_input=keep_checkmarks(body, issue["body"]),
    )


def create_issue(repo, title, body, labels, milestone):
    url = run_gh(
        "issue", "create", "--repo", repo, "--title", title, "--body-file", "-",
        "--label", ",".join(labels), "--milestone", milestone,
        text_input=body,
    )
    return int(url.rsplit("/", 1)[-1])


def title_of(item):
    return f"[{item['id']}] {item['title']}"


def epic_body(epic, story_lines):
    stories = "\n".join(story_lines)
    return f"{epic['summary']}\n\n## Stories\n\n{stories}\n\n## Gate\n\n{epic['gate']}\n"


def story_body(story, epic_reference, need_references):
    criteria = "\n".join(f"- {criterion}" for criterion in story["criteria"])
    tasks = "\n".join(
        f"- [ ] **{task['id']}** ({task['hours']:g} h) {task['text']}" for task in story["tasks"]
    )
    needs = ", ".join(need_references) or "none"
    return (
        f"{story['story']}\n\n"
        f"- **Epic:** {epic_reference}\n"
        f"- **Size:** {story['size']}, {story['hours']} hours\n"
        f"- **Needs:** {needs}\n\n"
        f"## Acceptance criteria\n\n{criteria}\n\n## Tasks\n\n{tasks}\n"
    )


def preview(epics):
    for epic in epics:
        print(f"\n{title_of(epic)}  ({epic['milestone']})")
        for story in epic["stories"]:
            needs = ", ".join(story["needs"]) or "none"
            print(f"  {title_of(story)}  size {story['size']}, {len(story['tasks'])} tasks, needs {needs}")
    print("\nThe backlog is consistent. Add --repo and --create to create these issues.")


def publish_backlog(repo, epics, is_update):
    create_labels(repo)
    create_milestones(repo, list(dict.fromkeys(epic["milestone"] for epic in epics)))
    existing = find_issues(repo)
    numbers = {item_id: issue["number"] for item_id, issue in existing.items()}

    def publish(item, body, labels, milestone):
        title = title_of(item)
        issue = existing.get(item["id"])
        if issue is None:
            numbers[item["id"]] = create_issue(repo, title, body, labels, milestone)
            print(f"created  #{numbers[item['id']]} {title}")
            return
        if is_update:
            update_issue(repo, issue, title, body, labels, milestone)
        print(f"{'updated' if is_update else 'exists '}  #{issue['number']} {title}")

    for epic in epics:
        planned_lines = [f"- [ ] {title_of(story)}" for story in epic["stories"]]
        has_new_story = any(story["id"] not in existing for story in epic["stories"])
        if epic["id"] not in existing:
            publish(epic, epic_body(epic, planned_lines), ["epic"], epic["milestone"])

        for story in epic["stories"]:
            needs = [f"#{numbers[need]} ({need})" for need in story["needs"]]
            body = story_body(story, f"#{numbers[epic['id']]} ({epic['id']})", needs)
            publish(story, body, ["story", f"size:{story['size']}"], epic["milestone"])

        if has_new_story or is_update:
            link_stories(repo, epic, numbers, existing.get(epic["id"]))


def link_stories(repo, epic, numbers, issue):
    lines = [f"- [ ] #{numbers[story['id']]}" for story in epic["stories"]]
    old_body = issue["body"] if issue else ""
    run_gh(
        "issue", "edit", str(numbers[epic["id"]]), "--repo", repo, "--title", title_of(epic),
        "--body-file", "-",
        text_input=keep_checkmarks(epic_body(epic, lines), old_body),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", help="GitHub repository as OWNER/NAME")
    parser.add_argument("--create", action="store_true", help="create the missing issues")
    parser.add_argument("--update", action="store_true", help="with --create: also update existing issues")
    options = parser.parse_args()
    if options.update and not options.create:
        parser.error("--update needs --create")
    if options.create and options.repo is None:
        parser.error("--create needs --repo")

    epics = read_backlog(BACKLOG_PATH)
    if options.create:
        publish_backlog(options.repo, epics, options.update)
    else:
        preview(epics)


if __name__ == "__main__":
    main()
