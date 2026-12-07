# taxue skills — 踏雪决策系统

遇到拿不准的事（比如换工作、做重大选择、研究新行业、买大件避坑，或者面对一团麻的现状不知从哪下手），直接问 AI 往往只会得到泛泛而谈的建议清单。

**踏雪决策系统**把 12 套经过实战打磨的分析方法打包进一个总入口：你只需要用大白话提问，系统会自动匹配最合适的思考框架，带你一步步理清现状、避开盲区，最终落到明确可执行的下一步。

> **1 entry point + 12 specialized skills.** Just describe your situation in plain language — the system routes your question to the right decision framework and turns vague dilemmas into concrete next steps.

## 它能帮你做什么 / What It Covers

不需要记住任何命令，装好后直接跟 AI 对话即可。根据你的问题类型，总入口会自动调用对应的子技能：

| Skill | Version | 适用场景 | 示例提问 (EN) |
|---|---|---|---|
| [taxue](skills/taxue/) | 3.5.5 | **总入口**：自动识别问题类型并匹配合适的方法论 | "stuck", "help me decide" |
| [taxue-diagnosis](skills/taxue-diagnosis/) | 4.1.0 | **深度诊断与商业判断**：评估项目值不值得做、全面体检现状 | "life audit", "is this business viable" |
| [taxue-solve](skills/taxue-solve/) | 4.1.0 | **理清头绪与推进执行**：把纠结拆解成具体可落地的方案 | "what should I do", "how to execute" |
| [taxue-insight](skills/taxue-insight/) | 3.4.1 | **一句话看透本质**：剥离表象，直指问题核心矛盾 | "what's the essence", "root cause" |
| [taxue-career](skills/taxue-career/) | 3.7.0 | **职业规划与求职全周期**：选方向、改简历、准备面试到入职 | "career change", "interview prep" |
| [taxue-job-search](skills/taxue-job-search/) | 4.1.0 | **真实在招岗位检索**：按条件筛选靠谱的招聘机会 | "who's hiring", "job listings" |
| [taxue-content](skills/taxue-content/) | 4.1.0 | **内容创作与传播诊断**：打磨选题、标题和结构，提升阅读体验 | "content creation", "headline" |
| [taxue-industry](skills/taxue-industry/) | 4.1.0 | **行业研究与用户洞察**：快速摸清市场格局、竞品与用户需求 | "market analysis", "competitor analysis" |
| [taxue-learn](skills/taxue-learn/) | 4.5.0 | **系统学习新领域**：制定学习路径、整理素材并持续进阶 | "how do I learn this", "keep learning" |
| [taxue-shopping](skills/taxue-shopping/) | 4.1.0 | **消费决策与家居避坑**：对比参数、查口碑，判断值不值得买 | "worth it", "best price" |
| [taxue-calm](skills/taxue-calm/) | 3.4.1 | **情绪梳理与减压**：把焦虑和内耗转化为可以动手解决的问题 | "feeling anxious", "burned out" |
| [taxue-state](skills/taxue-state/) | 4.1.0 | **进度存档与复盘记录**：接续上次讨论、沉淀关键决策日志 | "resume last session", "log this decision" |
| [taxue-build](skills/taxue-build/) | 4.1.0 | **经验工具化**：把反复在做的流程固化成可复用的 Skill 或模板 | "turn this into a tool" |

## 快速安装 / Install

- **整包安装（推荐）**：从 [Releases](../../releases) 下载 zip，或直接克隆仓库后将 `skills/` 下的目录复制到你的 Skill 目录（如 `~/.claude/skills/`、`~/.agents/skills/`）。
- **按需单装**：也可以只复制你最常用的单个技能目录 `skills/<name>/`。
- **使用方式**：平时直接从 `taxue/` 总入口开始对话就行，不用记这 13 个技能的名字，系统会自动把问题交给最合适的那个技能处理。

Recommended: start from `taxue/` — no need to memorize all 13 names; it automatically picks the right sub-skill for you.

## 关联个人笔记（可选） / Personal Knowledge Base (Optional)

- **零配置直接用**：没有任何本地笔记库也能直接开箱使用，所有分析记录都可留在当前工作区。
- **随时接入已有知识库**：如果你平时用 Obsidian 或本地文件夹存笔记，对话时告诉它路径（或通过环境变量 `TAXUE_VAULT`、`~/.taxue/config.json`、`~/素材库`、`~/知识库` 自动识别），它就能结合你的历史积累给出更贴合的判断。详见 [skills/taxue/references/vault.md](skills/taxue/references/vault.md)。

No hardcoded paths. Works out of the box without a vault, or connects seamlessly to your existing local knowledge base at runtime. See [skills/taxue/references/vault.md](skills/taxue/references/vault.md).

## 为什么用起来更顺手 / Design Highlights

- **统一调度，不混乱**：所有子技能的触发词与路由规则集中在 `skills/taxue/references/skill_registry.json` 维护，保证总入口分流准确、不冲突。
- **恰到好处的下一步**：每次分析收尾时，会根据 `combo_map` 顺手推荐最相关的一个后续动作（比如“诊断完问题，要不要接着拆解执行步骤？”），不硬性捆绑。
- **贴合场景的沟通风格**：12 个子技能各有合适的说话方式——做商业诊断时像经验丰富的合伙人，推进项目时像带队老手，带你学习时则像耐心的苏格拉底式导师。

## Changelog

见 [CHANGELOG.md](CHANGELOG.md)。历史版本（v3.4.2 及更早）中的 career 子技能已并入 `taxue-career` 单件，旧 Release 资产由本版取代。

Career sub-skills from older releases have been consolidated into `taxue-career` v3.7.0; earlier release assets are superseded.
