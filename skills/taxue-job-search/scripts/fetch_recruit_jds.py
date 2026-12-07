#!/usr/bin/env python3
"""腾讯校招官网岗位 JD 抓取与简历匹配引擎（并发翻页 + 磁盘 TTL 缓存）。"""

from __future__ import annotations
import argparse, math, re, sys, time, urllib.parse
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tencent_api as api

api.configure_output_encoding()
POST_PAGE = "https://join.qq.com/post.html"
DETAIL_PAGE = "https://join.qq.com/post_detail.html?postid={post_id}"
DEFAULT_PAGE_SIZE = 20
CATALOG_MAX_PAGES = 12

PROJECT_KEYWORDS = {
    "实习": [1, 2], "暑期实习": [1], "日常实习": [2], "应届": [3, 4], "校招": [3, 4],
    "青云": [14], "青云计划": [14], "营销": [5], "技术大咖": [14],
}
CITY_TERMS = ["深圳", "北京", "上海", "广州", "成都", "杭州", "武汉", "南京", "西安", "厦门", "香港", "新加坡", "海外"]
TECH_TERMS = [
    "Python", "C++", "Java", "Go", "Golang", "Rust", "JavaScript", "TypeScript", "SQL",
    "后台", "后端", "前端", "客户端", "移动", "算法", "机器学习", "深度学习", "大模型", "LLM", "NLP", "CV", "多模态", "推荐", "搜索", "广告",
    "数据", "数据分析", "数据科学", "产品", "产品经理", "运营", "测试", "测开", "安全", "游戏", "引擎", "图形", "音视频",
    "分布式", "高并发", "MySQL", "Redis", "Kafka", "Kubernetes", "Docker", "PyTorch", "TensorFlow", "Linux",
]
LOCAL_RECALL_TERMS = tuple(PROJECT_KEYWORDS) + tuple(CITY_TERMS)


def _int_list(raw: str | list[int] | None) -> list[int]:
    if not raw:
        return []
    if isinstance(raw, list):
        return [int(x) for x in raw if str(x).strip().isdigit()]
    return [int(x) for x in re.split(r"[,，\s]+", str(raw).strip()) if x.isdigit()]


def get_dicts() -> dict[str, Any]:
    endpoints = {
        "projects": "/project/getProjectList",
        "bgs": "/bg/getBgList",
        "work_cities": "/city/getWorkCityList",
        "recruit_cities": "/city/getRecruitCityList",
        "position_families": "/position/getPositionFamily",
    }
    keys = list(endpoints)
    res = api.map_parallel(lambda k: api.request_json(f"{api.BASE}{endpoints[k]}", referer=POST_PAGE, cache_ttl=86400.0), keys)
    return {"success": True, "source": "join.qq.com", **{k: (r.get("data") or {}) for k, r in zip(keys, res)}}


def _all_project_ids() -> list[int]:
    data = api.request_json(f"{api.BASE}/project/getProjectList", referer=POST_PAGE, cache_ttl=86400.0).get("data")
    ids: list[int] = []
    def walk(x: Any):
        if isinstance(x, dict):
            if str(x.get("id", "")).isdigit(): ids.append(int(x["id"]))
            for v in x.values(): walk(v)
        elif isinstance(x, list):
            for it in x: walk(it)
    walk(data)
    return sorted(set(ids)) or [1, 2, 3, 4, 5, 14]


def _fmt_item(x: dict[str, Any]) -> dict[str, Any]:
    pid = str(x.get("postId") or "")
    return {
        "post_id": pid, "position_id": x.get("positionId"), "position_code": x.get("position"),
        "title": x.get("positionTitle") or "", "direction_id": x.get("positionFamily"),
        "project_id": x.get("projectId"), "project_name": x.get("projectName") or "",
        "recruit_label": x.get("recruitLabelName") or "", "bgs": (x.get("bgs") or "").strip(),
        "work_cities": (x.get("workCities") or "").strip(), "source": x.get("positionSource") or "join.qq.com",
        "apply_url": DETAIL_PAGE.format(post_id=urllib.parse.quote(pid)) if pid else POST_PAGE,
    }


