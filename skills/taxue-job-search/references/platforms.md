# 招聘平台速查表

腾讯系优先引擎 A（`tencent-engine.md`），其余引擎 B。

## 来源分类（A-I）

| 类 | 平台与网址 | 适用 / 模板 |
|----|-----------|------------|
| A 政府 | 公共招聘网 `job.mohrss.gov.cn`、就业在线 `jobonline.cn`、`ncss.cn` | 人社部/应届/央企；`{地区} {企业类型} 公开招聘 {学历} {时间}`、人社局/人才考试平台 |
| B 国央企 | 国聘 `iguopin.com`（`xiaoyuan.`/`cujiuye.`）、`fjsrlzy.cn`、国资委 `sasac.gov.cn`、`gzw.beijing/fujian.gov.cn`、央企官网（`job.10086.cn` 等） | 央企 + 地方国企 |
| C 商业 | BOSS `zhipin.com`、智联 `zhaopin.com`、51job `51job.com`、猎聘 `liepin.com`、拉勾 `lagou.com`、脉脉 `maimai.cn`、牛客 `nowcoder.com`、LinkedIn `linkedin.com` | `site:{平台} {岗位} {城市} [经验/30K/远程]`；远程 `eleduck.com`；内推/面经 `nowcoder.com`/`maimai.cn` |
| D 外企 | 神仙外企 `waiqi.com`、LinkedIn、`liepin.com/zpwaiqi/`、外企官网 Careers | 外企/MNC |
| E 垂直 | 医疗 `jobmd.cn`/医药英才；教育 `gaojiaohr.com`/`job910.com`；金融 金融英才/`51jrq.com`；制造 机械英才；建筑 `jzyc.cn`；IT `lagou.com` | 垂直行业 |
| F 聚合 | `fj.huatu.com`、`fenbi.com`、`gaoxiaojob.com`、`bianzhia.com`、`jobui.com`、`offerqingbaoju.cn` | 公告汇总/校招/评价 |
| G 社媒 | 微信搜「{地区} {企业类型} 招聘 公众号」「{地区} 国企 线上报名 {当年}」「{地区} 招聘」小程序；抖快红直播招聘 | 地方线索 |
| H 官网 | `{企业名} 招聘`；城投/交投/水务官网「人才招聘」 | 本地重点企业 |
| I 官方API | 腾讯 `join.qq.com/api/v1`（免鉴权） | `fetch_recruit_jds.py` |

## 意图域路由

- **国央企**：国聘 + 国资委 + 央企官网（辅：智联/地方国企）
- **外企**：神仙外企 + LinkedIn（辅：猎聘外企/官网）
- **互联网/科技**：BOSS + 脉脉（辅：拉勾/猎聘）
- **传统民企**：51job + 智联 + BOSS（辅：58 同城）
- **事业单位**：省人事考试局 + 人社局（辅：公共招聘网/高校人才网）
- **医疗/教育/金融**：对应 E 类垂直网（辅：综合平台频道）
- **校招**：牛客 + 实习僧 + `ncss.cn`（辅：国招网/企业校招）
- **腾讯**：引擎 A（辅：引擎 B `argo job` 交叉）
- **蓝领/基层**：58 同城 + BOSS（辅：人才市场）
