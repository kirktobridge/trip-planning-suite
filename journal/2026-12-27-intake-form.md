# 2026-12-27: Intake form

The owner wanted to enter the trip details in a web page and pass them to Claude. The planner now has a form that makes a text block to paste into the chat.

## Decisions and why

- **Copy and paste.** It needs no server, storage or access rules. If pasting becomes a nuisance, the next step is a page that saves answers where Claude can read them.
- **The form shows no default values,** so `config.yaml` stays their only home.
- **The form is the only list of intake items.** The first version also had a question list in `SKILL.md` and a separate live page, and nothing kept the three the same. Now `SKILL.md` refers to the form, and Claude shows the copy that is in the skill, so the form and the skill always have the same version. The cost is that there is no page to bookmark.
- **The copied text uses the planner's own key names.** `init` refuses an unknown name, so a mismatch stops the work instead of being ignored. `tests/test_intake_form.py` finds a missing or unknown key before a commit.
- **The model still selects the airports** from the regions and must-do items. That is why the text is not the trip input JSON.
- **A checklist in `scripts/README.md`, not a skill,** for changes to intake items. It is short, applies only to this repo, and `CLAUDE.md` points to it in every session.

## Open

- **`defaults.buffer_after_event_days` has no effect in the scripts.** Rule D2 uses only the buffer before an event.
- **`defaults.stopover_nights_min` has no effect in the scripts.** They limit only the maximum nights. The new unused-default test found this. Both gaps are in `NOT_IN_SCRIPTS` in `tests/test_intake_form.py`.
