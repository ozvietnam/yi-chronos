"""Tìm lại giờ sinh bằng phép "phối kiểm giờ sinh" của sách Tử Vi (ADR-0033).

Cách làm của sách: giờ sinh có lầm thì chỉ lầm giữa giờ trên với giờ dưới. Lập lá số cho từng giờ còn ngờ,
rồi hỏi người ấy vài điều mà hai lá nói KHÁC nhau; lá nào nói đúng thì giờ ấy đúng («Tử Vi Giảng Minh»
tr. 62–64; «Tử Vi Nghiệm Lý», mục "Căn cứ vài yếu điểm nào để quyết định giờ sinh").

Luật của tệp này:
- Không gọi máy viết. Mọi dấu hiệu là phép tính trên lá số do `engine.tu_vi` lập.
- Dấu hiệu nào cũng ghi sách, trang và câu trích. Sách không nói thì hàm chấm trả None và câu ấy không được hỏi.
- Kết quả là "nghiêng về", không bao giờ là "chắc chắn": chính các sách cũng ghi phép này chỉ tương đối.
- Sách còn bản quyền thì dấu hiệu MỚI chỉ ghi ý rút gọn kèm số trang (`thuat`), không chép nguyên câu: kho mã để công khai.

Hai lớp dấu hiệu (ADR-0045). Lớp chính là năm bước mà «Tử Vi Giảng Minh» tr. 64 gọi là "quá đủ". Lớp thêm (`nhom: "them"`)
là vòng Thái Tuế, cung Thân và các đại vận đã qua: sách nói có thể xét thêm, nên trọng số thấp hơn và được hỏi sau.
"""
from __future__ import annotations

import math
import unicodedata
from datetime import date, datetime, timedelta

from core import doi_gio

CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
_CAN_DUONG = {"Giáp", "Bính", "Mậu", "Canh", "Nhâm"}

# Đồng hồ nhà, đồng hồ nhà thương lệch nhau; sách dặn sinh gần ranh hai giờ thì phải xét cả hai
# («Tử Vi Giảng Minh» tr. 62: "5 giờ 10 phút sáng hay 4 giờ 55 phút sáng"; «Tử Vi Hàm Số» tr. 8).
LE_DONG_HO_PHUT = 15

# Độ dốc cơ sở khi đổi điểm thành phần tin. Với 2–3 khe (gan/khoang), giữ đúng 0.21 để giữ
# tương thích hoàn toàn với thang nghiêng sách cũ; khi nhiều khe (4–13 khe), `do_doc_theo_khe`
# tự điều chỉnh nhiệt độ softmax theo log(n_khe/2), độ phủ câu hỏi và độ nhất quán câu trả lời
# nhằm kéo ECE 13 khe từ 0.6232 xuống <= 0.15 mà không sinh chốt sai tự tin giả khi có nhiễu.
_DO_DOC = 0.21
_NGUONG_RO, _NGUONG_NGHIENG = 0.80, 0.65
# Thêm dấu hiệu thì tổng điểm lớn lên, nên lời hứa "không quá 92%" phải thành một cái trần ghi rõ, không để nó tự trôi.
_TRAN = 0.92

# Giới hạn thông tin lý thuyết của phương pháp xem xoáy đỉnh đầu 3 nhóm (log2(3) ≈ 1.585 bits).
CROWN_MAX_BITS = 1.585
crown_max_bits = CROWN_MAX_BITS
METADATA = {"crown_max_bits": CROWN_MAX_BITS}


def do_doc_theo_khe(n_khe: int, co_tin: int, diem_max: float = 0.0, tong_trong_so: float = 0.0) -> float:
    """Nhiệt độ softmax nghịch đảo động theo số khe ứng viên, độ phủ và độ nhất quán."""
    if n_khe <= 3:
        return _DO_DOC
    scale_n = math.log(n_khe / 2.0) / math.log(13.0 / 2.0)
    cov = min(1.0, max(0.0, (co_tin - 2) / 6.0))
    cons = min(1.0, max(0.0, diem_max / tong_trong_so)) if tong_trong_so > 0 else 1.0
    return _DO_DOC + 0.62 * scale_n * cov * (cons ** 1.2)

# Bốn mốc dưới đây do trang đặt, sách không nêu con số. Sách chỉ dặn (tr. 64) rằng các điều kiểm thêm dùng cho người đã lớn,
# trẻ nhỏ thì chỉ kiểm được bằng ngôi thứ. Mốc 31 tuổi thì theo sách: cung Thân nói về "ngoài 30 tuổi".
_TUOI_TU_XET = 16          # tuổi (âm) bắt đầu tự nhớ được việc học, việc làm của mình
_TUOI_CO_CON_LON = 40      # tuổi mới hỏi được chuyện "con cái chăm sóc mình"
_QUANG_NGAN_NHAT = 5       # một quãng phải dài ít nhất nửa đại vận: sách nói về cả mười năm, vài năm đầu chưa nói được gì
_QUANG_NHIEU_NHAT = 5      # hỏi nhiều nhất năm quãng, lấy các quãng gần đây vì dễ nhớ hơn
_TUOI_HAU_VAN = 31

KHONG_RO = "khong_ro"
KHONG_DUNG = "khong_dung"      # câu chỉ còn một đáp án thì thêm đáp án "không đúng với tôi", để người trả lời nói được điều ngược lại

# Giờ gọi theo việc trong ngày, cho người chỉ nghe kể "sinh lúc gà gáy". Nguồn: «Tử Vi Đẩu Số» bản Đạo Tạng,
# bài 定時刻例 (chép đúng chữ trong bản thư viện): 半夜子刻鷄嗚丑, 平旦寅時日出卯. 食時辰兮屬中己, 午日中未日側眇.
# 黃昏戌兮睡屬亥, 晡時申兮日入酉.
LUC_TRONG_NGAY: list[tuple[str, str, str]] = [
    ("nua_dem", "Nửa đêm", "Tý"), ("ga_gay", "Gà gáy", "Sửu"), ("rang_sang", "Trời rạng sáng", "Dần"),
    ("mat_troi_moc", "Mặt trời mọc", "Mão"), ("bua_sang", "Giờ ăn sáng, trẻ đi học", "Thìn"),
    ("gan_trua", "Gần trưa", "Tỵ"), ("giua_trua", "Giữa trưa", "Ngọ"), ("xe_trua", "Xế trưa", "Mùi"),
    ("xe_chieu", "Xế chiều", "Thân"), ("mat_troi_lan", "Mặt trời lặn", "Dậu"),
    ("chap_toi", "Chập tối, lên đèn", "Tuất"), ("di_ngu", "Đêm, giờ đi ngủ", "Hợi"),
]
_LUC = {ma: chi for ma, _, chi in LUC_TRONG_NGAY}

_S_THIEN_LUONG = {"sach": "Tử Vi Nghiệm Lý", "tac_gia": "Thiên Lương",
                  "trang": "mục «Căn cứ vài yếu điểm nào để quyết định giờ sinh»"}
_S_GIANG_MINH = {"sach": "Tử Vi Giảng Minh", "tac_gia": "Thiên Phúc Vũ Tiến Phúc"}
_S_TOAN_THU = {"sach": "Tử Vi Đẩu Số Toàn Thư", "tac_gia": "tương truyền Trần Đoàn", "trang": "tr. 395, bài 定小兒生時訣"}
_S_DAO_TANG = {"sach": "Tử Vi Đẩu Số (bản Đạo Tạng)", "tac_gia": "khuyết danh", "trang": "bài 論小兒時刻應例"}
_S_VO_LONG = {"sach": "Tử Vi (Vô Long)", "tac_gia": "Vô Long", "trang": "trang tệp 17–19"}
_S_HAM_SO = {"sach": "Tử Vi Hàm Số", "tac_gia": "Nguyễn Phát Lộc"}
_S_TINH_THANH = {"sach": "Tử Vi Đẩu Số Tinh Thành (紫微斗数精成)", "tac_gia": "bản thư viện không ghi tên tác giả", "trang": "trang tệp 21"}


def _nam_am_nay() -> int:
    """Năm âm lịch đang đi. Tên riêng để test ghim được: tuổi và các đại vận đã qua tính từ đây."""
    from engine.tu_vi.from_birth import nam_am_lich_hien_tai
    return nam_am_lich_hien_tai()


# ───────────────────────────── khe giờ và giờ ứng viên ─────────────────────────────

