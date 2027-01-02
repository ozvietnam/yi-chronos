"""API router — Thiết Bản Thần Số tra cứu điều văn (tầng A).

Public read-only (dữ liệu sách cổ, không chứa thông tin người dùng).
Design: docs/design/engine-hoang-cuc-thiet-ban-2026-06-10.md
"""
from __future__ import annotations

import logging
from typing import Callable, Literal, TypeVar
from zoneinfo import ZoneInfoNotFoundError

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field, field_validator

from api.schemas import normalize_gender_nfc

from engine.thiet_ban import METHOD_ID, SOURCE_REF
from engine.thiet_ban import verses as V
from engine.thiet_ban.ban_dich import _load_overrides, chuan_hoa_zh
from engine.thiet_ban.van_nien import loc_va_chuyen_khung_dieu_van

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/thiet-ban", tags=["thiet-ban"])
_T = TypeVar("_T")


def _strip_internal_thiet_ban_keys(obj):
    if isinstance(obj, dict):
        has_phap = "phap" in obj
        out = {}
        for k, v in obj.items():
            target_k = "phap" if k == "_phap" and not has_phap else k
            out[target_k] = _strip_internal_thiet_ban_keys(v)
        return out
    if isinstance(obj, list):
        return [_strip_internal_thiet_ban_keys(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_strip_internal_thiet_ban_keys(v) for v in obj)
    return obj


_MISSING_VERSE_VI = (
    "Điều văn số này để trống trong bản gốc hoặc chưa có bản dịch công khai; chỉ hiển thị số gốc."
)
_MISSING_VI_WITH_ZH = (
    "Điều văn số này chưa có bản dịch công khai; chỉ hiển thị nguyên văn và số gốc."
)
_MISSING_SEQ_VI = (
    "Chưa xác định số điều văn tương ứng cho mục này trong bảng tra công khai."
)
_PUBLIC_CONF_LABELS = {
    "mineru-only": "ban_quet_don",
    "uncertain-qwen": "can_doi_chieu_them",
}
_PUBLIC_DO_TIN_LABELS = {
    "mineru-only": "bản quét đơn (chưa đối chiếu thêm)",
    "uncertain-qwen": "cần đối chiếu thêm với bản gốc",
}
_TRAD_LABEL_TRANSLATION = str.maketrans({
    "图": "圖",
    "阳": "陽",
    "阴": "陰",
    "宫": "宮",
    "龙": "龍",
    "马": "馬",
    "鸡": "雞",
    "猪": "豬",
    "发": "發",
    "开": "開",
    "闭": "閉",
    "复": "復",
    "临": "臨",
    "壮": "壯",
    "观": "觀",
    "剥": "剝",
    "遁": "遯",
    "数": "數",
    "务": "務",
    "动": "動",
    "忆": "憶",
    "滞": "滯",
    "禄": "祿",
    "离": "離",
    "绍": "紹",
    "肾": "腎",
    "萨": "薩",
    "问": "問",
    "鲁": "魯",
    "条": "條",
    "后": "後",
    "兑": "兌",
    "丰": "豐",
    "师": "師",
    "过": "過",
    "变": "變",
})
_TRAD_TEXT_FIELDS = frozenset({
    "nguon",
    "nhom_khac",
    "thap_nhi_tich_quai",
    "ngu_am",
    "marker",
    "chu_cai",
    "cung",
    "dieu_van_chuan",
    "ghi_chu",
})
_TRAD_LIST_FIELDS = frozenset({"khop"})


def _to_trad_label(value: str) -> str:
    return value.translate(_TRAD_LABEL_TRANSLATION)


def _normalize_public_tb_trad(obj):
    """Chuẩn hóa nhãn hiển thị Hán giản thể → phồn thể và ẩn nhãn độ tin nội bộ ở biên HTTP.

    Không chạm nguyên văn cổ (`dieu_van`, `zh`, `dieu_van_corpus`) hay tên khóa dict để bảo toàn
    đối chiếu `ban_dich_bo_sung.json` và cache `thiet_ban_luan_cau`.
    """
    if isinstance(obj, dict):
        out = {}
        for k, v in obj.items():
            if k in _TRAD_TEXT_FIELDS and isinstance(v, str):
                out[k] = _to_trad_label(v)
            elif k in _TRAD_LIST_FIELDS and isinstance(v, list):
                out[k] = [_to_trad_label(x) if isinstance(x, str) else x for x in v]
            elif k == "confidence" and isinstance(v, str):
                out[k] = _PUBLIC_CONF_LABELS.get(v, v)
            elif k == "do_tin" and isinstance(v, str):
                out[k] = _PUBLIC_DO_TIN_LABELS.get(v, v)
            else:
                out[k] = _normalize_public_tb_trad(v)
        return out
    if isinstance(obj, list):
        return [_normalize_public_tb_trad(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_normalize_public_tb_trad(v) for v in obj)
    return obj


def _fill_missing_vi_dieu_van(obj):
    """Điền nhãn fallback tiếng Việt ở biên HTTP cho mục điều văn `{so, dieu_van, vi}` hoặc `{seq_no, zh, vi}` thiếu bản dịch.

    Giữ nguyên `None` ở tầng engine (ADR-0013, `trang_hoi_tu.py`) và tuyệt đối không bịa điều văn cổ.
    """
    if isinstance(obj, dict):
        out = {k: _fill_missing_vi_dieu_van(v) for k, v in obj.items()}
        if "so" in out and "dieu_van" in out and "vi" in out:
            raw_vi = out.get("vi")
            if not (isinstance(raw_vi, str) and raw_vi.strip()):
                if out.get("so") is None:
                    out["vi"] = _MISSING_SEQ_VI
                else:
                    has_zh = bool(str(out.get("dieu_van") or "").strip())
                    out["vi"] = _MISSING_VI_WITH_ZH if has_zh else _MISSING_VERSE_VI
        elif "seq_no" in out and "zh" in out and "vi" in out:
            raw_vi = out.get("vi")
            if not (isinstance(raw_vi, str) and raw_vi.strip()):
                has_zh = bool(str(out.get("zh") or "").strip())
                out["vi"] = _MISSING_VI_WITH_ZH if has_zh else _MISSING_VERSE_VI
        return out
    if isinstance(obj, list):
        return [_fill_missing_vi_dieu_van(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_fill_missing_vi_dieu_van(v) for v in obj)
    return obj


_CURATED_FRAMED_MARKER = "(chỉ là ghi chép cổ tham chiếu, không coi là điềm báo cố định)."
_CURATED_CORPORA = ("thiet-ban-than-so", "thiet-ban-than-so-tujie")


def _is_curated_framed_vi(seq_no, zh, vi: str) -> bool:
    """Bảo toàn bản dịch đã biên tập & gắn khung sẵn từ `ban_dich_bo_sung.json` (Ca 396)."""
    if _CURATED_FRAMED_MARKER not in vi:
        return False
    vi_low = vi.lower()
    if "nữ mệnh bất hạnh" in vi_low or "nam mệnh bất hạnh" in vi_low:
        return False
    if isinstance(seq_no, (bool, float)):
        return False
    try:
        key_seq = int(seq_no)
    except (TypeError, ValueError):
        return False
    zh_norm = chuan_hoa_zh(zh if isinstance(zh, str) else "")
    if not zh_norm:
        return False
    vi_s = vi.strip()
    overrides = _load_overrides()
    for corpus in _CURATED_CORPORA:
        entry = overrides.get((corpus, key_seq))
        if entry and entry[0] == zh_norm and entry[1] == vi_s:
            return True
    return False


def _reframe_public_vi_dieu_van(obj):
    """Chuyển khung nhân văn các điều văn tang chế/bất hạnh ở biên HTTP công khai.

    Dùng chung `loc_va_chuyen_khung_dieu_van` với `luu-nien-so` (`gender=None` để không lọc bỏ
    bản ghi tra cứu cổ văn theo giới tính), giữ nguyên nguyên văn `zh`/`dieu_van`, và không ghi đè
    các bản dịch đã biên tập & gắn khung sẵn từ `ban_dich_bo_sung.json` (Ca 396).
    """
    if isinstance(obj, dict):
        out = {k: _reframe_public_vi_dieu_van(v) for k, v in obj.items()}
        if "seq_no" in out and "zh" in out and "vi" in out:
            raw_vi = out.get("vi")
            if isinstance(raw_vi, str) and raw_vi.strip():
                if not _is_curated_framed_vi(out.get("seq_no"), out.get("zh"), raw_vi):
                    vi_clean, _ = loc_va_chuyen_khung_dieu_van(raw_vi, gender=None, zh=out.get("zh"))
                    if vi_clean is not None:
                        out["vi"] = vi_clean
        elif "so" in out and "dieu_van" in out and "vi" in out:
            raw_vi = out.get("vi")
            if isinstance(raw_vi, str) and raw_vi.strip():
                if not _is_curated_framed_vi(out.get("so"), out.get("dieu_van"), raw_vi):
                    vi_clean, _ = loc_va_chuyen_khung_dieu_van(raw_vi, gender=None, zh=out.get("dieu_van"))
                    if vi_clean is not None:
                        out["vi"] = vi_clean
        return out
    if isinstance(obj, list):
        return [_reframe_public_vi_dieu_van(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_reframe_public_vi_dieu_van(v) for v in obj)
    return obj


def _clean_public_tb(obj):
    return _fill_missing_vi_dieu_van(
        _reframe_public_vi_dieu_van(
            _normalize_public_tb_trad(_strip_internal_thiet_ban_keys(obj))
        )
    )


def _run_thiet_ban(label: str, fn: Callable[[], _T]) -> _T:
    try:
        return _normalize_public_tb_trad(_strip_internal_thiet_ban_keys(fn()))
    except (ValueError, ZoneInfoNotFoundError, KeyError, OverflowError):
        raise HTTPException(status_code=400, detail=f"Tham số không hợp lệ cho {label}.")
    except Exception as exc:
        logger.warning("Lỗi nội bộ Thiết Bản (%s, %s)", label, type(exc).__name__)
        raise HTTPException(status_code=500, detail=f"Không thể tính {label} lúc này.")


class LapSoRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    gender: Literal["nam", "nữ"] = Field("nam", description="nam | nữ")
    timezone: str = "Asia/Ho_Chi_Minh"
    max_age: int = Field(80, ge=1, le=108)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


def _strip_empty_dieu_van(ban_menh: dict) -> dict:
    """Lược bỏ các dòng điều văn rỗng cả Hán lẫn Việt (vd #2180) ở biên HTTP công khai.

    Giữ nguyên hợp đồng nội bộ của `engine/thiet_ban/lap_so.py` cho các công cụ đối chiếu kho.
    """
    if not isinstance(ban_menh, dict):
        return ban_menh
    dv = ban_menh.get("ban_menh_dieu_van")
    if not isinstance(dv, dict) or not isinstance(dv.get("muc"), list):
        return ban_menh
    non_empty = [
        m for m in dv["muc"]
        if isinstance(m, dict) and (str(m.get("dieu_van") or "").strip() or str(m.get("vi") or "").strip())
    ]
    out = dict(ban_menh)
    if non_empty:
        out["ban_menh_dieu_van"] = {**dv, "muc": non_empty}
    else:
        out["ban_menh_dieu_van"] = None
        out["ghi_chu"] = (
            "Bản luận CỐ ĐỊNH theo giờ SINH (THỂ) — để quan sát đúng/sai. "
            "Chưa có điều văn đối chiếu trong kho công cộng cho lá số này."
        )
    return out


@router.post("/lap-so")
def thiet_ban_lap_so(req: LapSoRequest) -> dict:
    """Lập số Thiết Bản TỪ GIỜ SINH (本命 + 流年 từng tuổi) — TẤT ĐỊNH, không giờ hỏi.

    Đọc cái ĐÃ ĐỊNH (THỂ) để hiểu cái nền; 考刻 tới 15 phút cần lục thân (gia đạo)."""
    from engine.thiet_ban.lap_so import lap_thiet_ban_so, luu_nien_chain
    ban_menh, luu_nien = _run_thiet_ban(
        "lập số",
        lambda: (
            lap_thiet_ban_so(req.birth_datetime_local, req.gender, req.timezone),
            luu_nien_chain(req.birth_datetime_local, req.gender, req.max_age, req.timezone),
        ),
    )
    return {"status": "ok", "method": METHOD_ID, "source": SOURCE_REF,
            "ban_menh": _fill_missing_vi_dieu_van(_strip_empty_dieu_van(ban_menh)),
            "luu_nien": _fill_missing_vi_dieu_van(luu_nien)}


class KaoKhacRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    cha_chi: str | None = Field(None, description="ĐỊA CHI năm sinh CHA (vd 'Thìn'), tuỳ chọn")
    me_chi: str | None = Field(None, description="ĐỊA CHI năm sinh MẸ, tuỳ chọn")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/kao-khac")
def thiet_ban_kao_khac(req: KaoKhacRequest) -> dict:
    """考刻 乾坤流度數法: 年柱 → 父母爻 → dự đoán sinh tiêu cha/mẹ (考刻 初刻).

    Cấp sinh tiêu cha/mẹ (gia đạo) → đối chiếu để xác nhận sơ-khắc / báo cần dò khắc sâu.
    Đây là phép LỤC THÂN — đọc cái ĐÃ ĐỊNH, KHÔNG bói; sơ-khắc lệch thì cần dò ±khắc."""
    from engine.thiet_ban.kao_khac import kao_khac_from_birth
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("khảo khắc", lambda: kao_khac_from_birth(req.birth_datetime_local, req.cha_chi, req.me_chi, req.timezone))
    )
    return {"status": "ok", "method": "Khảo thời định khắc · Càn Khôn lưu độ số", "source": SOURCE_REF, **r}


class BirthOnlyRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/bat-quai-gia-tac")
def thiet_ban_bat_quai_gia_tac(req: BirthOnlyRequest) -> dict:
    """八卦加則法 (thường dùng nhất): tứ trụ → 4 quẻ (干配卦上/支配卦下) → 4 條文.
    後天數×1000 + tổng địa-chi-số 6 hào − 下卦後天數. Cặp kiểm sách 2472/3384 ✓."""
    from engine.thiet_ban.bat_quai_gia_tac import bat_quai_gia_tac
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Bát quái gia tắc", lambda: bat_quai_gia_tac(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Bát quái gia tắc", "source": SOURCE_REF, **r}


@router.post("/dai-van-so")
def thiet_ban_dai_van(req: LapSoRequest) -> dict:
    """大運取數法: 基本數(月日時年干) + mỗi đại vận(干支) → 2 條文/vận (8 đại vận)."""
    from engine.thiet_ban.van_nien import dai_van_thu_so
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Đại vận thủ số", lambda: dai_van_thu_so(req.birth_datetime_local, req.gender, req.timezone))
    )
    return {"status": "ok", "method": "Đại vận thủ số", "source": SOURCE_REF, **r}


class LuuNienSoRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    from_age: int = Field(1, ge=1, le=120)
    to_age: int = Field(60, ge=1, le=120)
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/luu-nien-so")
def thiet_ban_luu_nien_so(req: LuuNienSoRequest) -> dict:
    """流年取數法: 基本數 + mỗi năm(干支) → 2 條文/năm (theo tuổi mụ)."""
    from engine.thiet_ban.van_nien import luu_nien_thu_so
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Lưu niên thủ số", lambda: luu_nien_thu_so(req.birth_datetime_local, req.from_age, req.to_age, req.timezone))
    )
    return {"status": "ok", "method": "Lưu niên thủ số", "source": SOURCE_REF, **r}


