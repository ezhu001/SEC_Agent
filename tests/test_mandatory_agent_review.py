from pathlib import Path

from evaluation.review_double import review_response
from financial_filing_agent.agents.verification_contract import build_contract, CHECK_FIELDS
from financial_filing_agent.agents.verifier import verify
from financial_filing_agent.agents.corrector import correct


def payload():
    return {"required_component": "revenue", "formula_id": "revenue_growth", "required_periods": ["FY2025"],
            "filing_hash": "filing", "expected_statement": "operations",
            "deterministic_concept_assessment": {"status": "PASS"},
            "scope_assessment": {"status": "ESTABLISHED", "reason": "Source heading"},
            "proposed_evidence": {"evidence_id": "row", "label": "Total net sales", "statement": "operations",
                "nearby_context": "CONSOLIDATED STATEMENTS OF OPERATIONS",
                "facts": [{"period": "FY2025", "value": 110, "unit": "currency", "currency": "USD"}]}}


def test_all_checks_remain_open_despite_positive_python_assessments():
    c = build_contract(payload())
    assert set(c["open_checks"]) == set(CHECK_FIELDS)
    assert not c["resolved_by_python"]
    assert len(c["deterministic_reference"]) == 6


def test_verifier_calls_model_and_can_disagree_with_python():
    class Decoder:
        calls = []
        def complete(self, role, system, request, schema):
            self.calls.append({"role": role})
            response = review_response(request, {"reason": "Independent review"})
            check = next(c for c in response["checks"] if c["check"] == "concept_match")
            check.update(status="FAIL", reason_code="contradiction", reason="Concept not supported")
            return schema.model_validate(response)
    d = Decoder()
    result = verify(d, payload())
    assert [c["role"] for c in d.calls] == ["verifier"]
    assert result.verdict == "FAIL"


def test_corrector_can_decline_even_a_deterministically_supported_candidate():
    class Decoder:
        def complete(self, role, system, request, schema):
            assert role == "corrector"
            return schema.model_validate({"decision": "NO_VALID_EVIDENCE", "evidence_id": None,
                "confidence": 0.8, "reason": "Independent concept disagreement",
                "candidate_reviews": {"row": {"assessment": "different_concept", "source_detail": "Different label"}}})
    result = correct(Decoder(), {"available_candidates": [{"evidence_id": "row", "assessment": {
        "concept_status": "PASS", "scope_status": "ESTABLISHED"}}], "expansion_allowed": False})
    assert result.decision == "NO_VALID_EVIDENCE"


def test_corrector_is_called_for_empty_candidate_set():
    class Decoder:
        called = False
        def complete(self, role, system, request, schema):
            self.called = True
            return schema.model_validate({"decision": "NO_VALID_EVIDENCE", "evidence_id": None,
                "confidence": 1, "reason": "No supplied candidates", "candidate_reviews": {}})
    d = Decoder()
    assert correct(d, {"available_candidates": [], "expansion_allowed": False}).decision == "NO_VALID_EVIDENCE"
    assert d.called


def test_unique_candidate_still_invokes_corrector_in_pipeline(tmp_path):
    from evaluation.doubles import ScriptedDecoder, DemoRetriever
    from financial_filing_agent.config.settings import Settings
    from financial_filing_agent.services.pipeline import Pipeline
    decoder = ScriptedDecoder("recovery")
    source = str((Path(__file__).resolve().parents[1]/"evaluation/fixtures/demo.html").resolve())
    result = Pipeline(Settings(artifact_dir=tmp_path), decoder, DemoRetriever("recovery")).run(
        "", source, ["FY2025", "FY2024"], formula_id="revenue_growth")
    assert result["final_status"] == "SUCCESS", result["errors"]
    roles = [c["role"] for c in decoder.calls]
    assert roles == ["verifier", "corrector", "verifier"]
    assert result["correction_results"]["revenue"][0]["method"] == "qwen"