def _khe(luc: datetime) -> datetime:
    """Giờ đại diện của khe giờ chứa `luc`. Một ngày dương có 13 khe: giờ Tý bị nửa đêm cắt đôi, nửa
    sau 23 giờ thuộc lá số của ngày hôm sau («Tử Vi Hàm Số» tr. 8: sinh giờ Tý phải tính qua ngày mới)."""
    if luc.hour == 23:
        return luc.replace(minute=30, second=0, microsecond=0)
    if luc.hour == 0:
        return luc.replace(minute=30, second=0, microsecond=0)
    return luc.replace(hour=(luc.hour + 1) // 2 * 2, minute=0, second=0, microsecond=0)


def _cac_khe(tu: datetime, den: datetime) -> list[datetime]:
    ra: list[datetime] = []
    luc = tu
    while luc <= den:
        k = _khe(luc)
        if k not in ra:
            ra.append(k)
        luc += timedelta(minutes=5)
    k = _khe(den)
    if k not in ra:
        ra.append(k)
    return ra


def _khe_cua_chi(ngay: date, chi: str) -> list[datetime]:
    """Các khe của một giờ (chi) trong ngày dương `ngay`. Giờ Tý có hai khe: đầu ngày và sau 23 giờ."""
    d = datetime(ngay.year, ngay.month, ngay.day)
    i = CHI.index(chi)
    return [d.replace(hour=0, minute=30), d.replace(hour=23, minute=30)] if i == 0 else [d.replace(hour=2 * i)]


def _gio_phut(s: str) -> tuple[int, int]:
    try:
        g, p = (int(x) for x in str(s).split(":")[:2])
    except (ValueError, TypeError):
        raise ValueError(f"giờ phải viết dạng HH:MM, nhận {s!r}") from None
    if not (0 <= g <= 23 and 0 <= p <= 59):
        raise ValueError(f"giờ không có thật: {s!r}")
    return g, p


def _khe_ung_vien(ngay: date, mien: str | None, biet: dict) -> tuple[list[datetime], dict | None]:
    """Danh sách khe giờ còn ngờ, và lời giải thích việc đổi giờ đồng hồ (None nếu không dính)."""
    kieu = (biet or {}).get("kieu") or "khong"
    d0 = datetime(ngay.year, ngay.month, ngay.day)
    if kieu == "khong":
        return _cac_khe(d0, d0.replace(hour=23, minute=59)), None
    if kieu == "luc":
        chi = _LUC.get(biet.get("luc"))
        if not chi:
            raise ValueError(f"không biết lúc {biet.get('luc')!r}")
        # Nghe kể thì lệch một giờ là thường: xét cả khe ngay trước và ngay sau TRONG NGÀY ẤY. Phải lấy theo
        # thứ tự trong ngày chứ không theo tên chi: giờ kề với "gà gáy" là giờ Tý đầu ngày, không phải Tý cuối ngày.
        ca_ngay = _cac_khe(d0, d0.replace(hour=23, minute=59))
        ra: list[datetime] = []
        for k in _khe_cua_chi(ngay, chi):
            i = ca_ngay.index(k)
            ra += [x for x in ca_ngay[max(0, i - 1):i + 2] if x not in ra]
        return sorted(ra), None
    if kieu == "gan":
        # Giấy tờ hay người nhà nói một giờ nhưng còn ngờ. «Tử Vi Nghiệm Lý»: giờ sinh chỉ lầm sang giờ kế bên,
        # nên xét thêm giờ kề gần hơn (nói đúng giữa giờ thì xét cả hai bên): lấy rộng ra mỗi phía một tiếng.
        g1, p1 = _gio_phut(biet.get("gio"))
        moc = d0.replace(hour=g1, minute=p1)
        tu, den = moc - timedelta(hours=1), moc + timedelta(hours=1)
    elif kieu == "khoang":
        g1, p1 = _gio_phut(biet.get("tu"))
        g2, p2 = _gio_phut(biet.get("den") or biet.get("tu"))
        tu, den = d0.replace(hour=g1, minute=p1), d0.replace(hour=g2, minute=p2)
        if den < tu:
            den += timedelta(days=1)          # "từ 11 giờ đêm tới 1 giờ sáng"
        moc = tu
    else:
        raise ValueError(f"kieu phải là 'gan', 'khoang', 'luc' hoặc 'khong', nhận {kieu!r}")
    thong_tin = doi_gio.tra(moc, mien)
    le = timedelta(minutes=LE_DONG_HO_PHUT)
    ra = []
    for tru in [thong_tin["tru"], *thong_tin["khac"]]:
        for k in _cac_khe(doi_gio.gio_lap_la(tu, tru) - le, doi_gio.gio_lap_la(den, tru) + le):
            if k not in ra:
                ra.append(k)
    if not (thong_tin["tru"] or thong_tin["khac"]):
        return sorted(ra), None
    that = doi_gio.gio_lap_la(moc, thong_tin["tru"])
    thong_tin = {**thong_tin, "dong_ho": f"{g1}:{p1:02d}", "gio_lap_la": f"{that.hour}:{that.minute:02d}",
                 "lui_ngay": that.date() != moc.date(), "nguon": doi_gio.NGUON}
    return sorted(ra), thong_tin


def _ung_vien(khe: datetime, gioi: str, ca_gio_ty: bool = False, mien: str | None = None) -> dict:
    """Lập lá số cho một khe giờ và rút ra những nét mà sách dùng để phối kiểm.
    `ca_gio_ty`: khe này gộp cả nửa giờ Tý trước nửa đêm (hai nửa cùng một lá số)."""
    from engine.tu_vi.from_birth import cast_la_so_from_birth

    la = cast_la_so_from_birth(birth_datetime_local=khe.isoformat(timespec="minutes") + "+07:00", gender=gioi)   # khe đã lùi rồi: đừng lùi nữa
    gio = CHI.index(la["hour_branch"])
    m = la["menh_index"]
    cung = {p["branch_index"]: p["name"] for p in la["palaces"]}
    sat = la.get("sat_tinh") or {}
    khong_kiep = any(sat.get(s) in (m, la["than_index"]) for s in ("Địa Không", "Địa Kiếp"))
    dau = khe.hour if khe.minute == 0 else None
    # Một ngày dương có hai nửa giờ Tý thuộc hai lá số khác nhau: phải gọi tên khác nhau, không thì người đọc
    # thấy hai "giờ Tý" mà không biết cái nào là cái nào.
    ten = la["hour_branch"]
    if khe.hour == 23:
        khoang = "23 giờ đến 1 giờ sáng hôm sau" if ca_gio_ty else "23 giờ đến nửa đêm (lá số tính sang ngày hôm sau)"
        ten = ten if ca_gio_ty else "Tý cuối ngày"
    elif khe.hour == 0:
        khoang = "23 giờ đêm hôm trước đến 1 giờ sáng" if ca_gio_ty else "nửa đêm đến 1 giờ sáng"
        ten = ten if ca_gio_ty else "Tý đầu ngày"
    else:
        khoang = f"{dau - 1} đến {dau + 1} giờ"
    giay, mui = doi_gio.tren_giay(khe, mien)
    tuoi = CHI.index(la["year_branch"])
    nam_am = khe.year if (khe.year - 4) % 12 == tuoi else khe.year - 1      # tháng 1, tháng 2 dương trước Tết còn thuộc năm âm cũ
    return {
        "_nam_am": nam_am,
        "_tue_menh": _bo_thai_tue(m, tuoi),
        "_tue_than": _bo_thai_tue(la["than_index"], tuoi),
        "_van": [(nam_am + v["start_age"] - 1, nam_am + v["end_age"] - 1, _thien_thoi(tuoi, v["branch_index"]))
                 for v in la.get("dai_van") or []],
        "ma": khe.isoformat(timespec="minutes"),
        "giay": giay,                  # giờ đồng hồ năm ấy, thứ được điền vào hồ sơ; máy chủ tự lùi lại khi lập lá (ADR-0040)
        "timezone": mui,
        "gio": la["hour_branch"],
        "ten": ten,
        "khoang": khoang,
        "gio_duong": gio % 2 == 0,
        "nhom_gio": ("chinh", "mo", "sinh")[gio % 3],
        "menh": la["menh_branch"],
        "cung_duong": m % 2 == 0,
        "vi_menh": ("chinh", "mo", "sinh")[m % 3],
        "tuoi_duong": la["year_stem"] in _CAN_DUONG,
        "khong_kiep": khong_kiep,
        "than_cu": cung.get(la["than_index"], ""),
        "nhi_hop": cung.get((13 - m) % 12, ""),
        "phoi_khac_menh": m % 4 in (2, 3),
        "chinh_tinh": [s for s, i in (la.get("chinh_tinh") or {}).items() if i == m],
    }


# ───────────────────────────── hai phép tính của «Tử Vi Giảng Minh» ─────────────────────────────

# Vòng Thái Tuế an theo chi của năm sinh, mười hai sao chia bốn bộ tam hợp (tr. 44). Cung của tuổi và hai cung tam hợp với nó
# là bộ Thái Tuế – Quan Phù – Bạch Hổ; lùi dần từng cung là bộ Thiếu Dương – Tử Phù – Phúc Đức, bộ Tang Môn – Tuế Phá –
# Điếu Khách, bộ Thiếu Âm – Long Đức – Trực Phù.
_BO_THAI_TUE = ("thai_tue", "thieu_duong", "tue_pha", "thieu_am")


def _bo_thai_tue(vi_tri: int, chi_tuoi: int) -> str:
    """Cung ở chi `vi_tri` thuộc bộ nào của vòng Thái Tuế, với người có năm sinh ở chi `chi_tuoi`."""
    return _BO_THAI_TUE[(vi_tri - chi_tuoi) % 4]


# "Thiên thời" của một đại vận (tr. 60): so hành của tam hợp tuổi với hành của tam hợp cung mà vận đi tới.
# Bốn tam hợp chỉ có bốn hành, không có Thổ: Thân Tý Thìn thuộc Thủy, Tỵ Dậu Sửu thuộc Kim, Dần Ngọ Tuất thuộc Hỏa, Hợi Mão Mùi thuộc Mộc.
_HANH_TAM_HOP = ("Thủy", "Kim", "Hỏa", "Mộc")                       # theo chi % 4
_SINH = {"Kim": "Thủy", "Thủy": "Mộc", "Mộc": "Hỏa"}
_KHAC = {"Thủy": "Hỏa", "Hỏa": "Kim", "Kim": "Mộc"}


def _thien_thoi(chi_tuoi: int, chi_van: int) -> str:
    t, v = _HANH_TAM_HOP[chi_tuoi % 4], _HANH_TAM_HOP[chi_van % 4]
    if t == v:
        return "dong_hanh"
    if _KHAC.get(t) == v:
        return "khac_xuat"       # tuổi khắc được vận: "thời con người thắng được hoàn cảnh"
    if _KHAC.get(v) == t:
        return "khac_nhap"       # vận khắc tuổi: "công việc gặp khó khăn, dễ bị thất bại"
    if _SINH.get(t) == v:
        return "sinh_xuat"       # tuổi sinh cho vận: "phải mệt nhọc nhiều"
    return "sinh_nhap"           # vận sinh cho tuổi: "làm ăn rất tốt rồi tàn hết", thường gặp Thiên Không


# Điểm của câu trả lời (thuận, khó) cho một quãng đời, theo thế của đại vận. Sách: "Đồng hành và khắc xuất là tốt,
# sinh xuất, sinh nhập và khắc nhập là xấu". Riêng sinh nhập sách tả là lên rồi mới tan, nên người chấm "thuận" không bị tính là trái.
_VAN_DIEM = {"dong_hanh": (1.0, -1.0), "khac_xuat": (1.0, -1.0), "sinh_xuat": (-1.0, 1.0), "khac_nhap": (-1.0, 1.0), "sinh_nhap": (0.0, 1.0)}


# ───────────────────────────── dấu hiệu của sách ─────────────────────────────
# Mỗi hàm chấm nhận (giờ ứng viên, giới, câu trả lời) → số trong [-1, 1], hoặc None khi sách không nói gì
# về giờ ứng viên này. Câu trả lời KHONG_RO luôn là 0.

def _khop(du_doan: str | None, tra_loi: str) -> float | None:
    if du_doan is None:
        return None
    return 1.0 if du_doan == tra_loi else -1.0


def _tinh_net(uv: dict, gioi: str, tl: str) -> float | None:
    return _khop("can_than" if uv["cung_duong"] else "phong_khoang", tl)


def _ngoi_thu_theo_sach(uv: dict, gioi: str) -> tuple[str, ...] | None:
    """Ngôi thứ mà sách gán cho lá này: một hay hai trong 'truong' | 'thu' | 'thu_ganh' (thứ mà gánh việc trưởng)
    | 'truong_nho' (trưởng mà em gánh thay); None khi sách không nói hoặc các bản nói ngược nhau.

    Chép theo «Tử Vi Nghiệm Lý», mục "Căn cứ vài yếu điểm nào để quyết định giờ sinh", các dòng a–i và đoạn văn
    đứng ngay trước ("người âm nam sanh giờ dương ở cung dương là trưởng nam chính xác, nhưng người âm nam sanh
    giờ dương ở cung âm là người thứ thay trưởng lo toan mọi việc gia đình cũng là trưởng hình thức").
    """
    gd, cd, kk = uv["gio_duong"], uv["cung_duong"], uv["khong_kiep"]
    chung = ("truong",) if gd else ("thu",)      # "giờ dương là trưởng, giờ âm là thứ"
    if gioi == "nam":
        if uv["tuoi_duong"]:
            return chung                                         # a
        if gd and cd:
            return ("truong",)                                   # b: "trưởng nam chính xác"
        if gd and not cd:
            # c (có Không Kiếp): "con thứ thay trưởng lo toan mọi việc gia đình". Không có Không Kiếp thì Thiên Lương
            # vẫn gọi là "thứ thay trưởng", còn «Tử Vi Giảng Minh» tr. 62 gọi thẳng là "con cả": nhận cả hai.
            return ("thu_ganh",) if kk else ("truong", "thu_ganh")
        if cd and kk:
            return ("truong_nho",)                               # d: "trưởng bất lực nhờ con thứ thay chân lo liệu"
        if not cd:
            return ("thu_ganh",)                                 # e: "thứ nam bao bọc cả gia đình"
        return chung                                             # âm nam, giờ âm, cung dương, không Không Kiếp: sách không kể riêng
    if uv["tuoi_duong"]:
        return chung                                             # g, i
    return None   # âm nữ (dòng h): bản của Thiên Lương và bản chép lại của Vô Long nói ngược nhau, nên không hỏi


_GOC_NGOI = {"truong": "truong", "truong_nho": "truong", "thu": "thu", "thu_ganh": "thu"}


def _ngoi_thu(uv: dict, gioi: str, tl: str) -> float | None:
    dd = _ngoi_thu_theo_sach(uv, gioi)
    if dd is None:
        return None
    if tl in dd:
        return 1.0
    # cùng là con đầu (hay cùng là con thứ) nhưng khác chuyện ai gánh việc nhà: hợp một nửa
    return 0.5 if _GOC_NGOI.get(tl) in {_GOC_NGOI[d] for d in dd} else -1.0


def _suc_voc(uv: dict, gioi: str, tl: str) -> float | None:
    return _khop(uv["vi_menh"], tl)


# «Tử Vi Giảng Minh» tr. 41–42 kể đủ sáu thế của Mạng với cung nhị hợp: Bào, Tử, Ách, Nô, Điền, Phụ. Thế với cung Ách
# ("tai ách hay không là do hành động của mình") không phải điều hỏi ra được, nên để trống; năm thế còn lại đều hỏi.
_NHI_HOP = {"Phụ Mẫu": "duoc_cha_me", "Huynh Đệ": "lo_anh_em", "Tử Tức": "duoc_con", "Nô Bộc": "duoc_nguoi_duoi", "Điền Trạch": "tu_lap"}


def _nhi_hop(uv: dict, gioi: str, tl: str) -> float | None:
    return _khop(_NHI_HOP.get(uv["nhi_hop"]), tl)


def _ne_vo(uv: dict, gioi: str, tl: str) -> float | None:
    if gioi != "nam":
        return None   # sách chỉ nói về người chồng
    return _khop("co" if (uv["phoi_khac_menh"] or uv["than_cu"] == "Phu Thê") else "khong", tl)


def _xoay(uv: dict, gioi: str, tl: str) -> float | None:
    # Sách chia đều ba nhóm giờ, mà ngoài đời chỉ vài người trong một trăm có hai xoáy. Vậy "một xoáy"
    # không phân biệt được gì; chỉ câu trả lời "hai xoáy" mới mang tin. Ba sách xếp hai xoáy vào Thìn Tuất
    # Sửu Mùi, riêng bản Đạo Tạng xếp vào Dần Thân Tỵ Hợi; cả bốn đều nói Tý Ngọ Mão Dậu là một xoáy.
    if tl != "hai":
        return 0.0
    return {"mo": 1.0, "sinh": 0.25, "chinh": -1.0}[uv["nhom_gio"]]


def _tue_menh(uv: dict, gioi: str, tl: str) -> float | None:
    return _khop(uv["_tue_menh"], tl)


def _tue_than(uv: dict, gioi: str, tl: str) -> float | None:
    return _khop(uv["_tue_than"], tl)


_THAN_CU = {"Mệnh": "menh", "Phu Thê": "phoi", "Quan Lộc": "quan", "Tài Bạch": "tai", "Thiên Di": "di", "Phúc Đức": "phuc"}


def _than_cu(uv: dict, gioi: str, tl: str) -> float | None:
    if gioi == "nam" and uv["than_cu"] == "Phu Thê":
        return None   # với nam, Thân ở cung Phối đã được hỏi ở câu nể vợ; hỏi nữa là tính một điều hai lần
    return _khop(_THAN_CU.get(uv["than_cu"]), tl)


# Bốn bộ của vòng Thái Tuế (tr. 44–45). Câu về Mệnh giữ cả nét người lẫn chuyện đạt ý nguyện. Câu về Thân chỉ giữ phần
# "cái quả của hành động mình" (tr. 47): sách cho ví dụ Mạng bộ Thái Tuế, Thân bộ Tuế Phá là người "trọn đời có tư cách"
# mà ngoài 30 tuổi "không đạt được mong ước", tức là tư cách đi theo Mệnh, còn Thân nói việc mình làm đi tới đâu.
_TUE_MENH_LUA_CHON = [
    ("thai_tue", "Có lý tưởng, ngay thẳng, đàng hoàng; dễ thành đạt, được làm việc hợp sở thích; được người chung quanh mến trọng"),
    ("thieu_duong", "Sáng dạ, hay ganh đua, muốn giành phần hơn; hễ dùng mẹo để hơn người thì được rồi cũng mất"),
    ("tue_pha", "Hay chống đối, hay đi ngược; khó đạt điều mình mong, thường phải làm việc không đúng ý; bù lại thông minh, tháo vát"),
    ("thieu_am", "Hay ở thế làm cho người khác, phụ thuộc người khác; việc thường thành nhưng phần mình hưởng không xứng; bù lại đời sống an lành"),
]
_TUE_THAN_LUA_CHON = [
    ("thai_tue", "Việc dễ thành, đạt được điều mình mong; được làm việc hợp sở thích"),
    ("thieu_duong", "Hay phải ganh đua để giành phần hơn; hễ dùng mẹo để hơn người thì được rồi cũng mất, làm việc ngay lành thì yên"),
    ("tue_pha", "Khó đạt điều mình mong; thường phải làm việc không đúng ý mình"),
    ("thieu_am", "Việc thường thành nhưng phần mình hưởng không xứng với công; bù lại đời sống an lành"),
]
_TUE_NGUON = [
    {**_S_GIANG_MINH, "trang": "44–45", "thuat": True,
     "cau": "Mạng rơi vào một trong bốn bộ tam hợp của vòng Thái Tuế thì mang nghĩa chung của bộ ấy. Bộ Thái Tuế: người có lý tưởng, "
            "ngay thẳng, dễ thành đạt, làm việc hợp sở thích, được mến trọng. Bộ Thiếu Dương: sáng suốt nhưng hay cạnh tranh, lấn người "
            "để chiếm phần hơn; lấn bằng cách gian thì thành cũng hỏng, làm việc ngay lành thì vận mạng yên. Bộ Tuế Phá: hay chống đối, "
            "khó đạt chí nguyện, thường làm việc không đúng sở nguyện, nhưng thông minh, tháo vát. Bộ Thiếu Âm: thế người làm công hay "
            "phụ thuộc, làm thành công mà không được hưởng tương xứng, bù lại được an lành."},
    {**_S_GIANG_MINH, "trang": "47", "thuat": True,
     "cau": "Thân cũng thuộc một trong bốn bộ ấy và có nghĩa như ở Mạng, thêm ý là cái quả của việc mình làm và thời gian ngoài 30 tuổi. "
            "Ví dụ: Mạng bộ Thái Tuế mà Thân bộ Tuế Phá thì trọn đời có tư cách, ba mươi năm đầu tự hào về sứ mạng, về sau buồn vì "
            "không đạt mong ước; Mạng bộ Tuế Phá mà Thân bộ Thái Tuế thì tuổi trẻ chống đối, ngoài 30 tuổi đạt sở nguyện. "
            "Bộ Thái Tuế không tự nhiên cho ai ngôi vị cao trong xã hội, nó chỉ nói về nhân cách, lý tưởng và việc đạt sở nguyện trong nghề."},
    {**_S_GIANG_MINH, "trang": "64", "thuat": True,
     "cau": "Năm bước kiểm giờ là đủ, không cần xét tới vòng Thái Tuế và các đại vận; khi cần thì xét thêm."},
]

DAU_HIEU: list[dict] = [
    {
        "ma": "tinh_net", "trong_so": 2.0, "cham": _tinh_net,
        "cau": "Trong việc hằng ngày và chuyện tiền bạc, bạn gần với kiểu nào hơn?",
        "lua_chon": [("can_than", "Cẩn thận, chặt chẽ, có thứ tự, tiêu tiền dè dặt"),
                     ("phong_khoang", "Rộng rãi, dễ dãi, thoáng tay, làm việc không câu nệ")],
        "vi_sao": "Lệch một giờ thì cung Mệnh nhảy sang cung bên cạnh, từ cung dương sang cung âm hoặc ngược lại. "
                  "Sách coi đây là điều kiện chính để định giờ.",
        "nguon": [
            {**_S_THIEN_LUONG, "cau": "Điều kiện tiên quyết căn bản là Mệnh đặt ở cung dương hay âm… những cung dương… "
                                      "người ngồi đó phải là người chặt chẽ cẩn thận, trái lại cung âm là người phóng khoáng rộng rãi."},
            {**_S_GIANG_MINH, "trang": "63", "cau": "Giờ Thìn, Mạng ở Sửu, cung Âm, là người rộng rãi, đãi đàng không tiếc, làm việc buông thả, "
                                                   "thiếu cẩn thận. Sinh giờ Tỵ, Mạng ở Tý, cung Dương, là người cẩn thận, có thứ tự, tiêu tiền thận trọng."},
        ],
    },
    {
        "ma": "ngoi_thu", "trong_so": 1.0, "cham": _ngoi_thu,
        "cau": "Trong các anh chị em ruột, bạn ở vai nào?",
        "lua_chon": [("truong", "Con đầu lòng"),
                     ("thu", "Con thứ hoặc con út"),
                     ("thu_ganh", "Con thứ, nhưng việc nhà mình gánh như con trưởng"),
                     ("truong_nho", "Con đầu lòng, nhưng việc nhà các em gánh thay")],
        "vi_sao": "Hai giờ liền nhau thì một giờ dương, một giờ âm. Sách lấy giờ dương là trưởng, giờ âm là thứ, "
                  "rồi xét thêm tuổi âm hay dương và sao Địa Không, Địa Kiếp.",
        "nguon": [
            {**_S_THIEN_LUONG, "cau": "Theo luật âm dương thì giờ dương là trưởng, giờ âm là thứ. Nhưng còn nhiều chi tiết ngoắt "
                                      "nghéo như dương nam, dương nữ, âm nam, âm nữ, cung dương cung âm và Không Kiếp chi phối."},
            {**_S_GIANG_MINH, "trang": "62", "cau": "Giờ sinh Dương (Thìn) là con cả – Giờ sinh Âm (Tỵ) là con thứ."},
            {**_S_VO_LONG, "cau": "Cách tính này của cụ Thiên Lương, cá nhân tôi tìm thấy nhiều trường hợp không đúng, "
                                  "nên cũng chỉ tương đối mà thôi."},
        ],
    },
    {
        "ma": "suc_voc", "trong_so": 1.0, "cham": _suc_voc,
        "cau": "Ba nét sau, nét nào gần bạn nhất?",
        "lua_chon": [("sinh", "Tự hào, thích được đề cao, hay khoe; khoẻ, ít bệnh, vóc người nhỏ"),
                     ("chinh", "Cương nghị, khảng khái, cứng rắn; sức khoẻ đầy đủ"),
                     ("mo", "Mềm dẻo, biết thân biết phận, không muốn phiền ai; hay đau yếu")],
        "vi_sao": "Mười hai cung chia ba nhóm: Dần Thân Tỵ Hợi, Tý Ngọ Mão Dậu, Thìn Tuất Sửu Mùi. "
                  "Hai giờ liền nhau thì Mệnh rơi vào hai nhóm khác nhau.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "42", "cau": "Mạng ở Tứ Sinh – Có lòng tự hào cao, có tánh khoe khoang, ưa được đề cao, có sức khoẻ, "
                                                   "ít bệnh, mặc dù thường có tầm vóc nhỏ. Mạng ở Tứ Chính – Cương nghị, khảng khái, cứng rắn… "
                                                   "Mạng ở Tứ Mộ – Mềm dẻo, biết thân phận; không muốn phiền nhiễu ai; thiếu sức khoẻ, hay bị bệnh."},
        ],
    },
    {
        "ma": "nhi_hop", "trong_so": 0.7, "cham": _nhi_hop, "loc": True,
        "tuoi_dap_an": {"duoc_con": _TUOI_CO_CON_LON, "duoc_nguoi_duoi": _TUOI_TU_XET, "tu_lap": _TUOI_TU_XET},
        "cau": "Trong các điều sau, điều nào đúng với bạn hơn?", "cau_mot": "Điều sau có đúng với bạn không?",
        "lua_chon": [("duoc_cha_me", "Mình được cha mẹ hết sức chăm lo"),
                     ("lo_anh_em", "Mình là người chăm lo cho anh chị em"),
                     ("duoc_con", "Mình được con cái kính yêu, chăm sóc"),
                     ("duoc_nguoi_duoi", "Mình được bạn bè, người dưới tay quý mến và giúp đỡ rất nhiều"),
                     ("tu_lap", "Mình phải tự tay gây dựng cơ nghiệp, không trông được vào của ông cha để lại")],
        "vi_sao": "Sách xét cung Mệnh nhận từ cung nào, hay đem cho cung nào trong cặp cung nhị hợp. Tùy giờ sinh, cung ấy là "
                  "cha mẹ, anh em, con cái, người dưới tay hay nhà đất.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "63", "cau": "Sinh giờ Thìn, Mạng sinh xuất cho Bào, người chăm lo anh em – Sinh giờ Tỵ, Mạng được "
                                                   "Phụ Mẫu, sinh nhập, người được cha mẹ hết sức chăm lo."},
            {**_S_GIANG_MINH, "trang": "41–42", "thuat": True,
             "cau": "Mạng với cung nhị hợp có sáu thế: lo nghĩ nhiều vì anh em; được con cái kính yêu, phụng dưỡng; tai ách nặng nhẹ do việc "
                    "mình làm; được người dưới tay mến và giúp nhiều; phải tự tay lập nghiệp, không mong tiền nhân để lại; được cha mẹ cưng chiều."},
        ],
    },
    {
        "ma": "ne_vo", "trong_so": 0.7, "cham": _ne_vo, "chi_gioi": "nam",
        "cau": "Nếu đã lập gia đình: trong nhà, bạn có hay nhường, nể vợ không?",
        "lua_chon": [("co", "Có, phần nhiều việc nghe theo vợ"), ("khong", "Không, việc lớn mình quyết")],
        "vi_sao": "Sách so tam hợp của cung Phối với tam hợp của cung Mệnh, và xem Thân có đóng ở cung Phối không.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "63–64", "cau": "Sinh giờ Thìn, tam hợp Phối là Mộc không khắc được tam hợp Mạng là Kim, vậy là người "
                                                      "không sợ vợ. Còn sinh giờ Tỵ, có Thân cư Thê, là người sợ vợ."},
        ],
    },
    {
        "ma": "xoay", "trong_so": 0.4, "cham": _xoay, "tuy_chon": True,
        "crown_max_bits": CROWN_MAX_BITS,
        "cau": "Đỉnh đầu bạn có mấy xoáy tóc?",
        "lua_chon": [("mot", "Một xoáy"), ("hai", "Hai xoáy")],
        "vi_sao": "Bài quyết cổ định giờ cho trẻ mới sinh. Các bản sách chép khác nhau, và người hai xoáy vốn hiếm, "
                  "nên câu này chỉ có sức nặng khi bạn có hai xoáy.",
        "nguon": [
            {**_S_TOAN_THU, "cau": "子午卯酉單頂門,或偏左邊二三分,寅申巳亥亦單頂,偏居右去始為真,辰戌丑未是雙頂"},
            {**_S_DAO_TANG, "cau": "子午卯酉向父生, 人物小巧頂中平. 寅申巳亥雙頂定… 辰戌丑未還偏頂…"},
            {**_S_VO_LONG, "cau": "Không hiểu tại sao hai cách tính này lại trái nghịch nhau?!"},
        ],
    },
    # ── lớp thêm: sách nói năm bước trên là đủ, ba điều dưới đây xét thêm khi cần ──
    {
        "ma": "tue_menh", "trong_so": 0.6, "cham": _tue_menh, "loc": True, "nhom": "them", "tu_tuoi": _TUOI_TU_XET,
        "tien_to": "Hồi trẻ", "cau": "Hồi còn trẻ, trước khoảng 30 tuổi, nét nào giống bạn nhất?",
        "cau_mot": "Hồi còn trẻ, trước khoảng 30 tuổi, nét sau có giống bạn không?",
        "cau_tre": "Từ trước tới nay, nét nào giống bạn nhất?", "cau_tre_mot": "Từ trước tới nay, nét sau có giống bạn không?",
        "lua_chon": _TUE_MENH_LUA_CHON,
        "vi_sao": "Sách chia mười hai cung thành bốn bộ ba theo năm sinh, gọi là vòng Thái Tuế. Cung Mệnh rơi vào bộ nào thì người ấy mang "
                  "nét của bộ ấy; lệch một giờ thì cung Mệnh sang bộ khác. Đây là nét về nhân cách và việc làm có hợp ý mình không, "
                  "không phải địa vị cao hay thấp.",
        "nguon": _TUE_NGUON,
    },
    {
        "ma": "tue_than", "trong_so": 0.6, "cham": _tue_than, "loc": True, "nhom": "them", "tu_tuoi": _TUOI_HAU_VAN,
        "tien_to": "Ngoài 30 tuổi", "cau": "Còn từ ngoài 30 tuổi tới nay, việc bạn làm thường đi tới kết quả nào?",
        "cau_mot": "Còn từ ngoài 30 tuổi tới nay, điều sau có đúng với việc bạn làm không?",
        "lua_chon": _TUE_THAN_LUA_CHON,
        "vi_sao": "Cung Thân cũng rơi vào một trong bốn bộ của vòng Thái Tuế. Sách đọc nó như ở Mệnh, nhưng là nói về kết quả việc mình làm "
                  "và về quãng đời ngoài 30 tuổi. Sinh giờ dương thì Thân cùng bộ với Mệnh, trước sau như một; sinh giờ âm thì Thân ở bộ "
                  "đối nghịch, ngoài 30 tuổi đổi khác.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "47", "thuat": True,
             "cau": "Thân đóng ở Mệnh, Tài, Quan thì cùng tam hợp của vòng Thái Tuế với Mạng; ở Phối, Thiên Di hay Phúc thì ở tam hợp đối kháng: "
                    "Mạng bộ Thái Tuế thì Thân bộ Tuế Phá, Mạng bộ Thiếu Dương thì Thân bộ Thiếu Âm, và ngược lại."},
            *_TUE_NGUON[:2],
        ],
    },
    {
        "ma": "than_cu", "trong_so": 0.5, "cham": _than_cu, "loc": True, "nhom": "them", "tu_tuoi": _TUOI_HAU_VAN,
        "tien_to": "Ngoài 30 tuổi", "cau": "Từ ngoài 30 tuổi, đời bạn nặng về bên nào nhất?",
        "cau_mot": "Từ ngoài 30 tuổi tới nay, điều sau có đúng với đời bạn không?",
        "lua_chon": [("menh", "Trước sau như một: không khác mấy so với hồi trẻ"),
                     ("phoi", "Gắn chặt với vợ (chồng), chịu ảnh hưởng nhiều của người ấy"),
                     ("quan", "Nặng về công việc, nghề nghiệp"),
                     ("tai", "Nặng về chuyện tiền bạc"),
                     ("di", "Nặng về giao thiệp, bạn bè, việc ngoài xã hội"),
                     ("phuc", "Nặng về họ hàng và việc phúc đức")],
        "vi_sao": "Cung Thân đóng ở đâu là do giờ sinh: lệch một giờ thì Thân sang cung khác. Sách nói việc lớn của quãng đời ngoài "
                  "30 tuổi thường dính tới cung ấy. Sách không xếp điều này vào các bước kiểm giờ; trang hỏi thêm vì nó đổi theo từng giờ.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "149", "thuat": True,
             "cau": "Cung Thân chỉ về hậu vận, ngoài 30 tuổi. Thân đóng cung nào thì biến cố của hậu vận thường liên quan tới cung ấy: ở Phối "
                    "thì kết chặt với người phối ngẫu, ở Quan thì nặng công việc, ở Tài thì nặng chuyện tiền bạc, ở Di thì nặng giao thiệp và "
                    "bạn bè, ở Phúc thì nặng phúc đức và họ hàng. Thân Mạng đồng cung thì tiền vận, hậu vận như nhau."},
            {**_S_HAM_SO, "trang": "41", "thuat": True,
             "cau": "Mệnh Thân đồng cung thì tính nết ít đổi; khác cung thì đổi nhiều từ 30 tuổi trở đi. Thân ở cung nào thì cung ấy thêm quan trọng."},
        ],
    },
]

