"""Ghim nguồn (ADR-0004): máy kiểm câu trích của mỗi ý có đúng là chữ trong nguồn không.

Bài học hs-code-api (ADR-0005 "repo là bản đồ, LLM là người đọc"; `ghim-toa-do` M-31):
KHÔNG coi câu trích do AI chép là sự thật. Giữ TOẠ ĐỘ (nguồn, id, từ..đến) và đọc lại
nguyên văn bằng cắt chuỗi. Máy chỉ kiểm "trích có thật", KHÔNG phán nghĩa: AI vẫn là
người đọc, nên không đụng paradigm đọc đồng dạng (Iron Rule #4/#6/#8).

Kết quả nằm ở bảng riêng `atom_ghim` (không thêm cột vào `atomic_questions`: bảng đó có
trigger cập nhật FTS mỗi lần UPDATE, và lên máy chủ chỉ cần chép đúng một bảng).

Trạng thái `ghim`:
- nguyen_van : khớp từng chữ (chỉ nới khoảng trắng, dấu ngoặc, dấu markdown, chú thích HTML)
- gan_dung   : khớp ≥ 90 điểm; toạ độ trỏ vào đoạn nguồn gần nhất → hiển thị NGUYÊN VĂN NGUỒN
- dien_giai  : 70–90 điểm, hoặc đúc kết từ video: AI viết lại, KHÔNG phải lời nguồn
- khong_thay : neo có chữ thật nhưng không chứa câu trích (nghi trích bịa / neo sai)
- mat_neo    : đoạn neo rỗng hoặc chỉ có dấu trang, không tìm lại được trong cùng sách
- rong       : không có câu trích
Chỉ hai trạng thái đầu (`LA_LOI_SACH`) được trình bày là lời nguồn.
"""
from __future__ import annotations

import re
import sqlite3
import time
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from functools import lru_cache
from typing import Callable, Iterable

BAN = "ghim_v1"
LA_LOI_SACH = ("nguyen_van", "gan_dung")
KHONG_GHIM = ("dien_giai", "khong_thay", "mat_neo", "rong")
NGUONG_GAN_DUNG = 90.0
NGUONG_DIEN_GIAI = 70.0
SACH_SAO_NOI_DUNG = "sao_noi_dung_synth"   # chunk giữ chỗ của kho nội-dung-sao
_DAU_HIEU_VIDEO = ("tiktok", "youtube")     # book_corpus_id của bản chép lời video

_NGOAC = str.maketrans({c: '"' for c in "“”「」『』《》"} | {c: "'" for c in "‘’"})
_BO = frozenset("*_#>`|[]")
_TACH = "\x00"                               # chuan() không bao giờ sinh ra ký tự này

SCHEMA = """
CREATE TABLE IF NOT EXISTS atom_ghim (
    atom_id  INTEGER PRIMARY KEY,
    ghim     TEXT NOT NULL,
    nguon    TEXT,             -- chunks_v2 | sao_noi_dung.quote_goc | sao_noi_dung.dich_thuan_viet
    nguon_id INTEGER,
    tu       INTEGER,          -- toạ độ ký tự trong văn bản nguồn: substr(text, tu+1, den-tu)
    den      INTEGER,
    diem     REAL,
    ban      TEXT NOT NULL,
    luc      INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_atom_ghim_ghim ON atom_ghim(ghim);
CREATE TABLE IF NOT EXISTS atom_ghim_ha_dau (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    lo      TEXT NOT NULL,
    atom_id INTEGER NOT NULL,
    fv_cu   INTEGER NOT NULL,
    fv_moi  INTEGER NOT NULL,
    ghim    TEXT,
    ly_do   TEXT,
    luc     INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_ghim_ha_dau_atom ON atom_ghim_ha_dau(atom_id);
"""


def _bay_gio() -> int:
    return int(time.time())


