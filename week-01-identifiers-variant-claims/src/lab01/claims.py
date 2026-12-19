"""Variant-claim checker (Primer Part B, Ch 8.6 Evaluator's lens).

check_claim() decides whether a claim is WELL FORMED enough to be checked.
It does not decide whether the claim is true. The rules R1-R6 are written out
in data/claims_SYNTHETIC.json under "_meta" and in the guide, Step 5.
"""
from __future__ import annotations

import re

from lab01.ids import hgvs_reference_ok

VCV_VERSIONED = re.compile(r"VCV\d{9}\.\d+")
ISO_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def check_claim(fields: dict) -> list[str]:
    """Return the sorted list of broken rules, e.g. ["R1", "R4"], or [] if well formed."""
    broken = set()

    # R1: a ClinVar claim needs a versioned VCV, a review status and a date
    if fields.get("source") == "clinvar" or fields.get("vcv"):
        vcv = fields.get("vcv") or ""
        retrieved = fields.get("retrieved") or ""
        if (not VCV_VERSIONED.fullmatch(vcv)
                or not fields.get("review_status")
                or not ISO_DATE.fullmatch(retrieved)):
            broken.add("R1")

    # R2: an rs number needs the allele
    if fields.get("rsid") and not fields.get("allele"):
        broken.add("R2")

    # R3: "absent from gnomAD" needs a coverage check
    if fields.get("gnomad_absent") is True and fields.get("coverage_checked") is not True:
        broken.add("R3")

    # R4: the variant name must sit on a proper reference
    if fields.get("hgvs"):
        ok, _reason = hgvs_reference_ok(fields["hgvs"])
        if not ok:
            broken.add("R4")

    # R5: a predictor's output is not a classification
    if fields.get("predictor") and fields.get("presented_as") == "classification":
        broken.add("R5")

    # R6: an allele frequency needs its allele number
    if fields.get("af") is not None and fields.get("an") is None:
        broken.add("R6")

    return sorted(broken)


def summarise(claims: list[dict]) -> dict:
    """Given: runs check_claim on every claim and counts. You do not need to change it."""
    results = {c["id"]: check_claim(c["fields"]) for c in claims}
    n = len(results)
    passed = sum(1 for r in results.values() if not r)
    by_rule: dict[str, int] = {}
    for rules in results.values():
        for r in rules:
            by_rule[r] = by_rule.get(r, 0) + 1
    return {"n_claims": n, "well_formed": passed,
            "well_formed_rate": round(passed / n, 3) if n else None,
            "broken_by_rule": dict(sorted(by_rule.items())), "per_claim": results}