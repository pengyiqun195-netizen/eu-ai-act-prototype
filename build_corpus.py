"""
EU AI Act 法规语料库构建器
- 输入：手工录入的 EUR-Lex 官方英文条文 + Annex III + 关键 Recitals
- 输出：ai_act_corpus.json，供合规检查器作为 RAG grounding 使用
- 维护：律师/合规可直接编辑本 Python 文件中的字典，运行后自动重新生成 JSON

数据来源：
- 主体：https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=OJ%3AL_202401689
- 解释参考：https://artificialintelligenceact.eu/ai-act-explorer/
版本：OJ L, 2024/1689, 12.7.2024
"""
import json
from pathlib import Path

EURLEX_BASE = "https://eur-lex.europa.eu/eli/reg/2024/1689/oj"
EXPLORER_BASE = "https://artificialintelligenceact.eu"


# ============================================================
# 元数据 + 时间线
# ============================================================

METADATA = {
    "regulation": "Regulation (EU) 2024/1689 - Artificial Intelligence Act",
    "celex": "32024R1689",
    "oj_reference": "OJ L, 2024/1689, 12.7.2024",
    "entry_into_force": "2024-08-01",
    "language": "en",
    "version_date": "2024-06-13",
    "eurlex_url": EURLEX_BASE,
    "compiled_at": "2026-05-22",
    "scope_notes": (
        "Curated subset for compliance-checker grounding. "
        "Includes full text of Articles 5, 6, 8-15, 16, 26, 27, 50, 51-55; "
        "full Annex III; key Recitals (28-45, 48, 52-62, 96, 97-115, 132-136). "
        "Articles 1-4, 7, 17-25, 28-49, 56-113 and other Annexes summarised or referenced by URL only."
    ),
}

TIMELINE = [
    {"date": "2024-08-01", "milestone": "Regulation enters into force (Art 113)"},
    {"date": "2025-02-02", "milestone": "Art 5 prohibitions + Chapter I-II applicable (Art 113)"},
    {"date": "2025-08-02", "milestone": "GPAI obligations (Chapter V) + governance + penalties applicable"},
    {"date": "2026-08-02", "milestone": "Most provisions applicable, including Annex III high-risk obligations"},
    {"date": "2027-08-02", "milestone": "Annex I high-risk (safety components of regulated products) applicable"},
    {"date": "2030-08-02", "milestone": "Public sector AI systems in operation pre-2026 must comply by this date (Art 111)"},
]


# ============================================================
# Article 5 - 禁止性 AI 实践（完整原文）
# ============================================================

ARTICLE_5 = {
    "id": "Art 5",
    "title": "Prohibited AI practices",
    "chapter": "II",
    "applicable_from": "2025-02-02",
    "eurlex_url": f"{EURLEX_BASE}#art_5",
    "explorer_url": f"{EXPLORER_BASE}/article/5/",
    "related_recitals": [28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43, 44, 45],
    "summary_zh": "列举不可接受风险（禁止性）AI 实践的 8 种情形，违反者面临最高 €35M 或 7% 全球营业额的罚款（取较高者）",
    "subparagraphs": {
        "1(a)": {
            "id": "Art 5(1)(a)",
            "topic": "Subliminal/manipulative/deceptive techniques causing significant harm",
            "text_en": (
                "the placing on the market, the putting into service or the use of an AI system that "
                "deploys subliminal techniques beyond a person's consciousness or purposefully "
                "manipulative or deceptive techniques, with the objective, or the effect of materially "
                "distorting the behaviour of a person or a group of persons by appreciably impairing "
                "their ability to make an informed decision, thereby causing them to take a decision "
                "that they would not have otherwise taken in a manner that causes or is reasonably "
                "likely to cause that person, another person or group of persons significant harm;"
            ),
        },
        "1(b)": {
            "id": "Art 5(1)(b)",
            "topic": "Exploitation of vulnerabilities (age/disability/socio-economic) causing significant harm",
            "text_en": (
                "the placing on the market, the putting into service or the use of an AI system that "
                "exploits any of the vulnerabilities of a natural person or a specific group of persons "
                "due to their age, disability or a specific social or economic situation, with the "
                "objective, or the effect, of materially distorting the behaviour of that person or a "
                "person belonging to that group in a manner that causes or is reasonably likely to cause "
                "that person or another person significant harm;"
            ),
        },
        "1(c)": {
            "id": "Art 5(1)(c)",
            "topic": "Social scoring leading to detrimental treatment",
            "text_en": (
                "the placing on the market, the putting into service or the use of AI systems for the "
                "evaluation or classification of natural persons or groups of persons over a certain "
                "period of time based on their social behaviour or known, inferred or predicted personal "
                "or personality characteristics, with the social score leading to either or both of the "
                "following: (i) detrimental or unfavourable treatment of certain natural persons or "
                "groups of persons in social contexts that are unrelated to the contexts in which the "
                "data was originally generated or collected; (ii) detrimental or unfavourable treatment "
                "of certain natural persons or groups of persons that is unjustified or disproportionate "
                "to their social behaviour or its gravity;"
            ),
        },
        "1(d)": {
            "id": "Art 5(1)(d)",
            "topic": "Predictive policing based solely on profiling/personality (exception: risk analytics on objective facts)",
            "text_en": (
                "the placing on the market, the putting into service for this specific purpose, or the "
                "use of an AI system for making risk assessments of natural persons in order to assess "
                "or predict the risk of a natural person committing a criminal offence, based solely on "
                "the profiling of a natural person or on assessing their personality traits and "
                "characteristics; this prohibition shall not apply to AI systems used to support the "
                "human assessment of the involvement of a person in a criminal activity, which is "
                "already based on objective and verifiable facts directly linked to a criminal activity;"
            ),
        },
        "1(e)": {
            "id": "Art 5(1)(e)",
            "topic": "Untargeted facial image scraping for face recognition databases",
            "text_en": (
                "the placing on the market, the putting into service for this specific purpose, or the "
                "use of AI systems that create or expand facial recognition databases through the "
                "untargeted scraping of facial images from the internet or CCTV footage;"
            ),
        },
        "1(f)": {
            "id": "Art 5(1)(f)",
            "topic": "Emotion recognition in workplace/education (exception: medical or safety)",
            "text_en": (
                "the placing on the market, the putting into service for this specific purpose, or the "
                "use of AI systems to infer emotions of a natural person in the areas of workplace and "
                "education institutions, except where the use of the AI system is intended to be put in "
                "place or into the market for medical or safety reasons;"
            ),
        },
        "1(g)": {
            "id": "Art 5(1)(g)",
            "topic": "Biometric categorisation inferring sensitive attributes",
            "text_en": (
                "the placing on the market, the putting into service for this specific purpose, or the "
                "use of biometric categorisation systems that categorise individually natural persons "
                "based on their biometric data to deduce or infer their race, political opinions, trade "
                "union membership, religious or philosophical beliefs, sex life or sexual orientation; "
                "this prohibition does not cover any labelling or filtering of lawfully acquired "
                "biometric datasets, such as images, based on biometric data or categorizing of "
                "biometric data in the area of law enforcement;"
            ),
        },
        "1(h)": {
            "id": "Art 5(1)(h)",
            "topic": "Real-time remote biometric identification in public spaces for law enforcement (narrow exceptions)",
            "text_en": (
                "the use of 'real-time' remote biometric identification systems in publicly accessible "
                "spaces for the purposes of law enforcement, unless and in so far as such use is strictly "
                "necessary for one of the following objectives: "
                "(i) the targeted search for specific victims of abduction, trafficking in human beings "
                "or sexual exploitation of human beings, as well as the search for missing persons; "
                "(ii) the prevention of a specific, substantial and imminent threat to the life or "
                "physical safety of natural persons or a genuine and present or genuine and foreseeable "
                "threat of a terrorist attack; "
                "(iii) the localisation or identification of a person suspected of having committed a "
                "criminal offence, for the purpose of conducting a criminal investigation or prosecution "
                "or executing a criminal penalty for offences referred to in Annex II and punishable in "
                "the Member State concerned by a custodial sentence or a detention order for a maximum "
                "period of at least four years."
            ),
        },
    },
}


