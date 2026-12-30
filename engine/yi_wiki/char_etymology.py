# -*- coding: utf-8 -*-
"""Bộ nạp & kiểm định Tự điển Lục Thư chữ đơn + 36 Hư từ cổ văn AST (0-LLM, `PUBLIC-DOMAIN`).

Tuân thủ Kit `ozvietnam/oz-deep-research PR #156 @ c3dd7eb` (`Mũi 1` / `OZV-810`):
- Chỉ sử dụng 3 nguồn cổ tịch `PUBLIC-DOMAIN` đã kiểm sống `HTTP 200` trên `zh.wikisource.org`:
  *Thuyết Văn Giải Tự* (`/01../15`), *Kinh Truyện Thích Từ*, *Khang Hi Tự Điển*.
- Chặn tuyệt đối URL bẫy `404` và kho giấy phép lỗi (`cjkvi-ids`, `makemeahanzi`).
- Bổ sung rào che mặt nạ từ ghép hiện đại/danh ngữ (`_COMPOUND_MASKS`) trước khi quét
  hư từ ký tự đơn (`如`, `夫`, `第`, `特`, `使`, `故`, `即`, `設`, ...), giảm dương tính giả.
- Thuần Python 3.12+, `0` phụ thuộc ngoài, `0` gọi LLM.
"""
from __future__ import annotations

import copy
import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path
from typing import Any, Mapping

DEFAULT_CHAR_ETYMOLOGY_PACK_PATH = (
    Path(__file__).resolve().parent / "packs" / "pack_tu_dien_luc_thu_hu_tu.json"
)

YI_LUC_THU_CATEGORIES: tuple[str, ...] = (
    "TUONG_HINH",
    "CHI_SU",
    "HOI_Y",
    "HINH_THANH",
    "CHUYEN_CHU",
    "GIA_TA",
)

LUC_THU_LABELS_VI: Mapping[str, str] = {
    "TUONG_HINH": "Tượng hình",
    "CHI_SU": "Chỉ sự",
    "HOI_Y": "Hội ý",
    "HINH_THANH": "Hình thanh",
    "CHUYEN_CHU": "Chuyển chú",
    "GIA_TA": "Giả tá",
}

YI_CHARACTER_ETYMOLOGY_PD_SOURCES: tuple[dict[str, Any], ...] = (
    {
        "id": "thuyet-van-giai-tu",
        "titleVi": "Thuyết Văn Giải Tự (Đông Hán · Hứa Thận, 15 quyển /01../15)",
        "titleZh": "說文解字",
        "url": "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/01",
        "indexUrl": "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97",
        "httpStatus": 200,
        "rawCharsSample": 79858,
        "licenseSpdx": "PUBLIC-DOMAIN",
        "evidenceTag": "Template:PD-old (trang con hợp lệ: /01../15)",
        "role": "Gốc chiết tự Lục Thư và nghĩa sơ khai của 9.353 chữ Hán cổ",
    },
    {
        "id": "kinh-truyen-thich-tu",
        "titleVi": "Kinh Truyện Thích Từ (Thanh · Vương Dẫn Chi, 1798, 10 quyển nguyên khối)",
        "titleZh": "經傳釋詞",
        "url": "https://zh.wikisource.org/wiki/%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E",
        "httpStatus": 200,
        "rawCharsSample": 130496,
        "licenseSpdx": "PUBLIC-DOMAIN",
        "evidenceTag": "Tác giả mất 1834 (>190 năm, nguyên khối 130.496 ký tự)",
        "role": "Giải nghĩa 160 hư từ cổ văn (凡/苟/雖/惟/蓋/則...) chống đọc đảo chiều mệnh đề",
    },
    {
        "id": "khang-hi-tu-dien",
        "titleVi": "Khang Hi Tự Điển (Thanh · 1716, tra theo bộ thủ & nét)",
        "titleZh": "康熙字典",
        "url": "https://zh.wikisource.org/wiki/%E5%BA%B7%E7%86%99%E5%AD%97%E5%85%B8",
        "httpStatus": 200,
        "rawCharsSample": 3909,
        "licenseSpdx": "PUBLIC-DOMAIN",
        "evidenceTag": "Template:PD-old (trang con theo bộ: 康熙字典/<bộ>/<nét>)",
        "role": "Đối chiếu dị thể, âm đọc cổ và nghĩa mở rộng qua các triều đại",
    },
)

