"""Máy kiểm điều kiện của một câu sách trên một lá số cụ thể. Không dùng AI.

Một điều kiện có dạng {"loai": ..., "sao": [...], "muc": [...], "chi": [...], "gioi": "M"|"F"}:
- dong_cung   : các sao đứng CÙNG cung với sao chính của trang.
- giap        : các sao nằm ở hai cung kẹp hai bên (≥2 sao thì phải phủ được cả hai bên).
- hoi_chieu   : các sao nằm trong tam phương tứ chính (cung gốc, hai cung tam hợp, cung đối).
- xung_chieu  : các sao nằm ở cung đối diện.
- mieu_ham    : sao chính đang ở một trong các mức sáng/tối ("miếu", "vượng", "đắc", "lạc", "hãm"…).
- cung_chi    : sao chính đứng ở một trong các chi liệt kê ("ty", "suu", …).
- gioi        : lá số là nam ("M") hay nữ ("F").
"kiem" có thể là MỘT điều kiện hoặc DANH SÁCH điều kiện phải cùng đúng.
Tên sao "a|b" = một trong hai (ví dụ "hoa_loc|loc_ton").

Lá số đưa vào: {"vi_tri": {tên sao chuẩn: chi-index 0..11}, "muc": {tên sao: mức}, "gioi": "M"|"F"}.
Kết quả: DAT / KHONG_DAT / CHUA_KIEM (thiếu dữ liệu, viết sai dạng, hoặc hai cách kiểm vênh nhau → không đoán).
"""
from __future__ import annotations

import re
import unicodedata

DAT, KHONG_DAT, CHUA_KIEM = "dat", "khong_dat", "chua_kiem"

IDX_TO_CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]

CHINH_TINH = {
    "tu_vi", "thien_co", "thai_duong", "vu_khuc", "thien_dong", "liem_trinh", "thien_phu",
    "thai_am", "tham_lang", "cu_mon", "thien_tuong", "thien_luong", "that_sat", "pha_quan",
}
PHU_SAT = {
    "ta_phu", "huu_bat", "van_xuong", "van_khuc", "thien_khoi", "thien_viet", "loc_ton",
    "kinh_duong", "da_la", "hoa_tinh", "linh_tinh", "dia_khong", "dia_kiep",
}
TU_HOA = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}
SAO_BIET = CHINH_TINH | PHU_SAT | TU_HOA

# Cặp sao sách hay gọi chung ("Hỏa Linh", "Xương Khúc"…): nhiều câu chỉ cần gặp MỘT sao của cặp.
CAP_SAO = {frozenset(c) for c in (("hoa_tinh", "linh_tinh"), ("van_xuong", "van_khuc"), ("ta_phu", "huu_bat"),
                                  ("thien_khoi", "thien_viet"), ("kinh_duong", "da_la"), ("dia_khong", "dia_kiep"))}


def _bo_dau(x) -> str:
    t = unicodedata.normalize("NFD", str(x).strip().lower()).replace("đ", "d")
    return "".join(ch for ch in t if unicodedata.category(ch) != "Mn")


# Điều kiện theo thời gian (lưu niên, đại vận, hạn…) không xét được trên lá gốc.
TUY_VAN = "tuy_van"

