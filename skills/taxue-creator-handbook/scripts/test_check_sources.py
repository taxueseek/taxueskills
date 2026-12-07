#!/usr/bin/env python3
"""check_sources.py 的单测。用法：python3 -m unittest test_check_sources（在 scripts/ 下）。"""

import datetime as dt
import tempfile
import unittest
from pathlib import Path

import check_sources as cs

GOOD = """---
platform: 测试平台
slug: demo
region: cn
formats: [图文]
last_reviewed: 2026-11-07
review_cycle_days: 90
---

## 一句话定位
测试。

## 规则条目

| id | 主题 | 主张 | 级别 | 来源 | 发布日期 | 核验日期 |
|---|---|---|---|---|---|---|
| DM-01 | 商业化 | 门槛为 1000 关注 | A | https://example.com/a | 2026-01-01 | 2026-11-07 |
| DM-02 | 推荐 | 早期流量池 500 | D | 运营课程 | 未标注 | 2026-11-07 |
| DM-03 | 原创 | 旧规则 | B | https://example.com/b | 2023-05 | 2026-06-01 |

## 机制推断
无。

## 商业化路径
见 DM-01。

## 常见运营传闻
DM-02。

## 待核验
无。
"""


class CheckSourcesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.today = dt.date(2026, 11, 7)

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name, text):
        p = self.dir / name
        p.write_text(text, encoding="utf-8")
        return p

    def test_good_file_has_no_errors_and_flags_stale(self):
        issues, stale, rows = cs.check_file(self.write("demo.md", GOOD), self.today)
        self.assertEqual(issues, [])
        self.assertEqual(len(rows), 3)
        reasons = {s["id"]: s["reason"] for s in stale}
        self.assertIn("DM-03", reasons)  # 核验超 90 天且发布早于两年
        self.assertNotIn("DM-01", reasons)

    def test_missing_section_and_slug_mismatch(self):
        text = GOOD.replace("## 待核验\n无。\n", "")
        issues, _, _ = cs.check_file(self.write("other.md", text), self.today)
        msgs = " ".join(i["msg"] for i in issues)
        self.assertIn("待核验", msgs)
        self.assertIn("slug", msgs)

    def test_ab_grade_without_link_is_error(self):
        text = GOOD.replace("https://example.com/a", "官方说过")
        issues, _, _ = cs.check_file(self.write("demo.md", text), self.today)
        self.assertTrue(any("DM-01" in i["msg"] and "来源" in i["msg"] for i in issues))

    def test_invalid_topic_grade_and_duplicate_id(self):
        text = GOOD.replace("| DM-02 | 推荐 |", "| DM-01 | 流量 |").replace("| D | 运营课程", "| E | 运营课程")
        issues, _, _ = cs.check_file(self.write("demo.md", text), self.today)
        msgs = " ".join(i["msg"] for i in issues)
        self.assertIn("重复", msgs)
        self.assertIn("主题", msgs)
        self.assertIn("级别", msgs)

    def test_future_and_malformed_dates(self):
        text = GOOD.replace("| 2026-01-01 | 2026-11-07 |", "| 2026/01/01 | 2027-01-01 |")
        issues, _, _ = cs.check_file(self.write("demo.md", text), self.today)
        msgs = " ".join(i["msg"] for i in issues)
        self.assertIn("未来", msgs)
        self.assertIn("发布日期格式", msgs)

    def test_no_frontmatter(self):
        issues, _, _ = cs.check_file(self.write("demo.md", GOOD.split("---", 2)[2]), self.today)
        self.assertTrue(any("frontmatter" in i["msg"] for i in issues))

    def test_main_exit_codes(self):
        good = self.write("demo.md", GOOD)
        self.assertEqual(cs.main([str(good), "--today", "2026-11-07", "--json"]), 0)
        bad = self.write("bad.md", "无内容")
        self.assertEqual(cs.main([str(bad), "--today", "2026-11-07", "--json"]), 1)


if __name__ == "__main__":
    unittest.main()
