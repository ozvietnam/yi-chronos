# -*- coding: utf-8 -*-
"""Bảng chuẩn hóa ánh xạ Ngũ hành ↔ Ngành nghề hiện đại 2027 (`decisions/0061`).

0đ LLM, tất định, `< 1ms`:
- Tải bảng chuẩn `nganh_nghe_ngu_hanh_2027.json` (ưu tiên `embedded_data/seeds/` trong Docker,
  rơi về `data/seeds/` khi dev/CI).
- Dùng chung một hệ khóa canonical `6 vị thế × 6 nhóm ngành` khớp `career_inner_world.py` (`#2157`),
  đồng thời mở rộng cầu nối 5 hành (`Mộc / Hỏa / Thổ / Kim / Thủy` từ Thiệu Vĩ Hoa tr. 25–27) sang
  hệ sinh thái ngành nghề Việt Nam 2027 cho Bát Tự, Tử Vi, Thần Số Học, Phong Thủy & Hội Tụ.
- Đọc đồng dạng thuần túy: không phán giàu nghèo hay chốt một nghề duy nhất cho lá số.
"""
from __future__ import annotations

import copy
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_SEED_FILENAME = "nganh_nghe_ngu_hanh_2027.json"

_PUNCT_SEP_RE = re.compile(r"[-–—_/,.!&:;()\[\]]+")
_SPACE_RE = re.compile(r"\s+")

_ELEMENT_ALIASES: dict[str, str] = {
    "moc": "Mộc",
    "wood": "Mộc",
    "木": "Mộc",
    "hoa": "Hỏa",
    "fire": "Hỏa",
    "火": "Hỏa",
    "tho": "Thổ",
    "earth": "Thổ",
    "土": "Thổ",
    "kim": "Kim",
    "metal": "Kim",
    "金": "Kim",
    "thuy": "Thủy",
    "water": "Thủy",
    "水": "Thủy",
}


def resolve_nganh_nghe_seed_path(custom_path: Path | None = None) -> Path:
    """Ưu tiên `embedded_data/seeds/` trong ảnh Docker, fallback `data/seeds/` khi chạy dev/CI."""
    if custom_path is not None:
        return Path(custom_path)
    embedded = _PROJECT_ROOT / "embedded_data" / "seeds" / _SEED_FILENAME
    if embedded.is_file():
        return embedded
    return _PROJECT_ROOT / "data" / "seeds" / _SEED_FILENAME


def _fold_plain(raw: object) -> str:
    if not isinstance(raw, str):
        return ""
    stripped = raw.strip()
    if not stripped:
        return ""
    normed = unicodedata.normalize("NFKD", stripped.lower())
    no_marks = "".join(ch for ch in normed if not unicodedata.combining(ch))
    no_marks = no_marks.replace("đ", "d")
    no_marks = _PUNCT_SEP_RE.sub(" ", no_marks)
    return _SPACE_RE.sub(" ", no_marks).strip()


@lru_cache(maxsize=8)
def _load_compiled_table(
    path_str: str,
    mtime_ns: int,
    size: int,
) -> tuple[dict[str, Any], dict[str, str], dict[str, str], tuple[tuple[str, str], ...]]:
    del mtime_ns, size
    data = json.loads(Path(path_str).read_text(encoding="utf-8"))
    role_aliases: dict[str, str] = {}
    for rid, rmeta in (data.get("vi_the_6") or {}).items():
        role_aliases[_fold_plain(rid)] = rid
        role_aliases[_fold_plain(rmeta.get("label", ""))] = rid
        for alias in rmeta.get("aliases") or ():
            key = _fold_plain(alias)
            if key:
                role_aliases[key] = rid

    industry_exact: dict[str, str] = {}
    keyword_pairs: list[tuple[str, str]] = []
    for iid, imeta in (data.get("nhom_nganh_6") or {}).items():
        industry_exact[_fold_plain(iid)] = iid
        industry_exact[_fold_plain(imeta.get("label", ""))] = iid
        for kw in imeta.get("tu_khoa_2027") or ():
            k_norm = _fold_plain(kw)
            if k_norm:
                industry_exact[k_norm] = iid
                keyword_pairs.append((k_norm, iid))
    # Ưu tiên cụm từ dài hơn (ví dụ "truyen thong" / "xuat nhap khau" trước từ đơn).
    keyword_pairs.sort(key=lambda item: (-len(item[0]), item[0]))
    return data, role_aliases, industry_exact, tuple(keyword_pairs)


def clear_nganh_nghe_cache() -> None:
    """Xóa bộ nhớ đệm bảng Ngũ hành ngành nghề (phục vụ kiểm thử cô lập)."""
    _load_compiled_table.cache_clear()


def _get_table(seed_path: Path | None = None) -> tuple[dict[str, Any], dict[str, str], dict[str, str], tuple[tuple[str, str], ...]]:
    path = resolve_nganh_nghe_seed_path(seed_path)
    st = path.stat()
    return _load_compiled_table(str(path.resolve()), st.st_mtime_ns, st.st_size)


