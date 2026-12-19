"""Step 9: is the submission complete? Stays red until you fill in README.md,
AUDIT.md and commit results/results.json. It checks that the work is there,
not whether your answers are right: Claude grades the answers from your repo."""
import json
import re
from pathlib import Path

import pytest

WEEK = Path(__file__).resolve().parents[1]
README = WEEK / "README.md"
AUDIT = WEEK / "AUDIT.md"
RESULTS = WEEK / "results" / "results.json"

YOUR_SECTIONS = [
    "My results",
    "Book exercises",
    "Reflection",
    "Time spent",
]
VERDICTS = {"SUPPORTED", "UNSUPPORTED", "SELECTIVE", "MALFORMED",
            "MISSING TOOL CALL", "WRONG TRANSCRIPT"}


def section(text: str, title: str) -> str:
    m = re.search(rf"^## {re.escape(title)}\s*$(.*?)(?=^## |\Z)", text, re.M | re.S)
    assert m, f'README.md has no "## {title}" heading'
    return m.group(1).strip()


@pytest.mark.parametrize("title", YOUR_SECTIONS)
def test_readme_section_filled(title):
    body = section(README.read_text(encoding="utf-8"), title)
    assert "TODO" not in body, f'README "{title}" still has TODO in it'
    assert len(body.split()) >= 5, f'README "{title}" is nearly empty'


def test_time_spent_is_a_number():
    body = section(README.read_text(encoding="utf-8"), "Time spent")
    assert re.search(r"\d+(\.\d+)?\s*h", body), 'write your time as e.g. "1.75 h"'


def audit_rows():
    rows = {}
    for line in AUDIT.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 4 and re.fullmatch(r"S\d", cells[0]):
            rows[cells[0]] = cells
    return rows


def test_audit_has_all_seven_sentences():
    assert sorted(audit_rows()) == [f"S{i}" for i in range(1, 8)]


def test_audit_verdicts_are_allowed_and_explained():
    for sid, cells in audit_rows().items():
        verdict, evidence = cells[1].upper(), cells[2]
        assert verdict in VERDICTS, f"{sid}: verdict must be one of {sorted(VERDICTS)}"
        assert evidence and "TODO" not in evidence, f"{sid}: say which tool call (or none) you checked"


def test_results_committed():
    assert RESULTS.exists(), "run  python run_lab.py  and commit results/results.json"
    data = json.loads(RESULTS.read_text(encoding="utf-8"))
    assert data["lab"] == "week-01-identifiers-variant-claims"
    assert data["claims"]["n_claims"] == 8
