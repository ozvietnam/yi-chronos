# -*- coding: utf-8 -*-
"""Rút trích biến thật từ kết quả lập quẻ/lá cho 7 môn Chiêm sự & Cổ số (0-LLM, thuần hàm).

Phạm vi độc quyền Mốc 2 (`A ∩ B = ∅`):
- `yi-bat-tu` phụ trách `chart_facts_bat_tu.py` (`bat_tu`).
- `yi-tu-vi` phụ trách `chart_facts_tu_vi.py` (`tu_vi`).
- Mô-đun này phụ trách 7 môn: `chu_dich`, `mai_hoa`, `luc_hao`, `ky_mon`, `ha_lac`, `hoang_cuc`, `thiet_ban`.

Nguyên tắc trung thực (fail-closed):
- Chỉ tính các cờ đảo chiều thực sự suy ra được từ cấu trúc toán học/dữ liệu của quẻ/lá thật
  (`cuu_than_dong` của Lục Hào, `bien_khac_the` của Mai Hoa, `thieu_ban_in_goc` của Thiết Bản...).
- Với các cờ ngữ cảnh/diễn giải không thể suy từ lá số thô (`ap_dung_*`, `ngoai_le_*`, các cờ hành vi
  trong `pack_menh_so_chu_ky.json`), CHỈ giữ lại khi caller truyền tường minh kiểu `bool` — tuyệt đối
  không tự bịa giá trị `True`/`False`.
"""
from __future__ import annotations

import unicodedata
from typing import Any, Mapping

TQ_TNOW_SCHOOLS: frozenset[str] = frozenset(
    {"chu_dich", "mai_hoa", "luc_hao", "ky_mon", "ha_lac", "hoang_cuc", "thiet_ban"}
)

# Vòng Ngũ hành chuẩn: +1 = sinh, +2 = khắc (a khắc (a+2)%5; (a+2)%5 sinh Kỵ ((a+3)%5) khắc a).
_ELEMENT_RING: dict[str, int] = {
    "moc": 0,
    "hoa": 1,
    "tho": 2,
    "kim": 3,
    "thuy": 4,
}

# Các cờ boolean tường minh được phép nhận từ payload của từng môn (khớp pack_*.json).
_ALLOWED_FLAG_PREFIXES: dict[str, tuple[str, ...]] = {
    "chu_dich": ("ap_dung_cd_", "ngoai_le_cd_"),
    "mai_hoa": ("ap_dung_mh_", "ngoai_le_mh_"),
    "luc_hao": ("ap_dung_lh_", "ngoai_le_lh_"),
    "ky_mon": ("ap_dung_km_", "ngoai_le_km_"),
    "ha_lac": ("ap_dung_hl_", "ngoai_le_hl_"),
    "hoang_cuc": ("ap_dung_hc_", "ngoai_le_hc_"),
    "thiet_ban": ("ap_dung_tb_", "ngoai_le_tb_"),
}

