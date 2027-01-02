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


def _fill_missing_vi_dieu_van(obj):
    """Điền nhãn fallback tiếng Việt ở biên HTTP cho mục điều văn `{so, dieu_van, vi}` thiếu bản dịch.

    Giữ nguyên `None` ở tầng engine (ADR-0013, `trang_hoi_tu.py`) và tuyệt đối không bịa điều văn cổ.
    """
    if isinstance(obj, dict):
        out = {k: _fill_missing_vi_dieu_van(v) for k, v in obj.items()}
        if "so" in out and "dieu_van" in out and "vi" in out:
            raw_vi = out.get("vi")
            if not (isinstance(raw_vi, str) and raw_vi.strip()):
                has_zh = bool(str(out.get("dieu_van") or "").strip())
                out["vi"] = _MISSING_VI_WITH_ZH if has_zh else _MISSING_VERSE_VI
        return out
    if isinstance(obj, list):
        return [_fill_missing_vi_dieu_van(v) for v in obj]
    if isinstance(obj, tuple):
        return tuple(_fill_missing_vi_dieu_van(v) for v in obj)
    return obj


def _run_thiet_ban(label: str, fn: Callable[[], _T]) -> _T:
    try:
        return _strip_internal_thiet_ban_keys(fn())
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
            "ban_menh": _strip_empty_dieu_van(ban_menh), "luu_nien": luu_nien}


class KaoKhacRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    cha_chi: str | None = Field(None, description="ĐỊA CHI năm sinh CHA (vd 'Thìn'), tuỳ chọn")
    me_chi: str | None = Field(None, description="ĐỊA CHI năm sinh MẸ, tuỳ chọn")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/kao-khac")
def thiet_ban_kao_khac(req: KaoKhacRequest) -> dict:
    """考刻 乾坤流度数法: 年柱 → 父母爻 → dự đoán sinh tiêu cha/mẹ (考刻 初刻).

    Cấp sinh tiêu cha/mẹ (gia đạo) → đối chiếu để xác nhận sơ-khắc / báo cần dò khắc sâu.
    Đây là phép LỤC THÂN — đọc cái ĐÃ ĐỊNH, KHÔNG bói; sơ-khắc lệch thì cần dò ±khắc."""
    from engine.thiet_ban.kao_khac import kao_khac_from_birth
    r = _run_thiet_ban("khảo khắc", lambda: kao_khac_from_birth(req.birth_datetime_local, req.cha_chi, req.me_chi, req.timezone))
    return {"status": "ok", "method": "Khảo thời định khắc · Càn Khôn lưu độ số", "source": SOURCE_REF, **r}


class BirthOnlyRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/bat-quai-gia-tac")
def thiet_ban_bat_quai_gia_tac(req: BirthOnlyRequest) -> dict:
    """八卦加则法 (thường dùng nhất): tứ trụ → 4 quẻ (干配卦上/支配卦下) → 4 条文.
    后天数×1000 + tổng địa-chi-số 6 hào − 下卦后天数. Cặp kiểm sách 2472/3384 ✓."""
    from engine.thiet_ban.bat_quai_gia_tac import bat_quai_gia_tac
    r = _run_thiet_ban("Bát quái gia tắc", lambda: bat_quai_gia_tac(req.birth_datetime_local, req.timezone))
    return {"status": "ok", "method": "Bát quái gia tắc", "source": SOURCE_REF, **r}


@router.post("/dai-van-so")
def thiet_ban_dai_van(req: LapSoRequest) -> dict:
    """大运取数法: 基本数(月日时年干) + mỗi đại vận(干支) → 2 条文/vận (8 đại vận)."""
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
    """流年取数法: 基本数 + mỗi năm(干支) → 2 条文/năm (theo tuổi mụ)."""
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
    """前后卦取数法: 年月→前卦, 日时→后卦 (太玄%8→后天) → 八卦加则 → 前+96×4, 后−96×4 = 8 điều.
    Cặp kiểm sách 1478/1387 ✓."""
    from engine.thiet_ban.bat_quai_gia_tac import truoc_sau_que
    r = _run_thiet_ban("Tiền hậu quái", lambda: truoc_sau_que(req.birth_datetime_local, req.timezone))
    return {"status": "ok", "method": "Tiền hậu quái thủ số", "source": SOURCE_REF, **r}


@router.post("/tien-hau-thien")
def thiet_ban_tien_hau_thien(req: LapSoRequest) -> dict:
    """先后天卦八卦加则法: 先天卦/后天卦 (河洛真数) → 八卦加则 → 先天+96×4, 后天−96×4 = 8 điều.
    Cơ chế ±96 đối chiếu cặp kiểm sách; quẻ tiên/hậu thiên từ Hà Lạc."""
    from engine.thiet_ban.bat_quai_gia_tac import tien_hau_thien_gia_tac
    r = _run_thiet_ban("Tiên hậu thiên gia tắc", lambda: tien_hau_thien_gia_tac(req.birth_datetime_local, req.gender, req.timezone))
    return {"status": "ok", "method": "Tiên hậu thiên quái · Bát quái gia tắc", "source": SOURCE_REF, **r}