# Điều sách có ghi mà máy không dùng để chấm: ghi ra cho người đọc biết, không bỏ.
SACH_CON_GHI: list[dict] = [
    {"y": "Lúc lọt lòng: sinh giờ Tý Ngọ Mão Dậu thì ngửa mặt lên, Dần Thân Tỵ Hợi thì nằm nghiêng, "
          "Thìn Tuất Sửu Mùi thì úp mặt. «Tinh Thành» (trang tệp 21) thì lấy thói quen nằm ngủ: thích nằm ngửa, nằm nghiêng, nằm sấp.",
     "nguon": {**_S_TOAN_THU, "cau": "子午卯酉面向天,寅申巳亥側身眠,辰戌丑未臉伏地"},
     "vi_sao_khong_cham": "Hiểu là lúc lọt lòng thì ít ai còn người kể lại, và phần lớn trẻ sinh ra đều úp mặt. Hiểu là thói quen nằm ngủ "
                          "thì chưa có số đo ngoài đời (bao nhiêu người quen nằm ngửa, nghiêng, sấp) để biết câu trả lời nào mang tin."},
    {"y": "So đầu ngón út với ngấn ngang của đốt trên cùng ngón đeo nhẫn: đầu ngón út cao hơn ngấn là sinh giờ Tý Ngọ Mão Dậu, "
          "ngang ngấn là Dần Thân Tỵ Hợi, thấp hơn ngấn là Thìn Tuất Sửu Mùi.",
     "nguon": {**_S_TINH_THANH, "thuat": True,
               "cau": "Lấy đầu ngón út so với ngấn ngang đốt đầu ngón đeo nhẫn mà chia ba nhóm giờ. Xét trên thực tế, phép này và phép xem "
                      "xoáy tóc sát hơn các phép còn lại."},
     "vi_sao_khong_cham": "Mới thấy ở một cuốn sách, và chưa có số đo ngoài đời (bao nhiêu người ngón út cao, ngang, thấp) để biết câu trả lời "
                          "nào mang tin."},
    {"y": "Hai sách khác tính ngôi thứ theo lối khác hẳn. Sách Vô Long xét sao ở cung Mệnh: có Thiên Khôi ở Mệnh hay ở hai cung tam hợp thì "
          "làm trưởng; có Thiên Việt ở Mệnh hay cung đối diện thì nếu là trưởng sẽ là con một, hoặc trên có chị mà dưới không có em, "
          "không thì là em. «Tinh Thành» đếm lần sinh theo nhóm giờ: sinh giờ Tý Ngọ Mão Dậu thì nam là con thứ 1, 4, 7, nữ là con thứ "
          "2, 5, 8; Thìn Tuất Sửu Mùi thì nam 2, 5, 8, nữ 3, 6, 9; Dần Thân Tỵ Hợi thì nam 3, 6, 9, nữ 1, 4, 7.",
     "nguon": {**_S_VO_LONG, "trang": "trang tệp 19–20", "thuat": True,
               "cau": "Thiên Khôi tọa Mệnh hay tam hợp chiếu thì vẫn làm trưởng, bất kể sao gì thủ. Thiên Việt tọa Mệnh hay trực xung: nếu làm "
                      "trưởng thì là con một hoặc trên có chị, dưới không có em; không thì là em thứ hoặc em út."},
     "vi_sao_khong_cham": "Ba sách nói ba lối và có khi chỉ ngược nhau. Chẳng hạn nữ tuổi dương sinh giờ Tý: lối giờ âm, giờ dương cho là con "
                          "trưởng, lối đếm của «Tinh Thành» cho là con thứ 2, 5 hoặc 8. Chưa có căn cứ để phân xử, nên câu hỏi về ngôi thứ "
                          "vẫn chấm theo «Tử Vi Nghiệm Lý» và «Tử Vi Giảng Minh»; hai lối kia ghi lại để người đọc tự so."},
    {"y": "Mỗi giờ chia ba phần đầu, giữa, cuối; mỗi phần ứng với việc cha hay mẹ mất trước.",
     "nguon": {**_S_DAO_TANG, "trang": "bài 命星時刻度數總論", "cau": "子時上四刻, 先刻母… 子時中四刻, 無尅破… 子時下四刻, 先尅父."},
     "vi_sao_khong_cham": "Bảng 36 mục trong bản chữ máy đọc được mới có 21 mục; chưa soát đủ thì chưa dùng."},
    {"y": "Xét hình dáng, tính nết theo sao đóng ở cung Mệnh và bệnh theo cung Tật Ách của từng lá.",
     "nguon": {"sach": "Tử Vi Chỉ Nam", "tac_gia": "Song An Đỗ Văn Lưu", "trang": "phần II, trang tệp 3",
               "cau": "Căn cứ vào tính chất các sao thủ chiếu mệnh và cung Ách, xem tính tình, vóc dáng khả năng…"},
     "vi_sao_khong_cham": "Phần này cần đọc trọn lá. Hãy mở từng lá ứng viên ở dưới mà so."},
]


