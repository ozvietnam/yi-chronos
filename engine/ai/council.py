"""Hội Đồng Tư Vấn Trí Tuệ — multi-agent debate orchestrator.

3-round Socratic flow:

  Round 0 (Triage)    : Trọng tài chọn agents nào tham gia (dựa câu hỏi + chart).
  Round 1 (Independent): Mỗi agent đưa nhận định độc lập.
  Round 2 (Challenge) : Trọng tài chất vấn — tìm mâu thuẫn + đặt câu hỏi khó.
  Round 3 (Response)  : Agents phản hồi chất vấn.
  Round 4 (Synthesis) : Trọng tài tổng hợp + actionable insights.

Storage: each debate session is persisted in SQLite for review/audit.
"""

from __future__ import annotations

import json
import sqlite3
import time
from concurrent.futures import ThreadPoolExecutor
from concurrent.futures import TimeoutError as _FuturesTimeout
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .agents import AgentResponse, run_agent
from .don_bai import bo_muc_noi_bo
from .goi_chuoi import KhongCoMay, goi_chuoi
from .prompt_store import AGENT_IDS, AGENT_METADATA, get_prompt
from .providers import LLMProvider, ProviderError
from .registry import get_registry


def _with_disclaimer(text: str) -> str:
    """Iron #9 — gắn DISCLAIMER (Brahmajāla) vào synthesis cuối, idempotent.
    Lazy import (hermes_guard thuần stdlib, không vòng) — gói an toàn nếu fail."""
    try:
        from engine.hermes_guard import with_disclaimer
        return with_disclaimer(text)
    except Exception:
        return text


# ─── Default agent provider mapping ──────────────────────────────────────────
# Anh có thể override per-agent runtime. Mặc định:
DEFAULT_AGENT_PROVIDER: dict[str, list[str]] = {
    # Đông agents — DeepSeek R1 best for Eastern reasoning, fallback ZAI
    "mai_hoa":  ["deepseek", "zai", "anthropic", "minimax"],
    "luc_hao":  ["deepseek", "zai", "anthropic", "minimax"],
    "lien_hoa": ["deepseek", "zai", "anthropic", "minimax"],
    "tu_vi":    ["deepseek", "zai", "anthropic", "minimax"],
    "bat_tu":   ["deepseek", "zai", "anthropic", "minimax"],
    "ha_lac":   ["deepseek", "zai", "anthropic", "minimax"],
    # Tây agent — Anthropic preferred for psychology, fallback ZAI
    "western":  ["anthropic", "zai", "deepseek", "minimax"],
    "than_so":  ["deepseek", "zai", "anthropic", "minimax"],
    "chieu_dom": ["deepseek", "zai", "anthropic", "minimax"],   # Bắc phái nội tâm (council prefer_reasoning→M3)
    "thiet_ban": ["deepseek", "zai", "anthropic", "minimax"],   # dịch cổ văn điều văn → DeepSeek-Reasoner
}

# Orchestrator (Trọng tài tổng hợp) — MiniMax-M3 chủ lực 2026-06 (reasoning sâu cho
# bước synthesis là output quan trọng nhất user đọc). Anthropic/DeepSeek fallback.
# Orchestrator (Trọng tài: triage + chất vấn + tổng hợp) — deepseek-chat ƯU TIÊN: TIN CẬY +
# chi tiết, KHÔNG flaky như M3 (M3 prompt lớn → <think> ăn token → rỗng/timeout 120s → mock rác).
ORCHESTRATOR_PROVIDER_ORDER: list[str] = ["deepseek", "minimax", "anthropic", "zai"]
ORCHESTRATOR_PREFERRED_MODEL: dict[str, str] = {
    "minimax":   "MiniMax-M3",      # chủ lực — reasoning model, token floor lo <think>
    "anthropic": "claude-opus-4-5-20250929",
    "deepseek":  "deepseek-chat",   # V3 non-reasoning — TIN CẬY cho triage/tổng hợp (R1 flaky token)
    "zai":       "glm-4.5-flash",   # free tier — Council can run without z.ai balance
    "mock":      "mock-v1",
}