# Tên sao trong lời "khi" → mã máy biết. Tên dài khớp trước, rồi xoá khỏi chuỗi để tên ngắn
# ("Khúc", "Lộc") không khớp nhầm vào tên dài ("Vũ Khúc", "Lộc Tồn").
TEN_SAO: list[tuple[str, set[str]]] = sorted([
    ("tử vi", {"tu_vi"}), ("thiên cơ", {"thien_co"}), ("thái dương", {"thai_duong"}),
    ("vũ khúc", {"vu_khuc"}), ("thiên đồng", {"thien_dong"}), ("liêm trinh", {"liem_trinh"}),
    ("thiên phủ", {"thien_phu"}), ("thái âm", {"thai_am"}), ("tham lang", {"tham_lang"}),
    ("cự môn", {"cu_mon"}), ("thiên tướng", {"thien_tuong"}), ("thiên lương", {"thien_luong"}),
    ("thất sát", {"that_sat"}), ("phá quân", {"pha_quan"}),
    ("tả phù", {"ta_phu"}), ("hữu bật", {"huu_bat"}), ("văn xương", {"van_xuong"}),
    ("văn khúc", {"van_khuc"}), ("thiên khôi", {"thien_khoi"}), ("thiên việt", {"thien_viet"}),
    ("lộc tồn", {"loc_ton"}), ("kình dương", {"kinh_duong"}), ("đà la", {"da_la"}),
    ("hỏa tinh", {"hoa_tinh"}), ("hoả tinh", {"hoa_tinh"}), ("linh tinh", {"linh_tinh"}),
    ("địa không", {"dia_khong"}), ("địa kiếp", {"dia_kiep"}),
    ("hóa lộc", {"hoa_loc"}), ("hoá lộc", {"hoa_loc"}), ("hóa quyền", {"hoa_quyen"}),
    ("hoá quyền", {"hoa_quyen"}), ("hóa khoa", {"hoa_khoa"}), ("hoá khoa", {"hoa_khoa"}),
    ("hóa kỵ", {"hoa_ky"}), ("hoá kỵ", {"hoa_ky"}), ("hóa kị", {"hoa_ky"}), ("hoá kị", {"hoa_ky"}),
    ("kình", {"kinh_duong"}), ("xương", {"van_xuong"}), ("khúc", {"van_khuc"}),
    ("khôi", {"thien_khoi"}), ("việt", {"thien_viet"}), ("kỵ", {"hoa_ky"}), ("kị", {"hoa_ky"}),
    ("lộc", {"hoa_loc", "loc_ton"}), ("quyền", {"hoa_quyen"}),
], key=lambda x: -len(x[0]))

# Sao / khái niệm máy KHÔNG kiểm trên lá (vòng sao khác, Tuần-Triệt…): có mặt trong "khi" → chưa kiểm được.
SAO_NGOAI = (
    "thiên hình", "hình kị", "hình kỵ", "thiên diêu", "thiên riêu", "thiên mã", "hồng loan", "đào hoa",
    "thiên hỷ", "thiên hỉ", "tang môn", "bạch hổ", "điếu khách", "thái tuế", "tuần", "triệt",
    "thiên khốc", "thiên hư", "long trì", "phượng các", "ân quang", "thiên quý", "tam thai",
    "bát tọa", "thiên quan", "thiên phúc", "thiên không", "kiếp sát", "phá toái", "hoa cái",
    "lưu hà", "thiên thương", "thiên sứ", "quốc ấn", "đường phù", "thai phụ", "phong cáo",
    "thiên tài", "thiên thọ", "thiên giải", "địa giải", "giải thần", "thiên y", "thiên trù",
    "lực sĩ", "thanh long", "tấu thư", "long đức", "thiên đức", "nguyệt đức", "đại hao",
    "tiểu hao", "quan phù", "phục binh", "trực phù", "bệnh phù", "quán sách", "bác sĩ",
    "hỷ thần", "phi liêm", "tướng quân", "thiên la", "địa võng", "cô thần", "quả tú",
    "tràng sinh", "trường sinh", "mộc dục", "đế vượng", "tuổi",
)
_TU_THOI_GIAN = re.compile(
    r"(?<!\w)(lưu niên|lưu nguyệt|lưu nhật|lưu đại vận|đại vận|tiểu vận|vận hạn|tiểu hạn|cung hạn"
    r"|(?<!giới )hạn(?! chế)|năm|vận(?! hành))(?!\w)")
_TU_GIAP = re.compile(r"(?<!\w)(giáp|kẹp)(?!\w)")
_TU_SANG = re.compile(r"(?<!\w)(miếu|vượng|đắc|hãm|bình hòa|bình hoà|lạc hãm|sáng|tối)(?!\w)")
_TU_NHOM = re.compile(r"(?<!\w)(sát tinh|sao sát|tứ sát|lục sát|sát|cát tinh|sao cát|quần thần|phụ tá|phụ tinh"
                      r"|sao phụ|bốn sao|sáu sao)(?!\w)")
