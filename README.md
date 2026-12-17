# Research agent

Weekly AI/ML digest and deep reads, saved to Obsidian. Python standard library only.

## Try it by hand
1. Push this folder to a private GitHub repo and open it in Claude Code.
2. Check that `/mcp` shows your Obsidian connector. If its tool names differ from those in `.claude/settings.json`, correct them there, or the edit and delete blocks will not apply.
3. Run `/deep-read 2210.03629` as a small test, then `/weekly-digest`.
4. Compare your usage before and after. If it takes too much, lower "Deep reads per week" in `CLAUDE.md`.

## Schedule it
At https://claude.ai/code/routines create a task with this repo:
- Prompt: `Run the weekly-digest skill.`
- Schedule: weekly, at an odd minute such as Saturday 6:47 AM
- Connectors: remove everything except Obsidian
- Environment: Limited network access, with these allowed domains:
  `export.arxiv.org`, `arxiv.org`, `huggingface.co`, `www.anthropic.com`, `institute.anthropic.com`

Add a second monthly task with the prompt `Run the trend-review skill.`

## Tests
`python3 -m unittest discover tests`
