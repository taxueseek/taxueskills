# taxue skills — 踏雪决策系统

遇到拿不准的事（比如换工作、做重大选择、研究新行业、买大件避坑，或者面对一团麻的现状不知从哪下手），直接问 AI 往往只会得到泛泛而谈的建议清单。

**踏雪决策系统**把 12 套经过实战打磨的分析方法打包进一个总入口：你只需要用大白话提问，系统会自动匹配最合适的思考框架，带你一步步理清现状、避开盲区，最终落到明确可执行的下一步。在此之外，仓库还收录了 2 个独立技能（创作者手册、教培方法论）和 1 个杂项技能（网络梗解读）。

> **1 entry point + 12 specialized skills**, plus 2 standalone skills (`taxue-creator-handbook`, `taxue-edu`) and 1 misc skill (`meme-interpreter`). Describe your situation in plain language — the system routes your question to the right decision framework and turns vague dilemmas into concrete next steps.

## 近期重点改进 / Recent Upgrades (v3.6.0)

从 v3.5.5 至今，项目完成了一轮面向「低上下文开销、可验证取证、深度方法论按需加载」的全面升级：

- **全系列上下文压缩 72%**：13 个核心技能的 `SKILL.md` 总行数从 3079 行精简至 863 行（总入口 `taxue` 从 333 行压至 93 行，12 个子技能均控制在 48–88 行），长篇框架拆入 `references/` 按需读取，显著降低每次调用的 Token 消耗与响应延迟。
- **确定性快速路由与外部取证桥接**：新增 `skills/taxue/scripts/taxue-router.py`（亚毫秒级零 LLM 预编译路由器）与 `skills/taxue/references/argo-bridge.md`（默认零搜索；遇到实时事实、行业数据、口碑比价或原著核验时按子技能映射 1 轮并发取证）。
- **六大深度方法论内化进子技能**：
  - `taxue-diagnosis` 新增 `references/major-decision.md`（重大决策与单向门流程：先分可逆性，事先写下判错条件）；
  - `taxue-solve` 新增 `references/question-spec.md`（问题说明书与 Agent 可解性审计：好问题五项检查与自动化边界判定）；
  - `taxue-insight` 新增 `references/theory-trace.md`（理论溯源与案例重释：先审命题再选理论，匹配度优先）；
  - `taxue-content` 新增 `references/style-and-deai.md`（6 维风格提取、提示词编译与去 AI 味）与 `references/creator-ops-and-comments.md`（创作者经营战略、跨领域品牌与评论区弹药）；
  - `taxue-build` 新增 `references/ai-leverage.md`（AI 活用四层框架：把 AI 当作认知带宽放大器）。
- **个人知识库（Vault）治理工具**：新增零第三方依赖脚本 `skills/taxue/scripts/taxue-kb-audit.py`，支持个人知识库只读审计、轻量巡检与导航草稿生成。
- **求职检索引擎性能与安全加固**：`taxue-job-search` 新增共享 HTTP 客户端 `scripts/_tencent_api.py`，内置 SSRF 校验、DNS 缓存、磁盘 TTL 缓存与并发池。
- **独立技能扩充**：新增 `taxue-creator-handbook`（8 平台规则与来源核验、定位、跨平台适配与商业化）与 `taxue-edu`（教培教学、单店经营与合规红线 MECE 三路径）。
- **Prompt 审计与仓库清理**：移除跨宿主与已失效技能引用，去掉无来源硬阈值改为语义分档，清理历史备份与 `__pycache__` 缓存并补充 `.gitignore`。

## 它能帮你做什么 / What It Covers

不需要记住任何命令，装好后直接跟 AI 对话即可。根据你的问题类型，总入口会自动调用对应的子技能：

| Skill | Version | 适用场景 | 示例提问 (EN) |
|---|---|---|---|
| [taxue](skills/taxue/) | 3.6.0 | **总入口**：三问对齐、确定性路由、多视角并行聚合与 Argo 取证桥接 | "stuck", "help me decide" |
| [taxue-diagnosis](skills/taxue-diagnosis/) | 4.1.0 | **深度诊断与重大决策**：评估商业可行性、全面体检现状、单向门判错分析 | "life audit", "is this business viable" |
| [taxue-solve](skills/taxue-solve/) | 4.1.0 | **理清头绪与推进执行**：把纠结拆解成可落地步骤，含问题说明书与可解性审计 | "what should I do", "how to execute" |
| [taxue-insight](skills/taxue-insight/) | 3.4.1 | **看透本质与理论溯源**：剥离表象直指核心矛盾，审命题后匹配理论重释案例 | "what's the essence", "root cause" |
| [taxue-career](skills/taxue-career/) | 3.7.0 | **职业规划与求职全周期**：选方向、改简历、准备面试、谈薪入职与复盘 | "career change", "interview prep" |
| [taxue-job-search](skills/taxue-job-search/) | 4.1.0 | **真实在招岗位检索**：带缓存与安全校验的招聘机会筛选与 JD 抓取 | "who's hiring", "job listings" |
| [taxue-content](skills/taxue-content/) | 4.1.0 | **内容创作与传播诊断**：选题、标题、去 AI 味、风格提取、创作者经营与评论区 | "content creation", "headline" |
| [taxue-industry](skills/taxue-industry/) | 4.1.0 | **行业研究与用户洞察**：快速摸清市场格局、竞品、定价策略与用户画像 | "market analysis", "competitor analysis" |
| [taxue-learn](skills/taxue-learn/) | 4.5.0 | **系统学习新领域**：课题档案、知识原子与素材双轨沉淀、持续进阶 | "how do I learn this", "keep learning" |
| [taxue-shopping](skills/taxue-shopping/) | 4.1.0 | **消费决策与家居避坑**：线上比价查口碑、线下探店验货砍价，给明确结论 | "worth it", "best price" |
| [taxue-calm](skills/taxue-calm/) | 3.4.1 | **情绪梳理与减压**：把焦虑和内耗转化为可操作问题，诊断执行阻断回路 | "feeling anxious", "burned out" |
| [taxue-state](skills/taxue-state/) | 4.1.0 | **进度存档与复盘记录**：保存与恢复进度、记录关键决策与笔记归档 | "resume last session", "log this decision" |
| [taxue-build](skills/taxue-build/) | 4.1.0 | **经验工具化与 AI 活用**：把重复流程固化为 Skill 或模板，附 AI 四层活用框架 | "turn this into a tool" |