_CHI_VN = "tý|sửu|dần|mão|thìn|tỵ|tị|ngọ|mùi|thân|dậu|tuất|hợi"


def _sao_kiem(mo_ta: list[dict]) -> set[str]:
    """Các sao phần kiểm nhắc tới ("a|b" tính là một nhóm: chỉ cần một tên được nhắc)."""
    return {str(s) for k in mo_ta for s in (k.get("sao") or []) if str(s).strip()}


def _sao_nhac(khi: str) -> set[str]:
    """Mã các sao lời "khi" nhắc tên; mục "a|b" được coi là có nếu một trong hai được nhắc."""
    t = unicodedata.normalize("NFC", khi or "").lower()
    co: set[str] = set()
    for ten, ma in TEN_SAO:
        mau = re.compile(rf"(?<!\w){re.escape(ten)}(?!\w)")
        if mau.search(t):
            co |= ma
            t = mau.sub(" ", t)
    return co | {f"{a}|{b}" for a in co for b in SAO_BIET} | {f"{b}|{a}" for a in co for b in SAO_BIET}


def _co_tach_ve(khi: str) -> bool:
    """Lời "khi" có "hoặc" nối hai vế (không tính "Tý hoặc Ngọ", "Kình Dương hoặc Đà La")?"""
    t = unicodedata.normalize("NFC", khi or "").lower()
    t = re.sub(rf"(?<!\w)hoặc (?:{_CHI_VN})(?!\w)", " ", t)
    for ten, _ in TEN_SAO:
        t = re.sub(rf"(?<!\w)hoặc {re.escape(ten)}(?!\w)", " ", t)
    return re.search(r"(?<!\w)hoặc(?!\w)", t) is not None


def phu_het(khi: str, mo_ta: list[dict], sao_chinh: str) -> str | None:
    """Lời "khi" có nói điều mà "kiem" không mã hoá không? Trả lý do (chuỗi) nếu CÓ, None nếu phủ hết.

    Máy chỉ được đánh ✅/⬜ khi kiểm TRỌN điều kiện; kiểm một nửa thì phải nói "chưa kiểm được".
    """
    t = unicodedata.normalize("NFC", (khi or "")).lower()
    if _TU_THOI_GIAN.search(t):
        return TUY_VAN
    loai = {k.get("loai") for k in mo_ta}
    sao_kiem = {str(s) for k in mo_ta for s in (k.get("sao") or [])}
    sao_kiem = {x for s in sao_kiem for x in s.split("|")} | {sao_chinh}
    for ten in SAO_NGOAI:
        if re.search(rf"(?<!\w){re.escape(ten)}(?!\w)", t):
            return f"nhắc '{ten}' — máy không kiểm sao này"
    con = t
    for ten, ma in TEN_SAO:
        mau = re.compile(rf"(?<!\w){re.escape(ten)}(?!\w)")
        if mau.search(con):
            if not (ma & sao_kiem):
                return f"nhắc '{ten}' nhưng phần kiểm không có sao này"
            con = mau.sub(" ", con)
    if _TU_NHOM.search(con):
        return "nói tới một nhóm sao (sát / cát / phụ tá…) mà phần kiểm không mã hoá"
    if _TU_GIAP.search(t) and "giap" not in loai:
        return "nói 'giáp/kẹp' nhưng phần kiểm không kiểm hai bên"
    if _TU_SANG.search(t) and "mieu_ham" not in loai:
        return "nói độ sáng nhưng phần kiểm không kiểm miếu hãm"
    return None
LOAI = {"dong_cung", "giap", "hoi_chieu", "xung_chieu", "mieu_ham", "cung_chi", "gioi"}
LOAI_CAN_SAO = {"dong_cung", "giap", "hoi_chieu", "xung_chieu"}


