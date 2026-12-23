"""Shared pytest fixtures.

`as_owner` authenticates API requests as the owner. After the 2026-05/06 security
audits, many `/api/*` endpoints are gated (owner-only or login-required) via
`api.auth.get_current_user` / `require_user` / `require_owner`. Integration tests
that exercise those endpoints must present an owner identity. Apply per module with:

    pytestmark = pytest.mark.usefixtures("as_owner")

This patches the auth resolvers (not a real session) so the TestClient is treated
as the owner. There are intentionally no "guest is denied" tests that this would
break; if one is added, scope `as_owner` to the tests that need it instead.
"""
from __future__ import annotations

import atexit
import os
import shutil
import tempfile

import pytest

# DB chính RIÊNG cho cả phiên test. data/database.py đọc biến này ngay lúc import nên
# phải đặt TRƯỚC mọi import code dự án — không thì test ghi thẳng vào
# data/yi_chronos.sqlite3 thật. setdefault: ai đã tự trỏ DB khác thì giữ nguyên.
_SESSION_TMP = tempfile.mkdtemp(prefix="yi-tests-")
os.environ.setdefault(
    "YI_CHRONOS_DATABASE_URL", f"sqlite:///{_SESSION_TMP}/yi_chronos.sqlite3"
)
atexit.register(shutil.rmtree, _SESSION_TMP, ignore_errors=True)

# Khoá dịch vụ ngoài (LLM, email, Telegram): test KHÔNG dùng khoá thật đang có trong shell —
# một test lỡ chạm đường gọi LLM/gửi thư sẽ tốn tiền, tốn hạn mức, hoặc gửi thư thật. Gán
# chuỗi rỗng chứ không xoá biến: engine/ai/registry.py chỉ nạp .env.local cho biến CHƯA có,
# nên để rỗng thì khoá trong .env.local cũng không lọt vào. Phải đặt TRƯỚC mọi import code
# dự án (provider đọc biến ngay lúc khởi tạo). Cần gọi thật có chủ đích:
#     YI_TESTS_ALLOW_REAL_LLM=1 python -m pytest ...
_EXTERNAL_SERVICE_KEYS = (
    "ANTHROPIC_API_KEY", "DEEPSEEK_API_KEY", "GEMINI_API_KEY", "GOOGLE_API_KEY",
    "MINIMAX_API_KEY", "OPENROUTER_API_KEY", "ZAI_API_KEY",
    "RESEND_API_KEY", "YI_HERMES_TELEGRAM_TOKEN",
)
if os.environ.get("YI_TESTS_ALLOW_REAL_LLM") != "1":
    for _name in _EXTERNAL_SERVICE_KEYS:
        os.environ[_name] = ""


@pytest.fixture
def as_owner(monkeypatch):
    """Make all auth checks resolve to the owner for the duration of a test."""
    owner = {
        "user_id": 1,
        "email": "ceo@ngantin.vn",
        "role": "owner",
        "display_name": "Founder",
    }
    import api.auth as auth
    import api.main  # noqa: F401  # nạp trang TRƯỚC khi thay hàm: nạp sau thì api/admin.py giữ luôn hàm giả, mọi test sau thành chủ trang

    monkeypatch.setattr(auth, "get_current_user", lambda request: owner, raising=True)
    monkeypatch.setattr(auth, "require_user", lambda request: owner, raising=True)
    monkeypatch.setattr(auth, "require_owner", lambda request: owner, raising=True)
    return owner


@pytest.fixture
def force_mock_council(monkeypatch):
    """Force Council provider selection to Mock.

    Council orchestration tests verify LOGIC (rounds, synthesis, agent filtering),
    not LLM output. Since MiniMax-M3 became chủ lực (prefer_reasoning), an unguarded
    consult would fire real M3 reasoning calls → slow (~45s ea), paid, flaky. This
    pins both provider getters to Mock so the tests stay fast + deterministic.
    Provider-SELECTION logic is covered separately by a network-free unit test.
    """
    import engine.ai.council as council
    from engine.ai.registry import get_registry

    mock = get_registry().get("mock")
    monkeypatch.setattr(
        council, "_get_agent_provider",
        lambda agent_id, prefer_reasoning=False: (mock, "mock-v1"), raising=True,
    )
    monkeypatch.setattr(
        council, "_get_orchestrator_provider",
        lambda: (mock, "mock-v1"), raising=True,
    )
    return mock


