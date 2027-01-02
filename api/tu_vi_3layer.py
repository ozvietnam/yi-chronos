"""API endpoint render 3-Layer cho lá số bất kỳ.

POST /api/tu-vi/3-layer
Body: {
  "can": "mau", "chi": "thin",
  "menh_palace": "ty", "than_palace": "than",
  "cuc": "thuy_nhi_cuc", "gender": "M",
  "chinh_tinh_per_palace": {"ty": ["thien_dong"], ...}
}

Returns: {
  "lop_1_chuyen_ve_anh": str,
  "lop_2_vi_sao": str,
  "lop_3_sach_co": dict,
  "warnings": list,
  "metadata": dict
}

Built 2026-06-10 Phase C.
"""
from __future__ import annotations

import logging
from typing import Literal, Optional
from zoneinfo import ZoneInfoNotFoundError

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from pydantic import BaseModel, Field, field_validator

from api.schemas import normalize_gender_nfc

from engine.atomization.output_filler_v2 import render_3_layer
from api.service_auth import optional_caller, rate_limit_caller, require_caller

router = APIRouter(prefix="/api/tu-vi", tags=["tu-vi-3layer"])
logger = logging.getLogger(__name__)

# P0 security (review 2026-06-21): route gọi LLM / tính nặng (render_from_birth ×N)
# PHẢI gate require_caller (đồng bộ /api/tu-vi/cast vốn đã gate) + rate-limit — chặn
# khách ẩn danh spam ngày sinh ngẫu nhiên đốt quota/tiền LLM của founder.
_LLM_BUCKET = "tuvi_3layer"
_LLM_LIMIT = 60          # ≤60 lần / giờ / user (owner miễn) — rộng cho user thật, chặn spam
_LLM_WINDOW = 3600

# Route cấu trúc (không LLM) cho khách xem: không bắt đăng nhập nhưng throttle theo user/IP chống
# abuse CPU (khách spam ngày sinh ngẫu nhiên). Đặt ở `dependencies=[...]` của decorator (KHÔNG đổi
# chữ ký hàm) vì api/sync.py + test gọi thẳng các handler này như hàm thường.
CAST_BUCKET, CAST_LIMIT, CAST_WINDOW = "tuvi_cast", 120, 3600


def cast_throttle(caller: dict = Depends(optional_caller)) -> None:
    rate_limit_caller(caller, bucket=CAST_BUCKET, limit=CAST_LIMIT, window_sec=CAST_WINDOW)


class _CoPhai(BaseModel):
    """Mọi cổng lập lá số từ ngày sinh đều nhận bảng Tứ Hóa khách đang chọn."""
    tu_hoa_phai: Optional[str] = None   # bỏ trống = mặc định

    @field_validator("tu_hoa_phai")
    @classmethod
    def _phai_co_that(cls, v):
        from engine.tu_vi.tu_hoa_phai import chuan_phai
        chuan_phai(v)      # mã lạ → 422, không lặng lẽ rơi về bảng mặc định
        return v


class BirthInput(_CoPhai):
    birth_datetime_local: str = Field(..., max_length=64, description="vd 1990-05-15T10:30")
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)
    gender: str = Field("nam", max_length=16, description="nam | nữ (nhận cả 'nu', 'M', 'F')")
    career_context: Optional[dict] = Field(
        None,
        description="Tùy chọn: {role, industry} cho cầu nối nghề nghiệp 6x6 (0-LLM, tự bỏ khóa lạ)",
    )
    numerology_context: Optional[dict] = Field(
        None,
        description="Tùy chọn: {soul_urge, personality} số nguyên 1..9/11/22/33 (0-LLM, Zero-PII, tự bỏ tên/khóa lạ)",
    )

    @field_validator("gender", mode="before")
    @classmethod
    def _chuan_gioi(cls, v):
        # Trước đây mô tả ghi "nu" nhưng cổng lập lá số chỉ nhận "nữ" → gửi "nu" là lỗi 500.
        import unicodedata
        s = unicodedata.normalize("NFC", str(v if v is not None else "nam")).strip().lower()
        if s in ("nam", "m", "male"):
            return "nam"
        if s in ("nữ", "nu", "f", "female"):
            return "nữ"
        raise ValueError("gender phải là 'nam' hoặc 'nữ'")

    @field_validator("career_context", mode="before")
    @classmethod
    def _chuan_nghe(cls, v):
        if v is None:
            return None
        if not isinstance(v, dict):
            raise ValueError("career_context phải là object {role, industry}")
        from engine.tinh_hoa.career_inner_world import chuan_hoa_nganh, chuan_hoa_vi_the

        def _chon(fn, *vals):
            for raw in vals:
                if isinstance(raw, str) and len(raw) <= 80:
                    got = fn(raw)
                    if got:
                        return got
            return None

        role = _chon(chuan_hoa_vi_the, v.get("role"), v.get("vi_the"))
        ind = _chon(chuan_hoa_nganh, v.get("industry"), v.get("nganh"))
        sach = {}
        if role:
            sach["role"] = role
        if ind:
            sach["industry"] = ind
        return sach or None

    @field_validator("numerology_context", mode="before")
    @classmethod
    def _chuan_than_so(cls, v):
        if v is None:
            return None
        if not isinstance(v, dict):
            raise ValueError("numerology_context phải là object {soul_urge, personality}")
        from engine.tinh_hoa.menh_numerology_resonance import chuan_hoa_numerology_context
        return chuan_hoa_numerology_context(v)


# Index 0-11 → chi canonical
IDX_TO_CHI = ["ty", "suu", "dan", "mao", "thin", "ti", "ngo", "mui", "than", "dau", "tuat", "hoi"]

# Tên sao tiếng Việt → canonical
STAR_VI_TO_CANON = {
    "Tử Vi": "tu_vi", "Thiên Cơ": "thien_co", "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc", "Thiên Đồng": "thien_dong", "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu", "Thái Âm": "thai_am", "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon", "Thiên Tướng": "thien_tuong", "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat", "Phá Quân": "pha_quan",
}

# Phụ tinh + sát tinh (an_sao trả {tên_vi: idx}) → canonical
PHU_SAT_VI_TO_CANON = {
    "Tả Phù": "ta_phu", "Tả Phụ": "ta_phu", "Hữu Bật": "huu_bat",
    "Văn Xương": "van_xuong", "Văn Khúc": "van_khuc",
    "Thiên Khôi": "thien_khoi", "Thiên Việt": "thien_viet",
    "Kình Dương": "kinh_duong", "Đà La": "da_la",
    "Hỏa Tinh": "hoa_tinh", "Linh Tinh": "linh_tinh",
    "Địa Không": "dia_khong", "Địa Kiếp": "dia_kiep",
    "Lộc Tồn": "loc_ton",
}