def cac_dieu_kien(kiem) -> list:
    """Chuẩn hoá ô "kiem": None → [], dict → [dict], list → list."""
    if kiem is None:
        return []
    return list(kiem) if isinstance(kiem, list) else [kiem]


def hop_le(k) -> bool:
    """Điều kiện máy kiểm được (đúng loại, đủ trường, tên sao máy biết)."""
    if not isinstance(k, dict) or k.get("loai") not in LOAI:
        return False
    loai = k["loai"]
    if loai in LOAI_CAN_SAO:
        ten = [t.strip() for s in (k.get("sao") or []) for t in str(s).split("|") if t.strip()]
        return bool(ten) and all(t in SAO_BIET for t in ten)
    if loai == "mieu_ham":
        return bool(k.get("muc"))
    if loai == "cung_chi":
        can = {str(c).strip() for c in (k.get("chi") or []) if str(c).strip()}
        return bool(can) and can <= set(IDX_TO_CHI)
    return k.get("gioi") in ("M", "F")


def _vi_tri_mot(ten: str, vi_tri: dict[str, int]) -> list[int]:
    """Các chi-index có mặt trên lá của "a|b"."""
    return [vi_tri[t] % 12 for t in (x.strip() for x in ten.split("|")) if t in vi_tri]


def danh_gia(kiem, sao_chinh: str, la: dict) -> str:
    """Đánh giá một điều kiện (hoặc danh sách điều kiện, phải cùng đúng) trên lá số."""
    ds = cac_dieu_kien(kiem)
    if not ds:
        return CHUA_KIEM
    if len(ds) > 1:
        return va([danh_gia(k, sao_chinh, la) for k in ds])
    k = ds[0]
    if not hop_le(k):
        return CHUA_KIEM
    loai = k["loai"]
    if loai == "gioi":
        g = la.get("gioi")
        return CHUA_KIEM if g not in ("M", "F") else (DAT if g == k["gioi"] else KHONG_DAT)

    vi_tri = la.get("vi_tri") or {}
    goc = vi_tri.get(sao_chinh)
    if goc is None:
        return CHUA_KIEM
    goc %= 12

    if loai == "mieu_ham":
        dang = (la.get("muc") or {}).get(sao_chinh)
        if not dang:
            return CHUA_KIEM
        # Sách nói "lạc hãm" như một mức; bảng Tân Biên (mặc định từ 23/12) chỉ có "hãm", câu sách có khi ghi "lạc".
        mot = lambda m: "ham" if _bo_dau(m) == "lac" else _bo_dau(m)  # noqa: E731
        return DAT if mot(dang) in {mot(m) for m in k["muc"]} else KHONG_DAT
    if loai == "cung_chi":
        return DAT if IDX_TO_CHI[goc] in {str(c).strip() for c in k["chi"]} else KHONG_DAT

    ten_sao = [str(s) for s in k["sao"] if str(s).strip()]
    if loai == "dong_cung":
        vung = {goc}
    elif loai == "xung_chieu":
        vung = {(goc + 6) % 12}
    elif loai == "hoi_chieu":
        vung = {goc, (goc + 4) % 12, (goc + 8) % 12, (goc + 6) % 12}
    else:  # giap
        vung = {(goc - 1) % 12, (goc + 1) % 12}
    trung = [[p for p in _vi_tri_mot(t, vi_tri) if p in vung] for t in ten_sao]
    if not all(trung):
        co = {t for t, tr in zip(ten_sao, trung) if tr}
        thieu = [t for t, tr in zip(ten_sao, trung) if not tr]
        if loai != "giap" and all(any(frozenset({m, c}) in CAP_SAO for c in co) for m in thieu):
            return CHUA_KIEM  # lá có một sao của cặp: sách có thể chỉ cần một — không đoán
        return KHONG_DAT
    if loai == "giap" and len(ten_sao) >= 2 and not _phu_ca_hai_ben(trung, vung):
        return KHONG_DAT
    return DAT