# Council SAGE = model NHANH non-reasoning. RAG grounding (expert_context) đã cấp chiều sâu trích
# sách cho sage → KHÔNG cần model reasoning (M3/R1): prompt sage lớn (persona+chart+RAG) làm
# <think> ăn sạch token output → ĐÁP RỖNG (len=0) + chậm + timeout (đo prod 2026-06-24: tu_vi M3
# len=0, chieu_dom timeout>70s → voices=0, council 'chung chung'). Ép model không-think, nhanh.
_SAGE_FAST_MODEL: dict[str, str] = {
    "deepseek":  "deepseek-chat",            # V3 general, non-reasoning, nhanh + giỏi Đông phương
    "zai":       "glm-4.5-flash",            # free, nhanh
    "minimax":   "MiniMax-M2.7-highspeed",   # nghĩ ít
    "anthropic": "claude-haiku-4-5-20251001",
}


def sage_model(provider: "LLMProvider", fallback: str | None = None) -> str:
    """Model KHÔNG-reasoning để sage SINH CÂU TRẢ LỜI trên `provider`.

    NGUỒN SỰ THẬT DUY NHẤT cho việc chọn model đường-trả-lời (quick/council/phê mệnh/
    chiếu đởm/...). Prompt sage lớn (persona + chart + RAG) → model reasoning
    (deepseek-v4-pro, MiniMax-M3, R1) đốt sạch max_tokens vào <think> → content RỖNG
    (đo prod 2026-06-24). Map mỗi provider sang biến thể non-reasoning, nhanh + tin cậy.

    Provider ngoài map (gemini-flash, openrouter glm-air) → default đã non-reasoning →
    trả `fallback` (nếu caller có model riêng) hoặc `provider.default_model`.
    """
    return _SAGE_FAST_MODEL.get(provider.name) or fallback or provider.default_model


_DB_PATH = Path(__file__).resolve().parent.parent.parent / "data" / "ai_council.sqlite3"


def _ensure_db() -> None:
    _DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(_DB_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                question TEXT,
                chart_summary TEXT,
                agents_consulted TEXT,
                round_1_outputs TEXT,
                round_2_challenges TEXT,
                round_3_outputs TEXT,
                final_synthesis TEXT,
                total_tokens INTEGER DEFAULT 0,
                providers_used TEXT,
                duration_ms INTEGER
            )"""
        )


def _save_session(payload: dict) -> int:
    _ensure_db()
    with sqlite3.connect(_DB_PATH) as conn:
        cur = conn.execute(
            """INSERT INTO sessions
               (question, chart_summary, agents_consulted, round_1_outputs,
                round_2_challenges, round_3_outputs, final_synthesis,
                total_tokens, providers_used, duration_ms)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                payload["question"],
                json.dumps(payload.get("chart_summary", {}), ensure_ascii=False)[:2000],
                json.dumps(payload["agents_consulted"], ensure_ascii=False),
                json.dumps(payload["round_1_outputs"], ensure_ascii=False),
                payload.get("round_2_challenges", ""),
                json.dumps(payload.get("round_3_outputs", []), ensure_ascii=False),
                payload["final_synthesis"],
                payload["total_tokens"],
                json.dumps(payload["providers_used"], ensure_ascii=False),
                payload["duration_ms"],
            ),
        )
        return cur.lastrowid


# ─── Data classes ────────────────────────────────────────────────────────────


@dataclass
class CouncilSession:
    """Full record of one council consultation."""

    question: str
    agents_consulted: list[str] = field(default_factory=list)
    round_0_triage_reason: str = ""
    round_1_outputs: list[dict] = field(default_factory=list)   # AgentResponse dicts
    round_2_challenges: str = ""
    round_3_outputs: list[dict] = field(default_factory=list)
    final_synthesis: str = ""
    total_tokens: int = 0
    providers_used: dict[str, str] = field(default_factory=dict)
    duration_ms: int = 0
    session_id: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


# ─── Orchestrator helpers ────────────────────────────────────────────────────


def _get_orchestrator_provider() -> tuple[LLMProvider, str]:
    """Pick first configured Trọng tài provider + preferred model."""
    reg = get_registry()
    for name in ORCHESTRATOR_PROVIDER_ORDER:
        try:
            p = reg.get(name)
            if p.is_configured and not reg.is_unhealthy(name):
                return p, ORCHESTRATOR_PREFERRED_MODEL.get(name, p.default_model)
        except KeyError:
            continue
    may = KhongCoMay()
    return may, may.default_model