# Tứ Hóa: key an_sao → sao hóa canonical
TU_HOA_TO_CANON = {
    "Lộc": "hoa_loc", "Quyền": "hoa_quyen", "Khoa": "hoa_khoa", "Kỵ": "hoa_ky",
}

# Sao nhỏ không nằm trong `la_so_input_builder.VONG_VI_TO_CANON` nhưng `khop_la` cần vị trí.
SAO_NHO_THEM = {"Thiên Mã": "thien_ma", "Thiên Thương": "thien_thuong", "Thiên Sứ": "thien_su", "Thiên Tài": "thien_tai",
                "Thiên Thọ": "thien_tho", "Thiên Quý": "thien_quy"}

CAN_VI_TO_CANON = {
    "Giáp": "giap", "Ất": "at", "Bính": "binh", "Đinh": "dinh", "Mậu": "mau",
    "Kỷ": "ky", "Canh": "canh", "Tân": "tan", "Nhâm": "nham", "Quý": "quy",
}

CHI_VI_TO_CANON = {
    "Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin",
    "Tỵ": "ti", "Ngọ": "ngo", "Mùi": "mui", "Thân": "than", "Dậu": "dau",
    "Tuất": "tuat", "Hợi": "hoi",
}

CUC_NAME_TO_CANON = {
    "Thủy Nhị Cục": "thuy_nhi_cuc", "Mộc Tam Cục": "moc_tam_cuc",
    "Kim Tứ Cục": "kim_tu_cuc", "Thổ Ngũ Cục": "tho_ngu_cuc",
    "Hỏa Lục Cục": "hoa_luc_cuc",
}


