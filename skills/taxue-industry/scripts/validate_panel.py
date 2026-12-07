#!/usr/bin/env python3
"""validate_panel.py — Persona Studio 面板 schema 校验器（离线零依赖）。

用法:
  python3 validate_panel.py panels/<slug>.json | panels/ | --init | --self-test
"""

from __future__ import annotations
import json, re, sys, tempfile
from pathlib import Path

SCHEMA_VERSION = "1.0"
REQUIRED_DIMS = ("identity", "pain_points", "motivations", "behaviors", "decision_path", "language", "anti_persona")
VALID_CONF = {"L1", "L2", "L3"}
VALID_TYPES = {"user", "market", "competitor", "gtm"}
SLUG_RE = re.compile(r"^[a-z0-9-]+$")
PANELS_DIR = Path.home() / ".taxue" / "panels"


def validate_panel(path: Path) -> list[str]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        return [f"JSON 解析失败: {e}"]

    errs: list[str] = []
    if data.get("schema_version") != SCHEMA_VERSION:
        errs.append(f"schema_version 应为 {SCHEMA_VERSION}，实际 {data.get('schema_version')}")
    if not SLUG_RE.match(slug := data.get("slug", "")):
        errs.append(f"slug 应匹配 ^[a-z0-9-]+$，实际 '{slug}'")
    ptype = data.get("panel_type", "user")
    if ptype not in VALID_TYPES:
        return errs + [f"panel_type 应为 user/market/competitor/gtm，实际 '{ptype}'"]

    if ptype == "user":
        dims = data.get("dimensions", {})
        for d in REQUIRED_DIMS:
            if d not in dims:
                errs.append(f"缺少维度: {d}")
            elif not (attrs := dims[d].get("attributes", [])):
                errs.append(f"维度 {d} 的 attributes 为空")
            else:
                errs.extend(f"维度 {d} 第 {i} 条 attribute 缺 evidence 字段" for i, a in enumerate(attrs) if not a.get("evidence"))
    else:
        payload = data.get("payload", {})
        if ptype == "market":
            for k in ("tam", "verdict"):
                if not payload.get(k):
                    errs.append(f"market 面板缺 payload.{k}")
        elif ptype == "competitor":
            comps = payload.get("competitors", [])
            if not comps:
                errs.append("competitor 面板缺 payload.competitors（≥1）")
            errs.extend(f"competitor[{i}] 缺 name" for i, c in enumerate(comps) if not c.get("name"))
            if not payload.get("verdict"):
                errs.append("competitor 面板缺 payload.verdict")
        elif ptype == "gtm":
            for k in ("north_star_market", "value_proposition"):
                if not payload.get(k):
                    errs.append(f"gtm 面板缺 payload.{k}")
        if not data.get("evidence"):
            errs.append("商业面板缺顶层 evidence（来源链接列表）")

    if data.get("confidence") not in VALID_CONF:
        errs.append(f"confidence 应为 L1/L2/L3，实际 '{data.get('confidence')}'")
    return errs


def validate_index(panels_dir: Path | None = None) -> list[str]:
    pdir = panels_dir or PANELS_DIR
    idx = pdir / "index.json"
    if not idx.exists():
        return ["缺少 index.json 注册表"]
    try:
        panels = json.loads(idx.read_text(encoding="utf-8")).get("panels", [])
    except json.JSONDecodeError as e:
        return [f"index.json 解析失败: {e}"]
    existing = {p.stem for p in pdir.glob("*.json") if p.name != "index.json"}
    reg = {p.get("slug", "") for p in panels}
    return [f"注册表引用不存在的面板: {s}" for s in sorted(reg - existing)] + [
        f"面板 {s}.json 未注册到 index.json" for s in sorted(existing - reg)
    ]


def init_panels_dir(panels_dir: Path | None = None) -> int:
    pdir = panels_dir or PANELS_DIR
    pdir.mkdir(parents=True, exist_ok=True)
    idx = pdir / "index.json"
    if not idx.exists():
        idx.write_text(json.dumps({"schema_version": SCHEMA_VERSION, "panels": []}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"已初始化面板目录: {pdir}")
    return 0


def run_self_test() -> int:
    valid_user = {
        "schema_version": "1.0", "slug": "test-panel", "name": "测试", "confidence": "L2",
        "dimensions": {d: {"summary": "x", "attributes": [{"name": "a", "value": "b", "evidence": "C-01"}]} for d in REQUIRED_DIMS},
    }
    biz = lambda t, p, ev=("src",): {"schema_version": "1.0", "slug": f"{t}-1", "panel_type": t, "confidence": "L1", "evidence": list(ev), "payload": p}
    cases = [
        ("valid_user", valid_user, True),
        ("bad_dims", {**valid_user, "dimensions": {"identity": {"attributes": []}}}, False),
        ("no_evidence", {**valid_user, "dimensions": {**valid_user["dimensions"], "identity": {"attributes": [{"name": "a"}]}}}, False),
        ("good_market", biz("market", {"tam": {"value": "1亿"}, "verdict": "值得进"}), True),
        ("bad_market", biz("market", {"tam": {"value": "1亿"}}), False),
        ("good_comp", biz("competitor", {"competitors": [{"name": "A"}], "verdict": "红海"}), True),
        ("bad_comp", biz("competitor", {"competitors": []}), False),
        ("good_gtm", biz("gtm", {"north_star_market": "X", "value_proposition": "Y"}), True),
        ("no_biz_ev", biz("gtm", {"north_star_market": "X", "value_proposition": "Y"}, ev=()), False),
    ]
    fails = 0
    with tempfile.TemporaryDirectory() as td:
        for name, obj, expect_ok in cases:
            p = Path(td) / f"{name}.json"
            p.write_text(json.dumps(obj, ensure_ascii=False), encoding="utf-8")
            ok = not validate_panel(p)
            if ok != expect_ok:
                fails += 1
                print(f"FAIL: {name} (expect_ok={expect_ok})")
    print("self-test PASS" if not fails else f"self-test FAIL ({fails})")
    return 1 if fails else 0


def main() -> int:
    if len(sys.argv) < 2:
        print("用法: validate_panel.py <file|dir> | --init | --self-test")
        return 1
    arg = sys.argv[1]
    if arg == "--init":
        return init_panels_dir()
    if arg == "--self-test":
        return run_self_test()
    target = Path(arg)
    files = sorted(p for p in target.glob("*.json") if p.name != "index.json") if target.is_dir() else [target]
    bad = 0
    for f in files:
        errs = validate_panel(f)
        if errs:
            bad += 1
            print(f"[FAIL] {f.name}: " + "; ".join(errs))
        else:
            print(f"[PASS] {f.name}")
    if target.is_dir():
        for e in validate_index(target):
            bad += 1
            print(f"[FAIL] index.json: {e}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
