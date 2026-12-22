"""Bộ hợp nhất hai máy đọc sách quét (scripts/doc_sach_gg.py): so chữ, bỏ phiếu, luật chữ nghề, tách đoạn."""
import importlib.util
import json
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("doc_sach_gg", GOC / "scripts" / "doc_sach_gg.py")
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)

KHUNG = [[0.2, 0.2], [0.8, 0.2], [0.8, 0.5], [0.2, 0.5]]


def trang(*khoi):
    return {"chu": "\n".join(c for c, _ in khoi), "khoi": [{"chu": c, "khung": k} for c, k in khoi]}


def test_hai_may_giong_nhau_thi_khong_co_cho_lech():
    chu, lech = m.so_hai_may("道之道,尽之于天矣;\n天之道,尽之于地矣。", "道之道，尽之于天矣； 天之道，尽之于地矣。")
    assert lech == []  # khoảng trắng, xuống dòng, dấu câu hai dạng không tính là lệch
    assert chu.startswith("道之道,尽之于天矣")


def test_ban_thu_ba_bo_phieu_cho_ban_kia_thi_sua_ban_nen():
    nen, kia = "此动通数,虽乾坤亦在其间也", "此动植通数,虽乾坤亦在其间也"
    chu, lech = m.so_hai_may(nen, kia, ba="……此动植通数,虽乾坤亦在其间也……")
    assert [x["phieu"] for x in lech] == ["kia"]
    assert chu == kia


def test_ban_thu_ba_bo_phieu_cho_ban_nen_thi_giu_nguyen():
    nen, kia = "黄氏以太极为道,从太极生两仪", "黄氏太极为道,从太极生两仪"
    chu, lech = m.so_hai_may(nen, kia, ba="黄氏以太极为道,从太极生两仪")
    assert [x["phieu"] for x in lech] == ["nen"] and chu == nen


def test_khong_ai_phan_xu_duoc_thi_giu_ban_nen_va_gan_co():
    chu, lech = m.so_hai_may("合非同穿凿漆设之说也", "合非同穿凿潻设之说也")
    assert [x["phieu"] for x in lech] == ["chua_ro"] and "漆" in chu


def test_lech_mot_chu_ma_mot_ben_la_chu_hiem_thi_tin_chu_hiem():
    chu, lech = m.so_hai_may("乾、夫、大有、大壮四卦", "乾、夬、大有、大壮四卦")
    assert [x["phieu"] for x in lech] == ["hiem"] and chu == "乾、夬、大有、大壮四卦"
    chu, lech = m.so_hai_may("乾、夬、大有、大壮四卦", "乾、夫、大有、大壮四卦")  # bản nền đã đúng thì giữ
    assert [x["phieu"] for x in lech] == ["nen"] and "夬" in chu


def test_cap_thuy_hau_la_dau_hieu_cua_que_cau():
    chu, lech = m.so_hai_may("冬至为复,夏至为始,天根月窟", "冬至为复,夏至为后,天根月窟")
    assert lech[0]["phieu"] == "cap" and lech[0]["thanh"] == "姤"
    assert chu == "冬至为复,夏至为姤,天根月窟"


def test_bang_sua_chu_nghe_co_ghi_so_va_khong_dung_chu_that():
    chu, so = m.sua_theo_bang("运入垢中;再扔而后挂;揲着之法;着数全;兌为泽。他带着学生,周而复始。", m.SUA_SACH_DICH)
    assert chu == "运入姤中;再扐而后挂;揲蓍之法;蓍数全;兑为泽。他带着学生,周而复始。"
    assert len(so) == 5 and all(x["vi_sao"] and x["quanh"] for x in so)
    chu, so = m.sua_theo_bang("著德圆,故著存一;五十者,蓄数也;菁数五十。著《皇极经世书》,著见于方策,积蓄。", m.SUA_SACH_DICH)
    assert chu == "蓍德圆,故蓍存一;五十者,蓍数也;蓍数五十。著《皇极经世书》,著见于方策,积蓄。"
    assert len(so) == 4


