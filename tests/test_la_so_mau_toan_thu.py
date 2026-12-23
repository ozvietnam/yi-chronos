"""Lá số mẫu trong «紫微斗数全书» quyển 4 làm bộ thử cho phép an Mệnh, định Cục, an Tử Vi của máy (engine/tu_vi/an_sao.py).

Dữ liệu: data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json (chép từ ảnh trang sách, xem khoá «nguon»).
Nếu bài này đỏ sau khi đổi phép an sao: máy đang lệch với chính các lá số in trong sách gốc — xem lại bản sửa trước khi sửa số ở đây.
"""
import collections
import json
from pathlib import Path

from engine.tu_vi import an_sao as A

GOC = Path(__file__).resolve().parents[1]
D = json.loads((GOC / "data/tu_dien_co_nguon/la_so_mau_toan_thu_quyen4.json").read_text(encoding="utf-8"))
CAN = dict(zip("甲乙丙丁戊己庚辛壬癸", A.STEMS_TVI))
CHI_HAN = "子丑寅卯辰巳午未申酉戌亥"
CHI = dict(zip(CHI_HAN, A.BRANCHES_TVI))
HAN_SAO = dict(zip(("Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ", "Thái Âm", "Tham Lang",
                    "Cự Môn", "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân"),
                   "紫微 天機 太陽 武曲 天同 廉貞 天府 太陰 貪狼 巨門 天相 天梁 七殺 破軍".split()))
TEN_CUC = {2: "水二局", 3: "木三局", 4: "金四局", 5: "土五局", 6: "火六局"}


def tinh(r: dict, **sua) -> tuple[str, str]:
    """(chi cung Mệnh, tên Cục) máy tính từ dòng sinh của một lá; `sua` thay một dữ kiện theo «sua_de_xuat»."""
    r = {**r, **sua}
    menh = A.cung_menh_index(r["thang"], A.hour_index_from_branch(CHI[r["gio"]]))
    return CHI_HAN[menh], TEN_CUC[A.cuc_so(CAN[r["nam_can"]], A.BRANCHES_TVI[menh])]


def test_du_114_la_mot_la_ban_in_khuyet():
    la = D["la"]
    assert len(la) == 114 and len({(r["trang_tep"], r["ben"]) for r in la}) == 114
    assert [r["trang_tep"] for r in la if "khuyet" in r] == [230]
    assert collections.Counter(r["am_duong_gioi"] for r in la) == {"陽男": 61, "陰男": 48, "陽女": 3, "陰女": 2}
    for r in la:
        if "khuyet" not in r:
            assert r["nam_can"] in CAN and r["nam_chi"] in CHI and 1 <= r["thang"] <= 12 and 1 <= r["ngay"] <= 30 and r["gio"] in CHI
            # phép thử độc lập cho bản chép: chữ 陽/陰 ở ô giữa phải khớp can năm (甲丙戊庚壬 là dương)
            assert (r["am_duong_gioi"][0] == "陽") == (r["nam_can"] in "甲丙戊庚壬"), (r["trang_tep"], r["ten"])
            # can và chi năm phải cùng tính âm dương (không có năm 甲丑)
            assert ("甲乙丙丁戊己庚辛壬癸".index(r["nam_can"]) - CHI_HAN.index(r["nam_chi"])) % 2 == 0, (r["trang_tep"], r["ten"])


def test_cuc_may_tinh_trung_cuc_sach_in_o_100_tren_113_la():
    du = [r for r in D["la"] if "khuyet" not in r]
    khac = [(r["trang_tep"], r["ben"]) for r in du if tinh(r)[1] != r["cuc_in"]]
    assert len(du) == 113 and len(khac) == 13
    # 13 lá khác đều đã có mục phân xử, và chỉ 13 lá ấy có
    assert khac == [(r["trang_tep"], r["ben"]) for r in D["la"] if "phan_xu" in r]
    assert collections.Counter(r["phan_xu"]["loai"] for r in D["la"] if "phan_xu" in r) == {
        "nhan_cuc_in_lam": 4, "nhan_cuc_in_sai": 2, "dong_sinh_in_sai": 4, "chua_phan_xu": 3}


def test_bon_nhan_cuc_in_lam_deu_trung_mot_nua_voi_cuc_may_tinh():
    """«木二局», «水三局» không phải tên Cục nào: hoặc chữ hành, hoặc chữ số của nhãn trùng với Cục máy tính."""
    for r in D["la"]:
        if r.get("phan_xu", {}).get("loai") == "nhan_cuc_in_lam":
            assert r["cuc_in"] not in TEN_CUC.values()
            may = tinh(r)[1]
            assert (r["cuc_in"][0] == may[0]) != (r["cuc_in"][1] == may[1]), (r["ten"], r["cuc_in"], may)


