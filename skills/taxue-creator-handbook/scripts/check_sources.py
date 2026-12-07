#!/usr/bin/env python3
"""创作者手册资料卡检查。

检查 references/platforms/*.md 是否符合 schemas/platform-record.md：
  - frontmatter 字段齐全
  - 六个固定章节齐全
  - 规则条目表七列齐全、id 唯一、主题与级别取值合法、日期格式正确
  - A、B 级条目必须有来源
  - 列出核验日期超期（超过 review_cycle_days）与发布日期早于两年的条目

用法:
  python3 check_sources.py [--today YYYY-MM-DD] [--links] [--json] [文件...]

  --today   指定「今天」，便于测试；默认取系统日期
  --links   联网检查 A、B 级来源链接能否打开（HTTP 状态 < 400）
  --json    以 JSON 输出
  文件      只检查指定资料卡；默认检查全部

返回码: 0 = 无错误（可有超期提醒）, 1 = 有结构错误, 2 = 有链接失效
只用标准库。
"""

import argparse
import datetime as dt
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "references" / "platforms"

FRONTMATTER_KEYS = ["platform", "slug", "region", "formats", "last_reviewed", "review_cycle_days"]
SECTIONS = ["一句话定位", "规则条目", "机制推断", "商业化路径", "常见运营传闻", "待核验"]
COLUMNS = ["id", "主题", "主张", "级别", "来源", "发布日期", "核验日期"]
TOPICS = {"推荐", "搜索", "垂直度", "原创", "违规", "商业化", "数据指标", "账号"}
GRADES = {"A", "B", "C", "D"}
DATE_RE = re.compile(r"^\d{4}-\d{2}(-\d{2})?$")
URL_RE = re.compile(r"https?://[^\s)\]>|]+")


def parse_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.split("#", 1)[0].strip()
    return meta


def parse_date(s):
    s = s.strip()
    if not DATE_RE.match(s):
        return None
    if len(s) == 7:
        s += "-01"
    try:
        return dt.date.fromisoformat(s)
    except ValueError:
        return None


def split_row(line):
    cells = line.strip().strip("|").split("|")
    return [c.strip() for c in cells]


def section_body(text, name):
    m = re.search(r"^##\s+%s\s*$(.*?)(?=^##\s|\Z)" % re.escape(name), text, re.DOTALL | re.MULTILINE)
    return m.group(1) if m else None


def parse_table(body):
    lines = [l for l in body.splitlines() if l.strip().startswith("|")]
    if len(lines) < 2:
        return None, []
    header = split_row(lines[0])
    rows = [split_row(l) for l in lines[2:]]
    return header, rows


def check_file(path, today):
    issues, stale = [], []
    text = path.read_text(encoding="utf-8")

    def err(msg):
        issues.append({"file": path.name, "severity": "error", "msg": msg})

    meta = parse_frontmatter(text)
    cycle = 90
    if meta is None:
        err("缺少 frontmatter")
        meta = {}
    for k in FRONTMATTER_KEYS:
        if k not in meta or not meta[k]:
            err("frontmatter 缺少 %s" % k)
    if meta.get("slug") and meta["slug"] != path.stem:
        err("slug %s 与文件名 %s 不一致" % (meta["slug"], path.stem))
    if meta.get("review_cycle_days", "").isdigit():
        cycle = int(meta["review_cycle_days"])

    for s in SECTIONS:
        if section_body(text, s) is None:
            err("缺少章节：## %s" % s)

    rows_out = []
    body = section_body(text, "规则条目")
    if body is not None:
        header, rows = parse_table(body)
        if header is None:
            err("规则条目章节里没有表格")
        elif header != COLUMNS:
            err("规则条目表列应为 %s，实际为 %s" % (COLUMNS, header))
        else:
            seen = set()
            for r in rows:
                if len(r) != len(COLUMNS):
                    err("列数不对：%s" % "|".join(r)[:60])
                    continue
                row = dict(zip(COLUMNS, r))
                rid = row["id"]
                if rid in seen:
                    err("条目 id 重复：%s" % rid)
                seen.add(rid)
                if row["主题"] not in TOPICS:
                    err("%s 主题「%s」不在允许列表 %s" % (rid, row["主题"], sorted(TOPICS)))
                if row["级别"] not in GRADES:
                    err("%s 级别「%s」不合法" % (rid, row["级别"]))
                if row["级别"] in ("A", "B") and not (URL_RE.search(row["来源"]) or "App" in row["来源"]):
                    err("%s 是 %s 级但来源没有链接或 App 内路径" % (rid, row["级别"]))
                checked = parse_date(row["核验日期"])
                if checked is None:
                    err("%s 核验日期格式不对：%s" % (rid, row["核验日期"]))
                elif (today - checked).days > cycle:
                    stale.append({"file": path.name, "id": rid, "reason": "核验已过 %d 天" % (today - checked).days})
                elif checked > today:
                    err("%s 核验日期在未来：%s" % (rid, row["核验日期"]))
                pub = parse_date(row["发布日期"])
                if row["发布日期"] != "未标注" and pub is None:
                    err("%s 发布日期格式不对：%s" % (rid, row["发布日期"]))
                elif pub and (today - pub).days > 730:
                    stale.append({"file": path.name, "id": rid, "reason": "来源发布于 %s，早于两年" % row["发布日期"]})
                rows_out.append(row)
            if not rows_out:
                err("规则条目表为空")
    return issues, stale, rows_out


def check_link(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 creator-handbook-check"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code
    except Exception as e:  # 网络错误统一记为失败
        return "ERR %s" % type(e).__name__


def main(argv=None):
    ap = argparse.ArgumentParser(description="检查创作者手册资料卡")
    ap.add_argument("files", nargs="*")
    ap.add_argument("--today")
    ap.add_argument("--links", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    today = dt.date.fromisoformat(args.today) if args.today else dt.date.today()
    files = [Path(f) for f in args.files] if args.files else sorted(PLATFORM_DIR.glob("*.md"))
    if not files:
        print("没有找到资料卡：%s" % PLATFORM_DIR, file=sys.stderr)
        return 1

    all_issues, all_stale, broken, summary = [], [], [], {}
    for f in files:
        issues, stale, rows = check_file(f, today)
        all_issues += issues
        all_stale += stale
        grades = {g: sum(1 for r in rows if r["级别"] == g) for g in sorted(GRADES)}
        summary[f.name] = {"条目": len(rows), **grades}
        if args.links:
            for r in rows:
                if r["级别"] not in ("A", "B"):
                    continue
                for url in URL_RE.findall(r["来源"]):
                    status = check_link(url)
                    if not (isinstance(status, int) and status < 400):
                        broken.append({"file": f.name, "id": r["id"], "url": url, "status": status})

    if args.json:
        print(json.dumps({"summary": summary, "errors": all_issues, "stale": all_stale, "broken": broken},
                         ensure_ascii=False, indent=2))
    else:
        for name, s in summary.items():
            print("%-22s 条目 %-3d A %-3d B %-3d C %-3d D %d" % (name, s["条目"], s["A"], s["B"], s["C"], s["D"]))
        for i in all_issues:
            print("错误  %s：%s" % (i["file"], i["msg"]))
        for s in all_stale:
            print("待复核 %s %s：%s" % (s["file"], s["id"], s["reason"]))
        for b in broken:
            print("链接失效 %s %s：%s（%s）" % (b["file"], b["id"], b["url"], b["status"]))
        print("合计：错误 %d，待复核 %d，链接失效 %d" % (len(all_issues), len(all_stale), len(broken)))

    if all_issues:
        return 1
    if broken:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
