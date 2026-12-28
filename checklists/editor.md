# Editor checklist

> **Interim policy, adopted 2026-09-26.** These are working defaults the
> editorial board may revise at any time; changes are made here, in public.

---

## On a new submission

Aim to do this within **7 days**.

- [ ] **Scope.** GeoGebra or other interactive mathematics software in mathematics
      education, K–16? If not, say so kindly
      and quickly — a fast, clear rejection is a kindness compared to a slow one.
- [ ] **Conflicts.** Do you have one with these authors? If so, hand off to
      another editor and say so in the thread.
- [ ] **The author checklist is genuinely complete**, not just ticked.
- [ ] **The manuscript is reachable** and contains what it should.
- [ ] **`@nagjbot check`** — metadata validates, the PDF builds, links resolve.
- [ ] **Reproducibility.** Applet, commands, or figures — at least one route
      exists. If none, that is a revision request *before* review, not something
      to hand reviewers.
- [ ] Label `pre-review` → `under-review` once reviewers are on.

## Assigning reviewers

- [ ] Two reviewers
- [ ] Between them they cover **mathematics** and **pedagogy** — those are
      different skills and rarely the same person
- [ ] Neither has a conflict (see [the policy](../policies/conflicts-of-interest.md))
- [ ] Each has **agreed** — never assign someone who hasn't said yes
- [ ] Each understands the review is **public and signed**
- [ ] Post [the reviewer checklist](reviewer.md) in the issue for each

> If a paper has no GeoGebra resource, say so when you invite reviewers, so they
> don't treat its absence as a defect. It isn't one.

## During review

- [ ] Check in every 2 weeks — silence is the main way review dies
- [ ] Keep it civil and specific. You own the tone of the thread.
- [ ] Step in if a reviewer strays into "not how I'd do it" as though it were
      "wrong"
- [ ] If a reviewer goes quiet, chase once, then replace them and say so publicly
- [ ] Make sure the author knows they can respond as it goes

## Deciding

You decide — reviewers advise. Say why, in the thread.

- [ ] **Accept** — `@nagjbot accept`. This pins the manuscript's current
      commit as the version of record and labels the issue `accepted`. If the
      author pushes a fix afterwards, run `@nagjbot accept` again.
- [ ] **Minor revision** — author revises, you check, no second round
- [ ] **Major revision** — back to reviewers after revision
- [ ] **Reject** — be clear about which: out of scope, or not repairable. Say
      whether a resubmission would be welcome.

## Publishing

- [ ] `@nagjbot publish` rebuilds the accepted commit with volume, number and
      page numbers, and opens a PR against the website repo. Defaults: volume
      = year − 2012, number 1, first page = one after the issue's last page,
      slug = surname + year + first title word. Override any of them:
      `@nagjbot publish volume=15 issue=1 firstpage=1 slug=doe2027circles`
- [ ] Download the PDF from the run's artifacts and read the first page
- [ ] Check the record in the PR: authors' names **spelled correctly, with
      diacritics**; affiliations; pages; ORCIDs; the plain-text abstract
- [ ] The PR's metadata check passed
- [ ] Merge; confirm it renders at `https://geogebrajournal.com/articles/SLUG/`
- [ ] Close the submission issue
- [ ] Thank the reviewers in the thread. Their names are on this permanently —
      that is the only payment they get.

---

## Notes for editors

**Reject fast, accept slowly.** An out-of-scope paper should hear back in days.

**The names matter.** The legacy corpus has diacritics stripped throughout —
`Jan Guncaga` for `Ján Gunčaga` — because it was imported from a source that had
already flattened them. Don't add to it. Check names against the manuscript.

**Public review is a commitment you make to reviewers too.** They put their name
on their judgement. Back them when they're right; correct them in the open when
they're not.

**"No applet" is not a deficiency.** The paper is the object of review. Watch for
reviewers reaching for a software-review posture that doesn't apply here.
