"""Trang tinh hoa (thử 2026-12-20): máy kiểm điều kiện, máy kiểm trang, vòng soạn-sửa, trình bày.

Không cần DB, không gọi mô hình thật: nguyên liệu dựng tay, mô hình là hàm giả.
"""
from __future__ import annotations

import json

from engine.tinh_hoa.dieu_kien import (
    CHUA_KIEM, DAT, IDX_TO_CHI, KHONG_DAT, TUY_VAN, danh_gia, danh_gia_dieu_kien, danh_gia_trang,
    kiem_tu_the,
)
from engine.tinh_hoa.kiem import CHAN, XEM, bi_chan, kiem_trang
from engine.tinh_hoa.soan import doc_json, soan_trang
from engine.tinh_hoa.rieng import y_khop_the, y_rieng_la
from engine.tinh_hoa.trinh_bay import ve_trang

C = {c: i for i, c in enumerate(IDX_TO_CHI)}

# Lá giả: Thiên Tướng ở Tỵ; Kình Dương Ngọ, Đà La Thìn (kẹp Tỵ); Thiên Phủ Sửu (tam hợp);
# Tử Vi + Phá Quân ở Hợi (cung đối); Liêm Trinh Mùi.
LA = {
    "vi_tri": {"thien_tuong": C["ti"], "kinh_duong": C["ngo"], "da_la": C["thin"], "thien_phu": C["suu"],
               "tu_vi": C["hoi"], "pha_quan": C["hoi"], "liem_trinh": C["mui"], "loc_ton": C["ti"],
               "hoa_ky": C["mui"]},
    "muc": {"thien_tuong": "đắc"},
    "gioi": "M",
}
S = "thien_tuong"


def y(atom_id, phai="trung_chau", sach=True, van="Thiên Tướng gặp thiện thì thành thiện, gặp ác thì thành ác.",
      **the):
    base = {"atom_id": atom_id, "phai": phai, "ten_phai": phai, "la_loi_sach": sach, "ghim": "nguyen_van",
            "van": van, "giai_nghia": "", "nguyen_ly": "", "han_viet": "", "trang_sach": 1,
            "can_dong_cung": None, "can_hoi_chieu": None, "chi": None, "gioi": None}
    base.update(the)
    return base


# ── điều kiện ──────────────────────────────────────────────────────────────

def test_dong_cung_xung_hoi_chieu():
    assert danh_gia({"loai": "dong_cung", "sao": ["loc_ton"]}, S, LA) == DAT
    assert danh_gia({"loai": "dong_cung", "sao": ["tu_vi"]}, S, LA) == KHONG_DAT
    assert danh_gia({"loai": "xung_chieu", "sao": ["tu_vi", "pha_quan"]}, S, LA) == DAT
    assert danh_gia({"loai": "hoi_chieu", "sao": ["thien_phu"]}, S, LA) == DAT
    assert danh_gia({"loai": "hoi_chieu", "sao": ["liem_trinh"]}, S, LA) == KHONG_DAT


def test_giap_phai_phu_ca_hai_ben():
    assert danh_gia({"loai": "giap", "sao": ["kinh_duong", "da_la"]}, S, LA) == DAT
    # Liêm Trinh ở Mùi không kề Tỵ → không phải kẹp
    assert danh_gia({"loai": "giap", "sao": ["kinh_duong", "liem_trinh"]}, S, LA) == KHONG_DAT
    la2 = {**LA, "vi_tri": {**LA["vi_tri"], "da_la": C["ngo"]}}  # cả hai ở Ngọ → chỉ một bên
    assert danh_gia({"loai": "giap", "sao": ["kinh_duong", "da_la"]}, S, la2) == KHONG_DAT


