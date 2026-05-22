"""
EU AI Act 合规筛查工具 v3
- 结构化决策树问卷
- 法规语料库从 ai_act_corpus.json 加载（不再硬编码）
- 每个引用渲染为可点击的 EUR-Lex 链接
- LLM 输出引用校验（防幻觉）
- 引用动态白名单 = 语料库中所有条款 ID
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import streamlit as st
from openai import OpenAI, OpenAIError


# ============================================================
# 加载语料库
# ============================================================

CORPUS_PATH = Path(__file__).parent / "ai_act_corpus.json"


@st.cache_data
def load_corpus() -> dict:
    """加载并缓存 AI Act 语料库"""
    if not CORPUS_PATH.exists():
        st.error(f"找不到语料库文件：{CORPUS_PATH}")
        st.stop()
    with CORPUS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


def build_legal_context(corpus: dict) -> str:
    """
    将语料库压缩成给 LLM 的 system prompt 内容
    选择性包含：Art 5/6 完整 + 8-15/26/27/50/51-55 关键义务 + Annex III + 关键 Recitals
    """
    parts: list[str] = []
    parts.append(f"# {corpus['metadata']['regulation']}")
    parts.append(f"版本：{corpus['metadata']['oj_reference']}\n")

    # 时间线
    parts.append("## 适用时间线（截至 2026 年 5 月）")
    for t in corpus["timeline"]:
        parts.append(f"- {t['date']}: {t['milestone']}")
    parts.append("")

    # Article 5 - 禁止性
    art5 = corpus["articles"]["5"]
    parts.append(f"## {art5['id']} {art5['title']} (禁止性 AI 实践)")
    parts.append(art5["summary_zh"])
    for k, sp in art5["subparagraphs"].items():
        parts.append(f"\n### {sp['id']} - {sp['topic']}")
        parts.append(sp["text_en"])
    parts.append("")

    # Article 6 - 分类规则
    art6 = corpus["articles"]["6"]
    parts.append(f"## {art6['id']} {art6['title']}")
    parts.append(art6["summary_zh"])
    for k, p in art6["paragraphs"].items():
        parts.append(f"\n### {p['id']} - {p['topic']}")
        parts.append(p["text_en"])
        if "practical_note_zh" in p:
            parts.append(f"\n实务要点：{p['practical_note_zh']}")
    parts.append("")

    # Annex III
    a3 = corpus["annexes"]["III"]
    parts.append(f"## {a3['id']} - {a3['title']}")
    parts.append(a3["summary_zh"])
    for k, cat in a3["categories"].items():
        parts.append(f"\n### {cat['id']} - {cat['title']}")
        if "description" in cat:
            parts.append(cat["description"])
        if "subcategories" in cat:
            for sk, sv in cat["subcategories"].items():
                parts.append(f"  {sk} {sv}")
        if "fria_required" in cat:
            parts.append(f"  [FRIA] {cat['fria_required']}")
    parts.append("")

    # Annex I 概述
    a1 = corpus["annexes"]["I"]
    parts.append(f"## {a1['id']} - {a1['title']}（高风险产品法规清单概要）")
    parts.append(a1["section_a_summary_zh"])
    parts.append("关键产品类别：" + ", ".join(a1["key_products_zh"][:10]) + " 等")
    parts.append("")

    # 高风险义务（Art 8-15, 16, 26, 27）
    parts.append("## 高风险 AI 系统义务（Art 8-15, 16, 26, 27）")
    for art_id in ["9", "10", "11", "12", "13", "14", "15", "16", "26", "27"]:
        art = corpus["articles"][art_id]
        parts.append(f"\n### {art['id']} - {art['title']}")
        parts.append(f"主题：{art['topic']}")
        if "key_obligations_zh" in art:
            for ob in art["key_obligations_zh"]:
                parts.append(f"- {ob}")
        elif "key_points_zh" in art:
            for pt in art["key_points_zh"]:
                parts.append(f"- {pt}")
    parts.append("")

    # Article 50 - 透明度
    art50 = corpus["articles"]["50"]
    parts.append(f"## {art50['id']} {art50['title']} (透明度义务)")
    parts.append(art50["summary_zh"])
    for k, p in art50["paragraphs"].items():
        parts.append(f"\n### {p['id']} - {p['topic']}")
        parts.append(p["text_en"])
    parts.append("")

    # GPAI
    parts.append("## GPAI 通用人工智能模型（Art 51-55）")
    for art_id in ["51", "52", "53", "55"]:
        art = corpus["articles"][art_id]
        parts.append(f"\n### {art['id']} - {art['title']}")
        parts.append(f"主题：{art['topic']}")
        if "key_points_zh" in art:
            for pt in art["key_points_zh"]:
                parts.append(f"- {pt}")
        if "key_obligations_zh" in art:
            for ob in art["key_obligations_zh"]:
                parts.append(f"- {ob}")
        if "free_open_source_exception_zh" in art:
            parts.append(f"\n开源例外：{art['free_open_source_exception_zh']}")
    parts.append("")

    # Recitals
    parts.append("## 关键 Recitals（解释性鉴于条款）")
    for rid, r in sorted(corpus["recitals"].items(), key=lambda x: int(x[0])):
        parts.append(f"\n### {r['id']} - {r['topic']}")
        if "text_en" in r:
            parts.append(r["text_en"])
        if "key_points_zh" in r:
            for pt in r["key_points_zh"]:
                parts.append(f"- {pt}")
    parts.append("")

    # GDPR 联动
    parts.append("## GDPR 联动要点")
    for ai_art, link in corpus["gdpr_linkage"].items():
        parts.append(f"- {ai_art} ({link['ai_act_topic']}) ↔ {link['gdpr_link']}: {link['interaction_zh']}")
    parts.append("")

    # 罚款
    parts.append("## 罚款（Art 99-101）")
    pen = corpus["penalties"]
    parts.append(f"- {pen['art_99_zh']}")
    parts.append(f"- {pen['art_101_zh']}")

    return "\n".join(parts)


def build_valid_citations(corpus: dict) -> set[str]:
    """从语料库动态构建引用白名单"""
    valid: set[str] = set()
    for art_id, art in corpus["articles"].items():
        valid.add(f"Art{art_id}")
        if "paragraphs" in art:
            for p_id in art["paragraphs"]:
                valid.add(f"Art{art_id}({p_id})")
        if "subparagraphs" in art:
            for sp_id in art["subparagraphs"]:
                valid.add(f"Art{art_id}({sp_id})")
    for annex_id in corpus["annexes"]:
        valid.add(f"Annex{annex_id}")
    a3 = corpus["annexes"]["III"]
    for cat_id in a3["categories"]:
        valid.add(f"AnnexIII({cat_id})")
    for rid in corpus["recitals"]:
        valid.add(f"Recital{rid}")
    # GDPR refs
    valid.update({
        "GDPRArt5", "GDPRArt6", "GDPRArt9", "GDPRArt13", "GDPRArt14",
        "GDPRArt22", "GDPRArt35", "LEDArt27", "LEDArt13",
    })
    return valid


# ============================================================
# 引用渲染（生成 EUR-Lex 超链接）
# ============================================================

CITE_PATTERN = re.compile(r"\[((?:Art|Annex|Recital|GDPR\s*Art|LED\s*Art)[^\]]+)\]")


def render_citations_with_links(text: str, corpus: dict) -> str:
    """把 [Art X(Y)] 这种引用替换成 markdown 超链接"""
    base = corpus["metadata"]["eurlex_url"]

    def replace(m: re.Match) -> str:
        raw = m.group(1).strip()
        normalized = re.sub(r"\s+", "", raw)

        # Art X(Y) / Art X
        art_match = re.match(r"^Art(\d+)(?:\((.+)\))?$", normalized)
        if art_match:
            art_num = art_match.group(1)
            if art_num in corpus["articles"]:
                url = corpus["articles"][art_num].get(
                    "eurlex_url", f"{base}#art_{art_num}"
                )
                return f"[`[{raw}]`]({url})"

        # Annex X
        annex_match = re.match(r"^Annex([IVX]+)(?:\((.+)\))?$", normalized)
        if annex_match:
            annex_id = annex_match.group(1)
            if annex_id in corpus["annexes"]:
                url = corpus["annexes"][annex_id].get(
                    "eurlex_url", f"{base}#anx_{annex_id}"
                )
                return f"[`[{raw}]`]({url})"

        # Recital N
        recital_match = re.match(r"^Recital(\d+)$", normalized)
        if recital_match:
            num = recital_match.group(1)
            return f"[`[{raw}]`](https://artificialintelligenceact.eu/recital/{num}/)"

        # GDPR / LED - 不在 corpus 内，给出说明性渲染
        if normalized.startswith("GDPRArt"):
            num = normalized.replace("GDPRArt", "")
            return f"[`[{raw}]`](https://gdpr-info.eu/art-{num}-gdpr/)"

        return f"`[{raw}]`"

    return CITE_PATTERN.sub(replace, text)


def validate_citations(text: str, valid: set[str]) -> list[str]:
    """校验输出中的引用是否都在白名单内"""
    warnings: list[str] = []
    cited = re.findall(r"\[([^\]]+)\]", text)
    for raw in set(cited):
        if not re.search(r"(Art|Annex|Recital)", raw, re.IGNORECASE):
            continue
        if "需人工核实" in raw or "待核" in raw:
            continue
        normalized = re.sub(r"\s+", "", raw)
        if normalized not in valid:
            warnings.append(
                f"⚠️ 引用 `[{raw}]` 不在白名单中（标准化后 `{normalized}`），可能为模型推测，请人工核实"
            )
    return warnings


# ============================================================
# 决策树问卷
# ============================================================

ART5_SCREENING = [
    ("manipulation", "系统是否使用潜意识、操纵性或欺骗性技术来重大影响用户行为且可能造成显著伤害？", "Art 5(1)(a)"),
    ("vulnerability", "系统是否利用特定群体（如儿童、老年人、残障人士、低收入群体）的脆弱性？", "Art 5(1)(b)"),
    ("social_scoring", "系统是否对自然人进行通用社会评分或社会信用评级？", "Art 5(1)(c)"),
    ("predictive_policing", "系统是否仅基于个人画像或性格特征预测某人是否会犯罪？（基于客观可验证事实的辅助分析除外）", "Art 5(1)(d)"),
    ("face_scraping", "系统是否通过无目标抓取互联网或 CCTV 图像建立人脸识别数据库？", "Art 5(1)(e)"),
    ("emotion_work_edu", "系统是否在工作场所或教育机构中识别自然人情绪？（医疗/安全目的可例外）", "Art 5(1)(f)"),
    ("biometric_sensitive", "系统是否基于生物特征推断种族、政治观点、宗教、性取向等敏感属性？", "Art 5(1)(g)"),
    ("realtime_remote_bio", "系统是否在公共可进入空间用于执法目的的实时远程生物识别？", "Art 5(1)(h)"),
]


def build_annex_iii_options(corpus: dict) -> dict[str, list[str]]:
    """从语料库动态构建 Annex III 选项"""
    a3 = corpus["annexes"]["III"]
    options: dict[str, list[str]] = {"无 / 不属于以下任何场景": []}
    for cat_id, cat in a3["categories"].items():
        title = f"{cat_id}. {cat['title']}"
        if "subcategories" in cat:
            options[title] = list(cat["subcategories"].values())
        else:
            options[title] = [cat.get("description", "")]
    return options


ART6_3_EXCEPTIONS = [
    ("narrow_task", "系统仅执行狭窄的程序性任务（如格式转换、数据归类）", "Art 6(3)(a)"),
    ("improve_human", "系统仅用于改进先前已由人类完成的工作结果", "Art 6(3)(b)"),
    ("detect_pattern", "系统仅检测决策模式或偏差，不替代或影响最终人类评估", "Art 6(3)(c)"),
    ("preparatory", "系统仅执行 Annex III 评估前的准备性任务", "Art 6(3)(d)"),
]


# ============================================================
# LLM 调用
# ============================================================

def build_user_prompt(findings: dict, purpose: str) -> str:
    return f"""请基于 system 中提供的【EU AI Act 法规摘要】对以下产品进行合规分析。

