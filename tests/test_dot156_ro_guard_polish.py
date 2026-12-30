"""Hồi quy Đợt 156:
1. doc_tien_trinh mở sqlite3 ở chế độ chỉ-đọc (?mode=ro, uri=True).
2. hoa_dieu.cac_y khôi phục la.sach_sang ngay cả khi gặp ngoại lệ giữa chừng.
3. tu_tuc_reader.DAO_HONG bỏ khóa chết 'dao_hoa'.
4. lien_cung.py sạch chú thích 'tái hôn / người thứ ba' và 3 cặp dấu '**' thừa.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from engine.tu_vi import doc_tien_trinh, hoa_dieu
from engine.tu_vi.tu_tuc_reader import DAO_HONG

ROOT = Path(__file__).resolve().parents[1]


def test_doc_tien_trinh_opens_sqlite_readonly(monkeypatch: pytest.MonkeyPatch) -> None:
    seen: list[tuple[tuple, dict]] = []

    class _StopRO(RuntimeError):
        pass

    def _capture(*args, **kwargs):
        seen.append((args, kwargs))
        raise _StopRO

    monkeypatch.setattr(doc_tien_trinh.sqlite3, "connect", _capture)
    with pytest.raises(_StopRO):
        doc_tien_trinh.doc_la_so_tien_trinh("1990-05-15T10:30:00", "nam")
    with pytest.raises(_StopRO):
        doc_tien_trinh.doc_mot_cung("1990-05-15T10:30:00", "nam", "Mệnh")

    assert len(seen) == 2
    for args, kwargs in seen:
        assert str(args[0]).endswith("?mode=ro")
        assert kwargs.get("uri") is True


def test_hoa_dieu_restores_sach_sang_on_exception(monkeypatch: pytest.MonkeyPatch) -> None:
    class _FakeLa:
        def __init__(self) -> None:
            self.cung = {"menh": 0}
            self.sach_sang = "toan_thu"
            self.cho = [set() for _ in range(12)]

        def dung(self, *_a, **_kw):
            raise RuntimeError("boom")

    def _fake_bang():
        return {("tu_vi", "loc"): [{"ma": 1, "cung": "*", "dk": (), "loi": "x", "trang": 1}]}

    monkeypatch.setattr(hoa_dieu, "_bang", _fake_bang)
    fake_la = _FakeLa()
    la_so = {"tu_hoa": [{"star": "tu_vi", "hoa": "loc", "palace_chi": "ty"}]}
    with pytest.raises(RuntimeError, match="boom"):
        hoa_dieu.cac_y(la_so, la=fake_la)
    assert fake_la.sach_sang == "toan_thu"


def test_tu_tuc_reader_dao_hong_no_dead_key() -> None:
    assert "dao_hoa" not in DAO_HONG
    assert DAO_HONG == {"hong_loan", "ham_tri", "dai_hao_nien"}


def test_lien_cung_comment_and_bold_markdown_cleaned() -> None:
    src = (ROOT / "engine/tu_vi/phu_the/lien_cung.py").read_text(encoding="utf-8")
    assert "tái hôn / người thứ ba" not in src
    assert "**Thiên Tướng độc tọa Mệnh" not in src
    assert "**Phu Thê {phu_branch} = Tử Vi + Tham Lang**" not in src
    assert "→ Bản chất: **{nature}**" not in src