def test_hai_cach_viet_cua_chu_doai_khong_tinh_la_lech():
    assert m.so_hai_may("乾兑离震", "乾兌离震")[1] == []


def test_chu_than_bo_le_trang_va_so_trang():
    le_phai = [[0.9, 0.1], [0.95, 0.1], [0.95, 0.6], [0.9, 0.6]]
    so_trang = [[0.4, 0.96], [0.5, 0.96], [0.5, 0.98], [0.4, 0.98]]
    t = trang(("道之道,尽之于天矣。", KHUNG), ("皇极经世书今说", le_phai), ("〇九三", so_trang))
    assert m.chu_than(t) == "道之道,尽之于天矣。"


def test_tach_doan_ghep_dong_va_nhan_de_muc():
    dong = ["一" * 30 + "。" if i % 4 == 3 else "一" * 32 for i in range(8)]
    chu = "\n".join(["是《皇极经世》的精神。", "第三节道之道尽于天矣", *dong[:3], "一" * 10 + "。", *dong[4:7], "一" * 32])
    doan = m.tach_doan(chu)
    assert [d["loai"] for d in doan] == ["doan", "de_muc", "doan", "doan"]
    assert doan[1]["zh"] == "第三节道之道尽于天矣"
    assert doan[2]["zh"].endswith("一" * 10 + "。") and "dang_do" not in doan[2]
    assert doan[3].get("dang_do") is True  # dòng cuối trang còn đầy: đoạn chạy sang trang sau


def test_hop_trang_va_lenh_hop_ghi_tep_theo_so_trang_sach(tmp_path):
    tho = tmp_path / "tho"
    tho.mkdir()
    a = trang(("乾、夫、大有。运入垢中。", KHUNG))
    b = trang(("乾、夬、大有。运入垢中。", KHUNG))
    (tho / "t0118.docai.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")
    (tho / "t0118.vision.json").write_text(json.dumps(b, ensure_ascii=False), encoding="utf-8")
    (tho / "t0119.docai.json").write_text(json.dumps(a, ensure_ascii=False), encoding="utf-8")  # thiếu máy thứ hai

    class A:
        ra, lech, mineru = tmp_path, 1, None

    assert m.lenh_hop(A) == 0
    p = json.loads((tmp_path / "han" / "p0117.json").read_text(encoding="utf-8"))
    assert p["trang"] == 117 and p["trang_pdf"] == 118
    assert p["chu"] == "乾、夬、大有。运入姤中。"
    assert p["so"]["da_sua"] == 1 and p["so"]["sua_bang"] == 1 and p["so"]["chua_ro"] == 0
    bc = json.loads((tmp_path / "bao_cao_hop.json").read_text(encoding="utf-8"))
    assert bc["tong"]["trang"] == 1 and bc["tong"]["thieu_may"] == [119]


# ───────────────────────── sách tiếng Việt: so theo từ, bỏ phiếu bằng kho chữ ─────────────────────────
KHO = m.dem_kho_chu(["Sao Thái Âm gặp Kình Dương Đà La thì nhân ly tài tán."] * 6 + ["Hỏa khắc kim, thủy khắc hỏa, bàn về sao Hóa Kỵ."] * 6
                    + ["Kinh sách xưa viết rằng chỗ này phải đọc cho kỹ."] * 30)


def test_viet_ben_kia_ra_chu_hop_ngu_canh_thi_sua_ban_nen():
    chu, lech = m.so_hai_may_viet("Sao Thái Âm gặp Kinh Dương Đà La", "Sao Thái Âm gặp Kình Dương Đà La", KHO)
    assert [x["phieu"] for x in lech] == ["kia"]  # "Kinh" là chữ có thật, nhưng "gặp kình" / "kình dương" mới là cặp sách hay viết
    assert chu == "Sao Thái Âm gặp Kình Dương Đà La"