def test_mieu_ham_cung_chi_gioi_va_danh_sach():
    assert danh_gia({"loai": "mieu_ham", "muc": ["miếu", "đắc"]}, S, LA) == DAT
    assert danh_gia({"loai": "mieu_ham", "muc": ["hãm"]}, S, LA) == KHONG_DAT
    assert danh_gia({"loai": "cung_chi", "chi": ["ti", "hoi"]}, S, LA) == DAT
    assert danh_gia({"loai": "gioi", "gioi": "F"}, S, LA) == KHONG_DAT
    # danh sách = phải cùng đúng
    assert danh_gia([{"loai": "dong_cung", "sao": ["loc_ton"]}, {"loai": "cung_chi", "chi": ["ti"]}], S, LA) == DAT
    assert danh_gia([{"loai": "dong_cung", "sao": ["loc_ton"]}, {"loai": "cung_chi", "chi": ["dan"]}], S, LA) == KHONG_DAT


def test_mot_trong_hai_sao_va_ten_la():
    assert danh_gia({"loai": "dong_cung", "sao": ["hoa_loc|loc_ton"]}, S, LA) == DAT
    # tên sao máy không biết → không đoán
    assert danh_gia({"loai": "dong_cung", "sao": ["thien_khong"]}, S, LA) == CHUA_KIEM
    assert danh_gia({"loai": "giap_ky"}, S, LA) == CHUA_KIEM
    assert danh_gia(None, S, LA) == CHUA_KIEM
    assert danh_gia({"loai": "mieu_ham", "muc": ["đắc"]}, S, {**LA, "muc": {}}) == CHUA_KIEM


def test_hai_cach_kiem_vench_nhau_thi_khong_doan():
    theo_ma = {1: y(1, can_hoi_chieu=["thien_phu", "thien_tuong"]),
               2: y(2, can_dong_cung=["tu_vi", "thien_tuong"]),
               3: y(3)}
    # mô tả và thẻ cùng nói "có"
    assert danh_gia_dieu_kien({"atom_ids": [1], "kiem": {"loai": "hoi_chieu", "sao": ["thien_phu"]}},
                              S, LA, theo_ma) == DAT
    # mô tả nói có (hội chiếu Phủ) nhưng thẻ của ý 2 nói không (đồng cung Tử Vi) → vênh
    assert danh_gia_dieu_kien({"atom_ids": [2], "kiem": {"loai": "hoi_chieu", "sao": ["thien_phu"]}},
                              S, LA, theo_ma) == CHUA_KIEM
    # chỉ có thẻ
    assert danh_gia_dieu_kien({"atom_ids": [2], "kiem": None}, S, LA, theo_ma) == KHONG_DAT
    # ý không thẻ, mô tả sai dạng → chưa kiểm
    assert danh_gia_dieu_kien({"atom_ids": [3], "kiem": {"loai": "la"}}, S, LA, theo_ma) == CHUA_KIEM
    assert kiem_tu_the(y(9, chi=["dan"], gioi="F")) == [{"loai": "cung_chi", "chi": ["dan"]},
                                                         {"loai": "gioi", "gioi": "F"}]


# ── máy kiểm trang ────────────────────────────────────────────────────────

NL = [y(1, van="Thiên Tướng gặp thiện thì thành thiện, gặp ác thì thành ác."),
      y(2, phai="tran_doan", van="Thiên Tướng làm chủ Mệnh cung là người cả quyết tự chủ."),
      y(3, phai="tu_vi_bon_ba", sach=False, van="Thiên Tướng: trách nhiệm, chính trực."),
      y(4, can_hoi_chieu=["thien_phu", "thien_tuong"], van="Thiên Phủ hội Thiên Tướng là Tài ấm giáp ấn.")]


