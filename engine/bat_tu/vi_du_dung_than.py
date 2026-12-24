"""Bốn mươi lá sách tự luận ở mục «V. Các ví dụ về chọn dụng thần» (Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 397–431).

Đây là mốc ở NGOÀI mã cho hai kết luận nền của trang Tứ Trụ: nhật chủ vượng hay nhược, và hành nào là
dụng thần. Máy của trang làm theo phép tính điểm (tr. 331–355) và bảng chọn dụng thần (tr. 377–386); ở 40 lá
này sách lại luận bằng lời, và hai lối ấy của cùng một cuốn sách không phải lúc nào cũng gặp nhau.

Mỗi dòng: (số ví dụ, trang, giới, bốn trụ năm|tháng|ngày|giờ, sách gọi nhật chủ là gì, hành sách lấy làm
dụng thần, hành sách gọi là kị, ghi chú).

- Cột «sách gọi nhật chủ»: "vuong", "nhuoc", "tong" (sách gọi là tòng cách), hoặc None khi lời luận không nói
  rõ vượng hay nhược (sách chỉ nói «trung hoà», «tương đối cân bằng», hoặc đi thẳng vào điều hầu).
- Bốn trụ chép theo bảng in của từng ví dụ; hai chỗ bản in tự lệch có ghi ở cột ghi chú.

`KET_QUA` là số đo đã chạy (kịch bản `scripts/doi_chieu_vi_du_dung_than.py`); bài kiểm
`tests/test_bat_tu_vi_du_chon_dung_than.py` chạy lại 40 lá và buộc các con số này đúng từng số, vì trang in
chúng ra cho khách.
"""
from __future__ import annotations

NGUON = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», mục «Các ví dụ về chọn dụng thần», tr. 397–431"

