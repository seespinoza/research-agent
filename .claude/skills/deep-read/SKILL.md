---
name: deep-read
description: Read one AI/ML paper or article in full and write a linked Obsidian note about it. Use when given an arXiv ID or URL, or when the weekly digest selects an item.
---
# Deep read

1. **Get the full text.** For arXiv, run `python3 scripts/fetch.py text ID` and read the whole file it names, including limitations and ablations. For other pages, fetch the URL. If only the abstract was available, set `read: abstract-only`.
2. **Find connections.** Search the vault for the paper's 3-5 main concepts in `Learning`, `Engineer` and `Research`. Open a candidate note before linking it. Link only where you can state the specific relationship: extends, contradicts, applies, or is an example of. No real connection is a valid answer.
3. **Write** `Research/Papers/<Title>.md`. Remove `\ / : * ? " < > | # ^ [ ]` from the filename. Aim for a 5-8 minute read.

```markdown
---
type: paper
title: "<title>"
authors: <first author et al.>
published: YYYY-MM-DD
source: <url>
read: full
topics: [1-3 from the list below]
work: <new-method, application, or no; see Work-related in CLAUDE.md>
code: <url or none>
added: YYYY-MM-DD
---
#### Core idea
#### Background
Only if the paper is on one of his Learning topics in CLAUDE.md: explain the basics it relies on, in plain terms. Otherwise leave this heading out.
#### How it works
#### Key results
Numbers with their baseline and setting.
#### What to doubt
Weak baselines, narrow benchmarks, missing ablations, and who funded or ran it.
#### Claim to revisit
One testable prediction about whether this will matter in 3 months.
#### Connections
- [[Existing note]]: the specific relationship
#### For his work
Only if `work` is not `no`: how this could apply to transmission planning, and what it would take to try. Otherwise leave this heading out.
#### Worth reading yourself?
Yes or no, and which sections, judged against his Interests in CLAUDE.md.
```

Topics: agents, multi-agent, reasoning, rag-retrieval, embeddings, evals, training, post-training, interpretability, alignment-safety, multimodal, small-models, world-models, efficiency, data, robotics, engineering-power, ai-for-science, economics-society, theory. If none fits, use `other`.
