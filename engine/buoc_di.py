"""Sổ đếm "khách đi tới bước nào" và lời góp ý (ADR-0031).

Trả lời đúng một câu hỏi: người mới dừng lại ở đâu. Vì vậy chỉ giữ thứ cần cho câu hỏi ấy:
ngày, tên bước, loại máy, và một mã phiên ngẫu nhiên do trình duyệt tự đặt, mất khi đóng thẻ.
KHÔNG ghi địa chỉ mạng, tài khoản, ngày sinh, tên trình duyệt. Mã phiên không nối được hai lần ghé.

Tệp riêng, không chung với kho tài khoản: đường ghi này mở cho mọi khách, không để nó tranh khoá
với đăng nhập và ví xu.
"""
from __future__ import annotations

import re
import sqlite3
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

SO = Path(__file__).resolve().parents[1] / "data/yi_users/buoc_di.sqlite3"
GIU_NGAY = 180

# Theo đúng thứ tự khách đi. Tên khoá do giao diện gửi; tên hiện là lời cho người đọc bảng.
BUOC = {
    "mo_trang": "Mở trang",
    "xem_la_so": "Nhập ngày sinh, bấm xem",
    "thay_la_so": "Lá số hiện ra",
    "doc_cung": "Mở đọc thêm một cung",
    "mo_dang_ky": "Mở ô đăng ký",
    "dang_ky": "Tạo xong tài khoản",
    "luu_ho_so": "Lưu ngày sinh vào tài khoản",
    "mo_bai_xu": "Mở trang bài trả xu",
    "nhan_bai_xu": "Nhận bài trả xu",
    "mo_doc_thu": "Mở đọc thử Phần 1",
    "mo_van_nam": "Bấm mở Vận năm nay (19 xu)",
    "nhan_van_nam": "Nhận bài Vận năm nay",
    "mo_nap_qr": "Mở hộp quét QR nạp xu",
    "nap_thanh_cong": "Nạp xu thành công",
    "tai_pdf_99": "Tải PDF Sổ tay 99 xu",
}
DANH_GIA = ("de_hieu", "tam_duoc", "kho_hieu")
_PHIEN = re.compile(r"[a-z0-9]{8,32}")
_NGUON = re.compile(r"[a-z0-9-]{1,20}")

_BANG = """
CREATE TABLE IF NOT EXISTS buoc_di (
    phien TEXT NOT NULL, buoc TEXT NOT NULL, ngay TEXT NOT NULL,
    may TEXT NOT NULL, nguon TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (phien, buoc)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS buoc_di_ngay ON buoc_di(ngay);
CREATE TABLE IF NOT EXISTS gop_y (
    id INTEGER PRIMARY KEY, ngay TEXT NOT NULL, danh_gia TEXT NOT NULL,
    loi TEXT NOT NULL DEFAULT '', o_dau TEXT NOT NULL DEFAULT ''
);
"""


def _hom_nay():
    return datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).date()


def _mo() -> sqlite3.Connection:
    SO.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(SO, timeout=5)
    db.executescript(_BANG)
    return db


def ghi(phien: str, buoc: str, may: str = "", nguon: str = "") -> bool:
    """Ghi một bước; mỗi phiên mỗi bước chỉ tính một lần. False nếu dữ liệu không hợp lệ."""
    if buoc not in BUOC or not _PHIEN.fullmatch(phien or ""):
        return False
    may = may if may in ("dt", "mt") else ""
    nguon = nguon if _NGUON.fullmatch(nguon or "") else ""
    ngay = _hom_nay()
    with closing(_mo()) as db, db:
        db.execute("INSERT OR IGNORE INTO buoc_di (phien, buoc, ngay, may, nguon) VALUES (?,?,?,?,?)",
                   (phien, buoc, ngay.isoformat(), may, nguon))
        if buoc == "mo_trang":
            db.execute("DELETE FROM buoc_di WHERE ngay < ?", ((ngay - timedelta(days=GIU_NGAY)).isoformat(),))
    return True


def ghi_gop_y(danh_gia: str, loi: str = "", o_dau: str = "") -> bool:
    if danh_gia not in DANH_GIA:
        return False
    with closing(_mo()) as db, db:
        db.execute("INSERT INTO gop_y (ngay, danh_gia, loi, o_dau) VALUES (?,?,?,?)",
                   (_hom_nay().isoformat(), danh_gia, (loi or "").strip()[:1000], (o_dau or "")[:40]))
    return True


def tong_ket(so_ngay: int = 30) -> dict:
    """Bảng cho chủ trang: mỗi bước bao nhiêu lượt ghé, và các lời góp ý mới nhất."""
    tu = (_hom_nay() - timedelta(days=max(1, min(so_ngay, GIU_NGAY)) - 1)).isoformat()
    with closing(_mo()) as db:
        dem = {b: (n, dt) for b, n, dt in db.execute(
            "SELECT buoc, COUNT(*), SUM(may = 'dt') FROM buoc_di WHERE ngay >= ? GROUP BY buoc", (tu,))}
        nguon = [{"nguon": n, "luot": c, "thay_la_so": t} for n, c, t in db.execute(
            "SELECT nguon, SUM(buoc = 'mo_trang'), SUM(buoc = 'thay_la_so') FROM buoc_di "
            "WHERE ngay >= ? GROUP BY nguon ORDER BY 2 DESC LIMIT 20", (tu,))]
        gop_y = [{"ngay": n, "danh_gia": d, "loi": l, "o_dau": o} for n, d, l, o in db.execute(
            "SELECT ngay, danh_gia, loi, o_dau FROM gop_y WHERE ngay >= ? ORDER BY id DESC LIMIT 100", (tu,))]
    return {
        "tu_ngay": tu,
        "buoc": [{"ma": b, "ten": ten, "luot": dem.get(b, (0, 0))[0], "dien_thoai": dem.get(b, (0, 0))[1] or 0}
                 for b, ten in BUOC.items()],
        "nguon": nguon,
        "gop_y": gop_y,
    }
