"""Tìm lại giờ sinh bằng phép "phối kiểm giờ sinh" của sách Tử Vi (ADR-0033).

Cách làm của sách: giờ sinh có lầm thì chỉ lầm giữa giờ trên với giờ dưới. Lập lá số cho từng giờ còn ngờ,
rồi hỏi người ấy vài điều mà hai lá nói KHÁC nhau; lá nào nói đúng thì giờ ấy đúng («Tử Vi Giảng Minh»
tr. 62–64; «Tử Vi Nghiệm Lý», mục "Căn cứ vài yếu điểm nào để quyết định giờ sinh").

Luật của tệp này:
- Không gọi máy viết. Mọi dấu hiệu là phép tính trên lá số do `engine.tu_vi` lập.
- Dấu hiệu nào cũng ghi sách, trang và câu trích. Sách không nói thì hàm chấm trả None và câu ấy không được hỏi.
- Kết quả là "nghiêng về", không bao giờ là "chắc chắn": chính các sách cũng ghi phép này chỉ tương đối.
"""
from __future__ import annotations

import math
from datetime import date, datetime, timedelta

from core import doi_gio

CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
_CAN_DUONG = {"Giáp", "Bính", "Mậu", "Canh", "Nhâm"}

# Đồng hồ nhà, đồng hồ nhà thương lệch nhau; sách dặn sinh gần ranh hai giờ thì phải xét cả hai
# («Tử Vi Giảng Minh» tr. 62: "5 giờ 10 phút sáng hay 4 giờ 55 phút sáng"; «Tử Vi Hàm Số» tr. 8).
LE_DONG_HO_PHUT = 15

# Độ dốc khi đổi điểm thành phần tin. Chọn sao cho riêng dấu hiệu chính (tính nết) trả lời rõ thì
# nghiêng chừng 70%, mọi dấu hiệu cùng chỉ một giờ cũng không quá 92%: sách tự nhận phép này tương đối.
_DO_DOC = 0.21
_NGUONG_RO, _NGUONG_NGHIENG = 0.80, 0.65

