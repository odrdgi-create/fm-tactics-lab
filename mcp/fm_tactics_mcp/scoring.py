"""Guvenilirlik odakli puanlama.

Ham galibiyet orani yaniltici: 5 macta %100 ile 200 macta %65 ayni sey degildir.
Bu modul (1) kucuk orneklemleri onceye dogru cekar, (2) eski yama verisini seyreltir,
(3) takimin guc seviyesine gore beklenen puani cikarir.
"""
from __future__ import annotations

from .patches import patch_distance

# Yama mesafesine gore kanit agirligi. Bilinmeyen yama temkinli sayilir.
PATCH_WEIGHT = {0: 1.0, 1: 0.7, 2: 0.4}
UNKNOWN_PATCH_WEIGHT = 0.5
OLDER_PATCH_WEIGHT = 0.25

# BASLANGIC VARSAYIMI: kulup seviyesine gore beklenen mac basi puan (PPG).
# FM27 kadro gucune gore kendi verinizle degistirin (config: baselines).
LEVEL_BASELINE = {"elite": 2.30, "upper": 1.90, "mid": 1.50, "lower": 1.10, "unknown": 1.50}

PRIOR_PPG = 1.5   # on kabul: ortalama takim
SHRINK_K = 20     # kac mac degerinde on kabul etkisi


def patch_weight(patch: str | None, current: str | None = None) -> float:
    d = patch_distance(patch, current)
    if d is None:
        return UNKNOWN_PATCH_WEIGHT
    return PATCH_WEIGHT.get(d, OLDER_PATCH_WEIGHT)


def confidence(played: int | None) -> str:
    if not played:
        return "none"
    if played >= 30:
        return "high"
    if played >= 15:
        return "medium"
    return "low"


def shrunk_ppg(wins: int, draws: int, losses: int, weight: float = 1.0,
               prior: float = PRIOR_PPG, k: float = SHRINK_K) -> float:
    played = wins + draws + losses
    pts = 3 * wins + draws
    eff_played = played * weight
    return (pts * weight + prior * k) / (eff_played + k)


def estimate_wdl(played: int | None, win_pct: float | None, ppg: float | None):
    """Siteler bazen sadece Win% ve PPG verir. W/D/L'yi buradan geri cikar."""
    if not played or win_pct is None or ppg is None:
        return None
    w = round(played * win_pct / 100)
    pts = round(played * ppg)
    d = max(pts - 3 * w, 0)
    l = max(played - w - d, 0)
    return w, d, l


def score_record(rec: dict, current_patch: str | None = None) -> dict | None:
    w, d, l = rec.get("wins"), rec.get("draws"), rec.get("losses")
    if w is None or d is None or l is None:
        return None
    played = w + d + l
    if played == 0:
        return None
    weight = patch_weight(rec.get("patch"), current_patch)
    ppg = shrunk_ppg(w, d, l, weight)
    base = LEVEL_BASELINE.get(rec.get("club_level") or "unknown", LEVEL_BASELINE["unknown"])
    return {
        "played": played,
        "raw_ppg": round((3 * w + d) / played, 2),
        "adj_ppg": round(ppg, 2),
        "vs_baseline": round(ppg - base, 2),
        "patch_weight": weight,
        "confidence": confidence(played),
    }


def aggregate(records: list[dict], current_patch: str | None = None) -> dict:
    """Bir grup taktigi tek bir (agirlikli, buzulmus) ozete indirger."""
    tw = td = tl = 0.0
    n = 0
    base_acc = 0.0
    wsum = 0.0
    for r in records:
        if r.get("wins") is None or r.get("draws") is None or r.get("losses") is None:
            continue
        weight = patch_weight(r.get("patch"), current_patch)
        tw += r["wins"] * weight
        td += r["draws"] * weight
        tl += r["losses"] * weight
        games = r["wins"] + r["draws"] + r["losses"]
        base_acc += LEVEL_BASELINE.get(r.get("club_level") or "unknown", 1.5) * games * weight
        wsum += games * weight
        n += 1
    eff_games = tw + td + tl
    if eff_games == 0:
        return {"tactics": len(records), "with_results": 0, "confidence": "none"}
    ppg = (3 * tw + td + PRIOR_PPG * SHRINK_K) / (eff_games + SHRINK_K)
    baseline = base_acc / wsum if wsum else 1.5
    return {
        "tactics": len(records),
        "with_results": n,
        "effective_games": round(eff_games, 1),
        "adj_ppg": round(ppg, 2),
        "vs_baseline": round(ppg - baseline, 2),
        "confidence": confidence(int(eff_games)),
    }
