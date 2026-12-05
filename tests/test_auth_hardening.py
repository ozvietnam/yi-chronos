"""Chốt an toàn của ba endpoint công khai: đăng ký, đăng nhập, quên/đặt lại mật khẩu.

Rà 2026-12-04 (soát độc lập trước khi gộp nhánh tối ưu): trên máy chủ thật thư đặt-lại-mật-khẩu
CHƯA TỪNG gửi được (engine/email/resend_client.py import một thư viện không có trong image).
Sửa lỗi đó đồng nghĩa lần đầu trang gửi thư thật cho bất kỳ địa chỉ nào người ngoài đưa vào —
nên các chốt dưới đây phải có TRƯỚC khi bản sửa lên máy chủ:

  * "email" phải là một địa chỉ trơn (không khoảng trắng, không `<>`, không dấu phẩy): chuỗi
    kiểu `lời lừa http://… <nạn_nhân@…>` không đăng ký được và không bao giờ thành người nhận;
  * số lượt đăng ký, số thư đặt lại và số lần đăng nhập sai bị giới hạn theo địa chỉ mạng; số
    thư đặt lại còn có trần chung cho cả trang;
  * đặt lại mật khẩu xong thì mọi mã đặt lại khác của tài khoản đó hết hiệu lực;
  * chuỗi dài bất thường không được ghi nguyên vào nhật ký.

Mọi test chạy trên một DB người dùng tạm; không thư nào được gửi thật (`send_email` bị thay).
"""
from __future__ import annotations

import time
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient
from starlette.requests import Request

import api.auth as auth
from api.main import app
from engine import ratelimit
from engine.email import resend_client

IP_A = {"X-Forwarded-For": "203.0.113.10"}
IP_B = {"X-Forwarded-For": "203.0.113.20"}
PASSWORD = "mat-khau-du-dai-1"


@pytest.fixture()
def env(monkeypatch, users_db):
    """TestClient trên DB người dùng tạm + hộp thư giả (danh sách các thư "đã gửi")."""
    outbox: list[dict] = []

    def fake_send_email(*, to, subject, html, from_email=None):
        outbox.append({"to": to, "subject": subject, "html": html})
        return {"ok": True, "error": None}

    monkeypatch.setattr(resend_client, "send_email", fake_send_email)
    return TestClient(app), outbox


def _add_user(email: str, password: str = PASSWORD) -> int:
    """Chèn thẳng một tài khoản (bỏ qua bước kiểm của /signup) — kể cả "email" kiểu cũ."""
    pw_hash, salt = auth._hash_password(password)
    db = auth._connect()
    try:
        cur = db.execute(
            """INSERT INTO users (email, display_name, password_hash, password_salt,
                                   role, created_at, must_change_password)
               VALUES (?, 'Người Thử', ?, ?, 'user', ?, 0)""",
            (email, pw_hash, salt, int(time.time())),
        )
        db.commit()
        return cur.lastrowid
    finally:
        db.close()


def _scalar(sql: str, params: tuple = ()):
    db = auth._connect()
    try:
        return db.execute(sql, params).fetchone()[0]
    finally:
        db.close()


def _signup(client, email: str, headers=IP_A):
    return client.post(
        "/api/auth/signup",
        json={"email": email, "display_name": "Người Mới", "password": PASSWORD},
        headers=headers,
    )


def _forgot(client, email: str, headers=IP_A):
    return client.post("/api/auth/forgot-password", json={"email": email}, headers=headers)


def _login(client, email: str, password: str = PASSWORD, headers=IP_A):
    return client.post("/api/auth/login", json={"email": email, "password": password}, headers=headers)


# ─── địa chỉ email phải là địa chỉ trơn ─────────────────────────────────────────────────────

