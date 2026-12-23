"""ADR-0024: bài đọc sâu 99 xu viết ở nền. Khoá luật tiền và luật riêng tư: bài hỏng không trừ, không trừ hai lần, không ai đọc bài người khác."""
import json
import sqlite3

import pytest
from fastapi.testclient import TestClient

from api import auth
from api.main import app
from engine import xu_wallet
from engine.tu_vi import analyzer as A
from engine.tu_vi import doc_sau_nen as N

SINH = "1990-08-15T09:00:00"
URL, HOI = "/api/tu-vi/phe-menh-sau", "/api/tu-vi/phe-menh-sau/tinh-trang?person_key=self"
BAI = {"status": "ok", "phe_menh_sau": {"ket_tam_an": "Bài."}}


@pytest.fixture
def san(users_db, tmp_path, monkeypatch):
    """Hai khách, mỗi người 150 xu; đồng hồ giả; hàng đợi giả chỉ ghi lại việc; máy viết giả lưu một bài ngắn."""
    monkeypatch.setattr(A, "CACHE_ROOT", tmp_path / "bai")
    ra = type("San", (), {})()
    ra.gio, ra.viec, ra.kq, ra.may = [1000.0], [], dict(BAI), TestClient(app)
    monkeypatch.setattr(N, "_now", lambda: ra.gio[0])
    monkeypatch.setattr(N, "_gui", lambda viec, uid: ra.viec.append((viec, uid)))

    def viet(self):
        if isinstance(ra.kq, Exception):
            raise ra.kq
        if ra.kq["status"] == "ok":
            self._luu("phe_menh_sau", dict(ra.kq))
        return dict(ra.kq)

    monkeypatch.setattr(A.TuViAnalyzer, "phe_menh_sau", viet)
    db = sqlite3.connect(users_db)
    cot = {r[1]: r for r in db.execute("PRAGMA table_info(user_persons)")}
    ra.khach = []
    for so in (1, 2):
        uid = db.execute("INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)"
                         " VALUES (?, 'Khách', 'x', 'x', 'user', 1)", (f"k{so}@example.com",)).lastrowid
        for khoa in ("self", "me"):
            gia = {"user_id": uid, "person_key": khoa, "name": khoa, "gender": "nam", "birth_datetime_local": SINH, "timezone": "Asia/Ho_Chi_Minh"}
            for ten, r in cot.items():
                if ten not in gia and r[3] and r[4] is None and not r[5]:
                    gia[ten] = 0 if "INT" in (r[2] or "").upper() else ""
            db.execute(f"INSERT INTO user_persons ({','.join(gia)}) VALUES ({','.join('?' * len(gia))})", list(gia.values()))
        ra.khach.append(uid)
    db.commit()
    db.close()
    for uid in ra.khach:
        xu_wallet.grant(uid, 150 - xu_wallet.get_balance(uid), "test")
    ra.la = lambda uid: monkeypatch.setattr(auth, "get_current_user", lambda _r: {"user_id": uid, "role": "user"} if uid else None)
    ra.la(ra.khach[0])
    ra.bam = lambda khoa="self", force=False: ra.may.post(URL, json={"person_key": khoa, "force": force})
    ra.xu = lambda i=0: xu_wallet.get_balance(ra.khach[i])
    return ra


def test_bam_mot_lan_dong_trang_quay_lai_thay_bai(san):
    assert san.may.get(HOI).json() == {"status": "empty"}
    assert san.bam().json()["status"] == "processing" and san.xu() == 150, "chưa có bài thì chưa trừ"
    san.gio[0] += 60
    assert san.may.get(HOI).json()["giay"] == 60
    assert san.bam().json()["status"] == "processing" and len(san.viec) == 1, "bấm thêm lần nữa không xếp thêm bài"
    assert N.chay(*san.viec[0]) == {"status": "ok", "xu": 99}
    ra = san.may.get(HOI).json()
    assert ra["status"] == "ok" and ra["phe_menh_sau"] == BAI["phe_menh_sau"] and san.xu() == 51
    assert san.bam().json()["from_cache"] and len(san.viec) == 1 and san.xu() == 51, "xem lại miễn phí"
    assert N.chay(*san.viec[0]) == {"status": "skipped"} and san.xu() == 51, "hàng đợi gửi trùng cũng không viết lại, không trừ lại"


