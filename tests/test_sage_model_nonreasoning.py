"""Sage ANSWER paths phải dùng model KHÔNG-reasoning.

Gốc lỗi (prod 2026-06-24): model reasoning (deepseek-v4-pro, MiniMax-M3, R1) khi gặp prompt
sage lớn (persona + chart + RAG) đốt sạch max_tokens vào <think> → content RỖNG (len=0) →
"answer_failed" / luận "chung chung". Bộ test này KHOÁ bất biến: mọi đường sinh-câu-trả-lời
chọn model non-reasoning. (deep_reading/test_deep_reading.py mock generation nên KHÔNG bắt
được lỗi này — đây là chỗ bù.)
"""
from __future__ import annotations

# Model reasoning đã biết — KHÔNG được dùng cho đường trả lời sage.
REASONING_MODELS = {
    "deepseek-v4-pro", "deepseek-reasoner",
    "MiniMax-M3", "MiniMax-M1", "MiniMax-M2",
}


class _FakeProvider:
    def __init__(self, name: str, default_model: str):
        self.name = name
        self.default_model = default_model


# ── T1: root fix — deepseek default = deepseek-chat ───────────────────────────

def test_deepseek_default_is_nonreasoning():
    from engine.ai.providers.deepseek import DeepSeekProvider
    p = DeepSeekProvider(api_key="sk-test")
    assert p.default_model == "deepseek-chat"
    assert p.default_model not in REASONING_MODELS
    # v4-pro vẫn KHẢ DỤNG (truyền tường minh) nhưng KHÔNG là default.
    assert "deepseek-v4-pro" in p.available_models


# ── T2: bảng _SAGE_FAST_MODEL toàn non-reasoning ──────────────────────────────

def test_sage_fast_model_table_all_nonreasoning():
    from engine.ai.council import _SAGE_FAST_MODEL
    assert _SAGE_FAST_MODEL["deepseek"] == "deepseek-chat"
    assert _SAGE_FAST_MODEL["minimax"] == "MiniMax-M2.7-highspeed"
    for prov, model in _SAGE_FAST_MODEL.items():
        assert model not in REASONING_MODELS, f"{prov} maps to reasoning model {model}"


# ── T3: helper sage_model() — nguồn sự thật duy nhất ──────────────────────────

def test_sage_model_maps_reasoning_to_nonreasoning():
    from engine.ai.council import sage_model
    # deepseek-v4-pro (reasoning) → deepseek-chat
    assert sage_model(_FakeProvider("deepseek", "deepseek-v4-pro")) == "deepseek-chat"
    # MiniMax-M3 (reasoning) → M2.7-highspeed
    assert sage_model(_FakeProvider("minimax", "MiniMax-M3")) == "MiniMax-M2.7-highspeed"


def test_sage_model_passthrough_for_nonreasoning_provider():
    from engine.ai.council import sage_model
    # Provider ngoài map (gemini/openrouter) — default đã non-reasoning → trả default.
    assert sage_model(_FakeProvider("gemini", "gemini-2.5-flash")) == "gemini-2.5-flash"
    # fallback (model caller có sẵn) được ưu tiên hơn default khi provider ngoài map.
    assert sage_model(_FakeProvider("openrouter", "z-ai/glm-4.5-air:free"),
                      "z-ai/glm-4.5-air:free") == "z-ai/glm-4.5-air:free"


def test_sage_model_never_returns_reasoning():
    from engine.ai.council import sage_model
    for name, dflt in [("deepseek", "deepseek-v4-pro"), ("minimax", "MiniMax-M3"),
                       ("zai", "glm-4.5-flash"), ("anthropic", "claude-sonnet-4-5-20250929")]:
        assert sage_model(_FakeProvider(name, dflt)) not in REASONING_MODELS


# ── T4/T5: behavioral — phe_menh() (99xu deep_reading) ───────────────────────
# Lỗi gốc (đo prod 2026-06-24): chain minimax-ĐẦU → M2.7-highspeed vẫn <think> ăn token →
# content RỖNG (raw 11750ch think → strip → len0). deepseek-chat tin cậy (JSON 16s). Fix:
# chain deepseek-ĐẦU + ÉP sage_model + NHẬN provider đầu tiên content KHÔNG rỗng.


