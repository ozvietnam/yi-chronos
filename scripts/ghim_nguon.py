#!/usr/bin/env python3
"""Ghim nguồn cho mọi ý trong kho (ADR-0004, giai đoạn 1).

Mặc định CHỈ ĐO (không ghi). Các chế độ:

    # đo, in số theo trạng thái + số ý sẽ hạ dấu
    .venv/bin/python3 scripts/ghim_nguon.py

    # ghi: sao lưu DB → dựng lại bảng atom_ghim → hạ dấu ý đã duyệt mà không ghim được
    .venv/bin/python3 scripts/ghim_nguon.py --ghi

    # trên máy chủ, sau khi chép 2 bảng atom_ghim + atom_ghim_ha_dau sang: áp lô hạ dấu
    python3 scripts/ghim_nguon.py --db /duong/dan/wiki.sqlite3 --ap-dung-lo ghim_v1-20261219

    # hạ dấu cả một cuốn (CEO duyệt), có sổ để khôi phục
    .venv/bin/python3 scripts/ghim_nguon.py --ha-sach tuvidauso-zh-q1q3q4 --lo phien_am-20261223 --ly-do "..."

    # khôi phục một lô (chỉ ý chưa ai sửa sau đó)
    .venv/bin/python3 scripts/ghim_nguon.py --khoi-phuc ghim_v1-20261219

Chạy lại bao nhiêu lần cũng được: cùng dữ liệu → cùng bảng atom_ghim; ý đã có trong sổ
hạ dấu không bị hạ lần nữa (CEO duyệt lại trên bàn Duyệt Atoms thì giữ nguyên).
"""
from __future__ import annotations

import argparse
import collections
import json
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.atomization import ghim as G  # noqa: E402

LY_DO = "ADR-0004: đã duyệt nhưng câu trích không ghim được vào nguyên văn nguồn"


def sao_luu(db: Path) -> Path:
    dich = db.with_name(f"{db.name}.bak-ghim-{time.strftime('%Y%m%d-%H%M%S')}")
    src = sqlite3.connect(str(db))
    dst = sqlite3.connect(str(dich))
    with dst:
        src.backup(dst)
    src.close()
    dst.close()
    return dich


def tom_tat(conn: sqlite3.Connection, kq: dict[int, G.KetQuaGhim]) -> dict:
    fv = dict(conn.execute("SELECT atom_id, founder_verified FROM atomic_questions"))
    tat_ca = collections.Counter(k.ghim for k in kq.values())
    da_duyet = collections.Counter(k.ghim for a, k in kq.items() if fv.get(a) == 1)
    neo_lech = sum(1 for a, k in kq.items() if k.nguon == "chunks_v2" and k.nguon_id is not None
                   and k.nguon_id != _neo(conn).get(a))
    return {
        "ban": G.BAN,
        "tong_y": len(kq),
        "tat_ca": dict(tat_ca.most_common()),
        "da_duyet": dict(da_duyet.most_common()),
        "ghim_duoc": sum(v for g, v in tat_ca.items() if g in G.LA_LOI_SACH),
        "da_duyet_khong_ghim_duoc": sum(v for g, v in da_duyet.items() if g in G.KHONG_GHIM),
        "ghim_lai_vao_doan_khac_cung_sach": neo_lech,
    }


_NEO: dict[int, int] = {}


def _neo(conn: sqlite3.Connection) -> dict[int, int]:
    if not _NEO:
        _NEO.update(conn.execute("SELECT atom_id, chunk_id FROM atomic_questions"))
    return _NEO


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--db", default=str(ROOT / "data/yi_wiki/wiki.sqlite3"))
    ap.add_argument("--ghi", action="store_true", help="ghi bảng atom_ghim + hạ dấu (có sao lưu trước)")
    ap.add_argument("--khong-sao-luu", action="store_true", help="bỏ bước sao lưu (chỉ dùng cho DB thử)")
    ap.add_argument("--ap-dung-lo", metavar="LO", help="áp lô hạ dấu đã có trong sổ (máy chủ)")
    ap.add_argument("--khoi-phuc", metavar="LO", help="khôi phục founder_verified của một lô")
    ap.add_argument("--ha-sach", metavar="SÁCH", help="hạ dấu mọi ý đã duyệt của một book_corpus_id (cần --lo, --ly-do)")
    ap.add_argument("--tra-lai", metavar="TEP", help="trả các ý bị loại oan trong tệp JSON về «cần soát» (cần --lo, --ly-do)")
    ap.add_argument("--lo", default="")
    ap.add_argument("--ly-do", default="")
    ap.add_argument("--json", metavar="TEP", help="ghi tóm tắt ra tệp JSON")
    a = ap.parse_args()

    db = Path(a.db)
    if not db.exists():
        print(f"Không thấy DB: {db}", file=sys.stderr)
        return 2

    if a.ha_sach:
        if not (a.lo and a.ly_do):
            ap.error("--ha-sach cần cả --lo và --ly-do")
        if not a.khong_sao_luu:
            print("Sao lưu:", sao_luu(db))
        conn = sqlite3.connect(str(db))
        print("Đã hạ dấu", len(G.ha_dau_theo_sach(conn, a.ha_sach, a.lo, a.ly_do)), "ý của", a.ha_sach, "| lô", a.lo)
        conn.close()
        return 0

    if a.tra_lai:
        if not (a.lo and a.ly_do):
            ap.error("--tra-lai cần cả --lo và --ly-do")
        ds = {int(k): v for k, v in json.loads(Path(a.tra_lai).read_text(encoding="utf-8"))["y"].items()}
        if not a.khong_sao_luu:
            print("Sao lưu:", sao_luu(db))
        conn = sqlite3.connect(str(db))
        print("Đã trả lại", len(G.tra_lai(conn, ds, a.lo, a.ly_do)), "trên", len(ds), "ý | lô", a.lo)
        conn.close()
        return 0

    if a.ap_dung_lo or a.khoi_phuc:
        if not a.khong_sao_luu:
            print("Sao lưu:", sao_luu(db))
        conn = sqlite3.connect(str(db))
        if a.ap_dung_lo:
            print("Đã áp lô", a.ap_dung_lo, "→", G.ap_dung_lo(conn, a.ap_dung_lo), "ý")
        else:
            print("Đã khôi phục lô", a.khoi_phuc, "→", G.khoi_phuc(conn, a.khoi_phuc), "ý")
        conn.close()
        return 0

    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True) if not a.ghi else sqlite3.connect(str(db))
    t0 = time.time()
    kq = G.tinh_ghim_toan_kho(conn)
    tt = tom_tat(conn, kq)
    tt["giay"] = round(time.time() - t0, 1)

    if a.ghi:
        conn.close()
        if not a.khong_sao_luu:
            tt["sao_luu"] = str(sao_luu(db))
        conn = sqlite3.connect(str(db))
        G.ghi_ghim(conn, kq)
        lo = f"{G.BAN}-{time.strftime('%Y%m%d')}"
        tt["lo_ha_dau"] = lo
        tt["da_ha_dau"] = len(G.ha_dau(conn, lo, LY_DO))
    conn.close()

    print(json.dumps(tt, ensure_ascii=False, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(tt, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
