# taxueskills × Argo 极速协作协议

> 原则：**默认零搜索（默会能答不联网）；需外部实时事实、行业数据、官方规则、口碑比价或原著核验时，统一走 `argo` 精简档，1 轮并发直出证据包。**

## 1. 子技能 → Argo 精确命令映射（强制 `--agent` 防爆上下文）

| 子技能 | 触发取证场景 | 推荐命令（优先 `--mode fast`） |
|---|---|---|
| `taxue-industry` | 行业规模/竞品/市场趋势 | `argo search --agent --mode fast "<q>"`（深研改用 `argo research --mode balanced "<q>"`） |
| `taxue-job-search` | 多平台在招岗位交叉验证 | `argo job "<岗位> <城市>"`（与腾讯脚本并发） |
| `taxue-shopping` | 真实口碑/缺点避坑/比价 | `argo search --agent --intent social "<型号> 避坑 缺点 真实评测"` |
| `taxue-diagnosis` | 商业命题核验/外部基线成功率 | `argo evidence "<核心商业/行业命题>"` |
| `taxue-insight` | 理论原著/论文/DOI 核验 | `argo search --agent --intent academic "<理论>"` / `argo cite "<doi>"` |
| `taxue-content` | 热点与平台最新官方规则 | `argo search --agent --intent news "<平台> 规则 OR <热点>"` |
| `taxue-career` | 目标公司面试/薪资/口碑 | `argo search --agent "<公司> 面试 薪资 评价"` |
| 任意单链接/公众号/PDF | 需要核验原文而非摘要 | `argo fetch "<url>"` |

## 2. 速度与 Token 硬纪律

1. **一行确定性出令**：可用 `python3 skills/taxue/scripts/taxue-router.py "<query>"`（5 µs）直接拿到 `argo_cmd`；加 `--exec-argo` 可带 10 分钟磁盘缓存直接执行并返回紧凑结果（热命中 < 2ms）。
2. **并发上限与降级**：单轮最多并发 2 条 `argo` 命令；本地无 `argo` 时自动降级 `web_search` / `web_fetch`；仍失败则明确标「待核验」，严禁编造事实。
3. **证据标注**：`argo` 返回结果按 `taxue-discipline.md` 标 A/B/C/D 来源级与核验日期（`YYYY-MM-DD`），绝不直接倾倒原始长 JSON 到回复中。
