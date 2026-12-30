# -*- coding: utf-8 -*-
"""Kiểm thử Đợt 23:
1. Gói `pack_hien_truong_tnow.json` không còn rò mã kỹ thuật `(t_now)` ở câu trích cho người đọc.
2. Phân mùa Đông Y trong `trang_hoi_tu.py` theo đúng tiết khí thiên văn (`core.tiet_khi.tiet_khi_hien_tai`),
   tách rõ 01/02/2027 (Đại Hàn, idx=2 -> đông) và 06/02/2027 (sau Lập Xuân, idx=3 -> xuân).
3. Nhánh dự phòng `_gather_plan` không chèn trùng `card_id` giữa các tab khi đã có thẻ riêng.
"""
from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from core.tiet_khi import tiet_khi_hien_tai
from engine.cross_paradigm.trang_hoi_tu import build_trang_hoi_tu


def test_dot23_no_t_now_dev_token_in_reader_pack_text() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    raw = (repo_root / "engine/yi_wiki/packs/pack_hien_truong_tnow.json").read_text(encoding="utf-8")
    data = json.loads(raw)
    rule_cards = data.get("rule_cards", [])
    assert rule_cards, "pack_hien_truong_tnow.json phải có rule_cards"
    assert "(t_now)" not in json.dumps(
        [c.get("primary_statement_vi", "") for c in rule_cards],
        ensure_ascii=False,
    )
    assert "(t_now)" not in raw, "Vẫn còn chuỗi '(t_now)' trong pack_hien_truong_tnow.json"


def test_dot23_tiet_khi_season_boundary_and_no_fallback_dup(monkeypatch) -> None:
    assert tiet_khi_hien_tai(datetime.fromisoformat("2027-02-01T12:00:00+07:00"))[0] == 2
    assert tiet_khi_hien_tai(datetime.fromisoformat("2027-02-06T12:00:00+07:00"))[0] == 3
    assert tiet_khi_hien_tai(datetime.fromisoformat("2027-05-06T12:00:00+07:00"))[0] == 9
    assert tiet_khi_hien_tai(datetime.fromisoformat("2027-08-08T12:00:00+07:00"))[0] == 15
    assert tiet_khi_hien_tai(datetime.fromisoformat("2027-11-08T12:00:00+07:00"))[0] == 21

    import engine.cross_paradigm.trang_hoi_tu as tht

    captured_dy_facts: list[dict] = []
    orig_pull = tht._pull_citations

    def _spy_pull(school, facts=None, limit=2, soat_dk=None):
        if school == "dong_y_van_khi":
            captured_dy_facts.append(dict(facts or {}))
        res = orig_pull(school, facts=facts, limit=limit, soat_dk=soat_dk)
        return res[:2] if school == "bat_tu" else res

    monkeypatch.setattr(tht, "_pull_citations", _spy_pull)

    r_dong = build_trang_hoi_tu(
        birth_datetime_local="1985-03-14T09:30",
        gender="nam",
        as_of_datetime_local="2027-02-01T12:00:00",
    )
    r_xuan = build_trang_hoi_tu(
        birth_datetime_local="1985-03-14T09:30",
        gender="nam",
        as_of_datetime_local="2027-02-06T12:00:00",
    )
    assert captured_dy_facts[0].get("mua_dong_sang_ngan") is True
    assert captured_dy_facts[0].get("mua_xuan_sinh_khi") is None
    assert captured_dy_facts[1].get("mua_xuan_sinh_khi") is True
    assert captured_dy_facts[1].get("mua_dong_sang_ngan") is None

    # Dù bat_tu bị thu hẹp còn 2 thẻ, tab suc_khoe không lặp lại thẻ bat_tu của su_nghiep
    for res in (r_dong, r_xuan):
        sn_ids = {c["card_id"] for c in res["domains"]["su_nghiep"]["citations"]}
        sk_ids = {c["card_id"] for c in res["domains"]["suc_khoe"]["citations"]}
        assert sk_ids, "suc_khoe phải có ít nhất 1 thẻ Đông Y"
        assert not (sn_ids & sk_ids), (sn_ids, sk_ids)
