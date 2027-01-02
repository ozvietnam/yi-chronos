"""Tổng hợp 4 thẻ kết quả đời thường tức thì (0đ LLM, < 0,5s) từ dữ liệu sách đã lọc khớp lá.

Tuân thủ Iron Rules #3/#4/#6/#8/#9:
- Mệnh là động từ: trình bày cách vận hành tính bẩm phú, không phán số phận cố định.
- Không tiên tri giàu-nghèo, sống-chết, cờ bạc.
- Rút ưu tiên từ ý nhiều sách cùng nói (`dong_dang`) rồi tới câu sách đã đổi chữ nghề (`cau`), kèm nguồn.
- Nếu kho sách chưa sẵn sàng (môi trường test không gắn wiki), rơi về mô tả cấu trúc cung + từ khóa gốc
  của sao trong `data/tu_vi/goc_khi.json` (có nguồn) để không bao giờ trả thẻ rỗng.
"""
from __future__ import annotations

import re
import unicodedata

from engine.tinh_hoa.goc_khi import bang as bang_goc_khi
from engine.tu_vi.public_sanitize import fix_tinh_ocr, fix_van_nien_ocr
from engine.tu_vi.viet_names import vi_can, vi_chi, vi_palace, vi_star

# Thay các thuật ngữ nghề còn sót ở mặt tiền thành lời Việt bình dân.
_DOI_THUAT_NGU: tuple[tuple[str, str], ...] = (
    ("tam phương tứ chính", "ba góc liên quan"),
    ("vô chính diệu", "không có sao chính đóng sẵn"),
    ("đồng cung", "đứng cùng nhau"),
    ("hội chiếu", "tương tác cùng"),
    ("miếu địa", "vị trí thuận lợi"),
    ("vượng địa", "vị trí mạnh"),
    ("đắc địa", "vị trí ổn"),
    ("hãm địa", "vị trí cần nỗ lực hơn"),
    ("nhàn cung", "vị trí phụ"),
    ("phi hóa", "biến chuyển"),
    ("tứ hóa", "bốn chuyển biến chính"),
    ("hóa lộc", "tăng thuận lợi"),
    ("hóa quyền", "tăng chủ động"),
    ("hóa khoa", "tăng hỗ trợ"),
    ("hóa kỵ", "dễ vướng bận"),
    ("cát tinh", "sao hỗ trợ"),
    ("hung tinh", "sao thử thách"),
    ("sát tinh", "sao thử thách mạnh"),
    ("cung tài bạch", "mảng tiền bạc"),
    ("cung quan lộc", "mảng công việc"),
    ("cung phu thê", "mảng vợ chồng"),
    ("cung thiên di", "môi trường bên ngoài"),
    ("cung phúc đức", "đời sống tinh thần"),
    ("cung điền trạch", "nhà cửa và tài sản"),
    ("cung nô bộc", "mảng bạn bè và cộng sự"),
    ("nô bộc", "cộng sự"),
    ("hoạnh phát hoạnh phá", "tăng nhanh nhưng cũng dễ giảm mạnh nếu không giữ nhịp"),
    ("văn niên", "vãn niên"),
    ("vợ chổng", "vợ chồng"),
    ("dễ sinh thay lòng đổi dạ", "dễ lệch nhịp nếu thiếu sẻ chia"),
    ("sinh thay lòng đổi dạ", "lệch nhịp nếu thiếu sẻ chia"),
    ("cẩn phải", "cần phải"),
    (
        "dễ dang dở, chia tay hoặc cưới hơn một lần",
        "chuyện lứa đôi cần thêm kiên nhẫn và sẻ chia để giữ bền lâu",
    ),
)

_TU_TIEN_TRI = re.compile(
    r"(chắc chắn sẽ|đại gia|giàu nứt vách|chết yểu|không qua khỏi|đoản thọ|bạo tử|tự vẫn|tự sát|kiếp trước)",
    re.I,
)

_TEN_CUC: dict[str, str] = {
    "thuy_nhi_cuc": "Thủy Nhị Cục",
    "moc_tam_cuc": "Mộc Tam Cục",
    "kim_tu_cuc": "Kim Tứ Cục",
    "tho_ngu_cuc": "Thổ Ngũ Cục",
    "hoa_luc_cuc": "Hỏa Lục Cục",
}

