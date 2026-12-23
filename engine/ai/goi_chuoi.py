"""Gọi LLM theo chuỗi nhà cung cấp, dùng cho mọi bài tới tay khách.

Vì sao có tệp này (sự cố đo trên máy chủ thật 2026-12-23): khoá DeepSeek hết hiệu lực, mà
- `run_agent` hễ gặp lỗi là lấy bài mẫu của MockProvider thế vào → luận cung, vận hạn trả về một bài
  có chữ "[MOCK • …]", mà nơi thu xu chỉ kiểm "bài có rỗng không" nên sẽ vẫn tính tiền (dò kho: chưa khách nào dính);
- chuỗi chọn máy của sage không có MiniMax, dù đó là khoá duy nhất còn sống;
- vài mục gọi thẳng DeepSeek, không có đường lùi.

Luật ở đây: nhà nào lỗi, trả RỖNG hay trả lệnh gọi công cụ thì sang nhà kế; hết chuỗi thì hỏi lại một lần nhà vừa viết
hỏng, vẫn hỏng thì ném ProviderError. Không bao giờ trả bài mẫu: nơi gọi
thấy lỗi thì báo lỗi và hoàn xu.
"""
from __future__ import annotations

import json
import logging
import re
import time
from concurrent.futures import ThreadPoolExecutor

from .providers import LLMProvider, LLMResponse, ProviderError

logger = logging.getLogger(__name__)
NGHI_GIUA_HAI_LAN = 2.0  # giây
LOI_CHO_KHACH = "Các máy viết đang không trả lời được, xin thử lại sau ít phút."
# MiniMax bán theo khung năm tiếng, mà máy chủ với máy dev dùng chung một khoá: 22:41 ngày 23/12/2026 khung mở lúc 22:00 đã cạn.
LOI_HET_LUOT = "Máy viết đã hết lượt trong khung giờ này, thường vài giờ nữa mới viết tiếp được. Xin quay lại sau."
_HET_LUOT = re.compile(r"usage limit reached|\(2056\)", re.IGNORECASE)

# MiniMax gần cuối vì viết tiếng Việt kém hơn và tốn phần nghĩ ẩn, nhưng PHẢI có mặt. OpenRouter cuối cùng: mẫu miễn phí,
# hay nghẽn, chỉ đỡ được câu hỏi ngắn lúc không còn nhà nào.
CHUOI = ("deepseek", "gemini", "anthropic", "zai", "minimax", "openrouter")

# Lỗi của khoá / tài khoản: thử lại cũng vậy, gạt nhà này ra tới khi có khoá mới. Quá giờ, 429, 5xx là lỗi nhất thời: KHÔNG
# gạt, vì lúc chỉ còn một nhà sống mà gạt nó thì mọi mục luận chết tới lần khởi động sau.
_LOI_KHOA = re.compile(
    r"HTTP 40[1-4]\b|\b1113\b|api[ _]?key|no api key|authenticat|insufficient|balance|not set\.", re.IGNORECASE)


# Máy viết đôi khi trả LỆNH GỌI CÔNG CỤ thay cho bài (đo trên máy chủ thật 23/12: câu trả lời của hội đồng mở đầu bằng
# "]<]minimax[>[<tool_call>"). Khách đọc phải thứ ấy còn tệ hơn báo lỗi.
_LENH_CONG_CU = re.compile(r"\]<\]minimax\[>\[|</?(?:minimax:)?tool_call>|<invoke name=|<function_calls>", re.IGNORECASE)


def loi_khoa(e: Exception) -> bool:
    return bool(_LOI_KHOA.search(str(e)))


def bai_hong(noi_dung: str) -> str:
    """Lý do bài không dùng được: "bài rỗng", "bài là lệnh gọi công cụ"; dùng được thì trả chuỗi rỗng."""
    if not (noi_dung or "").strip():
        return "bài rỗng"
    return "bài là lệnh gọi công cụ" if _LENH_CONG_CU.search(noi_dung) else ""


class KhongCoMay(LLMProvider):
    """Đứng vào chỗ nhà cung cấp khi không còn nhà nào dùng được: gọi là báo lỗi, thay cho bài mẫu."""

    name = "khong-co-may"
    display_name = "Chưa có máy viết nào dùng được"
    default_model = "khong-co"
    available_models: list[str] = []
    is_configured = False

    def chat(self, *, messages, model=None, temperature=0.6, max_tokens=1500) -> LLMResponse:
        raise ProviderError("Chưa có nhà cung cấp AI nào dùng được: kiểm tra khoá ở tab ⚙️ Cài đặt.")


def _mot_luot(p: LLMProvider, model: str | None, messages: list[dict], temperature: float, max_tokens: int,
              loi: list[str], reg) -> tuple[LLMResponse | None, str]:
    """Một lượt hỏi một nhà. Trả (bài, "") khi dùng được; (None, lý do) khi bài hỏng; (None, "") khi nhà ấy báo lỗi."""
    ten = getattr(p, "name", type(p).__name__)
    try:
        r = p.chat(messages=messages, model=model, temperature=temperature, max_tokens=max_tokens)
    except Exception as e:  # nhà này trục trặc → nhà kế
        loi.append(f"{ten}: {str(e)[:120]}")
        if loi_khoa(e):
            reg.mark_unhealthy(ten, str(e)[:200])
        return None, ""
    vi_sao = bai_hong(getattr(r, "content", "") or "")
    if vi_sao:
        loi.append(f"{ten}: {vi_sao}")
        return None, vi_sao
    if loi:
        logger.warning("goi_chuoi: dùng %s sau khi hỏng: %s", ten, " | ".join(loi))
    return r, ""


