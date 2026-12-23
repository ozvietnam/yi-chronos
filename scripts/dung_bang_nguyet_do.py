"""Dựng `data/tu_vi/nguyet_do_dieu_kien.json` từ bảng gắn tay `scripts/bang_nguyet_do.txt` và lời trong kho.

Đoạn trích ghi "đầu~cuối": máy cắt ĐÚNG CHỮ từ kho; không tìm thấy hoặc có hai chỗ mở đầu giống nhau mà mơ hồ thì báo lỗi.
Chạy: PYTHONPATH=. python scripts/dung_bang_nguyet_do.py [--kiem]   (--kiem: chỉ so với tệp đang có, không ghi)
"""
from __future__ import annotations

import json
import re
import sqlite3
import sys
from pathlib import Path

from engine.tu_vi.nguyet_do import TEP, doc_dieu_kien

GOC = Path(__file__).resolve().parents[1]
CORPUS = "nguyet-do-so-menh-tiktok"


def cat(chu: str, khuc: str) -> str:
    dau, _, cuoi = khuc.strip().partition("~")
    if khuc.count("~") > 1:                     # chính lời gốc có dấu "~" (vd "~30%"): cắt ở dấu cuối
        dau, _, cuoi = khuc.strip().rpartition("~")
    i = chu.find(dau)
    if i < 0:
        raise ValueError(f"không thấy đầu đoạn: {dau!r}")
    j = chu.find(cuoi, i if cuoi == dau else i + len(dau))
    if j < 0:
        raise ValueError(f"không thấy cuối đoạn: {cuoi!r}")
    return chu[i:j + len(cuoi)]


def dung() -> dict:
    kho = sqlite3.connect(f"file:{GOC / 'data/yi_wiki/wiki.sqlite3'}?mode=ro", uri=True)
    chu = {i: (" ".join(q.split("⟪")[0].split()), v) for i, q, v in kho.execute(
        "SELECT a.atom_id, a.source_quote, c.page_start FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id "
        "WHERE c.book_corpus_id = ? AND a.extracted_by = 'sub-agent-nguyetdosomenh'", (CORPUS,))}
    ra, loi = [], []
    for n, dong in enumerate((GOC / "scripts/bang_nguyet_do.txt").read_text(encoding="utf-8").splitlines(), 1):
        if not dong.strip() or dong.startswith("#"):
            continue
        ma, cung, khi, trich = dong.split("|")
        ma = 1083000 + int(ma)
        try:
            doc_dieu_kien(khi)
            ra.append({"id": ma, "video": chu[ma][1], "cung": cung.split(","), "khi": khi,
                       "trich": [cat(chu[ma][0], k).strip(" ;,") for k in re.split(r"\s*;;\s*", trich)]})
        except (ValueError, KeyError) as e:
            loi.append(f"dòng {n} ({ma}): {e}")
    if loi:
        raise SystemExit("\n".join(loi))
    return {"_ghi_chu": "Dựng bằng scripts/dung_bang_nguyet_do.py, đừng sửa tay. Cú pháp điều kiện: engine/tu_vi/nguyet_do.py.", "y": ra}


if __name__ == "__main__":
    moi = json.dumps(dung(), ensure_ascii=False, indent=0) + "\n"
    if "--kiem" in sys.argv:
        raise SystemExit(0 if TEP.read_text(encoding="utf-8") == moi else "tệp JSON khác với bảng, hãy dựng lại")
    TEP.write_text(moi, encoding="utf-8")
    print("đã ghi", TEP, len(moi))
