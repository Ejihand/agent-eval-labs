"""Variant evidence helpers (Primer Part B, Ch 8.4 gnomAD and 8.5 VEP)."""
from __future__ import annotations

import json
from pathlib import Path

SIFT_DAMAGING = {"deleterious", "deleterious_low_confidence"}
POLYPHEN_DAMAGING = {"probably_damaging", "possibly_damaging"}


def allele_frequency(ac: int, an: int | None) -> float:
    """AF = AC / AN. Raise ValueError when AN is None or <= 0, or AC is outside 0..AN.
    An AF without its AN cannot be trusted (Exercise 8.4)."""
    if an is None or an <= 0:
        raise ValueError("AN (allele number) is missing or zero, so AF cannot be trusted")
    if ac < 0 or ac > an:
        raise ValueError(f"AC {ac} must be between 0 and AN {an}")
    return ac / an


def load_cassette(path: str | Path) -> tuple[dict, object]:
    """Read a saved API response. Return (meta, response) = (obj["_meta"], obj["response"]).
    Raise ValueError if the file has no "_meta" or no "status" in it: a saved response
    must say whether it is real or synthetic."""
    obj = json.loads(Path(path).read_text(encoding="utf-8"))
    meta = obj.get("_meta")
    if not isinstance(meta, dict) or "status" not in meta:
        raise ValueError(f"{path}: no _meta.status, so we cannot tell real from synthetic")
    return meta, obj["response"]


def select_consequence(vep_response: list, transcript_id: str) -> dict:
    """Return the transcript_consequences entry for transcript_id, from any record in
    the response, comparing ids WITHOUT the version (ENST00000357654 == ENST00000357654.9).
    Raise KeyError if it is not there. Never just take the first row."""
    wanted = transcript_id.split(".")[0]
    for record in vep_response:
        for tc in record.get("transcript_consequences", []):
            if tc.get("transcript_id", "").split(".")[0] == wanted:
                return tc
    raise KeyError(f"{transcript_id} is not in the VEP response")


def predictors_disagree(tc: dict) -> bool:
    """True when SIFT and PolyPhen point different ways on this row: one label is in its
    damaging set and the other is not. False if either prediction is missing."""
    sift = tc.get("sift_prediction")
    polyphen = tc.get("polyphen_prediction")
    if sift is None or polyphen is None:
        return False
    return (sift in SIFT_DAMAGING) != (polyphen in POLYPHEN_DAMAGING)