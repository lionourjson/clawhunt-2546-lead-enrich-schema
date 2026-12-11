"""生成 15 条虚构企业信息补全少样本与回归测试集。"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "evals" / "sai" / "lead_enrich_cases.json"

INDUSTRY_DICT = ["IND-MFG-01", "IND-AI-02", "IND-NEW-03", "IND-MED-04", "IND-LOG-05"]
TAG_DICT = ["智能制造", "工业互联网", "新能源", "跨境出海", "专精特新", "供应链协同", "医疗器械", "数字孪生"]

SPECS = [
    ("C01", "示例科技有限公司（虚构）", "IND-MFG-01", "专注精密数控机床与工业自动化产线研发交付。", "成长期", "200-499人", 2016, "苏州", ["智能制造", "专精特新"]),
    ("C02", "星云数科（虚构）", "IND-AI-02", "面向园区与制造企业提供工业视觉质检与数据中台软件。", "B轮", "100-199人", 2019, "上海", ["工业互联网", "数字孪生"]),
    ("C03", "远航智造（虚构）", "IND-MFG-01", "提供新能源汽车电池托盘自动化焊接与装配装备。", "成熟期", "500-999人", 2014, "无锡", ["智能制造", "新能源", "供应链协同"]),
    ("C04", "晨曦咨询（虚构）", "IND-AI-02", "为科技企业提供数字化转型规划与流程落地咨询。", "成长期", "50-99人", 2018, "杭州", ["工业互联网"]),
    ("C05", "青松医疗（虚构）", "IND-MED-04", "研发微创手术影像导航设备与配套一次性耗材。", "A轮", "100-199人", 2020, "南京", ["医疗器械", "专精特新"]),
    ("C06", "天枢能源（虚构）", "IND-NEW-03", "从事工商业分布式储能变流器及微电网调度系统研发。", "B轮", "200-499人", 2017, "合肥", ["新能源", "供应链协同"]),
    ("C07", "明德物流（虚构）", "IND-LOG-05", "提供华东区域精密仪器冷链仓储与干线托管运输服务。", "成熟期", "500-999人", 2012, "宁波", ["供应链协同"]),
    ("C08", "启航跨境（虚构）", "IND-LOG-05", "服务制造企业出海的海外仓分拨与合规清关一体化服务。", "成长期", "100-199人", 2018, "深圳", ["跨境出海", "供应链协同"]),
    ("C09", "海纳软件（虚构）", "IND-AI-02", "提供多租户企业协同知识库与工作流引擎标准产品。", "A轮", "50-99人", 2021, "北京", ["工业互联网", "数字孪生"]),
    ("C10", "蓝海智控（虚构）", "IND-MFG-01", "生产工业级伺服驱动器与运动控制核心板卡。", "成长期", "200-499人", 2015, "常州", ["智能制造", "专精特新"]),
    ("C11", "绿洲新材（虚构）", "IND-NEW-03", "研发固态电池高安全复合隔膜及涂覆工艺材料。", "天使轮", "20-49人", 2022, "常熟", ["新能源"]),
    ("C12", "瑞康生物（虚构）", "IND-MED-04", "专注体外诊断试剂盒及便携式核酸检测终端。", "B轮", "100-199人", 2019, "武汉", ["医疗器械"]),
    ("C13", "云起算力（虚构）", "IND-AI-02", "建设工业边缘推理一体机与异构算力调度平台。", "A轮", "50-99人", 2020, "成都", ["工业互联网", "专精特新"]),
    ("C14", "宏图装备（虚构）", "IND-MFG-01", "制造高端半导体封装测试自动化分选设备。", "C轮", "500-999人", 2013, "上海", ["智能制造", "专精特新"]),
    ("C15", "嘉和冷链（虚构）", "IND-LOG-05", "提供长三角医药冷链干线配送及温湿度溯源监测。", "成长期", "100-199人", 2017, "杭州", ["供应链协同", "医疗器械"]),
]


def main() -> None:
    cases = []
    for idx, (cid, name, ind, biz, stage, emp, yr, city, tags) in enumerate(SPECS, start=1):
        doc1 = f"DOC-{idx:02d}-1"
        doc2 = f"DOC-{idx:02d}-2"
        has_conflict = idx % 5 == 0
        emp_doc2 = "200-499人" if has_conflict else emp
        conflicts = (
            [
                {
                    "field_key": "employee_range",
                    "candidates": [
                        {"source_ref": doc1, "value": emp},
                        {"source_ref": doc2, "value": emp_doc2},
                    ],
                }
            ]
            if has_conflict
            else []
        )

        cases.append(
            {
                "case_id": cid,
                "lead_input": {
                    "company_name": name,
                    "website": f"https://example-{cid.lower()}.invalid",
                    "source_channel": "referral",
                    "sales_note": "客户对产业资源对接有明确意向（已脱敏）",
                },
                "industry_dict": INDUSTRY_DICT,
                "tag_dict": TAG_DICT,
                "source_docs": [
                    {
                        "doc_id": doc1,
                        "source": "官网公开介绍",
                        "content": f"{name}成立于{yr}年，总部位于{city}，所属行业{ind}，{biz} 当前规模{emp}。",
                    },
                    {
                        "doc_id": doc2,
                        "source": "公开招采与园区年报",
                        "content": f"{name}处于{stage}阶段，核心标签涵盖{'、'.join(tags)}，官网展示规模为{emp_doc2}。",
                    },
                ],
                "expected_output": {
                    "fields": [
                        {"field_key": "industry_code", "value": ind, "source_refs": [doc1], "confidence": 0.95, "note": "来自官网行业描述"},
                        {"field_key": "main_business", "value": biz, "source_refs": [doc1], "confidence": 0.92, "note": "不超过80字主营概括"},
                        {"field_key": "company_stage", "value": stage, "source_refs": [doc2], "confidence": 0.88, "note": "来自园区公开信息"},
                        {"field_key": "employee_range", "value": emp, "source_refs": [doc1], "confidence": 0.85, "note": "官网公开人数区间"},
                        {"field_key": "founded_year", "value": yr, "source_refs": [doc1], "confidence": 0.96, "note": "公开成立年份"},
                        {"field_key": "city", "value": city, "source_refs": [doc1], "confidence": 0.96, "note": "公开总部城市"},
                        {"field_key": "tags", "value": tags, "source_refs": [doc2], "confidence": 0.90, "note": "匹配S2-TAX标签字典"},
                    ],
                    "conflicts": conflicts,
                    "not_found": ["products", "website"],
                },
            }
        )

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(cases, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Generated {len(cases)} fictional lead_enrich cases -> {OUT_PATH}")


if __name__ == "__main__":
    main()
