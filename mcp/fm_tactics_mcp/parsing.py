"""Kaynak sitelerin HTML'ini ortak taktik kaydina cevirir.

UYARI: Siteler yapisini degistirebilir. Ayristiricilar tolerans odakli yazildi; bir kaynak
bozulursa sync sonucu 0 kayit doner ve uyari verir. Bu durumda ingest_tactic / CSV ice
aktarma yolu her zaman calisir.
"""
from __future__ import annotations

import re
from datetime import datetime

from bs4 import BeautifulSoup

from .patches import patch_for_date

SUPER_LIG_CLUBS = ["Galatasaray", "Fenerbahçe", "Fenerbahce", "Beşiktaş", "Besiktas",
                   "Trabzonspor", "Başakşehir", "Basaksehir"]

FORMATION_RE = re.compile(r"(?<![\d.])(\d(?:-\d){2,4})(?![\d.])")


def normalize_formation(raw: str) -> str | None:
    """'3-4-3-0' -> '3-4-3'. Saha oyuncusu toplami 10 olmayanlari reddeder."""
    parts = [int(x) for x in raw.split("-")]
    while parts and parts[-1] == 0:
        parts.pop()
    if len(parts) < 3 or sum(parts) != 10:
        return None
    return "-".join(str(p) for p in parts)


def find_formations(text: str) -> list[str]:
    out = []
    for m in FORMATION_RE.finditer(text):
        f = normalize_formation(m.group(1))
        if f and f not in out:
            out.append(f)
    return out


def formation_family(formation: str | None) -> str | None:
    if not formation:
        return None
    back = int(formation.split("-")[0])
    return {3: "back3", 4: "back4", 5: "back5"}.get(back, "other")


def _int(text: str | None) -> int | None:
    if text is None:
        return None
    m = re.search(r"-?\d[\d.,]*", text)
    if not m:
        return None
    return int(re.sub(r"[.,]", "", m.group(0)))


def _num(text: str | None) -> float | None:
    if text is None:
        return None
    m = re.search(r"-?\d+(?:\.\d+)?", text.replace(",", ""))
    return float(m.group(0)) if m else None


def detect_club(text: str) -> tuple[str | None, str | None]:
    for c in SUPER_LIG_CLUBS:
        if c.lower() in text.lower():
            return c, "Süper Lig"
    return None, None


def _abs(base: str, href: str) -> str:
    if href.startswith("http"):
        return href
    return base.rstrip("/") + "/" + href.lstrip("/")


# ----------------------------------------------------------------- theFMU
THEFMU_RE = re.compile(
    r"Topa Sahipken Diziliş\s+(?P<ip>\d(?:-\d){2,4})[^\n]*?"
    r"Top Rakipteyken Diziliş\s+(?P<oop>\d(?:-\d){2,4})[^\n]*?"
    r"Oynanan maç\s+(?P<played>\d+)\s+Atılan gol\s+(?P<gf>\d+)\s+"
    r"Galibiyet\s+(?P<w>\d+)\s+Beraberlik\s+(?P<d>\d+)\s+Yenilgi\s+(?P<l>\d+)"
    r".*?FM Sürümü\s+(?P<ver>FM\s?\d+)",
    re.S,
)


def parse_thefmu(html: str, base: str = "https://www.thefmu.net") -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    # Her kartta ayni adrese giden birden fazla baglanti olabilir (ilki genelde metni bos
    # gorsel baglantisi). Adrese gore grupla, basligi metni dolu olandan al.
    anchors_by_href: dict[str, list] = {}
    for a in soup.select('a[href*="/files/file/"]'):
        anchors_by_href.setdefault(a.get("href", ""), []).append(a)
    for href, anchors in anchors_by_href.items():
        if href in seen:
            continue
        card = None
        for a in anchors:
            node = a
            for _ in range(6):
                node = node.parent
                if node is None:
                    break
                if "Oynanan maç" in node.get_text(" ", strip=True):
                    card = node
                    break
            if card is not None:
                break
        if card is None:
            continue
        seen.add(href)
        text = " ".join(card.get_text(" ", strip=True).split())
        title = next((t for t in (x.get_text(" ", strip=True) for x in anchors) if t), "")
        if not title:
            heading = card.find(["h2", "h3", "h4"])
            title = heading.get_text(" ", strip=True) if heading else ""
        if not title:
            slug = href.rstrip("/").rsplit("/", 1)[-1]
            title = re.sub(r"^\d+-", "", slug).replace("-", " ").strip() or slug
        m = THEFMU_RE.search(text)
        rec = {"source": "thefmu", "url": _abs(base, href), "title": title or href}
        if m:
            rec.update(
                ip_formation=normalize_formation(m["ip"]), oop_formation=normalize_formation(m["oop"]),
                played=int(m["played"]), gf=int(m["gf"]), wins=int(m["w"]), draws=int(m["d"]),
                losses=int(m["l"]), fm_version=m["ver"].replace(" ", ""),
            )
        t = re.search(r"(\d+) test", text)
        rec["tests"] = int(t.group(1)) if t else 0
        club, league = detect_club(title + " " + text)
        rec["club"], rec["league"] = club, league
        # Yama: kullanici beyanli sonuc; tarih yok, yama bilinmiyor birakilir.
        out.append(rec)
    return out