def trang_tot(**doi):
    t = {
        "sao": S, "cung": "menh",
        "mot_cau": {"text": "Thiên Tướng ở Mệnh như tấm gương: tự chủ, cả quyết, nhưng tốt hay xấu tùy những sao đi cùng.",
                    "atom_ids": [1, 2]},
        "cac_phai": [{"phai": "trung_chau", "y": "Gặp thiện thành thiện.", "atom_ids": [1]},
                     {"phai": "tran_doan", "y": "Cả quyết, tự chủ.", "atom_ids": [2]},
                     {"phai": "tu_vi_bon_ba", "y": "Trách nhiệm.", "atom_ids": [3]}],
        "dong_thuan": None, "khac_biet": None,
        "dieu_kien": [{"khi": "Khi Thiên Phủ hội chiếu", "thi": "có nền.", "atom_ids": [4],
                       "kiem": {"loai": "hoi_chieu", "sao": ["thien_phu"]}}],
        "van_hanh": {"text": "Vận hành tốt khi giữ chủ động.", "atom_ids": [1]},
        "cau_tu_soi": {"text": "Bạn có dễ bị cuốn theo hoàn cảnh?", "atom_ids": []},
        "khong_dua_vao": [],
    }
    t.update(doi)
    return t


def chan_o(loi):
    return {x["o"] for x in loi if x["muc_do"] == CHAN}


def test_kiem_mot_nua_dieu_kien_thi_khong_danh_dau():
    """Máy chỉ ✅/⬜ khi kiểm TRỌN lời "khi"; điều kiện theo năm/vận không xét trên lá gốc."""
    theo_ma = {1: y(1, can_hoi_chieu=["thien_phu", "thien_tuong"])}
    phu = {"loai": "hoi_chieu", "sao": ["thien_phu"]}
    # đủ: chỉ nói hội chiếu Thiên Phủ
    assert danh_gia_dieu_kien({"khi": "Khi Thiên Phủ hội chiếu", "atom_ids": [1], "kiem": phu},
                              S, LA, theo_ma) == DAT
    # nói thêm "giáp ấn" mà không kiểm hai bên → chưa kiểm được (trước đây báo ✅ nhầm)
    assert danh_gia_dieu_kien({"khi": "Khi Thiên Phủ hội chiếu, tạo thành Tài Ấm giáp ấn",
                               "atom_ids": [1], "kiem": phu}, S, LA, theo_ma) == CHUA_KIEM
    # nhắc sao không có trong phần kiểm
    assert danh_gia_dieu_kien({"khi": "Khi Thiên Phủ hội chiếu và gặp Hóa Kỵ", "atom_ids": [1],
                               "kiem": phu}, S, LA, theo_ma) == CHUA_KIEM
    # sao ngoài vòng máy kiểm
    assert danh_gia_dieu_kien({"khi": "Khi gặp Tuần Triệt", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["vu_khuc"]}}, S, LA, {}) == CHUA_KIEM
    # theo năm / vận → không nói "lá này không có"
    assert danh_gia_dieu_kien({"khi": "Khi lưu niên có Tử Vi cùng đứng ở Mệnh", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["tu_vi"]}}, S, LA, {}) == TUY_VAN
    # "vận hành", "giới hạn" không phải chữ thời gian; "Vũ Khúc" không khớp nhầm thành Văn Khúc
    assert danh_gia_dieu_kien({"khi": "Khi gặp Vũ Khúc, giới hạn rõ, vận hành ổn", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["vu_khuc"]}}, S, LA, {}) == KHONG_DAT