YI_CHARACTER_TRAP_URLS: tuple[dict[str, str], ...] = (
    {
        "url": "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B7%E4%B8%80",
        "reasonCode": "HTTP_404_WRONG_SUBPAGE_FORMAT",
        "detail": "Định dạng /卷一 trả HTTP 404; phải dùng /01../15.",
    },
    {
        "url": "https://zh.wikisource.org/wiki/%E8%AA%AA%E6%96%87%E8%A7%A3%E5%AD%97/%E5%8D%B701",
        "reasonCode": "HTTP_404_WRONG_SUBPAGE_FORMAT",
        "detail": "Định dạng /卷01 trả HTTP 404; phải dùng /01../15.",
    },
    {
        "url": "https://zh.wikisource.org/wiki/%E7%B6%93%E5%82%B3%E9%87%8B%E8%A9%9E/%E5%8D%B7%E4%B8%80",
        "reasonCode": "HTTP_404_NO_CHAPTER_SPLIT",
        "detail": "Kinh Truyện Thích Từ nằm nguyên khối tại trang gốc, không tách /卷一.",
    },
    {
        "url": "https://zh.wikisource.org/wiki/%E5%8A%A9%E5%AD%97%E8%BE%A8%E7%95%A5",
        "reasonCode": "HTTP_404_MISSING_PAGE",
        "detail": "Trợ Tự Biện Lược trả HTTP 404 trên zh.wikisource.org.",
    },
    {
        "url": "https://github.com/cjkvi/cjkvi-ids",
        "reasonCode": "STALE_NO_LICENSE",
        "detail": "Ngưng cập nhật 1.405 ngày và spdxLicense=NONE.",
    },
    {
        "url": "https://github.com/skishore/makemeahanzi",
        "reasonCode": "MIXED_NOASSERTION_LICENSE",
        "detail": "spdxLicense=NOASSERTION (trộn dữ liệu LGPL/Arphic).",
    },
)