def test_hai_la_nhan_cuc_in_sai_thi_tu_vi_ve_trong_la_dung_cho_may_an():
    """Khổng Tử (tr.201): Tử Vi vẽ ở Dậu; Trần Bình (tr.208): Tử Vi vẽ ở Thìn — đúng chỗ máy an theo Cục máy tính."""
    ve = {(201, "phai"): ("子", "酉"), (208, "phai"): ("子", "辰")}
    for r in D["la"]:
        k = (r["trang_tep"], r["ben"])
        if k in ve:
            menh, cuc = tinh(r)
            so_cuc = next(s for s, t in TEN_CUC.items() if t == cuc)
            assert (menh, CHI_HAN[A.tu_vi_position(so_cuc, r["ngay"])]) == ve[k]


def test_bon_dong_sinh_in_sai_sua_theo_sao_trong_la_thi_ra_dung_cuc_sach_in():
    n = 0
    for r in D["la"]:
        px = r.get("phan_xu", {})
        if px.get("loai") == "dong_sinh_in_sai":
            assert tinh(r, **px["sua_de_xuat"])[1] == r["cuc_in"], r["ten"]
            n += 1
    assert n == 4


def _may(r: dict, **sua) -> tuple[str, str, int]:
    """(chi cung Mệnh, chi ô Tử Vi, số Cục) máy tính từ dòng sinh."""
    r = {**r, **sua}
    menh = A.cung_menh_index(r["thang"], A.hour_index_from_branch(CHI[r["gio"]]))
    cuc = A.cuc_so(CAN[r["nam_can"]], A.BRANCHES_TVI[menh])
    return CHI_HAN[menh], CHI_HAN[A.tu_vi_position(cuc, r["ngay"])], cuc


def test_nhan_cung_menh_ve_trong_la_nam_dung_o_may_an():
    """Soát bằng mắt 113 lá: ô máy chỉ có nhãn 命垣 / 命宫 hay không. Theo dòng in: 107 lá; thêm 3 lá sau khi đọc theo «sua_de_xuat»."""
    du = [r for r in D["la"] if "khuyet" not in r]
    assert all("la_ve" in r for r in du)
    co = [r for r in du if r["la_ve"]["menh"]]
    theo_in = [r for r in co if _may(r)[0] == r["la_ve"]["menh"]]
    assert (len(du), len(co), len(theo_in)) == (113, 110, 107)
    con = [r for r in co if r not in theo_in]
    assert sorted((r["trang_tep"], r["ben"]) for r in con) == [(223, "phai"), (229, "trai"), (257, "phai")]
    for r in con:  # ba lá dòng sinh in sai giờ hoặc tháng: đọc theo đề xuất thì nhãn Mệnh về đúng ô
        assert _may(r, **r["phan_xu"]["sua_de_xuat"])[0] == r["la_ve"]["menh"]
    assert all(r["phan_xu"]["loai"] == "chua_phan_xu" for r in du if not r["la_ve"]["menh"])


def test_hai_chu_tu_vi_ve_trong_la_so_voi_o_may_an():
    """97 lá in 紫微 đúng ô máy chỉ theo dòng in; 3 lá nữa sau «sua_de_xuat»; 4 lá không in hai chữ ấy; 6 lá lệch ngày; 3 lá chưa phân xử."""
    du = [r for r in D["la"] if "khuyet" not in r]
    dem = collections.Counter()
    for r in du:
        v, sua = r["la_ve"], r.get("phan_xu", {}).get("sua_de_xuat", {})
        if v["menh"] is None:
            dem["chua"] += 1
        elif v.get("khuyet_chu_tu_vi"):
            # không in 紫微, nhưng 天府 nằm đúng chỗ đối với ô Tử Vi máy chỉ
            assert v["tu_vi"] is None
            assert CHI_HAN[A.thien_phu_position(CHI_HAN.index(_may(r)[1]))] == v["thien_phu"], r["ten"]
            dem["khuyet_chu"] += 1
        elif "lech_ngay" in v:
            _, tv, cuc = _may(r)
            assert tv == v["lech_ngay"]["theo_dong_in"] != v["tu_vi"] and TEN_CUC[cuc] == r["cuc_in"]
            hop = [n for n in range(1, 31) if CHI_HAN[A.tu_vi_position(cuc, n)] == v["tu_vi"]]
            assert hop == v["lech_ngay"]["ngay_hop"] and r["ngay"] not in hop
            dem["lech_ngay"] += 1
        elif _may(r)[1] == v["tu_vi"]:
            dem["trung_theo_dong_in"] += 1
        else:
            assert _may(r, **sua)[1] == v["tu_vi"] and sua, r["ten"]
            dem["trung_sau_khi_sua"] += 1
    assert dem == {"trung_theo_dong_in": 97, "trung_sau_khi_sua": 3, "khuyet_chu": 4, "lech_ngay": 6, "chua": 3}
    # sáu lá lệch ngày: Cục in vẫn trùng Cục máy, nên phép thử Cục không thấy được chỗ lệch này
    assert sorted((r["trang_tep"], r["ben"]) for r in du if "lech_ngay" in r["la_ve"]) == [
        (202, "phai"), (203, "phai"), (210, "phai"), (237, "phai"), (239, "phai"), (249, "trai")]


