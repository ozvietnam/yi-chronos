"""Bài đọc sâu 99 xu viết ở nền (ADR-0024): khách bấm xong có thể đóng trang, quay lại bất cứ lúc nào, ở máy nào cũng thấy bài.

Mỗi tài khoản có một tờ phiếu `u{uid}/_dang_viet.json` cạnh chỗ lưu bài. Máy chủ web ghi phiếu rồi gửi việc sang hàng đợi; máy viết nhận
phiếu, viết, lưu bài, rồi mới trừ xu. Luật tiền: bài hỏng, bài thiếu hay máy bị ngắt giữa chừng thì không trừ; một phiếu trừ nhiều nhất
một lần; mỗi tài khoản viết một bài một lúc nên không thể xếp nhiều bài bằng cùng một số xu.
"""
from __future__ import annotations

import contextlib
import fcntl
import json
import logging
import os
import threading
import time
import uuid
from dataclasses import asdict, replace
from pathlib import Path

from engine.tu_vi import analyzer as A
from engine.tu_vi.tu_hoa_phai import PHAI, chuan_phai

logger = logging.getLogger("yi.doc_sau_nen")
KIND = "phe_menh_sau"
NHIP = 20               # máy viết báo "còn đang viết" mỗi 20 giây
MAT_NHIP = 150          # quá chừng này không báo: máy viết đã bị ngắt (thường là lúc đưa bản mới lên)
CHO_LAU = 1800          # xếp hàng quá nửa giờ mà chưa ai nhận: coi như việc đã rơi
_now = time.time

BI_NGAT = "Bài đang viết thì máy bị ngắt giữa chừng. Chưa trừ xu; xin bấm lại."


def _phieu(uid: int) -> Path:
    return A.CACHE_ROOT / f"u{int(uid)}" / "_dang_viet.json"


