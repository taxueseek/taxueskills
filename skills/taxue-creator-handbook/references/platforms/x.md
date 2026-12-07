---
platform: X
slug: x
region: global
formats: [短帖, 长文 Articles, 视频, 图片, Spaces]
last_reviewed: 2026-11-07
review_cycle_days: 90
---

## 一句话定位

X 是以实时公共讨论为主的平台，用户来这里看正在发生的事和别人的观点，主力形态是短帖与回复，视频、长文和 Spaces 是补充。创作者收入目前主要来自 Original Content Rewards（2026 年 9 月起替代 Creator Revenue Sharing）与 Subscriptions。

## 规则条目

| id | 主题 | 主张 | 级别 | 来源 | 发布日期 | 核验日期 |
|---|---|---|---|---|---|---|
| X-01 | 违规 | X Rules 规定不得从事破坏平台完整性的不真实活动（Authenticity），也不得以人为放大或压制信息、操纵或干扰他人体验的方式使用 X（Platform Manipulation and Spam）。 | A | https://help.x.com/en/rules-and-policies/x-rules | 未标注 | 2026-11-07 |
| X-02 | 账号 | 一个用户最多可创建或运营 10 个账号，前提是各账号用途不同、互不重复；用变通手段突破注册技术限制（如手机号限制）不被允许。 | A | https://help.x.com/en/rules-and-policies/platform-manipulation | 2025-04 | 2026-11-07 |
| X-03 | 原创 | 多个账号互相交叉发布相同或高度相似的内容、或向同一热门话题发重复内容属于违规；翻译成其他语言的本地化交叉发布被允许。 | A | https://help.x.com/en/rules-and-policies/platform-manipulation | 2025-04 | 2026-11-07 |
| X-04 | 违规 | Engagement Spam 禁止：买卖或索取账号、协调互换点赞转发关注等互动、付费刷量、「follow churn」（批量关注后取关以涨粉）、短时间大量关注无关账号、用自动化激进互动引流、使用或推广第三方刷量服务。 | A | https://help.x.com/en/rules-and-policies/platform-manipulation | 2025-04 | 2026-11-07 |
| X-05 | 账号 | 模仿账号必须同时满足四项才算合规的 PCF（Parody、Commentary、Fan）账号：加 PCF 标签、头像不与被模仿对象相同、账号名开头含 parody、fake、fan 或 commentary 等词、简介中也含这类词。 | A | https://help.x.com/en/rules-and-policies/platform-manipulation | 2025-04 | 2026-11-07 |
| X-06 | 商业化 | 未经 X 事先同意，不得发布含第三方广告（如前贴片广告或赞助图形）的视频内容。 | A | https://help.x.com/en/rules-and-policies/x-rules | 未标注 | 2026-11-07 |
| X-07 | 推荐 | For You 时间线从关注网络内和网络外取内容，用持续以用户互动（点赞、转发、回复）训练的神经网络排序；信号包括关注的账号与话题、点赞过的帖子、关注网络中的人点赞和关注的内容；展示前会过滤可能有害、辱骂或垃圾的内容。 | A | https://help.x.com/en/resources/recommender-systems/for-you-home-timeline-recommendations | 未标注 | 2026-11-07 |
| X-08 | 推荐 | 回复区不一定按时间排序；提升回复排序时会考虑原帖作者是否回复过、回复者是否是你关注的人、回复者是否是 X Premium 或 The X Subscription 订阅用户。 | A | https://help.x.com/en/using-x/x-timeline | 未标注 | 2026-11-07 |
| X-09 | 搜索 | 搜索的 Top 结果由三个模型分数组合排序：互动分（含作者分、媒体热度、是否热门等）、健康分（基于垃圾举报、被屏蔽次数、违规次数、垃圾内容）、相关分（查询匹配、帖子年龄、作者网络等）；Latest 结果按发布时间倒序，只过滤垃圾、受保护、停用账号。 | A | https://help.x.com/en/resources/recommender-systems/search-recommendations | 未标注 | 2026-11-07 |
| X-10 | 推荐 | X 开源的 For You 代码说明：Phoenix 模型预测用户对每条帖子采取各类行为（点赞、回复、转发、停留时长、关注作者，以及不感兴趣、静音、屏蔽、举报等负向行为）的概率，最终分数 = Σ（权重 × 行为预测概率），负向行为权重为负。 | B | https://github.com/xai-org/x-algorithm | 2026-10-26 | 2026-11-07 |
| X-11 | 推荐 | 同一开源说明称：权重乘的是预测概率而不是原始互动数，「1 个举报抵消 468 个赞」是误读。 | B | https://github.com/xai-org/x-algorithm | 2026-08-14 | 2026-11-07 |
| X-12 | 推荐 | 排序后有三项调整：同一作者第二条起按衰减系数降低（作者多样性）、非关注账号的帖子以及关注账号的回复和转发乘以小于 1 的系数（网络外折扣）、曝光低于阈值的新作者帖子会被提升位置（新作者扶持）。 | B | https://github.com/xai-org/x-algorithm | 2026-10-26 | 2026-11-07 |
| X-13 | 推荐 | For You 的预过滤器会移除发布超过 48 小时的帖子、已看过的帖子、来自未关注账号的转发与回复；对新账号，互动低于阈值的网络外帖子会被过滤。 | B | https://github.com/xai-org/x-algorithm | 2026-10-26 | 2026-11-07 |
| X-14 | 推荐 | 2026-10-08 起排序模型改进了对用户在每条帖子上停留时长的预测；2026-10-13 起召回模型也训练去找用户会完整读完的帖子。 | B | https://github.com/xai-org/x-algorithm | 2026-10-13 | 2026-11-07 |
| X-15 | 商业化 | Creator Revenue Sharing 自 2026-08-07 停止新报名，2026-09-07 结束计收；2026-09-08 起分批开放原成员申请 Original Content Rewards。原计划门槛为 Premium 订阅、近 3 个月 5M 自然曝光、500 认证粉丝。 | A | https://help.x.com/en/using-x/creator-revenue-sharing | 未标注 | 2026-11-07 |
| X-16 | 商业化 | Original Content Rewards 申请门槛：所在国家开放、年满 18 岁、账号状态良好、个人或企业账号（政治或政府组织不可）、有效 Premium、Premium+、Premium Business 或 The X Subscription 的 Plus 及以上方案、近 90 天来自认证用户的首页时间线曝光不少于 500,000（回复的曝光不算）、认证粉丝不少于 500、持续发原创内容。达标不保证通过，被拒可申诉一次，申诉失败 42 天后可重新申请。 | A | https://help.x.com/en/using-x/original-content-rewards | 未标注 | 2026-11-07 |
| X-17 | 数据指标 | Original Content Rewards 按「qualified impressions」计酬：来自 Premium 系订阅用户、在首页时间线、帖子至少 50% 可见的去重曝光；同一账号重复曝光、付费推广、人为制造和欺诈曝光都不算。每两周结算，最低提现 30 美元。 | A | https://help.x.com/en/using-x/original-content-rewards | 未标注 | 2026-11-07 |
| X-18 | 原创 | Original Content Rewards 认可评论、分析、补充背景等二次创作为原创；不算原创的有：整段搬运、轻微改动（改一两个词、加滤镜、调速、加文字叠层）、主要靠汇编他人内容、非原作者的跨平台搬运。 | A | https://help.x.com/en/using-x/original-content-rewards | 未标注 | 2026-11-07 |
| X-19 | 违规 | 计划成员不得反复要求用户点赞、回复、收藏、关注或转发；以下内容不计收益：自动化方式发布、含虚假或误导信息、带有「helpful」社区笔记、专门讲变现教练或如何多拿收益的内容。 | A | https://help.x.com/en/using-x/original-content-rewards | 未标注 | 2026-11-07 |
| X-20 | 商业化 | 所有变现项目的通用资格：年满 18 岁、账号活跃满 3 个月、资料完整（名称、简介、头像、头图）、邮箱已验证、开启两步验证、非官方媒体账号、有效 Premium 系订阅、完成身份验证。Subscriptions 另需：至少 2,000 名 Premium 系活跃粉丝、近 3 个月 5,000,000 以上自然曝光、近 30 天发过帖。AI 生成的武装冲突内容必须明确标注。 | A | https://help.x.com/en/rules-and-policies/content-monetization-standards | 未标注 | 2026-11-07 |

