#!/usr/bin/env python3
"""taxue 结果优先（outcome-first）结构度量。"""

from __future__ import annotations
import argparse, re, subprocess, sys
from pathlib import Path
from _common import read_text

TARGETS = ("taxue/SKILL.md", "taxue-solve/SKILL.md", "taxue-diagnosis/SKILL.md", "taxue/references/shared-rules.md")
RE_PROCESS = re.compile(r"按顺序过|任何一步|不往下走|第[一二三]步[：:]|###\s*1\.\d|逐项检验|等回应后再进入|不要一次性跑完|以下六步|六步清洗")
RE_OUTCOME = re.compile(r"结果优先|先写结果|先交付|这轮要交付|硬边界|内部检查表|不外露|最多问 1 个|标假设|可验证动作|Outcome Contract|产出契约|跟进 refinement|过程本身")
RE_FORCED = re.compile(r"停下来跟用户对话|任何一问不通过|继续追问|等回应后再|必须都过")


def default_skills_dir() -> Path:
    c = Path(__file__).resolve().parents[2]
    return c if (c / "taxue" / "SKILL.md").exists() else Path.home() / ".agents" / "skills"


def score_text(text: str) -> dict:
    p, o, f = len(RE_PROCESS.findall(text)), len(RE_OUTCOME.findall(text)), len(RE_FORCED.findall(text))
    return {"chars": len(text), "tokens_est": round(len(text) / 4.0, 1),
            "process_script": p, "outcome_first": o, "forced_dialogue": f, "composite": o * 2 - p * 3 - f * 2}


def _read_git(tag: str, rel: str, repo: Path) -> str:
    try:
        return subprocess.check_output(["git", "-C", str(repo), "show", f"{tag}:skills/{rel}"], stderr=subprocess.DEVNULL).decode()
    except subprocess.CalledProcessError:
        return ""


def _fmt(name: str, b: dict, c: dict) -> str:
    lines = [f"  {name}"]
    for k in ("process_script", "outcome_first", "forced_dialogue", "tokens_est", "composite"):
        d = round(c[k] - b[k], 1) if isinstance(c[k], float) else c[k] - b[k]
        lines.append(f"    {k:15s}: {b[k]} → {c[k]} ({'+' if d > 0 else ''}{d})")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description="taxue 结果优先结构度量")
    ap.add_argument("--git-tag", default="HEAD")
    ap.add_argument("--baseline", type=Path, default=None)
    ap.add_argument("--skills-dir", type=Path, default=None)
    args = ap.parse_args()

    sdir = args.skills_dir or default_skills_dir()
    repo = sdir.parent
    tb = {k: 0.0 if k == "tokens_est" else 0 for k in ("process_script", "outcome_first", "forced_dialogue", "tokens_est", "composite", "chars")}
    tc = dict(tb)

    print(f"=== taxue outcome-first measurement ===\nbaseline: {args.baseline or f'git:{args.git_tag}'}\ncurrent : {sdir}\n")
    missing = []
    for rel in TARGETS:
        ct = read_text(sdir / rel) if (sdir / rel).exists() else ""
        bt = (read_text(args.baseline / rel) if (args.baseline / rel).exists() else "") if args.baseline else _read_git(args.git_tag, rel, repo)
        if not bt:
            missing.append(rel)
            bt = ct
        bs, cs = score_text(bt), score_text(ct)
        print(_fmt(rel, bs, cs))
        for k in tb:
            tb[k] += bs[k]
            tc[k] += cs[k]

    print("\n--- TOTALS ---\n" + _fmt("ALL targets", tb, tc))
    gates = [
        ("process_script ↓", tc["process_script"] <= tb["process_script"]),
        ("outcome_first ↑", tc["outcome_first"] >= tb["outcome_first"]),
        ("forced_dialogue ≤", tc["forced_dialogue"] <= tb["forced_dialogue"]),
        ("composite ↑", tc["composite"] >= tb["composite"]),
    ]
    print("\n--- PASS/FAIL ---")
    for g, ok in gates:
        print(f"  [{'PASS' if ok else 'FAIL'}] {g}")
    if missing:
        print("WARN: missing baseline for:", ", ".join(missing))
    ok_all = all(ok for _, ok in gates)
    print("RESULT:", "STRUCTURE PASS" if ok_all else "STRUCTURE FAIL")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