def test_do_sang_co_dau_cap_sao_va_nhom_sao():
    # lá số ghi "đắc" (có dấu), phần kiểm ghi "dac" → vẫn khớp (lỗi thật: trước đây mọi miếu hãm đều "không có")
    assert danh_gia({"loai": "mieu_ham", "muc": ["dac"]}, S, LA) == DAT
    assert danh_gia({"loai": "mieu_ham", "muc": ["mieu", "vuong"]}, S, LA) == KHONG_DAT
    # cặp sao: lá có Địa Không mà không có Địa Kiếp → sách có thể chỉ cần một → chưa kiểm được
    la = {**LA, "vi_tri": {**LA["vi_tri"], "dia_khong": C["ti"]}}
    assert danh_gia({"loai": "dong_cung", "sao": ["dia_khong", "dia_kiep"]}, S, la) == CHUA_KIEM
    # nhóm sao ("sao sát") không mã hoá được: không được hiểu thành Thất Sát
    assert danh_gia_dieu_kien({"khi": "Khi đồng cung với nhóm bốn sao sát", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["that_sat"]}}, S, LA, {}) == CHUA_KIEM
    # phép VÀ: phần đã kiểm (đồng cung Vũ Khúc) không đạt → cả câu không đạt, dù còn "sao sát" chưa mã hoá
    assert danh_gia_dieu_kien({"khi": "Khi đồng cung Vũ Khúc và gặp sao sát", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["vu_khuc"]}}, S, LA, {}) == KHONG_DAT
    # có "hoặc" tách vế → không suy được
    assert danh_gia_dieu_kien({"khi": "Khi đồng cung Vũ Khúc, hoặc gặp sao sát", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["vu_khuc"]}}, S, LA, {}) == CHUA_KIEM
    # "Tý hoặc Ngọ" không phải tách vế
    assert danh_gia_dieu_kien({"khi": "Khi Vũ Khúc cùng đứng ở Tý hoặc Ngọ, có sao cát", "atom_ids": [],
                               "kiem": {"loai": "dong_cung", "sao": ["vu_khuc"]}}, S, LA, {}) == KHONG_DAT


def test_trang_tot_khong_bi_chan():
    loi = kiem_trang(trang_tot(), NL)
    assert not bi_chan(loi), loi


def test_cau_khong_tro_ve_sach_hoac_tro_ma_la_bi_chan():
    t = trang_tot(cac_phai=[{"phai": "trung_chau", "y": "…", "atom_ids": []},
                            {"phai": "trung_chau", "y": "…", "atom_ids": [99]}])
    assert {"Phái #1 (trung_chau)", "Phái #2 (trung_chau)"} <= chan_o(kiem_trang(t, NL))


def test_ngoac_trich_phai_khop_chu_sach_da_ghim():
    that = trang_tot(cac_phai=[{"phai": "trung_chau", "y": "Sách viết 「gặp thiện thì thành thiện, gặp ác thì thành ác」.",
                                 "atom_ids": [1]}])
    assert not bi_chan(kiem_trang(that, NL))
    bia = trang_tot(cac_phai=[{"phai": "trung_chau", "y": "Sách viết 「Thiên Tướng chủ đại phú đại quý một đời」.",
                                "atom_ids": [1]}])
    assert "Phái #1 (trung_chau)" in chan_o(kiem_trang(bia, NL))
    # trích từ ý diễn giải (không phải lời sách) cũng không được đặt trong ngoặc trích
    dg = trang_tot(cac_phai=[{"phai": "tu_vi_bon_ba", "y": "「Thiên Tướng: trách nhiệm, chính trực」", "atom_ids": [3]}])
    assert "Phái #1 (tu_vi_bon_ba)" in chan_o(kiem_trang(dg, NL))


def test_cau_cot_loi_khong_duoc_dua_y_co_dieu_kien():
    t = trang_tot(mot_cau={"text": "Thiên Tướng ở Mệnh có nền tảng vững vì Thiên Phủ luôn chầu về, không phải tay trắng làm nên.",
                           "atom_ids": [4]})
    assert "Một câu" in chan_o(kiem_trang(t, NL))
    t = trang_tot(van_hanh={"text": "Có nền.", "atom_ids": [4]})
    assert "Vận hành" in chan_o(kiem_trang(t, NL))


def test_cau_cot_loi_qua_ngan_bi_chan():
    t = trang_tot(mot_cau={"text": "Tướng ở Mệnh chủ động, mạnh yếu tùy hoàn cảnh.", "atom_ids": [1]})
    assert "Một câu" in chan_o(kiem_trang(t, NL))


