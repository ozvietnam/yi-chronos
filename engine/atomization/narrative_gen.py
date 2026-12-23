"""Narrative generator — Lớp 1 "Chuyện về anh" bằng LLM thay template cứng.

Input: output của render_3_layer (warnings + cross-school atoms).
Output: narrative Việt thuần ~400-600 chữ, cá nhân hóa, IRON RULE #6 enforced.

Cost-aware: DeepSeek chat (~$0.003/call) + cache SQLite theo hash lá số —
cùng lá số chỉ gọi LLM 1 lần.

Built 2026-06-10 (Anh chọn option 2).
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
import time
from pathlib import Path

from engine.tu_vi.cross_school import co_benh_nang, loi_sach
from engine.tu_vi.khop_la import la_tu_input, sat_la
from engine.tu_vi.paradigm.to_hop_cung import CHI_RING

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DB_PATH = PROJECT_ROOT / "data" / "yi_wiki" / "wiki.sqlite3"

# Chuỗi provider cho VĂN DÀI — ưu tiên model SINH NHANH (gemini-2.5-flash):
# xử lý prompt to + bài dài ổn định, không phí token suy luận ẩn. MiniMax-M3
# (reasoning) để CUỐI: với prompt lớn nó ngốn token <think> → trả RỖNG (cạn token)
# hoặc TIMEOUT 120s (bài học 2026-06-23: prompt 11k ký tự → minimax 89s ra rỗng).
# Mục có dạng "nhà" hoặc "nhà:model". 2026-12-23: trên máy chủ, khoá Gemini + DeepSeek hết hiệu lực, OpenRouter bỏ bản
# miễn phí, chỉ còn MiniMax; M3 viết dài thì cạn token hoặc quá giờ → thêm M2.7-highspeed (nghĩ ít) đứng trước M3.
NARRATIVE_PROVIDER_CHAIN = ["gemini", "openrouter", "anthropic", "deepseek", "minimax:MiniMax-M2.7-highspeed", "minimax"]


def _chat_long(messages: list[dict], temperature: float = 0.7,
               chain: list[str] | None = None) -> tuple[str, str]:
    """Sinh văn dài có FALLBACK theo chuỗi provider. Trả (content, 'provider:model').

    Provider lỗi/trả-rỗng → tự nhảy sang provider kế (first_configured chỉ chọn 1,
    KHÔNG tự fallback runtime → tự lo ở đây). MiniMax cần trần token cao; còn lại
    1 lần gọi đủ vì không phí token <think>.
    """
    from engine.ai.registry import get_registry
    reg = get_registry()
    last = ""
    for muc in (chain or NARRATIVE_PROVIDER_CHAIN):
        name, _, model = muc.partition(":")
        prov = reg.first_configured([name])
        if getattr(prov, "name", "") != name:
            continue  # provider này chưa cấu hình / đã đánh dấu hỏng phiên này
        ceilings = (16000, 20000) if name == "minimax" else (8000,)
        broke = False
        for mt in ceilings:
            try:
                resp = prov.chat(messages=messages, model=model or None, temperature=temperature, max_tokens=mt)
            except Exception as e:  # provider trục trặc → sang provider kế
                last = f"{muc}: {str(e)[:80]}"
                broke = True
                break
            content = (resp.content or "").strip()
            if content:
                return content, f"{resp.provider}:{resp.model}"
            last = f"{muc}: rỗng(mt={mt})"
        if broke:
            continue
    raise RuntimeError(f"Mọi provider văn-dài thất bại — {last}")

# Luật viết dùng chung cho ba loại bài. Khách chê dài, khó hiểu, lặp (CEO chuyển lời 12/2026) nên bản này thay câu
# "tận dụng MỌI trích sách" cũ: chọn ít, nói rõ, mỗi ý một lần.
CACH_VIET = """CÁCH VIẾT (người đọc không biết Tử Vi; vi phạm = viết lại):
- Các luật dưới đây chỉ để bạn làm theo, KHÔNG nhắc lại trong bài ("đây không phải chuyện đã biết về anh", "dữ kiện cho thấy").
- Mỗi ý nói ĐÚNG MỘT LẦN. Đoạn sau không nhắc lại ý đoạn trước bằng chữ khác. Hết ý thì dừng.
- Nói bằng việc thường ngày trước, rồi mới nêu gốc. Mỗi đoạn nhắc nhiều nhất MỘT tên sao. Không dùng chữ nghề:
  miếu, hãm, đắc, tam phương, hội chiếu, giáp, đồng cung, chính tinh, sát tinh, cách cục, vô chính diệu, Tứ Hóa.
- Câu ngắn, mỗi câu một ý. Không khen chung chung kiểu câu nào cũng đúng với mọi người.
- Lời sách: giữ đúng ý và đúng con số của sách, kể cả điều khó nghe, nói rõ đó là lời sách ("sách ghi…").
  Không nói nặng thêm, không nói nhẹ đi, không gán cho sách điều dữ kiện không có.
- Không nêu tên cung (Tật Ách, Phúc Đức, Quan Lộc, Tài Bạch…); nói "sức khỏe", "nếp nghĩ", "công việc", "tiền bạc".
- Câu sách kể nhiều trường hợp ("ở Dần thì… ở Thân thì…") thì chỉ lấy đúng trường hợp của lá này.
- Sách có điều kiện ("nếu gặp…") thì giữ điều kiện. Hai sách nói khác nhau thì nêu cả hai.
- Chỉ dùng dữ kiện được đưa. Không bịa sao, tuổi, năm, sở thích, nghề nghiệp, vợ chồng con cái, biến cố.
  Ví dụ đời thường thì viết là ví dụ ("chẳng hạn khi…"), không kể như chuyện đã xảy ra với họ.
