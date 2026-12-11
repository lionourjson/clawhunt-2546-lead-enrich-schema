"""#2546 lead_enrich 提示词、JSON Schema 与 15 条回归用例测试。"""

import copy
import json
from pathlib import Path

import jsonschema
import pytest

from app.modules.sai.lead_enrich import (
    FakeLLM,
    lint_prompt_constraints,
    lint_schema_no_money,
    validate_lead_enrich_output,
)

ROOT = Path(__file__).resolve().parent.parent
CASES_PATH = ROOT / "evals" / "sai" / "lead_enrich_cases.json"


def test_15_cases_pass_schema_and_source_refs_under_fakellm():
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    assert len(cases) == 15
    llm = FakeLLM({c["case_id"]: c for c in cases})

    for case in cases:
        out = llm.complete(case)
        validate_lead_enrich_output(out, input_case=case)
        valid_ids = {d["doc_id"] for d in case["source_docs"]}
        for field in out["fields"]:
            assert set(field["source_refs"]).issubset(valid_ids)


def test_missing_source_refs_fails_schema_validation():
    cases = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    bad_output = copy.deepcopy(cases[0]["expected_output"])
    bad_output["fields"][0]["source_refs"] = []
    with pytest.raises(jsonschema.ValidationError):
        validate_lead_enrich_output(bad_output)


def test_schema_no_money_lint_and_prompt_constraints_lint():
    lint_schema_no_money()
    clauses = lint_prompt_constraints()
    assert len(clauses) >= 10