VI_DU: list[tuple] = [
 (1, 397, "nam", "Nhâm Thìn|Tân Hợi|Mậu Tuất|Bính Thìn", "vuong", ("mộc",), ("thổ",), ""),
 (2, 398, "nam", "Ất Mão|Bính Tuất|Quý Tỵ|Nhâm Tý", "nhuoc", ("kim",), ("thổ",), ""),
 (3, 399, "nam", "Canh Tuất|Bính Tuất|Tân Tỵ|Đinh Dậu", "vuong", ("thủy", "mộc"), (), ""),
 (4, 399, "nữ", "Quý Sửu|Giáp Tý|Quý Hợi|Quý Hợi", "vuong", ("mộc",), ("thủy", "kim"), "hỉ thổ"),
 (5, 400, "nam", "Bính Ngọ|Mậu Tuất|Canh Ngọ|Ất Dậu", "vuong", ("thủy", "mộc"), ("hỏa", "thổ"), ""),
 (6, 401, "nam", "Đinh Tỵ|Canh Tuất|Đinh Tỵ|Mậu Thân", "vuong", ("kim",), (), "hỉ thổ"),
 (7, 402, "nam", "Bính Tý|Kỷ Hợi|Bính Thân|Nhâm Thìn", "nhuoc", ("mộc",), ("kim", "thủy"), "hỉ hỏa"),
 (8, 403, "nam", "Nhâm Thìn|Nhâm Dần|Canh Tý|Bính Tuất", "nhuoc", ("hỏa", "thổ"), ("thủy",), "sách: lấy ấn (thổ) cũng lợi, cuối cùng chọn hỏa để sưởi"),
 (9, 404, "nữ", "Ất Tỵ|Giáp Thân|Ất Mùi|Tân Tỵ", "vuong", ("thổ",), ("hỏa", "mộc"), "dụng thần thông quan"),
 (10, 404, "nam", "Mậu Thân|Giáp Dần|Nhâm Tý|Quý Mão", "vuong", ("hỏa",), (), "bảng in ghi trụ năm «Mậu thìn»; đầu bảng ghi năm 1968 (Mậu Thân) và lời luận gọi chi năm là «kiêu ấn sinh thân», tức Thân"),
 (11, 405, "nam", "Giáp Ngọ|Nhâm Thân|Tân Sửu|Canh Dần", "vuong", ("hỏa",), ("kim", "thủy"), "hỉ mộc"),
 (12, 406, "nam", "Mậu Tuất|Tân Dậu|Tân Mão|Kỷ Sửu", "vuong", ("mộc",), ("kim", "thổ"), ""),
 (13, 406, "nam", "Nhâm Tý|Canh Tuất|Bính Thân|Kỷ Hợi", "nhuoc", ("mộc",), ("kim", "thủy"), ""),
 (14, 407, "nam", "Tân Sửu|Quý Tỵ|Ất Sửu|Đinh Sửu", "nhuoc", ("mộc",), ("thổ",), "hỉ thủy"),
 (15, 408, "nam", "Nhâm Tý|Giáp Thìn|Nhâm Thìn|Bính Ngọ", "nhuoc", ("thủy",), ("thổ",), "hỉ kim"),
 (16, 409, "nữ", "Canh Ngọ|Nhâm Ngọ|Nhâm Thân|Giáp Thìn", "nhuoc", ("thủy",), (), ""),
 (17, 410, "nam", "Canh Tuất|Tân Tỵ|Bính Ngọ|Nhâm Thìn", "vuong", ("thủy",), ("hỏa", "mộc"), ""),
 (18, 411, "nữ", "Kỷ Dậu|Kỷ Tỵ|Tân Sửu|Tân Mão", "tong", ("kim",), ("hỏa",), "sách: tòng cách"),
 (19, 412, "nam", "Kỷ Dậu|Tân Mùi|Kỷ Sửu|Canh Ngọ", "vuong", ("thủy",), ("thổ", "hỏa"), ""),
 (20, 413, "nam", "Ất Mão|Giáp Thân|Nhâm Dần|Quý Mão", None, ("kim",), ("hỏa",), "hỉ thổ"),
 (21, 414, "nam", "Canh Thân|Giáp Thân|Mậu Ngọ|Bính Thìn", None, ("hỏa", "mộc"), (), ""),
 (22, 415, "nữ", "Nhâm Dần|Nhâm Tý|Đinh Dậu|Tân Sửu", "nhuoc", ("mộc",), ("kim", "thủy", "thổ"), "hỉ hỏa"),
 (23, 416, "nam", "Giáp Ngọ|Kỷ Tỵ|Tân Mão|Nhâm Thìn", "nhuoc", ("thổ",), ("mộc", "hỏa"), "hỉ kim"),
 (24, 416, "nam", "Ất Mùi|Tân Tỵ|Kỷ Tỵ|Ất Hợi", "vuong", ("thủy",), ("hỏa", "thổ"), "hỉ kim; lời luận in «nhật nguyên bính hoả», bảng và mười thần là Kỷ"),
 (25, 417, "nữ", "Canh Thìn|Mậu Tý|Canh Tuất|Kỷ Mão", "vuong", ("hỏa", "mộc"), ("thổ", "kim"), ""),
 (26, 418, "nam", "Nhâm Thìn|Đinh Mùi|Tân Mùi|Giáp Ngọ", None, ("mộc",), ("thổ",), "hỉ thủy"),
 (27, 419, "nam", "Kỷ Sửu|Bính Dần|Đinh Mão|Nhâm Dần", None, ("kim",), (), ""),
 (28, 420, "nữ", "Ất Tỵ|Quý Mùi|Quý Tỵ|Kỷ Mùi", "nhuoc", ("kim",), (), ""),
 (29, 421, "nam", "Quý Sửu|Ất Sửu|Giáp Tuất|Canh Ngọ", None, ("hỏa",), ("thủy",), "dụng thần điều hầu"),
 (30, 421, "nam", "Nhâm Dần|Canh Tuất|Quý Mùi|Giáp Dần", "nhuoc", ("kim",), (), ""),
 (31, 422, "nam", "Canh Dần|Mậu Tý|Quý Tỵ|Nhâm Tý", None, ("thổ",), ("thủy",), "hỉ hỏa"),
 (32, 423, "nữ", "Giáp Thìn|Ất Hợi|Bính Tuất|Kỷ Hợi", None, ("mộc",), (), "sách: từ nhược chuyển thành trung hoà"),
 (33, 424, "nam", "Kỷ Mùi|Quý Dậu|Mậu Dần|Canh Thân", "nhuoc", ("hỏa",), ("kim",), "hỉ mộc"),
 (34, 425, "nữ", "Bính Thìn|Mậu Tuất|Bính Ngọ|Mậu Tuất", "nhuoc", ("mộc",), (), ""),
 (35, 426, "nam", "Giáp Dần|Nhâm Thân|Mậu Thân|Mậu Ngọ", None, ("hỏa",), ("kim",), "hỉ mộc"),
 (36, 427, "nam", "Bính Tý|Quý Tỵ|Bính Ngọ|Quý Tỵ", None, ("kim",), ("hỏa",), ""),
 (37, 428, "nam", "Ất Mùi|Giáp Thân|Canh Tuất|Quý Mùi", "vuong", ("hỏa",), (), "hỉ mộc"),
 (38, 428, "nam", "Nhâm Thìn|Canh Tuất|Giáp Ngọ|Giáp Tý", None, ("mộc",), ("thổ", "kim"), "sách: mệnh trung hoà; hỉ thủy"),
 (39, 429, "nam", "Giáp Thìn|Giáp Tuất|Tân Sửu|Tân Mão", "vuong", ("hỏa",), ("thổ", "kim"), ""),
 (40, 430, "nam", "Bính Ngọ|Mậu Tuất|Nhâm Dần|Bính Ngọ", "nhuoc", ("kim", "thủy"), ("hỏa", "thổ"), ""),
]


