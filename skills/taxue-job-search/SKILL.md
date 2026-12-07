---
name: taxue-job-search
version: "4.1.0"
description: |
  按地区/学历/企业类型搜真实在招岗位并交叉验证。双引擎：A 腾讯校招官方 API（join.qq.com 免鉴权）；B 全平台（argo 优先，无则基础搜索兜底）。只查信息，不做职业建议。Search real job listings by region, education, employer type with cross-validation.
  触发: 搜招聘、找岗位、有没有招聘信息、有招人的吗、国企招聘、招聘、岗位、在招、报名、招人、XX市有没有招XX的、专科能报什么、帮我搜一下XX岗位、BOSS直聘上搜一下、有没有在招XX的。
  EN: "job listings", "hiring near me", "job search", "who's hiring", "government jobs", "recruitment".
  不适用: 改简历、职业方向、投递渠道或面试准备。
---

# taxue-job-search：真实在招岗位搜索（双引擎）

## 双引擎与路由

- **引擎 A（腾讯官方 API）**：`join.qq.com/api/v1`（仅 Python 标准库），覆盖腾讯/鹅厂校招、实习、青云、公告、宣讲会。意图含「腾讯/鹅厂/join.qq.com/腾讯校招/腾讯实习」时为主，B 交叉验证。
- **引擎 B（全平台）**：`argo job`/`argo search` 优先，无 argo 用 `web_fetch`/通用 `site:` 兜底；覆盖 BOSS/猎聘/智联/51job/ncss/国聘/人社局。其他场景为主，命中腾讯岗用 A 核实官方 JD。

## 参考（按需读）与输出硬门

`references/platforms.md`（8 类平台+意图域）、`references/search-strategies.md`（分层/关键词/时效/学历/用工）、`references/tencent-engine.md`（引擎 A 用法/字段/红线）、`references/work-permit.md`（**仅**新加坡/港澳/海外准证核验，大陆不适用）。
**输出硬门**：脚本默认紧凑且限 30 条（`positions_total`/`matches_total` 标总数）；禁加 `--full`，增条用 `--limit N`，原始 JSON 不进正文。

## 搜索流程

1. **解析**：地区（**必填**）、学历、企业类型、行业、时间（默认当前可报）、其他条件。
2. **引擎 A**（读 `tencent-engine.md`）：
   ```bash
   python3 scripts/fetch_recruit_jds.py search --keyword "<岗位+技能>" --page-size 20
   python3 scripts/fetch_recruit_jds.py detail <post_id>
   python3 scripts/fetch_recruit_info.py flow "<问题>" --question-time "<当前时间>"
   python3 scripts/fetch_recruit_info.py latest
   ```
3. **引擎 B**：`which argo` 命中跑 `argo job "<岗位> <城市>"` + `argo search "site:zhipin.com <岗位> <城市>"` / `"<地区> 人社局 招聘公告"`；无 argo 用 `web_fetch` 抓站内搜索/国聘/人社局原文或 `site:` 查询。至少覆盖 2-3 类来源。
4. **过滤核实与交叉验证**：
   - 时效：仅未截止进「正在报名中」；已截止标参考；无时间标未核实；超 30 天大概率截止；「递补/补录」示首批结束；无结果直报「未找到当前可报名的岗位」。
   - 学历：专科只留「大专/专科及以上」，「本科及以上」不可报。
   - 详情与链接：开原文核单位/岗位人数/学历专业年龄/时间/报名方式/用工/薪酬/电话，**必附可打开直接链接**（A 附 `apply_url`，B 附职位页）；打不开仅列「待核验线索」。
   - 交叉验证：多平台同岗合并标来源数；A/B 同中以 A 为准标「官网 API 确认」；同单位分组；矛盾标以官方为准；单源标「单来源，建议核实」。

## 输出格式与契约

分三段：`### 正在报名中（X 个岗位）`（列齐核实字段+来源引擎）、`### 报名已截止（仅供参考）`、`### 未找到当前可报名的岗位`。导流由主入口处理。
- **Outcome Contract**：产出当前可报名岗位清单（附直接链接/截止日/条件）；完成标准为覆盖 ≥2-3 类来源且每条有原文链接，无结果诚实报告；不评好坏、不做职业诊断或投递建议。
- **质量门**（输出前自查）：1) N 与条目数一致；2) 每岗日期/要求/状态可定位直接链接；3) 未提供用户条件写「未知」；4) 政策数字附官方链接+核验日；5) 「准证支持未确认」禁改写为暗示支持；6) 无职业建议；7) 无源估算删除或标示例假设。

## 反模式声明

- **失败 1：搜到一个就停** → 至少覆盖 2-3 类来源，单源标建议核实。
- **失败 2：过时信息充数** → 无在招直报「未找到」，已截止必标截止日。
- **失败 3：忽略学历门槛** → 专科请求滤掉或明标「仅限本科及以上」。
- **失败 4：搜索摘要当证据** → 必开详情页附直接链接，摘要仅作待核验线索。
- **失败 5：做职业建议** → 只报事实，不做判断与推荐。
- **失败 6：原始 JSON 灌正文** → 保持默认紧凑/30 条上限，正文仅写核实条目。

## DO NOT

不做职业方向诊断、简历优化、面试准备或职业建议。

## 共享规则

继承 `../taxue/references/shared-rules.md`：**结果优先**、**证据来源**（每条有原文链接）、语言与通用 DO NOT。陈述句报事实。

*taxue-job-search v4.1.0*
