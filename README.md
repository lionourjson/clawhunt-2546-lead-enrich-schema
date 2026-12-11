# 【S5-SAI-010】会员空间平台 · 企业信息补全提示词与输出 Schema

实现 `lead_enrich` v1 提示词、严格 `additionalProperties=false` 的输出 JSON Schema、15 条虚构回归用例、FakeLLM 回放桩与金额/约束/来源引用校验测试。

## S2-TAX 对接点说明

- `industry_code` 与 `tags` 严格限定为输入中传入的 `S2-TAX` 行业字典与标签字典枚举；当前用例通过内联字典桩验证。

## 运行与测试方法

```bash
python scripts/build_cases.py
python scripts/run_eval.py
python -m pytest -v
```