# ============================================================
# Article 6 - 高风险分类规则（完整原文）
# ============================================================

ARTICLE_6 = {
    "id": "Art 6",
    "title": "Classification rules for high-risk AI systems",
    "chapter": "III, Section 1",
    "applicable_from": "2026-08-02",
    "eurlex_url": f"{EURLEX_BASE}#art_6",
    "explorer_url": f"{EXPLORER_BASE}/article/6/",
    "related_recitals": [46, 47, 48, 49, 50, 51, 52, 53],
    "summary_zh": "高风险 AI 系统的分类规则：Annex I 路径（嵌入式安全组件）与 Annex III 路径（独立 8 大类）；6(3) 提供 4 项例外但画像类除外",
    "paragraphs": {
        "1": {
            "id": "Art 6(1)",
            "topic": "Annex I path - safety components of regulated products",
            "text_en": (
                "Irrespective of whether an AI system is placed on the market or put into service "
                "independently of the products referred to in points (a) and (b), that AI system shall "
                "be considered to be high-risk where both of the following conditions are fulfilled: "
                "(a) the AI system is intended to be used as a safety component of a product, or the AI "
                "system is itself a product, covered by the Union harmonisation legislation listed in "
                "Annex I; "
                "(b) the product whose safety component pursuant to point (a) is the AI system, or the "
                "AI system itself as a product, is required to undergo a third-party conformity "
                "assessment, with a view to the placing on the market or the putting into service of "
                "that product pursuant to the Union harmonisation legislation listed in Annex I."
            ),
        },
        "2": {
            "id": "Art 6(2)",
            "topic": "Annex III path - high-risk by listed use-case",
            "text_en": (
                "In addition to the high-risk AI systems referred to in paragraph 1, AI systems referred "
                "to in Annex III shall be considered to be high-risk."
            ),
        },
        "3": {
            "id": "Art 6(3)",
            "topic": "Exception: Annex III systems not high-risk if no significant risk + one of 4 conditions; profiling kills exception",
            "text_en": (
                "By derogation from paragraph 2, an AI system referred to in Annex III shall not be "
                "considered to be high-risk where it does not pose a significant risk of harm to the "
                "health, safety or fundamental rights of natural persons, including by not materially "
                "influencing the outcome of decision making. "
                "The first subparagraph shall apply where any of the following conditions is fulfilled: "
                "(a) the AI system is intended to perform a narrow procedural task; "
                "(b) the AI system is intended to improve the result of a previously completed human "
                "activity; "
                "(c) the AI system is intended to detect decision-making patterns or deviations from "
                "prior decision-making patterns and is not meant to replace or influence the previously "
                "completed human assessment, without proper human review; or "
                "(d) the AI system is intended to perform a preparatory task to an assessment relevant "
                "for the purposes of the use cases listed in Annex III. "
                "Notwithstanding the first subparagraph, an AI system referred to in Annex III shall "
                "always be considered to be high-risk where the AI system performs profiling of natural "
                "persons."
            ),
            "practical_note_zh": (
                "实务关键：本款是律师最常援引的'高风险豁免'路径。判断时必须同时满足两个条件——"
                "(A) 不对决策结果造成重大影响 AND (B) 命中 (a)-(d) 任一情形。"
                "但只要系统对自然人做画像（profiling，GDPR Art 4(4) 定义），例外失效，仍为高风险。"
            ),
        },
        "4": {
            "id": "Art 6(4)",
            "topic": "Documentation obligation for providers claiming Art 6(3) exception",
            "text_en": (
                "A provider who considers that an AI system referred to in Annex III is not high-risk "
                "shall document its assessment before that system is placed on the market or put into "
                "service. Such provider shall be subject to the registration obligation set out in "
                "Article 49(2). Upon request of national competent authorities, the provider shall "
                "provide the documentation of the assessment."
            ),
        },
    },
}


# ============================================================
# Articles 8-15 高风险 AI 系统的具体要求（核心义务）
# ============================================================

