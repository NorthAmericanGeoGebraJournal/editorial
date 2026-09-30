# Review process

> **Interim policy, adopted 2026-09-26.** These are working defaults the
> editorial board may revise at any time; changes are made here, in public.

---

## What NAGJ reviews

The **paper**. NAGJ publishes work on the use of GeoGebra and other interactive
mathematics software in mathematics education, K–16 — not the software itself.

A GeoGebra resource is **encouraged but not required**. Where one exists it is
hosted by the author, normally on [geogebra.org](https://www.geogebra.org/); the
journal records its permanent URL and does not host applets.

The question review turns on is **can a reader recreate this?** A working applet
is one good answer; construction commands are another; figures and a described
procedure can be a third. A paper needs one of them. It does not need all three,
and it does not need an applet.

## Open review

Review is **public and signed**:

- The review conversation is a **public GitHub issue**.
- **Reviewers are named.** So are authors. There is no anonymity in either
  direction.
- The thread is **permanent and citable**, and published articles link back to it.
- It stays public **whether the paper is accepted or rejected**.

We do this because it makes reviewers accountable for what they write, lets
authors see who wrote it, gives reviewers public credit for unpaid work, and
makes the reasoning behind a decision inspectable rather than a mystery.

The cost is real and worth stating plainly: **a rejection remains visible.**
Authors should weigh that before submitting. Reviewers who would rather not
review in the open should say so — it is a legitimate answer.

## The stages

**1. Submission.** The author opens a submission issue and confirms the
[author checklist](../checklists/author.md).

**2. Editor triage** *(first response within 7 days)*. An editor checks scope and
conflicts. Out-of-scope work is declined quickly — a fast no beats a slow one.

**3. Reviewers.** The editor assigns **two** reviewers,
covering mathematics and pedagogy between them, and posts
[the checklist](../checklists/reviewer.md) in the issue.

**4. Review.** Reviewers work in the open. **Authors may respond as it goes** —
this is a conversation, not a verdict delivered at the end. Reviewers are
encouraged to post partial reviews rather than one final block.

**5. Revision.** The author revises `paper.md` in their own repository, as the
review goes — there is no separate "revised submission". Reviewers read the
current version; the commit history shows what changed and when. The bot can
rebuild the PDF on request.

Reviewers are asked for first comments within **4 weeks** of agreeing. The editor
checks in on a quiet thread every **2 weeks**.

**6. Decision.** The editor decides — accept, minor revision, major revision, or
reject — and says why in the thread. Reviewers advise; the editor decides.

**7. Publication.** The accepted version is fixed to a specific commit of the
author's repository, and the published PDF is built from that commit. The bot opens a PR against the website repo. An editor checks
the metadata and merges. The article links back to its review issue.

## What the bot does

Process, not judgement. It validates metadata, builds PDFs, creates review
issues, tracks assignments, and prepares publication.

It does **not** evaluate mathematics, assess pedagogy, recommend decisions, or
review anything. **No AI evaluates submissions.** Those are human judgements and
they stay that way.

## Fees

None. No submission fee, no publication fee, no page charges, no colour charges.
Ever.

## Appeals

An author may appeal a decision within **30 days**, by commenting in the review
issue or emailing the editors. Grounds are a factual or procedural error, or an
undisclosed conflict of interest — disagreement with the reviewers alone is not
enough. The appeal is heard by an editor or board member who had no part in the
original decision, normally within 30 days. Their decision is final, and it is
recorded in the issue.

## Manuscripts in progress on 1 September 2026

Manuscripts that were under double-blind review when the journal switched move
to the new process: the author places the manuscript in their own repository,
starting from the [article template](https://github.com/NorthAmericanGeoGebraJournal/article-template),
and opens a submission issue. From then on the author maintains the paper there
and review happens on it in the open. Reviews already received under the old
process stay confidential unless the reviewer agrees to post them.

## Withdrawal

An author may withdraw before a decision by saying so in the issue. The issue
remains public — it is part of the record — and is closed as withdrawn.

## Corrections after publication

See [publication ethics](publication-ethics.md). Open a correction issue.