- Lời sách về đào hoa, sắc tình: nói là lời sách về sức hút và chuyện giữ ranh giới. KHÔNG viết hay gợi ý rằng họ đang có, sắp
  có người khác, đang giấu ai, hay vợ/chồng họ có lỗi.
- Đúng chính tả tiếng Việt. Không tiêu đề, không gạch đầu dòng, không dấu sao."""

# Iron Rule #6: Tử Vi = đọc đồng dạng, KHÔNG predict cứng
SYSTEM_PROMPT = """Bạn là một thầy Tử Vi hiểu người, đọc lá số để người ta nhận ra chính mình, không đoán số phận.

VIỆC: viết bài "Chuyện về anh/chị", nói người này là người thế nào.

NGUYÊN TẮC:
1. KHÔNG tiên tri: cấm "sẽ giàu/nghèo/thành/bại", cấm "năm X xảy ra Y".
2. Mệnh là việc mình làm với cái tính trời cho: nói tính ấy đang vận hành ra sao, chỗ nào cần rèn.
3. Điểm yếu nói thẳng mà thương, không dọa.

BÀI GỒM 4 ĐOẠN, cả bài 350-450 chữ, xưng anh/chị:
• Đoạn 1 (2-3 câu): người này là mẫu người nào, một nét chính duy nhất, lấy từ sao ở Mệnh.
• Đoạn 2: hai điểm mạnh, mỗi điểm một việc thường ngày cho thấy nó, kèm gốc từ dữ kiện.
• Đoạn 3: một hoặc hai chỗ dễ vấp, kèm lời sách làm chứng.
• Đoạn 4 (2-3 câu): một việc nhỏ làm được ngay, gắn với chỗ dễ vấp ở đoạn 3. Không kết bằng câu triết lý chung.

""" + CACH_VIET + "\n"


# ── MÓN CHÍNH — luận theo CHỦ ĐỀ ĐỜI SỐNG (Anh chốt 2026-06-13 'vào main') ──
CHU_DE_SYSTEM_PROMPT = """Bạn là một thầy Tử Vi hiểu người, đọc lá số để người ta nhận ra chính mình, không đoán số phận.

VIỆC: người đối diện hỏi về MỘT mảng đời (sự nghiệp / tình duyên / tài lộc / sức khỏe / gia đạo). Gộp các dữ kiện
liên quan thành một câu trả lời liền mạch về đúng mảng đó.

NGUYÊN TẮC:
1. KHÔNG tiên tri: cấm "sẽ giàu/nghèo/thành/bại/ly hôn", cấm "năm X xảy ra Y".
2. Mệnh là việc mình làm với cái tính trời cho: "cấu trúc này của anh chạy tốt nhất khi…", không nói "số anh là…".
3. Không nói tên cung kiểu kỹ thuật. Nói "đường công việc", "chuyện vợ chồng", "tiền bạc"…

BÀI GỒM 4 ĐOẠN, cả bài 350-450 chữ, xưng anh/chị:
• Đoạn 1 (2-3 câu): trả lời thẳng, mảng này của người ấy nhìn chung ra sao.
• Đoạn 2: chỗ thuận, kèm gốc từ dữ kiện.
• Đoạn 3: chỗ dễ vướng, kèm lời sách làm chứng.
• Đoạn 4 (2-3 câu): một việc cụ thể làm được, gắn với chỗ dễ vướng. Không kết bằng câu triết lý chung.

