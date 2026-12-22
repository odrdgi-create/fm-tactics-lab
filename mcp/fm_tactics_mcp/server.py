"""FM Tactics Lab MCP sunucusu (stdio). Claude masaustu uygulamasindan calistirilir."""
from __future__ import annotations

import csv
import io
import json
from collections import defaultdict

from mcp.server.fastmcp import FastMCP

from . import db, library, patches, scoring, sources
from .parsing import PARSERS, find_formations, formation_family, normalize_formation

mcp = FastMCP("fm-tactics-lab")

NUM_FIELDS = ["played", "wins", "draws", "losses", "gf", "ga", "tests"]


def _rows(conn, where="", params=()):
    return [dict(r) for r in conn.execute(f"SELECT * FROM tactics {where}", params).fetchall()]


@mcp.tool()
def sync_sources(sources_list: list[str] | None = None, max_pages: int = 2, dry_run: bool = False) -> dict:
    """Topluluk sitelerinden (fmscout, sortitoutsi, thefmu, ffscout) taktik metadata'sini cek ve kaydet.

    Yavas ve robots.txt'e uyumlu calisir. Bir kaynak 0 kayit donerse site yapisi degismis olabilir;
    bu durumda ingest_tactic veya import_csv kullan. max_pages kaynak basina sayfa sayisi.
    """
    names = sources_list or list(sources.SOURCES)
    report = {}
    conn = db.connect()
    for name in names:
        if name not in sources.SOURCES:
            report[name] = {"error": "bilinmeyen kaynak"}
            continue
        added, errors = 0, []
        pages = 1 if name == "ffscout" else max(1, max_pages)
        for page in range(1, pages + 1):
            url = sources.page_url(name, page)
            html, err = sources.fetch(url)
            if err:
                errors.append(f"{url}: {err}")
                break
            try:
                recs = PARSERS[name](html)
            except Exception as e:  # tek bir kaynagin bozulmasi digerlerini durdurmasin
                errors.append(f"{url}: ayristirma hatasi ({type(e).__name__}: {e})")
                break
            for rec in recs:
                if not rec.get("patch") and rec.get("published"):
                    rec["patch"] = patches.patch_for_date(rec["published"])
                if not dry_run:
                    db.upsert_tactic(conn, rec)
                added += 1
            if page < pages:
                sources.polite_sleep()
        entry = {"records": added}
        if errors:
            entry["errors"] = errors
        if added == 0 and not errors:
            entry["warning"] = "0 kayit ayristirildi: site yapisi degismis olabilir"
        report[name] = entry
    return {"dry_run": dry_run, "report": report, "current_patch": patches.current_patch()}


@mcp.tool()
def ingest_tactic(title: str, ip_formation: str, oop_formation: str | None = None, source: str = "manual",
                  url: str | None = None, club: str | None = None, league: str | None = None,
                  club_level: str | None = None, patch: str | None = None, played: int | None = None,
                  wins: int | None = None, draws: int | None = None, losses: int | None = None,
                  gf: int | None = None, ga: int | None = None, mentality: str | None = None,
                  notes: str | None = None) -> dict:
    """Elle taktik kaydi ekle (scraper calismadiginda veya kendi bulgun icin).

    club_level: elite | upper | mid | lower (testin yapildigi takimin gucu).
    """
    ip, oop = normalize_formation(ip_formation), normalize_formation(oop_formation) if oop_formation else None
    if not ip:
        return {"error": f"Gecersiz dizilis: {ip_formation} (saha oyuncusu toplami 10 olmali)"}
    conn = db.connect()
    rec = {"source": source, "url": url or f"manual:{source}:{title}", "title": title,
           "ip_formation": ip, "oop_formation": oop, "club": club, "league": league,
           "club_level": club_level, "patch": patch or patches.current_patch(), "played": played,
           "wins": wins, "draws": draws, "losses": losses, "gf": gf, "ga": ga,
           "mentality": mentality, "notes": notes, "fm_version": "FM27"}
    db.upsert_tactic(conn, rec)
    return {"saved": rec["url"]}


@mcp.tool()
def import_csv(csv_text: str, source: str = "csv") -> dict:
    """CSV iceri aktar. Basliklar: title, ip_formation, oop_formation, club, league, club_level, patch,
    played, wins, draws, losses, gf, ga, url, mentality, notes (title ve ip_formation zorunlu)."""
    conn = db.connect()
    saved, skipped = 0, []
    for i, row in enumerate(csv.DictReader(io.StringIO(csv_text)), start=2):
        ip = normalize_formation(row.get("ip_formation", "")) if row.get("ip_formation") else None
        if not row.get("title") or not ip:
            skipped.append(i)
            continue
        rec = {k: (v.strip() or None) if isinstance(v, str) else v for k, v in row.items()}
        for f in NUM_FIELDS:
            if rec.get(f) is not None:
                try:
                    rec[f] = int(rec[f])
                except ValueError:
                    rec[f] = None
        rec["ip_formation"] = ip
        rec["oop_formation"] = normalize_formation(rec["oop_formation"]) if rec.get("oop_formation") else None
        rec["source"] = source
        rec["url"] = rec.get("url") or f"manual:{source}:{rec['title']}"
        rec["patch"] = rec.get("patch") or patches.current_patch()
        rec["fm_version"] = "FM27"
        db.upsert_tactic(conn, rec)
        saved += 1
    return {"saved": saved, "skipped_rows": skipped}


