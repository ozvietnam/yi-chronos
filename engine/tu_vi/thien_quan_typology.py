"""Tử Vi — Thiên Quán Phân Cung 36 Archetypes Typology.

Theo Q4 p0268-p0271 (Phase A Batch 3-4 thâm nhuần 2026-05-20):
12 giờ × 3 khắc (thượng/trung/hạ tứ khắc) = 36 archetypes.

Input: birth_hour + khac_level → output: archetype profile.
KHÔNG cần lá số đầy đủ — chỉ cần giờ sinh.

Iron Rule #6: "Bất khả chấp nhất" (Q4 p0299 r018) — KHÔNG predict cứng.
"""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

from engine.tu_vi._data_path import resolve_tu_vi_data

ROOT = Path(__file__).resolve().parents[2]
DATA_PATH = resolve_tu_vi_data("thien_quan_36_archetypes.json")

KHAC_LEVELS = ["thượng", "trung", "hạ"]
HOUR_BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


@lru_cache(maxsize=1)
def _load_data() -> dict:
    return json.loads(DATA_PATH.read_text())


_KHAC_PHU_MAU_VI: dict[str | None, str] = {
    None: "Chưa ghi rõ trong bản in cổ",
    "(không rõ — bất đắc lực)": "Chưa ghi rõ (cổ văn nhận xét bất đắc lực)",
    "tiên_khắc_mẫu": "Theo cổ văn: thiên hướng sớm vất vả với mẹ (chỉ tham khảo)",
    "tiên_khắc_phụ": "Theo cổ văn: thiên hướng sớm vất vả với cha (chỉ tham khảo)",
    "tiên_khắc_vô (= mẹ?)": "Bản in cổ mờ, chưa xác định rõ nghĩa",
    "vô_khắc_phá": "Không khắc phá",
}


_PUBLIC_PHRASE_SOFTEN: tuple[tuple[str, str], ...] = (
    ("tự lập, mẹ mất sớm", "theo nếp diễn đạt cổ, sớm tự lập và xa sự chở che sớm của mẹ"),
    ("tự lập, cha mất sớm", "theo nếp diễn đạt cổ, sớm tự lập và xa sự chở che sớm của cha"),
    ("cha mất sớm", "theo nếp diễn đạt cổ, thiên hướng sớm tự lập và xa sự chở che sớm của cha"),
    ("mẹ mất sớm", "theo nếp diễn đạt cổ, thiên hướng sớm tự lập và xa sự chở che sớm của mẹ"),
    ("cha mất", "theo nếp diễn đạt cổ, thiên hướng sớm tự lập xa cha"),
    ("mẹ mất", "theo nếp diễn đạt cổ, thiên hướng sớm tự lập xa mẹ"),
    ("y lộc vất vả, sự nghiệp thoái đa", "giai đoạn đầu cần tự xoay xở nhiều, đường nghề dễ đổi hướng trước khi ổn định"),
    ("lao lực cả đời", "dễ dồn nhiều sức lực nên cần giữ nhịp nghỉ ngơi cân bằng"),
    ("con đầu hư sau", "chuyện con cái cần thêm kiên nhẫn uốn nắn giai đoạn đầu"),
    ("con đầu hư", "chuyện con cái cần thêm kiên nhẫn uốn nắn giai đoạn đầu"),
    ("con cái có tai ương", "chuyện con cái cần lưu tâm thêm về an toàn và sức khỏe"),
    ("có tai ương", "cần lưu tâm thêm về an toàn và sức khỏe"),
    ("tổn thê hoán tục (vợ thay đổi)", "quan hệ gắn bó cần nhiều kiên nhẫn lắng nghe"),
    ("vợ thay đổi liên tục", "đường gắn bó đòi hỏi sự bền bỉ và lắng nghe"),
    ("hôn nhân tái nhiều lần", "chuyện gắn bó dễ qua nhiều giai đoạn điều chỉnh"),
    ("10 thành 9 bại", "dễ gặp nhiều lần thử sai trước khi vững vàng"),
    ("mười thành chín bại", "dễ gặp nhiều lần thử sai trước khi vững vàng"),
    ("mệnh tăng đạo, thân lao lực", "ưa đời sống tĩnh lặng và thường tự gánh nhiều việc"),
    ("anh em bạc tình", "quan hệ người thân đôi lúc ít đồng điệu, nên giữ ranh giới rõ"),
    ("huynh đệ vô tình", "quan hệ anh em đôi lúc ít đồng điệu, nên giữ ranh giới rõ"),
    ("lục thân vô tình", "quan hệ họ hàng đôi lúc ít đồng điệu, nên giữ ranh giới rõ"),
    ("sớm khắc cha", "sớm tự lập xa cha"),
    ("sớm khắc mẹ", "sớm tự lập xa mẹ"),
)