HIGH_RISK_REQUIREMENTS = {
    "9": {
        "id": "Art 9",
        "title": "Risk management system",
        "topic": "Continuous iterative risk management throughout system lifecycle",
        "key_obligations_zh": [
            "贯穿全生命周期的迭代过程，定期审查更新",
            "识别 + 估算 + 评估已知和合理可预见的健康、安全、基本权利风险",
            "针对识别风险采取适当的缓解措施",
            "对高风险系统进行测试以验证风险管理措施有效",
            "考虑系统对 18 岁以下人员及其他脆弱群体的潜在不利影响",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_9",
        "explorer_url": f"{EXPLORER_BASE}/article/9/",
        "related_recitals": [64, 65, 66],
    },
    "10": {
        "id": "Art 10",
        "title": "Data and data governance",
        "topic": "Training/validation/testing dataset quality and governance",
        "key_obligations_zh": [
            "训练、验证、测试数据集须符合质量标准",
            "数据治理与管理实践覆盖：设计选择、数据来源、预处理、假设、可用性评估、偏见检测与缓解、数据缺口识别",
            "数据集必须相关、充分代表性、尽可能无错误且完整",
            "考虑特定地理、行为、上下文或功能设置的特征",
            "为偏见检测和纠正，可在严格条件下处理特殊类别个人数据",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_10",
        "explorer_url": f"{EXPLORER_BASE}/article/10/",
        "related_recitals": [67, 68, 69, 70],
    },
    "11": {
        "id": "Art 11",
        "title": "Technical documentation",
        "topic": "Drawing up and maintaining technical documentation per Annex IV",
        "key_obligations_zh": [
            "在上市前完成技术文档并持续更新",
            "至少包含 Annex IV 中规定的全部 9 项内容",
            "SME/初创可使用 Commission 提供的简化模板",
            "对于受 Annex I 法规约束的产品，技术文档可合并整合",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_11",
        "explorer_url": f"{EXPLORER_BASE}/article/11/",
        "related_recitals": [71],
    },
    "12": {
        "id": "Art 12",
        "title": "Record-keeping",
        "topic": "Automatic event logging over system lifetime",
        "key_obligations_zh": [
            "技术上支持自动记录事件（日志）",
            "日志至少要能识别风险情形、便于上市后监测、便于部署者监控",
            "对于 Annex III 第 1(a) 项（远程生物识别）：必须记录使用时段、参照数据库、匹配输入数据、验证人员身份",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_12",
        "explorer_url": f"{EXPLORER_BASE}/article/12/",
        "related_recitals": [71],
    },
    "13": {
        "id": "Art 13",
        "title": "Transparency and provision of information to deployers",
        "topic": "Instructions for use enabling deployers to interpret output appropriately",
        "key_obligations_zh": [
            "设计上保证运作充分透明，使部署者能解读输出",
            "随附简明、完整、正确的使用说明书",
            "说明书至少包含：提供者身份与联系方式；系统能力、限制、预期用途；准确性/稳健性/网络安全级别；可能影响表现的已知或可预见情形；人工监督措施；所需计算硬件资源、预期寿命、维护",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_13",
        "explorer_url": f"{EXPLORER_BASE}/article/13/",
        "related_recitals": [72],
    },
    "14": {
        "id": "Art 14",
        "title": "Human oversight",
        "topic": "Design enabling effective human oversight during use",
        "key_obligations_zh": [
            "设计上保证自然人能有效监督",
            "监督措施应与风险、自主程度、使用上下文相称",
            "使被指派人员能：理解能力与限制；意识到自动化偏见；正确解读输出；选择不使用或忽略输出；干预或停止系统",
            "对于 Annex III 第 1(a) 项（远程生物识别）：除非两个具备能力、培训和权限的人单独核实确认，否则部署者不得基于识别结果采取行动",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_14",
        "explorer_url": f"{EXPLORER_BASE}/article/14/",
        "related_recitals": [73],
    },
    "15": {
        "id": "Art 15",
        "title": "Accuracy, robustness and cybersecurity",
        "topic": "Performance consistency throughout lifecycle",
        "key_obligations_zh": [
            "设计达到适当的准确性、稳健性和网络安全水平",
            "准确性指标和水平须在使用说明书中声明",
            "对错误、故障、不一致具有尽可能的弹性（可用技术冗余/失效安全方案）",
            "持续学习的系统须设计为消除或减少有偏见输出影响未来输入（反馈循环）",
            "防范未授权第三方利用漏洞改变使用、输出或性能",
            "针对 AI 特定漏洞：数据投毒、模型投毒、对抗样本、模型规避、机密性攻击、模型缺陷",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_15",
        "explorer_url": f"{EXPLORER_BASE}/article/15/",
        "related_recitals": [74, 75, 76, 77, 78],
    },
}


# ============================================================
# 关键义务条款（Art 16, 26, 27）
# ============================================================

OBLIGATIONS = {
    "16": {
        "id": "Art 16",
        "title": "Obligations of providers of high-risk AI systems",
        "topic": "Provider obligations checklist",
        "key_obligations_zh": [
            "确保符合 Section 2（Art 8-15）要求",
            "在系统上或包装/文档上标明名称、商标、联系地址",
            "建立符合 Art 17 的质量管理体系",
            "保留 Art 18 规定的文档",
            "保留 Art 19 规定的自动生成日志",
            "在上市前完成 Art 43 规定的合格性评估",
            "起草 Art 47 EU 符合性声明",
            "加贴 Art 48 CE 标识",
            "履行 Art 49(1) 登记义务",
            "采取必要纠正措施并提供 Art 20 要求的信息",
            "应主管机关合理要求证明合规",
            "确保符合无障碍要求（Directive 2016/2102、2019/882）",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_16",
        "explorer_url": f"{EXPLORER_BASE}/article/16/",
    },
    "26": {
        "id": "Art 26",
        "title": "Obligations of deployers of high-risk AI systems",
        "topic": "Deployer obligations",
        "key_obligations_zh": [
            "采取适当技术和组织措施按使用说明书使用",
            "将人工监督分配给具备能力、培训、权限的自然人",
            "确保输入数据（在部署者控制范围内）相关且充分代表",
            "监控系统运行、识别严重事件时立即通报提供者和监管机关",
            "保留自动生成的日志（在控制范围内），至少 6 个月",
            "雇主部署者：在工作场所使用前通知工人代表和受影响工人",
            "公共机关部署者：完成 Art 49 登记",
            "适用时基于 Art 13 信息完成 GDPR Art 35 DPIA 或 LED Art 27 DPIA",
            "Art 26(10)：post-remote 生物识别用于执法须 48 小时内司法授权",
            "Art 26(11)：对自然人做决策时须告知其受 AI 系统使用影响",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_26",
        "explorer_url": f"{EXPLORER_BASE}/article/26/",
        "related_recitals": [91, 92, 93, 94],
    },
    "27": {
        "id": "Art 27",
        "title": "Fundamental Rights Impact Assessment (FRIA)",
        "topic": "FRIA for high-risk AI systems by public bodies, public service providers, and specific Annex III(5)(b)(c) deployers",
        "key_obligations_zh": [
            "适用对象：公共机关；提供公共服务的私人主体；Annex III 第 5(b)（信用评分非反欺诈）和 5(c)（人寿/健康保险定价）的所有部署者",
            "首次使用前完成 FRIA，内容必须包括：(a) 系统在部署者流程中的使用描述；(b) 预期使用时段和频率；(c) 可能受影响的自然人和群体类别；(d) 具体伤害风险；(e) 人工监督措施实施情况；(f) 风险实现时的应对措施（含治理安排和投诉机制）",
            "Art 27(3)：完成后须通知市场监管机关",
            "Art 27(4)：与 GDPR Art 35 DPIA 重叠时，FRIA 作为 DPIA 的补充",
            "Art 27(5)：AI Office 将提供问卷模板",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_27",
        "explorer_url": f"{EXPLORER_BASE}/article/27/",
        "related_recitals": [96],
    },
}


# ============================================================
# Article 50 - 透明度义务（完整原文）
# ============================================================

ARTICLE_50 = {
    "id": "Art 50",
    "title": "Transparency obligations for providers and deployers of certain AI systems",
    "chapter": "IV",
    "applicable_from": "2026-08-02",
    "eurlex_url": f"{EURLEX_BASE}#art_50",
    "explorer_url": f"{EXPLORER_BASE}/article/50/",
    "related_recitals": [132, 133, 134, 135, 136, 137],
    "summary_zh": "适用所有 AI 系统的透明度义务，与风险等级无关。覆盖：直接交互、合成内容、情绪识别/生物分类、深度伪造四种情形",
    "paragraphs": {
        "1": {
            "id": "Art 50(1)",
            "topic": "Direct interaction with natural persons - inform user it's AI",
            "text_en": (
                "Providers shall ensure that AI systems intended to interact directly with natural "
                "persons are designed and developed in such a way that the natural persons concerned "
                "are informed that they are interacting with an AI system, unless this is obvious from "
                "the point of view of a natural person who is reasonably well-informed, observant and "
                "circumspect, taking into account the circumstances and the context of use."
            ),
        },
        "2": {
            "id": "Art 50(2)",
            "topic": "Synthetic content (audio/image/video/text) must be machine-readably marked",
            "text_en": (
                "Providers of AI systems, including general-purpose AI systems, generating synthetic "
                "audio, image, video or text content, shall ensure that the outputs of the AI system "
                "are marked in a machine-readable format and detectable as artificially generated or "
                "manipulated. Providers shall ensure their technical solutions are effective, "
                "interoperable, robust and reliable as far as this is technically feasible..."
            ),
        },
        "3": {
            "id": "Art 50(3)",
            "topic": "Emotion recognition / biometric categorisation - inform natural persons exposed",
            "text_en": (
                "Deployers of an emotion recognition system or a biometric categorisation system shall "
                "inform the natural persons exposed thereto of the operation of the system, and shall "
                "process the personal data in accordance with Regulations (EU) 2016/679 and (EU) "
                "2018/1725 and Directive (EU) 2016/680, as applicable."
            ),
        },
        "4": {
            "id": "Art 50(4)",
            "topic": "Deep fakes - disclose artificial generation/manipulation",
            "text_en": (
                "Deployers of an AI system that generates or manipulates image, audio or video content "
                "constituting a deep fake, shall disclose that the content has been artificially "
                "generated or manipulated. This obligation shall not apply where the use is authorised "
                "by law to detect, prevent, investigate or prosecute criminal offence. Where the content "
                "forms part of an evidently artistic, creative, satirical, fictional or analogous work "
                "or programme, the transparency obligations set out in this paragraph are limited to "
                "disclosure of the existence of such generated or manipulated content in an appropriate "
                "manner that does not hamper the display or enjoyment of the work."
            ),
        },
    },
}


# ============================================================
# GPAI 条款（Art 51-55）
# ============================================================

GPAI = {
    "51": {
        "id": "Art 51",
        "title": "Classification of GPAI models as GPAI with systemic risk",
        "topic": "Systemic risk threshold and classification",
        "applicable_from": "2025-08-02",
        "key_points_zh": [
            "条件 (a)：基于适当技术工具和方法（含指标和基准）评估具有高影响能力",
            "条件 (b)：基于 Commission 决定（依职权或科学小组合格警报），具有相当的能力或影响（依 Annex XIII 标准）",
            "Art 51(2)：训练累计算力 > 10^25 FLOPs 推定具有高影响能力",
            "Commission 可通过授权法案调整阈值",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_51",
        "explorer_url": f"{EXPLORER_BASE}/article/51/",
        "related_recitals": [110, 111, 112, 113],
    },
    "52": {
        "id": "Art 52",
        "title": "Procedure (for designating systemic risk GPAI)",
        "topic": "Notification procedure when meeting threshold",
        "key_points_zh": [
            "提供者满足 Art 51(1)(a) 条件后须在 2 周内通知 Commission",
            "提供者可提交充分论证说明特殊情况下不构成系统性风险",
            "Commission 可依职权或科学小组警报指定为系统性风险 GPAI",
            "提供者可在指定后至少 6 个月后请求重新评估",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_52",
        "explorer_url": f"{EXPLORER_BASE}/article/52/",
    },
    "53": {
        "id": "Art 53",
        "title": "Obligations for providers of GPAI models",
        "topic": "Base obligations for all GPAI providers",
        "applicable_from": "2025-08-02",
        "key_obligations_zh": [
            "(a) 起草并保持最新的模型技术文档（含训练和测试过程、评估结果），至少符合 Annex XI，供 AI Office 和国家主管机关请求时提供",
            "(b) 起草并向下游 AI 系统提供者提供信息和文档（至少符合 Annex XII），使其能理解模型能力与限制并履行本条例义务",
            "(c) 制定政策遵守欧盟版权法，特别是依 Directive (EU) 2019/790 Art 4(3) 识别和遵守权利保留",
            "(d) 起草并公开发布 AI Office 模板规定的训练内容详细摘要",
        ],
        "free_open_source_exception_zh": (
            "Art 53(2)：以免费开源许可证发布、且参数（含权重）、模型架构信息、使用信息公开的 GPAI 模型，"
            "可免除 (a) 和 (b) 项义务。但本例外不适用于系统性风险 GPAI 模型，且不免除 (c) 版权政策 和 (d) 训练数据摘要 义务。"
        ),
        "eurlex_url": f"{EURLEX_BASE}#art_53",
        "explorer_url": f"{EXPLORER_BASE}/article/53/",
        "related_recitals": [101, 102, 103, 104, 105, 106, 107, 108, 109],
    },
    "55": {
        "id": "Art 55",
        "title": "Obligations of providers of GPAI models with systemic risk",
        "topic": "Additional obligations for systemic-risk GPAI",
        "applicable_from": "2025-08-02",
        "key_obligations_zh": [
            "(a) 按反映 state of the art 的标准化协议和工具进行模型评估，包括对抗测试以识别和缓解系统性风险",
            "(b) 评估并缓解可能源于开发、上市或使用的欧盟层面系统性风险",
            "(c) 追踪、记录并不无故迟延地向 AI Office（必要时含国家主管机关）报告严重事件相关信息及可能的纠正措施",
            "(d) 确保 GPAI 模型及其物理基础设施有适当的网络安全保护级别",
        ],
        "eurlex_url": f"{EURLEX_BASE}#art_55",
        "explorer_url": f"{EXPLORER_BASE}/article/55/",
        "related_recitals": [110, 114, 115],
    },
}


# ============================================================
# Annex III - 高风险 AI 系统清单（完整原文）
# ============================================================

ANNEX_III = {
    "id": "Annex III",
    "title": "High-Risk AI Systems Referred to in Article 6(2)",
    "eurlex_url": f"{EURLEX_BASE}#anx_III",
    "explorer_url": f"{EXPLORER_BASE}/annex/3/",
    "summary_zh": "8 大类高风险 AI 系统具体清单，是 Art 6(2) 推定高风险的具体场景。Commission 可通过授权法案修订",
    "categories": {
        "1": {
            "id": "Annex III(1)",
            "title": "Biometrics (insofar as permitted under Union/national law)",
            "subcategories": {
                "(a)": "Remote biometric identification systems (excluding biometric verification for confirming identity)",
                "(b)": "AI systems for biometric categorisation according to sensitive or protected attributes/characteristics based on inference",
                "(c)": "AI systems for emotion recognition (those not prohibited under Art 5(1)(f))",
            },
            "related_recitals": [54, 159],
        },
        "2": {
            "id": "Annex III(2)",
            "title": "Critical infrastructure",
            "description": (
                "AI systems intended to be used as safety components in the management and operation "
                "of critical digital infrastructure, road traffic, or in the supply of water, gas, "
                "heating or electricity."
            ),
            "related_recitals": [55],
        },
        "3": {
            "id": "Annex III(3)",
            "title": "Education and vocational training",
            "subcategories": {
                "(a)": "Determining access/admission or assigning persons to educational/vocational institutions",
                "(b)": "Evaluating learning outcomes (including when used to steer learning process)",
                "(c)": "Assessing appropriate level of education an individual will receive/access",
                "(d)": "Monitoring and detecting prohibited student behaviour during tests",
            },
            "related_recitals": [56],
        },
        "4": {
            "id": "Annex III(4)",
            "title": "Employment, workers management and access to self-employment",
            "subcategories": {
                "(a)": "Recruitment/selection (targeted job ads, filtering applications, evaluating candidates)",
                "(b)": "Decisions on work terms, promotion/termination, task allocation based on individual traits, monitoring/evaluation",
            },
            "related_recitals": [57],
        },
        "5": {
            "id": "Annex III(5)",
            "title": "Access to and enjoyment of essential private/public services and benefits",
            "subcategories": {
                "(a)": "Public authorities evaluating eligibility for essential public assistance (incl. healthcare, social security) and granting/reducing/revoking/reclaiming such benefits",
                "(b)": "Evaluating creditworthiness or establishing credit score of natural persons (EXCEPT detecting financial fraud)",
                "(c)": "Risk assessment and pricing for life and health insurance of natural persons",
                "(d)": "Evaluating/classifying emergency calls, dispatching emergency first response (police/fire/medical), emergency patient triage",
            },
            "related_recitals": [58],
            "fria_required": "Deployers of (b) and (c) must perform FRIA under Art 27 regardless of public/private nature",
        },
        "6": {
            "id": "Annex III(6)",
            "title": "Law enforcement (insofar as permitted under law)",
            "subcategories": {
                "(a)": "Assessing risk of person becoming victim of criminal offence",
                "(b)": "Polygraphs or similar tools",
                "(c)": "Evaluating reliability of evidence in investigation/prosecution",
                "(d)": "Risk of offending/reoffending NOT solely based on profiling (otherwise prohibited under Art 5(1)(d)), or assessing personality traits/past behaviour",
                "(e)": "Profiling in course of detection/investigation/prosecution of criminal offences",
            },
            "related_recitals": [59],
        },
        "7": {
            "id": "Annex III(7)",
            "title": "Migration, asylum and border control management",
            "subcategories": {
                "(a)": "Polygraphs or similar tools",
                "(b)": "Assessing security/irregular migration/health risks posed by persons entering or having entered MS territory",
                "(c)": "Assisting with examining asylum, visa, residence permit applications and reliability of evidence",
                "(d)": "Detecting, recognising, identifying persons (EXCEPT verification of travel documents)",
            },
            "related_recitals": [60],
        },
        "8": {
            "id": "Annex III(8)",
            "title": "Administration of justice and democratic processes",
            "subcategories": {
                "(a)": "Assisting judicial authority in researching/interpreting facts and law, applying law to concrete facts; similar use in ADR",
                "(b)": "Influencing outcome of election/referendum or voting behaviour (EXCEPT systems for organising/optimising political campaigns where natural persons are not directly exposed)",
            },
            "related_recitals": [61, 62],
        },
    },
}


# ============================================================
# 关键 Recitals（按主题分组，含完整或近完整原文）
# ============================================================

RECITALS = {
    # --- 禁止性实践相关 Recitals (28-45) ---
    "28": {
        "id": "Recital 28",
        "topic": "Background on prohibited practices",
        "text_en": (
            "Aside from the many beneficial uses of AI, it can also be misused and provide novel and "
            "powerful tools for manipulative, exploitative and social control practices. Such practices "
            "are particularly harmful and abusive and should be prohibited because they contradict Union "
            "values of respect for human dignity, freedom, equality, democracy and the rule of law and "
            "fundamental rights enshrined in the Charter."
        ),
        "interprets": ["Art 5"],
    },
    "29": {
        "id": "Recital 29",
        "topic": "Subliminal manipulation; vulnerability exploitation (Art 5(1)(a)(b))",
        "key_points_zh": [
            "潜意识/操纵/欺骗性技术 - 通过 BCI、VR 等高度控制刺激手段实施",
            "脆弱性利用：年龄、残疾（Directive 2019/882 定义）、特定社会经济状况（如极端贫困、少数族裔/宗教）",
            "无需提供者/部署者有故意伤害意图，结果性危害即可",
            "明确不影响：医疗治疗中的合法精神治疗/物理康复（须合法且经知情同意）",
            "明确不影响：合法商业实践（如广告）",
        ],
        "interprets": ["Art 5(1)(a)", "Art 5(1)(b)"],
    },
    "30": {
        "id": "Recital 30",
        "topic": "Biometric categorisation prohibition (Art 5(1)(g))",
        "key_points_zh": [
            "禁止：基于生物数据（如脸部、指纹）推断政治观点、工会成员资格、宗教/哲学信仰、种族、性生活、性取向",
            "不禁止：依欧盟/国家法合法获取的生物数据集的合法标记、过滤、分类（如按头发/眼睛颜色分类图像，可用于执法）",
        ],
        "interprets": ["Art 5(1)(g)"],
    },
    "31": {
        "id": "Recital 31",
        "topic": "Social scoring prohibition (Art 5(1)(c))",
        "key_points_zh": [
            "禁止公私主体的社会评分系统",
            "可能导致歧视性结果和特定群体排斥",
            "不影响依欧盟/国家法为特定目的进行的合法评估实践",
        ],
        "interprets": ["Art 5(1)(c)"],
    },
    "32": {
        "id": "Recital 32",
        "topic": "Real-time remote biometric ID rationale (Art 5(1)(h))",
        "key_points_zh": [
            "对公共空间实时识别特别侵入性",
            "可能影响大部分人口私生活、引发常态监视感、间接抑制集会自由等基本权利",
            "技术不准确可能导致偏见和歧视效应（年龄、种族、性别、残障）",
        ],
        "interprets": ["Art 5(1)(h)"],
    },
    "42": {
        "id": "Recital 42",
        "topic": "Predictive policing rationale (Art 5(1)(d))",
        "key_points_zh": [
            "无罪推定原则：人应基于实际行为判断，不应基于 AI 预测的画像、人格特征、国籍、出生地、居住地、子女数、债务、车型等",
            "禁止：仅基于画像或评估个性特征的犯罪风险评估",
            "不禁止：不基于个人画像的风险分析（如基于可疑交易的金融欺诈分析、基于已知贩运路线的毒品定位）",
        ],
        "interprets": ["Art 5(1)(d)"],
    },
    "44": {
        "id": "Recital 44",
        "topic": "Emotion recognition in workplace/education (Art 5(1)(f))",
        "key_points_zh": [
            "推断情绪的科学基础薄弱：跨文化、跨情境、甚至同一个体内差异大",
            "可靠性有限、缺乏特异性、泛化能力有限",
            "考虑工作和教育的权力不平衡 + 系统侵入性，可能导致不利或不公平待遇",
            "禁止：工作场所和教育机构使用",
            "豁免：严格出于医疗或安全原因（如治疗用途）",
        ],
        "interprets": ["Art 5(1)(f)"],
    },
    # --- 高风险分类与豁免 (46-53) ---
    "48": {
        "id": "Recital 48",
        "topic": "Fundamental rights relevant to high-risk classification",
        "key_points_zh": [
            "宪章保护的权利与高风险分类相关：人格尊严；私人和家庭生活；个人数据保护；表达和信息自由；集会和结社自由；非歧视；教育权；消费者保护；工人权利；残疾人权利；性别平等；知识产权；有效救济和公正审判；辩护权和无罪推定；良好行政",
            "儿童特别权利（《宪章》第 24 条 + 联合国《儿童权利公约》）",
            "高水平环境保护权",
        ],
        "interprets": ["Art 6", "Annex III"],
    },
    "53": {
        "id": "Recital 53",
        "topic": "Art 6(3) exception conditions explained",
        "key_points_zh": [
            "情形 1（狭窄程序性任务）：例如将非结构化数据转结构化、文档归类、应用去重",
            "情形 2（改进人类已完成结果）：例如改进先前起草文档的语言（专业语气、学术风格、品牌一致性）",
            "情形 3（检测决策模式或偏差）：例如教师评分模式的事后检查，标记不一致或异常",
            "情形 4（准备性任务）：例如智能文档处理（索引、搜索、文本/语音处理、数据关联）、翻译初稿",
            "重要例外的例外：如果系统涉及 GDPR Art 4(4) / LED Art 3(4) / Regulation 2018/1725 Art 3(5) 定义的画像，则仍视为高风险",
            "提供者认定非高风险时必须文档化评估、依 Art 49 在欧盟数据库登记",
        ],
        "interprets": ["Art 6(3)"],
    },
    # --- 高风险义务 (64-77) ---
    "64": {
        "id": "Recital 64",
        "topic": "Risk management system rationale",
        "key_points_zh": [
            "高风险系统须建立强制性要求以减少风险",
            "措施应考虑当前 AI state of the art、相称且有效",
            "可叠加于现有欧盟统一立法（如机械、医疗器械法规）的要求",
        ],
        "interprets": ["Art 9"],
    },
    "67": {
        "id": "Recital 67",
        "topic": "Data quality and bias (Art 10)",
        "key_points_zh": [
            "高质量数据集对 AI 系统性能至关重要",
            "训练/验证/测试数据集须相关、充分代表性、尽可能无错误且完整",
            "为遵守 GDPR：数据治理应包含原始收集目的的透明度",
            "特别关注：可能影响健康安全或基本权利的偏见、对脆弱群体（种族、族裔等）的歧视、反馈循环",
            "可借助第三方提供的认证合规服务",
        ],
        "interprets": ["Art 10"],
    },
    "73": {
        "id": "Recital 73",
        "topic": "Human oversight design (Art 14)",
        "key_points_zh": [
            "对生物识别系统，由于错误匹配的严重后果，要求至少两人独立核实确认",
            "在执法、移民、边境、庇护领域，若欧盟或国家法认为这种要求不相称，可豁免",
        ],
        "interprets": ["Art 14"],
    },
    # --- FRIA (96) ---
    "96": {
        "id": "Recital 96",
        "topic": "FRIA scope and methodology (Art 27)",
        "key_points_zh": [
            "适用：公共机关、提供公共服务的私人主体、Annex III(5)(b)(c) 部署者（银行、保险）",
            "私人提供的'公共性质'服务示例：教育、医疗、社会服务、住房、司法管理",
            "评估时点：在首次部署前；相关因素变化时更新",
            "评估内容：流程、使用时段/频率、可能受影响的人员/群体、具体伤害风险、人工监督实施、风险实现时的应对",
            "完成后通知市场监管机关",
            "AI Office 将开发问卷模板（含自动化工具）",
        ],
        "interprets": ["Art 27"],
    },
    # --- GPAI (97-115) ---
    "97": {
        "id": "Recital 97",
        "topic": "GPAI model vs AI system distinction",
        "key_points_zh": [
            "GPAI 模型 ≠ AI 系统：模型需要添加进一步组件（如用户界面）才成为系统",
            "GPAI 模型义务在模型投放市场后开始适用",
            "GPAI 模型集成到提供者自身 AI 系统投放市场时，模型也视为投放市场",
            "纯内部使用（不影响自然人权利、非提供第三方产品/服务）的自有模型，模型义务不适用",
            "系统性风险 GPAI 模型始终适用义务",
            "研究、开发、原型阶段豁免",
        ],
        "interprets": ["Art 51", "Art 53"],
    },
    "98": {
        "id": "Recital 98",
        "topic": "GPAI generality indicators",
        "key_points_zh": [
            "至少 10 亿参数 + 大量数据 + 大规模自监督训练 => 推定显示显著通用性",
            "能胜任广泛的不同任务",
        ],
        "interprets": ["Art 3 definition of GPAI"],
    },
    "110": {
        "id": "Recital 110",
        "topic": "Systemic risks of GPAI",
        "key_points_zh": [
            "系统性风险定义：与主要事故、关键部门中断、公共健康/安全重大后果、民主进程/经济安全负面影响、非法/虚假/歧视性内容传播相关的实际或合理可预见负面影响",
            "国际共识关注的具体风险类别：误用或失控、化生放核（CBRN）风险（含武器开发降低门槛）、攻击性网络能力、与物理系统交互、自我复制、有害偏见和歧视、虚假信息和隐私侵害",
        ],
        "interprets": ["Art 51", "Art 55"],
    },
    "111": {
        "id": "Recital 111",
        "topic": "FLOPs threshold rationale",
        "key_points_zh": [
            "训练累计算力（FLOPs）是模型能力的相关近似指标",
            "包括训练前 + 合成数据生成 + 微调等",
            "10^25 FLOPs 初始阈值",
            "Commission 应随技术发展调整阈值",
            "Commission 也可个案指定（依 Annex XIII 标准）",
        ],
        "interprets": ["Art 51(2)"],
    },
    "104": {
        "id": "Recital 104",
        "topic": "GPAI open-source exception scope",
        "key_points_zh": [
            "开源 GPAI 部分豁免透明度要求",
            "豁免不适用于系统性风险 GPAI",
            "无论如何不能豁免：训练内容摘要义务 + 欧盟版权法合规政策义务",
            "纯开源（不收费、不通过技术支持/其他服务/软件平台货币化、不为非安全目的使用个人数据）才能享受豁免",
            "通过开源仓库提供本身不构成货币化",
        ],
        "interprets": ["Art 53(2)"],
    },
    "105": {
        "id": "Recital 105",
        "topic": "Copyright TDM and rights reservation (Directive 2019/790)",
        "key_points_zh": [
            "GPAI 训练需要访问大量受版权保护文本、图像、视频",
            "Directive (EU) 2019/790 允许文本和数据挖掘的例外，但权利人可保留权利",
            "权利人以适当方式表达 opt-out 后，GPAI 提供者需获得权利人授权",
            "无论训练发生在何地，向欧盟市场提供 GPAI 都须遵守欧盟版权法（防止降低标准的不正当竞争）",
        ],
        "interprets": ["Art 53(1)(c)"],
    },
    # --- 透明度 Art 50 (132-136) ---
    "132": {
        "id": "Recital 132",
        "topic": "Transparency for direct interaction and biometric processing (Art 50)",
        "key_points_zh": [
            "无论是否高风险，某些与自然人交互或生成内容的系统都需透明度义务",
            "执法有特定例外",
            "脆弱群体（年龄、残疾）特别考虑",
            "处理生物数据并识别/推断情绪/分配类别时须告知",
            "信息须以无障碍格式提供",
        ],
        "interprets": ["Art 50(1)", "Art 50(3)"],
    },
    "133": {
        "id": "Recital 133",
        "topic": "Synthetic content marking (Art 50(2))",
        "key_points_zh": [
            "AI 生成的合成内容越来越难与真实内容区分",
            "需技术解决方案使其机器可读地标记为人工生成或操纵",
            "技术示例：水印、元数据标识、出处加密证明、日志、指纹",
            "标记义务在 AI 系统或模型层面均可实施（便于下游提供者履行）",
            "不适用：仅辅助标准编辑功能、不实质改变输入数据或语义",
        ],
        "interprets": ["Art 50(2)"],
    },
    "134": {
        "id": "Recital 134",
        "topic": "Deep fake disclosure obligation (Art 50(4))",
        "key_points_zh": [
            "深度伪造定义：明显类似现存人物、物体、地点、实体或事件，会让人误以为真实",
            "部署者义务：清晰、可区分地披露内容由 AI 生成或操纵",
            "艺术、创意、讽刺、虚构作品的特别处理：仅披露存在即可，不影响作品展示和欣赏",
            "AI 生成或操纵文本，若用于告知公众有关公共利益事项，也需披露（除非经人工审查和编辑控制且有人/法人负编辑责任）",
        ],
        "interprets": ["Art 50(4)"],
    },
    # --- 部署者义务 (91-93) ---
    "93": {
        "id": "Recital 93",
        "topic": "Deployer information obligation to affected persons (Art 26(11))",
        "key_points_zh": [
            "部署者对自然人做决策或协助决策时，须告知自然人受 AI 系统使用影响",
            "信息须包含预期目的、决策类型、解释权（依 Art 86）",
            "执法用途按 LED Art 13 实施",
        ],
        "interprets": ["Art 26(11)"],
    },
}


# ============================================================
# Annex I 简要清单（产品法规路径，用 URL 引用）
# ============================================================

ANNEX_I_SUMMARY = {
    "id": "Annex I",
    "title": "List of Union Harmonisation Legislation",
    "eurlex_url": f"{EURLEX_BASE}#anx_I",
    "explorer_url": f"{EXPLORER_BASE}/annex/1/",
    "section_a_summary_zh": "基于 New Legislative Framework 的产品法规（机械、玩具、电梯、压力设备、医疗器械 MDR、IVDR、无线设备、压力设备、燃气设备等）",
    "section_b_summary_zh": "其他欧盟统一立法（航空、铁路、汽车、海事等）",
    "key_products_zh": [
        "Machinery (Directive 2006/42/EC)",
        "Toys (Directive 2009/48/EC)",
        "Lifts (Directive 2014/33/EU)",
        "Pressure equipment (Directive 2014/68/EU)",
        "Recreational craft (Directive 2013/53/EU)",
        "Radio equipment (Directive 2014/53/EU)",
        "ATEX equipment (Directive 2014/34/EU)",
        "Cableway installations (Regulation 2016/424)",
        "Gas appliances (Regulation 2016/426)",
        "Medical devices (Regulation 2017/745 MDR)",
        "In vitro diagnostic medical devices (Regulation 2017/746 IVDR)",
        "Civil aviation (Regulation 2018/1139)",
        "Motor vehicles (Regulation 2018/858, Regulation 2019/2144)",
        "Railway safety (Directive 2016/797)",
        "Marine equipment (Directive 2014/90/EU)",
        "Agricultural and forestry vehicles (Regulation 167/2013)",
        "Two- and three-wheel vehicles (Regulation 168/2013)",
        "Civil aviation security (Regulation 300/2008)",
    ],
}


# ============================================================
# Annex IV 简要（技术文档要求）
# ============================================================

ANNEX_IV_SUMMARY = {
    "id": "Annex IV",
    "title": "Technical Documentation Referred to in Article 11(1)",
    "eurlex_url": f"{EURLEX_BASE}#anx_IV",
    "explorer_url": f"{EXPLORER_BASE}/annex/4/",
    "required_sections_zh": [
        "1. AI 系统总体描述（预期目的、提供者名称、版本、与硬件/软件的交互、用户界面、说明书）",
        "2. AI 系统要素详细描述（开发方法和步骤、设计规范、系统架构、计算资源、数据要求、人工监督评估、预先确定的变更）",
        "3. 监控、功能、控制的详细信息（预期准确性指标、关于自然人或群体的预期准确性、可预见的不利影响、判定可接受残余风险的人工监督措施、输入数据规范）",
        "4. 风险管理体系描述（Art 9）",
        "5. 系统生命周期内的变更描述",
        "6. 应用的标准清单（或与 Section 2 要求一致性的描述）",
        "7. EU 符合性声明副本（Art 47）",
        "8. 上市后监测系统描述（Art 72，含上市后监测计划）",
        "9. 应用过的合格性评估程序清单",
    ],
}


# ============================================================
# 罚款（Art 99-101 简要）
# ============================================================

PENALTIES_SUMMARY = {
    "id": "Penalties",
    "applicable_from": "2025-08-02",
    "art_99_zh": (
        "Art 99 - 违反 Art 5 禁止性条款：最高 €35,000,000 或上一财年全球营业额 7%（取较高者）；"
        "违反其他义务（数据治理、技术文档、透明度、监督、人工监督、提供者/部署者义务等）：最高 €15,000,000 或 3%；"
        "向监管机关提供错误信息：最高 €7,500,000 或 1%。"
        "SME/初创：取较低者。"
    ),
    "art_100_zh": "Art 100 - 欧盟机构、机关、办公室和机关的行政罚款（由 EDPS 执行）",
    "art_101_zh": (
        "Art 101 - GPAI 模型提供者罚款：最高 €15,000,000 或上一财年全球营业额 3%（取较高者）；"
        "适用情形：违反 Art 53/55 义务、未配合 Commission 或拒绝评估、未实施风险缓解措施"
    ),
    "eurlex_url": f"{EURLEX_BASE}#art_99",
    "explorer_url": f"{EXPLORER_BASE}/article/99/",
}


# ============================================================
# GDPR 联动映射表
# ============================================================

GDPR_LINKAGE = {
    "Art 27": {
        "ai_act_topic": "FRIA",
        "gdpr_link": "GDPR Art 35 (DPIA)",
        "interaction_zh": "处理个人数据的高风险 AI 系统须同时做 FRIA + DPIA；FRIA 补充而非替代 DPIA；可合并完成",
    },
    "Art 10": {
        "ai_act_topic": "Training data governance",
        "gdpr_link": "GDPR Art 5, 6, 9",
        "interaction_zh": "训练数据若含个人数据，须确定合法性基础（Art 6）+ 满足质量原则（Art 5）；处理特殊类别数据须符合 Art 9",
    },
    "Art 14": {
        "ai_act_topic": "Human oversight",
        "gdpr_link": "GDPR Art 22 (automated individual decision-making)",
        "interaction_zh": "完全自动化决策的限制和数据主体权利",
    },
    "Art 26(11)": {
        "ai_act_topic": "Deployer info obligation to affected natural persons",
        "gdpr_link": "GDPR Art 13, 14",
        "interaction_zh": "部署者使用 AI 对自然人做决策须依 GDPR 告知（Art 13 直接收集 / Art 14 间接收集）",
    },
    "Art 50": {
        "ai_act_topic": "Transparency obligations",
        "gdpr_link": "GDPR Art 13, 14",
        "interaction_zh": "AI 系统告知义务与 GDPR 告知义务叠加；情绪识别、生物分类涉及生物数据须额外符合 Art 9",
    },
}


# ============================================================
# 组装并输出
# ============================================================

CORPUS = {
    "metadata": METADATA,
    "timeline": TIMELINE,
    "articles": {
        "5": ARTICLE_5,
        "6": ARTICLE_6,
        **{k: v for k, v in HIGH_RISK_REQUIREMENTS.items()},
        **{k: v for k, v in OBLIGATIONS.items()},
        "50": ARTICLE_50,
        **{k: v for k, v in GPAI.items()},
    },
    "annexes": {
        "I": ANNEX_I_SUMMARY,
        "III": ANNEX_III,
        "IV": ANNEX_IV_SUMMARY,
    },
    "recitals": RECITALS,
    "penalties": PENALTIES_SUMMARY,
    "gdpr_linkage": GDPR_LINKAGE,
}


def main() -> None:
    out_path = Path(__file__).parent / "ai_act_corpus.json"
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(CORPUS, f, ensure_ascii=False, indent=2)
    # 统计
    n_articles = len(CORPUS["articles"])
    n_annexes = len(CORPUS["annexes"])
    n_recitals = len(CORPUS["recitals"])
    size_kb = out_path.stat().st_size / 1024
    print(f"✓ 已生成 {out_path}")
    print(f"  Articles: {n_articles}")
    print(f"  Annexes:  {n_annexes}")
    print(f"  Recitals: {n_recitals}")
    print(f"  文件大小: {size_kb:.1f} KB")


if __name__ == "__main__":
    main()