@router.post("/luc-hao-can-chi")
def thiet_ban_luc_hao_can_chi(req: LapSoRequest) -> dict:
    """先后天卦六爻干支和数法 #9: 先天卦 纳甲 六爻 太玄和 → base → ±96×4 = 8 条文.
    Cặp kiểm sách: 山雷颐 → base 4245."""
    from engine.thiet_ban.bat_quai_gia_tac import luc_hao_can_chi_thu_so
    r = _run_thiet_ban("Lục hào can chi hòa số", lambda: luc_hao_can_chi_thu_so(req.birth_datetime_local, req.gender, req.timezone))
    return {"status": "ok", "method": "Lục hào can chi hòa số", "source": SOURCE_REF, **r}


@router.post("/tien-hau-thien-thu-so")
def thiet_ban_tien_hau_thu_so(req: LapSoRequest) -> dict:
    """先后天卦取数法 #10: 先天卦/后天卦 + 互卦 → 2 基数 → ±48×{2,4,8,16} = 16 条文.
    Cặp kiểm sách: 先天基数 2111 (夬→互乾), 后天基数 9719 (睽→互既济)."""
    from engine.thiet_ban.bat_quai_gia_tac import tien_hau_thien_thu_so
    r = _run_thiet_ban("Tiên hậu thiên thủ số", lambda: tien_hau_thien_thu_so(req.birth_datetime_local, req.gender, req.timezone))
    return {"status": "ok", "method": "Tiên hậu thiên quái thủ số", "source": SOURCE_REF, **r}


@router.post("/nhat-chu-hoa-que")
def thiet_ban_nhat_chu(req: BirthOnlyRequest) -> dict:
    """日主化卦取数法: chỉ 日柱 → 八卦加则 → base ±96×4 = 8 条文. Cặp kiểm 壬午→6471."""
    from engine.thiet_ban.bat_quai_gia_tac import nhat_chu_hoa_que
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Nhật chủ hóa quái", lambda: nhat_chu_hoa_que(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Nhật chủ hóa quái thủ số", "source": SOURCE_REF, **r}


@router.post("/thap-nhi-tich")
def thiet_ban_thap_nhi_tich(req: BirthOnlyRequest) -> dict:
    """十二辟卦化卦取数: nguyệt chi → 辟卦 (消息) → 八卦加则 → 条文."""
    from engine.thiet_ban.bat_quai_gia_tac import thap_nhi_tich_hoa_que
    r = _run_thiet_ban("Thập nhị tích quái", lambda: thap_nhi_tich_hoa_que(req.birth_datetime_local, req.timezone))
    return {"status": "ok", "method": "Thập nhị tích quái hóa quái", "source": SOURCE_REF, **r}


@router.post("/quai-trung")
def thiet_ban_quai_trung(req: BirthOnlyRequest) -> dict:
    """卦中取数法 (太玄): 年月→quẻ1, 日时→quẻ2 (先天 mod-8) → 4 条文 (图解 cặp kiểm 4/4)."""
    from engine.thiet_ban.bat_quai_lan import quai_trung_thu_so
    rows = _run_thiet_ban("Quái trung thủ số", lambda: quai_trung_thu_so(req.birth_datetime_local, req.timezone))
    return {"status": "ok", "method": "Quái trung thủ số (Thái Huyền)", "source": SOURCE_REF, "dieu_van": rows}


class NguyenHoiRequest(BaseModel):
    birth_datetime_local: str = Field(..., description="vd 1990-05-15T10:30")
    timezone: str = "Asia/Ho_Chi_Minh"


@router.post("/nguyen-hoi-van-the")
def thiet_ban_nguyen_hoi(req: NguyenHoiRequest) -> dict:
    """元会运世法: 元-会-运-世 (太玄) → 2 基本数 → 8 条文. TẤT ĐỊNH theo giờ sinh.

    Nối khung Nguyên-Hội-Vận-Thế của Thiệu Ung (Hoàng Cực). 基本数 là SƠ; chốt cuối
    qua 考刻 (±30 đối chiếu đời). Đọc cái ĐÃ ĐỊNH, KHÔNG bói."""
    from engine.thiet_ban.nguyen_hoi_van_the import nguyen_hoi_van_the
    r = _fill_missing_vi_dieu_van(
        _run_thiet_ban("Nguyên hội vận thế", lambda: nguyen_hoi_van_the(req.birth_datetime_local, req.timezone))
    )
    return {"status": "ok", "method": "Nguyên hội vận thế (một)", "source": SOURCE_REF, **r}


_PUBLIC_CONF_LABELS = {
    "mineru-only": "ban_quet_don",
    "uncertain-qwen": "can_doi_chieu_them",
}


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
    return {"status": "ok", "verse": v}


@router.get("/range")
def thiet_ban_range(start: int = Query(..., ge=1), end: int = Query(..., le=13000)) -> dict:
    if end < start:
        raise HTTPException(status_code=400, detail="end < start")
    return {"status": "ok", "results": V.get_range(start, end)}


@router.get("/search")
def thiet_ban_search(q: str = Query(..., min_length=1, max_length=100),
                     limit: int = Query(20, ge=1, le=50)) -> dict:
    return {"status": "ok", **V.search(q, limit)}


@router.get("/volume/{tap}")
def thiet_ban_volume(tap: str, offset: int = Query(0, ge=0),
                     limit: int = Query(50, ge=1, le=100)) -> dict:
    if tap not in V.VOLUMES:
        raise HTTPException(status_code=400, detail=f"Tập không hợp lệ. Chọn: {V.VOLUMES}")
    return {"status": "ok", **V.get_volume(tap, offset, limit)}
