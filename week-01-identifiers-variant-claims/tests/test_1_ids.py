"""Step 2: identifier recogniser. Spec: Primer Part B Table 6.2 and Exercise 6.2."""
import pytest

from lab01.ids import classify, hgvs_reference_ok

CASES = [
    # identifier,          kind,                 database,      curated, versioned
    ("NM_007294.4",        "refseq_mrna",        "RefSeq",      True,    True),
    ("NC_000017.11",       "refseq_chromosome",  "RefSeq",      True,    True),
    ("NP_000537.3",        "refseq_protein",     "RefSeq",      True,    True),
    ("XM_011524789.2",     "refseq_predicted",   "RefSeq",      False,   True),
    ("ENSG00000012048.28", "ensembl_gene",       "Ensembl",     True,    True),
    ("ENST00000269305",    "ensembl_transcript", "Ensembl",     True,    False),
    ("ENSP00000350283.3",  "ensembl_protein",    "Ensembl",     True,    True),
    ("HGNC:1100",          "hgnc",               "HGNC",        True,    None),
    ("rs1042522",          "dbsnp",              "dbSNP",       False,   None),
    ("VCV000017661.165",   "clinvar_variation",  "ClinVar",     None,    True),
    ("VCV000017661",       "clinvar_variation",  "ClinVar",     None,    False),
    ("P38398",             "uniprot",            "UniProtKB",   None,    None),
    ("Q9Y6K9",             "uniprot",            "UniProtKB",   None,    None),
    ("1JM7",               "pdb_structure",      "PDB",         None,    None),
    ("AF-P38398-F1",       "alphafold_model",    "AlphaFold DB", None,   None),
    ("HP:0003002",         "hpo_term",           "HPO",         True,    None),
    ("GO:0006281",         "go_term",            "Gene Ontology", True,  None),
    ("GSE12345",           "geo_series",         "GEO",         False,   None),
    ("SRR2584866",         "sra_run",            "SRA/ENA/DDBJ", False,  None),
    ("CCDS11453",          "ccds",               "CCDS",        True,    False),
]


@pytest.mark.parametrize("ident,kind,db,curated,versioned", CASES)
def test_shape(ident, kind, db, curated, versioned):
    info = classify(ident)
    assert (info.kind, info.database, info.curated, info.versioned) == (kind, db, curated, versioned)


def warning_codes(ident):
    return {w.split(":")[0] for w in classify(ident).warnings}


def test_predicted_model_is_flagged():
    assert "PREDICTED_MODEL" in warning_codes("XM_011524789.2")


def test_missing_version_is_flagged():
    assert "UNVERSIONED" in warning_codes("ENST00000269305")
    assert "UNVERSIONED" in warning_codes("VCV000017661")
    assert "UNVERSIONED" not in warning_codes("NM_007294.4")


def test_bare_integer_is_ambiguous():
    info = classify("672")
    assert info.kind == "ambiguous_integer"
    assert "AMBIGUOUS_INTEGER" in warning_codes("672")


def test_entry_name_is_not_an_accession():
    assert classify("BRCA1_HUMAN").kind == "uniprot_entry_name"
    assert "ENTRY_NAME_NOT_ACCESSION" in warning_codes("BRCA1_HUMAN")


def test_symbol_is_not_an_identifier():
    assert classify("BRCA1").kind == "symbol_or_unknown"
    assert classify("BRCA1").warnings, "a bare symbol must carry a warning"


def test_clean_curated_ids_have_no_warnings():
    for ident in ["NM_007294.4", "ENSG00000012048.28", "P38398", "rs80357914"]:
        assert classify(ident).warnings == [], ident


@pytest.mark.parametrize("name,ok", [
    ("NM_007294.4:c.68_69del", True),
    ("NC_000017.11(NM_007294.4):c.181T>G", True),
    ("NC_000017.11:g.43106487A>C", True),
    ("NP_009225.1:p.Cys61Gly", True),
    ("BRCA1 c.68_69del", False),          # a symbol does not define a sequence
    ("NM_007294:c.68_69del", False),      # no version
    ("XM_011524789.2:c.100A>G", False),   # predicted model
    ("NC_000017.11:c.181T>G", False),     # c. on a chromosome is the wrong type
])
def test_hgvs_reference(name, ok):
    assert hgvs_reference_ok(name)[0] is ok
