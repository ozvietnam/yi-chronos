"""Mai Hoa Dịch Số — Niên-Nguyệt-Nhật-Thời Khởi Lệ.

Implementation từ trang 43-45 Mai Hoa. Trans-historical tool — anh
có thể gọi để gieo quẻ thật và lưu vào Prediction table.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional
from zoneinfo import ZoneInfo


# Bảng số quẻ Tiên Thiên (Phục Hy)
QUE_NUMBER_TO_NAME = {
    1: ("Càn", "乾", "☰"),
    2: ("Đoài", "兌", "☱"),
    3: ("Ly", "離", "☲"),
    4: ("Chấn", "震", "☳"),
    5: ("Tốn", "巽", "☴"),
    6: ("Khảm", "坎", "☵"),
    7: ("Cấn", "艮", "☶"),
    8: ("Khôn", "坤", "☷"),
}

QUE_TO_LINES = {
    "Càn": (1, 1, 1),
    "Đoài": (1, 1, 0),
    "Ly": (1, 0, 1),
    "Chấn": (1, 0, 0),
    "Tốn": (0, 1, 1),
    "Khảm": (0, 1, 0),
    "Cấn": (0, 0, 1),
    "Khôn": (0, 0, 0),
}
# (bottom, middle, top) — convention từ dưới lên

LINES_TO_QUE = {v: k for k, v in QUE_TO_LINES.items()}

# Chi → số
CHI_NUMBER = {
    "Tý": 1, "Sửu": 2, "Dần": 3, "Mão": 4,
    "Thìn": 5, "Tỵ": 6, "Ngọ": 7, "Mùi": 8,
    "Thân": 9, "Dậu": 10, "Tuất": 11, "Hợi": 12,
}
_CHI_BY_NORM = {k.lower(): k for k in CHI_NUMBER}
_CHI_BY_NORM["tị"] = "Tỵ"
_CHI_BY_NORM["tí"] = "Tý"


def chuan_chi(chi: str) -> str:
    """Chuẩn hóa địa chi về Unicode NFC và ánh xạ biến thể chính tả 'Tị'→'Tỵ', 'Tí'→'Tý'."""
    import unicodedata

    norm = unicodedata.normalize("NFC", str(chi or "")).strip()
    return _CHI_BY_NORM.get(norm.lower(), norm)


@dataclass
class Hexagram:
    """1 quẻ 6 vạch (trùng quái)."""
    upper_que: str   # quẻ trên (ngoại quái)
    lower_que: str   # quẻ dưới (nội quái)
    upper_num: int
    lower_num: int

    @property
    def lines(self) -> tuple[int, int, int, int, int, int]:
        """6 hào từ dưới lên: lower(bot,mid,top) + upper(bot,mid,top)."""
        return QUE_TO_LINES[self.lower_que] + QUE_TO_LINES[self.upper_que]

    @property
    def name(self) -> str:
        return f"{self.upper_que} / {self.lower_que}"

    def __str__(self) -> str:
        # Render từ trên xuống
        top_lines = QUE_TO_LINES[self.upper_que]
        bot_lines = QUE_TO_LINES[self.lower_que]
        out = [self.name]
        for ln in reversed(top_lines):
            out.append("━━━━━" if ln else "━━ ━━")
        out.append("- - - - -")
        for ln in reversed(bot_lines):
            out.append("━━━━━" if ln else "━━ ━━")
        return "\n".join(out)


@dataclass
class CastResult:
    """Kết quả gieo quẻ Mai Hoa — full schema."""
    timestamp: int
    inputs: dict                  # năm/tháng/ngày/giờ
    upper_num: int
    lower_num: int
    moving_line: int              # 1-6 từ dưới lên
    chinh_quai: Hexagram          # quẻ chính
    bien_quai: Hexagram           # quẻ biến
    ho_quai: Hexagram             # quẻ hỗ
    formula_trace: list[str] = field(default_factory=list)
    # Càn, Khôn thuần không có quẻ hỗ riêng → lấy hỗ của quẻ biến
    ho_used_bien: bool = False
    ho_warning: str = ""


def _mod_or_max(n: int, divisor: int) -> int:
    """Mod, nhưng 0 → divisor (theo Mai Hoa)."""
    r = n % divisor
    return r if r != 0 else divisor


def _du(n: int, chia: int) -> str:
    return f"chia {chia} dư {n % chia}" if n % chia else f"chia hết cho {chia} thì lấy {chia}"


def _build_bien_quai(chinh: Hexagram, moving_line: int) -> Hexagram:
    """Đổi 1 hào ở vị trí moving_line (1-6 từ dưới)."""
    lines = list(chinh.lines)
    lines[moving_line - 1] = 1 - lines[moving_line - 1]
    bot = tuple(lines[:3])
    top = tuple(lines[3:])
    lower = LINES_TO_QUE[bot]
    upper = LINES_TO_QUE[top]
    return Hexagram(
        upper_que=upper, lower_que=lower,
        upper_num=next(k for k, v in QUE_NUMBER_TO_NAME.items() if v[0] == upper),
        lower_num=next(k for k, v in QUE_NUMBER_TO_NAME.items() if v[0] == lower),
    )


def _build_ho_quai(chinh: Hexagram) -> Hexagram:
    """Hỗ quái: hào 2-3-4 = lower mới, hào 3-4-5 = upper mới."""
    L = chinh.lines  # 0=hào 1, 5=hào 6
    bot = (L[1], L[2], L[3])   # hào 2, 3, 4
    top = (L[2], L[3], L[4])   # hào 3, 4, 5
    lower = LINES_TO_QUE[bot]
    upper = LINES_TO_QUE[top]
    return Hexagram(
        upper_que=upper, lower_que=lower,
        upper_num=next(k for k, v in QUE_NUMBER_TO_NAME.items() if v[0] == upper),
        lower_num=next(k for k, v in QUE_NUMBER_TO_NAME.items() if v[0] == lower),
    )


def ho_quai_cua(chinh: Hexagram, bien: Hexagram) -> tuple[Hexagram, bool]:
    """Quẻ hỗ, và có phải lấy từ quẻ biến không.

    乾坤无互,互其变卦 («Đồ giải Mai Hoa Dịch Số» tr. 283): Càn, Khôn không có quẻ hỗ, thì lấy hỗ của quẻ biến. Hào 1 hoặc
    hào 6 động thì hỗ của quẻ biến vẫn là Càn (Khôn); sách không dạy đổi thêm nên để nguyên.
    """
    ho = _build_ho_quai(chinh)
    return (_build_ho_quai(bien), True) if ho.name == chinh.name else (ho, False)


def cast_by_time(
    year_chi: str,
    month: int,
    day: int,
    hour_chi: str,
    *,
    timestamp: Optional[int] = None,
) -> CastResult:
    """Niên-Nguyệt-Nhật-Thời Khởi Lệ — pp bốc Mai Hoa theo thời gian.

    Args:
        year_chi: chi của năm — vd "Mão"
        month:    tháng 1-12
        day:      ngày trong tháng 1-30
        hour_chi: chi của giờ — vd "Ngọ"

    Returns: CastResult với chính + biến + hỗ quái + động hào.
    """
    year_chi = chuan_chi(year_chi)
    hour_chi = chuan_chi(hour_chi)
    y = CHI_NUMBER[year_chi]
    m = month
    d = day
    h = CHI_NUMBER[hour_chi]

    trace = [
        f"Năm {year_chi} = {y}",
        f"Tháng {m} = {m}",
        f"Ngày {d} = {d}",
        f"Giờ {hour_chi} = {h}",
    ]

    # Quẻ trên = (y+m+d) mod 8
    upper_sum = y + m + d
    upper_num = _mod_or_max(upper_sum, 8)
    upper_que = QUE_NUMBER_TO_NAME[upper_num][0]
    trace.append(f"Quẻ trên: {y} + {m} + {d} = {upper_sum}, {_du(upper_sum, 8)} → {upper_que}")

    # Quẻ dưới = (y+m+d+h) mod 8
    lower_sum = y + m + d + h
    lower_num = _mod_or_max(lower_sum, 8)
    lower_que = QUE_NUMBER_TO_NAME[lower_num][0]
    trace.append(f"Quẻ dưới: {y} + {m} + {d} + {h} = {lower_sum}, {_du(lower_sum, 8)} → {lower_que}")

    # Động hào = (y+m+d+h) mod 6
    moving = _mod_or_max(lower_sum, 6)
    trace.append(f"Hào động: {lower_sum} {_du(lower_sum, 6)} → hào {moving}")

    return cast_tu_quai(upper_que, lower_que, moving, trace=trace, timestamp=timestamp,
                        inputs={"year_chi": year_chi, "month": month, "day": day, "hour_chi": hour_chi})


def cast_tu_quai(tren: str, duoi: str, hao: int, *, inputs: Optional[dict] = None, trace: Optional[list[str]] = None,
                 timestamp: Optional[int] = None) -> CastResult:
    """Dựng trọn một quẻ (chính, hỗ, biến) từ quẻ trên, quẻ dưới và hào động."""
    so = {v[0]: k for k, v in QUE_NUMBER_TO_NAME.items()}
    chinh, trace = Hexagram(upper_que=tren, lower_que=duoi, upper_num=so[tren], lower_num=so[duoi]), list(trace or [])
    bien = _build_bien_quai(chinh, hao)
    ho, ho_used_bien = ho_quai_cua(chinh, bien)
    ho_warning = ""
    if ho_used_bien:
        ho_warning = f"Quẻ {chinh.upper_que} thuần không có quẻ hỗ riêng, sách dạy lấy hỗ của quẻ biến: {ho.name}."
        trace.append(ho_warning)

    return CastResult(
        timestamp=timestamp or int(datetime.now().timestamp()),
        inputs=dict(inputs or {}),
        upper_num=so[tren], lower_num=so[duoi], moving_line=hao,
        chinh_quai=chinh,
        bien_quai=bien,
        ho_quai=ho,
        formula_trace=trace,
        ho_used_bien=ho_used_bien,
        ho_warning=ho_warning,
    )


def gieo_luc(luc: Optional[str] = None) -> CastResult:
    """Gieo theo giờ đồng hồ (dương lịch) "YYYY-MM-DDTHH:MM"; bỏ trống thì lấy lúc này ở Việt Nam.

    Sách dặn năm, tháng, ngày đều theo âm lịch («Đồ giải Mai Hoa Dịch Số» tr. 85: 年、月、日都要以农历为准), nên việc
    đổi lịch làm ở đây, không để người hỏi tự đổi. Từ 23 giờ là giờ Tý của ngày sau.
    """
    from engine.yi_wiki.lich_conversion import parse_solar_string, solar_to_lunar

    luc = luc or datetime.now(ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%Y-%m-%dT%H:%M")
    am = solar_to_lunar(parse_solar_string(luc))
    r = cast_by_time(am.year_chi, am.lunar_month, am.lunar_day, am.hour_chi)
    r.inputs.update(luc=luc, nam_am_lich=am.year_can_chi, thang_nhuan=am.is_leap_month)
    return r


def demo():
    """Demo gieo quẻ hôm nay (2026-05-15, giờ Mùi giả định)."""
    # 2026 = năm Bính Ngọ. Năm Ngọ.
    # 2026-05-15 — tháng 5, ngày 15
    # Giờ Mùi (13:00-15:00)
    r = cast_by_time("Ngọ", 5, 15, "Mùi")
    print("═" * 50)
    print("🌌 GIEO QUẺ MAI HOA")
    print("═" * 50)
    print("\n".join(r.formula_trace))
    print()
    print(f"CHÍNH QUÁI: {r.chinh_quai.name}")
    print(r.chinh_quai)
    print(f"\nQUẺ BIẾN (hào {r.moving_line} động): {r.bien_quai.name}")
    print(r.bien_quai)
    print(f"\nQUẺ HỖ: {r.ho_quai.name}")
    print(r.ho_quai)


if __name__ == "__main__":
    demo()
