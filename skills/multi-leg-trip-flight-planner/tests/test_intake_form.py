"""The intake form is the only list of intake items. Its keys must agree with the planner."""

import re

from conftest import SKILL
from plib.config import Config
from plib.state import TRIP_INPUT_KEYS

FORM = (SKILL / "intake" / "form.html").read_text(encoding="utf-8")
KEYS = re.findall(r'data-key="([^"]+)"', FORM)
DEFAULTS = {f"defaults.{k}" for k in Config.load().section("defaults")}

# Defaults that the scripts do not use, with the reason.
NOT_IN_SCRIPTS = {
    "defaults.audience",                 # The model uses it: SKILL.md, Phase 5 (route map)
    "defaults.buffer_after_event_days",  # Known gap: D2 uses only the buffer before an event
    "defaults.stopover_nights_min",      # Known gap: the scripts limit only the maximum nights
}


def test_each_default_has_one_form_field():
    assert sorted(k for k in KEYS if k.startswith("defaults.")) == sorted(DEFAULTS)


def test_each_other_field_has_a_place_to_go():
    others = [k for k in KEYS if not k.startswith("defaults.")]
    assert [k for k in others if k.split(".")[0] not in (*TRIP_INPUT_KEYS, "note")] == []


def test_each_field_has_a_key():
    fixed = re.findall(r'<(?:input|select|textarea) id="[^"$]+"[^>]*>', FORM)
    assert [t for t in fixed if "data-key" not in t and "readonly" not in t] == []


def test_scripts_use_each_default():
    """If this fails, use the new default in the code, or remove a used one from NOT_IN_SCRIPTS."""
    code = "\n".join(p.read_text(encoding="utf-8") for p in (SKILL / "scripts").rglob("*.py"))
    unused = {k for k in DEFAULTS if not re.search(rf"\b{k.split('.')[1]}\b", code)}
    assert unused == NOT_IN_SCRIPTS