@router.post("/3-layer/from-birth", dependencies=[Depends(cast_throttle)])
async def render_from_birth(birth: BirthInput) -> dict:
    """Nhập ngày giờ sinh để tự an sao và trả về bản đọc 3 lớp."""
    # Re-use route handler có sẵn solar→lunar conversion (engine an_sao = source of truth)
    from api.tu_vi_routes import _validate_iso_datetime, tu_vi_cast
    from api.schemas import TuViCastRequest

    birth_dt = (birth.birth_datetime_local or "").strip()
    validated_dt = _validate_iso_datetime(birth_dt)
    tz_name = (birth.timezone or "").strip()
    if not tz_name:
        raise HTTPException(status_code=422, detail="Múi giờ không được để trống.")
    try:
        from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
        from core import doi_gio

        ZoneInfo(doi_gio.mui_hien_tai(tz_name))
    except (ZoneInfoNotFoundError, ValueError, KeyError):
        raise HTTPException(status_code=422, detail=f"Múi giờ không hợp lệ: {tz_name!r}.")
    cast = tu_vi_cast(TuViCastRequest(
        birth_datetime_local=birth_dt,
        timezone=tz_name,
        gender=birth.gender,
        tu_hoa_phai=birth.tu_hoa_phai,
    ))
    if not isinstance(cast, dict) or "la_so" not in cast:
        raise HTTPException(status_code=422, detail="Ngày giờ sinh hoặc tham số không hợp lệ.")
    ls = cast["la_so"]

    # Map chi index → cung CHỨC NĂNG (Mệnh/Tài Bạch/...) từ la_so palaces
    # để lookup được CẢ atoms tagged theo chi (mao, ti) VÀ theo chức năng (menh, tai_bach)
    PALACE_NAME_TO_CANON = {
        "Mệnh": "menh", "Huynh Đệ": "huynh_de", "Phu Thê": "phu_the",
        "Tử Tức": "tu_tuc", "Tài Bạch": "tai_bach", "Tật Ách": "tat_ach",
        "Thiên Di": "thien_di", "Nô Bộc": "no_boc", "Cộng sự": "no_boc", "Cộng Sự": "no_boc", "Quan Lộc": "quan_loc",
        "Điền Trạch": "dien_trach", "Phúc Đức": "phuc_duc", "Phụ Mẫu": "phu_mau",
    }
    idx_to_function: dict[int, str] = {}
    for p in (ls.get("palaces") or []):
        fn = PALACE_NAME_TO_CANON.get(p.get("name", ""))
        if fn is not None and p.get("branch_index") is not None:
            idx_to_function[p["branch_index"] % 12] = fn

    # Map chinh_tinh {tên_vi: idx} → {palace_key: [star_canonical]}
    # palace_key gồm CẢ chi (ti, mao...) lẫn chức năng (menh, tai_bach...) — atoms
    # các sách tag theo 2 kiểu khác nhau, lookup cả 2 để không sót.
    chinh_tinh_per_palace: dict[str, list[str]] = {}
    for star_vi, idx in (ls.get("chinh_tinh") or {}).items():
        star = STAR_VI_TO_CANON.get(star_vi)
        if not star:
            continue
        chi = IDX_TO_CHI[idx % 12]
        chinh_tinh_per_palace.setdefault(chi, []).append(star)
        fn = idx_to_function.get(idx % 12)
        if fn:
            chinh_tinh_per_palace.setdefault(fn, []).append(star)

    # Phụ tinh + sát tinh ({tên_vi: idx}) — dual-lookup chi + chức năng như chính tinh
    phu_tinh_per_palace: dict[str, list[str]] = {}
    star_idx: dict[str, int] = {}  # canonical star → idx (để định vị Tứ Hóa)
    for src_key in ("phu_tinh", "sat_tinh"):
        for star_vi, idx in (ls.get(src_key) or {}).items():
            star = PHU_SAT_VI_TO_CANON.get(star_vi)
            if star is None:
                continue
            star_idx[star] = idx % 12
            chi = IDX_TO_CHI[idx % 12]
            phu_tinh_per_palace.setdefault(chi, []).append(star)
            fn = idx_to_function.get(idx % 12)
            if fn:
                phu_tinh_per_palace.setdefault(fn, []).append(star)
    for star_vi, idx in (ls.get("chinh_tinh") or {}).items():
        star = STAR_VI_TO_CANON.get(star_vi)
        if star:
            star_idx[star] = idx % 12

    # Tứ Hóa: an_sao trả {"Lộc": "Tham Lang", ...} — hóa tinh đặt tại cung của sao gốc.
    # Đưa hoa_loc/hoa_quyen/... vào palace map để retrieval pull atoms 768+ tag hoa_ky...
    tu_hoa_summary: list[dict] = []
    for hoa_key, star_vi in (ls.get("tu_hoa") or {}).items():
        hoa = TU_HOA_TO_CANON.get(hoa_key)
        base = STAR_VI_TO_CANON.get(star_vi) or PHU_SAT_VI_TO_CANON.get(star_vi)
        if not hoa or base is None or base not in star_idx:
            continue
        idx = star_idx[base]
        chi = IDX_TO_CHI[idx]
        phu_tinh_per_palace.setdefault(chi, []).append(hoa)
        fn = idx_to_function.get(idx)
        if fn:
            phu_tinh_per_palace.setdefault(fn, []).append(hoa)
        tu_hoa_summary.append({"hoa": hoa, "star": base, "palace_chi": chi, "palace_fn": fn})

    # Vòng sao phụ (4 vòng + sao lẻ) → chi map; KHÔNG vào phu_tinh retrieval
    # (giữ scope) — chỉ phục vụ match cách cục có tên.
    from engine.tu_vi.la_so_input_builder import vong_vi_to_canon
    vong_sao_per_palace: dict[str, list[str]] = {}
    for src_key in ("thai_tue_belt", "tuong_tinh_belt", "bac_si_belt", "sao_q2", "sao_le"):
        for star_vi, idx in (ls.get(src_key) or {}).items():
            star = vong_vi_to_canon(src_key, star_vi)
            if star is None:
                continue
            chi = IDX_TO_CHI[idx % 12]
            if star not in vong_sao_per_palace.setdefault(chi, []):
                vong_sao_per_palace[chi].append(star)
    # Vị trí sao nhỏ cho máy đối chiếu câu sách (khop_la); gồm cả mấy sao không thuộc bảng cách cục ở trên.
    sao_nho = {ma: idx % 12 for k in ("thai_tue_belt", "tuong_tinh_belt", "bac_si_belt", "sao_q2", "sao_le")
               for ten, idx in (ls.get(k) or {}).items() if (ma := vong_vi_to_canon(k, ten) or SAO_NHO_THEM.get(ten))}
    tuan_chi = [IDX_TO_CHI[i % 12] for i in (ls.get("tuan") or [])]
    triet_chi = [IDX_TO_CHI[i % 12] for i in (ls.get("triet") or [])]

    # Vòng Tràng Sinh 12 sao (ts_*) — an theo cục + can + giới tính
    from engine.tu_vi.paradigm.trang_sinh import an_trang_sinh
    _cuc_canon = CUC_NAME_TO_CANON.get(ls.get("cuc_name", ""), "thuy_nhi_cuc")
    _can_canon = CAN_VI_TO_CANON.get(ls["year_stem"], ls["year_stem"].lower())
    for sao, chi in an_trang_sinh(_cuc_canon, _can_canon, "M" if birth.gender == "nam" else "F").items():
        if sao not in vong_sao_per_palace.setdefault(chi, []):
            vong_sao_per_palace[chi].append(sao)

    # Việc 3 — đại vận hiện tại (BIẾN): tuổi mụ → cycle đang đi, cung vận = "Mệnh 10 năm"
    from engine.tu_vi.from_birth import tuoi_duong as _tuoi_duong, tuoi_mu as _tuoi_mu
    birth_year = validated_dt.year
    age_mu = _tuoi_mu(birth_dt, timezone=tz_name)  # theo năm ÂM LỊCH, không theo năm dương
    age_duong = _tuoi_duong(birth_dt, timezone=tz_name)  # khóa an toàn < 18 cho thấu kính 0060
    dai_van_hien_tai = None
    cur = next((dv for dv in (ls.get("dai_van") or [])
                if dv["start_age"] <= age_mu <= dv["end_age"]), None)
    if cur:
        idx = cur["branch_index"] % 12
        van_chi = IDX_TO_CHI[idx]
        dai_van_hien_tai = {
            "cycle_index": cur["cycle_index"],
            "chi": van_chi,
            "fn": idx_to_function.get(idx),
            "start_age": cur["start_age"],
            "end_age": cur["end_age"],
            "age_mu": age_mu,
            "stars": [s for s in chinh_tinh_per_palace.get(van_chi, [])],
            "phu_tinh": [s for s in phu_tinh_per_palace.get(van_chi, [])],
        }

    la_so_input = {
        "sao_nho": sao_nho,
        "can": CAN_VI_TO_CANON.get(ls["year_stem"], ls["year_stem"].lower()),
        "chi": CHI_VI_TO_CANON.get(ls["year_branch"], ls["year_branch"].lower()),
        "menh_palace": CHI_VI_TO_CANON.get(ls["menh_branch"], ls["menh_branch"].lower()),
        "than_palace": CHI_VI_TO_CANON.get(ls["than_branch"], ls["than_branch"].lower()),
        "cuc": CUC_NAME_TO_CANON.get(ls.get("cuc_name", ""), "thuy_nhi_cuc"),
        "cuc_name": ls.get("cuc_name", ""),
        "gender": "M" if birth.gender == "nam" else "F",
        "birth_year": birth_year,  # năm dương lịch — LLM KHÔNG được tự suy (vá bịa 1976)
        "tuoi_duong": age_duong,
        "chinh_tinh_per_palace": chinh_tinh_per_palace,
        "phu_tinh_per_palace": phu_tinh_per_palace,
        "tu_hoa": tu_hoa_summary,
        "dai_van_hien_tai": dai_van_hien_tai,
        "dai_van_list": [
            {
                "cycle_index": d.get("cycle_index"),
                "start_age": d.get("start_age"),
                "end_age": d.get("end_age"),
                "chi": IDX_TO_CHI[d["branch_index"] % 12],
                "fn": idx_to_function.get(d["branch_index"] % 12),
            }
            for d in (ls.get("dai_van") or [])[:8]
            if d.get("branch_index") is not None and d.get("start_age") is not None and d.get("end_age") is not None
        ],
        "vong_sao_per_palace": vong_sao_per_palace,
        "tuan_chi": tuan_chi,
        "triet_chi": triet_chi,
        # cung chức năng → chi thật: cho output_filler đối chiếu miếu-hãm +
        # lọc atom "mệnh ở chi khác" (lỗ #4 precision 2026-06-13)
        "fn_to_chi": {fn: IDX_TO_CHI[idx] for idx, fn in idx_to_function.items()},
    }
    if birth.career_context:
        la_so_input["career_context"] = birth.career_context
    if birth.numerology_context:
        la_so_input["numerology_context"] = birth.numerology_context
    from engine.tu_vi.cach_cuc_named import cach_theo_sach
    la_so_input["cach_sach"] = cach_theo_sach(ls)
    result = render_3_layer(la_so_input)
    result["la_so_input"] = la_so_input
    # Quét điểm nổi bật toàn lá (cho cả UI lẫn narrative dùng chung)
    try:
        from engine.tu_vi.highlights import quet_diem_noi_bat
        result["highlights"] = quet_diem_noi_bat(la_so_input, result, top_n=6)
    except Exception:
        result["highlights"] = []
    # Nối động 63 Định Lý Gốc Trung Đạo (0-LLM, Zero-PII, tái dùng dinh_ly_matcher từ #1683)
    try:
        from engine.tinh_hoa.dinh_ly_matcher import chon_dinh_ly_van_hanh
        _canon_to_star_vi = {v: k for k, v in STAR_VI_TO_CANON.items()}
        _luc_sat_vi = {
            "kinh_duong": "Kình Dương", "da_la": "Đà La",
            "hoa_tinh": "Hỏa Tinh", "linh_tinh": "Linh Tinh",
            "dia_khong": "Địa Không", "dia_kiep": "Địa Kiếp",
        }
        _menh_chi = la_so_input.get("menh_palace")
        if _menh_chi in IDX_TO_CHI:
            _menh_stars = list(dict.fromkeys(
                _canon_to_star_vi[s] for s in la_so_input["chinh_tinh_per_palace"].get(_menh_chi, [])
                if s in _canon_to_star_vi
            ))
            _sat_at_menh = list(dict.fromkeys(
                _luc_sat_vi[s] for s in la_so_input["phu_tinh_per_palace"].get(_menh_chi, [])
                if s in _luc_sat_vi
            ))
            result["dinh_ly_van_hanh"] = chon_dinh_ly_van_hanh(
                {"tu_vi": {
                    "menh_stars": _menh_stars,
                    "sat_at_menh": _sat_at_menh,
                    "sat_count_at_menh": len(_sat_at_menh),
                }},
                limit=3,
                max_per_mon=3,
            )
        else:
            result["dinh_ly_van_hanh"] = []
    except Exception as exc:
        logger.warning("tu_vi_3layer: lỗi chọn dinh_ly_van_hanh (%s)", type(exc).__name__)
        result["dinh_ly_van_hanh"] = []
    # Ca 304 + Ca 347 ([YICHRONOS-339-3L]): loại bỏ khóa nội bộ, đường dẫn dev
    # và trung tính hóa toàn bộ tên sách hiện đại/non-PD, video, số trang ở biên HTTP công khai.
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public

    for pub_key in (
        "muoi_hai_cung",
        "tom_tat_doi_thuong",
        "lop_1_chuyen_ve_anh",
        "lop_2_vi_sao",
        "lop_3_sach_co",
        "highlights",
        "dinh_ly_van_hanh",
        "warnings",
    ):
        if pub_key in result:
            result[pub_key] = sanitize_tu_vi_3layer_public(result[pub_key])
    if isinstance(result.get("la_so_input"), dict):
        result["la_so_input"].pop("tuoi_duong", None)
        if "cach_sach" in result["la_so_input"]:
            result["la_so_input"]["cach_sach"] = sanitize_tu_vi_3layer_public(result["la_so_input"]["cach_sach"])
    return result