NOT_PLAIN_ADDRESSES = [
    "tai khoan bi khoa - xac minh tai http://evil.example/mo-khoa <victim@example.com>",
    '"><img src=x>@evil.example',
    "victim@example.com, attacker@evil.example",
    "victim@example.com;attacker@evil.example",
    "http://evil.example/x?y=@example.com",
    "victim@example.com\r\nbcc: attacker@evil.example",
    "a b@example.com",
    "a@b@example.com",
    "@.",
    "a@b",
    "a@example..com",
    "a@.example.com",
    "tên-có-dấu@example.com",
    "'or'1'='1@example.com",
]


@pytest.mark.parametrize("address", NOT_PLAIN_ADDRESSES)
def test_signup_rejects_anything_that_is_not_a_plain_address(env, address):
    client, _ = env
    r = _signup(client, address)
    assert r.status_code == 400
    assert r.json()["detail"] == "Email không hợp lệ"
    assert _scalar("SELECT COUNT(*) FROM users WHERE role='user'") == 0


@pytest.mark.parametrize(
    "address",
    ["nguoi.dung@example.com", "nguoi.dung+the@example.com", "a_b-c%d@thu.example.co.uk", "ceo@ngantin.vn"],
)
def test_signup_accepts_ordinary_addresses(env, address):
    client, _ = env
    r = _signup(client, address)
    assert r.status_code == 200, r.text
    assert r.json()["user"]["email"] == address


@pytest.mark.parametrize("address", NOT_PLAIN_ADDRESSES)
def test_forgot_password_never_mails_a_non_plain_address_even_if_an_old_account_has_it(env, address):
    """Tài khoản kiểu cũ (tạo trước khi có bước kiểm) vẫn có thể mang "email" bẩn trong DB."""
    client, outbox = env
    stored = address.strip().lower()
    user_id = _add_user(stored)

    r = _forgot(client, address)

    assert r.status_code == 200
    assert r.json()["message"] == auth._FORGOT_PASSWORD_GENERIC_MSG
    assert outbox == []
    assert _scalar("SELECT COUNT(*) FROM password_reset_tokens WHERE user_id=?", (user_id,)) == 0


def test_old_accounts_with_odd_addresses_can_still_log_in(env):
    """Siết bước kiểm ở đăng ký/quên mật khẩu không được khoá người dùng cũ ở cửa đăng nhập."""
    client, _ = env
    _add_user("ten dang nhap cu@noi-bo")
    assert _login(client, "ten dang nhap cu@noi-bo").status_code == 200


# ─── giới hạn theo địa chỉ mạng ─────────────────────────────────────────────────────────────

def test_signup_is_limited_per_network_address(env):
    client, _ = env
    limit, _window = auth._SIGNUP_PER_IP
    for i in range(limit):
        assert _signup(client, f"nguoi{i}@example.com").status_code == 200

    blocked = _signup(client, "nguoi-thu-n@example.com")
    assert blocked.status_code == 429
    assert "đăng ký" in blocked.json()["detail"]
    assert _scalar("SELECT COUNT(*) FROM users WHERE email='nguoi-thu-n@example.com'") == 0
    # Người ở địa chỉ mạng khác không bị vạ lây.
    assert _signup(client, "nguoi-khac@example.com", headers=IP_B).status_code == 200


def test_rejected_signups_do_not_use_up_the_allowance(env):
    """Gõ nhầm email/mật khẩu vài lần không được làm hết lượt đăng ký của chính mình."""
    client, _ = env
    limit, _window = auth._SIGNUP_PER_IP
    for _ in range(limit + 3):
        assert _signup(client, "khong-phai-email").status_code == 400
    assert _signup(client, "nguoi-that@example.com").status_code == 200


