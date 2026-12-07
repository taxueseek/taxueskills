# 引擎 A：腾讯校招官方 API

`join.qq.com/api/v1`（免鉴权，Python 3.10+ 标准库），覆盖腾讯校招/实习/青云岗位、公告、宣讲会。

## 脚本命令（`scripts/`）

```bash
python3 scripts/fetch_recruit_jds.py search --keyword "后台" --page-size 10 [--work-city-ids 3 --position-family-ids 2]
python3 scripts/fetch_recruit_jds.py detail <post_id>                 # 完整 JD
python3 scripts/fetch_recruit_jds.py all --keyword "青云"             # 全量+字段匹配
python3 scripts/fetch_recruit_jds.py match "Python 后台 MySQL 深圳"   # 简历匹配
python3 scripts/fetch_recruit_jds.py dicts                            # 筛选字典
python3 scripts/fetch_recruit_info.py latest | notices | notice <id> | talks
python3 scripts/fetch_recruit_info.py flow "投递后多久有回复" --question-time "<当前时间>"
```

- **开关**：`--compact`（默认）/`--pretty`、`--limit N`（默认 30，`positions_total` 标总数）、`--full`（慎用）；`search` 召回默认自动（仅地点词/批次词/`api_total==0` 触发本地补扫），可用 `--recall`/`--no-recall`/`--recall-pages N`（默认 12）覆盖。
- **字段**：`search` 返回 `positions[]`（title/project_name/recruit_label/bgs/work_cities/apply_url）、`count`、`api_total`、`local_field_match_count`；`detail` 返回 description/requirements 或 topicDetail/topicRequirement（青云）及 `description_source_field`。
- **红线**：零编造，不输出匹配分数/百分比；以 `join.qq.com` 为准必附 `apply_url`；不输出薪酬/offer 承诺/录取率；`flow` 传 `--question-time` 按相关度×时效选公告。
- **运行**：进程内缓存（不跨命令：字典 24h、公告列表 5m、详情 1h、宣讲会 10m；时间戳 60s 复用）；失败重试 2 次（0.4s→0.8s，上限 3s）。