def _load_feedback(request: Request) -> dict | None:
    """Nạp phản hồi user đã đăng nhập → feed ngược vào bài (khép vòng tự học).

    Guest (chưa login) → None → bài luận như cũ.
    """
    try:
        from api.auth import get_current_user
        from engine.tu_vi.feedback_store import validated_atoms, khau_vi
        user = get_current_user(request)
        if not user:
            return None
        uid = user["user_id"]
        val = validated_atoms(uid)
        kv = khau_vi(uid)
        if not val and not kv.get("trai_nghiem"):
            return None
        return {"validated": val, "trai_nghiem": kv.get("trai_nghiem") or []}
    except Exception:
        return None


def _chi_ngay_sinh(b: BirthInput) -> BirthInput:
    return BirthInput(**{k: getattr(b, k) for k in BirthInput.model_fields})


class NarrativeBirthInput(BirthInput):
    force: bool = False  # force=true bỏ cache, sinh lại


@router.post("/3-layer/narrative")
async def narrative_from_birth(birth: NarrativeBirthInput, request: Request,
                               caller: dict = Depends(require_caller)) -> dict:
    """Sinh đoạn mở đầu Lớp 1 'Chuyện về anh' bằng tổng hợp diễn giải (có lưu kết quả theo lá số).

    Tách riêng để màn hình chính hiển thị ngay cấu trúc 3 lớp trước khi tải lời văn.
    """
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    from engine.atomization.narrative_gen import generate_narrative

    base = await render_from_birth(_chi_ngay_sinh(birth))
    # Vòng đời: tuổi mụ (năm ÂM xem − năm ÂM sinh + 1) → giai đoạn × giới → chủ đề + cung nhấn
    from engine.tu_vi.from_birth import nam_am_lich_hien_tai, tuoi_mu as _tuoi_mu
    from engine.tu_vi.vong_doi import giai_doan_song, buoc_ngoat_dai_van, tin_hieu_nam_xem
    ls_in = base["la_so_input"]
    nam_xem = nam_am_lich_hien_tai()   # tháng 1–2 dương trước Tết vẫn là năm âm cũ
    tuoi_mu = _tuoi_mu(birth.birth_datetime_local, timezone=birth.timezone)
    gender_c = ls_in.get("gender", "M")
    ls_in["vong_doi"] = giai_doan_song(tuoi_mu, gender_c)
    ls_in["buoc_ngoat_nhac"] = buoc_ngoat_dai_van(ls_in.get("dai_van_hien_tai"))
    # Cung trọng tâm giai đoạn × giới → tên Việt để LLM nhấn
    _CUNG_NHAN = {
        ("thanh_nien", "nam"): ["Mệnh", "Quan Lộc", "Thiên Di"],
        ("thanh_nien", "nu"): ["Mệnh", "Phu Thê", "Quan Lộc"],
        ("lap_than", "nam"): ["Quan Lộc", "Tài Bạch", "Phu Thê"],
        ("lap_than", "nu"): ["Phu Thê", "Tử Tức", "Quan Lộc"],
        ("tam_thap", "nam"): ["Quan Lộc", "Tài Bạch", "Tử Tức", "Phu Thê"],
        ("tam_thap", "nu"): ["Tử Tức", "Phu Thê", "Phúc Đức"],
        ("tu_thap", "nam"): ["Quan Lộc", "Điền Trạch", "Tật Ách"],
        ("tu_thap", "nu"): ["Tử Tức", "Tật Ách", "Phu Thê", "Phúc Đức"],
        ("ngu_thap", "nam"): ["Quan Lộc", "Điền Trạch", "Tật Ách", "Phúc Đức"],
        ("ngu_thap", "nu"): ["Tử Tức", "Tật Ách", "Phúc Đức"],
        ("luc_thap", "nam"): ["Phúc Đức", "Tật Ách", "Tử Tức"],
        ("luc_thap", "nu"): ["Phúc Đức", "Tật Ách", "Tử Tức"],
    }
    vd = ls_in["vong_doi"]
    ls_in["cung_nhan"] = _CUNG_NHAN.get((vd.get("slug"), vd.get("gioi")), [])
    from engine.tu_vi.vong_doi import CHI as _VD_CHI
    _chi_vi = _VD_CHI[IDX_TO_CHI.index(ls_in["chi"])] if ls_in.get("chi") in IDX_TO_CHI else None
    ls_in["tin_hieu_nam"] = tin_hieu_nam_xem(_chi_vi, nam_xem, tuoi_mu, gender_c) if _chi_vi else []
    # Điểm nổi bật toàn lá — render_from_birth đã quét, dùng lại (top 5 cho khai vị)
    ls_in["highlights"] = (base.get("highlights") or [])[:5]
    result = await run_in_threadpool(generate_narrative, base, ls_in, force=birth.force,
                                       feedback=_load_feedback(request))
    return {
        "narrative": result["narrative"],
        "cached": result["cached"],
        "model": result["model"],
    }


