"""Taktik sablon kutuphanesi, takim temalari ve varyasyon uretici.

NOT: Rol ve talimat isimleri FM26/FM27 topluluk kaynaklarindaki yaygin adlardir. Oyun ici
liste degisebilir; iki sistem arasinda eslestirirken oyundaki isimle dogrulayin.
Temalar gercek hayat iddiasi degil, kadro/guc profilidir.
"""
from __future__ import annotations

from .parsing import formation_family

# --------------------------------------------------------------- temalar
# Her tema, bir Super Lig (veya herhangi bir lig) takiminin FM icindeki konumunu anlatir.
THEMES = {
    "dominant_favorite": {
        "label": "Dominant favori (kadro ligin en iyisi, rakipler geri cekilir)",
        "prefer": ["control", "possession", "high_press"],
        "risk": "Dar blok karsisinda uretkensizlik; kontra gecisleri",
    },
    "strong_challenger": {
        "label": "Guclu rakip (ilk 4, sampiyonluga yakin ama favori degil)",
        "prefer": ["balanced", "high_press", "control"],
        "risk": "Buyuk maclarda kadro derinligi",
    },
    "mid_table_balanced": {
        "label": "Orta sira, dengeli kadro",
        "prefer": ["balanced", "counter", "mid_block"],
        "risk": "Istikrarsiz sonuclar; yuksek hat cezalari",
    },
    "underdog_counter": {
        "label": "Underdog, hizli on uclu / kontra potansiyeli",
        "prefer": ["counter", "low_block", "direct"],
        "risk": "Topa sahip olma duzeyi dusuk; set piece savunmasi",
    },
    "relegation_survival": {
        "label": "Kume dusme hatti, hayatta kalma",
        "prefer": ["low_block", "direct", "counter"],
        "risk": "Gol uretimi dusuk; erken gol yeme",
    },
}

