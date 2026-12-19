"""Run Weekly lab 1 end to end and write results/results.json.

Usage (from the week folder):  python run_lab.py
You do not need to edit this file. It calls the functions you write.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from datetime import date
from pathlib import Path

from lab01 import claims, coords, ids, variants

HERE = Path(__file__).resolve().parents[2]          # the week folder
DATA = HERE / "data"
OUT = HERE / "results"
MANE = "ENST00000357654.9"


def main() -> dict:
    OUT.mkdir(exist_ok=True)
    rows = list(csv.DictReader((DATA / "identifiers.csv").open(encoding="utf-8")))
    infos = [ids.classify(r["identifier"]) for r in rows]
    flagged = [i for i in infos if i.warnings]

    meta, vep = variants.load_cassette(DATA / "vep_c181TG_SYNTHETIC_SHAPE.json")
    mane = variants.select_consequence(vep, MANE)
    first = vep[0]["transcript_consequences"][0]

    claim_data = json.loads((DATA / "claims_SYNTHETIC.json").read_text(encoding="utf-8"))
    summary = claims.summarise(claim_data["claims"])

    results = {
        "lab": "week-01-identifiers-variant-claims",
        "run_date": date.today().isoformat(),
        "identifiers": {
            "n": len(infos),
            "flagged": len(flagged),
            "by_warning": dict(Counter(w.split(":")[0] for i in infos for w in i.warnings)),
            "per_identifier": [{"id": i.identifier, "kind": i.kind, "database": i.database,
                                "curated": i.curated, "versioned": i.versioned,
                                "warnings": [w.split(":")[0] for w in i.warnings]} for i in infos],
        },
        "coordinates": {
            "brca1_browser": coords.to_browser("17", 43044292, 43170245),
            "brca1_length_bp": coords.length_one_based(43044292, 43170245),
            "c181_on_transcript_strand": coords.coding_strand_change("A", "C", -1),
        },
        "vep": {
            "cassette_status": meta["status"],
            "mane_transcript": mane["transcript_id"],
            "mane_consequence": mane["consequence_terms"],
            "mane_protein_start": mane.get("protein_start"),
            "first_row_transcript": first["transcript_id"],
            "first_row_consequence": first["consequence_terms"],
            "predictors_disagree_on_mane": variants.predictors_disagree(mane),
        },
        "claims": summary,
    }
    (OUT / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")

    print("Weekly lab 1 results")
    print(f"  identifiers classified : {len(infos)} ({len(flagged)} flagged)")
    for i in infos:
        flag = ",".join(w.split(':')[0] for w in i.warnings) or "-"
        print(f"    {i.identifier:<20} {i.kind:<20} {i.database:<17} {flag}")
    print(f"  BRCA1 in browser form  : {results['coordinates']['brca1_browser']}"
          f" ({results['coordinates']['brca1_length_bp']:,} bp)")
    print(f"  c.181 change, transcript strand: {results['coordinates']['c181_on_transcript_strand']}")
    print(f"  VEP MANE row           : {mane['transcript_id']} {mane['consequence_terms']} at residue {mane.get('protein_start')}")
    print(f"  VEP first row (trap)   : {first['transcript_id']} {first['consequence_terms']}")
    print(f"  SIFT and PolyPhen disagree on MANE: {results['vep']['predictors_disagree_on_mane']}")
    print(f"  agent claims well formed: {summary['well_formed']} of {summary['n_claims']}"
          f" (rate {summary['well_formed_rate']})")
    for cid, broken in summary["per_claim"].items():
        print(f"    {cid}: {', '.join(broken) if broken else 'passes'}")
    print(f"Wrote {OUT / 'results.json'}")
    return results


if __name__ == "__main__":
    main()