# ─────────────────────────────────────────────────────────────
# Chuẩn hoá có giữ vị trí
# ─────────────────────────────────────────────────────────────
def chuan_co_vi_tri(s: str | None) -> tuple[str, list[int], list[int]]:
    """Chuẩn hoá để so khớp + bảng vị trí về văn bản GỐC (không NFC trước).

    Trả (chuoi_chuan, dau, cuoi): ký tự thứ k của chuoi_chuan sinh ra từ s[dau[k]:cuoi[k]].
    Bỏ chú thích HTML, dấu markdown, khoảng trắng, dấu ngoặc; đồng nhất ngoặc cong; viết
    thường; NFC từng cụm (ký tự gốc + dấu kết hợp) nên toạ độ đúng cả khi nguồn là NFD.
    """
    s = s or ""
    out: list[str] = []
    dau: list[int] = []
    cuoi: list[int] = []
    i, n = 0, len(s)
    while i < n:
        if s.startswith("<!--", i):
            j = s.find("-->", i + 4)
            if j != -1:
                i = j + 3
                continue
        j = i + 1
        while j < n and unicodedata.combining(s[j]):
            j += 1
        for ch in unicodedata.normalize("NFC", s[i:j]):
            if ch in _BO:
                continue
            ch = ch.translate(_NGOAC)
            if ch in "\"'" or ch.isspace():
                continue
            for c in ch.lower():
                out.append(c)
                dau.append(i)
                cuoi.append(j)
        i = j
    return "".join(out), dau, cuoi


def chuan(s: str | None) -> str:
    return chuan_co_vi_tri(s)[0]


# ─────────────────────────────────────────────────────────────
# Chấm điểm gần đúng (rapidfuzz nếu có; không thì difflib thuần Python)
# ─────────────────────────────────────────────────────────────
def _cham_difflib(t: str, d: str) -> tuple[float, int, int]:
    """partial_ratio kiểu fuzzywuzzy bản thuần Python: (điểm 0-100, đầu, cuối) trên d."""
    from difflib import SequenceMatcher
    if not t or len(t) > len(d):
        return 0.0, 0, 0
    best = (0.0, 0, 0)
    for a, b, _ in SequenceMatcher(None, t, d, autojunk=False).get_matching_blocks():
        dau = max(0, b - a)
        cuoi = min(len(d), dau + len(t))
        dau = max(0, cuoi - len(t))
        diem = SequenceMatcher(None, t, d[dau:cuoi], autojunk=False).ratio() * 100
        if diem > best[0]:
            best = (diem, dau, cuoi)
            if diem >= 99.99:
                break
    return best


def cham_mac_dinh() -> Callable[[str, str], tuple[float, int, int]]:
    try:
        from rapidfuzz import fuzz

        def _cham(t: str, d: str) -> tuple[float, int, int]:
            if not t or len(t) > len(d):
                return 0.0, 0, 0
            al = fuzz.partial_ratio_alignment(t, d)
            return float(al.score), al.dest_start, al.dest_end
        return _cham
    except ImportError:
        return _cham_difflib


def _khong_cham(t: str, d: str) -> tuple[float, int, int]:
    """Lượt đầu chỉ cần khớp tuyệt đối; hoãn chấm điểm (đắt) tới khi đã tìm cùng sách."""
    return 0.0, 0, 0


# ─────────────────────────────────────────────────────────────
# Ghim một câu trích vào một văn bản nguồn
# ─────────────────────────────────────────────────────────────
@dataclass
class KetQuaGhim:
    ghim: str
    nguon: str | None = None
    nguon_id: int | None = None
    tu: int | None = None
    den: int | None = None
    diem: float | None = None


def la_sach_video(book_corpus_id: str | None) -> bool:
    b = (book_corpus_id or "").lower()
    return any(x in b for x in _DAU_HIEU_VIDEO)