# ------------------------------------------------------------- sablonlar
# style etiketleri THEMES.prefer ile eslesir.
TEMPLATES = [
    {
        "key": "433_control", "ip": "4-3-3", "oop": "4-1-4-1",
        "styles": ["control", "possession", "high_press"],
        "needs": {"midfield_creativity": 3, "press": 2},
        "mentality": "Positive",
        "instructions": {
            "in_possession": ["Daha kisa pas", "Savunmadan oyun kur", "Genis oyna (kanatlar acik)"],
            "out_of_possession": ["Yuksek hat", "Yuksek presleme (rakip yarisinda)", "Kaybedince karsi pres"],
            "transition": ["Kaybedince karsi pres", "Kazaninca denge"],
        },
        "roles": {"GK": "Sweeper Keeper", "CB": "Ball-Playing Defender", "FB": "Wing-Back (Attack) / Inverted Wing-Back",
                  "DM": "Anchor veya Half Back", "CM": "Box-to-Box Midfielder, Advanced Playmaker",
                  "W": "Inside Forward / Winger", "ST": "Complete Forward"},
        "tags": "Klasik dengeli hakimiyet; dar blokta kanat kalitesi sart",
    },
    {
        "key": "4231_balanced", "ip": "4-2-3-1", "oop": "4-4-2",
        "styles": ["balanced", "control", "mid_block"],
        "needs": {"midfield_creativity": 3},
        "mentality": "Balanced / Positive",
        "instructions": {
            "in_possession": ["Orta tempo", "Alana pas", "Esnek rol dagilimi"],
            "out_of_possession": ["Orta blok", "Orta presleme", "Kenara yonlendir"],
            "transition": ["Kazaninca hizli ac", "Kaybedince denge"],
        },
        "roles": {"GK": "Goalkeeper", "CB": "Central Defender + Ball-Playing Defender", "FB": "Full-Back / Wing-Back",
                  "DM": "Half Back + Box-to-Box", "AM": "Advanced Playmaker, Shadow Striker / Winger",
                  "ST": "Pressing Forward veya Complete Forward"},
        "tags": "Surekli yapi; Super Lig'de en cok kullanilan kalip, ogrenme maliyeti dusuk",
    },
    {
        "key": "3421_back3", "ip": "3-4-2-1", "oop": "5-4-1",
        "styles": ["balanced", "counter", "control", "mid_block"],
        "needs": {"wingback_quality": 3, "cb_pace": 2},
        "mentality": "Balanced / Positive",
        "instructions": {
            "in_possession": ["Wing-back'ler yuksel", "Yarim alan kosulari (iki 10)", "Orta tempo"],
            "out_of_possession": ["Orta blok", "Wing-back'ler derin (5'li hat)", "Dar savun"],
            "transition": ["Kazaninca iki 10 ile hizli ac"],
        },
        "roles": {"CB": "3 stoper (ortada Ball-Playing, yanlarda Wide CB)", "WB": "Wing-Back (Attack) ya da Playmaking Wing-Back",
                  "CM": "Box-to-Box + Anchor", "AM": "Shadow Striker / Advanced Playmaker (yarim alan)", "ST": "Channel Forward veya Pressing Forward"},
        "tags": "Topluluk testlerinde (metaFM, 27.0.1) en yuksek siradaki aile; wing-back kalitesi belirleyici",
    },
    {
        "key": "343_back3", "ip": "3-4-3", "oop": "5-2-3",
        "styles": ["high_press", "control", "possession"],
        "needs": {"wingback_quality": 3, "press": 3, "cb_pace": 3},
        "mentality": "Positive / Attacking",
        "instructions": {
            "in_possession": ["Genis oyna", "Yukari hat", "Kanat/forvet koordinasyonu"],
            "out_of_possession": ["5-2-3'e dus", "Tetikli presleme", "Wing-back'ler geride kal"],
            "transition": ["Kaybedince karsi pres"],
        },
        "roles": {"CB": "Wide CB + Ball-Playing Defender", "WB": "Wing-Back (Attack)",
                  "CM": "Box-to-Box + Half Back", "W": "Wide Forward / Inside Forward", "ST": "Channel Forward"},
        "tags": "Yuksek skorlu, riskli; stoper hiz ve pres kapasitesi gerekir",
    },
    {
        "key": "3412_dark", "ip": "3-4-1-2", "oop": "5-2-1-2",
        "styles": ["counter", "balanced", "direct"],
        "needs": {"striker_pair": 3, "wingback_quality": 2},
        "mentality": "Balanced",
        "instructions": {
            "in_possession": ["Dogrudan", "Merkezde asiri yuklenme", "Hizli gecis"],
            "out_of_possession": ["Orta-dusuk blok", "Merkezi kapat", "Kanat tuzagi"],
            "transition": ["Kazaninca hizli ac / kontra"],
        },
        "roles": {"CB": "Stoper uclusu", "WB": "Wing-Back", "AM": "Advanced Playmaker", "ST": "Complete Forward + Channel Forward (cift forvet)"},
        "tags": "Iki forvetli kontra; merkezi yuklenme, kanat acik birakir",
    },
    {
        "key": "442_lowblock", "ip": "4-4-2", "oop": "4-4-2",
        "styles": ["low_block", "direct", "counter"],
        "needs": {"striker_pair": 2},
        "mentality": "Cautious / Balanced",
        "instructions": {
            "in_possession": ["Dogrudan oyna", "Ceza sahasina top (orta)", "Dar yerlesim"],
            "out_of_possession": ["Alcak blok", "Dusuk presleme", "Dis tarafa yonlendir"],
            "transition": ["Kazaninca iki forvete uzun/hizli top"],
        },
        "roles": {"CB": "Central Defender (iki)", "FB": "Full-Back (Defend)", "CM": "Ball Winning Midfielder + Box-to-Box",
                  "W": "Winger (Support)", "ST": "Target Forward + Channel Forward"},
        "tags": "Dusuk butce/kadro icin guvenli; set piece ve ikinci top odakli",
    },
    {
        "key": "4222_press", "ip": "4-2-2-2", "oop": "4-4-2",
        "styles": ["high_press", "balanced", "counter"],
        "needs": {"press": 3, "striker_pair": 3},
        "mentality": "Positive",
        "instructions": {
            "in_possession": ["Hizli tempo", "Yarim alanlarda sirt arkasi", "Dar"],
            "out_of_possession": ["Yuksek-orta blok", "Yuksek presleme", "Merkeze yonlendir"],
            "transition": ["Kaybedince karsi pres", "Kazaninca hizli ac"],
        },
        "roles": {"FB": "Wing-Back / Full-Back", "DM": "Ball Winning Midfielder + Half Back", "AM": "Inside Forward / Advanced Playmaker",
                  "ST": "Pressing Forward + Channel Forward"},
        "tags": "Rangnick/Marsch tarzi pres; fiziksel dayaniklilik sart",
    },
    {
        "key": "424_attack", "ip": "4-2-4", "oop": "4-2-2-2",
        "styles": ["high_press", "control", "possession"],
        "needs": {"wide_quality": 3, "press": 3},
        "mentality": "Attacking",
        "instructions": {
            "in_possession": ["Genis", "Yuksek tempo", "Ileri pas"],
            "out_of_possession": ["Yukari hat", "Tetikli presleme"],
            "transition": ["Kaybedince karsi pres"],
        },
        "roles": {"FB": "Wing-Back (Support)", "DM": "Half Back + Anchor", "W": "Winger / Inside Forward", "ST": "Complete Forward + Pressing Forward"},
        "tags": "Topluluk testlerinde yuksek skor; orta saha dengesi zayif, savunma riski yuksek",
    },
    {
        "key": "3331_compact", "ip": "3-3-3-1", "oop": "5-2-1-2",
        "styles": ["balanced", "counter", "mid_block"],
        "needs": {"midfield_creativity": 3, "cb_pace": 2},
        "mentality": "Balanced",
        "instructions": {
            "in_possession": ["Alana pas", "Yarim alanda uclu 10 hatti"],
            "out_of_possession": ["Orta-alcak blok", "Merkezi kalabalik"],
            "transition": ["Kazaninca hizli ac"],
        },
        "roles": {"CB": "Stoper uclusu", "DM": "Anchor", "AM": "Advanced Playmaker + Shadow Striker + Winger", "ST": "Complete Forward"},
        "tags": "Az test edilmis (metaFM'de ornek az) ama gol uretimi yuksek; temkinli kullan",
    },
]