# ------------------------------------------------------------ sortitoutsi
def parse_sortitoutsi(html: str, base: str = "https://sortitoutsi.net") -> list[dict]:
    soup = BeautifulSoup(html, "html.parser")
    out = []
    for tr in soup.select("tr"):
        link = tr.select_one('a[href*="/content/"]')
        cells = tr.find_all("td")
        if not link or len(cells) < 8:
            continue
        title = link.get_text(" ", strip=True)
        author_a = cells[0].select_one('a[href*="/user/profile/"]')
        rec = {
            "source": "sortitoutsi", "url": _abs(base, link["href"]), "title": title,
            "author": author_a.get_text(" ", strip=True) if author_a else None,
            "fm_version": "FM27",
        }
        forms = find_formations(title)
        if forms:
            rec["ip_formation"] = forms[0]
            rec["oop_formation"] = forms[1] if len(forms) > 1 else None
        tests_txt = cells[1].get_text(" ", strip=True)
        rec["tests"] = 0 if tests_txt.lower().startswith("no tests") else (_int(tests_txt) or 0)
        win_pct, ppg = _num(cells[2].get_text()), _num(cells[3].get_text())
        played = _int(cells[7].get_text(" ", strip=True))
        if rec["tests"] and played and win_pct is not None and ppg is not None:
            from .scoring import estimate_wdl
            wdl = estimate_wdl(played, win_pct, ppg)
            if wdl:
                rec["played"] = played
                rec["wins"], rec["draws"], rec["losses"] = wdl
                gf = _num(cells[4].get_text())
                ga = _num(cells[5].get_text())
                rec["gf"] = round(gf * played) if gf is not None else None
                rec["ga"] = round(ga * played) if ga is not None else None
        club, league = detect_club(title)
        rec["club"], rec["league"] = club, league
        out.append(rec)
    return out


# --------------------------------------------------------------- fmscout
FMSCOUT_DATE_RE = re.compile(r"([A-Z][a-z]{2}) (\d{1,2}), (\d{4})")


def parse_fmscout(html: str, base: str = "https://www.fmscout.com") -> list[dict]:
    """Liste sayfasi: baslik, tarih, kisa aciklama. Sonuc istatistigi yok."""
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for h in soup.select("h5, h4, h3"):
        a = h.find("a", href=True)
        if not a:
            continue
        href = a["href"]
        if not re.search(r"c-fm27-tactics\.html\?id=\d+|a-.*fm27.*tactic.*\.html", href):
            continue
        if href in seen:
            continue
        seen.add(href)
        title = a.get_text(" ", strip=True)
        blurb = ""
        date_iso = None
        sib = h.find_next_sibling()
        chunk = ""
        hops = 0
        while sib is not None and hops < 4 and sib.name not in ("h3", "h4", "h5"):
            chunk += " " + sib.get_text(" ", strip=True)
            sib = sib.find_next_sibling()
            hops += 1
        m = FMSCOUT_DATE_RE.search(chunk)
        if m:
            try:
                date_iso = datetime.strptime(" ".join(m.groups()), "%b %d %Y").date().isoformat()
            except ValueError:
                date_iso = None
            blurb = chunk[m.end():].strip()
        else:
            blurb = chunk.strip()
        forms = find_formations(title + " " + blurb)
        club, league = detect_club(title + " " + blurb)
        out.append({
            "source": "fmscout", "url": _abs(base, href), "title": title, "fm_version": "FM27",
            "ip_formation": forms[0] if forms else None,
            "oop_formation": forms[1] if len(forms) > 1 else None,
            "club": club, "league": league, "notes": blurb[:300] or None,
            "published": date_iso, "patch": patch_for_date(date_iso),
        })
    return out


# --------------------------------------------------------------- ffscout
def parse_ffscout(html: str, base: str = "https://www.ffscout.net") -> list[dict]:
    """Menajer bazli kartlar. Sonuc istatistigi sezon performansidir, taktik testi degil."""
    soup = BeautifulSoup(html, "html.parser")
    out, seen = [], set()
    for a in soup.select('a[href*="/fm-tactics/fm27/"]'):
        href = a["href"]
        if href in seen or href.rstrip("/").endswith("/fm27"):
            continue
        seen.add(href)
        text = " ".join(a.get_text(" ", strip=True).split())
        forms = find_formations(text)
        club, league = detect_club(text)
        out.append({
            "source": "ffscout", "url": _abs(base, href), "title": text[:160], "fm_version": "FM27",
            "ip_formation": forms[0] if forms else None, "club": club, "league": league,
            "notes": "Gercek menajer stili tabanli; mac testi degil, sezon performansi.",
        })
    return out


PARSERS = {
    "thefmu": parse_thefmu,
    "sortitoutsi": parse_sortitoutsi,
    "fmscout": parse_fmscout,
    "ffscout": parse_ffscout,
}