# ───────────────────────────── hỏi và chấm ─────────────────────────────

_VAN_VI_SAO = ("Lệch một giờ thì cung Mệnh đổi, nên mười năm nào đi qua cung nào cũng đổi theo. Sách so hành của bộ ba tuổi với hành của "
               "bộ ba cung mà vận đi tới: cùng hành, hoặc tuổi khắc được vận, là quãng thuận; tuổi sinh cho vận thì mệt nhọc, việc hay hỏng "
               "lúc đầu; vận khắc tuổi thì dễ thất bại; vận sinh cho tuổi thì làm ăn lên rồi tan. Sách coi đây là phần kiểm thêm, "
               f"dùng cho người đã lớn. Trang chỉ hỏi những quãng từ {_TUOI_TU_XET} tuổi âm (chừng {_TUOI_TU_XET - 1} tuổi tròn), "
               f"dài ít nhất {_QUANG_NGAN_NHAT} năm.")
_VAN_NGUON = [
    {**_S_GIANG_MINH, "trang": "60", "thuat": True,
     "cau": "Biết đại vận tốt xấu có ba yếu tố, mạnh nhất là thiên thời: so hành của tam hợp tuổi với hành của tam hợp đại vận. "
            "Đồng hành và khắc xuất là tốt; sinh xuất, sinh nhập và khắc nhập là xấu."},
    {**_S_GIANG_MINH, "trang": "61", "thuat": True,
     "cau": "Yếu tố đại vận cũng dùng được để kiểm lại giờ sinh, vì đại vận khởi từ cung Mạng mà cung Mạng do giờ sinh định."},
    {**_S_GIANG_MINH, "trang": "64", "thuat": True,
     "cau": "Khi cần xét thêm: đại vận trong tam hợp Thái Tuế là tốt, đại vận khắc nhập là xấu, đại vận gặp Thiên Không là tan tác, suy thoái nặng."},
]
_VAN_LUA_CHON = [("thuan", "Thuận: làm đâu được đấy, thắng được hoàn cảnh"),
                 ("kho", "Khó: vất vả, hay hỏng việc, hoặc đang lên rồi mất gần hết")]