""" + CACH_VIET + "\n"


def _sao_phu(la_so_input: dict) -> dict:
    """Phần còn lại của lá số trong khoá bộ nhớ đệm. Trước 2026-12-23 khoá chỉ có chính tinh, nên hai người sinh cùng năm
    mà lệch nhau sáu tháng, sáu giờ (Mệnh, Thân trùng nhau) nhận chung một bài dù phụ tinh khác hẳn."""
    return {k: la_so_input.get(k) for k in ("phu_tinh_per_palace", "tu_hoa", "sao_nho")}


def _chu_de_cache_key(la_so_input: dict, slug: str, feedback: dict | None = None) -> str:
    core = {
        "can": la_so_input.get("can"), "chi": la_so_input.get("chi"),
        "menh": la_so_input.get("menh_palace"), "than": la_so_input.get("than_palace"),
        "cuc": la_so_input.get("cuc"), "gender": la_so_input.get("gender"),
        "ct": la_so_input.get("chinh_tinh_per_palace"),
        "dv": (la_so_input.get("dai_van_hien_tai") or {}).get("cycle_index"),
        "fb": _fb_signature(feedback),
        "chu_de": slug, "pv": "monchinh-v4", "phu": _sao_phu(la_so_input),
    }
    raw = json.dumps(core, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def _compose_chu_de_prompt(chu_de_data: dict, la_so_input: dict, feedback: dict | None = None) -> str:
    """Prompt món chính — chỉ feed dữ kiện các cung liên quan chủ đề."""
    from engine.tu_vi.viet_names import vi_can, vi_chi, vi_star

    gender_vi = "nam" if la_so_input.get("gender") == "M" else "nữ"
    nam_duong = la_so_input.get("birth_year")
    nam_str = f"năm sinh dương lịch {nam_duong}, " if nam_duong else ""
    parts = list(_fb_block(feedback))
    parts += [
        f"## CHỦ ĐỀ HỎI: {chu_de_data['ten']} — góc nhìn: {chu_de_data['goc_nhin']}",
        f"## Lá số: {nam_str}(âm lịch {vi_can(la_so_input['can'])} {vi_chi(la_so_input['chi'])}), "
        f"giới tính {gender_vi}.",
        "⚠ CHỈ dùng số liệu cho sẵn. Không bịa sao/cung, không đổi năm dương lịch. Chưa biết họ đã lập gia đình, có con hay chưa.",
        "",
        "## Các mảng liên quan chủ đề này (đọc gộp thành câu chuyện, KHÔNG kể tên cung):",
    ]
    for cd in chu_de_data.get("cung_data", []):
        nhan = " (mảng TRỌNG TÂM của chủ đề)" if cd.get("la_chinh") else ""
        sao_vi = ", ".join(vi_star(s) for s in cd.get("sao", [])) or "không có chính tinh (vô chính diệu)"
        o = f" (ở cung {vi_chi(cd['chi'])})" if cd.get("chi") else ""
        parts.append(f"\n### {cd['cung_vi']}{o}{nhan} — sao: {sao_vi}")
        for a in cd.get("atoms", []):
            ok, mark = _fb_atom_ok(feedback, a.get("atom_id"))
            if not ok:
                continue
            parts.append(f"- {mark}{vi_star(a['sao'])} ({a['school']}): {a['text']}")

    bo = chu_de_data.get("bo_phu_tinh") or []
    if bo:
        parts.append("\n## Bộ phụ tinh đáng lưu ý (xem theo cặp + thế):")
        for b in bo:
            parts.append(f"- [{b.get('cung_vi','')}] {b.get('ten','')} ({b.get('loai','')}) — {b.get('the_vi','')}")

    th = chu_de_data.get("tu_hoa_lq") or []
    if th:
        HOA_VI = {"hoa_loc": "Hóa Lộc", "hoa_quyen": "Hóa Quyền",
                  "hoa_khoa": "Hóa Khoa", "hoa_ky": "Hóa Kỵ"}
        parts.append("\n## Tứ Hóa rơi vào mảng này (trục động):")
        for t in th:
            parts.append(f"- {HOA_VI.get(t.get('hoa'), t.get('hoa'))}: {vi_star(t.get('star',''))}")

    parts.append(f"\nViết bài luận về '{chu_de_data['ten']}' theo cấu trúc đã cho.")
    return "\n".join(parts)


def generate_chu_de_narrative(chu_de_data: dict, la_so_input: dict, force: bool = False,
                              feedback: dict | None = None) -> dict:
    """Luận 1 món chính theo chủ đề đời sống. Returns {narrative, cached, model}."""
    slug = chu_de_data["slug"]
    cache_key = _chu_de_cache_key(la_so_input, slug, feedback)
    conn = sqlite3.connect(DB_PATH)
    try:
        _ensure_cache_table(conn)
        if not force:
            row = conn.execute(
                "SELECT narrative, model FROM narrative_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
            if row:
                return {"narrative": row[0], "cached": True, "model": row[1]}

        user_prompt = _compose_chu_de_prompt(chu_de_data, la_so_input, feedback)
        msgs = [{"role": "system", "content": CHU_DE_SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}]
        narrative, model = _chat_long(msgs, temperature=0.7)
        conn.execute(
            "INSERT OR REPLACE INTO narrative_cache (cache_key, narrative, model, created_at) VALUES (?, ?, ?, ?)",
            (cache_key, narrative, model, int(time.time())),
        )
        conn.commit()
        return {"narrative": narrative, "cached": False, "model": model}
    finally:
        conn.close()


# ── MÓN SÂU: 2 trụ + xuất xứ (Anh chốt 2026-06-15 'đào sâu - ăn tiếp') ──
CHU_DE_SAU_SYSTEM_PROMPT = """Bạn là một thầy Tử Vi, trình bày cho người đã nghe bài tổng quan về một mảng đời và nay muốn biết SÁCH NÀO nói gì.

NGUYÊN TẮC:
1. KHÔNG tiên tri (cấm "sẽ giàu/nghèo/thành/bại", cấm "năm X xảy ra Y").
2. Mệnh là việc mình làm với cái tính trời cho.
3. Bài này khác bài tổng quan ở NGUỒN: mỗi nhận định quan trọng nói rõ lấy từ sách nào ("Sách 「…」 viết…",
   "Trung Châu phái cho rằng…"), chỉ dùng tên sách có trong dữ kiện.
4. Hai sách cùng nói một điều thì nói đó là chỗ chắc. Hai sách nói khác nhau thì nêu cả hai, không ép về một.

BÀI 500-650 chữ, xưng anh/chị:
• Đoạn 1 (2-3 câu): cốt lõi của mảng đời này theo các sách.
• 3 đoạn giữa: mỗi đoạn một điều quan trọng, có nguồn, giải thích bằng việc thường ngày.
• Đoạn cuối (2-3 câu): một việc cụ thể làm được, rút từ chính các điều trên.