def _get_agent_provider(agent_id: str, prefer_reasoning: bool = False) -> tuple[LLMProvider, str]:
    """Pick provider for a specific agent based on preference order.

    prefer_reasoning=True (council premium luận sâu): đẩy MiniMax-M3 lên đầu chuỗi
    (chủ lực). Đường nhanh đồng bộ (run_quick) giữ False → DeepSeek nhanh, KHÔNG để
    M3 (~30-45s) phá UX "trả ngay" / timeout gunicorn.
    """
    reg = get_registry()
    order = DEFAULT_AGENT_PROVIDER.get(agent_id, ["zai", "deepseek", "anthropic", "minimax"])
    if prefer_reasoning:
        order = ["minimax", *[p for p in order if p != "minimax"]]
    p = reg.first_configured(order)
    if p.name == "mock":  # registry hết nhà thật thì đưa bài mẫu; đường của khách phải báo lỗi
        p = KhongCoMay()
    return p, p.default_model


def _orchestrator_triage(
    *,
    provider: LLMProvider,
    model: str,
    question: str,
    chart_summary: dict,
    explicit_agents: list[str] | None = None,
) -> tuple[list[str], str]:
    """Phase 0: Trọng tài chọn agents nào tham gia."""
    if explicit_agents:
        # User has manually picked agents.
        return [a for a in explicit_agents if a in AGENT_IDS], "User chỉ định cụ thể."

    persona = get_prompt("orchestrator")
    agent_metadata_str = "\n".join(
        f"- {aid}: {AGENT_METADATA[aid]['name_vi']} — {AGENT_METADATA[aid]['best_for']}"
        for aid in AGENT_IDS
    )
    user_msg = f"""## PHASE 0 — TRIAGE

Câu hỏi của user:
{question}

Tổng quan chart có sẵn:
```json
{json.dumps(chart_summary, ensure_ascii=False, indent=2)[:1500]}
```

Danh sách agents có thể gọi:
{agent_metadata_str}

Hãy chọn agents nào tham gia tranh luận cho câu hỏi này. Trả về JSON HỢP LỆ:
```json
{{
  "agents_to_consult": ["agent_id_1", "agent_id_2", ...],
  "reason": "Giải thích ngắn 1-2 câu tại sao chọn các agent này."
}}
```

Chọn 2-5 agent là vừa phải. Tránh gọi tất cả 9 trừ khi thực sự cross-domain.
"""

    try:
        resp = goi_chuoi(
            [
                {"role": "system", "content": persona},
                {"role": "user", "content": user_msg},
            ],
            truoc=(provider, model),
            temperature=0.3,
            max_tokens=400,
        )
        content = resp.content
    except ProviderError:
        # Fallback: default to 3 mid agents.
        return ["bat_tu", "tu_vi", "lien_hoa"], "Fallback (provider lỗi)"

    # Try to parse JSON
    selected: list[str] = []
    reason = "(không parse được JSON từ Trọng tài)"
    try:
        # Find JSON block
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1:
            obj = json.loads(content[start:end + 1])
            selected = [a for a in obj.get("agents_to_consult", []) if a in AGENT_IDS]
            reason = obj.get("reason", reason)
    except json.JSONDecodeError:
        pass

    # If parse failed, fall back to default trio.
    if not selected:
        selected = ["bat_tu", "tu_vi", "lien_hoa"]
        reason = f"Fallback (parse fail). Raw: {content[:200]}"

    return selected, reason


# Như TONG_HOP ở dưới: để trong mã. Persona cũ bảo hỏi "tuần nào là window vàng", "ngày nào, hướng nào", tức là ép các môn đoán trước.
CHAT_VAN = """Bạn chủ trì một buổi đọc lá số có nhiều môn cùng ngồi. Việc của bạn lúc này là hỏi lại từng môn cho ra lẽ, không trả lời thay.
Chỉ hỏi về điều họ đã nói: dựa vào đâu trong dữ liệu, hai môn nói khác nhau thì khác ở chỗ nào, câu nào ai nghe cũng thấy đúng.
Không hỏi ngày tháng, không hỏi điều sẽ xảy ra, không hỏi cách cải vận. Mỗi môn một hoặc hai câu, ngắn."""