@mcp.tool()
def search_tactics(formation: str | None = None, oop_formation: str | None = None, club: str | None = None,
                   league: str | None = None, min_games: int = 0, source: str | None = None,
                   sort_by: str = "adj_ppg", limit: int = 15) -> list[dict]:
    """Kayitli taktikleri ara. Sonuclar guvenilirlik duzeltmeli (adj_ppg) siralanir.

    formation: hucum dizilisi ('3-4-2-1') ya da aile ('back3', 'back4', 'back5').
    """
    conn = db.connect()
    rows = _rows(conn)
    cur = patches.current_patch()
    out = []
    for r in rows:
        if formation:
            if formation in ("back3", "back4", "back5"):
                if formation_family(r["ip_formation"]) != formation:
                    continue
            elif r["ip_formation"] != formation:
                continue
        if oop_formation and r["oop_formation"] != oop_formation:
            continue
        if club and (r["club"] or "").lower() != club.lower():
            continue
        if league and (r["league"] or "").lower() != league.lower():
            continue
        if source and r["source"] != source:
            continue
        sc = scoring.score_record(r, cur)
        if sc and sc["played"] < min_games:
            continue
        if not sc and min_games > 0:
            continue
        out.append({
            "title": r["title"], "source": r["source"], "url": r["url"],
            "formation": f"{r['ip_formation']} / {r['oop_formation']}" if r["oop_formation"] else r["ip_formation"],
            "club": r["club"], "patch": r["patch"], "score": sc, "notes": r["notes"],
        })
    key = (lambda x: (x["score"] or {}).get(sort_by, -99)) if sort_by in ("adj_ppg", "vs_baseline", "played") else None
    if key:
        out.sort(key=key, reverse=True)
    return out[: max(1, min(limit, 50))]


@mcp.tool()
def meta_snapshot(group_by: str = "formation") -> dict:
    """Mevcut meta ozeti: diziliş veya aile bazinda agirlikli, buzulmus PPG ve guven duzeyi.

    group_by: 'formation' (hucum/savunma cifti), 'ip' (yalniz hucum dizilisi) veya 'family' (back3/4/5).
    """
    conn = db.connect()
    rows = _rows(conn)
    groups = defaultdict(list)
    for r in rows:
        if not r["ip_formation"]:
            continue
        if group_by == "family":
            k = formation_family(r["ip_formation"])
        elif group_by == "ip":
            k = r["ip_formation"]
        else:
            k = f"{r['ip_formation']}/{r['oop_formation']}" if r["oop_formation"] else r["ip_formation"]
        groups[k].append(r)
    cur = patches.current_patch()
    table = []
    for k, recs in groups.items():
        agg = scoring.aggregate(recs, cur)
        table.append({"group": k, **agg})
    table.sort(key=lambda x: (x.get("effective_games", 0) > 0, x.get("adj_ppg", 0)), reverse=True)
    return {
        "current_patch": cur, "total_tactics": len(rows),
        "note": "adj_ppg: orneklem kucukse ortalamaya cekilir; eski yama agirligi azaltilir. "
                "Dusuk/medium guvenli satirlari kesin sonuc gibi okuma.",
        "groups": table[:30],
    }


@mcp.tool()
def compare_formations(a: str, b: str) -> dict:
    """Iki hucum dizilisini (veya 'back3'/'back4'/'back5' ailesini) kanit duzeyiyle karsilastir."""
    conn = db.connect()
    rows = _rows(conn)
    cur = patches.current_patch()

    def pick(sel):
        if sel in ("back3", "back4", "back5"):
            return [r for r in rows if formation_family(r["ip_formation"]) == sel]
        return [r for r in rows if r["ip_formation"] == sel]

    ra, rb = scoring.aggregate(pick(a), cur), scoring.aggregate(pick(b), cur)
    verdict = "Yetersiz kanit"
    if ra.get("with_results") and rb.get("with_results"):
        diff = ra["adj_ppg"] - rb["adj_ppg"]
        weak = "low" in (ra["confidence"], rb["confidence"]) or "none" in (ra["confidence"], rb["confidence"])
        if abs(diff) < 0.10:
            verdict = "Fark anlamli degil (0.10 PPG altinda)"
        else:
            lead = a if diff > 0 else b
            verdict = f"{lead} onde (fark {abs(diff):.2f} PPG)" + (" ancak guven dusuk; kesin degil" if weak else "")
    return {a: ra, b: rb, "verdict": verdict}