def test_forgot_password_is_limited_per_network_address_across_many_accounts(env):
    """Giới hạn 3 thư/giờ theo TỪNG email không chặn được kẻ dùng nhiều tài khoản/biến thể
    `+tag` để dội thư: cần thêm giới hạn theo địa chỉ mạng."""
    client, outbox = env
    limit, _window = auth._FORGOT_PER_IP
    addresses = [f"nan-nhan+{i}@example.com" for i in range(limit + 4)]
    for address in addresses:
        _add_user(address)

    replies = [_forgot(client, address) for address in addresses]

    assert {r.status_code for r in replies} == {200}
    assert {r.json()["message"] for r in replies} == {auth._FORGOT_PASSWORD_GENERIC_MSG}
    assert len(outbox) == limit
    # Địa chỉ mạng khác vẫn dùng được.
    _forgot(client, addresses[-1], headers=IP_B)
    assert len(outbox) == limit + 1


def test_forgot_password_has_a_site_wide_hourly_ceiling(env, monkeypatch):
    client, outbox = env
    monkeypatch.setattr(auth, "_FORGOT_SITE_WIDE", (3, 3600))
    for i in range(5):
        _add_user(f"nguoi{i}@example.com")

    for i in range(5):   # mỗi yêu cầu từ một địa chỉ mạng khác nhau
        r = _forgot(client, f"nguoi{i}@example.com", headers={"X-Forwarded-For": f"198.51.100.{i + 1}"})
        assert r.status_code == 200
        assert r.json()["message"] == auth._FORGOT_PASSWORD_GENERIC_MSG

    assert len(outbox) == 3
    assert _scalar("SELECT COUNT(*) FROM password_reset_tokens") == 3


def test_unknown_addresses_do_not_use_up_the_site_wide_ceiling(env, monkeypatch):
    """Trần chung chỉ đếm thư THẬT SỰ gửi — dò email lạ không làm người thật mất lượt."""
    client, outbox = env
    monkeypatch.setattr(auth, "_FORGOT_SITE_WIDE", (1, 3600))
    _add_user("nguoi-that@example.com")
    for i in range(4):
        _forgot(client, f"khong-co-{i}@example.com", headers={"X-Forwarded-For": f"198.51.100.{i + 1}"})

    _forgot(client, "nguoi-that@example.com", headers=IP_B)

    assert [m["to"] for m in outbox] == ["nguoi-that@example.com"]


def test_wrong_passwords_are_limited_per_network_address(env):
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    limit, _window = auth._LOGIN_FAILS_PER_IP
    for _ in range(limit):
        assert _login(client, "chu-tai-khoan@example.com", password="sai-mat-khau").status_code == 401

    # Hết lượt: kể cả mật khẩu ĐÚNG cũng không được thử tiếp từ địa chỉ mạng này…
    blocked = _login(client, "chu-tai-khoan@example.com")
    assert blocked.status_code == 429
    assert "15 phút" in blocked.json()["detail"]
    # …nhưng chủ tài khoản ở địa chỉ mạng khác vẫn vào bình thường.
    assert _login(client, "chu-tai-khoan@example.com", headers=IP_B).status_code == 200


def test_successful_logins_do_not_use_up_the_allowance(env):
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    limit, _window = auth._LOGIN_FAILS_PER_IP
    for _ in range(limit + 5):
        assert _login(client, "chu-tai-khoan@example.com").status_code == 200


def test_a_spoofed_forwarded_header_does_not_get_a_fresh_allowance(env):
    """Khách tự gửi X-Forwarded-For: chỉ phần tử CUỐI (do proxy của mình ghi) được tin."""
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    limit, _window = auth._LOGIN_FAILS_PER_IP
    for i in range(limit):
        spoofed = {"X-Forwarded-For": f"10.9.8.{i}, 203.0.113.10"}
        assert _login(client, "chu-tai-khoan@example.com", password="sai", headers=spoofed).status_code == 401
    spoofed = {"X-Forwarded-For": "10.9.8.250, 203.0.113.10"}
    assert _login(client, "chu-tai-khoan@example.com", headers=spoofed).status_code == 429


