# 2026-12-27: Intake form

The owner wanted to enter the trip details in a web page and pass them to Claude. The planner now has a form that makes a text block to paste into the chat.

## Decisions and why

- **Copy and paste.** It needs no server, storage or access rules. If pasting becomes a nuisance, the next step is a page that saves answers where Claude can read them.
- **The form shows no default values,** so `config.yaml` stays their only home.
- **The form is the only list of intake items.** The first version also had a question list in `SKILL.md` and a separate live page, and nothing kept the three the same. Now `SKILL.md` refers to the form, and Claude shows the copy that is in the skill, so the form and the skill always have the same version. The cost is that there is no page to bookmark.
- **The copied text uses the planner's own key names.** `init` refuses an unknown name, so a mismatch stops the work instead of being ignored. `tests/test_intake_form.py` finds a missing or unknown key before a commit.
- **The model still selects the airports** from the regions and must-do items. That is why the text is not the trip input JSON.
- **The form warns about mistakes but never stops the copy.** It compares the answers with each other only. Checks that need defaults, airports or calculated dates stay in the planner, so no rule is copied. A blank item can be correct, because the memory may have it.
- **A checklist in `scripts/README.md`, not a skill,** for changes to intake items. It is short, applies only to this repo, and `CLAUDE.md` points to it in every session.

## Found along the way

- **Two form fields had no effect in the scripts.** The new unused-default test found `defaults.stopover_nights_min`; `defaults.buffer_after_event_days` was already known. Both now work: `plan` reports a departure that is too soon after an event, and `build` removes a gateway route with too few nights.
- **A minimum above the default maximum would remove every stopover.** Rule D1 now lets the value that the user gave win, and `init` refuses two given values that conflict.

## Open

- **No real trip has used the form yet.**