def _search_api(keyword="", project_ids=None, bg_ids=None, work_city_ids=None, recruit_city_ids=None,
                position_family_ids=None, page_index=1, page_size=DEFAULT_PAGE_SIZE) -> dict[str, Any]:
    body = {
        "projectIdList": project_ids or _all_project_ids(),
        "projectMappingIdList": [], "keyword": (keyword or "").strip()[:30],
        "bgList": bg_ids or [], "workCountryType": 0,
        "workCityList": work_city_ids or [], "recruitCityList": recruit_city_ids or [],
        "positionFidList": position_family_ids or [],
        "pageIndex": max(1, int(page_index)), "pageSize": max(1, min(int(page_size), 100)),
    }
    ts = int(time.time() * 1000)
    data = api.request_json(f"{api.BASE}/position/searchPosition?timestamp={ts}", method="POST", body=body, referer=POST_PAGE, cache_ttl=300.0)
    payload = data.get("data") or {}
    items = [_fmt_item(x) for x in (payload.get("positionList") or [])]
    ok = data.get("status") == 0
    return {"success": ok, "source": "join.qq.com", "query": body, "count": payload.get("count", len(items)),
            "page_index": body["pageIndex"], "page_size": body["pageSize"], "positions": items,
            "message": data.get("message") or ("ok" if ok else "接口返回异常")}


def _kw_terms(keyword: str) -> list[str]:
    kw = (keyword or "").strip()
    if not kw:
        return []
    ql = kw.lower()
    terms = ["青云" if t.lower() == "qingyun" else t for t in (*PROJECT_KEYWORDS, *TECH_TERMS, *CITY_TERMS, "qingyun") if t.lower() in ql]
    terms.extend(re.findall(r"[A-Za-z][A-Za-z0-9+#.]{1,20}", kw))
    if not terms:
        terms.extend(x for x in re.split(r"[\s,，/、|]+", kw) if x)
    return list(dict.fromkeys(x.lower() for x in terms if x.strip()))


def _local_hits(item: dict[str, Any], terms: list[str]) -> int:
    if not terms:
        return 1
    hay = " ".join(str(item.get(k) or "") for k in ("title", "project_name", "recruit_label", "bgs", "work_cities", "position_code")).lower()
    return sum(1 for t in terms if t in hay)


def fetch_all_positions(max_pages=50, page_size=100, keyword="", **filters) -> dict[str, Any]:
    ps = max(1, min(int(page_size or 100), 100))
    first = _search_api(keyword="", page_index=1, page_size=ps, **filters)
    if not first.get("success"):
        return {"success": False, "source": "join.qq.com", "message": first.get("message"), "positions": []}
    all_items = list(first.get("positions") or [])
    total = int(first.get("count") or len(all_items))
    need_pages = min(max(1, int(max_pages or 1)), math.ceil(total / ps))
    if need_pages > 1:
        pages = api.map_parallel(lambda p: _search_api(keyword="", page_index=p, page_size=ps, **filters), range(2, need_pages + 1))
        for res in pages:
            if res.get("success"):
                all_items.extend(res.get("positions") or [])
    if keyword:
        terms = _kw_terms(keyword)
        scored = sorted(((h, x) for x in all_items if (h := _local_hits(x, terms)) > 0), key=lambda p: p[0], reverse=True)
        matched = [x for _, x in scored]
    else:
        matched = all_items
    return {"success": True, "source": "join.qq.com", "count": len(matched) if keyword else total,
            "fetched": len(all_items), "positions": matched, "keyword": keyword or ""}