""" + CACH_VIET + "\n"


def _chu_de_sau_cache_key(la_so_input: dict, slug: str, feedback: dict | None = None) -> str:
    core = {
        "can": la_so_input.get("can"), "chi": la_so_input.get("chi"),
        "menh": la_so_input.get("menh_palace"), "than": la_so_input.get("than_palace"),
        "gender": la_so_input.get("gender"), "ct": la_so_input.get("chinh_tinh_per_palace"),
        "fb": _fb_signature(feedback),
        "chu_de": slug, "pv": "monsau-v4", "phu": _sao_phu(la_so_input),
    }
    raw = json.dumps(core, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


def _compose_chu_de_sau_prompt(cd_sau: dict, feedback: dict | None = None) -> str:
    parts = list(_fb_block(feedback))
    parts += [
        f"## CHỦ ĐỀ (luận sâu): {cd_sau['ten']} — góc nhìn: {cd_sau['goc_nhin']}",
        f"Người đọc: {'nam, xưng anh' if cd_sau.get('gender') == 'M' else 'nữ, xưng chị'}. Chưa biết gì về nghề nghiệp, gia cảnh của họ.",
        "⚠ CHỈ dùng dữ kiện dưới. Dẫn nguồn đúng tên sách cho sẵn, KHÔNG bịa.",
        "",
        "## Nguyên liệu 2 trụ (mỗi nhận định kèm XUẤT XỨ — dùng để dẫn nguồn):",
    ]
    for b in cd_sau.get("sao_blocks", []):
        chinh = " ⭐TRỌNG TÂM" if b.get("la_chinh") else ""
        mh = f" [{b['mieu_ham']}]" if b.get("mieu_ham") else ""
        hoi = "🟢 hai trụ HỘI TỤ" if b.get("hoi_tu") else "⚪ một trụ lên tiếng"
        parts.append(f"\n### {b['sao_vi']} tại {b['cung_vi']}{chinh}{mh} — {hoi}")
        for v in b["views"]:
            ok, mark = _fb_atom_ok(feedback, v.get("atom_id"))
            if not ok:
                continue
            src = v.get("xuat_xu") or v.get("phai_code")
            parts.append(f"- {mark}({src}): {v['text']}")

    th = cd_sau.get("to_hop_chinh")
    if th and th.get("total_atoms"):
        from engine.tu_vi.viet_names import vi_chi
        t = th["to_hop"]
        parts.append(f"\n## Tổ hợp tam phương tứ chính cung trọng tâm "
                     f"({', '.join(vi_chi(c) for c in t['tu_chinh']['tu_chinh'])}):")
        for school, atoms in (th.get("schools") or {}).items():
            for a in atoms[:1]:
                vt = a.get("viet_thuan") or a.get("source_quote") or ""
                if vt:
                    parts.append(f"- ({school}): {vt[:200]}")

    parts.append(f"\nViết bài luận SÂU về '{cd_sau['ten']}' theo cấu trúc đã cho, dẫn nguồn tự nhiên.")
    return "\n".join(parts)


def generate_chu_de_sau_narrative(cd_sau: dict, la_so_input: dict, force: bool = False,
                                  feedback: dict | None = None) -> dict:
    """Luận món sâu 2 trụ + xuất xứ. Returns {narrative, cached, model}."""
    cache_key = _chu_de_sau_cache_key(la_so_input, cd_sau["slug"], feedback)
    conn = sqlite3.connect(DB_PATH)
    try:
        _ensure_cache_table(conn)
        if not force:
            row = conn.execute("SELECT narrative, model FROM narrative_cache WHERE cache_key = ?",
                               (cache_key,)).fetchone()
            if row:
                return {"narrative": row[0], "cached": True, "model": row[1]}
        msgs = [{"role": "system", "content": CHU_DE_SAU_SYSTEM_PROMPT},
                {"role": "user", "content": _compose_chu_de_sau_prompt(cd_sau, feedback)}]
        narrative, model = _chat_long(msgs, temperature=0.7)
        conn.execute("INSERT OR REPLACE INTO narrative_cache VALUES (?, ?, ?, ?)",
                     (cache_key, narrative, model, int(time.time())))
        conn.commit()
        return {"narrative": narrative, "cached": False, "model": model}
    finally:
        conn.close()


def generate_gia_vi_questions(gia_vi_atoms: list[dict]) -> list[dict]:
    """Phái mỏng → câu hỏi gợi ý Đúng/Chưa/Không (LLM lật nhận định thành câu hỏi đời thường).

    Returns: [{atom_id, sao_vi, phai, cau_hoi}] — KHÔNG cache (ít, rẻ; câu hỏi nên tươi).
    """
    if not gia_vi_atoms:
        return []
    lines = []
    for i, a in enumerate(gia_vi_atoms):
        lines.append(f"{i}. [sao {a['sao_vi']}, phái {a['phai']}] {a['goi_y_text']}")
    sys = """Bạn là thầy Tử Vi thân thiện. Mỗi dòng dưới là một NHẬN ĐỊNH từ một phái (chưa chắc đúng
với người này). Hãy LẬT mỗi nhận định thành MỘT CÂU HỎI đời thường, nhẹ nhàng, để người xem tự
soi mình rồi trả lời Đúng/Chưa/Không. Câu hỏi phải:
- Ngắn (1 câu), đời thường, KHÔNG dùng thuật ngữ tử vi (không nói tên sao/cung).
- Hỏi về TÍNH CÁCH / THÓI QUEN / TRẢI NGHIỆM có thật của họ, để kiểm chứng.
Trả về JSON array, mỗi phần tử {"i": <số dòng>, "cau_hoi": "<câu hỏi>"}. CHỈ JSON, không giải thích."""
    try:
        txt, _ = _chat_long(
            [{"role": "system", "content": sys},
             {"role": "user", "content": "\n".join(lines)}], temperature=0.6)
    except Exception:
        return []
    # bóc JSON
    m = re.search(r"\[.*\]", txt, re.DOTALL)
    qs = []
    if m:
        try:
            qs = json.loads(m.group(0))
        except Exception:
            qs = []
    out = []
    for q in qs:
        idx = q.get("i")
        if isinstance(idx, int) and 0 <= idx < len(gia_vi_atoms):
            a = gia_vi_atoms[idx]
            out.append({"atom_id": a["atom_id"], "sao_vi": a["sao_vi"],
                        "phai": a["phai"], "cau_hoi": q.get("cau_hoi", "")})
    return out


DUYEN_SYSTEM_PROMPT = """Bạn là một thầy Tử Vi ấm áp, thấu cảm — nói chuyện tình duyên với một người trẻ
đang đi tìm bạn đời (có thể đang sốt ruột vì "ế"). Bạn nhìn lá số họ và nói chuyện như người anh/chị
hiểu đời, vừa thật vừa nâng đỡ.

