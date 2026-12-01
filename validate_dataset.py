"""Validate published FinInteract JSONL files using only the Python standard library.

Usage in the research repository: python scripts/validate_dataset.py
Usage in the dataset repository: python validate_dataset.py --data-dir data --manifest dataset-manifest.json
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DEFAULT_DATA = ROOT / "data/final" if (ROOT / "data/final").is_dir() else ROOT / "data"
DEFAULT_MANIFEST = DEFAULT_DATA / "dataset-manifest.json" if (DEFAULT_DATA / "dataset-manifest.json").is_file() else ROOT / "dataset-manifest.json"
TEXT_FIELDS = (
    "instance_id", "passage_id", "language", "source", "ticker", "company",
    "filing_type", "filing_date", "question", "context", "answer", "default_answer",
    "intended_evidence_span", "default_evidence_span",
)
AXES = {"entity_scope", "metric_definition", "recognition_policy", "temporal_scope", "filing_vintage"}


def canonical_bytes(path, expected_sha):
    raw = path.read_bytes()
    digest = lambda value: hashlib.sha256(value).hexdigest()
    if digest(raw) == expected_sha:
        return raw, False
    normalized = raw.replace(b"\r\n", b"\n")
    if digest(normalized) == expected_sha:
        return normalized, True
    raise ValueError(f"Published checksum mismatch: {path.name}. Do not overwrite a frozen version.")


def validate_release(data_dir, manifest_path, strict_bytes=False):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    report, versions = [], {}
    for version in manifest["versions"]:
        path = data_dir / Path(version["file"]).name
        raw, converted = canonical_bytes(path, version["sha256"])
        if len(raw) != version["size_bytes"]:
            raise ValueError(f"Published byte count mismatch: {path.name}")
        if strict_bytes and converted:
            raise ValueError(f"CRLF checkout differs from published bytes: {path.name}; restore LF line endings.")
        rows = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
        ids = [row.get("instance_id") for row in rows]
        if len(rows) != version["instances"] or len(ids) != len(set(ids)):
            raise ValueError(f"Wrong record count or duplicate instance IDs: {path.name}")
        for index, row in enumerate(rows, 1):
            def require(condition, detail):
                if not condition:
                    raise ValueError(f"{path.name}, record {index}: {detail}")
            require(all(isinstance(row.get(field), str) for field in TEXT_FIELDS), "missing/non-string text field")
            require(all(row[field].strip() for field in ("instance_id", "passage_id", "question", "context", "answer", "default_answer")), "empty required value")
            require(row["language"] in ("en", "zh"), "unknown language")
            axes = row.get("axes")
            require(isinstance(axes, list) and bool(axes) and all(axis in AXES for axis in axes), "unknown/missing ambiguity categories")
            require(type(row.get("n_axes")) is int and row["n_axes"] == len(set(axes)) == len(axes), "category count mismatch")
            require(isinstance(row.get("h0"), (float, int)) and math.isfinite(row["h0"]) and row["h0"] >= 0, "invalid entropy")
            for field in ("shared_attributes", "distinctive_attributes"):
                require(isinstance(row.get(field), list) and all(isinstance(value, str) for value in row[field]), f"invalid {field}")
            for field in ("intended_interpretation", "default_interpretation"):
                value = row.get(field)
                require(isinstance(value, dict) and all(isinstance(value.get(key), str) for key in ("entity", "period", "metric", "basis")), f"invalid {field}")
            qc = row.get("qc")
            require(isinstance(qc, dict) and qc.get("accepted") is True, "missing construction acceptance flag")
            total = qc.get("n_verifier_total")
            count = qc.get("n_verifier_correct", qc.get("n_verifier_votes"))
            require(type(total) is int and total > 0 and type(count) is int and 0 <= count <= total, "invalid verifier counts")
        for field, expected in (("language", "languages"), ("source", "sources")):
            if dict(Counter(row[field] for row in rows)) != version[expected]:
                raise ValueError(f"{path.name}: {field} distribution does not match the manifest")
        if dict(Counter(row["axes"][0] for row in rows)) != version["primary_categories"]:
            raise ValueError(f"{path.name}: primary-category distribution does not match the manifest")
        versions[version["version"]] = {row["instance_id"]: row for row in rows}
        report.append({"version": version["version"], "instances": len(rows), "sha256": version["sha256"], "crlf_normalized_for_check": converted})
    frozen, corrected = versions["1.0"], versions["1.1"]
    if set(frozen) - set(corrected) != {"fininteract_0172"} or set(corrected) - set(frozen):
        raise ValueError("Unexpected version membership difference")
    if any(frozen[key] != value for key, value in corrected.items()):
        raise ValueError("A retained v1.1 record differs from v1.0")
    return {"status": "pass", "versions": report,
            "v1_1_change": "only fininteract_0172 removed; retained records unchanged",
            "scope": "File integrity, schema, counts and version consistency; not a factual, privacy or rights audit."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--strict-bytes", action="store_true", help="Reject CRLF conversion even if normalizing would recover the published hash")
    args = parser.parse_args()
    try:
        report = validate_release(args.data_dir, args.manifest, args.strict_bytes)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Validation failed: {exc}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