@mcp.tool()
def suggest_variations(theme: str, squad_profile: dict | None = None, formations: list[str] | None = None,
                       n: int = 4) -> dict:
    """Takim temasina ve kadro profiline gore taktik varyasyonlari uret.

    theme: dominant_favorite | strong_challenger | mid_table_balanced | underdog_counter | relegation_survival
    squad_profile: eksen -> 1-5 (midfield_creativity, press, wide_quality, wingback_quality, cb_pace, striker_pair).
    Siralama: %50 tema uyumu, %30 kadro uyumu, %20 topluluk kaniti (guvene gore sonumlenir).
    Kisisel test kayitlarin, ilgili temada varsa ayrica listelenir.
    """
    conn = db.connect()
    rows = _rows(conn)
    cur = patches.current_patch()
    evidence = {}
    for t in library.TEMPLATES:
        pair = [r for r in rows if r["ip_formation"] == t["ip"] and r["oop_formation"] == t["oop"]]
        single = [r for r in rows if r["ip_formation"] == t["ip"]]
        for key, recs in ((f"{t['ip']}/{t['oop']}", pair), (t["ip"], single)):
            if recs:
                evidence[key] = scoring.aggregate(recs, cur)
    try:
        variants = library.generate_variations(theme, squad_profile, evidence, formations, n)
    except ValueError as e:
        return {"error": str(e)}
    mine = [dict(r) for r in conn.execute("SELECT * FROM my_tests WHERE theme = ?", (theme,)).fetchall()]
    return {
        "theme": library.THEMES[theme]["label"], "current_patch": cur,
        "variations": variants,
        "my_tests_for_theme": [
            {"tactic": m["tactic_name"], "club": m["club"], "played": m["played"],
             "wdl": f"{m['wins']}-{m['draws']}-{m['losses']}", "patch": m["patch"]} for m in mine
        ],
        "next_step": "Her varyasyonu ayni kadroda en az 30 mac (ideal 38) dene; log_my_test ile kaydet.",
    }


@mcp.tool()
def log_my_test(tactic_name: str, played: int, wins: int, draws: int, losses: int, ip_formation: str | None = None,
                oop_formation: str | None = None, club: str | None = None, league: str | None = None,
                theme: str | None = None, patch: str | None = None, gf: int | None = None, ga: int | None = None,
                notes: str | None = None) -> dict:
    """Kendi test sonucunu kaydet. Bu veri zamanla en degerli Super Lig kanitin olur."""
    if wins + draws + losses != played:
        return {"error": "wins + draws + losses, played'e esit olmali"}
    conn = db.connect()
    tid = db.add_my_test(conn, {
        "tactic_name": tactic_name, "played": played, "wins": wins, "draws": draws, "losses": losses,
        "ip_formation": normalize_formation(ip_formation) if ip_formation else None,
        "oop_formation": normalize_formation(oop_formation) if oop_formation else None,
        "club": club, "league": league, "theme": theme, "patch": patch or patches.current_patch(),
        "gf": gf, "ga": ga, "notes": notes,
    })
    return {"saved_id": tid, "raw_ppg": round((3 * wins + draws) / played, 2),
            "adj_ppg": round(scoring.shrunk_ppg(wins, draws, losses), 2),
            "confidence": scoring.confidence(played)}


@mcp.tool()
def my_results(theme: str | None = None, club: str | None = None) -> list[dict]:
    """Kendi test gecmisini listele (tema/kulupe gore filtrelenebilir)."""
    conn = db.connect()
    q, p = "SELECT * FROM my_tests WHERE 1=1", []
    if theme:
        q += " AND theme = ?"; p.append(theme)
    if club:
        q += " AND lower(club) = lower(?)"; p.append(club)
    out = []
    for r in conn.execute(q + " ORDER BY created DESC", p).fetchall():
        r = dict(r)
        r["score"] = scoring.score_record(r, patches.current_patch())
        out.append(r)
    return out


@mcp.tool()
def add_patch(patch: str, date: str) -> list[dict]:
    """Yeni match engine yamasi ekle (ornek: '27.3.0', '2027-01-20'). Eski yamalarin agirligi azalir."""
    return patches.add_patch(patch, date)


@mcp.tool()
def list_themes() -> dict:
    """Kullanilabilir takim temalari ve kadro profil eksenleri."""
    return {"themes": {k: v["label"] for k, v in library.THEMES.items()}, "squad_axes": library.SQUAD_AXES}


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