YI_CLASSICAL_PARTICLE_AST_GRAMMAR: tuple[dict[str, str], ...] = (
    # UNIVERSAL_SCOPE (6)
    {"token": "凡", "operator": "UNIVERSAL_SCOPE", "hanViet": "phàm", "glossVi": "phàm hễ / mọi trường hợp"},
    {"token": "皆", "operator": "UNIVERSAL_SCOPE", "hanViet": "giai", "glossVi": "đều / toàn bộ"},
    {"token": "悉", "operator": "UNIVERSAL_SCOPE", "hanViet": "tất", "glossVi": "tất thảy / hết thảy"},
    {"token": "俱", "operator": "UNIVERSAL_SCOPE", "hanViet": "câu", "glossVi": "cùng / đều cả"},
    {"token": "咸", "operator": "UNIVERSAL_SCOPE", "hanViet": "hàm", "glossVi": "đều / khắp cả"},
    {"token": "盡", "operator": "UNIVERSAL_SCOPE", "hanViet": "tận", "glossVi": "hết / trọn vẹn"},
    # WHEN_CONDITION (6)
    {"token": "苟", "operator": "WHEN_CONDITION", "hanViet": "cẩu", "glossVi": "nếu quả thực / giả như"},
    {"token": "若", "operator": "WHEN_CONDITION", "hanViet": "nhược", "glossVi": "nếu như / ví bằng"},
    {"token": "如", "operator": "WHEN_CONDITION", "hanViet": "như", "glossVi": "giả sử / khi"},
    {"token": "設", "operator": "WHEN_CONDITION", "hanViet": "thiết", "glossVi": "giả thiết rằng"},
    {"token": "倘", "operator": "WHEN_CONDITION", "hanViet": "thảng", "glossVi": "nhược bằng / giả dụ"},
    {"token": "使", "operator": "WHEN_CONDITION", "hanViet": "sử", "glossVi": "giả khiến / nếu để"},
    # UNLESS_REVERSAL (6)
    {"token": "惟", "operator": "UNLESS_REVERSAL", "hanViet": "duy", "glossVi": "chỉ riêng / trừ khi"},
    {"token": "唯", "operator": "UNLESS_REVERSAL", "hanViet": "duy", "glossVi": "chỉ duy nhất / ngoại lệ"},
    {"token": "獨", "operator": "UNLESS_REVERSAL", "hanViet": "độc", "glossVi": "riêng chỉ / duy một"},
    {"token": "但", "operator": "UNLESS_REVERSAL", "hanViet": "đãn", "glossVi": "chỉ / miễn là"},
    {"token": "特", "operator": "UNLESS_REVERSAL", "hanViet": "đặc", "glossVi": "chỉ riêng / đặc biệt"},
    {"token": "第", "operator": "UNLESS_REVERSAL", "hanViet": "đệ", "glossVi": "chỉ cần / duy chỉ"},
    # CONCESSIVE_PIVOT (6)
    {"token": "雖", "operator": "CONCESSIVE_PIVOT", "hanViet": "tuy", "glossVi": "tuy rằng / dẫu cho"},
    {"token": "縱", "operator": "CONCESSIVE_PIVOT", "hanViet": "túng", "glossVi": "dẫu rằng / dù cho"},
    {"token": "即", "operator": "CONCESSIVE_PIVOT", "hanViet": "tức", "glossVi": "dù / ngay cả khi"},
    {"token": "借使", "operator": "CONCESSIVE_PIVOT", "hanViet": "tá sử", "glossVi": "ví dẫu có"},
    {"token": "假令", "operator": "CONCESSIVE_PIVOT", "hanViet": "giả lệnh", "glossVi": "giả dù / dẫu khiến"},
    {"token": "饒", "operator": "CONCESSIVE_PIVOT", "hanViet": "nhiêu", "glossVi": "dẫu có / tha hồ dù"},
    # INVARIANT_OVERRIDE (6)
    {"token": "無論", "operator": "INVARIANT_OVERRIDE", "hanViet": "vô luận", "glossVi": "bất kể / không xét đến"},
    {"token": "不論", "operator": "INVARIANT_OVERRIDE", "hanViet": "bất luận", "glossVi": "không luận / bất kể"},
    {"token": "不問", "operator": "INVARIANT_OVERRIDE", "hanViet": "bất vấn", "glossVi": "không hỏi / bất kể"},
    {"token": "莫論", "operator": "INVARIANT_OVERRIDE", "hanViet": "mạc luận", "glossVi": "chớ luận / bất kể"},
    {"token": "勿論", "operator": "INVARIANT_OVERRIDE", "hanViet": "vật luận", "glossVi": "không xét / bỏ qua điều kiện"},
    {"token": "靡論", "operator": "INVARIANT_OVERRIDE", "hanViet": "mỹ luận", "glossVi": "không kể đến"},
    # CAUSAL_INFERENCE (6)
    {"token": "蓋", "operator": "CAUSAL_INFERENCE", "hanViet": "cái", "glossVi": "bởi vì / sở dĩ là"},
    {"token": "夫", "operator": "CAUSAL_INFERENCE", "hanViet": "phù", "glossVi": "xét rằng / mở đầu lập luận"},
    {"token": "故", "operator": "CAUSAL_INFERENCE", "hanViet": "cố", "glossVi": "cho nên / do đó"},
    {"token": "是以", "operator": "CAUSAL_INFERENCE", "hanViet": "thị dĩ", "glossVi": "bởi thế nên"},
    {"token": "乃", "operator": "CAUSAL_INFERENCE", "hanViet": "nãi", "glossVi": "bèn / mới là"},
    {"token": "則", "operator": "CAUSAL_INFERENCE", "hanViet": "tắc", "glossVi": "thì / ắt dẫn tới"},
)

