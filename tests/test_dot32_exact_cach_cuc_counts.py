"""Khóa số đếm nguyên chính xác trên toàn bộ 518.400 lá cho 134 cách cục Toàn Thư Q1 (Đợt 32).

Trước Đợt 32, `scripts/do_hiem_cach_cuc.py` làm tròn `tan_suat` tới 4 chữ số có nghĩa (`:.4g`),
làm sai lệch khi nhân ngược với `518.400` (ví dụ `Lộc Tồn giữ Điền, Tài` ra `86.417` thay vì `86.400`).
Đợt 32 lưu thêm `so_la` (đủ hình, không bị phá), `so_la_bi_pha` (đủ hình nhưng bị phá) và
`tan_suat` chính xác tới 10 chữ số thập phân.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

from engine.tu_vi import cach_cuc_sach as C

GOC = Path(__file__).resolve().parents[1]
TOTAL = 12 * 30 * 12 * 60 * 2  # 518.400


def test_all_134_entries_have_exact_integer_counts() -> None:
    data = json.loads((GOC / "data/tu_vi/cach_cuc_toan_thu.json").read_text(encoding="utf-8"))
    cach = data["cach"]
    assert len(cach) == 134
    for row in cach:
        so_la = row["so_la"]
        so_pha = row["so_la_bi_pha"]
        ts = row["tan_suat"]
        assert isinstance(so_la, int) and not isinstance(so_la, bool)
        assert isinstance(so_pha, int) and not isinstance(so_pha, bool)
        assert 1 <= so_la <= TOTAL, row["ma"]
        assert 0 <= so_pha <= TOTAL and so_la + so_pha <= TOTAL, row["ma"]
        # Phục hồi ngược số nguyên từ tan_suat phải khớp tuyệt đối 100%
        assert round(ts * TOTAL) == so_la, (row["ma"], ts, so_la)
        assert abs(ts - so_la / TOTAL) <= 5e-11, row["ma"]


def test_exact_symmetry_witnesses_and_idempotency() -> None:
    by_ma = {r["ma"]: r for r in C.tai()["cach"]}
    # Các cách đúng bằng phân số đối xứng 1/6, 1/12, 1/18...
    assert by_ma["loc_ton_dien_tai"]["so_la"] == 86400
    assert by_ma["toa_quy_huong_quy"]["so_la"] == 43200
    assert by_ma["menh_phung_thien_khong"]["so_la"] == 43200
    assert by_ma["menh_phung_dia_kiep"]["so_la"] == 43200
    assert by_ma["tu_vi_cu_ngo"]["so_la"] == 3000
    assert by_ma["liem_trinh_ham"]["so_la"] == 168
    assert by_ma["liem_trinh_ham"]["so_la_bi_pha"] == 13032
    assert by_ma["xuong_tham_ti_hoi"]["so_la"] == 126

    # Kiểm ghi() có sẵn so_la/so_la_bi_pha không chèn trùng khóa (idempotent)
    import tempfile
    from collections import Counter

    spec = importlib.util.spec_from_file_location("do_hiem_cach_cuc", GOC / "scripts/do_hiem_cach_cuc.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    orig_text = (GOC / "data/tu_vi/cach_cuc_toan_thu.json").read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory() as td:
        tmp_json = Path(td) / "cach_cuc_toan_thu.json"
        tmp_json.write_text(orig_text, encoding="utf-8")
        mod.TEP = tmp_json
        tron = Counter({r["ma"]: r["so_la"] for r in by_ma.values()})
        pha = Counter({r["ma"]: r["so_la_bi_pha"] for r in by_ma.values()})
        mod.ghi(TOTAL, tron, pha)
        assert tmp_json.read_text(encoding="utf-8") == orig_text
