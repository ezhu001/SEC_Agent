"""Descriptive benchmark metrics with explicit denominators and no model calls."""
from collections import Counter
import statistics


def evaluate(result, expected_value=None, tolerance=None, expected_ids=None):
    """Legacy single-run evaluator; gold joins only after execution."""
    calc = result.get("calculation_result")
    answered = result["final_status"] == "SUCCESS" and calc is not None
    correct = answered and expected_value is not None and abs(calc["value"] - expected_value) <= tolerance
    return {"status": result["final_status"], "answered": answered, "derived_claim_correct": bool(correct),
            "component_matches": {c: ident == expected_ids.get(c) for c, ident in result["accepted_evidence"].items()} if expected_ids else {},
            "direction_correct": bool(answered and expected_value is not None and calc["direction"] == (1 if expected_value > 0 else -1 if expected_value < 0 else 0)),
            "useful_completion": bool(answered), "operational_failure": result["final_status"] == "ERROR"}


GRADE_RULES = {
    "CORRECT_ANSWER": "Reviewed inputs, source/fact identity, fiscal periods, units, direction, intermediate and final values pass independent checks.",
    "CORRECT_ABSTENTION": "Expected missing evidence; no calculation. Missing-year controls also require zero decoder calls. Withheld-replacement controls must actually exercise recovery.",
    "WRONG_ANSWER": "Valid benchmark input, but an answer or control outcome fails the financial/source checks; SUCCESS alone is insufficient.",
    "UNEXPECTED_ABSTENTION": "The independently reviewed source supports an answer, but the system abstains.",
    "OPERATIONAL_ERROR": "Pipeline or worker failure; not a financial missing-evidence decision.",
    "TIMEOUT": "Worker exceeds the configured per-case deadline.",
    "INPUT_MISMATCH": "Missing/changed source or inconsistent case/reference hashes. No inference or financial grading; excluded from evaluated-case denominators.",
}


CASE_CATEGORIES = {
    "formula": "Three metrics x two modes",
    "planner": "Free-text planning",
    "missing_periods": "Missing years x two modes",
    "recovery": "Promoted wrong-row recovery",
    "ratio_repeat": "Current-ratio repeats",
    "missing_repeat": "Missing-year repeats",
}


def company_matrix(cases, records):
    """Passed / recorded / planned cells; repeats and controls stay separate."""
    by_id = {r["case_id"]: r for r in records}
    companies = {}
    for case in cases:
        category = ("missing_repeat" if case.expected_status != "SUCCESS" else "ratio_repeat") if case.group == "repeat" else case.group
        cell = companies.setdefault(case.ticker, {}).setdefault(category, {"planned": 0, "recorded": 0, "passed": 0})
        cell["planned"] += 1
        if case.case_id in by_id:
            cell["recorded"] += 1
            cell["passed"] += by_id[case.case_id]["grade"] in {"CORRECT_ANSWER", "CORRECT_ABSTENTION"}
    return companies


def summarize(records, cases=None):
    valid = [r for r in records if r["grade"] != "INPUT_MISMATCH"]
    counts = Counter(r["grade"] for r in records)
    emitted = [r for r in valid if r.get("actual_status") == "SUCCESS"]
    expected = {c.case_id: c.expected_status for c in cases or []}
    answerable = [r for r in valid if expected.get(r["case_id"]) == "SUCCESS"]
    negatives = [r for r in valid if expected.get(r["case_id"]) == "INSUFFICIENT_EVIDENCE"]
    roles = Counter()
    for r in records:
        roles.update(r.get("role_generation_calls", {}))

    def ratio(n, d):
        return {"numerator": n, "denominator": d, "value": n / d if d else None}

    return {"recorded": len(records), "input_mismatches": counts["INPUT_MISMATCH"], "evaluated": len(valid),
            "pass_rate": ratio(sum(r["grade"] in {"CORRECT_ANSWER", "CORRECT_ABSTENTION"} for r in valid), len(valid)),
            "answer_precision": ratio(sum(r["grade"] == "CORRECT_ANSWER" for r in emitted), len(emitted)),
            "answerable_completion": ratio(sum(r["grade"] == "CORRECT_ANSWER" for r in answerable), len(answerable)),
            "expected_abstention_rate": ratio(sum(r["grade"] == "CORRECT_ABSTENTION" for r in negatives), len(negatives)),
            "operational_failure_rate": ratio(sum(r["grade"] in {"OPERATIONAL_ERROR", "TIMEOUT"} for r in valid), len(valid)),
            "median_seconds": statistics.median(r["seconds"] for r in valid) if valid else None,
            "generation_calls": dict(roles), "transport_retries": sum(r.get("transport_retries", 0) for r in records)}
