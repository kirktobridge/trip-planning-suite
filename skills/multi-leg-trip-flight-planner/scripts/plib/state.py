"""The trip state file: one JSON document that every command reads and writes."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

SCHEMA_VERSION = 1

# The keys of the trip input (documented in references/state-schema.md).
TRIP_INPUT_KEYS = (
    "home", "nearby_hubs", "party", "checked_bags", "currency", "regions", "fixed_events",
    "start_date", "travel_window", "preferred_gateways", "gateway_probe_places", "user_values",
    "extra_airports",
)
REQUIRED_TRIP_KEYS = ("home", "regions")


def check_trip_input(trip: dict[str, Any]) -> None:
    unknown = sorted(set(trip) - set(TRIP_INPUT_KEYS))
    missing = [k for k in REQUIRED_TRIP_KEYS if k not in trip]
    if unknown or missing:
        raise ValueError(f"trip input: unknown keys {unknown}, missing keys {missing} "
                         "(refer to references/state-schema.md)")


def new_state(trip: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema": SCHEMA_VERSION,
        "trip": trip,            # Written by the model (semantic): see references/state-schema.md
        "limits": {},            # D1: user values merged with config.defaults
        "budget": {},            # Allowance and shares
        "segments": [],          # D2: dated segments
        "heuristics": [],        # D3: heuristics that apply
        "searches": [],          # Every planned search and probe, with its status
        "options": [],           # Normalised flight options from all results
        "probes": [],            # Places from gateway probes
        "service_facts": [],     # Phase 2 step 7
        "gaps": [],              # R3: routes with no options after retries
        "gateway": {},           # D5, D6 decisions
        "plans": [],             # Phase 3
        "finalists": [],         # D12
        "log": [],               # One line for each command that ran
    }


def load(path: str | Path) -> dict[str, Any]:
    with open(path, encoding="utf-8") as f:
        state = json.load(f)
    if state.get("schema") != SCHEMA_VERSION:
        raise ValueError(f"unsupported state schema {state.get('schema')!r}")
    return state


def save(state: dict[str, Any], path: str | Path) -> None:
    path = Path(path)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=1, ensure_ascii=False)
        f.write("\n")
    tmp.replace(path)
