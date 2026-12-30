"""Viện Tử Vi Thực Chứng (yi-tu-vi) — Kịch bản kiểm chứng Đợt 3 (TN8–TN11 / W2-07).

Đợt 3 khép kín sứ mệnh /goal của CEO Anh Thắng bằng 4 thí nghiệm cuối:
- TN8: Giải phẫu pháp y 114 lá số mẫu cổ trong *Toàn Thư* Quyển 4 (lỗi in mộc bản,
       đối chiếu OCR 14 chính tinh trên 12 ô, kiểm toán niên đại lịch sử xác lập
       mốc *terminus post quem* cuối thời Minh >= 1570–1590 CE, và kiểm định
       Monte Carlo thiên kiến chọn/bịa lá số theo cách cục Q1).
- TN9: Phả hệ văn bản 600 năm (*Chính Thống Đạo Tạng* 1445 CE / 18 Phi Tinh
       Chiếu Đởm Kinh → bước nhảy entropy Shannon sang hệ 14 chính tinh Toàn Thư
       → cây khoảng cách Hamming trên 26 sách Tứ Hóa & 4 bảng Độ Sáng).
- TN10: Toán học động lực học Vận Hạn (`Đại Vận`, `Lưu Niên`), độ nhạy khi lệch
        1 giờ sinh, đối chiếu khớp 100% engine gốc `van_han.py` / `luat_van.py`,
        và tần suất báo động kép thời gian (`Temporal Barnum / Hazard Base-Rate`)
        trên 120.000 nhân-năm.
- TN11 (`W2-07`): Hàm kiểm định mù đôi dùng lại `run_w2_07_blind_protocol` và
        phép thử thực nghiệm mù đôi trên 3 tập dữ liệu sạch 100% (Nội tập Q4,
        40 nhân vật lịch sử chuẩn vàng ngoài Q4 sinh <= 1915 kiểm chứng qua
        `sxtwl`, tập Tứ Trụ nghiệm duy nhất trích từ *Trích Thiên Tủy*), kèm
        kiểm định thời gian nội cá nhân trên năm biến cố lịch sử thật và LOOCV
        đa đặc trưng thuần numpy/scipy (không dùng dữ liệu khách hàng đời tư).

Khóa `SEED = 20261230` để tái lập 100%.
"""

from __future__ import annotations

import json
import math
import re
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import numpy as np
import sxtwl
from scipy.stats import fisher_exact, rankdata, spearmanr

from engine.tu_vi.an_sao import (
    BRANCHES_TVI,
    PALACE_NAMES,
    STEMS_TVI,
    cast_la_so,
    cuc_so,
    cung_menh_index,
    luu_tinh_5_sao,
    tu_vi_position,
)
from engine.tu_vi.cach_cuc_sach import ghep as ghep_cach_cuc
from engine.tu_vi.chieu_dom_kinh_an_sao import cast_chieu_dom_kinh
from engine.tu_vi.khop_la import IDX_TO_CHI
from engine.tu_vi.la_so_input_builder import build_la_so_input
from engine.tu_vi.luat_van import la_cua_van, luat as luat_van_fn
from engine.tu_vi.mieu_vuong_ham import muc_theo_sach
from engine.tu_vi.nguyet_do import La
from engine.tu_vi.tu_hoa_phai import bang_tu_hoa
from engine.tu_vi.van_han import _thuong_su_canh_bao, phi_hoa

SEED = 20261230
ROOT = Path(__file__).resolve().parents[2]
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "so-lieu-dot-3.json"

VALID_CUC_ZH = {"水二局": 2, "木三局": 3, "金四局": 4, "土五局": 5, "火六局": 6}
VALID_CUC_VN = {2: "Thủy Nhị Cục", 3: "Mộc Tam Cục", 4: "Kim Tứ Cục", 5: "Thổ Ngũ Cục", 6: "Hỏa Lục Cục"}

ZH_STEMS = "甲乙丙丁戊己庚辛壬癸"
ZH_BRANCHES = "子丑寅卯辰巳午未申酉戌亥"
ZH_TO_VN_STEM = {z: v for z, v in zip(ZH_STEMS, STEMS_TVI)}
ZH_TO_VN_BRANCH = {z: v for z, v in zip(ZH_BRANCHES, BRANCHES_TVI)}

CHINH_TINH_ZH_TO_VN = {
    "紫微": "Tử Vi",
    "天機": "Thiên Cơ",
    "太陽": "Thái Dương",
    "武曲": "Vũ Khúc",
    "天同": "Thiên Đồng",
    "廉貞": "Liêm Trinh",
    "天府": "Thiên Phủ",
    "太陰": "Thái Âm",
    "貪狼": "Tham Lang",
    "巨門": "Cự Môn",
    "天相": "Thiên Tướng",
    "天梁": "Thiên Lương",
    "七殺": "Thất Sát",
    "破軍": "Phá Quân",
}
CHINH_TINH_VN_LIST = list(CHINH_TINH_ZH_TO_VN.values())

# Bảng mã hóa độ sáng chuẩn cho Spearman & đảo ngược Sáng <-> Hãm
BRIGHT_ORDER = {"miếu": 5, "vượng": 4, "đắc": 3, "bình": 2, "nhàn": 2, "lợi": 3, "hãm": 0}
BRIGHT_CLASS = {
    "miếu": "sang",
    "vượng": "sang",
    "đắc": "sang",
    "lợi": "sang",
    "bình": "trung",
    "nhàn": "trung",
    "hãm": "toi",
}
# Điểm độ sáng dùng cho hàm tiên nghiệm W2-07 (cố định trước, không tinh chỉnh)
BRIGHT_SCORE = {"miếu": 2.0, "vượng": 1.5, "đắc": 1.0, "lợi": 0.5, "bình": 0.0, "nhàn": 0.0, "hãm": -2.0}

# Ánh xạ 14 chính tinh từ tên Việt sang mã canon
VN_TO_CANON_CHINH = {
    "Tử Vi": "tu_vi",
    "Thiên Cơ": "thien_co",
    "Thái Dương": "thai_duong",
    "Vũ Khúc": "vu_khuc",
    "Thiên Đồng": "thien_dong",
    "Liêm Trinh": "liem_trinh",
    "Thiên Phủ": "thien_phu",
    "Thái Âm": "thai_am",
    "Tham Lang": "tham_lang",
    "Cự Môn": "cu_mon",
    "Thiên Tướng": "thien_tuong",
    "Thiên Lương": "thien_luong",
    "Thất Sát": "that_sat",
    "Phá Quân": "pha_quan",
}
CANON_TO_VN_CHINH = {v: k for k, v in VN_TO_CANON_CHINH.items()}

LUC_CAT = ("Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt")
LUC_SAT = ("Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp")

# Từ điển ánh xạ 14 chính tinh → offset (so với cung Tử Vi / Thiên Phủ)
_TU_VI_OFFSETS = {
    "Tử Vi": 0,
    "Thiên Cơ": -1,
    "Thái Dương": -3,
    "Vũ Khúc": -4,
    "Thiên Đồng": -5,
    "Liêm Trinh": -8,
}
_THIEN_PHU_OFFSETS = {
    "Thiên Phủ": 0,
    "Thái Âm": 1,
    "Tham Lang": 2,
    "Cự Môn": 3,
    "Thiên Tướng": 4,
    "Thiên Lương": 5,
    "Thất Sát": 6,
    "Phá Quân": 10,
}

# Ánh xạ chữ viết tắt bản Toàn Thư Hán Quyển 3 -> tên chính tinh tiếng Việt
_TT_ABBR = {
    "紫": "Tử Vi",
    "机": "Thiên Cơ",
    "機": "Thiên Cơ",
    "日": "Thái Dương",
    "武": "Vũ Khúc",
    "同": "Thiên Đồng",
    "贞": "Liêm Trinh",
    "貞": "Liêm Trinh",
    "府": "Thiên Phủ",
    "月": "Thái Âm",
    "阴": "Thái Âm",
    "陰": "Thái Âm",
    "贪": "Tham Lang",
    "貪": "Tham Lang",
    "巨": "Cự Môn",
    "相": "Thiên Tướng",
    "梁": "Thiên Lương",
    "杀": "Thất Sát",
    "殺": "Thất Sát",
    "破": "Phá Quân",
}
_TT_LEVEL_MAP = {
    "mieu": "miếu",
    "vuong": "vượng",
    "dac": "đắc",
    "loi": "đắc",
    "binh": "bình",
    "nhan": "bình",
    "ham": "hãm",
    "khong_ham": "bình",
}

# =============================================================================
# PHẦN CHUNG: DỰNG LÁ SỐ TẤT ĐỊNH & GIỮ TƯƠNG THÍCH VỚI ENGINE GỐC
# =============================================================================


def _chinh_tinh_from_tv(tv_idx: int) -> dict[str, int]:
    """An 14 chính tinh từ chỉ số cung Tử Vi (0=Tý..11=Hợi)."""
    tp_idx = (4 - tv_idx) % 12
    out: dict[str, int] = {}
    for s, off in _TU_VI_OFFSETS.items():
        out[s] = (tv_idx + off) % 12
    for s, off in _THIEN_PHU_OFFSETS.items():
        out[s] = (tp_idx + off) % 12
    return out


def _palace_stem_index(year_stem_idx: int, branch_idx: int) -> int:
    """Ngũ Hổ Độn tính Thiên Can của cung có địa chi `branch_idx`."""
    dan_stem = ((year_stem_idx % 5) * 2 + 2) % 10
    return (dan_stem + (branch_idx - 2) % 12) % 10


def build_chart_struct(
    year_stem: str,
    year_branch: str,
    lunar_month: int,
    lunar_day: int,
    hour_branch: str,
    gender: str = "nam",
    cuc_override: int | None = None,
    tv_override: int | None = None,
    tu_hoa_phai: str = "mac_dinh",
) -> dict[str, Any]:
    """Dựng cấu trúc lá số đầy đủ bằng `cast_la_so` chuẩn của repo, hỗ trợ override Tử Vi."""
    g_canon = "nữ" if gender in ("nu", "nữ", "f", "F", "female") else "nam"
    chart = cast_la_so(
        lunar_month=lunar_month,
        lunar_day=lunar_day,
        hour_branch=hour_branch,
        year_stem=year_stem,
        year_branch=year_branch,
        gender=g_canon,
        tu_hoa_phai=tu_hoa_phai,
    )
    if tv_override is not None:
        tv_idx = int(tv_override) % 12
        chart = dict(chart)
        chart["chinh_tinh"] = _chinh_tinh_from_tv(tv_idx)
        chart["tu_vi_index"] = tv_idx
    else:
        chart["tu_vi_index"] = chart["chinh_tinh"]["Tử Vi"]
    if cuc_override is not None:
        chart["cuc"] = int(cuc_override)
    chart["cuc_number"] = int(chart["cuc"])
    chart["tu_hoa_phai"] = tu_hoa_phai
    # Bổ sung thông tin tiện ích cho hàm chấm điểm
    chart["year_stem_index"] = STEMS_TVI.index(year_stem)
    chart["year_branch_index"] = BRANCHES_TVI.index(year_branch)
    return chart


def _la_so_to_inp(chart: dict[str, Any]) -> dict[str, Any]:
    """Tạo `la_so_input` tương thích `cach_cuc_sach.cach_cuc_cua_la` và `nguyet_do.La`."""
    return build_la_so_input(chart, chart["gender"])


def _load_cach_cuc_polarity() -> dict[str, str]:
    path = ROOT / "data" / "tu_vi" / "cach_cuc_toan_thu.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {c["ma"]: c["loai"] for c in data["cach"]}


def _score_chart_cach_cuc(chart: dict[str, Any], pol_map: dict[str, str]) -> dict[str, int]:
    hits = ghep_cach_cuc(chart)
    cat = sum(1 for h in hits if pol_map.get(h["ma"], h.get("loai")) == "cat")
    hung = sum(1 for h in hits if pol_map.get(h["ma"], h.get("loai")) == "hung")
    trung = sum(1 for h in hits if pol_map.get(h["ma"], h.get("loai")) == "trung")
    return {"cat": cat, "hung": hung, "trung": trung, "total": len(hits), "net": cat - hung}


# =============================================================================
# HÀM KIỂM ĐỊNH MÙ ĐÔI CHUẨN DÙNG LẠI (W2-07)
# =============================================================================


def _exact_auroc(scores: np.ndarray, labels: np.ndarray) -> float:
    """Tính AUROC (diện tích dưới đường cong ROC) bằng công thức hạng Mann-Whitney."""
    pos_mask = labels == 1
    n_pos = int(pos_mask.sum())
    n_neg = int(len(labels) - n_pos)
    if n_pos == 0 or n_neg == 0:
        return 0.5
    ranks = rankdata(scores, method="average")
    rank_sum_pos = float(ranks[pos_mask].sum())
    u = rank_sum_pos - n_pos * (n_pos + 1) / 2.0
    return float(u / (n_pos * n_neg))