@pytest.mark.parametrize("hong", [{"status": "error", "message": "Bài thiếu phần."}, RuntimeError("khoá máy hỏng sk-bi-mat")])
def test_bai_hong_thi_khong_tru_xu(san, hong):
    san.kq = hong
    san.bam()
    N.chay(*san.viec[0])
    ra = san.may.get(HOI).json()
    assert ra["status"] == "error" and "Chưa trừ xu" in ra["message"] and "sk-bi-mat" not in ra["message"] and san.xu() == 150
    san.kq = dict(BAI)
    assert san.bam().json()["status"] == "processing"
    N.chay(*san.viec[1])
    assert san.may.get(HOI).json()["status"] == "ok" and san.xu() == 51


def test_may_viet_bi_ngat_thi_noi_ro_va_khong_tru_hai_lan(san):
    san.bam()
    viec, uid = san.viec[0]
    N._doi(uid, viec, ("cho",), trang_thai="viet")           # máy đã nhận rồi tắt ngang, không báo nhịp nữa
    san.gio[0] += N.MAT_NHIP + 1
    ra = san.may.get(HOI).json()
    assert ra["status"] == "error" and "Chưa trừ xu" in ra["message"]
    san.bam()
    assert len(san.viec) == 2 and N._doi(uid, viec, ("viet",)) is None, "máy cũ sống lại cũng không còn quyền trừ xu"
    N.chay(*san.viec[1])
    assert san.xu() == 51


def test_may_cu_viet_xong_muon_khong_tru_xu(san, monkeypatch):
    san.bam()

    def viet_cham(self):
        san.gio[0] += N.MAT_NHIP + 1                         # giữa chừng khách bấm lại
        san.bam()
        self._luu("phe_menh_sau", dict(BAI))
        return dict(BAI)

    monkeypatch.setattr(A.TuViAnalyzer, "phe_menh_sau", viet_cham)
    assert N.chay(*san.viec[0]) == {"status": "skipped"} and san.xu() == 150 and len(san.viec) == 2


def test_viec_xep_hang_qua_lau(san):
    san.bam()
    san.gio[0] += N.CHO_LAU - 1
    assert san.may.get(HOI).json()["status"] == "processing"
    san.gio[0] += 2
    assert san.may.get(HOI).json()["status"] == "error"


def test_thieu_xu_va_moi_luc_mot_bai(san):
    san.bam()
    ra = san.bam("me").json()
    assert ra["reason"] == "busy" and "self" in ra["message"] and len(san.viec) == 1, "không xếp hai bài bằng cùng số xu"
    N.chay(*san.viec[0])
    ra = san.bam("me").json()
    assert ra["reason"] == "insufficient_xu" and (ra["need"], ra["have"]) == (99, 51) and len(san.viec) == 1


def test_viet_lai_hong_thi_van_con_bai_cu(san):
    san.bam()
    N.chay(*san.viec[0])
    xu_wallet.grant(san.khach[0], 99, "test")
    san.kq = {"status": "error", "message": "Hỏng."}
    assert san.bam(force=True).json()["status"] == "processing"
    assert san.may.get(HOI).json()["status"] == "processing", "đang viết lại thì chưa trả bài cũ"
    N.chay(*san.viec[1])
    ra = san.may.get(HOI).json()
    assert ra["status"] == "ok" and "Chưa trừ xu" in ra["luu_y"] and san.xu() == 150


def test_khong_ai_doc_duoc_bai_nguoi_khac(san):
    san.bam()
    N.chay(*san.viec[0])
    san.la(san.khach[1])
    assert san.may.get(HOI).json() == {"status": "empty"} and san.xu(1) == 150
    san.la(None)
    assert san.may.get(HOI).status_code == 401 and san.bam().status_code == 401
    san.la(san.khach[0])
    assert san.may.get("/api/tu-vi/phe-menh-sau/tinh-trang?person_key=../self").status_code == 422
    assert san.may.post(URL, json={"birth_datetime_local": SINH, "gender": "nam"}).status_code == 422, "không có hồ sơ thì không biết quay lại đâu"


def test_doi_ngay_sinh_thi_bai_cu_khong_hien(san, users_db):
    san.bam()
    N.chay(*san.viec[0])
    db = sqlite3.connect(users_db)
    db.execute("UPDATE user_persons SET birth_datetime_local='1991-01-01T10:00:00'")
    db.commit()
    db.close()
    assert san.may.get(HOI).json() == {"status": "empty"}


