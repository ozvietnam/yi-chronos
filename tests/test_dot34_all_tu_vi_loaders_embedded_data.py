"""Khóa toàn bộ 20 bộ nạp chỉ-đọc còn lại trong `engine/tu_vi/` đi qua `resolve_tu_vi_data`
để ưu tiên `embedded_data/tu_vi/` trước `data/tu_vi/` trên máy chủ triển khai.
(Giữ nguyên `feedback_store.py` trên `data/tu_vi/` vì đó là kho SQLite ghi dữ liệu người dùng.)
"""
from __future__ import annotations

from pathlib import Path

from engine.tu_vi import _data_path

GOC = Path(__file__).resolve().parents[1]
MIGRATED_MODULES = (
    "cdk_cach_cuc_matcher.py",
    "cdk_cung_analyzer.py",
    "cdk_noi_tam.py",
    "chinh_tinh.py",
    "cung_reading.py",
    "cung_sao_mapping.py",
    "dang_son_verify.py",
    "danh_muc.py",
    "hoa_dieu.py",
    "loi_han.py",
    "luat_van.py",
    "nguyet_do.py",
    "so_sanh_6_phai_hop_tuoi.py",
    "sua_cung.py",
    "tan_bien.py",
    "thien_quan_typology.py",
    "toan_thu_q1.py",
    "toan_thu_q2.py",
    "toan_thu_q3.py",
    "trung_chau_q1.py",
)


def test_resolve_tu_vi_data_prefers_embedded_and_falls_back(tmp_path: Path, monkeypatch) -> None:
    emb = tmp_path / "embedded_data" / "tu_vi"
    mnt = tmp_path / "data" / "tu_vi"
    emb.mkdir(parents=True)
    mnt.mkdir(parents=True)
    (mnt / "only_data.json").write_text("{}", encoding="utf-8")
    (mnt / "both.json").write_text("{\"src\":\"data\"}", encoding="utf-8")
    (emb / "both.json").write_text("{\"src\":\"embedded\"}", encoding="utf-8")

    monkeypatch.setattr(_data_path, "PROJECT_ROOT", tmp_path)
    assert _data_path.resolve_tu_vi_data("both.json") == emb / "both.json"
    assert _data_path.resolve_tu_vi_data("only_data.json") == mnt / "only_data.json"
    assert _data_path.resolve_tu_vi_data("missing.json") == mnt / "missing.json"


def test_all_twenty_readonly_loaders_use_helper() -> None:
    for name in MIGRATED_MODULES:
        src = (GOC / "engine" / "tu_vi" / name).read_text(encoding="utf-8")
        assert "resolve_tu_vi_data(" in src, name
        code_lines = [
            ln.strip() for ln in src.splitlines()
            if not ln.strip().startswith("#")
        ]
        # Bỏ dòng docstring/comment chứa tham chiếu tài liệu cũ
        bad = [
            ln for ln in code_lines
            if ("/ \"data\" / \"tu_vi\"" in ln or "/ \"data/tu_vi/" in ln)
        ]
        assert not bad, (name, bad)


def test_feedback_store_stays_on_writable_data_dir() -> None:
    src = (GOC / "engine" / "tu_vi" / "feedback_store.py").read_text(encoding="utf-8")
    assert "resolve_tu_vi_data" not in src
    assert '"data" / "tu_vi"' in src
