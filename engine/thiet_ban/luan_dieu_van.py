"""Dịch điều văn Thiết Bản (cổ văn Hán) → Việt + lời bình, qua sage `thiet_ban`.

Điều văn CỐ ĐỊNH → dịch 1 lần, CACHE theo CÂU (`thiet_ban_luan_cau`: số điều + chữ Hán). Không cache theo số trần: hai bản
sách có câu khác nhau ở cùng một số, và câu của một số có thể được sửa (ADR-0013); cache theo số thì lời dịch cũ nằm dưới câu mới,
lần sau instant + không tốn LLM. Persona Hermes-quản-lý (`prompt_store get_prompt('thiet_ban')`),
provider qua council `_get_agent_provider` (DeepSeek-Reasoner ưu tiên cho cổ văn). Dual-driver.

Paradigm Iron #6/#8: dịch trung thực + lời bình đọc-đồng-dạng (mệnh là động từ), KHÔNG predict.
"""
from __future__ import annotations

import json
import re
import time

from sqlalchemy import bindparam, text

from engine.db import session_scope

_DDL = """
CREATE TABLE IF NOT EXISTS thiet_ban_luan_cau (
    so          BIGINT NOT NULL,
    zh          TEXT NOT NULL,
    dich        TEXT,
    binh        TEXT,
    model       TEXT,
    created_at  BIGINT,
    PRIMARY KEY (so, zh)
)
"""
_CHUNK = 8   # số điều văn mỗi lần gọi LLM (tránh output truncate)


def _ensure(conn) -> None:
    conn.execute(text(_DDL))


def _cau(zh: str) -> str:
    """Chữ Hán của câu, bỏ dấu câu: hai lần gọi khác dấu phẩy vẫn là một câu."""
    return re.sub(r"[^\u3400-\u9fff]", "", zh or "") or (zh or "").strip()


def _cached(cau: dict[int, str]) -> dict[int, dict]:
    if not cau:
        return {}
    with session_scope(service=True) as conn:
        _ensure(conn)
        q = text("SELECT so, zh, dich, binh FROM thiet_ban_luan_cau WHERE so IN :sos").bindparams(
            bindparam("sos", expanding=True))
        rows = conn.execute(q, {"sos": list(cau)}).fetchall()
    return {int(r[0]): {"dich": r[2], "binh": r[3], "cached": True} for r in rows if r[1] == cau[int(r[0])]}


def _save(fresh: dict[int, dict], cau: dict[int, str]) -> None:
    if not fresh:
        return
    now = int(time.time())
    with session_scope(service=True) as conn:
        _ensure(conn)
        for so, v in fresh.items():
            conn.execute(text("DELETE FROM thiet_ban_luan_cau WHERE so=:s AND zh=:z"), {"s": so, "z": cau[so]})
            conn.execute(text(
                "INSERT INTO thiet_ban_luan_cau (so, zh, dich, binh, model, created_at) "
                "VALUES (:s, :z, :d, :b, :m, :t)"),
                {"s": so, "z": cau[so], "d": v.get("dich", ""), "b": v.get("binh", ""),
                 "m": v.get("model", ""), "t": now})


def _parse_array(content: str) -> list[dict]:
    """Tách JSON array từ output LLM (chịu được preamble/markdown fence)."""
    if not content:
        return []
    s = content.find("[")
    e = content.rfind("]")
    if s == -1 or e == -1 or e < s:
        return []
    try:
        arr = json.loads(content[s:e + 1])
        return arr if isinstance(arr, list) else []
    except json.JSONDecodeError:
        return []


def _translate_chunk(items: list[dict]) -> dict[int, dict]:
    from engine.ai.prompt_store import get_prompt
    from engine.ai.council import _get_agent_provider

    persona = get_prompt("thiet_ban")
    provider, model = _get_agent_provider("thiet_ban")
    payload = [{"so": it["so"], "zh": it["zh"], "ngu_canh": it.get("ngu_canh", "")} for it in items]
    user_msg = ("Dịch + lời bình các điều văn Thiết Bản sau. Trả JSON array thuần:\n"
                + json.dumps(payload, ensure_ascii=False))
    resp = provider.chat(
        messages=[{"role": "system", "content": persona},
                  {"role": "user", "content": user_msg}],
        model=model, temperature=0.4, max_tokens=4000)
    out: dict[int, dict] = {}
    for o in _parse_array(resp.content):
        try:
            out[int(o["so"])] = {"dich": (o.get("dich") or "").strip(),
                                 "binh": (o.get("binh") or "").strip(),
                                 "model": resp.model, "cached": False}
        except (KeyError, ValueError, TypeError):
            continue
    return out


def luan_dieu_van(items: list[dict], *, force: bool = False) -> dict:
    """items: [{so:int, zh:str, ngu_canh?:str}]. Trả {"luan": {so: {dich, binh, cached}}}.

    Chỉ dịch điều văn có `zh`. Cache theo số + câu; cache-miss → gọi sage theo chunk."""
    valid = [it for it in items if it.get("zh") and it.get("so") is not None]
    cau = {int(it["so"]): _cau(it["zh"]) for it in valid}
    result = {} if force else _cached(cau)
    todo = [it for it in valid if int(it["so"]) not in result]

    fresh_all: dict[int, dict] = {}
    n_fail = 0
    for i in range(0, len(todo), _CHUNK):
        chunk = todo[i:i + _CHUNK]
        try:
            got = _translate_chunk(chunk)
        except Exception:
            got = {}                 # 1 chunk lỗi không chặn chunk khác / phần đã cache
        got = {so: v for so, v in got.items() if so in cau}      # LLM trả số lạ thì bỏ
        if got:
            fresh_all.update(got)
        else:
            n_fail += len(chunk)
    if fresh_all:
        _save(fresh_all, cau)
        result.update(fresh_all)
    out = {"luan": {str(k): v for k, v in result.items()},
           "translated": len(fresh_all), "from_cache": len(result) - len(fresh_all)}
    # Surface lỗi: có điều văn cần dịch nhưng KHÔNG dịch được điều nào (provider lỗi/chưa cấu
    # hình) → báo rõ để UI hiện thông báo thay vì im lặng rỗng.
    if n_fail and not fresh_all:
        out["error"] = "Sage dịch thất bại — provider LLM lỗi hoặc chưa cấu hình key. Thử lại sau."
    elif n_fail:
        out["partial_failed"] = n_fail
    return out