_NHAN_NGAN_CUNG: dict[str, str] = {
    "menh": "Bản thân",
    "phu_mau": "Học vấn",
    "phuc_duc": "Nội tâm",
    "dien_trach": "Nhà cửa",
    "quan_loc": "Sự nghiệp",
    "no_boc": "Cộng sự",
    "thien_di": "Đi xa",
    "tat_ach": "Thể chất",
    "tai_bach": "Tài chính",
    "tu_tuc": "Con cái",
    "phu_the": "Đôi lứa",
    "huynh_de": "Anh em",
}

_TEN_MA_HOA_CUNG: dict[str, str] = {
    "menh": "tính cách và lối sống gốc",
    "phuc_duc": "sự an yên và nếp nghĩ",
    "phu_mau": "cha mẹ, người nâng đỡ và nền giáo dục",
    "dien_trach": "nhà cửa, nơi ở và tích lũy dài hạn",
    "quan_loc": "công việc, định hướng nghề nghiệp",
    "no_boc": "bạn bè, đồng nghiệp và cộng sự",
    "thien_di": "việc đi xa, mở rộng quan hệ bên ngoài",
    "tat_ach": "thể chất và thói quen chăm sóc bản thân",
    "tai_bach": "cách kiếm tiền, tiêu và giữ tiền",
    "tu_tuc": "con cái và cách nuôi dạy",
    "phu_the": "chuyện tình cảm, người đồng hành",
    "huynh_de": "anh chị em và người ngang vai",
}

_GOI_Y_VAN_HANH: dict[str, str] = {
    "menh": "Chặng này hợp để hiểu rõ tính nết của mình và uốn nắn dần những thói quen cũ.",
    "phuc_duc": "Nên chăm sóc đời sống tinh thần, nghỉ ngơi đủ giấc và gỡ bớt những băn khoăn đeo bám.",
    "phu_mau": "Dành sự quan tâm cho cha mẹ, chuyện giấy tờ và việc học hỏi căn bản.",
    "dien_trach": "Hợp để thu xếp lại chỗ ở, lo chốn an cư và tính chuyện tích lũy lâu dài.",
    "quan_loc": "Trọng tâm nằm ở công việc, vai trò mình gánh vác và đường nghề bền lâu.",
    "no_boc": "Nên chọn kỹ người đồng hành, rõ ràng ngay từ đầu khi làm ăn hay giao việc.",
    "thien_di": "Dễ có dịp đổi chỗ ở, đi xa hoặc tiếp xúc nhiều với người ngoài vòng quen thuộc.",
    "tat_ach": "Nên để ý sức khỏe nhiều hơn, giữ giờ giấc ăn ngủ điều độ và khám định kỳ.",
    "tai_bach": "Nên nhìn kỹ tiền vào tiền ra, đặt quy tắc chi tiêu chắc chắn trước khi mở rộng việc làm ăn.",
    "tu_tuc": "Dành thời gian gần gũi, dạy dỗ con cái hoặc gây dựng công việc tâm huyết lâu dài.",
    "phu_the": "Chú trọng lắng nghe và nói thẳng với người thương những điều mình mong đợi.",
    "huynh_de": "Phối hợp tốt với anh chị em hoặc bạn thân cùng trang lứa, tiền bạc giấy tờ nên rõ ràng.",
}


def _ten_cung_hien_thi(ma_cung: str) -> str:
    """Hiển thị tên cung thân thiện trên Tầng 1 (tránh từ phong kiến 'Nô Bộc')."""
    if ma_cung == "no_boc":
        return _NHAN_NGAN_CUNG["no_boc"]
    return vi_palace(ma_cung)


def lam_sach_cau(cau: str) -> str:
    from engine.tinh_hoa.chieu_sau_nhan_qua_0069 import lam_sach_dau_ba_cham

    s = re.sub(r"\s+", " ", unicodedata.normalize("NFC", cau or "").strip())
    if not s:
        return ""
    s = fix_tinh_ocr(fix_van_nien_ocr(s))
    for cu, moi in _DOI_THUAT_NGU:
        s = re.sub(re.escape(cu), moi, s, flags=re.I)
    s = lam_sach_dau_ba_cham(s)
    s = s.strip(" .;,: ")
    if not s:
        return ""
    s = s[0].upper() + s[1:]
    if len(s) > 520:
        cat = s[:517]
        dau = max(cat.rfind("."), cat.rfind(";"), cat.rfind("!"), cat.rfind("?"))
        if dau < 160:
            dau = max(cat.rfind(","), cat.rfind(" "))
        s = (cat[:dau] if dau > 100 else cat).rstrip(" ,;")
        s = re.sub(
            r"(?:\s+(?:thì|và|nên|mà|với|hoặc|khi|của|nhưng|rồi|hay|là|để))+$",
            "",
            s,
            flags=re.I,
        ).rstrip(" ,;")
        if not s.endswith((".", "!", "?")):
            s += "."
    elif not s.endswith((".", "!", "?")):
        s += "."
    return s


