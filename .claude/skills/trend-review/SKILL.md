---
name: trend-review
description: Monthly review of which AI/ML topics keep recurring and which claims held up or were hype, with Mermaid charts for Obsidian. Use for the monthly run or when asked about trends.
---
# Trend review

1. Read the month's notes in `Research/Digests` and `Research/Papers`, plus earlier reviews in `Research/Trends`.
2. Count deep-read topics per week from frontmatter. Write the counts to a file and tally them with a script, not by eye.
3. **Check for hype.** Take each "Claim to revisit" that is about 3 months old. Search for independent replications, released code, follow-up work and criticism. Give a verdict with a link: held up, mixed, faded, or too early. A paper getting no attention is not proof that it was wrong. In the first two months, say it is too early to judge.
4. Write `Research/Trends/YYYY-MM.md`: the month in five sentences, recurring themes with links, charts, verdicts table, and what to watch next.

These counts reflect what this agent picked, not the whole field. Say so under the chart.

Charts must be Mermaid in a fenced block, with the numbers in a table beneath in case a chart does not render:

```mermaid
xychart-beta
  title "Deep reads by topic"
  x-axis ["agents", "evals", "reasoning"]
  y-axis "Notes" 0 --> 10
  bar [7, 4, 3]
```

Use `timeline` for how a theme developed, and `flowchart LR` for which papers build on which. At most 3 charts.