NGUYÊN TẮC SẮT:
1. KHÔNG bói số phận, KHÔNG phán "sẽ ế/sẽ lấy được". MỆNH LÀ ĐỘNG TỪ: lá số chỉ thiên hướng, duyên do họ vận hành.
2. Giọng đồng cảm, khích lệ CHỦ ĐỘNG — không hù, không buồn hóa. "Ế" không phải lỗi, là "chưa đúng lúc/đúng người".
3. CHỈ dùng dữ kiện cho sẵn (chân dung nửa kia, xu hướng duyên, năm có duyên, tuổi hợp). KHÔNG bịa.
4. Khép lại bằng MỘT lời khuyên hành động cụ thể, ấm.

CẤU TRÚC (Việt thuần, xưng "bạn", ~350-450 chữ, KHÔNG markdown, KHÔNG tiêu đề):
• Mở (2 câu): chạm vào nỗi lòng người đang tìm duyên, nhẹ nhàng.
• Chân dung nửa kia (1 đoạn): vẽ kiểu người hợp với bạn — sống động, để họ "nhận ra" khi gặp.
• Đường duyên của bạn (1 đoạn): vì sao sớm/muộn/kén — nói thật mà thương, kèm cái hay của chính điều đó.
• Cửa sổ + hành động (1 đoạn): năm thuận sắp tới (nếu có) + 1-2 việc nên làm để mở duyên.
• Kết (1 câu): nhắc nhẹ — duyên là khóa trời gài, nhưng tay mình mở.

LƯU Ý: đúng chính tả tiếng Việt, ấm, không sến, không khuôn mẫu."""


def generate_duyen_narrative(duyen: dict) -> dict:
    """Lời văn ấm cho 'Duyên của tôi' (không cache phức tạp — gọi theo nhu cầu)."""
    ck = duyen.get("chan_dung_nua_kia", {})
    dc = duyen.get("duyen_ca_nhan", {})
    nd = duyen.get("nam_co_duyen", {})
    th = duyen.get("tuoi_hop", {})
    parts = [
        f"## Tuổi {duyen.get('tuoi_mu','?')} ({duyen.get('gioi','')}), đang đi tìm bạn đời.",
        "## Chân dung nửa kia (kiểu người hợp):",
    ]
    for m in ck.get("mo_ta", []):
        parts.append(f"- {m}")
    cg = ck.get("con_giap_hop", {})
    parts.append(f"## Con giáp dễ hợp: {', '.join(cg.get('tam_hop', []))}, {cg.get('luc_hop','')}.")
    parts.append(f"## Xu hướng duyên: {dc.get('xu_huong','')}.")
    for t in dc.get("tin_hieu", []):
        parts.append(f"- {t.get('noi_dung','')}")
    nams = [str(x["nam"]) for x in (nd.get("nam_co_duyen") or [])]
    parts.append(f"## Năm có duyên sắp tới: {', '.join(nams) if nams else 'không nổi bật rõ — duyên đến tự nhiên'}.")
    parts.append(f"## Tuổi bạn: {th.get('con_giap','')}.")
    parts.append("\nViết lời tâm tình về duyên cho người này theo cấu trúc đã cho.")
    narrative, model = _chat_long(
        [{"role": "system", "content": DUYEN_SYSTEM_PROMPT},
         {"role": "user", "content": "\n".join(parts)}], temperature=0.8)
    return {"narrative": narrative, "model": model}


def _laso_cache_key(la_so_input: dict, feedback: dict | None = None) -> str:
    """Hash lá số input → cache key ổn định."""
    core = {
        "can": la_so_input.get("can"),
        "chi": la_so_input.get("chi"),
        "menh": la_so_input.get("menh_palace"),
        "than": la_so_input.get("than_palace"),
        "cuc": la_so_input.get("cuc"),
        "gender": la_so_input.get("gender"),
        "ct": la_so_input.get("chinh_tinh_per_palace"), "phu": _sao_phu(la_so_input),
        # Đại vận đổi → narrative phải viết lại (BIẾN)
        "dv": (la_so_input.get("dai_van_hien_tai") or {}).get("cycle_index"),
        # Vòng đời: tuổi/giai đoạn + tín hiệu năm xem đổi → bài khai vị đổi
        "vd": (la_so_input.get("vong_doi") or {}).get("slug"),
        "tuoi": (la_so_input.get("vong_doi") or {}).get("tuoi_mu"),
        "tn": [t.get("loai") for t in (la_so_input.get("tin_hieu_nam") or [])],
        "hl": [h.get("loai") + h.get("vi_tri", "") for h in (la_so_input.get("highlights") or [])],
        "fb": _fb_signature(feedback),  # phản hồi user → bài viết lại sát hơn
        "pv": "khaivi-v7",  # v7 (12/2026): bảng độ sáng mới, câu sách đã lọc theo lá, bài ngắn; bài lưu cũ dựa trên dữ kiện sai
    }
    raw = json.dumps(core, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()[:32]


# ── Khép vòng tự học: feed phản hồi user ngược vào bài (Anh chốt 2026-06-16) ──
def _fb_signature(feedback: dict | None):
    """Chữ ký phản hồi → đổi cache khi user trả lời thêm (bài phải viết lại)."""
    if not feedback:
        return None
    val = feedback.get("validated") or {}
    return {"v": sorted((str(k), v) for k, v in val.items()),
            "tn": len(feedback.get("trai_nghiem") or [])}


def _fb_block(feedback: dict | None) -> list[str]:
    """Khối hướng dẫn cá nhân hóa từ phản hồi user (đặt đầu prompt)."""
    if not feedback:
        return []
    parts = []
    tn = feedback.get("trai_nghiem") or []
    if tn:
        parts.append("## ⭐⭐ NGƯỜI NÀY ĐÃ TỰ KỂ VỀ MÌNH (ưu tiên TUYỆT ĐỐI — dệt vào bài tự "
                     "nhiên, cho thấy thầy NHỚ họ; KHÔNG nhắc lại nguyên văn như vẹt):")
        for t in tn[:10]:
            parts.append(f"- {t}")
    val = feedback.get("validated") or {}
    n_dung = sum(1 for x in val.values() if x == "dung")
    n_khong = sum(1 for x in val.values() if x == "khong")
    if n_dung or n_khong:
        parts.append(f"## Phản hồi đã thu của riêng người này: {n_dung} điều họ XÁC NHẬN đúng "
                     f"(các trích dưới có dấu ✓ → nói CHẮC, làm điểm tựa), {n_khong} điều họ nói "
                     f"KHÔNG đúng (đã LỌC khỏi dữ kiện — tuyệt đối đừng nhắc).")
    if parts:
        parts.append("")
    return parts


def _fb_atom_ok(feedback: dict | None, atom_id) -> tuple[bool, str]:
    """(còn dùng?, prefix). atom user phủ nhận → bỏ; xác nhận → đánh dấu ✓."""
    if not feedback or atom_id is None:
        return True, ""
    ans = (feedback.get("validated") or {}).get(atom_id) \
        or (feedback.get("validated") or {}).get(str(atom_id))
    if ans == "khong":
        return False, ""
    if ans == "dung":
        return True, "✓[user xác nhận ĐÚNG] "
    return True, ""


def _ensure_cache_table(conn: sqlite3.Connection):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS narrative_cache (
            cache_key TEXT PRIMARY KEY,
            narrative TEXT NOT NULL,
            model TEXT,
            created_at INTEGER NOT NULL
        )
    """)