@pytest.fixture(autouse=True)
def _isolate_ai_keys_file(tmp_path, monkeypatch):
    """Không test nào được ghi data/ai_keys.json thật.

    set_api_key() lưu key xuống đĩa; trước đây 2 test đè key Anthropic/DeepSeek THẬT
    bằng chuỗi giả. Trỏ file key sang thư mục tạm của từng test (cùng cách
    test_settings_and_figures.py làm với _NOTES_PATH).
    """
    import engine.ai.registry as reg_mod

    monkeypatch.setattr(reg_mod, "_KEYS_PATH", tmp_path / "ai_keys.json")


@pytest.fixture(autouse=True)
def _isolate_service_keys_file(tmp_path, monkeypatch):
    """Không test nào đọc khoá gửi thư thật (data/service_keys.json) — tức không gửi thư thật.

    Cùng lý do với `_isolate_ai_keys_file`: tests/test_auth_forgot_password.py gọi
    /api/auth/forgot-password, mà endpoint đó gửi thư nếu tìm thấy khoá Resend.
    """
    import engine.email.resend_client as resend_client

    monkeypatch.setattr(resend_client, "_KEYS_PATH", tmp_path / "service_keys.json")


@pytest.fixture
def users_db(monkeypatch, tmp_path):
    """DB người dùng TẠM cho một test: đủ bảng, có sẵn tài khoản chủ mặc định.

    api/auth.py không có DB test riêng — mặc định nó mở data/yi_users/users.sqlite3 thật, nên
    test nào tạo tài khoản / ghi nhật ký mà không dùng fixture này là đang ghi vào DB thật của
    máy. Trả về đường dẫn tệp DB tạm.
    """
    import api.auth as auth
    import engine.db as db_mod

    path = tmp_path / "users.sqlite3"
    monkeypatch.setattr(auth, "AUTH_DB", path)
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{path}")
    db_mod.get_engine.cache_clear()
    auth._ensure_initialized()
    yield path
    db_mod.get_engine.cache_clear()


@pytest.fixture(autouse=True)
def _ratelimit_in_memory(monkeypatch):
    """Bộ giới hạn tần suất của mỗi test là của riêng test đó, và không nối Redis.

    engine/ratelimit.py thử nối Redis theo REDIS_URL / CELERY_BROKER_URL / localhost:6379: máy nào
    đang chạy Redis thì test đọc-ghi bộ đếm thật ở đó và kết quả phụ thuộc trạng thái Redis. Bộ
    đếm trong bộ nhớ thì sống suốt phiên pytest: mọi yêu cầu của TestClient mang cùng một "địa chỉ
    mạng", nên các giới hạn theo địa chỉ (đăng ký, quên mật khẩu, đăng nhập sai) của test trước
    sẽ chặn nhầm test sau nếu không xoá.
    """
    from engine import ratelimit

    monkeypatch.setattr(ratelimit, "_get_redis", lambda: None)
    ratelimit.reset()
    yield
    ratelimit.reset()


@pytest.fixture(autouse=True)
def _collectors_offline(tmp_path, monkeypatch):
    """Không test nào gọi NOAA/NASA thật, cũng không đọc/ghi data/cache thật.

    Chặn ở đúng chỗ ra mạng (`urlopen` của từng collector) nên code thật tự chạy nhánh dự
    phòng của nó: tất định, không chờ timeout, không phải chép payload dự phòng vào đây.
    Bộ nhớ đệm trong tiến trình được xoá cho từng test để kết quả của test trước không dính
    sang test sau. tests/test_collectors_cache.py tự thay `urlopen`/`CACHE_PATH` bằng bản giả
    riêng (fixture của nó chạy sau fixture này).
    """
    import collectors.jpl_horizons as jpl
    import collectors.noaa_swpc as noaa

    def _no_network(*_args, **_kwargs):
        raise OSError("test: không gọi mạng ngoài")

    for module, memo in ((noaa, "_kp_memo"), (jpl, "_now_memo")):
        monkeypatch.setattr(module, "urlopen", _no_network)
        monkeypatch.setattr(module, "CACHE_PATH", tmp_path / "collector-cache" / module.CACHE_PATH.name)
        monkeypatch.setattr(module, memo, None)
