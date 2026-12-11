"""lead_enrich Schema 校验、Lint 规则与 FakeLLM/测试模型端点实现。"""

import json
from pathlib import Path
import re
from typing import Any

import jsonschema

ROOT = Path(__file__).resolve().parent.parent.parent.parent
SCHEMA_PATH = ROOT / "schemas" / "sai" / "lead_enrich.v1.json"
PROMPT_PATH = ROOT / "prompts" / "sai" / "lead_enrich" / "v1.md"

FORBIDDEN_MONEY_KEYS = re.compile(r"(amount|price|fee|money|capital|revenue|valuation|fen|yuan|金额|报价|资本|融资)", re.I)


def load_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_lead_enrich_output(payload: dict[str, Any], *, input_case: dict[str, Any] | None = None) -> None:
    """使用 lead_enrich.v1.json 校验输出结构，并按需校验来源编号、字典与长度规则。"""
    schema = load_schema()
    jsonschema.validate(instance=payload, schema=schema)

    if input_case is not None:
        valid_doc_ids = {doc["doc_id"] for doc in input_case.get("source_docs", [])}
        industry_dict = set(input_case.get("industry_dict", []))
        tag_dict = set(input_case.get("tag_dict", []))

        for field in payload["fields"]:
            refs = field["source_refs"]
            if not set(refs).issubset(valid_doc_ids):
                raise ValueError(f"source_refs 存在无效编号：{refs} 不在 {sorted(valid_doc_ids)} 中")
            fk = field["field_key"]
            val = field["value"]
            if fk == "industry_code" and industry_dict and val not in industry_dict:
                raise ValueError(f"industry_code {val} 不在行业字典内")
            if fk == "main_business" and isinstance(val, str) and len(val) > 80:
                raise ValueError(f"main_business 超过 80 字：{len(val)}")
            if fk == "tags":
                if not isinstance(val, list) or len(val) > 5:
                    raise ValueError("tags 必须为不超过 5 个的数组")
                if tag_dict and not set(val).issubset(tag_dict):
                    raise ValueError(f"tags 存在字典外标签：{val}")


def lint_schema_no_money(schema: dict[str, Any] | None = None) -> list[str]:
    """检查 Schema 中不包含任何金额字段或金额关键字。"""
    target = schema or load_schema()
    raw = json.dumps(target, ensure_ascii=False)
    hits = FORBIDDEN_MONEY_KEYS.findall(raw)
    if hits:
        raise AssertionError(f"Schema 命中金额禁用词：{hits}")
    return []


def lint_prompt_constraints(prompt_text: str | None = None) -> list[str]:
    """检查提示词包含全部必须的约束声明。"""
    text = prompt_text or PROMPT_PATH.read_text(encoding="utf-8")
    required_clauses = [
        "not_found",
        "source_refs",
        "industry_code",
        "main_business",
        "80",
        "tags",
        "5",
        "不得输出任何联系人",
        "不得输出任何金额",
        "L1",
    ]
    missing = [c for c in required_clauses if c not in text]
    if missing:
        raise AssertionError(f"提示词缺少必要约束项：{missing}")
    return required_clauses


class FakeLLM:
    """可复用的 FakeLLM 回放桩，根据输入 case_id 返回对应期望输出。"""

    def __init__(self, cases_by_id: dict[str, dict[str, Any]]) -> None:
        self.cases_by_id = cases_by_id

    def complete(self, input_case: dict[str, Any]) -> dict[str, Any]:
        cid = input_case["case_id"]
        return json.loads(json.dumps(self.cases_by_id[cid]["expected_output"], ensure_ascii=False))
