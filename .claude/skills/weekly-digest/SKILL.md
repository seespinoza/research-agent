---
name: weekly-digest
description: Build the weekly AI/ML digest from arXiv (cs.AI and related categories), Hugging Face papers and Anthropic research, deep-read the best items, and save everything to Obsidian. Use for the weekly run or when asked what is new in AI research.
---
# Weekly digest

1. **Taste.** Read the Interests section of CLAUDE.md, then the last 4 notes in `Research/Digests`. Ticked items are likes. Judge fit by both; with no likes yet, use Interests alone.
2. **Collect.** Run `python3 scripts/fetch.py collect --days 7`. Keep any WARNING text for the digest.
3. **Anthropic.** Fetch https://www.anthropic.com/research/ and take everything from the last 7 days, from every team, including links under `/engineering`, `/science` and `/institute`. If the page fails, record that.
4. **Title pass.** Read all of `data/titles.tsv`, in chunks if needed. Shortlist about 150. When unsure, keep it. Always keep work-related papers (see CLAUDE.md). Always keep papers with Hugging Face upvotes in the top 20. Upvotes measure popularity, not quality, so at least a third of the shortlist should have none.
5. **Abstract pass.** Run `python3 scripts/fetch.py abstracts ID ID ...` in batches of 25. Score each 1-5 on: new idea, strength of evidence, likely influence, fit with his Interests and likes. Rank by the sum of the four. Fit is one score of four, not a filter: an important paper outside his interests should still rank high.
   Also mark each work-related paper as **new method** (its AI/ML method is itself new; new idea scores 4-5) or **application** (it applies an existing method).
6. **Pick the deep reads** (count in CLAUDE.md). Include at least one wildcard outside his Core and Adjacent topics, at least one Anthropic item if there is a substantive one, and at least one work-related paper if a strong one exists, preferring a new method. Skip anything that already has a note in `Research/Papers`.
7. **Deep-read** each one with the `deep-read` skill, one at a time. Finish each note before starting the next, so an interrupted run still leaves usable notes.
8. **Write the digest** to `Research/Digests/YYYY-MM-DD.md`:

```markdown
---
type: digest
date: YYYY-MM-DD
collected: <unique papers>
abstracts_read: <n>
---
> [!warning] Only if a source failed or was partial

**This week in three sentences.**

## Deep reads
- [ ] [[Note title]]: what it found, and why it was picked. *(topic, ~N min)*

## Work-related
AI/ML applied to power systems, the grid or utility planning. List every work-related paper scored this week, deep-read or not, highest score first. Link deep-read ones as [[Note title]].
### New methods
- [ ] [Title](link): what is new, and how it could apply to planning. Under 25 words.
### Applications
- [ ] [Title](link): what it applies to which problem. Under 20 words.

## Read the original
The 1-2 papers most worth his own time, and which sections to read.

## Also seen
Runners-up, highest score first.
- [ ] [Title](link): under 15 words

Tick anything you liked. It shapes next week's picks.
```

**Also seen** is the runners-up list: the next highest-scoring items from the abstract pass that were not deep-read, up to the "Also seen" count in CLAUDE.md, highest score first. Include Anthropic items that were not deep-read. Leave out work-related papers; they are already in the Work-related section. If fewer items were scored, list them all and say so; do not pad with title-only picks.

Check before finishing: every wikilink matches a note you created, every link has a real ID, the counts match the fetcher output, every work-related paper scored is in the Work-related section, and "Also seen" has the count from CLAUDE.md unless fewer items were scored.
