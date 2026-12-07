#!/usr/bin/env python3
"""taxue-kb-audit: 个人库（vault）治理工具。零第三方依赖，仅用 Python 标准库。

把「知识库化」从模型自觉变成可重复执行的检查：只读审计、轻量巡检、导航草稿。
方法论来源（dbs-knowledge 的导航/健康检查 + knowledge-ops 的先查后建/单一权威层），
实现为原创工具；路径一律走 ../references/vault.md 的发现链，不写死任何人的目录。

用法：
  python3 taxue-kb-audit.py audit [库根]    # 全面只读审计，按三级输出（默认）
  python3 taxue-kb-audit.py check [库根]    # 轻量巡检：入口活性 + 备份混入 + 收件箱积压
  python3 taxue-kb-audit.py sot [库根]      # 生成库导航（SOURCE_OF_TRUTH.md）草稿，只预览
  python3 taxue-kb-audit.py sot [库根] --write  # 确认草稿后落盘（已有导航先备份到 .trash/）

库根解析顺序（与 vault.md 发现链同源）：
  1. 命令行显式给定
  2. ~/.taxue/config.json 里所有已存在 entry 的最长公共父目录（结果不能是家目录）
  3. 都没有 → 报错并提示显式指定

退出码：0 无发现；1 有「立即处理」项；2 仅「建议处理」项。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
from datetime import datetime
from pathlib import Path

CONFIG_FILE = Path.home() / ".taxue" / "config.json"
SOT_NAME = "SOURCE_OF_TRUTH.md"
TRASH_NAME = ".trash"

# 收件箱积压判据：条数上限 + 最老条目天数（与 meth-learn「不积压超过 7 天」一致）
INBOX_MAX_ITEMS = 20
INBOX_MAX_AGE_DAYS = 7

# 版本扩散信号：文件名里的版本/副本/备份词
VERSION_RE = re.compile(
    r"(v\d+|final|最终|副本|备份|bak\b|backup|旧版|copy\d*)", re.IGNORECASE)
BACKUP_RE = re.compile(r"(\.backup[.\w-]*|\.bak\b|_backup_\d{8}.*|backup\.\d{8})", re.IGNORECASE)
SENSITIVE_RE = re.compile(r"(\.env|密码|password|credential|secret|token|私钥|apikey|api_key)", re.IGNORECASE)

# 收件箱目录名信号
INBOX_DIR_RE = re.compile(r"(收件箱|inbox|待整理)", re.IGNORECASE)


def load_entries() -> dict:
    """读 ~/.taxue/config.json 的 entries（vault.md 发现链第 3 级）。"""
    if not CONFIG_FILE.exists():
        return {}
    try:
        data = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data.get("entries", {}) or {}


def expand(p: str) -> Path:
    return Path(os.path.expanduser(p))


def infer_root(explicit: str | None) -> Path | None:
    """库根：显式 > entries 公共父目录（不能是家目录本身）。"""
    if explicit:
        root = expand(explicit)
        return root if root.is_dir() else None
    entries = load_entries()
    existing = [expand(v) for v in entries.values() if expand(v).exists()]
    if not existing:
        return None
    try:
        common = Path(os.path.commonpath([str(p) for p in existing]))
    except ValueError:
        return None
    if common == Path.home() or not common.is_dir():
        return None
    return common


# ── 发现收集 ──────────────────────────────────────────────────────────────

def top_dirs(root: Path) -> list[Path]:
    return sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith("."))


def top_files(root: Path) -> list[Path]:
    return sorted(p for p in root.iterdir() if p.is_file() and not p.name.startswith("."))


def walk_files(root: Path, max_depth: int = 3) -> list[Path]:
    """浅层遍历（默认 3 层）：治理审计看结构与信号，不做全库内容扫描。"""
    out = []
    stack = [(root, 0)]
    while stack:
        d, depth = stack.pop()
        try:
            items = sorted(d.iterdir())
        except OSError:
            continue
        for p in items:
            if p.name == TRASH_NAME:
                continue
            if p.is_dir():
                if p.name.startswith("."):
                    continue  # 点目录（.git 等）不进；点文件保留——.env 正是要抓的
                if depth < max_depth:
                    stack.append((p, depth + 1))
            else:
                if p.name == ".DS_Store":
                    continue
                out.append(p)
    return out


def inbox_dirs(root: Path, entries: dict) -> list[Path]:
    """收件箱目录：entry 名含 inbox 的目标 + 库内名字带收件箱/待整理的目录。"""
    found = {}
    for name, val in entries.items():
        p = expand(val)
        if "inbox" in name.lower() and p.is_dir():
            found[p] = name
    for d in walk_dirs(root, max_depth=2):
        if INBOX_DIR_RE.search(d.name):
            found.setdefault(d, "库内探测")
    return sorted(found.items())  # [(目录, 来源说明)]，按路径稳定排序


def walk_dirs(root: Path, max_depth: int = 2) -> list[Path]:
    out = []
    stack = [(root, 0)]
    while stack:
        d, depth = stack.pop()
        try:
            items = sorted(d.iterdir())
        except OSError:
            continue
        for p in items:
            if p.name.startswith(".") or p.name == TRASH_NAME:
                continue
            if p.is_dir():
                out.append(p)
                if depth < max_depth:
                    stack.append((p, depth + 1))
    return out


# ── 检查项（每项返回 [级别, 位置, 问题, 建议] 列表）──────────────────────

def check_entries(entries: dict) -> list:
    """config entries 指向的路径必须活着——这是所有 skill 落盘的入口。"""
    out = []
    for name, val in entries.items():
        p = expand(val)
        if not p.exists():
            out.append(["立即处理", f"entries.{name} → {val}",
                        "路径已失效（skill 落盘会扑空或撒错地方）",
                        "改 config.json 指向实际位置，或删除该条目"])
    return out


def check_sot(root: Path) -> list:
    """库导航：缺失给建议；存在则校验登记路径活性与膨胀度。"""
    out = []
    sot = root / SOT_NAME
    if not sot.exists():
        out.append(["建议处理", SOT_NAME,
                    "库根没有导航，检索只能靠逐目录猜（先 ls 再 grep）",
                    "运行 sot 子命令生成草稿，确认后落盘"])
        return out
    text = sot.read_text(encoding="utf-8", errors="replace")
    lines = [l for l in text.splitlines() if l.strip()]
    # 表格里的路径活性（反引号包起来的相对路径）
    broken = []
    for m in re.finditer(r"`([^`]+)`", text):
        cand = m.group(1).strip()
        if not cand or cand.startswith(("http", "~")) or "/" not in cand and "." not in cand:
            continue
        target = (root / cand).resolve()
        if not target.exists():
            broken.append(cand)
    if broken:
        shown = "、".join(sorted(set(broken))[:5])
        out.append(["立即处理", SOT_NAME,
                    f"导航登记的路径已失效：{shown}" + ("…" if len(set(broken)) > 5 else ""),
                    "修正条目或删除失效登记（导航指向空处比没有导航更误导）"])
    if len(lines) > 150:
        out.append(["建议处理", SOT_NAME,
                    f"导航已长到 {len(lines)} 行，开始承担文件清单职责",
                    "同类条目合并为主题入口，明细下沉到局部 README"])
    return out


def check_versions(root: Path, files: list[Path]) -> list:
    """同一目录里疑似同资产的多版本：正本+`_v2`、正本+`_副本` 等组合。
    无后缀正本也要进组——版本对常是「裸名 + 带版本后缀」的组合。"""
    out = []
    groups: dict[tuple, list] = {}
    for p in files:
        stem_norm = VERSION_RE.sub("", p.stem).strip("_- ").lower()
        if len(stem_norm) < 2:
            continue
        groups.setdefault((p.parent, stem_norm), []).append(p)
    for (parent, stem), hits in sorted(groups.items()):
        if len(hits) < 2:
            continue
        if not any(VERSION_RE.search(h.stem) for h in hits):
            continue  # 组内没有任何版本标记 → 只是同名族，不是版本对
        names = "、".join(f"{h.name}" for h in hits[:4])
        out.append(["建议处理", str(parent.relative_to(root)),
                    f"疑似同资产多版本：{names}" + ("…" if len(hits) > 4 else ""),
                    "在导航里登记当前权威版本；未登记的冲突先确认再合并，不擅自删"])
    return out


def check_backup_in_search_paths(root: Path, entries: dict, files: list[Path]) -> list:
    """备份文件混在素材/原子目录里会被 grep 当真源命中（本库实测踩过）。"""
    out = []
    entry_paths = [expand(v).resolve() for v in entries.values()]
    for p in files:
        if not BACKUP_RE.search(p.name):
            continue
        try:
            in_entry = any(root.joinpath(str(p.parent.relative_to(root.resolve()))) == p.parent
                           or p.parent.resolve() == ep or ep in p.parent.resolve().parents
                           for ep in entry_paths)
        except (ValueError, OSError):
            in_entry = False
        level = "立即处理" if in_entry or p.parent == root else "建议处理"
        out.append([level, str(p.relative_to(root)),
                    "备份文件与正本混放，检索时会被当真源命中",
                    f"移到 {TRASH_NAME}/（约定备份区），正本留原地"])
    return out


def check_dir_prefix_overlap(root: Path) -> list:
    """顶层目录编号重叠：两个 02_ 各说各话，职责边界就含糊了。"""
    out = []
    by_prefix: dict[str, list] = {}
    for d in top_dirs(root):
        m = re.match(r"^(\d{1,2})[_\- ]", d.name)
        if m:
            by_prefix.setdefault(m.group(1), []).append(d.name)
    for prefix, names in sorted(by_prefix.items()):
        if len(names) < 2:
            continue
        out.append(["建议处理", "（库根顶层）",
                    f"编号 {prefix}_ 被 {len(names)} 个目录共用：{'、'.join(names)}",
                    "在导航的目录职责表里写清各自边界，或合并/重编号（重命名前先确认）"])
    return out


def check_inbox(root: Path, entries: dict) -> list:
    """收件箱积压：条数与最老条目年龄（meth-learn 规则：不超过 7 天）。"""
    out = []
    for d, source in inbox_dirs(root, entries):
        try:
            items = [p for p in d.iterdir() if p.is_file() and not p.name.startswith(".")]
        except OSError:
            continue
        if not items:
            continue
        oldest = min((os.path.getmtime(p) for p in items if p.exists()), default=0)
        age_days = int((time.time() - oldest) / 86400) if oldest else 0
        if len(items) > INBOX_MAX_ITEMS or age_days > INBOX_MAX_AGE_DAYS:
            out.append(["建议处理", str(d.relative_to(root)) if d.is_relative_to(root) else str(d),
                        f"收件箱积压 {len(items)} 项，最老 {age_days} 天（来源：{source}）",
                        "每周清理：噪音删除 / 信号归档 / 模糊的留在收件箱"])
    return out


def check_root_loose(root: Path) -> list:
    """库根散落文件：成果不下层、根目录变杂物抽屉。导航本身不算。"""
    loose = [p for p in top_files(root) if p.name != SOT_NAME]
    if len(loose) <= 5:
        return []
    names = "、".join(p.name for p in loose[:4])
    return [["建议处理", "（库根顶层）",
             f"根目录散落 {len(loose)} 个文件：{names}" + ("…" if len(loose) > 4 else ""),
             "归类进职责目录，或建局部索引后集中放归档层"]]


def check_sensitive(root: Path, files: list[Path]) -> list:
    """敏感文件只报位置，不读内容。"""
    out = []
    for p in files:
        if SENSITIVE_RE.search(p.name):
            out.append(["立即处理", str(p.relative_to(root)),
                        "疑似密钥/凭证文件在库内，导航与检索都可能带出",
                        "移出个人库，或确认命名只是巧合（如笔记名叫「密码学笔记」）"])
    return out


# ── 导航草稿 ─────────────────────────────────────────────────────────────

def draft_sot(root: Path, entries: dict) -> str:
    """按实际目录生成导航草稿；证据不足的写「待确认」，不拍板。"""
    now = datetime.now().strftime("%Y-%m-%d")
    lines = ["# 库导航", "",
             f"由 taxue-kb-audit.py 生成草稿（{now}），确认后生效。"
             "本文件只指路：回答问题时继续读原始文件，不凭摘要作答。", "",
             "## 快速查找", "",
             "| 要找什么 | 去哪里 | 当前状态／备注 |", "|---|---|---|"]
    for name, val in entries.items():
        p = expand(val)
        status = "OK" if p.exists() else "**路径失效，待修正**"
        lines.append(f"| {name}（config 入口） | `{val}` | {status} |")
    for d in top_dirs(root):
        try:
            n_files = sum(1 for p in d.iterdir() if p.is_file() and not p.name.startswith("."))
            n_subdirs = sum(1 for p in d.iterdir() if p.is_dir() and not p.name.startswith("."))
        except OSError:
            n_files = n_subdirs = 0
        if n_files or n_subdirs:
            hint = f"含 {n_files} 个文件" + (f"、{n_subdirs} 个子目录" if n_subdirs else "")
        else:
            hint = "空目录"
        lines.append(f"| {d.name} 的内容 | `{d.name}/` | {hint}，职责待确认 |")
    lines += ["", "## 目录职责", "",
              "| 目录 | 放什么 | 不放什么 |", "|---|---|---|"]
    for d in top_dirs(root):
        lines.append(f"| `{d.name}` | 待确认 | 待确认 |")
    lines += ["", "## 版本与冲突规则", "",
              "1. 同名多版本以本导航登记的为准；未登记的冲突标「待确认」，先问用户。",
              f"2. 备份文件放 `{TRASH_NAME}/`，不与正本混放。", "",
              "## 维护规则", "",
              "- 新增权威文件、目录职责变化、版本冲突时更新本导航；日常编辑普通文件不逐条登记。"]
    return "\n".join(lines) + "\n"


def write_sot(root: Path, content: str) -> str:
    """落盘导航；已有导航先备份到 .trash/（批量改动纪律）。"""
    sot = root / SOT_NAME
    trash = root / TRASH_NAME
    if sot.exists():
        trash.mkdir(exist_ok=True)
        stamp = datetime.now().strftime("%Y-%m-%d")
        backup = trash / f"{stamp}_SOURCE_OF_TRUTH_优化前.md"
        backup.write_text(sot.read_text(encoding="utf-8", errors="replace"),
                          encoding="utf-8")
        note = f"旧导航已备份 → {backup}"
    else:
        note = "新建导航"
    sot.write_text(content, encoding="utf-8")
    return note


# ── 主流程 ───────────────────────────────────────────────────────────────

def run_audit(root: Path, light: bool) -> int:
    entries = load_entries()
    findings: list[list] = []
    findings += check_entries(entries)
    findings += check_sot(root)
    if not light:
        files = walk_files(root)
        findings += check_versions(root, files)
        findings += check_backup_in_search_paths(root, entries, files)
        findings += check_dir_prefix_overlap(root)
        findings += check_root_loose(root)
        findings += check_sensitive(root, files)
    findings += check_inbox(root, entries)

    levels = {"立即处理": [], "建议处理": []}
    for item in findings:
        levels.setdefault(item[0], []).append(item)

    label = "轻量巡检" if light else "全面审计"
    print(f"taxue-kb-audit {label} · {root}")
    if not findings:
        print("未发现问题。保持现状，无需为整齐而折腾。")
        return 0
    for level in ("立即处理", "建议处理"):
        items = levels.get(level, [])
        if not items:
            continue
        print(f"\n【{level}】{len(items)} 项")
        for loc, what, act in [(i[1], i[2], i[3]) for i in items]:
            print(f"  · {loc}")
            print(f"    问题：{what}")
            print(f"    建议：{act}")
    n_now = len(levels.get("立即处理", []))
    if n_now:
        print(f"\n共 {len(findings)} 项发现，其中 {n_now} 项立即处理。修改前逐项确认，不批量自动执行。")
        return 1
    print(f"\n共 {len(findings)} 项发现，均为建议处理，暂不影响使用。")
    return 2


def run_sot(root: Path, write: bool) -> int:
    content = draft_sot(root, load_entries())
    if not write:
        print(f"—— 导航草稿（预览，未写入。确认后加 --write 落盘）· {root / SOT_NAME} ——\n")
        print(content)
        return 0
    note = write_sot(root, content)
    print(f"已写入 {root / SOT_NAME}（{note}）")
    print("下一步：把「待确认」的职责和版本逐项核实，导航才算立起来。")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="taxue-kb-audit", description="个人库治理：审计 / 巡检 / 导航草稿")
    ap.add_argument("command", choices=["audit", "check", "sot"], help="audit=全面审计 check=轻量巡检 sot=导航草稿")
    ap.add_argument("root", nargs="?", default=None, help="库根目录（缺省按 config entries 推断）")
    ap.add_argument("--write", action="store_true", help="sot 子命令：确认草稿后落盘（默认只预览）")
    args = ap.parse_args(argv)

    root = infer_root(args.root)
    if root is None or not root.is_dir():
        print("taxue-kb-audit: 未确定库根。显式传入目录，或先在 ~/.taxue/config.json 配 entries。")
        print("库根解析见 taxue/references/vault.md 发现链。")
        return 1
    if args.command == "sot":
        return run_sot(root, args.write)
    return run_audit(root, light=(args.command == "check"))


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            if _s.encoding and _s.encoding.lower().replace("-", "") != "utf8":
                _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    sys.exit(main())