【用户问卷结果（结构化）】
```json
{json.dumps(findings, ensure_ascii=False, indent=2)}
```

【产品用途自由描述】
{purpose}

请严格按以下格式输出（中文）：

## 1. 风险等级
（不可接受风险 / 高风险 / 有限风险 / 最小风险 / GPAI 提供者义务 - 可叠加多项）

## 2. 判定依据
逐条说明判定逻辑，每条必须以方括号引用条款，例如 `[Art 6(3)]`、`[Annex III(4)]`、`[Recital 53]`。
仅可引用 system 摘要中实际出现的条款；若需引用摘要外内容，必须标注 `[需人工核实]`。

## 3. 合规义务清单
按优先级列出义务，每项附条款引用与建议完成时间（结合时间线，今天是 2026 年 5 月）。

## 4. GDPR 联动要点
列出与 GDPR 重叠的义务（FRIA/DPIA 合并、Art 22 自动化决策、Art 13/14 告知等）。

## 5. 不确定性与人工复核建议
明确指出哪些判断信息不足或需律师评估，不要伪装确定。

【硬性要求】
- 不得编造条款号
- 不得引用摘要中未出现的具体 Article
- 信息不足时直接说"信息不足，需补充：xxx"
- 引用格式严格用方括号包裹：[Art 6(3)] [Annex III(4)] [Recital 53] [GDPR Art 35]
"""


def analyze_with_llm(
    api_key: str,
    findings: dict,
    purpose: str,
    legal_context: str,
) -> str:
    client = OpenAI(api_key=api_key.strip(), base_url="https://api.deepseek.com")

    system_msg = (
        "你是一位严谨的 EU AI Act 合规分析师。规则：\n"
        "1) 只基于下方法规摘要回答，不得凭记忆补充未列出条款\n"
        "2) 每个结论附 [Art X(Y)] / [Annex III(N)] / [Recital N] 格式引用\n"
        "3) 不确定时明确说'信息不足'或'需人工复核'，不得编造\n"
        "4) 用中文回答，条款号保留 Art/Annex/Recital 英文格式\n\n"
        + legal_context
    )

    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": build_user_prompt(findings, purpose)},
            ],
            temperature=0.2,
            max_tokens=3000,
        )
    except OpenAIError as e:
        return f"❌ API 调用失败：{e}"
    except Exception as e:
        return f"❌ 未知错误：{e}"

    return response.choices[0].message.content or ""


# ============================================================
# Streamlit UI
# ============================================================

def main() -> None:
    st.set_page_config(page_title="EU AI Act 合规筛查 v3", layout="wide")
    st.title("EU AI Act 合规筛查工具 v3")
    st.caption("法规语料库驱动 · 引用可点击 · 防幻觉校验 · 演示用途，不构成法律意见")

    corpus = load_corpus()
    legal_context = build_legal_context(corpus)
    valid_citations = build_valid_citations(corpus)

    with st.sidebar:
        st.header("配置")
        api_key = st.text_input("DeepSeek API Key", type="password")
        st.caption("⚠️ 演示用途。生产环境请勿让用户直接输入 API Key。")

        st.divider()
        st.markdown("**📚 法规语料库**")
        meta = corpus["metadata"]
        st.caption(f"版本：{meta['oj_reference']}")
        st.caption(f"语料编译于：{meta['compiled_at']}")
        st.caption(
            f"覆盖：{len(corpus['articles'])} 条 Articles · "
            f"{len(corpus['annexes'])} 个 Annexes · "
            f"{len(corpus['recitals'])} 条 Recitals"
        )
        with st.expander("查看语料范围说明"):
            st.write(meta["scope_notes"])

        st.divider()
        st.markdown("**v3 改进**")
        st.markdown(
            "- ✅ 语料库外部化（ai_act_corpus.json）\n"
            "- ✅ 引用渲染为 EUR-Lex 可点击链接\n"
            "- ✅ 动态白名单（条款库即真理）\n"
            "- ✅ Recitals 解释力注入\n"
            "- ✅ 完整 Annex III 8 大类决策树"
        )

    # ---------- Step 1: Art 5 ----------
    st.header("Step 1 · 禁止性实践筛查")
    st.caption("Art 5 - 任一情形成立即可能属于不可接受风险")
    art5_answers: dict[str, str] = {}
    cols = st.columns(2)
    for i, (key, question, ref) in enumerate(ART5_SCREENING):
        with cols[i % 2]:
            art5_answers[key] = st.radio(
                question,
                ["否", "不确定", "是"],
                key=f"art5_{key}",
                horizontal=True,
            )
            st.caption(f"参考：{ref}")

    st.divider()

    # ---------- Step 2: Annex I ----------
    st.header("Step 2 · 产品法规路径（Annex I）")
    annex_i = st.radio(
        "系统是否作为以下产品的安全组件或本身就是该类产品？"
        "（医疗器械 MDR/IVDR、机械、玩具、车辆、航空、压力设备等）",
        ["否", "是", "不确定"],
        horizontal=True,
    )

    st.divider()

    # ---------- Step 3: Annex III ----------
    st.header("Step 3 · 高风险场景分类（Annex III）")
    annex_iii_options = build_annex_iii_options(corpus)
    annex_category = st.selectbox(
        "系统主要使用场景",
        list(annex_iii_options.keys()),
    )
    annex_subuses: list[str] = []
    if annex_iii_options[annex_category]:
        annex_subuses = st.multiselect(
            "勾选具体子用途",
            annex_iii_options[annex_category],
        )

    st.divider()

    # ---------- Step 4: Art 6(3) ----------
    st.header("Step 4 · 高风险例外筛查（Art 6(3)）")
    st.caption("即使属于 Annex III，若符合以下任一情形且不做画像，可能豁免高风险义务")
    art6_3_hits: list[str] = []
    for key, desc, ref in ART6_3_EXCEPTIONS:
        if st.checkbox(f"{desc}（{ref}）", key=f"ex_{key}"):
            art6_3_hits.append(key)
    profiling = st.radio(
        "系统是否对自然人进行画像（GDPR Art 4(4) 定义的 profiling）？画像会使 Art 6(3) 例外失效",
        ["否", "不确定", "是"],
        horizontal=True,
    )

    st.divider()

    # ---------- Step 5: GPAI ----------
    st.header("Step 5 · 通用人工智能模型（GPAI）")
    is_gpai_provider = st.radio(
        "你是否作为 GPAI 模型的提供者（自研或微调发布的基础模型）？",
        ["否", "是"],
        horizontal=True,
    )
    gpai_systemic = "N/A"
    gpai_opensource = "N/A"
    if is_gpai_provider == "是":
        gpai_systemic = st.radio(
            "训练累计算力是否 ≥ 10^25 FLOPs（Art 51(2) 系统性风险阈值）？",
            ["否", "不确定", "是"],
            horizontal=True,
        )
        gpai_opensource = st.radio(
            "模型是否以免费开源方式发布（权重 + 架构 + 使用信息公开）？",
            ["否", "是"],
            horizontal=True,
        )

    st.divider()

    # ---------- Step 6: 透明度 ----------
    st.header("Step 6 · 透明度义务触发点（Art 50）")
    trans_triggers = {
        "direct_interaction": st.checkbox("系统会与自然人直接交互（如聊天机器人）- Art 50(1)"),
        "synthetic_content": st.checkbox("系统会生成合成的音频/图像/视频/文本 - Art 50(2)"),
        "emotion_or_biocat": st.checkbox("系统涉及情绪识别或生物特征分类（非禁止情形）- Art 50(3)"),
        "deepfake": st.checkbox("系统生成或操纵深度伪造内容 - Art 50(4)"),
    }

    st.divider()

    # ---------- Step 7: 自由描述 ----------
    st.header("Step 7 · 用途描述与时间线")
    purpose = st.text_area(
        "请补充用途、部署主体、决策影响、用户群体等具体信息（越具体越准）",
        placeholder=(
            "例如：面向欧盟医院放射科部署的胸部 X 光辅助诊断模块，"
            "作为放射科医生的二读参考，所有诊断结论由医生签署，不直接告知患者..."
        ),
        height=140,
    )
    deploy_date = st.text_input(
        "预计欧盟上市/部署时间",
        placeholder="例如：2026 Q4",
    )

    st.divider()

    # ---------- 分析按钮 ----------
    if st.button("🔍 生成合规分析", type="primary", use_container_width=True):
        if not api_key:
            st.error("请在左侧填入 DeepSeek API Key")
            return
        if not purpose.strip():
            st.error("请填写 Step 7 的用途描述")
            return

        findings = {
            "art5_screening": art5_answers,
            "annex_i_product_regulation": annex_i,
            "annex_iii_category": annex_category,
            "annex_iii_subuses": annex_subuses,
            "art6_3_exceptions_hit": art6_3_hits,
            "performs_profiling": profiling,
            "is_gpai_provider": is_gpai_provider,
            "gpai_systemic_risk": gpai_systemic,
            "gpai_opensource": gpai_opensource,
            "transparency_triggers": {k: v for k, v in trans_triggers.items() if v},
            "planned_deploy_date": deploy_date or "未指定",
        }

        with st.expander("🔧 提交给 LLM 的结构化数据", expanded=False):
            st.json(findings)

        with st.expander(f"🔧 注入 system prompt 的法规摘要（{len(legal_context):,} 字符）", expanded=False):
            st.text(legal_context[:3000] + "\n\n...(已截断显示)" if len(legal_context) > 3000 else legal_context)

        with st.spinner("DeepSeek 分析中..."):
            content = analyze_with_llm(api_key, findings, purpose.strip(), legal_context)

        st.subheader("📋 分析结果")
        # 渲染引用为可点击链接
        rendered = render_citations_with_links(content, corpus)
        st.markdown(rendered)

        st.subheader("🔍 引用校验")
        warnings = validate_citations(content, valid_citations)
        if warnings:
            for w in warnings:
                st.warning(w)
            st.caption("提示：白名单基于语料库自动生成，超出范围不代表引用错误，请人工复核。")
        else:
            st.success("✅ 所有条款引用均通过白名单校验，已渲染为 EUR-Lex 链接")

        st.caption("法规以 EUR-Lex 官方文本为准；本工具输出仅供内部头脑风暴，不构成法律意见。")


if __name__ == "__main__":
    main()
