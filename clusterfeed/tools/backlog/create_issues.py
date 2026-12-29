"""Create the Clusterfeed milestones, labels, and issues with the GitHub CLI.

Preview:  python create_issues.py --repo OWNER/clusterfeed
Create:   python create_issues.py --repo OWNER/clusterfeed --create

A second run skips every issue whose title already exists.
"""

import argparse
import json
import subprocess
from pathlib import Path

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


def find_issue_numbers(repo):
    output = run_gh(
        "issue", "list", "--repo", repo, "--state", "all", "--limit", "1000", "--json", "number,title"
    )
    return {issue["title"]: issue["number"] for issue in json.loads(output)}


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
    print("\nPreview only. Add --create to create these issues.")


def create_backlog(repo, epics):
    create_labels(repo)
    create_milestones(repo, list(dict.fromkeys(epic["milestone"] for epic in epics)))
    numbers_by_title = find_issue_numbers(repo)
    numbers_by_id = {}

    def ensure_issue(item, body, labels, milestone):
        title = title_of(item)
        if title in numbers_by_title:
            print(f"exists   #{numbers_by_title[title]} {title}")
            return numbers_by_title[title], False
        number = create_issue(repo, title, body, labels, milestone)
        print(f"created  #{number} {title}")
        return number, True

    for epic in epics:
        planned_lines = [f"- [ ] {title_of(story)}" for story in epic["stories"]]
        epic_number, _ = ensure_issue(
            epic, epic_body(epic, planned_lines), ["epic"], epic["milestone"]
        )
        has_new_story = False
        for story in epic["stories"]:
            needs = [f"#{numbers_by_id[need]} ({need})" for need in story["needs"]]
            numbers_by_id[story["id"]], is_new = ensure_issue(
                story,
                story_body(story, f"#{epic_number} ({epic['id']})", needs),
                ["story", f"size:{story['size']}"],
                epic["milestone"],
            )
            has_new_story = has_new_story or is_new
        if has_new_story:
            linked_lines = [f"- [ ] #{numbers_by_id[story['id']]}" for story in epic["stories"]]
            run_gh(
                "issue", "edit", str(epic_number), "--repo", repo, "--body-file", "-",
                text_input=epic_body(epic, linked_lines),
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", required=True, help="GitHub repository as OWNER/NAME")
    parser.add_argument("--create", action="store_true", help="create the issues instead of a preview")
    options = parser.parse_args()

    backlog_path = Path(__file__).with_name("backlog.json")
    epics = json.loads(backlog_path.read_text(encoding="utf-8"))["epics"]
    if options.create:
        create_backlog(options.repo, epics)
    else:
        preview(epics)


if __name__ == "__main__":
    main()
