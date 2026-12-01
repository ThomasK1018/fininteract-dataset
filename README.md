# FinInteract dataset

**FinInteract: Benchmarking Clarification and Intent Integration in Ambiguous Financial Question Answering**

Accepted to **Findings of ACL: EACL 2027**. Authors: Xinyu Wang, Tung Sum Thomas Kwok, Zhenghan Tai, and Guang Cheng.

[Project page and paper](https://thomask1018.github.io/fininteract-project/) | [Research code and source passages](https://github.com/ThomasK1018/fininteract) | [Dataset card](DATASET_CARD.md) | [Citation](CITATION.bib)

FinInteract is a bilingual benchmark for evaluating how agents clarify ambiguous financial questions and integrate the resulting intent. Each record pairs a question with default and intended interpretations, answers, and short evidence excerpts.

## Choose a version

| File | Records | English / Chinese | Use |
| --- | ---: | ---: | --- |
| [fininteract_v1.jsonl](data/fininteract_v1.jsonl) | 173 | 53 / 120 | Frozen evaluation population used in the paper |
| [fininteract_v1.1.jsonl](data/fininteract_v1.1.jsonl) | 172 | 52 / 120 | Corrected release for new evaluations |

v1.1 removes only `fininteract_0172` after human adjudication; all retained records are unchanged. Recompute scores for v1.1 and report the dataset version. Do not relabel the paper's v1.0 scores as v1.1 results. See [CHANGELOG.md](CHANGELOG.md).

## Load and validate

Clone this repository, or download its ZIP and extract it. From the repository directory, no third-party Python packages are needed:

```python
import json
from pathlib import Path

path = Path("data/fininteract_v1.1.jsonl")
with path.open(encoding="utf-8") as stream:
    records = [json.loads(line) for line in stream if line.strip()]
print(len(records))  # 172
print(records[0]["question"])
```

```bash
python validate_dataset.py --strict-bytes
```

The validator checks the published SHA-256 hashes, byte counts, schema, unique instance IDs, language/source/category counts, and the exact relationship between versions. It makes no model calls. [dataset-manifest.json](dataset-manifest.json) contains version metadata; [SHA256SUMS](SHA256SUMS) covers every distributed file except the checksum list itself. JSONL files use UTF-8 and LF line endings.

## Use in evaluations

These files are evaluation populations, not train/development/test splits. `question` is the initially visible input. `context`, gold answers, interpretations, and answer-bearing annotations must remain hidden from ordinary agent conditions. The simulator uses the hidden context to answer clarification questions according to the evaluation protocol.

This repository contains records and short excerpts. Retrieval-based experiments also require the source-passage pool and evaluation harness in the [research repository](https://github.com/ThomasK1018/fininteract). There, pass `--passage-file data/sources/passages.jsonl` to `scripts/evaluate.py`. A hidden context must never be substituted for a missing retrieval passage. Source availability and exact evidence alignment are different checks; see the dataset card for the current limits.

Entity scope and metric definition dominate the benchmark, and the Chinese subset mostly concerns net profit. Public-source contamination, sparse categories, and the use of constructed intent limit generalization. Read the [dataset card](DATASET_CARD.md) before interpreting results.

## Licenses and citation

- Original benchmark records, annotations, and metadata: [CC BY 4.0](LICENSE.txt).
- The validation script and its software documentation: [MIT](LICENSE_CODE.txt).
- Quoted filings and third-party materials retain their original rights and terms. [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) records sources and the unresolved scope of CNINFO/issuer redistribution permissions. CC BY 4.0 does not relicense upstream material.

Use [CITATION.bib](CITATION.bib) and specify v1.0 or v1.1. Final proceedings identifiers can be added when available. Report data errors with the instance ID and supporting evidence in [Issues](https://github.com/ThomasK1018/fininteract-dataset/issues). Correspondence: guangcheng@ucla.edu.
