# -*- coding: utf-8 -*-
"""Chiều sâu luận giải nhân quả 4 lớp cho 4 thẻ lá số (`decisions/0069`, 0-LLM, < 5ms).

Khắc phục triệt để câu cụt < 40 ký tự, câu nước đôi ("tốt thì..., xấu thì...")
và việc modal nguồn sách lặp lại `tom_tat`:
- Đọc thật độ sáng chính tinh (`miếu/vượng/đắc/bình/hãm` từ `mieu_vuong_ham.json`),
  quan hệ Ngũ Hành `Mệnh – Cục`, `Tứ Hóa` bản mệnh, `Tuần / Triệt`.
- Tái sử dụng kho `hinh_tuong_hien_dai.json` (14 chính tinh × 2 mặt, `decisions/0054`)
  và `TU_HOA_TABLE["Đinh"]` cho điểm rơi `Đại vận × Lưu niên Đinh Mùi 2027`.
- Rút `trich_dan_goc` thật từ `dong_dang[].trich` hoặc `cau[]` (trung thực `la_nguyen_van`).
- Giữ nghiêm ranh giới đọc đồng dạng: không tiên tri giàu-nghèo/sống-chết, không "Nô Bộc".
"""
from __future__ import annotations

import re
from typing import Any

from engine.bat_tu.lay_cung import nap_am
from engine.tinh_hoa.goc_khi import bang as bang_goc_khi
from engine.tinh_hoa.hinh_tuong_hien_dai import lay_hinh_tuong_sao
from engine.tu_vi.an_sao import TU_HOA_TABLE
from engine.tu_vi.mieu_vuong_ham import level_at
from engine.tu_vi.public_sanitize import clean_tu_vi_3layer_text
from engine.tu_vi.viet_names import vi_can, vi_chi, vi_palace, vi_star

_CHI_HANH: dict[str, str] = {
    "ty": "Thủy",
    "hoi": "Thủy",
    "dan": "Mộc",
    "mao": "Mộc",
    "ti": "Hỏa",
    "ngo": "Hỏa",
    "than": "Kim",
    "dau": "Kim",
    "thin": "Thổ",
    "tuat": "Thổ",
    "suu": "Thổ",
    "mui": "Thổ",
}

_DOI_CUNG: dict[str, str] = {
    "ty": "ngo", "ngo": "ty",
    "suu": "mui", "mui": "suu",
    "dan": "than", "than": "dan",
    "mao": "dau", "dau": "mao",
    "thin": "tuat", "tuat": "thin",
    "ti": "hoi", "hoi": "ti",
}

_CUC_HANH: dict[str, str] = {
    "thuy_nhi_cuc": "Thủy",
    "moc_tam_cuc": "Mộc",
    "kim_tu_cuc": "Kim",
    "tho_ngu_cuc": "Thổ",
    "hoa_luc_cuc": "Hỏa",
}

