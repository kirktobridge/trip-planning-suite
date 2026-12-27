# CLAUDE.md

Each fact has one home. Change it there and link to it; do not copy it.

| Topic | Home |
|---|---|
| What the repo is, installing a skill | `README.md` |
| The procedure the model follows | `skills/<skill>/SKILL.md` |
| The intake items | `skills/<skill>/intake/form.html` |
| Every numeric value, and how to change one | `skills/<skill>/config.yaml` |
| Code layout, tests, fixtures | `skills/<skill>/scripts/README.md` |
| Facts about a search tool | `skills/<skill>/references/tools/<tool>/behavior.md` |
| How the planner uses a search tool | `skills/<skill>/references/tools/<tool>/usage.md` |
| Routing and pricing patterns | `skills/<skill>/references/heuristics.md` |
| Session history: what changed and why | `journal/` (one file per session, linking to the homes above) |

## Rules for this repo

- `SKILL.md` and `references/` use ASD-STE100-style English: short sentences, one instruction per sentence, and only the terms in the `SKILL.md` Terms table.
- `SKILL.md` is loaded every time the skill runs. Keep in it only what the model needs on every run; put the rest in `references/` or `scripts/`.
- Do not put numbers in Markdown files that `config.yaml` holds. Refer to the key.
- Before you add, change or remove an intake item, follow "Changing an intake item" in `skills/<skill>/scripts/README.md`.
- Tests must pass before a commit.
- LetsFG searches spend the owner's daily credits. Use fixtures; do a live search only when the owner asks. Never book.
- Work on the session branch. Merge to `main` (fast-forward) only when the owner asks.