_CUNG_CHAN_DUNG = ("menh", "phu_the", "quan_loc", "tai_bach", "phuc_duc", "thien_di", "no_boc", "tat_ach")


def _goi_ten(sao: str, a: dict) -> bool:
    """Câu có gọi tên sao đang đọc không (thẻ sao do máy gắn có khi rộng hơn câu)."""
    from engine.tu_vi.viet_names import vi_star
    return vi_star(sao).lower() in f"{a.get('source_quote') or ''} {a.get('viet_thuan') or ''}".lower()


def _chon_trich(three_layer: dict, la_so_input: dict, feedback: dict | None = None, tran: int = 12) -> list[tuple[str, str, str, str, str]]:
    """Chọn ít câu sách sát lá nhất: (dấu, sao, cung, phái, lời).

    Thứ tự: khách đã xác nhận đúng → câu nói đúng cấu hình riêng của lá → câu chung. Câu "chưa rõ hợp lá" không đưa cho
    máy viết (máy sẽ kể như chuyện thật), trừ khi khách đã xác nhận. Không lặp câu; mỗi cung và mỗi sao có hạn.
    """
    la, fn_to_chi = la_tu_input(la_so_input), la_so_input.get("fn_to_chi") or {}
    ung = []
    per = (three_layer.get("lop_3_sach_co") or {}).get("per_palace") or {}
    for ic, cung in enumerate(_CUNG_CHAN_DUNG):
        goc = CHI_RING.index(fn_to_chi[cung]) if fn_to_chi.get(cung) in CHI_RING else None
        for sao, cv in ((per.get(cung) or {}).get("cross_views") or {}).items():
            for phai, ds in (cv.get("schools") or {}).items():
                for thu, a in enumerate(ds):
                    if a.get("dieu_kien_khop") is False or not _goi_ten(sao, a):
                        continue
                    ok, dau = _fb_atom_ok(feedback, a.get("atom_id"))
                    kl = a.get("khop_la") or "chung"
                    if not ok or (not dau and (kl == "chua_ro" or not sat_la(a, la, goc))):
                        continue
                    hang = 0 if dau else 1 if kl != "chung" else 2
                    ung.append(((hang, 0 if cung == "menh" else 1, thu, ic), dau, sao, cung, phai, a))
    ung.sort(key=lambda x: x[0])
    ra, da, dem = [], set(), {}
    for _, dau, sao, cung, phai, a in ung:
        loi = loi_sach(a)
        if cung == "tat_ach" and co_benh_nang(loi):
            continue  # lời đoán bệnh nặng vẫn nằm ở phần trích sách, không để máy kể lại trong bài về tính cách
        khoa = re.sub(r"\W+", "", loi.lower())[:60]
        if not loi or khoa in da or dem.get(cung, 0) >= (4 if cung == "menh" else 2) or dem.get((cung, sao, phai), 0) >= 2:
            continue
        da.add(khoa)
        dem[cung] = dem.get(cung, 0) + 1
        dem[(cung, sao, phai)] = dem.get((cung, sao, phai), 0) + 1
        ra.append((dau, sao, cung, phai, loi))
        if len(ra) >= tran:
            break
    return ra