_PARTICLES_BY_LEN_DESC = tuple(
    sorted(YI_CLASSICAL_PARTICLE_AST_GRAMMAR, key=lambda r: len(r["token"]), reverse=True)
)

# Từ ghép nhượng bộ bắt buộc giữ `即`/`縱` (CONCESSIVE_PIVOT) và che `使` để tránh bắt nhầm WHEN_CONDITION.
_CONCESSIVE_SHIH_PREFIXES: tuple[str, ...] = ("即使", "縱使")

# Danh mục từ ghép danh từ/động từ/trạng từ cần che mặt nạ trước khi quét hư từ đơn ký tự.
# Sắp theo độ dài giảm dần để che cụm dài trước.
_SINGLE_PARTICLE_COMPOUND_MASKS: tuple[str, ...] = tuple(
    sorted(
        {
            # 夫 (chồng, người đàn ông, chức danh, thuật ngữ mệnh lý)
            "夫婦", "夫妻", "夫人", "夫子", "大夫", "丈夫", "農夫", "匹夫", "漁夫", "老夫", "凡夫", "懦夫",
            "工夫", "功夫", "馬夫", "車夫", "船夫", "挑夫", "樵夫", "鰥夫", "夫君", "夫家",
            "克夫", "旺夫", "夫星", "夫宮", "夫位", "亡夫", "前夫", "後夫", "未婚夫",
            # 第 (thứ tự, nhà cửa, khoa cử)
            "第一", "第二", "第三", "第四", "第五", "第六", "第七", "第八", "第九", "第十",
            "次第", "科第", "宅第", "府第", "門第", "及第", "落第", "等第", "第宅", "甲第",
            # 特 (đặc biệt, riêng biệt, đặc điểm)
            "特別", "特殊", "奇特", "特點", "特性", "特徵", "特長", "特定", "特意", "特地", "特權", "獨特",
            "特例", "特質", "特色", "特産", "特產", "特赦", "特派", "特使", "特許",
            # 使 (sứ giả, sử dụng, sai khiến)
            "使者", "使命", "天使", "公使", "大使", "節度使", "巡撫使", "差使", "驅使", "役使", "使用", "行使",
            "使喚", "使女", "使臣", "使節", "副使", "招討使", "轉運使", "出使", "致使", "唆使",
            # 如 (so sánh / tính trạng, không phải điều kiện — giữ 假如 để bắt điều kiện)
            "不如", "自如", "突如", "何如", "安如", "一如", "譬如", "猶如", "宛如", "恰如", "正如", "例如",
            "比如", "如何", "如意", "如來", "如常", "如舊", "如初", "如實", "如法", "如期", "如今", "如此",
            "如同", "如是", "如雷", "如虎", "如願", "如歸", "闕如", "晏如", "空如",
            # 故 (cũ, bạn cũ, cố ý, tai nạn)
            "故人", "故鄉", "故事", "故意", "故舊", "故友", "故國", "故宮", "故交", "故去", "故址", "故典",
            "事故", "變故", "緣故", "原故", "無故", "典故", "世故", "已故", "病故", "身故",
            # 即 (lập tức, sắp sửa)
            "立即", "即刻", "即時", "即將", "即位", "即日", "即景", "即興", "即席", "隨即", "當即", "旋即",
            # 設 (bày đặt, thiết lập, xây dựng — giữ 假設 để bắt giả thiết điều kiện)
            "陳設", "設立", "設置", "設計", "設備", "設施", "設想", "設法", "開設", "建設", "增設", "裝設",
            "擺設", "虛設", "預設",
            # 獨 (cô độc, một mình)
            "孤獨", "獨自", "獨立", "獨特", "獨斷", "單獨", "獨子", "獨生", "獨創", "獨占", "獨霸",
            # 蓋 (nắp đậy, che lấp)
            "蓋子", "遮蓋", "覆蓋", "掩蓋", "蓋世", "蓋章", "鍋蓋", "天蓋", "井蓋",
            # 凡 (phàm trần, bình thường)
            "凡人", "凡間", "凡塵", "非凡", "平凡", "不凡", "下凡", "超凡",
            # 盡 (hết sức, tẫn lực)
            "盡力", "盡心", "盡忠", "盡責", "盡職", "盡頭", "窮盡", "無盡", "自盡", "盡情",
            # 俱 (câu lạc bộ / đầy đủ)
            "俱樂部", "俱全", "俱備",
            # 皆 (it rarely forms modern nouns, keep empty safely)
            # 惟 / 唯 (đáp dạ / duy nhất)
            "唯獨", "唯一", "唯物", "唯心", "唯諾", "惟一", "思惟",
            # 縱 (chiều dọc, thả lỏng)
            "縱橫", "縱隊", "縱容", "縱慾", "縱火", "縱向", "操縱", "放縱",
            # 咸 (tên địa danh cổ)
            "咸陽", "咸豐",
            # 乃 (chữ thông dụng ít ghép hiện đại)
            "乃爾",
            # 則 (quy tắc, pháp tắc)
            "法則", "規則", "原則", "準則", "守則", "條則", "總則", "細則", "簡則", "則例", "通則", "章則",
            # 若 (cây/biển/mấy)
            "若干", "若木", "般若", "蘭若", "杜若", "若何", "自若", "泰然自若", "罔若",
        },
        key=len,
        reverse=True,
    )
)