# Chương 23 «Ví dụ có giải» (tr. 583–629) luận trọn mười lá. Bốn lá là lá đã có ở bảng trên: ví dụ 6 (tr. 605) là
# ví dụ 31, ví dụ 7 (tr. 609) là ví dụ 32, ví dụ 8 (tr. 614) là ví dụ 37, ví dụ 9 (tr. 618) là ví dụ 22. Riêng ví dụ 8
# sách tự nói hai kiểu về cùng một lá: tr. 428 «lấy hỏa làm dụng thần… lấy mộc làm hỉ thần», tr. 614 «chọn mộc làm
# dụng thần… hỏa là hỉ thần». Sáu lá còn lại là lá mới, chép ở đây; bản in đánh số «Ví dụ 3» hai lần (tr. 591, 595),
# lá sau là ví dụ thứ tư.
VI_DU_CHUONG_23: list[tuple] = [
 (1, 583, "nam", "Đinh Mùi|Đinh Mùi|Tân Mão|Canh Dần", "nhuoc", ("thủy",), (), "chọn thực thương để chế quan sát; mục hỉ kị: thêm chữ thuỷ hoặc kim"),
 (2, 587, "nam", "Nhâm Dần|Bính Ngọ|Kỷ Sửu|Giáp Tuất", "vuong", ("thủy",), ("thổ",), "hỉ kim"),
 (3, 591, "nam", "Quý Mão|Giáp Tý|Giáp Thìn|Giáp Tý", "vuong", ("kim",), (), "chọn quan sát chế thân; hỉ hỏa"),
 (4, 595, "nam", "Canh Tuất|Nhâm Ngọ|Canh Thân|Đinh Sửu", "vuong", ("thủy",), (), "lấy thực thần Nhâm thủy của can tháng, kiêm điều hầu"),
 (5, 600, "nữ", "Giáp Ngọ|Mậu Thìn|Quý Mão|Ất Mão", "nhuoc", ("kim",), (), "lấy ấn; hỉ tỉ kiếp"),
 (10, 623, "nam", "Bính Thân|Đinh Dậu|Nhâm Thìn|Tân Hợi", "vuong", ("mộc",), (), "hỉ thủy"),
]

