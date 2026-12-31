"""Tử Vi — Miếu Vượng Hãm (sức mạnh sao tại cung).

Bảng mặc định (từ 2026-12-23, CEO chọn): «Tử Vi Đẩu Số Tân Biên» trang 3–8, năm mức miếu / vượng / đắc /
bình / hãm; bản chép có trang nguồn ở `data/tu_vi/do_sang_tan_bien.json`. Hình "Thập nhị cung miếu vượng lạc
hãm" của Toàn Thư quyển 2 giữ ở `do_sang_toan_thu_zh.json` để đối chiếu (`muc_theo_sach`). ADR-0010.

Thang điểm (mức "lạc" còn trong thang để đọc dữ liệu cũ; bảng mặc định không dùng):
  - Miếu (4 điểm): mạnh nhất
  - Vượng (3 điểm): mạnh
  - Đắc (2 điểm): khá
  - Bình (1 điểm): trung tính
  - Lạc (-1 điểm): yếu
  - Hãm (-2 điểm): yếu nhất

Reference: `data/tu_vi/mieu_vuong_ham.json` schema_version=tu_vi_mieu_vuong_ham_v1
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# Volume mount /opt/yi-chronos/data shadows data/ in Docker — embedded first
_CANDIDATES = [
    ROOT / "embedded_data/tu_vi/mieu_vuong_ham.json",
    ROOT / "data/tu_vi/mieu_vuong_ham.json",
]
DATA_PATH = next((p for p in _CANDIDATES if p.exists()), _CANDIDATES[-1])


@lru_cache(maxsize=1)
def _load_table() -> dict:
    return json.loads(DATA_PATH.read_text())


def level_at(star: str, branch: str) -> str | None:
    """Get level (miếu/vượng/đắc/bình/lạc/hãm) for star at branch."""
    table = _load_table().get("table", {})
    return table.get(star, {}).get(branch)


def level_score(level: str) -> int:
    """Score for a level."""
    levels = _load_table().get("levels", {})
    return levels.get(level, {}).get("score", 0)


def level_label(level: str) -> str:
    """Human-readable label."""
    levels = _load_table().get("levels", {})
    return levels.get(level, {}).get("label", level)


def level_color(level: str) -> str:
    """Color hex for UI."""
    levels = _load_table().get("levels", {})
    return levels.get(level, {}).get("color", "#94a3b8")


def chart_strength(la_so: dict) -> dict:
    """Compute toàn bộ sức mạnh của 14 chính tinh trong lá số.

    Q4 enhancement (2026-05-20): Apply palace weights theo Q4 p0276 r003-r005.
    Sao tốt ở cung cao cường (Mệnh/Phúc/Quan/Điền/Thê) nặng phúc hơn sao tốt ở
    cung ác nhược (Tướng Mạo/Nô Bộc).

    Returns:
        {
          "stars": [{star, branch, level, score, label, palace, palace_tier, weighted_score}],
          "total_score": int (raw sum without weight),
          "weighted_total_score": float (Q4 palace-weighted),
          "verdict": str,
          "strongest": [...],
          "weakest": [...]
        }
    """
    import json as _json
    BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]

    # Load palace weights from Q4 p0276 (prefer embedded_data/ over mounted data/)
    _pw_candidates = (
        ROOT / "embedded_data/tu_vi/palace_weights.json",
        ROOT / "data/tu_vi/palace_weights.json",
    )
    palace_weights_path = next((p for p in _pw_candidates if p.exists()), _pw_candidates[-1])
    palace_tier_map = {}  # palace_name → (tier_name, weight)
    if palace_weights_path.exists():
        pw = _json.loads(palace_weights_path.read_text())
        for tier_name, tier_data in pw.get("tiers", {}).items():
            weight = tier_data.get("weight", 1.0)
            for pal in tier_data.get("palaces", []):
                palace_tier_map[pal] = (tier_name, weight)

    # Build branch_index → palace_name lookup
    branch_to_palace = {}
    for p in la_so.get("palaces", []):
        branch_to_palace[p["branch_index"]] = p["name"]

    chinh = la_so.get("chinh_tinh", {})
    stars_data = []
    total = 0
    weighted_total = 0.0
    for star, branch_idx in chinh.items():
        branch = BRANCHES[branch_idx]
        level = level_at(star, branch)
        if level is None:
            continue
        score = level_score(level)
        total += score

        # Apply palace weight (Q4)
        palace_name = branch_to_palace.get(branch_idx, "?")
        tier_name, weight = palace_tier_map.get(palace_name, ("cận_cường", 1.0))
        # Special rule: Tật Ách/Thiên Di + sao Miếu → đảo ngược ác sát thành quý (×1.3)
        if palace_name in ("Tật Ách", "Thiên Di") and level == "miếu":
            weight *= 1.3
        weighted_score = round(score * weight, 2)
        weighted_total += weighted_score

        stars_data.append({
            "star": star,
            "branch": branch,
            "level": level,
            "score": score,
            "label": level_label(level),
            "color": level_color(level),
            "palace": palace_name,
            "palace_tier": tier_name,
            "palace_weight": weight,
            "weighted_score": weighted_score,
        })

    # Sort by score
    sorted_stars = sorted(stars_data, key=lambda s: -s["score"])
    strongest = sorted_stars[:3]
    weakest = sorted_stars[-3:]

    # Verdict based on total
    if total >= 30:
        verdict = "rất vượng — 14 chính tinh hầu hết đắc địa, lá số có khí thế mạnh"
    elif total >= 15:
        verdict = "vượng — đa số chính tinh đắc địa, lá số khá tốt"
    elif total >= 0:
        verdict = "bình — cát hung lẫn, không đặc biệt thiên về bên nào"
    elif total >= -15:
        verdict = "yếu — nhiều chính tinh hãm, cần cẩn trọng"
    else:
        verdict = "rất yếu — đa số chính tinh hãm, lá số gặp nhiều thử thách"

    return {
        "stars": stars_data,
        "total_score": total,
        "weighted_total_score": round(weighted_total, 2),
        "verdict": verdict,
        "strongest": strongest,
        "weakest": weakest,
        "palace_weights_source": "Tử Vi Đẩu Số Toàn Thư (quyển 4)",
    }


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(ROOT))
    from engine.tu_vi.an_sao import cast_la_so
    from core.chronos import calculate_chronos_state

    chronos = calculate_chronos_state("1990-05-15T10:30:00", "Asia/Ho_Chi_Minh")
    d_str, m_str, _ = chronos.almanac.lunar_date.split("/")
    year_parts = chronos.ganzhi.year.split()
    la_so = cast_la_so(
        lunar_month=int(m_str), lunar_day=int(d_str), hour_branch="Tý",
        year_stem=year_parts[0], year_branch=year_parts[1], gender="nam",
    )
    result = chart_strength(la_so)
    print("=== Sức mạnh lá số mẫu ===")
    print(f"Total: {result['total_score']} → {result['verdict']}\n")
    for s in result['stars']:
        print(f"  {s['star']:12s} tại {s['branch']:5s} = {s['level']:8s} ({s['score']:+d})")
    print(f"\nStrongest: {[(s['star'], s['level']) for s in result['strongest']]}")
    print(f"Weakest:   {[(s['star'], s['level']) for s in result['weakest']]}")


# ─── Hình trong sách (có nguồn từng ô) ─────────────────────────────────────────
# Bản chép hình 十二宫庙旺落陷图 của Tử Vi Đẩu Số Toàn Thư, quyển 2 (trang in 87),
# chép từ ảnh quét 400 dpi ngày 2026-12-22. Bảng `mieu_vuong_ham.json` đang dùng
# KHÔNG trùng hình này (xem `so_voi_bang_dang_dung`); đổi bảng mặc định là việc
# chờ CEO quyết, nên ở đây chỉ đọc và so, không thay kết quả luận.
_HINH_CANDIDATES = [
    ROOT / "embedded_data/tu_vi/do_sang_toan_thu_zh.json",
    ROOT / "data/tu_vi/do_sang_toan_thu_zh.json",
]
_CHI_MA = {"Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin", "Tỵ": "ti",
           "Ngọ": "ngo", "Mùi": "mui", "Thân": "than", "Dậu": "dau", "Tuất": "tuat", "Hợi": "hoi"}


@lru_cache(maxsize=1)
def _load_hinh() -> dict:
    duong = next((p for p in _HINH_CANDIDATES if p.exists()), None)
    if duong is None:
        return {}
    return json.loads(duong.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def _bang_theo_hinh() -> dict:
    """{sao: {mã chi: tên mức}} dựng từ hình. Ô bản in ghi hai lần hoặc không ghi thì bỏ trống."""
    d = _load_hinh()
    if not d:
        return {}
    ten_muc = {m["ma"]: m["ten"] for m in d["muc"]}
    chu = d["chu_viet_tat"]
    chinh = set(d["chinh_tinh"])
    bo = {(g["sao"], g["chi"]) for g in d.get("ghi_chu_ban_in", [])}
    bang: dict = {}
    for ma_muc, cot in d["hinh"].items():
        for chi, cac_chu in cot.items():
            for c in cac_chu:
                sao = chu.get(c)
                if sao in chinh and (sao, chi) not in bo:
                    bang.setdefault(sao, {})[chi] = ten_muc[ma_muc]
    return bang


def muc_theo_hinh(star: str, branch: str) -> str | None:
    """Mức sáng của sao ở cung theo hình trong Toàn Thư; None khi hình không ghi (hoặc ghi hai lần)."""
    return _bang_theo_hinh().get(star, {}).get(_CHI_MA.get(branch, branch))


_TAN_BIEN_CANDIDATES = [
    ROOT / "embedded_data/tu_vi/do_sang_tan_bien.json",
    ROOT / "data/tu_vi/do_sang_tan_bien.json",
]
_TRUNG_CHAU_CANDIDATES = [
    ROOT / "embedded_data/tu_vi/do_sang_trung_chau.json",
    ROOT / "data/tu_vi/do_sang_trung_chau.json",
]
SACH_CO_BANG = ("toan_thu", "tan_bien", "trung_chau")   # mỗi sách một bảng, có nguồn từng ô (ADR-0010)


def _doc_bang_theo_sao(cac_duong: list[Path]) -> dict:
    duong = next((p for p in cac_duong if p.exists()), None)
    if duong is None:
        return {}
    d = json.loads(duong.read_text(encoding="utf-8"))
    return {sao: {_CHI_MA[c]: muc for muc, ds in theo.items() for c in ds} for sao, theo in d["theo_sao"].items()}


@lru_cache(maxsize=1)
def _bang_tan_bien() -> dict:
    """{sao: {mã chi: tên mức}} theo «Tử Vi Đẩu Số Tân Biên» (Vân Đằng Thái Thứ Lang), trang 3–8."""
    return _doc_bang_theo_sao(_TAN_BIEN_CANDIDATES)


@lru_cache(maxsize=1)
def _bang_trung_chau() -> dict:
    """{sao: {mã chi: tên mức}} theo «Trung Châu Tử Vi Đẩu Số» quyển 1, trang tệp 32."""
    return _doc_bang_theo_sao(_TRUNG_CHAU_CANDIDATES)


def muc_theo_sach(star: str, branch: str, sach: str = "toan_thu") -> str | None:
    """Mức sáng của sao ở cung theo MỘT cuốn sách có nguồn: "toan_thu" (hình quyển 2), "tan_bien" hoặc "trung_chau"."""
    if sach not in SACH_CO_BANG:
        raise ValueError(f"chưa có bảng độ sáng của sách: {sach}")
    bang = {"toan_thu": _bang_theo_hinh, "tan_bien": _bang_tan_bien, "trung_chau": _bang_trung_chau}[sach]()
    return bang.get(star, {}).get(_CHI_MA.get(branch, branch))


def nguon_hinh() -> dict:
    """Nơi lấy hình (sách, trang in, trang tệp, cách chép) để hiện kèm khi cần dẫn nguồn."""
    return dict(_load_hinh().get("nguon", {}))


def _nhom(muc: str | None) -> str:
    if muc in ("miếu", "vượng", "đắc"):
        return "sang"
    if muc in ("hãm", "lạc", "bất đắc"):
        return "toi"
    return "giua"


def muc_toan_thu_co_bu(star: str, branch: str) -> str | None:
    """Mức sáng theo «Toàn Thư» quyển 2: ưu tiên hình vẽ, bổ sung 7 ô hình trống từ lời quyển 2."""
    muc = muc_theo_sach(star, branch, "toan_thu")
    if muc is not None:
        return muc
    chi = _CHI_MA.get(branch, branch)
    return next(
        (b["muc"] for b in _load_hinh().get("loi_quyen_2", {}).get("bu", []) if b["sao"] == star and b["chi"] == chi),
        None,
    )


def nhom_sang(star: str, branch: str, sach: str = "") -> str:
    """"sang" / "toi" / "" của sao ở cung. Có `sach` thì xét theo bảng của chính sách ấy, vì mỗi sách gọi sáng, tối một khác (ADR-0041).

    Toàn Thư: ô hình để trống thì lấy lời tả của cùng quyển 2. Bảng Tân Biên là bảng mặc định của trang."""
    if not sach or sach == "tan_bien":
        muc = level_at(star, branch)
    elif sach == "toan_thu":
        muc = muc_toan_thu_co_bu(star, branch)
    else:
        muc = muc_theo_sach(star, branch, sach)
    return "" if (n := _nhom(muc)) == "giua" else n


def so_voi_bang_dang_dung(sach: str = "toan_thu") -> dict:
    """So bảng đang dùng với bảng của một cuốn sách, từng ô (14 sao × 12 cung).

    Trả về số ô giống, khác, sách không ghi, và danh sách ô đảo hẳn sáng ↔ tối.
    """
    cu = _load_table().get("table", {})
    giong = khac = khong_ghi = 0
    dao: list[dict] = []
    for sao, hang in cu.items():
        for chi, muc_cu in hang.items():
            muc_hinh = muc_theo_sach(sao, chi, sach)
            if muc_hinh is None:
                khong_ghi += 1
            elif muc_hinh == muc_cu:
                giong += 1
            else:
                khac += 1
                if {_nhom(muc_cu), _nhom(muc_hinh)} == {"sang", "toi"}:
                    dao.append({"sao": sao, "chi": chi, "dang_dung": muc_cu, "hinh": muc_hinh})
    return {"giong": giong, "khac": khac, "hinh_khong_ghi": khong_ghi, "dao_sang_toi": dao}


def hai_sach_giong_nhau() -> tuple[int, int]:
    """(số ô hai sách ghi cùng một mức, số ô cả hai sách đều ghi)."""
    tt, tb = _bang_theo_hinh(), _bang_tan_bien()
    chung = [(s, c) for s in tt for c in tt[s] if c in tb.get(s, {})]
    return sum(1 for s, c in chung if tt[s][c] == tb[s][c]), len(chung)
