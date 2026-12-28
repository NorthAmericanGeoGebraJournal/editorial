# NAGJ Editorial

The editorial office of the **North American GeoGebra Journal** (ISSN 2162-3856).

Submissions and peer review happen here, in the open, as GitHub Issues. The
published journal lives at [geogebrajournal.com](https://geogebrajournal.com)
([website repo](https://github.com/NorthAmericanGeoGebraJournal/website)).

> **Status: interim.** The checklists and policies here were adopted as working
> defaults on 2026-09-26. The editorial board may revise any of them.

---

## For authors

Everything below works in a web browser; you do not need git or the command
line. You need a free [GitHub account](https://github.com/signup).

1. **Read the policies.** [The review process](policies/review-process.md),
   [publication ethics](policies/publication-ethics.md), the
   [AI policy](https://geogebrajournal.com/submit.html#ai-policy), and the
   [author checklist](checklists/author.md).
2. **Make your manuscript repository.** Open the
   [article template](https://github.com/NorthAmericanGeoGebraJournal/article-template),
   click **Use this template → Create a new repository**, and make it
   **Public**. The journal's tools cannot read a private repository.
3. **Write the paper.** Edit `paper.md` on GitHub (the pencil icon), or write it
   offline and upload it with **Add file → Upload files**. Put images in
   `figures/` and references in `paper.bib`.
4. **Check the PDF.** Every change starts a build. Open the **Actions** tab,
   click the latest run, and download **paper** under Artifacts. That is your
   article in the journal's style.
5. **Submit.** Open a **[submission issue](../../issues/new?template=submission.yml)**
   and paste your repository's URL under *Manuscript repository*. The form
   walks you through the checklist and the consent to open review.

An editor then replies in the issue, runs `@nagjbot check` on your repository,
and assigns reviewers. New to GitHub, or would rather not use it? Say so in
*Notes for the editor* and we will set the repository up for you.

There are no submission fees and no publication fees.

## For reviewers

Everything you need is in the review issue itself: the editor posts your
checklist there, you work through it in the open, and the conversation is the
review. See [the reviewer checklist](checklists/reviewer.md).

Reviews are **signed and public**. Your name appears on the review record, and it
is permanently citable — that is the point. If you would rather not review in the
open, tell the editor; that is a legitimate answer and not held against you.

**To join the reviewer pool,** open a
[Volunteer to review](../../issues/new?template=volunteer-reviewer.yml) issue. An
editor adds you to [`reviewers.yml`](reviewers.yml), the public list editors
search by topic and level, and invites you by @mention when a submission fits.

## For editors

See [the editor checklist](checklists/editor.md).

---

## How review works here

```
Author opens a submission issue
        |
        | editor checks scope and conflicts
        v
Editor assigns reviewers, posts checklists in the issue
        |
        | reviewers work in the open; author revises
        v
Editor accepts
        |
        | bot opens a PR against the website repo
        v
Published, with a permanent link back to this review issue
```

The issue **is** the review record. There is no separate file to maintain, and
nothing is deleted — a published article links back to the thread that produced
it.

## What NAGJ reviews

The **paper** is the object of review. NAGJ publishes work on the use of GeoGebra
and other interactive mathematics software in mathematics education (K–16), not
the software itself.

A GeoGebra resource is **welcome and encouraged, but not required**. A paper that
gives the construction commands, or shows figures a reader can follow, is
complete without one. Where a resource does exist, it is hosted by the author —
normally on [geogebra.org](https://www.geogebra.org/) — and the journal records
its permanent URL. **We do not host applets.**

The question a reviewer is really answering is *can a reader recreate this?* An
applet is one good answer. Commands are another. Figures can be a third.

---

## Repository layout

```
.github/ISSUE_TEMPLATE/   submission, correction and reviewer sign-up forms
.github/workflows/        automation (@nagjbot commands)
checklists/               what editors and reviewers actually check
policies/                 review process, ethics, conflicts, conduct
templates/                editor boilerplate: decisions, requests
scripts/                  the logic the workflows call
editors.yml               who may run editor-only bot commands
reviewers.yml             the reviewer pool
```

## A note on the bot

Automation here does **process**, not judgement: it validates manuscripts, builds
PDFs, and prepares publication. It does not evaluate mathematics, assess pedagogy,
or recommend decisions. Those are the reviewers' job and the editor's.

Editors drive it by commenting on a submission issue:

| Command | Who | What it does |
|---|---|---|
| `@nagjbot check` | team | Validates the linked manuscript repository |
| `@nagjbot build` | team | Builds the PDF in the journal's style (run artifact `paper`) |
| `@nagjbot accept` | editors | Pins the manuscript's current commit as the version of record, labels the issue `accepted`, builds the PDF |
| `@nagjbot publish` | editors | Rebuilds the accepted commit with volume, number and pages, and opens a pull request on the website; merging it publishes. Overrides: `volume=`, `issue=`, `firstpage=`, `slug=`, `date=` |
| `@nagjbot add-reviewer` | editors | On a reviewer sign-up issue: appends the volunteer to `reviewers.yml`, commits to `main` as nagjbot[bot], closes the issue |
| `@nagjbot help` | team | Lists the commands |

"Team" means anyone with write access; "editors" means the usernames in
[`editors.yml`](editors.yml). Each command takes about two minutes.

The bot runs as GitHub Actions ([`nagjbot.yml`](.github/workflows/nagjbot.yml)),
not a hosted service: at this journal's volume a deployed application would cost
more to maintain than it saves. `publish` writes to the website repository through
the `nagjbot` GitHub App, configured as the organization variable `NAGJBOT_APP_ID`
and secret `NAGJBOT_APP_PRIVATE_KEY`. The logic lives in [`scripts/`](scripts/) and
runs locally for testing; see the docstrings in `nagjbot.py` and `publish.py`.
