#!/usr/bin/env python3
"""Publication helpers for `@nagjbot accept` and `@nagjbot publish`.

The workflow (.github/workflows/nagjbot.yml) does the git, docker and GitHub
calls; this script does the bookkeeping, so it can be tested locally against a
manuscript directory and a website checkout.

Subcommands:
  accepted-sha  --comments FILE
      Print the manuscript commit recorded by the most recent `@nagjbot accept`
      (read from the bot's own comments; a human typing the marker is ignored).

  plan  --manuscript DIR --website DIR [--comment FILE] [--date YYYY-MM-DD]
      Decide slug, volume, issue, first page, licence and paths. Defaults come
      from the website's existing records; the editor can override any of them
      in the comment: `@nagjbot publish volume=15 issue=1 firstpage=1 slug=x`.
      Prints JSON.

  write  --plan FILE --manuscript DIR --website DIR --pdf FILE --log FILE
         --issue-url URL --repo-url URL --sha SHA
      Write _articles/<slug>.md, copy the PDF into assets/, and update
      _data/issues.yml in the website checkout. Prints the PR body.

Local test:
  python scripts/publish.py plan --manuscript ../article-template --website ../geogebra-journal
"""

from __future__ import annotations

import argparse
import datetime
import glob
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import textwrap
import unicodedata

try:
    import yaml
except ImportError:
    sys.exit("missing dependency: pyyaml (pip install pyyaml)")

FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", re.DOTALL)
ACCEPT_MARKER = re.compile(r"<!--\s*nagjbot:accepted\s+sha=([0-9a-f]{40})\s*-->")

# Volume 1 was 2012, one volume per year.
FIRST_YEAR = 2012

# Same list the archive import used for slugs (website scripts/propose_import_map.py).
STOPWORDS = {
    "a", "an", "the", "and", "or", "but", "of", "in", "on", "at", "to", "for",
    "with", "from", "by", "as", "is", "it", "its", "into", "using", "use",
    "some", "their", "this", "that", "through", "via", "when", "how",
}
SUFFIXES = {"jr", "sr", "ii", "iii", "iv"}
SLUG = re.compile(r"^[a-z][a-z0-9]*[0-9]{4}[a-z0-9]+$")
KV = re.compile(r"\b(volume|issue|firstpage|slug|date)=(\S+)")

# Articles from 2027 on are CC BY 4.0 (the submission form's licence); the
# 2026 volume kept the legacy licence.
def licence_for(year: int) -> str:
    return "CC-BY-4.0" if year >= 2027 else "CC-BY-NC-SA-4.0"


def ascii_lower(text: str) -> str:
    text = "".join(c for c in unicodedata.normalize("NFKD", text) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]", "", text.lower())


