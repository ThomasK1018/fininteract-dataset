# FinInteract dataset card

FinInteract evaluates clarification and intent integration in ambiguous financial question answering. Each constructed question has a default interpretation and a hidden intended interpretation, with paired answers and short evidence excerpts. The intended interpretation is a controlled evaluation target, not an observed user's preference.

## Versions and statistics

| Property | v1.0: paper evaluation snapshot | v1.1: corrected release |
| --- | ---: | ---: |
| Records | 173 | 172 |
| English / Chinese | 53 / 120 | 52 / 120 |
| Primary entity scope | 94 | 94 |
| Primary metric definition | 63 | 63 |
| Primary recognition policy | 9 | 8 |
| Primary temporal scope | 7 | 7 |
| Primary filing vintage | 0 | 0 |
| EDGAR / EDGAR recognition | 43 / 7 | 43 / 6 |
| CNINFO via AKShare / DocFinQA | 120 / 3 | 120 / 3 |

Use v1.0 to reproduce the paper's evaluation population. Use v1.1 for new evaluations and identify the version when reporting results. v1.1 removes only `fininteract_0172`, rejected in human adjudication; every retained record is unchanged. Recompute scores on the 172 records rather than relabeling v1.0 scores. See the changelog for the rejection rationale.

The frozen population has 128 single-axis and 45 two-axis instances. It contains 60 distinct nonempty company labels; three DocFinQA-derived records have empty company labels. This is not a count of normalized companies. There are 170 dated records from 2022 (40), 2023 (53), 2024 (58), and 2025 (19); the three undated DocFinQA records include older financial periods.

These files are evaluation sets. They do not define disjoint train, development, and test splits. The research repository's training experiments use additional protocols and artifacts; do not treat the two release versions as separate training and test sets.

## Construction and quality checks

The construction pipeline uses a GPT-5 constructor, 14 checks, and an adversarial verifier with five GPT-5-mini and five GPT-5 trials per record. Stored QC objects record construction acceptance and verifier counts, not a complete per-rule audit trail. Frozen verifier counts total 6 successes in 1,730 trials (0.347%). This is a construction diagnostic, not a guarantee of valid ambiguity or evidence that interaction alone causes evaluation gains.

A human validation sample subsequently identified one consensus-rejected record, which v1.1 removes. The legacy quarantine file in the research repository contains that one record. The corrected release does not imply that every retained item has been independently adjudicated.

## Schema

Files are UTF-8 JSON Lines: one object per line, with no outer array. `instance_id` is unique within each version; `passage_id` can repeat.

| Field | Type and meaning |
| --- | --- |
| `instance_id`, `passage_id` | Strings identifying the example and its source passage |
| `language` | `en` or `zh` |
| `source` | `edgar`, `edgar_recognition`, `cninfo_akshare`, or `docfinqa` |
| `ticker`, `company`, `filing_type`, `filing_date` | Source metadata strings; some values are empty |
| `question` | Initially visible ambiguous question |
| `context` | Hidden intended-interpretation context for the user simulator or an explicitly labeled oracle condition |
| `answer`, `default_answer` | String-valued intended and default answers; may include units or explanatory text |
| `intended_evidence_span`, `default_evidence_span` | Evidence excerpt strings; not a full retrieval corpus |
| `intended_interpretation`, `default_interpretation` | Objects with string fields `entity`, `period`, `metric`, and `basis` |
| `shared_attributes`, `distinctive_attributes` | Lists of attribute-name strings |
| `axes`, `n_axes` | List of ambiguity categories and its integer length; the first category is used for primary-category counts |
| `h0` | Nonnegative numeric entropy estimate used by the benchmark |
| `qc` | Construction metadata; `accepted`, `n_verifier_total`, and either `n_verifier_correct` or `n_verifier_votes` |

## Evaluation inputs and leakage prevention

Start the agent with `question`. Do not expose `context`, gold answers, intended interpretation, or answer-bearing annotations as ordinary agent input. Clarification replies should follow the paper's simulator protocol. Label any condition that deliberately reveals hidden information as an oracle condition.

The standalone dataset release contains benchmark records and short evidence excerpts, not the full source-passage pool or evaluation programs. Retrieval-based evaluation uses the research repository's `data/sources/passages.jsonl` and requires `--passage-file` when calling `scripts/evaluate.py`. Never substitute hidden `context` for a missing retrieval passage.

The checked source pool has a nonempty entry for every benchmark `passage_id`. This is an availability check: not every stored excerpt is an exact substring of the corresponding passage, so this check does not establish evidence alignment or factual correctness for every record.

## Intended use and limitations

- Intended use: research on financial question ambiguity, clarification, and integration of user intent. The records are not financial advice.
- Entity scope and metric definition dominate. Recognition policy and temporal scope have small samples; filing vintage has no examples despite being part of the taxonomy.
- All 120 Chinese records come from CNINFO via AKShare, and 119 Chinese questions mention net profit. Language comparisons also reflect source, filing-regime, and topic differences.
- Questions were selected or constructed to be ambiguous. The dataset alone does not test when clarification is unnecessary.
- Public filings and some older periods may have appeared in model training data. No contamination-free guarantee is made.
- Automated release checks cover hashes, schema, counts, and version consistency. Pattern scans for credentials, local paths, and email addresses are not a comprehensive personal-information or offensive-content audit.

## Attribution, terms, and contact

Original benchmark records, annotations, and metadata are licensed under CC BY 4.0; see `LICENSE.txt`. Quoted filings and third-party materials retain their own rights and terms. See `THIRD_PARTY_NOTICES.md`, including the unresolved scope of CNINFO/issuer redistribution permissions. Do not interpret the benchmark license as a license to all upstream source material.

Authors: Xinyu Wang, Tung Sum Thomas Kwok, Zhenghan Tai, and Guang Cheng. Correspondence: guangcheng@ucla.edu. Use `CITATION.bib` and state the dataset version in your work. Report suspected errors with an instance ID and supporting source evidence through the dataset repository's issue tracker.