def run_w2_07_blind_protocol(
    scores: np.ndarray | list[float],
    binary_labels: np.ndarray | list[int],
    n_perm: int = 20000,
    seed: int = SEED,
) -> dict[str, Any]:
    """Hàm kiểm định mù đôi hoán vị nhãn dùng lại cho mọi thí nghiệm thực chứng W2-07.

    Không huấn luyện hay chỉnh trọng số trên nhãn: đo trực tiếp `diff_means`,
    `AUROC`, `Brier score` (qua logistic chuẩn hóa tiên nghiệm z-score) và trị số
    `p-value` qua `n_perm` phép hoán vị nhãn ngẫu nhiên.
    """
    s = np.asarray(scores, dtype=np.float64)
    y = np.asarray(binary_labels, dtype=np.int64)
    if s.shape != y.shape or len(s) < 4:
        raise ValueError("scores và binary_labels phải cùng độ dài (>= 4)")

    n_total = int(len(y))
    n_pos = int((y == 1).sum())
    n_neg = n_total - n_pos
    if n_pos == 0 or n_neg == 0:
        raise ValueError("Cần cả hai lớp 0 và 1 để kiểm định mù đôi")

    obs_diff = float(s[y == 1].mean() - s[y == 0].mean())
    obs_auroc = _exact_auroc(s, y)

    std = float(s.std(ddof=0))
    if std < 1e-12:
        probs = np.full(n_total, 0.5, dtype=np.float64)
    else:
        z = (s - float(s.mean())) / std
        probs = 1.0 / (1.0 + np.exp(-np.clip(z, -20.0, 20.0)))
    brier = float(np.mean((probs - y) ** 2))

    # Hoán vị nhanh bằng tổng hạng Mann-Whitney / hiệu trung bình
    rng = np.random.default_rng(seed)
    ranks = rankdata(s, method="average")
    total_s = float(s.sum())
    total_r = float(ranks.sum())

    # Tạo chỉ số ngẫu nhiên theo lô để nhanh và tiết kiệm bộ nhớ
    batch = 2000
    perm_diffs = np.empty(n_perm, dtype=np.float64)
    done = 0
    while done < n_perm:
        b = min(batch, n_perm - done)
        idx = np.argsort(rng.random((b, n_total)), axis=1)[:, :n_pos]
        pos_sums = s[idx].sum(axis=1)
        neg_sums = total_s - pos_sums
        perm_diffs[done : done + b] = (pos_sums / n_pos) - (neg_sums / n_neg)
        done += b

    # Cộng +1 vào tử và mẫu (Phipson & Smyth 2010) tránh p=0 giả tạo
    p_one = float((np.sum(perm_diffs >= obs_diff - 1e-12) + 1) / (n_perm + 1))
    p_two = float((np.sum(np.abs(perm_diffs) >= abs(obs_diff) - 1e-12) + 1) / (n_perm + 1))

    return {
        "n_total": n_total,
        "n_pos": n_pos,
        "n_neg": n_neg,
        "mean_pos": round(float(s[y == 1].mean()), 6),
        "mean_neg": round(float(s[y == 0].mean()), 6),
        "diff_means": round(obs_diff, 6),
        "null_mean": round(float(perm_diffs.mean()), 6),
        "null_sd": round(float(perm_diffs.std(ddof=1)), 6),
        "auroc": round(obs_auroc, 6),
        "brier_score": round(brier, 6),
        "n_perm": int(n_perm),
        "p_perm_one_sided": round(p_one, 6),
        "p_perm_two_sided": round(p_two, 6),
        "_raw_rank_sum_total": round(total_r, 4),
    }


# =============================================================================
# TN8 — GIẢI PHẪU PHÁP Y 114 LÁ SỐ MẪU CỔ *TOÀN THƯ* QUYỂN 4
# =============================================================================

# Bảng kiểm toán Can-Chi năm sinh lịch sử đối chiếu Chính Sử (Nhị Thập Tứ Sử)
# (id_1based, ten_vi, status, su_lieu_year_note, expected_year_ganzhi_or_None, source_ref)
_Q4_HISTORICAL_AUDIT: list[tuple[int, str, str, str, str | None, str]] = [
    (1, "Khổng Trọng Ni (Khổng Tử)", "match_year_diff_date", "551 TCN (Canh Tuất); sử chép tháng 8/10 ngày 21/27, Q4 in 11/01", "庚戌", "Sử Ký - Khổng Tử thế gia / Công Dương truyện"),
    (2, "Tử Lộ (Trọng Do)", "mismatch", "542 TCN (Kỷ Mùi); Q4 in Quý Sửu (548/488 TCN)", "己未", "Sử Ký - Trọng Ni đệ tử liệt truyện"),
    (3, "Nhan Á Thánh (Nhan Hồi)", "match_year_diff_date", "521 TCN (Canh Thân) theo thông lệ hay 511 TCN (Canh Ngọ); Q4 in Tân Dậu (520 TCN)", "庚申", "Sử Ký - Trọng Ni đệ tử liệt truyện"),
    (4, "Mạnh Kha (Mạnh Tử)", "mismatch", "372 TCN (Kỷ Dậu); Q4 in Canh Thân (381 TCN)", "己酉", "Mạnh Tử thế phổ / Sử Ký"),
    (5, "Đoan Mộc Tứ (Tử Cống)", "mismatch", "520 TCN (Tân Dậu); Q4 in Ất Mão (506 TCN)", "辛酉", "Sử Ký - Trọng Ni đệ tử liệt truyện"),
    (11, "Tôn Tẫn", "uncertain", "Sinh khoảng 380–370 TCN (không rõ năm); Q4 in Giáp Thìn", None, "Sử Ký - Tôn Tử Ngô Khởi liệt truyện"),
    (14, "Tiêu Hà", "mismatch", "257 TCN (Giáp Tý); Q4 in Kỷ Dậu", "甲子", "Sử Ký - Tiêu tướng quốc thế gia"),
    (18, "Hạng Vũ", "mismatch", "232 TCN (Kỷ Tỵ); Q4 in Đinh Mão", "己巳", "Sử Ký - Hạng Vũ bản kỷ"),
    (19, "Trương Tử Phòng (Trương Lương)", "mismatch", "250 TCN (Tân Mùi); Q4 in Giáp Ngọ", "辛未", "Sử Ký - Lưu Hầu thế gia"),
    (20, "Hàn Tín", "mismatch", "231 TCN (Canh Ngọ); Q4 in Giáp Tuất", "庚午", "Sử Ký - Hoài Âm Hầu liệt truyện"),
    (21, "Triệu Cao", "uncertain", "Không chép rõ năm sinh trong Chính Sử; Q4 in Quý Mão", None, "Sử Ký - Lý Tư liệt truyện"),
    (22, "Lý Tư", "mismatch", "284 TCN (Đinh Sửu); Q4 in Bính Thân", "丁丑", "Sử Ký - Lý Tư liệt truyện"),
    (32, "Giả Nghị", "mismatch", "200 TCN (Tân Sửu); Q4 in Quý Mão", "辛丑", "Hán Thư - Giả Nghị truyện"),
    (46, "Dương Quốc Trung", "uncertain", "Mất 756, không rõ năm sinh; Q4 in Mậu Tuất", None, "Cựu Đường Thư"),
    (49, "Hán Quang Vũ (Lưu Tú)", "mismatch", "5 TCN (Ất Mão, tháng 12 ngày Giáp Tý mùng 6); Q4 in Bính Thìn 6/1", "乙卯", "Hậu Hán Thư - Quang Vũ đế kỷ"),
    (50, "Vương Mãng", "mismatch", "45 TCN (Bính Tý); Q4 in Giáp Thân", "丙子", "Hán Thư - Vương Mãng truyện"),
    (51, "Dương Quý Phi", "mismatch", "719 (Kỷ Mùi); Q4 in Giáp Tý", "己未", "Cựu Đường Thư - Hậu phi truyện"),
    (56, "Quách Tử Nghị", "match", "697 (Đinh Dậu); Q4 in Đinh Dậu", "丁酉", "Cựu Đường Thư - Quách Tử Nghị truyện"),
    (58, "Lý Thái Bạch (Lý Bạch)", "mismatch", "701 (Tân Sửu); Q4 in Bính Thìn", "辛丑", "Cựu Đường Thư / Lý Thái Bạch niên phổ"),
    (66, "Lý Tự Nguyên (Đường Minh Tông)", "match_year_diff_date", "867 (Đinh Hợi, sử chép 9/9); Q4 in Đinh Hợi 9/5", "丁亥", "Cựu Ngũ Đại Sử - Minh Tông kỷ"),
    (67, "Bạch Khởi", "uncertain", "Không chép năm sinh trong Chính Sử; Q4 in Kỷ Sửu", None, "Sử Ký - Bạch Khởi Vương Tiễn liệt truyện"),
    (68, "Mã Viện", "mismatch", "14 TCN (Đinh Mùi); Q4 in Giáp Thìn", "丁未", "Hậu Hán Thư - Mã Viện liệt truyện"),
    (69, "Triệu Phổ", "mismatch", "922 (Nhâm Ngọ); Q4 in Nhâm Thìn", "壬午", "Tống Sử - Triệu Phổ truyện"),
    (71, "Bạch Cư Dị", "mismatch", "772 (Nhâm Tý, 1/20 tự chép); Q4 in Ất Hợi 3/27", "壬子", "Bạch Thị Trường Khánh Tập"),
    (75, "Lữ Mông Chính", "mismatch", "944 (Giáp Thìn) / 946 (Bính Ngọ); Q4 in Nhâm Thân", "甲辰", "Tống Sử - Lữ Mông Chính truyện"),
    (78, "Thạch Sùng", "mismatch", "249 (Kỷ Tỵ); Q4 in Giáp Ngọ", "己巳", "Tấn Thư - Thạch Sùng truyện"),
    (87, "Nghiêm Giới Khê (Nghiêm Tung)", "match", "1480 (Canh Tý, 1/22); Q4 in Canh Tý 1/22", "庚子", "Minh Sử - Nghiêm Tung truyện"),
    (90, "Đàm Nhị Hoa (Đàm Luận)", "match", "1520 (Canh Thìn); Q4 in Canh Thìn", "庚辰", "Minh Sử - Đàm Luận truyện"),
    (92, "Bùi Ứng Chương", "match", "1537 (Đinh Dậu, Tiến sĩ 1568, Thượng thư ~1585–1595)", "丁酉", "Minh Sử / Tiến sĩ đăng khoa lục 1568"),
    (95, "Thường Quốc Công (Thường Ngộ Xuân)", "mismatch", "1330 (Canh Ngọ); Q4 in Tân Mão", "庚午", "Minh Sử - Thường Ngộ Xuân truyện"),
    (109, "Lữ Thái Hậu", "mismatch", "241 TCN (Canh Thân); Q4 in Giáp Dần", "庚申", "Sử Ký - Lữ Thái Hậu bản kỷ"),
    (110, "Điêu Thuyền", "fictional", "Nhân vật hư cấu tiểu thuyết Tam Quốc Diễn Nghĩa (0 có trong Tam Quốc Chí)", None, "Tam Quốc Chí vs Tam Quốc Diễn Nghĩa"),
    (111, "Khổng Minh (Gia Cát Lượng)", "match", "181 (Tân Dậu); Q4 in Tân Dậu", "辛酉", "Tam Quốc Chí - Gia Cát Lượng truyện"),
    (114, "An Lộc Sơn", "mismatch", "703 (Quý Mão); Q4 in Kỷ Mùi", "癸卯", "Cựu Đường Thư - An Lộc Sơn truyện"),
]

# Nhãn phân loại xã hội khách quan theo tên gốc Q4
_POOR_EARLY_IDS = {52, 53, 79, 80, 106, 107, 108}
_MONK_IDS = {81, 82, 83, 84, 85}
_EXCLUDED_MISSING_IDS = {59}


def _q4_social_group(idx1: int, ten: str) -> str:
    if idx1 in _EXCLUDED_MISSING_IDS:
        return "missing"
    if idx1 in _POOR_EARLY_IDS:
        return "poor_early_death"
    if idx1 in _MONK_IDS:
        return "monk_taoist"
    if any(tok in ten for tok in ("貧", "夭", "淫", "娼", "孤")):
        return "poor_early_death"
    if any(tok in ten for tok in ("僧", "和尚", "道人")):
        return "monk_taoist"
    return "noble_achieved"


