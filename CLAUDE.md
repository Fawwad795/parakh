# Working in this repo

Demo task for Elements.AI, due 25 December 2026, 5:00 PM Pakistan time. Read `README.md` first. A first version of the code is on main. It has never run on a real GPU.

## Working on issues
- Work follows GitHub issues 1 to 7, in the order each one states. Issue 2 comes first, because Fawwad has to print and answer the pages. Issues 1 and 3 can run beside it.
- Every model run is on Modal. The laptop has no GPU.
- Read the issue and what it links. Propose a short plan, wait for Fawwad's yes, then do only what the scope lists.
- Choices belong to their issue: models to #1, metrics and prompts to #3, the 10,000 page design to #6. Do not settle them elsewhere.
- One short-lived branch per issue, one pull request that ends with `Closes #<n>`, squash merged. Check the squash message: no co-author lines.
- Issue 1 has a 20 minute time box. Runs end by 12:59 PM and the slides are due at 5:00 PM.

## Rules
- Commits: the only author is Fawwad795. Never add a Co-Authored-By line, a "Generated with" line or a session link.
- No emojis. No em or en dashes, only hyphens. LaTeX for formulas.
- Never write a number that is not in `results/`. Never edit raw outputs. Keep failed models in the table.
- Do not change prompts after seeing full-run scores. If a prompt has to change, rerun every model.
- Modal costs real credits. Say the worst-case cost before a run, and never raise `max_usd_per_run` without a yes.
- Never print or commit keys.
- Windows with Git Bash: `export PYTHONUTF8=1` before Python or Modal, because Urdu text breaks the default code page.