# ── Sao trong 12 ô (scripts/doc_o_la_so.py, 23/12/2026) ─────────────────────────────────────────────────────────────

O12 = {(r["trang_tep"], r["ben"]): r["sao"] for r in json.loads(
    (GOC / "data/tu_dien_co_nguon/la_so_mau_12_o_toan_thu_quyen4.json").read_text(encoding="utf-8"))["la"]}


def _la_sach() -> list[tuple[dict, dict]]:
    """(lá, sao đọc được) của các lá có dòng sinh hợp với hình; lá sách in lệch ngày thì lấy ngày hợp với hình."""
    ra = []
    for r in D["la"]:
        if "khuyet" in r or r.get("phan_xu", {}).get("loai") == "chua_phan_xu":
            continue
        r = {**r, **r.get("phan_xu", {}).get("sua_de_xuat", {})}
        if "lech_ngay" in r["la_ve"]:
            r["ngay"] = r["la_ve"]["lech_ngay"]["ngay_hop"][0]
        ra.append((r, O12[r["trang_tep"], r["ben"]]))
    return ra


def test_23_sao_may_an_dung_o_sach_ve():
    """14 chính tinh và 9 phụ tinh: 1.800 chỗ đọc được, máy đặt cùng ô ở hơn 98%; chỗ lệch là lỗi khắc lẻ tẻ, không sao nào lệch theo luật."""
    dung, lech = collections.Counter(), collections.Counter()
    for r, sao in _la_sach():
        tv = CHI_HAN.index(_may(r)[1])
        can, gio = CAN[r["nam_can"]], A.hour_index_from_branch(CHI[r["gio"]])
        khoi, viet = A.thien_khoi_viet(can)
        o = {HAN_SAO[k]: v for k, v in A.place_14_chinh_tinh(tv).items()} | {
            "左輔": A.ta_phu(r["thang"]), "右弼": A.huu_bat(r["thang"]), "文昌": A.van_xuong(gio), "文曲": A.van_khuc(gio),
            "天魁": khoi, "天鉞": viet, "祿存": A.loc_ton(can), "擎羊": A.kinh_duong(can), "陀羅": A.da_la(can)}
        for s, i in o.items():
            if s in sao:
                (dung if CHI_HAN[i] in sao[s] else lech)[s] += 1
    assert len(dung) == 23 and min(dung.values()) >= 45, dung
    assert sum(dung.values()) >= 1750 and sum(lech.values()) <= 0.02 * sum(dung.values()), lech
    assert max(lech.values()) <= 3, lech


def test_hoa_linh_trong_la_sach_an_theo_chi_nam_khong_dem_gio():
    """Cả 114 lá đặt Hỏa, Linh ngay ở cung mà bài quyết nêu theo chi năm. Máy đang đếm thêm giờ sinh (lối của Trung Châu), nên chỉ
    trùng ở những lá sinh giờ Tý. Test này giữ SỰ THẬT TRONG SÁCH; đổi lối của máy hay không là việc của ADR."""
    theo_nam, co_gio, tong = 0, 0, 0
    for r, sao in _la_sach():
        chi, gio = CHI[r["nam_chi"]], A.hour_index_from_branch(CHI[r["gio"]])
        for s, khoi, may in zip(("火星", "鈴星"), A.hoa_linh_tinh(chi, 1), A.hoa_linh_tinh(chi, gio), strict=True):
            if s in sao:
                tong += 1
                theo_nam += CHI_HAN[khoi] in sao[s]
                co_gio += CHI_HAN[may] in sao[s]
    assert theo_nam == tong >= 130
    assert co_gio <= 0.15 * tong


def test_dau_quan_trong_la_sach_tinh_theo_nam_dang_xem():
    """Lá mẫu vẽ cho NĂM MẤT của chủ lá: 斗君 đếm từ ô có chữ 太歲 của năm ấy, đúng câu «於流年太歲宮起正月» (trang in 72)."""
    co = [(r, s) for r, s in _la_sach() if len(s.get("斗君", "")) == 1 and len(s.get("太歲", "")) == 1]
    assert len(co) >= 6
    for r, s in co:
        assert CHI_HAN[A.dau_quan(CHI[s["太歲"]], r["thang"], CHI[r["gio"]])] == s["斗君"], r["ten"]