# ─── van an toàn: không phân biệt được khách thì KHÔNG giới hạn theo địa chỉ ────────────────
# Nếu app chỉ nhìn thấy địa chỉ của proxy / mạng nội bộ thì mọi khách chung một ô đếm: 20 lần gõ
# sai của một người sẽ khoá đăng nhập của cả trang. Trong cảnh đó bỏ lớp "theo địa chỉ" (các lớp
# theo email và trần cả trang vẫn chạy) — như hành vi trước khi có các giới hạn này.

def _request(forwarded: str | None, peer: str = "172.18.0.1") -> Request:
    headers = [(b"x-forwarded-for", forwarded.encode())] if forwarded is not None else []
    return Request({"type": "http", "headers": headers, "client": (peer, 40000)})


@pytest.mark.parametrize(
    "forwarded",
    [
        None,                                   # proxy không gửi X-Forwarded-For → chỉ còn địa chỉ của proxy
        "127.0.0.1", "10.0.0.5", "172.16.0.1", "172.31.255.254", "192.168.1.10",
        "100.64.0.9", "100.127.255.254",        # mạng riêng ảo / CGNAT nội bộ
        "169.254.1.1", "0.0.0.0",
        "::1", "::", "fd00::5", "fe80::1",
        "::ffff:10.0.0.5",                      # địa chỉ nội bộ viết dạng IPv6
        "khong-phai-dia-chi", "203.0.113.10:54321", "",
    ],
)
def test_an_address_that_cannot_be_a_visitor_is_never_a_limit_key(forwarded):
    assert auth.rate_limit_ip(_request(forwarded)) is None


@pytest.mark.parametrize(
    "forwarded, key",
    [
        ("203.0.113.10", "203.0.113.10"),
        ("10.9.8.7, 203.0.113.10", "203.0.113.10"),                    # chỉ tin phần tử cuối
        ("8.8.8.8", "8.8.8.8"),
        # sát mép từng dải nội bộ — dải bị nới rộng nhầm sẽ nuốt mất khách thật:
        ("9.255.255.255", "9.255.255.255"), ("11.0.0.0", "11.0.0.0"),
        ("172.15.255.255", "172.15.255.255"), ("172.32.0.0", "172.32.0.0"),
        ("192.167.255.255", "192.167.255.255"), ("192.169.0.0", "192.169.0.0"),
        ("100.63.255.255", "100.63.255.255"), ("100.128.0.0", "100.128.0.0"),
        ("126.255.255.255", "126.255.255.255"), ("128.0.0.0", "128.0.0.0"),
        ("169.253.255.255", "169.253.255.255"), ("169.255.0.0", "169.255.0.0"),
        ("1.0.0.0", "1.0.0.0"),
        ("2001:db8::1", "2001:db8::/64"),                              # IPv6: gom theo /64
        ("2001:0DB8:0000:0000:0000:0000:0000:0001", "2001:db8::/64"),    # cùng một máy, viết kiểu khác → cùng một ô
        ("::ffff:203.0.113.10", "203.0.113.10"),
        ("fbff::1", "fbff::/64"), ("fe00::1", "fe00::/64"), ("fec0::1", "fec0::/64"), ("::2", "::/64"),
    ],
)
def test_a_visitor_address_becomes_the_limit_key(forwarded, key):
    assert auth.rate_limit_ip(_request(forwarded)) == key


def test_ipv6_visitors_share_one_allowance_per_64_block(env):
    """Một khách IPv6 có cả dải /64: đổi địa chỉ trong dải không được ô đếm mới."""
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    limit, _window = auth._LOGIN_FAILS_PER_IP
    for i in range(limit):
        headers = {"X-Forwarded-For": f"2001:db8:1:2::{i + 1:x}"}
        assert _login(client, "chu-tai-khoan@example.com", password="sai", headers=headers).status_code == 401
    assert _login(client, "chu-tai-khoan@example.com",
                  headers={"X-Forwarded-For": "2001:db8:1:2:ffff::9"}).status_code == 429
    # dải /64 khác là khách khác
    assert _login(client, "chu-tai-khoan@example.com",
                  headers={"X-Forwarded-For": "2001:db8:1:3::1"}).status_code == 200