def test_viet_ban_nen_dung_thi_giu_nguyen():
    chu, lech = m.so_hai_may_viet("thủy khắc hỏa, bàn về sao", "thủy khắc hóa, bàn về sao", KHO)
    assert [x["phieu"] for x in lech] == ["nen"]
    assert chu == "thủy khắc hỏa, bàn về sao"


def test_viet_chu_khong_co_trong_kho_thi_thua():
    chu, lech = m.so_hai_may_viet("nhân ly tài tánn.", "nhân ly tài tán.", KHO)
    assert [(x["nen"], x["kia"], x["phieu"]) for x in lech] == [("tánn.", "tán.", "kia")]
    assert chu == "nhân ly tài tán."


def test_viet_lech_ve_con_so_thi_khong_doan():
    chu, lech = m.so_hai_may_viet("gặp Kình Dương năm 12 tuổi", "gặp Kình Dương năm 72 tuổi", KHO)
    assert [x["phieu"] for x in lech] == ["chua_ro"]
    assert "12" in chu  # giữ bản nền, gắn cờ cho người xem ảnh


def test_viet_chi_lech_dau_cau_chu_hoa_cho_ngat_thi_bo_qua():
    chu, lech = m.so_hai_may_viet("*Âm Dương lạc hãm,\nthêm Hình Kỵ", "* âm dương lạc hãm thêm Hình Kỵ.", KHO)
    assert lech == []
    assert chu == "*Âm Dương lạc hãm,\nthêm Hình Kỵ"


def test_viet_khong_co_kho_chu_hoac_thua_thieu_chu_thi_gan_co():
    _, lech = m.so_hai_may_viet("gặp Kinh Dương", "gặp Kình Dương", None)
    assert [x["phieu"] for x in lech] == ["chua_ro"]
    chu, lech = m.so_hai_may_viet("Sao Thái Âm gặp Dương", "Sao Thái Âm gặp Kình Dương", KHO)
    assert [x["phieu"] for x in lech] == ["chua_ro"] and chu == "Sao Thái Âm gặp Dương"


SAO_THU = ["Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ", "Thái Âm", "Tham Lang", "Cự Môn", "Thiên Tướng",
           "Thiên Lương", "Thất Sát", "Phá Quân", "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật"]


def test_bo_so_trang_va_ten_sach_chay_dau_trang_ke_ca_khi_may_doc_sai_dau():
    trang_sach = {n: f"{n - 1}\nTỬ VI TINH {'ĐIỀN' if n % 3 == 0 else 'ĐIỂN'}\nBàn về sao {SAO_THU[n]}.\nHết phần {SAO_THU[n]}" for n in range(2, 22)}
    ra = m.bo_dau_cuoi_trang(trang_sach)
    assert ra[5] == ("Bàn về sao Liêm Trinh.\nHết phần Liêm Trinh", 4)
    assert all("TINH" not in chu for chu, _ in ra.values())  # cả dạng đọc sai dấu cũng bị bỏ
    assert [so for _, so in ra.values()] == list(range(1, 21))


def test_khong_bo_nham_dong_than_trang_chi_gap_mot_lan():
    trang_sach = {n: f"Luận về sao {SAO_THU[n]}\n{SAO_THU[n]} thuộc hành gì.\n{n}" for n in range(1, 13)}
    ra = m.bo_dau_cuoi_trang(trang_sach)
    assert ra[3] == ("Luận về sao Vũ Khúc\nVũ Khúc thuộc hành gì.", 3)
    # dòng chỉ khác nhau ở con số mà lặp ở đầu hầu hết các trang ("Chương 3", "Chương 5"…) thì đúng là đầu trang: bị bỏ
    lap = m.bo_dau_cuoi_trang({n: f"Quyển thượng trang {n}\nBàn về sao {SAO_THU[n]}." for n in range(1, 13)})
    assert lap[3] == ("Bàn về sao Vũ Khúc.", None)