def _dau_hieu_van(ung_vien: list[dict], nam_nay: int, nam_sinh: int) -> list[dict]:
    """Mỗi quãng năm đã qua thành một câu hỏi "thuận hay khó". Trong một quãng, mỗi giờ ứng viên đứng yên ở một đại vận."""
    tu = min(uv["_nam_am"] for uv in ung_vien) + _TUOI_TU_XET - 1
    moc = sorted({a for uv in ung_vien for a, _, _ in uv["_van"] if tu < a <= nam_nay} | {tu})
    quang: list[dict] = []
    for i, a in enumerate(moc):
        b = moc[i + 1] - 1 if i + 1 < len(moc) else nam_nay
        diem = tuple(next((_VAN_DIEM[the] for x, y, the in uv["_van"] if x <= a <= y), None) for uv in ung_vien)
        if quang and quang[-1]["diem"] == diem:
            quang[-1]["den"] = b               # sang vận mới mà thế thuận, khó của mọi giờ vẫn như cũ: gộp thành một quãng
        else:
            quang.append({"tu": a, "den": b, "diem": diem})

    def trai_nhau(diem: tuple) -> bool:
        """Có câu trả lời mà giờ này hợp, giờ kia trái. "Khó" với "lên rồi tan" chỉ lệch nhau nửa vời thì không đem hỏi."""
        co = [d for d in diem if d is not None]
        return any(max(d[i] for d in co) > 0 > min(d[i] for d in co) for i in (0, 1)) if co else False

    quang = [q for q in quang if q["den"] - q["tu"] + 1 >= _QUANG_NGAN_NHAT and trai_nhau(q["diem"])][-_QUANG_NHIEU_NHAT:]
    ra = []
    for q in quang:
        theo_ma = {uv["ma"]: d for uv, d in zip(ung_vien, q["diem"])}

        def cham(uv: dict, gioi: str, tl: str, _d: dict = theo_ma) -> float | None:
            d = _d.get(uv["ma"])
            return None if d is None else {"thuan": d[0], "kho": d[1]}.get(tl, 0.0)

        toi_nay = q["den"] == nam_nay
        ten = f"Từ {q['tu']} tới nay" if toi_nay else f"{q['tu']}–{q['den']}"
        luc = f"từ lúc bạn chừng {q['tu'] - nam_sinh} tuổi" if toi_nay else f"lúc bạn chừng {q['tu'] - nam_sinh}–{q['den'] - nam_sinh} tuổi"
        ra.append({
            "ma": f"van_{q['tu']}_{q['den']}", "cham": cham, "nhom": "them", "tien_to": ten,
            # mỗi quãng là một câu tự chấm, dễ lệch: cả nhóm không nặng quá 1,2 điểm, kém hẳn dấu hiệu chính (2 điểm)
            "trong_so": round(min(0.5, 1.2 / len(quang)), 2),
            "cau": f"{'Từ năm ' + str(q['tu']) + ' tới nay' if toi_nay else 'Quãng ' + ten} ({luc}), việc học, việc làm của bạn nhìn chung thế nào?",
            "lua_chon": _VAN_LUA_CHON, "vi_sao": _VAN_VI_SAO, "nguon": _VAN_NGUON,
        })
    return ra


