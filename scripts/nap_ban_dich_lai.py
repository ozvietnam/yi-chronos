#!/usr/bin/env python3
"""Nạp bản dịch lại (từ chữ Hán) vào kho ý — ADR-0006.

Đầu vào: thư mục `pNNNN.json` song ngữ do `scripts/dich_lai_tu_chu_han.py --ghep` sinh ra.
Mặc định CHỈ ĐO. Với `--ghi` (có sao lưu DB trước), làm trong MỘT giao dịch:
  1. chữ trang cũ + nguyên văn chữ Hán + phân loại cũ → bảng `chunk_ban` (giữ lại, không xoá gì);
  2. `chunks_v2.text` ← bản Việt mới (chỉ mục tìm chữ tự cập nhật qua trigger);
  3. ý cũ của các trang đó, vốn trích từ bản dịch cũ → `founder_verified = -1` (mọi đường truy xuất đã loại -1),
     ghi sổ `atom_ghim_ha_dau` theo lô để khôi phục; ghim của ý cũ tính lại trên chữ trang mới.
Với `--tach-y`: tách ý mới từ chữ trang mới bằng bộ tách ý sẵn có; ý mới tự ghim lúc vào kho.
Với `--khoi-phuc`: trả mọi thứ của lô về như trước.
Với `--sach-moi MÃ_TÁC_GIẢ`: sách chưa có trong kho (ví dụ bản chữ Hán của Toàn Thư) thì tạo trang trước rồi nạp như trên;
trang tạo mới được đánh dấu trong `chunk_ban` để gói mang sang kho khác tạo lại đúng mã trang.
Với `--xuat-goi` / `--ap-goi`: mang lô sang kho khác (máy chủ). `--ap-goi` chỉ cần thư viện chuẩn của Python.

    .venv/bin/python3 scripts/nap_ban_dich_lai.py hoang-cuc-kinh-the-thuong \
        --tu data/yi_publishing/dich_lai/hoang-cuc-kinh-the-kim-thuyet-thuong --lo dich_lai_hc-20261221 [--ghi] [--tach-y]
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import sqlite3
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))


class _G:
    """Nạp engine.atomization.ghim khi dùng tới: `--ap-goi` chạy trên máy chủ chỉ cần thư viện chuẩn."""
    def __getattr__(self, ten):
        from engine.atomization import ghim
        return getattr(ghim, ten)


G = _G()

TRANG_MOI = "trang mới: kho chưa có chữ nào của trang này trước lô"
NGUON_HAN = "MinerU content_list, đã bỏ đầu trang và nối câu qua trang"
LY_DO = "ADR-0006: ý trích từ bản dịch máy cũ; trang đã được dịch lại từ nguyên văn chữ Hán"
SCHEMA = """
CREATE TABLE IF NOT EXISTS chunk_ban (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    lo       TEXT NOT NULL,
    chunk_id INTEGER NOT NULL,
    loai     TEXT NOT NULL,      -- ban_viet_cu | nguyen_van_han | phan_loai_cu
    van      TEXT NOT NULL,
    ghi_chu  TEXT,
    luc      INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_chunk_ban_chunk ON chunk_ban(chunk_id, loai);
CREATE INDEX IF NOT EXISTS idx_chunk_ban_lo ON chunk_ban(lo);
"""
_SQL_GHIM = ("INSERT OR REPLACE INTO atom_ghim (atom_id, ghim, nguon, nguon_id, tu, den, diem, ban, luc)"
             " VALUES (?,?,?,?,?,?,?,?,?)")


def van_trang(p: int, doan: list[dict]) -> tuple[str, str]:
    """Dựng chữ trang (Việt, Hán) từ các đoạn: đề mục thành «## …», còn lại mỗi đoạn một khối."""
    def dung(khoa: str) -> str:
        khoi = [("## " if d["loai"] == "de_muc" else "") + (d.get(khoa) or "").strip() for d in doan]
        return f"<!-- page {p} -->\n\n" + "\n\n".join(k for k in khoi if k.strip()) + "\n"
    return dung("vi"), dung("zh")


def doc_thu_muc(thu_muc: Path) -> dict[int, dict]:
    return {d["trang"]: d for d in (json.loads(f.read_text()) for f in sorted(thu_muc.glob("p[0-9][0-9][0-9][0-9].json")))}


def _ghim_lai(conn: sqlite3.Connection, chunk_ids: list[int], luc: int) -> collections.Counter:
    """Tính lại ghim cho MỌI ý của các chunk này trên chữ trang hiện tại (không tự commit)."""
    dem: collections.Counter = collections.Counter()
    for cid in chunk_ids:
        van = conn.execute("SELECT text FROM chunks_v2 WHERE chunk_id=?", (cid,)).fetchone()[0]
        for aid, trich in conn.execute("SELECT atom_id, source_quote FROM atomic_questions WHERE chunk_id=?", (cid,)).fetchall():
            k = G.ghim_vao_van(trich, van)
            if k.ghim in G.LA_LOI_SACH:
                k.nguon, k.nguon_id = "chunks_v2", cid
            conn.execute(_SQL_GHIM, (aid, k.ghim, k.nguon, k.nguon_id, k.tu, k.den, k.diem, G.BAN, luc))
            dem[k.ghim] += 1
    return dem


def do(conn: sqlite3.Connection, sach: str, trang: dict[int, dict], sach_moi: bool = False) -> dict:
    tk = {"trang": len(trang), "trang_con_co": sorted(p for p, d in trang.items() if d.get("co")),
          "thieu_chunk": [], "y_dang_song": 0, "chu_cu": 0, "chu_moi": 0}
    for p, d in sorted(trang.items()):
        r = conn.execute("SELECT chunk_id, text FROM chunks_v2 WHERE book_corpus_id=? AND page_start=?", (sach, p)).fetchall()
        if not r and sach_moi:
            tk["trang_se_tao"] = tk.get("trang_se_tao", 0) + 1
            tk["chu_moi"] += len(van_trang(p, d["doan"])[0])
            continue
        if len(r) != 1:
            tk["thieu_chunk"].append(p)
            continue
        tk["chu_cu"] += len(r[0][1] or "")
        tk["chu_moi"] += len(van_trang(p, d["doan"])[0])
        tk["y_dang_song"] += conn.execute(
            "SELECT COUNT(*) FROM atomic_questions WHERE chunk_id=? AND founder_verified >= 0", (r[0][0],)).fetchone()[0]
    return tk


def nap(conn: sqlite3.Connection, sach: str, trang: dict[int, dict], lo: str, ghi_chu: str = "",
        tac_gia: int | None = None, lech_trang: int = 0, nguon_han: str = NGUON_HAN) -> dict:
    """Thay chữ trang + cho ý cũ nghỉ. Một giao dịch: hỏng giữa chừng thì không đổi gì.

    `tac_gia` (author_id): cho phép tạo trang chưa có trong kho. Không truyền thì thiếu trang là lỗi, như trước.
    """
    conn.executescript(SCHEMA)
    G.dam_bao_bang(conn)
    if conn.execute("SELECT 1 FROM chunk_ban WHERE lo=? LIMIT 1", (lo,)).fetchone():
        raise ValueError(f"lô {lo} đã nạp rồi; muốn nạp lại thì --khoi-phuc trước")
    luc, tk, cids = int(time.time()), collections.Counter(), []
    with conn:
        for p, d in sorted(trang.items()):
            r = conn.execute("SELECT chunk_id, text, atom_q_str FROM chunks_v2 WHERE book_corpus_id=? AND page_start=?",
                             (sach, p)).fetchall()
            tao = not r and tac_gia is not None
            if tao:
                meta = json.dumps({"trang_in": p - lech_trang}) if lech_trang else None
                cid = conn.execute("INSERT INTO chunks_v2 (book_corpus_id, author_id, page_start, page_end, text, metadata_json) VALUES (?,?,?,?,'',?)",
                                   (sach, tac_gia, p, p, meta)).lastrowid
                r = [(cid, "", None)]
                tk["trang_tao_moi"] += 1
            if len(r) != 1:
                raise ValueError(f"trang {p}: cần đúng 1 chunk trong kho, đang có {len(r)}")
            cid, cu, q_cu = r[0]
            vi, zh = van_trang(p, d["doan"])
            pl = conn.execute("SELECT cc_id, founder_verified FROM chunk_classifications WHERE chunk_id=?", (cid,)).fetchall()
            conn.executemany("INSERT INTO chunk_ban (lo, chunk_id, loai, van, ghi_chu, luc) VALUES (?,?,?,?,?,?)", [
                (lo, cid, "ban_viet_cu", cu or "", TRANG_MOI if tao else "bản dịch máy từng dòng (trước ADR-0006)", luc),
                (lo, cid, "nguyen_van_han", zh, nguon_han, luc),
                (lo, cid, "phan_loai_cu", json.dumps({"cc": dict(pl), "atom_q_str": q_cu}, ensure_ascii=False), ghi_chu or d.get("may", ""), luc)])
            conn.execute("UPDATE chunk_classifications SET founder_verified = -1 WHERE chunk_id=? AND founder_verified >= 0", (cid,))
            conn.execute("UPDATE chunks_v2 SET text=?, atom_q_str='' WHERE chunk_id=?", (vi, cid))
            y = conn.execute(
                """SELECT a.atom_id, a.founder_verified, COALESCE(g.ghim, '') FROM atomic_questions a
                   LEFT JOIN atom_ghim g ON g.atom_id = a.atom_id WHERE a.chunk_id=? AND a.founder_verified >= 0""", (cid,)).fetchall()
            conn.executemany("INSERT INTO atom_ghim_ha_dau (lo, atom_id, fv_cu, fv_moi, ghim, ly_do, luc) VALUES (?,?,?,-1,?,?,?)",
                             [(lo, a, fv, g, LY_DO, luc) for a, fv, g in y])
            conn.executemany("UPDATE atomic_questions SET founder_verified = -1 WHERE atom_id=?", [(a,) for a, _, _ in y])
            cids.append(cid)
            tk["trang"] += 1
            tk["y_cu_cho_nghi"] += len(y)
            tk["phan_loai_cu"] += len(pl)
        tk["ghim_y_cu_tren_chu_moi"] = dict(_ghim_lai(conn, cids, luc))
    return dict(tk)


def khoi_phuc(conn: sqlite3.Connection, lo: str) -> dict:
    """Trả chữ trang, phân loại, dấu duyệt và ghim về như trước lô; ý sinh sau lô thì cho nghỉ.

    Trang do lô tạo mới thì về rỗng chứ không xoá dòng: ý đã cho nghỉ vẫn trỏ vào mã trang ấy, và nạp lại dùng lại mã cũ."""
    cu = conn.execute("SELECT chunk_id, loai, van FROM chunk_ban WHERE lo=?", (lo,)).fetchall()
    if not cu:
        raise ValueError(f"không thấy lô {lo} trong chunk_ban")
    cids = sorted({c for c, _, _ in cu})
    tk = collections.Counter()
    with conn:
        for cid, loai, van in cu:
            if loai == "ban_viet_cu":
                conn.execute("UPDATE chunks_v2 SET text=? WHERE chunk_id=?", (van, cid))
                tk["trang"] += 1
            elif loai == "phan_loai_cu":
                d = json.loads(van)
                conn.execute("UPDATE chunk_classifications SET founder_verified = -1 WHERE chunk_id=?", (cid,))
                for cc, fv in d["cc"].items():
                    conn.execute("UPDATE chunk_classifications SET founder_verified=? WHERE cc_id=?", (fv, int(cc)))
                conn.execute("UPDATE chunks_v2 SET atom_q_str=? WHERE chunk_id=?", (d.get("atom_q_str"), cid))
        ph = ",".join("?" * len(cids))
        tk["y_moi_cho_nghi"] = conn.execute(
            f"""UPDATE atomic_questions SET founder_verified = -1 WHERE chunk_id IN ({ph}) AND founder_verified >= 0
                AND atom_id NOT IN (SELECT atom_id FROM atom_ghim_ha_dau WHERE lo=?)""", (*cids, lo)).rowcount
    tk["y_cu_tra_dau"] = G.khoi_phuc(conn, lo)
    with conn:
        tk["ghim"] = dict(_ghim_lai(conn, cids, int(time.time())))
        conn.execute("DELETE FROM chunk_ban WHERE lo=?", (lo,))
    return dict(tk)


def tach_y(db: Path, sach: str, lo: str, may: str = "", luong: int = 3, gioi_han: int = 0, may_tach=None) -> dict:
    """Tách ý mới cho các trang của lô CHƯA có ý còn sống. Gọi lại được: trang hỏng lần trước sẽ chạy tiếp.

    Bộ tách ý ghi phân loại (lượt 1) trước khi có ý (lượt 2); lượt 2 hỏng thì để lại phân loại mồ côi.
    Vì vậy không dựa vào «đã có phân loại» mà dựa vào «đã có ý», và cho phân loại mồ côi nghỉ trước khi chạy lại.
    """
    conn = sqlite3.connect(db)
    viec = conn.execute(
        """SELECT c.chunk_id, c.page_start, c.text FROM chunks_v2 c
           WHERE c.chunk_id IN (SELECT chunk_id FROM chunk_ban WHERE lo=? AND loai='ban_viet_cu')
             AND NOT EXISTS (SELECT 1 FROM atomic_questions a WHERE a.chunk_id=c.chunk_id AND a.founder_verified >= 0)
           ORDER BY c.page_start""", (lo,)).fetchall()
    if gioi_han:
        viec = viec[:gioi_han]
    with conn:
        conn.executemany("UPDATE chunk_classifications SET founder_verified = -1 WHERE chunk_id=? AND founder_verified >= 0",
                         [(v[0],) for v in viec])
    conn.close()
    if viec and may_tach is None:
        from engine.atomization.atomizer import Atomizer
        may_tach = Atomizer(provider_name="minimax", model=may, db_path=db)
    tk = collections.Counter()

    def lam(v):
        cid, p, van = v
        t0 = time.time()
        kq = may_tach.atomize_chunk(cid, van, sach, skip_if_exists=False)
        return p, len(kq.atomic_questions), kq.error, time.time() - t0

    with ThreadPoolExecutor(luong) as ex:
        for p, n, loi, giay in ex.map(lam, viec):
            print(f"  tr.{p}: {'HỎNG ' + str(loi)[:90] if loi else str(n) + ' ý'} ({giay:.0f}s)", flush=True)
            tk["trang_hong" if loi else "trang_xong"] += 1
            tk["y_moi"] += n
    conn = sqlite3.connect(db)
    rong = loc_y_rong(conn, lo)
    conn.close()
    if rong:
        tk["y_moi_trich_rong_cho_nghi"] = rong
    return dict(tk)


def loc_y_rong(conn: sqlite3.Connection, lo: str) -> int:
    """Ý mới mà máy không chép được câu trích nào thì cho nghỉ: câu hỏi không có lời sách đi kèm là hỏi suông.

    Ghi sổ dưới lô `<lô>-loc` (tách khỏi lô chính, để khôi phục lô chính không làm chúng sống lại).
    """
    G.dam_bao_bang(conn)
    y = conn.execute(
        """SELECT atom_id, founder_verified FROM atomic_questions
           WHERE chunk_id IN (SELECT chunk_id FROM chunk_ban WHERE lo=? AND loai='ban_viet_cu')
             AND founder_verified >= 0 AND TRIM(COALESCE(source_quote, '')) = ''
             AND atom_id NOT IN (SELECT atom_id FROM atom_ghim_ha_dau WHERE lo=?)""", (lo, lo)).fetchall()
    luc = int(time.time())
    with conn:
        conn.executemany("INSERT INTO atom_ghim_ha_dau (lo, atom_id, fv_cu, fv_moi, ghim, ly_do, luc) VALUES (?,?,?,-1,'rong',?,?)",
                         [(lo + "-loc", a, fv, "ADR-0006: ý mới không có câu trích", luc) for a, fv in y])
        conn.executemany("UPDATE atomic_questions SET founder_verified = -1 WHERE atom_id=?", [(a,) for a, _ in y])
    return len(y)


def _bam(van: str) -> str:
    return hashlib.sha256((van or "").encode()).hexdigest()


def _dong(conn: sqlite3.Connection, sql: str, ts: tuple = ()) -> list[dict]:
    cur = conn.execute(sql, ts)
    ten = [c[0] for c in cur.description]
    return [dict(zip(ten, r)) for r in cur.fetchall()]


def xuat_goi(conn: sqlite3.Connection, lo: str) -> dict:
    """Đóng lô đã nạp + ý mới thành một gói JSON để áp sang kho khác (máy chủ). Chỉ đọc."""
    ban = _dong(conn, "SELECT chunk_id, loai, van, ghi_chu, luc FROM chunk_ban WHERE lo=? ORDER BY id", (lo,))
    if not ban:
        raise ValueError(f"không thấy lô {lo}")
    cids = sorted({b["chunk_id"] for b in ban})
    ph = ",".join("?" * len(cids))
    so = _dong(conn, "SELECT atom_id, fv_cu, fv_moi, ghim, ly_do, luc FROM atom_ghim_ha_dau WHERE lo=? ORDER BY atom_id", (lo,))
    y_moi = _dong(conn, f"SELECT * FROM atomic_questions WHERE chunk_id IN ({ph}) AND founder_verified >= 0 ORDER BY atom_id", tuple(cids))
    # ghim của mọi ý thuộc các trang này, kể cả ý đã bị bác từ trước (nạp lô đã tính lại ghim của chúng trên chữ mới).
    # Ý mới đã cho nghỉ không nằm trong `y_moi`; bên nhận bỏ qua ghim của ý nào không có mặt ở kho đích.
    ghim = _dong(conn, f"SELECT g.* FROM atom_ghim g JOIN atomic_questions a ON a.atom_id = g.atom_id WHERE a.chunk_id IN ({ph}) ORDER BY g.atom_id", tuple(cids))
    cu = {b["chunk_id"]: b["van"] for b in ban if b["loai"] == "ban_viet_cu"}
    moi = [b["chunk_id"] for b in ban if b["loai"] == "ban_viet_cu" and b["ghi_chu"] == TRANG_MOI]
    return {
        "trang_tao": [{**t, "text": "", "atom_q_str": None} for t in
                      _dong(conn, f"SELECT * FROM chunks_v2 WHERE chunk_id IN ({','.join('?' * len(moi)) or 'NULL'}) ORDER BY chunk_id", tuple(moi))],
        "lo": lo, "ban": ban, "so": so, "y_moi": y_moi, "ghim": ghim,
        "trang": [{**t, "bam_cu": _bam(cu[t["chunk_id"]])} for t in
                  _dong(conn, f"SELECT chunk_id, page_start, text, atom_q_str FROM chunks_v2 WHERE chunk_id IN ({ph}) ORDER BY chunk_id", tuple(cids))],
        "cc_moi": _dong(conn, f"SELECT * FROM chunk_classifications WHERE chunk_id IN ({ph}) AND founder_verified >= 0 ORDER BY cc_id", tuple(cids)),
    }


def _chen(conn: sqlite3.Connection, bang: str, dong: list[dict], thay: bool = False) -> None:
    if not dong:
        return
    co = {r[1] for r in conn.execute(f"PRAGMA table_info({bang})")}
    thieu = set(dong[0]) - co
    if thieu:
        raise ValueError(f"bảng {bang} ở kho đích thiếu cột {sorted(thieu)}")
    cot = list(dong[0])
    conn.executemany(f"INSERT {'OR REPLACE ' if thay else ''}INTO {bang} ({','.join(cot)}) VALUES ({','.join('?' * len(cot))})",
                     [tuple(d[c] for c in cot) for d in dong])


def kiem_goi(conn: sqlite3.Connection, goi: dict) -> list[str]:
    """Điều kiện để áp gói: kho đích phải đang ở đúng trạng thái mà lô này thay. Trả danh sách điều vướng."""
    v = []
    co_bang = conn.execute("SELECT 1 FROM sqlite_master WHERE name='chunk_ban'").fetchone()
    if co_bang and conn.execute("SELECT 1 FROM chunk_ban WHERE lo=? LIMIT 1", (goi["lo"],)).fetchone():
        return [f"lô {goi['lo']} đã có ở kho đích"]
    tao = {t["chunk_id"]: t for t in goi.get("trang_tao") or []}
    for t in tao.values():
        if conn.execute("SELECT 1 FROM chunks_v2 WHERE chunk_id=? OR (book_corpus_id=? AND page_start=?)",
                        (t["chunk_id"], t["book_corpus_id"], t["page_start"])).fetchone():
            v.append(f"tr.{t['page_start']}: gói định tạo trang này (mã {t['chunk_id']}) nhưng kho đích đã có mã hoặc có trang ấy")
    for t in goi["trang"]:
        if t["chunk_id"] in tao:
            continue
        r = conn.execute("SELECT text FROM chunks_v2 WHERE chunk_id=?", (t["chunk_id"],)).fetchone()
        if r is None or _bam(r[0]) != t["bam_cu"]:
            v.append(f"tr.{t['page_start']} (chunk {t['chunk_id']}): chữ ở kho đích {'không có' if r is None else 'khác bản mà lô này thay'}")
    hien = dict(conn.execute(f"SELECT atom_id, founder_verified FROM atomic_questions WHERE atom_id IN ({','.join(str(int(r['atom_id'])) for r in goi['so']) or 'NULL'})"))
    lech = [r["atom_id"] for r in goi["so"] if hien.get(r["atom_id"]) != r["fv_cu"]]
    if lech:
        v.append(f"{len(lech)} ý cũ không có hoặc khác dấu duyệt ở kho đích (ví dụ {lech[:5]})")
    for bang, khoa, dong in (("atomic_questions", "atom_id", goi["y_moi"]), ("chunk_classifications", "cc_id", goi["cc_moi"])):
        ids = ",".join(str(int(d[khoa])) for d in dong) or "NULL"
        trung = [r[0] for r in conn.execute(f"SELECT {khoa} FROM {bang} WHERE {khoa} IN ({ids})")]
        if trung:
            v.append(f"{len(trung)} mã {khoa} của lô đã có chủ ở kho đích (ví dụ {trung[:5]})")
    return v


def ap_goi(conn: sqlite3.Connection, goi: dict) -> dict:
    """Áp gói vào kho đích trong MỘT giao dịch. Không tự sao lưu: người gọi sao lưu trước."""
    vuong = kiem_goi(conn, goi)
    if vuong:
        raise ValueError("không áp được: " + "; ".join(vuong[:6]))
    lo = goi["lo"]
    conn.executescript(SCHEMA)
    with conn:
        _chen(conn, "chunks_v2", goi.get("trang_tao") or [])
        _chen(conn, "chunk_ban", [{"lo": lo, **b} for b in goi["ban"]])
        for t in goi["trang"]:
            conn.execute("UPDATE chunk_classifications SET founder_verified = -1 WHERE chunk_id=? AND founder_verified >= 0", (t["chunk_id"],))
            conn.execute("UPDATE chunks_v2 SET text=?, atom_q_str=? WHERE chunk_id=?", (t["text"], t["atom_q_str"], t["chunk_id"]))
        _chen(conn, "atom_ghim_ha_dau", [{"lo": lo, **r} for r in goi["so"]])
        conn.executemany("UPDATE atomic_questions SET founder_verified=? WHERE atom_id=?", [(r["fv_moi"], r["atom_id"]) for r in goi["so"]])
        _chen(conn, "chunk_classifications", goi["cc_moi"])
        _chen(conn, "atomic_questions", goi["y_moi"])
        co = {r[0] for r in conn.execute("SELECT atom_id FROM atomic_questions")}
        ghim = [g for g in goi["ghim"] if g["atom_id"] in co]      # ý không sang kho đích thì ghim của nó cũng không
        _chen(conn, "atom_ghim", ghim, thay=True)
    return {"trang": len(goi["trang"]), "y_cu_cho_nghi": len(goi["so"]), "y_moi": len(goi["y_moi"]), "ghim": len(ghim),
            "ghim_bo_qua": len(goi["ghim"]) - len(ghim)}


def sao_luu(db: Path) -> Path:
    """Chép kho bằng lối sao lưu của SQLite: kho đang ở chế độ WAL, chép tệp trơn có thể hụt phần chưa gộp."""
    ban = db.with_name(f"{db.name}.bak-dichlai-{time.strftime('%Y%m%d-%H%M%S')}")
    nguon = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    dich = sqlite3.connect(ban)
    try:
        nguon.backup(dich)
        dem = "SELECT COUNT(*), COALESCE(SUM(founder_verified), 0) FROM atomic_questions"
        if nguon.execute(dem).fetchone() != dich.execute(dem).fetchone():
            raise RuntimeError(f"bản sao lưu {ban.name} không khớp kho")
    finally:
        nguon.close()
        dich.close()
    return ban


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("sach", nargs="?", default="", help="book_corpus_id trong chunks_v2")
    ap.add_argument("--tu", help="thư mục chứa pNNNN.json song ngữ")
    ap.add_argument("--lo", default="")
    ap.add_argument("--db", default=str(GOC / "data/yi_wiki/wiki.sqlite3"))
    ap.add_argument("--ghi", action="store_true", help="sao lưu DB rồi nạp")
    ap.add_argument("--tach-y", action="store_true", help="tách ý mới cho các trang của lô")
    ap.add_argument("--may", default="MiniMax-M2.7-highspeed")
    ap.add_argument("--gioi-han", type=int, default=0, help="chỉ tách ý N trang đầu còn dở (để thử)")
    ap.add_argument("--luong", type=int, default=3, help="số trang tách ý cùng lúc")
    ap.add_argument("--khoi-phuc", action="store_true")
    ap.add_argument("--sach-moi", type=int, metavar="MÃ_TÁC_GIẢ", help="sách chưa có trong kho: tạo trang với author_id này")
    ap.add_argument("--lech-trang", type=int, default=0, help="với --sach-moi: số trang tệp trừ số trang in")
    ap.add_argument("--nguon-han", default=NGUON_HAN, help="ghi chú chữ Hán lấy từ đâu")
    ap.add_argument("--xuat-goi", help="đóng lô (đã nạp + đã tách ý) thành tệp JSON để mang sang kho khác")
    ap.add_argument("--ap-goi", help="áp tệp gói vào --db (kiểm điều kiện trước; tự sao lưu)")
    ap.add_argument("--chi-kiem", action="store_true", help="với --ap-goi: chỉ kiểm điều kiện, không ghi")
    ap.add_argument("--cho-phep-co", action="store_true", help="vẫn nạp khi còn trang có cờ kiểm")
    a = ap.parse_args()
    db = Path(a.db)
    chi_doc = bool(a.xuat_goi or (a.ap_goi and a.chi_kiem) or (a.tu and not a.ghi and not a.tach_y and not a.khoi_phuc))
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True) if chi_doc else sqlite3.connect(db)
    if a.khoi_phuc:
        print(json.dumps(khoi_phuc(conn, a.lo), ensure_ascii=False))
        return 0
    if a.xuat_goi:
        goi = xuat_goi(conn, a.lo)
        Path(a.xuat_goi).write_text(json.dumps(goi, ensure_ascii=False))
        print(json.dumps({k: len(v) for k, v in goi.items() if isinstance(v, list)}, ensure_ascii=False))
        return 0
    if a.ap_goi:
        goi = json.loads(Path(a.ap_goi).read_text())
        vuong = kiem_goi(conn, goi)
        print(json.dumps({"lo": goi["lo"], "vuong": vuong}, ensure_ascii=False))
        if vuong or a.chi_kiem:
            return 1 if vuong else 0
        conn.close()
        print(f"đã sao lưu → {sao_luu(db).name}")
        conn = sqlite3.connect(db)
        print(json.dumps(ap_goi(conn, goi), ensure_ascii=False))
        return 0
    if a.tu:
        trang = doc_thu_muc(Path(a.tu))
        tk = do(conn, a.sach, trang, a.sach_moi is not None)
        print(json.dumps(tk, ensure_ascii=False))
        if a.ghi:
            if tk["thieu_chunk"] or (tk["trang_con_co"] and not a.cho_phep_co):
                print("DỪNG: còn trang thiếu chunk hoặc còn cờ kiểm")
                return 1
            conn.close()
            print(f"đã sao lưu → {sao_luu(db).name}")
            conn = sqlite3.connect(db)
            print(json.dumps(nap(conn, a.sach, trang, a.lo, tac_gia=a.sach_moi, lech_trang=a.lech_trang, nguon_han=a.nguon_han), ensure_ascii=False))
    conn.close()
    if a.tach_y:
        print(json.dumps(tach_y(db, a.sach, a.lo, a.may, luong=a.luong, gioi_han=a.gioi_han), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