### 独立技能与杂项 / Standalone & Misc

以下技能暂未接入 `taxue` 总入口路由，可按需单独安装与调用：

| Skill | Version | 定位 | Trigger (EN) |
|---|---|---|---|
| [taxue-creator-handbook](skills/taxue-creator-handbook/) | 0.1.0 | **创作者手册**：覆盖知乎、小红书、抖音、B 站、公众号、视频号、X、YouTube 的平台规则（带来源分级与核验日期）、定位、跨领域个人品牌与商业化 | "creator strategy", "niche or not", "which platform first" |
| [taxue-edu](skills/taxue-edu/) | 0.1.0 | **教培方法论与机构经营**：MECE 三路径互斥，覆盖教学（15 分钟备课法）、经营（单店账：招不来、留不住、不赚钱）与合规红线清单 | "lesson plan", "training center", "education compliance" |
| [meme-interpreter](misc/meme-interpreter/) | — | **网络梗解读（杂项）**：六源检索与限流加固，快速查清网络热梗的出处、语境与用法 | "explain this meme" |

## 快速安装 / Install

- **整包安装（推荐）**：从 [Releases](../../releases) 下载 zip，或克隆仓库后将 `skills/` 下的目录复制到你的 Skill 目录（如 `~/.claude/skills/`、`~/.agents/skills/`）。
- **按需单装**：也可以只复制你最常用的单个技能目录 `skills/<name>/`（或 `misc/meme-interpreter/`）。
- **使用方式**：平时直接从 `taxue/` 总入口开始对话即可，不必记住这 13 个核心技能的名字，系统会自动把问题交给最合适的技能处理。

Recommended: start from `taxue/` — no need to memorize all 13 core skill names; it automatically picks the right sub-skill for you.

## 关联个人笔记（可选） / Personal Knowledge Base (Optional)

- **零配置直接用**：没有任何本地笔记库也能直接开箱使用，所有分析记录都可留在当前工作区。
- **随时接入已有知识库**：如果你平时用 Obsidian 或本地文件夹存笔记，对话时告诉它路径（或通过环境变量 `TAXUE_VAULT`、`~/.taxue/config.json`、`~/素材库`、`~/知识库` 自动识别），它就能结合你的历史积累给出更贴合的判断。详见 [skills/taxue/references/vault.md](skills/taxue/references/vault.md)，也可用 `skills/taxue/scripts/taxue-kb-audit.py` 做只读审计与巡检。

No hardcoded paths. Works out of the box without a vault, or connects seamlessly to your existing local knowledge base at runtime.

## 为什么用起来更顺手 / Design Highlights

- **统一调度，不混乱**：所有子技能的触发词与路由规则集中在 `skills/taxue/references/skill_registry.json` 维护，并配有 `taxue-router.py` 做亚毫秒级确定性预编译路由，保证总入口分流准确、不冲突。
- **结果优先、记忆后置**：首轮直接交付「立场 + 可验证动作」，默认不无条件前置注入历史记忆，避免旧结论绑架新问题。
- **恰到好处的下一步**：每次分析收尾时，会根据 `combo_map.json` 顺手推荐最相关的一个后续动作（例如诊断完问题后接着拆解执行步骤），不硬性捆绑。
- **贴合场景的沟通风格**：12 个子技能各有合适的说话方式，做商业诊断时像经验丰富的合伙人，推进项目时像带队老手，带你学习时像耐心的苏格拉底式导师。

## Changelog

完整变更记录见 [CHANGELOG.md](CHANGELOG.md)。历史版本（v3.4.2 及更早）中的 career 子技能已并入 `taxue-career` 单件，旧 Release 资产由新版取代。

Career sub-skills from older releases have been consolidated into `taxue-career` v3.7.0; earlier release assets are superseded.