def test_moi_y_deu_co_dieu_kien_thi_mot_cau_de_trong():
    """Sách chỉ nói theo tổ hợp sao → không ép rút câu chung; trang để trống và nói thật."""
    nl = [NL[3]]  # chỉ còn ý có điều kiện
    t = trang_tot(mot_cau={"text": "", "atom_ids": []}, van_hanh={"text": "", "atom_ids": []},
                  cac_phai=[{"phai": "trung_chau", "y": "Tài ấm giáp ấn.", "atom_ids": [4]}])
    assert not bi_chan(kiem_trang(t, nl))
    assert "chưa có câu nào đúng cho mọi lá" in ve_trang(t, nl)
    # viết câu chung từ ý có điều kiện → chặn
    t2 = trang_tot(mot_cau={"text": "Thiên Tướng " + "rất " * 20 + "tốt.", "atom_ids": [4]},
                   van_hanh={"text": "", "atom_ids": []},
                   cac_phai=[{"phai": "trung_chau", "y": "Tài ấm giáp ấn.", "atom_ids": [4]}])
    assert "Một câu" in chan_o(kiem_trang(t2, nl))
    # còn ý chung mà để trống câu cốt lõi → chặn
    assert "Một câu" in chan_o(kiem_trang(trang_tot(mot_cau={"text": "", "atom_ids": []}), NL))


def test_gan_nham_phai_bi_chan():
    t = trang_tot(cac_phai=[{"phai": "thien_luong", "y": "…", "atom_ids": [1]}])
    assert "Phái #1 (thien_luong)" in chan_o(kiem_trang(t, NL))
    t = trang_tot(cac_phai=[{"phai": "trung_chau", "y": "…", "atom_ids": [1, 2]}])
    assert "Phái #1 (trung_chau)" in chan_o(kiem_trang(t, NL))


def test_giong_doan_hoa_theo_ranh_gioi_tu():
    t = trang_tot(van_hanh={"text": "Tùy hoàn cảnh mà vận hành.", "atom_ids": [1]})
    assert not [x for x in kiem_trang(t, NL) if "đoán" in x["loi"]]
    t = trang_tot(van_hanh={"text": "Dễ gặp tù tội.", "atom_ids": [1]})
    xem = [x for x in kiem_trang(t, NL) if x["muc_do"] == XEM and "đoán" in x["loi"]]
    assert xem and xem[0]["o"] == "Vận hành"


# ── soạn: vòng sửa theo lỗi máy ───────────────────────────────────────────

def test_soan_sua_mot_lan_theo_loi_may():
    goi_lan = []
    xau = trang_tot(cac_phai=[{"phai": "thien_luong", "y": "…", "atom_ids": [1]}])

    def goi(messages, ten):
        goi_lan.append((ten, messages[-1]["content"]))
        body = xau if len(goi_lan) == 1 else trang_tot()
        return "```json\n" + json.dumps(body, ensure_ascii=False) + "\n```", f"{ten}:gia"

    t = soan_trang(S, "menh", NL, chuoi=["gia"], goi=goi)
    assert len(goi_lan) == 2 and "Máy kiểm báo lỗi" in goi_lan[1][1]
    assert not bi_chan(t["kiem_may"]) and t["nguon_model"] == "gia:gia"


def test_soan_chuyen_mo_hinh_khi_loi_goi():
    def goi(messages, ten):
        if ten == "hong":
            raise RuntimeError("401")
        return json.dumps(trang_tot()), f"{ten}:gia"

    assert soan_trang(S, "menh", NL, chuoi=["hong", "tot"], goi=goi)["nguon_model"] == "tot:gia"


def test_doc_json():
    assert doc_json('Đây: {"a": 1} xong') == {"a": 1}
    assert doc_json("không có") is None


# ── trình bày ────────────────────────────────────────────────────────────