@router.get("/3-layer/chu-de")
async def list_chu_de() -> dict:
    """Danh sách 5 món chính (chủ đề đời sống) cho UI render thẻ."""
    from engine.tu_vi.chu_de import CHU_DE
    return {"chu_de": [
        {"slug": k, "ten": v["ten"], "icon": v["icon"], "goc_nhin": v["goc_nhin"]}
        for k, v in CHU_DE.items()
    ]}


class ChuDeBirthInput(BirthInput):
    chu_de: str = Field(..., max_length=64)
    force: bool = False


@router.post("/3-layer/chu-de")
async def chu_de_from_birth(birth: ChuDeBirthInput, request: Request,
                            caller: dict = Depends(require_caller)) -> dict:
    """Luận theo một chủ đề đời sống (gom tam hợp các cung liên quan kèm lời diễn giải).

    Chỉ gọi khi người dùng mở thẻ chủ đề tương ứng.
    """
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    from engine.tu_vi.chu_de import gom_chu_de
    from engine.atomization.narrative_gen import generate_chu_de_narrative

    base = await render_from_birth(_chi_ngay_sinh(birth))
    ls_in = base["la_so_input"]
    cd = gom_chu_de(birth.chu_de, ls_in, base)
    if not cd:
        return {"error": f"Chủ đề không hợp lệ: {birth.chu_de}"}
    # Bài đọc DETERMINISTIC (phương pháp cổ điển, kèm caveat) — tính trước, độc lập LLM.
    det = {"tu_tuc_reading": cd.get("tu_tuc_reading"),    # con cái (nam-đẩu/bắc-đẩu) — Gia đạo
           "phu_the_signals": cd.get("phu_the_signals")}  # tình duyên (đào hoa/độc thân/duyên xa)
    try:
        result = await run_in_threadpool(generate_chu_de_narrative, cd, ls_in, force=birth.force,
                                           feedback=_load_feedback(request))
        narrative, cached, model = result["narrative"], result["cached"], result["model"]
    except Exception as e:
        # LLM down/timeout → KHÔNG để mất bài đọc deterministic nếu chủ đề có (Gia đạo/Tình duyên).
        if not any(det.values()):
            raise
        narrative, cached, model = None, False, None
        logger.warning("chu_de: LLM narrative thất bại (%s)", type(e).__name__)
    return {
        "slug": cd["slug"], "ten": cd["ten"], "icon": cd["icon"],
        "narrative": narrative, "cached": cached, "model": model,
        **det,
    }


@router.post("/3-layer/chu-de-sau")
async def chu_de_sau_from_birth(birth: ChuDeBirthInput, request: Request,
                                caller: dict = Depends(require_caller)) -> dict:
    """MÓN SÂU: luận 2 trụ (Trung Châu + Trần Đoàn) + xuất xứ + hội tụ/dị biệt.

    User bấm 'Đào sâu' sau khi đã nghe món chính tổng quan.
    """
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    from engine.tu_vi.chu_de import gom_chu_de_sau
    from engine.atomization.narrative_gen import generate_chu_de_sau_narrative

    base = await render_from_birth(_chi_ngay_sinh(birth))
    ls_in = base["la_so_input"]
    cd = gom_chu_de_sau(birth.chu_de, ls_in, base)
    if not cd:
        return {"error": f"Chủ đề không hợp lệ: {birth.chu_de}"}
    try:
        result = await run_in_threadpool(generate_chu_de_sau_narrative, cd, ls_in, force=birth.force,
                                           feedback=_load_feedback(request))
    except Exception as exc:
        # LLM rỗng/timeout → trả lỗi mềm cho UI (KHÔNG để 500 vỡ trang, không lộ ngoại lệ gốc)
        logger.warning("chu_de_sau thất bại cho slug=%s (%s)", cd["slug"], type(exc).__name__)
        return {"error": "Chưa luận sâu được lúc này, vui lòng thử lại sau giây lát.",
                "slug": cd["slug"], "ten": cd["ten"], "icon": cd["icon"]}
    return {
        "slug": cd["slug"], "ten": cd["ten"], "icon": cd["icon"],
        "narrative": result["narrative"], "cached": result["cached"], "model": result["model"],
        # nguyên liệu xuất xứ cho UI hiển thị (minh bạch nguồn)
        "nguyen_lieu": [
            {"sao_vi": b["sao_vi"], "cung_vi": b["cung_vi"], "hoi_tu": b["hoi_tu"],
             "nguon": sorted({v["xuat_xu"] for v in b["views"] if v["xuat_xu"]})}
            for b in cd["sao_blocks"]
        ],
    }


@router.post("/3-layer/gia-vi")
async def gia_vi_from_birth(birth: ChuDeBirthInput,
                            caller: dict = Depends(require_caller)) -> dict:
    """Phái mỏng → câu hỏi gợi ý (Đúng/Chưa/Không) để user tự soi + ta học khẩu vị."""
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    from engine.tu_vi.chu_de import gom_gia_vi
    from engine.atomization.narrative_gen import generate_gia_vi_questions

    base = await render_from_birth(_chi_ngay_sinh(birth))
    atoms = gom_gia_vi(birth.chu_de, base["la_so_input"], base)
    questions = await run_in_threadpool(generate_gia_vi_questions, atoms)
    return {"chu_de": birth.chu_de, "cau_hoi": questions}


class FeedbackInput(BaseModel):
    chu_de: str | None = Field(default=None, max_length=64)
    atom_id: int | None = Field(default=None, ge=0, le=2**63 - 1)
    sao: str | None = Field(default=None, max_length=64)
    cau_hoi: str | None = Field(default=None, max_length=500)
    answer: Literal["dung", "chua", "khong"] | None = None       # dung | chua | khong
    free_text: str | None = Field(default=None, max_length=4000) # kể thêm trải nghiệm

    @field_validator("atom_id", mode="before")
    @classmethod
    def _reject_bool_atom_id(cls, v: object) -> object:
        if isinstance(v, bool):
            raise ValueError("atom_id phải là số nguyên không âm, không phải bool")
        return v

    @field_validator("answer", mode="before")
    @classmethod
    def _norm_answer(cls, v: object) -> object:
        if v is None:
            return None
        if isinstance(v, str):
            import unicodedata
            return unicodedata.normalize("NFC", v).strip().lower()
        return v


