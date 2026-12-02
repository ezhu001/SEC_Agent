"""Benchmark input integrity, separate from financial answer correctness."""
import hashlib
from pathlib import Path


def reference_issue(case):
    if case.scoring_version != "2":
        return None
    expected = case.reference.get("identity_source_sha256")
    if not expected:
        return "Version-2 reference has no reviewed source hash"
    if expected != case.source_hash:
        return "Case source hash differs from the independently reviewed reference hash"
    return None


def check_input(case, hashes=None):
    """Read only. Never normalize files, change references, or invoke a model."""
    path = Path(case.source)
    reasons = []
    issue = reference_issue(case)
    if issue:
        reasons.append(issue)
    try:
        key = str(path.resolve())
        if hashes is not None and key in hashes:
            actual = hashes[key]
        else:
            actual = hashlib.sha256(path.read_bytes()).hexdigest()
            if hashes is not None:
                hashes[key] = actual
        if actual != case.source_hash:
            reasons.append("Local file bytes differ from the frozen case source hash")
    except OSError as exc:
        actual = None
        reasons.append(f"Source file unavailable: {type(exc).__name__}")
    return {"case_id": case.case_id, "valid": not reasons, "source": str(path),
            "expected_source_sha256": case.source_hash,
            "reference_source_sha256": case.reference.get("identity_source_sha256"),
            "actual_source_sha256": actual, "reasons": reasons}


def preflight(cases):
    hashes = {}
    return [check_input(case, hashes) for case in cases]