_SINGLE_HAN_RE = re.compile(
    r"^[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]$"
)
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)


def _fold_vi(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or "").strip().lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d")


def validate_character_etymology_entry(entry: Any) -> dict[str, Any]:
    """Kiểm định một mục Tự điển chữ đơn Lục Thư trước khi đưa vào gói chính thức."""
    errors: list[str] = []
    if not isinstance(entry, Mapping):
        return {"ok": False, "errors": ["INVALID_ENTRY"]}

    ch = str(entry.get("char") or "").strip()
    if not _SINGLE_HAN_RE.match(ch):
        errors.append(f"INVALID_SINGLE_HAN_CHAR:{ch or 'EMPTY'}")
    if not str(entry.get("hanViet") or "").strip():
        errors.append("MISSING_HAN_VIET")
    luc_thu = str(entry.get("lucThu") or "").strip()
    if luc_thu not in YI_LUC_THU_CATEGORIES:
        errors.append(f"INVALID_LUC_THU:{luc_thu or 'EMPTY'}")
    if not str(entry.get("etymologySource") or "").strip():
        errors.append("MISSING_ETYMOLOGY_SOURCE")
    if not str(entry.get("ancientCoreSenseVi") or "").strip():
        errors.append("MISSING_ANCIENT_CORE_SENSE")
    shifts = entry.get("eraOrSchoolShifts")
    if not isinstance(shifts, list) or len(shifts) < 1 or not all(str(s).strip() for s in shifts):
        errors.append("MISSING_ERA_OR_SCHOOL_SHIFTS")
    if not str(entry.get("modernFalseFriendVi") or "").strip():
        errors.append("MISSING_MODERN_FALSE_FRIEND")
    spdx = str(entry.get("sourceLicenseSpdx") or "").strip().upper()
    if spdx != "PUBLIC-DOMAIN":
        errors.append(f"NON_PUBLIC_DOMAIN:{spdx or 'EMPTY'}")
    blob = " ".join(
        str(entry.get(k) or "") for k in ("etymologySource", "sourceUrl", "ancientCoreSenseVi")
    )
    if _CAMPBELL_RE.search(blob):
        errors.append("FORBIDDEN_COPYRIGHT_SOURCE")

    return {"ok": len(errors) == 0, "errors": errors}