## 机制推断

- **非关注者的曝光天然打折，粉丝基础决定起点。** 依据 X-07、X-12、X-13。网络外帖子要乘小于 1 的系数，来自非关注账号的回复与转发直接被过滤，所以冷启动账号的内容主要靠被关注者转发或进入 Phoenix 召回才能出圈。推断强度：中（代码说明确认机制存在，但系数数值本卡未核对）。
- **For You 的时效窗口约 48 小时。** 依据 X-13。超过 48 小时的帖子不进入 For You 候选，长尾流量主要来自搜索（X-09）和个人主页。推断强度：高（过滤器明文写出）。
- **停留时长和读完率在 2026 年 10 月后权重上升。** 依据 X-10、X-14。模型同时预测停留和读完，信息密度高、让人读完的长帖与长文可能更受益。推断强度：中（只知道模型目标变了，不知道权重变化幅度）。
- **负向反馈会压低单帖分数。** 依据 X-10、X-11。不感兴趣、屏蔽、举报带负权重，但按预测概率计算，不能按「一个举报抵多少赞」换算。推断强度：高。
- **收入取决于 Premium 受众占比，而不只是总曝光。** 依据 X-16、X-17。资格门槛与计酬单位都只算认证或 Premium 用户的首页曝光，受众以免费用户为主的账号即使总曝光很高也可能不达标。推断强度：高。
- **Premium 回复者在回复区排序有优势。** 依据 X-08。在大号评论区做回复引流时，自身是否订阅 Premium 会影响位置。推断强度：中（官方只说「consider」，未说权重）。

