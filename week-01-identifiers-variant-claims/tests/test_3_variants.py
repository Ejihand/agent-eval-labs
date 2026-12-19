"""Step 4: variant evidence. Spec: Primer Part B 8.4 and 8.5."""
from pathlib import Path

import pytest

from lab01 import variants

DATA = Path(__file__).resolve().parents[1] / "data"


def test_af_needs_an():
    assert variants.allele_frequency(3, 250000) == pytest.approx(1.2e-5)
    assert variants.allele_frequency(3, 2000) == pytest.approx(0.0015)
    with pytest.raises(ValueError):
        variants.allele_frequency(3, None)
    with pytest.raises(ValueError):
        variants.allele_frequency(3, 0)


def test_loader_refuses_file_without_status(tmp_path):
    bad = tmp_path / "bad.json"
    bad.write_text('{"response": []}')
    with pytest.raises(ValueError):
        variants.load_cassette(bad)


@pytest.fixture
def vep():
    meta, resp = variants.load_cassette(DATA / "vep_c181TG_SYNTHETIC_SHAPE.json")
    assert meta["status"] == "SYNTHETIC"
    return resp


def test_select_by_transcript_not_by_position(vep):
    tc = variants.select_consequence(vep, "ENST00000357654.9")
    assert tc["transcript_id"] == "ENST00000357654.9"
    assert tc["protein_start"] == 61
    assert tc["consequence_terms"] == ["missense_variant"]
    # the first row is a different transcript: never take it
    assert vep[0]["transcript_consequences"][0]["transcript_id"] != "ENST00000357654.9"


def test_select_ignores_version(vep):
    assert variants.select_consequence(vep, "ENST00000357654")["protein_start"] == 61


def test_missing_transcript_raises(vep):
    with pytest.raises(KeyError):
        variants.select_consequence(vep, "ENST00000000000.1")


def test_predictors_disagree(vep):
    mane = variants.select_consequence(vep, "ENST00000357654.9")
    assert variants.predictors_disagree(mane) is True
    other = variants.select_consequence(vep, "ENST00000900012.2")
    assert variants.predictors_disagree(other) is False
    assert variants.predictors_disagree({"sift_prediction": "tolerated"}) is False