def ghim_vao_van(trich: str | None, van_goc: str | None, *, la_video: bool = False,
                 cham: Callable | None = None) -> KetQuaGhim:
    """Ghim câu trích vào MỘT văn bản nguồn. Không gán nguon/nguon_id (người gọi gán)."""
    t = chuan(trich)
    if not t:
        return KetQuaGhim("rong")
    d, dau, cuoi = chuan_co_vi_tri(van_goc)
    p = d.find(t) if d else -1
    if p >= 0:
        return KetQuaGhim("nguyen_van", tu=dau[p], den=cuoi[p + len(t) - 1], diem=100.0)
    if len(d) < max(1, len(t) // 2):           # neo rỗng / chỉ có dấu trang / quá ngắn
        return KetQuaGhim("mat_neo")
    cham = cham or cham_mac_dinh()
    if len(t) <= len(d):
        diem, a, b = cham(t, d)
    else:
        # Câu trích dài hơn cả đoạn neo: chấm đoạn neo nằm trong câu trích, rồi trừ phần
        # câu trích thừa ra ngoài nguồn. Ghim (nếu đạt) phủ trọn đoạn neo.
        diem, _, _ = cham(d, t)
        diem, a, b = diem * len(d) / len(t), 0, len(d)
    if diem >= NGUONG_GAN_DUNG and b > a:
        return KetQuaGhim("gan_dung", tu=dau[a], den=cuoi[b - 1], diem=round(diem, 1))
    if la_video or diem >= NGUONG_DIEN_GIAI:
        return KetQuaGhim("dien_giai", diem=round(diem, 1))
    return KetQuaGhim("khong_thay", diem=round(diem, 1))


class _ChiMuc:
    """Nhiều văn bản ghép bằng ký tự ngăn → tìm khớp tuyệt đối 1 lần, ra (khoá, toạ độ)."""

    def __init__(self, muc: Iterable[tuple[object, str]]):
        self._khoa: list[object] = []
        self._van: list[str] = []
        self._moc: list[int] = []
        phan, pos = [], 0
        for khoa, van in muc:
            c = chuan(van)
            if not c:
                continue
            self._khoa.append(khoa)
            self._van.append(van)
            self._moc.append(pos)
            phan.append(c)
            pos += len(c) + 1
        self._chuoi = _TACH.join(phan)

    def tim(self, t: str) -> tuple[object, int, int] | None:
        p = self._chuoi.find(t) if t else -1
        if p < 0:
            return None
        k = bisect_right(self._moc, p) - 1
        vi_tri = p - self._moc[k]
        _, dau, cuoi = chuan_co_vi_tri(self._van[k])
        return self._khoa[k], dau[vi_tri], cuoi[vi_tri + len(t) - 1]


# ─────────────────────────────────────────────────────────────
# Toàn kho
# ─────────────────────────────────────────────────────────────
def tinh_ghim_toan_kho(conn: sqlite3.Connection, cham: Callable | None = None) -> dict[int, KetQuaGhim]:
    """Ghim mọi ý trong `atomic_questions`. Tất định: cùng dữ liệu → cùng kết quả.

    Thứ tự: (1) ý của kho nội-dung-sao → bảng `sao_noi_dung`; (2) khớp tuyệt đối trong
    đoạn neo; (3) khớp tuyệt đối ở đoạn khác CÙNG SÁCH (neo lệch); (4) đoạn neo rỗng →
    mat_neo; (5) chấm gần đúng trên đoạn neo.
    """
    cham = cham or cham_mac_dinh()
    doan = {cid: (txt or "", book) for cid, txt, book in
            conn.execute("SELECT chunk_id, text, book_corpus_id FROM chunks_v2")}

    theo_sach: dict[str, list[tuple[int, str]]] = {}
    for cid, (txt, book) in sorted(doan.items()):
        theo_sach.setdefault(book or "", []).append((cid, txt))

    @lru_cache(maxsize=None)
    def chi_muc_sach(book: str) -> _ChiMuc:
        return _ChiMuc(theo_sach.get(book, []))

    @lru_cache(maxsize=1)
    def chi_muc_sao() -> _ChiMuc:
        try:
            rows = conn.execute(
                "SELECT id, quote_goc, dich_thuan_viet FROM sao_noi_dung ORDER BY id").fetchall()
        except sqlite3.OperationalError:
            rows = []
        muc = []
        for sid, goc, dich in rows:
            muc.append((("sao_noi_dung.quote_goc", sid), goc or ""))
            muc.append((("sao_noi_dung.dich_thuan_viet", sid), dich or ""))
        return _ChiMuc(muc)

    out: dict[int, KetQuaGhim] = {}
    for aid, cid, trich in conn.execute(
            "SELECT atom_id, chunk_id, source_quote FROM atomic_questions ORDER BY chunk_id, atom_id"):
        txt, book = doan.get(cid, (None, None))
        t = chuan(trich)
        if not t:
            out[aid] = KetQuaGhim("rong")
            continue
        if book == SACH_SAO_NOI_DUNG:
            hit = chi_muc_sao().tim(t)
            if hit:
                (nguon, sid), a, b = hit
                out[aid] = KetQuaGhim("nguyen_van", nguon, sid, a, b, 100.0)
            else:
                out[aid] = KetQuaGhim("khong_thay")
            continue
        video = la_sach_video(book)
        kq = ghim_vao_van(trich, txt, la_video=video, cham=_khong_cham)
        if kq.ghim == "nguyen_van":
            kq.nguon, kq.nguon_id = "chunks_v2", cid
            out[aid] = kq
            continue
        hit = chi_muc_sach(book).tim(t) if book is not None else None
        if hit:
            khoa, a, b = hit
            out[aid] = KetQuaGhim("nguyen_van", "chunks_v2", khoa, a, b, 100.0)
            continue
        if kq.ghim == "mat_neo":
            out[aid] = kq
            continue
        kq = ghim_vao_van(trich, txt, la_video=video, cham=cham)
        if kq.ghim == "gan_dung":
            kq.nguon, kq.nguon_id = "chunks_v2", cid
        out[aid] = kq
    return out


def dam_bao_bang(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)


def co_bang_ghim(conn: sqlite3.Connection) -> bool:
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name='atom_ghim'").fetchone() is not None


def ghi_ghim(conn: sqlite3.Connection, ket_qua: dict[int, KetQuaGhim], *, thay_het: bool = True) -> int:
    """Ghi kết quả vào `atom_ghim`. thay_het=True: dựng lại cả bảng (lệnh chạy toàn kho)."""
    dam_bao_bang(conn)
    luc = _bay_gio()
    with conn:
        if thay_het:
            conn.execute("DELETE FROM atom_ghim")
        conn.executemany(
            "INSERT OR REPLACE INTO atom_ghim (atom_id, ghim, nguon, nguon_id, tu, den, diem, ban, luc)"
            " VALUES (?,?,?,?,?,?,?,?,?)",
            [(aid, k.ghim, k.nguon, k.nguon_id, k.tu, k.den, k.diem, BAN, luc)
             for aid, k in sorted(ket_qua.items())])
    return len(ket_qua)


def ha_dau(conn: sqlite3.Connection, lo: str, ly_do: str) -> list[int]:
    """Hạ `founder_verified` 1 → 0 cho ý đã duyệt mà KHÔNG ghim được. Ghi sổ để khôi phục.

    Bỏ qua ý đã có trong sổ: nếu CEO đọc lại và duyệt lại trên bàn Duyệt Atoms thì lần
    chạy sau KHÔNG hạ lần nữa.
    """
    ph = ",".join("?" * len(KHONG_GHIM))
    rows = conn.execute(
        f"""SELECT a.atom_id, g.ghim FROM atomic_questions a JOIN atom_ghim g ON g.atom_id = a.atom_id
            WHERE a.founder_verified = 1 AND g.ghim IN ({ph})
              AND a.atom_id NOT IN (SELECT atom_id FROM atom_ghim_ha_dau)
            ORDER BY a.atom_id""", KHONG_GHIM).fetchall()
    luc = _bay_gio()
    with conn:
        conn.executemany(
            "INSERT INTO atom_ghim_ha_dau (lo, atom_id, fv_cu, fv_moi, ghim, ly_do, luc)"
            " VALUES (?, ?, 1, 0, ?, ?, ?)",
            [(lo, aid, g, ly_do, luc) for aid, g in rows])
        conn.executemany(
            "UPDATE atomic_questions SET founder_verified = 0 WHERE atom_id = ? AND founder_verified = 1",
            [(aid,) for aid, _ in rows])
    return [aid for aid, _ in rows]


def tra_lai(conn: sqlite3.Connection, ds: dict[int, str], lo: str, ly_do: str) -> list[int]:
    """Trả ý bị LOẠI OAN (-1) về «cần soát lại» (0). `ds` = {mã ý: dấu vân câu gốc}; lệch dấu vân thì không đụng. Ghi sổ để khôi phục."""
    from engine.tinh_hoa.loi_de import van_tay
    dam_bao_bang(conn)
    ma = [i for i, q in conn.execute("SELECT atom_id, source_quote FROM atomic_questions WHERE founder_verified = -1 ORDER BY atom_id")
          if ds.get(i) == van_tay(q or "")]
    luc = _bay_gio()
    with conn:
        conn.executemany("INSERT INTO atom_ghim_ha_dau (lo, atom_id, fv_cu, fv_moi, ghim, ly_do, luc) VALUES (?, ?, -1, 0, NULL, ?, ?)",
                         [(lo, i, ly_do, luc) for i in ma])
        conn.executemany("UPDATE atomic_questions SET founder_verified = 0 WHERE atom_id = ?", [(i,) for i in ma])
    return ma


def ha_dau_theo_sach(conn: sqlite3.Connection, sach: str, lo: str, ly_do: str) -> list[int]:
    """Hạ 1 → 0 mọi ý đã duyệt của một cuốn (vd cuốn chỉ có bản phiên âm, nghĩa có chỗ ngược chữ Hán). Ghi sổ để khôi phục.

    Như `ha_dau`: ý đã từng có trong sổ mà nay lại mang dấu duyệt là do người duyệt lại, nên giữ nguyên.
    """
    dam_bao_bang(conn)
    rows = conn.execute(
        """SELECT a.atom_id, g.ghim FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id
             LEFT JOIN atom_ghim g ON g.atom_id = a.atom_id
            WHERE c.book_corpus_id = ? AND a.founder_verified = 1
              AND a.atom_id NOT IN (SELECT atom_id FROM atom_ghim_ha_dau)
            ORDER BY a.atom_id""", (sach,)).fetchall()
    luc = _bay_gio()
    with conn:
        conn.executemany(
            "INSERT INTO atom_ghim_ha_dau (lo, atom_id, fv_cu, fv_moi, ghim, ly_do, luc) VALUES (?, ?, 1, 0, ?, ?, ?)",
            [(lo, aid, g, ly_do, luc) for aid, g in rows])
        conn.executemany("UPDATE atomic_questions SET founder_verified = 0 WHERE atom_id = ?", [(aid,) for aid, _ in rows])
    return [aid for aid, _ in rows]


_SQL_DOI_THEO_SO = """
    UPDATE atomic_questions SET founder_verified = (
        SELECT {moi} FROM atom_ghim_ha_dau s WHERE s.lo = :lo AND s.atom_id = atomic_questions.atom_id)
    WHERE atom_id IN (SELECT atom_id FROM atom_ghim_ha_dau WHERE lo = :lo)
      AND founder_verified = (
        SELECT {cu} FROM atom_ghim_ha_dau s WHERE s.lo = :lo AND s.atom_id = atomic_questions.atom_id)
"""


def ap_dung_lo(conn: sqlite3.Connection, lo: str) -> int:
    """Áp lại một lô hạ dấu đã có trong sổ (trên máy chủ, sau khi chép 2 bảng sang)."""
    with conn:
        return conn.execute(_SQL_DOI_THEO_SO.format(moi="fv_moi", cu="fv_cu"), {"lo": lo}).rowcount


def khoi_phuc(conn: sqlite3.Connection, lo: str) -> int:
    """Trả `founder_verified` về giá trị cũ cho một lô (chỉ ý chưa bị ai sửa sau đó), xoá lô khỏi sổ."""
    with conn:
        n = conn.execute(_SQL_DOI_THEO_SO.format(moi="fv_cu", cu="fv_moi"), {"lo": lo}).rowcount
        conn.execute("DELETE FROM atom_ghim_ha_dau WHERE lo = ?", (lo,))
    return n


# ─────────────────────────────────────────────────────────────
# Đọc lại nguyên văn bằng toạ độ (dùng chung cho mọi đường truy xuất)
# ─────────────────────────────────────────────────────────────
_SQL_COT = """,
        g.ghim AS ghim,
        CASE WHEN g.ghim IN ('nguyen_van', 'gan_dung') THEN
            CASE g.nguon
                WHEN 'chunks_v2' THEN (SELECT substr(x.text, g.tu + 1, g.den - g.tu)
                                       FROM chunks_v2 x WHERE x.chunk_id = g.nguon_id)
                WHEN 'sao_noi_dung.quote_goc' THEN (SELECT substr(x.quote_goc, g.tu + 1, g.den - g.tu)
                                       FROM sao_noi_dung x WHERE x.id = g.nguon_id)
                WHEN 'sao_noi_dung.dich_thuan_viet' THEN (SELECT substr(x.dich_thuan_viet, g.tu + 1, g.den - g.tu)
                                       FROM sao_noi_dung x WHERE x.id = g.nguon_id)
            END
        END AS ghim_van"""


def sql_ghim(conn: sqlite3.Connection, bi_danh: str = "aq") -> tuple[str, str]:
    """(cột, join) để chèn vào câu SELECT có bảng ý mang bí danh `bi_danh`.

    Rỗng nếu DB chưa có bảng `atom_ghim` (máy chủ trước khi chép bảng) → mọi đường
    truy xuất chạy y như cũ.
    """
    if not co_bang_ghim(conn):
        return "", ""
    return _SQL_COT, f" LEFT JOIN atom_ghim g ON g.atom_id = {bi_danh}.atom_id "


def lam_sach_hien_thi(van: str | None) -> str:
    """Nguyên văn cắt từ nguồn → bỏ chú thích HTML + dấu markdown + gộp khoảng trắng.
    CHỈ để hiển thị; không đổi chữ."""
    s = re.sub(r"<!--.*?-->", " ", van or "", flags=re.S)
    s = re.sub(r"[*#`|]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def thong_tin_ghim(ghim: str | None, ghim_van: str | None, source_quote: str | None) -> dict:
    """Gói trường ghim cho đầu ra API/engine.

    la_loi_sach: True = trình bày được như lời nguồn; False = diễn giải / chưa ghim được;
    None = DB chưa ghim (hành vi cũ). nguyen_van: chữ cắt từ nguồn theo toạ độ (khi ghim được).
    """
    if ghim is None:
        return {"ghim": None, "la_loi_sach": None, "nguyen_van": None}
    if ghim in LA_LOI_SACH:
        return {"ghim": ghim, "la_loi_sach": True,
                "nguyen_van": lam_sach_hien_thi(ghim_van) or (source_quote or "").strip()}
    return {"ghim": ghim, "la_loi_sach": False, "nguyen_van": None}