_ALLOWED_EXACT_BOOLS: dict[str, frozenset[str]] = {
    "chu_dich": frozenset({"kieu_man_mat_phong_bi"}),
    "mai_hoa": frozenset({"bien_khac_the"}),
    "luc_hao": frozenset({"cuu_than_dong"}),
    "ky_mon": frozenset(),
    "ha_lac": frozenset({
        "ap_tong_15_sai_cho_ha_do",
        "bo_mot_trong_hai_so_do",
        "chi_nhin_thanh_so_bo_mam_goc",
        "coi_vi_the_hien_tai_vinh_cuu",
        "danh_dong_vi_va_so",
        "dong_nhat_vi_tri_voi_tong_luong",
        "ep_lac_thu_dung_yen",
        "ngat_doan_kiem_tung_o_le",
        "ngoai_suy_thang_qua_khu",
        "suy_so_7_thanh_may_rui",
        "tach_ngoai_vi_khoi_trung_tam",
        "thieu_gio_sinh",
        "chi_nhin_chinh_quai_bo_ho_quai",
        "chi_cong_tong_bo_so_hat_chan_le",
        "suy_giau_ngheo_tu_thien_so",
        "gan_so_tien_thien_lam_so_may_rui",
    }),
    "hoang_cuc": frozenset({
        "bien_doi_mat_nguyen_ly_nen",
        "bo_qua_du_lieu_thuc_dia",
        "chay_dong_khong_nghi_hoac_dung_tinh",
        "ep_cong_suat_toi_da",
        "ep_tang_truong_duong_thang",
        "giao_tiep_phuc_vu_ket_qua_that",
        "khoa_cung_be_mat_hoac_buong_loi",
        "lech_cong_cu_dan_dat",
        "lo_la_rui_ro_cap_bach",
        "mat_mach_nut_goc",
        "nam_khuyet_1988_2019",
        "ngo_nhan_kiem_soat_vi_mo",
        "ngung_nghien_cuu_vung_quan_sat_duoc",
        "ngung_so_chieu_hien_truong",
        "sua_qua_da_hoac_om_cung_cu",
        "tai_thiet_khi_nen_con_song",
        "thieu_cong_cu_do_kiem",
        "thieu_ky_luat_ke_tuc",
        "tri_hoan_quyet_dinh",
        "triet_tieu_giao_tiep_ro_rang",
    }),
    "thiet_ban": frozenset({
        "thieu_ban_in_goc",
        "lech_so_khac_cha_me",
        "lech_kiem_chung_luc_than",
        "thieu_hieu_chinh_mui_gio_mat_troi",
        "khong_co_chi_muc_ban_in",
        "dieu_van_gay_hoang_mang_cuc_doan",
        "trung_ma_luu_nien_chi_xet_don_le",
        "dung_don_le_ngu_am_suy_tinh_cach",
        "gan_nhan_xau_cho_phuc_than",
        "sinh_giap_ranh_lap_xuan_chua_kiem",
        "gio_sinh_giao_canh_23h",
        "chua_doi_chieu_di_ban_khac_go",
        "tron_truc_bac_nam_co_do",
        "suy_tot_xau_tu_chu_so_duoi",
        "dung_tong_thai_huyen_bo_khao_khac",
    }),
}


def _norm_ascii(text: Any) -> str:
    if not isinstance(text, str):
        return ""
    s = text.strip().lower().replace("đ", "d")
    s = "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
    return s


def _element_index(raw: Any) -> int | None:
    return _ELEMENT_RING.get(_norm_ascii(raw))


def _copy_explicit_bools(school: str, payload: Mapping[str, Any], out: dict[str, Any]) -> None:
    prefixes = _ALLOWED_FLAG_PREFIXES.get(school, ())
    exact = _ALLOWED_EXACT_BOOLS.get(school, frozenset())
    for k, v in payload.items():
        if not isinstance(k, str) or not isinstance(v, bool):
            continue
        if k in exact or (prefixes and k.startswith(prefixes)):
            out[k] = v