def _orchestrator_challenge(
    *,
    provider: LLMProvider,
    model: str,
    question: str,
    round_1_outputs: list[AgentResponse],
) -> str:
    """Phase 2: Trọng tài đọc Round 1 → đặt câu hỏi chất vấn."""
    outputs_str = "\n\n---\n\n".join(
        f"### Agent {r.agent_name_vi} ({r.agent_id})\n{r.content}"
        for r in round_1_outputs if not r.error
    )
    user_msg = f"""## PHASE 2 — SOCRATIC CHALLENGE

Câu hỏi user: {question}

Round 1 outputs từ {len(round_1_outputs)} agents:

{outputs_str}

Hãy đọc các nhận định trên + tìm:
1. **Mâu thuẫn** giữa các agent (Đông nói X, Tây nói Y) — cần phán xét.
2. **Sáo ngữ** (agent nào nói chung chung, ai nghe cũng thấy đúng) — hỏi lại điều ấy dựa vào đâu.
3. **Thiếu căn cứ** (ai nói mà không chỉ ra sao, quẻ, câu sách nào trong dữ liệu?) — chất vấn. KHÔNG đòi ngày tháng.

Đặt câu hỏi cụ thể cho từng agent.

Format: Vietnamese prose, không cần JSON.
"""
    try:
        resp = goi_chuoi(
            [
                {"role": "system", "content": CHAT_VAN},
                {"role": "user", "content": user_msg},
            ],
            truoc=(provider, model),
            temperature=0.5,
            max_tokens=1500,   # phản biện kỹ hơn (luận sâu)
        )
        return resp.content
    except ProviderError:
        return ""  # không có lời chất vấn → bỏ vòng 2 và 3, hội đồng vẫn tổng hợp từ vòng 1


# Lời nhắc viết câu trả lời cuối để ngay trong mã, KHÔNG lấy persona "orchestrator": persona ấy sửa được từ ngoài, và trên máy chủ
# từng bị thay bằng lời nhắc của người chia việc Hermes ("không tự trả lời, chỉ tạo task"), nên khách nhận mã chia việc (ADR-0028).
TONG_HOP = """Bạn viết câu trả lời cuối cùng cho một người Việt bình thường vừa hỏi hội đồng các môn mệnh học.

Bạn nhận phần đọc của từng môn. Việc của bạn: gộp lại thành một bài trả lời ĐÚNG câu họ hỏi.

LUẬT:
1. Chỉ dùng điều có trong phần đọc của các môn. Không thêm sao, quẻ, tuổi, ngày, hướng, màu, cách "cải vận" nào khác.
2. Mở bằng hai ba câu trả lời thẳng câu hỏi. Rồi: các môn gặp nhau ở đâu (nói trước, kỹ nhất); môn nào nói khác thì nêu bên cạnh,
   không chọn phe; cuối cùng là hai ba việc làm được ngay. Chỉ có một môn thì bỏ phần so sánh, đừng nói "các môn đồng thuận".
3. Câu sách nào đã có trong phần đọc, kèm tên sách, thì được dẫn lại y nguyên. Không có thì không dẫn, không tự đặt câu cổ.
4. Gọi người hỏi là "bạn". Không viết "theo dữ liệu", "dữ liệu nói rõ".
5. Không đoán trước: không "sẽ giàu", "sẽ ly hôn", không năm tháng gặp nạn. Nói "chỗ này vận hành tốt khi…", "dễ vướng khi…".
6. Thuật ngữ gặp lần đầu thì giải ngay trong ngoặc bằng lời thường.
7. Không nhắc tới agent, vòng, phase, JSON, dữ liệu, hệ thống. Không viết mục nói về thiếu sót của dữ liệu.

Viết văn xuôi tiếng Việt có dấu, chia đoạn, có thể dùng tiêu đề ngắn. Dài 350–700 chữ."""