@contextlib.contextmanager
def _khoa(uid: int):
    """Khoá giữa các tiến trình (web và máy viết dùng chung thư mục dữ liệu)."""
    p = _phieu(uid)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".khoa"), "a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def _doc(uid: int) -> dict | None:
    try:
        return json.loads(_phieu(uid).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _ghi(uid: int, d: dict | None) -> None:
    p = _phieu(uid)
    if d is None:
        p.unlink(missing_ok=True)
        return
    tam = p.with_suffix(f".{os.getpid()}.tam")
    tam.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
    os.replace(tam, p)


def _con_song(d: dict | None) -> bool:
    if not d or d.get("trang_thai") not in ("cho", "viet"):
        return False
    return _now() - d["nhip"] < (MAT_NHIP if d["trang_thai"] == "viet" else CHO_LAU)


def _ky(p: A.Person) -> str:
    return A._chu_ky(p.birth_datetime_local, p.gender, p.timezone)


def _cung_bai(d: dict, p: A.Person) -> bool:
    """Phiếu này viết đúng lá này, theo đúng bảng Tứ Hóa đang xem."""
    n = d["nguoi"]
    return n["person_key"] == p.person_key and d["ky"] == _ky(p) and chuan_phai(n.get("tu_hoa_phai")) == chuan_phai(p.tu_hoa_phai)


def bai_da_co(p: A.Person) -> dict | None:
    return A._cache_load(p.person_key, A._loai_theo_phai(KIND, p.tu_hoa_phai), p.user_id, _ky(p))


def _gui(viec: str, uid: int) -> None:
    """Gửi sang hàng đợi. Tách riêng để test thay được. Việc chỉ mang số phiếu, không mang ngày sinh."""
    from engine.tasks.jobs import phe_menh_sau_run
    phe_menh_sau_run.apply_async(kwargs={"viec": viec, "uid": uid}, task_id=viec, retry=False)


def _dang(d: dict) -> dict:
    return {"status": "processing", "giay": max(0, int(_now() - d["tao"])),
            "message": "Bài đang được viết, thường mất chừng 3 phút, có khi lâu hơn. Có thể đóng trang; mở lại sẽ thấy bài."}


def tinh_trang(p: A.Person) -> dict:
    """Bài của đúng lá số này đang ở đâu: ok (kèm bài) · processing · error · empty. Chỉ đọc, không trừ xu."""
    d = _doc(p.user_id)
    cua_la = bool(d and _cung_bai(d, p))
    if cua_la and _con_song(d):
        return _dang(d)
    loi = None
    if cua_la and d["trang_thai"] in ("cho", "viet", "loi"):
        loi = d.get("loi") or BI_NGAT
    bai = bai_da_co(p)
    if bai:
        return {**bai, "status": "ok", "from_cache": True, **({"luu_y": loi} if loi else {})}
    ra = {"status": "error", "message": loi} if loi else {"status": "empty"}
    # Lựa chọn bảng Tứ Hóa không nhớ qua lần mở trang: phải nói cho khách biết bài đã mua nằm ở bảng nào, kẻo tưởng mất.
    khac = [{"ma": m, "ten": PHAI[m]["ten"]} for m in PHAI if m != chuan_phai(p.tu_hoa_phai) and bai_da_co(replace(p, tu_hoa_phai=m))]
    return {**ra, **({"bai_bang_khac": khac} if khac else {})}


def xep(p: A.Person, *, gia: int, viet_lai: bool = False) -> dict:
    """Ghi phiếu và gửi việc. Đã có phiếu đang chạy thì trả về phiếu ấy, không gửi thêm. Lỗi hàng đợi thì nổi lên, phiếu được gỡ."""
    with _khoa(p.user_id):
        cu = _doc(p.user_id)
        if _con_song(cu):
            if _cung_bai(cu, p):
                return _dang(cu)
            return {"status": "error", "reason": "busy",
                    "message": f"Đang viết bài cho {cu['nguoi']['name']}. Xong bài ấy rồi bấm lại."}
        t = _now()
        d = {"viec": f"doc-sau-{uuid.uuid4()}", "trang_thai": "cho", "tao": t, "nhip": t, "gia": int(gia), "viet_lai": bool(viet_lai),
             "ky": _ky(p), "nguoi": asdict(p)}
        _ghi(p.user_id, d)
    try:
        _gui(d["viec"], p.user_id)
    except Exception:
        with _khoa(p.user_id):
            if (_doc(p.user_id) or {}).get("viec") == d["viec"]:
                _ghi(p.user_id, cu)
        raise
    return _dang(d)


def _doi(uid: int, viec: str, tu: tuple, **moi) -> dict | None:
    """Đổi phiếu nếu nó vẫn là phiếu này và đang ở trạng thái cho phép; không thì None."""
    with _khoa(uid):
        d = _doc(uid)
        if not d or d["viec"] != viec or d["trang_thai"] not in tu:
            return None
        d.update(moi, nhip=_now())
        _ghi(uid, d)
        return d


def chay(viec: str, uid: int) -> dict:
    """Máy viết gọi. Phiếu không còn hiệu lực (đã chạy, đã bị phiếu khác thay) thì bỏ qua: không viết, không trừ xu."""
    d = _doi(uid, viec, ("cho",), trang_thai="viet")
    if d is None:
        return {"status": "skipped"}
    dung = threading.Event()

    def bao_nhip():
        while not dung.wait(NHIP):
            _doi(uid, viec, ("viet",))

    threading.Thread(target=bao_nhip, daemon=True).start()
    try:
        kq = A.TuViAnalyzer(A.Person(**d["nguoi"]), force=d["viet_lai"]).phe_menh_sau()
        loi = None if kq.get("status") == "ok" else (kq.get("message") or "Chưa viết được bài.") + " Chưa trừ xu."
    except Exception as exc:
        logger.warning("bài đọc sâu hỏng, phiếu %s (%s)", viec, type(exc).__name__)
        loi = "Chưa viết được bài. Chưa trừ xu; xin bấm lại sau ít phút."
    finally:
        dung.set()
    if loi:
        _doi(uid, viec, ("viet",), trang_thai="loi", loi=loi)
        return {"status": "error"}
    if _doi(uid, viec, ("viet",)) is None:      # khách đã bấm lại vì tưởng máy ngắt: phiếu sau sẽ tính tiền, phiếu này thôi
        return {"status": "skipped"}
    tru = 0
    if d["gia"] > 0:
        try:
            from engine import xu_wallet
            tru = d["gia"] if xu_wallet.spend(uid, d["gia"], KIND, ref=viec, idempotent=True).get("ok") else 0
        except Exception as exc:       # khách đã có bài; ví hỏng thì ghi nhật ký để đối soát, không giấu bài
            logger.warning("không trừ được xu, phiếu %s (%s)", viec, type(exc).__name__)
    _doi(uid, viec, ("viet",), trang_thai="xong", xu=tru)
    return {"status": "ok", "xu": tru}