def _bo_dap_an(d: dict, bo: set[str]) -> dict:
    """Bản của dấu hiệu `d` khi vài đáp án chưa tới tuổi hỏi: bỏ các đáp án ấy, và giờ ứng viên nào được sách gán một trong số đó
    thì coi như sách chưa nói gì về giờ ấy (không cộng, không trừ), chứ không tính là trái."""
    goc = d["cham"]

    def cham(uv: dict, gioi: str, tl: str) -> float | None:
        if any((goc(uv, gioi, g) or 0) > 0 for g in bo):
            return None
        return goc(uv, gioi, tl)

    return {**d, "cham": cham, "lua_chon": [(g, n) for g, n in d["lua_chon"] if g not in bo]}


def _tuoi_am(ung_vien: list[dict]) -> int:
    return _nam_am_nay() - max(uv["_nam_am"] for uv in ung_vien) + 1


def _dau_hieu_cua(ung_vien: list[dict], gioi: str, nam_sinh: int) -> list[dict]:
    """Mọi dấu hiệu dùng được cho lần hỏi này: bảng DAU_HIEU (bỏ câu và đáp án chưa tới tuổi hỏi) rồi tới các quãng đại vận đã qua."""
    nam_nay = _nam_am_nay()
    tuoi = _tuoi_am(ung_vien)
    ra = []
    for d in DAU_HIEU:
        if (d.get("chi_gioi") and d["chi_gioi"] != gioi) or tuoi < d.get("tu_tuoi", 0):
            continue
        chua_toi = {g for g, t in (d.get("tuoi_dap_an") or {}).items() if tuoi < t}
        if chua_toi:
            d = _bo_dap_an(d, chua_toi)
        if "cau_tre" in d and tuoi < _TUOI_HAU_VAN:      # chưa tới 31 tuổi thì không có câu "ngoài 30 tuổi" đi kèm: hỏi thẳng, bỏ chữ "hồi trẻ"
            d = {**d, "cau": d["cau_tre"], "cau_mot": d["cau_tre_mot"], "tien_to": None}
        ra.append(d)
    return ra + (_dau_hieu_van(ung_vien, nam_nay, nam_sinh) if tuoi >= _TUOI_TU_XET else [])