class _DieuVanItem(BaseModel):
    so: int
    zh: str = ""
    ngu_canh: str = ""


class LuanDieuVanRequest(BaseModel):
    items: list[_DieuVanItem] = Field(..., max_length=200)
    force: bool = False


@router.post("/luan-dieu-van")
def thiet_ban_luan_dieu_van(req: LuanDieuVanRequest, request: Request) -> dict:
    """Dịch điều văn cổ văn Hán → Việt + lời bình theo lối đọc đồng dạng.

    Điều văn cố định → lưu sẵn theo số điều (dịch 1 lần, lần sau trả ngay). Cần đăng nhập
    (bản dịch là tài nguyên dùng chung, lưu xong mọi người cùng đọc).
    Nguyên tắc: dịch trung thực + bình đọc đồng dạng, không đoán cát/hung."""
    from api.auth import get_current_user
    if not get_current_user(request):
        raise HTTPException(status_code=401, detail="Cần đăng nhập để dịch điều văn.")
    from engine.thiet_ban.luan_dieu_van import luan_dieu_van
    items = [{"so": it.so, "zh": it.zh, "ngu_canh": it.ngu_canh} for it in req.items]
    try:
        r = luan_dieu_van(items, force=req.force)
    except Exception as exc:
        logger.warning("Lỗi luận điều văn Thiết Bản (%d mục, %s)", len(items), type(exc).__name__)
        raise HTTPException(status_code=500, detail="Không thể luận điều văn lúc này.")
    return {"status": "ok", "method": "thiet_ban_sage_dich", **r}


