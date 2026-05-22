# EU AI Act 合规筛查工具 v3

法规语料库驱动的 EU AI Act 合规初筛工具。决策树问卷 + LLM grounding + 引用校验 + EUR-Lex 可点击链接。

## 文件结构

```
eu-ai-act-prototype/
├── app.py                  # Streamlit 主程序
├── build_corpus.py         # 法规语料库构建器（律师/合规可编辑）
├── ai_act_corpus.json      # 自动生成的法规语料库（不要手改）
├── requirements.txt        # streamlit + openai
└── README.md
```

## v3 vs v2 vs v1

| 维度 | v1（纯规则） | v2（system prompt 硬编码法条） | **v3（语料库驱动）** |
|---|---|---|---|
| 法规内容来源 | 关键词列表 | 硬编码字符串（中文摘要） | 外部 JSON（含官方英文原文 + 中文解释） |
| 可由非技术人员维护 | ❌ | ❌ | ✅ 编辑 `build_corpus.py` 即可 |
| EUR-Lex 链接 | ❌ | ❌ | ✅ 自动渲染 |
| Recitals 解释力 | ❌ | ❌ | ✅ 23 条关键 Recitals 注入 |
| 引用校验白名单 | N/A | 手写硬编码 | ✅ 从语料库动态生成 |
| Annex III 子类 | 简单关键词 | 文本描述 | ✅ 结构化 + 决策树 |
| GDPR 联动 | ❌ | 文本提示 | ✅ 结构化映射表 |
| 时间线感知 | ❌ | ✅ | ✅ |
| 防幻觉 | ✅ 但僵化 | ⚠️ 部分 | ✅ 多层 |

## 部署

### 本地运行

```bash
pip install -r requirements.txt
streamlit run app.py
```

### Streamlit Cloud

直接 push 到 GitHub，在 Streamlit Cloud 选 `app.py` 作为入口。需要在 Secrets 里管理 API Key（生产环境别让用户输入 key）。

## 维护法规内容

**所有条文内容都在 `build_corpus.py` 中**。修改流程：

1. 编辑 `build_corpus.py` 中的 `ARTICLE_5` / `ANNEX_III` / `RECITALS` 等字典
2. 运行 `python build_corpus.py` 重新生成 `ai_act_corpus.json`
3. 提交 PR，可被律师/合规 review（diff 在 Python 字典层面，便于阅读）

新增条款的步骤：

```python
# 在 build_corpus.py 中
NEW_ARTICLE = {
    "id": "Art 99",
    "title": "Penalties",
    "eurlex_url": f"{EURLEX_BASE}#art_99",
    "key_obligations_zh": ["..."],
}

# 加到 CORPUS["articles"] 字典里
CORPUS["articles"]["99"] = NEW_ARTICLE
```

引用白名单 (`build_valid_citations`) 会自动包含新条款 ID。

## 语料库当前覆盖范围

- **Articles**: 5, 6, 9-16, 26, 27, 50, 51-55（共 17 条，覆盖核心义务）
- **Annexes**: I（产品法规清单概要）、III（高风险 8 大类完整）、IV（技术文档要求概要）
- **Recitals**: 23 条关键解释性条款（28-44 禁止性、48-53 高风险分类、64-77 高风险义务、96 FRIA、97-115 GPAI、132-136 透明度）
- **GDPR 联动**: Art 10/14/26(11)/27/50 与对应 GDPR 条款

未覆盖（v4 可补）：
- Art 1-4, 7, 17-25, 28-49, 56-113（治理、市场监管、罚款的细节）
- Annex II, V-XIII
- 各国 DPA 指引、AI Office 实施指南
- 中文官方译本（目前 zh 摘要由我撰写）

## 防幻觉机制（4 层）

1. **system prompt 灌输**：~15K 字符的法规摘要注入 system message
2. **硬指令**：要求"只能基于摘要回答，不得凭记忆补充"
3. **低温度**：`temperature=0.2`
4. **后置校验**：用正则提取所有 `[Art X(Y)]` 引用，比对从语料库自动生成的白名单，超出标红警告

## 已知限制

- **DeepSeek 模型对欧盟法律的覆盖深度有限**：依赖 in-context grounding 弥补；如预算允许，建议升级为 Claude/GPT 提升复杂场景的推理质量
- **API Key 由用户输入**：仅适合个人 demo；生产环境需后端持有 + 配额管理
- **法规会更新**：AI Office 持续发布实施指南，需要定期更新语料库
- **本工具不是法律建议**：仅作为合规初筛和头脑风暴起点

## 下一步（v4 候选）

按 ROI 排序：

1. 接 EUR-Lex 官方 XML（CELEX 32024R1689）自动同步条文更新
2. PDF/Word 报告导出（含时间戳、版本号、可被律师存档）
3. 多语言输出（DE、FR）以便给欧盟当地合规团队使用
4. Annex IV 技术文档生成器（基于评估结果自动起草框架）
5. 接入 AI Office 实施指南 + 各国 DPA 决定的 RAG（需要 vector DB）
6. 多模型对比：同一问题问 DeepSeek + Claude + GPT，标记分歧供律师注意
