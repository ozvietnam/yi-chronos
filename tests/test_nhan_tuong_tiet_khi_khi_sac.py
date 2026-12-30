"""Kiểm thử la bàn Khí Sắc theo đúng giờ giao tiết thiên văn (`core.tiet_khi`)."""
from __future__ import annotations

import re
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from engine.nhan_tuong import tiet_khi_khi_sac
from engine.nhan_tuong.tiet_khi_khi_sac import (
    _load_terms_by_longitude,
    get_active_tiet_khi_khi_sac,
)

FORBIDDEN_RE = re.compile(r"t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|PUBLIC-DOMAIN")
VN_TZ = ZoneInfo("Asia/Ho_Chi_Minh")


def test_la_ban_phu_du_24_tiet_khi_qua_12_thang():
    assert len(_load_terms_by_longitude()) == 24
    seen_terms: set[str] = set()
    for month in range(1, 13):
        for day in (7, 22):
            dt = datetime(2026, month, day, 12, 0, tzinfo=VN_TZ)
            res = get_active_tiet_khi_khi_sac(dt)
            assert res["term_vi"]
            assert res["solar_longitude_deg"] in range(0, 360, 15)
            assert not FORBIDDEN_RE.search(res["summary_vi"])
            assert not FORBIDDEN_RE.search(res["caution_vi"])
            seen_terms.add(res["term_vi"])
    assert len(seen_terms) >= 22


def test_dong_nhat_mui_gio_utc_va_gio_viet_nam():
    dt_vn = datetime(2026, 2, 4, 15, 0, tzinfo=VN_TZ)
    dt_utc = dt_vn.astimezone(timezone.utc)
    dt_naive = datetime(2026, 2, 4, 15, 0)
    a = get_active_tiet_khi_khi_sac(dt_vn)
    b = get_active_tiet_khi_khi_sac(dt_utc)
    c = get_active_tiet_khi_khi_sac(dt_naive)
    assert a["term_vi"] == b["term_vi"] == c["term_vi"]
    assert a["started_at_iso"] == b["started_at_iso"] == c["started_at_iso"]


def test_uu_tien_embedded_data_va_cau_hinh_docker_cho_nhan_tuong(tmp_path, monkeypatch):
    emb = tmp_path / "embedded_data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"
    data = tmp_path / "data" / "nhan_tuong" / "dot7_24_tiet_khi_khi_sac.json"
    emb.parent.mkdir(parents=True)
    data.parent.mkdir(parents=True)
    emb.write_text("{}", encoding="utf-8")
    data.write_text("{}", encoding="utf-8")
    monkeypatch.setattr(tiet_khi_khi_sac, "_PROJECT_ROOT", tmp_path)
    assert tiet_khi_khi_sac._resolve_matrix_path() == emb

    root = tiet_khi_khi_sac.Path(__file__).resolve().parents[1]
    dockerfile = (root / "Dockerfile").read_text(encoding="utf-8")
    dockerignore = (root / ".dockerignore").read_text(encoding="utf-8")
    assert "COPY data/nhan_tuong/ ./embedded_data/nhan_tuong/" in dockerfile
    assert "COPY data/published/nhan-tuong-*.pdf ./embedded_data/published/" in dockerfile
    assert "!data/nhan_tuong/*.json" in dockerignore
    assert dockerignore.index("!data/published/nhan-tuong-*.pdf") > dockerignore.index("**/*.pdf")

