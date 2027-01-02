"""Multi-user authentication module for YI-CHRONOS.

Design:
    - SQLite store at data/yi_users/users.sqlite3
    - Tables: users, sessions
    - Founder seeded on first run (email from YI_CHRONOS_FOUNDER_EMAIL env,
      person_id=_founder)
    - Session token via HTTP cookie 'yi_session'; also accepted as
      X-Session-Token header for API clients.
    - Each user has a default_person_id pointing to a row in
      data/yi_hermes/persons.sqlite3 (anh's existing system).

Public API surface (mount via FastAPI router):
    POST /api/auth/register      register new user (owner only)
    POST /api/auth/login         email + password → session token
    POST /api/auth/logout        clear session
    GET  /api/auth/me            current user info + default profile
    GET  /api/auth/users         list users (owner only)
    POST /api/auth/switch-person change active person_id for current user

Security:
    - bcrypt password hashing (via passlib if available, else hashlib+pbkdf2)
    - Session token = secrets.token_urlsafe(32), 30-day TTL by default.
    - Owner role required for register/users.
    - Founder bootstrap: if users table empty, founder is seeded with a password
      from env var YI_CHRONOS_FOUNDER_PASSWORD. If unset, a 24-char random
      password is generated and written to data/.founder-bootstrap-pwd (chmod
      600). Founder MUST change password after first login.
"""
from __future__ import annotations

import hashlib
import ipaddress
import json
import logging
import math
import os
import re
import secrets
import sqlite3
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel
from sqlalchemy.exc import IntegrityError as _SAIntegrityError

# Dual-driver: SQLite ném sqlite3.IntegrityError; Postgres (qua SQLAlchemy/psycopg)
# ném sqlalchemy.exc.IntegrityError. Handler 409 phải bắt cả hai (P0-2d).
_INTEGRITY_ERRORS = (sqlite3.IntegrityError, _SAIntegrityError)

logger = logging.getLogger(__name__)


# ─── chốt của các endpoint công khai (đăng ký, đăng nhập, quên mật khẩu) ──────────────────────
# Ba endpoint này không cần đăng nhập và đăng ký không xác thực email, nên mọi chuỗi gửi lên đều
# là chữ do người ngoài đặt. Từ 2026-12-04 thư đặt-lại-mật-khẩu gửi được thật (trước đó hỏng
# ngầm ở máy chủ), tức trang sẽ gửi thư tới bất kỳ địa chỉ nào được đưa vào: phải chặn chuỗi
# không phải địa chỉ và chặn dội thư. Xem tests/test_auth_hardening.py.

_MAX_DISPLAY_NAME_LEN = 80
_MAX_EMAIL_LEN = 254   # độ dài tối đa của một địa chỉ email theo chuẩn

# Địa chỉ "trơn": đúng một @, không khoảng trắng, không < > , ; : " ' ( ) hay ký tự điều khiển.
# Hẹp hơn chuẩn RFC một cách CÓ CHỦ Ý — chuỗi kiểu `lời lừa http://… <nạn_nhân@…>` hay
# `a@x.vn, b@y.vn` từng đăng ký được rồi đi thẳng vào trường "to" của thư. Dùng fullmatch (không
# phải `$`, vốn chấp nhận một dấu xuống dòng ở cuối).
_PLAIN_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")

# (số lượt, cửa sổ tính bằng giây)
_SIGNUP_PER_IP = (5, 3600)          # tài khoản mới / giờ / địa chỉ mạng
_FORGOT_PER_EMAIL = (3, 3600)       # thư đặt lại / giờ / một địa chỉ email
_FORGOT_PER_IP = (10, 3600)         # yêu cầu quên-mật-khẩu / giờ / địa chỉ mạng
_FORGOT_SITE_WIDE = (30, 3600)      # trần số thư đặt lại của CẢ TRANG mỗi giờ
_LOGIN_FAILS_PER_IP = (20, 900)     # lần đăng nhập sai / 15 phút / địa chỉ mạng


def _is_plain_email(email: str) -> bool:
    return len(email) <= _MAX_EMAIL_LEN and _PLAIN_EMAIL_RE.fullmatch(email) is not None


def client_ip(request: Optional[Request]) -> str:
    """Địa chỉ mạng của khách ("" nếu không biết), dùng làm khoá giới hạn tần suất và ghi nhật ký.

    Sau Traefik `request.client.host` chỉ là địa chỉ của proxy (mọi khách chung một giá trị), nên
    lấy phần tử CUỐI của X-Forwarded-For: đó là phần do Traefik — chặng duy nhất đi vào — ghi;
    các phần tử đứng trước do khách tự gửi nên không tin. Cắt 64 ký tự (IPv6 dài nhất 45) để
    một tiêu đề dài bất thường không thành khoá bộ đếm dài bất thường.
    """
    if request is None:
        return ""
    forwarded = request.headers.get("x-forwarded-for", "")
    if forwarded:
        last = forwarded.split(",")[-1].strip()
        if last:
            return last[:64]
    return ((request.client.host if request.client else "") or "")[:64]


# Địa chỉ mà khách ngoài Internet không bao giờ mang: mạng nội bộ, máy chủ tự gọi mình, mạng riêng
# ảo. "Địa chỉ khách" rơi vào đây nghĩa là app đang nhìn thấy proxy chứ không phải từng khách.
_NOT_A_VISITOR_NETWORKS = tuple(
    ipaddress.ip_network(network)
    for network in (
        "0.0.0.0/8", "10.0.0.0/8", "100.64.0.0/10", "127.0.0.0/8", "169.254.0.0/16",
        "172.16.0.0/12", "192.168.0.0/16",
        "::/128", "::1/128", "fc00::/7", "fe80::/10",
    )
)
_warned_no_visitor_address = False


def rate_limit_ip(request: Optional[Request]) -> Optional[str]:
    """Địa chỉ dùng làm khoá giới hạn tần suất THEO KHÁCH; None nếu không phân biệt được khách.

    None khi địa chỉ nhìn thấy thuộc mạng nội bộ / proxy, hoặc không đọc được thành địa chỉ. Trong
    cảnh đó mọi khách chung MỘT ô đếm: 20 lần gõ sai mật khẩu của một người sẽ khoá đăng nhập của
    cả trang, 5 lượt đăng ký là hết lượt của mọi người. Thà không giới hạn theo địa chỉ (như trước
    2026-12-04 — các lớp theo email và trần cả trang vẫn chạy) còn hơn khoá nhầm tất cả. Khách
    ngoài Internet không tự biến mình thành địa chỉ nội bộ được: phần tử cuối của
    X-Forwarded-For do Traefik ghi từ kết nối thật.
    """
    global _warned_no_visitor_address
    try:
        address = ipaddress.ip_address(client_ip(request))
    except ValueError:
        address = None
    if address is not None and getattr(address, "ipv4_mapped", None) is not None:
        address = address.ipv4_mapped                      # ::ffff:203.0.113.7 → 203.0.113.7
    if address is None or any(
        address.version == network.version and address in network for network in _NOT_A_VISITOR_NETWORKS
    ):
        if not _warned_no_visitor_address:                 # một lần mỗi tiến trình, không làm đầy log
            _warned_no_visitor_address = True
            logger.warning(
                "auth: không xác định được địa chỉ mạng của khách (thấy %r) — bỏ giới hạn tần suất "
                "theo địa chỉ. Trên máy chủ thật: kiểm X-Forwarded-For từ Traefik.",
                client_ip(request),
            )
        return None
    if address.version == 6:
        # Mỗi khách IPv6 giữ ít nhất cả một dải /64 (2^64 địa chỉ): đếm theo từng /128 thì đổi địa chỉ
        # là có ô đếm mới. Gom theo /64.
        return str(ipaddress.ip_network(f"{address}/64", strict=False))
    return str(address)

# ─── storage paths ────────────────────────────────────────────────────────────
# Auth là một phần TÍCH HỢP của YI-CHRONOS — cho phép nhiều user (gia đình,
# bạn bè, khách hàng tương lai) đăng nhập và có namespace data riêng:
# persons (gia đình/con/vợ/đồng nghiệp), gieo quẻ history, favorites...
# Founder là owner — thấy mọi tab kể cả Cài đặt / Lexicon.
# User thường chỉ thấy các tab xem mệnh (tab dev được ẩn).
def _default_project_root() -> Path:
    env = os.environ.get("YI_PROJECT_ROOT")
    if env:
        return Path(env)
    mac = Path("/Users/ozvietnamdesktop/Desktop/yi")
    if mac.exists():
        return mac
    # Cloud agent / CI: repo root next to api/
    return Path(__file__).resolve().parents[1]


PROJECT_ROOT = _default_project_root()
AUTH_DB = PROJECT_ROOT / "data/yi_users/users.sqlite3"
PERSONS_DB = PROJECT_ROOT / "data/yi_hermes/persons.sqlite3"

# Bootstrap creds for founder (must be changed on first login)
FOUNDER_EMAIL = os.environ.get("YI_CHRONOS_FOUNDER_EMAIL", "founder@yi-chronos.local")
FOUNDER_PERSON_ID = "_founder"
FOUNDER_DISPLAY_NAME = "Anh (Founder)"


