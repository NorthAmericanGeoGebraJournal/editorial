#!/usr/bin/env python3
"""Turn a "Volunteer to review" issue into an entry in reviewers.yml.

Usage:
  python scripts/reviewers.py add --body-file issue-body.md --github USER \
      --signup URL [--date YYYY-MM-DD] [--file reviewers.yml]

Prints a Markdown report. Exit status: 0 added, 1 not added (the report says why).
The entry is appended as text so the file's comments survive.
"""

from __future__ import annotations

import argparse
import datetime as dt
import os
import re
import sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from nagjbot import REPO_ROOT, parse_issue_form  # noqa: E402

ORCID = re.compile(r"\d{4}-\d{4}-\d{4}-\d{3}[\dX]")


def split_list(value: str) -> list[str]:
    """Issue forms render a multi-select dropdown as 'A, B, C'."""
    return [v.strip() for v in value.split(",") if v.strip()]


def build_entry(fields: dict[str, str], github: str, signup: str, date: str) -> tuple[dict, list[str]]:
    problems = []
    name = fields.get("Name", "")
    affiliation = fields.get("Affiliation", "")
    topics = split_list(fields.get("Topics", ""))
    levels = split_list(fields.get("Levels", ""))
    load = fields.get("Reviews per year", "")
    consent = fields.get("Agreements", "")
    orcid_raw = fields.get("ORCID", "")
    orcid = ORCID.search(orcid_raw)

    if not name:
        problems.append("No name.")
    if not affiliation:
        problems.append("No affiliation.")
    if not topics:
        problems.append("No topics.")
    if not levels:
        problems.append("No levels.")
    if consent.count("[X]") + consent.count("[x]") < 3:
        problems.append("Not all three agreements are ticked. Is this a sign-up issue?")
    if orcid_raw and not orcid:
        problems.append(f"ORCID `{orcid_raw}` is not in the form 0000-0000-0000-0000.")

    match = re.match(r"\d+", load)
    entry = {
        "github": github,
        "name": name,
        "orcid": orcid.group(0) if orcid else None,
        "affiliation": affiliation,
        "topics": topics,
        "levels": levels,
        "other": fields.get("Other expertise", "") or None,
        "max_per_year": int(match.group(0)) if match else None,
        "joined": date,
        "signup": signup,
        "active": True,
    }
    return entry, problems


def load_reviewers(path: str) -> list[dict]:
    data = yaml.safe_load(open(path, encoding="utf-8")) or {}
    return data.get("reviewers") or []


def append_entry(path: str, entry: dict) -> None:
    block = yaml.safe_dump([entry], sort_keys=False, allow_unicode=True,
                           default_flow_style=False, width=1000)
    block = "".join("  " + line if line.strip() else line for line in block.splitlines(True))
    with open(path, "r+", encoding="utf-8") as handle:
        text = handle.read()
        if not text.endswith("\n"):
            handle.write("\n")
        handle.write(block)


def cmd_add(args) -> int:
    fields = parse_issue_form(open(args.body_file, encoding="utf-8").read())
    entry, problems = build_entry(fields, args.github, args.signup, args.date)
    existing = {str(r.get("github", "")).lower() for r in load_reviewers(args.file)}
    if args.github.lower() in existing:
        problems.append(f"@{args.github} is already in `reviewers.yml`.")

    head = f"### `@nagjbot add-reviewer` — @{args.github}\n\n"
    if problems:
        print(head + ":x: **Not added.**\n\n" + "\n".join(f"- {p}" for p in problems))
        return 1

    append_entry(args.file, entry)
    # Re-read: a bad append must not be committed.
    if load_reviewers(args.file)[-1] != entry:
        print(head + ":x: **Not added.** The appended entry did not read back correctly.")
        return 1
    print(head + f":white_check_mark: Added **{entry['name']}** ({entry['affiliation']}) to "
          f"`reviewers.yml`. Topics: {', '.join(entry['topics'])}. Levels: "
          f"{', '.join(entry['levels'])}.\n\nThank you, @{args.github}. An editor will "
          "@mention you when a submission fits.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="command", required=True)
    add = sub.add_parser("add")
    add.add_argument("--body-file", required=True)
    add.add_argument("--github", required=True)
    add.add_argument("--signup", required=True)
    add.add_argument("--date", default=dt.date.today().isoformat())
    add.add_argument("--file", default=os.path.join(REPO_ROOT, "reviewers.yml"))
    args = parser.parse_args()
    return cmd_add(args)


if __name__ == "__main__":
    sys.exit(main())
