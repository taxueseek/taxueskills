# 竞品分析（`competitor` 面板）

核心三问：谁在竞争（直接/间接/潜在）、怎么打（定位/定价/渠道/增长）、差异化机会在哪。

## 分层与拆解字段

- **三层**：直接竞品（同问题同人群）、间接竞品（同问题不同方式）、潜在竞品（巨头/上下游）。
- **拆解字段**：`name`、`positioning`、`target_user`（对照用户面板）、`pricing`、`channels`、`strengths[]`、`weaknesses[]`（须来自用户差评/吐槽/数据）、`evidence[]`。

## 差异化矩阵与纪律

把用户面板痛点/动机 × 各竞品覆盖情况制表：**机会 = 用户有需求 + 竞品空白**。
面板 schema 见 `business-panels.md`（`slug: competitors-*`、`competitors[]`、`opportunity_matrix`、`verdict`）。
纪律：直接+间接 ≥3 个竞品；弱点须有证据；差异化须可执行（「在最痛空白做到最好」而非「更好」）；信息超 3 个月须注明时间。
**停止条件**：≥3 竞品完整拆解、需求×竞品矩阵填完、有明确差异化 `verdict`。