def _resolve_founder_bootstrap_password() -> str:
    """Return the password used to seed the founder user on first run.

    Resolution order:
    1. Env var YI_CHRONOS_FOUNDER_PASSWORD (preferred for prod).
    2. data/.founder-bootstrap-pwd file (chmod 600) — auto-generated on
       first call if neither env nor file exist.

    Why: a hardcoded default password in source is discoverable by anyone
    with repo read access, even if the repo is private. Env-driven + a
    random-generated fallback keeps the credential out of git history.
    """
    env_pwd = os.environ.get("YI_CHRONOS_FOUNDER_PASSWORD")
    if env_pwd:
        return env_pwd

    bootstrap_file = AUTH_DB.parent.parent / ".founder-bootstrap-pwd"
    if bootstrap_file.exists():
        return _read_bootstrap_password(bootstrap_file)

    # Nhiều worker gunicorn import module này cùng lúc (preload_app = False). Trước đây mỗi worker
    # tự sinh một mật khẩu rồi ghi đè lên tệp của nhau: tệp giữ mật khẩu của worker ghi SAU CÙNG,
    # còn DB giữ mật khẩu của worker tạo được tài khoản → hai bên lệch nhau, founder không đăng
    # nhập được. Nay: ghi ra tệp tạm riêng (quyền 600 ngay từ đầu) rồi `os.link` vào tên thật —
    # thao tác nguyên tử và CHỈ worker đầu tiên thành công; mọi worker đều đọc lại tệp thật nên
    # cùng dùng một mật khẩu.
    new_pwd = secrets.token_urlsafe(18)  # ~24 chars URL-safe
    bootstrap_file.parent.mkdir(parents=True, exist_ok=True)
    tmp = bootstrap_file.with_name(f"{bootstrap_file.name}.{os.getpid()}.tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as handle:
        handle.write(new_pwd)
    created = False
    try:
        os.link(tmp, bootstrap_file)
        created = True
    except FileExistsError:
        pass                                  # worker khác vừa tạo xong → dùng mật khẩu của nó
    except OSError:
        os.replace(tmp, bootstrap_file)       # hệ tệp không hỗ trợ hard link: ghi như trước
        created = True
    finally:
        tmp.unlink(missing_ok=True)
    if created:
        logger.warning("─" * 60)
        logger.warning("YI-CHRONOS FOUNDER BOOTSTRAP PASSWORD GENERATED")
        logger.warning(f"  stored: {bootstrap_file}")
        logger.warning("  read once + change immediately on first login")
        logger.warning("─" * 60)
    return _read_bootstrap_password(bootstrap_file)


def _read_bootstrap_password(bootstrap_file: Path) -> str:
    """Đọc mật khẩu khởi tạo; tệp rỗng thì DỪNG — không bao giờ tạo tài khoản chủ mật khẩu rỗng."""
    password = bootstrap_file.read_text().strip()
    if not password:
        raise RuntimeError(
            f"{bootstrap_file} rỗng — xoá tệp này (sẽ sinh mật khẩu mới) hoặc đặt YI_CHRONOS_FOUNDER_PASSWORD."
        )
    return password


FOUNDER_DEFAULT_PASSWORD = _resolve_founder_bootstrap_password()

SESSION_TTL_SECONDS = 30 * 24 * 3600  # 30 days
COOKIE_NAME = "yi_session"
_TRUTHY_ENV = {"1", "true", "yes"}
_PROD_ENVS = {"prod", "production"}


def _is_production_env() -> bool:
    for key in ("YI_ENV", "ENV", "ENVIRONMENT", "APP_ENV"):
        if (os.environ.get(key) or "").strip().lower() in _PROD_ENVS:
            return True
    return False


def _is_cookie_secure(request: Request) -> bool:
    """Bật cờ Secure cho cookie phiên khi request HTTPS, qua proxy HTTPS, hoặc môi trường production."""
    for key in ("COOKIE_SECURE", "YI_COOKIE_SECURE"):
        if (os.environ.get(key) or "").strip().lower() in _TRUTHY_ENV:
            return True
    if _is_production_env():
        return True
    if request.url.scheme == "https":
        return True
    xfp_raw = request.headers.get("x-forwarded-proto", "")
    xfp_first = xfp_raw.split(",")[0].strip().lower()
    return xfp_first == "https"


_NO_STORE_HEADERS = {
    "Cache-Control": "private, no-store",
    "Pragma": "no-cache",
}


def _mark_no_store(response: Response) -> None:
    """Chặn trình duyệt và proxy trung gian lưu đệm dữ liệu phiên / thông tin cá nhân."""
    response.headers.update(_NO_STORE_HEADERS)


# ─── DB init ──────────────────────────────────────────────────────────────────

def _connect():
    """Runtime DB connection cho auth/admin — qua engine.db adapter (dual-driver
    SQLite/Postgres, P0-2d). Giữ văn phong sqlite3 (?, fetchone, lastrowid,
    commit, close) nên call-sites KHÔNG đổi. service-mode (auth là server-side,
    tra session theo token trước khi biết user → cần bypass RLS).

    DDL/seed sqlite-specific (PRAGMA/AUTOINCREMENT/FTS) KHÔNG đi qua đây — chúng
    dùng `_sqlite_raw_connect()`.
    """
    AUTH_DB.parent.mkdir(parents=True, exist_ok=True)
    from engine.db import compat_connect
    return compat_connect(service=True)


def _sqlite_raw_connect() -> sqlite3.Connection:
    """Raw sqlite3 trên đúng file engine (dev) — chỉ cho DDL/migration/seed."""
    from engine.db import database_url
    path = database_url().replace("sqlite:///", "", 1)
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(path)


def _init_schema(db: sqlite3.Connection) -> None:
    db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id          INTEGER PRIMARY KEY AUTOINCREMENT,
            email            TEXT UNIQUE NOT NULL,
            display_name     TEXT NOT NULL,
            password_hash    TEXT NOT NULL,
            password_salt    TEXT NOT NULL,
            role             TEXT NOT NULL DEFAULT 'user',  -- 'owner' | 'user'
            default_person_id TEXT,                          -- persons.sqlite3 person_id
            created_at       INTEGER NOT NULL,
            last_login_at    INTEGER,
            must_change_password INTEGER DEFAULT 0,
            is_suspended     INTEGER DEFAULT 0,              -- 0=active, 1=suspended (blocks login, keeps data)
            suspended_at     INTEGER,                         -- timestamp when suspended
            suspend_reason   TEXT                             -- short reason shown to admin
        );

        CREATE TABLE IF NOT EXISTS sessions (
            token         TEXT PRIMARY KEY,
            user_id       INTEGER NOT NULL,
            created_at    INTEGER NOT NULL,
            expires_at    INTEGER NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
        CREATE INDEX IF NOT EXISTS idx_sessions_expires ON sessions(expires_at);

        -- ───────────────────────────────────────────────────────────────────
        -- User-namespaced data — mỗi user có hệ sinh thái riêng
        -- ───────────────────────────────────────────────────────────────────

        -- Persons trong namespace của user (gia đình, con, vợ, đồng nghiệp, người yêu)
        CREATE TABLE IF NOT EXISTS user_persons (
            id                    INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id               INTEGER NOT NULL,
            person_key            TEXT NOT NULL,            -- e.g. 'self', 'wife', 'child_1'
            name                  TEXT NOT NULL,
            relationship          TEXT,                      -- 'self' | 'spouse' | 'child' | 'parent' | 'sibling' | 'colleague' | 'friend' | 'partner' | 'other'
            gender                TEXT,                      -- 'nam' | 'nữ'
            birth_datetime_local  TEXT,                      -- ISO 'YYYY-MM-DDTHH:MM:SS'
            birth_year            INTEGER,
            timezone              TEXT DEFAULT 'Asia/Ho_Chi_Minh',
            birth_place           TEXT,
            notes                 TEXT,
            layers_json           TEXT DEFAULT '{}',
            created_at            INTEGER NOT NULL,
            updated_at            INTEGER,
            UNIQUE(user_id, person_key),
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_user_persons_user ON user_persons(user_id);

        -- Gieo quẻ history — lưu mọi lần user cast (Mai Hoa / Lục Hào / Tử Vi / Bát Tự / etc.)
        CREATE TABLE IF NOT EXISTS user_castings (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            method        TEXT NOT NULL,                     -- 'mai_hoa' | 'luc_hao' | 'tu_vi' | 'bat_tu' | 'ha_lac' | 'lien_hoa' | 'pytago'
            subject_person_key TEXT,                          -- which user_person this cast is for (NULL = anonymous)
            question      TEXT,                              -- câu hỏi đặt cho quẻ
            input_json    TEXT,                              -- đầu vào (birth, hexagram, etc.)
            result_json   TEXT NOT NULL,                     -- kết quả engine trả
            verdict       TEXT,                              -- ngắn gọn — cát/hung/cảnh báo
            tags          TEXT,                              -- comma-separated
            note          TEXT,                              -- user note
            algo_version  TEXT,                              -- version engine khi tính (freshness §5bis)
            created_at    INTEGER NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_user_castings_user ON user_castings(user_id);
        CREATE INDEX IF NOT EXISTS idx_user_castings_method ON user_castings(user_id, method);
        CREATE INDEX IF NOT EXISTS idx_user_castings_created ON user_castings(created_at);

        -- Favorites — ngày tốt, xem tuổi vợ chồng, ...
        CREATE TABLE IF NOT EXISTS user_favorites (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            kind          TEXT NOT NULL,                     -- 'auspicious_day' | 'couple_match' | 'reading' | 'other'
            label         TEXT NOT NULL,
            payload_json  TEXT NOT NULL,
            created_at    INTEGER NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_user_favorites_user ON user_favorites(user_id, kind);

        -- Audit log — login attempts, signups, role changes, deletes (admin trail)
        CREATE TABLE IF NOT EXISTS audit_log (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER,                          -- NULL nếu chưa biết user (login fail)
            actor_user_id INTEGER,                          -- ai thực hiện (admin / self)
            action        TEXT NOT NULL,                    -- 'login_ok' | 'login_fail' | 'signup' | 'logout' | 'change_password' | 'admin_set_role' | 'admin_reset_pwd' | 'admin_delete_user' | 'setup_profile'
            target_email  TEXT,                              -- email liên quan (nếu user_id bị xoá vẫn còn manh mối)
            ip_address    TEXT,
            user_agent    TEXT,
            details_json  TEXT,                              -- payload tuỳ event
            created_at    INTEGER NOT NULL
        );
        CREATE INDEX IF NOT EXISTS idx_audit_user ON audit_log(user_id);
        CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_log(action);
        CREATE INDEX IF NOT EXISTS idx_audit_created ON audit_log(created_at);

        -- ⭐ VIP feature subscriptions — admin grants/revokes per user per feature
        -- Each grant has expiry date (optional) + remaining_uses (optional).
        -- Engine deducts remaining_uses on each successful use.
        CREATE TABLE IF NOT EXISTS user_subscriptions (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            feature_id      TEXT NOT NULL,                -- e.g. 'tu_vi_phe_menh_sau' | 'mai_hoa_premium' | ...
            tier            TEXT NOT NULL DEFAULT 'vip1', -- 'vip1' | 'vip2' | 'vip_lifetime'
            enabled         INTEGER NOT NULL DEFAULT 1,   -- 1=active, 0=paused
            expires_at      INTEGER,                       -- unix timestamp, NULL = no expiry
            remaining_uses  INTEGER,                       -- NULL = unlimited
            total_uses      INTEGER NOT NULL DEFAULT 0,
            granted_by      INTEGER,                       -- admin user_id
            granted_at      INTEGER NOT NULL,
            notes           TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            UNIQUE(user_id, feature_id)
        );
        CREATE INDEX IF NOT EXISTS idx_subs_user ON user_subscriptions(user_id);
        CREATE INDEX IF NOT EXISTS idx_subs_feature ON user_subscriptions(feature_id);

        -- 📚 User publications — registry các bản đã sinh thành (PDF/DOCX/MD)
        -- Tự động register sau mỗi lần gen LLM thành công.
        CREATE TABLE IF NOT EXISTS user_publications (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id         INTEGER NOT NULL,
            person_key      TEXT NOT NULL,                -- 'self' | 'wife' | 'child_1' | ...
            pub_type        TEXT NOT NULL,                -- 'phe_menh_sau' | 'cdk_12_cung' | 'cdk_dai_han' | 'cdk_luu_nien' | 'cdk_tong_doan' | 'master'
            title           TEXT NOT NULL,
            file_dir        TEXT NOT NULL,                -- 'data/user_publications/u1/self/phe_menh_sau_v4'
            formats         TEXT NOT NULL DEFAULT '{}',   -- JSON {"pdf": "...", "docx": "...", "md": "...", "json": "..."}
            total_chars     INTEGER DEFAULT 0,
            cost_usd        REAL DEFAULT 0,
            provider        TEXT,                          -- 'deepseek' | 'minimax' | ...
            model           TEXT,                          -- 'v4_pro' | ...
            version         TEXT,                          -- 'v4_q4_enriched' | ...
            generated_at    INTEGER NOT NULL,
            status          TEXT NOT NULL DEFAULT 'active',-- 'active' | 'archived'
            notes           TEXT,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE,
            UNIQUE(user_id, person_key, pub_type)
        );
        CREATE INDEX IF NOT EXISTS idx_pub_user ON user_publications(user_id);
        CREATE INDEX IF NOT EXISTS idx_pub_user_person ON user_publications(user_id, person_key);

        -- 🔗 Publication shares — token-based public share link
        CREATE TABLE IF NOT EXISTS publication_shares (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            publication_id  INTEGER NOT NULL,
            token           TEXT UNIQUE NOT NULL,         -- random 32-char
            created_by      INTEGER NOT NULL,             -- user_id của owner
            created_at      INTEGER NOT NULL,
            expires_at      INTEGER,                       -- NULL = không hết hạn
            access_count    INTEGER NOT NULL DEFAULT 0,
            max_accesses    INTEGER,                       -- NULL = unlimited views
            note            TEXT,                          -- e.g. "Chia sẻ cho vợ"
            FOREIGN KEY(publication_id) REFERENCES user_publications(id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_share_token ON publication_shares(token);

        -- 🔑 Password reset tokens — "quên mật khẩu" gửi qua email.
        -- 1 token = 1 lần dùng (used=1 sau khi đổi mật khẩu thành công), TTL ngắn
        -- (RESET_TOKEN_TTL_SECONDS). KHÔNG lưu mật khẩu mới ở đây — chỉ là vé vào cửa.
        CREATE TABLE IF NOT EXISTS password_reset_tokens (
            token           TEXT PRIMARY KEY,
            user_id         INTEGER NOT NULL,
            created_at      INTEGER NOT NULL,
            expires_at      INTEGER NOT NULL,
            used            INTEGER NOT NULL DEFAULT 0,
            used_at         INTEGER,
            FOREIGN KEY(user_id) REFERENCES users(user_id) ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS idx_reset_token_user ON password_reset_tokens(user_id);
    """)
    db.commit()


def _record_audit(
    action: str,
    *,
    user_id: Optional[int] = None,
    actor_user_id: Optional[int] = None,
    target_email: Optional[str] = None,
    request: Optional[Request] = None,
    details: Optional[dict] = None,
) -> None:
    """Insert an audit_log row. Silently swallows errors — auditing must never break a request."""
    try:
        ip = client_ip(request)
        ua = ""
        if request is not None:
            ua = (request.headers.get("user-agent") or "")[:200]
        if target_email is not None:
            # Endpoint công khai ghi nguyên chuỗi người ngoài gửi: không để một chuỗi 200 KB vào DB.
            target_email = target_email[:_MAX_EMAIL_LEN]
        import json as _json
        db = _connect()
        try:
            db.execute("""
                INSERT INTO audit_log (user_id, actor_user_id, action, target_email,
                                       ip_address, user_agent, details_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user_id, actor_user_id, action, target_email,
                ip, ua,
                _json.dumps(details, ensure_ascii=False) if details else None,
                int(time.time()),
            ))
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.warning("audit log failed for action=%s: %s", action, type(e).__name__)


def _hash_password(password: str, salt: Optional[str] = None) -> tuple[str, str]:
    """PBKDF2-SHA256 with 200k iterations. Returns (hash_hex, salt_hex)."""
    if salt is None:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200_000,
    )
    return dk.hex(), salt


def _verify_password(password: str, stored_hash: str, stored_salt: str) -> bool:
    """Constant-time comparison."""
    candidate_hash, _ = _hash_password(password, stored_salt)
    return secrets.compare_digest(candidate_hash, stored_hash)


def _seed_founder(db: sqlite3.Connection) -> None:
    """Create founder user on first run if users table is empty."""
    n = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if n > 0:
        return
    pw_hash, salt = _hash_password(FOUNDER_DEFAULT_PASSWORD)
    # `ON CONFLICT DO NOTHING` (SQLite ≥ 3.24 và Postgres đều hiểu): nhiều worker cùng khởi động trên
    # DB mới tinh đều đếm thấy bảng trống rồi cùng ghi. Trước đây worker thua nhận IntegrityError
    # (trùng email) ngay lúc import → gunicorn báo "Worker failed to boot" và tắt cả master.
    cur = db.execute("""
        INSERT INTO users (email, display_name, password_hash, password_salt,
                           role, default_person_id, created_at, must_change_password)
        VALUES (?, ?, ?, ?, 'owner', ?, ?, 1)
        ON CONFLICT DO NOTHING
    """, (
        FOUNDER_EMAIL, FOUNDER_DISPLAY_NAME, pw_hash, salt,
        FOUNDER_PERSON_ID, int(time.time()),
    ))
    db.commit()
    if getattr(cur, "rowcount", 1) == 0:
        return        # worker khác vừa tạo founder giữa lúc mình đếm và lúc mình ghi
    logger.info(
        f"  🌱 Seeded founder user: email={FOUNDER_EMAIL!r}, "
        f"default password=<bootstrap>. user MUST change on first login."
    )


def _migrate_v2_suspend_columns(db: sqlite3.Connection) -> None:
    """Add is_suspended/suspended_at/suspend_reason to users if missing (idempotent)."""
    cols = {r[1] for r in db.execute("PRAGMA table_info(users)").fetchall()}
    if "is_suspended" not in cols:
        db.execute("ALTER TABLE users ADD COLUMN is_suspended INTEGER DEFAULT 0")
    if "suspended_at" not in cols:
        db.execute("ALTER TABLE users ADD COLUMN suspended_at INTEGER")
    if "suspend_reason" not in cols:
        db.execute("ALTER TABLE users ADD COLUMN suspend_reason TEXT")
    db.commit()


def _migrate_casting_algo_version_column(db: sqlite3.Connection) -> None:
    """Add user_castings.algo_version to pre-existing DBs (idempotent)."""
    cols = {r[1] for r in db.execute("PRAGMA table_info(user_castings)").fetchall()}
    if cols and "algo_version" not in cols:
        db.execute("ALTER TABLE user_castings ADD COLUMN algo_version TEXT")
        db.commit()


def _migrate_user_persons_layers_column(db: sqlite3.Connection) -> None:
    """Add user_persons.layers_json to pre-existing DBs (idempotent, preserves old rows)."""
    cols = {r[1] for r in db.execute("PRAGMA table_info(user_persons)").fetchall()}
    if cols and "layers_json" not in cols:
        db.execute("ALTER TABLE user_persons ADD COLUMN layers_json TEXT DEFAULT '{}'")
        db.commit()


def _ensure_initialized() -> None:
    """Driver-aware: SQLite → tạo schema + migrate + seed founder trên file engine.
    Postgres → apply_schema (db/postgres/schema.sql, idempotent) + seed founder."""
    from engine.db import apply_schema, get_engine, is_postgres
    if is_postgres():
        with get_engine().begin() as conn:
            apply_schema(conn)
        db = _connect()           # adapter (service-mode) — seed nếu users rỗng
        try:
            _seed_founder(db)
        finally:
            db.close()
        return
    db = _sqlite_raw_connect()
    try:
        _init_schema(db)
        _migrate_v2_suspend_columns(db)
        _migrate_casting_algo_version_column(db)
        _migrate_user_persons_layers_column(db)
        _seed_founder(db)
    finally:
        db.close()


_ensure_initialized()


# ─── persons.sqlite3 helper ──────────────────────────────────────────────────

def _load_person(person_id: str) -> Optional[dict]:
    """Look up a person from persons.sqlite3. Returns dict or None."""
    if not PERSONS_DB.exists():
        return None
    db = sqlite3.connect(PERSONS_DB)
    try:
        # persons table columns: person_id, name (not 'full_name'), gender,
        # birth_datetime_local, timezone, day_pillar_convention, etc.
        row = db.execute("""
            SELECT person_id, name, gender, birth_datetime_local, timezone,
                   day_pillar_convention, relationship_to_founder
            FROM persons WHERE person_id = ?
        """, (person_id,)).fetchone()
        if not row:
            return None
        return {
            "person_id": row[0],
            "name": row[1],
            "gender": row[2],
            "birth_datetime_local": row[3],
            "timezone": row[4],
            "day_pillar_convention": row[5],
            "relationship_to_founder": row[6],
        }
    except Exception as e:
        logger.warning("_load_person error: %s", type(e).__name__)
        return None
    finally:
        db.close()


# ─── session helpers ─────────────────────────────────────────────────────────

def _create_session(user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    db = _connect()
    try:
        db.execute(
            "INSERT INTO sessions (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (token, user_id, now, now + SESSION_TTL_SECONDS),
        )
        db.execute(
            "UPDATE users SET last_login_at = ? WHERE user_id = ?",
            (now, user_id),
        )
        db.commit()
    finally:
        db.close()
    return token


def _resolve_session(token: str) -> Optional[dict]:
    """Return user dict if token is valid, else None."""
    if not token:
        return None
    now = int(time.time())
    db = _connect()
    try:
        row = db.execute("""
            SELECT u.user_id, u.email, u.display_name, u.role, u.default_person_id,
                   u.created_at, u.last_login_at, u.must_change_password, s.expires_at
            FROM sessions s
            JOIN users u ON u.user_id = s.user_id
            WHERE s.token = ? AND s.expires_at > ?
        """, (token, now)).fetchone()
        if not row:
            return None
        return {
            "user_id": row[0], "email": row[1], "display_name": row[2],
            "role": row[3], "default_person_id": row[4],
            "created_at": row[5], "last_login_at": row[6],
            "must_change_password": bool(row[7]),
            "session_expires_at": row[8],
        }
    finally:
        db.close()


def get_current_user(request: Request) -> Optional[dict]:
    """Extract user from cookie or X-Session-Token header."""
    token = request.cookies.get(COOKIE_NAME) or request.headers.get("X-Session-Token")
    if not token:
        return None
    return _resolve_session(token)


def require_user(request: Request) -> dict:
    """Raise 401 if not authenticated."""
    user = get_current_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


def require_owner(request: Request) -> dict:
    """Raise 403 if not owner."""
    user = require_user(request)
    if user["role"] != "owner":
        raise HTTPException(status_code=403, detail="Owner role required")
    return user


# ─── pydantic models ─────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: str
    password: str


class RegisterRequest(BaseModel):
    email: str
    display_name: str
    password: str
    default_person_id: Optional[str] = None


class SignupRequest(BaseModel):
    """Public self-signup — no owner required, no email verification."""
    email: str
    display_name: str
    password: str


class SetupProfileRequest(BaseModel):
    """Onboarding — first-time profile setup for a freshly registered user."""
    name: Optional[str] = None        # default = user.display_name
    gender: str                        # 'nam' | 'nữ'
    birth_datetime_local: str          # ISO 'YYYY-MM-DDTHH:MM:SS'
    timezone: str = "Asia/Ho_Chi_Minh"
    birth_place: Optional[str] = None


class ChangePasswordRequest(BaseModel):
    current_password: str
    new_password: str


class ForgotPasswordRequest(BaseModel):
    email: str


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str


class SwitchPersonRequest(BaseModel):
    person_id: str


# ─── router ──────────────────────────────────────────────────────────────────

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login")
def login(req: LoginRequest, request: Request, response: Response) -> dict:
    from engine import ratelimit

    email = req.email.lower().strip()
    # Chống dò mật khẩu: sau N lần sai trong cửa sổ, địa chỉ mạng đó không được thử tiếp (kể cả
    # với mật khẩu đúng) cho tới khi cửa sổ trôi qua. Chỉ lần SAI mới bị đếm; khoá theo địa chỉ
    # mạng chứ không theo tài khoản, để người ngoài không khoá được tài khoản của người khác.
    fail_limit, fail_window = _LOGIN_FAILS_PER_IP
    visitor_ip = rate_limit_ip(request)
    fail_key = f"login_fail_ip:{visitor_ip}" if visitor_ip else None   # None: không phân biệt được khách
    if fail_key and ratelimit.remaining(fail_key, fail_limit, fail_window) <= 0:
        raise HTTPException(
            status_code=429,
            detail="Đăng nhập sai quá nhiều lần từ địa chỉ mạng này. Vui lòng thử lại sau 15 phút.",
        )

    row = None
    if len(email) <= _MAX_EMAIL_LEN:   # dài hơn một địa chỉ email thì chắc chắn không có trong DB
        db = _connect()
        try:
            row = db.execute("""
                SELECT user_id, password_hash, password_salt, role,
                       default_person_id, display_name, must_change_password,
                       COALESCE(is_suspended, 0), suspend_reason
                FROM users WHERE email = ?
            """, (email,)).fetchone()
        finally:
            db.close()
    if not row or not _verify_password(req.password, row[1], row[2]):
        if fail_key:
            ratelimit.allow(fail_key, limit=fail_limit, window_sec=fail_window)   # ghi một lần sai
        _record_audit("login_fail", target_email=email, request=request)
        # Avoid timing leak on missing email
        raise HTTPException(status_code=401, detail="Email hoặc mật khẩu không đúng")
    if row[7]:  # is_suspended
        _record_audit("login_blocked_suspended", user_id=row[0], target_email=email, request=request)
        reason = row[8] or "Tài khoản đã bị tạm khoá"
        raise HTTPException(status_code=403, detail=f"Tài khoản tạm khoá: {reason}")

    # Update last_login_at
    db = _connect()
    try:
        db.execute("UPDATE users SET last_login_at = ? WHERE user_id = ?", (int(time.time()), row[0]))
        db.commit()
    finally:
        db.close()

    token = _create_session(row[0])
    response.set_cookie(
        COOKIE_NAME, token,
        httponly=True, samesite="lax", secure=_is_cookie_secure(request),
        max_age=SESSION_TTL_SECONDS, path="/",
    )
    _mark_no_store(response)
    _record_audit("login_ok", user_id=row[0], target_email=email, request=request)
    person = _load_person(row[4]) if row[4] else None
    return {
        "status": "ok",
        "user": {
            "user_id": row[0], "email": req.email, "display_name": row[5],
            "role": row[3], "default_person_id": row[4],
            "must_change_password": bool(row[6]),
        },
        "person": person,
        "session_token": token,
    }


@router.post("/logout")
def logout(request: Request, response: Response) -> dict:
    token = request.cookies.get(COOKIE_NAME) or request.headers.get("X-Session-Token")
    user = get_current_user(request)
    if token:
        db = _connect()
        try:
            db.execute("DELETE FROM sessions WHERE token = ?", (token,))
            db.commit()
        finally:
            db.close()
    if user:
        _record_audit("logout", user_id=user["user_id"], target_email=user["email"], request=request)
    _mark_no_store(response)
    response.delete_cookie(
        COOKIE_NAME, path="/",
        httponly=True, samesite="lax", secure=_is_cookie_secure(request),
    )
    return {"status": "ok"}


def _load_user_self_person(user_id: int) -> Optional[dict]:
    """Load the user_persons row where person_key='self' for this user."""
    db = _connect()
    try:
        row = db.execute("""
            SELECT person_key, name, gender, birth_datetime_local, timezone,
                   birth_year, birth_place, notes, relationship, layers_json
            FROM user_persons
            WHERE user_id = ? AND person_key = 'self'
            LIMIT 1
        """, (user_id,)).fetchone()
    finally:
        db.close()
    if not row:
        return None
    return {
        "person_id": row[0],            # 'self'
        "name": row[1],
        "gender": row[2],
        "birth_datetime_local": row[3],
        "timezone": row[4] or "Asia/Ho_Chi_Minh",
        "birth_year": row[5],
        "birth_place": row[6],
        "notes": row[7],
        "relationship_to_founder": row[8] or "self",
        "layers": _parse_layers_json(row[9]),
    }


@router.get("/me")
def me(request: Request, response: Response) -> dict:
    _mark_no_store(response)
    user = get_current_user(request)
    if not user:
        # Guests get NO default person — previously we returned the founder
        # profile as a single-user convenience, but that leaked anh's birth
        # data (DOB, time, place, notes) to every visitor of kinhdich.online.
        # Frontend panels handle person=null by prompting "đăng nhập / nhập
        # ngày sinh".
        return {
            "status": "guest",
            "user": None,
            "person": None,
        }
    # Priority order for resolving the logged-in user's active person:
    #   1. user.default_person_id (legacy founder profile pointer)
    #   2. user_persons row with person_key='self' (new multi-user pattern)
    #   3. None → frontend will prompt onboarding modal
    person = None
    if user["default_person_id"]:
        person = _load_person(user["default_person_id"])
    if not person:
        person = _load_user_self_person(user["user_id"])
    return {
        "status": "ok",
        "user": {
            "user_id": user["user_id"], "email": user["email"],
            "display_name": user["display_name"], "role": user["role"],
            "default_person_id": user["default_person_id"],
            "must_change_password": user["must_change_password"],
            "session_expires_at": user["session_expires_at"],
        },
        "person": person,
        "needs_profile_setup": person is None,
    }


def _dep_require_user(request: Request) -> dict:
    return require_user(request)


def _dep_require_owner(request: Request) -> dict:
    return require_owner(request)


@router.post("/register", dependencies=[Depends(_dep_require_owner)])
def register(req: RegisterRequest, request: Request, response: Response) -> dict:
    owner = require_owner(request)
    _mark_no_store(response)
    # Luôn tạo tài khoản mới ở vai trò 'user' (gỡ role khỏi RegisterRequest để chặn leo quyền).
    # Việc nâng quyền 'owner' nếu cần phải đi qua PATCH /api/admin/users/{id} có nhật ký kiểm toán.
    assigned_role = "user"

    pw_hash, salt = _hash_password(req.password)
    db = _connect()
    try:
        try:
            cur = db.execute("""
                INSERT INTO users (email, display_name, password_hash, password_salt,
                                   role, default_person_id, created_at, must_change_password)
                VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            """, (
                req.email.lower().strip(), req.display_name,
                pw_hash, salt, assigned_role, req.default_person_id,
                int(time.time()),
            ))
            db.commit()
            new_id = cur.lastrowid
        except _INTEGRITY_ERRORS:
            raise HTTPException(status_code=409, detail="Email đã tồn tại")
    finally:
        db.close()

    return {
        "status": "ok",
        "user": {
            "user_id": new_id, "email": req.email,
            "display_name": req.display_name, "role": assigned_role,
            "default_person_id": req.default_person_id,
        },
        "created_by": owner["email"],
    }


@router.post("/signup")
def signup(req: SignupRequest, request: Request, response: Response) -> dict:
    """Public self-signup — bất kỳ ai cũng đăng ký được, không cần xác thực email.
    Role luôn = "user". Auto-login ngay sau khi tạo (trả session_token + set cookie)."""
    # Basic validation
    email = (req.email or "").strip().lower()
    name = (req.display_name or "").strip()
    pw = req.password or ""
    # Chặn trên: endpoint công khai, không xác thực email — trước 2026-12-04 nhận cả tên dài
    # 200 KB và "email" là một câu chữ bất kỳ có dấu @ (xem _PLAIN_EMAIL_RE).
    if not _is_plain_email(email):
        raise HTTPException(status_code=400, detail="Email không hợp lệ")
    if len(name) < 2:
        raise HTTPException(status_code=400, detail="Tên hiển thị tối thiểu 2 ký tự")
    if len(name) > _MAX_DISPLAY_NAME_LEN:
        raise HTTPException(
            status_code=400, detail=f"Tên hiển thị tối đa {_MAX_DISPLAY_NAME_LEN} ký tự"
        )
    if len(pw) < 6:
        raise HTTPException(status_code=400, detail="Mật khẩu tối thiểu 6 ký tự")

    # Giới hạn theo địa chỉ mạng, đếm SAU bước kiểm dữ liệu: gõ nhầm vài lần không làm hết lượt.
    # Không có chốt này thì một máy tạo được vô hạn tài khoản mang địa chỉ của người khác (mỗi
    # tài khoản là 3 thư đặt-lại/giờ gửi tới nạn nhân).
    from engine import ratelimit
    signup_limit, signup_window = _SIGNUP_PER_IP
    visitor_ip = rate_limit_ip(request)
    if visitor_ip and not ratelimit.allow(
        f"signup_ip:{visitor_ip}", limit=signup_limit, window_sec=signup_window
    ):
        raise HTTPException(
            status_code=429,
            detail="Quá nhiều lượt đăng ký từ địa chỉ mạng này. Vui lòng thử lại sau một giờ.",
        )

    pw_hash, salt = _hash_password(pw)
    db = _connect()
    try:
        try:
            cur = db.execute("""
                INSERT INTO users (email, display_name, password_hash, password_salt,
                                   role, default_person_id, created_at, must_change_password)
                VALUES (?, ?, ?, ?, 'user', NULL, ?, 0)
            """, (email, name, pw_hash, salt, int(time.time())))
            db.commit()
            new_id = cur.lastrowid
        except _INTEGRITY_ERRORS:
            raise HTTPException(status_code=409, detail="Email đã được đăng ký rồi. Vui lòng đăng nhập.")
    finally:
        db.close()

    # Auto-login
    token = _create_session(new_id)
    response.set_cookie(
        COOKIE_NAME, token,
        httponly=True, samesite="lax", secure=_is_cookie_secure(request),
        max_age=SESSION_TTL_SECONDS, path="/",
    )
    _mark_no_store(response)
    _record_audit("signup", user_id=new_id, target_email=email, request=request)
    return {
        "status": "ok",
        "user": {
            "user_id": new_id, "email": email, "display_name": name,
            "role": "user", "default_person_id": None,
            "must_change_password": False,
        },
        "person": None,
        "session_token": token,
    }


@router.post("/setup-profile", dependencies=[Depends(_dep_require_user)])
def setup_profile(req: SetupProfileRequest, request: Request) -> dict:
    """Onboarding 1-shot: tạo (hoặc update) row 'self' trong user_persons cho
    user đang đăng nhập. Sau này login lại không phải nhập lại birth_datetime.
    """
    user = require_user(request)
    import unicodedata
    gender_norm = unicodedata.normalize("NFC", str(req.gender or "")).strip().lower()
    if gender_norm not in ("nam", "nữ"):
        raise HTTPException(400, "gender phải là 'nam' hoặc 'nữ'")
    req = req.model_copy(update={"gender": gender_norm})
    if not req.birth_datetime_local or len(req.birth_datetime_local) < 10:
        raise HTTPException(400, "birth_datetime_local required (ISO format)")

    name = (req.name or user["display_name"] or "Bạn").strip()
    try:
        birth_year = int(req.birth_datetime_local[:4])
    except Exception:
        birth_year = None
    now = int(time.time())

    db = _connect()
    try:
        # Upsert: nếu đã có 'self' thì update, ngược lại insert
        existing = db.execute(
            "SELECT id FROM user_persons WHERE user_id=? AND person_key='self'",
            (user["user_id"],),
        ).fetchone()
        if existing:
            db.execute("""
                UPDATE user_persons
                SET name=?, gender=?, birth_datetime_local=?, birth_year=?,
                    timezone=?, birth_place=?, updated_at=?
                WHERE id=?
            """, (
                name, req.gender, req.birth_datetime_local, birth_year,
                req.timezone, req.birth_place, now, existing[0],
            ))
            person_row_id = existing[0]
        else:
            cur = db.execute("""
                INSERT INTO user_persons
                    (user_id, person_key, name, relationship, gender,
                     birth_datetime_local, birth_year, timezone, birth_place,
                     created_at, updated_at)
                VALUES (?, 'self', ?, 'self', ?, ?, ?, ?, ?, ?, ?)
            """, (
                user["user_id"], name, req.gender,
                req.birth_datetime_local, birth_year, req.timezone,
                req.birth_place, now, now,
            ))
            person_row_id = cur.lastrowid
        db.commit()
    finally:
        db.close()

    person = _load_user_self_person(user["user_id"])
    _record_audit("setup_profile", user_id=user["user_id"], target_email=user["email"],
                  request=request, details={"birth": req.birth_datetime_local, "gender": req.gender})

    # Tính sẵn cách cục ở nền (mã tính, không hỏi máy viết). Đại vận, năm, tháng từng chạy theo ở đây: 29 lượt hỏi máy cho mỗi người
    # đăng ký, mà không màn hình nào đọc; nay tính ngay lúc trang quản trị xuất bản PDF (ADR-0028).
    auto_job_id = None
    try:
        from engine.tu_vi.analyzer import TuViAnalyzer, Person
        import threading
        analyzer_person = Person(
            person_key="self",
            name=name,
            birth_datetime_local=req.birth_datetime_local,
            gender=req.gender,
            timezone=req.timezone,
            user_id=user["user_id"],   # scope cache per-user
        )

        def _bg_runall():
            try:
                analyzer = TuViAnalyzer(analyzer_person)
                analyzer.discover_cach_cuc()
                logger.info(f"auto-pipeline done for user_id={user['user_id']}")
            except Exception as e:
                logger.warning("auto-pipeline failed for user_id=%s: %s", user["user_id"], type(e).__name__)

        thread = threading.Thread(target=_bg_runall, daemon=True)
        thread.start()
        auto_job_id = f"setup_{user['user_id']}_{int(time.time())}"
    except Exception as e:
        logger.warning("failed to start auto-pipeline: %s", type(e).__name__)

    return {
        "status": "ok",
        "person": person,
        "person_row_id": person_row_id,
        "auto_pipeline_started": auto_job_id is not None,
        "auto_pipeline_job_id": auto_job_id,
    }


@router.get("/users")
def list_users(request: Request, response: Response) -> dict:
    require_owner(request)
    _mark_no_store(response)
    db = _connect()
    try:
        rows = db.execute("""
            SELECT user_id, email, display_name, role, default_person_id,
                   created_at, last_login_at, must_change_password
            FROM users ORDER BY user_id
        """).fetchall()
    finally:
        db.close()
    users = [
        {
            "user_id": r[0], "email": r[1], "display_name": r[2], "role": r[3],
            "default_person_id": r[4], "created_at": r[5],
            "last_login_at": r[6], "must_change_password": bool(r[7]),
        }
        for r in rows
    ]
    return {"status": "ok", "users": users, "count": len(users)}


@router.post("/change-password", dependencies=[Depends(_dep_require_user)])
def change_password(req: ChangePasswordRequest, request: Request) -> dict:
    user = require_user(request)
    if len(req.new_password) < 8:
        raise HTTPException(status_code=400, detail="Mật khẩu mới phải ≥ 8 ký tự")
    db = _connect()
    try:
        row = db.execute(
            "SELECT password_hash, password_salt FROM users WHERE user_id = ?",
            (user["user_id"],),
        ).fetchone()
        if not row or not _verify_password(req.current_password, row[0], row[1]):
            raise HTTPException(status_code=401, detail="Mật khẩu hiện tại không đúng")
        new_hash, new_salt = _hash_password(req.new_password)
        db.execute(
            "UPDATE users SET password_hash=?, password_salt=?, must_change_password=0 WHERE user_id=?",
            (new_hash, new_salt, user["user_id"]),
        )
        db.commit()
    finally:
        db.close()
    _record_audit("change_password", user_id=user["user_id"], target_email=user["email"], request=request)
    return {"status": "ok", "message": "Mật khẩu đã được cập nhật"}


RESET_TOKEN_TTL_SECONDS = 30 * 60  # 30 phút — đủ ngắn để giảm rủi ro nếu email bị chặn/đọc trộm

# Thông điệp CỐ ĐỊNH trả về dù email có tồn tại hay không — tránh lộ danh sách
# email đã đăng ký qua cách "response khác nhau tuỳ email tìm thấy hay không"
# (user enumeration). Đây là lỗ hổng kinh điển của tính năng forgot-password.
_FORGOT_PASSWORD_GENERIC_MSG = (
    "Nếu email này đã đăng ký, một liên kết đặt lại mật khẩu vừa được gửi tới. "
    "Kiểm tra hộp thư (và mục spam) trong vài phút."
)


@router.post("/forgot-password")
def forgot_password(req: ForgotPasswordRequest, request: Request) -> dict:
    """Quên mật khẩu — gửi link reset qua email (Resend). KHÔNG bao giờ tiết lộ
    qua response liệu email có tồn tại trong hệ thống hay không (chống dò email)."""
    from engine import ratelimit

    email = (req.email or "").lower().strip()
    generic = {"status": "ok", "message": _FORGOT_PASSWORD_GENERIC_MSG}

    # Ba lớp giới hạn; lớp nào chặn cũng trả ĐÚNG thông điệp chung (không lộ có bị chặn hay không).
    # (1) Theo địa chỉ mạng — đếm mọi yêu cầu. Lớp (2) theo từng email không chặn được kẻ dùng
    #     nhiều tài khoản / biến thể `+tag` cùng trỏ về một nạn nhân. Bị chặn ở đây thì im lặng,
    #     không ghi nhật ký: nhật ký không được phình theo số yêu cầu của kẻ dội.
    ip_limit, ip_window = _FORGOT_PER_IP
    visitor_ip = rate_limit_ip(request)
    if visitor_ip and not ratelimit.allow(
        f"forgot_password_ip:{visitor_ip}", limit=ip_limit, window_sec=ip_window
    ):
        return generic

    # Chuỗi không phải địa chỉ trơn không bao giờ thành người nhận — kể cả khi một tài khoản tạo
    # trước khi có bước kiểm ở /signup đang mang đúng chuỗi đó. Không tra DB.
    if not _is_plain_email(email):
        _record_audit("forgot_password_invalid_email", target_email=email, request=request)
        return generic

    # (2) Theo email: người dò đổi địa chỉ mạng dễ, nhưng phải cố định email mục tiêu.
    email_limit, email_window = _FORGOT_PER_EMAIL
    # remaining() trước: lượt bị TỪ CHỐI không được ghi vào ô đếm, nếu không người lạ gửi vài lượt
    # mỗi giờ là giữ ô đầy mãi và chủ tài khoản không bao giờ nhận được thư.
    email_key = f"forgot_password:{email}"
    if ratelimit.remaining(email_key, email_limit, email_window) <= 0 or not ratelimit.allow(
        email_key, limit=email_limit, window_sec=email_window
    ):
        _record_audit("forgot_password_rate_limited", target_email=email, request=request)
        return generic

    db = _connect()
    try:
        row = db.execute(
            "SELECT user_id, display_name, COALESCE(is_suspended, 0) FROM users WHERE email = ?",
            (email,),
        ).fetchone()
    finally:
        db.close()

    if row and not row[2]:  # tồn tại + chưa bị suspend
        user_id, display_name = row[0], row[1]
        # (3) Trần chung của cả trang, chỉ đếm thư THẬT SỰ sắp gửi: kẻ đổi địa chỉ mạng liên tục
        #     cũng không bắt trang gửi quá số này mỗi giờ (hạn mức Resend và uy tín tên miền gửi).
        site_limit, site_window = _FORGOT_SITE_WIDE
        if ratelimit.remaining("forgot_password_site", site_limit, site_window) <= 0 or not ratelimit.allow(
            "forgot_password_site", limit=site_limit, window_sec=site_window
        ):
            logger.warning("forgot-password: chạm trần %s thư/giờ của cả trang — không gửi", site_limit)
            _record_audit("forgot_password_site_ceiling", user_id=user_id, target_email=email, request=request)
            return generic
        token = secrets.token_urlsafe(32)
        now = int(time.time())
        db = _connect()
        try:
            db.execute(
                "INSERT INTO password_reset_tokens (token, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
                (token, user_id, now, now + RESET_TOKEN_TTL_SECONDS),
            )
            db.commit()
        finally:
            db.close()

        from engine.email.resend_client import send_password_reset_email
        result = send_password_reset_email(to_email=email, display_name=display_name, token=token)
        _record_audit(
            "forgot_password_request", user_id=user_id, target_email=email, request=request,
            details={"email_sent": result["ok"]},
        )
        if not result["ok"]:
            logger.warning(f"forgot-password: gửi email thất bại cho user_id={user_id}: {result['error']}")
    else:
        # Email không tồn tại (hoặc bị suspend) — vẫn audit log để phát hiện dò quét,
        # nhưng KHÔNG gửi email, KHÔNG tạo token.
        _record_audit("forgot_password_unknown_email", target_email=email, request=request)

    return generic


@router.post("/reset-password")
def reset_password(req: ResetPasswordRequest, request: Request) -> dict:
    """Đặt mật khẩu mới bằng token nhận qua email. Token dùng 1 lần, hết hạn sau
    30 phút. Sau khi đổi, XOÁ TOÀN BỘ session hiện tại của user (đăng xuất mọi
    nơi) — phòng trường hợp máy/session cũ đã bị lộ cùng lúc với mật khẩu."""
    if len(req.new_password) < 8:
        raise HTTPException(status_code=400, detail="Mật khẩu mới phải ≥ 8 ký tự")

    now = int(time.time())
    db = _connect()
    try:
        row = db.execute("""
            SELECT user_id, expires_at, used FROM password_reset_tokens WHERE token = ?
        """, (req.token,)).fetchone()
    finally:
        db.close()

    if not row or row[2] or row[1] < now:
        _record_audit("reset_password_invalid_token", request=request)
        raise HTTPException(status_code=400, detail="Liên kết không hợp lệ hoặc đã hết hạn")

    user_id = row[0]
    new_hash, new_salt = _hash_password(req.new_password)
    db = _connect()
    try:
        db.execute(
            "UPDATE users SET password_hash=?, password_salt=?, must_change_password=0 WHERE user_id=?",
            (new_hash, new_salt, user_id),
        )
        # Huỷ MỌI mã đặt lại còn hạn của tài khoản, không riêng mã vừa dùng: mã xin trước đó (nằm
        # trong một thư cũ, thư bị chuyển tiếp…) không được còn đổi được mật khẩu sau lúc này.
        db.execute(
            "UPDATE password_reset_tokens SET used=1, used_at=? WHERE user_id=? AND used=0",
            (now, user_id),
        )
        db.execute("DELETE FROM sessions WHERE user_id=?", (user_id,))
        db.commit()
    finally:
        db.close()

    _record_audit("reset_password_ok", user_id=user_id, request=request)
    return {"status": "ok", "message": "Mật khẩu đã được đặt lại. Vui lòng đăng nhập lại."}


@router.post("/switch-person", dependencies=[Depends(_dep_require_owner)])
def switch_person(req: SwitchPersonRequest, request: Request) -> dict:
    """Đổi person đang xem sang một người trong founder-network — OWNER ONLY.

    Trước đây require_user → user thường có thể set default_person_id='_founder' và
    NHẬN VỀ luôn data người đó (xem lá số + ngày sinh của anh). Gate owner-only.
    """
    user = require_owner(request)
    person = _load_person(req.person_id)
    if not person:
        raise HTTPException(status_code=404, detail=f"Person not found: {req.person_id}")
    db = _connect()
    try:
        db.execute(
            "UPDATE users SET default_person_id=? WHERE user_id=?",
            (req.person_id, user["user_id"]),
        )
        db.commit()
    finally:
        db.close()
    return {"status": "ok", "person": person}


@router.get("/persons")
def list_persons(request: Request, response: Response) -> dict:
    """List all persons from persons.sqlite3 (founder-network switcher) — OWNER ONLY.

    persons.sqlite3 là mạng lưới riêng của anh (self + vợ/con/đồng nghiệp) kèm ngày sinh.
    Trước đây chỉ require_user → MỌI user đăng nhập (kể cả mới) thấy hết network + DOB của anh
    (privacy leak). Gate owner-only. User thường dùng /api/auth/my/persons (user_persons riêng).
    """
    require_owner(request)
    _mark_no_store(response)
    if not PERSONS_DB.exists():
        return {"status": "ok", "persons": []}
    db = sqlite3.connect(PERSONS_DB)
    try:
        rows = db.execute("""
            SELECT person_id, name, gender, birth_datetime_local, timezone,
                   relationship_to_founder
            FROM persons ORDER BY person_id
        """).fetchall()
    finally:
        db.close()
    return {
        "status": "ok",
        "persons": [
            {
                "person_id": r[0], "name": r[1], "gender": r[2],
                "birth_datetime_local": r[3], "timezone": r[4],
                "relationship_to_founder": r[5],
            }
            for r in rows
        ],
    }


# ─── User-namespaced data: persons / castings / favorites ────────────────────

PERSON_RELATIONSHIPS = {
    "self", "spouse", "child", "parent", "sibling",
    "colleague", "friend", "partner", "other",
}

# ─── 9-layer Soulmate Profile (decisions/0061) ──────────────────────────────
SOULMATE_LAYERS = frozenset({
    "identity_birth",
    "full_name",
    "location",
    "career",
    "dilemma",
    "calibration",
    "circle",
    "body_mirror",
    "journal",
})
_LAYER8_SCHEMA = "nt-layer8-v1"
_LAYER8_ALLOWED_KEYS = frozenset({
    "schema",
    "sleep_band",
    "energy_level",
    "mirror_present",
    "battery_status",
    "battery_pct",
    "updated_at",
    "history",
})
_LAYER8_SLEEP_VALUES = frozenset({"", "lt6", "h6_7", "gte7"})
_LAYER8_ENERGY_VALUES = frozenset({"", "low", "mid", "high"})
_LAYER8_STATUS_VALUES = frozenset({
    "chua_ghi",
    "hao_pin_lech_nhip",
    "can_hoi_suc",
    "can_nhac",
    "nap_day",
})
_LAYER8_MAX_HISTORY = 12
_LAYER8_MAX_SOLAR_TERM_LEN = 40
_LAYER8_HISTORY_PCT_KEYS = frozenset({
    "an_duong_bright_pct",
    "gaze_calm_pct",
    "muscle_relax_pct",
    "smile_warmth_pct",
    "battery_pct",
    "eye_shen_dinh_quang_pct",
    "eye_shen_thanh_minh_pct",
})
_LAYER8_HISTORY_ALLOWED_KEYS = frozenset({
    "date",
    "solar_term",
    "avatar_element",
    "input_mode",
}) | _LAYER8_HISTORY_PCT_KEYS
_LAYER8_AVATAR_ELEMENT_VALUES = frozenset({"", "kim", "moc", "thuy", "hoa", "tho"})
_LAYER8_INPUT_MODE_VALUES = frozenset({"", "single_image_static", "multi_frame_dynamic"})
_LAYER8_DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
_DANGEROUS_LAYER_KEYS = frozenset({"__proto__", "constructor", "prototype"})
_MAX_LAYER_JSON_BYTES = 4096
_MAX_LAYER_STR_LEN = 240
_MAX_JOURNAL_NOTE_LEN = 500
_MAX_LAYER_NEST_DEPTH = 2
_CAS_MAX_RETRIES = 5
_LAYER_ISO_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]{5,24}Z?)?$")
_FORBIDDEN_MEDIA_RE = re.compile(
    r"data:image|data:audio|base64|embedding|landmark|faceprint|voiceprint|minutiae",
    re.IGNORECASE,
)


def _layer_error(status_code: int, detail: str) -> HTTPException:
    return HTTPException(status_code=status_code, detail=detail, headers=_NO_STORE_HEADERS)


def _is_valid_iso_timestamp(value: str) -> bool:
    if len(value) > 40 or not _LAYER_ISO_TS_RE.fullmatch(value):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _strip_dangerous_keys(obj):
    if isinstance(obj, dict):
        return {
            k: _strip_dangerous_keys(v)
            for k, v in obj.items()
            if isinstance(k, str) and k not in _DANGEROUS_LAYER_KEYS
        }
    if isinstance(obj, list):
        return [_strip_dangerous_keys(v) for v in obj]
    return obj


def _parse_layers_json(raw: Optional[str]) -> dict:
    """Parse user_persons.layers_json safely; always returns a dict without dangerous keys."""
    if raw is None or raw == "":
        return {}
    if isinstance(raw, dict):
        parsed = raw
    elif isinstance(raw, str):
        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError):
            return {}
    else:
        return {}
    if not isinstance(parsed, dict):
        return {}
    return _strip_dangerous_keys(parsed)


def _layer_json_bytes(obj: object) -> int:
    try:
        return len(json.dumps(obj, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode("utf-8"))
    except (TypeError, ValueError):
        raise _layer_error(400, "Dữ liệu tầng không hợp lệ")


def _validate_layer_key(raw_key: object, *, block_media: bool = False) -> str:
    if not isinstance(raw_key, str):
        raise _layer_error(400, "Khóa dữ liệu phải là chuỗi")
    if "\x00" in raw_key:
        raise _layer_error(400, "Khóa dữ liệu chứa ký tự không hợp lệ")
    if not raw_key or raw_key != raw_key.strip():
        raise _layer_error(400, "Khóa dữ liệu không được rỗng hoặc có khoảng trắng đầu/cuối")
    k_norm = unicodedata.normalize("NFC", raw_key)
    if k_norm != k_norm.strip() or raw_key in _DANGEROUS_LAYER_KEYS or k_norm in _DANGEROUS_LAYER_KEYS:
        raise _layer_error(400, "Khóa dữ liệu không hợp lệ")
    if block_media and _FORBIDDEN_MEDIA_RE.search(k_norm):
        raise _layer_error(400, "Tầng 8 không nhận trường ảnh, âm thanh hoặc sinh trắc")
    return k_norm


def _scan_layer_value(
    value: object, *, depth: int, block_media: bool, max_str_len: int = _MAX_LAYER_STR_LEN,
    allow_journal_note: bool = False,
):
    """Validate structure/keys/depth/NUL and normalize NFC + truncate strings."""
    if value is None or isinstance(value, (bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise _layer_error(400, "Giá trị số không hợp lệ")
        return value
    if isinstance(value, str):
        if "\x00" in value:
            raise _layer_error(400, "Chuỗi chứa ký tự NUL không hợp lệ")
        if block_media and _FORBIDDEN_MEDIA_RE.search(value):
            raise _layer_error(400, "Tầng 8 không nhận ảnh, âm thanh hoặc dữ liệu sinh trắc")
        return unicodedata.normalize("NFC", value)[:max_str_len]
    if isinstance(value, list):
        if depth > _MAX_LAYER_NEST_DEPTH:
            raise _layer_error(400, "Cấu trúc dữ liệu lồng quá 2 cấp")
        return [_scan_layer_value(item, depth=depth + 1, block_media=block_media) for item in value]
    if isinstance(value, dict):
        if depth > _MAX_LAYER_NEST_DEPTH:
            raise _layer_error(400, "Cấu trúc dữ liệu lồng quá 2 cấp")
        cleaned: dict = {}
        for k, v in value.items():
            k_norm = _validate_layer_key(k, block_media=block_media)
            field_max = _MAX_JOURNAL_NOTE_LEN if (allow_journal_note and depth == 1 and k_norm == "note") else _MAX_LAYER_STR_LEN
            cleaned[k_norm] = _scan_layer_value(
                v, depth=depth + 1, block_media=block_media, max_str_len=field_max,
            )
        return cleaned
    raise _layer_error(400, "Kiểu dữ liệu tầng không hợp lệ")


def _validate_layer8_history_item(item: object) -> dict:
    """Validate one non-identifying body_mirror.history snapshot (11 allowed keys)."""
    if not isinstance(item, dict):
        raise _layer_error(400, "Mỗi mốc history Tầng 8 phải là object JSON")
    normalized: dict = {}
    for k, v in item.items():
        k_norm = _validate_layer_key(k, block_media=True)
        if k_norm not in _LAYER8_HISTORY_ALLOWED_KEYS:
            raise _layer_error(400, f"Tầng 8 history không cho phép trường {k_norm!r}")
        if isinstance(v, str):
            if "\x00" in v:
                raise _layer_error(400, "Chuỗi chứa ký tự NUL không hợp lệ")
            if _FORBIDDEN_MEDIA_RE.search(v):
                raise _layer_error(400, "Tầng 8 không nhận ảnh, âm thanh hoặc dữ liệu sinh trắc")
        normalized[k_norm] = v

    clean_item: dict = {}
    if "date" in normalized:
        val = normalized["date"]
        if not isinstance(val, str):
            raise _layer_error(400, "history.date không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val)
        if len(val_norm) != 10 or not _LAYER8_DATE_RE.fullmatch(val_norm):
            raise _layer_error(400, "history.date phải theo định dạng YYYY-MM-DD")
        try:
            datetime.strptime(val_norm, "%Y-%m-%d")
        except ValueError:
            raise _layer_error(400, "history.date không phải ngày hợp lệ")
        clean_item["date"] = val_norm

    if "solar_term" in normalized:
        val = normalized["solar_term"]
        if not isinstance(val, str):
            raise _layer_error(400, "history.solar_term không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip()
        if len(val_norm) > _LAYER8_MAX_SOLAR_TERM_LEN:
            raise _layer_error(400, "history.solar_term vượt quá 40 ký tự")
        clean_item["solar_term"] = val_norm

    for pct_key in _LAYER8_HISTORY_PCT_KEYS:
        if pct_key in normalized:
            val = normalized[pct_key]
            if val is None:
                clean_item[pct_key] = None
            elif (
                isinstance(val, bool)
                or not isinstance(val, (int, float))
                or (isinstance(val, float) and not math.isfinite(val))
            ):
                raise _layer_error(400, f"history.{pct_key} không hợp lệ")
            elif val < 0 or val > 100:
                raise _layer_error(400, f"history.{pct_key} phải nằm trong khoảng 0..100")
            else:
                clean_item[pct_key] = round(val)

    if "avatar_element" in normalized:
        val = normalized["avatar_element"]
        if not isinstance(val, str):
            raise _layer_error(400, "history.avatar_element không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip().lower()
        if val_norm not in _LAYER8_AVATAR_ELEMENT_VALUES:
            raise _layer_error(400, "history.avatar_element không hợp lệ")
        clean_item["avatar_element"] = val_norm

    if "input_mode" in normalized:
        val = normalized["input_mode"]
        if not isinstance(val, str):
            raise _layer_error(400, "history.input_mode không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip().lower()
        if val_norm not in _LAYER8_INPUT_MODE_VALUES:
            raise _layer_error(400, "history.input_mode không hợp lệ")
        clean_item["input_mode"] = val_norm

    if not any(v not in (None, "") for v in clean_item.values()):
        raise _layer_error(400, "Mỗi mốc history Tầng 8 cần ít nhất một trường dữ liệu hợp lệ")
    return clean_item


def _validate_layer8_body_mirror(data: dict) -> dict:
    """Enforce nt-layer8-v1 strictly: 7 core fields + optional history (<= 12), 0 media/biometrics."""
    normalized: dict = {}
    for k, v in data.items():
        k_norm = _validate_layer_key(k, block_media=True)
        if k_norm not in _LAYER8_ALLOWED_KEYS:
            raise _layer_error(400, f"Tầng 8 không cho phép trường {k_norm!r}")
        if isinstance(v, str):
            if "\x00" in v:
                raise _layer_error(400, "Chuỗi chứa ký tự NUL không hợp lệ")
            if _FORBIDDEN_MEDIA_RE.search(v):
                raise _layer_error(400, "Tầng 8 không nhận ảnh, âm thanh hoặc dữ liệu sinh trắc")
        normalized[k_norm] = v

    clean: dict = {}
    schema = normalized.get("schema")
    if schema is None:
        clean["schema"] = _LAYER8_SCHEMA
    elif isinstance(schema, str) and unicodedata.normalize("NFC", schema).strip() == _LAYER8_SCHEMA:
        clean["schema"] = _LAYER8_SCHEMA
    else:
        raise _layer_error(400, "schema Tầng 8 phải là 'nt-layer8-v1'")

    if "sleep_band" in normalized:
        val = normalized["sleep_band"]
        if not isinstance(val, str):
            raise _layer_error(400, "sleep_band không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip()
        if val_norm not in _LAYER8_SLEEP_VALUES:
            raise _layer_error(400, "sleep_band không hợp lệ")
        clean["sleep_band"] = val_norm

    if "energy_level" in normalized:
        val = normalized["energy_level"]
        if not isinstance(val, str):
            raise _layer_error(400, "energy_level không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip()
        if val_norm not in _LAYER8_ENERGY_VALUES:
            raise _layer_error(400, "energy_level không hợp lệ")
        clean["energy_level"] = val_norm

    if "mirror_present" in normalized:
        val = normalized["mirror_present"]
        if not isinstance(val, bool):
            raise _layer_error(400, "mirror_present phải là boolean")
        clean["mirror_present"] = val

    if "battery_status" in normalized:
        val = normalized["battery_status"]
        if not isinstance(val, str):
            raise _layer_error(400, "battery_status không hợp lệ")
        val_norm = unicodedata.normalize("NFC", val).strip()
        if val_norm not in _LAYER8_STATUS_VALUES:
            raise _layer_error(400, "battery_status không hợp lệ")
        clean["battery_status"] = val_norm

    if "battery_pct" in normalized:
        val = normalized["battery_pct"]
        if val is None:
            clean["battery_pct"] = None
        elif (
            isinstance(val, bool)
            or not isinstance(val, (int, float))
            or (isinstance(val, float) and not math.isfinite(val))
        ):
            raise _layer_error(400, "battery_pct không hợp lệ")
        elif val < 0 or val > 100:
            raise _layer_error(400, "battery_pct phải nằm trong khoảng 0..100")
        else:
            clean["battery_pct"] = round(val)

    if "updated_at" in normalized:
        val = normalized["updated_at"]
        if val is None:
            clean["updated_at"] = None
        elif not isinstance(val, str):
            raise _layer_error(400, "updated_at không hợp lệ")
        else:
            val_norm = unicodedata.normalize("NFC", val).strip()
            if val_norm and not _is_valid_iso_timestamp(val_norm):
                raise _layer_error(400, "updated_at không đúng định dạng thời gian")
            clean["updated_at"] = val_norm

    if "history" in normalized:
        val = normalized["history"]
        if not isinstance(val, list):
            raise _layer_error(400, "history Tầng 8 phải là mảng JSON")
        if len(val) > _LAYER8_MAX_HISTORY:
            raise _layer_error(400, f"history Tầng 8 tối đa {_LAYER8_MAX_HISTORY} mốc")
        clean["history"] = [_validate_layer8_history_item(item) for item in val]

    if not any(k != "schema" and clean[k] not in (None, "", []) for k in clean):
        raise _layer_error(400, "Tầng 8 cần ít nhất một trường dữ liệu hợp lệ")

    return clean


def _validate_and_clean_layer_payload(layer: str, data: dict) -> tuple[str, dict]:
    if not isinstance(layer, str) or "\x00" in layer:
        raise _layer_error(400, "layer không hợp lệ (chỉ chấp nhận 9 tầng chuẩn)")
    layer_norm = unicodedata.normalize("NFC", layer).strip()
    if layer_norm not in SOULMATE_LAYERS:
        raise _layer_error(400, "layer không hợp lệ (chỉ chấp nhận 9 tầng chuẩn)")
    if not isinstance(data, dict):
        raise _layer_error(400, "data phải là object JSON")
    if _layer_json_bytes(data) > _MAX_LAYER_JSON_BYTES:
        raise _layer_error(413, "Dữ liệu tầng vượt quá giới hạn 4096 byte")
    if layer_norm == "body_mirror":
        clean = _validate_layer8_body_mirror(data)
    else:
        clean = _scan_layer_value(
            data, depth=1, block_media=False, allow_journal_note=(layer_norm == "journal"),
        )
    if _layer_json_bytes(clean) > _MAX_LAYER_JSON_BYTES:
        raise _layer_error(413, "Dữ liệu tầng vượt quá giới hạn 4096 byte")
    return layer_norm, clean


class UserPersonCreate(BaseModel):
    person_key: str  # e.g. 'self', 'wife', 'child_an'
    name: str
    relationship: str = "other"
    gender: Optional[str] = None
    birth_datetime_local: Optional[str] = None
    birth_year: Optional[int] = None
    timezone: str = "Asia/Ho_Chi_Minh"
    birth_place: Optional[str] = None
    notes: Optional[str] = None


class UserPersonUpdate(BaseModel):
    name: Optional[str] = None
    relationship: Optional[str] = None
    gender: Optional[str] = None
    birth_datetime_local: Optional[str] = None
    birth_year: Optional[int] = None
    timezone: Optional[str] = None
    birth_place: Optional[str] = None
    notes: Optional[str] = None


class UserPersonLayerUpdate(BaseModel):
    layer: str
    data: dict


class CastingSave(BaseModel):
    method: str       # 'mai_hoa', 'luc_hao', 'tu_vi', 'bat_tu', etc.
    subject_person_key: Optional[str] = None
    question: Optional[str] = None
    input_json: Optional[dict] = None
    result_json: dict
    verdict: Optional[str] = None
    tags: Optional[str] = None
    note: Optional[str] = None


class FavoriteSave(BaseModel):
    kind: str          # 'auspicious_day' | 'couple_match' | 'reading' | 'other'
    label: str
    payload_json: dict


@router.get("/my/persons")
def list_my_persons(request: Request, response: Response) -> dict:
    """List user's own persons (gia đình, đồng nghiệp, etc.)."""
    user = require_user(request)
    _mark_no_store(response)
    db = _connect()
    try:
        rows = db.execute("""
            SELECT id, person_key, name, relationship, gender,
                   birth_datetime_local, birth_year, timezone, birth_place,
                   notes, layers_json, created_at, updated_at
            FROM user_persons WHERE user_id = ?
            ORDER BY (relationship='self') DESC, created_at
        """, (user["user_id"],)).fetchall()
    finally:
        db.close()
    cols = ["id", "person_key", "name", "relationship", "gender",
            "birth_datetime_local", "birth_year", "timezone", "birth_place",
            "notes", "created_at", "updated_at"]
    persons = []
    for r in rows:
        item = dict(zip(cols, (*r[:10], r[11], r[12])))
        item["layers"] = _parse_layers_json(r[10])
        persons.append(item)
    return {"status": "ok", "persons": persons}


@router.post("/my/persons", dependencies=[Depends(_dep_require_user)])
def add_my_person(req: UserPersonCreate, request: Request) -> dict:
    user = require_user(request)
    if req.relationship not in PERSON_RELATIONSHIPS:
        raise HTTPException(400, f"relationship must be one of {PERSON_RELATIONSHIPS}")
    now = int(time.time())
    db = _connect()
    try:
        try:
            cur = db.execute("""
                INSERT INTO user_persons
                    (user_id, person_key, name, relationship, gender,
                     birth_datetime_local, birth_year, timezone, birth_place,
                     notes, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                user["user_id"], req.person_key, req.name, req.relationship,
                req.gender, req.birth_datetime_local, req.birth_year,
                req.timezone, req.birth_place, req.notes, now, now,
            ))
            db.commit()
            new_id = cur.lastrowid
        except _INTEGRITY_ERRORS:
            raise HTTPException(409, f"person_key {req.person_key!r} already exists")
    finally:
        db.close()
    return {"status": "ok", "id": new_id}


@router.patch("/my/persons/{person_id}", dependencies=[Depends(_dep_require_user)])
def update_my_person(person_id: int, req: UserPersonUpdate, request: Request) -> dict:
    user = require_user(request)
    fields = {k: v for k, v in req.model_dump(exclude_unset=True).items() if v is not None}
    if not fields:
        return {"status": "ok", "updated": 0}
    if "relationship" in fields and fields["relationship"] not in PERSON_RELATIONSHIPS:
        raise HTTPException(400, f"relationship invalid")
    fields["updated_at"] = int(time.time())
    sets = ", ".join(f"{k}=?" for k in fields)
    params = list(fields.values()) + [person_id, user["user_id"]]
    db = _connect()
    try:
        cur = db.execute(
            f"UPDATE user_persons SET {sets} WHERE id=? AND user_id=?", params,
        )
        db.commit()
        if cur.rowcount == 0:
            raise HTTPException(404, "person not found or not owned")
    finally:
        db.close()
    return {"status": "ok", "updated": cur.rowcount}


@router.patch("/my/persons/{person_id}/layer", dependencies=[Depends(_dep_require_user)])
def update_my_person_layer(
    person_id: int, req: UserPersonLayerUpdate, request: Request, response: Response,
) -> dict:
    """Merge 1 tầng chuẩn (trong 9 tầng decisions/0061) vào user_persons.layers_json với CAS lạc quan."""
    user = require_user(request)
    _mark_no_store(response)
    layer_name, clean_data = _validate_and_clean_layer_payload(req.layer, req.data)
    now = int(time.time())
    merged_layers = None
    for _attempt in range(_CAS_MAX_RETRIES):
        db = _connect()
        try:
            row = db.execute(
                "SELECT COALESCE(layers_json, '{}') FROM user_persons WHERE id=? AND user_id=?",
                (person_id, user["user_id"]),
            ).fetchone()
            if not row:
                raise _layer_error(404, "person not found or not owned")
            expected_raw = row[0] if row[0] is not None else "{}"
            candidate = _parse_layers_json(expected_raw)
            candidate[layer_name] = clean_data
            serialized = json.dumps(
                candidate, ensure_ascii=False, separators=(",", ":"), allow_nan=False,
            )
            cur = db.execute(
                """
                UPDATE user_persons
                   SET layers_json = ?, updated_at = ?
                 WHERE id = ? AND user_id = ? AND COALESCE(layers_json, '{}') = ?
                """,
                (serialized, now, person_id, user["user_id"], expected_raw),
            )
            if cur.rowcount == 1:
                db.commit()
                merged_layers = candidate
                break
        finally:
            db.close()

        db_check = _connect()
        try:
            still_there = db_check.execute(
                "SELECT 1 FROM user_persons WHERE id=? AND user_id=?",
                (person_id, user["user_id"]),
            ).fetchone()
        finally:
            db_check.close()
        if not still_there:
            raise _layer_error(404, "person not found or not owned")

    if merged_layers is None:
        raise _layer_error(409, "Hồ sơ đang được cập nhật đồng thời, vui lòng thử lại")

    return {
        "status": "ok",
        "id": person_id,
        "layer": layer_name,
        "layers": merged_layers,
    }


@router.delete("/my/persons/{person_id}", dependencies=[Depends(_dep_require_user)])
def delete_my_person(person_id: int, request: Request) -> dict:
    user = require_user(request)
    db = _connect()
    try:
        cur = db.execute(
            "DELETE FROM user_persons WHERE id=? AND user_id=?",
            (person_id, user["user_id"]),
        )
        db.commit()
    finally:
        db.close()
    return {"status": "ok", "deleted": cur.rowcount}


@router.post("/my/castings", dependencies=[Depends(_dep_require_user)])
def save_casting(req: CastingSave, request: Request) -> dict:
    """Save một lần gieo quẻ vào history user."""
    import json as _json
    from engine.algo_version import algo_version as _algo_version
    user = require_user(request)
    av = _algo_version(req.method)
    db = _connect()
    try:
        cur = db.execute("""
            INSERT INTO user_castings
                (user_id, method, subject_person_key, question,
                 input_json, result_json, verdict, tags, note, algo_version, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            user["user_id"], req.method, req.subject_person_key, req.question,
            _json.dumps(req.input_json, ensure_ascii=False) if req.input_json else None,
            _json.dumps(req.result_json, ensure_ascii=False),
            req.verdict, req.tags, req.note, av, int(time.time()),
        ))
        db.commit()
        new_id = cur.lastrowid
    finally:
        db.close()
    return {"status": "ok", "id": new_id, "algo_version": av}


@router.get("/my/castings", dependencies=[Depends(_dep_require_user)])
def list_castings(request: Request, response: Response, method: Optional[str] = None,
                  limit: int = 50, offset: int = 0) -> dict:
    """List user's casting history (newest first), optional filter by method."""
    import json as _json
    user = require_user(request)
    _mark_no_store(response)
    db = _connect()
    try:
        if method:
            rows = db.execute("""
                SELECT id, method, subject_person_key, question,
                       input_json, result_json, verdict, tags, note, algo_version, created_at
                FROM user_castings
                WHERE user_id=? AND method=?
                ORDER BY created_at DESC LIMIT ? OFFSET ?
            """, (user["user_id"], method, limit, offset)).fetchall()
        else:
            rows = db.execute("""
                SELECT id, method, subject_person_key, question,
                       input_json, result_json, verdict, tags, note, algo_version, created_at
                FROM user_castings
                WHERE user_id=?
                ORDER BY created_at DESC LIMIT ? OFFSET ?
            """, (user["user_id"], limit, offset)).fetchall()
    finally:
        db.close()
    cols = ["id", "method", "subject_person_key", "question",
            "input_json", "result_json", "verdict", "tags", "note", "algo_version", "created_at"]
    items = []
    for r in rows:
        d = dict(zip(cols, r))
        # Parse JSON fields lazily for caller
        for jf in ("input_json", "result_json"):
            try:
                if d.get(jf):
                    d[jf] = _json.loads(d[jf])
            except Exception:
                pass
        items.append(d)
    return {"status": "ok", "castings": items, "count": len(items)}


@router.delete("/my/castings/{casting_id}", dependencies=[Depends(_dep_require_user)])
def delete_casting(casting_id: int, request: Request) -> dict:
    user = require_user(request)
    db = _connect()
    try:
        cur = db.execute(
            "DELETE FROM user_castings WHERE id=? AND user_id=?",
            (casting_id, user["user_id"]),
        )
        db.commit()
    finally:
        db.close()
    return {"status": "ok", "deleted": cur.rowcount}


@router.post("/my/favorites", dependencies=[Depends(_dep_require_user)])
def save_favorite(req: FavoriteSave, request: Request) -> dict:
    """Save 1 mục favorite (ngày tốt, xem tuổi vợ chồng, ...)."""
    import json as _json
    user = require_user(request)
    db = _connect()
    try:
        cur = db.execute("""
            INSERT INTO user_favorites (user_id, kind, label, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user["user_id"], req.kind, req.label,
            _json.dumps(req.payload_json, ensure_ascii=False),
            int(time.time()),
        ))
        db.commit()
        new_id = cur.lastrowid
    finally:
        db.close()
    return {"status": "ok", "id": new_id}


@router.get("/my/favorites")
def list_favorites(request: Request, response: Response, kind: Optional[str] = None) -> dict:
    import json as _json
    user = require_user(request)
    _mark_no_store(response)
    db = _connect()
    try:
        if kind:
            rows = db.execute("""
                SELECT id, kind, label, payload_json, created_at
                FROM user_favorites WHERE user_id=? AND kind=?
                ORDER BY created_at DESC
            """, (user["user_id"], kind)).fetchall()
        else:
            rows = db.execute("""
                SELECT id, kind, label, payload_json, created_at
                FROM user_favorites WHERE user_id=? ORDER BY created_at DESC
            """, (user["user_id"],)).fetchall()
    finally:
        db.close()
    items = []
    for r in rows:
        d = {"id": r[0], "kind": r[1], "label": r[2], "created_at": r[4]}
        try:
            d["payload"] = _json.loads(r[3])
        except Exception:
            d["payload"] = None
        items.append(d)
    return {"status": "ok", "favorites": items, "count": len(items)}


@router.delete("/my/favorites/{fav_id}", dependencies=[Depends(_dep_require_user)])
def delete_favorite(fav_id: int, request: Request) -> dict:
    user = require_user(request)
    db = _connect()
    try:
        cur = db.execute(
            "DELETE FROM user_favorites WHERE id=? AND user_id=?",
            (fav_id, user["user_id"]),
        )
        db.commit()
    finally:
        db.close()
    return {"status": "ok", "deleted": cur.rowcount}