class _RecProvider:
    """Provider giả ghi lại model được truyền + trả content cố định."""
    def __init__(self, name, content, default_model="x-default"):
        self.name = name
        self.default_model = default_model
        self.is_configured = True
        self._content = content
        self.calls: list = []

    def chat(self, *, messages, model=None, **kw):
        self.calls.append(model)
        return type("R", (), {
            "content": self._content, "provider": self.name, "model": "ret",
            "prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2, "cost_usd": 0.0,
        })()


def _install_fake_registry(monkeypatch, providers: dict):
    from engine.ai.registry import get_registry
    reg = get_registry()
    monkeypatch.setattr(reg, "get", lambda n: providers[n])          # KeyError nếu thiếu → loop bỏ qua
    monkeypatch.setattr(reg, "is_unhealthy", lambda n: False)
    monkeypatch.setattr(reg, "mark_unhealthy", lambda *a, **k: None, raising=False)


def _founder_person(az):
    return az.Person(person_key="self", name="", birth_datetime_local="1988-06-05T23:30:00",
                     gender="nam", timezone="Asia/Ho_Chi_Minh", user_id=None)


def test_phe_menh_prefers_deepseek_and_pins_chat(monkeypatch):
    import engine.tu_vi.analyzer as az
    monkeypatch.setattr(az, "_cache_load", lambda *a, **k: None)
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)
    ds = _RecProvider("deepseek",
                      '{"khai_de":"a","menh_than":"b","dai_van":"c","canh_bao":"d","ket_tam_an":"e"}',
                      default_model="deepseek-v4-pro")   # reasoning default = bẫy
    _install_fake_registry(monkeypatch, {"deepseek": ds})

    out = az.TuViAnalyzer(_founder_person(az), force=True).phe_menh()
    assert out.get("status") == "ok" and out.get("provider") == "deepseek"
    # Ép deepseek-chat (non-reasoning) — KHÔNG để None/v4-pro.
    assert ds.calls == ["deepseek-chat"]
    assert "deepseek-v4-pro" not in ds.calls


def test_phe_menh_falls_through_on_empty_content(monkeypatch):
    """Provider trả status-ok nhưng content RỖNG (reasoning ăn token) → nhảy provider kế."""
    import engine.tu_vi.analyzer as az
    monkeypatch.setattr(az, "_cache_load", lambda *a, **k: None)
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)
    empty = _RecProvider("deepseek", "", default_model="deepseek-v4-pro")     # rỗng
    good = _RecProvider("gemini", '{"khai_de":"X"}', default_model="gemini-2.5-flash")
    _install_fake_registry(monkeypatch, {"deepseek": empty, "gemini": good})

    out = az.TuViAnalyzer(_founder_person(az), force=True).phe_menh()
    assert out.get("status") == "ok" and out.get("provider") == "gemini"   # đã fallback khỏi rỗng
    assert empty.calls and good.calls                                       # cả hai được thử


# ── T6: khách KHÔNG BAO GIỜ nhận bài mẫu (đo trên máy chủ thật 2026-12-23) ───────
# Khoá DeepSeek chết → run_agent lấy bài "[MOCK • …]" thế vào, nơi thu xu thấy bài không rỗng nên vẫn tính tiền.

import pytest  # noqa: E402

from engine.ai.providers import LLMResponse, ProviderError  # noqa: E402

NGUOI_THU = {"birth_datetime_local": "1990-03-14T08:30:00", "gender": "nam", "timezone": "Asia/Ho_Chi_Minh"}


class _May:
    """Nhà cung cấp giả: `tra` là chữ trả về, hoặc một lỗi để ném."""
    is_configured = True

    def __init__(self, name, tra):
        self.name, self.default_model, self._tra, self.goi = name, f"{name}-mac-dinh", tra, []

    def chat(self, *, messages, model=None, temperature=0.6, max_tokens=1500):
        self.goi.append({"model": model, "messages": messages, "max_tokens": max_tokens})
        if isinstance(self._tra, Exception):
            raise self._tra
        return LLMResponse(self._tra, self.name, model or "", 1, 1, 2)