@router.post("/truoc-sau-que")
def thiet_ban_truoc_sau(req: BirthOnlyRequest) -> dict:
    """前後卦取數法: 年月→前卦, 日時→後卦 (太玄%8→後天) → 八卦加則 → 前+96×4, 後−96×4 = 8 điều.
    Cặp kiểm sách 1478/1387 ✓."""
    from engine.thiet_ban.bat_quai_gia_tac import truoc_sau_que
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Tiền hậu quái", lambda: truoc_sau_que(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Tiền hậu quái thủ số", "source": SOURCE_REF, **r}


@router.post("/tien-hau-thien")
def thiet_ban_tien_hau_thien(req: LapSoRequest) -> dict:
    """先後天卦八卦加則法: 先天卦/後天卦 (河洛真數) → 八卦加則 → 先天+96×4, 後天−96×4 = 8 điều.
    Cơ chế ±96 đối chiếu cặp kiểm sách; quẻ tiên/hậu thiên từ Hà Lạc."""
    from engine.thiet_ban.bat_quai_gia_tac import tien_hau_thien_gia_tac
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Tiên hậu thiên gia tắc", lambda: tien_hau_thien_gia_tac(req.birth_datetime_local, req.gender, req.timezone))
    )
    return {"status": "ok", "method": "Tiên hậu thiên quái · Bát quái gia tắc", "source": SOURCE_REF, **r}


