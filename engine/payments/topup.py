"""Quản lý đơn nạp xu VietQR: chế độ Demo (mặc định) + đầu chờ SePay / payOS an toàn.

Biến môi trường điều khiển:
- `YI_TOPUP_MODE`: "demo" (mặc định) | "sepay" | "payos" | "tat"
- `YI_ALLOW_PUBLIC_UNLIMITED_DEMO`: "1" nếu muốn cho tài khoản thường bấm demo nhiều lần (mặc định TẮT).
- Khi CEO chuyển sang SePay:
    `YI_TOPUP_MODE=sepay`
    `SEPAY_WEBHOOK_API_KEY=<khóa webhook từ my.sepay.vn>`
    `SEPAY_BANK_CODE=<mã ngân hàng, VD: BIDV | MB | VCB>`
    `SEPAY_ACCOUNT_NO=<số tài khoản nhận>`
    `SEPAY_ACCOUNT_NAME=<tên chủ tài khoản>`
- Khi dùng payOS (chuẩn OZ `cong-thanh-toan.md`):
    `YI_TOPUP_MODE=payos`
    `PAYOS_CHECKSUM_KEY=<checksum key của kênh payOS riêng cho yi-chronos>`

Bất biến tiền bạc:
- Mọi cộng xu đều đi qua `xu_wallet.grant(..., ref=...)` nguyên tử, chống cộng trùng tuyệt đối.
- Sai khóa / sai chữ ký webhook → trả 401 TRƯỚC khi đọc/ghi cơ sở dữ liệu.
- Mã đơn lạ hoặc số tiền lệch → ghi bảng `topup_reconcile`, KHÔNG cộng xu.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
import re
import time
from typing import Optional
from urllib.parse import quote

from sqlalchemy import text

from engine import xu_wallet
from engine.db import session_scope

PACKAGES: list[dict] = [
    {"xu": 20, "vnd": 20_000, "nhan": "Gói Dùng Thử", "ghi_chu": "Đủ mở Vận năm nay (19 xu)"},
    {"xu": 50, "vnd": 50_000, "nhan": "Gói Tiêu Chuẩn", "ghi_chu": "Vận năm nay + nhiều câu hỏi"},
    {"xu": 100, "vnd": 100_000, "nhan": "Gói Trọn Bộ", "ghi_chu": "Đủ mở Sổ Tay 99 xu + PDF"},
    {"xu": 200, "vnd": 200_000, "nhan": "Gói Gia Đình", "ghi_chu": "Xem cho mình và người thân"},
]
_PKG_BY_XU = {p["xu"]: p["vnd"] for p in PACKAGES}
_ORDER_CODE_RE = re.compile(r"\b(YI\d{4,20})\b", re.I)

_DDL_ORDERS = """
CREATE TABLE IF NOT EXISTS topup_orders (
    order_code   TEXT PRIMARY KEY,
    user_id      BIGINT NOT NULL,
    xu_amount    BIGINT NOT NULL,
    amount_vnd   BIGINT NOT NULL,
    mode         TEXT NOT NULL,
    status       TEXT NOT NULL,
    provider_ref TEXT,
    created_at   BIGINT NOT NULL,
    paid_at      BIGINT
)
"""
_DDL_RECONCILE = """
CREATE TABLE IF NOT EXISTS topup_reconcile (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    provider     TEXT NOT NULL,
    order_code   TEXT,
    amount_vnd   BIGINT,
    expected_vnd BIGINT,
    reason       TEXT NOT NULL,
    raw_json     TEXT,
    created_at   BIGINT NOT NULL
)
"""
_DDL_RECONCILE_PG = """
CREATE TABLE IF NOT EXISTS topup_reconcile (
    id           BIGSERIAL PRIMARY KEY,
    provider     TEXT NOT NULL,
    order_code   TEXT,
    amount_vnd   BIGINT,
    expected_vnd BIGINT,
    reason       TEXT NOT NULL,
    raw_json     TEXT,
    created_at   BIGINT NOT NULL
)
"""
_DDL_VAN_NAM = """
CREATE TABLE IF NOT EXISTS van_nam_unlocks (
    user_id     BIGINT NOT NULL,
    person_key  TEXT NOT NULL,
    target_year BIGINT NOT NULL,
    payload_json TEXT NOT NULL,
    created_at  BIGINT NOT NULL,
    PRIMARY KEY (user_id, person_key, target_year)
)
"""


def _ensure(conn) -> None:
    from engine.db import is_postgres
    conn.execute(text(_DDL_ORDERS))
    conn.execute(text(_DDL_RECONCILE_PG if is_postgres() else _DDL_RECONCILE))
    conn.execute(text(_DDL_VAN_NAM))


def get_mode() -> str:
    mode = (os.getenv("YI_TOPUP_MODE") or "demo").strip().lower()
    if mode in ("demo", "sepay", "payos", "tat"):
        return mode
    return "demo"


def public_config() -> dict:
    mode = get_mode()
    return {
        "mode": mode,
        "enabled": mode != "tat",
        "is_demo": mode == "demo",
        "packages": PACKAGES,
        "xu_vnd": xu_wallet.XU_VND,
        "xu_packages": xu_wallet.WEB_PACKAGE_XU,
    }


def _make_order_code(user_id: int) -> str:
    now_ms = int(time.time() * 1000)
    return f"YI{int(user_id)}{now_ms % 100_000_000:08d}"


def _build_qr_payload(order_code: str, amount_vnd: int, mode: str) -> dict:
    if mode == "sepay":
        bank = (os.getenv("SEPAY_BANK_CODE") or "").strip()
        acc = (os.getenv("SEPAY_ACCOUNT_NO") or "").strip()
        name = (os.getenv("SEPAY_ACCOUNT_NAME") or "").strip()
        if bank and acc:
            qr_url = (
                f"https://img.vietqr.io/image/{quote(bank)}-{quote(acc)}-compact2.png"
                f"?amount={amount_vnd}&addInfo={quote(order_code)}"
                + (f"&accountName={quote(name)}" if name else "")
            )
        else:
            qr_url = ""
        return {
            "bank_code": bank,
            "account_no": acc,
            "account_name": name,
            "qr_url": qr_url,
            "transfer_content": order_code,
        }
    return {
        "bank_code": "DÙNG THỬ",
        "account_no": "0000-THU-NGHIEM",
        "account_name": "YI-CHRONOS (Bản dùng thử)",
        "qr_url": "",
        "transfer_content": order_code,
    }


def create_order(user_id: int, xu_amount: int) -> dict:
    mode = get_mode()
    if mode == "tat":
        raise PermissionError("Cổng nạp xu hiện đang tạm tắt.")
    if xu_amount not in _PKG_BY_XU:
        raise ValueError(f"Gói nạp không hợp lệ. Chọn một trong: {sorted(_PKG_BY_XU)}")
    amount_vnd = _PKG_BY_XU[xu_amount]
    order_code = _make_order_code(user_id)
    now = int(time.time())
    with session_scope(service=True) as conn:
        _ensure(conn)
        conn.execute(
            text(
                """INSERT INTO topup_orders (order_code, user_id, xu_amount, amount_vnd, mode, status, created_at)
                   VALUES (:c, :u, :x, :v, :m, 'pending', :t)"""
            ),
            {"c": order_code, "u": int(user_id), "x": int(xu_amount), "v": int(amount_vnd), "m": mode, "t": now},
        )
    return {
        "order_code": order_code,
        "xu_amount": int(xu_amount),
        "amount_vnd": int(amount_vnd),
        "mode": mode,
        "is_demo": mode == "demo",
        "status": "pending",
        "created_at": now,
        **_build_qr_payload(order_code, amount_vnd, mode),
    }


def get_order(order_code: str, user_id: int) -> Optional[dict]:
    with session_scope(service=True) as conn:
        _ensure(conn)
        row = conn.execute(
            text(
                """SELECT order_code, user_id, xu_amount, amount_vnd, mode, status, created_at, paid_at
                   FROM topup_orders WHERE order_code = :c"""
            ),
            {"c": order_code},
        ).fetchone()
    if not row or int(row[1]) != int(user_id):
        return None
    return {
        "order_code": row[0],
        "xu_amount": int(row[2]),
        "amount_vnd": int(row[3]),
        "mode": row[4],
        "is_demo": row[4] == "demo",
        "status": row[5],
        "created_at": int(row[6]),
        "paid_at": int(row[7]) if row[7] else None,
        "balance": xu_wallet.get_balance(user_id),
    }


def _demo_used_count(user_id: int) -> int:
    with session_scope(service=True) as conn:
        xu_wallet._ensure(conn)
        row = conn.execute(
            text("SELECT COUNT(*) FROM xu_ledger WHERE user_id = :u AND reason = 'topup_demo' AND delta > 0"),
            {"u": int(user_id)},
        ).fetchone()
    return int(row[0]) if row else 0


def _grant_in_tx(conn, user_id: int, amount: int, reason: str, ref: str) -> int:
    """Cộng xu idempotent bên trong transaction hiện tại (caller đã gọi `xu_wallet._lock`)."""
    xu_wallet._ensure(conn)
    dup = conn.execute(
        text("SELECT 1 FROM xu_ledger WHERE user_id = :u AND ref = :r AND delta > 0 LIMIT 1"),
        {"u": int(user_id), "r": ref},
    ).fetchone()
    if dup:
        return xu_wallet._read_balance(conn, user_id)
    new_bal = xu_wallet._read_balance(conn, user_id) + int(amount)
    xu_wallet._write(conn, user_id, new_bal)
    xu_wallet._ledger(conn, user_id, int(amount), reason, new_bal, ref)
    return new_bal


def confirm_demo_order(order_code: str, user_id: int, *, is_owner: bool = False) -> dict:
    if get_mode() != "demo":
        raise PermissionError("Xác nhận giả lập chỉ khả dụng ở chế độ Demo.")
    allow_unlimited = is_owner or os.getenv("YI_ALLOW_PUBLIC_UNLIMITED_DEMO") == "1"
    with session_scope(service=True) as conn:
        _ensure(conn)
        xu_wallet._ensure(conn)
        xu_wallet._lock(conn, user_id)
        row = conn.execute(
            text(
                """SELECT order_code, user_id, xu_amount, amount_vnd, mode, status
                   FROM topup_orders WHERE order_code = :c"""
            ),
            {"c": order_code},
        ).fetchone()
        if not row or int(row[1]) != int(user_id):
            raise LookupError("Không tìm thấy đơn nạp.")
        xu_amount = int(row[2])
        if row[5] == "paid":
            return {"ok": True, "order_code": order_code, "status": "paid", "idempotent": True,
                    "xu_amount": xu_amount, "balance": xu_wallet._read_balance(conn, user_id)}
        if not allow_unlimited:
            if xu_amount > 20:
                raise PermissionError(
                    "Bản Demo cho mỗi tài khoản khách dùng thử tối đa gói 20 xu (đủ mở Vận năm nay 19 xu). "
                    "Cổng thanh toán ngân hàng thật đang được kết nối."
                )
            used = conn.execute(
                text("SELECT COUNT(*) FROM xu_ledger WHERE user_id = :u AND reason = 'topup_demo' AND delta > 0"),
                {"u": int(user_id)},
            ).fetchone()
            if (int(used[0]) if used else 0) >= 1:
                raise PermissionError(
                    "Tài khoản của bạn đã nhận 1 lần xu dùng thử Demo. "
                    "Cổng nạp ngân hàng thật sẽ mở ngay khi kết nối SePay/payOS."
                )
        ref_key = f"DEMO:{order_code}"
        new_bal = _grant_in_tx(conn, user_id, xu_amount, "topup_demo", ref_key)
        conn.execute(
            text("UPDATE topup_orders SET status = 'paid', provider_ref = :r, paid_at = :t WHERE order_code = :c"),
            {"r": ref_key, "t": int(time.time()), "c": order_code},
        )
    return {"ok": True, "order_code": order_code, "status": "paid", "idempotent": False,
            "xu_amount": xu_amount, "balance": new_bal}


def _record_reconcile(provider: str, order_code: str | None, amount_vnd: int | None,
                      expected_vnd: int | None, reason: str, raw: dict) -> None:
    with session_scope(service=True) as conn:
        _ensure(conn)
        conn.execute(
            text(
                """INSERT INTO topup_reconcile (provider, order_code, amount_vnd, expected_vnd, reason, raw_json, created_at)
                   VALUES (:p, :c, :a, :e, :r, :raw, :t)"""
            ),
            {
                "p": provider,
                "c": order_code,
                "a": int(amount_vnd) if amount_vnd is not None else None,
                "e": int(expected_vnd) if expected_vnd is not None else None,
                "r": reason,
                "raw": json.dumps(raw, ensure_ascii=False)[:2000],
                "t": int(time.time()),
            },
        )


def settle_provider_payment(
    *,
    provider: str,
    order_code: str | None,
    amount_vnd: int,
    provider_ref: str,
    raw: dict,
) -> dict:
    """Chốt tiền từ webhook đã xác thực chữ ký: sai mã đơn / lệch tiền → đối soát, không cộng xu."""
    if not order_code:
        _record_reconcile(provider, None, amount_vnd, None, "missing_order_code", raw)
        return {"ok": True, "action": "reconcile", "reason": "missing_order_code"}

    code_norm = order_code.upper().strip()
    ref_key = f"{provider.upper()}:{code_norm}"
    with session_scope(service=True) as conn:
        _ensure(conn)
        row = conn.execute(
            text("SELECT user_id, xu_amount, amount_vnd, status FROM topup_orders WHERE order_code = :c"),
            {"c": code_norm},
        ).fetchone()
        if not row:
            conn.execute(
                text(
                    """INSERT INTO topup_reconcile (provider, order_code, amount_vnd, expected_vnd, reason, raw_json, created_at)
                       VALUES (:p, :c, :a, :e, 'unknown_order', :raw, :t)"""
                ),
                {
                    "p": provider, "c": code_norm, "a": int(amount_vnd), "e": None,
                    "raw": json.dumps(raw, ensure_ascii=False)[:2000], "t": int(time.time()),
                },
            )
            return {"ok": True, "action": "reconcile", "reason": "unknown_order"}

        user_id, xu_amount, expected_vnd, status = int(row[0]), int(row[1]), int(row[2]), row[3]
        if status == "paid":
            return {"ok": True, "action": "already_paid", "order_code": code_norm}

        if int(amount_vnd) != expected_vnd:
            conn.execute(
                text("UPDATE topup_orders SET status = 'needs_reconcile' WHERE order_code = :c"),
                {"c": code_norm},
            )
            conn.execute(
                text(
                    """INSERT INTO topup_reconcile (provider, order_code, amount_vnd, expected_vnd, reason, raw_json, created_at)
                       VALUES (:p, :c, :a, :e, 'amount_mismatch', :raw, :t)"""
                ),
                {
                    "p": provider, "c": code_norm, "a": int(amount_vnd), "e": expected_vnd,
                    "raw": json.dumps(raw, ensure_ascii=False)[:2000], "t": int(time.time()),
                },
            )
            return {"ok": True, "action": "reconcile", "reason": "amount_mismatch"}

        xu_wallet._ensure(conn)
        xu_wallet._lock(conn, user_id)
        updated = conn.execute(
            text(
                """UPDATE topup_orders SET status = 'paid', provider_ref = :r, paid_at = :t
                   WHERE order_code = :c AND status != 'paid'"""
            ),
            {"r": provider_ref or ref_key, "t": int(time.time()), "c": code_norm},
        )
        if not updated.rowcount:
            return {"ok": True, "action": "already_paid", "order_code": code_norm}
        new_bal = _grant_in_tx(conn, user_id, xu_amount, f"topup_{provider.lower()}", ref_key)
    return {"ok": True, "action": "credited", "order_code": code_norm, "xu_amount": xu_amount, "balance": new_bal}


def extract_order_code(content: str) -> str | None:
    m = _ORDER_CODE_RE.search(content or "")
    return m.group(1).upper() if m else None


def verify_sepay_apikey(authorization_header: str | None) -> bool:
    expected = (os.getenv("SEPAY_WEBHOOK_API_KEY") or "").strip()
    if not expected or not authorization_header:
        return False
    return hmac.compare_digest(authorization_header.strip(), f"Apikey {expected}")


def compute_payos_signature(data: dict, checksum_key: str) -> str:
    """Chuẩn ký HMAC-SHA256 của payOS: sắp xếp key alphabet, nối `k=v` bằng `&`."""
    parts = []
    for k in sorted(data.keys()):
        v = data[k]
        if v is None:
            s = ""
        elif isinstance(v, (dict, list)):
            s = json.dumps(v, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
        else:
            s = str(v)
        parts.append(f"{k}={s}")
    query = "&".join(parts)
    return hmac.new(checksum_key.encode("utf-8"), query.encode("utf-8"), hashlib.sha256).hexdigest()


def verify_payos_signature(data: dict, signature: str | None) -> bool:
    key = (os.getenv("PAYOS_CHECKSUM_KEY") or "").strip()
    if not key or not signature or not isinstance(data, dict):
        return False
    expected = compute_payos_signature(data, key)
    return hmac.compare_digest(signature.strip().lower(), expected.lower())


def get_van_nam_unlock(user_id: int, person_key: str, target_year: int) -> Optional[dict]:
    with session_scope(service=True) as conn:
        _ensure(conn)
        row = conn.execute(
            text(
                """SELECT payload_json FROM van_nam_unlocks
                   WHERE user_id = :u AND person_key = :p AND target_year = :y"""
            ),
            {"u": int(user_id), "p": person_key, "y": int(target_year)},
        ).fetchone()
    if not row:
        return None
    return json.loads(row[0])


def save_van_nam_unlock(user_id: int, person_key: str, target_year: int, payload: dict) -> None:
    with session_scope(service=True) as conn:
        _ensure(conn)
        exists = conn.execute(
            text(
                """SELECT 1 FROM van_nam_unlocks
                   WHERE user_id = :u AND person_key = :p AND target_year = :y"""
            ),
            {"u": int(user_id), "p": person_key, "y": int(target_year)},
        ).fetchone()
        raw = json.dumps(payload, ensure_ascii=False)
        now = int(time.time())
        if exists:
            conn.execute(
                text(
                    """UPDATE van_nam_unlocks SET payload_json = :j, created_at = :t
                       WHERE user_id = :u AND person_key = :p AND target_year = :y"""
                ),
                {"j": raw, "t": now, "u": int(user_id), "p": person_key, "y": int(target_year)},
            )
        else:
            conn.execute(
                text(
                    """INSERT INTO van_nam_unlocks (user_id, person_key, target_year, payload_json, created_at)
                       VALUES (:u, :p, :y, :j, :t)"""
                ),
                {"u": int(user_id), "p": person_key, "y": int(target_year), "j": raw, "t": now},
            )
