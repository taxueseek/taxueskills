# ④ 扫描社交媒体

出口：`corpus/` 原始语料（MD 表或 JSONL，每条带 URL）。

| 平台 | 人群与看点 | 获取 |
|------|-----------|------|
| 小红书 | 年轻女性/消费（笔记/评论/种草） | xiaohongshu-fetch / browser |
| 知乎 | 高知/职业/投资（回答/争议） | zhihu 技能 |
| 微博 | 泛大众/热点情绪 | browser / webbridge |
| Reddit / X | 海外极客/科技/KOL | web_fetch / argo |
| 电商评论 / Discord | 真实购买评价 / 垂直深度讨论 | web_fetch / browser |

**字段**：`platform`、`source_url`、`author_segment`、`raw_quote`（原文不改写）、`sentiment(正/中/负)`、`theme`、`date`。
**原则与停止**：只收原文不改写；重话术轻泛观点；覆盖正反两面防确认偏误；**≥20 条**且覆盖主要子群 → 进 ⑤。