_SINH: dict[str, str] = {"Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim", "Kim": "Thủy", "Thủy": "Mộc"}
_KHAC: dict[str, str] = {"Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}

_VI_TO_MA_SAO: dict[str, str] = {
    "Tử Vi": "tu_vi",
    "Thiên Cơ": "thien_co",
    "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc",
    "Thiên Đồng": "thien_dong",
    "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu",
    "Thái Âm": "thai_am",
    "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon",
    "Thiên Tướng": "thien_tuong",
    "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat",
    "Phá Quân": "pha_quan",
}

_HOA_LABEL: dict[str, tuple[str, str]] = {
    "hoa_loc": ("Hóa Lộc", "dễ mở cơ hội, dòng lực thông thoáng và có chỗ xoay xở"),
    "hoa_quyen": ("Hóa Quyền", "tăng lực chủ động, lời nói và quyết định mang sức nặng rõ"),
    "hoa_khoa": ("Hóa Khoa", "dễ được người hiểu biết nâng đỡ, có độ đệm khi sửa sai"),
    "hoa_ky": ("Hóa Kỵ", "hay dồn tâm trí và dễ vướng mắc lặp lại nếu làm vội hoặc thiếu nói thẳng"),
}

_DINH_MUI_HOA_Y: dict[str, str] = {
    "Lộc": "mở thêm cơ hội và độ thuận nếu giữ nhịp làm đều",
    "Quyền": "thúc nhu cầu cầm lái, chủ động đặt lại luật chơi",
    "Khoa": "hỗ trợ việc học hỏi, tháo rối bằng lý lẽ rõ ràng và chọn cố vấn",
    "Kỵ": "đòi hỏi kiểm chứng kỹ lời nói, hợp đồng và kỳ vọng ngầm trước khi chốt",
}

_MAU_NUOC_DOI = re.compile(
    r"(?:"
    r"tốt\s+thì\b.{0,80}\bxấu\s+thì\b|"
    r"gặp\s+(?:cát|tốt|lành)\s+thì\b.{0,80}\bgặp\s+(?:hung|xấu|dữ)\s+thì\b|"
    r"nếu\s+tốt\b.{0,80}\bnếu\s+(?:xấu|không\s+tốt)\b|"
    r"được\s+thì\b.{0,80}\bmất\s+thì\b|"
    r"tốt\s+hay\s+xấu\s+(?:đều\s+)?tùy|"
    r"có\s+thể\s+tốt.{0,24}có\s+thể\s+xấu|"
    r"khi\s+tốt\b.{0,60}\bkhi\s+xấu\b"
    r")",
    re.IGNORECASE,
)

_CUNG_CHU_DE: dict[str, str] = {
    "menh": "bản sắc và cách tự ra quyết định",
    "phuc_duc": "đời sống tinh thần và giấc ngủ",
    "phu_mau": "cha mẹ, bề trên và nền học vấn",
    "dien_trach": "nhà cửa và tài sản dài hạn",
    "quan_loc": "công việc và vai trò đang gánh",
    "no_boc": "bạn bè, đồng nghiệp và cộng sự",
    "thien_di": "môi trường bên ngoài và việc đi xa",
    "tat_ach": "sức khỏe và nhịp sinh hoạt",
    "tai_bach": "dòng tiền và cách giữ của",
    "tu_tuc": "con cái và dự án tâm huyết",
    "phu_the": "chuyện gắn bó lứa đôi",
    "huynh_de": "anh chị em và người ngang vai",
}

_CUNG_CHU_DE_TRE_EM: dict[str, str] = {
    "quan_loc": "việc học, khám phá và nếp tự lập",
    "no_boc": "bạn bè cùng lớp và nhóm chơi chung",
    "tai_bach": "thói quen giữ gìn đồ dùng và tiết kiệm nhỏ",
    "tu_tuc": "đam mê sáng tạo và dự án học tập",
    "phu_the": "tình bạn và cách hòa hợp với người xung quanh",
}

_CHI_ORDER: dict[str, int] = {
    "ty": 0, "suu": 1, "dan": 2, "mao": 3, "thin": 4, "ti": 5,
    "ngo": 6, "mui": 7, "than": 8, "dau": 9, "tuat": 10, "hoi": 11,
}


def _chu_de_cung(ma_cung: str, la_tre_em: bool) -> str:
    if la_tre_em and ma_cung in _CUNG_CHU_DE_TRE_EM:
        return _CUNG_CHU_DE_TRE_EM[ma_cung]
    return _CUNG_CHU_DE.get(ma_cung, _ten_cung_sach(ma_cung))

_TEN_CUNG_AN_TOAN: dict[str, str] = {
    "no_boc": "Cộng sự",
}

_NHAN_DO_SANG: dict[str, tuple[str, str]] = {
    "miếu": (
        "Miếu",
        "đang đứng đúng vùng thuận nhất nên nét sở trường lộ rõ, tự nhiên và ít tốn sức gồng",
    ),
    "vượng": (
        "Vượng",
        "có lực phát mạnh và ổn định, dễ tạo dấu ấn sớm khi giữ được kỷ luật",
    ),
    "đắc": (
        "Đắc",
        "vào thế vừa tầm, chịu rèn đều đặn thì phát huy chắc tay và không dựa vào may rủi",
    ),
    "bình": (
        "Bình",
        "ở nhịp trung tính, kết quả nghiêng mạnh về môi trường bạn chọn và thói quen lặp lại mỗi ngày",
    ),
    "lạc": (
        "Lạc",
        "nằm ở thế phải đi đường vòng hơn một chút, bù bằng việc chuẩn bị kỹ và bớt vội",
    ),
    "hãm": (
        "Hãm",
        "gặp lực cản nền ngay từ đầu nên hay phải thử – sai rồi tự chỉnh trước khi vững tay",
    ),
}


def la_cau_nuoc_doi(cau: str) -> bool:
    """Phát hiện câu nước đôi chung chung kiểu 'tốt thì..., xấu thì...'."""
    return bool(cau and _MAU_NUOC_DOI.search(cau))


def _ten_cung_sach(ma_cung: str) -> str:
    return _TEN_CUNG_AN_TOAN.get(ma_cung, vi_palace(ma_cung))


def _lay_tap_chi(val: Any) -> set[str]:
    if isinstance(val, str) and val.strip():
        return {val.strip().lower()}
    if isinstance(val, (list, tuple, set)):
        return {str(x).strip().lower() for x in val if isinstance(x, str) and x.strip()}
    return set()


def _lower_lead(s: str) -> str:
    """Hạ chữ đầu câu tiếng Việt nhưng giữ nguyên từ viết tắt toàn hoa (vd: OK, KPI)."""
    if not s:
        return ""
    if len(s) >= 2 and s[0].isupper() and s[1].isupper():
        return s
    return s[0].lower() + s[1:]


_HANH_TITLE: dict[str, str] = {
    "kim": "Kim",
    "mộc": "Mộc",
    "moc": "Mộc",
    "thủy": "Thủy",
    "thuy": "Thủy",
    "hỏa": "Hỏa",
    "hoa": "Hỏa",
    "thổ": "Thổ",
    "tho": "Thổ",
}


def _ngu_hanh_menh_cuc(la_so: dict) -> tuple[str, str]:
    """Trả (badge ngắn, câu giải thích quan hệ Nạp Âm bản mệnh – Cục theo chuẩn cổ điển)."""
    can_vi = vi_can(str(la_so.get("can") or "").strip())
    chi_vi = vi_chi(str(la_so.get("chi") or "").strip())
    hanh_menh = ""
    nhan_menh = "bản mệnh"
    if can_vi and chi_vi:
        try:
            na = nap_am(can_vi, chi_vi) or {}
        except ValueError:
            na = {}
        hanh_menh = _HANH_TITLE.get(str(na.get("hanh") or "").strip().lower(), "")
        if hanh_menh:
            ten_na = str(na.get("ten") or "").strip()
            nhan_menh = f"Nạp Âm {ten_na}" if ten_na else "Nạp Âm bản mệnh"
    if not hanh_menh:
        menh_chi = str(la_so.get("menh_palace") or "").strip().lower()
        hanh_menh = _CHI_HANH.get(menh_chi, "")
        nhan_menh = "đất Mệnh"

    cuc_key = str(la_so.get("cuc") or "").strip().lower()
    hanh_cuc = _CUC_HANH.get(cuc_key, "")
    if not hanh_cuc:
        cuc_name = str(la_so.get("cuc_name") or "").lower()
        for k, h in (("thủy", "Thủy"), ("mộc", "Mộc"), ("kim", "Kim"), ("thổ", "Thổ"), ("hỏa", "Hỏa")):
            if k in cuc_name:
                hanh_cuc = h
                break
    if not hanh_menh or not hanh_cuc:
        return "", ""
    tag_goc = "Mệnh–Cục" if nhan_menh.startswith("Nạp Âm") else "Đất Mệnh–Cục"
    if hanh_cuc == hanh_menh:
        return (
            f"{tag_goc} đồng hành ({hanh_menh})",
            f"{nhan_menh[0].upper() + nhan_menh[1:]} ({hanh_menh}) đồng hành với Cục ({hanh_cuc}), nên bạn dễ bắt guồng sớm với môi trường hợp sở trường.",
        )
    if _SINH.get(hanh_cuc) == hanh_menh:
        return (
            f"Cục sinh Mệnh ({hanh_cuc} → {hanh_menh})",
            f"Môi trường Cục ({hanh_cuc}) nuôi dưỡng {nhan_menh} ({hanh_menh}), vì vậy đi đúng bối cảnh thường dễ gặp lực đẩy hơn tự xoay xở một mình.",
        )
    if _SINH.get(hanh_menh) == hanh_cuc:
        return (
            f"Mệnh sinh Cục ({hanh_menh} → {hanh_cuc})",
            f"Bạn thuộc kiểu bỏ công trước rồi mới gặt sau ({hanh_menh} sinh {hanh_cuc}), cần giữ ngưỡng nghỉ để tránh dốc hết sức cho mục tiêu mà quên hồi pin.",
        )
    if _KHAC.get(hanh_cuc) == hanh_menh:
        return (
            f"Cục khắc Mệnh ({hanh_cuc} × {hanh_menh})",
            f"Bối cảnh Cục ({hanh_cuc}) hay tạo sức ép lên {nhan_menh} ({hanh_menh}), buộc bạn rèn nội lực và chuẩn bị phương án dự phòng sớm hơn người khác.",
        )
    return (
        f"Mệnh khắc Cục ({hanh_menh} × {hanh_cuc})",
        f"Bạn có xu hướng tự uốn môi trường theo ý mình ({hanh_menh} chế {hanh_cuc}), bền ý chí nhưng nên chọn đúng điểm tựa để đỡ tốn công đi ngược dòng.",
    )


def _chinh_tinh_va_do_sang(
    la_so: dict,
    ma_cung: str,
    o_cung: dict | None,
) -> tuple[list[dict[str, str]], bool]:
    """Lấy danh sách chính tinh (hoặc sao mượn đối diện) kèm độ sáng thật từ `mieu_vuong_ham`."""
    chinh = la_so.get("chinh_tinh_per_palace") or {}
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi = str(fn_to_chi.get(ma_cung) or (o_cung or {}).get("chi") or "").strip().lower()
    chi_vi = vi_chi(chi) if chi else ""
    ma_ds = list(chinh.get(chi) or [])
    muon = False
    if not ma_ds and o_cung and o_cung.get("sao"):
        muon = True
        for ten in o_cung["sao"][:2]:
            ma = _VI_TO_MA_SAO.get(str(ten).strip())
            if ma:
                ma_ds.append(ma)

    out: list[dict[str, str]] = []
    # Khi mượn sao cung đối diện, tra độ sáng tại đúng địa chi nơi sao đóng.
    chi_tra_sang = _DOI_CUNG.get(chi, chi) if muon else chi
    chi_tra_vi = vi_chi(chi_tra_sang) if chi_tra_sang else chi_vi
    for ma_sao in ma_ds[:2]:
        ten_vi = vi_star(ma_sao)
        muc = (level_at(ten_vi, chi_tra_vi) or "").strip().lower() if chi_tra_vi else ""
        nhan, giai = _NHAN_DO_SANG.get(muc, ("", ""))
        out.append({
            "ma": ma_sao,
            "ten": ten_vi,
            "muc": muc,
            "nhan": nhan,
            "giai": giai,
            "chi_vi": chi_tra_vi,
        })
    return out, muon


def _tu_hoa_cung(la_so: dict, ma_cung: str) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for item in la_so.get("tu_hoa") or []:
        if not isinstance(item, dict):
            continue
        if str(item.get("palace_fn") or "").strip() != ma_cung:
            continue
        hoa_key = str(item.get("hoa") or "").strip()
        nhan, nghia = _HOA_LABEL.get(hoa_key, ("", ""))
        if not nhan:
            continue
        sao_vi = vi_star(str(item.get("star") or ""))
        out.append({"hoa": hoa_key, "nhan": nhan, "sao": sao_vi, "nghia": nghia})
    return out


def _tuan_triet_cung(la_so: dict, ma_cung: str, o_cung: dict | None) -> list[str]:
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi = str(fn_to_chi.get(ma_cung) or (o_cung or {}).get("chi") or "").strip().lower()
    if not chi:
        return []
    hits: list[str] = []
    if chi in _lay_tap_chi(la_so.get("tuan_chi")):
        hits.append("Tuần")
    if chi in _lay_tap_chi(la_so.get("triet_chi")):
        hits.append("Triệt")
    return hits


def _hinh_tuong_cho_sao(ds_sao: list[dict[str, str]], muon: bool) -> dict[str, str]:
    """Tạo cặp hình tượng đời sống từ `hinh_tuong_hien_dai.json` (1 hoặc 2 sao đồng cung)."""
    if not ds_sao:
        return {
            "thien_nhien": "Khoảng sân thoáng đón gió đổi hướng theo mùa",
            "hien_dai_thuan": "Không gian linh hoạt dễ tùy biến theo đúng cộng sự và bối cảnh xung quanh",
            "hien_dai_qua_tai": "Bàn làm việc thiếu vách ngăn khiến bạn dễ cuốn theo việc của người khác",
            "cach_cam_lai": "Chốt trước 2 ưu tiên của riêng mình mỗi đầu tuần rồi mới nhận thêm việc mới",
        }
    ht1 = lay_hinh_tuong_sao(ds_sao[0]["ten"]) or {}
    if len(ds_sao) == 1:
        tien_to = "Mượn lực đối diện — " if muon else ""
        return {
            "thien_nhien": f"{tien_to}{ht1.get('tuong_thien_nhien', '')}".strip(" —"),
            "hien_dai_thuan": str(ht1.get("tuong_hien_dai_thuan") or ""),
            "hien_dai_qua_tai": str(ht1.get("tuong_hien_dai_qua_tai") or ""),
            "cach_cam_lai": str(ht1.get("cach_cam_lai") or ""),
        }
    ht2 = lay_hinh_tuong_sao(ds_sao[1]["ten"]) or {}
    tn1, tn2 = str(ht1.get("tuong_thien_nhien") or ""), str(ht2.get("tuong_thien_nhien") or "")
    hd1, hd2 = str(ht1.get("tuong_hien_dai_thuan") or ""), str(ht2.get("tuong_hien_dai_thuan") or "")
    qt1, qt2 = str(ht1.get("tuong_hien_dai_qua_tai") or ""), str(ht2.get("tuong_hien_dai_qua_tai") or "")
    cl1, cl2 = str(ht1.get("cach_cam_lai") or ""), str(ht2.get("cach_cam_lai") or "")
    tien_to = "Mượn cặp đối diện — " if muon else ""
    return {
        "thien_nhien": f"{tien_to}{tn1} đi cùng {_lower_lead(tn2)}".strip(),
        "hien_dai_thuan": f"{hd1}; kết hợp cùng {_lower_lead(hd2)}".strip("; "),
        "hien_dai_qua_tai": f"Khi lệch nhịp dễ rơi vào cảnh {_lower_lead(qt1)}"
        + (f", lại thêm {_lower_lead(qt2)}" if qt2 else ""),
        "cach_cam_lai": f"{cl1}. Đồng thời {_lower_lead(cl2)}" if cl1 and cl2 else (cl1 or cl2),
    }


def _rut_trich_dan_goc(
    o_cung: dict | None,
    ds_sao: list[dict[str, str]],
    *,
    gender: str | None = None,
    tuoi_mu: int | None = None,
) -> dict[str, Any]:
    """Rút trích dẫn nguồn gốc THẬT (khác `tom_tat`, đã lọc giới/tuổi) cho `TuViBookSourceModal`."""
    from engine.tinh_hoa.lens_0060 import loc_cau_theo_gioi_tuoi_0060

    if o_cung:
        # 1. Ưu tiên trích dẫn trong `dong_dang[].trich` (chỉ gắn la_nguyen_van=True khi thực sự có nguyen_van)
        for d in sorted(o_cung.get("dong_dang") or [], key=lambda x: -len(x.get("phai") or [])):
            for tr in d.get("trich") or []:
                nv_raw = str(tr.get("nguyen_van") or "").strip()
                raw = nv_raw or str(tr.get("loi") or "").strip()
                cleaned = clean_tu_vi_3layer_text(raw, is_source_field=False)
                filtered = loc_cau_theo_gioi_tuoi_0060(cleaned, gender, tuoi_mu)
                if len(filtered) >= 35 and not la_cau_nuoc_doi(filtered):
                    nguon = clean_tu_vi_3layer_text(str(tr.get("nguon") or "Tư liệu cổ truyền"), is_source_field=True)
                    return {
                        "trich": filtered,
                        "nguon": nguon or "Tư liệu cổ truyền",
                        "la_nguyen_van": bool(nv_raw),
                    }

        # 2. Tiếp theo lấy `nguyen_van` hoặc `loi` đầy đủ từ `cau[]` (trung thực la_nguyen_van theo đúng field lấy ra)
        for c in o_cung.get("cau") or []:
            if c.get("benh_nang") or c.get("chua_chac"):
                continue
            for field in ("nguyen_van", "loi"):
                raw = str(c.get(field) or "").strip()
                cleaned = clean_tu_vi_3layer_text(raw, is_source_field=False)
                filtered = loc_cau_theo_gioi_tuoi_0060(cleaned, gender, tuoi_mu)
                if len(filtered) >= 40 and not la_cau_nuoc_doi(filtered):
                    ng_raw = c.get("nguon")
                    if isinstance(ng_raw, list):
                        nguon = " · ".join(
                            clean_tu_vi_3layer_text(str(x), is_source_field=True)
                            for x in ng_raw[:2] if str(x).strip()
                        )
                    else:
                        nguon = clean_tu_vi_3layer_text(str(ng_raw or ""), is_source_field=True)
                    return {
                        "trich": filtered,
                        "nguon": nguon or "Tư liệu Tử Vi đối chiếu",
                        "la_nguyen_van": field == "nguyen_van",
                    }

    # 3. Dự phòng trung thực từ bản đồ sao gốc `goc_khi.json` (không bịa trích dẫn)
    goc = bang_goc_khi()
    for s in ds_sao[:1]:
        hit = goc.get(s["ma"])
        if hit and hit.get("nghia"):
            nghia = clean_tu_vi_3layer_text(str(hit["nghia"]), is_source_field=False)
            nghia = re.sub(r",?\s*thuộc\s+về\s+phái\s+(?:nữ|nam)\b", "", nghia, flags=re.I).strip(" ,;")
            if nghia:
                trang = hit.get("trang", "?")
                return {
                    "trich": f"{s['ten']} — {_lower_lead(nghia)}",
                    "nguon": f"Toàn Thư quyển 1, tr. {trang}",
                    "la_nguyen_van": False,
                }

    return {
        "trich": "Mảng này hiện dựa trên vị trí cung và sự phối hợp các sao chính trên lá số.",
        "nguon": "Khung 12 cung Tử Vi",
        "la_nguyen_van": False,
    }


def _diem_roi_dinh_mui_2027(
    la_so: dict,
    cung_chinh: str,
    cung_phu: str | None,
    ds_sao: list[dict[str, str]],
    dai_van_info: dict | None,
    *,
    la_tre_em: bool,
) -> str:
    """Tính điểm rơi cụ thể `Đại vận 10 năm × Lưu niên Đinh Mùi 2027` (`TU_HOA_TABLE["Đinh"]`)."""
    dinh_hoa = TU_HOA_TABLE["Đinh"]  # Lộc: Thái Âm, Quyền: Thiên Đồng, Khoa: Thiên Cơ, Kỵ: Cự Môn
    ten_sao_cung = {s["ten"] for s in ds_sao}
    cham: list[str] = []
    for hoa_k, star_vi in dinh_hoa.items():
        if star_vi in ten_sao_cung:
            cham.append(f"{star_vi} gặp Lưu Hóa {hoa_k} 2027 ({_DINH_MUI_HOA_Y[hoa_k]})")

    chu_de = _chu_de_cung(cung_chinh, la_tre_em)
    dv_txt = ""
    if dai_van_info and dai_van_info.get("khoang_tuoi") and dai_van_info.get("cung_ten"):
        dv_txt = f"đại vận {dai_van_info['khoang_tuoi']} ({dai_van_info['cung_ten']})"
    else:
        dv_txt = "nhịp nền hiện tại"

    if cham:
        return (
            f"Năm Đinh Mùi 2027 giao thẳng với {dv_txt} ngay ở mảng {chu_de}: "
            f"{'; '.join(cham)}."
        )

    # Nếu không chạm trực tiếp chính tinh của thẻ, kiểm tra cung phụ đi kèm trước,
    # rồi mới kiểm trục tam phương tứ chính để tránh mâu thuẫn giữa hai thẻ cùng cung.
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi_to_fn = {str(v).strip().lower(): k for k, v in fn_to_chi.items()}
    chinh_map = la_so.get("chinh_tinh_per_palace") or {}
    vi_tri_dinh: list[str] = []
    muc_tieu = {cung_chinh} | ({cung_phu} if cung_phu else set())
    for chi_k, stars in chinh_map.items():
        fn_k = chi_to_fn.get(str(chi_k).strip().lower())
        if not fn_k or fn_k not in muc_tieu:
            continue
        for ma_sao in stars or []:
            sv = vi_star(ma_sao)
            for hoa_k, target_s in dinh_hoa.items():
                if sv == target_s:
                    vi_tri_dinh.append(f"Lưu Hóa {hoa_k} ({sv}) kích hoạt góc {_ten_cung_sach(fn_k)}")
    if vi_tri_dinh:
        return (
            f"Đặt trong {dv_txt}, năm Đinh Mùi 2027 có {', '.join(vi_tri_dinh[:2])}, "
            f"kéo theo bước rẽ rõ ở mảng {chu_de}."
        )
    chi_cung = str(fn_to_chi.get(cung_chinh) or "").strip().lower()
    if chi_cung in _CHI_ORDER:
        idx = _CHI_ORDER[chi_cung]
        tam_phuong_idxs = {(idx + 4) % 12, (idx + 6) % 12, (idx + 8) % 12}
        chieu_hits: list[str] = []
        for chi_k, stars in chinh_map.items():
            ck = str(chi_k).strip().lower()
            if ck not in _CHI_ORDER or _CHI_ORDER[ck] not in tam_phuong_idxs:
                continue
            fn_k = chi_to_fn.get(ck)
            if not fn_k:
                continue
            for ma_sao in stars or []:
                sv = vi_star(ma_sao)
                for hoa_k, target_s in dinh_hoa.items():
                    if sv == target_s:
                        chieu_hits.append(f"Lưu Hóa {hoa_k} ({sv}) tại {_ten_cung_sach(fn_k)}")
        if chieu_hits:
            if la_tre_em:
                return (
                    f"Trong {dv_txt}, năm Đinh Mùi 2027 tác động nhẹ từ trục chiếu "
                    f"({', '.join(chieu_hits[:2])}) sang mảng {chu_de}: "
                    "ưu tiên nếp sinh hoạt đều và học hỏi qua trải nghiệm vừa sức."
                )
            return (
                f"Trong {dv_txt}, năm Đinh Mùi 2027 không đóng trực tiếp tại chính tinh mảng {chu_de} "
                f"nhưng chiếu lực qua {', '.join(chieu_hits[:2])} — nên giữ nền vững và rà kỹ đầu việc liên quan."
            )
    if la_tre_em:
        return (
            f"Trong {dv_txt}, năm Đinh Mùi 2027 giữ nhịp nhẹ nhàng ở mảng {chu_de}: "
            "ưu tiên nếp sinh hoạt đều và học hỏi thông qua trải nghiệm vừa sức."
        )
    # Tìm đúng các cung trên lá số này đang đón Lưu Hóa Lộc / Lưu Hóa Kỵ Đinh Mùi 2027 (không nói chung chung)
    diem_nong_2027: list[str] = []
    for hoa_k in ("Lộc", "Kỵ"):
        target_s = dinh_hoa[hoa_k]
        for chi_k, stars in chinh_map.items():
            ck = str(chi_k).strip().lower()
            fn_k = chi_to_fn.get(ck)
            if not fn_k:
                continue
            if any(vi_star(ma_sao) == target_s for ma_sao in (stars or [])):
                diem_nong_2027.append(f"{_ten_cung_sach(fn_k)} (Lưu Hóa {hoa_k} — {target_s})")
                break
    if diem_nong_2027:
        luong_goc = "đúng hai góc đó" if len(diem_nong_2027) == 2 else "đúng góc đó"
        return (
            f"Trong {dv_txt}, năm Đinh Mùi 2027 không kích nổ trực tiếp chính tinh của mảng {chu_de} "
            f"— điểm nhấn của năm nay nằm ở {' và '.join(diem_nong_2027)}, nên giữ nền vững và dồn lực xử lý gọn {luong_goc}."
        )
    return (
        f"Trong {dv_txt}, năm Đinh Mùi 2027 không kích nổ trực tiếp chính tinh của mảng {chu_de} "
        "— thích hợp củng cố nền tảng và tập trung xử lý gọn việc ở cung đang có Hóa năm (Thái Âm, Thiên Đồng, Thiên Cơ, Cự Môn)."
    )


def dung_luan_sau_0069(
    la_so: dict,
    cung_chinh: str,
    cung_phu: str | None,
    o_cung: dict | None,
    dai_van_info: dict | None,
    *,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    la_tre_em: bool = False,
) -> dict[str, Any]:
    """Sinh khối `luan_sau_0069` tất định, bám dữ kiện lá số thật cho 1 thẻ trong `bon_the`."""
    ds_sao, muon = _chinh_tinh_va_do_sang(la_so, cung_chinh, o_cung)
    tu_hoa = _tu_hoa_cung(la_so, cung_chinh)
    tuan_triet = _tuan_triet_cung(la_so, cung_chinh, o_cung)
    mc_badge, mc_giai = _ngu_hanh_menh_cuc(la_so)

    # 1. Badge nền tảng lá số ngắn gọn, chứng minh đọc đúng lá số thật
    parts: list[str] = []
    if ds_sao:
        sao_txt = " · ".join(
            f"{s['ten']} ({s['nhan']})" if s["nhan"] else s["ten"]
            for s in ds_sao
        )
        parts.append(f"Mượn {sao_txt}" if muon else sao_txt)
    else:
        parts.append(f"Góc {_ten_cung_sach(cung_chinh)} mở linh hoạt")
    for h in tu_hoa[:2]:
        parts.append(f"{h['nhan']}")
    if tuan_triet:
        parts.append("/".join(tuan_triet))
    if cung_chinh == "menh" and mc_badge:
        parts.append(mc_badge)
    nen_tang_la_so = " · ".join(parts)

    # 2. Hình tượng đời sống hiện đại (tái sử dụng `hinh_tuong_hien_dai.json`)
    hinh_tuong = _hinh_tuong_cho_sao(ds_sao, muon)

    # 3. Mạch nhân quả 3 mắt xích (KHÔNG nước đôi)
    chu_de = _chu_de_cung(cung_chinh, la_tre_em)
    if ds_sao:
        s0 = ds_sao[0]
        cum_sao = " đi cùng ".join(s["ten"] for s in ds_sao)
        if muon:
            goc_khi = (
                f"Mảng {chu_de} không có chính tinh đóng sẵn nên hút lực từ đối diện ({cum_sao}"
                + (f", tại {s0['chi_vi']} ở thế {s0['nhan']}" if s0["nhan"] and s0["chi_vi"] else "")
                + ")."
            )
        else:
            goc_khi = (
                f"{cum_sao} đóng tại {s0['chi_vi'] or _ten_cung_sach(cung_chinh)}"
                + (f" ở mức {s0['nhan']} — {s0['giai']}." if s0["nhan"] else ".")
            )
    else:
        goc_khi = f"Mảng {chu_de} không có chính tinh tọa thủ, vận hành tùy theo bối cảnh sống và người đi cùng."
    if cung_chinh == "menh" and mc_giai:
        goc_khi = f"{goc_khi} {mc_giai}"
    if tu_hoa:
        h0 = tu_hoa[0]
        goc_khi = f"{goc_khi} Riêng {h0['sao']} mang {h0['nhan']}, khiến mảng này {h0['nghia']}."

    # Mắt xích 2: Phản xạ hành xử cụ thể theo độ sáng thật (miếu/vượng vs đắc/bình vs hãm — không lặp quá tải)
    muc_chinh = ds_sao[0]["muc"] if ds_sao else "bình"
    hd_thuan = _lower_lead(hinh_tuong["hien_dai_thuan"]) if hinh_tuong.get("hien_dai_thuan") else "làm chủ mạch việc"
    hd_qua_tai = _lower_lead(hinh_tuong["hien_dai_qua_tai"]) if hinh_tuong.get("hien_dai_qua_tai") else "ôm nhiều việc cùng lúc"
    if muc_chinh in ("miếu", "vượng"):
        phan_xa = (
            f"Trong {chu_de}, phản xạ tự nhiên của bạn là bật nhanh và muốn cầm chủ động: "
            f"lúc vào đúng guồng mang dáng dấp {hd_thuan}."
        )
    elif muc_chinh in ("hãm", "lạc"):
        phan_xa = (
            f"Do chính tinh ở thế cần rèn, khi áp lực tại {chu_de} tăng cao bạn dễ tự đặt chuẩn gắt, "
            "gồng sức đi trước hoặc phản ứng vội trước khi kiểm chứng đủ dữ kiện."
        )
    else:
        phan_xa = (
            f"Ở {chu_de}, nhịp hành xử của bạn theo kiểu bền bỉ và nhìn bối cảnh: "
            f"có quy tắc rõ thì chạy rất chắc theo nét {hd_thuan}."
        )
    if tuan_triet:
        tt_txt = "/".join(tuan_triet)
        phan_xa = (
            f"{phan_xa} Có {tt_txt} tác động nên chặng khởi đầu thường chậm nhịp hoặc đòi hỏi đổi cách làm một lần trước khi thông."
        )

    # Mắt xích 3: Điểm vấp & cách chuyển hóa hành động ngay
    cach = _lower_lead(hinh_tuong.get("cach_cam_lai") or "đi chậm từng bước, đặt rõ tiêu chí rồi mới mở rộng")
    diem_vap = (
        f"Chỗ dễ vấp nhất là {hd_qua_tai}. "
        f"Hướng chuyển hóa: {cach}."
    )
    if la_tre_em:
        diem_vap = (
            "Chỗ dễ mệt nhất là bị ép theo nhịp quá nhanh hoặc thiếu giờ nghỉ. "
            f"Gợi ý nuôi dưỡng: {cach}."
        )
    elif isinstance(tuoi_mu, int) and tuoi_mu >= 56:
        diem_vap = (
            f"Chỗ cần giữ sức nhất là tránh gồng lâu khi {hd_qua_tai}. "
            f"Nhịp giữ bền: {cach}."
        )

    # 4. Điểm rơi 2027 & trích dẫn gốc thật
    diem_roi = _diem_roi_dinh_mui_2027(
        la_so, cung_chinh, cung_phu, ds_sao, dai_van_info, la_tre_em=la_tre_em
    )
    trich_dan_goc = _rut_trich_dan_goc(o_cung, ds_sao, gender=gender, tuoi_mu=tuoi_mu)

    return {
        "nen_tang_la_so": clean_tu_vi_3layer_text(nen_tang_la_so, is_source_field=False),
        "hinh_tuong_doi_song": {
            k: clean_tu_vi_3layer_text(str(v), is_source_field=False)
            for k, v in hinh_tuong.items()
        },
        "mach_nhan_qua": {
            "goc_khi": clean_tu_vi_3layer_text(goc_khi, is_source_field=False),
            "phan_xa": clean_tu_vi_3layer_text(phan_xa, is_source_field=False),
            "diem_vap_va_chuyen_hoa": clean_tu_vi_3layer_text(diem_vap, is_source_field=False),
        },
        "diem_roi_2027": clean_tu_vi_3layer_text(diem_roi, is_source_field=False),
        "trich_dan_goc": trich_dan_goc,
    }