@router.post("/luc-hao-can-chi")
def thiet_ban_luc_hao_can_chi(req: LapSoRequest) -> dict:
    """先後天卦六爻干支和數法 #9: 先天卦 納甲 六爻 太玄和 → base → ±96×4 = 8 條文.
    Cặp kiểm sách: 山雷頤 → base 4245."""
    from engine.thiet_ban.bat_quai_gia_tac import luc_hao_can_chi_thu_so
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Lục hào can chi hòa số", lambda: luc_hao_can_chi_thu_so(req.birth_datetime_local, req.gender, req.timezone))
    )
    return {"status": "ok", "method": "Lục hào can chi hòa số", "source": SOURCE_REF, **r}


@router.post("/tien-hau-thien-thu-so")
def thiet_ban_tien_hau_thu_so(req: LapSoRequest) -> dict:
    """先後天卦取數法 #10: 先天卦/後天卦 + 互卦 → 2 基數 → ±48×{2,4,8,16} = 16 條文.
    Cặp kiểm sách: 先天基數 2111 (夬→互乾), 後天基數 9719 (睽→互既濟)."""
    from engine.thiet_ban.bat_quai_gia_tac import tien_hau_thien_thu_so
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Tiên hậu thiên thủ số", lambda: tien_hau_thien_thu_so(req.birth_datetime_local, req.gender, req.timezone))
    )
    return {"status": "ok", "method": "Tiên hậu thiên quái thủ số", "source": SOURCE_REF, **r}


