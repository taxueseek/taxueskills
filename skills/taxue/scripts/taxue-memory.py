#!/usr/bin/env python3
"""taxue-memory.py — 踏雪决策记忆与到期复盘销账系统（合并原 review_due.py）。"""

from __future__ import annotations
import argparse, json, sys
from collections import Counter
from datetime import date, datetime, timezone
from pathlib import Path
from _common import json_out

TAXUE_DIR = Path.home() / ".taxue"
DECISIONS_PATH = TAXUE_DIR / "decisions.jsonl"
PREDICTIONS_PATH = TAXUE_DIR / "content_predictions.jsonl"


def record_decision(skill: str, query: str, outcome_note: str, satisfaction: str = "", context: str = "") -> dict:
    TAXUE_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "type": "taxue_decision", "timestamp": datetime.now(timezone.utc).isoformat(),
        "skill": skill, "query": query[:500], "outcome": outcome_note[:500],
        "satisfaction": satisfaction, "context": context[:200] if context else "", "session_source": "taxue",
    }
    with DECISIONS_PATH.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return entry


def _iter_decisions(path: Path | None = None):
    p = path or DECISIONS_PATH
    if not p.exists():
        return
    for line in reversed(p.read_text(encoding="utf-8", errors="replace").splitlines()):
        if not (s := line.strip()):
            continue
        try:
            yield json.loads(s)
        except json.JSONDecodeError:
            continue


def query_decisions(*, skill: str = "", search: str = "", since: str = "", limit: int = 10, path: Path | None = None) -> list[dict]:
    kw, out = search.lower(), []
    for e in _iter_decisions(path):
        if (skill and e.get("skill") != skill) or (since and e.get("timestamp", "") < since):
            continue
        if kw and kw not in f"{e.get('query', '')} {e.get('outcome', '')}".lower():
            continue
        out.append(e)
        if limit and len(out) >= limit:
            break
    return out


query_by_skill = lambda skill, limit=10: query_decisions(skill=skill, limit=limit)
query_recent = lambda limit=5: query_decisions(limit=limit)
query_by_keyword = lambda keyword, limit=10: query_decisions(search=keyword, limit=limit)
query_by_timerange = lambda since, until=None: [
    e for e in query_decisions(since=since, limit=0) if until is None or e.get("timestamp", "") <= until
]


def compute_stats(path: Path | None = None) -> dict:
    by_skill, by_date, total = Counter(), Counter(), 0
    for e in _iter_decisions(path):
        total += 1
        by_skill[e.get("skill", "unknown")] += 1
        if d := e.get("timestamp", "")[:10]:
            by_date[d] += 1
    return {"total": total, "by_skill": dict(by_skill.most_common()), "by_date": dict(sorted(by_date.items()))}


def export_for_sd(since: str = "", path: Path | None = None) -> None:
    for e in query_decisions(since=since, limit=0, path=path):
        print(json.dumps({
            "_type": "taxue_decision_summary", "query_intent": e.get("query", "")[:100],
            "analysis": f"决策: {e.get('skill', '')} | 结果: {e.get('outcome', '')[:200]}",
            "timestamp": e.get("timestamp", ""), "memory_tier": "periodic",
        }, ensure_ascii=False))


def find_due(files: tuple[Path, ...] | None = None, show_all: bool = False, today: date | None = None) -> list[dict]:
    """扫描 decisions.jsonl 与 content_predictions.jsonl 的未销账到期复盘项。"""
    today = today or date.today()
    recs = [e for p in (files or (DECISIONS_PATH, PREDICTIONS_PATH)) for e in _iter_decisions(p)]
    rec_key = lambda r: next((str(r[k]).strip() for k in ("query", "title") if isinstance(r.get(k), str) and r[k].strip()), None)
    closed = {k for r in recs if r.get("status") == "closed" and (k := rec_key(r))}
    picked = []
    for r in recs:
        k, rd = rec_key(r), r.get("review_date")
        if not k or k in closed or not isinstance(rd, str):
            continue
        try:
            d = date.fromisoformat(rd.strip()[:10])
        except ValueError:
            continue
        if show_all or d <= today:
            picked.append({"key": k, "review_date": d.isoformat(), "overdue_days": (today - d).days,
                           "type": r.get("type", "?"), "prediction": str(r.get("prediction", ""))[:120]})
    return sorted(picked, key=lambda x: x["review_date"])


def main() -> int:
    ap = argparse.ArgumentParser(description="踏雪决策记忆与复盘系统")
    sub = ap.add_subparsers(dest="cmd")

    r = sub.add_parser("record", help="记录一条决策")
    r.add_argument("--skill", required=True); r.add_argument("--query", default="")
    r.add_argument("--note", default="", dest="outcome_note"); r.add_argument("--satisfaction", default=""); r.add_argument("--context", default="")

    q = sub.add_parser("query", help="查询决策历史")
    q.add_argument("--skill", default=""); q.add_argument("--recent", type=int, default=0)
    q.add_argument("--search", default=""); q.add_argument("--since", default=""); q.add_argument("--limit", type=int, default=10)

    sub.add_parser("stats", help="统计概览")
    e = sub.add_parser("export", help="导出通用摘要 JSONL"); e.add_argument("--since", default="")
    d = sub.add_parser("due", help="检查到期未复盘决策与内容预测")
    d.add_argument("--all", action="store_true", help="含未到期项")
    d.add_argument("--file", nargs="+", type=Path, default=None)

    args = ap.parse_args()
    if args.cmd == "record":
        json_out(record_decision(args.skill, args.query, args.outcome_note, args.satisfaction, args.context))
    elif args.cmd == "query":
        json_out(query_decisions(skill=args.skill, search=args.search, since=args.since, limit=args.recent or args.limit))
    elif args.cmd == "stats":
        json_out(compute_stats())
    elif args.cmd == "export":
        export_for_sd(args.since)
    elif args.cmd == "due":
        json_out(find_due(tuple(args.file) if args.file else None, show_all=args.all))
    else:
        ap.print_help(); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