def _la_cau_sach(cau: str) -> bool:
    return bool(cau) and not _TU_TIEN_TRI.search(cau)


def _rut_tu_cung(
    o_cung: dict,
    *,
    toi_da: int = 2,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
) -> tuple[list[str], list[str]]:
    """Trả về (cac_y_doi_thuong, cac_nguon) ưu tiên từ ý nhiều sách cùng nói (`dong_dang`)."""
    from engine.tinh_hoa.chieu_sau_nhan_qua_0069 import la_cau_nuoc_doi
    from engine.tinh_hoa.lens_0060 import loc_cau_theo_gioi_tuoi_0060

    y_ra: list[str] = []
    nguon_ra: list[str] = []
    da_thay: set[str] = set()

    def _them_nguon(ds: list[str] | str) -> None:
        if isinstance(ds, str):
            ds = [ds]
        for n in ds or []:
            t = str(n).strip()
            if t and t not in nguon_ra and len(nguon_ra) < 4:
                nguon_ra.append(t)

    def _du_day(cau: str) -> bool:
        return len(cau) >= 40 and not la_cau_nuoc_doi(cau)

    # 1. Ưu tiên ý đồng dạng đủ độ dày (>= 40 ký tự, không nước đôi)
    for d in sorted(o_cung.get("dong_dang") or [], key=lambda x: -len(x.get("phai") or [])):
        if len(y_ra) >= toi_da:
            break
        raw_y = loc_cau_theo_gioi_tuoi_0060(d.get("y") or "", gender, tuoi_mu, tuoi_duong)
        cau = lam_sach_cau(raw_y)
        if _la_cau_sach(cau) and _du_day(cau) and cau.lower() not in da_thay:
            da_thay.add(cau.lower())
            y_ra.append(cau)
            for t in (d.get("trich") or [])[:1]:
                _them_nguon(t.get("nguon") or "")

    # 2. Bổ sung từ các câu sách đầy đủ đã đổi chữ nghề (tránh câu cụt, nước đôi, bệnh nặng, lệch giới/tuổi)
    for c in o_cung.get("cau") or []:
        if len(y_ra) >= toi_da:
            break
        if c.get("benh_nang") or c.get("chua_chac"):
            continue
        raw_loi = loc_cau_theo_gioi_tuoi_0060(c.get("loi") or "", gender, tuoi_mu, tuoi_duong)
        cau = lam_sach_cau(raw_loi)
        if _la_cau_sach(cau) and _du_day(cau) and cau.lower() not in da_thay:
            da_thay.add(cau.lower())
            y_ra.append(cau)
            _them_nguon(c.get("nguon") or [])

    return y_ra, nguon_ra


