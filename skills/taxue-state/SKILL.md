---
name: taxue-state
version: "4.1.0"
description: |
  状态存档 + 笔记归档。save 保存、restore 恢复、decide 记决策供复盘。只做记录、存取、追踪，不做诊断分析。
  When to use / 适用场景: 保存、存档、记下来、记一下；继续上次、接着上次、恢复、上次到哪了；记下这个决定、记录决策、复盘。
  EN: "save state", "resume last session", "where were we", "log this decision", "review".
  Not for / 不适用: 任何分析、诊断或方案 → 走对应分支。
---

# taxue-state：状态存档 + 笔记归档

> 不做诊断分析，只做记录、存取、追踪。

## 三种模式

- **save（保存/存档）**：无实质内容则答「现在没什么可存的，先做诊断再来」。提 ≤20 字名词标题，写 `~/.taxue/sessions/{项目名}/{YYYYMMDD-HHMMSS}-{标题}.md`（项目名=`basename $(pwd)` 非 `[a-z0-9-]` 换 `-`）。
  - Frontmatter：`slug`/`timestamp`(ISO 8601 带时区)/`title`/`source_skill`/`status`(`in-progress|resolved|abandoned`)/`next_skill`/`memory_tier`(`permanent|periodic|once`)。
  - 正文 5 节：`用户主诉`、`已得出的结论`、`已否决的方向`(含理由)、`待验证假设`、`下一步`。
- **restore（继续上次/恢复）**：`ls ~/.taxue/sessions/ | head -10`，读最近档并报「上次聊到 {标题}，结论是 {结论}。继续哪一步？」。
- **decide（记决策/复盘）**：`mkdir -p ~/.taxue/decisions`，写 `~/.taxue/decisions/{YYYYMMDD}-{决策标题}.md`。
  - Frontmatter：`timestamp`/`decision`/`context`/`alternatives`/`expected_outcome`/`review_date`；正文 3 节：`决策理由`、`被否决的选项`(含理由)、`复盘标准`(对/错判据)。

## 笔记归档（按需加载）

仅提到笔记归档/原子笔记时读 `references/note-archive.md`（数据源与 `scripts/archive_notes.py` 用法）。

## 输出前质量门（强制自查）

1. 有明确下一步或可验证动作？无→补。 2. 「可能」写「一定」？改「待验证」。 3. 保留反方/被否决项？无→补。 4. 模糊词？具体化。

## 反模式声明

- **失败 1：无内容硬存** → 直接告知先诊断再来，不建空档。
- **失败 2：存档塞长分析** → 只记结论/否决/假设/下一步，存档是索引。
- **失败 3：restore 重诊断** → 只恢复上下文并问继续哪一步。
- **失败 4：决策缺复盘标准** → 必写复盘标准与 `review_date`。

## DO NOT

任何分析/诊断/方案 → 对应分支；情绪 → `calm`；创作/素材 → `content`/`learn`。

## 共享规则与 Outcome Contract

继承 `../taxue/references/shared-rules.md`（**结果优先**、**证据来源**、语言与通用 DO NOT）。
- **Outcome Contract**：产出规范存档、恢复摘要或含复盘标准的决策记录，落盘可续；不做诊断分析。

*taxue-state v4.1.0*