def _dep_require_user(request: Request) -> dict:
    import api.auth
    return api.auth.require_user(request)


@router.post("/3-layer/feedback", dependencies=[Depends(_dep_require_user)])
async def save_user_feedback(fb: FeedbackInput, request: Request) -> dict:
    """Lưu phản hồi cá nhân của người dùng (yêu cầu đăng nhập) để cải thiện độ phù hợp gợi mở."""
    from api.auth import require_user
    from engine.tu_vi.feedback_store import save_feedback
    user = require_user(request)  # 401 nếu chưa đăng nhập
    fid = save_feedback(user["user_id"], fb.chu_de, fb.atom_id, fb.sao,
                        fb.cau_hoi, fb.answer, fb.free_text)
    return {"ok": True, "id": fid}


class _HaiNguoi(_CoPhai):
    """Hai người sinh ở hai nơi thì đồng hồ có thể khác nhau (ADR-0040); bỏ trống thì dùng chung `timezone`."""
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)
    timezone1: Optional[str] = Field(default=None, max_length=64)
    timezone2: Optional[str] = Field(default=None, max_length=64)

    @property
    def mui1(self) -> str:
        return self.timezone1 or self.timezone

    @property
    def mui2(self) -> str:
        return self.timezone2 or self.timezone


class HopHonInput(_HaiNguoi):
    birth1: str = Field(..., max_length=64, description="Ngày giờ sinh người 1 (ISO local, vd 1990-05-15T10:30)")
    gender1: Literal["nam", "nữ"] = Field("nam", description="nam | nữ")
    ten1: str = Field("Người 1", max_length=100)
    birth2: str = Field(..., max_length=64, description="Ngày giờ sinh người 2")
    gender2: Literal["nam", "nữ"] = Field("nữ")
    ten2: str = Field("Người 2", max_length=100)

    _norm_genders = field_validator("gender1", "gender2", mode="before")(normalize_gender_nfc)


@router.post("/hop-hon", dependencies=[Depends(cast_throttle)])
async def hop_hon(inp: HopHonInput) -> dict:
    """Hợp Hôn Tam Hệ — đối chiếu độ tương ứng 2 lá số (Tử Vi + Bát Tự + Kinh Dịch).

    Người dùng nhập 2 lá số để xem kết quả, nguyên tắc và hướng dẫn đọc.
    Đọc đồng dạng tham khảo, không phán định số phận.
    """
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.ha_lac.cast import cast_ha_lac
    from engine.tu_vi.hop_hon import phan_tich_hop_hon

    def _gc(g):
        import unicodedata
        s = unicodedata.normalize("NFC", str(g or "")).strip().lower()
        return "nữ" if s in ("nữ", "nu", "f", "female") else "nam"

    g1, g2 = _gc(inp.gender1), _gc(inp.gender2)
    try:
        base1 = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth1, timezone=inp.mui1, gender=g1, tu_hoa_phai=inp.tu_hoa_phai))
        base2 = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth2, timezone=inp.mui2, gender=g2, tu_hoa_phai=inp.tu_hoa_phai))
        ls1, ls2 = base1["la_so_input"], base2["la_so_input"]
        p1 = extract_tu_tru(inp.birth1, inp.mui1)
        p2 = extract_tu_tru(inp.birth2, inp.mui2)
        q1 = cast_ha_lac(birth_datetime_local=inp.birth1, timezone=inp.mui1, gender=g1).get("tien_thien_quai")
        q2 = cast_ha_lac(birth_datetime_local=inp.birth2, timezone=inp.mui2, gender=g2).get("tien_thien_quai")
    except Exception as exc:
        logger.warning("hop_hon: lỗi lập lá số (%s)", type(exc).__name__)
        return {"error": "Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh."}

    kq = phan_tich_hop_hon(ls1, p1, q1, ls2, p2, q2, ten1=inp.ten1, ten2=inp.ten2)
    # Món: năm hợp cưới (đào hoa vận cặp)
    try:
        from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai
        from engine.tu_vi.hop_hon import nam_hop_cuoi
        by1 = nam_am_lich(inp.birth1.strip(), inp.mui1)
        by2 = nam_am_lich(inp.birth2.strip(), inp.mui2)
        kq["nam_hop_cuoi"] = nam_hop_cuoi(ls1, by1, ls2, by2, nam_am_lich_hien_tai(), 10)
    except Exception:
        kq["nam_hop_cuoi"] = None
    return kq


class ThienLuongInput(BaseModel):
    birth: str = Field(..., max_length=64)
    gender: Literal["nam", "nữ"] = "nam"
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@router.post("/thien-luong", dependencies=[Depends(cast_throttle)])
async def thien_luong_endpoint(inp: ThienLuongInput) -> dict:
    """Góc nhìn phái Thiên Lương (đọc tuổi trước sao, Thái Tuế chủ đạo). Song song Trần Đoàn/Trung Châu."""
    from engine.tu_vi.thien_luong import luan_thien_luong
    import unicodedata
    g = "nữ" if unicodedata.normalize("NFC", str(inp.gender or "")).strip().lower() in ("nữ", "nu", "f", "female") else "nam"
    try:
        base = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth, timezone=inp.timezone, gender=g))
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        logger.warning("thien_luong: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc
    ls = base["la_so_input"]
    return luan_thien_luong(ls.get("can"), ls.get("chi"), ls.get("menh_palace"), ls.get("than_palace"))


class CungSauInput(BaseModel):
    birth: str = Field(..., max_length=64)
    gender: Literal["nam", "nữ"] = "nam"
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@router.post("/cung-sau", dependencies=[Depends(cast_throttle)])
async def cung_sau_endpoint(inp: CungSauInput) -> dict:
    """Đọc sâu cung Phúc Đức và Cộng sự từ cổ tịch kèm góc nhìn dân gian Việt (có ghi rõ nguồn)."""
    from engine.tu_vi.cung_sau import doc_phuc_duc, doc_no_boc
    import unicodedata
    g = "nữ" if unicodedata.normalize("NFC", str(inp.gender or "")).strip().lower() in ("nữ", "nu", "f", "female") else "nam"
    try:
        base = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth, timezone=inp.timezone, gender=g))
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        logger.warning("cung_sau: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public
    ls = base["la_so_input"]
    return sanitize_tu_vi_3layer_public({"phuc_duc": doc_phuc_duc(ls), "no_boc": doc_no_boc(ls)})


class DuyenInput(_CoPhai):
    birth: str = Field(..., max_length=64, description="Ngày giờ sinh (ISO local)")
    gender: Literal["nam", "nữ"] = Field("nam")
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)

    _norm_gender = field_validator("gender", mode="before")(normalize_gender_nfc)