@router.post("/nhat-chu-hoa-que")
def thiet_ban_nhat_chu(req: BirthOnlyRequest) -> dict:
    """日主化卦取數法: chỉ 日柱 → 八卦加則 → base ±96×4 = 8 條文. Cặp kiểm 壬午→6471."""
    from engine.thiet_ban.bat_quai_gia_tac import nhat_chu_hoa_que
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Nhật chủ hóa quái", lambda: nhat_chu_hoa_que(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Nhật chủ hóa quái thủ số", "source": SOURCE_REF, **r}


@router.post("/thap-nhi-tich")
def thiet_ban_thap_nhi_tich(req: BirthOnlyRequest) -> dict:
    """十二辟卦化卦取數: nguyệt chi → 辟卦 (消息) → 八卦加則 → 條文."""
    from engine.thiet_ban.bat_quai_gia_tac import thap_nhi_tich_hoa_que
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Thập nhị tích quái", lambda: thap_nhi_tich_hoa_que(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Thập nhị tích quái hóa quái", "source": SOURCE_REF, **r}


@router.post("/quai-trung")
def thiet_ban_quai_trung(req: BirthOnlyRequest) -> dict:
    """卦中取數法 (太玄): 年月→quẻ1, 日時→quẻ2 (先天 mod-8) → 4 條文 (圖解 cặp kiểm 4/4)."""
    from engine.thiet_ban.bat_quai_lan import quai_trung_thu_so
    rows = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Quái trung thủ số", lambda: quai_trung_thu_so(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Quái trung thủ số (Thái Huyền)", "source": SOURCE_REF, "dieu_van": rows}


class NguyenHoiRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/nguyen-hoi-van-the")
def thiet_ban_nguyen_hoi(req: NguyenHoiRequest) -> dict:
    """元會運世法: 元-會-運-世 (太玄) → 2 基本數 → 8 條文. TẤT ĐỊNH theo giờ sinh.

    Nối khung Nguyên-Hội-Vận-Thế của Thiệu Ung (Hoàng Cực). 基本數 là SƠ; chốt cuối
    qua 考刻 (±30 đối chiếu đời). Đọc cái ĐÃ ĐỊNH, KHÔNG bói."""
    from engine.thiet_ban.nguyen_hoi_van_the import nguyen_hoi_van_the
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Nguyên hội vận thế", lambda: nguyen_hoi_van_the(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Nguyên hội vận thế (một)", "source": SOURCE_REF, **r}


@router.get("/stats")
def thiet_ban_stats() -> dict:
    raw = V.stats()
    conf = raw.get("by_confidence") or {}
    clean_conf: dict[str, int] = {}
    for k, val in conf.items():
        lk = _PUBLIC_CONF_LABELS.get(str(k), str(k))
        clean_conf[lk] = clean_conf.get(lk, 0) + val
    raw["by_confidence"] = clean_conf
    return {"status": "ok", "method": METHOD_ID, "source": SOURCE_REF, **raw}


@router.get("/verse/{seq_no}")
def thiet_ban_verse(seq_no: int) -> dict:
    if not (1 <= seq_no <= 13000):
        raise HTTPException(status_code=400, detail="seq_no ngoài phạm vi 1-13000")
    v = V.get_verse(seq_no)
    if not v:
        raise HTTPException(status_code=404, detail=f"Chưa có điều văn số {seq_no} trong bảng tra")
    return {"status": "ok", "verse": _clean_public_tb(v)}


@router.get("/range")
def thiet_ban_range(start: int = Query(..., ge=1), end: int = Query(..., le=13000)) -> dict:
    if end < start:
        raise HTTPException(status_code=400, detail="end < start")
    return {"status": "ok", "results": _clean_public_tb(V.get_range(start, end))}


@router.get("/search")
def thiet_ban_search(q: str = Query(..., min_length=1, max_length=100),
                     limit: int = Query(20, ge=1, le=50)) -> dict:
    return {"status": "ok", **_clean_public_tb(V.search(q, limit))}


@router.get("/volume/{tap}")
def thiet_ban_volume(tap: str, offset: int = Query(0, ge=0),
                     limit: int = Query(50, ge=1, le=100)) -> dict:
    if tap not in V.VOLUMES:
        raise HTTPException(status_code=400, detail=f"Tập không hợp lệ. Chọn: {V.VOLUMES}")
    return {"status": "ok", **_clean_public_tb(V.get_volume(tap, offset, limit))}
