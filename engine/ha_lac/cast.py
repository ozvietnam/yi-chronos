"""Top-level Bát Tự Hà Lạc orchestrator.

Public function:
    cast_ha_lac(birth_datetime_local, timezone='Asia/Ho_Chi_Minh', gender='nam')

Returns a JSON-serializable dict with:
- tien_thien_quai (先天卦, fate hexagram)
- hau_thien_quai (後天卦, operating hexagram)
- nguyen_duong (moving line) for each
- decade trajectory (12 stages from ~age 1 to ~age 84-90)
- intermediate Thiên/Địa numbers (for explainability)
- notes (any flagged caveats)
"""

from __future__ import annotations

import unicodedata

from engine.bat_tu import extract_tu_tru

from .decade_trajectory import build_trajectory
from .hau_thien import derive_hau_thien
from .ho_quai import derive_ho_quai
from .hoa_cong import analyze_hoa_cong_nguyen_khi, mua_theo_tiet_khi
from .menh_hop_cach import (
    evaluate_menh_hop_cach,
    verify_tien_thien_parity_invariant,
)
from .nguyen_duong import nguyen_duong_line
from .nien_menh_dac_the import (
    evaluate_dac_the,
    evaluate_nien_menh_vs_que_tien_thien,
)
from .thoi_que import describe_thoi_cau_truc
from .number_pools import compute_number_pools
from .constants import TEN_NGUYEN
from .quai_assembly import assemble_tien_thien, nguyen_cua_nam


METHOD_ID = "bat_tu_ha_lac_v1"
SOURCE_REF = (
    "Xuân Cang, «Tám chữ Hà Lạc và quỹ đạo đời người», tr. 29–40: phép lập quẻ, nguyên đường, Hậu thiên, quẻ hỗ, "
    "Hóa công, Nguyên khí, đại vận. Sách này soạn theo Học Năng, «Bát Tự Hà Lạc Lược Khảo» (Sài Gòn, 1974)."
)


def _safe_call(fn, **kwargs):
    """Safe wrapper — catch error so cast doesn't fail if 1 sub-engine has issue."""
    try:
        return fn(**kwargs)
    except Exception as e:
        return {"_error": type(e).__name__}


def _compute_menh_hop_cach(
    birth_dt_str,
    tu_tru,
    tien_thien,
    nd_tien,
    pools,
    year_stem,
    so_tiet_khi,
    structural_trigrams: list[str] | None = None,
) -> dict | None:
    """Helper — evaluate Mệnh Hợp Cách 10 tiêu chuẩn."""
    try:
        season = mua_theo_tiet_khi(so_tiet_khi)
        # Nạp âm: lấy từ trụ năm nếu có, nếu thiếu (extract_tu_tru) thì tra NAP_AM_MAP.
        year_pillar = tu_tru["pillars"]["year"]
        nap_am_raw = year_pillar.get("nap_am") or year_pillar.get("element") or ""
        if not nap_am_raw:
            from engine.bat_tu.compatibility import NAP_AM_MAP
            nap_am_raw = NAP_AM_MAP.get((year_pillar["stem"], year_pillar["branch"]), "")
        # Map to one of Kim/Mộc/Thủy/Hỏa/Thổ
        mang = None
        for k in ("Kim", "Mộc", "Thủy", "Hỏa", "Thổ"):
            if k.lower() in str(nap_am_raw).lower():
                mang = k
                break
        year_polarity = "dương" if year_stem in ("Giáp", "Bính", "Mậu", "Canh", "Nhâm") else "âm"
        # Tháng ÂM LỊCH cho TC4 Nguyệt lệnh (sxtwl, cùng converter Tử Vi dùng).
        # Convert fail → None, TC4 tự ghi "Thiếu tháng âm lịch" (quote-or-silence).
        birth_month_amlich = None
        try:
            from engine.yi_wiki.lich_conversion import parse_solar_string, solar_to_lunar
            birth_month_amlich = solar_to_lunar(parse_solar_string(birth_dt_str)).lunar_month
        except Exception:
            pass
        # TC3: lời hào nguyên đường từ seed (None nếu chưa phủ → TC3 giữ 0, tuân thủ quote-or-silence).
        from .loi_hao import get_loi_hao
        loi_hao_nd = get_loi_hao(tien_thien.name_vi, nd_tien)
        result = evaluate_menh_hop_cach(
            source_quai_name=tien_thien.name_vi,
            upper_trigram=tien_thien.upper_trigram,
            lower_trigram=tien_thien.lower_trigram,
            binary_top_down=tien_thien.binary_top_down,
            nguyen_duong_line=nd_tien,
            year_polarity=year_polarity,
            so_duong=pools.tien_raw,
            so_am=pools.dia_raw,
            season_key=season,
            birth_month_amlich=birth_month_amlich,
            mang_nap_am=mang,
            loi_hao_nd=loi_hao_nd,
            year_stem=year_stem,
            structural_trigrams=structural_trigrams,
        )
        return result.to_dict()
    except Exception as e:
        return {"_error": type(e).__name__}