def search_positions(keyword="", recall: bool | None = None, recall_max_pages=CATALOG_MAX_PAGES, **kw) -> dict[str, Any]:
    res = _search_api(keyword=keyword, **kw)
    kw_s = (keyword or "").strip()
    if not kw_s or not res.get("success"):
        return res
    api_total, api_items = int(res.get("count") or 0), res.get("positions") or []
    res["api_total"], res["api_title_match_count"] = api_total, len(api_items)
    need = recall if recall is not None else (api_total == 0 or any(t in kw_s for t in LOCAL_RECALL_TERMS))
    if not need:
        res["local_field_match_count"], res["local_recall"] = 0, "skipped"
        return res
    filt = {k: kw[k] for k in ("project_ids", "bg_ids", "work_city_ids", "recruit_city_ids", "position_family_ids") if k in kw}
    all_res = fetch_all_positions(max_pages=max(1, int(recall_max_pages or CATALOG_MAX_PAGES)), page_size=100, keyword=kw_s, **filt)
    local = (all_res.get("positions") or []) if all_res.get("success") else []
    seen, merged = set(), []
    for item in (*api_items, *local):
        key = item.get("post_id") or item.get("position_id") or item.get("title")
        if key not in seen:
            seen.add(key); merged.append(item)
    res.update({"positions": merged, "count": len(merged), "local_field_match_count": len(local), "local_recall": "full-sweep"})
    return res


def get_jd_detail(post_id: str) -> dict[str, Any]:
    pid = (post_id or "").strip()
    if not pid or len(pid) > 80 or not re.fullmatch(r"[A-Za-z0-9_-]+", pid):
        return {"success": False, "source": "join.qq.com", "message": "无效 postId", "post_id": pid, "data": None}
    q = urllib.parse.quote(pid)
    data = api.request_json(f"{api.BASE}/jobDetails/getJobDetailsByPostId?postId={q}", referer=DETAIL_PAGE.format(post_id=q), cache_ttl=3600.0)
    d = data.get("data") or {}
    if data.get("status") != 0 or not d:
        return {"success": False, "source": "join.qq.com", "message": data.get("message") or "未获取到岗位详情", "post_id": pid}
    first_of = lambda ks: next(((k, str(d[k]).strip()) for k in ks if str(d.get(k) or "").strip()), ("", ""))
    dk, dv = first_of(("desc", "topicDetail", "introduction"))
    rk, rv = first_of(("request", "topicRequirement"))
    return {"success": True, "source": "join.qq.com", "jd": {
        "post_id": str(d.get("postId") or pid), "title": d.get("title") or "", "direction": d.get("tidName") or "",
        "project_name": d.get("projectName") or "", "recruit_label": d.get("recruitLabelName") or "",
        "description": dv, "requirements": rv, "description_source_field": dk, "requirements_source_field": rk,
        "graduate_bonus": d.get("graduateBonus") or "", "intern_bonus": d.get("internBonus") or "",
        "introduction": d.get("introduction") or "", "work_cities": d.get("workCityList") or [],
        "recruit_cities": d.get("recruitCityList") or [], "is_qingyun": bool(d.get("isQingyun")),
        "apply_url": DETAIL_PAGE.format(post_id=urllib.parse.quote(str(d.get("postId") or pid))),
    }}


