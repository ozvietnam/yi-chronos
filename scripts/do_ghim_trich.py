#!/usr/bin/env python3
"""Đo độ ghim nguồn của kho ý (atom) — CHỈ ĐỌC, không LLM, không mạng, không ghi DB.

Học từ hs-code-api (ADR-0013 lõi "ghim toạ độ"): câu trích của một ý phải nằm NGUYÊN VĂN
trong đoạn sách gốc mà ý đó trỏ tới. Máy chỉ kiểm "trích có thật", không phán nghĩa.

Phân loại mỗi ý (sau khi bỏ định dạng markdown, dấu ngoặc kép, khoảng trắng, hoa/thường):
  nguyen_van   — trích nằm nguyên văn trong đoạn gốc
  gan_dung_90  — không nguyên văn nhưng khớp từng phần >= 90 (sai chấm phẩy, lỗi OCR nhỏ)
  lech_70_90   — khớp 70..90: đã bị diễn giải lại
  khong_thay   — < 70: không thấy trong đoạn gốc (neo sai đoạn, hoặc trích bịa)
  rong / mat_doan — không có trích / đoạn gốc không còn

Kèm đo tìm chữ Hán: so số đoạn chứa từ (LIKE) với số đoạn FTS tìm được.

Chạy:  .venv/bin/python3 scripts/do_ghim_trich.py [--db data/yi_wiki/wiki.sqlite3] [--json out.json]
"""
from __future__ import annotations

import argparse
import collections
import json
import sqlite3
import sys
from pathlib import Path

try:
    from rapidfuzz import fuzz
except ImportError:  # vẫn đo được nguyên văn, chỉ thiếu hai dải gần đúng
    fuzz = None

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from engine.atomization.ghim import chuan, co_bang_ghim  # noqa: E402  (một nguồn chuẩn hoá)

TU_HAN_MAU = ["天府", "化忌", "紫微", "擎羊", "命宮"]


def phan_loai(trich: str | None, doan_chuan: str | None) -> str:
    """doan_chuan: chữ đoạn gốc ĐÃ qua chuan()."""
    if not trich or not trich.strip():
        return "rong"
    if doan_chuan is None:
        return "mat_doan"
    t = chuan(trich)
    if t in doan_chuan:
        return "nguyen_van"
    if fuzz is None:
        return "khong_nguyen_van"
    diem = fuzz.partial_ratio(t, doan_chuan)
    return "gan_dung_90" if diem >= 90 else "lech_70_90" if diem >= 70 else "khong_thay"


def do(db: Path) -> dict:
    c = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    doan = {cid: chuan(txt) for cid, txt in c.execute("SELECT chunk_id, text FROM chunks_v2")}
    tong = collections.Counter()
    theo_nguon = collections.defaultdict(collections.Counter)
    da_duyet_khong_ghim = collections.Counter()
    for cid, trich, nguon, fv in c.execute(
        "SELECT chunk_id, source_quote, extracted_by, founder_verified FROM atomic_questions"
    ):
        k = phan_loai(trich, doan.get(cid))
        tong[k] += 1
        theo_nguon[(nguon or "?")[:40]][k] += 1
        if fv == 1 and k in ("lech_70_90", "khong_thay", "khong_nguyen_van"):
            da_duyet_khong_ghim[k] += 1

    tim_han = []
    for bang, fts, cot in [("chunks_v2", "chunks_v2_fts", "text"), ("passages", "passages_fts", "raw_text"),
                           ("tabular_verses", "tabular_verses_fts", "zh")]:
        for tu in TU_HAN_MAU:
            like = c.execute(f"SELECT count(*) FROM {bang} WHERE {cot} LIKE ?", (f"%{tu}%",)).fetchone()[0]
            hit = c.execute(f"SELECT count(*) FROM {fts} WHERE {fts} MATCH ?", (f'"{tu}"',)).fetchone()[0]
            tim_han.append({"bang": bang, "tu": tu, "co_trong_kho": like, "fts_tim_duoc": hit})

    # Cổng GĐ1 (ADR-0004): mọi ý phải có trạng thái ghim trong bảng atom_ghim.
    trang_thai_ghim = None
    if co_bang_ghim(c):
        trang_thai_ghim = dict(c.execute("SELECT ghim, count(*) FROM atom_ghim GROUP BY ghim").fetchall())
        trang_thai_ghim["chua_ghim"] = c.execute(
            "SELECT count(*) FROM atomic_questions a LEFT JOIN atom_ghim g USING(atom_id)"
            " WHERE g.atom_id IS NULL").fetchone()[0]

    return {
        "tong_y": sum(tong.values()),
        "trang_thai_ghim": trang_thai_ghim,
        "phan_loai": dict(tong),
        "da_duyet_ma_khong_ghim_duoc": dict(da_duyet_khong_ghim),
        "theo_nguon": {k: dict(v) for k, v in sorted(theo_nguon.items(), key=lambda kv: -sum(kv[1].values()))},
        "tim_chu_han": tim_han,
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--db", default=str(ROOT / "data" / "yi_wiki" / "wiki.sqlite3"))
    ap.add_argument("--json", help="ghi kết quả ra tệp JSON")
    a = ap.parse_args()
    kq = do(Path(a.db))
    out = json.dumps(kq, ensure_ascii=False, indent=2)
    if a.json:
        Path(a.json).write_text(out, encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
