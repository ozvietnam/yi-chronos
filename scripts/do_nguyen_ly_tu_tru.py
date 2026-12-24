"""Chạy lại phép đo của phần nguyên lý gốc Tứ Trụ (ADR-0042) và in khối `KET_QUA` để chép vào engine/bat_tu/nguyen_ly.py.

Chạy: PYTHONPATH=. .venv/bin/python3 scripts/do_nguyen_ly_tu_tru.py
"""
from __future__ import annotations

import pprint

from engine.bat_tu.nguyen_ly_do import do

if __name__ == "__main__":
    print("KET_QUA = ", end="")
    pprint.pprint(do(), sort_dicts=False, width=110)