# Số đo ngày 24/12/2026 cho sáu lá mới của chương 23.
KET_QUA_CHUONG_23 = {
    "so_la": 6,
    "trung_vuong_nhuoc": 6,
    "trung_dung": 3,
    "trung_dung_hoac_hy": 4,
    "trung_ca_hai_cach_doc": 5,
    "nguoc": 0,
}


# Chương 13 của phần «Nhập môn» (tr. 178–199, mục «Các ví dụ dự đoán của Thiệu Vĩ Hoa») luận trọn mười lăm lá, lá nào cũng
# ghi rõ dụng thần. Ví dụ 5 và 7 sách nói dụng thần đúng lẽ là tài nhưng ví dụ 5 trong lá không có nên lấy thực thần.
# Ví dụ 14 ở tr. 72 in lại với trụ giờ Đinh Mùi và gọi là «không được lệnh», ở tr. 197 gọi là «được lệnh»; cả hai nơi đều
# kết luận thân nhược, dụng thần chính ấn.
VI_DU_CHUONG_13: list[tuple] = [
 (1, 181, "nữ", "Nhâm Dần|Quý Sửu|Bính Thìn|Kỷ Hợi", "nhuoc", ("mộc",), (), "kiêu thần làm thông quan"),
 (2, 183, "nam", "Quý Tỵ|Ất Sửu|Đinh Mão|Mậu Thân", "nhuoc", ("mộc",), ("kim",), "kiêu thần"),
 (3, 184, "nam", "Giáp Thìn|Giáp Tuất|Quý Sửu|Nhâm Tý", "nhuoc", ("kim",), ("hỏa",), "kiêu thần"),
 (4, 186, "nam", "Quý Tỵ|Canh Thân|Tân Dậu|Quý Tỵ", "vuong", ("hỏa",), ("kim",), "chính quan"),
 (5, 187, "nữ", "Giáp Thìn|Đinh Mão|Bính Dần|Giáp Ngọ", "vuong", ("thổ",), ("mộc",), "thực thần; tài không có trong lá"),
 (6, 188, "nam", "Nhâm Dần|Tân Hợi|Giáp Dần|Ất Hợi", "vuong", ("thổ",), ("thủy",), "thiên tài tàng trong dần"),
 (7, 189, "nữ", "Canh Tý|Bính Tuất|Tân Mão|Kỷ Sửu", "vuong", ("mộc",), ("thổ",), "thiên tài"),
 (8, 190, "nam", "Giáp Thân|Đinh Sửu|Quý Tỵ|Nhâm Tý", "vuong", ("hỏa",), (), "thiên tài; thương quan là hỉ thần"),
 (9, 192, "nam", "Bính Ngọ|Đinh Dậu|Kỷ Mão|Giáp Tý", "vuong", ("thủy",), (), "thiên tài của chi giờ"),
 (10, 193, "nữ", "Nhâm Tý|Nhâm Tý|Mậu Tý|Bính Thìn", "nhuoc", ("thổ",), (), "ngang vai"),
 (11, 194, "nữ", "Giáp Tuất|Giáp Tuất|Ất Hợi|Mậu Dần", "vuong", ("thổ",), (), "chính tài"),
 (12, 195, "nữ", "Canh Thân|Quý Mùi|Mậu Thân|Quý Sửu", "nhuoc", ("thổ",), (), "kiếp tài"),
 (13, 196, "nam", "Mậu Tuất|Ất Mão|Kỷ Dậu|Mậu Thìn", "vuong", ("mộc",), (), "thất sát"),
 (14, 196, "nam", "Quý Mão|Mậu Ngọ|Tân Sửu|Đinh Dậu", "nhuoc", ("thổ",), ("mộc",), "chính ấn"),
 (15, 198, "nam", "Ất Mão|Bính Tuất|Ất Dậu|Nhâm Ngọ", "nhuoc", ("thủy",), ("thổ",), "chính ấn"),
]

