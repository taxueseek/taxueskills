#!/usr/bin/env python3
"""腾讯校招官网实时数据抓取引擎（notices / notice / flow / talks / families / latest）。"""

from __future__ import annotations
import re, sys, urllib.parse
from datetime import datetime
from html import unescape
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _tencent_api as api

api.configure_output_encoding()
NOTICE_LIST = f"{api.BASE}/noticeDynamic/getNoticeDynamicList"
NOTICE_DETAIL = f"{api.BASE}/noticeDynamic/getNoticeDynamicById"
REFERER = "https://join.qq.com/notice.html"
FLOW_TERMS = (
    "招聘对象", "投递", "简历", "网申", "岗位", "修改", "志愿", "部门", "课题",
    "测评", "笔试", "面试", "通知", "进展", "流程", "截止", "时间", "内推", "伯乐码",
    "青云", "实习", "校招", "应届", "录用", "offer", "签约", "毁约", "转正", "材料",
)
RE_BR = re.compile(r"(?i)<\s*(br|/p|/div|/li|/tr|/h[1-6])\b[^>]*>")
RE_TAG = re.compile(r"<[^>]+>")
RE_TIME_FMT = ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%Y-%m-%d", "%Y/%m/%d %H:%M:%S", "%Y/%m/%d")


def html_to_text(raw: str) -> str:
    if not raw:
        return ""
    s = unescape(RE_TAG.sub("", RE_BR.sub("\n", raw))).replace("\xa0", " ")
    return "\n".join(line.strip() for line in s.splitlines() if line.strip())


