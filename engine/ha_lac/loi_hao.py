"""Lookup lời hào Hà Lạc từ seed `data/seeds/hexagram_lines_ha_lac.json`,
kèm dự phòng đủ **64 quẻ × 6 hào = 384 hào** từ `core/loi_kinh.py`
(chữ Hán Chu Dịch cổ + bản dịch Ngô Tất Tố 1893–1954 đã hết hạn bảo hộ + lời nay nội bộ).

Giữ nguyên `get_loi_hao()` theo seed để không đổi điểm TC3 `menh_hop_cach`;
riêng `loi_hao_for_stage()` phủ đủ 384/384 hào cho các chặng đại vận (v3-roadmap #5).
"""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

_SEED_PATH = (
    Path(__file__).resolve().parent.parent.parent
    / "data" / "seeds" / "hexagram_lines_ha_lac.json"
)
_QUAI_ALIAS = {"Càn": "Kiền", "Đoài": "Đoái"}


@lru_cache(maxsize=1)
def _load() -> dict:
    """Load + index seed theo (tên quẻ, số hào). Fail → index rỗng."""
    try:
        raw = json.loads(_SEED_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {"index": {}, "source": None}
    index: dict[tuple[str, int], dict] = {}
    for rec in raw.get("records", []):
        try:
            index[(rec["quai"], int(rec["hao"]))] = rec
        except (KeyError, TypeError, ValueError):
            continue
    return {"index": index, "source": raw.get("source")}


@lru_cache(maxsize=1)
def _load_loi_kinh_by_name() -> dict[str, dict]:
    """Lập chỉ mục 64 quẻ từ `core.loi_kinh.bang()` theo tên quẻ Việt."""
    try:
        from core.loi_kinh import bang

        raw = bang()
    except Exception:
        return {}
    return {str(entry["ten"]).strip(): entry for entry in raw.values() if isinstance(entry, dict) and entry.get("ten")}


def _stage_from_loi_kinh(quai_name: str, hao_int: int) -> dict | None:
    if not isinstance(quai_name, str):
        return None
    clean_name = quai_name.strip()
    if not clean_name or hao_int < 1 or hao_int > 6:
        return None
    by_name = _load_loi_kinh_by_name()
    entry = by_name.get(clean_name) or by_name.get(_QUAI_ALIAS.get(clean_name, ""))
    if not entry:
        return None
    h = (entry.get("hao") or {}).get(hao_int)
    if not isinstance(h, dict):
        return None
    am = str(h.get("am") or "").strip()
    nay = str(h.get("nay") or "").strip()
    nghia = str(h.get("nghia") or "").strip()
    han = str(h.get("han") or "").strip()
    if not (am or nay or nghia or han):
        return None
    viet = nay or nghia
    loi_kinh_text = f"{am} ({viet})" if (am and viet) else (am or viet or han)
    trang = h.get("trang")
    source = (
        f"Chu Dịch (chữ Hán cổ) · Ngô Tất Tố, «Kinh Dịch trọn bộ» tr. {trang}"
        if trang
        else "Chu Dịch (chữ Hán cổ) · Ngô Tất Tố, «Kinh Dịch trọn bộ»"
    )
    return {
        "quai": clean_name,
        "hao": hao_int,
        "loi_kinh": loi_kinh_text,
        "loi_kinh_han": han or None,
        "loi_kinh_am": am or None,
        "loi_kinh_nghia": nghia or None,
        "loi_kinh_nay": nay or None,
        "nhl_giang": None,
        "toan_ha_lac_giai": None,
        "van_nam": {
            "quan": None,
            "si": None,
            "thuong": None,
            "nu": None,
        },
        "source": source,
    }


def get_loi_hao(quai_name: str, hao: int) -> dict | None:
    """Record đầy đủ của 1 hào từ seed Hà Lạc (giữ nguyên hành vi TC3),
    hoặc None nếu seed chưa có."""
    if isinstance(hao, bool):
        return None
    try:
        hao_int = int(hao)
    except (TypeError, ValueError):
        return None
    data = _load()
    rec = data["index"].get((quai_name, hao_int))
    if rec is None:
        return None
    return {**rec, "source": rec.get("source") or data["source"]}


def loi_hao_for_stage(quai_name: str, hao: int) -> dict | None:
    """Bản gọn để nhét vào decade-trajectory stage (v3-roadmap #5).

    Ưu tiên lời hào Chu Dịch cổ + Ngô Tất Tố (1893–1954, Public Domain) từ
    `core/loi_kinh.py` cho trọn 384/384 hào — tránh lọt `Xuân Cang` / `nhl_giang`
    (`Nguyễn Hiến Lê`) của 6 hào `Khôn` ra API công khai; chỉ dự phòng seed nếu thiếu.
    """
    if isinstance(hao, bool):
        return None
    try:
        hao_int = int(hao)
    except (TypeError, ValueError):
        return None
    pd_stage = _stage_from_loi_kinh(quai_name, hao_int)
    if pd_stage is not None:
        return pd_stage
    rec = get_loi_hao(quai_name, hao_int)
    if rec is None:
        return None
    return {
        "quai": rec["quai"],
        "hao": rec["hao"],
        "loi_kinh": rec.get("loi_kinh"),
        "nhl_giang": rec.get("nhl_giang"),
        "toan_ha_lac_giai": rec.get("toan_ha_lac_giai"),
        "van_nam": {
            "quan": rec.get("van_nam_quan"),
            "si": rec.get("van_nam_si"),
            "thuong": rec.get("van_nam_thuong"),
            "nu": rec.get("van_nam_nu"),
        },
        "source": "Chu Dịch cổ truyền (tham khảo)",
    }


def coverage() -> dict:
    """Stats phủ seed Hà Lạc (giữ nguyên hợp đồng cũ)."""
    index = _load()["index"]
    quai_set = {q for q, _ in index}
    return {
        "n_hao": len(index),
        "n_quai": len(quai_set),
        "quai_covered": sorted(quai_set),
        "target": 384,
    }


def stage_coverage() -> dict:
    """Stats phủ lời hào thực tế cho các chặng đại vận (seed + Chu Dịch 384 hào)."""
    by_name = _load_loi_kinh_by_name()
    covered = 0
    quai_ok: list[str] = []
    for name in sorted(by_name):
        cnt = sum(1 for h in range(1, 7) if loi_hao_for_stage(name, h) is not None)
        if cnt == 6:
            quai_ok.append(name)
        covered += cnt
    return {
        "n_hao": covered,
        "n_quai": len(quai_ok),
        "target": 384,
    }