def _mo_ta_sao_goc(
    la_so: dict,
    ma_cung: str,
    o_cung: dict | None,
    *,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
) -> tuple[list[str], list[str]]:
    """Dự phòng tất định từ từ khóa gốc của sao trong `goc_khi.json` khi kho câu chưa có dữ liệu."""
    from engine.tinh_hoa.lens_0060 import loc_cau_theo_gioi_tuoi_0060

    chinh = (la_so.get("chinh_tinh_per_palace") or {})
    fn_to_chi = (la_so.get("fn_to_chi") or {})
    chi = fn_to_chi.get(ma_cung) or (o_cung or {}).get("chi")
    ds_sao = list(chinh.get(chi) or [])
    if not ds_sao and o_cung and o_cung.get("sao"):
        # Khi cung trống sao chính, dùng ghi chú trung thực theo tên sao mượn
        ten_muon = ", ".join(o_cung["sao"][:2])
        return [
            f"Mảng {_TEN_MA_HOA_CUNG.get(ma_cung, 'này')} uyển chuyển theo hoàn cảnh, chịu ảnh hưởng từ cặp sao đối diện là {ten_muon}.",
        ], ["Bản đồ 14 sao gốc (Toàn Thư quyển 1)"]

    goc = bang_goc_khi()
    y_ra: list[str] = []
    nguon_ra: list[str] = []
    for ma_sao in ds_sao[:2]:
        s = goc.get(ma_sao)
        if not s:
            continue
        nghia_goc = lam_sach_cau(s.get("nghia") or "").rstrip(".")
        if not loc_cau_theo_gioi_tuoi_0060(nghia_goc, gender, tuoi_mu, tuoi_duong):
            # Lọc bỏ vế giới tính (vd: ", thuộc về phái nữ" của Thái Âm khi hiển thị trên hồ sơ Nam)
            nghia_goc = re.sub(r",?\s*thuộc\s+về\s+phái\s+(?:nữ|nam)\b", "", nghia_goc, flags=re.I).strip(" ,;")
        nghia = nghia_goc
        ten = vi_star(ma_sao)
        if nghia and _la_cau_sach(nghia) and loc_cau_theo_gioi_tuoi_0060(nghia, gender, tuoi_mu, tuoi_duong):
            chu_de = _TEN_MA_HOA_CUNG.get(ma_cung, ma_cung)
            cau_ra = f"Nét nổi bật qua {ten} đặt vào mảng {chu_de}: {nghia[0].lower() + nghia[1:]}."
            if _la_cau_sach(cau_ra):
                y_ra.append(cau_ra)
                nguon_ra.append(f"Toàn Thư quyển 1, tr. {s.get('trang', '?')}")
    if not y_ra:
        ten_cung = vi_palace(ma_cung)
        y_ra.append(f"Mảng {_TEN_MA_HOA_CUNG.get(ma_cung, ten_cung)} nên đọc chậm cùng toàn cảnh lá số và thói quen sống hiện tại.")
        nguon_ra.append("Khung 12 cung Tử Vi")
    return y_ra, nguon_ra


def _dung_mot_the(
    ma: str,
    tieu_de: str,
    cung_chinh: str,
    cung_phu: str | None,
    theo_cung: dict[str, dict],
    la_so: dict,
    *,
    them_y: str | None = None,
    dai_van_info: dict | None = None,
    gender: str | None = None,
    tuoi_mu: int | None = None,
    tuoi_duong: int | float | None = None,
    la_tre_em: bool = False,
) -> dict:
    from engine.tinh_hoa.chieu_sau_nhan_qua_0069 import dung_luan_sau_0069
    from engine.tinh_hoa.lens_0060 import loc_cau_theo_gioi_tuoi_0060

    cac_y: list[str] = []
    cac_nguon: list[str] = []
    o_chinh = theo_cung.get(cung_chinh) or {}
    if them_y:
        s = lam_sach_cau(loc_cau_theo_gioi_tuoi_0060(them_y, gender, tuoi_mu, tuoi_duong))
        if _la_cau_sach(s):
            cac_y.append(s)

    if o_chinh:
        y1, n1 = _rut_tu_cung(o_chinh, toi_da=2 if not them_y else 1, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong)
        cac_y.extend(y1)
        cac_nguon.extend(n1)

    if cung_phu and len(cac_y) < 3 and cung_phu in theo_cung:
        y2, n2 = _rut_tu_cung(theo_cung[cung_phu], toi_da=1, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong)
        for y in y2:
            if y not in cac_y:
                cac_y.append(y)
        for n in n2:
            if n not in cac_nguon:
                cac_nguon.append(n)

    if not cac_y or (len(cac_y) == 1 and them_y):
        yg, ng = _mo_ta_sao_goc(la_so, cung_chinh, o_chinh, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong)
        for y in yg:
            if y not in cac_y and len(cac_y) < 3:
                cac_y.append(y)
        for n in ng:
            if n not in cac_nguon:
                cac_nguon.append(n)

    tu_soi_goc = f"Ở mảng {_TEN_MA_HOA_CUNG.get(cung_chinh, tieu_de.lower())}, điều gì đang cần bạn điều chỉnh nhất?"
    raw_soi = loc_cau_theo_gioi_tuoi_0060(o_chinh.get("tu_soi") or "", gender, tuoi_mu, tuoi_duong)
    clean_soi = lam_sach_cau(raw_soi)
    if clean_soi and raw_soi.strip().endswith("?") and clean_soi.endswith("."):
        clean_soi = clean_soi[:-1] + "?"
    tu_soi = clean_soi if _la_cau_sach(clean_soi) else tu_soi_goc
    tuoi_mu_loc = 17 if la_tre_em and (not isinstance(tuoi_mu, int) or tuoi_mu >= 18) else tuoi_mu
    luan_sau = dung_luan_sau_0069(
        la_so,
        cung_chinh,
        cung_phu,
        o_chinh,
        dai_van_info,
        gender=gender,
        tuoi_mu=tuoi_mu_loc,
        la_tre_em=la_tre_em,
        tom_tat_da_hien=cac_y[:3],
    )
    if luan_sau["trich_dan_goc"].get("nguon") and luan_sau["trich_dan_goc"]["nguon"] not in cac_nguon:
        cac_nguon.append(luan_sau["trich_dan_goc"]["nguon"])
    return {
        "ma": ma,
        "tieu_de": tieu_de,
        "cung_goc": cung_chinh,
        "tom_tat": cac_y[:3],
        "tu_soi": tu_soi,
        "nguon": cac_nguon[:4],
        "luan_sau_0069": luan_sau,
    }


