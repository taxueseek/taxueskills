#!/usr/bin/env python3
"""taxue 技能体系质量门 (Quality Gate) — 支持自动识别仓库 skills/ 目录或 --skills-dir。

用法: python3 taxue-quality-gate.py [--verbose] [--skills-dir PATH]
返回码: 0 = 全通过, 1 = 有告警, 2 = 有错误
"""

from __future__ import annotations
import argparse, json, re, sys
from datetime import date
from pathlib import Path
from _common import read_json, read_text

RETIRED = ("relate", "business", "roundtable", "speak", "talk", "weread", "traffic", "material", "breakdown")
RE_FM = re.compile(r"^---\s*\n(.*?)\n---", re.DOTALL)
RE_VER = re.compile(r"^\d+\.\d+\.\d+$")
RE_ANTI_1 = re.compile(r"###\s+失败\s+\d+")
RE_ANTI_2 = re.compile(r"失败\s+\d+[：:]")
RE_RETIRED = [(r, re.compile(rf"`{r}`|[去用]\s*{r}\b")) for r in RETIRED]

# (field, severity, label, regex, reason)
SUB_CHECKS = [
    ("anti_patterns", "error", "反模式声明", re.compile(r"反模式声明|常见失败", re.I), "必须记录已知失败模式"),
    ("do_not", "error", "DO NOT 边界声明", re.compile(r"DO NOT", re.I), "必须明确声明不处理什么"),
    ("shared_rules_ref", "warning", "共享规则引用", re.compile(r"shared-rules\.md|共享规则", re.I), "应引用 shared-rules.md"),
    ("version_footer", "warning", "版本脚注", re.compile(r"\*taxue-.*v\d+\.\d+\.\d+.*\*"), "末尾应有版本号脚注"),
    ("outcome_contract", "warning", "Outcome Contract", re.compile(r"Outcome Contract|产出契约", re.I), "建议明确交付契约"),
    ("quality_gate", "warning", "输出前质量门", re.compile(r"质量门|输出前.*查|自查", re.I), "建议有输出前自查"),
    ("evidence_source", "warning", "证据来源", re.compile(r"来源|证据|引用|标注.*可靠"), "结论必须可追到来源"),
    ("result_first", "warning", "结果优先", re.compile(r"结果优先|先结果|先给结果|先交付"), "先交付立场与可验证动作"),
]
SR_REQUIRED = [
    ("combo_followup", re.compile(r"连招收尾|可以接着|combo"), "连招收尾纪律"),
    ("memory_later", re.compile(r"记忆后置|开场不读|不读跨会话"), "记忆后置纪律"),
    ("evidence_source", re.compile(r"证据硬门|来源|证据"), "证据来源纪律"),
    ("result_first", re.compile(r"结果优先|先结果"), "结果优先纪律"),
]


def default_skills_dir() -> Path:
    candidate = Path(__file__).resolve().parents[2]
    return candidate if (candidate / "taxue" / "SKILL.md").exists() else Path.home() / ".agents" / "skills"


def parse_frontmatter(content: str) -> dict[str, str]:
    m = RE_FM.match(content)
    if not m:
        return {}
    meta = {}
    for line in m.group(1).splitlines():
        line = line.strip()
        if ":" in line:
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip().strip("\"'")
    return meta


def _issue(skill: str, severity: str, field: str, desc: str) -> dict:
    return {"file": skill, "skill": skill, "severity": severity, "field": field, "desc": desc}


def _routed_names(main_text: str) -> set[str]:
    found, active = set(), False
    for line in main_text.splitlines():
        if line.startswith("#"):
            active = ("路由" in line) or ("组合信号" in line)
        elif active and line.startswith("|"):
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if len(cells) >= 2:
                for tok in re.split(r"[+/、,，\s]+", cells[1]):
                    tok = tok.strip("`*")
                    if re.fullmatch(r"[a-z][a-z-]{2,}", tok):
                        found.add(tok)
    return found


def _imported_by_sibling(scripts_dir: Path, fname: str, py_cache: dict[Path, str]) -> bool:
    if not fname.endswith(".py") or len(fname) <= 3:
        return False
    pat = re.compile(rf"(?:^|\n)\s*(?:import|from)\s+{re.escape(fname[:-3])}\b")
    return any(sib.name != fname and pat.search(txt) for sib, txt in py_cache.items())


