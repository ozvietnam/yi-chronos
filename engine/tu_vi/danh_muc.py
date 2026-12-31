"""Một chỗ trả lời "cuốn này dùng tới đâu" (ADR-0029): đã đọc, đã tách ý, đã vào bài luận.

Phần đứng yên (tên, bản chép, số trang) ở `data/tu_vi/thu_vien.json`. Phần đếm thì đọc thẳng kho mỗi lần hỏi, bằng đúng cái cửa
mà bài luận dùng (`cung_sao_mapping.build_mapping` và hai bảng điều kiện), nên không thể lệch với bài khách đọc.

Đếm CÂU SÁCH khác nhau chứ không đếm ý: máy tách ý thường đặt nhiều câu hỏi cho cùng một câu trích (chừng một phần ba kho), và
chỗ nào đưa câu cho khách cũng đã bỏ câu trùng, nên các ý trùng ấy để nguyên, không xoá, không cần bảng trỏ riêng.
"""
from __future__ import annotations

import json
import sqlite3
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

TEP = resolve_tu_vi_data("thu_vien.json")
BUOC = ["chưa đọc", "đã đọc thành chữ", "đã tách ý", "đã vào bài luận"]


def _dem_kho(con: sqlite3.Connection) -> dict[str, dict]:
    ra: dict[str, dict] = {}
    for bo, dau, y, cau in con.execute("""
            SELECT c.book_corpus_id, a.founder_verified, COUNT(*), COUNT(DISTINCT COALESCE(NULLIF(TRIM(a.source_quote), ''), 'ma ' || a.atom_id))
              FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id GROUP BY 1, 2"""):
        d = ra.setdefault(bo, {"y": 0, "cau": 0, "duyet": 0, "cho": 0, "loai": 0})
        d["y"] += y
        d["duyet" if dau == 1 else "loai" if dau == -1 else "cho"] += cau
    for bo, cau in con.execute("""
            SELECT c.book_corpus_id, COUNT(DISTINCT COALESCE(NULLIF(TRIM(a.source_quote), ''), 'ma ' || a.atom_id))
              FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id GROUP BY 1"""):
        ra[bo]["cau"] = cau
    return ra


def _vao_bai(con: sqlite3.Connection) -> dict[str, int]:
    """{bộ ý: số câu sách khác nhau có cửa vào bài luận}."""
    from engine.tu_vi import hoa_dieu, loi_han, nguyet_do, tan_bien, toan_thu_q1, toan_thu_q2, toan_thu_q3, toan_thu_q3_sau, trung_chau_q1
    from engine.tu_vi.cung_sao_mapping import build_mapping
    ma: dict[int, str] = {a["atom_id"]: a["school"] for ds in build_mapping()[0].values() for a in ds}
    cau: dict[str, set] = {}
    cac = sorted(ma)
    for k in range(0, len(cac), 800):
        lo = cac[k:k + 800]
        for i, chu in con.execute(f"SELECT atom_id, TRIM(COALESCE(source_quote, '')) FROM atomic_questions WHERE atom_id IN ({','.join('?' * len(lo))})", lo):
            cau.setdefault(ma[i], set()).add(chu or i)
    ra = {k: len(v) for k, v in cau.items()}
    for bo, tep in (("nguyet-do-so-menh-tiktok", nguyet_do.TEP), (toan_thu_q2.CORPUS, toan_thu_q1.TEP), (toan_thu_q2.CORPUS, toan_thu_q2.TEP), (toan_thu_q2.CORPUS, toan_thu_q3.TEP), (tan_bien.CORPUS, tan_bien.TEP),
                    (loi_han.CORPUS, loi_han.TEP), (hoa_dieu.CORPUS, hoa_dieu.TEP), (trung_chau_q1.CORPUS, trung_chau_q1.TEP)):
        ra[bo] = ra.get(bo, 0) + len(json.loads(tep.read_text(encoding="utf-8"))["y"])
    sau = json.loads(toan_thu_q3_sau.TEP.read_text(encoding="utf-8"))
    ra[toan_thu_q2.CORPUS] += len(sau["the"]) + len(sau["nam"])
    return ra


def danh_muc() -> dict:
    from engine.tu_vi import cross_school
    sach = json.loads(TEP.read_text(encoding="utf-8"))["sach"]
    con = sqlite3.connect(f"{Path(cross_school.DB_PATH).resolve().as_uri()}?mode=ro", uri=True)
    try:
        kho, vao = _dem_kho(con), _vao_bai(con)
    finally:
        con.close()
    for s in sach:
        cac = [kho[b] for b in s["bo_y"] if b in kho]
        s["kho"] = {k: sum(d[k] for d in cac) for k in ("y", "cau", "duyet", "cho", "loai")} if cac else None
        s["vao_bai"] = sum(vao.get(b, 0) for b in s["bo_y"])
        s["buoc"] = 3 if s["vao_bai"] else 2 if s["kho"] else 1 if s["trang"] else 0
        s["buoc_ten"] = BUOC[s["buoc"]]
    sach.sort(key=lambda s: (-s["buoc"], -s["vao_bai"], -(s["trang"] or 0)))
    return {"sach": sach, "tong": {"bo": len(sach), "ban_chep": sum(len(s["ban_chep"]) for s in sach),
                                   "theo_buoc": {BUOC[i]: sum(s["buoc"] == i for s in sach) for i in range(3, -1, -1)},
                                   "cau_trong_kho": sum((s["kho"] or {}).get("cau", 0) for s in sach), "cau_vao_bai": sum(s["vao_bai"] for s in sach)}}