KHONG_RO = "khong_ro"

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
    return {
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


def _nhi_hop(uv: dict, gioi: str, tl: str) -> float | None:
    if uv["cung_duong"] and uv["nhi_hop"] == "Phụ Mẫu":
        return _khop("duoc_cha_me", tl)
    if not uv["cung_duong"] and uv["nhi_hop"] == "Huynh Đệ":
        return _khop("lo_anh_em", tl)
    return None   # Mệnh ở tám cung còn lại: sách có nêu phép nhưng không nói ra nghĩa, nên để trống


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
        "ma": "nhi_hop", "trong_so": 0.7, "cham": _nhi_hop,
        "cau": "Trong nhà, điều nào đúng với bạn hơn?",
        "lua_chon": [("duoc_cha_me", "Mình được cha mẹ hết sức chăm lo"),
                     ("lo_anh_em", "Mình là người chăm lo cho anh chị em")],
        "vi_sao": "Sách xét cung Mệnh nhận từ cung nào, hay đem cho cung nào trong cặp cung nhị hợp.",
        "nguon": [
            {**_S_GIANG_MINH, "trang": "63", "cau": "Sinh giờ Thìn, Mạng sinh xuất cho Bào, người chăm lo anh em – Sinh giờ Tỵ, Mạng được "
                                                   "Phụ Mẫu, sinh nhập, người được cha mẹ hết sức chăm lo."},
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
]
_THEO_MA = {d["ma"]: d for d in DAU_HIEU}

# Điều sách có ghi mà máy không dùng để chấm: ghi ra cho người đọc biết, không bỏ.
SACH_CON_GHI: list[dict] = [
    {"y": "Lúc lọt lòng: sinh giờ Tý Ngọ Mão Dậu thì ngửa mặt lên, Dần Thân Tỵ Hợi thì nằm nghiêng, "
          "Thìn Tuất Sửu Mùi thì úp mặt.",
     "nguon": {**_S_TOAN_THU, "cau": "子午卯酉面向天,寅申巳亥側身眠,辰戌丑未臉伏地"},
     "vi_sao_khong_cham": "Ít ai còn người kể lại, và phần lớn trẻ sinh ra đều úp mặt."},
    {"y": "Mỗi giờ chia ba phần đầu, giữa, cuối; mỗi phần ứng với việc cha hay mẹ mất trước.",
     "nguon": {**_S_DAO_TANG, "trang": "bài 命星時刻度數總論", "cau": "子時上四刻, 先刻母… 子時中四刻, 無尅破… 子時下四刻, 先尅父."},
     "vi_sao_khong_cham": "Bảng 36 mục trong bản chữ máy đọc được mới có 21 mục; chưa soát đủ thì chưa dùng."},
    {"y": "Xét hình dáng, tính nết theo sao đóng ở cung Mệnh và bệnh theo cung Tật Ách của từng lá.",
     "nguon": {"sach": "Tử Vi Chỉ Nam", "tac_gia": "Song An Đỗ Văn Lưu", "trang": "phần II, trang tệp 3",
               "cau": "Căn cứ vào tính chất các sao thủ chiếu mệnh và cung Ách, xem tính tình, vóc dáng khả năng…"},
     "vi_sao_khong_cham": "Phần này cần đọc trọn lá. Hãy mở từng lá ứng viên ở dưới mà so."},
]


# ───────────────────────────── hỏi và chấm ─────────────────────────────

def _cau_hoi(ung_vien: list[dict], gioi: str) -> list[dict]:
    """Chỉ hỏi câu mà các giờ ứng viên trả lời KHÁC nhau theo sách."""
    ra = []
    for d in DAU_HIEU:
        if d.get("chi_gioi") and d["chi_gioi"] != gioi:
            continue
        tach = False
        for gia_tri, _ in d["lua_chon"]:
            diem = {d["cham"](uv, gioi, gia_tri) for uv in ung_vien}
            if len({x for x in diem if x is not None}) > 1 or (None in diem and len(diem) > 1):
                tach = True
                break
        if not tach:
            continue
        ra.append({
            "ma": d["ma"], "cau": d["cau"], "vi_sao": d["vi_sao"], "nguon": d["nguon"],
            "tuy_chon": bool(d.get("tuy_chon")),
            "lua_chon": [{"gia_tri": g, "nhan": n} for g, n in d["lua_chon"]]
                        + [{"gia_tri": KHONG_RO, "nhan": "Khó nói, không nghiêng bên nào"}],
        })
    return ra


def _cham(ung_vien: list[dict], gioi: str, cau_hoi: list[dict], tra_loi: dict) -> dict:
    hop_le = {c["ma"]: {l["gia_tri"] for l in c["lua_chon"]} for c in cau_hoi}
    diem = {uv["ma"]: 0.0 for uv in ung_vien}
    ly_do: dict[str, list[dict]] = {uv["ma"]: [] for uv in ung_vien}
    co_tin = 0
    for ma, tl in (tra_loi or {}).items():
        if ma not in hop_le or tl not in hop_le[ma] or tl == KHONG_RO:
            continue
        d = _THEO_MA[ma]
        nhan = dict(d["lua_chon"])[tl]
        cac = {uv["ma"]: d["cham"](uv, gioi, tl) for uv in ung_vien}
        if len({x for x in cac.values() if x}) == 0:
            continue                      # trả lời rồi nhưng không nghiêng về giờ nào (một xoáy)
        co_tin += 1
        for uv in ung_vien:
            x = cac[uv["ma"]]
            if not x:
                continue
            diem[uv["ma"]] += d["trong_so"] * x
            ly_do[uv["ma"]].append({"ma": ma, "hop": x > 0, "tra_loi": nhan})
    mu = {k: math.exp(_DO_DOC * v) for k, v in diem.items()}
    tong = sum(mu.values())
    xep = sorted(({"ma": k, "phan": round(mu[k] / tong, 3), "ly_do": ly_do[k]} for k in diem),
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


def tim(*, ngay: str, gioi: str, mien: str | None = None, biet: dict | None = None,
        tra_loi: dict | None = None) -> dict:
    """Một lượt tìm giờ sinh. Không giữ trạng thái: gửi lại cùng đầu vào kèm `tra_loi` thì có kết quả.

    ngay: 'YYYY-MM-DD' dương lịch (ngày ghi trên giấy tờ). gioi: 'nam' | 'nữ'. mien: 'bac' | 'nam' | None.
    biet: {"kieu": "gan", "gio": "HH:MM"}                     có một giờ trên giấy hay nghe nói, nhưng còn ngờ
        | {"kieu": "khoang", "tu": "HH:MM", "den": "HH:MM"}  chỉ nhớ một khoảng giờ đồng hồ (tu = den nếu tin đúng giờ ấy)
        | {"kieu": "luc", "luc": "ga_gay"}                    chỉ nghe kể theo việc trong ngày
        | {"kieu": "khong"}                                   không biết gì
    """
    if gioi not in ("nam", "nữ"):
        raise ValueError("gioi phải là 'nam' hoặc 'nữ'")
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
    cau_hoi = _cau_hoi(ung_vien, gioi) if len(ung_vien) > 1 else []
    ket_qua = _cham(ung_vien, gioi, cau_hoi, tra_loi or {}) if (tra_loi is not None or len(ung_vien) == 1) else None
    return {
        "doi_gio": doi,
        "nam_co_doi_gio": doi_gio.nam_co_doi_gio(d.year),
        "ung_vien": ung_vien,
        "cau_hoi": cau_hoi,
        "ket_qua": ket_qua,
        "sach_con_ghi": SACH_CON_GHI,
        "luu_y": "Đây là phép phối kiểm của sách Tử Vi, dùng để chọn giữa mấy lá số, không phải phép đo giờ. "
                 "Sách dạy phép này để tách hai giờ liền nhau; càng nhiều giờ còn ngờ thì càng khó tách.",
    }