def test_lenh_hop_viet_ghi_trang_va_giu_trang_chi_mot_may_doc_duoc(tmp_path):
    tho = tmp_path / "tho"
    tho.mkdir()
    for n in range(1, 7):
        than = f"{n}\nSÁCH THỬ\nSao Thái Âm gặp Kình Dương Đà La thì nhân ly tài tán.\nRiêng trang {n}."
        (tho / f"t{n:04d}.vision.json").write_text(json.dumps({"chu": than}, ensure_ascii=False), encoding="utf-8")
        if n != 4:  # trang 4 Document AI không đọc được
            (tho / f"t{n:04d}.docai.json").write_text(json.dumps({"chu": than.replace("Kình", "Kinh") if n == 2 else than}, ensure_ascii=False), encoding="utf-8")
    kho = tmp_path / "kho.json"
    kho.write_text(json.dumps(KHO, ensure_ascii=False), encoding="utf-8")

    class A:
        ra, ngon, kho_chu = tmp_path, "vi", kho

    assert m.lenh_hop(A) == 0
    dong = [json.loads(d) for d in (tmp_path / "trang.jsonl").read_text(encoding="utf-8").split("\n") if d]
    assert [d["trang_pdf"] for d in dong] == [1, 2, 3, 4, 5, 6]
    assert [d["nguon"] for d in dong] == ["gg2may", "gg2may", "gg2may", "gg1may", "gg2may", "gg2may"]
    assert dong[1]["chu"].startswith("Sao Thái Âm gặp Kình Dương") and dong[1]["trang_in"] == 2  # đã sửa theo phiếu, đã bỏ đầu trang
    p2 = json.loads((tmp_path / "viet" / "p0002.json").read_text(encoding="utf-8"))
    assert p2["so"]["da_sua"] == 1 and p2["doan"][0]["vi"].startswith("Sao Thái Âm")
    bc = json.loads((tmp_path / "bao_cao_hop.json").read_text(encoding="utf-8"))["tong"]
    assert bc["trang"] == 6 and bc["thieu_may"] == [4] and bc["da_sua"] == 1 and bc["co_kho_chu"] is True
    assert bc["khop_trung_vi"] is None and bc["trang_khop_duoi_90"] == 0  # trang thử quá ngắn (dưới 30 từ): không chấm mức khớp
    assert "khop" in dong[0]


def test_lenh_kho_chu_dem_chu_va_cap_chu_tu_trang_jsonl(tmp_path):
    f = tmp_path / "trang.jsonl"
    f.write_text("\n".join(json.dumps({"trang_pdf": i, "chu": "Thái Âm miếu địa.\u2028Thái Âm hãm địa"}, ensure_ascii=False) for i in range(3)) + "\n"
                 + json.dumps({"trang_pdf": 9, "chu": "Thái Mĩ chữ máy đọc không vào kho", "nguon": "gg2may"}, ensure_ascii=False) + "\n", encoding="utf-8")

    class A:
        tu, ra = [f], tmp_path / "kho" / "kho.json"

    assert m.lenh_kho_chu(A) == 0  # dấu ngắt dòng lạ (U+2028) nằm trong chữ không được làm vỡ việc đọc tệp
    kho = json.loads(A.ra.read_text(encoding="utf-8"))
    assert kho["mot"]["thái"] == 6 and kho["hai"]["thái âm"] == 6 and "địa" in kho["mot"]
    assert "mĩ" not in kho["mot"]  # trang do máy đọc (nguon gg…) không được nuôi lại kho chữ dùng để chấm chính máy


