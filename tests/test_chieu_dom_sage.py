"""Sage Chiếu Đởm Kinh (Bắc phái / 18 Phi Tinh) — đăng ký toàn hệ + paradigm nội tâm.
Anh chốt 2026-06-19: lăng kính nội tâm độc lập."""
from engine.ai import prompt_store as ps
from engine.ai.council import DEFAULT_AGENT_PROVIDER
from engine.ai.kanban_council import SAGES_BY_TAG


def test_registered_everywhere():
    assert "chieu_dom" in ps.AGENT_IDS
    assert ps.AGENT_METADATA["chieu_dom"]["name_vi"].startswith("Chiếu Đởm")
    assert "chieu_dom" in DEFAULT_AGENT_PROVIDER
    assert SAGES_BY_TAG["chieu_dom"] == "chieu-dom-kinh-sage"


def test_prompt_has_paradigm_guards():
    p = ps.get_prompt("chieu_dom")
    assert len(p) > 500
    # Bắc phái + nội tâm + KHÔNG predict (Iron Rule #4/#6/#8)
    assert "18 Phi Tinh" in p and "nội tâm" in p.lower()
    assert "KHÔNG tiên tri" in p or "không tiên tri" in p.lower()
    assert "đồng dạng" in p          # đọc đồng dạng, không predict


def test_cast_from_birth_returns_chart():
    from engine.tu_vi.from_birth import cast_chieu_dom_from_birth
    chart = cast_chieu_dom_from_birth(
        birth_datetime_local="1988-06-05T23:30:00",
        timezone="Asia/Ho_Chi_Minh", gender="nam")
    assert "stars" in chart and "menh_branch" in chart
    assert chart["year_branch"]  # Mậu Thìn year → branch Thìn


def test_roster_includes_chieu_dom():
    from engine.admin_hermes import get_roster
    row = next((r for r in get_roster() if r["tag"] == "chieu_dom"), None)
    assert row and "Bắc phái" in row["specialty"]


def test_luan_noi_tam_endpoint(monkeypatch, tmp_path, as_owner):
    """Endpoint luận nội tâm: owner bypass → cast CĐK → máy viết từ chất các sao đã tra → trả luan; bài cụt thì báo lỗi, không thu xu."""
    from fastapi.testclient import TestClient
    from engine.db import get_engine
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path}/cdk.sqlite3")
    get_engine.cache_clear()
    from api import sync
    sync._ensure_schema()

    # Endpoint lưu bản luận vào data/yi_publishing/analysis_cache thật — trỏ sang thư mục
    # tạm để test không để lại file cdk_cung_adhoc_* trong repo.
    from engine.tu_vi import cdk_cung_analyzer
    monkeypatch.setattr(
        cdk_cung_analyzer, "_cache_path",
        lambda person_key, user_id, branch: (
            tmp_path / "analysis_cache" / f"cdk_cung_{person_key}_{branch}" / "luan_cung.json"
        ),
    )

    from engine.ai.providers.base import LLMResponse
    from engine.tu_vi import bien_tap

    def gia(messages, **kw):
        assert "18 Phi Tinh" in messages[0]["content"] and "cung Mệnh" in messages[1]["content"].replace("Cung", "cung")
        return LLMResponse("Cốt cách nội tâm của bạn có một chỗ trống, hay thấy thiếu một điều gì. " * 5 + "\n\n## GAP\n- thiếu",
                           "gia", "gia", 1, 1, 2)
    monkeypatch.setattr(bien_tap, "goi_chuoi", gia)

    from api.main import app
    c = TestClient(app)
    r = c.post("/api/tu-vi/q4/cdk/luan-noi-tam",
               json={"birth_datetime_local": "1988-06-05T23:30:00",
                     "timezone": "Asia/Ho_Chi_Minh", "gender": "nam"})
    assert r.status_code == 200
    d = r.json()
    assert d["status"] == "ok" and "nội tâm" in d["luan"].lower() and "GAP" not in d["luan"]
    monkeypatch.setattr(bien_tap, "goi_chuoi", lambda *a, **k: LLMResponse("Ngắn.", "gia", "gia", 1, 1, 2))
    r2 = c.post("/api/tu-vi/q4/cdk/luan-noi-tam",
                json={"birth_datetime_local": "1990-03-14T08:30:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam", "force": True}).json()
    assert r2["status"] == "error" and "không trừ xu" in r2["message"]

    # Khi lập lá số CĐK thất bại → trả HTTP 422 (không trả HTTP 200 kèm status=error).
    from engine.tu_vi import from_birth

    def _boom(**_kw):
        raise ValueError("invalid birth")

    monkeypatch.setattr(from_birth, "cast_chieu_dom_from_birth", _boom)
    r3 = c.post(
        "/api/tu-vi/q4/cdk/luan-noi-tam",
        json={"birth_datetime_local": "1991-04-02T09:00:00", "timezone": "Asia/Ho_Chi_Minh", "gender": "nam", "force": True},
    )
    assert r3.status_code == 422, r3.text
    assert "Không lập được lá số Chiếu Đởm Kinh" in r3.json()["detail"]
    get_engine.cache_clear()
