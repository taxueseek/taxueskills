#!/usr/bin/env python3
"""taxue-router.py — 亚毫秒级确定性路由器 + Argo 极速协作直连（0-LLM 预编译路由 + 缓存取证）。

用法:
  python3 taxue-router.py "想做个小红书账号但没人看"
  python3 taxue-router.py "洗碗机避坑推荐" --exec-argo
  python3 taxue-router.py --combo diagnosis need_action
"""

from __future__ import annotations
import argparse, hashlib, json, re, shutil, subprocess, sys, time
from pathlib import Path
from _common import json_out, read_json

COMBO_PATTERNS: list[tuple[re.Pattern, list[str], str]] = [
    (re.compile(r"被裁|失业"), ["calm", "industry"], "情绪冲击与赛道判断同轮聚合"),
    (re.compile(r"合伙|合作矛盾"), ["diagnosis", "solve"], "利益结构与沟通方法同轮聚合"),
    (re.compile(r"没人看|没人互动|觉得没人"), ["calm", "content"], "事实还原与流量诊断同轮聚合"),
    (re.compile(r"创业|生意能不能做"), ["insight", "diagnosis"], "结构穿透与商业判断同轮聚合"),
    (re.compile(r"转行|换赛道|不知道做什么"), ["career", "industry"], "职业方向与行业全景同轮聚合"),
    (re.compile(r"(焦虑|崩溃|内耗).{1,20}(怎么|怎么办|问题|卡住|工作|项目)"), ["calm", "solve"], "情绪与问题清洗同轮聚合"),
    (re.compile(r"搜岗|找工作|看招聘"), ["career", "job-search"], "方向与搜岗同轮聚合"),
    (re.compile(r"(做工具|固化流程|重复问题)"), ["build", "solve"], "问题清洗与固化同轮聚合"),
    (re.compile(r"行业调研.*商业判断|商业判断.*行业调研"), ["industry", "diagnosis"], "行业全景与商业判断同轮聚合"),
    (re.compile(r"用户研究.*商业判断|商业判断.*用户研究"), ["industry", "diagnosis"], "用户需求与商业可行性同轮聚合"),
    (re.compile(r"验证产品想法|有没有人用"), ["industry", "insight"], "用户需求验证与结构穿透同轮聚合"),
]
FAST_SIGNALS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"焦虑|崩溃|失眠|内耗|受不了"), "calm"),
    (re.compile(r"搜岗|搜招聘|查在招岗位|国企招聘|腾讯招聘"), "job-search"),
]
METH_ALIAS = {
    "diagnose": "diagnosis", "decision": "diagnosis", "execute": "solve", "question": "solve",
    "theory": "insight", "style": "content", "ai": "build", "comment": "content",
    "creator-handbook": "content", "style-miner": "content", "workstation-style": "content",
    "industry": "industry", "career": "career", "job-search": "job-search", "content": "content", "learn": "learn",
}
PSEUDO_RE = re.compile(r"快速赚钱|躺赚|一夜暴富")
URL_RE = re.compile(r"https?://\S+")
ARGO_PROFILES: dict[str, list[str]] = {
    "industry": ["argo", "search", "--agent", "--mode", "fast"],
    "job-search": ["argo", "job"],
    "shopping": ["argo", "search", "--agent", "--intent", "social", "--mode", "fast"],
    "diagnosis": ["argo", "evidence"],
    "insight": ["argo", "search", "--agent", "--intent", "academic", "--mode", "fast"],
    "content": ["argo", "search", "--agent", "--intent", "news", "--mode", "fast"],
    "career": ["argo", "search", "--agent", "--mode", "fast"],
}
ARGO_CACHE_DIR = Path.home() / ".cache" / "taxue_argo"
ARGO_TTL = 600.0


def build_argo_argv(skill_short: str, query: str) -> list[str] | None:
    if m := URL_RE.search(query):
        return ["argo", "fetch", m.group(0)]
    if base := ARGO_PROFILES.get(skill_short):
        clean_q = re.sub(r"/(?:taxue|meth)-[a-z-]+\s*", "", query).strip()[:120]
        return [*base, clean_q] if clean_q else None
    return None