def _orchestrator_synthesize(
    *,
    provider: LLMProvider,
    model: str,
    question: str,
    round_1_outputs: list[AgentResponse],
    challenges: str,
    round_3_outputs: list[AgentResponse],
) -> str:
    """Phase 4: Trọng tài tổng hợp."""
    r1 = "\n\n".join(
        f"### {r.agent_name_vi}\n{r.content}" for r in round_1_outputs if not r.error
    )
    if not r1:
        return ""  # không sage nào trả lời được thì không có gì để tổng hợp, đừng để Trọng tài tự bịa
    r3 = "\n\n".join(
        f"### {r.agent_name_vi} (phản hồi)\n{r.content}"
        for r in round_3_outputs if not r.error
    )
    user_msg = f"""Câu hỏi của người xem: {question}

=== PHẦN ĐỌC CỦA TỪNG MÔN ===
{r1}
"""
    if challenges and r3:
        user_msg += f"""
=== CÂU HỎI CHẤT VẤN ===
{challenges}

=== CÁC MÔN TRẢ LỜI CHẤT VẤN ===
{r3}
"""
    user_msg += "\nViết câu trả lời cho người xem."
    try:
        resp = goi_chuoi(
            [
                {"role": "system", "content": TONG_HOP},
                {"role": "user", "content": user_msg},
            ],
            truoc=(provider, model),
            temperature=0.5,
            max_tokens=4000,   # LUẬN SÂU: tổng hợp DÀI, CHI TIẾT (async — không tiếc thời gian)
        )
        # Iron #9 (Brahmajāla) — chèn CỨNG DISCLAIMER vào synthesis cuối NGAY tại
        # chokepoint engine, KHÔNG phụ thuộc caller nhớ gắn (api/ai/council/consult
        # gọi thẳng consult_council, không qua hermes_service). Idempotent — nếu
        # caller (hermes_service.run_council) gắn lại cũng không nhân đôi.
        bai = bo_muc_noi_bo(resp.content)
        return _with_disclaimer(bai) if bai else ""
    except ProviderError:
        return ""  # rỗng = hội đồng hỏng: hermes_service hoàn xu, /api/ai/council/consult báo 503


# ─── Parallel round runner (bounded — KHÔNG treo theo sage chậm) ─────────────

SAGE_TIMEOUT_S = 220   # luận sâu (token cao + debate) cần lâu; cap để chống TREO vô hạn (provider kẹt),
                       # KHÔNG phải để nhanh — async chạy ngầm. Sage quá hạn → bỏ, council vẫn tổng hợp.


def _timed_out_response(aid: str) -> AgentResponse:
    meta = AGENT_METADATA.get(aid, {})
    return AgentResponse(agent_id=aid, agent_name_vi=meta.get("name_vi", aid),
                         provider="-", model="-", content="",
                         error=f"timeout >{SAGE_TIMEOUT_S}s")


def _run_round_parallel(selected_agents, run_one, round_label, challenges):
    """Chạy 1 vòng sage SONG SONG 1 đợt (pool đủ rộng) + DEADLINE chung → council
    KHÔNG treo vì 1 sage chậm/provider treo. Sage quá hạn = error response, bỏ qua.
    shutdown(wait=False): trả ngay, không chặn chờ thread sage còn kẹt."""
    import time as _t
    pool = ThreadPoolExecutor(max_workers=min(len(selected_agents), 8))
    try:
        futures = {aid: pool.submit(run_one, aid, round_label, challenges)
                   for aid in selected_agents}
        deadline = _t.monotonic() + SAGE_TIMEOUT_S
        out = []
        for aid in selected_agents:
            remaining = max(0.0, deadline - _t.monotonic())
            try:
                out.append(futures[aid].result(timeout=remaining))
            except _FuturesTimeout:
                out.append(_timed_out_response(aid))
            except Exception as e:   # provider chết bất ngờ → cũng bỏ qua, đừng vỡ council
                out.append(AgentResponse(
                    agent_id=aid, agent_name_vi=AGENT_METADATA.get(aid, {}).get("name_vi", aid),
                    provider="-", model="-", content="", error=str(e)[:120]))
        return out
    finally:
        pool.shutdown(wait=False)


# ─── Top-level orchestrator ──────────────────────────────────────────────────