def dung_tom_tat(la_so: dict, muoi_hai: list[dict] | None = None) -> dict:
    """Dựng gói tóm tắt 4 thẻ đời thường tức thì từ `la_so_input` và danh sách `muoi_hai_cung`."""
    from engine.tinh_hoa.lens_0060 import xac_dinh_thau_kinh

    theo_cung = {c["cung"]: c for c in (muoi_hai or []) if isinstance(c, dict) and c.get("cung")}
    fn_to_chi = la_so.get("fn_to_chi") or {}
    chi_to_fn = {c: f for f, c in fn_to_chi.items()}

    tk = xac_dinh_thau_kinh(la_so)
    gender = la_so.get("gender")
    tuoi_mu = tk.get("tuoi_mu")
    tuoi_duong = la_so.get("tuoi_duong")
    tieu_de_map = tk.get("tieu_de_4_the") or {}

    can_txt = vi_can(la_so.get("can") or "")
    chi_txt = vi_chi(la_so.get("chi") or "")
    nam_am = f"{can_txt} {chi_txt}".strip()

    dv = la_so.get("dai_van_hien_tai") or {}
    cung_dv = dv.get("fn") or chi_to_fn.get(dv.get("chi")) or "thien_di"
    if cung_dv not in _TEN_MA_HOA_CUNG:
        cung_dv = "thien_di"

    la_tre_em = bool(tk.get("la_tre_em") or (tk.get("co_du_lieu_tuoi") and isinstance(tuoi_mu, int) and tuoi_mu < 18))
    goi_y_dv = _GOI_Y_VAN_HANH.get(cung_dv, "")
    if la_tre_em:
        goi_y_dv = "Chặng này hợp để nuôi thói quen sinh hoạt đều đặn, khám phá sở thích lành mạnh và giữ tinh thần thoải mái."
    elif isinstance(tuoi_mu, int) and tuoi_mu <= 25 and cung_dv in ("tu_tuc", "dien_trach"):
        goi_y_dv = "Chặng này hợp để xây nền kỹ năng, thói quen tiết kiệm và giữ nếp sinh hoạt gọn gàng."
    elif isinstance(tuoi_mu, int) and tuoi_mu >= 56 and cung_dv == "phu_mau":
        goi_y_dv = "Chặng này hợp để quan tâm sức khỏe người thân, thu xếp giấy tờ gọn gàng và giữ tâm bình an."

    dai_van_info = None
    if dv.get("start_age") is not None and dv.get("end_age") is not None:
        dai_van_info = {
            "tuoi_mu": dv.get("age_mu"),
            "khoang_tuoi": f"{dv['start_age']}–{dv['end_age']} tuổi",
            "cung": cung_dv,
            "cung_ten": _ten_cung_hien_thi(cung_dv),
            "chu_de_doi_song": _TEN_MA_HOA_CUNG.get(cung_dv, ""),
            "goi_y_van_hanh": goi_y_dv,
        }

    them_van = None
    if dai_van_info:
        chu_de_dv = _TEN_MA_HOA_CUNG.get(cung_dv, "")
        cum_chu_de = chu_de_dv if chu_de_dv.startswith("chuyện ") else f"chuyện {chu_de_dv}"
        them_van = (
            f"Bước vào chặng {dai_van_info['khoang_tuoi']}, {cum_chu_de} nổi lên rõ nhất. "
            f"{dai_van_info['goi_y_van_hanh']}"
        )

    cung_the_3 = ("huynh_de", "phu_mau") if la_tre_em else ("phu_the", "dien_trach")
    bon_the = [
        _dung_mot_the(
            "cot_cach", tieu_de_map.get("cot_cach", "Tính cách & Điểm mạnh cốt lõi"),
            "menh", "phuc_duc", theo_cung, la_so,
            dai_van_info=dai_van_info, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong, la_tre_em=la_tre_em,
        ),
        _dung_mot_the(
            "viec_tien", tieu_de_map.get("viec_tien", "Công việc & Tiền bạc"),
            "quan_loc", "tai_bach", theo_cung, la_so,
            dai_van_info=dai_van_info, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong, la_tre_em=la_tre_em,
        ),
        _dung_mot_the(
            "tinh_cam", tieu_de_map.get("tinh_cam", "Tình cảm & Gia đình"),
            cung_the_3[0], cung_the_3[1], theo_cung, la_so,
            dai_van_info=dai_van_info, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong, la_tre_em=la_tre_em,
        ),
        _dung_mot_the(
            "nam_nay", tieu_de_map.get("nam_nay", "Trọng tâm chặng mười năm đang đi"),
            cung_dv, "thien_di" if cung_dv != "thien_di" else "phuc_duc",
            theo_cung, la_so, them_y=them_van,
            dai_van_info=dai_van_info, gender=gender, tuoi_mu=tuoi_mu, tuoi_duong=tuoi_duong, la_tre_em=la_tre_em,
        ),
    ]

    age_mu = dv.get("age_mu")
    cac_chang_dai_van: list[dict] = []
    for item in (la_so.get("dai_van_list") or [])[:8]:
        bat_dau = item.get("start_age")
        ket_thuc = item.get("end_age")
        if bat_dau is None or ket_thuc is None:
            continue
        ma_cung = item.get("fn") or chi_to_fn.get(item.get("chi")) or "menh"
        if ma_cung not in _TEN_MA_HOA_CUNG:
            ma_cung = "menh"
        dang_di = bool(
            (age_mu is not None and bat_dau <= age_mu <= ket_thuc)
            or (dai_van_info and bat_dau == dv.get("start_age") and ket_thuc == dv.get("end_age"))
        )
        cac_chang_dai_van.append({
            "bat_dau": bat_dau,
            "ket_thuc": ket_thuc,
            "khoang_tuoi": f"{bat_dau}–{ket_thuc}",
            "cung": ma_cung,
            "cung_ten": _ten_cung_hien_thi(ma_cung),
            "nhan_ngan": _NHAN_NGAN_CUNG.get(ma_cung, vi_palace(ma_cung)),
            "chu_de_doi_song": _TEN_MA_HOA_CUNG.get(ma_cung, ""),
            "dang_di": dang_di,
        })

    cuc_ten = str(la_so.get("cuc_name") or "").strip() or _TEN_CUC.get(str(la_so.get("cuc") or "").strip(), "")

    cau_noi_nghe = None
    if not la_tre_em:
        from engine.tinh_hoa.career_inner_world import danh_muc_nghe_6x6, dich_noi_tam_nghe

        dm_nghe = danh_muc_nghe_6x6()
        keep_keys = (
            "wealth_role_label", "element_pair",
            "tin_hieu_qua_tai", "nuoc_di_nghe_tuan_nay", "loi_dich_lop_1",
        )
        theo_cap: dict[str, dict] = {}
        for r in dm_nghe["roles"]:
            for ind in dm_nghe["industries"]:
                d = dich_noi_tam_nghe({"role": r["id"], "industry": ind["id"]}, la_so)
                if d:
                    theo_cap[f"{r['id']}__{ind['id']}"] = {k: d[k] for k in keep_keys}
        cau_noi_nghe = {
            "roles": dm_nghe["roles"],
            "industries": dm_nghe["industries"],
            "theo_cap": theo_cap,
        }

    from engine.tinh_hoa.menh_numerology_resonance import tom_tat_chu_tinh_menh

    return {
        "nam_am": nam_am,
        "cuc": cuc_ten,
        "dai_van": dai_van_info,
        "cac_chang_dai_van": cac_chang_dai_van,
        "bon_the": bon_the,
        "thau_kinh_0060": tk,
        "cau_noi_nghe_6x6": cau_noi_nghe,
        "chu_tinh_menh_0063": tom_tat_chu_tinh_menh(la_so),
        "loi_nhac": "Bốn điểm tóm lược từ sách cổ để bạn hiểu tính mình và tự soi lại hiện tại, không phải lời đoán trước tương lai.",
    }
