"""Step 3: coordinates and strands. Spec: Primer Part B 7.6, 8.1 and Exercise 7.4."""
import pytest

from lab01 import coords


def test_bed_single_base():
    assert coords.bed_to_one_based(43044291, 43044292) == (43044292, 43044292)


def test_one_based_to_bed_brca1():
    assert coords.one_based_to_bed(43044292, 43170245) == (43044291, 43170245)


def test_length_brca1():
    assert coords.length_one_based(43044292, 43170245) == 125954


def test_exercise_7_4():
    # chr1 999 1000 is one base: browser chr1:1,000-1,000
    assert coords.bed_to_one_based(999, 1000) == (1000, 1000)
    assert coords.length_one_based(1000, 1000) == 1
    # chr1 999 999 covers no base: it is an insertion point, so refuse it
    with pytest.raises(ValueError):
        coords.bed_to_one_based(999, 999)


def test_browser_form_adds_chr_prefix():
    assert coords.to_browser("17", 43044292, 43170245) == "chr17:43,044,292-43,170,245"
    assert coords.to_browser("chr17", 43044292, 43170245) == "chr17:43,044,292-43,170,245"


def test_minus_strand_change():
    # ClinVar SPDI NC_000017.11:43106486:A:C is c.181T>G on BRCA1 (minus strand)
    assert coords.coding_strand_change("A", "C", -1) == "T>G"
    assert coords.coding_strand_change("A", "C", 1) == "A>C"
    assert coords.coding_strand_change("CT", "C", -1) == "AG>G"


def test_bad_strand():
    with pytest.raises(ValueError):
        coords.coding_strand_change("A", "C", 0)