def _so_tiet_khi(birth_datetime_local: str, timezone: str) -> int:
    """Số thứ tự tiết khí đang chạy lúc sinh (0 = Đông chí … 12 = Hạ chí), tính theo giờ giao tiết thật."""
    from core.chronos import gio_lap_la
    from core.tiet_khi import tiet_khi_hien_tai

    return tiet_khi_hien_tai(gio_lap_la(birth_datetime_local, timezone))[0]


def _compute_hoa_cong_nguyen_khi(so_tiet_khi, tu_tru, tien_thien, hau_thien, ho_tien, ho_hau) -> dict | None:
    """Gom tám quẻ đơn của cấu trúc (Tiên thiên, Hậu thiên, hai quẻ hỗ) rồi xét Hóa công, Nguyên khí (tr. 37–38)."""
    trigrams = []
    for q in (tien_thien, hau_thien):
        trigrams += [q.upper_trigram, q.lower_trigram]
    for h in (ho_tien, ho_hau):
        if h:
            trigrams += [h.get("ngoai_ho_trigram"), h.get("noi_ho_trigram")]
    year = tu_tru["pillars"]["year"]
    return analyze_hoa_cong_nguyen_khi(
        season=mua_theo_tiet_khi(so_tiet_khi),
        year_stem=year["stem"],
        year_branch=year["branch"],
        structural_trigrams=[t for t in trigrams if t],
    )


_CAN = ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
_CHI = ("Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi")


def _nam_can_chi(birth_datetime_local: str, tru_nam: dict) -> int:
    """Năm dương lịch mà năm can chi của trụ năm bắt đầu (người sinh đầu năm dương lịch còn thuộc năm can chi trước)."""
    nam = int(birth_datetime_local[:4])
    can, chi = _CAN.index(tru_nam["stem"]), _CHI.index(tru_nam["branch"])
    for n in (nam, nam - 1, nam + 1):
        if (n - 4) % 10 == can and (n - 4) % 12 == chi:
            return n
    raise ValueError(f"Trụ năm {tru_nam['stem']} {tru_nam['branch']} không khớp năm {nam}")


def tuoi_ha_lac(ha_lac_state: dict, luc_xem: str | None = None) -> int:
    """Tuổi theo cách đếm của sách: năm sinh là tuổi 1.

    Xuân Cang, «Tám chữ Hà Lạc»: đại vận đầu của người sinh năm 1955 ghi «01–06 tuổi» ứng các năm 1955–1960 (tr. 40, 42);
    «lấy số tuổi trừ đi 1, cộng với năm sinh dương lịch sẽ ra năm dương lịch tương ứng với quẻ», và «năm âm lịch là
    thời gian dùng trong dự đoán Hà Lạc» (tr. 43). `luc_xem` là ngày giờ dương lịch dạng ISO; bỏ trống là bây giờ.
    """
    from engine.tu_vi.from_birth import nam_am_lich, nam_am_lich_hien_tai

    nam_xem = nam_am_lich(luc_xem) if luc_xem else nam_am_lich_hien_tai()
    return nam_xem - ha_lac_state["nam_sinh"] + 1