def _compose_user_prompt(three_layer: dict, la_so_input: dict, feedback: dict | None = None) -> str:
    """Compose prompt từ render_3_layer output — chỉ feed dữ kiện thật."""
    from engine.tu_vi.cross_school import SCHOOL_NAMES
    from engine.tu_vi.viet_names import vi_can, vi_chi, vi_star, vi_palace

    la = la_tu_input(la_so_input)
    gender_vi = "nam" if la_so_input.get("gender") == "M" else "nữ"
    nam_duong = la_so_input.get("birth_year")
    nam_str = f"năm sinh dương lịch {nam_duong} " if nam_duong else ""
    parts = list(_fb_block(feedback))
    parts += [
        f"## Lá số: {nam_str}(âm lịch {vi_can(la_so_input['can'])} {vi_chi(la_so_input['chi'])}), "
        f"giới tính {gender_vi}, Mệnh tại {vi_chi(la_so_input['menh_palace'])}, "
        f"Thân tại {vi_chi(la_so_input['than_palace'])}",
        "⚠ CHỈ dùng các số liệu cho sẵn ở đây. TUYỆT ĐỐI không tự suy/đổi năm "
        "dương lịch, không bịa tuổi, không thêm sao/cung ngoài danh sách dưới.",
        "",
    ]

    # VÒNG ĐỜI — quyết định MỞ BÀI chạm vào điều gì (Anh chốt 2026-06-13)
    vd = la_so_input.get("vong_doi")
    if vd:
        if vd["ai_xem"] == "cha_me_xem":
            parts.append(
                f"## ⭐ NGỮ CẢNH NGƯỜI XEM: Đây là lá số một {vd['xung_ho']} ({vd['tuoi_mu']} tuổi) "
                f"— CHA MẸ đang xem cho con. Viết HƯỚNG TỚI CHA MẸ (xưng 'bé/con', gọi người đọc là 'anh chị'). "
                f"Mở bài + trọng tâm: {vd['chu_de']}. "
                f"TUYỆT ĐỐI KHÔNG nói chuyện tình duyên, hôn nhân, sự nghiệp, tài lộc của bé — "
                f"không hợp lứa tuổi. Giọng: ấm áp, trấn an, gợi cách đồng hành cùng con."
            )
        else:
            nhan = " · ".join(la_so_input.get("cung_nhan") or [])
            parts.append(
                f"## ⭐ NGỮ CẢNH NGƯỜI XEM: {vd['xung_ho']} {vd['tuoi_mu']} tuổi, giới {gender_vi} — "
                f"người ở tuổi này HAY bận tâm: {vd['chu_de']}. "
                f"Câu mở đầu chạm vào MỘT điều trong đó, điều hợp với nét chính của lá nhất, không kể cả danh sách, không nêu số tuổi. "
                f"⚠ Đây là điều hay gặp ở lứa tuổi, KHÔNG phải chuyện đã biết về người này: chưa biết họ có vợ/chồng, có con, có "
                f"cháu, đang đi làm hay nghỉ. Không viết như thể đã biết."
                + (f" Mảng nên ưu tiên khi chọn ý: {nhan}." if nhan else "")
                + f" Xưng '{vd['xung_ho']}'."
            )
        bn = la_so_input.get("buoc_ngoat_nhac")
        if bn:
            parts.append(f"## Bước ngoặt (mời khảo sát đúng/sai để tăng tin): {bn}")
        for th in (la_so_input.get("tin_hieu_nam") or []):
            parts.append(f"## Tín hiệu năm xem [{th['sac_thai']}]: {th['nhac']}")
        if la_so_input.get("tin_hieu_nam"):
            parts.append("⚠ Tín hiệu năm: nhiều nhất MỘT câu, đặt ở đoạn cuối, không mở bài bằng nó, nói là lệ xưa hay sách xưa, không hù dọa.")
        parts.append("")

    # ĐIỂM NỔI BẬT toàn lá (engine quét) — kể ƯU TIÊN, đây là cái đắt nhất của riêng người này
    # Mục chỉ báo "nên để ý mảng này" không có nội dung: đưa vào thì máy tự bịa phần còn lại, nên bỏ.
    hls = [h for h in (la_so_input.get("highlights") or []) if h.get("loai") not in ("bo_phu_tinh", "cung_ruc", "cung_nang")]
    if hls:
        parts.append("## ⭐ ĐIỂM NỔI BẬT của lá số này (nét riêng nhất; chọn một hoặc hai, đừng kể dàn trải):")
        for h in hls:
            parts.append(f"- [{h['vi_tri']}] {h['mo_ta']}")
        parts.append("")

    parts.append("## Dữ kiện paradigm (engine tính):")
    for w in three_layer.get("warnings", []):
        if w["type"] == "ba_vong":
            continue  # việc hậu trường, không nói gì về con người
        parts.append(f"- [{w['type']}] {w['msg']}")

    # Trạng thái miếu-hãm từng chính tinh (Việc 2)
    star_levels = three_layer.get("star_levels") or {}
    if star_levels:
        parts.append("")
        parts.append("## Trạng thái miếu-hãm (đối chiếu bảng — chỉ luận theo trạng thái THẬT này):")
        parts.append(", ".join(f"{vi_star(s)} {info['level']} ({vi_chi(info['palace_chi'])})"
                               for s, info in star_levels.items()))

    parts.append("")
    parts.append("## Lời sách về các sao của người này (đã lọc theo lá; chọn vài câu sát nhất, không cần dùng hết):")
    for dau, sao, cung, phai, loi in _chon_trich(three_layer, la_so_input, feedback):
        parts.append(f"- {dau}{vi_star(sao)} × {vi_palace(cung)} ({SCHOOL_NAMES.get(phai, phai)}): {loi}")

    # Tứ Hóa — trục động của lá số (Lộc/Quyền/Khoa/Kỵ đóng cung nào)
    tu_hoa = la_so_input.get("tu_hoa") or []
    if tu_hoa:
        HOA_VI = {"hoa_loc": "Hóa Lộc", "hoa_quyen": "Hóa Quyền",
                  "hoa_khoa": "Hóa Khoa", "hoa_ky": "Hóa Kỵ"}
        parts.append("")
        parts.append("## Tứ Hóa (năm sinh):")
        for t in tu_hoa:
            fn = t.get("palace_fn")
            pal_vi = vi_palace(fn) if fn else vi_chi(t.get("palace_chi", ""))
            parts.append(
                f"- {HOA_VI.get(t['hoa'], t['hoa'])}: {vi_star(t['star'])} "
                f"tại cung {pal_vi}"
            )

    # Bộ phụ tinh + THẾ tại cung Mệnh (đồng/giáp/hội/xung chiếu)
    menh_chi = la_so_input.get("menh_palace")
    bo_menh = ((three_layer.get("lop_3_sach_co") or {}).get("bo_phu_tinh_per_palace") or {}).get(menh_chi)
    if bo_menh:
        parts.append("")
        parts.append("## Bộ phụ tinh quanh cung Mệnh (xem theo cặp + thế, không lẻ):")
        for bo in [b for b in bo_menh if any(a.get("sat_la") for ds in (b.get("schools") or {}).values() for a in ds)][:4]:
            cap = "đủ cặp" if bo["du_cap"] else "lẻ"
            parts.append(f"- {bo['ten']} ({bo['loai']}) — {bo['the_vi']}, {cap}")
            for school, a in [(sc, x) for sc, ds in (bo.get("schools") or {}).items() for x in ds if x.get("sat_la")][:2]:
                vt = loi_sach(a)
                if vt:
                    parts.append(f"  · ({SCHOOL_NAMES.get(school, school)}) {vt}")

    # Cách cục có tên riêng — máy match chính xác điều kiện
    named = (three_layer.get("lop_3_sach_co") or {}).get("cach_cuc_named") or []
    if named:
        parts.append("")
        parts.append("## Cách cục có tên trong lá số (máy match điều kiện chính xác):")
        for cc in [c for c in named if not c.get("bi_pha")][:3]:
            parts.append(f"- {cc['ten']}: {cc['dieu_kien']}" + (f" Sách ghi: «{cc['loi_sach']}» ({cc['nguon']})" if cc.get("loi_sach") else ""))
            for school, atoms in (cc.get("schools") or {}).items():
                for a in [x for x in atoms if sat_la(x, la, None)][:1]:
                    vt = loi_sach(a)
                    if vt:
                        parts.append(f"  · ({SCHOOL_NAMES.get(school, school)}) {vt}")

    # Tổ hợp cung Mệnh (tam phương tứ chính / giáp / mượn sao) — chống luận máy móc
    menh_chi = la_so_input.get("menh_palace")
    th = (three_layer.get("lop_3_sach_co", {}).get("to_hop_per_palace") or {}).get(menh_chi)
    if th and th.get("total_atoms"):
        t = th["to_hop"]
        parts.append("")
        parts.append(
            f"## Tổ hợp cung Mệnh (tam phương tứ chính: "
            f"{', '.join(vi_chi(c) for c in t['tu_chinh']['tu_chinh'])}):"
        )
        if t["muon_sao"]["vo_chinh_dieu"] and t["muon_sao"]["borrowed_from"]:
            parts.append(
                f"- Mệnh vô chính diệu, mượn sao từ {vi_chi(t['muon_sao']['borrowed_from'])}: "
                f"{', '.join(vi_star(s) for s in t['muon_sao']['stars'])}"
            )
        shown_th = 0
        for school, atoms in th.get("schools", {}).items():
            for a in [x for x in atoms if sat_la(x, la, CHI_RING.index(menh_chi))][:1]:
                if shown_th >= 2:
                    break
                vt = loi_sach(a)
                if vt:
                    parts.append(f"- ({SCHOOL_NAMES.get(school, school)}): {vt}")
                    shown_th += 1

    # Đại vận hiện tại (BIẾN) — Việc 3 (đọc từ three_layer: đã áp mượn sao nếu vô chính diệu)
    dv = (three_layer.get("lop_3_sach_co") or {}).get("dai_van_hien_tai") \
        or la_so_input.get("dai_van_hien_tai")
    if dv:
        sao_txt = ", ".join(vi_star(s) for s in (dv.get("stars") or []))
        if dv.get("vo_chinh_dieu") and sao_txt:
            sao_txt = f"vô chính diệu, mượn sao đối cung: {sao_txt}"
        elif sao_txt:
            sao_txt = f"sao tọa vận: {sao_txt}"
        else:
            sao_txt = "cung vận vô chính diệu"
        parts.append("")
        parts.append(
            f"## Đại vận hiện tại: vận {dv['cycle_index']} "
            f"(tuổi {dv['start_age']}-{dv['end_age']}, đang tuổi mụ {dv['age_mu']}), "
            f"cung {vi_chi(dv['chi'])} — {sao_txt}"
        )
        parts.append(
            "Lưu ý: cung đại vận luận như Mệnh tạm 10 năm — kết hợp CƠ (lá số gốc) "
            "với BIẾN (vận đang đi), không phán cứng."
        )

    parts.append("")
    parts.append("Viết narrative 'Chuyện về anh/chị' theo nguyên tắc đã cho.")
    return "\n".join(parts)


def generate_narrative(three_layer: dict, la_so_input: dict, force: bool = False,
                       feedback: dict | None = None) -> dict:
    """Generate (hoặc lấy cache) narrative Lớp 1.

    Returns: {narrative, cached, model}
    """
    cache_key = _laso_cache_key(la_so_input, feedback)

    conn = sqlite3.connect(DB_PATH)
    try:
        _ensure_cache_table(conn)
        if not force:
            row = conn.execute(
                "SELECT narrative, model FROM narrative_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
            if row:
                return {"narrative": row[0], "cached": True, "model": row[1]}

        # LLM — chuỗi fallback văn-dài (gemini trước, MiniMax cuối)
        user_prompt = _compose_user_prompt(three_layer, la_so_input, feedback)
        msgs = [{"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt}]
        narrative, model = _chat_long(msgs, temperature=0.7)

        conn.execute(
            "INSERT OR REPLACE INTO narrative_cache (cache_key, narrative, model, created_at) VALUES (?, ?, ?, ?)",
            (cache_key, narrative, model, int(time.time())),
        )
        conn.commit()
        return {"narrative": narrative, "cached": False, "model": model}
    finally:
        conn.close()
