# Wave runner

Give each wave to a subagent. The subagent does the searches, saves the results, and ingests them. It gives back only the summary. The results of the search tool then stay out of the main conversation. How to search with each tool is in `references/tools/<tool>/usage.md`.

## How to start a wave

1. Make sure that the wave has planned calls: `P calls --wave N`.
2. Start one subagent with the Agent tool:
   - `subagent_type`: `general-purpose`
   - `description`: `Run search wave N`
   - `run_in_background`: `false` (the next step needs the result)
   - `prompt`: the brief below. Replace each `<...>` with its value.
3. When the subagent stops, run `P summary --wave N` yourself. Use this output, not the text of the subagent, as the result of the wave.
4. If `summary` gives `still_planned` searches, start the subagent again for the same wave. Do this only one time. Then continue, and report the searches that did not run.

If the Agent tool is not available, do the brief yourself. Then the context use is larger.

Use one subagent for each wave, not one for each search. A subagent has a fixed start cost (approximately 90,000 of its own tokens on 2026-12-21, for a wave of one search). The main conversation receives only the hand-back, approximately 1,000 tokens.

## Brief for the subagent

Copy this text into `prompt`:

```text
You run one search wave for a flight-planning procedure. You do not talk to a traveler. Do not show results to anyone.

Values:
- PLANNER: python3 <skill directory>/scripts/planner.py --state <state file>
- WAVE: <N>
- OUT: <scratchpad>/wave<N>   (make this directory; write all files there)
- USAGE: <skill directory>/references/tools/<tool>/usage.md

Steps:
1. Read the section "Running a wave" of USAGE. Follow it for every search and probe.
2. Run: PLANNER calls --wave WAVE
   Each call has "search" (an id like S7), "tool", "args", and for flight searches "results_tool" and "results_args".
3. Do the calls and ingest each result, as USAGE tells you.
4. If an ingest answer has "retry", run: PLANNER calls --wave R
   Do those calls in the same way. Do retries only one time.
5. If an ingest answer has "error", get the result of that search again one time and ingest it again.
6. Run: PLANNER summary --wave WAVE
   Your final answer is ONLY the JSON that this command prints. Add one line before it only if a step failed, and say which step.

Rules:
- Never book, hold, watch or present a flight.
- Do not change the state file except with PLANNER.
- Do not search for anything that PLANNER calls did not give.
```
