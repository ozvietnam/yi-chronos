"""Sage Agents — each represents one cosmology school.

An agent:
1. Has an `id` (e.g. "tu_vi") + display name.
2. Loads its Persona prompt via prompt_store (default or user override).
3. Knows which chart data it operates on (chart_data key path).
4. Calls an LLM provider with `{persona system prompt + user question + chart data}`.
5. Returns a structured `AgentResponse`.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass

from . import la_cho_sage
from .don_bai import bo_muc_noi_bo
from .goi_chuoi import goi_chuoi
from .prompt_store import AGENT_IDS, AGENT_METADATA, get_prompt
from .providers import LLMProvider, ProviderError


@dataclass(frozen=True)
class AgentResponse:
    """One agent's contribution to the council."""

    agent_id: str
    agent_name_vi: str
    provider: str
    model: str
    content: str          # markdown answer
    error: str | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0

    def to_dict(self) -> dict:
        return asdict(self)


def _stringify_chart(chart_data: dict) -> str:
    """Pretty-format chart data for the agent's user message.

    Trims very large fields (like full 12-cycle Đại Vận with details) to keep
    prompt size manageable.
    """
    if not chart_data:
        return "(không có dữ liệu chart)"
    try:
        return json.dumps(chart_data, ensure_ascii=False, indent=2)[:6000]
    except Exception:
        return str(chart_data)[:6000]


def _user_message_for_agent(
    *,
    question: str,
    chart_data: dict,
    round_label: str | None = None,
    challenges: str | None = None,
    expert_context: str | None = None,
    du_lieu: str = "",
) -> str:
    """Compose the user-role message for one agent. `du_lieu` = bảng của riêng môn này (la_cho_sage); rỗng thì đưa JSON thô."""
    parts = []
    if round_label:
        parts.append(f"## VÒNG {round_label}")
    parts.append("## CÂU HỎI CỦA USER\n" + (question or "(không có câu hỏi cụ thể, hãy đưa nhận định tổng quan)"))
    if du_lieu:
        parts.append("## DỮ LIỆU CỦA NGƯỜI HỎI (máy đã tính sẵn, đủ và đúng)\n" + du_lieu)
        if ctx := str(chart_data.get("user_context") or "").strip():
            parts.append("## NGƯỜI HỎI TỪNG KỂ\n" + ctx[:1500])
    else:
        parts.append("## DỮ LIỆU CHART TỪ ENGINE\n```json\n" + _stringify_chart(chart_data) + "\n```")
    if expert_context:
        parts.append(expert_context)
    if challenges:
        parts.append("## CÂU HỎI CHẤT VẤN TỪ TRỌNG TÀI\n" + challenges)
        parts.append(
            "Hãy phản hồi cụ thể vào câu hỏi chất vấn, hoặc bảo vệ quan điểm "
            "ban đầu nếu thấy đúng. Không sáo ngữ."
        )
    elif du_lieu:
        parts.append(
            "Trả lời câu hỏi bằng văn xuôi, 250–450 chữ, gọi người hỏi là \"bạn\". Mỗi nhận định gọi tên sao, trụ hay quẻ mà nó dựa vào; "
            "đừng viết \"theo dữ liệu\", \"dòng này cho thấy\". Sao, trụ, quẻ, tuổi, năm nào không có ở trên thì KHÔNG nhắc. "
            "Câu sách ghi ở trên thì được dẫn y nguyên; ngoài ra không đặt câu cổ. Thuật ngữ gặp lần đầu thì giải ngay trong ngoặc bằng lời thường. "
            "Không đoán trước, không hẹn ngày giờ, hướng, màu, vật cải vận."
        )
    elif expert_context:
        parts.append(
            "Hãy đưa nhận định theo format đã định trong Persona — bám dữ liệu chart VÀ "
            "DẪN cụ thể tri thức sâu từ sách ở trên (tên cách/sao/nguyên lý + trích), "
            "không bịa, không nói chung chung."
        )
    else:
        parts.append(
            "Hãy đưa nhận định theo format đã định trong Persona — "
            "ngắn gọn, dựa CHỈ trên dữ liệu chart đã cho, không bịa."
        )
    return "\n\n".join(parts)


