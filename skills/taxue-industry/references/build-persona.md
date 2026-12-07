# ⑤ 构建画像

出口：`panels/<audience-slug>.json`（过 `panel-schema.md` 与 `scripts/validate_panel.py`）。
流程：语料（≥20 条）→ 主题聚类（痛点/动机/行为/语言/决策）→ 7 维填证 → JSON 草案。

- **7 维**：`identity`（身份场景：自述/资料）、`pain_points`（抱怨/放弃：负面评论）、`motivations`（目标/渴望：求助帖）、`behaviors`（工具/习惯：使用分享）、`decision_path`（注意→搜索→比较→行动：购买分享）、`language`（原话/用词：评论原文）、`anti_persona`（排除人群：边界证据）。
- **置信度**：`L1` 仅桌面（不可发布，需 ⑥）；`L2` 访谈/小组验过（可发布）；`L3` 多源交叉+量化（可跨项目复用）。
- **纪律与停止**：每条标 `evidence`（URL/访谈 ID），无证标 `"推断"`+低置信，禁把假设当事实；7 维全填、每维 ≥2 证据、校验通过即停。
