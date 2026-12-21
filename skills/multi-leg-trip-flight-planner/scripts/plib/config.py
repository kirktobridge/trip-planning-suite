"""Load config.yaml and apply the user's values for this trip."""

from __future__ import annotations

import copy
from pathlib import Path
from typing import Any

import yaml

SKILL_DIR = Path(__file__).resolve().parents[2]
CONFIG_PATH = SKILL_DIR / "config.yaml"


class Config:
    """Read-only view of the config, with per-trip overrides.

    Overrides use dotted keys, e.g. {"defaults.time_value_per_traveler_per_hour": 40}.
    """

    def __init__(self, data: dict[str, Any], overrides: dict[str, Any] | None = None):
        self._data = copy.deepcopy(data)
        for key, value in (overrides or {}).items():
            section, _, name = key.partition(".")
            if section not in self._data or not isinstance(self._data[section], dict):
                raise KeyError(f"unknown config section in override: {key}")
            if name not in self._data[section]:
                raise KeyError(f"unknown config key in override: {key}")
            self._data[section][name] = value

    @classmethod
    def load(cls, overrides: dict[str, Any] | None = None, path: Path = CONFIG_PATH) -> "Config":
        with open(path, encoding="utf-8") as f:
            return cls(yaml.safe_load(f), overrides)

    def get(self, dotted: str) -> Any:
        section, _, name = dotted.partition(".")
        if not name:
            return self._data[section]
        return self._data[section][name]

    def __call__(self, dotted: str) -> Any:
        return self.get(dotted)

    def section(self, name: str) -> dict[str, Any]:
        return dict(self._data[name])