def goi_chuoi(messages: list[dict], *, truoc: tuple[LLMProvider, str | None] | None = None,
              chuoi: tuple[str, ...] | list[str] = CHUOI, temperature: float = 0.6,
              max_tokens: int = 1500) -> LLMResponse:
    """Gọi lần lượt tới khi có bài KHÔNG RỖNG. `truoc` = (nhà, model) nơi gọi muốn thử đầu tiên.

    `truoc` là MockProvider thì chỉ gọi đúng nó: đó là lựa chọn rõ ràng của test, không phải đường lùi.
    """
    from .council import sage_model
    from .registry import get_registry

    if truoc is not None and getattr(truoc[0], "name", "") == "mock":
        return truoc[0].chat(messages=messages, model=truoc[1], temperature=temperature, max_tokens=max_tokens)

    reg = get_registry()
    luot: list[tuple[LLMProvider, str | None]] = [truoc] if truoc is not None else []
    for ten in chuoi:
        if ten == "mock":
            continue
        try:
            p = reg.get(ten)
        except KeyError:
            continue
        if getattr(p, "is_configured", False):
            luot.append((p, sage_model(p)))

    loi: list[str] = []
    da_goi: set[tuple[str, str | None]] = set()
    hoi_lai: tuple[LLMProvider, str | None] | None = None
    for p, model in luot:
        ten = getattr(p, "name", type(p).__name__)
        if (ten, model) in da_goi or reg.is_unhealthy(ten):
            continue
        da_goi.add((ten, model))
        r, vi_sao = _mot_luot(p, model, messages, temperature, max_tokens, loi, reg)
        if r is not None:
            return r
        if vi_sao:
            hoi_lai = (p, model)
    if hoi_lai is not None:  # máy vẫn sống, chỉ viết hỏng một lượt (phần nghĩ ẩn ăn hết chỗ): hỏi lại một lần, cho rộng chỗ hơn
        r, _ = _mot_luot(*hoi_lai, messages, temperature, max_tokens * 3 // 2, loi, reg)
        if r is not None:
            return r
    # Chi tiết từng nhà chỉ vào nhật ký máy chủ; câu lỗi có thể hiện thẳng cho khách.
    logger.error("goi_chuoi: mọi nhà cung cấp AI đều hỏng: %s", " | ".join(loi) or "chưa có khoá nào dùng được")
    raise ProviderError(LOI_HET_LUOT if any(_HET_LUOT.search(x) for x in loi) else LOI_CHO_KHACH)


def boc_json(noi_dung: str) -> dict | None:
    """Lấy vật thể JSON trong bài máy viết (có thể bọc ```json hoặc kèm lời dẫn). Không đọc được → None."""
    s = (noi_dung or "").strip()
    dau, cuoi = s.find("{"), s.rfind("}")
    if dau < 0 or cuoi <= dau:
        return None
    s = s[dau:cuoi + 1]
    bot_phay = re.sub(r",(\s*[}\]])", r"\1", s)
    ngoac_thang = bot_phay.replace("“", '"').replace("”", '"').replace("‘", "'").replace("’", "'")
    for thu in (s, bot_phay, ngoac_thang):
        try:
            v = json.loads(thu, strict=False)  # strict=False: máy hay để xuống dòng thật trong chuỗi
        except ValueError:
            continue
        return v if isinstance(v, dict) else None
    return None


def goi_json(system: str, user: str, *, temperature: float = 0.6, max_tokens: int = 1500,
             lan: int = 2) -> tuple[dict, LLMResponse]:
    """Như goi_chuoi nhưng bài phải là một vật thể JSON; đọc không ra thì hỏi lại, hết lượt thì ném ProviderError."""
    messages = [{"role": "system", "content": system},
                {"role": "user", "content": user + "\n\nChỉ trả MỘT vật thể JSON hợp lệ, không kèm chữ nào khác."}]
    loi: ProviderError = ProviderError("Máy viết trả bài không đúng khuôn JSON")
    for i in range(lan):
        try:
            r = goi_chuoi(messages, temperature=temperature, max_tokens=max_tokens)
        except ProviderError as e:  # nhất thời (429, quá giờ): nghỉ một nhịp rồi hỏi lại
            loi = e
            if i + 1 < lan:
                time.sleep(NGHI_GIUA_HAI_LAN)
            continue
        v = boc_json(r.content)
        if v:
            return v, r
    raise loi


def song_song(ham, muc: list) -> list:
    """Chạy `ham` cho từng mục, ba việc một lúc, giữ thứ tự. Một mục hỏng thì cả mẻ báo lỗi (đừng lưu bài thiếu)."""
    with ThreadPoolExecutor(max_workers=3) as ex:
        return list(ex.map(ham, muc))