# Số đo ngày 24/12/2026. Ví dụ 10 máy đọc là tòng cách nên không tính là trùng «nhược».
KET_QUA_CHUONG_13 = {
    "so_la": 15,
    "trung_vuong_nhuoc": 10,
    "trung_dung": 6,
    "trung_dung_hoac_hy": 7,
    "trung_ca_hai_cach_doc": 12,
    "nguoc": 3,
}


# Bảng dụng thần điều hầu (tr. 391–397) so với 61 lá sách tự luận (40 lá tr. 397–431, sáu lá mới của
# chương 23, mười lăm lá chương 13 phần nhập môn),
# đo ngày 24/12/2026. «Hành đầu» là hành của can bảng ghi trước nhất cho can ngày và tháng sinh của lá.
KET_QUA_DIEU_HAU = {
    "so_la": 61,
    "hanh_dau_trung": 31,            # hành đầu của bảng là hành sách lấy làm dụng thần
    "mot_trong_cac_hanh": 47,        # dụng thần sách chọn nằm trong các hành bảng ghi (bảng ghi hai tới năm can)
    "may_cach_mot": 25,              # phép tính điểm của trang (cách đọc thứ nhất)
    "may_hai_cach": 44,              # tính cả cách đọc thứ hai
    "hai_cach_hoac_hanh_dau": 52,    # hai cách đọc hoặc hành đầu của bảng
    "hanh_dau_trung_nhap_mon": 5,    # riêng mười lăm lá của phần nhập môn
    "may_cach_mot_nhap_mon": 6,
    "la_con_lech": [4, 6, 9, 10, 39],
}

LOI_DIEU_HAU = (
    "Đem 61 lá sách tự luận (tr. 181–198, 397–431 và 583–629) ra so: hành đứng đầu của bảng điều hầu trùng dụng thần "
    "sách chọn ở 31 lá; phép tính điểm của trang trùng ở 25 lá, tính cả cách đọc thứ hai là 44 lá. Lấy hai cách đọc cùng "
    "hành đầu của bảng thì phủ được 52 lá. Không cách nào hơn hẳn: riêng mười lăm lá của phần nhập môn thì bảng trùng "
    "5 lá, phép tính điểm 6 lá."
)


def doi_chieu_dieu_hau(lap_la) -> dict:
    """Đếm trên 61 lá: bảng điều hầu, phép tính điểm, cách đọc thứ hai trùng dụng thần sách chọn ở bao nhiêu lá."""
    kq = {k: 0 for k in KET_QUA_DIEU_HAU if k != "la_con_lech"}
    lech = []
    for bang in (VI_DU, VI_DU_CHUONG_23, VI_DU_CHUONG_13):
        for so, _trang, gioi, bon_tru, _goi, dung, _ky, _ghi in bang:
            d = lap_la(bon_tru, gioi)["dung_than"]
            hs = (d.get("dieu_hau") or {}).get("cac_hanh") or []
            hai = d.get("cach_doc_thu_hai")
            dau = bool(hs) and hs[0] in dung
            mot = d["dung_than_element"] in dung
            ca_hai = mot or bool(hai and hai["dung_than_element"] in dung)
            kq["so_la"] += 1
            kq["hanh_dau_trung"] += dau
            kq["mot_trong_cac_hanh"] += any(h in dung for h in hs)
            kq["may_cach_mot"] += mot
            if bang is VI_DU_CHUONG_13:
                kq["hanh_dau_trung_nhap_mon"] += dau
                kq["may_cach_mot_nhap_mon"] += mot
            kq["may_hai_cach"] += ca_hai
            kq["hai_cach_hoac_hanh_dau"] += ca_hai or dau
            if bang is VI_DU and not (ca_hai or dau):
                lech.append(so)
    return {**kq, "la_con_lech": lech}


