"""Hồi quy Đợt 150: dọn P2 từ kiểm toán #590, #591 và #594:
1. Bỏ dấu * Markdown thô và nối lại tiền đề cho đại từ ở cung_lien_quan.py & lien_cung.py;
   làm mềm 3 cụm 'tái hôn / người thứ ba' còn lại ở lien_cung.py.
2. cung_sao_mapping.build_mapping() dùng Path(DB_PATH).resolve().as_uri() + '?mode=ro'
   (an toàn cả với đường dẫn chứa '#') và chặn ghi thật ở runtime.
3. GhiChuLaSo.vue ẩn <details> rỗng khi thiếu key_phrase_hv và key_phrase_zh.
"""
from __future__ import annotations

import importlib
import sqlite3
from pathlib import Path

import pytest

from engine.tu_vi import cung_sao_mapping
from engine.tu_vi.phu_the import lien_cung

clq = importlib.import_module("engine.tu_vi.phu_the.cung_lien_quan")

ROOT = Path(__file__).resolve().parents[1]


def test_phu_the_copy_no_raw_markdown_or_third_party_phrase() -> None:
    nu_txt = clq._PHUC_X_PHU_THE[("Liêm Trinh", "Thất Sát")]["nữ"]
    nam_txt = clq._PHUC_X_PHU_THE[("Liêm Trinh", "Thất Sát")]["nam"]
    assert "*Trung Châu" not in nu_txt
    assert "với cách luận khắt khe khác về tổ hợp này" in nam_txt
    lc_warn = lien_cung._PHUC_DUC_COMBO_WARN[frozenset({"Liêm Trinh", "Thất Sát"})]
    assert "*Trung Châu" not in lc_warn
    lc_src = Path(lien_cung.__file__).read_text(encoding="utf-8")
    for bad in ("tái hôn / người thứ ba xen vào", "tái hôn / người thứ ba xen", "tái hôn / người thứ ba / cô độc"):
        assert bad not in lc_src


def test_cung_sao_mapping_uri_readonly_handles_hash_and_blocks_write(tmp_path: Path) -> None:
    db_dir = tmp_path / "dir#with hash"
    db_dir.mkdir()
    db_file = db_dir / "test.sqlite3"
    conn_rw = sqlite3.connect(db_file)
    conn_rw.execute("CREATE TABLE t (x INT)")
    conn_rw.commit()
    conn_rw.close()

    uri = f"{db_file.resolve().as_uri()}?mode=ro"
    conn_ro = sqlite3.connect(uri, uri=True)
    try:
        assert conn_ro.execute("SELECT COUNT(*) FROM t").fetchone() == (0,)
        with pytest.raises(sqlite3.OperationalError, match="readonly"):
            conn_ro.execute("INSERT INTO t VALUES (1)")
    finally:
        conn_ro.close()

    src = Path(cung_sao_mapping.__file__).read_text(encoding="utf-8")
    assert ".resolve().as_uri()}?mode=ro" in src


def test_ghi_chu_la_so_guards_empty_key_phrase() -> None:
    vue_src = (ROOT / "client/webapp/src/components/laso/GhiChuLaSo.vue").read_text(encoding="utf-8")
    assert 'v-if="p.key_phrase_hv || p.key_phrase_zh"' in vue_src
