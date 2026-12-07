"""_tencent_api.py — join.qq.com 共享高速 HTTP 客户端（SSRF 校验 + DNS 缓存 + 磁盘 TTL 缓存 + 并发池）。"""

from __future__ import annotations
import argparse, concurrent.futures, hashlib, ipaddress, json, os, socket, sys, time
import urllib.error, urllib.parse, urllib.request
from pathlib import Path
from typing import Any, Callable, Sequence

BASE = "https://join.qq.com/api/v1"
CACHE_DIR = Path(os.environ.get("TAXUE_RECRUIT_CACHE", Path.home() / ".cache" / "taxue_recruit"))
LIST_LIMIT_DEFAULT = 30
_DNS_OK: set[str] = set()
_MEM_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}


def configure_output_encoding() -> None:
    for s in (sys.stdout, sys.stderr):
        if callable(fn := getattr(s, "reconfigure", None)):
            try:
                fn(encoding="utf-8", errors="replace")
            except Exception:
                pass


def validate_url(url: str) -> None:
    p = urllib.parse.urlparse(url)
    if p.scheme != "https" or p.hostname != "join.qq.com":
        raise ValueError(f"不允许的请求目标: {url}")
    if p.hostname not in _DNS_OK:
        ip = ipaddress.ip_address(socket.getaddrinfo(p.hostname, None)[0][4][0])
        if not ip.is_global or ip.is_private or ip.is_loopback or ip.is_reserved or ip.is_link_local:
            raise ValueError(f"解析到受限制地址: {ip}")
        _DNS_OK.add(p.hostname)


def _cache_key(method: str, url: str, body: str) -> str:
    return hashlib.sha256(f"{method}:{url}:{body}".encode()).hexdigest()[:24]


def _disk_get(key: str, ttl: float) -> dict[str, Any] | None:
    if ttl <= 0:
        return None
    if key in _MEM_CACHE and time.time() - _MEM_CACHE[key][0] < ttl:
        return _MEM_CACHE[key][1]
    p = CACHE_DIR / f"{key}.json"
    if not p.exists():
        return None
    try:
        obj = json.loads(p.read_text(encoding="utf-8"))
        if time.time() - obj.get("ts", 0) < ttl:
            _MEM_CACHE[key] = (obj["ts"], obj["data"])
            return obj["data"]
    except Exception:
        pass
    return None


def _disk_set(key: str, data: dict[str, Any]) -> None:
    now = time.time()
    _MEM_CACHE[key] = (now, data)
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        (CACHE_DIR / f"{key}.json").write_text(json.dumps({"ts": now, "data": data}, ensure_ascii=False), encoding="utf-8")
    except OSError:
        pass


def request_json(
    url: str,
    method: str = "GET",
    body: dict[str, Any] | None = None,
    referer: str = "https://join.qq.com/",
    timeout: int = 15,
    retries: int = 2,
    cache_ttl: float = 300.0,
) -> dict[str, Any]:
    try:
        validate_url(url)
    except ValueError as e:
        return {"error": str(e), "status": -1, "message": str(e)}

    m = method.upper()
    body_str = json.dumps(body or {}, ensure_ascii=False, sort_keys=True) if m == "POST" else ""
    ck = _cache_key(m, url, body_str)
    if (hit := _disk_get(ck, cache_ttl)) is not None:
        return hit

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": referer,
        "Accept": "application/json, text/plain, */*",
    }
    raw_body = None
    if m == "POST":
        headers["Content-Type"] = "application/json;charset=UTF-8"
        headers["Origin"] = "https://join.qq.com"
        raw_body = body_str.encode("utf-8")

    last_err = ""
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=raw_body, headers=headers, method=m)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            if isinstance(data, dict) and "error" not in data:
                if cache_ttl > 0:
                    _disk_set(ck, data)
                return data
            return {"data": data}
        except Exception as e:
            last_err = str(e)
            if attempt < retries:
                time.sleep(0.3 * (attempt + 1))
    return {"error": last_err, "status": -1, "message": f"请求失败: {last_err}"}


def map_parallel(fn: Callable[[Any], Any], items: Sequence[Any], max_workers: int = 8) -> list[Any]:
    if len(items) <= 1:
        return [fn(x) for x in items]
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(max_workers, len(items))) as pool:
        return list(pool.map(fn, items))


def render_json(result: dict[str, Any], keys: Sequence[str], limit: int = LIST_LIMIT_DEFAULT, full: bool = False, pretty: bool = False) -> str:
    if not full and limit > 0:
        for k in keys:
            val = result.get(k)
            if isinstance(val, list) and len(val) > limit:
                result[f"{k}_total"] = len(val)
                result[k] = val[:limit]
                result["truncated"] = True
    return json.dumps(result, ensure_ascii=False, indent=2 if pretty else None)


def common_output_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--compact", action="store_true", default=argparse.SUPPRESS, help="紧凑 JSON（默认）")
    p.add_argument("--pretty", action="store_true", default=argparse.SUPPRESS, help="缩进输出")
    p.add_argument("--full", action="store_true", default=argparse.SUPPRESS, help="不截断列表")
    p.add_argument("--limit", type=int, default=argparse.SUPPRESS, help=f"列表最多渲染条数，默认 {LIST_LIMIT_DEFAULT}")
    return p
