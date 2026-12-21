import json
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL / "scripts"))

FIX = Path(__file__).resolve().parent / "fixtures"


@pytest.fixture
def fix():
    return FIX


@pytest.fixture
def trip_input():
    return json.loads((FIX / "synthetic" / "trip_clt_jordan_egypt.json").read_text(encoding="utf-8"))
