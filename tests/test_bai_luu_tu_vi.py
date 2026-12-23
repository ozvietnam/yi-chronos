"""Bài phân tích Tử Vi đã lưu phải đúng NGƯỜI và đúng NGÀY SINH (engine/tu_vi/analyzer.py, api/tu_vi_routes.py).

Trước 2026-12-23: tài khoản chưa có bài của mình thì được trả bài nằm ở chỗ lưu chung `self/`, tức bài của người khác; khách
không đăng nhập cũng đọc được bài ấy; hai khách cùng khoá "self" dùng chung một bài; sửa ngày sinh xong vẫn thấy bài cũ.
"""
import json
import sqlite3
import time

import pytest
from fastapi.testclient import TestClient

from api import auth
from api.main import app
from engine.tu_vi import analyzer as A

client = TestClient(app)
SINH_1, SINH_2 = "1990-08-15T09:00:00", "1992-03-02T15:30:00"


@pytest.fixture(autouse=True)
def kho_bai(tmp_path, monkeypatch):
    monkeypatch.setattr(A, "CACHE_ROOT", tmp_path / "bai")
    chung = tmp_path / "bai" / "self"
    chung.mkdir(parents=True)
    for kind in ("phe_menh", "phe_menh_sau", "cach_cuc", "cung_reading"):
        (chung / f"{kind}.json").write_text(json.dumps({"person_name": "Người khác", "phien_ban": 99}))
    return tmp_path / "bai"


@pytest.fixture()
def khach_hang(users_db):
    """Tài khoản thường có hồ sơ "self" sinh SINH_1. Trả về (header, user_id, hàm đổi ngày sinh)."""
    db = sqlite3.connect(users_db)
    uid = db.execute("INSERT INTO users (email, display_name, password_hash, password_salt, role, created_at)"
                     " VALUES ('khach@example.com', 'Khách', 'x', 'x', 'user', ?)", (int(time.time()),)).lastrowid
    cot = {r[1]: r for r in db.execute("PRAGMA table_info(user_persons)")}
    gia = {"user_id": uid, "person_key": "self", "name": "Khách", "gender": "nam", "birth_datetime_local": SINH_1,
           "timezone": "Asia/Ho_Chi_Minh"}
    for ten, r in cot.items():                       # cột bắt buộc khác: điền giá trị trung tính
        if r[3] and r[4] is None and not r[5] and ten not in gia:
            gia[ten] = 0 if "INT" in (r[2] or "").upper() else ""
    db.execute(f"INSERT INTO user_persons ({', '.join(gia)}) VALUES ({', '.join('?' * len(gia))})", tuple(gia.values()))
    db.commit()
    db.close()

    def doi(sinh):
        with sqlite3.connect(users_db) as d:
            d.execute("UPDATE user_persons SET birth_datetime_local=? WHERE user_id=?", (sinh, uid))
    return {"X-Session-Token": auth._create_session(uid)}, uid, doi


@pytest.mark.parametrize("kind", ["phe_menh", "phe_menh_sau", "cach_cuc", "cung_reading"])
def test_khong_tra_bai_cua_nguoi_khac(khach_hang, kind):
    h, _, _ = khach_hang
    assert client.get(f"/api/tu-vi/analyze/self/{kind}").json()["status"] == "not_cached"
    assert client.get(f"/api/tu-vi/analyze/self/{kind}", headers=h).json()["status"] == "not_cached"


def test_bai_cua_minh_thi_van_xem_lai_duoc_va_doi_ngay_sinh_thi_thoi(khach_hang):
    h, _, doi = khach_hang
    moi = client.post("/api/tu-vi/analyze/cach_cuc", json={"person_key": "self"}, headers=h).json()
    assert moi["status"] == "ok" and moi["cost_usd"] == 0
    lai = client.get("/api/tu-vi/analyze/self/cach_cuc", headers=h).json()
    assert lai["status"] == "ok" and lai["cached"] and lai["cach_cucs"] == moi["cach_cucs"]
    doi(SINH_2)
    assert client.get("/api/tu-vi/analyze/self/cach_cuc", headers=h).json()["status"] == "not_cached"
    khac = client.post("/api/tu-vi/analyze/cach_cuc", json={"person_key": "self"}, headers=h).json()
    assert [c["ten"] for c in khac["cach_cucs"]] != [c["ten"] for c in moi["cach_cucs"]]