def test_a_stranger_repeating_forgot_password_cannot_keep_the_owner_from_ever_getting_mail(env, monkeypatch):
    """Lượt bị từ chối không được ghi vào ô đếm theo email. Nếu không, người lạ gửi đều 4 lượt mỗi
    giờ là ô luôn đầy: sau giờ đầu không thư nào tới chủ tài khoản nữa (đo được: 3, 0, 0, …)."""
    client, outbox = env
    _add_user("chu@example.com")
    clock = {"t": 1_000_000.0}
    monkeypatch.setattr(ratelimit, "time", SimpleNamespace(time=lambda: clock["t"]))
    sent_per_hour = []
    for _hour in range(4):
        before = len(outbox)
        for _ in range(4):                                     # 15 phút một lượt
            _forgot(client, "chu@example.com", headers=IP_A)
            clock["t"] += 15 * 60
        sent_per_hour.append(len(outbox) - before)
    assert sent_per_hour[0] == auth._FORGOT_PER_EMAIL[0]
    assert all(n >= 1 for n in sent_per_hour[1:]), sent_per_hour


def test_denied_requests_do_not_keep_the_site_wide_ceiling_full(env, monkeypatch):
    client, outbox = env
    monkeypatch.setattr(auth, "_FORGOT_SITE_WIDE", (2, 3600))
    clock = {"t": 2_000_000.0}
    monkeypatch.setattr(ratelimit, "time", SimpleNamespace(time=lambda: clock["t"]))
    for i in range(16):
        _add_user(f"nguoi{i}@example.com")
    sent_per_hour = []
    for hour in range(4):
        before = len(outbox)
        for k in range(4):                                     # mỗi 15 phút một người khác, mạng khác
            n = hour * 4 + k
            _forgot(client, f"nguoi{n}@example.com", headers={"X-Forwarded-For": f"198.51.100.{n + 1}"})
            clock["t"] += 15 * 60
        sent_per_hour.append(len(outbox) - before)
    assert sent_per_hour[0] == 2
    assert all(n >= 1 for n in sent_per_hour[1:]), sent_per_hour


def test_a_direct_visitor_without_any_proxy_is_keyed_by_the_connection_address():
    assert auth.rate_limit_ip(_request(None, peer="203.0.113.9")) == "203.0.113.9"
    assert auth.rate_limit_ip(None) is None


def test_wrong_passwords_seen_from_the_proxy_address_never_lock_everyone_out(env):
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    limit, _window = auth._LOGIN_FAILS_PER_IP
    proxy = {"X-Forwarded-For": "172.18.0.1"}
    for _ in range(limit + 3):
        assert _login(client, "chu-tai-khoan@example.com", password="sai", headers=proxy).status_code == 401
    assert _login(client, "chu-tai-khoan@example.com", headers=proxy).status_code == 200
    assert _login(client, "chu-tai-khoan@example.com", headers={}).status_code == 200      # không có tiêu đề nào


def test_signups_seen_from_the_proxy_address_do_not_share_one_allowance(env):
    client, _ = env
    limit, _window = auth._SIGNUP_PER_IP
    for i in range(limit + 2):
        assert _signup(client, f"nguoi{i}@example.com", headers={}).status_code == 200


def test_forgot_password_seen_from_the_proxy_address_keeps_working_for_real_users(env):
    client, outbox = env
    _add_user("nguoi-that@example.com")
    limit, _window = auth._FORGOT_PER_IP
    proxy = {"X-Forwarded-For": "10.0.0.2"}
    for i in range(limit + 2):
        _forgot(client, f"khong-co-{i}@example.com", headers=proxy)
    _forgot(client, "nguoi-that@example.com", headers=proxy)
    assert [mail["to"] for mail in outbox] == ["nguoi-that@example.com"]


