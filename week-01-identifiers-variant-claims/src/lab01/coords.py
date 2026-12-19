"""Coordinates and strands (Primer Part B, Ch 7.6 and 8.1).

BED is 0-based, half-open: "chr17 43044291 43044292" covers one base, 43,044,292.
Browsers and VCF are 1-based, closed: chr17:43,044,292-43,044,292.
"""
from __future__ import annotations

COMPLEMENT = {"A": "T", "T": "A", "C": "G", "G": "C", "N": "N"}


def bed_to_one_based(start0: int, end: int) -> tuple[int, int]:
    """BED (start0, end) -> 1-based (start1, end1). Raise ValueError if end < start0,
    and also if end == start0 (a zero-length interval is an insertion point, not a base)."""
    if end <= start0:
        raise ValueError(f"BED end {end} must be greater than start {start0}")
    return start0 + 1, end


def one_based_to_bed(start1: int, end1: int) -> tuple[int, int]:
    """1-based (start1, end1) -> BED (start0, end). Raise ValueError if end1 < start1."""
    if end1 < start1:
        raise ValueError(f"end {end1} is before start {start1}")
    return start1 - 1, end1


def length_one_based(start1: int, end1: int) -> int:
    """Number of bases in a 1-based closed interval. Raise ValueError if end1 < start1."""
    if end1 < start1:
        raise ValueError(f"end {end1} is before start {start1}")
    return end1 - start1 + 1


def to_browser(chrom: str, start1: int, end1: int) -> str:
    """("17", 43044292, 43170245) -> "chr17:43,044,292-43,170,245". Add "chr" if missing."""
    if not chrom.startswith("chr"):
        chrom = "chr" + chrom
    return f"{chrom}:{start1:,}-{end1:,}"


def reverse_complement(seq: str) -> str:
    """"CT" -> "AG". Use COMPLEMENT and read the sequence backwards."""
    return "".join(COMPLEMENT[base] for base in reversed(seq.upper()))


def coding_strand_change(ref_plus: str, alt_plus: str, strand: int) -> str:
    """Genome (+ strand) REF/ALT -> the change as read on the transcript.

    strand 1: ("A", "C", 1) -> "A>C". strand -1: reverse-complement both,
    ("A", "C", -1) -> "T>G". Any other strand: raise ValueError.
    """
    if strand == 1:
        return f"{ref_plus}>{alt_plus}"
    if strand == -1:
        return f"{reverse_complement(ref_plus)}>{reverse_complement(alt_plus)}"
    raise ValueError(f"strand must be 1 or -1, not {strand}")