def consult_council(
    *,
    question: str,
    chart_data: dict,
    chart_summary: dict | None = None,
    explicit_agents: list[str] | None = None,
    parallel: bool = True,
    skip_challenge: bool = False,
    persist: bool = True,
) -> dict:
    """Run full council consultation.

    Args:
        question: User's question (Vietnamese).
        chart_data: Full chart data dict — passed to each agent fully.
        chart_summary: Compact summary for Trọng tài triage (defaults to chart_data).
        explicit_agents: Override Trọng tài's triage; force specific agents.
        parallel: Run Round 1 + Round 3 agent calls in parallel (faster).
        skip_challenge: Skip Round 2/3 (cheaper, less Socratic depth).
        persist: Save session to SQLite for audit.

    Returns: CouncilSession.to_dict()
    """
    t0 = time.time()
    chart_summary = chart_summary if chart_summary is not None else chart_data

    # Phase 0: Triage
    orch_provider, orch_model = _get_orchestrator_provider()
    selected_agents, triage_reason = _orchestrator_triage(
        provider=orch_provider, model=orch_model,
        question=question, chart_summary=chart_summary,
        explicit_agents=explicit_agents,
    )

    session = CouncilSession(
        question=question,
        agents_consulted=selected_agents,
        round_0_triage_reason=triage_reason,
    )

    # Phase 1: Round 1 independent
    def _run_one(aid: str, round_label: str, challenges_text: str | None) -> AgentResponse:
        # Sage dùng model non-reasoning, TIN CẬY (M3/v4-pro reasoning rỗng trên prompt lớn).
        # LUẬN SÂU: max_tokens=3500 → sage viết phân tích DÀI, CHI TIẾT (RAG cấp dẫn chứng sách).
        provider, model = _get_agent_provider(aid)
        model = sage_model(provider, model)
        return run_agent(
            agent_id=aid, provider=provider, model=model,
            question=question, chart_data=chart_data,
            round_label=round_label, challenges=challenges_text,
            max_tokens=3500,
        )

    if parallel and len(selected_agents) > 1:
        round_1 = _run_round_parallel(selected_agents, _run_one, "1", None)
    else:
        round_1 = [_run_one(aid, "1", None) for aid in selected_agents]

    session.round_1_outputs = [r.to_dict() for r in round_1]

    # Phase 2: Challenge + Phase 3: Response (optional)
    round_3: list[AgentResponse] = []
    if not skip_challenge and len(selected_agents) >= 2:
        challenges = _orchestrator_challenge(
            provider=orch_provider, model=orch_model,
            question=question, round_1_outputs=round_1,
        )
        session.round_2_challenges = challenges

        if not challenges:
            round_3 = []
        elif parallel and len(selected_agents) > 1:
            round_3 = _run_round_parallel(selected_agents, _run_one, "3", challenges)
        else:
            round_3 = [_run_one(aid, "3", challenges) for aid in selected_agents]

        session.round_3_outputs = [r.to_dict() for r in round_3]

    # Phase 4: Synthesis
    final = _orchestrator_synthesize(
        provider=orch_provider, model=orch_model,
        question=question, round_1_outputs=round_1,
        challenges=session.round_2_challenges, round_3_outputs=round_3,
    )
    session.final_synthesis = final

    # Bookkeeping
    all_outputs = round_1 + round_3
    session.total_tokens = sum(r.total_tokens for r in all_outputs)
    session.providers_used = {
        r.agent_id: r.provider for r in all_outputs if r.provider
    }
    session.providers_used["orchestrator"] = orch_provider.name
    session.duration_ms = int((time.time() - t0) * 1000)

    # Persist
    if persist:
        try:
            payload = session.to_dict()
            payload["chart_summary"] = chart_summary
            session.session_id = _save_session(payload)
        except Exception:
            pass

    return session.to_dict()


def list_recent_sessions(limit: int = 20) -> list[dict]:
    """Return last N council sessions for audit/review."""
    _ensure_db()
    with sqlite3.connect(_DB_PATH) as conn:
        rows = conn.execute(
            """SELECT id, created_at, question, agents_consulted,
                      total_tokens, providers_used, duration_ms
               FROM sessions ORDER BY id DESC LIMIT ?""",
            (limit,),
        ).fetchall()
    return [
        {
            "id": r[0],
            "created_at": r[1],
            "question": r[2],
            "agents_consulted": json.loads(r[3]),
            "total_tokens": r[4],
            "providers_used": json.loads(r[5]) if r[5] else {},
            "duration_ms": r[6],
        }
        for r in rows
    ]


def get_session(session_id: int) -> dict | None:
    _ensure_db()
    with sqlite3.connect(_DB_PATH) as conn:
        row = conn.execute(
            """SELECT created_at, question, chart_summary, agents_consulted,
                      round_1_outputs, round_2_challenges, round_3_outputs,
                      final_synthesis, total_tokens, providers_used, duration_ms
               FROM sessions WHERE id=?""",
            (session_id,),
        ).fetchone()
    if not row:
        return None
    return {
        "id": session_id,
        "created_at": row[0],
        "question": row[1],
        "chart_summary": json.loads(row[2]) if row[2] else {},
        "agents_consulted": json.loads(row[3]),
        "round_1_outputs": json.loads(row[4]),
        "round_2_challenges": row[5],
        "round_3_outputs": json.loads(row[6]),
        "final_synthesis": row[7],
        "total_tokens": row[8],
        "providers_used": json.loads(row[9]) if row[9] else {},
        "duration_ms": row[10],
    }