def _phu_ca_hai_ben(trung: list[list[int]], hai_ben: set[int]) -> bool:
    """Có cách chọn mỗi sao một vị trí sao cho phủ đủ hai cung kề không."""
    trai, phai = sorted(hai_ben)
    return any(i != j and trai in a and phai in b
               for i, a in enumerate(trung) for j, b in enumerate(trung))


def va(kq: list[str]) -> str:
    """Phép VÀ ba trạng thái: một cái không đạt → không đạt; còn cái chưa kiểm → chưa kiểm."""
    if not kq:
        return CHUA_KIEM
    if KHONG_DAT in kq:
        return KHONG_DAT
    return CHUA_KIEM if CHUA_KIEM in kq else DAT


def kiem_tu_the(y: dict) -> list[dict]:
    """Điều kiện máy đã gắn sẵn trên một ý (thẻ từ bước phân loại, không do AI soạn trang viết)."""
    out = []
    if y.get("can_dong_cung"):
        out.append({"loai": "dong_cung", "sao": list(y["can_dong_cung"])})
    if y.get("can_hoi_chieu"):
        out.append({"loai": "hoi_chieu", "sao": list(y["can_hoi_chieu"])})
    if y.get("chi"):
        out.append({"loai": "cung_chi", "chi": list(y["chi"])})
    if y.get("gioi") in ("M", "F"):
        out.append({"loai": "gioi", "gioi": y["gioi"]})
    return out


def co_dieu_kien(y: dict) -> bool:
    return bool(kiem_tu_the(y))


def danh_gia_dieu_kien(dk: dict, sao_chinh: str, la: dict, theo_ma: dict[int, dict]) -> str:
    """Kết quả một ô "điều kiện" của trang: đối chiếu HAI cách kiểm độc lập.

    1) mô tả "kiem" do người soạn đọc câu sách mà viết (bắt được "giáp", "miếu hãm");
    2) thẻ điều kiện máy đã gắn trên từng ý được dẫn (thô hơn nhưng không do người soạn trang viết).
    Cùng kết luận → lấy; vênh nhau → CHUA_KIEM (không đoán thay người đọc).
    """
    mo_ta = cac_dieu_kien(dk.get("kiem"))
    khi = dk.get("khi") or ""
    thieu = phu_het(khi, mo_ta, sao_chinh)
    if thieu == TUY_VAN:
        return TUY_VAN
    kq_mo_ta = danh_gia(mo_ta, sao_chinh, la) if mo_ta and all(hop_le(k) for k in mo_ta) else None
    if thieu:
        trung_thuc = _sao_kiem(mo_ta) - {sao_chinh} <= _sao_nhac(khi)  # phần kiểm đúng là một phần của lời "khi"
        return KHONG_DAT if (kq_mo_ta == KHONG_DAT and trung_thuc and not _co_tach_ve(khi)) else CHUA_KIEM

    kq_the = [danh_gia(t, sao_chinh, la) for t in
              (kiem_tu_the(theo_ma[m]) for m in (dk.get("atom_ids") or []) if m in theo_ma) if t]
    if kq_the:
        if all(k == DAT for k in kq_the):
            ket_the = DAT
        elif all(k == KHONG_DAT for k in kq_the):
            ket_the = KHONG_DAT
        else:
            ket_the = CHUA_KIEM  # các ý dẫn mang điều kiện khác nhau
    else:
        ket_the = None

    if kq_mo_ta is None and ket_the is None:
        return CHUA_KIEM
    if kq_mo_ta is None:
        return ket_the
    if ket_the is None:
        return kq_mo_ta
    return kq_mo_ta if kq_mo_ta == ket_the else CHUA_KIEM


def danh_gia_trang(trang: dict, la: dict, nguyen_lieu: list[dict]) -> list[str]:
    """Kết quả cho từng điều kiện của một trang, theo thứ tự trang['dieu_kien']."""
    theo_ma = {y["atom_id"]: y for y in nguyen_lieu}
    sao = trang.get("sao", "")
    return [danh_gia_dieu_kien(dk, sao, la, theo_ma) for dk in (trang.get("dieu_kien") or [])]
