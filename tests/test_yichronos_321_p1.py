# -*- coding: utf-8 -*-
"""Hồi quy YICHRONOS-321 (P1 + P3):
1. Xóa tên tệp `.pdf`, đường dẫn `thư viện sách/`, URL `khoahoctamlinh` và sách ngoài PD
   trên `core/hexagram.py`, `core/hexagram_texts.py`, `engine/vu_tru_can_cu.py`, `engine/tu_vi/cung_sau.py`.
2. `POST /api/tu-vi/cung-sau` trả HTTP 422 khi ngày giờ sinh không hợp lệ (hết HTTP 200 `{error:...}`).
3. Cả 5 tuyến `POST /api/tu-vi/q4/cdk/luan-*` kiểm đăng nhập TRƯỚC tham số -> HTTP 401;
   `luan-cung` khi đã đăng nhập nhưng sai `branch` -> HTTP 422 tiếng Việt.
4. `GET /api/phong-thuy/paradigm` chuẩn hóa khóa `epistemic_tier`.
"""
from __future__ import annotations

from fastapi.testclient import TestClient

from core.hexagram import SOURCE_REF
from core.hexagram_texts import _public_source_label
from engine import vu_tru_can_cu
from engine.tu_vi.cung_sau import doc_no_boc, doc_phuc_duc


def test_source_labels_clean_copyright_and_filenames() -> None:
    for bad in (".pdf", "khoahoctamlinh", "thư viện sách", "Ngô Tất Tố"):
        assert bad.casefold() not in SOURCE_REF.casefold(), SOURCE_REF

    assert _public_source_label("thư viện sách/Tam Thiên Dịch Số.pdf") == "Tam Thiên Dịch Số (tham chiếu diễn giải cổ)"
    assert (
        _public_source_label("thư viện sách/Kinh Dịch Trọn Bộ - Ngô Tất Tố - khoahoctamlinh.vn.pdf")
        == "Chu Dịch (bản cổ văn đối chiếu)"
    )

    vu_tru_blob = repr((
        vu_tru_can_cu.MUOI_HAI_QUE_THANG,
        vu_tru_can_cu.BON_TRU,
        vu_tru_can_cu.PHAI_TREN_TROI,
        vu_tru_can_cu.MAI_HOA_PHEP,
        vu_tru_can_cu.MAI_HOA_LOI_DAN,
    ))
    for bad in ("Ngô Tất Tố", "Thiệu Vĩ Hoa", "Thái Thứ Lang", "Xuân Cang", "Kim Thuyết", "Đàm Liên", ".pdf"):
        assert bad not in vu_tru_blob, (bad, vu_tru_blob[:200])

    from pathlib import Path

    mau_text = (Path(__file__).resolve().parents[1] / "client/webapp/src/components/vutru/mau_luc.json").read_text(encoding="utf-8")
    for bad in ("Ngô Tất Tố", "Thiệu Vĩ Hoa", "Thái Thứ Lang", "Xuân Cang", "Kim Thuyết", "Đàm Liên", ".pdf"):
        assert bad not in mau_text, bad

    ls = {"fn_to_chi": {"phuc_duc": "dan", "no_boc": "ty"}, "chinh_tinh_per_palace": {}, "phu_tinh_per_palace": {}, "vong_sao_per_palace": {}}
    cs_blob = repr((doc_phuc_duc(ls), doc_no_boc(ls)))
    for bad in ("Việt Viêm Tử", "Vũ Tài Lục", "Tử Vi Áo Bí"):
        assert bad not in cs_blob, (bad, cs_blob[:200])


def test_cdk_5_routes_401_before_branch_and_422_vietnamese(monkeypatch) -> None:
    import api.auth as auth_mod
    from api.main import app

    client = TestClient(app)
    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: None)
    for ep in ("luan-cung", "luan-noi-tam", "luan-luu-nien", "luan-dai-han", "luan-toan-bo"):
        r = client.post(f"/api/tu-vi/q4/cdk/{ep}", json={})
        assert r.status_code == 401, (ep, r.status_code, r.text)
        assert "đăng nhập" in r.json().get("detail", "").lower()
    r_bad_guest = client.post("/api/tu-vi/q4/cdk/luan-cung", json={"branch": "bad"})
    assert r_bad_guest.status_code == 401, r_bad_guest.text

    monkeypatch.setattr(auth_mod, "get_current_user", lambda _req: {"user_id": "u1", "role": "owner"})
    r_bad_auth = client.post("/api/tu-vi/q4/cdk/luan-cung", json={"branch": "bad"})
    assert r_bad_auth.status_code == 422, r_bad_auth.text
    detail = r_bad_auth.json().get("detail", "")
    assert "Invalid branch" not in detail and "Cung địa chi không hợp lệ" in detail


def test_hexagram_text_endpoint_cleans_source_ref(monkeypatch) -> None:
    from api.main import app
    import core.hexagram_texts as ht

    monkeypatch.setattr(
        ht,
        "_by_name",
        lambda: {
            "kiền": {
                "name_vi": "Kiền",
                "king_wen_index": 1,
                "judgement_text": "Nguyên hanh lợi trinh.",
                "line_texts": {"1": "Tiềm long vật dụng."},
                "source_ref": "thu\u031b vie\u0323\u0302n sa\u0301ch/Kinh Di\u0323ch Tro\u0323n Bo\u0323\u0302 - Ngo\u0302 Ta\u0302\u0301t To\u0302\u0301 - khoahoctamlinh.vn.pdf",
            }
        },
    )
    client = TestClient(app)
    r = client.get("/api/hexagram-text/Ki%E1%BB%81n")
    assert r.status_code == 200, r.text
    body = r.json()
    assert body.get("status") == "ok", body
    src = body["record"].get("source_ref", "")
    assert src == "Chu Dịch (bản cổ văn đối chiếu)", src
    for bad in (".pdf", "khoahoctamlinh", "thư viện sách", "Ngô Tất Tố"):
        assert bad.casefold() not in src.casefold(), src


def test_cung_sau_invalid_birth_returns_422_and_phong_thuy_epistemic_tier() -> None:
    from api.main import app

    client = TestClient(app)
    r = client.post("/api/tu-vi/cung-sau", json={"birth": "not-a-date", "gender": "nam"})
    assert r.status_code == 422, (r.status_code, r.text)
    assert "detail" in r.json()

    rp = client.get("/api/phong-thuy/paradigm")
    assert rp.status_code == 200
    sources = rp.json()["sources"]
    tier_rows = [s for s in sources if "TIER_A_DERIVABLE" in s.values()]
    assert tier_rows and all("epistemic_tier" in s and "tier" not in s for s in tier_rows)
