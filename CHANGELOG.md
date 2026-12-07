# Changelog

## 2026-12-07

- **`taxue` v3.6.0 与全系列 13 个核心技能深度瘦身与升级**
  - **上下文压缩 72%**：13 个核心技能 `SKILL.md` 总行数从 3079 行精简至 863 行（总入口 `taxue` 从 333 行压至 93 行，子技能均控制在 48–88 行），重型方法论拆入 `references/` 按需加载。
  - **确定性路由与外部取证桥接**：新增 `skills/taxue/scripts/taxue-router.py`（亚毫秒级零 LLM 预编译路由器）与 `skills/taxue/references/argo-bridge.md`（默认零搜索，需要外部事实时按子技能映射 1 轮并发取证）。
  - **个人知识库治理工具**：新增零依赖脚本 `skills/taxue/scripts/taxue-kb-audit.py`（vault 只读审计、轻量巡检、导航草稿）。
  - **六大深度方法论内化**：
    - `taxue-diagnosis`: 新增 `references/major-decision.md`（重大决策与单向门流程）
    - `taxue-solve`: 新增 `references/question-spec.md`（问题说明书与 Agent 可解性审计）
    - `taxue-insight`: 新增 `references/theory-trace.md`（理论溯源与案例重释）
    - `taxue-content`: 新增 `references/style-and-deai.md`（6 维风格提取与去 AI 味）与 `references/creator-ops-and-comments.md`（创作者经营战略与评论区弹药）
    - `taxue-build`: 新增 `references/ai-leverage.md`（AI 活用四层框架）
  - **求职检索引擎加固**：`taxue-job-search` 新增 `scripts/_tencent_api.py`（共享高速 HTTP 客户端，内置 SSRF 校验、DNS 缓存、磁盘 TTL 缓存与并发池）。
  - **独立技能同步**：纳入 `taxue-creator-handbook` v0.1.0 与 `taxue-edu` v0.1.0。
  - **仓库卫生**：清理 `skills/taxue/` 历史备份（`.archive/`、`SKILL.md.bak-*`）与所有 `__pycache__/*.pyc`，新增 `.gitignore`。

## 2026-11-15

- **Prompt 审计与事实层冲突清理**：统一版本号与跨技能引用，移除跨宿主与已失效技能引用，无来源硬阈值改为语义分档，流量诊断统一口径。

## 2026-11-07

- **New standalone skill `taxue-edu` v0.1.0**（新增独立技能 `taxue-edu` v0.1.0）
- MECE 三路径互斥：教学（15 分钟备课法）、经营（单店账：招不来 / 留不住 / 不赚钱）、合规（红线清单）
- 思维根基显式化：第一性原理（剥离表象找底层机制）、奥卡姆剃刀（能一步不拆三步）、MECE（诊断归因只选一类）
- 参考文件按需加载：`references/lesson-planner.md`、`references/business-model.md`、`references/compliance.md`
- 暂未接入 `taxue` 总入口路由（保持独立，与 `taxue-creator-handbook` 同列）

## 2026-10-02

- **13-skill taxue decision system replaces the previous 3 standalone skills**（13 件互相路由的决策系统取代原 3 件独立技能）
- Entry point `taxue` v3.5.5 + 12 sub-skills（见 README 技能清单；versions: diagnosis/solve/job-search/content/industry/shopping/state/build 4.1.0, learn 4.5.0, career 3.7.0, insight/calm 3.4.1）
- All 13 skills carry English trigger words（13 件全部具备英文触发词）
- Zero hardcoded personal paths — personal data locations resolve at runtime via `skills/taxue/references/vault.md`（指定 → `TAXUE_VAULT` → `~/.taxue/config.json` → 探测 → 三态：接入已有库 / 从零新建 / 无库轻用）
- `taxue-learn` v4.5.0 highlights: 课题档案（连续学习 + 复盘驱动）、知识原子/素材双轨、学习成果升级进素材库
- Career sub-skills from older releases（v3.4.2 的 career-direction/resume/channel/interview/offer/onboard/fail）have been consolidated into `taxue-career` v3.7.0; earlier release assets are superseded
- Removed: `ultimate-problem-solver` v5.2.0、`哲思伙伴` v1.1.0、`skill设计师` v1.1.0（开发版已另行归档）

## 2026-03-11

- `ultimate-problem-solver`: v5.2.0 (public release; removed references to non-public skills)
- `哲思伙伴`: v1.1.0 (public release; removed references to non-public skills)
- `skill设计师`: v1.1.0 (public release; removed bundled examples/references to keep repo minimal)