def extract_classical_particle_operators(han_text: str) -> list[dict[str, Any]]:
    """Nhận diện 36 hư từ bẻ mệnh đề cổ văn có rào chống khớp nhầm từ ghép.

    Thứ tự ưu tiên:
    1. Bắt trước hư từ 2 chữ (`借使`, `假令`, `無論`, `不論`, `不問`, `莫論`, `勿論`, `靡論`, `是以`).
    2. Xử lý `即使`/`縱使`: chỉ giữ `即`/`縱` (`CONCESSIVE_PIVOT`), che `使` để không bắt nhầm `WHEN_CONDITION`.
    3. Che mặt nạ từ ghép hiện đại/danh ngữ (`夫婦`, `第一`, `特別`, `使者`, `不如`, `故人`, `立即`, `陳設`, ...).
    4. Quét hư từ 1 chữ còn lại theo thứ tự vị trí xuất hiện trong câu.
    """
    src = str(han_text or "")
    if not src:
        return []

    n = len(src)
    consumed = [False] * n
    hits: list[dict[str, Any]] = []

    # Bước 1: hư từ 2 ký tự
    for rule in _PARTICLES_BY_LEN_DESC:
        tok = rule["token"]
        if len(tok) < 2:
            continue
        start = 0
        while start <= n - len(tok):
            idx = src.find(tok, start)
            if idx == -1:
                break
            if not any(consumed[i] for i in range(idx, idx + len(tok))):
                for i in range(idx, idx + len(tok)):
                    consumed[i] = True
                hits.append(
                    {
                        "token": tok,
                        "index": idx,
                        "operator": rule["operator"],
                        "hanViet": rule["hanViet"],
                        "glossVi": rule["glossVi"],
                    }
                )
            start = idx + len(tok)

    # Bước 2: `即使` / `縱使` -> giữ chữ đầu là CONCESSIVE_PIVOT, khóa chữ `使` thứ hai
    single_rule_by_tok = {r["token"]: r for r in YI_CLASSICAL_PARTICLE_AST_GRAMMAR if len(r["token"]) == 1}
    for pair in _CONCESSIVE_SHIH_PREFIXES:
        start = 0
        while start <= n - 2:
            idx = src.find(pair, start)
            if idx == -1:
                break
            if not consumed[idx] and not consumed[idx + 1]:
                first_rule = single_rule_by_tok[pair[0]]
                consumed[idx] = True
                consumed[idx + 1] = True
                hits.append(
                    {
                        "token": pair[0],
                        "index": idx,
                        "operator": first_rule["operator"],
                        "hanViet": first_rule["hanViet"],
                        "glossVi": first_rule["glossVi"],
                    }
                )
            start = idx + 2

    # Bước 3: che mặt nạ từ ghép hiện đại/danh ngữ (chỉ đánh dấu consumed để chặn khớp nhầm 1 ký tự)
    for compound in _SINGLE_PARTICLE_COMPOUND_MASKS:
        comp_len = len(compound)
        start = 0
        while start <= n - comp_len:
            idx = src.find(compound, start)
            if idx == -1:
                break
            if not any(consumed[i] for i in range(idx, idx + comp_len)):
                for i in range(idx, idx + comp_len):
                    consumed[i] = True
            start = idx + 1

    # Bước 4: hư từ 1 ký tự
    for rule in _PARTICLES_BY_LEN_DESC:
        tok = rule["token"]
        if len(tok) != 1:
            continue
        start = 0
        while start < n:
            idx = src.find(tok, start)
            if idx == -1:
                break
            if not consumed[idx]:
                consumed[idx] = True
                hits.append(
                    {
                        "token": tok,
                        "index": idx,
                        "operator": rule["operator"],
                        "hanViet": rule["hanViet"],
                        "glossVi": rule["glossVi"],
                    }
                )
            start = idx + 1

    hits.sort(key=lambda h: h["index"])
    return hits


@lru_cache(maxsize=4)
def _load_pack_cached(resolved_path: str) -> dict[str, Any]:
    path = Path(resolved_path)
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Gói Tự điển Lục Thư không phải object JSON: {path}")
    return data


def load_char_etymology_pack(pack_path: Path | None = None) -> dict[str, Any]:
    """Nạp gói Tự điển chữ đơn Lục Thư & 36 hư từ AST (trả bản sao an toàn)."""
    target = Path(pack_path) if pack_path is not None else DEFAULT_CHAR_ETYMOLOGY_PACK_PATH
    return copy.deepcopy(_load_pack_cached(str(target.resolve())))