def run_quality_gate(skills_dir: Path, verbose: bool = False) -> tuple[list[dict], dict, list[dict]]:
    taxue_dir = skills_dir / "taxue"
    reg_path = taxue_dir / "references" / "skill_registry.json"
    cm_path = taxue_dir / "references" / "combo_map.json"
    registry = read_json(reg_path) if reg_path.exists() else {}
    registered = set(registry.get("skills", {}).keys())

    skills = []
    main_file = taxue_dir / "SKILL.md"
    if main_file.exists():
        skills.append({"name": "taxue", "path": main_file, "content": read_text(main_file)})
    for name in sorted(registered):
        sf = skills_dir / f"taxue-{name}" / "SKILL.md"
        if sf.exists():
            skills.append({"name": f"taxue-{name}", "path": sf, "content": read_text(sf)})

    issues: list[dict] = []
    pass_count = 0

    for s in skills:
        name, content = s["name"], s["content"]
        meta = parse_frontmatter(content)
        s["version"] = meta.get("version", "N/A")
        if verbose:
            print(f"  [{name}] v{s['version']}")
        si = []
        ver = meta.get("version", "")
        if not ver:
            si.append(_issue(name, "warning", "version", "缺少 version 字段"))
        elif not RE_VER.match(ver):
            si.append(_issue(name, "error", "version", f"版本号格式异常: {ver}"))

        if name != "taxue":
            for fid, sev, label, pat, reason in SUB_CHECKS:
                if not pat.search(content):
                    si.append(_issue(name, sev, fid, f"缺少 {label}: {reason}"))
            anti_cnt = len(RE_ANTI_1.findall(content)) or len(RE_ANTI_2.findall(content))
            if anti_cnt < 2:
                si.append(_issue(name, "warning", "anti_pattern_count", f"反模式只有 {anti_cnt} 条，建议至少 3 条"))
            if "输出末尾" in content and "主入口" not in content:
                si.append(_issue(name, "warning", "output_boundary", "有「输出末尾」章节但未提及导流交给主入口"))

        # 自带资产可达性
        base = s["path"].parent
        for sub in ("references", "scripts"):
            d = base / sub
            if not d.is_dir():
                continue
            py_cache = {p: read_text(p) for p in d.glob("*.py")} if sub == "scripts" else {}
            for f in sorted(d.iterdir()):
                if f.is_dir() or f.name.startswith((".", "__")):
                    continue
                if sub == "scripts" and _imported_by_sibling(d, f.name, py_cache):
                    continue
                if f.name not in content:
                    si.append(_issue(name, "warning", "orphan_asset", f"{sub}/{f.name} 未被 SKILL.md 引用（运行时不可达）"))

        issues.extend(si)
        if not si:
            pass_count += 1

    # registry <-> filesystem <-> main routing
    if not registry:
        issues.append(_issue("taxue", "warning", "registry", "SKILL_REGISTRY 不存在，跳过一致性检查"))
    else:
        for name in sorted(registered):
            if not (skills_dir / f"taxue-{name}" / "SKILL.md").exists():
                issues.append(_issue(name, "error", "registry_orphan", f"registry 登记了 {name}，但无 taxue-{name}/SKILL.md"))
        routed = _routed_names(skills[0]["content"]) if skills and skills[0]["name"] == "taxue" else set()
        for name in sorted(routed - registered):
            issues.append(_issue(name, "error", "route_unregistered", f"主入口路由到 {name}，但 registry 未登记"))
        for name in sorted(registered - routed):
            issues.append(_issue(name, "warning", "route_missing", f"registry 登记了 {name}，但主入口路由表未出现"))

    # shared-rules 完整性
    sr_path = taxue_dir / "references" / "shared-rules.md"
    if not sr_path.exists():
        issues.append(_issue("shared-rules", "error", "shared_rules_missing", "shared-rules.md 真源不存在"))
    else:
        sr_text = read_text(sr_path)
        for fid, pat, label in SR_REQUIRED:
            if not pat.search(sr_text):
                issues.append(_issue("shared-rules", "error", f"shared_rules_{fid}", f"shared-rules 真源缺少 {label}"))

    # combo_map 一致性
    if not cm_path.exists():
        issues.append(_issue("taxue", "error", "combo_map_missing", "combo_map.json 不存在"))
    else:
        try:
            combos = read_json(cm_path).get("combos", {})
            for sk, sigs in combos.items():
                short = sk.removeprefix("taxue-")
                if short not in registered:
                    issues.append(_issue("taxue", "error", "combo_unregistered", f"combo_map 含未登记技能 {sk}"))
                for sig, sv in sigs.items():
                    nxt = sv.get("next", "")
                    if nxt == sk:
                        issues.append(_issue("taxue", "error", "combo_self_loop", f"自环: {sk}.{sig} 指向自身"))
                    if nxt.removeprefix("taxue-") not in registered:
                        issues.append(_issue("taxue", "error", "combo_dead_exit", f"死出口: {sk}.{sig} → {nxt} 未登记"))
            for name in sorted(registered):
                cm_exits = {sv.get("next", "").removeprefix("taxue-") for sv in combos.get(f"taxue-{name}", {}).values()}
                reg_exits = set(registry["skills"][name].get("combo_exits", []))
                if cm_exits != reg_exits:
                    issues.append(_issue("taxue", "error", "combo_registry_drift",
                        f"{name} 出口漂移: reg-only={sorted(reg_exits - cm_exits)}, combo-only={sorted(cm_exits - reg_exits)}"))
        except (json.JSONDecodeError, OSError) as e:
            issues.append(_issue("taxue", "error", "combo_map_invalid", f"combo_map.json 解析失败: {e}"))

    # 退役技能死链
    targets = [(s["name"], s["content"]) for s in skills] + [
        (f"taxue/references/{r.name}", read_text(r)) for r in (taxue_dir / "references").glob("*.md")
    ]
    for tname, text in targets:
        for retired, pat in RE_RETIRED:
            if pat.search(text):
                issues.append(_issue(tname, "error", "dead_reference", f"引用已退役技能 {retired}（死链）"))

    errors = sum(1 for i in issues if i["severity"] == "error")
    warnings = len(issues) - errors
    return issues, {"scanned": len(skills), "pass": pass_count, "errors": errors, "warnings": warnings}, skills


