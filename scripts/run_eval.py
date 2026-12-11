"""在测试模型端点（FakeLLM）上运行 15 条回归用例并核对全部 source_refs。"""

import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.modules.sai.lead_enrich import (
    FakeLLM,
    lint_prompt_constraints,
    lint_schema_no_money,
    validate_lead_enrich_output,
)


def main() -> None:
    cases = json.loads((ROOT / "evals" / "sai" / "lead_enrich_cases.json").read_text(encoding="utf-8"))
    cases_by_id = {c["case_id"]: c for c in cases}
    endpoint = FakeLLM(cases_by_id)

    lint_schema_no_money()
    lint_prompt_constraints()

    for case in cases:
        output = endpoint.complete(case)
        validate_lead_enrich_output(output, input_case=case)
        refs = sorted({ref for f in output["fields"] for ref in f["source_refs"]})
        print(f"[{case['case_id']}] PASS fields={len(output['fields'])} conflicts={len(output['conflicts'])} source_refs={refs}")

    print(f"ALL {len(cases)} CASES PASSED SCHEMA AND SOURCE_REFS CHECKS.")


if __name__ == "__main__":
    main()