def lookup_character_etymology(char: str, pack_path: Path | None = None) -> dict[str, Any] | None:
    """Tra cứu một chữ Hán đơn: ưu tiên khớp Phồn thể gốc (`char`), sau đó mới khớp Giản thể."""
    q = str(char or "").strip()
    if len(q) != 1:
        return None
    pack = load_char_etymology_pack(pack_path)
    entries = pack.get("characters") or ()
    for entry in entries:
        if entry.get("char") == q:
            return entry
    for entry in entries:
        if entry.get("simplifiedChar") == q:
            return entry
    return None


def search_character_etymology(
    query: str = "",
    *,
    school: str = "",
    luc_thu: str = "",
    limit: int = 50,
    pack_path: Path | None = None,
) -> list[dict[str, Any]]:
    """Tìm kiếm chữ đơn Lục Thư theo chữ Hán (Phồn/Giản), Hán-Việt có/không dấu, trường phái."""
    q_raw = str(query or "").strip()
    q_fold = _fold_vi(q_raw)
    school_norm = str(school or "").strip().lower()
    lt_norm = str(luc_thu or "").strip().upper()
    cap = max(1, min(500, int(limit)))

    pack = load_char_etymology_pack(pack_path)
    out: list[dict[str, Any]] = []
    for entry in pack.get("characters") or ():
        if school_norm:
            schools = {str(s).strip().lower() for s in (entry.get("schools") or ())}
            if school_norm not in schools:
                continue
        if lt_norm and str(entry.get("lucThu") or "").upper() != lt_norm:
            continue
        if q_raw:
            han_match = q_raw in (entry.get("char") or "") or q_raw in (entry.get("simplifiedChar") or "")
            hv_fold = _fold_vi(entry.get("hanViet") or "")
            sense_fold = _fold_vi(entry.get("ancientCoreSenseVi") or "")
            shifts_fold = _fold_vi(" ".join(entry.get("eraOrSchoolShifts") or ()))
            if not (han_match or q_fold in hv_fold or q_fold in sense_fold or q_fold in shifts_fold):
                continue
        out.append(entry)
        if len(out) >= cap:
            break
    return out


def to_lexicon_4col_rows(pack_path: Path | None = None) -> list[dict[str, Any]]:
    """Xuất các mục Tự điển Lục Thư sang định dạng 4 cột `PUBLIC-DOMAIN` để Mũi 4 hợp nhất."""
    pack = load_char_etymology_pack(pack_path)
    rows: list[dict[str, Any]] = []
    for entry in pack.get("characters") or ():
        if str(entry.get("sourceLicenseSpdx") or "").upper() != "PUBLIC-DOMAIN":
            continue
        ch = str(entry.get("char") or "").strip()
        simp = str(entry.get("simplifiedChar") or ch).strip()
        hv = str(entry.get("hanViet") or "").strip()
        lt = str(entry.get("lucThu") or "").strip()
        lt_vi = LUC_THU_LABELS_VI.get(lt, lt)
        schools = list(entry.get("schools") or ["chung"])
        rows.append(
            {
                "id": f"luc-thu:{ch}",
                "han_co": ch,
                "han_co_gian": simp,
                "han_thuong": simp,
                "viet_han_viet": hv,
                "thuan_viet_ngan": f"{lt_vi} · Bộ {entry.get('radical', '')}".strip(" ·"),
                "viet_giai_nghia": str(entry.get("ancientCoreSenseVi") or "").strip(),
                "false_friend_vi": str(entry.get("modernFalseFriendVi") or "").strip(),
                "false_friend_zh": "",
                "modern_bridge_vi": "; ".join(str(s) for s in (entry.get("eraOrSchoolShifts") or ())),
                "school": schools[0] if schools else "chung",
                "schools": schools,
                "luc_thu": lt,
                "source_license_spdx": "PUBLIC-DOMAIN",
                "source_urn": str(entry.get("sourceUrl") or "").strip(),
                "source_quote_zh": "",
                "source_origin": str(entry.get("etymologySource") or "").strip(),
                "origin_kind": "char_etymology_luc_thu",
            }
        )
    return rows
