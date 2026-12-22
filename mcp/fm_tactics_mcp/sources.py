"""Kaynak sitelerden nazik (robots.txt'e uyan, yavas) veri cekme.

Sadece herkese acik liste sayfalari okunur; taktik dosyalari indirilmez ve sayfa icerigi
saklanmaz, yalnizca ozet metadata ve orijinal baglanti tutulur.
"""
from __future__ import annotations

import time
import urllib.robotparser
from urllib.parse import urlparse

import httpx

USER_AGENT = "fm-tactics-lab/0.1 (kisisel arastirma; yavas ve robots.txt'e uyumlu)"
DELAY_SECONDS = 3.0

# (kaynak, ilk sayfa URL'si, sayfalama parametresi, ilk sayfa numarasi)
SOURCES = {
    "fmscout": ("https://www.fmscout.com/c-fm27-tactics.html", "d", 1),
    "sortitoutsi": ("https://sortitoutsi.net/football-manager-2027-tactics", "page", 1),
    "thefmu": ("https://www.thefmu.net/taktik-merkezi/", "page", 1),
    "ffscout": ("https://www.ffscout.net/fm-tactics/fm27", None, 1),
}

_robots: dict[str, urllib.robotparser.RobotFileParser] = {}


def allowed(url: str) -> bool:
    host = urlparse(url)
    root = f"{host.scheme}://{host.netloc}"
    rp = _robots.get(root)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        try:
            r = httpx.get(root + "/robots.txt", headers={"User-Agent": USER_AGENT}, timeout=15)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except httpx.HTTPError:
            rp.parse([])
        _robots[root] = rp
    return rp.can_fetch(USER_AGENT, url)


def page_url(source: str, page: int) -> str:
    base, param, first = SOURCES[source]
    if param is None or page == first:
        return base
    return f"{base}?{param}={page}"


def fetch(url: str) -> tuple[str | None, str | None]:
    """(html, hata). robots engellerse veya ag hatasi olursa html None doner."""
    if not allowed(url):
        return None, "robots.txt bu adresi engelliyor"
    try:
        r = httpx.get(url, headers={"User-Agent": USER_AGENT}, timeout=30, follow_redirects=True)
    except httpx.HTTPError as e:
        return None, f"ag hatasi: {e}"
    if r.status_code != 200:
        return None, f"HTTP {r.status_code}"
    return r.text, None


def polite_sleep() -> None:
    time.sleep(DELAY_SECONDS)