def parse_time(text: str | None, fallback: datetime | None = None) -> datetime | None:
    s = (text or "").strip()
    if not s:
        return fallback
    for fmt in RE_TIME_FMT:
        try:
            return datetime.strptime(s, fmt)
        except ValueError:
            pass
    if m := re.search(r"(\d{4})[-/.年](\d{1,2})[-/.月](\d{1,2})", s):
        return datetime(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    return fallback


def extract_terms(query: str) -> list[str]:
    q = (query or "").strip()
    ql = q.lower()
    terms = [t for t in FLOW_TERMS if t.lower() in ql]
    terms.extend(re.findall(r"[A-Za-z][A-Za-z0-9+#.-]{1,20}", q))
    if not terms:
        terms.extend(w for w in re.split(r"[\s,，。？?、/|]+", q) if len(w) >= 2)
    return list(dict.fromkeys(terms))[:12]


def score_notice(query: str, notice: dict[str, Any], content: str = "") -> tuple[int, list[str]]:
    terms = extract_terms(query)
    title, tag = str(notice.get("title") or "").lower(), str(notice.get("tag") or "").lower()
    body = content.lower()
    score, matched = 0, []
    for t in terms:
        tl = t.lower()
        hit = False
        if tl in title:
            score += 6; hit = True
        if tl in tag:
            score += 4; hit = True
        if body and tl in body:
            score += min(body.count(tl), 4) * 2; hit = True
        if hit:
            matched.append(t)
    if "faq" in title or "常见问题" in title or "指引" in title or "指南" in title:
        score += 2
    return score, matched


def recency_score(pub: str | None, qdt: datetime) -> int:
    dt = parse_time(pub)
    if not dt:
        return 0
    days = (qdt - dt).days
    return max(0, 500 - days) if days >= 0 else max(-300, -100 - abs(days))


def best_excerpt(content: str, terms: list[str], max_chars: int = 900) -> str:
    compact = re.sub(r"\s+", " ", content).strip()
    if len(compact) <= max_chars:
        return compact
    low = compact.lower()
    pos = [low.find(t.lower()) for t in terms if low.find(t.lower()) >= 0]
    start = max(min(pos) - 260, 0) if pos else 0
    return compact[start : start + max_chars].strip()


def get_notices() -> dict[str, Any]:
    data = api.request_json(NOTICE_LIST, referer=REFERER, cache_ttl=300.0)
    if "error" in data:
        return data
    items = [
        {
            "id": x.get("id"), "title": x.get("title"), "tag": x.get("noticeTag"),
            "publish_time": x.get("publisheTimeTxt"), "type": "视频" if x.get("newsType") == 2 else "公告",
            "detail_url": f"https://join.qq.com/detail.html?id={x.get('id')}",
        }
        for x in ((data.get("data") or {}).get("list") or [])
    ]
    return {"count": len(items), "notices": items, "source_url": REFERER}


def get_notice_detail(notice_id: str) -> dict[str, Any]:
    nid = str(notice_id or "").strip()
    if not nid or len(nid) > 80 or not re.fullmatch(r"[A-Za-z0-9_-]+", nid):
        return {"error": "无效 notice id"}
    data = api.request_json(f"{NOTICE_DETAIL}?{urllib.parse.urlencode({'id': nid})}", referer=REFERER, cache_ttl=3600.0)
    if "error" in data:
        return data
    d = data.get("data") or {}
    return {
        "id": d.get("id"), "title": d.get("title"), "tag": d.get("noticeTag"),
        "publish_time": d.get("publisheTimeTxt"),
        "detail_url": f"https://join.qq.com/detail.html?id={d.get('id') or nid}",
        "content_text": html_to_text(d.get("cont") or ""),
    }


def match_flow_notices(query: str, question_time: str = "", top_k: int = 3, max_detail: int = 6) -> dict[str, Any]:
    q = (query or "").strip()
    if not q:
        return {"success": False, "message": "缺少 query，无法匹配通用流程公告"}
    qdt = parse_time(question_time, datetime.now()) or datetime.now()
    res = get_notices()
    if "error" in res or not (notices := res.get("notices") or []):
        return {"success": False, "message": res.get("error", "官网公告列表为空"), "source_url": REFERER}

    scored = sorted(
        ((score_notice(q, n)[0] * 1000 + recency_score(n.get("publish_time"), qdt), n) for n in notices),
        key=lambda x: x[0], reverse=True,
    )[: max(1, min(max_detail, len(notices)))]
    details = api.map_parallel(lambda item: get_notice_detail(str(item[1].get("id") or "")), scored)

    enriched = []
    for _, d in zip(scored, details):
        if "error" in d:
            continue
        content = str(d.get("content_text") or "")
        ts, matched = score_notice(q, d, content)
        rs = recency_score(d.get("publish_time"), qdt)
        enriched.append((ts * 1000 + rs, ts, rs, d, matched))
    if not enriched:
        return {"success": False, "message": "未能获取公告详情", "source_url": REFERER}

    enriched.sort(key=lambda x: x[0], reverse=True)
    selected = [
        {
            "id": d.get("id"), "title": d.get("title"), "tag": d.get("tag"),
            "publish_time": d.get("publish_time"), "detail_url": d.get("detail_url"),
            "match_score": fs, "text_score": ts, "time_score": rs, "matched_terms": m,
            "excerpt": best_excerpt(str(d.get("content_text") or ""), m or extract_terms(q)),
        }
        for fs, ts, rs, d, m in enriched[: max(1, top_k)]
    ]
    return {"success": True, "source": "join.qq.com notice API", "source_url": REFERER,
            "query": q, "question_time": qdt.strftime("%Y-%m-%d %H:%M:%S"), "selected_notices": selected}


def get_talks() -> dict[str, Any]:
    data = api.request_json(f"{api.BASE}/jointalk/getTalkList", method="POST", referer=REFERER, cache_ttl=600.0)
    if "error" in data:
        return data
    talks = [
        {
            "id": x.get("id"), "session": x.get("session"), "content": x.get("content"),
            "date": x.get("dateTxt"), "time": x.get("timeTxt"),
            "type": "线上直播" if x.get("talkType") == 2 else "线下专场",
            "live_qr": x.get("liveQRCodeUrl"), "playback_url": x.get("playUrl") or "",
        }
        for x in ((data.get("data") or {}).get("list") or [])
    ]
    return {"count": len(talks), "talks": talks}


def get_position_families() -> dict[str, Any]:
    data = api.request_json(f"{api.BASE}/position/getPositionFamily", referer=REFERER, cache_ttl=86400.0)
    if "error" in data:
        return data
    fams = [
        {"id": it.get("id"), "fid": fid, "title": it.get("title"), "is_qingyun": bool(it.get("isQingyun"))}
        for fid, lst in (data.get("data") or {}).items() for it in (lst or [])
    ]
    return {"count": len(fams), "families": fams}


def get_latest_overview() -> dict[str, Any]:
    notices, talks = api.map_parallel(lambda fn: fn(), [get_notices, get_talks])
    return {
        "latest_notices": (notices.get("notices") or [])[:3],
        "upcoming_talks": (talks.get("talks") or [])[:5],
    }


def main() -> int:
    raw = sys.argv[1:]
    pretty, full, limit, rest = False, False, api.LIST_LIMIT_DEFAULT, []
    i = 0
    while i < len(raw):
        a = raw[i]
        if a == "--pretty": pretty = True
        elif a == "--compact": pretty = False
        elif a == "--full": full = True
        elif a == "--limit" and i + 1 < len(raw):
            limit = int(raw[i + 1]); i += 1
        else:
            rest.append(a)
        i += 1

    cmd = rest[0] if rest else "latest"
    if cmd == "notices": res = get_notices()
    elif cmd == "notice" and len(rest) > 1: res = get_notice_detail(rest[1])
    elif cmd == "flow":
        q_parts, q_time, top_k, j = [], "", 3, 1
        while j < len(rest):
            if rest[j] in ("--question-time", "--time") and j + 1 < len(rest):
                q_time = rest[j + 1]; j += 2
            elif rest[j] == "--top-k" and j + 1 < len(rest):
                top_k = max(1, min(int(rest[j + 1]), 5)); j += 2
            elif rest[j] == "--query" and j + 1 < len(rest):
                q_parts.append(rest[j + 1]); j += 2
            else:
                q_parts.append(rest[j]); j += 1
        res = match_flow_notices(" ".join(q_parts), q_time, top_k)
    elif cmd == "talks": res = get_talks()
    elif cmd == "families": res = get_position_families()
    elif cmd == "latest": res = get_latest_overview()
    else:
        print("用法: fetch_recruit_info.py {notices|notice <id>|flow <query>|talks|families|latest} [--pretty|--compact|--full|--limit N]")
        return 1
    print(api.render_json(res, ("notices", "talks", "families"), limit=limit, full=full, pretty=pretty))
    return 0


if __name__ == "__main__":
    sys.exit(main())
