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
import unicodedata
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
    "Quyền": "thúc nhu cầu cầm lái, chủ động đặt lại cách làm",
    "Khoa": "hỗ trợ việc học hỏi, tháo rối bằng lý lẽ rõ ràng và chọn cố vấn",
    "Kỵ": "đòi hỏi kiểm chứng kỹ lời nói, cam kết và kỳ vọng ngầm trước khi chốt",
}

_DINH_MUI_HOA_Y_TRE_EM: dict[str, str] = {
    "Lộc": "mở thêm niềm vui học hỏi và hứng thú khi giữ nếp sinh hoạt đều",
    "Quyền": "khuyến khích bé chủ động hơn, tự sắp xếp việc học và góc chơi của mình",
    "Khoa": "hỗ trợ tiếp thu kiến thức, hỏi đáp rõ ràng cùng thầy cô và gia đình",
    "Kỵ": "nhắc gia đình và bé trao đổi chậm rãi, kiểm tra lại điều chưa rõ trong học tập hay bạn bè",
}

_HOA_PRIO: dict[str, int] = {"Lộc": 0, "Kỵ": 1, "Quyền": 2, "Khoa": 3}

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
    "dien_trach": "nề nếp sinh hoạt ở nhà và gia đình",
    "quan_loc": "việc học, khám phá và nếp tự lập",
    "no_boc": "bạn bè cùng lớp và nhóm chơi chung",
    "tai_bach": "thói quen giữ gìn đồ dùng và tiết kiệm nhỏ",
    "tu_tuc": "đam mê sáng tạo và dự án học tập",
    "phu_the": "tình bạn và cách hòa hợp với người xung quanh",
}

_HINH_TUONG_THUAN_TRE_EM: dict[str, str] = {
    "Tử Vi": "Người đội trưởng nhỏ biết lắng nghe và chia việc công bằng cho cả nhóm",
    "Vũ Khúc": "Sổ ghi chép ngăn nắp từng dòng, làm việc gọn và giữ nếp đều",
    "Thái Âm": "Kính lúp tinh tế, nhận ra chi tiết nhỏ người khác bỏ sót và hay quan tâm mọi người",
    "Tham Lang": "Ăng-ten nhạy bén với nhiều sở thích mới, dễ hòa nhập nhiều nhóm bạn và câu lạc bộ",
    "Cự Môn": "Người đặt câu hỏi sắc sảo, nhận ra nhanh chi tiết chưa hợp lý trước khi làm tiếp",
    "Thiên Tướng": "Người giữ công bằng cho cả nhóm và hay đỡ nhịp giúp bạn bè xung quanh",
    "Thiên Lương": "Người anh chị chu đáo, hay quan tâm và nhìn trước điều dễ vướng khi cùng làm nhóm",
    "Phá Quân": "Bạn nhỏ giàu ý tưởng mới, thích thử cách làm gọn và sáng tạo hơn",
}

