#!/usr/bin/env python3
"""taxue-note-archiver 主脚本：从 NoteSync.db 提取原子笔记，预编译正则极速分类增量归档。"""

from __future__ import annotations
from contextlib import closing
import argparse, datetime, html, os, re, sqlite3, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import categories as C

RE_BR = re.compile(r"<br[^>]*>|</p>")
RE_TAG = re.compile(r"<[^>]+>")
RE_GUID = re.compile(r"guid[`：:]\s*`?([0-9a-f]{32})")

_compile = lambda kws: re.compile("|".join(re.escape(k) for k in kws)) if kws else None
RE_VISUAL = _compile(C.VISUAL_KW)
RE_SCULPT = _compile(C.SCULPT_STRICT_KW)
VIS_RULES = [(n, _compile(kws)) for n, kws in C.VISUAL_CATS if kws]
OTH_RULES = [(n, _compile(kws)) for n, kws in C.OTHER_CATS if kws]
VIS_NAMES = {n for n, _ in C.VISUAL_CATS}
OTH_NAMES = {n for n, _ in C.OTHER_CATS}


def html_to_text(h: str) -> str:
    return html.unescape(RE_TAG.sub("", RE_BR.sub("\n", h))).strip() if h else ""


def load_notes(db_path: str, since_days: int | None = None) -> list[tuple[str, str]]:
    if not db_path or not os.path.exists(db_path):
        sys.exit(f"数据库不存在: {db_path}")
    sql, params = "SELECT guid, contentNote FROM NoteCache", ()
    if since_days:
        cutoff = int((datetime.datetime.now() - datetime.timedelta(days=since_days)).timestamp() * 1000)
        sql += " WHERE cacheTime >= ?"
        params = (cutoff,)
    sql += " ORDER BY cacheTime ASC"
    with closing(sqlite3.connect(db_path)) as db:
        rows = db.execute(sql, params).fetchall()
    latest = {g: t for g, c in rows if (t := html_to_text(c))}
    print(f"源 {os.path.basename(db_path)}：{len(rows)} 条缓存 → 去重后 {len(latest)} 条笔记")
    return list(latest.items())


def classify(text: str) -> str:
    if RE_VISUAL and RE_VISUAL.search(text):
        for name, pat in VIS_RULES:
            if pat and pat.search(text):
                if name == "05_雕塑摆件" and not (RE_SCULPT and RE_SCULPT.search(text[:500])):
                    return "15_其他视觉"
                return name
        return C.VISUAL_CATS[-1][0]
    for name, pat in OTH_RULES:
        if pat and pat.search(text):
            return name
    return C.OTHER_CATS[-1][0]


def existing_guids_all(*dirs: Path) -> set[str]:
    known: set[str] = set()
    for d in dirs:
        if d.is_dir():
            for p in d.glob("*.md"):
                known.update(RE_GUID.findall(p.read_text(encoding="utf-8")))
    return known


def ensure_header(p: Path, title: str, desc: str) -> None:
    if ".." in str(p) or Path(C.BASE_MATERIAL).resolve() not in p.resolve().parents:
        raise ValueError(f"归档路径越界: {p}")
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(f"# {title}\n\n> 来源：vivo 原子笔记（NoteSync 缓存自动归档）\n> 说明：{desc}。guid 保留可回溯。\n\n---\n\n", encoding="utf-8")


def archive(items: list[tuple[str, str]], dry_run: bool) -> int:
    buckets: dict[str, list[tuple[str, str, int]]] = {}
    for seq, (guid, text) in enumerate(items, 1):
        buckets.setdefault(classify(text), []).append((guid, text, seq))

    vis_dir, oth_dir = Path(C.BASE_MATERIAL) / C.VISUAL_DIR, Path(C.BASE_MATERIAL) / C.OTHER_DIR
    known = existing_guids_all(vis_dir, oth_dir)
    stats: dict[str, dict[str, tuple[int, int]]] = {"visual": {}, "other": {}}
    total_new = 0

    for cat, notes in sorted(buckets.items()):
        if cat not in VIS_NAMES and cat not in OTH_NAMES:
            cat = C.OTHER_CATS[-1][0]
        is_vis = cat in VIS_NAMES
        path = (vis_dir if is_vis else oth_dir) / f"{cat}.md"
        new = [(g, t, s) for g, t, s in notes if g not in known]
        known.update(g for g, _, _ in new)
        total_new += len(new)
        stats["visual" if is_vis else "other"][cat] = (len(notes), len(new))
        if not dry_run and new:
            ensure_header(path, cat, "自动分类归档" if is_vis else "非视觉提示词归档")
            with path.open("a", encoding="utf-8") as f:
                for g, t, s in new:
                    title = t.split("\n", 1)[0].strip()[:40] or "(空)"
                    f.write(f"### {title}\n- 笔记序号：{s} ｜ guid：`{g}`\n- 内容：\n```\n{t}\n```\n")

    print(f"\n新增待归档 {total_new} 条（去重后），dry_run={'是' if dry_run else '否'}")
    for label, key in (("视觉/生图类", "visual"), ("其他类", "other")):
        print(f"\n== {label} ==")
        for cat, (n, nw) in sorted(stats[key].items()):
            print(f"  {cat}: 本次 {n} 条 / 新增 {nw} 条")
    if not dry_run and total_new:
        print(f"\n已写入：{vis_dir}（视觉）、{oth_dir}（其他）")
    return total_new


def main() -> int:
    ap = argparse.ArgumentParser(description="原子笔记提示词提取归档")
    ap.add_argument("--db", default=C.DEFAULT_DB, help="NoteSync.db 路径")
    ap.add_argument("--since", type=int, default=None, help="只处理最近 N 天")
    ap.add_argument("--dry-run", action="store_true", help="只统计不写文件")
    ap.add_argument("--all", action="store_true", help="全量重跑（重复 guid 自动跳过）")
    args = ap.parse_args()
    items = load_notes(args.db, since_days=args.since)
    if not items:
        print("无笔记，退出")
        return 0
    archive(items, args.dry_run)
    return 0


if __name__ == "__main__":
    sys.exit(main())
