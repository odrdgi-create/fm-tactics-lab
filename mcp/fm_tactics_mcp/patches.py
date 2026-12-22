"""Yama (match engine) takvimi. Kullanici duzenleyebilir: <FM_TACTICS_HOME>/patches.json

Meta yamaya baglidir; her taktik kaydi bir yama etiketiyle saklanir ve eski yamalarin
agirligi azaltilir. Yeni yama ciktiginda add_patch araci ile ekleyin.
"""
from __future__ import annotations

import json

from .db import HOME

PATCHES_PATH = HOME / "patches.json"

# (surum, yayin tarihi). FM27: 10 Kasim 2026 cikis, 27.1.0 17 Kasim, 27.2.0 9 Aralik.
DEFAULT_PATCHES = [
    {"patch": "27.0.1", "date": "2026-11-10"},
    {"patch": "27.1.0", "date": "2026-11-17"},
    {"patch": "27.2.0", "date": "2026-12-09"},
]


def load_patches() -> list[dict]:
    if PATCHES_PATH.exists():
        data = json.loads(PATCHES_PATH.read_text(encoding="utf-8"))
    else:
        data = list(DEFAULT_PATCHES)
        HOME.mkdir(parents=True, exist_ok=True)
        PATCHES_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return sorted(data, key=lambda p: p["date"])


def add_patch(patch: str, date: str) -> list[dict]:
    data = [p for p in load_patches() if p["patch"] != patch]
    data.append({"patch": patch, "date": date})
    data.sort(key=lambda p: p["date"])
    HOME.mkdir(parents=True, exist_ok=True)
    PATCHES_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
    return data


def current_patch() -> str:
    return load_patches()[-1]["patch"]


def patch_for_date(date: str | None) -> str | None:
    """ISO tarih (YYYY-MM-DD...) -> o tarihte gecerli yama."""
    if not date:
        return None
    day = date[:10]
    result = None
    for p in load_patches():
        if p["date"] <= day:
            result = p["patch"]
    return result


def patch_distance(patch: str | None, current: str | None = None) -> int | None:
    """Mevcut yamadan kac yama geride (0 = guncel). Bilinmiyorsa None."""
    if not patch:
        return None
    order = [p["patch"] for p in load_patches()]
    cur = current or order[-1]
    if patch not in order or cur not in order:
        return None
    return order.index(cur) - order.index(patch)