@router.post("/duyen", dependencies=[Depends(cast_throttle)])
async def duyen_ca_nhan_endpoint(inp: DuyenInput) -> dict:
    """Duyên của tôi — bộ 4 tính năng cho người ĐANG TÌM:
    chân dung nửa kia · đường tình duyên · năm có duyên · tuổi hợp.
    """
    from engine.tu_vi.duyen import (chan_dung_nua_kia, duyen_ca_nhan, dao_hoa_van, tuoi_hop)
    from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai

    import unicodedata
    g = "nữ" if unicodedata.normalize("NFC", str(inp.gender or "")).strip().lower() in ("nữ", "nu", "f", "female") else "nam"
    try:
        base = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth, timezone=inp.timezone, gender=g, tu_hoa_phai=inp.tu_hoa_phai))
        by = nam_am_lich(inp.birth.strip(), inp.timezone)
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        logger.warning("duyen: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc
    ls = base["la_so_input"]
    nam_xem = nam_am_lich_hien_tai()
    tuoi = nam_xem - by + 1
    return {
        "tuoi_mu": tuoi, "gioi": g,
        "chan_dung_nua_kia": chan_dung_nua_kia(ls),
        "duyen_ca_nhan": duyen_ca_nhan(ls, tuoi, g),
        "nam_co_duyen": dao_hoa_van(ls, by, nam_xem, n_nam=12),
        "tuoi_hop": tuoi_hop(ls.get("chi")),
        "paradigm": "Đọc đồng dạng, không bói. Lá số chỉ thiên hướng — duyên là việc bạn vận hành.",
    }


class GiaDaoInput(_HaiNguoi):
    birth1: str = Field(..., max_length=64)
    gender1: Literal["nam", "nữ"] = "nam"
    ten1: str = Field("Chồng", max_length=100)
    birth2: str = Field(..., max_length=64)
    gender2: Literal["nam", "nữ"] = "nữ"
    ten2: str = Field("Vợ", max_length=100)

    _norm_genders = field_validator("gender1", "gender2", mode="before")(normalize_gender_nfc)


@router.post("/gia-dao", dependencies=[Depends(cast_throttle)])
async def gia_dao(inp: GiaDaoInput) -> dict:
    """Gia Đạo (đã cưới): gia quy ăn ở hợp đạo + năm thuận đón con (tính cho người nữ/mẹ)."""
    from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai
    from engine.tu_vi.gia_dao import gia_quy_an_o, nam_sinh_con

    def _gc(g):
        import unicodedata
        s = unicodedata.normalize("NFC", str(g or "")).strip().lower()
        return "nữ" if s in ("nữ", "nu", "f", "female") else "nam"
    g1, g2 = _gc(inp.gender1), _gc(inp.gender2)
    # năm sinh con: tính cho người NỮ (mẹ); nếu không có nữ → người 1
    if g2 == "nữ":
        me_birth, me_tz = inp.birth2, inp.mui2
    else:
        me_birth, me_tz = inp.birth1, inp.mui1
    try:
        b1 = await render_from_birth(BirthInput(birth_datetime_local=inp.birth1, timezone=inp.mui1, gender=g1, tu_hoa_phai=inp.tu_hoa_phai))
        b2 = await render_from_birth(BirthInput(birth_datetime_local=inp.birth2, timezone=inp.mui2, gender=g2, tu_hoa_phai=inp.tu_hoa_phai))
        by_me = nam_am_lich(me_birth.strip(), me_tz)
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        logger.warning("gia_dao: lỗi dữ liệu đầu vào lập lá số (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được lá số, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc
    ls1, ls2 = b1["la_so_input"], b2["la_so_input"]
    nam_xem = nam_am_lich_hien_tai()
    me_ls = ls2 if g2 == "nữ" else ls1
    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public
    return sanitize_tu_vi_3layer_public({
        "gia_quy": gia_quy_an_o(ls1, ls2, inp.ten1, inp.ten2),
        "nam_sinh_con": nam_sinh_con(me_ls, by_me, nam_xem, 10),
        "paradigm": "Đọc đồng dạng, không bói. Nếp nhà là việc hai người vận hành mỗi ngày.",
    })


class DatTenInput(BaseModel):
    birth_con: str = Field(..., max_length=64, description="Ngày giờ sinh của bé (ISO local)")
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)


@router.post("/dat-ten", dependencies=[Depends(cast_throttle)])
async def dat_ten(inp: DatTenInput) -> dict:
    """Đặt tên con bổ ngũ hành: Bát Tự bé → dụng thần → gợi ý hành + chữ/tên mẫu."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.tu_vi.gia_dao import dat_ten_con
    try:
        pillars = extract_tu_tru(inp.birth_con, inp.timezone)
    except HTTPException:
        raise
    except (ValueError, KeyError, TypeError, ZoneInfoNotFoundError) as exc:
        logger.warning("dat_ten: lỗi dữ liệu đầu vào lập Bát Tự bé (%s)", type(exc).__name__)
        raise HTTPException(
            status_code=422,
            detail="Không lập được Bát Tự cho bé, vui lòng kiểm tra lại thông tin ngày giờ sinh.",
        ) from exc
    return dat_ten_con(pillars)


class LuanConInput(BaseModel):
    birth_con: str = Field(..., max_length=64, description="Ngày giờ sinh của bé (ISO local)")
    gender_con: Literal["nam", "nữ"] = Field("nam", description="nam | nữ")
    bo_birth: Optional[str] = Field(None, max_length=64, description="Ngày sinh của Bố (ISO; giờ tuỳ chọn) — cho đối chiếu trường khí")
    me_birth: Optional[str] = Field(None, max_length=64, description="Ngày sinh của Mẹ (ISO; giờ tuỳ chọn)")
    bo_timezone: Optional[str] = Field(None, max_length=64)      # bố mẹ hay sinh 1943–1975, đồng hồ khác của con (ADR-0040)
    me_timezone: Optional[str] = Field(None, max_length=64)
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)

    _norm_gender = field_validator("gender_con", mode="before")(normalize_gender_nfc)


@router.post("/luan-con", dependencies=[Depends(cast_throttle)])
async def luan_con(inp: LuanConInput) -> dict:
    """Luận lá số con cái: lăng kính trẻ (6 cung) + Bát Tự dụng thần (hướng nuôi)
    + đối chiếu TRƯỜNG NĂNG LƯỢNG bố mẹ (nếu có bát tự bố/mẹ). Đọc cái NỀN, không phán."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.tu_vi.gia_dao import luan_la_so_con
    from engine.tu_vi.hop_hon import _pillars_list, CAN_NH

    def _gc(g):
        import unicodedata
        s = unicodedata.normalize("NFC", str(g or "")).strip().lower()
        return "nữ" if s in ("nữ", "nu", "f", "female") else "nam"

    def _nhat_chu_hanh(birth, mui):
        """Hành nhật chủ từ ngày sinh (giờ tuỳ chọn → mặc định 12:00, day pillar ổn định)."""
        b = birth.strip()
        if "T" not in b:
            b = b + "T12:00"
        try:
            pl = _pillars_list(extract_tu_tru(b, mui or "Asia/Ho_Chi_Minh"))
            if len(pl) >= 3:
                return CAN_NH.get(pl[2][0])
        except Exception:
            return None
        return None

    try:
        base = await render_from_birth(BirthInput(
            birth_datetime_local=inp.birth_con, timezone=inp.timezone, gender=_gc(inp.gender_con)))
        child_ls = base["la_so_input"]
        child_pillars = extract_tu_tru(inp.birth_con, inp.timezone)
    except Exception as exc:
        logger.warning("luan_con: lỗi lập lá số bé (%s)", type(exc).__name__)
        return {"error": "Không lập được lá số cho bé, vui lòng kiểm tra lại thông tin ngày giờ sinh."}

    parents = []
    if inp.bo_birth:
        h = _nhat_chu_hanh(inp.bo_birth, inp.bo_timezone)
        if h:
            parents.append({"vai": "Bố", "hanh": h})
    if inp.me_birth:
        h = _nhat_chu_hanh(inp.me_birth, inp.me_timezone)
        if h:
            parents.append({"vai": "Mẹ", "hanh": h})

    from engine.tu_vi.public_sanitize import sanitize_tu_vi_3layer_public
    out = luan_la_so_con(child_ls, child_pillars, parents or None)
    out["highlights"] = base.get("highlights", [])
    return sanitize_tu_vi_3layer_public(out)


class _PersonIn(BaseModel):
    birth: str = Field(..., max_length=64)
    gender: str = Field("nam", max_length=16)
    ten: str = Field("", max_length=100)
    timezone: Optional[str] = Field(None, max_length=64)      # đồng hồ nơi sinh của riêng người này (ADR-0040); bỏ trống thì theo cả nhóm


class SoSanhInput(_CoPhai):
    me: _PersonIn
    others: list[_PersonIn] = Field(default_factory=list, max_length=20)
    timezone: str = Field("Asia/Ho_Chi_Minh", max_length=64)


@router.post("/duyen-tho")
async def duyen_tho(inp: DuyenInput,
                    caller: dict = Depends(require_caller)) -> dict:
    """Sinh lời văn gợi mở cho mục 'Duyên của tôi' sau khi đã hiện phần cấu trúc."""
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    from engine.atomization.narrative_gen import generate_duyen_narrative
    base = await duyen_ca_nhan_endpoint(inp)
    if base.get("error"):
        return base
    try:
        out = await run_in_threadpool(generate_duyen_narrative, base)
    except Exception as exc:
        logger.warning("duyen_narrative: lỗi sinh lời (%s)", type(exc).__name__)
        return {"error": "Chưa tạo được bài đọc lúc này, vui lòng thử lại sau giây lát."}
    return out


async def _so_sanh_duyen_core(inp: SoSanhInput) -> dict:
    """Core so-sánh nhiều người (KHÔNG auth/rate-limit) — DÙNG CHUNG web route +
    sync bridge AppChat (Iron #1, tránh dedup debt). Xếp hạng độ tương ứng cấu trúc."""
    from engine.bat_tu.tu_tru import extract_tu_tru
    from engine.ha_lac.cast import cast_ha_lac
    from engine.tu_vi.hop_hon import phan_tich_hop_hon

    def _gc(g):
        import unicodedata
        s = unicodedata.normalize("NFC", str(g or "")).strip().lower()
        return "nữ" if s in ("nữ", "nu", "f", "female") else "nam"

    async def _prep(p):
        g = _gc(p.gender)
        mui = p.timezone or inp.timezone
        base = await render_from_birth(BirthInput(
            birth_datetime_local=p.birth, timezone=mui, gender=g, tu_hoa_phai=inp.tu_hoa_phai))
        return (base["la_so_input"], extract_tu_tru(p.birth, mui),
                cast_ha_lac(birth_datetime_local=p.birth, timezone=mui, gender=g).get("tien_thien_quai"))

    try:
        mls, mp, mq = await _prep(inp.me)
    except Exception as exc:
        logger.warning("so_sanh_duyen: lỗi lập lá số của bạn (%s)", type(exc).__name__)
        return {"error": "Không lập được lá số của bạn, vui lòng kiểm tra lại thông tin ngày giờ sinh."}

    ket_qua = []
    for i, o in enumerate(inp.others[:8]):
        try:
            ols, op, oq = await _prep(o)
            r = phan_tich_hop_hon(mls, mp, mq, ols, op, oq,
                                  ten1=inp.me.ten or "Bạn", ten2=o.ten or f"Người {i+1}")
            ket_qua.append({
                "ten": o.ten or f"Người {i+1}", "diem_tong": r["diem_tong"], "muc": r["muc"],
                "ung_nhau": r["truc_cuong_nhu"]["ung_nhau"],
                "diem_noi_bat": (r["khoa_duyen"][:1] or [""])[0],
                "luu_y": (r["cho_phai_giu"][:1] or [""])[0],
            })
        except Exception:
            continue
    ket_qua.sort(key=lambda x: -x["diem_tong"])
    return {"xep_hang": ket_qua,
            "ghi_chu": "Điểm là độ TƯƠNG ỨNG cấu trúc, không phải 'người tốt nhất'. "
                       "Con người thật quan trọng hơn con số — đây chỉ là gợi ý tham khảo."}


@router.post("/so-sanh-duyen")
async def so_sanh_duyen(inp: SoSanhInput,
                        caller: dict = Depends(require_caller)) -> dict:
    """So nhiều người với mình → xếp hạng độ tương ứng (cho người đang phân vân giữa nhiều mối)."""
    rate_limit_caller(caller, bucket=_LLM_BUCKET, limit=_LLM_LIMIT, window_sec=_LLM_WINDOW)
    return await _so_sanh_duyen_core(inp)


@router.get("/danh-muc-sach")
def danh_muc_sach(request: Request) -> dict:
    """Thống kê mức độ khai thác từng đầu sách: đã đọc, đã tách ý, đã đưa vào bài luận. Chỉ tài khoản quản trị xem."""
    from api.auth import require_owner
    require_owner(request)
    from engine.tu_vi.danh_muc import danh_muc
    return danh_muc()