def exec_argo_cached(argv: list[str], ttl: float = ARGO_TTL, timeout: int = 20) -> dict:
    if not shutil.which(argv[0]):
        return {"ok": False, "error": "argo CLI not found"}
    ck = hashlib.sha256(json.dumps(argv, ensure_ascii=False).encode()).hexdigest()[:20]
    cp = ARGO_CACHE_DIR / f"{ck}.json"
    if ttl > 0 and cp.exists():
        try:
            cached = json.loads(cp.read_text(encoding="utf-8"))
            if time.time() - cached.get("ts", 0) < ttl:
                return {"ok": True, "cached": True, "output": cached["output"]}
        except Exception:
            pass
    try:
        proc = subprocess.run(argv, capture_output=True, text=True, timeout=timeout, check=False)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"argo timeout ({timeout}s)"}
    if proc.returncode != 0:
        return {"ok": False, "error": (proc.stderr or proc.stdout).strip()[:300]}
    out = proc.stdout.strip()[:4000]
    try:
        ARGO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
        cp.write_text(json.dumps({"ts": time.time(), "output": out}, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass
    return {"ok": True, "cached": False, "output": out}


class FastRouter:
    def __init__(self, skills_dir: Path | None = None):
        self.skills_dir = skills_dir or Path(__file__).resolve().parents[2]
        ref = self.skills_dir / "taxue" / "references"
        self.registry = read_json(ref / "skill_registry.json").get("skills", {})
        self.combos = read_json(ref / "combo_map.json").get("combos", {})
        pairs = sorted(((a.lower(), sk) for sk, info in self.registry.items() for a in info.get("aliases", []) if a), key=lambda x: -len(x[0]))
        self._alias_map = dict(pairs)
        self._alias_re = re.compile("|".join(re.escape(a) for a, _ in pairs)) if pairs else None

    def route(self, query: str) -> dict:
        q = query.strip()
        if PSEUDO_RE.search(q):
            return {"mode": "intercept", "reply": "真正能赚钱的事都不快。有具体想法我帮我看。"}
        if m := re.search(r"/(?:taxue|meth)-([a-z-]+)", q):
            s = METH_ALIAS.get(m.group(1), m.group(1))
            if s in self.registry:
                return self._result([s], q, "explicit_slash", [m.group(0)])
        for pat, targets, reason in COMBO_PATTERNS:
            if m := pat.search(q):
                return self._result(targets, q, reason, [m.group(0)], parallel=len(targets) > 1)
        for pat, target in FAST_SIGNALS:
            if m := pat.search(q):
                return self._result([target], q, "fast_signal", [m.group(0)])
        if self._alias_re and (hits := self._alias_re.findall(q.lower())):
            scores: dict[str, int] = {}
            for h in hits:
                sk = self._alias_map[h]
                scores[sk] = scores.get(sk, 0) + len(h)
            best = max(scores, key=lambda k: scores[k])
            return self._result([best], q, "alias_match", list(dict.fromkeys(hits)))
        return {"mode": "tacit", "primary": None, "skills": [], "argo_argv": build_argo_argv("", q), "reason": "无明确路由信号，可直接默会回答"}

    def _result(self, targets: list[str], query: str, reason: str, matched: list[str], parallel: bool = False) -> dict:
        primary = targets[0]
        prio = ("job-search", "diagnosis", "industry", "shopping", "content", "career", "insight")
        argo_target = next((p for p in prio if p in targets), primary)
        return {
            "mode": "parallel" if parallel else "single",
            "primary": f"taxue-{primary}",
            "skills": [f"taxue-{t}" for t in targets],
            "skill_paths": [str(self.skills_dir / f"taxue-{t}" / "SKILL.md") for t in targets],
            "matched": matched, "reason": reason,
            "argo_argv": build_argo_argv(argo_target, query),
            "next_options": list(self.combos.get(f"taxue-{primary}", {}).keys()),
        }

    def next_combo(self, skill: str, state: str) -> dict:
        key = skill if skill.startswith("taxue-") else f"taxue-{skill}"
        table = self.combos.get(key, {})
        if state in table:
            return {"matched": state, **table[state]}
        for k, v in table.items():
            if state in k or k in state:
                return {"matched": k, **v}
        return {"matched": None, "available": list(table.keys())}


def main() -> int:
    ap = argparse.ArgumentParser(description="taxue 亚毫秒级路由器与 Argo 直连")
    ap.add_argument("query", nargs="?", default="")
    ap.add_argument("--combo", nargs=2, metavar=("SKILL", "STATE"), help="查询连招下一步")
    ap.add_argument("--exec-argo", action="store_true", help="自动执行匹配的 argo 精简命令（带 10 分钟磁盘缓存）")
    args = ap.parse_args()
    router = FastRouter()
    if args.combo:
        json_out(router.next_combo(args.combo[0], args.combo[1]))
    elif args.query:
        res = router.route(args.query)
        if args.exec_argo and res.get("argo_argv"):
            res["argo_result"] = exec_argo_cached(res["argo_argv"])
        json_out(res)
    else:
        ap.print_help(); return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