def tai_bang_nganh_nghe_2027(*, seed_path: Path | None = None) -> dict[str, Any]:
    """Trả về bản sao sạch toàn bộ bảng chuẩn `Ngũ hành ngành nghề hiện đại 2027`."""
    data, _, _, _ = _get_table(seed_path)
    return copy.deepcopy(data)


def chuan_hoa_ngu_hanh(raw: object) -> str | None:
    """Chuẩn hóa tên Ngũ hành (`NFC/NFD/không dấu/chữ Hán`) về `'Mộc'..'Thủy'`."""
    if not isinstance(raw, str):
        return None
    trimmed = unicodedata.normalize("NFC", raw.strip())
    if trimmed in _ELEMENT_ALIASES:
        return _ELEMENT_ALIASES[trimmed]
    return _ELEMENT_ALIASES.get(_fold_plain(trimmed))


def chuan_hoa_vi_the_2027(raw: object, *, seed_path: Path | None = None) -> str | None:
    """Chuẩn hóa vị thế nghề về một trong 6 khóa canonical (`chu_dn`..`tu_do_noi_tro`)."""
    folded = _fold_plain(raw)
    if not folded:
        return None
    data, role_aliases, _, _ = _get_table(seed_path)
    roles = data.get("vi_the_6") or {}
    under = folded.replace(" ", "_")
    if under in roles:
        return under
    return role_aliases.get(folded)


def _match_nganh_with_source(
    raw: object,
    *,
    seed_path: Path | None = None,
) -> tuple[str, str] | None:
    folded = _fold_plain(raw)
    if not folded:
        return None
    data, _, industry_exact, keyword_pairs = _get_table(seed_path)
    industries = data.get("nhom_nganh_6") or {}
    under = folded.replace(" ", "_")
    if under in industries:
        return under, "canonical_id"
    if folded in industry_exact:
        return industry_exact[folded], "exact_alias"
    padded = f" {folded} "
    for kw, iid in keyword_pairs:
        if f" {kw} " in padded:
            return iid, f"keyword:{kw}"
    return None


def chuan_hoa_nganh_2027(raw: object, *, seed_path: Path | None = None) -> str | None:
    """Chuẩn hóa tên ngành, mã ngành hoặc nghề cụ thể 2027 về 1 trong 6 khóa canonical."""
    hit = _match_nganh_with_source(raw, seed_path=seed_path)
    return hit[0] if hit is not None else None


def tra_cuu_nganh_ngu_hanh_2027(
    tu_khoa_hoac_ma: object,
    *,
    vi_the: object = None,
    seed_path: Path | None = None,
) -> dict[str, Any] | None:
    """Ánh xạ từ nghề/lĩnh vực/mã nhóm sang thông tin Ngũ hành + điểm cân bằng 2027.

    Trả `None` khi không nhận diện được nghề (không đoán mò khi dữ liệu mơ hồ).
    """
    hit = _match_nganh_with_source(tu_khoa_hoac_ma, seed_path=seed_path)
    if hit is None:
        return None
    nganh_id, match_source = hit
    data, _, _, _ = _get_table(seed_path)
    meta = data["nhom_nganh_6"][nganh_id]
    hanh_chinh = meta["hanh_chinh"]
    elem_meta = data["ngu_hanh_5"][hanh_chinh]

    vi_the_id = chuan_hoa_vi_the_2027(vi_the, seed_path=seed_path) if vi_the is not None else None
    vi_the_meta = data["vi_the_6"].get(vi_the_id) if vi_the_id else None
    wealth_key = (vi_the_meta or {}).get("vai_tro_sinh_loc_mac_dinh") or meta.get("vai_tro_uu_the")
    wealth_meta = (data.get("vai_tro_sinh_loc_3") or {}).get(wealth_key) or {}

    return {
        "nganh_id": nganh_id,
        "nganh_label": meta["label"],
        "hanh_chinh": hanh_chinh,
        "hanh_bo_tro": meta["hanh_bo_tro"],
        "cap_hanh": meta["cap_hanh"],
        "hanh_dieu_hoa": list(meta.get("hanh_dieu_hoa") or ()),
        "linh_vuc_2027": list(meta.get("linh_vuc_2027") or ()),
        "nhip_nghe": meta["nhip_nghe"],
        "khau_tru_nhiep_qua_tai": meta["khau_tru_nhiep_qua_tai"],
        "nguon_co_dien_lien_ket": meta["nguon_co_dien_lien_ket"],
        "nguon_co_dien": copy.deepcopy(elem_meta["nguon_co_dien"]),
        "vi_the": vi_the_id,
        "vi_the_label": vi_the_meta["label"] if vi_the_meta else "",
        "vai_tro_sinh_loc_goi_y": wealth_key,
        "vai_tro_sinh_loc_label": wealth_meta.get("label", ""),
        "match_source": match_source,
    }


