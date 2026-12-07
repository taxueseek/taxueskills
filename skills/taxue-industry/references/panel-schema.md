# 用户面板 Schema（`panel_type: user`）

校验：`scripts/validate_panel.py`。落盘：`panels/<slug>.json`（`slug` 匹配 `^[a-z0-9-]+$`）。

- **顶层**：`schema_version("1.0")`、`slug`、`name`、`created`、`updated`、`confidence(L1|L2|L3)`、`reuse_scenarios[]`、`dimensions{}`、`sources[]`、`evidence_log[]`。
- **7 维**（每维含 `summary` + 非空 `attributes[{name,value,evidence,confidence}]`）：`identity`、`pain_points`、`motivations`、`behaviors`、`decision_path`、`language`、`anti_persona`。
- **`evidence_log[]`**：`{id, type, source_url, quote, captured}`，其 `id` 均须被 `dimensions` 引用。
- **置信度**：`L1` 仅二手桌面、`L2` 含一手访谈/小组 ID、`L3` 多源交叉+量化（如问卷 N=50）。
- **校验**：`schema_version=="1.0"`、`slug` 正则、7 维齐全、每维 `attributes` 非空且带 `evidence`、`confidence` 合法、证据 ID 一致。schema 变更须同步升级 `schema_version` 与脚本。