@pytest.fixture
def kho_may(monkeypatch):
    """Registry chỉ gồm những nhà test đưa vào (cùng MockProvider thật ở cuối, như lúc chạy thật)."""
    import engine.ai.agents as agents
    import engine.ai.council as council
    import engine.ai.registry as reg_mod

    def dung(*may):
        reg = reg_mod.ProviderRegistry()
        reg._providers = {**{m.name: m for m in may}, "mock": reg._providers["mock"]}
        # council giữ get_registry và run_agent nhập lúc nạp tệp, có thể là bản giả của test chạy trước → trỏ lại bản thật.
        monkeypatch.setattr(council, "run_agent", agents.run_agent)
        monkeypatch.setattr(reg_mod, "get_registry", lambda: reg)
        monkeypatch.setattr(council, "get_registry", lambda: reg)
        return reg
    return dung


def _hoi_sage():
    from engine.ai.agents import run_agent
    from engine.ai.council import _get_agent_provider, sage_model
    p, m = _get_agent_provider("tu_vi")
    return run_agent(agent_id="tu_vi", provider=p, model=sage_model(p, m), question="Hỏi thử", chart_data=NGUOI_THU)


def test_khoa_deepseek_chet_thi_sang_minimax(kho_may):
    ds, mm = _May("deepseek", ProviderError("DeepSeek HTTP 401: invalid key")), _May("minimax", "Bài thật")
    reg = kho_may(ds, mm)
    r = _hoi_sage()
    assert (r.content, r.provider, r.error) == ("Bài thật", "minimax", None)
    assert mm.goi[0]["model"] == "MiniMax-M2.7-highspeed"
    assert reg.is_unhealthy("deepseek")          # khoá chết: lượt sau khỏi thử lại
    assert _hoi_sage().content == "Bài thật" and len(ds.goi) == 1


@pytest.mark.parametrize("may", [
    [], [_May("deepseek", ProviderError("DeepSeek HTTP 401"))],
    [_May("deepseek", ""), _May("minimax", "   ")], [_May("minimax", ProviderError("MiniMax HTTP 429: busy"))]])
def test_het_may_thi_bai_rong_kem_loi_khong_bao_gio_bai_mau(kho_may, may):
    kho_may(*may)
    r = _hoi_sage()
    assert r.content == "" and r.error
    assert "HTTP" not in r.error and "deepseek" not in r.error.lower()   # câu lỗi có thể hiện cho khách


def test_loi_nhat_thoi_khong_gat_nha_cung_cap(kho_may):
    """Chỉ còn một nhà sống mà gạt nó vì một lần 429 thì mọi mục luận chết tới lần khởi động sau."""
    reg = kho_may(_May("minimax", ProviderError("MiniMax HTTP 429: busy")))
    _hoi_sage()
    assert not reg.is_unhealthy("minimax")


def test_luan_cung_het_may_thi_hoan_xu_khong_luu(kho_may, monkeypatch):
    import engine.tu_vi.deep_cung as dc
    from engine import xu_wallet
    kho_may(_May("deepseek", ProviderError("DeepSeek HTTP 401")))
    so = []
    monkeypatch.setattr(dc, "_cached", lambda *a: None)
    monkeypatch.setattr(dc, "_grounded_block", lambda *a: ("lời sách", 3))
    monkeypatch.setattr(dc, "_store", lambda *a: pytest.fail("lưu bài hỏng"))
    monkeypatch.setattr(xu_wallet, "spend", lambda u, x, r: so.append(-x) or {"ok": True, "balance": 0})
    monkeypatch.setattr(xu_wallet, "grant", lambda u, x, r: so.append(x))
    r = dc.deep_cung_reading(1, NGUOI_THU, "menh")
    assert "error" in r and "interpretation" not in r
    assert len(so) == 2 and sum(so) == 0


def test_hoi_dong_het_may_thi_tong_hop_rong(kho_may):
    """hermes_service hoàn xu khi synthesis rỗng, nên hội đồng hỏng phải trả rỗng chứ không trả chữ báo lỗi."""
    from engine.ai.council import consult_council
    kho_may(_May("deepseek", ProviderError("DeepSeek HTTP 401")))
    r = consult_council(question="Hỏi thử", chart_data=NGUOI_THU, explicit_agents=["tu_vi", "bat_tu"], persist=False)
    assert r["final_synthesis"] == ""