def _don(van: str, du_lieu: str) -> str:
    """Bỏ mục nội bộ; có bảng thì bỏ thêm câu gán sai sao đổi tính ("Thái Dương hóa Lộc" khi bảng ghi sao khác)."""
    van = bo_muc_noi_bo(van)
    if not du_lieu:
        return van
    from engine.tu_vi.bien_tap import bo_hoa_la
    return bo_hoa_la(van, du_lieu)


def run_agent(
    *,
    agent_id: str,
    provider: LLMProvider,
    model: str | None,
    question: str,
    chart_data: dict,
    round_label: str | None = None,
    challenges: str | None = None,
    max_tokens: int = 1200,
    temperature: float = 0.6,
) -> AgentResponse:
    """Execute one agent → return AgentResponse."""
    if agent_id not in AGENT_IDS:
        raise ValueError(f"Unknown agent_id: {agent_id!r}")

    persona = get_prompt(agent_id)
    # SOUL profile của sage (cũng là Hermes autonomous-agent) có thể chứa hướng dẫn kanban/tool.
    # Trong hội đồng luận giải KHÔNG có tool → append override ưu tiên cao (cuối system prompt =
    # recency mạnh) ép bỏ qua, chỉ luận văn xuôi. (Bug 2026-06-24: deepseek-chat nhả 'tôi sẽ gọi
    # kanban_show()' vì SOUL lẫn devops; M3 trước rỗng nên giấu.)
    persona = persona + (
        "\n\n---\n## ⚠️ CHẾ ĐỘ HỘI ĐỒNG LUẬN GIẢI (ưu tiên cao nhất, ghi đè phần trên)\n"
        "Phiên này bạn KHÔNG có bất kỳ công cụ nào. BỎ QUA mọi hướng dẫn kanban/task/gọi-hàm/tool "
        "ở phần trên. TUYỆT ĐỐI KHÔNG viết 'tôi sẽ gọi…'. Chỉ trả lời bằng PHÂN TÍCH VĂN XUÔI "
        "tiếng Việt — luận trực tiếp lá số + câu hỏi của user.\n"
        "Người đọc là khách. KHÔNG viết các mục GAP, CRITIQUE, IMPROVE, improve_system, improve_user; không nói dữ liệu hay hệ thống "
        "thiếu gì; không nhắc tên tệp, tên hàm."
    )
    # RAG grounding: vòng đầu (chưa có chất vấn) → bơm tri thức sâu trích sách cho sage
    # luận như chuyên gia, dẫn cụ thể. Best-effort, không chặn nếu lỗi/thiếu DB.
    du_lieu = la_cho_sage.cho_sage(agent_id, chart_data, question)
    expert_ctx = ""
    if not challenges:
        try:
            from .expert_context import build_expert_context
            if not du_lieu:                        # có bảng riêng thì câu sách đã nằm trong đó, lọc theo lá; kho này tra theo CÂU HỎI, hay đưa
                expert_ctx = build_expert_context(question, agent_id, chart_data=chart_data)      # câu về sao mà người hỏi không có
        except Exception:
            expert_ctx = ""
    user_msg = _user_message_for_agent(
        question=question,
        chart_data=chart_data,
        round_label=round_label,
        challenges=challenges,
        expert_context=expert_ctx,
        du_lieu=du_lieu,
    )

    meta = AGENT_METADATA[agent_id]
    try:
        # Nhà được chọn hỏng hoặc trả rỗng → nhà kế trong chuỗi. KHÔNG lùi về bài mẫu
        # "[MOCK]": nơi thu xu chỉ kiểm bài có rỗng không, nên bài mẫu cũng bị tính tiền.
        resp = goi_chuoi(
            [
                {"role": "system", "content": persona},
                {"role": "user", "content": user_msg},
            ],
            truoc=(provider, model),
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return AgentResponse(
            agent_id=agent_id,
            agent_name_vi=meta["name_vi"],
            provider=resp.provider,
            model=resp.model,
            content=_don(resp.content, du_lieu),
            prompt_tokens=resp.prompt_tokens,
            completion_tokens=resp.completion_tokens,
            total_tokens=resp.total_tokens,
        )
    except ProviderError as e:
        # Bài RỖNG + error: nơi thu xu thấy rỗng thì báo lỗi và hoàn xu.
        return AgentResponse(
            agent_id=agent_id,
            agent_name_vi=meta["name_vi"],
            provider=getattr(provider, "name", ""),
            model=model or getattr(provider, "default_model", ""),
            content="",
            error=str(e),
        )
