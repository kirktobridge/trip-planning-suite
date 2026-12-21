"""Rule registry: the only map from decision-rule IDs (D1-D15) to code.

Tag each function that applies a rule with @rule("Dn"). `planner.py rules` prints the map,
and tests/test_consistency.py checks it against the rule list in SKILL.md.
"""

from __future__ import annotations

from collections import defaultdict

RULES: dict[str, list[str]] = defaultdict(list)


def rule(*ids: str):
    def mark(fn):
        for rid in ids:
            RULES[rid].append(f"{fn.__module__.rsplit('.', 1)[-1]}.{fn.__name__}")
        fn.rule_ids = ids
        return fn
    return mark