def test_hai_khach_vang_lai_khong_dung_chung_bai(kho_bai):
    def hoi(sinh):
        return client.post("/api/tu-vi/analyze/cach_cuc", json={"person_key": "self", "birth_datetime_local": sinh, "gender": "nam"}).json()
    a, b = hoi(SINH_1), hoi(SINH_2)
    assert a["person_key"] != b["person_key"] and a["person_key"].startswith("khach_")
    assert [c["ten"] for c in a["cach_cucs"]] != [c["ten"] for c in b["cach_cucs"]]
    assert json.loads((kho_bai / "self" / "cach_cuc.json").read_text())["person_name"] == "Người khác"      # chỗ chung không bị ghi


@pytest.mark.parametrize("duong", ["%2e%2e/phe_menh", "a%2fb/phe_menh", "self/..%2fphe_menh"])
def test_khoa_khong_leo_ra_ngoai_thu_muc(khach_hang, duong):
    r = client.get(f"/api/tu-vi/analyze/{duong}", headers=khach_hang[0])
    assert r.status_code == 404 or r.json().get("status") != "ok"


def test_khoa_hai_cham_khong_doc_duoc_tep_o_thu_muc_cha(khach_hang, kho_bai):
    (A.CACHE_ROOT / "phe_menh.json").write_text('{"text": "tệp nằm ngoài thư mục của tài khoản"}', encoding="utf-8")
    r = client.get("/api/tu-vi/analyze/%2e%2e/phe_menh", headers=khach_hang[0])
    assert r.status_code == 404 and "ngoài thư mục" not in r.text


def test_bai_dung_tren_ket_luan_cu_sai_thi_coi_nhu_chua_co(kho_bai):
    p = A.Person("self", "Khách", SINH_1, "nam", user_id=7)
    d = kho_bai / "u7" / "self"
    d.mkdir(parents=True)
    for kind, con in (("cach_cuc", False), ("phe_menh", False), ("phe_menh_sau", True), ("cung_reading", True)):
        (d / f"{kind}.json").write_text(json.dumps({"person_name": "Khách"}))           # bài lưu từ trước, chưa có số phiên bản
        assert (A.TuViAnalyzer(p)._doc(kind) is not None) == con, kind


def test_ho_so_cu_cua_chu_trang_van_doc_duoc(kho_bai):
    (kho_bai / "wife").mkdir()
    (kho_bai / "wife" / "cung_reading.json").write_text('{"palaces": 1}')
    assert A._cache_load("wife", "cung_reading", 1) == {"palaces": 1}
    assert A._cache_load("wife", "cung_reading", 2) is None


def test_loi_nhac_cho_ai_khong_mang_cach_nang_va_cach_bi_pha(monkeypatch):
    a = A.TuViAnalyzer(A.Person("khach_x", "Khách", SINH_1, "nam"))
    goc = dict(cap_do="cát", loi_sach="Lời.", bang_chung="Điều kiện.")
    monkeypatch.setattr(a, "discover_cach_cuc", lambda: {"cach_cucs": [
        {**goc, "ten": "Trọn", "bi_pha": False, "nang": False}, {**goc, "ten": "Phá", "bi_pha": True, "nang": False},
        {**goc, "ten": "Nặng", "bi_pha": False, "nang": True}]})
    ds = a._cach_cho_loi_nhac(5)
    assert len(ds) == 1 and "Trọn" in ds[0] and "«Lời.»" in ds[0]


def test_dia_chi_doi_chieu_cach_cuc():
    r = client.post("/api/tu-vi/match-cach-cuc", json={"birth_datetime_local": SINH_1, "gender": "nam"}).json()
    assert r["status"] == "ok" and r["match_count"] == len(r["matches"]) and r["tong_so_cach"] >= 130
    assert client.post("/api/tu-vi/match-cach-cuc", json={}).status_code == 422