SQUAD_AXES = {
    "midfield_creativity": "Orta saha yaraticiligi (1-5)",
    "press": "Presleme kapasitesi: calisma, tempo, dayaniklilik (1-5)",
    "wide_quality": "Kanat oyuncusu kalitesi (1-5)",
    "wingback_quality": "Wing-back kalitesi / dayaniklilik (1-5)",
    "cb_pace": "Stoper hizi ve savunma alani kapama (1-5)",
    "striker_pair": "Forvet kalitesi ve ikili uyum (1-5)",
}

# --------------------------------------------------------------- uretici
DIALS = {
    "conservative": {"label": "Temkinli", "mentality_shift": -1,
                     "tweak": ["Tempo bir kademe dusur", "Savunma hattini bir kademe indir", "Presleme yogunlugunu azalt"]},
    "base": {"label": "Temel", "mentality_shift": 0, "tweak": []},
    "aggressive": {"label": "Agresif", "mentality_shift": 1,
                   "tweak": ["Tempo bir kademe artir", "Savunma hattini bir kademe yukselt", "Presleme yogunlugunu artir"]},
}


def _theme_fit(template: dict, theme: str) -> float:
    prefer = THEMES[theme]["prefer"]
    hits = [i for i, s in enumerate(prefer) if s in template["styles"]]
    if not hits:
        return 0.0
    # onde gelen tercih daha cok puan
    return max(1.0 - 0.25 * i for i in hits)


def _squad_fit(template: dict, squad: dict | None) -> tuple[float, list[str]]:
    if not squad:
        return 0.6, []  # bilgi yok: nötr, hafif temkinli
    notes, scores = [], []
    for axis, need in template["needs"].items():
        have = squad.get(axis)
        if have is None:
            continue
        ratio = min(have / need, 1.0)
        scores.append(ratio)
        if have < need:
            notes.append(f"{SQUAD_AXES.get(axis, axis)}: {have} < gereken {need}")
    return (sum(scores) / len(scores) if scores else 0.6), notes


def generate_variations(theme: str, squad: dict | None = None, evidence: dict | None = None,
                        formations: list[str] | None = None, n: int = 4) -> list[dict]:
    """Rule-based aday uretimi. evidence: {'<ip>-<oop>' veya aile: aggregate()} sozlugu."""
    if theme not in THEMES:
        raise ValueError(f"Bilinmeyen tema: {theme}. Secenekler: {', '.join(THEMES)}")
    evidence = evidence or {}
    ranked = []
    for t in TEMPLATES:
        if formations and t["ip"] not in formations:
            continue
        fit = _theme_fit(t, theme)
        sq, sq_notes = _squad_fit(t, squad)
        ev = evidence.get(f"{t['ip']}/{t['oop']}") or evidence.get(t["ip"]) or evidence.get(formation_family(t["ip"]))
        ev_score = 0.5
        ev_conf = "none"
        if ev and ev.get("with_results"):
            ev_conf = ev["confidence"]
            conf_w = {"high": 1.0, "medium": 0.7, "low": 0.4, "none": 0.0}[ev_conf]
            raw = 0.5 + max(min(ev["vs_baseline"], 0.5), -0.5)  # -0.5..+0.5 -> 0..1
            ev_score = 0.5 + (raw - 0.5) * conf_w
        total = 0.5 * fit + 0.3 * sq + 0.2 * ev_score
        ranked.append((total, fit, sq, ev_score, ev_conf, ev, sq_notes, t))
    ranked.sort(key=lambda x: x[0], reverse=True)

    out = []
    for total, fit, sq, ev_score, ev_conf, ev, sq_notes, t in ranked[:n]:
        out.append({
            "key": t["key"],
            "formation": f"{t['ip']} (hucum) / {t['oop']} (savunma)",
            "mentality_base": t["mentality"],
            "score": round(total, 2),
            "breakdown": {"tema_uyumu": round(fit, 2), "kadro_uyumu": round(sq, 2),
                          "topluluk_kaniti": round(ev_score, 2), "kanit_guveni": ev_conf},
            "community_evidence": ev,
            "instructions": t["instructions"],
            "roles": t["roles"],
            "squad_warnings": sq_notes,
            "why": t["tags"],
            "theme_risk": THEMES[theme]["risk"],
            "dials": {k: {"label": v["label"], "adjust": v["tweak"]} for k, v in DIALS.items()},
        })
    return out