def _extract_chu_dich(payload: Mapping[str, Any], chart_data: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("chu_dich", payload, out)
    if "kieu_man_mat_phong_bi" not in out and isinstance(chart_data.get("kieu_man_mat_phong_bi"), bool):
        out["kieu_man_mat_phong_bi"] = chart_data["kieu_man_mat_phong_bi"]
    moving = payload.get("moving_lines")
    if isinstance(moving, (list, tuple)):
        out["moving_lines_count"] = len(moving)
    for key in ("hexagram_name", "transformed_hexagram_name"):
        if isinstance(payload.get(key), str) and payload[key].strip():
            out[key] = payload[key].strip()
    return out


def _extract_mai_hoa(payload: Mapping[str, Any], chart_data: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("mai_hoa", payload, out)
    if "bien_khac_the" not in out and isinstance(chart_data.get("bien_khac_the"), bool):
        out["bien_khac_the"] = chart_data["bien_khac_the"]

    # Suy từ cặp (thể, biến) hoặc ngũ hành trực tiếp nếu có
    if "bien_khac_the" not in out:
        the_el = _element_index(payload.get("the_element") or payload.get("ngu_hanh_the"))
        bien_el = _element_index(payload.get("bien_element") or payload.get("ngu_hanh_bien"))
        if the_el is not None and bien_el is not None:
            out["bien_khac_the"] = (bien_el + 2) % 5 == the_el
        else:
            rel_bien = _norm_ascii(payload.get("quan_he_bien_the") or payload.get("bien_relation"))
            if "khac the" in rel_bien and not any(neg in rel_bien for neg in ("khong phai khac the", "khong khac the", "chua khac the")):
                out["bien_khac_the"] = True
            elif any(tok in rel_bien for tok in ("sinh the", "ty hoa", "ngang nhau", "the khac", "the sinh")):
                out["bien_khac_the"] = False
            else:
                que_the = payload.get("que_the") or payload.get("the_trigram")
                que_bien = payload.get("que_bien") or payload.get("bien_trigram")
                if isinstance(que_the, str) and isinstance(que_bien, str):
                    try:
                        from engine.mai_hoa.the_dung_van_phuong import quan_he_the_dung

                        rel = quan_he_the_dung(que_the, que_bien)
                        if isinstance(rel, Mapping) and "quan_he" in rel:
                            out["bien_khac_the"] = "khac the" in _norm_ascii(rel["quan_he"])
                    except Exception:
                        pass

    if isinstance(payload.get("relation"), str) and payload["relation"].strip():
        out["the_dung_relation"] = payload["relation"].strip()
    if isinstance(payload.get("ngoai_ung"), (list, str)):
        out["has_ngoai_ung"] = bool(payload["ngoai_ung"])
    return out


def _extract_luc_hao(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("luc_hao", payload, out)

    lines = payload.get("lines")
    dung = payload.get("dung_than")
    if isinstance(lines, list) and lines:
        moving_lines = [ln for ln in lines if isinstance(ln, Mapping) and ln.get("moving") is True]
        out["moving_lines_count"] = len(moving_lines)
        out["has_tuan_khong"] = any(ln.get("is_tuan_khong") is True for ln in lines if isinstance(ln, Mapping))
        out["has_month_break"] = any(ln.get("is_month_break") is True for ln in lines if isinstance(ln, Mapping))
        out["has_day_break"] = any(ln.get("is_day_break") is True for ln in lines if isinstance(ln, Mapping))

        if "cuu_than_dong" not in out and isinstance(dung, Mapping):
            dung_el = _element_index(dung.get("element"))
            if dung_el is not None:
                cuu_el = (dung_el + 2) % 5  # Dụng khắc Cừu <=> Cừu sinh Kỵ & Cừu khắc Nguyên
                out["cuu_than_dong"] = any(
                    _element_index(ln.get("element")) == cuu_el for ln in moving_lines
                )
    elif isinstance(payload.get("moving_lines"), list):
        out["moving_lines_count"] = len(payload["moving_lines"])

    if isinstance(dung, Mapping):
        if isinstance(dung.get("is_tuan_khong"), bool):
            out["dung_than_tuan_khong"] = dung["is_tuan_khong"]
        if isinstance(dung.get("moving"), bool):
            out["dung_than_dong"] = dung["moving"]
    return out


def _extract_ky_mon(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("ky_mon", payload, out)
    bai_cuc = payload.get("bai_cuc")
    if isinstance(bai_cuc, Mapping):
        if isinstance(bai_cuc.get("cuc_so"), int) and not isinstance(bai_cuc.get("cuc_so"), bool):
            out["cuc_so"] = bai_cuc["cuc_so"]
        for k in ("duong_am", "nguyen"):
            if isinstance(bai_cuc.get(k), str) and bai_cuc[k].strip():
                out[k] = bai_cuc[k].strip()
    tuan_khong = payload.get("tuan_khong")
    if isinstance(tuan_khong, Mapping):
        out["has_tuan_khong"] = any(bool(v) for v in tuan_khong.values())
    cach = payload.get("cach_cuc_detected")
    if isinstance(cach, list):
        out["cach_cuc_count"] = len(cach)
    return out


def _extract_ha_lac(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("ha_lac", payload, out)
    if isinstance(payload.get("year_stem_polarity"), str) and payload["year_stem_polarity"].strip():
        out["year_stem_polarity"] = payload["year_stem_polarity"].strip()
    if isinstance(payload.get("nguyen"), str) and payload["nguyen"].strip():
        out["nguyen"] = payload["nguyen"].strip()
    mhc = payload.get("menh_hop_cach")
    if isinstance(mhc, Mapping):
        if isinstance(mhc.get("grade"), str) and mhc["grade"].strip():
            out["menh_hop_cach_grade"] = mhc["grade"].strip()
        if isinstance(mhc.get("score"), (int, float)) and not isinstance(mhc.get("score"), bool):
            out["menh_hop_cach_score"] = mhc["score"]
    if "tien_thien_quai" in payload:
        out["has_tien_thien"] = bool(payload.get("tien_thien_quai"))
    if "hau_thien_quai" in payload:
        out["has_hau_thien"] = bool(payload.get("hau_thien_quai"))
    if "thoi_que" in payload:
        out["has_thoi_que"] = bool(payload.get("thoi_que"))
    return out


def _extract_hoang_cuc(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("hoang_cuc", payload, out)
    vt = payload.get("vi_tri")
    if isinstance(vt, Mapping):
        if isinstance(vt.get("year"), int) and not isinstance(vt.get("year"), bool):
            out["year"] = vt["year"]
        for k, subkey in (("van", "so_toan_nguyen"), ("the", "so_toan_nguyen")):
            v = vt.get(k)
            if isinstance(v, int) and not isinstance(v, bool):
                out[k] = v
            elif isinstance(v, Mapping) and isinstance(v.get(subkey), int) and not isinstance(v.get(subkey), bool):
                out[k] = v[subkey]
        for k in ("nguyen", "hoi"):
            v = vt.get(k)
            if isinstance(v, str) and v.strip():
                out[k] = v.strip()
            elif isinstance(v, Mapping):
                if isinstance(v.get("so"), int) and not isinstance(v.get("so"), bool):
                    out[f"{k}_so"] = v["so"]
                if isinstance(v.get("chi"), str) and v["chi"].strip():
                    out[f"{k}_chi"] = v["chi"].strip()
                if isinstance(v.get("label"), str) and v["label"].strip():
                    out[k] = v["label"].strip()
    nq = payload.get("nam_que")
    if isinstance(nq, Mapping):
        out["has_nam_que"] = bool(nq.get("viet") or nq.get("han"))
        if isinstance(nq.get("nam_trong_the"), int) and not isinstance(nq.get("nam_trong_the"), bool):
            out["nam_trong_the"] = nq["nam_trong_the"]
    return out


def _extract_thiet_ban(payload: Mapping[str, Any]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    _copy_explicit_bools("thiet_ban", payload, out)
    for k in ("tien_thien_menh_so", "hau_thien_menh_so"):
        if isinstance(payload.get(k), int) and not isinstance(payload.get(k), bool):
            out[k] = payload[k]
    if isinstance(payload.get("khao_khac"), str) and payload["khao_khac"].strip():
        out["khao_khac"] = payload["khao_khac"].strip()
    dv = payload.get("ban_menh_dieu_van")
    if isinstance(dv, Mapping) and isinstance(dv.get("muc"), list):
        muc_list = [m for m in dv["muc"] if isinstance(m, Mapping)]

        def _has_real_verse(val: Any) -> bool:
            if isinstance(val, str):
                s = val.strip()
                return bool(s) and s not in ("...", "—", "-", "N/A")
            if isinstance(val, Mapping):
                return any(
                    isinstance(val.get(k), str) and bool(val[k].strip())
                    for k in ("zh", "vi", "text", "dieu_van", "noi_dung")
                )
            return False

        found = sum(1 for m in muc_list if _has_real_verse(m.get("dieu_van")))
        out["dieu_van_found_count"] = found
        if "thieu_ban_in_goc" not in out and muc_list:
            out["thieu_ban_in_goc"] = found == 0
    return out


def extract_tq_tnow_facts(school: str, chart_data: Mapping[str, Any] | None) -> dict[str, Any]:
    """Rút biến thật cho 7 môn Chiêm sự & Cổ số; trả `{}` nếu không thuộc phạm vi hoặc thiếu dữ liệu."""
    if school not in TQ_TNOW_SCHOOLS or not isinstance(chart_data, Mapping):
        return {}
    raw = chart_data.get(school)
    payload: Mapping[str, Any] = raw if isinstance(raw, Mapping) else {}

    if school == "chu_dich":
        return _extract_chu_dich(payload, chart_data)
    if school == "mai_hoa":
        return _extract_mai_hoa(payload, chart_data)
    if school == "luc_hao":
        return _extract_luc_hao(payload)
    if school == "ky_mon":
        return _extract_ky_mon(payload)
    if school == "ha_lac":
        return _extract_ha_lac(payload)
    if school == "hoang_cuc":
        return _extract_hoang_cuc(payload)
    if school == "thiet_ban":
        return _extract_thiet_ban(payload)
    return {}
