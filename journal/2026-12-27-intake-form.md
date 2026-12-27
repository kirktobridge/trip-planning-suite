# 2026-12-27: Intake form

The owner wanted to enter the trip details in a web page and pass them to Claude. The planner now has a form that builds a text block to paste into the chat.

## Decisions and why

- **One static page with copy and paste.** It needs no server, storage or access rules. If pasting becomes a nuisance, the next step is a page that saves answers where Claude can read them.
- **Plain text, not the trip input JSON.** The model still selects the airports from the regions and must-do items.
- **The form shows no default values.** A blank field means memory, then the default, so `config.yaml` stays their only home.
- **Chat questions stay** for a user who does not use the form. How the model uses the block: `SKILL.md`, "0b. Intake".
- **Added items the planner needed but intake did not ask for:** home airport, arrival date, party split and currency.

## Open

- **The form and the "0b. Intake" list must be changed together.** After a change, republish `intake/form.html` to the URL in `SKILL.md`.
- **`defaults.buffer_after_event_days` has no effect in the scripts.** Rule D2 uses only the buffer before an event.
