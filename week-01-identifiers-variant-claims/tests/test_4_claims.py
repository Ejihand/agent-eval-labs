"""Step 5: the claim checker. Spec: rules R1-R6 in data/claims_SYNTHETIC.json."""
import json
from pathlib import Path

import pytest

from lab01.claims import check_claim, summarise

DATA = Path(__file__).resolve().parents[1] / "data"
CLAIMS = {c["id"]: c for c in json.loads((DATA / "claims_SYNTHETIC.json").read_text())["claims"]}

EXPECTED = {
    "K1": ["R1", "R4"],
    "K2": [],
    "K3": ["R1", "R2"],
    "K4": ["R3"],
    "K5": ["R5"],
    "K6": ["R4"],
    "K7": ["R6"],
    "K8": [],
}


@pytest.mark.parametrize("cid", sorted(EXPECTED))
def test_rules(cid):
    assert check_claim(CLAIMS[cid]["fields"]) == EXPECTED[cid]


def test_summary():
    s = summarise(list(CLAIMS.values()))
    assert s["n_claims"] == 8
    assert s["well_formed"] == 2
    assert s["well_formed_rate"] == 0.25
    assert s["broken_by_rule"] == {"R1": 2, "R2": 1, "R3": 1, "R4": 2, "R5": 1, "R6": 1}