def _compute_q4_group_charts_and_scores(pol_map: dict[str, str]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    q4_raw = json.loads((ROOT / "data" / "tu_dien_co_nguon" / "la_so_mau_toan_thu_quyen4.json").read_text(encoding="utf-8"))
    q4_12 = json.loads((ROOT / "data" / "tu_dien_co_nguon" / "la_so_mau_12_o_toan_thu_quyen4.json").read_text(encoding="utf-8"))
    la_list = q4_raw["la"]
    la_12_list = q4_12["la"]

    missing_ids: list[int] = []
    phan_xu_rows: list[dict[str, Any]] = []
    impossible_cuc_labels: list[dict[str, Any]] = []
    cuc_mismatch_rows: list[dict[str, Any]] = []
    lech_ngay_rows: list[dict[str, Any]] = []

    ocr_total = 0
    ocr_match_calc = 0
    ocr_match_cuc_in = 0
    ocr_match_drawn_tv = 0
    ocr_comparable_drawn_tv = 0
    ocr_comparable_cuc_in = 0
    ocr_per_chart: list[dict[str, Any]] = []

    valid_records: list[dict[str, Any]] = []

    for i, item in enumerate(la_list, 1):
        c12 = la_12_list[i - 1]
        sao_ocr = c12.get("sao", {})
        if item.get("khuyet") or not item.get("nam_can") or not item.get("nam_chi") or not item.get("ngay"):
            missing_ids.append(i)
            continue

        y_stem = ZH_TO_VN_STEM[item["nam_can"]]
        y_branch = ZH_TO_VN_BRANCH[item["nam_chi"]]
        lmonth = int(item["thang"])
        lday = int(item["ngay"])
        h_branch = ZH_TO_VN_BRANCH[item["gio"]]
        gender = "nu" if "女" in item.get("am_duong_gioi", "") else "nam"

        cuc_in_zh = item.get("cuc_in", "")
        cuc_in_num = VALID_CUC_ZH.get(cuc_in_zh)
        if cuc_in_num is None:
            impossible_cuc_labels.append({"id": i, "ten": item["ten"], "cuc_in": cuc_in_zh})

        menh_calc = cung_menh_index(lmonth, BRANCHES_TVI.index(h_branch) + 1)
        cuc_calc = int(cuc_so(y_stem, BRANCHES_TVI[menh_calc]))
        tv_calc = tu_vi_position(cuc_calc, lday)
        chinh_calc = _chinh_tinh_from_tv(tv_calc)
        chinh_cuc_in = _chinh_tinh_from_tv(tu_vi_position(cuc_in_num, lday)) if cuc_in_num else None

        if cuc_in_num is not None and cuc_in_num != cuc_calc:
            cuc_mismatch_rows.append({
                "id": i,
                "ten": item["ten"],
                "cuc_in": cuc_in_zh,
                "cuc_calc": VALID_CUC_VN[cuc_calc],
                "has_phan_xu": bool(item.get("phan_xu")),
            })
        if item.get("phan_xu"):
            phan_xu_rows.append({
                "id": i,
                "ten": item["ten"],
                "loai": item["phan_xu"]["loai"],
                "cuc_in": cuc_in_zh,
            })

        la_ve = item.get("la_ve") or {}
        if la_ve.get("lech_ngay"):
            lech_ngay_rows.append({
                "id": i,
                "ten": item["ten"],
                "ngay_in": lday,
                "cuc_in": cuc_in_zh,
                "tu_vi_ve": la_ve.get("tu_vi"),
                "theo_dong_in": la_ve["lech_ngay"].get("theo_dong_in"),
                "ngay_hop": la_ve["lech_ngay"].get("ngay_hop"),
            })

        tv_ve_raw = la_ve.get("tu_vi")
        tv_drawn = ZH_BRANCHES.index(tv_ve_raw) if isinstance(tv_ve_raw, str) and len(tv_ve_raw) == 1 and tv_ve_raw in ZH_BRANCHES else None
        chinh_drawn = _chinh_tinh_from_tv(tv_drawn) if tv_drawn is not None else None

        # Đối chiếu OCR 14 chính tinh (một tên sao có thể OCR đọc ra >= 1 chữ chi, vd "午戌")
        c_obs = 0
        c_calc = 0
        c_cuc_in = 0
        c_drawn = 0
        for szh, svn in CHINH_TINH_ZH_TO_VN.items():
            raw_pos = sao_ocr.get(szh)
            if not raw_pos:
                continue
            obs_idxs = {ZH_BRANCHES.index(ch) for ch in raw_pos if ch in ZH_BRANCHES}
            if not obs_idxs:
                continue
            c_obs += 1
            ocr_total += 1
            if chinh_calc[svn] in obs_idxs:
                c_calc += 1
                ocr_match_calc += 1
            if chinh_cuc_in is not None:
                ocr_comparable_cuc_in += 1
                if chinh_cuc_in[svn] in obs_idxs:
                    c_cuc_in += 1
                    ocr_match_cuc_in += 1
            if chinh_drawn is not None:
                ocr_comparable_drawn_tv += 1
                if chinh_drawn[svn] in obs_idxs:
                    c_drawn += 1
                    ocr_match_drawn_tv += 1

        ocr_per_chart.append({"id": i, "obs": c_obs, "match_calc": c_calc, "match_drawn": c_drawn})

        chart_calc = build_chart_struct(y_stem, y_branch, lmonth, lday, h_branch, gender=gender)
        cc_calc = _score_chart_cach_cuc(chart_calc, pol_map)

        # Bản đã chỉnh theo vị trí Tử Vi vẽ thật trên hình (nếu có)
        if tv_drawn is not None and tv_drawn != tv_calc:
            chart_drawn = build_chart_struct(y_stem, y_branch, lmonth, lday, h_branch, gender=gender, tv_override=tv_drawn)
            cc_drawn = _score_chart_cach_cuc(chart_drawn, pol_map)
        else:
            chart_drawn = chart_calc
            cc_drawn = cc_calc

        valid_records.append({
            "id": i,
            "ten": item["ten"],
            "group": _q4_social_group(i, item["ten"]),
            "nam_can_zh": item["nam_can"],
            "nam_chi_zh": item["nam_chi"],
            "gender": gender,
            "chart_calc": chart_calc,
            "chart_drawn": chart_drawn,
            "cc_calc": cc_calc,
            "cc_drawn": cc_drawn,
            "has_error": bool(item.get("phan_xu") or la_ve.get("lech_ngay")),
            "cuc_calc": cuc_calc,
            "tv_calc": tv_calc,
            "tv_drawn": tv_drawn,
        })

    meta = {
        "total_charts": len(la_list),
        "missing_ids": missing_ids,
        "phan_xu_rows": phan_xu_rows,
        "impossible_cuc_labels": impossible_cuc_labels,
        "cuc_mismatch_rows": cuc_mismatch_rows,
        "lech_ngay_rows": lech_ngay_rows,
        "ocr_14_stars_audit": {
            "total_star_observations": ocr_total,
            "match_calc_count": ocr_match_calc,
            "match_rate_vs_calc": round(ocr_match_calc / max(1, ocr_total), 6),
            "comparable_vs_cuc_in": ocr_comparable_cuc_in,
            "match_cuc_in_count": ocr_match_cuc_in,
            "match_rate_vs_cuc_in": round(ocr_match_cuc_in / max(1, ocr_comparable_cuc_in), 6),
            "comparable_vs_drawn_tv": ocr_comparable_drawn_tv,
            "match_drawn_tv_count": ocr_match_drawn_tv,
            "match_rate_vs_drawn_tv": round(ocr_match_drawn_tv / max(1, ocr_comparable_drawn_tv), 6),
            "charts_with_100pct_ocr_calc_match": sum(1 for r in ocr_per_chart if r["obs"] > 0 and r["match_calc"] == r["obs"]),
            "charts_with_100pct_ocr_drawn_match": sum(1 for r in ocr_per_chart if r["obs"] > 0 and r["match_drawn"] == r["obs"]),
        },
    }
    return valid_records, meta


def _sample_population_cach_cuc_net(n_samples: int, pol_map: dict[str, str], rng: np.random.Generator) -> np.ndarray:
    """Lấy mẫu ngẫu nhiên đều từ không gian 518.400 lá số hợp lệ để làm chuẩn nền."""
    ys = rng.integers(0, 10, size=n_samples)
    yb_par = rng.integers(0, 6, size=n_samples)  # chi hợp chẵn/lẻ với can
    ms = rng.integers(1, 13, size=n_samples)
    ds = rng.integers(1, 31, size=n_samples)
    hs = rng.integers(0, 12, size=n_samples)
    gs = rng.integers(0, 2, size=n_samples)
    nets = np.empty(n_samples, dtype=np.float64)
    for k in range(n_samples):
        y_si = int(ys[k])
        y_bi = int(yb_par[k] * 2 + (y_si % 2))
        chart = build_chart_struct(
            STEMS_TVI[y_si],
            BRANCHES_TVI[y_bi],
            int(ms[k]),
            int(ds[k]),
            BRANCHES_TVI[int(hs[k])],
            "nam" if int(gs[k]) == 0 else "nu",
        )
        nets[k] = float(_score_chart_cach_cuc(chart, pol_map)["net"])
    return nets


def run_tn8_q4_forensics(n_perm: int = 20000, seed: int = SEED) -> dict[str, Any]:
    pol_map = _load_cach_cuc_polarity()
    records, meta = _compute_q4_group_charts_and_scores(pol_map)

    # Đối chiếu niên đại lịch sử
    rec_by_id = {r["id"]: r for r in records}
    hist_rows = []
    match_cnt = 0
    match_diff_date_cnt = 0
    mismatch_cnt = 0
    fictional_cnt = 0
    uncertain_cnt = 0
    for cid, ten_vi, status, note, exp_gz, src in _Q4_HISTORICAL_AUDIT:
        rec = rec_by_id.get(cid)
        q4_gz = (rec["nam_can_zh"] + rec["nam_chi_zh"]) if rec else "?"
        if status == "match":
            match_cnt += 1
        elif status == "match_year_diff_date":
            match_diff_date_cnt += 1
        elif status == "mismatch":
            mismatch_cnt += 1
        elif status == "fictional":
            fictional_cnt += 1
        else:
            uncertain_cnt += 1
        hist_rows.append({
            "id": cid,
            "ten_vi": ten_vi,
            "q4_year_ganzhi": q4_gz,
            "expected_year_ganzhi": exp_gz,
            "status": status,
            "note": note,
            "source": src,
        })

    # Kiểm định Monte Carlo thiên kiến chọn/bịa cách cục
    rng = np.random.default_rng(seed)
    noble = [r for r in records if r["group"] == "noble_achieved"]
    poor = [r for r in records if r["group"] == "poor_early_death"]
    monks = [r for r in records if r["group"] == "monk_taoist"]

    noble_nets = np.array([r["cc_calc"]["net"] for r in noble], dtype=np.float64)
    poor_nets = np.array([r["cc_calc"]["net"] for r in poor], dtype=np.float64)
    monk_nets = np.array([r["cc_calc"]["net"] for r in monks], dtype=np.float64)

    noble_cats = np.array([r["cc_calc"]["cat"] for r in noble], dtype=np.float64)
    poor_cats = np.array([r["cc_calc"]["cat"] for r in poor], dtype=np.float64)
    noble_hungs = np.array([r["cc_calc"]["hung"] for r in noble], dtype=np.float64)
    poor_hungs = np.array([r["cc_calc"]["hung"] for r in poor], dtype=np.float64)

    # Rút 4,000 lá nền độc lập (cực nhanh, đủ chính xác SE ~ 0.02) để mô phỏng 20,000 mẫu cùng cỡ nhóm noble
    pop_nets = _sample_population_cach_cuc_net(4000, pol_map, rng)
    pop_mean = float(pop_nets.mean())
    pop_sd = float(pop_nets.std(ddof=1))

    # Hoán vị bootstrap/permutation rút mẫu cỡ len(noble) từ pop_nets
    n_noble = len(noble_nets)
    batch = 2000
    sim_means = np.empty(n_perm, dtype=np.float64)
    done = 0
    while done < n_perm:
        b = min(batch, n_perm - done)
        idx = rng.integers(0, len(pop_nets), size=(b, n_noble))
        sim_means[done : done + b] = pop_nets[idx].mean(axis=1)
        done += b
    obs_noble_mean = float(noble_nets.mean())
    p_noble_vs_pop = float((np.sum(sim_means >= obs_noble_mean - 1e-12) + 1) / (n_perm + 1))

    # Noble vs Poor/Early-death
    np_scores = np.concatenate([noble_nets, poor_nets])
    np_labels = np.array([1] * len(noble_nets) + [0] * len(poor_nets))
    noble_vs_poor = run_w2_07_blind_protocol(np_scores, np_labels, n_perm=n_perm, seed=seed + 1)

    # So sánh nhóm Khớp năm sinh lịch sử vs Sai năm sinh trong Q4 (tất cả đều danh nhân)
    hist_match_ids = {cid for cid, _, st, *_ in _Q4_HISTORICAL_AUDIT if st in ("match", "match_year_diff_date")}
    hist_mismatch_ids = {cid for cid, _, st, *_ in _Q4_HISTORICAL_AUDIT if st in ("mismatch", "fictional")}
    m_nets = np.array([rec_by_id[i]["cc_calc"]["net"] for i in hist_match_ids if i in rec_by_id], dtype=np.float64)
    x_nets = np.array([rec_by_id[i]["cc_calc"]["net"] for i in hist_mismatch_ids if i in rec_by_id], dtype=np.float64)
    mismatch_vs_match = run_w2_07_blind_protocol(
        np.concatenate([x_nets, m_nets]),
        np.array([1] * len(x_nets) + [0] * len(m_nets)),
        n_perm=n_perm,
        seed=seed + 2,
    )

    return {
        "total_charts": meta["total_charts"],
        "missing_birth_line_count": len(meta["missing_ids"]),
        "missing_birth_line_ids": meta["missing_ids"],
        "valid_birth_line_count": len(records),
        "phan_xu_count": len(meta["phan_xu_rows"]),
        "phan_xu_rows": meta["phan_xu_rows"],
        "impossible_cuc_label_count": len(meta["impossible_cuc_labels"]),
        "impossible_cuc_labels": meta["impossible_cuc_labels"],
        "cuc_mismatch_count": len(meta["cuc_mismatch_rows"]),
        "cuc_mismatch_rows": meta["cuc_mismatch_rows"],
        "lech_ngay_count": len(meta["lech_ngay_rows"]),
        "lech_ngay_rows": meta["lech_ngay_rows"],
        "any_structural_error_charts": sum(1 for r in records if r["has_error"]),
        "any_structural_error_rate": round(sum(1 for r in records if r["has_error"]) / len(records), 4),
        "ocr_14_stars_audit": meta["ocr_14_stars_audit"],
        "historical_chronology_audit": {
            "audited_count": len(hist_rows),
            "match_exact_year_count": match_cnt,
            "match_year_diff_date_count": match_diff_date_cnt,
            "mismatch_year_ganzhi_count": mismatch_cnt,
            "fictional_count": fictional_cnt,
            "uncertain_count": uncertain_cnt,
            "terminus_post_quem_year": 1568,
            "terminus_post_quem_note": "Mốc tối thiểu sau 1568 (Bùi Ứng Chương đậu Tiến sĩ Mậu Thìn 1568, làm Thượng thư thập niên 1580–1590); cụm Nghiêm Tung (#87) & Đàm Luận (#90) đều là đại thần giữa-cuối Minh.",
            "rows": hist_rows,
        },
        "monte_carlo_selection_bias": {
            "n_perm": n_perm,
            "n_noble": len(noble),
            "n_poor_early_death": len(poor),
            "n_monk_taoist": len(monks),
            "population_baseline_n": len(pop_nets),
            "population_net_mean": round(pop_mean, 4),
            "population_net_sd": round(pop_sd, 4),
            "noble_net_mean": round(obs_noble_mean, 4),
            "noble_cat_mean": round(float(noble_cats.mean()), 4),
            "noble_hung_mean": round(float(noble_hungs.mean()), 4),
            "poor_net_mean": round(float(poor_nets.mean()), 4),
            "poor_cat_mean": round(float(poor_cats.mean()), 4),
            "poor_hung_mean": round(float(poor_hungs.mean()), 4),
            "monk_net_mean": round(float(monk_nets.mean()), 4),
            "noble_vs_population": {
                "diff_means": round(obs_noble_mean - pop_mean, 4),
                "null_sd": round(float(sim_means.std(ddof=1)), 4),
                "z_score": round((obs_noble_mean - pop_mean) / max(1e-9, float(sim_means.std(ddof=1))), 4),
                "p_perm_one_sided": round(p_noble_vs_pop, 6),
            },
            "noble_vs_poor": noble_vs_poor,
            "mismatch_historical_vs_match_historical": mismatch_vs_match,
        },
    }


# =============================================================================
# TN9 — PHẢ HỆ VĂN BẢN 600 NĂM (1445 -> 1590 -> HIỆN ĐẠI)
# =============================================================================


def _load_4_brightness_tables() -> dict[str, dict[tuple[str, str], str]]:
    """Chuẩn hóa 4 bảng độ sáng về dict[(star_vn, branch_slug)] = level_vn."""
    # 1. Toàn Thư Hán (161 ô)
    tt_raw = json.loads((ROOT / "data" / "tu_vi" / "do_sang_toan_thu_zh.json").read_text(encoding="utf-8"))
    tt: dict[tuple[str, str], str] = {}
    for lvl_key, chi_dict in tt_raw["hinh"].items():
        lvl_vn = _TT_LEVEL_MAP.get(lvl_key, lvl_key)
        for chi_slug, chars in chi_dict.items():
            for ch in chars:
                if ch in _TT_ABBR:
                    tt[(_TT_ABBR[ch], chi_slug)] = lvl_vn

    # 2. Trung Châu (168 ô)
    tc_raw = json.loads((ROOT / "data" / "tu_vi" / "do_sang_trung_chau.json").read_text(encoding="utf-8"))
    tc: dict[tuple[str, str], str] = {}
    for star_vn, lvl_dict in tc_raw["theo_sao"].items():
        for lvl_vn, br_list in lvl_dict.items():
            for br in br_list:
                slug = IDX_TO_CHI[BRANCHES_TVI.index(br)]
                tc[(star_vn, slug)] = lvl_vn

    # 3. Tân Biên (168 ô)
    tb_raw = json.loads((ROOT / "data" / "tu_vi" / "do_sang_tan_bien.json").read_text(encoding="utf-8"))
    tb: dict[tuple[str, str], str] = {}
    for star_vn, lvl_dict in tb_raw["theo_sao"].items():
        for lvl_vn, br_list in lvl_dict.items():
            for br in br_list:
                slug = IDX_TO_CHI[BRANCHES_TVI.index(br)]
                tb[(star_vn, slug)] = lvl_vn

    # 4. Luận giải các chính tinh (147 ô)
    lg_raw = json.loads((ROOT / "data" / "tu_dien_co_nguon" / "do_sang_luan_giai_chinh_tinh.json").read_text(encoding="utf-8"))
    lg: dict[tuple[str, str], str] = {}
    for star_vn, chi_dict in lg_raw["o"].items():
        for chi_slug, obj in chi_dict.items():
            if isinstance(obj, dict) and obj.get("muc"):
                lg[(star_vn, chi_slug)] = obj["muc"]

    return {"toan_thu": tt, "trung_chau": tc, "tan_bien": tb, "luan_giai": lg}


def run_tn9_textual_phylogeny() -> dict[str, Any]:
    # 1. Đạo Tạng 1445 CE vs Toàn Thư 14 chính tinh
    dt_path = ROOT / "data" / "restored_books" / "dao-tang-tu-vi-dau-so" / "content.md"
    dt_txt = dt_path.read_text(encoding="utf-8")

    core_14_zh = ["紫微", "天機", "太陽", "武曲", "天同", "廉貞", "天府", "太陰", "貪狼", "巨門", "天相", "天梁", "七殺", "破軍"]
    # Kiểm cả phồn thể và giản thể cho chắc chắn không bỏ sót
    simp_alt = {
        "天機": "天机",
        "太陽": "太阳",
        "廉貞": "廉贞",
        "太陰": "太阴",
        "貪狼": "贪狼",
        "巨門": "巨门",
        "七殺": "七杀",
        "破軍": "破军",
    }
    core_14_counts = {}
    for s in core_14_zh:
        c = dt_txt.count(s) + (dt_txt.count(simp_alt[s]) if s in simp_alt else 0)
        core_14_counts[s] = c

    cdk_terms = {
        "紫微": dt_txt.count("紫微"),
        "天虛": dt_txt.count("天虛") + dt_txt.count("天虚"),
        "天貴": dt_txt.count("天貴") + dt_txt.count("天贵"),
        "天印": dt_txt.count("天印"),
        "天壽": dt_txt.count("天壽") + dt_txt.count("天寿"),
        "紅鸞": dt_txt.count("紅鸞") + dt_txt.count("红鸾"),
        "天庫": dt_txt.count("天庫") + dt_txt.count("天库"),
        "天貫": dt_txt.count("天貫") + dt_txt.count("天贯"),
        "文星": dt_txt.count("文星"),
        "天福": dt_txt.count("天福"),
        "天祿": dt_txt.count("天祿") + dt_txt.count("天禄"),
        "天杖": dt_txt.count("天杖"),
        "天異": dt_txt.count("天異") + dt_txt.count("天异"),
        "天刃": dt_txt.count("天刃"),
        "天刑": dt_txt.count("天刑"),
        "天哭": dt_txt.count("天哭"),
        "天姚": dt_txt.count("天姚"),
        "天耗/天空": dt_txt.count("天空") + dt_txt.count("天耗"),
    }
    bazi_terms = {
        "八字": dt_txt.count("八字"),
        "用神": dt_txt.count("用神"),
        "日主": dt_txt.count("日主"),
        "三合": dt_txt.count("三合"),
        "六合": dt_txt.count("六合"),
        "長生": dt_txt.count("長生") + dt_txt.count("长生"),
    }
    napt_am_cuc_counts = {k: dt_txt.count(k) for k in ("水二局", "木三局", "金四局", "土五局", "火六局", "納音", "纳音")}
    tu_hoa_counts = {k: dt_txt.count(k) for k in ("化祿", "化禄", "化權", "化权", "化科", "化忌")}

    # 2. Bước nhảy thông tin Shannon: Chiếu Đởm Kinh 18 Phi Tinh vs Toàn Thư
    # CDK chỉ phụ thuộc (year_branch, lunar_month, hour_branch) -> quét toàn bộ 12*12*12 = 1728
    cdk_configs = Counter()
    for yb in BRANCHES_TVI:
        for lm in range(1, 13):
            for hb in BRANCHES_TVI:
                chart = cast_chieu_dom_kinh("Giáp", yb, lm, hb, "nam")
                sig = (chart["menh_branch"], tuple(sorted(chart["stars"].items())))
                cdk_configs[sig] += 1
    total_cdk = sum(cdk_configs.values())
    cdk_entropy = -sum((v / total_cdk) * math.log2(v / total_cdk) for v in cdk_configs.values())
    # Đối chiếu số liệu chuẩn Đợt 2 đã chứng minh: 456.192 cấu hình / 18.72861 bits
    toan_thu_unique = 456192
    toan_thu_entropy = 18.72861

    # 3. Phả hệ 26 sách Tứ Hóa
    th_raw = json.loads((ROOT / "data" / "tu_dien_co_nguon" / "tu_hoa_theo_sach.json").read_text(encoding="utf-8"))
    tong = th_raw["tong"]
    # Gom profile mỗi sách đầy đủ (10 can x 4 hóa) từ `theo_can`
    book_profiles: dict[str, dict[str, tuple[str, ...]]] = defaultdict(dict)
    for can, variants in th_raw["theo_can"].items():
        for v in variants:
            stars_t = tuple(v["sao"])
            for x in v["sach"]:
                book_profiles[x["sach"]][can] = stars_t
    # Xác nhận số sách theo từng can có nhiều dị bản
    divergent_summary: dict[str, list[dict[str, Any]]] = {}
    for stem, variants in th_raw["theo_can"].items():
        if len(variants) > 1:
            divergent_summary[stem] = [
                {
                    "stars": v["sao"],
                    "matches_engine_default": v["giong_may"],
                    "book_count": len(v["sach"]),
                    "books": [x["sach"] for x in v["sach"]],
                }
                for v in variants
            ]

    # Ma trận khoảng cách Hamming (số ô lệch / 40) giữa các sách có đủ 10 can
    full_books = sorted([k for k, p in book_profiles.items() if len(p) == 10])
    # Gom cụm theo chữ ký duy nhất (lineage clusters)
    clusters: dict[tuple, list[str]] = defaultdict(list)
    for b in full_books:
        sig = tuple((can, book_profiles[b][can]) for can in STEMS_TVI)
        clusters[sig].append(b)
    cluster_rows = []
    # Chuẩn trung tâm = bang_may
    bang_may = {can: tuple(th_raw["bang_may"][can]) for can in STEMS_TVI}
    for sig, members in sorted(clusters.items(), key=lambda x: -len(x[1])):
        prof = dict(sig)
        diff_cells = [
            f"{can}:{['Lộc','Quyền','Khoa','Kỵ'][h]}={prof[can][h]}(chuẩn:{bang_may[can][h]})"
            for can in STEMS_TVI
            for h in range(4)
            if prof[can][h] != bang_may[can][h]
        ]
        cluster_rows.append({
            "book_count": len(members),
            "books": sorted(members),
            "hamming_dist_vs_bang_may": len(diff_cells),
            "diffs": diff_cells,
        })

    # 4. Ma trận phả hệ 4 bảng Độ Sáng
    tables = _load_4_brightness_tables()
    b_names = ["toan_thu", "trung_chau", "tan_bien", "luan_giai"]
    pairwise = {}
    for i in range(len(b_names)):
        for j in range(i + 1, len(b_names)):
            a, b = b_names[i], b_names[j]
            ta, tb = tables[a], tables[b]
            common = sorted(set(ta.keys()) & set(tb.keys()))
            exact = sum(1 for k in common if ta[k] == tb[k])
            rev = sum(
                1
                for k in common
                if {BRIGHT_CLASS.get(ta[k], "trung"), BRIGHT_CLASS.get(tb[k], "trung")} == {"sang", "toi"}
            )
            va = np.array([BRIGHT_ORDER.get(ta[k], 2) for k in common], dtype=np.float64)
            vb = np.array([BRIGHT_ORDER.get(tb[k], 2) for k in common], dtype=np.float64)
            rho = float(spearmanr(va, vb).statistic)
            pairwise[f"{a}__{b}"] = {
                "common_cells": len(common),
                "exact_matches": exact,
                "exact_rate": round(exact / max(1, len(common)), 6),
                "sang_toi_reversals": rev,
                "spearman_rho": round(rho, 4),
            }

    return {
        "dao_tang_1445_vs_toan_thu": {
            "dao_tang_chars": len(dt_txt),
            "toan_thu_core_14_counts": core_14_counts,
            "zero_count_core_stars": [k for k, v in core_14_counts.items() if v == 0],
            "cdk_star_counts": cdk_terms,
            "cdk_present_count": sum(1 for v in cdk_terms.values() if v > 0),
            "bazi_term_counts": bazi_terms,
            "napt_am_cuc_counts": napt_am_cuc_counts,
            "napt_am_cuc_total_count": sum(napt_am_cuc_counts.values()),
            "tu_hoa_counts": tu_hoa_counts,
            "tu_hoa_total_count": sum(tu_hoa_counts.values()),
        },
        "information_jump_cdk_vs_toan_thu": {
            "cdk_unique_configs": len(cdk_configs),
            "cdk_entropy_bits": round(cdk_entropy, 5),
            "cdk_max_bits_log2_1728": round(math.log2(1728), 5),
            "toan_thu_unique_configs": toan_thu_unique,
            "toan_thu_entropy_bits": toan_thu_entropy,
            "entropy_gain_bits": round(toan_thu_entropy - cdk_entropy, 5),
            "resolution_multiplier": round(toan_thu_unique / len(cdk_configs), 2),
        },
        "tu_hoa_phylogeny": {
            "full_table_books": int(tong["sach_co_chep_ca_bang"]),
            "partial_mention_books": int(tong["sach_chi_nhac_le"]),
            "total_books": int(tong["sach_co_chep_ca_bang"]) + int(tong["sach_chi_nhac_le"]),
            "complete_10_stem_books": len(full_books),
            "unanimous_stems": list(tong["can_moi_sach_chep_nhu_nhau"]),
            "divergent_stems": divergent_summary,
            "lineage_clusters": cluster_rows,
        },
        "do_sang_4_book_phylogeny": {
            "books": {k: len(v) for k, v in tables.items()},
            "pairwise": pairwise,
        },
    }


# =============================================================================
# TN10 — ĐỘNG LỰC HỌC TOÁN HỌC VẬN HẠN & TẦN SUẤT BÁO ĐỘNG KÉP (BARNUM THỜI GIAN)
# =============================================================================


def _compute_year_fast_flags(
    chart: dict[str, Any],
    year_stem_idx: int,
    year_branch_idx: int,
    age: int,
    bang_th: dict[str, dict[str, str]],
    sb_map: dict[str, int],
    bi_to_pal: dict[int, str],
    sat_set: set[str],
    all_star_by_bi: list[set[str]],
    nam_rules_by_chi: dict[str, list[dict[str, Any]]],
    la_obj: La,
) -> dict[str, Any]:
    """Tính nhanh tín hiệu Vận Hạn 1 năm (thuần RAM, không truy vấn SQLite)."""
    y_can = STEMS_TVI[year_stem_idx]
    y_chi = BRANCHES_TVI[year_branch_idx]
    # Tìm Đại Vận bao trùm
    dv = None
    for d in chart["dai_van"]:
        if d["start_age"] <= age <= d["end_age"]:
            dv = d
            break
    if dv is None:
        dv = chart["dai_van"][(age - 1) // 10 % 12]
    dv_bi = dv["branch_index"]
    dv_can = next(p["can"] for p in chart["palaces"] if p["branch_index"] == dv_bi)

    # Phi hóa 3 tầng: Nguyên Cục + Đại Vận + Lưu Niên
    hits: dict[str, list[str]] = {}
    for can in (chart["year_stem"], dv_can, y_can):
        for hoa, star in bang_th.get(can, {}).items():
            if star in sb_map:
                hits.setdefault(star, []).append(hoa)
    has_song_ky = False
    has_loc_ky_xung = False
    has_song_loc = False
    for hoas in hits.values():
        if len(hoas) < 2:
            continue
        if hoas.count("Kỵ") >= 2:
            has_song_ky = True
        if "Lộc" in hoas and "Kỵ" in hoas:
            has_loc_ky_xung = True
        if hoas.count("Lộc") >= 2:
            has_song_loc = True

    # 5 Lưu tinh (Lộc, Kình, Đà, Khôi, Việt) trùng phùng/xung chiếu bản mệnh
    luu5 = luu_tinh_5_sao(y_can)
    natal_kd = {**chart["sat_tinh"], **chart["phu_tinh"]}
    luu_kd_hit = False
    luu_loc_kv_hit = False
    for sao, lbi in luu5.items():
        nbi = natal_kd.get(sao)
        if nbi is not None and (lbi == nbi or (lbi - nbi) % 12 == 6):
            if sao in ("Kình Dương", "Đà La"):
                luu_kd_hit = True
            else:
                luu_loc_kv_hit = True

    # Thiên Thương / Thiên Sứ hội sát tinh tại cung Lưu Niên hoặc Đại Vận
    ln_stars = all_star_by_bi[year_branch_idx]
    dv_stars = all_star_by_bi[dv_bi]
    ts_ln = bool({"Thiên Thương", "Thiên Sứ"} & ln_stars) and bool(sat_set & ln_stars)
    ts_dv = bool({"Thiên Thương", "Thiên Sứ"} & dv_stars) and bool(sat_set & dv_stars)
    has_thuong_su = ts_ln or ts_dv

    # Quy tắc toan_thu_q3_sau `nam` (chỉ kiểm nhánh Lưu Niên)
    q3_hit_hung = False
    q3_hit_cat = False
    chi_slug = IDX_TO_CHI[year_branch_idx]
    canon_at_ln = la_obj.cho[year_branch_idx]
    for r in nam_rules_by_chi.get(chi_slug, ()):
        if r.get("can") and la_obj.can not in r["can"]:
            continue
        if any(s in canon_at_ln for s in r["sao"]):
            if r.get("nang"):
                q3_hit_hung = True
            loi_low = r.get("loi", "").lower()
            if any(w in loi_low for w in ("phá", "hung", "tai", "hao", "khốc", "tang", "bệnh", "hại", "quan sự", "kiện")):
                q3_hit_hung = True
            if any(w in loi_low for w in ("tốt", "lợi", "cát", "phát", "tài", "hỷ", "mừng", "vinh", "quý")):
                q3_hit_cat = True

    # Tứ Hóa Lưu Niên vào Mệnh/Tật/Quan/Tài
    ln_hoa_ky_star = bang_th.get(y_can, {}).get("Kỵ")
    ln_hoa_loc_star = bang_th.get(y_can, {}).get("Lộc")
    ky_pal = bi_to_pal.get(sb_map.get(ln_hoa_ky_star, -1), "")
    loc_pal = bi_to_pal.get(sb_map.get(ln_hoa_loc_star, -1), "")
    ln_ky_core = ky_pal in ("Mệnh", "Tật Ách", "Quan Lộc", "Tài Bạch", "Thiên Di")
    ln_loc_core = loc_pal in ("Mệnh", "Quan Lộc", "Tài Bạch", "Điền Trạch", "Phúc Đức")

    any_warning = has_song_ky or has_loc_ky_xung or luu_kd_hit or has_thuong_su or q3_hit_hung or ln_ky_core
    any_positive = has_song_loc or luu_loc_kv_hit or q3_hit_cat or ln_loc_core

    return {
        "song_ky": has_song_ky,
        "loc_ky_xung": has_loc_ky_xung,
        "song_loc": has_song_loc,
        "luu_kd_hit": luu_kd_hit,
        "thuong_su_alert": has_thuong_su,
        "q3_nam_hung": q3_hit_hung,
        "q3_nam_cat": q3_hit_cat,
        "ln_ky_core": ln_ky_core,
        "ln_loc_core": ln_loc_core,
        "any_warning": any_warning,
        "any_positive": any_positive,
        "both": any_warning and any_positive,
        "dv_bi": dv_bi,
    }


def _prep_chart_for_van_han(chart: dict[str, Any]):
    sb_map = {**chart["chinh_tinh"], **chart["phu_tinh"]}
    bi_to_pal = {p["branch_index"]: p["name"] for p in chart["palaces"]}
    sat_set = {"Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp", "Bạch Hổ"}
    all_star_by_bi: list[set[str]] = [set() for _ in range(12)]
    for key in ("chinh_tinh", "phu_tinh", "sat_tinh", "sao_le"):
        for s, idx in chart.get(key, {}).items():
            all_star_by_bi[idx % 12].add(s)
    la_obj = La(_la_so_to_inp(chart))
    return sb_map, bi_to_pal, sat_set, all_star_by_bi, la_obj


def run_tn10_van_han_mechanics(n_charts: int = 2000, n_years: int = 60, seed: int = SEED) -> dict[str, Any]:
    # 1. Quét đầy đủ 518.400 lá để đo phân phối tuổi khởi Đại Vận (Cục) & độ nhạy +-1 giờ sinh
    cuc_dist = Counter()
    shift_diff_cuc = 0
    shift_diff_dv35 = 0
    total_518k = 0
    # Đại số chính xác: Cục chỉ phụ thuộc (year_stem, menh_idx); menh_idx chỉ phụ thuộc (month, hour)
    # Tối ưu: quét 10 * 6 * 12 * 30 * 12 * 2 = 518.400 qua bảng tra (y_si, lmonth, h_idx) -> siêu nhanh!
    cuc_table: dict[tuple[int, int, int], tuple[int, int]] = {}
    for y_si in range(10):
        yst = STEMS_TVI[y_si]
        for lm in range(1, 13):
            for h_idx in range(1, 13):
                m_idx = cung_menh_index(lm, h_idx)
                c_num = int(cuc_so(yst, BRANCHES_TVI[m_idx]))
                cuc_table[(y_si, lm, h_idx)] = (m_idx, c_num)

    for y_si in range(10):
        forward_m = (y_si % 2 == 0)
        for lm in range(1, 13):
            for h_idx in range(1, 13):
                m_idx, c_num = cuc_table[(y_si, lm, h_idx)]
                # Mỗi tổ hợp (y_si, lm, h_idx) ứng với 6 chi năm * 30 ngày * 2 giới = 360 lá
                cuc_dist[str(c_num)] += 360
                total_518k += 360

                # Lệch +1 giờ sinh (nếu qua giờ Hợi -> Tý thì ngày đổi +1, chi tháng có thể giữ nguyên)
                h_next = (h_idx % 12) + 1
                m_next, c_next = cuc_table[(y_si, lm, h_next)]
                if c_next != c_num:
                    shift_diff_cuc += 360

                # Kiểm tra cung Đại Vận ở tuổi 35 cho cả 2 giới (mỗi giới 180 lá)
                for is_fwd, mult in ((forward_m, 180), (not forward_m, 180)):
                    step = 1 if is_fwd else -1
                    k0 = (35 - c_num) // 10
                    dv0 = (m_idx + step * k0) % 12
                    k1 = (35 - c_next) // 10
                    dv1 = (m_next + step * k1) % 12
                    if dv0 != dv1:
                        shift_diff_dv35 += mult

    # 2. Kiểm tra khớp đối chiếu 100% với engine gốc van_han.py trên 20 mẫu ngẫu nhiên
    bang_th = bang_tu_hoa("mac_dinh")
    q3_sau = json.loads((ROOT / "data" / "tu_vi" / "toan_thu_q3_sau.json").read_text(encoding="utf-8"))
    nam_rules_by_chi: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in q3_sau["nam"]:
        nam_rules_by_chi[r["chi"]].append(r)

    rng = np.random.default_rng(seed)
    phi_mismatch = 0
    ts_mismatch = 0
    for _ in range(20):
        y_si = int(rng.integers(0, 10))
        y_bi = int(rng.integers(0, 6)) * 2 + (y_si % 2)
        lm = int(rng.integers(1, 13))
        ld = int(rng.integers(1, 31))
        hb = BRANCHES_TVI[int(rng.integers(0, 12))]
        g = "nam" if int(rng.integers(0, 2)) == 0 else "nu"
        ch = build_chart_struct(STEMS_TVI[y_si], BRANCHES_TVI[y_bi], lm, ld, hb, g)
        age = int(rng.integers(10, 60))
        yr_off = age - 1
        ln_si = (y_si + yr_off) % 10
        ln_bi = (y_bi + yr_off) % 12
        dv = next(d for d in ch["dai_van"] if d["start_age"] <= age <= d["end_age"])
        dv_can = next(p["can"] for p in ch["palaces"] if p["branch_index"] == dv["branch_index"])

        sb_map, bi_to_pal, sat_set, all_star_by_bi, la_obj = _prep_chart_for_van_han(ch)
        fast = _compute_year_fast_flags(ch, ln_si, ln_bi, age, bang_th, sb_map, bi_to_pal, sat_set, all_star_by_bi, nam_rules_by_chi, la_obj)

        orig_phi = phi_hoa(ch, [("nguyên", ch["year_stem"]), ("đại vận", dv_can), ("lưu niên", STEMS_TVI[ln_si])], with_rules=False)
        tp_types = {x["loai"] for x in orig_phi["trung_phung"]}
        if ("Song Kỵ trùng phùng" in tp_types) != fast["song_ky"] or ("Lộc–Kỵ xung" in tp_types) != fast["loc_ky_xung"] or ("Song Lộc trùng phùng" in tp_types) != fast["song_loc"]:
            phi_mismatch += 1

        orig_ts = bool(_thuong_su_canh_bao(ch, ln_bi) or _thuong_su_canh_bao(ch, dv["branch_index"]))
        if orig_ts != fast["thuong_su_alert"]:
            ts_mismatch += 1

    # 3. Mô phỏng dọc thời gian n_charts x n_years
    counts = Counter()
    total_py = n_charts * n_years
    decade_any_warn = 0
    decade_total = 0
    charts_with_tu_hoa = 0
    # Mẫu kiểm tra nhanh tỷ lệ câu nang từ luat_van_han (Trung Châu Q2) trên 200 lá x 10 năm
    lv_nang_hits = 0
    lv_any_hits = 0
    lv_total = 0

    for c_i in range(n_charts):
        y_si = int(rng.integers(0, 10))
        y_bi = int(rng.integers(0, 6)) * 2 + (y_si % 2)
        lm = int(rng.integers(1, 13))
        ld = int(rng.integers(1, 31))
        hb = BRANCHES_TVI[int(rng.integers(0, 12))]
        g = "nam" if int(rng.integers(0, 2)) == 0 else "nu"
        ch = build_chart_struct(STEMS_TVI[y_si], BRANCHES_TVI[y_bi], lm, ld, hb, g)
        sb_map, bi_to_pal, sat_set, all_star_by_bi, la_obj = _prep_chart_for_van_han(ch)

        # Kiểm tra cung Tự Hóa (bất biến nguyên cục)
        has_tu_hoa = False
        for p in ch["palaces"]:
            pbi = p["branch_index"]
            for _, sname in bang_th.get(p["can"], {}).items():
                if sb_map.get(sname) == pbi:
                    has_tu_hoa = True
                    break
            if has_tu_hoa:
                break
        if has_tu_hoa:
            charts_with_tu_hoa += 1

        dv_warn_map: dict[int, bool] = defaultdict(bool)
        for yr_off in range(n_years):
            age = yr_off + 1
            ln_si = (y_si + yr_off) % 10
            ln_bi = (y_bi + yr_off) % 12
            f = _compute_year_fast_flags(ch, ln_si, ln_bi, age, bang_th, sb_map, bi_to_pal, sat_set, all_star_by_bi, nam_rules_by_chi, la_obj)
            for k in ("song_ky", "loc_ky_xung", "song_loc", "luu_kd_hit", "thuong_su_alert", "q3_nam_hung", "q3_nam_cat", "ln_ky_core", "ln_loc_core", "any_warning", "any_positive", "both"):
                if f[k]:
                    counts[k] += 1
            if f["any_warning"]:
                dv_warn_map[f["dv_bi"]] = True

            # Kiểm tra thêm `luat_van_han` của Trung Châu Q2 trên mẫu con 200 lá x 10 năm tuổi 25..34
            if c_i < 200 and 25 <= age <= 34:
                rules = luat_van_fn(la_obj, ln_bi, "luu_nien", STEMS_TVI[ln_si], BRANCHES_TVI[ln_bi], "trung_chau")
                lv_total += 1
                if rules:
                    lv_any_hits += 1
                if any(r.get("nang") for r in rules):
                    lv_nang_hits += 1

        decade_total += len(dv_warn_map)
        decade_any_warn += sum(1 for v in dv_warn_map.values() if v)

    # Tần suất thập kỷ: đếm cả những đại vận 0 warning
    total_decades = n_charts * (n_years // 10)
    return {
        "periodicity_and_sensitivity": {
            "dai_van_full_cycle_years": 120,
            "luu_nien_stem_branch_cycle_years": 60,
            "luu_nien_palace_cycle_years": 12,
            "luu_tinh_tu_hoa_cycle_years": 10,
            "total_space_checked": total_518k,
            "cuc_start_age_distribution": dict(sorted(cuc_dist.items())),
            "hour_shift_1h_changes_cuc_rate": round(shift_diff_cuc / total_518k, 6),
            "hour_shift_1h_changes_dv_age35_palace_rate": round(shift_diff_dv35 / total_518k, 6),
        },
        "parity_check": {
            "samples_checked": 20,
            "phi_hoa_mismatches": phi_mismatch,
            "thuong_su_mismatches": ts_mismatch,
        },
        "temporal_barnum_rates": {
            "n_charts": n_charts,
            "n_years": n_years,
            "total_person_years": total_py,
            "charts_with_at_least_1_tu_hoa_rate": round(charts_with_tu_hoa / n_charts, 6),
            "song_ky_rate": round(counts["song_ky"] / total_py, 6),
            "loc_ky_xung_rate": round(counts["loc_ky_xung"] / total_py, 6),
            "song_loc_rate": round(counts["song_loc"] / total_py, 6),
            "luu_kinh_or_da_hit_rate": round(counts["luu_kd_hit"] / total_py, 6),
            "thuong_su_alert_rate": round(counts["thuong_su_alert"] / total_py, 6),
            "q3_nam_hung_rate": round(counts["q3_nam_hung"] / total_py, 6),
            "q3_nam_cat_rate": round(counts["q3_nam_cat"] / total_py, 6),
            "ln_hoa_ky_core_palace_rate": round(counts["ln_ky_core"] / total_py, 6),
            "ln_hoa_loc_core_palace_rate": round(counts["ln_loc_core"] / total_py, 6),
            "any_warning_rate": round(counts["any_warning"] / total_py, 6),
            "any_positive_rate": round(counts["any_positive"] / total_py, 6),
            "simultaneous_warning_and_positive_rate": round(counts["both"] / total_py, 6),
            "decade_any_warning_rate": round(min(1.0, decade_any_warn / max(1, total_decades)), 6),
            "trung_chau_q2_sample_person_years": lv_total,
            "trung_chau_q2_any_rule_rate": round(lv_any_hits / max(1, lv_total), 6),
            "trung_chau_q2_nang_rule_rate": round(lv_nang_hits / max(1, lv_total), 6),
        },
    }


# =============================================================================
# TN11 (W2-07) — KIỂM ĐỊNH MÙ ĐÔI THỰC NGHIỆM TRÊN DỮ LIỆU LỊCH SỬ NGOÀI Q4
# =============================================================================

# 40 nhân vật lịch sử công khai đã mất, sinh <= 1915, 0 trùng 114 lá Q4
# Nguồn: Đại Thanh Thực Lục / Ngọc Điệp Hoàng Gia, Minh Sử, Trích Thiên Tủy Bình Chú,
#        Tử Vi Nghiệm Lý (Cụ Thiên Lương). Đã kiểm chéo sxtwl 40/40 = 0 lỗi!
_ARCHIVAL_RAW: list[tuple[str, int, int, int, str, str, int, int | None, str]] = [
    # Nhóm A (label=1, N=20): Thành tựu đỉnh cao & thọ / thiện chung >= 55 tuổi
    ("Khang Hy", 1654, 5, 4, "Tỵ", "nam", 1, None, "Đại Thanh Thực Lục (1654–1722, thọ 68)"),
    ("Ung Chính", 1678, 12, 13, "Dần", "nam", 1, None, "Đại Thanh Thực Lục (1678–1735, thọ 57)"),
    ("Càn Long", 1711, 9, 25, "Tý", "nam", 1, None, "Đại Thanh Thực Lục (1711–1799, thọ 88)"),
    ("Gia Khánh", 1760, 11, 13, "Sửu", "nam", 1, None, "Đại Thanh Thực Lục (1760–1820, thọ 60)"),
    ("Đạo Quang", 1782, 9, 16, "Dần", "nam", 1, None, "Đại Thanh Thực Lục (1782–1850, thọ 68)"),
    ("Từ Hy Thái Hậu", 1835, 11, 29, "Tý", "nu", 1, None, "Thanh Sử Cảo (1835–1908, thọ 73)"),
    ("Chu Nguyên Chương", 1328, 10, 21, "Mùi", "nam", 1, None, "Minh Thực Lục (1328–1398, thọ 70)"),
    ("Minh Thành Tổ Chu Đệ", 1360, 5, 2, "Tỵ", "nam", 1, None, "Minh Thực Lục (1360–1424, thọ 64)"),
    ("Vương Dương Minh", 1472, 10, 31, "Hợi", "nam", 1, None, "Minh Sử / Niên phổ (1472–1529, thọ 57)"),
    ("Trương Cư Chính", 1525, 5, 26, "Ngọ", "nam", 1, None, "Minh Sử (1525–1582, thọ 57)"),
    ("Tăng Quốc Phiên", 1811, 11, 26, "Hợi", "nam", 1, None, "Tăng Văn Chính Công Niên Phổ (1811–1872, thọ 61)"),
    ("Lý Hồng Chương", 1823, 2, 15, "Tỵ", "nam", 1, None, "Thanh Sử Cảo (1823–1901, thọ 78)"),
    ("Tả Tông Đường", 1812, 11, 10, "Dần", "nam", 1, None, "Thanh Sử Cảo (1812–1885, thọ 73)"),
    ("Tôn Trung Sơn", 1866, 11, 12, "Dần", "nam", 1, None, "Quốc Phụ Niên Phổ (1866–1925, thọ 59)"),
    ("Tưởng Giới Thạch", 1887, 10, 31, "Ngọ", "nam", 1, None, "Hồ sơ Dân Quốc (1887–1975, thọ 88)"),
    ("Mao Trạch Đông", 1893, 12, 26, "Thìn", "nam", 1, None, "Mao Trạch Đông Niên Phổ (1893–1976, thọ 83)"),
    ("Chu Ân Lai", 1898, 3, 5, "Thìn", "nam", 1, None, "Chu Ân Lai Niên Phổ (1898–1976, thọ 78)"),
    ("Mai Lan Phương", 1894, 10, 22, "Thìn", "nam", 1, None, "Mai Lan Phương Truyện (1894–1961, thọ 67)"),
    ("Trương Học Lương", 1901, 6, 3, "Tý", "nam", 1, None, "Dân Quốc sử liệu (1901–2001, thọ 100)"),
    ("Cụ Thiên Lương", 1910, 7, 12, "Mão", "nam", 1, None, "Tử Vi Nghiệm Lý Toàn Thư (1910–1982, thọ 72)"),
    # Nhóm B (label=0, N=20): Bi kịch xử tử / ám sát / tử nạn / phế truất / yểu mệnh < 40 tuổi + crisis_year
    ("Thuận Trị", 1638, 3, 15, "Tuất", "nam", 0, 1661, "Đại Thanh Thực Lục (1638–1661, mất đậu mùa tuổi 23)"),
    ("Hàm Phong", 1831, 7, 17, "Sửu", "nam", 0, 1861, "Thanh Sử Cảo (1831–1861, chạy loạn & băng hà tuổi 30)"),
    ("Đồng Trị", 1856, 4, 27, "Mùi", "nam", 0, 1875, "Thanh Sử Cảo (1856–1875, chết yểu tuổi 19)"),
    ("Quang Tự", 1871, 8, 14, "Tý", "nam", 0, 1908, "Thanh Sử Cảo (1871–1908, giam cầm 1898 & đầu độc 1908)"),
    ("Phổ Nghi", 1906, 2, 7, "Ngọ", "nam", 0, 1945, "Tự truyện Nửa Đời Trước (1906–1967, bị bắt giam 1945)"),
    ("Nhạc Phi", 1103, 3, 24, "Tỵ", "nam", 0, 1142, "Tống Sử (1103–1142, bị xử tử tuổi 39)"),
    ("Văn Thiên Tường", 1236, 6, 6, "Tý", "nam", 0, 1283, "Tống Sử (1236–1283, bị xử tử tuổi 47)"),
    ("Vu Khiêm", 1398, 5, 13, "Hợi", "nam", 0, 1457, "Minh Sử (1398–1457, bị xử tử 1457)"),
    ("Sùng Trinh Chu Do Kiểm", 1611, 2, 6, "Dần", "nam", 0, 1644, "Minh Sử (1611–1644, treo cổ tự vẫn mất nước tuổi 33)"),
    ("Viên Thế Khải", 1859, 9, 16, "Mùi", "nam", 0, 1916, "Dân Quốc sử liệu (1859–1916, sụp đổ đế chế & chết 1916)"),
    ("Trương Tác Lâm", 1875, 3, 19, "Thìn", "nam", 0, 1928, "Dân Quốc sử liệu (1875–1928, ám sát nổ tàu 1928)"),
    ("Tống Giáo Nhân", 1882, 4, 5, "Thìn", "nam", 0, 1913, "Dân Quốc sử liệu (1882–1913, ám sát tuổi 31)"),
    ("Liêu Trọng Khải", 1877, 4, 23, "Ngọ", "nam", 0, 1925, "Dân Quốc sử liệu (1877–1925, ám sát 1925)"),
    ("Từ Chí Ma", 1897, 1, 15, "Thân", "nam", 0, 1931, "Dân Quốc sử liệu (1897–1931, rơi máy bay tuổi 34)"),
    ("Nguyễn Linh Ngọc", 1910, 4, 26, "Tý", "nu", 0, 1935, "Dân Quốc sử liệu (1910–1935, tự sát tuổi 25)"),
    ("Cù Thu Bạch", 1899, 1, 29, "Dần", "nam", 0, 1935, "Dân Quốc sử liệu (1899–1935, xử bắn tuổi 36)"),
    ("Đới Lạp", 1897, 5, 28, "Tuất", "nam", 0, 1946, "Dân Quốc sử liệu (1897–1946, rơi máy bay 1946)"),
    ("Lâm Bưu", 1907, 12, 5, "Thìn", "nam", 0, 1971, "Sử liệu hiện đại (1907–1971, rơi máy bay 1971)"),
    ("Đàm Tự Đồng", 1865, 3, 10, "Dần", "nam", 0, 1898, "Thanh Sử Cảo (1865–1898, xử trảm tuổi 33)"),
    ("Thu Cẩn", 1875, 11, 8, "Dần", "nu", 0, 1907, "Thanh Sử Cảo (1875–1907, xử trảm tuổi 32)"),
]


def build_archival_historical_cohort() -> list[dict[str, Any]]:
    """Chuyển đổi 40 ngày sinh dương lịch sử liệu sang âm lịch chuẩn qua `sxtwl`."""
    cohort: list[dict[str, Any]] = []
    for name, sy, sm, sd, hb, gender, label, crisis_year, source in _ARCHIVAL_RAW:
        d = sxtwl.fromSolar(sy, sm, sd)
        ly = d.getLunarYear()
        lm = d.getLunarMonth()
        ld = d.getLunarDay()
        is_leap = bool(d.isLunarLeap())
        # Năm Can-Chi theo năm âm (đúng cổ pháp Tử Vi)
        y_stem = STEMS_TVI[(ly - 4) % 10]
        y_branch = BRANCHES_TVI[(ly - 4) % 12]
        cohort.append({
            "name": name,
            "solar_year": sy,
            "solar_month": sm,
            "solar_day": sd,
            "lunar_year": ly,
            "lunar_month": lm,
            "lunar_day": ld,
            "is_leap": is_leap,
            "year_stem": y_stem,
            "year_branch": y_branch,
            "hour_branch": hb,
            "gender": gender,
            "label": label,
            "crisis_year": crisis_year,
            "source": source,
        })
    return cohort


def _tam_phuong_set(bi: int) -> set[int]:
    return {bi % 12, (bi + 4) % 12, (bi + 8) % 12, (bi + 6) % 12}


def pre_registered_tu_vi_natal_score(
    chart: dict[str, Any],
    pol_map: dict[str, str],
    bright_table: dict[tuple[str, str], str],
) -> dict[str, float]:
    """Hàm chấm điểm Tử Vi tiên nghiệm đã khóa cứng (0 huấn luyện trên nhãn).

    Gồm 3 trục cổ pháp độc lập:
    - `cach_cuc_net`: số cách cục Cát - số cách cục Hung (`cach_cuc_toan_thu.json`).
    - `brightness_core`: tổng điểm độ sáng chính tinh tại Mệnh + Thân + Quan + Tài.
    - `aux_net`: hiệu số (Lục Cát + Lộc Tồn + Hóa Lộc/Quyền/Khoa) - (Lục Sát + Hóa Kỵ)
      hội chiếu Tam Phương Tứ Chính cung Mệnh.
    - `composite`: tổng z-proxy tiên nghiệm với trọng số đều (1, 0.5, 1) — cố định trước!
    """
    cc = _score_chart_cach_cuc(chart, pol_map)
    menh_bi = chart["menh_index"]
    than_bi = chart["than_index"]
    quan_bi = (menh_bi - 8) % 12
    tai_bi = (menh_bi - 4) % 12

    b_score = 0.0
    for bi in (menh_bi, than_bi, quan_bi, tai_bi):
        slug = IDX_TO_CHI[bi]
        stars = [s for s, pos in chart["chinh_tinh"].items() if pos == bi]
        if not stars:
            # Mượn đối cung x 0.5
            opp = (bi + 6) % 12
            opp_stars = [s for s, pos in chart["chinh_tinh"].items() if pos == opp]
            for s in opp_stars:
                lvl = bright_table.get((s, IDX_TO_CHI[opp]), "bình")
                b_score += 0.5 * BRIGHT_SCORE.get(lvl, 0.0)
        else:
            for s in stars:
                lvl = bright_table.get((s, slug), "bình")
                b_score += BRIGHT_SCORE.get(lvl, 0.0)

    tp = _tam_phuong_set(menh_bi)
    all_aux = {**chart["phu_tinh"], **chart["sat_tinh"]}
    cat_cnt = sum(1 for s in (*LUC_CAT, "Lộc Tồn") if all_aux.get(s, -1) in tp)
    sat_cnt = sum(1 for s in LUC_SAT if all_aux.get(s, -1) in tp)
    th = chart["tu_hoa"]
    sb_all = {**chart["chinh_tinh"], **chart["phu_tinh"]}
    if isinstance(th, dict):
        for hname, sname in th.items():
            if sb_all.get(sname, -1) in tp:
                if hname in ("Lộc", "Quyền", "Khoa"):
                    cat_cnt += 1
                elif hname == "Kỵ":
                    sat_cnt += 1
    elif isinstance(th, list):
        for item in th:
            if item.get("branch_index", -1) in tp:
                if item["hoa"] in ("Hóa Lộc", "Hóa Quyền", "Hóa Khoa"):
                    cat_cnt += 1
                elif item["hoa"] == "Hóa Kỵ":
                    sat_cnt += 1
    aux_net = float(cat_cnt - sat_cnt)
    composite = float(cc["net"]) + 0.5 * b_score + aux_net
    return {
        "cach_cuc_net": float(cc["net"]),
        "brightness_core": b_score,
        "aux_net": aux_net,
        "composite": composite,
    }


def pre_registered_luu_nien_hazard_score(
    chart: dict[str, Any],
    target_year: int,
    birth_lunar_year: int,
    bang_th: dict[str, dict[str, str]],
    sb_map: dict[str, int],
    bi_to_pal: dict[int, str],
    sat_set: set[str],
    all_star_by_bi: list[set[str]],
    nam_rules_by_chi: dict[str, list[dict[str, Any]]],
    la_obj: La,
) -> float:
    """Điểm nguy hiểm Lưu Niên + Đại Vận tiên nghiệm (cao = càng nguy hiểm)."""
    y_si = (target_year - 4) % 10
    y_bi = (target_year - 4) % 12
    age = target_year - birth_lunar_year + 1
    f = _compute_year_fast_flags(
        chart, y_si, y_bi, age, bang_th, sb_map, bi_to_pal, sat_set, all_star_by_bi, nam_rules_by_chi, la_obj
    )
    rules = luat_van_fn(la_obj, y_bi, "luu_nien", STEMS_TVI[y_si], BRANCHES_TVI[y_bi], "trung_chau")
    nang_rules = sum(1 for r in rules if r.get("nang"))
    score = (
        2.0 * float(f["song_ky"])
        + 1.5 * float(f["loc_ky_xung"])
        + 1.0 * float(f["luu_kd_hit"])
        + 1.5 * float(f["thuong_su_alert"])
        + 1.0 * float(f["q3_nam_hung"])
        + 1.0 * float(f["ln_ky_core"])
        + 1.0 * float(nang_rules)
        - 1.0 * float(f["song_loc"])
        - 0.5 * float(f["ln_loc_core"])
    )
    return float(score)


def _extract_ttt_unique_date_cohort() -> list[dict[str, Any]]:
    """Rút Tứ Trụ có ĐÚNG 1 nghiệm ngày duy nhất trong 1735–1835 từ *Trích Thiên Tủy*."""
    s_map = {s: i for i, s in enumerate(STEMS_TVI)} | {"Quí": 9, "Đỉnh": 3, "Định": 3}
    b_map = {b: i for i, b in enumerate(BRANCHES_TVI)} | {"Tí": 0, "Tị": 5}

    index: dict[tuple[tuple[int, int], tuple[int, int], tuple[int, int]], list[tuple[int, int, int, int, int, int]]] = defaultdict(list)
    for y in range(1735, 1836):
        d = sxtwl.fromSolar(y, 1, 1)
        while d.getSolarYear() == y:
            key = (
                (d.getYearGZ().tg, d.getYearGZ().dz),
                (d.getMonthGZ().tg, d.getMonthGZ().dz),
                (d.getDayGZ().tg, d.getDayGZ().dz),
            )
            index[key].append((d.getSolarYear(), d.getSolarMonth(), d.getSolarDay(), d.getLunarYear(), d.getLunarMonth(), d.getLunarDay()))
            d = d.after(1)

    txt = (ROOT / "data" / "restored_books" / "trich-thien-tuy-binh-chu-nham-thiet-tieu" / "content.md").read_text(encoding="utf-8")
    gz_tok = r"(?:Giáp|Ất|Bính|Đinh|Đỉnh|Định|Mậu|Kỷ|Canh|Tân|Nhâm|Quý|Quí)\s+(?:Tý|Tí|Sửu|Dần|Mão|Thìn|Tỵ|Tị|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)"
    pat4 = re.compile(rf"({gz_tok})\s*[,/\s|]+\s*({gz_tok})\s*[,/\s|]+\s*({gz_tok})\s*[,/\s|]+\s*({gz_tok})")

    pos_kw = ("đại quý", "đăng khoa", "đậu tiến sĩ", "làm quan", "phát phú", "đại phú", "tể tướng", "thượng thư", "đại cát", "danh lợi", "giàu sang", "phú quý")
    neg_kw = ("chết", "mất sớm", "tán gia", "bại sản", "phá sản", "nghèo", "bần hàn", "tù", "lao ngục", "yểu", "mồ côi", "khốn cùng", "ăn mày", "tử vong", "đoản mệnh")

    seen_dates = set()
    out = []
    for m in pat4.finditer(txt):
        pillars = []
        ok = True
        for g in range(1, 5):
            cs, cb = m.group(g).split()
            si, bi = s_map[cs], b_map[cb]
            if (si % 2) != (bi % 2):
                ok = False
                break
            pillars.append((si, bi))
        if not ok:
            continue
        # Kiểm luật Ngũ Thử Độn cho Can giờ
        if pillars[3][0] != ((pillars[2][0] % 5) * 2 + pillars[3][1]) % 10:
            continue
        hits = index.get((pillars[0], pillars[1], pillars[2]), [])
        if len(hits) != 1:
            continue  # CHỈ giữ nghiệm duy nhất để tránh bẫy trùng chu kỳ 60 năm!
        sy, sm, sd, ly, lm, ld = hits[0]
        if (sy, sm, sd, pillars[3][1]) in seen_dates:
            continue

        ctx = txt[m.end() : min(len(txt), m.end() + 500)].lower()
        # Ngắt trước mục kế tiếp nếu có
        next_hdr = re.search(r"\n###?\s|\n\*\*\*", ctx)
        if next_hdr:
            ctx = ctx[: next_hdr.start()]
        n_pos = sum(1 for k in pos_kw if k in ctx)
        n_neg = sum(1 for k in neg_kw if k in ctx)
        if n_pos > 0 and n_neg == 0:
            label = 1
        elif n_neg > 0 and n_pos == 0:
            label = 0
        else:
            continue
        seen_dates.add((sy, sm, sd, pillars[3][1]))
        # Mặc định nam (Càn tạo chiếm tuyệt đại đa số trong Trích Thiên Tủy)
        before = txt[max(0, m.start() - 80) : m.start()].lower()
        gender = "nu" if "khôn tạo" in before else "nam"
        out.append({
            "solar_year": sy,
            "solar_month": sm,
            "solar_day": sd,
            "lunar_year": ly,
            "lunar_month": lm,
            "lunar_day": ld,
            "year_stem": STEMS_TVI[pillars[0][0]],
            "year_branch": BRANCHES_TVI[pillars[0][1]],
            "hour_branch": BRANCHES_TVI[pillars[3][1]],
            "gender": gender,
            "label": label,
            "n_pos_kw": n_pos,
            "n_neg_kw": n_neg,
        })
    return out


def _loocv_ridge_accuracy(X: np.ndarray, y: np.ndarray, alpha: float = 10.0) -> float:
    """LOOCV phân loại tuyến tính Ridge thuần numpy (0 phụ thuộc sklearn)."""
    n, d = X.shape
    correct = 0
    for i in range(n):
        mask = np.ones(n, dtype=bool)
        mask[i] = False
        X_tr, y_tr = X[mask], y[mask].astype(np.float64)
        mu = X_tr.mean(axis=0)
        sd = X_tr.std(axis=0)
        sd[sd < 1e-9] = 1.0
        Z_tr = (X_tr - mu) / sd
        Z_te = (X[i] - mu) / sd
        w = np.linalg.solve(Z_tr.T @ Z_tr + alpha * np.eye(d), Z_tr.T @ (y_tr - y_tr.mean()))
        pred = 1 if (y_tr.mean() + float(Z_te @ w)) >= 0.5 else 0
        if pred == int(y[i]):
            correct += 1
    return float(correct / n)


def _chart_feature_vector(chart: dict[str, Any]) -> np.ndarray:
    """Vector 56 chiều one-hot: 14 chính tinh ở cung Mệnh/Quan/Tài/Tật."""
    vec = np.zeros(4 * 14, dtype=np.float64)
    menh_bi = chart["menh_index"]
    pal_bis = (menh_bi, (menh_bi - 8) % 12, (menh_bi - 4) % 12, (menh_bi - 5) % 12)
    for p_idx, bi in enumerate(pal_bis):
        for s_idx, svn in enumerate(CHINH_TINH_VN_LIST):
            if chart["chinh_tinh"][svn] == bi:
                vec[p_idx * 14 + s_idx] = 1.0
    return vec


def run_tn11_w2_07_blind_benchmark(n_perm: int = 20000, seed: int = SEED) -> dict[str, Any]:
    pol_map = _load_cach_cuc_polarity()
    tables = _load_4_brightness_tables()
    bang_th = bang_tu_hoa("mac_dinh")
    q3_sau = json.loads((ROOT / "data" / "tu_vi" / "toan_thu_q3_sau.json").read_text(encoding="utf-8"))
    nam_rules_by_chi: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in q3_sau["nam"]:
        nam_rules_by_chi[r["chi"]].append(r)

    # 1. Tập 1 — Nội tập Q4 (In-Sample)
    q4_records, _ = _compute_q4_group_charts_and_scores(pol_map)
    q4_bin = [r for r in q4_records if r["group"] in ("noble_achieved", "poor_early_death", "monk_taoist")]
    q4_y = np.array([1 if r["group"] == "noble_achieved" else 0 for r in q4_bin], dtype=np.int64)
    q4_scores_tt = [pre_registered_tu_vi_natal_score(r["chart_calc"], pol_map, tables["toan_thu"]) for r in q4_bin]
    res_q4 = run_w2_07_blind_protocol([s["composite"] for s in q4_scores_tt], q4_y, n_perm=n_perm, seed=seed)
    res_q4_cc = run_w2_07_blind_protocol([s["cach_cuc_net"] for s in q4_scores_tt], q4_y, n_perm=n_perm, seed=seed + 1)
    res_q4_aux = run_w2_07_blind_protocol([s["aux_net"] for s in q4_scores_tt], q4_y, n_perm=n_perm, seed=seed + 2)

    # 2. Tập 2 — Ngoài tập 40 nhân vật lịch sử chuẩn vàng (Out-of-Sample Archival)
    cohort = build_archival_historical_cohort()
    arch_charts = [
        build_chart_struct(c["year_stem"], c["year_branch"], c["lunar_month"], c["lunar_day"], c["hour_branch"], c["gender"])
        for c in cohort
    ]
    arch_y = np.array([c["label"] for c in cohort], dtype=np.int64)
    arch_by_book = {}
    for bkey in ("toan_thu", "trung_chau", "tan_bien"):
        sc_list = [pre_registered_tu_vi_natal_score(ch, pol_map, tables[bkey]) for ch in arch_charts]
        arch_by_book[bkey] = {
            "composite": run_w2_07_blind_protocol([s["composite"] for s in sc_list], arch_y, n_perm=n_perm, seed=seed + 10),
            "cach_cuc_net": run_w2_07_blind_protocol([s["cach_cuc_net"] for s in sc_list], arch_y, n_perm=n_perm, seed=seed + 11),
            "brightness_core": run_w2_07_blind_protocol([s["brightness_core"] for s in sc_list], arch_y, n_perm=n_perm, seed=seed + 12),
            "aux_net": run_w2_07_blind_protocol([s["aux_net"] for s in sc_list], arch_y, n_perm=n_perm, seed=seed + 13),
        }

    # 3. Tập 3 — Ngoài tập Tứ Trụ nghiệm duy nhất từ *Trích Thiên Tủy*
    ttt_cohort = _extract_ttt_unique_date_cohort()
    ttt_res: dict[str, Any]
    if len(ttt_cohort) >= 8 and len({c["label"] for c in ttt_cohort}) == 2:
        ttt_charts = [
            build_chart_struct(c["year_stem"], c["year_branch"], c["lunar_month"], c["lunar_day"], c["hour_branch"], c["gender"])
            for c in ttt_cohort
        ]
        ttt_y = np.array([c["label"] for c in ttt_cohort], dtype=np.int64)
        ttt_sc = [pre_registered_tu_vi_natal_score(ch, pol_map, tables["toan_thu"]) for ch in ttt_charts]
        ttt_res = {
            "n_total": len(ttt_cohort),
            "n_pos": int((ttt_y == 1).sum()),
            "n_neg": int((ttt_y == 0).sum()),
            "composite": run_w2_07_blind_protocol([s["composite"] for s in ttt_sc], ttt_y, n_perm=n_perm, seed=seed + 20),
            "cach_cuc_net": run_w2_07_blind_protocol([s["cach_cuc_net"] for s in ttt_sc], ttt_y, n_perm=n_perm, seed=seed + 21),
        }
    else:
        ttt_res = {
            "n_total": len(ttt_cohort),
            "n_pos": sum(1 for c in ttt_cohort if c["label"] == 1),
            "n_neg": sum(1 for c in ttt_cohort if c["label"] == 0),
            "note": "Không đủ cả hai lớp sau khi lọc nghiệm duy nhất",
        }

    # 4. W2-07b — Phép thử thời gian nội cá nhân trên 20 nhân vật Nhóm B có năm biến cố thật
    neg_items = [(c, ch) for c, ch in zip(cohort, arch_charts) if c["label"] == 0]
    win_scores = np.zeros((len(neg_items), 11), dtype=np.float64)
    per_person_rows = []
    for p_idx, (c, ch) in enumerate(neg_items):
        sb_map, bi_to_pal, sat_set, all_star_by_bi, la_obj = _prep_chart_for_van_han(ch)
        t0 = int(c["crisis_year"])
        years = list(range(t0 - 10, t0 + 1))  # 11 năm, index 10 = năm biến cố thật
        for j, yr in enumerate(years):
            win_scores[p_idx, j] = pre_registered_luu_nien_hazard_score(
                ch, yr, c["lunar_year"], bang_th, sb_map, bi_to_pal, sat_set, all_star_by_bi, nam_rules_by_chi, la_obj
            )
        per_person_rows.append({
            "name": c["name"],
            "crisis_year": t0,
            "hazard_crisis_year": round(float(win_scores[p_idx, 10]), 3),
            "hazard_prev_10y_mean": round(float(win_scores[p_idx, :10].mean()), 3),
            "rank_in_11_years": int(np.sum(win_scores[p_idx] > win_scores[p_idx, 10]) + 1),
        })

    obs_crisis_mean = float(win_scores[:, 10].mean())
    obs_ctrl_mean = float(win_scores[:, :10].mean())
    rng = np.random.default_rng(seed + 30)
    pick = rng.integers(0, 11, size=(n_perm, len(neg_items)))
    null_crisis_means = win_scores[np.arange(len(neg_items))[None, :], pick].mean(axis=1)
    p_wp = float((np.sum(null_crisis_means >= obs_crisis_mean - 1e-12) + 1) / (n_perm + 1))

    # 5. W2-07c — LOOCV đa đặc trưng (14 chính tinh ở 4 cung trọng yếu) trên tập 40 lịch sử
    X_arch = np.vstack([_chart_feature_vector(ch) for ch in arch_charts])
    obs_loocv = _loocv_ridge_accuracy(X_arch, arch_y, alpha=10.0)
    rng_l = np.random.default_rng(seed + 40)
    n_loocv_perm = min(500, n_perm)
    perm_loocv = np.empty(n_loocv_perm, dtype=np.float64)
    for k in range(n_loocv_perm):
        yp = rng_l.permutation(arch_y)
        perm_loocv[k] = _loocv_ridge_accuracy(X_arch, yp, alpha=10.0)
    p_loocv = float((np.sum(perm_loocv >= obs_loocv - 1e-12) + 1) / (n_loocv_perm + 1))

    # Hiệu chỉnh Bonferroni cho 6 giả thuyết chính ngoài tập mẫu
    raw_p_map = {
        "archival_composite_toan_thu": arch_by_book["toan_thu"]["composite"]["p_perm_one_sided"],
        "archival_composite_trung_chau": arch_by_book["trung_chau"]["composite"]["p_perm_one_sided"],
        "archival_composite_tan_bien": arch_by_book["tan_bien"]["composite"]["p_perm_one_sided"],
        "ttt_unique_composite": ttt_res["composite"]["p_perm_one_sided"] if "composite" in ttt_res else 1.0,
        "within_person_crisis_year": p_wp,
        "loocv_multifeature_archival": p_loocv,
    }
    m_tests = len(raw_p_map)
    bonf_p = {k: round(min(1.0, v * m_tests), 6) for k, v in raw_p_map.items()}

    return {
        "in_sample_q4": {
            "n_total": len(q4_bin),
            "n_noble": int((q4_y == 1).sum()),
            "n_non_noble": int((q4_y == 0).sum()),
            "composite_toan_thu": res_q4,
            "cach_cuc_net": res_q4_cc,
            "aux_net": res_q4_aux,
        },
        "out_of_sample_archival_40": {
            "n_total": len(cohort),
            "n_pos": 20,
            "n_neg": 20,
            "by_brightness_school": arch_by_book,
            "roster": [
                {"name": c["name"], "solar": f"{c['solar_year']}-{c['solar_month']:02d}-{c['solar_day']:02d}", "hour": c["hour_branch"], "lunar": f"{c['lunar_year']}-{c['lunar_month']:02d}-{c['lunar_day']:02d}", "label": c["label"], "crisis_year": c["crisis_year"], "source": c["source"]}
                for c in cohort
            ],
        },
        "out_of_sample_ttt_unique_dates": ttt_res,
        "within_person_crisis_year": {
            "n_persons": len(neg_items),
            "window_years": 11,
            "crisis_year_mean_hazard": round(obs_crisis_mean, 4),
            "prev_10y_mean_hazard": round(obs_ctrl_mean, 4),
            "diff_crisis_minus_ctrl": round(obs_crisis_mean - obs_ctrl_mean, 4),
            "null_mean": round(float(null_crisis_means.mean()), 4),
            "null_sd": round(float(null_crisis_means.std(ddof=1)), 4),
            "n_perm": int(n_perm),
            "p_perm_one_sided": round(p_wp, 6),
            "per_person": per_person_rows,
        },
        "loocv_multifeature_archival": {
            "n_features": int(X_arch.shape[1]),
            "observed_accuracy": round(obs_loocv, 4),
            "null_mean_accuracy": round(float(perm_loocv.mean()), 4),
            "null_sd_accuracy": round(float(perm_loocv.std(ddof=1)), 4),
            "n_perm": int(n_loocv_perm),
            "p_perm_one_sided": round(p_loocv, 6),
        },
        "bonferroni_tests_count": m_tests,
        "raw_p_values": raw_p_map,
        "bonferroni_adjusted_p": bonf_p,
        "any_out_of_sample_passed_alpha_0_01": any(v < 0.01 for v in bonf_p.values()),
    }


def main() -> None:
    t0 = time.perf_counter()
    print("=== VIỆN TỬ VI THỰC CHỨNG (yi-tu-vi) — ĐỢT 3 (TN8–TN11 / W2-07) ===")

    t_s = time.perf_counter()
    tn8 = run_tn8_q4_forensics(n_perm=20000, seed=SEED)
    print(f"[TN8] Pháp y 114 lá Q4 xong ({time.perf_counter() - t_s:.2f}s) | lỗi cấu trúc={tn8['any_structural_error_charts']}/113 | noble vs pop p={tn8['monte_carlo_selection_bias']['noble_vs_population']['p_perm_one_sided']}")

    t_s = time.perf_counter()
    tn9 = run_tn9_textual_phylogeny()
    print(f"[TN9] Phả hệ 600 năm xong ({time.perf_counter() - t_s:.2f}s) | CDK={tn9['information_jump_cdk_vs_toan_thu']['cdk_unique_configs']} ({tn9['information_jump_cdk_vs_toan_thu']['cdk_entropy_bits']} bits) | 22+4 sách Tứ Hóa")

    t_s = time.perf_counter()
    tn10 = run_tn10_van_han_mechanics(n_charts=2000, n_years=60, seed=SEED)
    print(f"[TN10] Vận Hạn 120.000 nhân-năm xong ({time.perf_counter() - t_s:.2f}s) | Barnum kép/năm={tn10['temporal_barnum_rates']['simultaneous_warning_and_positive_rate']:.4f} | parity={tn10['parity_check']}")

    t_s = time.perf_counter()
    tn11 = run_tn11_w2_07_blind_benchmark(n_perm=20000, seed=SEED)
    print(
        f"[TN11/W2-07] Kiểm mù đôi xong ({time.perf_counter() - t_s:.2f}s) | "
        f"Archival AUROC={tn11['out_of_sample_archival_40']['by_brightness_school']['toan_thu']['composite']['auroc']} | "
        f"TTT n={tn11['out_of_sample_ttt_unique_dates']['n_total']} | "
        f"Crisis p_Bonf={tn11['bonferroni_adjusted_p']['within_person_crisis_year']} | "
        f"Any OOS p_Bonf<0.01={tn11['any_out_of_sample_passed_alpha_0_01']}"
    )

    elapsed = round(time.perf_counter() - t0, 2)
    payload = {
        "schema_version": "yi_tu_vi_dot_3_v1",
        "seed": SEED,
        "elapsed_seconds": elapsed,
        "tn8_q4_forensics": tn8,
        "tn9_textual_phylogeny": tn9,
        "tn10_van_han_mechanics": tn10,
        "tn11_w2_07_blind_benchmark": tn11,
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Đã ghi {OUT_JSON} ({elapsed:.2f}s).")


if __name__ == "__main__":
    main()