def _thuong(s: str) -> str:
    return s[:1].lower() + s[1:]


def _lua_chon_cua(d: dict, ung_vien: list[dict], gioi: str) -> tuple[str, list[tuple[str, str, str]]]:
    """Lời hỏi và các đáp án đem hỏi: (giá trị, chữ trên nút chọn, chữ ghi ở phần kết quả).

    Dấu hiệu nhiều đáp án (`loc`) chỉ đưa đáp án mà sách gán cho ít nhất một giờ còn ngờ: phép của sách là so mấy lá với nhau,
    đáp án của giờ không xét chỉ làm rối. Còn đúng một đáp án thì thành câu hỏi có, không về chính điều ấy."""
    if not d.get("loc"):
        return d["cau"], [(g, n, n) for g, n in d["lua_chon"]]
    co = [(g, n, n) for g, n in d["lua_chon"] if any((d["cham"](uv, gioi, g) or 0) > 0 for uv in ung_vien)]
    if len(co) != 1:
        return d["cau"], co
    g, n, _ = co[0]
    return f"{d['cau_mot']} «{n}»", [(g, "Đúng", n), (KHONG_DUNG, "Không đúng", f"Không đúng với câu «{n}»")]


def _cau_hoi(ung_vien: list[dict], gioi: str, dau_hieu: list[dict]) -> list[dict]:
    """Chỉ hỏi câu mà các giờ ứng viên trả lời KHÁC nhau theo sách. Khoá `_kq` (chữ ghi ở phần kết quả) không gửi ra ngoài."""
    ra = []
    for d in dau_hieu:
        cau, lua = _lua_chon_cua(d, ung_vien, gioi)
        tach = False
        for gia_tri, _, _ in lua:
            diem = {d["cham"](uv, gioi, gia_tri) for uv in ung_vien}
            if len({x for x in diem if x is not None}) > 1 or (None in diem and len(diem) > 1):
                tach = True
                break
        if not tach:
            continue
        ra.append({
            "ma": d["ma"], "cau": cau, "vi_sao": d["vi_sao"], "nguon": d["nguon"],
            "tuy_chon": bool(d.get("tuy_chon")), "nhom": d.get("nhom", "chinh"),
            "lua_chon": [{"gia_tri": g, "nhan": n} for g, n, _ in lua]
                        + [{"gia_tri": KHONG_RO, "nhan": "Khó nói, không nghiêng bên nào"}],
            "_kq": {g: kq for g, _, kq in lua},
        })
    return ra