def goi_y_nganh_theo_ngu_hanh_2027(
    hanh_can: object,
    *,
    hanh_tranh: object = None,
    vi_the: object = None,
    seed_path: Path | None = None,
) -> dict[str, Any] | None:
    """Chiếu ngược từ một Ngũ hành (`Dụng Thần` / `Lạc Thư` / `Cung`) sang ngành hiện đại 2027."""
    hanh = chuan_hoa_ngu_hanh(hanh_can)
    if hanh is None:
        return None
    tranh = chuan_hoa_ngu_hanh(hanh_tranh) if hanh_tranh is not None else None
    vi_the_id = chuan_hoa_vi_the_2027(vi_the, seed_path=seed_path) if vi_the is not None else None

    data, _, _, _ = _get_table(seed_path)
    elem_meta = data["ngu_hanh_5"][hanh]
    industries = data["nhom_nganh_6"]
    roles = data["vi_the_6"]

    def _pack_group(gid: str) -> dict[str, Any]:
        g = industries[gid]
        xung_ky = bool(tranh and tranh in (g["hanh_chinh"], g["hanh_bo_tro"]))
        return {
            "nganh_id": gid,
            "nganh_label": g["label"],
            "hanh_chinh": g["hanh_chinh"],
            "hanh_bo_tro": g["hanh_bo_tro"],
            "cap_hanh": g["cap_hanh"],
            "linh_vuc_2027": list(g["linh_vuc_2027"]),
            "chua_hanh_tranh": xung_ky,
        }

    nhom_chinh = [_pack_group(gid) for gid in elem_meta.get("nhom_nganh_6_chinh") or ()]
    nhom_bo_tro = [_pack_group(gid) for gid in elem_meta.get("nhom_nganh_6_bo_tro") or ()]

    luu_y_ky_than = ""
    if tranh:
        tranh_meta = data["ngu_hanh_5"][tranh]
        luu_y_ky_than = (
            f"Khi hành {tranh} đang thừa trong lá số, cần giữ nhịp vừa phải ở môi trường thiên về {tranh.lower()} "
            f"({tranh_meta['tin_hieu_qua_tai'].rstrip('.')}), ưu tiên mượn {', '.join(elem_meta['hanh_dieu_hoa'])} để điều hòa."
        )

    return {
        "hanh": hanh,
        "id": elem_meta["id"],
        "han_tu": elem_meta["han_tu"],
        "phuong_vi": elem_meta["phuong_vi"],
        "ban_chat_khi": elem_meta["ban_chat_khi"],
        "linh_vuc_hien_dai_2027": list(elem_meta["linh_vuc_hien_dai_2027"]),
        "moi_truong_phat_huy": elem_meta["moi_truong_phat_huy"],
        "tin_hieu_qua_tai": elem_meta["tin_hieu_qua_tai"],
        "hanh_dieu_hoa": list(elem_meta["hanh_dieu_hoa"]),
        "nguon_co_dien": copy.deepcopy(elem_meta["nguon_co_dien"]),
        "nhom_nganh_uu_tien": nhom_chinh,
        "nhom_nganh_bo_tro": nhom_bo_tro,
        "hanh_tranh": tranh,
        "luu_y_ky_than": luu_y_ky_than,
        "vi_the": vi_the_id,
        "vi_the_label": roles[vi_the_id]["label"] if vi_the_id and vi_the_id in roles else "",
        "nguyen_tac_dong_dang": data["nguyen_tac_dong_dang"],
    }


def danh_muc_api_nganh_nghe_2027(
    *,
    q: str | None = None,
    hanh: str | None = None,
    hanh_tranh: str | None = None,
    vi_the: str | None = None,
    seed_path: Path | None = None,
) -> dict[str, Any]:
    """Đóng gói JSON phản hồi `< 5ms` cho cổng API dùng chung `decisions/0061`."""
    data = tai_bang_nganh_nghe_2027(seed_path=seed_path)
    out: dict[str, Any] = {
        "version": data["version"],
        "quyet_dinh": data["quyet_dinh"],
        "nguyen_tac_dong_dang": data["nguyen_tac_dong_dang"],
        "roles": [{"id": k, "label": v["label"], "vai_tro_sinh_loc_mac_dinh": v["vai_tro_sinh_loc_mac_dinh"], "nhip_van_hanh": v["nhip_van_hanh"]} for k, v in data["vi_the_6"].items()],
        "industries": [
            {
                "id": k,
                "label": v["label"],
                "hanh_chinh": v["hanh_chinh"],
                "hanh_bo_tro": v["hanh_bo_tro"],
                "cap_hanh": v["cap_hanh"],
                "linh_vuc_2027": v["linh_vuc_2027"],
            }
            for k, v in data["nhom_nganh_6"].items()
        ],
        "elements": list(data["ngu_hanh_5"].values()),
        "wealth_roles": [{"id": k, **v} for k, v in data["vai_tro_sinh_loc_3"].items()],
        "lookup": None,
        "by_element": None,
    }
    if q is not None and q.strip():
        out["lookup"] = tra_cuu_nganh_ngu_hanh_2027(q, vi_the=vi_the, seed_path=seed_path)
    if hanh is not None and hanh.strip():
        out["by_element"] = goi_y_nganh_theo_ngu_hanh_2027(
            hanh,
            hanh_tranh=hanh_tranh,
            vi_the=vi_the,
            seed_path=seed_path,
        )
    return out
