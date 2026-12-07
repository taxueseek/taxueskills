# 商业面板 Schema（`market / competitor / gtm`）

校验：`scripts/validate_panel.py`。通用顶层：`schema_version("1.0")`、`panel_type(user|market|competitor|gtm)`、`slug`、`name`、`created`、`updated`、`confidence(L1|L2|L3)`、`evidence[]`、`payload{}`。

| 类型 / 前缀 | `payload` 字段 | 必填校验 |
|------------|---------------|---------|
| `user` / 任意 | 见 `panel-schema.md` 7 维 | 7 维校验 |
| `market` / `market-*` | `tam{value,source,year}`、`sam/som{value,source,note}`、`trend(增长中\|平稳\|萎缩)`、`drivers[]`、`risks[]`、`verdict` | `tam` + `verdict` |
| `competitor` / `competitors-*` | `competitors[{name,positioning,pricing,strengths[],weaknesses[],evidence[]}]`、`opportunity_matrix{痛点:{竞品:bool,us:str}}`、`verdict` | ≥1 竞品 + `verdict` |
| `gtm` / `gtm-*` | `north_star_market`、`north_star_persona`、`value_proposition{for,who,that,unlike}`、`channels[{platform,content,evidence}]`、`launch_metrics[]`、`timeline("30-60-90")` | `north_star_market` + `value_proposition` |

全类型必填 `confidence` 与 `evidence`。竞品/GTM 引用用户面板（需求矩阵与 `language`）；市场趋势可回写用户 `motivations`。
