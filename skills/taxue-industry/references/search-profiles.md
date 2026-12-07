# ③ 搜索画像

出口：已有证据汇总与缺口清单。数据入口：`{个人记忆}` = `entries.industry_memory`，`{研究资料}` = `entries.industry_research`（读 `~/.taxue/config.json`，规范见 `../taxue/references/vault.md`；未配置则跳过内部资产）。

## 数据源优先级

1. **内部资产（先查）**：`panels/index.json` → `{个人记忆}` → `{研究资料}` → 项目内 `research/`、`insights/`。
2. **公开数据（按需）**：行业报告（艾瑞/QuestMobile/Gartner）、电商评价（京东/淘宝）、应用商店评论（App Store/应用宝）、问答（知乎/小红书）、新闻与财报。
3. **网络工具**：`argo` CLI（优先，多引擎 TF-IDF 路由）→ `web_search`/`web_fetch` → 平台抓取（见 `social-scan.md`）。

## 汇总格式与停止条件

分三段：**内部资产**（来源/要点/可信度）、**公开数据**（链接/要点/可信度）、**证据缺口**。
原则：每条标来源与分级（一手/二手/传闻）；事实直引、推断标「推断自…」；定位缺口即停。
**停止条件**：内部资产已穷尽、缺口明确 → 进 ④ 社媒扫描。