def _soften_public_text(val: object) -> object:
    if not isinstance(val, str):
        return val
    out = val
    for old, new in _PUBLIC_PHRASE_SOFTEN:
        out = re.sub(re.escape(old), new, out, flags=re.IGNORECASE)
    out = re.sub(r",\s+theo nếp diễn đạt cổ", "; theo nếp diễn đạt cổ", out)
    out = re.sub(r";\s*;", ";", out).strip()
    if out:
        out = out[0].upper() + out[1:]
    return out


def _format_public_archetype(raw: dict) -> dict:
    """Chuẩn hóa nhãn hiển thị từ bản số hóa thô (giữ nguyên JSON gốc để đối chiếu)."""
    cung = str(raw.get("cung_name") or "").strip()
    if not cung or "chưa định danh" in cung.lower() or "unnamed" in cung.lower():
        cung = "Chưa định danh rõ trong bản in cổ"
    kpm_raw = raw.get("khac_phu_mau")
    kpm = _KHAC_PHU_MAU_VI.get(kpm_raw, str(kpm_raw) if kpm_raw is not None else "Chưa ghi rõ trong bản in cổ")
    formatted = {k: (_soften_public_text(v) if k not in ("hour", "khac", "source_ref") else v) for k, v in raw.items()}
    return {
        **formatted,
        "cung_name": cung,
        "khac_phu_mau": kpm,
        "iron_rule_note": "Đây là hình mẫu tham chiếu chung theo giờ-khắc cổ kinh, không dự đoán sinh tử hay thay thế lá số Tử Vi đầy đủ.",
        "paradigm_note": "Nguyên tắc đọc đồng dạng (Quyển 4): 'Bất khả chấp nhất' — 18 sao vận chuyển tùy người biến thông.",
    }


def get_archetype(hour: str, khac: str) -> dict | None:
    """Get archetype for (hour, khac) pair.

    Args:
        hour: chi giờ sinh ("Tý", "Sửu", ...)
        khac: "thượng" | "trung" | "hạ"

    Returns: archetype dict with cung_name, khac_phu_mau, luc_than, etc.
    """
    if hour not in HOUR_BRANCHES:
        return None
    if khac not in KHAC_LEVELS:
        return None
    data = _load_data()
    for a in data.get("archetypes", []):
        if a.get("hour") == hour and a.get("khac") == khac:
            return _format_public_archetype(a)
    return None


def list_all_archetypes() -> list[dict]:
    """List all 36 archetypes."""
    return _load_data().get("archetypes", [])


if __name__ == "__main__":
    # Mẫu kiểm thử tổng hợp — giờ Tý (khắc trung)
    print("=== Test mẫu: giờ Tý trung ===")
    a = get_archetype("Tý", "trung")
    if a:
        print(f"Cung: {a.get('cung_name')}")
        print(f"Khắc phụ mẫu: {a.get('khac_phu_mau')}")
        print(f"Lục thân: {a.get('luc_than')}")
        print(f"Sự nghiệp: {a.get('su_nghiep')}")
        print(f"Summary: {a.get('summary_vi')}")
        print(f"\nGhi chú nguyên tắc: {a.get('iron_rule_note')}")

    print(f"\n=== Total archetypes: {len(list_all_archetypes())} ===")