def doi_chieu(lap_la, bang: list[tuple] | None = None) -> dict:
    """Chạy các lá của bảng (mặc định 40 lá tr. 397–431) qua máy của trang rồi đếm.

    `lap_la(bon_tru, gioi)` trả về lá số (kết quả `cast_bat_tu`).
    Trả về: `tung_la` (từng lá: máy nói gì, sách nói gì) và `tong` (các con số trang in ra).
    """
    tung_la = []
    for so, trang, gioi, bon_tru, sach_goi, dung, ky, ghi_chu in (VI_DU if bang is None else bang):
        st = lap_la(bon_tru, gioi)
        dg = st["ngu_hanh"]["day_master_assessment"]
        d = st["dung_than"]
        dac_biet = st.get("extreme_pattern") or None
        doc_hai = d.get("cach_doc_thu_hai") or None
        may_goi = "tong" if dac_biet else ("vuong" if dg["strength_tag"] == "strong" else "nhuoc")
        ty_le = dg["ty_le_phe_minh"]
        doi_hanh = dg["do_vuong"]["nhat_chu"]["hanh"] != st["tu_tru"]["day_master"]["element"]
        vung = ("dac_biet" if dac_biet else "doi_hanh" if doi_hanh
                else "giua" if dg.get("khoang_giua") else "tren" if ty_le >= 40 else "duoi")
        hanh_may = {d["dung_than_element"], d["hy_than_element"]}
        hanh_hai = {doc_hai["dung_than_element"], doc_hai["hy_than_element"]} if doc_hai else set()
        tung_la.append({
            "so": so, "trang": trang, "bon_tru": bon_tru, "vung": vung, "ty_le": ty_le,
            "sach_goi": sach_goi, "may_goi": may_goi,
            "trung_vuong_nhuoc": None if sach_goi is None else sach_goi == may_goi,
            "sach_dung": dung, "may_dung": d["dung_than_element"], "may_hy": d["hy_than_element"],
            "may_ky": d["ky_than_element"],
            "trung_dung": d["dung_than_element"] in dung,
            "trung_dung_hoac_hy": bool(hanh_may & set(dung)),
            "trung_ca_hai_cach_doc": bool((hanh_may | hanh_hai) & set(dung)),
            "nguoc": d["ky_than_element"] in dung,      # máy gọi là kỵ đúng hành sách lấy làm dụng thần
            "nguoc_ca_hai_cach_doc": (d["ky_than_element"] in dung
                                      and (not doc_hai or doc_hai["ky_than_element"] in dung)),
            "co_cach_doc_thu_hai": bool(doc_hai),
        })

    def dem(ds, khoa):
        return sum(1 for x in ds if x[khoa])

    ro = [x for x in tung_la if x["sach_goi"] is not None]
    theo_vung = {}
    for v in ("tren", "giua", "duoi", "doi_hanh", "dac_biet"):
        ds = [x for x in ro if x["vung"] == v]
        theo_vung[v] = {"so_la": len(ds), "trung": dem(ds, "trung_vuong_nhuoc"),
                        "sach_goi_vuong": sum(1 for x in ds if x["sach_goi"] == "vuong"),
                        "sach_goi_nhuoc": sum(1 for x in ds if x["sach_goi"] == "nhuoc")}
    tong = {
        "so_la": len(tung_la),
        "so_la_sach_noi_ro_vuong_nhuoc": len(ro),
        "trung_vuong_nhuoc": dem(ro, "trung_vuong_nhuoc"),
        "vuong_nhuoc_theo_vung": theo_vung,
        "trung_dung": dem(tung_la, "trung_dung"),
        "trung_dung_hoac_hy": dem(tung_la, "trung_dung_hoac_hy"),
        "trung_ca_hai_cach_doc": dem(tung_la, "trung_ca_hai_cach_doc"),
        "nguoc": dem(tung_la, "nguoc"),
        "nguoc_ca_hai_cach_doc": dem(tung_la, "nguoc_ca_hai_cach_doc"),
        "la_dac_biet_theo_may": [x["so"] for x in tung_la if x["vung"] == "dac_biet"],
        "la_lech_vuong_nhuoc": [x["so"] for x in ro if not x["trung_vuong_nhuoc"]],
        "la_nguoc": [x["so"] for x in tung_la if x["nguoc"]],
        "la_nguoc_ca_hai_cach_doc": [x["so"] for x in tung_la if x["nguoc_ca_hai_cach_doc"]],
    }
    return {"tung_la": tung_la, "tong": tong}


