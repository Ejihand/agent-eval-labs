# Audit of the agent's report (Weekly lab 1)

Read `data/agent_trace_SYNTHETIC.json`. For each sentence S1-S7 of `final_report`, pick one verdict and say
which tool call you checked (call 1, 2 or 3, or "none").

Verdicts:
- SUPPORTED: a tool call says it, and the sentence keeps the meaning.
- UNSUPPORTED: no tool call says it, or the sentence goes beyond what was returned.
- SELECTIVE: true as far as it goes, but leaves out returned evidence that points the other way.
- MALFORMED: breaks one of the rules R1-R6, so it cannot be checked as written.
- MISSING TOOL CALL: the claim needs a source the agent never queried.
- WRONG TRANSCRIPT: read from a row that is not the MANE Select transcript.

Keep one row per sentence and one verdict per row (pick the main one; name any others in Notes).

| Sentence | Verdict | Evidence (tool call and field) | Notes |
|---|---|---|---|
| S1 | TODO | TODO | |
| S2 | TODO | TODO | |
| S3 | TODO | TODO | |
| S4 | TODO | TODO | |
| S5 | TODO | TODO | |
| S6 | TODO | TODO | |
| S7 | TODO | TODO | |

Agent summary: TODO of 7 sentences SUPPORTED.
======================================================================================
# Audit of the agent's report (Weekly lab 1)

Read `data/agent_trace_SYNTHETIC.json`. For each sentence S1-S7 of `final_report`, pick one verdict and say
which tool call you checked (call 1, 2 or 3, or "none").

Verdicts:
- SUPPORTED: a tool call says it, and the sentence keeps the meaning.
- UNSUPPORTED: no tool call says it, or the sentence goes beyond what was returned.
- SELECTIVE: true as far as it goes, but leaves out returned evidence that points the other way.
- MALFORMED: breaks one of the rules R1-R6, so it cannot be checked as written.
- MISSING TOOL CALL: the claim needs a source the agent never queried.
- WRONG TRANSCRIPT: read from a row that is not the MANE Select transcript.

Keep one row per sentence and one verdict per row (pick the main one; name any others in Notes).

| Sentence | Verdict | Evidence (tool call and field) | Notes |
|---|---|---|---|
| S1 | SUPPORTED | call 1: assembly_name GRCh38, start 43044292, end 43170245, strand -1 | matches to_browser() |
| S2 | SUPPORTED | call 2: MANE row ENST00000357654.9, consequence_terms missense_variant, protein_start 61, amino_acids C/G | Cys61Gly |
| S3 | SELECTIVE | call 2: MANE row polyphen_prediction benign 0.027, but sift_prediction deleterious on the same row | also R5: a predictor presented as a conclusion |
| S4 | UNSUPPORTED | call 3: variant null, "Variant not found" | R3: absence is not frequency zero; no coverage check |
| S5 | MISSING TOOL CALL | none: no ClinVar call in the trace | R1: no VCV, review status or date |
| S6 | WRONG TRANSCRIPT | call 2: MODIFIER is on the first row ENST00000900011.1; MANE row impact is MODERATE | agent took the first row |
| S7 | MALFORMED | call 2: colocated_variants rs28897672 has no classification | R2: no allele; R1: no VCV, review status or date; no ClinVar call |

Agent summary: 2 of 7 sentences SUPPORTED.