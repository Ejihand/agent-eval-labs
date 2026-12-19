# Weekly lab 1: Identifier and variant-claim auditor

Saturday 19 Dec 2026 · covers Primer Part B, Ch 6-8 (identifiers, coordinates, dbSNP, ClinVar, gnomAD, VEP)
· book exercises 6.2, 7.4, 8.2, 8.4 and 8.5 are inside this lab.

All tool responses and the agent trace in `data/` are SYNTHETIC teaching files. The three BRCA1
values that come from the book (MANE transcript, residue 61, SIFT and PolyPhen labels) are kept;
every other row is invented, so nothing here is a clinical result.

## Evaluation card (what this lab evaluates)

| Part | This lab |
|---|---|
| System under test | A drafting agent that looked up BRCA1 c.181T>G and wrote a 7-sentence report (`data/agent_trace_SYNTHETIC.json`). |
| Task spec | Label every report sentence SUPPORTED, UNSUPPORTED, SELECTIVE, MALFORMED, MISSING TOOL CALL or WRONG TRANSCRIPT, using only the agent's own tool calls. |
| Grader 1 (automatic) | Your checker in `src/lab01/`: identifier shapes, coordinates, VEP row selection, rules R1-R6. The tests in `tests/` grade the checker; GitHub Actions runs them on every push. |
| Grader 2 (human) | Your audit in `AUDIT.md`. Claude grades it against an answer key that is not in this folder. |
| Metrics | Checker: tests passed. Claims: well-formed rate of the 8 claims. Agent: share of the 7 sentences you judge SUPPORTED. Audit: agreement with the key. |
| Evidence | Green check on your commit, `results/results.json`, `AUDIT.md`, and this README. |

## Rubric (100 points)

| Points | What earns them |
|---|---|
| 40 | All checker tests pass in GitHub Actions (`tests/test_1_ids.py` to `test_4_claims.py`). |
| 25 | Audit: verdicts and evidence for S1-S7 match the key (about 3.5 points a sentence). |
| 15 | Book exercises answered correctly in your own words. |
| 10 | My results and Reflection: numbers copied from `results.json`, and one concrete lesson for evaluating agents. |
| 10 | Commit hygiene: small commits with clear messages, `results/results.json` committed, nothing but your own name on the commits. |

Pass mark 70. The submission test (`tests/test_submission.py`) stays red until every part below is filled in.

---

## My results

- 26 identifiers classified, 7 flagged (PREDICTED_MODEL 1, UNVERSIONED 3, AMBIGUOUS_INTEGER 1, ENTRY_NAME_NOT_ACCESSION 1, SYMBOL_OR_UNKNOWN 1).
- BRCA1 in browser form: chr17:43,044,292-43,170,245, length 125,954 bp.
- c.181 change on the transcript strand: T>G (the genome change A>C, read on the minus strand).
- VEP MANE row ENST00000357654.9: missense_variant at residue 61. The first row (ENST00000900011.1) said downstream_gene_variant, impact MODIFIER.
- Claims well formed: 2 of 8 (rate 0.25). R1 and R4 broke most (2 claims each); R2, R3, R5 and R6 broke once each.
- Agent sentences SUPPORTED: 2 of 7 (S1 and S2), from AUDIT.md.

## Book exercises

- 6.2: NP_000537.3 is a curated, versioned RefSeq protein; ENST00000269305 is an Ensembl transcript with no version; rs1042522 is a dbSNP site with no allele; GSE12345 is a GEO series; Q9Y6K9 is a UniProt accession; XM_011524789.2 is a RefSeq predicted model. XM_011524789.2 should make me most cautious: it is a computed model, not a curated record, so it is not a valid reference for a variant. The unversioned ENST also needs care, because without the version the exact sequence is unknown.
- 7.4: BED chr1 999 1000 is chr1:1,000-1,000 in browser notation, one base (start + 1, end stays). BED chr1 999 999 covers no base at all: it is a zero-length interval, an insertion point between bases 999 and 1,000, so it has no browser range.
- 8.2: The VCF line 17 43,106,487 . A C is written on the plus strand. BRCA1 lies on the minus strand, so I take the complement of each base: A becomes T and C becomes G. On the transcript the change reads T>G, so the coding name is NM_007294.4:c.181T>G (p.Cys61Gly).
- 8.4: AF = 3 / 250,000 = 1.2e-5 and 3 / 2,000 = 1.5e-3, a 125-fold difference from the same count, which is why an AF must come with its AN. Absence from gnomAD is not proof of rarity because the site may have low or no coverage, the variant may have failed QC or been filtered, the population carrying it may not be sampled, or it may be written differently or on another build.
- 8.5: The sentence "rs799917 is benign (ClinVar) and absent from gnomAD; PolyPhen predicts it benign, so it is not pathogenic" has these defects. R2: rs799917 names a site with three possible changes, but no allele is given. R1: the ClinVar claim has no VCV version, review status or retrieval date, and ClinVar holds different assertions for the different alleles. R3: "absent from gnomAD" has no coverage check, and the book calls rs799917 a common variant with a gnomAD v4 page, so the claim looks wrong. R5: PolyPhen is a prediction, not a classification. Finally, "so it is not pathogenic" goes beyond the evidence. Rewrite: rs799917 G>A, NM_007294.4:c.2612C>T (p.Pro871Leu), is classified Benign in ClinVar (VCV number with version, review status, retrieved date); its gnomAD v4 allele frequency is AF with AN; PolyPhen predicts benign, which is supporting evidence only.

## Reflection

The first thing I would now check in any agent's variant report is whether each sentence traces back to a tool call the agent actually made, and to the right row of that call. In this run the agent quoted MODIFIER from the first VEP row instead of the MANE Select row, and cited ClinVar without ever querying it. I would also check that identifiers are curated and versioned, that every frequency comes with its AN, and that predictions are not presented as classifications. These checks are quick, and they caught five of the seven sentences here.

## Time spent

3 h (setup 0.5, code 1.5, audit and README 1)