def test_trinh_bay_nhan_do_may_gan():
    t = trang_tot(cac_phai=[{"phai": "ghi_bay", "y": "Trách nhiệm.", "atom_ids": [3]}])
    md = ve_trang(t, NL, danh_gia_trang(t, LA, NL))
    assert "**Bôn Ba** *(đúc kết, không phải lời sách)*" in md  # tên phái lấy từ ý dẫn
    assert "✅ lá này có · Khi Thiên Phủ" in md and "Khi Khi" not in md
    assert "「Thiên Tướng gặp thiện" in md  # lời sách trong ngoặc trích
    assert "*(diễn giải, không phải nguyên văn)* Thiên Tướng: trách nhiệm" in md


def test_rieng_la_nay_may_chon_theo_the_dieu_kien():
    """Ý có thẻ khớp lá VÀ thẻ phủ trọn lời → hiện; theo năm/vận, nhóm sao, chi lạ → bỏ; đoán họa → giữ."""
    nl = [y(10, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Tướng gặp Lộc Tồn thì giữ của tốt."),
          y(11, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Năm lưu niên gặp Lộc thì được của."),
          y(12, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Tướng gặp Lộc Tồn thì dễ tai nạn."),
          y(15, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Tướng gặp Lộc Tồn mà thêm sao sát thì nặng."),
          y(16, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Tướng gặp Lộc Tồn ở Dần thì hay."),
          y(17, can_dong_cung=["thien_tuong", "loc_ton"]),  # chưa có diễn nghĩa → không lấy
          y(13, can_dong_cung=["thien_tuong", "vu_khuc"], giai_nghia="Vũ Tướng đồng cung."),  # lá không có
          y(14, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Đã dẫn ở mục điều kiện.")]
    hien, giu = y_rieng_la(nl, S, LA, da_dan={14})
    assert [a["atom_id"] for a in hien] == [10]
    assert [a["atom_id"] for a in giu] == [12]
    md = ve_trang(trang_tot(), NL, None, (hien, giu))
    assert "Riêng lá này" in md and "#10" in md and "Tướng gặp Lộc Tồn" in md
    assert "dễ tai nạn" not in md and "#12" in md


# ─── Cung nhạy cảm: Tật Ách, Tử Tức (Iron #9) ────────────────────────────────

def test_cung_nhay_cam_o_nguoi_soan_viet_phai_ghi_ro_la_loi_sach():
    """Ở Tật Ách / Tử Tức, câu nói chuyện thân thể hay con cái mà không ghi là lời sách thì máy chặn."""
    tran = trang_tot(cung="tat_ach",
                     mot_cau={"text": "Thiên Tướng ở Tật Ách có lực thủy thịnh, vì vậy dễ đau đầu, choáng và ảnh hưởng tới "
                                      "thận cùng bàng quang của người này.", "atom_ids": [1, 2]})
    chan = chan_o(kiem_trang(tran, NL))
    assert {"Một câu", "Vận hành", "Điều kiện #1"} <= chan

    ghi_ro = trang_tot(
        cung="tat_ach",
        mot_cau={"text": "Sách gắn Thiên Tướng ở Tật Ách với thận và bàng quang, vì sao này thuộc thủy; đây là chỗ sách "
                         "dặn nên chăm sóc, không phải lời chẩn đoán.", "atom_ids": [1, 2]},
        van_hanh={"text": "Theo sách, cấu hình này vận hành êm khi giữ nhịp nghỉ ngơi đều.", "atom_ids": [1]},
        dieu_kien=[{"khi": "Khi Thiên Phủ hội chiếu", "thi": "Sách ghi rằng phần nền thể lực vững hơn.", "atom_ids": [4],
                    "kiem": {"loai": "hoi_chieu", "sao": ["thien_phu"]}}])
    assert not bi_chan(kiem_trang(ghi_ro, NL)), kiem_trang(ghi_ro, NL)


def test_cung_thuong_khong_bi_luat_cung_nhay_cam():
    assert not bi_chan(kiem_trang(trang_tot(), NL))
    assert not bi_chan(kiem_trang(trang_tot(cung="tai_bach"), NL))


def test_trang_cung_nhay_cam_co_loi_nhac_co_dinh_va_loi_dan_may_soan():
    from engine.tinh_hoa.kiem import CUNG_NHAY_CAM
    from engine.tinh_hoa.soan import loi_nhac
    from engine.tinh_hoa.trinh_bay import ve_trang
    for cung in ("tat_ach", "tu_tuc"):
        assert CUNG_NHAY_CAM[cung] in ve_trang(trang_tot(cung=cung), NL)
        assert "CUNG NHẠY CẢM" in loi_nhac(S, cung, NL)
    assert "không phải chẩn đoán" in CUNG_NHAY_CAM["tat_ach"] and "thầy thuốc" in CUNG_NHAY_CAM["tat_ach"]
    assert "CUNG NHẠY CẢM" not in loi_nhac(S, "menh", NL)
    assert not any(v in ve_trang(trang_tot(), NL) for v in CUNG_NHAY_CAM.values())


# ─── Sách ghi thì giữ (CEO quyết 23/12): cung Tử Tức không mất câu nào ────────

def test_tu_tuc_khong_giu_lai_cau_sach_ve_con_cai():
    nl = [y(30, can_dong_cung=["thien_tuong", "loc_ton"], giai_nghia="Tướng gặp Lộc Tồn thì nhận con nuôi.")]
    hien, giu = y_rieng_la(nl, S, LA)                      # cung khác: vẫn để người duyệt xem
    assert (hien, [a["atom_id"] for a in giu]) == ([], [30])
    hien, giu = y_rieng_la(nl, S, LA, cung="tu_tuc")
    assert ([a["atom_id"] for a in hien], giu) == ([30], [])


def test_tu_tuc_in_du_y_sach_trang_chua_dung():
    nl = NL + [y(31, van="Cung Dần thì có ba con, hai trai một gái."), y(32, van="Sách ghi con sinh thiếu tháng.")]
    t = trang_tot(cung="tu_tuc", khong_dua_vao=[{"atom_id": 31, "ly_do": "chỉ áp dụng khi ở Dần"}])
    md = ve_trang(t, nl, None, None, {32})
    assert "ba con, hai trai một gái" in md and "Không đưa vào" not in md
    assert md.index("#32") < md.index("#31")               # câu khớp lá đứng trước
    for a in nl:
        assert f"#{a['atom_id']}" in md                    # không ý nào biến mất
    assert "Lời sách khác về cung này" not in ve_trang(trang_tot(), nl)


def test_lac_va_ham_la_mot_muc():
    assert danh_gia({"loai": "mieu_ham", "muc": ["lạc"]}, S, {**LA, "muc": {S: "hãm"}}) == DAT
    assert danh_gia({"loai": "mieu_ham", "muc": ["hãm"]}, S, {**LA, "muc": {S: "lạc"}}) == DAT
    assert danh_gia({"loai": "mieu_ham", "muc": ["hãm"]}, S, {**LA, "muc": {S: "bình"}}) == KHONG_DAT


def test_chi_danh_dau_khop_khi_the_phu_tron_cau_sach():
    the = {"can_hoi_chieu": ["thien_tuong", "loc_ton"]}
    nl = [y(40, van="Tướng gặp Lộc Tồn thì đông con.", **the),
          y(41, van="Tướng gặp Lộc Tồn Hóa Kỵ thì sinh khó.", **the)]
    assert y_khop_the(nl, S, LA) == {40}


def test_tu_tuc_rieng_la_in_nguyen_van_giu_con_so():
    a = y(42, van="Có ba con, hai trai một gái.", giai_nghia="Con trai trội.")
    md = ve_trang(trang_tot(cung="tu_tuc"), NL + [a], None, ([a], []))
    assert "ba con, hai trai một gái" in md and "Con trai trội" not in md