def test_duong_cua_khach_khong_lay_bai_mau():
    """Quét mã: không chỗ nào trên đường của khách lấy MockProvider hay gọi thẳng riêng DeepSeek."""
    import re
    from pathlib import Path
    goc = Path(__file__).resolve().parent.parent / "engine"
    xau = re.compile(r"""get\(["']mock["']\)|get_deepseek_client\(""")
    tep = [p for d in ("ai", "tu_vi", "bat_tu", "yi_hermes", "tinh_duyen", "cross_paradigm") for p in (goc / d).rglob("*.py")]
    assert len(tep) > 50
    assert [str(p.relative_to(goc)) for p in tep if xau.search(p.read_text(encoding="utf-8"))] == []


def test_minimax_du_cho_bai_doc_sau():
    """Bài đọc sâu cần 9.023 đơn vị ra (đo 2026-12-23); sàn 4.000 cũ làm bài rỗng với mọi khách."""
    from engine.ai.providers.minimax import MiniMaxProvider
    assert MiniMaxProvider._REASONING_MIN_TOKENS >= 12000


def test_bai_doc_sau_co_dai_van_dang_di(kho_may, monkeypatch):
    from datetime import datetime

    import engine.tu_vi.analyzer as az
    import engine.tu_vi.from_birth as fb
    monkeypatch.setattr(fb, "_bay_gio_vn", lambda: datetime(2026, 12, 23, 9, 0))
    monkeypatch.setattr(az, "_cache_load", lambda *a, **k: None)
    monkeypatch.setattr(az, "_cache_save", lambda *a, **k: None)
    mm = _May("minimax", '```json\n{"khai_de": "a", "dai_van": "b"}\n```')
    kho_may(mm)
    nguoi = az.Person(person_key="_thu", name="Thử", birth_datetime_local="1990-03-14T08:30:00", gender="nam")
    ra = az.TuViAnalyzer(nguoi, force=True).phe_menh()
    # Câu sách (nếu kho có câu hợp lá) đứng trước, lời giải của máy đứng cuối.
    assert {k: v.split("\n\n")[-1] for k, v in ra["phe_menh"].items()} == {"khai_de": "a", "dai_van": "b"} and ra["provider"] == "minimax"
    loi_nhac = mm.goi[0]["messages"][1]["content"]
    assert "năm âm lịch 2026, tuổi mụ 37" in loi_nhac
    assert "- tuổi 35–44: cung Điền Trạch (Dần), Thiên Đồng, Thiên Lương ← ĐANG ĐI" in loi_nhac
    assert loi_nhac.count("ĐANG ĐI\n") == 1


def test_luan_lai_la_viet_bai_moi(kho_may, monkeypatch, tmp_path):
    """Khách trả 99 xu bấm "luận lại" từng nhận nguyên bài analyzer đã lưu."""
    import engine.tu_vi.analyzer as az
    from engine.deep_reading import _generate
    monkeypatch.setattr(az, "CACHE_ROOT", tmp_path)
    mm = _May("minimax", '{"khai_de": "a"}')
    kho_may(mm)
    for _ in range(2):
        assert _generate(NGUOI_THU, 7)["status"] == "ok"
    assert len(mm.goi) == 2


@pytest.mark.parametrize("chu,ra", [
    ('{"a": 1}', {"a": 1}), ('Đây ạ:\n```json\n{"a": "x",}\n```', {"a": "x"}), ('{"a": "dòng 1\ndòng 2"}', {"a": "dòng 1\ndòng 2"}),
    ("{“a”: “x”}", {"a": "x"}), ("không có gì", None), ('{"a": ', None), ("", None)])
def test_boc_json(chu, ra):
    from engine.ai.goi_chuoi import boc_json
    assert boc_json(chu) == ra


def test_khoa_moi_toi_moi_tien_trinh(tmp_path, monkeypatch):
    """Khoá dán ở một tiến trình web phải tới tiến trình khác (máy chạy nền viết bài sâu) mà không cần khởi động lại."""
    import engine.ai.registry as reg_mod
    monkeypatch.setattr(reg_mod, "_KEYS_PATH", tmp_path / "khoa.json")
    web, nen = reg_mod.ProviderRegistry(), reg_mod.ProviderRegistry()
    nen.mark_unhealthy("deepseek", "HTTP 401")
    web.set_api_key("deepseek", "khoa-thu-moi")
    assert nen.get("deepseek")._api_key == "khoa-thu-moi"
    assert not nen.is_unhealthy("deepseek")
