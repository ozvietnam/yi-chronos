"""Câu trả lời cuối của hội đồng (khách trả xu) không được là mã chia việc hay lệnh gọi công cụ (ADR-0028).

Chép từ bài thử thật trên máy chủ 23/12/2026: persona "orchestrator" đã bị thay bằng lời nhắc của người chia việc Hermes, nên máy
viết trả về một lệnh tạo việc thay cho câu trả lời.
"""
import pytest

from engine.ai import council, goi_chuoi as G
from engine.ai.agents import AgentResponse
from engine.ai.providers import LLMResponse, ProviderError

LENH = ']<]minimax[>[<tool_call>\n<invoke name="kanban_create">{"sages_selected": ["tu_vi"]}</invoke>'


class _May:
    default_model = "m"
    is_configured = True

    def __init__(self, ten, *bai):
        self.name, self.bai, self.hoi = ten, list(bai), []

    def chat(self, *, messages, model=None, temperature=0.6, max_tokens=1500):
        self.hoi.append((messages, max_tokens))
        b = self.bai.pop(0) if self.bai else ""
        if isinstance(b, Exception):
            raise b
        return LLMResponse(b, "m", self.name, 1, 1, 2)


@pytest.fixture
def kho(monkeypatch):
    def dat(*may):
        class R:
            def get(self, ten):
                return next((m for m in may if m.name == ten), None) or (_ for _ in ()).throw(KeyError(ten))

            def is_unhealthy(self, ten):
                return False

            def mark_unhealthy(self, ten, vi_sao=""):
                pass
        monkeypatch.setattr("engine.ai.registry.get_registry", lambda: R())
    return dat


HOI = [{"role": "user", "content": "x"}]


def test_lenh_goi_cong_cu_khong_phai_la_bai(kho):
    a, b = _May("deepseek", LENH), _May("minimax", "Bài thật.")
    kho(a, b)
    assert G.goi_chuoi(HOI).content == "Bài thật."


def test_chi_con_mot_may_viet_hong_thi_hoi_lai_dung_mot_lan(kho):
    m = _May("minimax", "", "Lần hai có bài.")
    kho(m)
    assert G.goi_chuoi(HOI, max_tokens=1000).content == "Lần hai có bài."
    assert [t for _, t in m.hoi] == [1000, 1500]
    m2 = _May("minimax", LENH, "")
    kho(m2)
    with pytest.raises(ProviderError):
        G.goi_chuoi(HOI)
    assert len(m2.hoi) == 2


def test_may_bao_loi_thi_khong_hoi_lai(kho):
    m = _May("minimax", ProviderError("HTTP 500"))
    kho(m)
    with pytest.raises(ProviderError):
        G.goi_chuoi(HOI)
    assert len(m.hoi) == 1


def _tong_hop(monkeypatch, bai):
    gui = {}

    def gia(messages, **kw):
        gui["he"], gui["nguoi"] = messages[0]["content"], messages[1]["content"]
        return LLMResponse(bai, "m", "gia", 1, 1, 2)
    monkeypatch.setattr(council, "goi_chuoi", gia)
    monkeypatch.setattr(council, "get_prompt", lambda ma: pytest.fail(f"lấy persona {ma} để viết câu trả lời cuối"))
    r1 = [AgentResponse(agent_id="tu_vi", agent_name_vi="Tử Vi", content="Mệnh có Thiên Cơ.", provider="gia", model="m")]
    return council._orchestrator_synthesize(provider=_May("gia"), model="m", question="Tính cách của tôi?", round_1_outputs=r1, challenges="",
                                            round_3_outputs=[]), gui


def test_cau_tra_loi_cuoi_dung_loi_nhac_trong_ma(monkeypatch):
    bai, gui = _tong_hop(monkeypatch, "Bạn nghĩ nhanh.\n\n## GAP\n- thiếu giờ sinh")
    assert gui["he"] == council.TONG_HOP and "Tính cách của tôi?" in gui["nguoi"] and "Mệnh có Thiên Cơ." in gui["nguoi"]
    assert "Round" not in gui["nguoi"] and "Persona" not in gui["nguoi"] and "CHẤT VẤN" not in gui["nguoi"]
    assert bai.startswith("Bạn nghĩ nhanh.") and "GAP" not in bai


def test_bo_cau_co_chu_vo_giu_cau_ben_canh():
    """Bài hội đồng thử trên máy chủ 23/12 có "vững bền bên ngo\ufffd" ngay giữa đoạn."""
    from engine.ai.don_bai import bo_muc_noi_bo
    van = "**Chính Quan** trọng kỷ luật. Vì thế “vững bền bên ngo\ufffd, động bên trong” không trái nhau. Tang Môn chỉ nói có lúc khép mình.\n\n1. Viết lại."
    assert bo_muc_noi_bo(van) == "**Chính Quan** trọng kỷ luật. Tang Môn chỉ nói có lúc khép mình.\n\n1. Viết lại."


def test_chi_con_muc_noi_bo_thi_coi_la_rong(monkeypatch):
    assert _tong_hop(monkeypatch, "## GAP\n- thiếu giờ sinh")[0] == ""      # rỗng → hermes_service hoàn xu


def test_dong_bo_soul_go_dung_ban_chia_viec(monkeypatch, tmp_path):
    from engine import hermes_service as H
    from engine.ai import prompt_store
    assert "orchestrator" not in H._SOUL_SYNC
    kho = {"orchestrator": "You are a dispatcher, not a worker. Tạo task cho sage."}
    monkeypatch.setattr(H, "_PROFILES_DIR", tmp_path)
    monkeypatch.setattr(prompt_store, "is_overridden", lambda ma: ma in kho)
    monkeypatch.setattr(prompt_store, "get_prompt", lambda ma: kho.get(ma, "mặc định"))
    monkeypatch.setattr(prompt_store, "reset_prompt", lambda ma: kho.pop(ma))
    monkeypatch.setattr(prompt_store, "set_prompt", lambda ma, v: kho.__setitem__(ma, v))
    H.sync_souls_from_profiles()
    assert "orchestrator" not in kho
    kho["orchestrator"] = "Bản chủ trang tự sửa tay."
    H.sync_souls_from_profiles()
    assert kho["orchestrator"] == "Bản chủ trang tự sửa tay."