def test_lo_hong_thi_doc_lai_tung_trang_de_cuu_trang_lanh(tmp_path):
    lenh = tmp_path / "may_gia.py"  # máy giả: hỏng khi lô có trang 3, kể cả khi đọc riêng trang 3
    lenh.write_text("#!/usr/bin/env python3\nimport json, sys\na = sys.argv\ndau, cuoi = (int(x) for x in a[a.index('--trang') + 1].split('-'))\n"
                    "if dau <= 3 <= cuoi:\n    sys.exit('KeyError: endIndex')\n"
                    "json.dump({str(p): {'chu': f'trang {p}', 'khoi': []} for p in range(dau, cuoi + 1)}, open(a[a.index('--ra') + 1], 'w'))\n", encoding="utf-8")
    lenh.chmod(0o755)
    tho = tmp_path / "tho"
    tho.mkdir()
    ket = m.doc_lo(tmp_path / "sach.pdf", 1, 5, "vision", tho, "thu", str(lenh), "vi")
    assert sorted(f.name for f in tho.iterdir()) == ["t0001.vision.json", "t0002.vision.json", "t0004.vision.json", "t0005.vision.json"]
    assert ket.count("HỎNG") == 1 and "3-3" in ket


def test_hai_may_khac_thu_tu_doc_thi_ghi_doi_cho_khong_chen_lap():
    # Đầu trang «紫微斗数卷之一» máy nền đặt ở đầu, máy kia đặt ở cuối: cùng chữ, khác chỗ. Không phải chỗ lệch cần người xem,
    # và dù bản thứ ba có cụm ấy ở cuối thì cũng không được chèn thêm lần nữa vào bản nền.
    nen = "紫微斗数卷之一\n命坐空乡定出家文昌文曲福不全\n天机七杀破军同"
    kia = "命坐空乡定出家文昌文曲福不全\n天机七杀破军同\n紫微斗数卷之一"
    chu, lech = m.so_hai_may(nen, kia, "命坐空乡定出家文昌文曲福不全天机七杀破军同紫微斗数卷之一")
    assert [v["phieu"] for v in lech] == ["doi_cho", "doi_cho"]
    assert m.chi_han(chu) == m.chi_han(nen) and all("_cho" not in v for v in lech)


def test_tieng_viet_cum_chu_doi_cho_khong_tinh_la_lech_va_van_tinh_la_khop():
    than = "Cung Mệnh có Thái Âm miếu vượng đắc địa tọa thủ gặp nhiều cát tinh hội hợp là người suốt đời được sung sướng"
    docai = {"chu": "TỬ VI NGHIỆM LÝ\n" + than}
    vision = {"chu": than + "\nTỬ VI NGHIỆM LÝ"}
    t = m.hop_trang_viet(docai, vision, None)
    assert [v["phieu"] for v in t["lech"]] == ["doi_cho", "doi_cho"]
    assert t["so"]["chua_ro"] == 0 and t["so"]["doi_cho"] == 2 and t["so"]["khop"] == 1.0
    assert t["chu"] == docai["chu"]
    # cụm chỉ một máy có (không có bản đối ở chỗ khác) vẫn là chỗ chưa rõ
    t2 = m.hop_trang_viet(docai, {"chu": than}, None)
    assert [v["phieu"] for v in t2["lech"]] == ["chua_ro"] and t2["so"]["khop"] < 1.0


def test_thang_quy_doi_muc_khop_sang_phan_tu_dung():
    assert m.uoc_dung(1.0) == 0.982 and m.uoc_dung(0.0) == 0.08  # ngoài hai đầu thang thì lấy điểm đo gần nhất, không kéo dài
    assert abs(m.uoc_dung(0.85) - 0.94) < 1e-9 and 0.87 < m.uoc_dung(0.70) < 0.91
    ds = [m.uoc_dung(k / 100) for k in range(0, 101)]
    assert ds == sorted(ds)  # khớp càng cao thì ước càng cao
    assert [m.hang_trang(k) for k in (0.95, 0.9, 0.8, 0.6, 0.2)] == ["sach", "sach", "dung_duoc", "kem", "hong"]
