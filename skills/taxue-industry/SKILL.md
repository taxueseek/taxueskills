---
name: taxue-industry
version: "4.1.0"
description: |
  行业研究 + 用户研究。假设驱动、标注来源可靠度、输出认知地图与可复用面板。
  触发: 行业、赛道、竞争、市场、趋势；用户研究、用户画像、目标用户、persona、访谈、为谁而做；竞品分析、市场调研。
  EN: "industry research", "market analysis", "competitor analysis", "user research", "target audience", "persona".
  不适用: 商业判断/值不值得做 → diagnosis；职业方向选择 → career。
---

# taxue-industry：行业研究 + 用户研究

假设驱动，标来源可靠度（高/中/低），输出认知地图与结构化面板；够用就停（L1 不做 L2 事），对标找值得模仿的，传播看结构。

## 参考文件（按需读，不预加载）

- **用户层 7 步**：`references/clarify-requirements.md` → `references/plan-research.md` → `references/search-profiles.md` → `references/social-scan.md` → `references/build-persona.md` → `references/interview-focus-group.md` → `references/report-and-panel.md`；契约 `references/panel-schema.md`
- **商业层 4 域**：`references/business-research.md`、`references/market-analysis.md`、`references/competitor-analysis.md`、`references/pricing-strategy.md`、`references/go-to-market.md`；契约 `references/business-panels.md`
- **写法参考**：`references/hypothesis-examples.md`、`references/output-templates.md`

## 行业研究分层（先简确认深度/范围/偏好，默认 L1）

- **L1 概览（~10m）**：搜基本面+趋势 → 行业名片，末尾必附来源可信度声明（独立来源数、权威/推断条数、数据年份）。
- **L2 深度（~30m）**：L1 → 3-5 个假设树 → 正反证据 → 认知地图（规模/格局/产业链/关键成功因素/风险机会）。
- **L3 商业判断**：基于 L2 答值不值得进、怎么进、回报与风险。
- 范围：时间（当前/近3年/历史）、地域（全球/中国/特定）、细分；偏好：数据/框架、对比/单挖。

## 双层研究与面板资产

**原则：先用户后商业；先查 `~/.taxue/panels/index.json` 复用，再开新研究。**
面板落盘 `~/.taxue/panels/`：`{slug}.json`（用户 7 维）、`market-{slug}.json`（TAM/SAM/SOM+verdict）、`competitors-{slug}.json`（拆解+机会矩阵）、`gtm-{slug}.json`（北极星+VP+渠道）、`index.json`（注册表）。定价洞察回写用户面板。
校验：`python3 scripts/validate_panel.py ~/.taxue/panels/`（退 0 通过；`panel_type` 限 `user/market/competitor/gtm`，`confidence` 限 `L1/L2/L3`；支持 `--init`、`--self-test`）。

## Outcome Contract 与质量门

- **Outcome Contract**：产出认知地图 / 用户或商业面板；完成标准为结论标来源与可靠度、面板过 schema 校验落盘；不做快诊（→ `diagnosis`）与技术综述（→ `rw-research`）。
- **质量门**（输出前自查）：1) 有今天能做的验证动作？2) 「可能」不写成「一定」（改「待验证」）；3) 单立场补反方视角；4) 删「综合来看/各方面」并具体化。

## 反模式声明

- **失败 1：跳过澄清直接开搜** → 先走 ① 澄清出研究简报。
- **失败 2：有面板不查** → 先查 `~/.taxue/panels/index.json`，命中即复用。
- **失败 3：画像无证据** → 每条标 `evidence`，无证据标「推断」+ 低置信。
- **失败 4：置信度不足强出报告** → L1 关键假设须走 ⑥ 访谈验证，L2+ 再发结论。

## DO NOT

不做商业快诊（→ `diagnosis`）、技术文献综述（→ `rw-research`）、投资分析（→ `invest`）；不做无源断言；不跳 `index.json` 复用检查。

## 共享规则

继承 `../taxue/references/shared-rules.md`：**结果优先**、**证据来源**（禁无源断言）、语言与通用 DO NOT。

*taxue-industry v4.1.0*