def cast_ha_lac(
    *,
    birth_datetime_local: str,
    timezone: str = "Asia/Ho_Chi_Minh",
    gender: str = "nam",
    birth_hour_known: bool = True,
) -> dict:
    """Compute Bát Tự Hà Lạc from a birth datetime."""
    norm_gender = unicodedata.normalize("NFC", str(gender)).strip().casefold() if gender is not None else ""
    if norm_gender in ("nam", "male", "m"):
        gender = "nam"
    elif norm_gender in ("nữ", "nu", "female", "f"):
        gender = "nữ"
    else:
        raise ValueError("gender must be 'nam' or 'nữ'")

    # Step 1: Tứ trụ via existing Bát Tự engine.
    tu_tru = extract_tu_tru(birth_datetime_local, timezone)
    from core.doi_gio import gio_chuan
    lap_la = gio_chuan(birth_datetime_local, timezone)      # tháng sinh cũng tính theo giờ đã lùi (ADR-0040)

    # Step 2: number pools.
    pools = compute_number_pools(tu_tru["pillars"])

    # Step 3: Tiên thiên quái.
    year_stem = tu_tru["pillars"]["year"]["stem"]
    nam_sinh = _nam_can_chi(birth_datetime_local, tu_tru["pillars"]["year"])
    nguyen = nguyen_cua_nam(nam_sinh)
    tien_thien = assemble_tien_thien(
        pools_tien_reduced=pools.tien_reduced,
        pools_dia_reduced=pools.dia_reduced,
        year_stem=year_stem,
        gender=gender,
        nguyen=nguyen,
    )

    # Step 4: nguyên đường for Tiên thiên.
    hour_branch = tu_tru["pillars"]["hour"]["branch"]
    so_tiet_khi = _so_tiet_khi(birth_datetime_local, timezone)
    nd_tien, nd_tien_notes = nguyen_duong_line(
        tien_thien.binary_top_down, hour_branch, gender=gender, sau_dong_chi=so_tiet_khi < 12,
    )

    # Step 5: Hậu thiên + its nguyên đường.
    hau_thien, nd_hau, hau_notes = derive_hau_thien(tien_thien, nd_tien, hour_branch)

    # Step 5b: Hỗ quái cho cả Tiên Thiên + Hậu Thiên (Xuân Cang p.4)
    try:
        ho_tien = derive_ho_quai(tien_thien.binary_top_down, source_name=tien_thien.name_vi).to_dict()
    except Exception:
        ho_tien = None
    try:
        ho_hau = derive_ho_quai(hau_thien.binary_top_down, source_name=hau_thien.name_vi).to_dict()
    except Exception:
        ho_hau = None

    # Step 6: decade trajectory.
    trajectory = build_trajectory(
        tien_binary=tien_thien.binary_top_down,
        hau_binary=hau_thien.binary_top_down,
        nguyen_duong_tien=nd_tien,
        nguyen_duong_hau=nd_hau,
    )

    # Step 6b: inject lời hào Kinh Dịch per stage (v3 roadmap #5, seed Xuân Cang).
    # Quote-or-silence: quẻ/hào chưa có trong seed → loi_hao=None, không bịa.
    from .loi_hao import loi_hao_for_stage
    for stage in trajectory:
        quai_name = tien_thien.name_vi if stage["hexagram"] == "tien" else hau_thien.name_vi
        stage["loi_hao"] = loi_hao_for_stage(quai_name, stage["line_position"])

    # Step 6c: các quẻ năm của từng đại vận (tr. 41–44).
    from .van_nam import gan_van_nam
    gan_van_nam(trajectory, {"tien": tien_thien.binary_top_down, "hau": hau_thien.binary_top_down},
                tuoi_duong=year_stem in ("Giáp", "Bính", "Mậu", "Canh", "Nhâm"), nam_sinh=nam_sinh)

    all_notes = list(tien_thien.notes) + nd_tien_notes + hau_notes
    structural_trigrams = [
        t
        for t in (
            tien_thien.upper_trigram,
            tien_thien.lower_trigram,
            hau_thien.upper_trigram,
            hau_thien.lower_trigram,
            (ho_tien or {}).get("ngoai_ho_trigram"),
            (ho_tien or {}).get("noi_ho_trigram"),
            (ho_hau or {}).get("ngoai_ho_trigram"),
            (ho_hau or {}).get("noi_ho_trigram"),
        )
        if t
    ]

    if not verify_tien_thien_parity_invariant(tien_thien.name_vi, pools.dia_reduced):
        raise AssertionError(
            f"Vi phạm bất biến chẵn-lẻ Tiên Thiên Hà Lạc: "
            f"quai={tien_thien.name_vi!r}, dia_reduced={pools.dia_reduced}"
        )

    result = {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "birth_datetime_local": birth_datetime_local,
        "timezone": timezone,
        "gender": gender,
        "year_stem_polarity": (
            "dương" if year_stem in ("Giáp", "Bính", "Mậu", "Canh", "Nhâm") else "âm"
        ),
        "hour_branch": hour_branch,
        "number_pools": pools.to_dict(),
        "nguyen": TEN_NGUYEN[nguyen],
        "nam_sinh": nam_sinh,            # năm dương lịch mà năm can chi của trụ năm bắt đầu
        "tien_thien_quai": {
            **tien_thien.to_dict(),
            "nguyen_duong_line": nd_tien,
        },
        "hau_thien_quai": {
            **hau_thien.to_dict(),
            "nguyen_duong_line": nd_hau,
        },
        "ho_quai_tien": ho_tien,
        "ho_quai_hau": ho_hau,
        "hoa_cong_nguyen_khi": _compute_hoa_cong_nguyen_khi(
            so_tiet_khi, tu_tru, tien_thien, hau_thien, ho_tien, ho_hau
        ),
        "menh_hop_cach": _compute_menh_hop_cach(
            lap_la,
            tu_tru,
            tien_thien,
            nd_tien,
            pools,
            year_stem,
            so_tiet_khi,
            structural_trigrams=structural_trigrams,
        ),
        "thoi_que": describe_thoi_cau_truc(tien_thien.name_vi, hau_thien.name_vi),
        "nien_menh_vs_que_TT": _safe_call(
            evaluate_nien_menh_vs_que_tien_thien,
            can_chi_nam=f"{tu_tru['pillars']['year']['stem']} {tu_tru['pillars']['year']['branch']}",
            que_tien_thien_upper=tien_thien.upper_trigram,
        ),
        "dac_the": _safe_call(
            evaluate_dac_the,
            can_nam=tu_tru["pillars"]["year"]["stem"],
            can_chi_nam=f"{tu_tru['pillars']['year']['stem']} {tu_tru['pillars']['year']['branch']}",
        ),
        "decade_trajectory": trajectory,
        "lifespan_span": {
            "start_age": trajectory[0]["age_start"] if trajectory else 1,
            "end_age": trajectory[-1]["age_end"] if trajectory else 0,
            "total_years": sum(t["years_span"] for t in trajectory),
        },
        "notes": all_notes,
        "interpretation_hint": (
            "Quẻ Tiên thiên ứng với tiền vận, quẻ Hậu thiên ứng với hậu vận. "
            "Mỗi hào là một đại vận: hào dương chín năm, hào âm sáu năm. "
            "Đại vận đầu tiên là hào nguyên đường, rồi đi lên; hết hào 6 thì vòng về hào 1 "
            "(Xuân Cang, «Tám chữ Hà Lạc», tr. 39)."
        ),
    }
    if not birth_hour_known:
        result["birth_hour_known"] = False
        result["hour_uncertainty_warning"] = (
            "Chưa xác định giờ sinh: Bát Tự Hà Lạc phụ thuộc trực tiếp vào trụ giờ "
            "(trên lịch 150 năm, mặc định 12:00 Ngọ làm sai 89.80% quẻ Tiên Thiên và 90.67% quẻ Hậu Thiên). "
            "Cần tìm lại giờ sinh trước khi đọc quẻ mệnh."
        )
    return result