def test_missing_visitor_address_is_reported_once_per_process(monkeypatch, caplog):
    """Dòng cảnh báo là thứ để đọc trong `docker logs` sau deploy — không được lặp theo từng yêu cầu."""
    monkeypatch.setattr(auth, "_warned_no_visitor_address", False)
    with caplog.at_level("WARNING", logger=auth.logger.name):
        auth.rate_limit_ip(_request("172.18.0.1"))
        auth.rate_limit_ip(_request("172.18.0.1"))
        auth.rate_limit_ip(_request("203.0.113.10"))
    warnings = [r.getMessage() for r in caplog.records if "địa chỉ mạng của khách" in r.getMessage()]
    assert len(warnings) == 1 and "172.18.0.1" in warnings[0] and "X-Forwarded-For" in warnings[0]


# ─── nhật ký không phình, ghi đúng địa chỉ mạng của khách ───────────────────────────────────

def test_oversized_email_strings_are_never_written_to_the_audit_log(env):
    client, outbox = env
    huge = "a" * 200_000 + "@example.com"

    assert _forgot(client, huge).status_code == 200
    assert _login(client, huge).status_code == 401

    assert outbox == []
    longest = _scalar("SELECT COALESCE(MAX(LENGTH(target_email)), 0) FROM audit_log")
    assert longest <= auth._MAX_EMAIL_LEN


def test_audit_log_records_the_visitor_address_not_the_proxy(env):
    client, _ = env
    _add_user("chu-tai-khoan@example.com")
    _login(client, "chu-tai-khoan@example.com", headers={"X-Forwarded-For": "10.1.2.3, 203.0.113.77"})
    ip = _scalar("SELECT ip_address FROM audit_log WHERE action='login_ok' ORDER BY rowid DESC LIMIT 1")
    assert ip == "203.0.113.77"


# ─── đặt lại mật khẩu ───────────────────────────────────────────────────────────────────────

def _tokens(user_id: int) -> list[str]:
    db = auth._connect()
    try:
        rows = db.execute(
            "SELECT token FROM password_reset_tokens WHERE user_id=? ORDER BY rowid", (user_id,)
        ).fetchall()
    finally:
        db.close()
    return [r[0] for r in rows]


def test_a_successful_reset_invalidates_every_other_outstanding_code(env):
    client, _ = env
    user_id = _add_user("chu-tai-khoan@example.com")
    _forgot(client, "chu-tai-khoan@example.com")
    _forgot(client, "chu-tai-khoan@example.com")
    first, second = _tokens(user_id)

    ok = client.post("/api/auth/reset-password", json={"token": first, "new_password": "MatKhauMoi-1"})
    assert ok.status_code == 200

    # Mã thứ hai xin TRƯỚC lần đặt lại: phải chết theo, không thì ai đọc được thư cũ vẫn đổi
    # được mật khẩu trong 30 phút sau khi chủ tài khoản đã tự đổi xong.
    stale = client.post("/api/auth/reset-password", json={"token": second, "new_password": "MatKhauKhac-2"})
    assert stale.status_code == 400
    assert _login(client, "chu-tai-khoan@example.com", password="MatKhauMoi-1").status_code == 200


def test_reset_of_one_account_leaves_other_accounts_codes_alone(env):
    client, _ = env
    mine = _add_user("toi@example.com")
    theirs = _add_user("nguoi-khac@example.com")
    _forgot(client, "toi@example.com")
    _forgot(client, "nguoi-khac@example.com")

    client.post("/api/auth/reset-password", json={"token": _tokens(mine)[0], "new_password": "MatKhauMoi-1"})

    r = client.post("/api/auth/reset-password", json={"token": _tokens(theirs)[0], "new_password": "MatKhauMoi-2"})
    assert r.status_code == 200


def test_reset_mail_goes_to_exactly_the_registered_address(env):
    client, outbox = env
    _add_user("chu-tai-khoan@example.com")
    _forgot(client, "  Chu-Tai-Khoan@Example.com ")
    assert [m["to"] for m in outbox] == ["chu-tai-khoan@example.com"]