_HINH_TUONG_QUA_TAI_TRE_EM: dict[str, str] = {
    "Thiên Tướng": "Người đứng giữ cửa nhận hộ việc của nhiều nhóm bạn rồi quên mất phần việc của mình",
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


def _upper_lead(s: str) -> str:
    """Viết hoa chữ cái đầu câu tiếng Việt."""
    if not s:
        return ""
    return s[0].upper() + s[1:] if s[0].islower() else s


_DAU_BA_CHAM_RE = re.compile(r"\s*(?:\[\s*(?:…|\.{3,})\s*\]|…|\.{3,})\s*")
_VV_BA_CHAM_RE = re.compile(r"(?<!\w)(v\.v)\.?(?:\s*(?:…|\.{3,}))+[ \t]*", re.IGNORECASE)
_NGUON_HIEN_DAI_RE = re.compile(
    r"(?:tổng\s+hợp|thực\s+hành|cách\s+cục\s+cổ\s+truyền|tư\s+liệu|"
    r"hiện\s+đại|bôn\s+ba|nguyệt\s+đồ|huy\s+tuấn|"
    r"tu[-_]?vi[-_]?bon[-_]ba|nguyet[-_]?do|huy[-_]?tuan|"
    r"(?<![a-zA-Z0-9])tiktok(?![a-zA-Z0-9])|youtube|facebook|wikipedia|"
    r"tan[-_]?bien|tân\s+biên|lê\s+văn\s+sửu|vũ\s+tài\s+lục|"
    r"chưa\s+soát\s+chữ\s+hán|khung\s+12\s+cung\s+tử\s+vi|"
    r"hệ\s+phái|hệ\s+quy\s+chiếu|đối\s+chiếu)",
    re.IGNORECASE,
)
_NGUON_CO_DIEN_ALLOW_RE = re.compile(
    r"(?:tử\s+vi\s+đẩu\s+số\s+toàn\s+thư|đẩu\s+số\s+toàn\s+thư|"
    r"\btoàn\s+thư\b|\btử\s+vi\s+phú\b|\bcốt\s+tủy\s+phú\b|"
    r"\bthái\s+vi\s+phú\b|\bđẩu\s+số\s+chính\s+nghĩa\b)",
    re.IGNORECASE,
)
_PUNCT_SO_SANH_RE = re.compile(r"[^\w\s]+", re.UNICODE)


def _don_dau_cau_sau_khu(s: str) -> str:
    """Chặn tổ hợp dấu câu xấu sau khi khử dấu lửng ('; ;', '; .', ':.', ', .')."""
    out = re.sub(r"[ \t]{2,}", " ", s)
    out = re.sub(r";\s*;", ";", out)
    out = re.sub(r";\s*\.", ".", out)
    out = re.sub(r":\s*\.", ":", out)
    out = re.sub(r",\s*\.", ".", out)
    return out.strip()


def co_dau_ba_cham(text: str) -> bool:
    """Kiểm tra chuỗi có chứa dấu lửng biên tập ('…', '[…]', '[...]', '...') hay không."""
    return bool(text and _DAU_BA_CHAM_RE.search(text))


def lam_sach_dau_ba_cham(text: str) -> str:
    """Khử dấu lửng biên tập đầu/giữa/cuối câu mà vẫn giữ mạch ngữ pháp, tuyến tính O(n)."""
    s = (text or "").strip()
    if not s or not _DAU_BA_CHAM_RE.search(s):
        return _don_dau_cau_sau_khu(s) if s else s

    def _vv_repl(m: re.Match[str]) -> str:
        tail = m.string[m.end() :]
        if not tail:
            return f"{m.group(1)}."
        ch0 = tail[0]
        if ch0 in "”’)" or (ch0 in '"\'' and (len(tail) == 1 or tail[1].isspace() or tail[1] in ",;:!?.)")):
            return f"{m.group(1)}."
        if ch0 in ",;:!?":
            return f"{m.group(1)}."
        if ch0.isupper() or ch0 in '"\'“‘(':
            return f"{m.group(1)}. "
        return f"{m.group(1)}., "

    s = _VV_BA_CHAM_RE.sub(_vv_repl, s)
    if not _DAU_BA_CHAM_RE.search(s):
        return _don_dau_cau_sau_khu(s)

    parts = _DAU_BA_CHAM_RE.split(s)
    had_leading = not parts[0].strip()
    out = ""
    for part in parts:
        seg = part.strip()
        if not seg:
            continue
        if not out:
            out = _upper_lead(seg) if had_leading else seg
            continue
        prev_ch = out[-1]
        if prev_ch in ".!?":
            out = f"{out} {_upper_lead(seg)}"
        elif prev_ch in ",;:":
            out = f"{out} {seg}"
        else:
            lead = seg.lstrip('"\'“‘(')[:1]
            out = f"{out}. {seg}" if (lead and lead.isupper()) else f"{out}; {seg}"
    return _don_dau_cau_sau_khu(out)


def _chuan_so_sanh(text: str) -> str:
    s = unicodedata.normalize("NFC", text or "").lower()
    s = _PUNCT_SO_SANH_RE.sub(" ", s)
    return re.sub(r"\s+", " ", s).strip()


def _trung_tom_tat(cand: str, tom_tat_da_hien: list[str] | None) -> bool:
    if not cand or not tom_tat_da_hien:
        return False
    nc = _chuan_so_sanh(cand)
    if not nc:
        return False
    sc = set(nc.split())
    for tt in tom_tat_da_hien:
        nt = _chuan_so_sanh(tt)
        if not nt:
            continue
        if nc == nt or (len(nc) >= 25 and nc in nt) or (len(nt) >= 25 and nt in nc):
            return True
        st = set(nt.split())
        denom = min(len(sc), len(st))
        if denom >= 6 and (len(sc & st) / denom) >= 0.72:
            return True
    return False


def _la_nguon_co_dien(nguon_raw: str, nguon_sach: str, item: dict) -> bool:
    """ALLOWLIST mặc định False: chỉ gắn `la_nguyen_van=True` cho cổ thư đã xác thực."""
    if item.get("la_loi_sach") is False:
        return False
    raw_s = (nguon_raw or "").strip()
    sach_s = (nguon_sach or "").strip()
    if not raw_s or not sach_s:
        return False
    if _NGUON_HIEN_DAI_RE.search(raw_s) or _NGUON_HIEN_DAI_RE.search(sach_s):
        return False
    return bool(_NGUON_CO_DIEN_ALLOW_RE.search(raw_s) and _NGUON_CO_DIEN_ALLOW_RE.search(sach_s))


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
    ma_ds = [m for m in (chinh.get(chi) or []) if isinstance(m, str) and m.strip()]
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
        if not isinstance(ma_sao, str) or not ma_sao.strip():
            continue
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


def _lay_hinh_tuong_cho_lua_tuoi(ten_sao: str, la_tre_em: bool) -> dict[str, Any]:
    ht = dict(lay_hinh_tuong_sao(ten_sao) or {})
    if la_tre_em:
        if ten_sao in _HINH_TUONG_THUAN_TRE_EM:
            ht["tuong_hien_dai_thuan"] = _HINH_TUONG_THUAN_TRE_EM[ten_sao]
        if ten_sao in _HINH_TUONG_QUA_TAI_TRE_EM:
            ht["tuong_hien_dai_qua_tai"] = _HINH_TUONG_QUA_TAI_TRE_EM[ten_sao]
    return ht


def _hinh_tuong_cho_sao(
    ds_sao: list[dict[str, str]],
    muon: bool,
    *,
    la_tre_em: bool = False,
) -> dict[str, str]:
    """Tạo cặp hình tượng đời sống từ `hinh_tuong_hien_dai.json` (1 hoặc 2 sao đồng cung)."""
    if not ds_sao:
        if la_tre_em:
            return {
                "thien_nhien": "Khoảng sân thoáng đón gió đổi hướng theo mùa",
                "hien_dai_thuan": "Không gian linh hoạt dễ tùy biến theo lớp học và nhóm bạn xung quanh",
                "hien_dai_qua_tai": "Góc học tập thiếu gọn gàng khiến bé dễ cuốn theo việc của người khác",
                "cach_cam_lai": "Chọn trước 2 việc học hoặc chơi chính mỗi đầu tuần rồi mới nhận thêm việc mới",
            }
        return {
            "thien_nhien": "Khoảng sân thoáng đón gió đổi hướng theo mùa",
            "hien_dai_thuan": "Không gian linh hoạt dễ tùy biến theo đúng cộng sự và bối cảnh xung quanh",
            "hien_dai_qua_tai": "Bàn làm việc thiếu vách ngăn khiến bạn dễ cuốn theo việc của người khác",
            "cach_cam_lai": "Chốt trước 2 ưu tiên của riêng mình mỗi đầu tuần rồi mới nhận thêm việc mới",
        }
    ht1 = _lay_hinh_tuong_cho_lua_tuoi(ds_sao[0]["ten"], la_tre_em)
    if len(ds_sao) == 1:
        tien_to = "Mượn lực đối diện — " if muon else ""
        return {
            "thien_nhien": f"{tien_to}{ht1.get('tuong_thien_nhien', '')}".strip(" —"),
            "hien_dai_thuan": str(ht1.get("tuong_hien_dai_thuan") or ""),
            "hien_dai_qua_tai": str(ht1.get("tuong_hien_dai_qua_tai") or ""),
            "cach_cam_lai": str(ht1.get("cach_cam_lai") or ""),
        }
    ht2 = _lay_hinh_tuong_cho_lua_tuoi(ds_sao[1]["ten"], la_tre_em)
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


def _format_nguon_trich(ng_raw: Any) -> tuple[str, str]:
    if isinstance(ng_raw, list):
        raw_parts = [str(x).strip() for x in ng_raw if str(x).strip()]
        raw_str = " · ".join(raw_parts[:2])
        clean_str = " · ".join(
            clean_tu_vi_3layer_text(x, is_source_field=True)
            for x in raw_parts[:2]
        ).strip(" ·")
        return raw_str, clean_str
    raw_str = str(ng_raw or "").strip()
    clean_str = clean_tu_vi_3layer_text(raw_str, is_source_field=True) if raw_str else ""
    return raw_str, clean_str


def _rut_trich_dan_goc(
    o_cung: dict | None,
    ds_sao: list[dict[str, str]],
    *,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
    tom_tat_da_hien: list[str] | None = None,
) -> dict[str, Any]:
    """Rút trích dẫn nguồn gốc THẬT (khác `tom_tat`, sạch dấu `…`, trung thực `la_nguyen_van`)."""
    from engine.tinh_hoa.lens_0060 import loc_cau_theo_gioi_tuoi_0060

    tier1: dict[str, Any] | None = None  # cổ thư, nguyên văn liền mạch, khác tom_tat
    tier2: dict[str, Any] | None = None  # không nguyên văn / nguồn hiện đại, liền mạch, khác tom_tat
    tier3: dict[str, Any] | None = None  # phải khử dấu `…` biên tập, khác tom_tat (luôn la_nguyen_van=False)

    def _xet(
        raw_text: str,
        *,
        la_field_nv: bool,
        min_len: int,
        nguon_raw: str,
        nguon_sach: str,
        item: dict,
        fallback_nguon: str,
    ) -> None:
        nonlocal tier1, tier2, tier3
        cleaned = clean_tu_vi_3layer_text(raw_text, is_source_field=False)
        filtered = loc_cau_theo_gioi_tuoi_0060(cleaned, gender, tuoi_mu, tuoi_duong)
        if not filtered or la_cau_nuoc_doi(filtered):
            return
        co_ellipsis = co_dau_ba_cham(filtered)
        no_ellipsis = lam_sach_dau_ba_cham(filtered) if co_ellipsis else filtered
        if len(no_ellipsis) < min_len or la_cau_nuoc_doi(no_ellipsis):
            return
        if _trung_tom_tat(no_ellipsis, tom_tat_da_hien) or _trung_tom_tat(filtered, tom_tat_da_hien):
            return
        ng_hien_thi = nguon_sach or fallback_nguon
        if la_field_nv and not co_ellipsis and _la_nguon_co_dien(nguon_raw, nguon_sach, item):
            if tier1 is None:
                tier1 = {"trich": no_ellipsis, "nguon": ng_hien_thi, "la_nguyen_van": True}
        elif not co_ellipsis:
            if tier2 is None:
                tier2 = {"trich": no_ellipsis, "nguon": ng_hien_thi, "la_nguyen_van": False}
        elif tier3 is None:
            tier3 = {"trich": no_ellipsis, "nguon": ng_hien_thi, "la_nguyen_van": False}

    if o_cung:
        # 1. Ưu tiên trích dẫn trong `dong_dang[].trich`
        for d in sorted(o_cung.get("dong_dang") or [], key=lambda x: -len(x.get("phai") or [])):
            for tr in d.get("trich") or []:
                ng_raw_str, ng_clean = _format_nguon_trich(tr.get("nguon"))
                nv_raw = str(tr.get("nguyen_van") or "").strip()
                loi_raw = str(tr.get("loi") or "").strip()
                if nv_raw:
                    _xet(
                        nv_raw,
                        la_field_nv=True,
                        min_len=35,
                        nguon_raw=ng_raw_str,
                        nguon_sach=ng_clean,
                        item=tr,
                        fallback_nguon="Tư liệu cổ truyền",
                    )
                if loi_raw:
                    _xet(
                        loi_raw,
                        la_field_nv=False,
                        min_len=35,
                        nguon_raw=ng_raw_str,
                        nguon_sach=ng_clean,
                        item=tr,
                        fallback_nguon="Tư liệu cổ truyền",
                    )
                if tier1 is not None:
                    break
            if tier1 is not None:
                break

        # 2. Tiếp theo lấy từ `cau[]` (bỏ qua chính câu đã hiển thị ở `tom_tat`)
        for c in (o_cung.get("cau") or []) if tier1 is None else ():
            if c.get("benh_nang") or c.get("chua_chac"):
                continue
            loi_raw = str(c.get("loi") or "").strip()
            if loi_raw:
                loi_check = lam_sach_dau_ba_cham(clean_tu_vi_3layer_text(loi_raw, is_source_field=False))
                if _trung_tom_tat(loi_check, tom_tat_da_hien):
                    continue
            ng_raw_str, ng_clean = _format_nguon_trich(c.get("nguon"))
            nv_raw = str(c.get("nguyen_van") or "").strip()
            if nv_raw:
                _xet(
                    nv_raw,
                    la_field_nv=True,
                    min_len=40,
                    nguon_raw=ng_raw_str,
                    nguon_sach=ng_clean,
                    item=c,
                    fallback_nguon="Tư liệu Tử Vi đối chiếu",
                )
            if loi_raw:
                _xet(
                    loi_raw,
                    la_field_nv=False,
                    min_len=40,
                    nguon_raw=ng_raw_str,
                    nguon_sach=ng_clean,
                    item=c,
                    fallback_nguon="Tư liệu Tử Vi đối chiếu",
                )
            if tier1 is not None:
                break

    if tier1 is not None:
        return tier1
    if tier2 is not None:
        return tier2
    if tier3 is not None:
        return tier3

    # 3. Dự phòng trung thực từ bản đồ sao gốc `goc_khi.json` (không bịa trích dẫn, không lặp tom_tat)
    goc = bang_goc_khi()
    for s in ds_sao[:1]:
        hit = goc.get(s["ma"])
        if hit and hit.get("nghia"):
            nghia = lam_sach_dau_ba_cham(clean_tu_vi_3layer_text(str(hit["nghia"]), is_source_field=False))
            nghia = re.sub(r",?\s*thuộc\s+về\s+phái\s+(?:nữ|nam)\b", "", nghia, flags=re.I).strip(" ,;")
            if nghia:
                cand_goc = f"{s['ten']} — {_lower_lead(nghia)}"
                if not _trung_tom_tat(cand_goc, tom_tat_da_hien):
                    trang = hit.get("trang", "?")
                    return {
                        "trich": cand_goc,
                        "nguon": f"Toàn Thư quyển 1, tr. {trang}",
                        "la_nguyen_van": False,
                        "nguon_loai": "ban_do_14_sao",
                    }

    return {
        "trich": "Mảng này hiện dựa trên vị trí cung và sự phối hợp các sao chính trên lá số.",
        "nguon": "Khung 12 cung Tử Vi",
        "la_nguyen_van": False,
    }


def _noi_va(parts: list[str]) -> str:
    if not parts:
        return ""
    if len(parts) == 1:
        return parts[0]
    if len(parts) == 2:
        return f"{parts[0]} và {parts[1]}"
    return f"{', '.join(parts[:-1])} và {parts[-1]}"


def _gom_hits_theo_cung(hits: list[tuple[str, str, str]], *, kieu: str) -> list[str]:
    """Gộp nhiều sao Lưu Hóa đồng cung thành 1 cụm tên cung, tránh lặp tên cung."""
    theo_cung: dict[str, list[tuple[str, str]]] = {}
    for fn_k, hoa_k, sv in hits:
        ds = theo_cung.setdefault(fn_k, [])
        if (hoa_k, sv) not in ds:
            ds.append((hoa_k, sv))
    out: list[str] = []
    for fn_k, ds in theo_cung.items():
        ten_cung = _ten_cung_sach(fn_k)
        if kieu == "tai":
            if len(ds) == 1:
                h, s = ds[0]
                out.append(f"Lưu Hóa {h} ({s}) tại {ten_cung}")
            else:
                cum_sao = _noi_va([f"Lưu Hóa {h} ({s})" for h, s in ds])
                out.append(f"{cum_sao} cùng tại {ten_cung}")
        else:
            noi_ngoac = "; ".join(f"Lưu Hóa {h} — {s}" for h, s in ds)
            out.append(f"{ten_cung} ({noi_ngoac})")
    return out


def _diem_roi_dinh_mui_2027(
    la_so: dict,
    cung_chinh: str,
    cung_phu: str | None,
    ds_sao: list[dict[str, str]],
    dai_van_info: dict | None,
    *,
    la_tre_em: bool,
    muon: bool = False,
) -> str:
    """Tính điểm rơi cụ thể `Đại vận 10 năm × Lưu niên Đinh Mùi 2027` (`TU_HOA_TABLE["Đinh"]`)."""
    dinh_hoa = TU_HOA_TABLE["Đinh"]  # Lộc: Thái Âm, Quyền: Thiên Đồng, Khoa: Thiên Cơ, Kỵ: Cự Môn
    hoa_y_map = _DINH_MUI_HOA_Y_TRE_EM if la_tre_em else _DINH_MUI_HOA_Y
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi_to_fn = {str(v).strip().lower(): k for k, v in fn_to_chi.items()}
    chinh_map = la_so.get("chinh_tinh_per_palace") or {}
    chi_cung = str(fn_to_chi.get(cung_chinh) or "").strip().lower()

    ten_sao_cung = {s["ten"] for s in ds_sao if isinstance(s.get("ten"), str) and s["ten"]}
    if not muon and chi_cung in chinh_map:
        for ma_sao in chinh_map.get(chi_cung) or []:
            if isinstance(ma_sao, str) and ma_sao.strip():
                ten_sao_cung.add(vi_star(ma_sao))

    cham: list[str] = []
    for hoa_k in ("Lộc", "Kỵ", "Quyền", "Khoa"):
        star_vi = dinh_hoa[hoa_k]
        if star_vi in ten_sao_cung:
            cham.append(f"{star_vi} gặp Lưu Hóa {hoa_k} 2027 ({hoa_y_map[hoa_k]})")

    chu_de = _chu_de_cung(cung_chinh, la_tre_em).strip()
    mang_txt = f"mảng {chu_de}" if chu_de else "mảng đang xem"
    if dai_van_info and dai_van_info.get("khoang_tuoi") and dai_van_info.get("cung_ten"):
        dv_txt = f"đại vận {dai_van_info['khoang_tuoi']} ({dai_van_info['cung_ten']})"
    else:
        dv_txt = "nhịp nền hiện tại"

    if cham:
        if la_tre_em:
            kieu_cham = "góp nhịp qua sao mượn từ đối cung" if muon else "góp nhịp trực tiếp"
            return (
                f"Năm Đinh Mùi 2027 {kieu_cham} trong {dv_txt} ở {mang_txt}: "
                f"{'; '.join(cham)}."
            )
        kieu_cham = "tác động qua sao mượn từ đối cung" if muon else "tác động trực tiếp"
        return (
            f"Năm Đinh Mùi 2027 {kieu_cham} trong {dv_txt} ở {mang_txt}: "
            f"{'; '.join(cham)}."
        )

    # Không tác động trực tiếp vào chính tinh của `cung_chinh`:
    # mọi nhánh bên dưới đều nêu nhất quán điểm đó để không mâu thuẫn giữa 2 thẻ cùng `cung_goc`.
    tam_phuong_hits_raw: list[tuple[int, int, int, str, str, str]] = []
    if chi_cung in _CHI_ORDER:
        idx = _CHI_ORDER[chi_cung]
        doi_idx = (idx + 6) % 12
        tam_phuong_idxs = {(idx + 4) % 12, doi_idx, (idx + 8) % 12}
        for chi_k, stars in chinh_map.items():
            ck = str(chi_k).strip().lower()
            if ck not in _CHI_ORDER or _CHI_ORDER[ck] not in tam_phuong_idxs:
                continue
            fn_k = chi_to_fn.get(ck)
            if not fn_k:
                continue
            chi_ord = _CHI_ORDER[ck]
            is_doi = 0 if chi_ord == doi_idx else 1
            for ma_sao in stars or []:
                if not isinstance(ma_sao, str) or not ma_sao.strip():
                    continue
                sv = vi_star(ma_sao)
                for hoa_k, target_s in dinh_hoa.items():
                    if sv == target_s:
                        tam_phuong_hits_raw.append((is_doi, _HOA_PRIO.get(hoa_k, 9), chi_ord, fn_k, hoa_k, sv))
    tam_phuong_hits_raw.sort()
    chieu_hits_all = [(fn_k, hoa_k, sv) for _, _, _, fn_k, hoa_k, sv in tam_phuong_hits_raw]

    vi_tri_raw: list[tuple[int, str, str, str]] = []
    if cung_phu and cung_phu != cung_chinh:
        for chi_k, stars in chinh_map.items():
            fn_k = chi_to_fn.get(str(chi_k).strip().lower())
            if fn_k != cung_phu:
                continue
            for ma_sao in stars or []:
                if not isinstance(ma_sao, str) or not ma_sao.strip():
                    continue
                sv = vi_star(ma_sao)
                for hoa_k, target_s in dinh_hoa.items():
                    if sv == target_s:
                        vi_tri_raw.append((_HOA_PRIO.get(hoa_k, 9), fn_k, hoa_k, sv))
    vi_tri_raw.sort()
    vi_tri_hits = [(fn_k, hoa_k, sv) for _, fn_k, hoa_k, sv in vi_tri_raw[:2]]

    if vi_tri_hits:
        vi_tri_txt = _noi_va(_gom_hits_theo_cung(vi_tri_hits, kieu="tai"))
        chieu_other = [h for h in chieu_hits_all if h[0] != cung_phu][:2]
        chieu_phu_txt = _noi_va(_gom_hits_theo_cung(chieu_other, kieu="tai")) if chieu_other else ""
        if la_tre_em:
            them_chieu = f" và trục chiếu ({chieu_phu_txt})" if chieu_phu_txt else ""
            return (
                f"Đặt trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh {mang_txt}, "
                f"nhưng góp nhịp nhẹ qua cung liên đới ({vi_tri_txt}){them_chieu}: "
                "ưu tiên nếp sinh hoạt đều và học hỏi qua trải nghiệm vừa sức."
            )
        them_chieu = f"; đồng thời chiếu lực qua {chieu_phu_txt}" if chieu_phu_txt else ""
        return (
            f"Đặt trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh {mang_txt}, "
            f"nhưng tác động ở cung liên đới: {vi_tri_txt}{them_chieu} — nên giữ nền vững và rà kỹ đầu việc liên quan."
        )

    if chieu_hits_all:
        chieu_txt = _noi_va(_gom_hits_theo_cung(chieu_hits_all[:2], kieu="tai"))
        if la_tre_em:
            return (
                f"Trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh {mang_txt}, "
                f"chỉ góp nhịp nhẹ từ trục chiếu ({chieu_txt}): "
                "ưu tiên nếp sinh hoạt đều và học hỏi qua trải nghiệm vừa sức."
            )
        return (
            f"Trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh {mang_txt}, "
            f"nhưng chiếu lực qua {chieu_txt} — nên giữ nền vững và rà kỹ đầu việc liên quan."
        )

    if la_tre_em:
        return (
            f"Trong {dv_txt}, năm Đinh Mùi 2027 giữ nhịp nhẹ nhàng ở {mang_txt}: "
            "ưu tiên nếp sinh hoạt đều và học hỏi thông qua trải nghiệm vừa sức."
        )

    # Điểm đủ 4 Lưu Hóa Đinh Mùi 2027 trên toàn lá (ưu tiên Lộc/Kỵ trước, gộp đồng cung không lặp tên cung,
    # kèm Quyền/Khoa khi có để không bỏ sót góc mà thẻ khác cùng cung đang nêu).
    loc_ky_hits: list[tuple[str, str, str]] = []
    quyen_khoa_hits: list[tuple[str, str, str]] = []
    for hoa_k in ("Lộc", "Kỵ", "Quyền", "Khoa"):
        target_s = dinh_hoa[hoa_k]
        for chi_k, stars in chinh_map.items():
            ck = str(chi_k).strip().lower()
            fn_k = chi_to_fn.get(ck)
            if not fn_k:
                continue
            if any(isinstance(ma_sao, str) and ma_sao.strip() and vi_star(ma_sao) == target_s for ma_sao in (stars or [])):
                dest = loc_ky_hits if hoa_k in ("Lộc", "Kỵ") else quyen_khoa_hits
                dest.append((fn_k, hoa_k, target_s))
                break

    if loc_ky_hits or quyen_khoa_hits:
        by_palace: dict[str, list[tuple[str, str]]] = {}
        loc_ky_palaces: list[str] = []
        other_palaces: list[str] = []
        for fn_k, hoa_k, sv in loc_ky_hits:
            if fn_k not in loc_ky_palaces:
                loc_ky_palaces.append(fn_k)
            by_palace.setdefault(fn_k, []).append((hoa_k, sv))
        for fn_k, hoa_k, sv in quyen_khoa_hits:
            if fn_k not in loc_ky_palaces and fn_k not in other_palaces:
                other_palaces.append(fn_k)
            by_palace.setdefault(fn_k, []).append((hoa_k, sv))

        lk_parts = [
            f"{_ten_cung_sach(fn_k)} ({'; '.join(f'Lưu Hóa {h} — {s}' for h, s in by_palace[fn_k])})"
            for fn_k in loc_ky_palaces
        ]
        other_parts = [
            f"{_ten_cung_sach(fn_k)} ({'; '.join(f'Lưu Hóa {h} — {s}' for h, s in by_palace[fn_k])})"
            for fn_k in other_palaces
        ]

        if loc_ky_palaces:
            n_lk_stars = len(loc_ky_hits)
            n_lk_palaces = len(loc_ky_palaces)
            if n_lk_stars == 2 and n_lk_palaces == 2:
                nhan_lk = "hai góc Lưu Hóa Lộc/Kỵ nằm ở" if not quyen_khoa_hits else "hai góc có Lưu Hóa Lộc/Kỵ nằm ở"
            elif n_lk_stars == 2 and n_lk_palaces == 1:
                if len(by_palace[loc_ky_palaces[0]]) > 2:
                    nhan_lk = "các điểm Lưu Hóa năm 2027 (có cả Lộc và Kỵ) cùng hội tại"
                else:
                    nhan_lk = "Lưu Hóa Lộc và Lưu Hóa Kỵ cùng hội tại"
            else:
                hoa_don = loc_ky_hits[0][1]
                nhan_lk = f"góc Lưu Hóa {hoa_don} nằm ở"
            mo_ta = f"trên toàn lá, {nhan_lk} {_noi_va(lk_parts)}"
            if other_parts:
                mo_ta = f"{mo_ta}; ngoài ra năm 2027 còn có {_noi_va(other_parts)}"
        else:
            nhan_khac = "góc đón Lưu Hóa năm 2027 nằm ở" if len(other_parts) == 1 else "các góc đón Lưu Hóa năm 2027 nằm ở"
            mo_ta = f"trên toàn lá, {nhan_khac} {_noi_va(other_parts)}"
        return (
            f"Trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh của {mang_txt}; "
            f"{mo_ta} — nên giữ nền vững và theo dõi gọn các góc liên đới."
        )
    return (
        f"Trong {dv_txt}, năm Đinh Mùi 2027 không tác động trực tiếp vào chính tinh của {mang_txt} "
        "— thích hợp củng cố nền tảng và theo dõi đều nhịp sinh hoạt ở các cung liên quan."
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
    tom_tat_da_hien: list[str] | None = None,
) -> dict[str, Any]:
    """Sinh khối `luan_sau_0069` tất định, bám dữ kiện lá số thật cho 1 thẻ trong `bon_the`."""
    from engine.tinh_hoa.lens_0060 import _la_so_huu_han, _la_tuoi_tre_em_duong

    tuoi_duong = la_so.get("tuoi_duong")
    dv_age_mu = (la_so.get("dai_van_hien_tai") or {}).get("age_mu")
    tuoi_mu_xet = tuoi_mu if tuoi_mu is not None else dv_age_mu
    la_tre_em_hieu_luc = bool(
        la_tre_em
        or _la_tuoi_tre_em_duong(tuoi_duong)
        or (_la_so_huu_han(tuoi_mu_xet) and 0 < tuoi_mu_xet < 18)
    )
    tuoi_mu_loc = (
        17
        if la_tre_em_hieu_luc and (not _la_so_huu_han(tuoi_mu_xet) or tuoi_mu_xet <= 0 or tuoi_mu_xet >= 18)
        else (int(tuoi_mu_xet) if _la_so_huu_han(tuoi_mu_xet) and tuoi_mu_xet > 0 else tuoi_mu)
    )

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
        ten_cung_badge = _ten_cung_sach(cung_chinh).strip()
        parts.append(f"Góc {ten_cung_badge} mở linh hoạt" if ten_cung_badge else "Góc đang xem mở linh hoạt")
    for h in tu_hoa[:2]:
        parts.append(f"{h['nhan']}")
    if tuan_triet:
        parts.append("/".join(tuan_triet))
    if cung_chinh == "menh" and mc_badge:
        parts.append(mc_badge)
    nen_tang_la_so = " · ".join(parts)

    # 2. Hình tượng đời sống hiện đại (tái sử dụng `hinh_tuong_hien_dai.json`)
    hinh_tuong = _hinh_tuong_cho_sao(ds_sao, muon, la_tre_em=la_tre_em_hieu_luc)

    # 3. Mạch nhân quả 3 mắt xích (KHÔNG nước đôi)
    chu_de = _chu_de_cung(cung_chinh, la_tre_em_hieu_luc).strip()
    mang_txt = f"mảng {chu_de}" if chu_de else "mảng đang xem"
    trong_chu_de = f"Trong {chu_de}" if chu_de else "Ở mảng đang xem"
    tai_chu_de = f"tại {chu_de}" if chu_de else "ở mảng đang xem"
    o_chu_de = f"Ở {chu_de}" if chu_de else "Ở mảng đang xem"
    if ds_sao:
        s0 = ds_sao[0]
        cum_sao = " đi cùng ".join(s["ten"] for s in ds_sao)
        if muon:
            goc_khi = (
                f"{_upper_lead(mang_txt)} không có chính tinh đóng sẵn nên hút lực từ đối diện ({cum_sao}"
                + (f", tại {s0['chi_vi']} ở thế {s0['nhan']}" if s0["nhan"] and s0["chi_vi"] else "")
                + ")."
            )
        else:
            vi_tri_sao = s0["chi_vi"] or _ten_cung_sach(cung_chinh).strip() or "cung đang xem"
            goc_khi = (
                f"{cum_sao} đóng tại {vi_tri_sao}"
                + (f" ở mức {s0['nhan']} — {s0['giai']}." if s0["nhan"] else ".")
            )
    else:
        goc_khi = f"{_upper_lead(mang_txt)} không có chính tinh tọa thủ, vận hành tùy theo bối cảnh sống và người đi cùng."
    if cung_chinh == "menh" and mc_giai:
        goc_khi = f"{goc_khi} {mc_giai}"
    if tu_hoa:
        h0 = tu_hoa[0]
        goc_khi = f"{goc_khi} Riêng {h0['sao']} mang {h0['nhan']}, khiến mảng này {h0['nghia']}."

    # Mắt xích 2: Phản xạ hành xử cụ thể theo độ sáng thật (miếu/vượng vs đắc/bình vs hãm — không lặp quá tải)
    muc_chinh = ds_sao[0]["muc"] if ds_sao else "bình"
    hd_thuan = _lower_lead(hinh_tuong["hien_dai_thuan"]) if hinh_tuong.get("hien_dai_thuan") else "làm chủ mạch việc"
    hd_qua_tai = _lower_lead(hinh_tuong["hien_dai_qua_tai"]) if hinh_tuong.get("hien_dai_qua_tai") else "ôm nhiều việc cùng lúc"
    if la_tre_em_hieu_luc:
        if muc_chinh in ("miếu", "vượng"):
            phan_xa = (
                f"{trong_chu_de}, bé thường phản xạ nhanh và thích chủ động thử sức: "
                f"lúc vào đúng hứng mang dáng dấp {hd_thuan}."
            )
        elif muc_chinh in ("hãm", "lạc"):
            phan_xa = (
                f"Ở thế cần rèn thêm, khi {mang_txt} gặp thử thách bé dễ tự đặt chuẩn cao "
                "hoặc vội làm trước khi hỏi kỹ người lớn."
            )
        else:
            phan_xa = (
                f"{o_chu_de}, nhịp sinh hoạt của bé thiên về đều đặn và nhìn gương xung quanh: "
                f"có lịch rõ thì tiến bộ chắc theo nét {hd_thuan}."
            )
    elif muc_chinh in ("miếu", "vượng"):
        phan_xa = (
            f"{trong_chu_de}, phản xạ tự nhiên của bạn là bật nhanh và muốn cầm chủ động: "
            f"lúc vào đúng guồng mang dáng dấp {hd_thuan}."
        )
    elif muc_chinh in ("hãm", "lạc"):
        phan_xa = (
            f"Do chính tinh ở thế cần rèn, khi áp lực {tai_chu_de} tăng cao bạn dễ tự đặt chuẩn gắt, "
            "gồng sức đi trước hoặc phản ứng vội trước khi kiểm chứng đủ dữ kiện."
        )
    else:
        phan_xa = (
            f"{o_chu_de}, nhịp hành xử của bạn theo kiểu bền bỉ và nhìn bối cảnh: "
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
    if la_tre_em_hieu_luc:
        diem_vap = (
            "Chỗ dễ mệt nhất là bị ép theo nhịp quá nhanh hoặc thiếu giờ nghỉ. "
            f"Gợi ý nuôi dưỡng: {cach}."
        )
    elif _la_so_huu_han(tuoi_mu_loc) and tuoi_mu_loc >= 56:
        diem_vap = (
            f"Chỗ cần giữ sức nhất là tránh gồng lâu khi {hd_qua_tai}. "
            f"Nhịp giữ bền: {cach}."
        )

    # 4. Điểm rơi 2027 & trích dẫn gốc thật
    diem_roi = _diem_roi_dinh_mui_2027(
        la_so,
        cung_chinh,
        cung_phu,
        ds_sao,
        dai_van_info,
        la_tre_em=la_tre_em_hieu_luc,
        muon=muon,
    )
    trich_dan_goc = _rut_trich_dan_goc(
        o_cung,
        ds_sao,
        gender=gender,
        tuoi_mu=tuoi_mu_loc,
        tuoi_duong=tuoi_duong,
        tom_tat_da_hien=tom_tat_da_hien,
    )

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