def match_resume(text: str, top_n: int = 5, detail_candidates: int = 30) -> dict[str, Any]:
    tl = (text or "").lower()
    terms = list(dict.fromkeys([t for t in TECH_TERMS if t.lower() in tl] + re.findall(r"[A-Za-z][A-Za-z0-9+#.]{1,20}", text or "")))[:20]
    cities = [c for c in CITY_TERMS if c in (text or "")][:8]
    pids = sorted({i for k, ids in PROJECT_KEYWORDS.items() if k in (text or "") for i in ids})
    first = search_positions(keyword=" ".join(terms[:3]), project_ids=pids or None, page_index=1, page_size=100, recall=True)
    cands = first.get("positions") or []

    def score(hay: str) -> tuple[int, list[str]]:
        hl, s, r = hay.lower(), 0, []
        for t in terms:
            if t.lower() in hl:
                s += 3 if len(t) > 2 else 1
                if len(r) < 4: r.append(f"技能/经历关键词匹配：{t}")
        for c in cities:
            if c in hay:
                s += 2
                if len(r) < 4: r.append(f"工作地偏好匹配：{c}")
        return s, r

    scored = sorted(((s, it, r) for it in cands if (sr := score(" ".join(str(it.get(k, "")) for k in ("title", "project_name", "recruit_label", "bgs", "work_cities")))) and (s := sr[0]) > 0 and (r := sr[1]) is not None),
                    key=lambda x: x[0], reverse=True)
    picked = (scored or [(0, x, []) for x in cands])[:detail_candidates]
    details = api.map_parallel(lambda pair: get_jd_detail(pair[1].get("post_id", "")), picked)
    enriched = []
    for (bs, it, br), det in zip(picked, details):
        jd = det.get("jd") or {}
        es, er = score(" ".join([jd.get("title", ""), jd.get("direction", ""), jd.get("description", ""), jd.get("requirements", ""), " ".join(jd.get("work_cities") or [])]))
        reasons = list(dict.fromkeys(br + er))[:4] or ["岗位信息来自腾讯校招官网，可结合简历细节判断"]
        enriched.append((bs + es, {**it, "jd": jd, "match_reasons": reasons}))
    enriched.sort(key=lambda x: x[0], reverse=True)
    return {"success": True, "source": "join.qq.com", "extracted_terms": terms, "city_preferences": cities,
            "project_filter": pids or "all", "matches": [x[1] for x in enriched[:top_n]]}


def main() -> int:
    common = api.common_output_parser()
    ap = argparse.ArgumentParser(description="腾讯校招官网岗位 JD 抓取与简历匹配", parents=[common])
    sub = ap.add_subparsers(dest="cmd")

    s = sub.add_parser("search", parents=[common])
    s.add_argument("--keyword", default="")
    s.add_argument("--project-ids", default="")
    s.add_argument("--bg-ids", default="")
    s.add_argument("--work-city-ids", default="")
    s.add_argument("--recruit-city-ids", default="")
    s.add_argument("--position-family-ids", default="")
    s.add_argument("--page-index", type=int, default=1)
    s.add_argument("--page-size", type=int, default=DEFAULT_PAGE_SIZE)
    s.add_argument("--recall", dest="recall", action="store_true", default=None)
    s.add_argument("--no-recall", dest="recall", action="store_false")
    s.add_argument("--recall-pages", type=int, default=CATALOG_MAX_PAGES)

    d = sub.add_parser("detail", parents=[common]); d.add_argument("post_id")
    a = sub.add_parser("all", parents=[common]); a.add_argument("--keyword", default=""); a.add_argument("--max-pages", type=int, default=50); a.add_argument("--page-size", type=int, default=100)
    m = sub.add_parser("match", parents=[common]); m.add_argument("text"); m.add_argument("--top-n", type=int, default=5)
    sub.add_parser("dicts", parents=[common])

    args = ap.parse_args()
    if args.cmd == "search":
        res = search_positions(keyword=args.keyword, project_ids=_int_list(args.project_ids) or None,
                               bg_ids=_int_list(args.bg_ids) or None, work_city_ids=_int_list(args.work_city_ids) or None,
                               recruit_city_ids=_int_list(args.recruit_city_ids) or None,
                               position_family_ids=_int_list(args.position_family_ids) or None,
                               page_index=args.page_index, page_size=args.page_size,
                               recall=args.recall, recall_max_pages=args.recall_pages)
    elif args.cmd == "detail": res = get_jd_detail(args.post_id)
    elif args.cmd == "all": res = fetch_all_positions(max_pages=args.max_pages, page_size=args.page_size, keyword=args.keyword)
    elif args.cmd == "match": res = match_resume(args.text, top_n=args.top_n)
    elif args.cmd == "dicts": res = get_dicts()
    else:
        ap.print_help(); return 1

    print(api.render_json(res, ("positions", "matches"), limit=getattr(args, "limit", api.LIST_LIMIT_DEFAULT),
                          full=getattr(args, "full", False), pretty=getattr(args, "pretty", False)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