def front_matter(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        match = FRONT_MATTER.match(handle.read())
    if not match:
        raise SystemExit(f"{path}: no YAML front matter")
    data = yaml.safe_load(match.group(1))
    return data if isinstance(data, dict) else {}


def surname(name: str) -> str:
    words = [w for w in re.split(r"\s+", name.strip()) if ascii_lower(w) not in SUFFIXES]
    return ascii_lower(words[-1]) if words else "anon"


def keyword(title: str) -> str:
    for word in re.findall(r"[A-Za-z][A-Za-z0-9]*", unicodedata.normalize("NFKD", title)):
        if word.lower() not in STOPWORDS:
            return ascii_lower(word)
    return "geogebra"


def website_records(website: str) -> list[dict]:
    records = []
    for path in glob.glob(os.path.join(website, "_articles", "*.md")):
        try:
            records.append(front_matter(path))
        except SystemExit:
            pass
    return records


def last_page(pages) -> int | None:
    match = re.search(r"(\d+)\s*$", str(pages or ""))
    return int(match.group(1)) if match else None


# --------------------------------------------------------------------------

def cmd_accepted_sha(args) -> int:
    comments = json.load(open(args.comments, encoding="utf-8"))
    if comments and isinstance(comments[0], list):  # `gh api --paginate --slurp`: one list per page
        comments = [c for page in comments for c in page]
    sha = None
    for c in comments:  # oldest first; the last accept wins
        if (c.get("user") or {}).get("type") != "Bot":
            continue
        match = ACCEPT_MARKER.search(c.get("body") or "")
        if match:
            sha = match.group(1)
    if not sha:
        return 1
    print(sha)
    return 0


def cmd_plan(args) -> int:
    fm = front_matter(os.path.join(args.manuscript, "paper.md"))
    comment = open(args.comment, encoding="utf-8").read() if args.comment else ""
    over = dict(KV.findall(comment))

    date = over.get("date") or args.date or datetime.date.today().isoformat()
    datetime.date.fromisoformat(date)  # raises on a bad date
    year = int(date[:4])
    volume = int(over.get("volume") or year - FIRST_YEAR)
    issue = int(over.get("issue") or 1)

    records = website_records(args.website)
    if "firstpage" in over:
        firstpage = int(over["firstpage"])
    else:
        ends = [last_page(r.get("pages")) for r in records
                if r.get("volume") == volume and r.get("issue") == issue]
        ends = [e for e in ends if e]
        firstpage = max(ends) + 1 if ends else 1

    authors = fm.get("authors") or [{}]
    slug = over.get("slug") or f"{surname(authors[0].get('name', ''))}{year}{keyword(fm.get('title', ''))}"
    problems = []
    if not SLUG.match(slug):
        problems.append(f"slug `{slug}` is not of the form lastnameYYYYkeyword")
    if os.path.exists(os.path.join(args.website, "_articles", f"{slug}.md")):
        problems.append(f"slug `{slug}` is already taken on the website; "
                        f"rerun with `slug=...` to choose another")

    plan = {
        "slug": slug, "volume": volume, "issue": issue, "firstpage": firstpage,
        "date": date, "year": year, "license": licence_for(year),
        "pdf": f"/assets/papers/v{volume:02d}/n{issue}/{slug}.pdf",
        "new_issue": not any(r.get("volume") == volume and r.get("issue") == issue for r in records),
        "problems": problems,
    }
    print(json.dumps(plan, indent=2))
    return 0


def plain(text: str) -> str:
    """Markdown/LaTeX abstract -> plain text ($\\pi$ -> π) via pandoc, if available."""
    cmd = shlex.split(os.environ.get("NAGJ_PANDOC", "pandoc"))
    try:
        out = subprocess.run(cmd + ["-f", "markdown", "-t", "plain", "--wrap=none"],
                             input=text, capture_output=True, text=True, check=True, timeout=120)
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return text.strip()


def q(value) -> str:
    """A YAML double-quoted scalar (JSON strings are valid YAML)."""
    return json.dumps("" if value is None else str(value), ensure_ascii=False)


def block(text: str, indent: str = "  ") -> str:
    paras = [p for p in re.split(r"\n\s*\n", text.strip()) if p.strip()]
    wrapped = [textwrap.fill(" ".join(p.split()), 78, initial_indent=indent, subsequent_indent=indent)
               for p in paras]
    return "|\n" + f"\n{indent.rstrip()}\n".join(wrapped)


def page_count(log: str) -> int:
    match = re.search(r"Output written on \S+ \((\d+) pages?", open(log, encoding="utf-8", errors="replace").read())
    if not match:
        raise SystemExit(f"{log}: no page count (did the PDF compile?)")
    return int(match.group(1))


def cmd_write(args) -> int:
    plan = json.load(open(args.plan, encoding="utf-8"))
    fm = front_matter(os.path.join(args.manuscript, "paper.md"))
    n = page_count(args.log)
    first = plan["firstpage"]
    pages = f"{first}--{first + n - 1}"
    slug = plan["slug"]

    lines = ["---", "layout: article", "", f"title: {q(fm.get('title'))}", f"slug: {slug}", "", "authors:"]
    for a in fm.get("authors") or []:
        lines.append(f"  - name: {q(a.get('name'))}")
        lines.append(f"    affiliation: {q(a.get('affiliation'))}")
        for key in ("orcid", "email"):  # quoted when present: an ORCID can end in X
            lines.append(f"    {key}: {q(a[key])}" if a.get(key) else f"    {key}:")
        if a.get("corresponding"):
            lines.append("    corresponding: true")
    lines += [
        "", f"volume: {plan['volume']}", f"issue: {plan['issue']}", f"year: {plan['year']}",
        f"date: {q(plan['date'])}", f"pages: {q(pages)}", f"page_start: {first}", "",
        f"article_type: {q(fm.get('article_type'))}", "status: published", f"license: {plan['license']}",
        "", "keywords:",
    ]
    lines += [f"  - {q(k)}" for k in (fm.get("keywords") or ["GeoGebra"])]
    lines += ["", f"abstract: {block(plain(str(fm.get('abstract') or '')))}", "", f"pdf: {plan['pdf']}"]
    ggb = [u for u in (fm.get("geogebra") or []) if u and "xxxxxxxx" not in str(u)]
    if ggb:
        lines += ["", "geogebra:"] + [f"  - {u}" for u in ggb]
    lines += [
        "", "doi:", f"review_issue: {args.issue_url}",
        f"source_repository: {args.repo_url}/tree/{args.sha}", f"citation_key: {slug}", "---", "",
    ]

    web = args.website
    os.makedirs(os.path.join(web, "_articles"), exist_ok=True)
    with open(os.path.join(web, "_articles", f"{slug}.md"), "w", encoding="utf-8") as handle:
        handle.write("\n".join(lines))
    dest = os.path.join(web, plan["pdf"].lstrip("/"))
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    shutil.copyfile(args.pdf, dest)
    update_issues(os.path.join(web, "_data", "issues.yml"), plan)

    print(textwrap.dedent(f"""\
        Publishes **{fm.get('title')}** as `{slug}`: Volume {plan['volume']}, Number {plan['issue']}, pp. {pages.replace('--', '–')} ({n} pages), {plan['license']}.

        - Review record: {args.issue_url}
        - Accepted manuscript: {args.repo_url}/tree/{args.sha}
        - Opened by `@nagjbot publish`. Check the PDF and the article page, then merge.
        """))
    return 0


def update_issues(path: str, plan: dict) -> None:
    """Bump article_count for the issue, or add the issue at the top (newest first)."""
    text = open(path, encoding="utf-8").read()
    ident = f'v{plan["volume"]}n{plan["issue"]}'
    entry = re.search(rf'^- id: "{ident}"\n(?:  .*\n)*', text, re.MULTILINE)
    if entry:
        chunk = entry.group(0)
        bumped = re.sub(r"article_count: (\d+)", lambda m: f"article_count: {int(m.group(1)) + 1}", chunk)
        text = text.replace(chunk, bumped, 1)
    else:
        first = re.search(r"^- id: ", text, re.MULTILINE)
        new = textwrap.dedent(f"""\
            - id: "{ident}"
              volume: {plan['volume']}
              issue: {plan['issue']}
              year: {plan['year']}
              published: "{plan['date']}"
              title: "North American GeoGebra Journal"
              subtitle: "Fostering mathematical understanding through visualization and exploration."
              proceedings: false
              full_issue_pdf: null
              article_count: 1

            """)
        pos = first.start() if first else len(text)
        text = text[:pos] + new + text[pos:]
    open(path, "w", encoding="utf-8").write(text)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("accepted-sha"); a.add_argument("--comments", required=True)
    b = sub.add_parser("plan")
    for opt in ("--manuscript", "--website"):
        b.add_argument(opt, required=True)
    b.add_argument("--comment"); b.add_argument("--date")
    c = sub.add_parser("write")
    for opt in ("--plan", "--manuscript", "--website", "--pdf", "--log", "--issue-url", "--repo-url", "--sha"):
        c.add_argument(opt, required=True)
    args = p.parse_args()
    return {"accepted-sha": cmd_accepted_sha, "plan": cmd_plan, "write": cmd_write}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