def test_hang_doi_hong_thi_503_va_khong_ket_phieu(san, monkeypatch):
    def hong(viec, uid):
        raise ConnectionError("redis://bi-mat")
    monkeypatch.setattr(N, "_gui", hong)
    r = san.bam()
    assert r.status_code == 503 and "chưa trừ xu" in r.text and "bi-mat" not in r.text
    assert san.may.get(HOI).json() == {"status": "empty"} and san.xu() == 150


def test_chu_trang_khong_mat_xu(san, monkeypatch):
    monkeypatch.setattr(auth, "get_current_user", lambda _r: {"user_id": san.khach[0], "role": "owner"})
    san.bam()
    assert N.chay(*san.viec[0]) == {"status": "ok", "xu": 0} and san.xu() == 150


def test_phieu_hang_doi_khong_mang_ngay_sinh(monkeypatch):
    """Việc trong hàng đợi chỉ có số phiếu. Cần thư viện celery (máy chủ và CI có đủ)."""
    pytest.importorskip("celery")
    from engine.tasks import jobs
    goi = {}
    monkeypatch.setattr(jobs.phe_menh_sau_run, "apply_async", lambda **k: goi.update(k))
    N._gui("doc-sau-1", 7)
    assert goi["kwargs"] == {"viec": "doc-sau-1", "uid": 7} and "1990" not in json.dumps(goi)
    t = jobs.phe_menh_sau_run
    assert (t.acks_late, t.max_retries, t.ignore_result, t.queue) == (False, 0, True, "q_deepread")
    chay = []
    monkeypatch.setattr(N, "chay", lambda viec, uid: chay.append((viec, uid)))
    t(**goi["kwargs"])
    assert chay == [("doc-sau-1", 7)]


def test_moi_bang_tu_hoa_mot_bai_khong_de_len_nhau(san):
    """Đợt 5: viết theo bảng Trung Châu là bài thứ hai; bài theo bảng mặc định vẫn còn, và khách được chỉ chỗ tìm bài ấy."""
    from engine import xu_wallet
    xu_wallet.grant(san.khach[0], 100, "test")
    san.bam()
    N.chay(*san.viec[0])
    tc = HOI + "&tu_hoa_phai=trung_chau"
    hien = san.may.get(tc).json()
    assert hien["status"] == "empty" and hien["bai_bang_khac"] == [{"ma": "mac_dinh", "ten": "Số đông sách (mặc định)"}]
    san.kq["phe_menh_sau"] = {"ket_tam_an": "Bài theo Trung Châu."}
    assert san.may.post(URL, json={"person_key": "self", "tu_hoa_phai": "trung_chau"}).json()["status"] == "processing"
    assert san.may.get(HOI).json()["phe_menh_sau"] == BAI["phe_menh_sau"], "đang viết bảng này thì bài bảng kia vẫn xem được"
    assert N.chay(*san.viec[1])["xu"] == 99
    assert san.may.get(tc).json()["phe_menh_sau"]["ket_tam_an"] == "Bài theo Trung Châu."
    assert san.may.get(HOI).json()["phe_menh_sau"] == BAI["phe_menh_sau"]
    assert san.may.get(HOI + "&tu_hoa_phai=khong_co").status_code == 422
    assert san.may.post(URL, json={"person_key": "self", "tu_hoa_phai": "khong_co"}).status_code == 422


def test_bai_doc_sau_tinh_theo_dung_bang_da_chon(monkeypatch):
    """Người sinh năm Canh: Trung Châu cho Thiên Phủ hóa Khoa. Lá số và bảng năm năm tới phải cùng một bảng."""
    monkeypatch.setattr(A, "nam_am_lich_hien_tai", lambda: 2026)

    def may(phai):
        return A.TuViAnalyzer(A.Person("_thu", "Thử", SINH, "nam", tu_hoa_phai=phai), force=True)
    goc, tc = may(None), may("trung_chau")
    assert goc.la_so["tu_hoa"]["Khoa"] != tc.la_so["tu_hoa"]["Khoa"] == "Thiên Phủ"
    assert "Trung Châu" in tc._nam_nam_toi() and "theo bảng" not in goc._nam_nam_toi()
    dong = lambda x: next(d for d in x._nam_nam_toi().splitlines() if d.startswith("- 2030 Canh"))
    assert "Thiên Phủ hóa Khoa" in dong(tc) and "Thiên Phủ hóa Khoa" not in dong(goc)
    assert A._ban("phe_menh__trung_chau") == A._ban("phe_menh") and A._ban("luu_nien_2026_2030") == A._ban("luu_nien")
