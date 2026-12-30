"""Khóa hồi quy Đợt 95: mọi module/hàm/tệp nêu trong `data/tu_vi/10_buoc_luan.json` phải import/tồn tại thật."""

from __future__ import annotations

import importlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = ROOT / "data" / "tu_vi" / "10_buoc_luan.json"


def _verify_ref(ref: str) -> None:
    ref = ref.strip()
    if ref.endswith(".json"):
        assert (ROOT / ref).is_file(), f"Thiếu tệp dữ liệu: {ref}"
        return
    # Hỗ trợ dạng module (engine.bat_tu), module.Class.method hoặc module.func
    parts = ref.split(".")
    for cut in range(len(parts), 0, -1):
        mod_name = ".".join(parts[:cut])
        try:
            obj = importlib.import_module(mod_name)
        except ModuleNotFoundError:
            continue
        for attr in parts[cut:]:
            assert hasattr(obj, attr), f"Không thấy thuộc tính {attr!r} trong {ref}"
            obj = getattr(obj, attr)
        return
    raise AssertionError(f"Không import được module: {ref}")


def test_10_buoc_luan_all_engine_modules_resolve() -> None:
    raw = DATA_PATH.read_bytes()
    assert b"\r" not in raw, "Còn ký tự xuống dòng CR (\\r) trong 10_buoc_luan.json"
    d = json.loads(raw.decode("utf-8"))
    steps = d["steps"]
    assert len(steps) == 10
    for step in steps:
        mod_spec = step["engine_module"]
        for ref in mod_spec.split("+"):
            ref_clean = ref.strip()
            # Bước 5 dùng tên ngắn "+ interpretation" -> ghép gói engine.tu_vi nếu không có dấu chấm.
            if "." not in ref_clean and not ref_clean.endswith(".json"):
                ref_clean = f"engine.tu_vi.{ref_clean}"
            _verify_ref(ref_clean)
        if step["step"] == 4:
            assert "Cục" in step["description"] and "Cuc" not in step["description"]
        if step["step"] == 10:
            assert "predict" not in step["description"].lower()
            assert "iron rule" not in step["description"].lower()