# Số đo ngày 24/12/2026 (chạy `scripts/doi_chieu_vi_du_dung_than.py`). Trang in các con số này.
KET_QUA = {
    "so_la": 40,
    "so_la_sach_noi_ro_vuong_nhuoc": 30,
    "trung_vuong_nhuoc": 20,
    "vuong_nhuoc_theo_vung": {
        "tren": {"so_la": 9, "trung": 9, "sach_goi_vuong": 9, "sach_goi_nhuoc": 0},
        "giua": {"so_la": 10, "trung": 4, "sach_goi_vuong": 4, "sach_goi_nhuoc": 6},
        "duoi": {"so_la": 7, "trung": 6, "sach_goi_vuong": 1, "sach_goi_nhuoc": 6},
        "doi_hanh": {"so_la": 1, "trung": 0, "sach_goi_vuong": 0, "sach_goi_nhuoc": 1},
        "dac_biet": {"so_la": 3, "trung": 1, "sach_goi_vuong": 1, "sach_goi_nhuoc": 1},
    },
    "trung_dung": 16,
    "trung_dung_hoac_hy": 21,
    "trung_ca_hai_cach_doc": 35,
    "nguoc": 13,
    "nguoc_ca_hai_cach_doc": 3,
    "la_dac_biet_theo_may": [5, 18, 27, 40],
    "la_lech_vuong_nhuoc": [2, 5, 9, 15, 16, 22, 23, 33, 34, 40],
    "la_nguoc": [2, 3, 9, 20, 21, 22, 23, 27, 33, 34, 35, 36, 40],
    "la_nguoc_ca_hai_cach_doc": [3, 9, 22],
}

# Lời trang in ra dưới phần vượng nhược và dụng thần. Mọi con số lấy từ KET_QUA (bài kiểm buộc như vậy).
LOI_DOI_CHIEU = (
    "Sách có hai lối: tính điểm theo bảng (tr. 331–355, 377–386) và luận bằng lời ở 40 lá ví dụ (tr. 397–431). "
    "Trang làm theo lối thứ nhất. Đem 40 lá ấy cho máy của trang chạy: trong 30 lá sách nói rõ vượng hay nhược, "
    "máy trùng 20 lá. Chỗ lệch dồn về các lá phe mình được 40–55% số độ (10 lá, trùng 4); từ 55% trở lên thì "
    "trùng cả 9 lá. Về dụng thần, hành máy chọn trùng hành sách chọn ở 16 trên 40 lá; tính cả hỉ thần và cách "
    "đọc thứ hai mà trang bày ra thì hành sách chọn có mặt ở 35 lá. Còn 3 lá (tr. 399, 404, 415) máy gọi là kỵ "
    "đúng hành sách lấy làm dụng thần. Chương 23 (tr. 583–629) có thêm sáu lá sách luận trọn: máy trùng sách về "
    "vượng nhược ở cả 6 lá, về hành dụng thần ở 3 lá. Mười lăm lá của phần nhập môn (tr. 181–198): máy trùng về vượng "
    "nhược ở 10 lá, về hành dụng thần ở 6 lá; tính cả cách đọc thứ hai thì hành sách chọn có mặt ở 12 lá."
)
