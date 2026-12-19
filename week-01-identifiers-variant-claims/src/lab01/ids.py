"""Identifier recogniser (Primer Part B, Ch 6.3, Table 6.2).

classify() reads an identifier's SHAPE and says what it is. It never looks
anything up on the internet. An evaluator runs every identifier in an agent's
tool calls and report through this before reading the agent's reasoning.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class IdInfo:
    identifier: str
    kind: str                 # e.g. "refseq_mrna", "dbsnp", "ambiguous_integer"
    database: str             # e.g. "RefSeq", "Ensembl", "dbSNP", "unknown"
    curated: bool | None      # True curated, False predicted/archive, None not applicable/unknown
    versioned: bool | None    # True has .N, False versionable but no .N, None not a versioned type
    warnings: list[str] = field(default_factory=list)


# (pattern, kind, database, curated, versionable)
RULES = [
    (r"NM_\d+", "refseq_mrna", "RefSeq", True, True),
    (r"NR_\d+", "refseq_ncrna", "RefSeq", True, True),
    (r"NP_\d+", "refseq_protein", "RefSeq", True, True),
    (r"NC_\d+", "refseq_chromosome", "RefSeq", True, True),
    (r"NG_\d+", "refseq_gene_region", "RefSeq", True, True),
    (r"(XM|XR|XP)_\d+", "refseq_predicted", "RefSeq", False, True),
    (r"(NT|NW)_\d+", "refseq_contig", "RefSeq", False, True),
    (r"ENS([A-Z]{3})?G\d{11}", "ensembl_gene", "Ensembl", True, True),
    (r"ENS([A-Z]{3})?T\d{11}", "ensembl_transcript", "Ensembl", True, True),
    (r"ENS([A-Z]{3})?P\d{11}", "ensembl_protein", "Ensembl", True, True),
    (r"ENS([A-Z]{3})?E\d{11}", "ensembl_exon", "Ensembl", True, True),
    (r"HGNC:\d+", "hgnc", "HGNC", True, False),
    (r"rs\d+", "dbsnp", "dbSNP", False, False),
    (r"VCV\d{9}", "clinvar_variation", "ClinVar", None, True),
    (r"RCV\d{9}", "clinvar_rcv", "ClinVar", None, True),
    (r"SCV\d{9}", "clinvar_scv", "ClinVar", None, True),
    (r"CCDS\d+", "ccds", "CCDS", True, True),
    (r"HP:\d{7}", "hpo_term", "HPO", True, False),
    (r"GO:\d{7}", "go_term", "Gene Ontology", True, False),
    (r"GSE\d+", "geo_series", "GEO", False, False),
    (r"GSM\d+", "geo_sample", "GEO", False, False),
    (r"GPL\d+", "geo_platform", "GEO", False, False),
    (r"[SED]RR\d+", "sra_run", "SRA/ENA/DDBJ", False, False),
    (r"AF-[A-Z0-9]+-F\d+", "alphafold_model", "AlphaFold DB", None, False),
    (r"[OPQ][0-9][A-Z0-9]{3}[0-9]|[A-NR-Z][0-9]([A-Z][A-Z0-9]{2}[0-9]){1,2}", "uniprot", "UniProtKB", None, False),
    (r"[0-9][A-Za-z0-9]{3}|pdb_[0-9a-z]{8}", "pdb_structure", "PDB", None, False),
    (r"[*#%+]\d{6}", "omim", "OMIM", True, False),
    (r"[A-Z]\d{5}|[A-Z]{2}\d{6}", "genbank", "GenBank/ENA/DDBJ", False, True),
]


def classify(identifier: str) -> IdInfo:
    r"""Return an IdInfo for one identifier, from its shape alone.

    Check in this order (the guide, Step 2b, explains each):
      1. a bare number (e.g. "672")  -> kind "ambiguous_integer", database "unknown",
         curated None, versioned None, warning starting "AMBIGUOUS_INTEGER:"
      2. a UniProt entry name (e.g. "BRCA1_HUMAN", pattern r"[A-Z0-9]+_[A-Z]{3,5}"
         that is NOT r"[A-Z]{2}_\d+") -> kind "uniprot_entry_name", database "UniProtKB",
         warning starting "ENTRY_NAME_NOT_ACCESSION:"
      3. the first row of RULES whose pattern fullmatches. Match the part before the
         "." when the row is versionable, else the whole string. Then:
           versioned = (has a numeric ".N") if versionable else None
           add "UNVERSIONED: ..." when versionable and no version
           add "PREDICTED_MODEL: ..." when kind is refseq_predicted or refseq_contig
      4. nothing matched -> kind "symbol_or_unknown", database "unknown",
         warning starting "SYMBOL_OR_UNKNOWN:"
    Each warning is "CODE: a short reason in your words".
    """
    s = identifier.strip()
    base, _, ver = s.partition(".")          # "NM_007294.4" -> "NM_007294", "4"
    has_version = bool(ver) and ver.isdigit()

    # 1. a bare number such as "672"
    if s.isdigit():
        return IdInfo(s, "ambiguous_integer", "unknown", None, None,
                      ["AMBIGUOUS_INTEGER: Gene, PubMed or OMIM?"])

    # 2. a UniProt entry name such as "BRCA1_HUMAN" (but not "NM_007294")
    if re.fullmatch(r"[A-Z0-9]+_[A-Z]{3,5}", s) and not re.fullmatch(r"[A-Z]{2}_\d+", s):
        return IdInfo(s, "uniprot_entry_name", "UniProtKB", None, None,
                      ["ENTRY_NAME_NOT_ACCESSION: a UniProt entry name can change; use the accession"])

    # 3. the first matching row of RULES
    for pattern, kind, db, curated, versionable in RULES:
        text = base if versionable else s
        if re.fullmatch(pattern, text):
            warnings = []
            versioned = has_version if versionable else None
            if versionable and not has_version:
                warnings.append("UNVERSIONED: no .N version, so the exact sequence is unknown")
            if kind in ("refseq_predicted", "refseq_contig"):
                warnings.append("PREDICTED_MODEL: a computed model, not a curated reference")
            return IdInfo(s, kind, db, curated, versioned, warnings)

    # 4. nothing matched (a gene symbol such as "BRCA1")
    return IdInfo(s, "symbol_or_unknown", "unknown", None, None,
                  ["SYMBOL_OR_UNKNOWN: a symbol or unknown text, not a stable identifier"])

def hgvs_reference_ok(hgvs: str) -> tuple[bool, str]:
    """Is a variant name anchored to a versioned, curated reference of the right type?

    Returns (True, "ok") or (False, "<reason>").
    Examples: "NM_007294.4:c.68_69del" ok; "BRCA1 c.68_69del" not ok (no reference);
    "NM_007294:c.68_69del" not ok (no version); "NC_000017.11:c.181T>G" not ok
    (c. needs a transcript). In "NC_000017.11(NM_007294.4):c.181T>G" the reference
    that counts is the one in brackets.
    """
    m = re.fullmatch(r"(?P<ref>[^:()\s]+)(\((?P<inner>[^)]+)\))?:(?P<prefix>[gcpn])\.(?P<change>.+)",
                     hgvs.strip())
    if not m:
        return False, "no reference sequence: the name does not start with REFERENCE:prefix."
    allowed = {
        "c": {"refseq_mrna", "ensembl_transcript"},
        "n": {"refseq_ncrna", "ensembl_transcript"},
        "g": {"refseq_chromosome", "refseq_gene_region"},
        "p": {"refseq_protein", "ensembl_protein"},
    }
    # TODO Step 2c: pick the reference (inner if present), classify it, and return
    # False with a reason if it is not curated, not versioned, or its kind is not
    # in allowed[prefix]. Otherwise return True, "ok".
    ref = m.group("inner") or m.group("ref")
    prefix = m.group("prefix")
    info = classify(ref)
    if not info.curated:
        return False, f"{ref} is not a curated reference ({info.kind})"
    if not info.versioned:
        return False, f"{ref} has no version number"
    if info.kind not in allowed[prefix]:
        return False, f"{prefix}. names need a different type of reference, not {info.kind}"
    return True, "ok"