def main() -> int:
    ap = argparse.ArgumentParser(description="taxue 技能体系质量门")
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--skills-dir", type=Path, default=None)
    args = ap.parse_args()
    skills_dir = args.skills_dir or default_skills_dir()
    issues, stats, skills = run_quality_gate(skills_dir, args.verbose)

    print("=" * 60)
    print(f"taxue 技能体系质量门报告 ({date.today().isoformat()}) | {skills_dir}")
    print("=" * 60)
    print(f"扫描: {stats['scanned']} | 通过: {stats['pass']} | 错误: {stats['errors']} | 告警: {stats['warnings']}\n")
    for sev, title in (("error", "错误（必须修复）"), ("warning", "告警（建议修复）")):
        items = [i for i in issues if i["severity"] == sev]
        if items:
            print(f"--- {title} ---")
            for i in items:
                print(f"  [{i['skill']}] {i['desc']}")
            print()
    if args.verbose:
        print("--- 逐技能详情 ---")
        by_skill: dict[str, int] = {}
        for i in issues:
            by_skill[i["skill"]] = by_skill.get(i["skill"], 0) + 1
        for s in skills:
            n = by_skill.get(s["name"], 0)
            oc = "✓" if re.search(r"Outcome Contract|产出契约", s["content"]) else " "
            qg = "✓" if "质量门" in s["content"] else " "
            print(f"  {s['name']:24s} v{s['version']:8s} OC:{oc} QG:{qg} → {'✓' if n == 0 else f'✗ ({n})'}")

    code = 2 if stats["errors"] else (1 if stats["warnings"] else 0)
    print(f"总评: {'✓ 全部通过' if code == 0 else '⚠ 有改进空间' if code == 1 else '✗ 需修复'}")
    return code


if __name__ == "__main__":
    sys.exit(main())