def _cham(ung_vien: list[dict], gioi: str, cau_hoi: list[dict], tra_loi: dict, dau_hieu: list[dict]) -> dict:
    theo_ma = {d["ma"]: d for d in dau_hieu}
    nhan_cua = {c["ma"]: c["_kq"] for c in cau_hoi}
    diem = {uv["ma"]: 0.0 for uv in ung_vien}
    ly_do: dict[str, list[dict]] = {uv["ma"]: [] for uv in ung_vien}
    co_tin = 0
    tong_trong_so = 0.0
    for ma, tl in (tra_loi or {}).items():
        if ma not in nhan_cua or tl not in nhan_cua[ma]:
            continue                          # câu không được hỏi, đáp án lạ, hoặc "khó nói"
        d = theo_ma[ma]
        nhan = nhan_cua[ma][tl]
        if d.get("tien_to"):                  # hai câu cùng bộ đáp án (hồi trẻ, ngoài 30 tuổi; từng quãng năm): ghi rõ là câu nào
            nhan = f"{d['tien_to']}: {_thuong(nhan)}"
        cac = {uv["ma"]: d["cham"](uv, gioi, tl) for uv in ung_vien}
        if len({x for x in cac.values() if x}) == 0:
            continue                      # trả lời rồi nhưng không nghiêng về giờ nào (một xoáy)
        co_tin += 1
        tong_trong_so += d["trong_so"]
        for uv in ung_vien:
            x = cac[uv["ma"]]
            if not x:
                continue
            diem[uv["ma"]] += d["trong_so"] * x
            ly_do[uv["ma"]].append({"ma": ma, "hop": x > 0, "tra_loi": nhan})
    do_doc = do_doc_theo_khe(len(ung_vien), co_tin, max(diem.values()) if diem else 0.0, tong_trong_so)
    mu = {k: math.exp(do_doc * v) for k, v in diem.items()}
    tong = sum(mu.values())
    phan = {k: v / tong for k, v in mu.items()}
    cao = max(phan.values())
    if cao > _TRAN and len(phan) > 1:         # dù mọi câu cùng chỉ một giờ, máy cũng không nói quá mức này
        phan = {k: _TRAN if v == cao else v * (1 - _TRAN) / (1 - cao) for k, v in phan.items()}
    xep = sorted(({"ma": k, "phan": round(phan[k], 3), "ly_do": ly_do[k]} for k in diem),
                 key=lambda r: (-r["phan"], r["ma"]))
    dau = xep[0]
    if len(xep) == 1:
        muc = "mot_gio"
    elif not co_tin:
        muc = "chua_tra_loi"
    elif dau["phan"] >= _NGUONG_RO:
        muc = "nghieng_ro"
    elif dau["phan"] >= _NGUONG_NGHIENG:
        muc = "nghieng"
    else:
        muc = "chua_tach"
    # "chưa tách": đưa ra mọi giờ còn ngang ngửa với giờ đứng đầu, để người đọc mở từng lá mà so.
    # "hơi nghiêng": đưa hai giờ đầu bảng, vì chưa đủ rõ để bỏ giờ thứ hai.
    # "Ngang ngửa" = kém giờ đứng đầu chưa tới một câu hỏi nhẹ; nhưng đã nói "chưa tách" thì ít nhất phải đưa hai giờ.
    if muc == "chua_tra_loi":
        con_lai = [r["ma"] for r in xep]
    elif muc == "chua_tach":
        con_lai = [r["ma"] for i, r in enumerate(xep) if i < 2 or r["phan"] >= dau["phan"] * 0.85]
    elif muc == "nghieng":
        con_lai = [r["ma"] for r in xep[:2]]
    else:
        con_lai = [dau["ma"]]
    return {"muc": muc, "dau": dau["ma"], "con_lai": con_lai, "xep_hang": xep, "so_cau_co_tin": co_tin}


def _chuan_gioi(gioi: str) -> str:
    if not isinstance(gioi, str):
        raise ValueError("gioi phải là 'nam' hoặc 'nữ'")
    g = unicodedata.normalize("NFC", gioi).strip().casefold()
    if g not in ("nam", "nữ"):
        raise ValueError("gioi phải là 'nam' hoặc 'nữ'")
    return g


def _chuan_bi(ngay: str, gioi: str, mien: str | None, biet: dict | None) -> tuple[dict | None, list[dict], list[dict], list[dict]]:
    """Việc chung của một lượt: lời giải thích đổi giờ đồng hồ, các giờ ứng viên (còn đủ nét riêng), dấu hiệu dùng được, câu hỏi."""
    gioi = _chuan_gioi(gioi)
    try:
        d = date.fromisoformat(ngay)
    except (TypeError, ValueError):
        raise ValueError(f"ngày sinh phải viết dạng YYYY-MM-DD, nhận {ngay!r}") from None
    khe, doi = _khe_ung_vien(d, mien, biet or {})
    # 23 giờ 30 đêm trước và 0 giờ 30 sáng nay là MỘT giờ Tý, một lá số (giờ Tý tính sang ngày mới): gộp lại,
    # không thì người dùng thấy hai "giờ Tý" giống hệt nhau mà không câu nào tách được.
    # Giữ nửa nằm trong ngày người dùng nhập, để giờ điền lại vào ô ngày sinh không nhảy sang ngày khác.
    mot_gio = timedelta(hours=1)
    bo, gop = set(), set()
    for k in khe:
        if k.hour == 23 and k + mot_gio in khe:
            giu, thoi = (k, k + mot_gio) if k.date() == d else (k + mot_gio, k)
            gop.add(giu)
            bo.add(thoi)
    ung_vien = [_ung_vien(k, gioi, ca_gio_ty=k in gop, mien=mien) for k in khe if k not in bo]
    dau_hieu = _dau_hieu_cua(ung_vien, gioi, d.year) if len(ung_vien) > 1 else []
    return doi, ung_vien, dau_hieu, _cau_hoi(ung_vien, gioi, dau_hieu)


def tim(*, ngay: str, gioi: str, mien: str | None = None, biet: dict | None = None,
        tra_loi: dict | None = None) -> dict:
    """Một lượt tìm giờ sinh. Không giữ trạng thái: gửi lại cùng đầu vào kèm `tra_loi` thì có kết quả.

    ngay: 'YYYY-MM-DD' dương lịch (ngày ghi trên giấy tờ). gioi: 'nam' | 'nữ'. mien: 'bac' | 'nam' | None.
    biet: {"kieu": "gan", "gio": "HH:MM"}                     có một giờ trên giấy hay nghe nói, nhưng còn ngờ
        | {"kieu": "khoang", "tu": "HH:MM", "den": "HH:MM"}  chỉ nhớ một khoảng giờ đồng hồ (tu = den nếu tin đúng giờ ấy)
        | {"kieu": "luc", "luc": "ga_gay"}                    chỉ nghe kể theo việc trong ngày
        | {"kieu": "khong"}                                   không biết gì
    """
    gioi = _chuan_gioi(gioi)
    doi, ung_vien, dau_hieu, cau_hoi = _chuan_bi(ngay, gioi, mien, biet)
    ket_qua = _cham(ung_vien, gioi, cau_hoi, tra_loi or {}, dau_hieu) if (tra_loi is not None or len(ung_vien) == 1) else None
    con_nho = _tuoi_am(ung_vien) < _TUOI_TU_XET
    return {
        "doi_gio": doi,
        "nam_co_doi_gio": doi_gio.nam_co_doi_gio(date.fromisoformat(ngay).year),
        # khoá có gạch dưới là nét dùng riêng để chấm, không gửi ra ngoài
        "ung_vien": [{k: v for k, v in uv.items() if not k.startswith("_")} for uv in ung_vien],
        "cau_hoi": [{k: v for k, v in c.items() if not k.startswith("_")} for c in cau_hoi],
        "ket_qua": ket_qua,
        "sach_con_ghi": SACH_CON_GHI,
        "luu_y": "Đây là phép phối kiểm của sách Tử Vi, dùng để chọn giữa mấy lá số, không phải phép đo giờ. "
                 "Sách dạy phép này để tách hai giờ liền nhau; càng nhiều giờ còn ngờ thì càng khó tách."
                 + (" Sách cũng dặn: với trẻ còn nhỏ thì chỉ kiểm được bằng câu con trưởng hay con thứ («Tử Vi Giảng Minh» tr. 64); "
                    "các câu khác hãy coi là tham khảo." if con_nho else ""),
    }