## 商业化路径

- **Original Content Rewards**（主线）：门槛见 X-16，计酬口径见 X-17，原创判定见 X-18，持续合规要求见 X-19。2026-09-07 前的 Creator Revenue Sharing 已停止（X-15），引用旧门槛「3 个月 500 万曝光」时必须说明已作废。
- **Subscriptions**：粉丝按月付费看独享帖、订阅者 Spaces 等；帮助中心写明创作者最多可得约 97% 的总收入，X 不抽成（应用商店等扣费另计）。资格见 X-20。
- **通用前提**：所有变现项目都受 Creator Monetization Standards 约束（X-20），违反平台操纵规则（X-01、X-04）会被暂停变现。
- **商单与赞助视频**：视频中植入第三方广告需 X 事先同意（X-06），未见公开的品牌合作结算计划。

## 常见运营传闻

- **「一个举报能抵消 468 个赞」**：D 级。X 开源说明明确称这是误读，权重作用于预测概率（X-11），以 B 级为准。
- **「发帖后 30 分钟的互动决定这条帖子的命运」**：D 级。官方材料只说按预测互动排序、48 小时内有效（X-13），没有给出任何时间窗口数值，不能当规则用。
- **「带外链的帖子会被限流」**：D 级。本次核对的帮助中心与开源说明均未写到外链降权；可作为可测试假设（同账号对比带链与不带链帖子），不能写成平台规定。
- **「Premium 用户的帖子获得 2 到 4 倍加权」**：D 级。这个数字流传自 2023 年旧版开源代码的解读，本卡未重新核对旧代码，2026 版说明中未见该系数；官方 A 级材料只确认 Premium 在回复排序中被考虑（X-08）与在收益计算中被计入（X-17）。
- **「Creator Revenue Sharing 门槛是 500 认证粉丝加 3 个月 500 万曝光」**：曾是 A 级规则，现已失效（X-15），新计划门槛改为 90 天 50 万认证用户首页曝光（X-16）。

## 待核验

- 2023 年工程博客「Twitter's Recommendation Algorithm」：帮助中心 For You 页仍链接 https://blog.twitter.com/engineering/en_us/topics/open-source/2023/twitter-recommendation-algorithm ，2026-11-07 打开后跳转到 blog.x.com 并显示 404，原文已无法核对。
- 2023 年开源仓库 twitter/the-algorithm：仓库仍在（创建于 2023-03-27，最后推送 2025-09-08），本次未逐项核对其内容；当前 For You 以 xai-org/x-algorithm 为准，引用旧仓数值需提示可能已过时。
- 「Our Approach to Recommendations」总览页：链接指向 help.twitter.com/en/rules-and-policies/recommendations，2026-11-07 被 Cloudflare 安全验证拦截，未看到原文。
- X-12 中三项调整的具体系数与阈值、X-10 中各行为的具体权重：在 home-mixer/params/param.rs，本次未打开核对。
- Original Content Rewards 的单次曝光单价、开放国家完整列表、条款全文（Terms and Conditions）：未打开核对。
- Subscriptions 资格：帮助中心 Subscriptions 页本次只读到用户侧 FAQ，资格数字取自 Creator Monetization Standards（X-20），两页是否一致待复核。
