"""
极简 EU AI Act 合规筛查原型（教育/演示用途，不构成法律意见）。
"""

from __future__ import annotations

import re
import streamlit as st

# --- 简化的规则引擎（与真实执法/分类流程不等同） ---

PROHIBITED_HINTS = (
    "社会信用",
    "社会评分",
    "实时远程生物识别",
    "公共场所",
    "情绪识别",
    "工作场所",
    "学校",
    "操纵",
    "利用弱点",
    "犯罪侧写",
    "仅基于个人特征推断犯罪",
)

HIGH_RISK_KEYWORDS = (
    "关键基础设施",
    "教育",
    "职业",
    "招聘",
    "执法",
    "移民",
    "庇护",
    "司法",
    "民主进程",
    "医疗",
    "医疗器械",
    "车辆",
    "铁路",
    "航空",
    "产品安全",
)

SENSITIVE_DATA = "敏感个人数据（如健康、生物特征、种族、政治观点等）"


def classify(
    purpose: str,
    data_type: str,
    high_risk_domain: bool,
) -> tuple[str, list[str], list[str]]:
    """
    返回: (风险等级标签, 理由列表, 合规要点列表)
    """
    purpose_lower = purpose.lower()
    reasons: list[str] = []
    compliance: list[str] = []

    # 1) 禁止性实践提示（仅关键词启发，需人工与律师复核）
    prohibited_hits: list[str] = []
    for hint in PROHIBITED_HINTS:
        if hint in purpose or hint.lower() in purpose_lower:
            prohibited_hits.append(hint)
    if prohibited_hits:
        for h in prohibited_hits[:8]:
            reasons.append(f"用途描述中出现可能与《AI 法案》第 5 条禁止性实践相关的关键词：「{h}」。")
        if len(prohibited_hits) > 8:
            reasons.append(f"…另有 {len(prohibited_hits) - 8} 条关键词匹配，已省略。")
        compliance = [
            "立即暂停相关功能设计，由法务与合规进行专项评估。",
            "对照法规正式文本（EU AI Act Art. 5）核实是否落入禁止情形。",
            "禁止性系统不得在欧盟投放市场或投入使用。",
        ]
        return "不可接受风险（需紧急复核）", reasons, compliance

    # 2) 高风险：用户勾选或文本命中 Annex III 典型场景
    annex_hit = [kw for kw in HIGH_RISK_KEYWORDS if kw in purpose]
    if high_risk_domain:
        reasons.append("您声明该产品用于《AI 法案》Annex III 典型高风险领域或同类场景。")
    if annex_hit:
        reasons.append("用途描述与高风险用途关键词匹配：" + "、".join(annex_hit[:6]) + ("…" if len(annex_hit) > 6 else ""))
    if data_type == SENSITIVE_DATA:
        reasons.append("处理敏感类个人数据通常会显著提高合规与数据保护要求（需结合 GDPR）。")

    if high_risk_domain or len(annex_hit) >= 1:
        compliance = [
            "履行高风险 AI 系统义务（质量管理体系、技术文档、日志、人工监督等，见法规相关章节）。",
            "投放市场前完成符合性评估（Conformity assessment），必要时通知公告机构。",
            "在欧盟数据库进行登记（高风险系统登记义务）。",
            "建立上市后监测与严重事件报告机制。",
            "同步核对 GDPR：法律依据、数据主体权利、DPIA 等。",
        ]
        return "高风险（推定）", reasons, compliance

    # 3) 有限风险：与自然人交互且可能需透明度（极简：有交互意图即提示）
    if re.search(r"(聊天|对话|客服|用户|自然人|生成|deepfake|深度伪造)", purpose):
        reasons.append("可能与自然人直接交互或涉及生成式内容，或需考虑透明度义务（视具体形态而定）。")
        compliance = [
            "确保用户知悉其正在与 AI 系统交互（如适用）。",
            "对 AI 生成内容提供清晰、可理解、机器可读的披露（如适用）。",
            "保留内部记录以便说明如何满足透明度要求。",
        ]
        return "有限风险（示意）", reasons, compliance

    # 4) 默认：最小风险 + 通用提醒
    reasons.append("根据当前输入，未触发原型中的高风险或禁止性关键词规则。")
    compliance = [
        "仍建议完成基本的产品风险自评并文档化。",
        "若系统后续能力或用途扩展，应重新评估分类。",
        "关注《AI 法案》对通用目的人工智能（GPAI）提供者的义务是否适用。",
    ]
    return "最小风险（示意）", reasons, compliance


def main() -> None:
    st.set_page_config(page_title="EU AI Act 合规筛查原型", layout="wide")
    st.title("EU AI Act 合规筛查（原型）")
    st.caption("演示用途：规则极度简化，不能替代律师或公告机构意见。")

    with st.form("product_form"):
        st.subheader("产品信息")
        purpose = st.text_area(
            "产品用途（请简要描述）",
            placeholder="例如：面向医院放射科的影像辅助诊断软件…",
            height=120,
        )
        data_type = st.selectbox(
            "主要处理的数据类型",
            [
                "无个人数据 / 匿名化统计数据",
                "一般个人数据（姓名、联系方式等）",
                SENSITIVE_DATA,
            ],
        )
        high_risk = st.checkbox(
            "是否用于《AI 法案》Annex III 所列典型高风险领域（如医疗、执法、招聘、关键基础设施等）",
            value=False,
        )
        submitted = st.form_submit_button("生成分析")

    st.divider()
    st.subheader("分析结果")

    if not submitted:
        st.info("填写左侧表单并点击「生成分析」。")
        return

    if not purpose.strip():
        st.warning("请填写产品用途后再分析。")
        return

    level, reasons, items = classify(purpose.strip(), data_type, high_risk)

    if level.startswith("不可接受"):
        st.error(f"**风险等级：** {level}")
    elif level.startswith("高风险"):
        st.warning(f"**风险等级：** {level}")
    elif level.startswith("有限"):
        st.info(f"**风险等级：** {level}")
    else:
        st.success(f"**风险等级：** {level}")

    st.markdown("**判定依据（原型规则）**")
    for r in reasons:
        st.markdown(f"- {r}")

    st.markdown("**建议关注的合规要点（非穷尽）**")
    for c in items:
        st.markdown(f"- {c}")

    st.caption("法规以欧盟官方文本为准；本工具输出仅供内部头脑风暴。")


if __name__ == "__main__":
    main()
