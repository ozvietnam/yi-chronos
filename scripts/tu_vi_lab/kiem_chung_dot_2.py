#!/usr/bin/env python3
"""Phòng thí nghiệm Tử Vi Thực Chứng — Đợt 2 (`yi-tu-vi`).

Bốn thí nghiệm chuyên sâu nối tiếp Đợt 1:
  - TN4: Công thức đóng Nạp Âm Ngũ Hành Cục + Lý thuyết Thông tin Shannon 5 tầng sao
         + Thông tin Tương hỗ (Mutual Information) giữa 12 cung trên 518.400 khe sinh.
  - TN5: Thiên văn vật lý NASA JPL (`de440s.bsp`, 55.152 ngày 1900–2050) + kiểm định
         10.000 hoán vị khối tháng âm + 3 cú sốc lịch pháp (VN UTC+7 vs Trung Quốc
         sxtwl UTC+8, lưới lịch sử thật vs 518.400, giờ đồng hồ vs giờ Mặt Trời thật
         kèm đổi giờ pháp định 1943–1975).
  - TN6: Không gian con SVD hạng 2 của 12 sao độ sáng (3 sách), LOOCV & LOPO-CV
         (±3 vuông góc), kiểm định Fisher biên tập Tân Biên (W2-02), và 2 phép thử
         đại số cuối cùng cho Tứ Hóa (Thập Thần Ngũ hành & bước nhảy trên chuỗi 11 sao).
  - TN7: Giải phẫu 101 dị bản Toàn Thư (W2-03), độ lệch công thức an sao Q4/đa phái
         (W2-04), độ đặc hiệu ngữ nghĩa TF-IDF xuyên 3 sách vs hiệu ứng Barnum (W2-05),
         tỷ lệ phủ mâu thuẫn cát–hung đồng thời và phép thử sụp đổ khi lệch giờ/lịch.

Ranh giới an toàn:
  - Chỉ đọc `data/yi_wiki/wiki.sqlite3` ở chế độ `?mode=ro`.
  - Nạp `data/ephemeris/de440s.bsp` hoàn toàn ngoại tuyến bằng `skyfield.api.Loader`.
  - Không dùng `scikit-learn`; thuần `numpy` và `scipy`.
  - Không sửa tệp ngoài `docs/nghien-cuu-tu-vi/`, `scripts/tu_vi_lab/`, `tests/tu_vi_lab/`.
  - Không lưu ngày sinh cá nhân / bí mật / địa chỉ mạng nội bộ.

Chạy:
  # Chạy từ thư mục gốc kho:
  \
    PYTHONPATH=. .venv/bin/python3 scripts/tu_vi_lab/kiem_chung_dot_2.py
"""
from __future__ import annotations

import json
import math
import os
import re
import sqlite3
import sys
import time
import unicodedata
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
import sxtwl
from scipy.stats import chi2, fisher_exact
from skyfield.api import Loader

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core import doi_gio, lunar_calendar, true_solar_time  # noqa: E402
from engine.tu_vi import an_sao, cach_cuc_sach, dang_son_verify, sao_q3  # noqa: E402
from engine.tu_vi.from_birth import hour_branch_from_hour, thang_an_sao  # noqa: E402
from engine.tu_vi.la_so_input_builder import (  # noqa: E402
    IDX_TO_CHI,
    PHU_SAT_VI_TO_CANON,
    STAR_VI_TO_CANON,
    TU_HOA_TO_CANON,
    build_la_so_input,
)
from engine.tu_vi.tu_hoa_phai import PHAI, THU_TU_HOA, bang_tu_hoa  # noqa: E402
from scripts.tu_vi_lab import kiem_chung_dot_1 as lab1  # noqa: E402

SEED = 20261229
N_PERM_ASTRO = 10_000
N_PERM_SVD = 20_000
N_PERM_TU_HOA = 20_000
N_PERM_SEMANTIC = 10_000
N_JACCARD_PAIRS = 20_000
N_PERTURB_SAMPLES = 4_000
ALPHA_RAW = 0.01

OUT_JSON = ROOT / "docs/nghien-cuu-tu-vi/so-lieu-dot-2.json"
CHI_LIST = list(an_sao.BRANCHES_TVI)
CAN_LIST = list(an_sao.STEMS_TVI)
CAN_HANH = dict(lab1.CAN_HANH)
CHI_HANH = dict(lab1.CHI_HANH)
CHINH_14 = list(lab1.CHINH_14)
NON_LUM_12 = [s for s in CHINH_14 if s not in ("Thái Dương", "Thái Âm")]
NON_LUM_IDX = [CHINH_14.index(s) for s in NON_LUM_12]
STAR_CANON_TO_VI = {v: k for k, v in STAR_VI_TO_CANON.items()}
LOC_QUYEN_WALK = list(dang_son_verify.LOC_QUYEN_WALK)
CUC_ORDER = (4, 2, 6, 5, 3)  # k=0->Kim(4), 1->Thủy(2), 2->Hỏa(6), 3->Thổ(5), 4->Mộc(3)

VN_STOPWORDS = {
    "la", "va", "cua", "co", "khong", "thi", "o", "tai", "nguoi", "nay", "cho",
    "den", "tu", "voi", "nhung", "cac", "mot", "nhieu", "it", "rat", "hay", "hoac",
    "ma", "vi", "khi", "neu", "trong", "ngoai", "sau", "truoc", "nhu", "da", "se",
    "duoc", "bi", "nen", "cung", "sao", "cung", "menh", "doi", "de", "lam", "di",
    "ra", "vao", "len", "xuong", "ve", "bang", "theo", "noi", "chu", "tinh", "so",
    "the", "su", "viec", "can", "phai", "khac", "gap", "hoi", "chieu", "dong",
    "thu", "ban", "than", "gia", "tren", "duoi", "giua", "moi", "tung", "hon",
    "kem", "hon", "nhat", "nhung", "lai", "chi", "con", "da", "chua", "khac",
    "nang", "nhe", "tot", "xau", "binh", "qua", "day", "do", "ay", "kia", "nay",
    "ta", "minh", "ho", "chung", "cai", "dieu", "chuyen", "cach", "loai", "nam",
    "thang", "ngay", "gio", "cuc", "phu", "sat", "hoa",
    # thêm bản có dấu để lọc thẳng sau tách từ giữ dấu tiếng Việt
    "là", "và", "của", "có", "không", "thì", "ở", "tại", "người", "này", "cho",
    "đến", "từ", "với", "những", "các", "một", "nhiều", "ít", "rất", "hay", "hoặc",
    "mà", "vì", "khi", "nếu", "trong", "ngoài", "sau", "trước", "như", "đã", "sẽ",
    "được", "bị", "nên", "cùng", "cung", "mệnh", "đời", "để", "làm", "đi",
    "vào", "lên", "xuống", "về", "bằng", "theo", "nói", "chủ", "tính", "số",
    "thể", "sự", "việc", "cần", "phải", "khác", "gặp", "hội", "chiếu", "đồng",
    "bản", "thân", "trên", "dưới", "giữa", "mỗi", "từng", "hơn", "kém", "nhất",
    "lại", "chỉ", "còn", "chưa", "nặng", "nhẹ", "bình", "quá", "đây", "đó", "ấy",
    "mình", "họ", "chúng", "cái", "điều", "chuyện", "cách", "loại", "năm",
    "tháng", "ngày", "giờ", "cục", "phụ", "sát", "hóa", "thường", "đều", "nếu",
    "nhưng", "lẫn", "càng", "cứ", "thật", "rồi", "cũng", "vậy", "đến", "nơi",
}


# ─── Hàm cốt lõi dùng chung & kiểm thử đơn vị ────────────────────────────────

def cuc_closed_form(year_stem_idx: int, menh_branch_idx: int) -> int:
    """Công thức mô-đun đóng cho Ngũ Hành Cục Nạp Âm (không cần bảng tra 30 ô).

    Tham số:
      - `year_stem_idx`: 0=Giáp, 1=Ất, ..., 9=Quý
      - `menh_branch_idx`: 0=Tý, 1=Sửu, ..., 11=Hợi
    Trả về: 2 (Thủy), 3 (Mộc), 4 (Kim), 5 (Thổ), 6 (Hỏa).
    """
    if not (0 <= year_stem_idx <= 9):
        raise ValueError(f"year_stem_idx phải thuộc 0..9, nhận {year_stem_idx}")
    if not (0 <= menh_branch_idx <= 11):
        raise ValueError(f"menh_branch_idx phải thuộc 0..11, nhận {menh_branch_idx}")
    y = year_stem_idx % 5
    dan_can = (2 * y + 2) % 10
    pal_can = (dan_can + (menh_branch_idx - 2) % 12) % 10
    k = ((pal_can // 2) + ((menh_branch_idx // 2) % 3)) % 5
    return CUC_ORDER[k]


def _entropy_stats(counter: Counter, total: int) -> dict[str, Any]:
    n_dist = len(counter)
    probs = [v / total for v in counter.values()]
    h_bits = -sum(p * math.log2(p) for p in probs if p > 0.0)
    h_max = math.log2(total)
    sizes = list(counter.values())
    return {
        "n_distinct_states": n_dist,
        "compression_ratio": round(total / n_dist, 4),
        "collision_rate": round(1.0 - n_dist / total, 6),
        "entropy_bits": round(h_bits, 5),
        "max_possible_bits": round(h_max, 5),
        "efficiency_pct": round(h_bits / h_max * 100.0, 2),
        "min_bucket_size": int(min(sizes)),
        "max_bucket_size": int(max(sizes)),
    }


def _strip_accents(s: str) -> str:
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode("ascii").replace("đ", "d").replace("Đ", "D")


def _tokenize_vi(text: str) -> list[str]:
    if not text:
        return []
    tokens = re.findall(r"[a-zA-ZàáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđĐ]{2,}", text.lower())
    return [t for t in tokens if t not in VN_STOPWORDS]


def build_tfidf_l2(docs: list[str], vocab: dict[str, int] | None = None, idf: np.ndarray | None = None) -> tuple[np.ndarray, dict[str, int]]:
    """Dựng ma trận TF-IDF chuẩn hóa L2 thuần NumPy (không cần scikit-learn)."""
    toks_per_doc = [_tokenize_vi(d) for d in docs]
    if vocab is None:
        freq: Counter = Counter()
        df: Counter = Counter()
        for toks in toks_per_doc:
            freq.update(toks)
            df.update(set(toks))
        kept = sorted(w for w, c in df.items() if c >= 1)
        vocab = {w: i for i, w in enumerate(kept)}
        n_docs = len(docs)
        idf_arr = np.array([math.log((1.0 + n_docs) / (1.0 + df[w])) + 1.0 for w in kept], dtype=float)
    else:
        assert idf is not None
        idf_arr = idf

    mat = np.zeros((len(docs), len(vocab)), dtype=float)
    for di, toks in enumerate(toks_per_doc):
        if not toks:
            continue
        cnt = Counter(t for t in toks if t in vocab)
        for t, c in cnt.items():
            mat[di, vocab[t]] = (1.0 + math.log(c)) * idf_arr[vocab[t]]
    norms = np.linalg.norm(mat, axis=1, keepdims=True)
    norms = np.where(norms > 0.0, norms, 1.0)
    mat = mat / norms
    return mat, vocab


def _compute_idf(docs: list[str], min_df: int = 2) -> tuple[dict[str, int], np.ndarray]:
    df: Counter = Counter()
    for d in docs:
        df.update(set(_tokenize_vi(d)))
    kept = sorted(w for w, c in df.items() if c >= min_df)
    vocab = {w: i for i, w in enumerate(kept)}
    n_docs = len(docs)
    idf = np.array([math.log((1.0 + n_docs) / (1.0 + df[w])) + 1.0 for w in kept], dtype=float)
    return vocab, idf


_POLARITY_PAIRS = [
    ("吉", "凶"), ("福", "祸"), ("无", "有"), ("轻", "重"), ("为", "不"),
    ("免", "恶"), ("听", "欺"), ("善", "恶"), ("美", "破"), ("得", "失"),
    ("清", "浊"), ("贵", "贱"), ("吉", "灾"), ("福", "灾"), ("禄", "破"),
]
_DOMAIN_TOKENS = {
    "紫", "微", "机", "日", "阳", "武", "同", "贞", "廉", "府", "月", "阴", "贪",
    "巨", "相", "梁", "杀", "破", "昌", "曲", "辅", "弼", "魁", "钺", "禄", "存",
    "羊", "陀", "火", "铃", "空", "劫", "忌", "权", "科", "马", "形", "桃",
    "甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸",
    "子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥",
    "金", "木", "水", "火", "土", "阴", "荫", "陷", "限", "帝", "命", "官", "宫",
    "夫", "无", "动", "全", "开", "天", "于", "干",
}


def classify_di_ban_entry(entry: dict[str, str]) -> str:
    """Phân loại 1 dị bản chữ Hán vào 3 nhóm không chồng lấn.

    Thứ tự ưu tiên:
      1. `dao_cuc_cat_hung`: đảo cực tính cát↔hung, phúc↔họa, hữu↔vô, phủ định.
      2. `nham_sao_can_chi_hanh`: nhầm tên sao, can, chi, ngũ hành, địa vị công thức.
      3. `khac_cu_phap_tu_vung`: khác biệt chữ đệm, ngắt câu, từ đồng nghĩa.
    """
    a = str(entry.get("ban_dang_dich", ""))
    b = str(entry.get("ban_in_khac", ""))
    # Bắt các cặp đảo nghĩa trực tiếp
    for x, y in _POLARITY_PAIRS:
        if (x in a and y in b and x not in b and y not in a) or (y in a and x in b and y not in b and x not in a):
            # Loại trừ trường hợp "无机/天机" (nhầm chữ 无 thay vì 天 trước 机) và "天命/天机"
            if (a, b) in {("无机", "天机"), ("无君", "夫君")}:
                break
            return "dao_cuc_cat_hung"
    # Những ca đặc biệt đảo cực tính rõ rệt từ bản đối chiếu
    special_polarity = {
        ("福非轻", "祸非轻"), ("无妄福", "无妄祸"), ("有吉福轻…加杀少者,未等论", "有吉祸轻…加杀多者,夭寿论"),
        ("无祸危", "有祸危"), ("祸必多", "福必多"), ("福德其福稍轻", "福德其祸稍轻"),
        ("作祸无深", "作祸忧深"), ("诸吉合照", "诸凶合照"), ("听人", "欺人"),
        ("若为官灾", "若不官灾"), ("若有相救,可免多死亡", "若有吉众相救,恶多死亡"),
        ("性重", "性恶"),
    }
    if (a, b) in special_polarity:
        return "dao_cuc_cat_hung"

    # Nhầm sao / thiên can / địa chi / ngũ hành / ký tự công thức
    special_token = {
        ("廉贞水", "廉贞火"), ("贪狼火", "贪狼木"), ("武曲之全", "武曲之金"),
        ("天府、天梁", "天府天相"), ("廉贞属木", "廉贞属火"), ("同水曜", "同火曜"),
        ("化气为阴", "化气为荫"), ("庚癸生人", "甲癸生人"), ("六甲六戌", "六甲六庚"),
        ("地动", "地劫"), ("甲子辰", "申子辰"), ("戌□", "戊己"), ("丙戌人", "丙戊生人"),
        ("天命", "天机"), ("无机", "天机"), ("乙丙戌辛", "乙丙戊辛"),
        ("太阳陷地", "太阴陷地"), ("开梁巨", "天梁巨"), ("贪身陷", "贪贞陷"),
        ("廉军", "廉贞"), ("天伤", "夭伤"), ("天绝", "夭绝"), ("廉来凑", "兼来凑"),
        ("巨、忌", "巨机"), ("子巳亥酉宫", "于巳亥酉宫"), ("四墓官,吉星", "四墓宫加吉星"),
        ("陷宫逢", "限宫逢"), ("眼有高低", "限有高低"), ("劫宜主刀兵", "劫空主刀兵"),
        ("丙戊庚寅甲生人", "丙戊庚寅申人"), ("丙戌寅申", "丙戊寅"), ("廉巨火羊陀", "廉贞火羊陀"),
        ("壬丙生人", "壬丙戊生人"), ("乙辛生人", "乙辛己丙生人"), ("喜壬乙生人", "喜壬乙丙生人"),
        ("甲格断", "中格断"), ("六宫禄", "六官禄"), ("化忌自疾", "化忌目疾"),
        ("同羊宫", "擎羊逢"), ("三杀会", "三方会"), ("羊、陀、铃、忌", "羊陀火铃忌"),
        ("羊、陀、火、忌", "羊陀火铃化忌"),
    }
    if (a, b) in special_token:
        return "nham_sao_can_chi_hanh"
    # Kiểm tra chênh lệch ký tự thuộc tập sao/can/chi/hành
    diff_chars = (set(a) ^ set(b)) & _DOMAIN_TOKENS
    if len(diff_chars) >= 1 and ("生人" in a or "生人" in b or "宫" in a or "宫" in b):
        return "nham_sao_can_chi_hanh"
    return "khac_cu_phap_tu_vung"


# ─── TN4: Đại số đóng Nạp Âm & Lý thuyết Thông tin 5 tầng ───────────────────

def experiment_4_closed_algebra_and_info_theory() -> dict[str, Any]:
    t0 = time.perf_counter()

    # 4a. Kiểm chứng công thức đóng Nạp Âm Cục trên 120 cặp (10 can × 12 chi Mệnh)
    mismatches = []
    for ys_i, ys in enumerate(CAN_LIST):
        for b_i, br in enumerate(CHI_LIST):
            got = cuc_closed_form(ys_i, b_i)
            ref = an_sao.cuc_so(ys, br)
            if got != ref:
                mismatches.append({"can": ys, "menh": br, "closed": got, "engine": ref})

    dan_eq_tuat = all(cuc_closed_form(ys_i, 2) == cuc_closed_form(ys_i, 10) for ys_i in range(10))
    mao_eq_hoi = all(cuc_closed_form(ys_i, 3) == cuc_closed_form(ys_i, 11) for ys_i in range(10))

    # Tiền tính bảng tra nhanh theo năm (60 năm) và (m, h) (144 cặp)
    tu_vi_tbl = {(c, d): lab1.tu_vi_closed_form(c, d) for c in (2, 3, 4, 5, 6) for d in range(1, 31)}
    cuc_tbl = {(ys_i, b_i): cuc_closed_form(ys_i, b_i) for ys_i in range(10) for b_i in range(12)}
    chinh_tbl = {tv: an_sao.place_14_chinh_tinh(tv) for tv in range(12)}

    year_pre = []
    for nam in range(60):
        ys_i, yb_i = nam % 10, nam % 12
        can, chi = CAN_LIST[ys_i], CHI_LIST[yb_i]
        lt = an_sao.loc_ton(can)
        kd, dl = (lt + 1) % 12, (lt - 1) % 12
        kv = an_sao.thien_khoi_viet(can)
        tr = sao_q3.triet(can)
        tn = sao_q3.tuan(can, chi)
        th_map = an_sao.TU_HOA_TABLE[can]
        tu_hoa_stars = (th_map["Lộc"], th_map["Quyền"], th_map["Khoa"], th_map["Kỵ"])
        hl_base = an_sao.hoa_linh_tinh(chi, 1)
        year_pre.append((ys_i, yb_i, lt, kd, dl, kv[0], kv[1], tr, tn, tu_hoa_stars, hl_base[0], hl_base[1]))

    aux_pos_by_mh = {}
    for m in range(1, 13):
        tp, hb = (m + 3) % 12, (11 - m) % 12
        td_sao = m % 12
        for h in range(1, 13):
            menh = (2 + m - h) % 12
            than = (m + h) % 12
            vx = (10 - (h - 1)) % 12
            vk = (4 + (h - 1)) % 12
            dk = (11 - (h - 1)) % 12
            dkiep = (11 + (h - 1)) % 12
            aux_pos_by_mh[(m, h)] = (menh, than, tp, hb, vx, vk, dk, dkiep, td_sao)

    # Quét đủ 518.400 khe sinh
    t1_cnt, t2_cnt, t3_cnt, t4_cnt, t5_cnt = Counter(), Counter(), Counter(), Counter(), Counter()
    khuon_cnt = Counter()
    for m in range(1, 13):
        for h in range(1, 13):
            menh, than, tp, hb, vx, vk, dk, dkiep, td_sao = aux_pos_by_mh[(m, h)]
            h0 = h - 1
            for nam in range(60):
                ys_i, yb_i, lt, kd, dl, khoi, viet, tr, tn, th_stars, ht0, lt0 = year_pre[nam]
                cuc = cuc_tbl[(ys_i, menh)]
                ht, linh = (ht0 + h0) % 12, (lt0 + h0) % 12
                dq = (yb_i - (m - 1) + h0) % 12
                yang_yr = (ys_i % 2 == 0)
                for g in (0, 1):
                    dv_dir = 1 if (yang_yr == (g == 0)) else -1
                    for d in range(1, 31):
                        tv = tu_vi_tbl[(cuc, d)]
                        ct = chinh_tbl[tv]
                        # Vị trí 4 Hóa trên 12 cung
                        th_pos = []
                        for s_name in th_stars:
                            if s_name in ct:
                                th_pos.append(ct[s_name])
                            elif s_name == "Văn Xương":
                                th_pos.append(vx)
                            elif s_name == "Văn Khúc":
                                th_pos.append(vk)
                            elif s_name == "Tả Phù":
                                th_pos.append(tp)
                            elif s_name == "Hữu Bật":
                                th_pos.append(hb)
                            else:
                                raise ValueError(f"Sao Tứ Hóa lạ: {s_name}")
                        k1 = (menh, tv)
                        k2 = (menh, tv, than, cuc, dv_dir)
                        k3 = (
                            menh, tv, than, cuc, dv_dir,
                            tp, hb, vx, vk, khoi, viet,
                            lt, kd, dl, ht, linh, dk, dkiep,
                            th_pos[0], th_pos[1], th_pos[2], th_pos[3],
                        )
                        k4 = (
                            k3, yb_i, dv_dir, tn, tr, dq, td_sao,
                        )
                        d0 = d - 1
                        k5 = (
                            k4, (tp + d0) % 12, (hb - d0) % 12,
                            (vx + d0 - 1) % 12, (vk - d0 + 1) % 12,
                        )
                        t1_cnt[k1] += 1
                        t2_cnt[k2] += 1
                        t3_cnt[k3] += 1
                        t4_cnt[k4] += 1
                        t5_cnt[k5] += 1
                        khuon_cnt[k1] += 1

    total = 518_400
    assert sum(t1_cnt.values()) == total
    assert sum(t5_cnt.values()) == total

    tiers = [
        {"tier": "tier_1_chinh_tinh", "mo_ta": "Mệnh + 14 chính tinh (144 khuôn)", **_entropy_stats(t1_cnt, total)},
        {"tier": "tier_2_khung_van", "mo_ta": "Tầng 1 + Thân + Cục + Chiều Đại Vận", **_entropy_stats(t2_cnt, total)},
        {"tier": "tier_3_luc_cat_sat_tu_hoa", "mo_ta": "Tầng 2 + Lục Cát + Lục Sát + Lộc Tồn + vị trí cung Tứ Hóa", **_entropy_stats(t3_cnt, total)},
        {"tier": "tier_4_vong_tuan_triet", "mo_ta": "Tầng 3 + Vòng Thái Tuế/Bác Sĩ/Tuần/Triệt/Đẩu Quân/Thiên Diêu", **_entropy_stats(t4_cnt, total)},
        {"tier": "tier_5_full_ngay", "mo_ta": "Tầng 4 + Tam Thai/Bát Tọa/Ân Quang/Thiên Quý (sao phụ theo ngày)", **_entropy_stats(t5_cnt, total)},
    ]

    # 4b. Thông tin tương hỗ I(C_0; C_k) giữa cung Mệnh và 11 cung còn lại
    def _stars_at(tv_idx: int, branch_idx: int) -> tuple[str, ...]:
        return tuple(sorted(s for s, b in chinh_tbl[tv_idx].items() if b == branch_idx))

    joint_counts: list[Counter] = [Counter() for _ in range(12)]
    marg_c0 = Counter()
    marg_ck: list[Counter] = [Counter() for _ in range(12)]
    for (menh, tv), w in khuon_cnt.items():
        s0 = _stars_at(tv, menh)
        marg_c0[s0] += w
        for k in range(12):
            sk = _stars_at(tv, (menh - k) % 12)
            joint_counts[k][(s0, sk)] += w
            marg_ck[k][sk] += w

    def _H(cnt: Counter) -> float:
        return -sum((v / total) * math.log2(v / total) for v in cnt.values() if v > 0)

    h_menh = _H(marg_c0)
    mi_by_palace: dict[str, float] = {}
    h_by_palace: dict[str, float] = {}
    mi_pct_by_palace: dict[str, float] = {}
    for k, name in enumerate(an_sao.PALACE_NAMES):
        hk = _H(marg_ck[k])
        h_joint = _H(joint_counts[k])
        mi = max(0.0, h_menh + hk - h_joint)
        h_by_palace[name] = round(hk, 4)
        mi_by_palace[name] = round(mi, 4)
        mi_pct_by_palace[name] = round(mi / h_menh * 100.0, 2)

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "cuc_closed_form": {
            "formula": "y=ys%5; pal_can=(2y+2+(b-2)%12)%10; k=((pal_can//2)+((b//2)%3))%5; cuc=(4,2,6,5,3)[k]",
            "verified_pairs": 120,
            "mismatches": mismatches,
            "dan_eq_tuat_all_10": dan_eq_tuat,
            "mao_eq_hoi_all_10": mao_eq_hoi,
            "algebraic_reason": "Với q=b//2: Dần–Mão (q=1) cho k=(y+1+1)%5=(y+2)%5; Tuất–Hợi (q=5) cho k=(y+5+2)%5=(y+2)%5 — trùng khít mọi Can năm.",
        },
        "info_theory_5_tiers": tiers,
        "mutual_information_12_palaces": {
            "h_menh_bits": round(h_menh, 4),
            "n_distinct_menh_star_sets": len(marg_c0),
            "h_by_palace_bits": h_by_palace,
            "mi_with_menh_bits": mi_by_palace,
            "mi_pct_of_h_menh": mi_pct_by_palace,
        },
    }


# ─── TN5: Thiên văn JPL (`de440s.bsp`) & 3 Cú sốc Lịch pháp ─────────────────

def _circ_r2_fast(cos_th: np.ndarray, sin_th: np.ndarray, cos_l: np.ndarray, sin_l: np.ndarray) -> float:
    """Trung bình R² hồi quy tuyến tính [cos θ, sin θ] theo [1, cos λ, sin λ]."""
    X = np.column_stack([np.ones(len(cos_l)), cos_l, sin_l])
    # Giải bằng công thức hệ phương trình chuẩn 3x3 cho tốc độ tối đa
    XtX = X.T @ X
    XtX_inv = np.linalg.inv(XtX)
    total_r2 = 0.0
    for y in (cos_th, sin_th):
        yc = y - y.mean()
        sst = float(np.dot(yc, yc))
        if sst <= 0:
            continue
        beta = XtX_inv @ (X.T @ y)
        resid = y - X @ beta
        sse = float(np.dot(resid, resid))
        total_r2 += 1.0 - sse / sst
    return float(total_r2 * 0.5)


def experiment_5_astronomy_jpl_and_calendar_traps() -> dict[str, Any]:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED + 5)

    # 5a. Dựng lưới 55.152 ngày dương (1900-01-01 đến 2050-12-31)
    d0 = date(1900, 1, 1)
    d1 = date(2050, 12, 31)
    n_days = (d1 - d0).days + 1
    assert n_days == 55_152
    dates = [d0 + timedelta(days=i) for i in range(n_days)]
    ys_np = np.array([d.year for d in dates], dtype=np.int32)
    ms_np = np.array([d.month for d in dates], dtype=np.int32)
    ds_np = np.array([d.day for d in dates], dtype=np.int32)

    # Nạp NASA JPL de440s.bsp hoàn toàn ngoại tuyến
    load = Loader(str(ROOT / "data/ephemeris"))
    ts = load.timescale(builtin=True)
    eph = load("de440s.bsp")
    t_arr = ts.utc(ys_np, ms_np, ds_np, 5, 0)  # 05:00 UTC = 12:00 UTC+7
    earth = eph["earth"]
    bodies_map = {
        "Sun": "sun",
        "Moon": "moon",
        "Mercury": "mercury barycenter",
        "Venus": "venus barycenter",
        "Mars": "mars barycenter",
        "Jupiter": "jupiter barycenter",
        "Saturn": "saturn barycenter",
    }
    lons_deg: dict[str, np.ndarray] = {}
    for label, key in bodies_map.items():
        _, lon, _ = earth.at(t_arr).observe(eph[key]).apparent().ecliptic_latlon()
        lons_deg[label] = np.asarray(lon.degrees, dtype=float) % 360.0

    # 5b. Chuyển sang lịch âm TQ (sxtwl UTC+8) và VN (Hồ Ngọc Đức UTC+7)
    cn_y = np.empty(n_days, dtype=np.int32)
    cn_m = np.empty(n_days, dtype=np.int32)
    cn_d = np.empty(n_days, dtype=np.int32)
    cn_leap = np.zeros(n_days, dtype=bool)
    vn_y = np.empty(n_days, dtype=np.int32)
    vn_m = np.empty(n_days, dtype=np.int32)
    vn_d = np.empty(n_days, dtype=np.int32)
    vn_leap = np.zeros(n_days, dtype=bool)

    tet_diff_years = []
    for i, d_obj in enumerate(dates):
        s_day = sxtwl.fromSolar(d_obj.year, d_obj.month, d_obj.day)
        cy, cm, cd, cl = s_day.getLunarYear(), s_day.getLunarMonth(), s_day.getLunarDay(), bool(s_day.isLunarLeap())
        cn_y[i], cn_m[i], cn_d[i], cn_leap[i] = cy, cm, cd, cl

        vn = lunar_calendar.solar_to_lunar(d_obj.day, d_obj.month, d_obj.year, time_zone=7.0)
        vn_y[i], vn_m[i], vn_d[i], vn_leap[i] = vn.year, vn.month, vn.day, bool(vn.is_leap)
        if cd == 1 and cm == 1 and not cl:
            if not (vn.day == 1 and vn.month == 1 and not vn.is_leap):
                tet_diff_years.append({
                    "lunar_year": int(cy),
                    "cn_tet_solar": d_obj.isoformat(),
                    "vn_date_that_day": f"{vn.day:02d}/{vn.month:02d}/{vn.year}",
                })

    # Sai lệch ngày/tháng/nhuận/năm VN vs TQ
    diff_any = (vn_y != cn_y) | (vn_m != cn_m) | (vn_d != cn_d) | (vn_leap != cn_leap)
    diff_day_only = vn_d != cn_d
    diff_month_or_leap = (vn_m != cn_m) | (vn_leap != cn_leap)
    diff_year = vn_y != cn_y

    # Tỷ lệ nhảy khuôn (Mệnh, Tử Vi) trên 55.152 × 12 = 661.824 khe ngày-giờ
    tv_tbl = {(c, d): lab1.tu_vi_closed_form(c, d) for c in (2, 3, 4, 5, 6) for d in range(1, 31)}
    cuc_tbl = {(ys_i, b_i): cuc_closed_form(ys_i, b_i) for ys_i in range(10) for b_i in range(12)}
    khuon_vn_vs_cn_diff = 0
    hist_tv_12 = np.zeros(12, dtype=np.int64)
    hist_khuon_144 = np.zeros((12, 12), dtype=np.int64)
    tv_noon = np.empty(n_days, dtype=np.int32)
    menh_noon = np.empty(n_days, dtype=np.int32)

    for i in range(n_days):
        cm_an = thang_an_sao(int(cn_m[i]), int(cn_d[i]), bool(cn_leap[i]))
        vm_an = thang_an_sao(int(vn_m[i]), int(vn_d[i]), bool(vn_leap[i]))
        c_ys = (int(cn_y[i]) - 4) % 10
        v_ys = (int(vn_y[i]) - 4) % 10
        cd_i, vd_i = int(cn_d[i]), int(vn_d[i])
        same_params = (cm_an == vm_an and c_ys == v_ys and cd_i == vd_i)
        for h in range(1, 13):
            c_menh = (2 + cm_an - h) % 12
            c_cuc = cuc_tbl[(c_ys, c_menh)]
            c_tv = tv_tbl[(c_cuc, cd_i)]
            hist_tv_12[c_tv] += 1
            hist_khuon_144[c_menh, c_tv] += 1
            if h == 7:  # giờ Ngọ (12:00 UTC+7)
                tv_noon[i] = c_tv
                menh_noon[i] = c_menh
            if not same_params:
                v_menh = (2 + vm_an - h) % 12
                v_cuc = cuc_tbl[(v_ys, v_menh)]
                v_tv = tv_tbl[(v_cuc, vd_i)]
                if (v_menh, v_tv) != (c_menh, c_tv):
                    khuon_vn_vs_cn_diff += 1

    # 5c. Pha Mặt Trăng (syzygy) & chu kỳ Mộc Tinh / Thổ Tinh
    elong_deg = (lons_deg["Moon"] - lons_deg["Sun"]) % 360.0
    lunar_phase_expected = ((cn_d - 0.5) * (360.0 / 29.530589)) % 360.0
    phase_err = ((elong_deg - lunar_phase_expected + 180.0) % 360.0) - 180.0
    # Tương quan vòng giữa pha dự báo và góc ly giác thật
    r_cos = float(np.corrcoef(np.cos(np.deg2rad(lunar_phase_expected)), np.cos(np.deg2rad(elong_deg)))[0, 1])
    r_sin = float(np.corrcoef(np.sin(np.deg2rad(lunar_phase_expected)), np.sin(np.deg2rad(elong_deg)))[0, 1])

    # Chu kỳ quỹ đạo thực nghiệm từ hoàng kinh mở vòng
    days_vec = np.arange(n_days, dtype=float)
    jup_unw = np.rad2deg(np.unwrap(np.deg2rad(lons_deg["Jupiter"])))
    sat_unw = np.rad2deg(np.unwrap(np.deg2rad(lons_deg["Saturn"])))
    jup_deg_per_day = float(np.polyfit(days_vec, jup_unw, 1)[0])
    sat_deg_per_day = float(np.polyfit(days_vec, sat_unw, 1)[0])
    jup_period_yr = 360.0 / (jup_deg_per_day * 365.2425)
    sat_period_yr = 360.0 / (sat_deg_per_day * 365.2425)
    syn_deg_per_yr = (jup_deg_per_day - sat_deg_per_day) * 365.2425
    jup_sat_synodic_yr = 360.0 / syn_deg_per_yr
    # Tốc độ trôi pha giữa Mộc Tinh thật và Thái Tuế đều (30°/năm)
    drift_deg_per_yr = jup_deg_per_day * 365.2425 - 30.0  # > 0 nghĩa là Mộc Tinh đi nhanh hơn 1 cung/năm
    years_per_1_palace_drift = 30.0 / abs(drift_deg_per_yr)

    # 5d. Phép thử bác bỏ liên hệ thiên văn của Tử Vi(d, c) bằng 10.000 hoán vị khối tháng âm
    theta_tv = (2.0 * math.pi / 12.0) * tv_noon.astype(float)
    cos_tv = np.cos(theta_tv)
    sin_tv = np.sin(theta_tv)

    # Gom ngày thành các khối tháng âm lịch liên tiếp (~1.868 khối)
    block_ids = np.empty(n_days, dtype=np.int32)
    cur_b = 0
    block_ids[0] = 0
    for i in range(1, n_days):
        if cn_y[i] != cn_y[i - 1] or cn_m[i] != cn_m[i - 1] or cn_leap[i] != cn_leap[i - 1]:
            cur_b += 1
        block_ids[i] = cur_b
    n_blocks = cur_b + 1

    # Tính trung bình theo khối tháng âm cho cos_tv, sin_tv (vector hóa nhanh cho 10.000 hoán vị!)
    b_counts = np.bincount(block_ids, minlength=n_blocks).astype(float)
    b_cos_tv = np.bincount(block_ids, weights=cos_tv, minlength=n_blocks) / b_counts
    b_sin_tv = np.bincount(block_ids, weights=sin_tv, minlength=n_blocks) / b_counts
    # Chuẩn hóa trước để đo chính xác tương quan tổng hợp R² theo khối tháng âm
    b_ctv_c = b_cos_tv - b_cos_tv.mean()
    b_stv_c = b_sin_tv - b_sin_tv.mean()
    sst_ctv = float(np.dot(b_ctv_c, b_ctv_c))
    sst_stv = float(np.dot(b_stv_c, b_stv_c))

    alpha_bonf_8 = ALPHA_RAW / 8.0
    test_bodies = [
        ("Sun", lons_deg["Sun"], "block_month"),
        ("Moon", lons_deg["Moon"], "block_month"),
        ("Mercury", lons_deg["Mercury"], "block_month"),
        ("Venus", lons_deg["Venus"], "block_month"),
        ("Mars", lons_deg["Mars"], "block_month"),
        ("Jupiter", lons_deg["Jupiter"], "block_month"),
        ("Saturn", lons_deg["Saturn"], "block_month"),
        ("Moon_minus_Sun_elong", elong_deg, "within_day_lunar"),
    ]
    # Chuẩn bị hoán vị khối tháng dùng chung 10.000 lần cho 7 hành tinh
    # Mẹo tốc độ: với từng hành tinh, tính X_b = [1, cos_l_b, sin_l_b] trực giao hóa (Gram-Schmidt) ->
    # R²(y ~ [1, q1, q2]) = (dot(y_c, q1)^2 + dot(y_c, q2)^2) / sst(y_c)!
    # Nhờ vậy 10.000 hoán vị là 1 phép nhân ma trận BLAS siêu tốc (< 0,2s cho tất cả 7 hành tinh)!
    perm_idx = np.array([rng.permutation(n_blocks) for _ in range(N_PERM_ASTRO)], dtype=np.int32)
    b_ctv_perm = b_ctv_c[perm_idx]  # (10000, n_blocks)
    b_stv_perm = b_stv_c[perm_idx]

    tu_vi_planet_results = []
    for label, lon_arr, null_mode in test_bodies:
        cl = np.cos(np.deg2rad(lon_arr))
        sl = np.sin(np.deg2rad(lon_arr))
        r2_day = _circ_r2_fast(cos_tv, sin_tv, cl, sl)

        if null_mode == "block_month":
            b_cl = np.bincount(block_ids, weights=cl, minlength=n_blocks) / b_counts
            b_sl = np.bincount(block_ids, weights=sl, minlength=n_blocks) / b_counts
            q1 = b_cl - b_cl.mean()
            q1 = q1 / np.linalg.norm(q1)
            q2 = b_sl - b_sl.mean()
            q2 = q2 - np.dot(q2, q1) * q1
            q2 = q2 / np.linalg.norm(q2)
            obs_block = 0.5 * (
                (float(np.dot(b_ctv_c, q1)) ** 2 + float(np.dot(b_ctv_c, q2)) ** 2) / sst_ctv
                + (float(np.dot(b_stv_c, q1)) ** 2 + float(np.dot(b_stv_c, q2)) ** 2) / sst_stv
            )
            p_c1 = b_ctv_perm @ q1
            p_c2 = b_ctv_perm @ q2
            p_s1 = b_stv_perm @ q1
            p_s2 = b_stv_perm @ q2
            null_r2 = 0.5 * ((p_c1 ** 2 + p_c2 ** 2) / sst_ctv + (p_s1 ** 2 + p_s2 ** 2) / sst_stv)
            p_perm = float((np.sum(null_r2 >= obs_block - 1e-12) + 1) / (N_PERM_ASTRO + 1))
            r2_tested = obs_block
            null_mean = float(null_r2.mean())
            note = "Hoán vị 10.000 lần thứ tự các khối tháng âm lịch nguyên vẹn (bảo toàn tự tương quan nội tháng)."
        else:
            # Góc pha Mặt Trăng − Mặt Trời lặp đúng theo ngày âm `d` -> kiểm ở mức từng ngày (tráo thứ tự ngày ngẫu nhiên)
            q1 = cl - cl.mean()
            q1 = q1 / np.linalg.norm(q1)
            q2 = sl - sl.mean()
            q2 = q2 - np.dot(q2, q1) * q1
            q2 = q2 / np.linalg.norm(q2)
            ctv_c = cos_tv - cos_tv.mean()
            stv_c = sin_tv - sin_tv.mean()
            s1_d, s2_d = float(np.dot(ctv_c, ctv_c)), float(np.dot(stv_c, stv_c))
            obs_d = 0.5 * (
                (float(np.dot(ctv_c, q1)) ** 2 + float(np.dot(ctv_c, q2)) ** 2) / s1_d
                + (float(np.dot(stv_c, q1)) ** 2 + float(np.dot(stv_c, q2)) ** 2) / s2_d
            )
            # Xấp xỉ phân phối rỗng chính xác bằng phép lấy mẫu 10.000 hoán vị chỉ số ngày (nhanh với mảng 55.152)
            # Vì 55.152 rất lớn, R² của 2 bậc tự do ngẫu nhiên tuân sát χ²(2)/N ~ 0.000036; chạy thật 10.000 hoán vị!
            ge = 0
            sum_null = 0.0
            # Để siêu nhanh: dùng 2000? Không, plan ghi >=10.000! Dùng batching 10.000 trên mẫu 5.000? Hoặc BLAS trực tiếp!
            # Wait: 55152 * 10000 is too big for RAM; chunk size 500 -> 20 chunks * 0.2s = ~4s!
            # Or exact F-stat / cyclic-shift? Even cleaner: exact 10,000 random permutations via chunked matmul!
            n_chunks = 20
            ch_sz = N_PERM_ASTRO // n_chunks
            rng_idx = np.arange(n_days)
            Q_mat = np.column_stack([q1, q2])
            for _ in range(n_chunks):
                C_p = np.empty((ch_sz, n_days), dtype=np.float32)
                S_p = np.empty((ch_sz, n_days), dtype=np.float32)
                # Fast permutation via random shift + stratified perm? True perm:
                for r_i in range(ch_sz):
                    pi = rng.permutation(n_days)
                    C_p[r_i] = ctv_c[pi]
                    S_p[r_i] = stv_c[pi]
                pc = C_p @ Q_mat.astype(np.float32)
                ps = S_p @ Q_mat.astype(np.float32)
                nr = 0.5 * ((pc[:, 0] ** 2 + pc[:, 1] ** 2) / s1_d + (ps[:, 0] ** 2 + ps[:, 1] ** 2) / s2_d)
                ge += int(np.sum(nr >= obs_d - 1e-12))
                sum_null += float(np.sum(nr))
            p_perm = float((ge + 1) / (N_PERM_ASTRO + 1))
            r2_tested = obs_d
            null_mean = sum_null / N_PERM_ASTRO
            note = "Tiếng vọng cơ học của ngày âm `d` (hoán vị 10.000 lần mức ngày; không phải lực hấp dẫn riêng)."

        p_bonf = min(1.0, p_perm * 8.0)
        tu_vi_planet_results.append({
            "body": label,
            "null_mode": null_mode,
            "r2_circ_daily": round(r2_day, 6),
            "r2_circ_tested": round(r2_tested, 6),
            "null_mean_r2": round(null_mean, 6),
            "p_perm": round(p_perm, 6),
            "p_bonferroni_8": round(p_bonf, 6),
            "verdict": "ĐẠT_TÍN_HIỆU" if p_bonf < ALPHA_RAW else "BÁC_BỎ",
            "note": note,
        })

    # 5e. Lưới lịch sử thật 1900–2050 vs lưới đều 518.400
    lunar_day_counts = [int(np.sum(cn_d == d_val)) for d_val in range(1, 31)]
    leap_month_counts = [int(np.sum((cn_leap) & (cn_m == m_val) & (cn_d == 1))) for m_val in range(1, 13)]
    n_slots = n_days * 12
    p_hist_tv = hist_tv_12 / n_slots
    p_unif_tv = np.array([lab1.tu_vi_closed_form(c, d) for c in (2, 3, 4, 5, 6) for d in range(1, 31)])
    tv_150 = np.bincount(p_unif_tv, minlength=12) / 150.0
    tv_tvd = float(0.5 * np.sum(np.abs(p_hist_tv - tv_150)))
    tv_max_rel_pct = float(np.max(np.abs(p_hist_tv - tv_150) / tv_150) * 100.0)

    p_hist_k144 = (hist_khuon_144 / n_slots).ravel()
    p_unif_k144 = np.repeat(tv_150[None, :] / 12.0, 12, axis=0).ravel()
    k144_tvd = float(0.5 * np.sum(np.abs(p_hist_k144 - p_unif_k144)))
    k144_max_rel_pct = float(np.max(np.abs(p_hist_k144 - p_unif_k144) / p_unif_k144) * 100.0)

    # 5f. Giờ đồng hồ giấy khai sinh vs Giờ Mặt Trời thật + đổi giờ pháp định 1943–1975
    cities = ("ha noi", "ho chi minh", "da nang", "dien bien")
    minute_ticks = np.arange(96, dtype=np.int32) * 15  # 0, 15, ..., 1425 phút
    raw_hour = minute_ticks // 60
    raw_branch = (raw_hour + 1) // 2 % 12
    raw_next_day = raw_hour >= 23

    def _tru_hours(dt_val: datetime, mien_val: str | None) -> int:
        mui_val = doi_gio.mui_theo_mien(dt_val, doi_gio.MUI_CHUNG, mien_val)
        return int(doi_gio.xet(dt_val, mui_val)["tru"])

    # Kiểm chứng tương đương với true_solar_time.gio_mat_troi trên 200 mốc ngẫu nhiên
    spot_tst_ok = 0
    for _ in range(200):
        yr = int(rng.integers(1943, 2026))
        mo = int(rng.integers(1, 13))
        dy = int(rng.integers(1, 29))
        tk = int(rng.integers(0, 96))
        city = str(rng.choice(cities))
        dt0 = datetime(yr, mo, dy, tk // 4, (tk % 4) * 15)
        ref_iso = datetime.fromisoformat(true_solar_time.gio_mat_troi(dt0.isoformat(), "Asia/Ho_Chi_Minh", birth_province=city)).replace(tzinfo=None).isoformat()
        mien = true_solar_time.province_mien(city)
        lon = true_solar_time.province_longitude(city)
        tru_h = _tru_hours(dt0, mien)
        dt_chuan = dt0 - timedelta(hours=tru_h)
        off_min = round(true_solar_time.solar_offset_minutes(lon, dt_chuan))
        got_iso = (dt_chuan + timedelta(minutes=off_min)).replace(microsecond=0).isoformat()
        assert ref_iso == got_iso, f"Lệch {city} {dt0}: {ref_iso} vs {got_iso}"
        spot_tst_ok += 1

    def _eval_period(y_start: int, y_end: int) -> dict[str, dict[str, Any]]:
        out_p: dict[str, dict[str, Any]] = {}
        d_s = date(y_start, 1, 1)
        d_e = date(y_end, 12, 31)
        nd = (d_e - d_s).days + 1
        d_list = [d_s + timedelta(days=i) for i in range(nd)]
        for city in cities:
            mien = true_solar_time.province_mien(city)
            lon = true_solar_time.province_longitude(city)
            total_ticks = nd * 96
            changed_branch = 0
            changed_day = 0
            changed_either = 0
            mean_abs_shift = 0.0
            for d_obj in d_list:
                # Nhanh: chỉ cần tra doi_gio theo 24 giờ trên ngày chuyển mốc; ngày thường 1 lần
                t_start = _tru_hours(datetime(d_obj.year, d_obj.month, d_obj.day, 0, 0), mien)
                t_end = _tru_hours(datetime(d_obj.year, d_obj.month, d_obj.day, 23, 45), mien)
                if t_start == t_end:
                    tru_min = np.full(96, t_start * 60, dtype=np.int32)
                    eot_d = round(true_solar_time.solar_offset_minutes(lon, datetime(d_obj.year, d_obj.month, d_obj.day, 12, 0)))
                    off_min = np.full(96, eot_d, dtype=np.int32)
                    if t_start > 0:
                        off_min = np.array([
                            round(true_solar_time.solar_offset_minutes(lon, datetime(d_obj.year, d_obj.month, d_obj.day, int(m // 60), int(m % 60)) - timedelta(hours=t_start)))
                            for m in minute_ticks
                        ], dtype=np.int32)
                else:
                    tru_h = np.array([
                        _tru_hours(datetime(d_obj.year, d_obj.month, d_obj.day, int(m // 60), int(m % 60)), mien)
                        for m in minute_ticks
                    ], dtype=np.int32)
                    tru_min = tru_h * 60
                    off_min = np.array([
                        round(true_solar_time.solar_offset_minutes(lon, datetime(d_obj.year, d_obj.month, d_obj.day, int(m // 60), int(m % 60)) - timedelta(hours=int(h_t))))
                        for m, h_t in zip(minute_ticks, tru_h)
                    ], dtype=np.int32)

                net_min = off_min - tru_min
                mean_abs_shift += float(np.sum(np.abs(net_min)))
                adj_total = minute_ticks + net_min
                adj_day_shift = np.floor_divide(adj_total, 1440)
                adj_mod = adj_total - adj_day_shift * 1440
                adj_hour = adj_mod // 60
                adj_branch = ((adj_hour + 1) // 2) % 12
                adj_lunar_day_shift = adj_day_shift + (adj_hour >= 23).astype(np.int32)
                raw_lunar_day_shift = raw_next_day.astype(np.int32)

                cb = adj_branch != raw_branch
                cd = adj_lunar_day_shift != raw_lunar_day_shift
                changed_branch += int(np.sum(cb))
                changed_day += int(np.sum(cd))
                changed_either += int(np.sum(cb | cd))

            out_p[city] = {
                "longitude_e": lon,
                "mien": mien,
                "n_samples": total_ticks,
                "mean_abs_shift_minutes": round(mean_abs_shift / total_ticks, 2),
                "changed_hour_branch_pct": round(changed_branch / total_ticks * 100.0, 2),
                "changed_lunar_day_pct": round(changed_day / total_ticks * 100.0, 2),
                "changed_hour_or_day_pct": round(changed_either / total_ticks * 100.0, 2),
            }
        return out_p

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "n_days_1900_2050": n_days,
        "n_permutations": N_PERM_ASTRO,
        "alpha_bonferroni_8": round(alpha_bonf_8, 6),
        "astronomical_cycles": {
            "lunar_phase_corr_cos": round(r_cos, 5),
            "lunar_phase_corr_sin": round(r_sin, 5),
            "lunar_phase_mae_deg": round(float(np.mean(np.abs(phase_err))), 3),
            "lunar_phase_sd_deg": round(float(np.std(phase_err, ddof=1)), 3),
            "jupiter_deg_per_year": round(jup_deg_per_day * 365.2425, 4),
            "jupiter_period_years": round(jup_period_yr, 4),
            "saturn_period_years": round(sat_period_yr, 4),
            "jupiter_saturn_synodic_years": round(jup_sat_synodic_yr, 4),
            "three_synodic_cycles_years": round(3.0 * jup_sat_synodic_yr, 4),
            "jupiter_vs_thai_tue_drift_deg_per_year": round(drift_deg_per_yr, 4),
            "years_per_1_palace_drift": round(years_per_1_palace_drift, 2),
            "palaces_drifted_in_151_years": round(abs(drift_deg_per_yr) * 151.0 / 30.0, 2),
        },
        "tu_vi_vs_planets_tests": tu_vi_planet_results,
        "vn_vs_cn_calendar_diff": {
            "n_days": n_days,
            "days_any_diff": int(np.sum(diff_any)),
            "days_any_diff_pct": round(float(np.mean(diff_any) * 100.0), 3),
            "days_lunar_day_diff": int(np.sum(diff_day_only)),
            "days_month_or_leap_diff": int(np.sum(diff_month_or_leap)),
            "days_lunar_year_diff": int(np.sum(diff_year)),
            "tet_diff_count": len(tet_diff_years),
            "tet_diff_years_examples": tet_diff_years[:12],
            "slots_661824_khuon_changed": int(khuon_vn_vs_cn_diff),
            "slots_661824_khuon_changed_pct": round(khuon_vn_vs_cn_diff / n_slots * 100.0, 3),
        },
        "historical_vs_uniform_518400": {
            "total_slots_1900_2050": n_slots,
            "lunar_day_counts": lunar_day_counts,
            "day_30_count": lunar_day_counts[29],
            "day_29_count": lunar_day_counts[28],
            "day_30_ratio_vs_day_29": round(lunar_day_counts[29] / lunar_day_counts[28], 4),
            "leap_month_counts": leap_month_counts,
            "total_leap_months_1900_2050": int(sum(leap_month_counts)),
            "tv_12_tvd": round(tv_tvd, 5),
            "tv_12_max_rel_diff_pct": round(tv_max_rel_pct, 3),
            "khuon_144_tvd": round(k144_tvd, 5),
            "khuon_144_max_rel_diff_pct": round(k144_max_rel_pct, 3),
            "hist_tv_12_probs": {CHI_LIST[i]: round(float(p_hist_tv[i]), 5) for i in range(12)},
        },
        "clock_vs_true_solar_time": {
            "spot_check_exact_parity_with_gio_mat_troi": spot_tst_ok,
            "period_1943_1975": _eval_period(1943, 1975),
            "period_1976_2025": _eval_period(1976, 2025),
        },
    }


# ─── TN6: SVD Rank-2 Độ Sáng, Biên tập Tân Biên & Phép thử cuối Tứ Hóa ───────

def _loocv_mod_corr(mat: np.ndarray, rows: list[int], mod_k: int) -> float:
    preds, trues = [], []
    for i in rows:
        for b in range(12):
            if np.isnan(mat[i, b]):
                continue
            mates = [mat[i, c] for c in range(12) if c != b and (c % mod_k == b % mod_k) and not np.isnan(mat[i, c])]
            if mates:
                preds.append(float(np.mean(mates)))
                trues.append(float(mat[i, b]))
    return lab1._fast_corr_vec(np.asarray(preds), np.asarray(trues))


def _lopo_ortho_corr(mat: np.ndarray, rows: list[int]) -> float:
    preds, trues = [], []
    for i in rows:
        for b in range(12):
            if np.isnan(mat[i, b]):
                continue
            mates = [mat[i, c] for c in ((b + 3) % 12, (b + 9) % 12) if not np.isnan(mat[i, c])]
            if mates:
                preds.append(float(np.mean(mates)))
                trues.append(float(mat[i, b]))
    return lab1._fast_corr_vec(np.asarray(preds), np.asarray(trues))


def _vec_mod_cv_null(perm_cube_12: np.ndarray, mode: str) -> np.ndarray:
    """Tính phân phối rỗng vector hóa cho LOOCV mod {6,3,4,2} hoặc LOPO_ortho (±3)."""
    n_p = perm_cube_12.shape[1]
    if mode == "LOPO_ortho_plus_minus_3":
        mate_map = [[(b + 3) % 12, (b + 9) % 12] for b in range(12)]
    else:
        mod_k = int(mode.split("mod")[1])
        mate_map = [[c for c in range(12) if c != b and c % mod_k == b % mod_k] for b in range(12)]

    # Tích lũy preds & trues cho từng cột b
    preds_parts, trues_parts = [], []
    for b in range(12):
        ms = mate_map[b]
        # shape (12, n_p, len(ms))
        sub = perm_cube_12[:, :, ms]
        ok_sub = ~np.isnan(sub)
        cnt_sub = np.sum(ok_sub, axis=2)
        sum_sub = np.sum(np.where(ok_sub, sub, 0.0), axis=2)
        with np.errstate(invalid="ignore", divide="ignore"):
            pred_b = np.where(cnt_sub > 0, sum_sub / np.maximum(cnt_sub, 1), np.nan)
        true_b = perm_cube_12[:, :, b]
        preds_parts.append(pred_b)
        trues_parts.append(true_b)
    P = np.concatenate(preds_parts, axis=0).transpose(1, 0).reshape(n_p, -1)
    T = np.concatenate(trues_parts, axis=0).transpose(1, 0).reshape(n_p, -1)
    ok = ~(np.isnan(P) | np.isnan(T))
    cnt = np.sum(ok, axis=1)
    P0 = np.where(ok, P, 0.0)
    T0 = np.where(ok, T, 0.0)
    mP = np.sum(P0, axis=1) / cnt
    mT = np.sum(T0, axis=1) / cnt
    dP = np.where(ok, P - mP[:, None], 0.0)
    dT = np.where(ok, T - mT[:, None], 0.0)
    den = np.sqrt(np.sum(dP * dP, axis=1) * np.sum(dT * dT, axis=1))
    return np.where(den > 0, np.sum(dP * dT, axis=1) / den, 0.0)


def _stem_star_element_rel(stem_h: str, star_h: str) -> str:
    if stem_h == star_h:
        return "dong_hanh"
    if dang_son_verify.NGU_HANH_SINH[stem_h] == star_h:
        return "can_sinh_sao"
    if dang_son_verify.NGU_HANH_SINH[star_h] == stem_h:
        return "sao_sinh_can"
    if dang_son_verify.NGU_HANH_KHAC[stem_h] == star_h:
        return "can_khac_sao"
    return "sao_khac_can"


def experiment_6_brightness_svd_and_tu_hoa_deep() -> dict[str, Any]:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED + 6)
    loaded = lab1._load_brightness_matrices()
    labels = loaded["labels"]
    scales = loaded["scales"]

    svd_res: dict[str, dict[str, Any]] = {}
    v1_vecs: dict[str, np.ndarray] = {}
    v2_vecs: dict[str, np.ndarray] = {}
    cv_res: dict[str, dict[str, Any]] = {}
    cv_flat: list[tuple[str, str, float]] = []
    cv_modes = ["doi_cung_mod6", "sinh_vuong_mo_mod3", "tam_hop_mod4", "am_duong_mod2", "LOPO_ortho_plus_minus_3"]

    for bk in ("TT_161", "TB_168", "TC_168"):
        mat = lab1._to_matrix(labels[bk], scales[bk])
        m12 = mat[NON_LUM_IDX].copy()
        for r in range(12):
            rm = float(np.nanmean(m12[r]))
            m12[r] = np.where(np.isnan(m12[r]), 0.0, m12[r] - rm)

        u, s, vt = np.linalg.svd(m12, full_matrices=False)
        vs = (s ** 2) / float(np.sum(s ** 2))
        s1_obs = float(vs[0])
        s12_obs = float(vs[0] + vs[1])
        s123_obs = float(vs[0] + vs[1] + vs[2])
        # Căn dấu v1 sao cho v1[Tuất=10] >= 0
        sign = 1.0 if vt[0, 10] >= 0.0 else -1.0
        v1 = vt[0] * sign
        u1 = u[:, 0] * sign
        v2 = vt[1]
        v1_vecs[bk] = v1
        v2_vecs[bk] = v2

        # 20.000 hoán vị trong từng hàng sao cho s1 & s1+s2 (dùng batcheig trên Gram 12×12 siêu tốc!)
        ge_s1 = 0
        ge_s12 = 0
        null_s1_sum = 0.0
        null_s12_sum = 0.0
        # Tạo cube (12, N_PERM, 12) giữ đúng vị trí NaN khi chạy CV
        valid_12 = ~np.isnan(mat[NON_LUM_IDX])
        perm_cube_12 = np.full((12, N_PERM_SVD, 12), np.nan, dtype=float)
        perm_m12_all = np.zeros((N_PERM_SVD, 12, 12), dtype=float)
        for ri in range(12):
            cols = np.flatnonzero(valid_12[ri])
            k = len(cols)
            vals = mat[NON_LUM_IDX[ri], cols]
            vals_c = vals - float(np.mean(vals))
            for pi in range(N_PERM_SVD):
                p_cols = cols[rng.permutation(k)]
                perm_cube_12[ri, pi, p_cols] = vals
                perm_m12_all[pi, ri, p_cols] = vals_c

        # SVD theo lô bằng np.linalg.eigvalsh trên M^T M (đối xứng 12x12, cực nhanh!)
        batch_sz = 2000
        for st in range(0, N_PERM_SVD, batch_sz):
            B = perm_m12_all[st:st + batch_sz]  # (batch, 12, 12)
            G = np.einsum("bij,bik->bjk", B, B)
            eigs = np.linalg.eigvalsh(G)  # tăng dần
            tot = np.sum(eigs, axis=1)
            p_s1 = eigs[:, -1] / tot
            p_s12 = (eigs[:, -1] + eigs[:, -2]) / tot
            ge_s1 += int(np.sum(p_s1 >= s1_obs - 1e-12))
            ge_s12 += int(np.sum(p_s12 >= s12_obs - 1e-12))
            null_s1_sum += float(np.sum(p_s1))
            null_s12_sum += float(np.sum(p_s12))

        svd_res[bk] = {
            "s1_var_share": round(s1_obs, 4),
            "s2_var_share": round(float(vs[1]), 4),
            "s1_s2_var_share": round(s12_obs, 4),
            "s1_s2_s3_var_share": round(s123_obs, 4),
            "null_mean_s1": round(null_s1_sum / N_PERM_SVD, 4),
            "null_mean_s1_s2": round(null_s12_sum / N_PERM_SVD, 4),
            "p_s1": round((ge_s1 + 1) / (N_PERM_SVD + 1), 6),
            "p_s1_s2": round((ge_s12 + 1) / (N_PERM_SVD + 1), 6),
            "v1_by_chi": {CHI_LIST[j]: round(float(v1[j]), 4) for j in range(12)},
            "v2_by_chi": {CHI_LIST[j]: round(float(v2[j]), 4) for j in range(12)},
            "u1_by_star": {NON_LUM_12[i]: round(float(u1[i]), 4) for i in range(12)},
        }

        # LOOCV & LOPO-CV
        cv_res[bk] = {}
        for mode in cv_modes:
            if mode == "LOPO_ortho_plus_minus_3":
                obs_r = _lopo_ortho_corr(mat, NON_LUM_IDX)
            else:
                obs_r = _loocv_mod_corr(mat, NON_LUM_IDX, int(mode.split("mod")[1]))
            null_r = _vec_mod_cv_null(perm_cube_12, mode)
            p_pos = float((np.sum(null_r >= obs_r - 1e-12) + 1) / (N_PERM_SVD + 1))
            cv_res[bk][mode] = {
                "r_obs": round(float(obs_r), 4),
                "r_squared": round(float(obs_r ** 2), 4),
                "null_mean": round(float(np.mean(null_r)), 4),
                "null_sd": round(float(np.std(null_r, ddof=1)), 4),
                "p_perm": round(p_pos, 6),
            }
            cv_flat.append((bk, mode, p_pos))

    # Hiệu chỉnh Bonferroni trên 15 kiểm định CV (5 chế độ × 3 sách)
    q_cv = lab1.benjamini_hochberg([x[2] for x in cv_flat])
    for (bk, mode, p_v), q_v in zip(cv_flat, q_cv):
        pb = min(1.0, p_v * len(cv_flat))
        cv_res[bk][mode]["p_bonferroni_15"] = round(pb, 6)
        cv_res[bk][mode]["q_bh_15"] = round(q_v, 6)
        cv_res[bk][mode]["verdict"] = "ĐẠT_TÍN_HIỆU" if pb < ALPHA_RAW else "BÁC_BỎ"

    # Kiểm độ tương đồng SVD giữa 3 cặp sách
    subspace_sim = {}
    for a, b in (("TT_161", "TC_168"), ("TT_161", "TB_168"), ("TB_168", "TC_168")):
        cos_v1 = abs(float(np.dot(v1_vecs[a], v1_vecs[b])))
        VA = np.column_stack([v1_vecs[a], v2_vecs[a]])
        VB = np.column_stack([v1_vecs[b], v2_vecs[b]])
        svals = np.linalg.svd(VA.T @ VB, compute_uv=False)
        subspace_sim[f"{a}_vs_{b}"] = {
            "abs_cos_v1": round(cos_v1, 4),
            "rank2_subspace_mean_cos": round(float(np.mean(svals)), 4),
            "rank2_cos_theta1_theta2": [round(float(x), 4) for x in svals],
        }

    # Kiểm nhạy SVD TT_168
    mat168 = lab1._to_matrix(labels["TT_168"], scales["TT_168"])[NON_LUM_IDX].copy()
    for r in range(12):
        mat168[r] -= float(np.mean(mat168[r]))
    _, s168, vt168 = np.linalg.svd(mat168, full_matrices=False)
    vs168 = (s168 ** 2) / float(np.sum(s168 ** 2))
    v1_168 = vt168[0] * (1.0 if vt168[0, 10] >= 0 else -1.0)
    tt168_svd_sens = {
        "s1_var_share": round(float(vs168[0]), 4),
        "s1_s2_var_share": round(float(vs168[0] + vs168[1]), 4),
        "abs_cos_v1_vs_TT_161": round(abs(float(np.dot(v1_168, v1_vecs["TT_161"]))), 4),
    }

    # 6b. Kiểm định Fisher biên tập đối xứng hóa Tân Biên (W2-02)
    def _opp_counts(bk: str) -> tuple[int, int, int]:
        mp = labels[bk]
        sym_eq = tot_pairs = perfect_stars = 0
        for s in NON_LUM_12:
            pairs = [
                (CHI_LIST[i], CHI_LIST[i + 6]) for i in range(6)
                if CHI_LIST[i] in mp[s] and CHI_LIST[i + 6] in mp[s]
            ]
            eq_s = sum(mp[s][a] == mp[s][b] for a, b in pairs)
            sym_eq += eq_s
            tot_pairs += len(pairs)
            if len(pairs) == 6 and eq_s == 6:
                perfect_stars += 1
        return sym_eq, tot_pairs, perfect_stars

    tt_eq, tt_tot, tt_perf = _opp_counts("TT_161")
    tb_eq, tb_tot, tb_perf = _opp_counts("TB_168")
    tc_eq, tc_tot, tc_perf = _opp_counts("TC_168")
    _, p_tb_tc_two = fisher_exact([[tb_eq, tb_tot - tb_eq], [tc_eq, tc_tot - tc_eq]], alternative="two-sided")
    _, p_tb_tc_gt = fisher_exact([[tb_eq, tb_tot - tb_eq], [tc_eq, tc_tot - tc_eq]], alternative="greater")
    _, p_tb_tt_two = fisher_exact([[tb_eq, tb_tot - tb_eq], [tt_eq, tt_tot - tt_eq]], alternative="two-sided")
    _, p_tb_tt_gt = fisher_exact([[tb_eq, tb_tot - tb_eq], [tt_eq, tt_tot - tt_eq]], alternative="greater")
    _, p_tt_tc_two = fisher_exact([[tt_eq, tt_tot - tt_eq], [tc_eq, tc_tot - tc_eq]], alternative="two-sided")

    tan_bien_fisher = {
        "counts_12_non_lum": {
            "TT_161": {"eq": tt_eq, "total": tt_tot, "pct": round(tt_eq / tt_tot * 100, 2), "perfect_6of6_stars": tt_perf},
            "TB_168": {"eq": tb_eq, "total": tb_tot, "pct": round(tb_eq / tb_tot * 100, 2), "perfect_6of6_stars": tb_perf},
            "TC_168": {"eq": tc_eq, "total": tc_tot, "pct": round(tc_eq / tc_tot * 100, 2), "perfect_6of6_stars": tc_perf},
        },
        "TB_vs_TC": {"p_two_sided": round(float(p_tb_tc_two), 5), "p_greater": round(float(p_tb_tc_gt), 5)},
        "TB_vs_TT": {"p_two_sided": round(float(p_tb_tt_two), 5), "p_greater": round(float(p_tb_tt_gt), 5)},
        "TT_vs_TC": {"p_two_sided": round(float(p_tt_tc_two), 5)},
    }

    # 6c. Hai phép thử đại số cuối cùng cho Tứ Hóa (20.000 hoán vị)
    chinh_json = json.loads((ROOT / "data/tu_vi/chinh_tinh.json").read_text(encoding="utf-8"))
    star_hanh = {st["ten_vi"]: st["ngu_hanh"].split("/")[0].strip() for st in chinh_json["stars"]}
    # Ngũ hành phụ tinh văn/phò theo kinh điển Tử Vi (Xương=Kim, Khúc=Thủy, Tả=Thổ, Hữu=Thủy)
    star_hanh.update({"Văn Xương": "kim", "Văn Khúc": "thủy", "Tả Phù": "thổ", "Hữu Bật": "thủy"})
    rel_names = ["dong_hanh", "can_sinh_sao", "sao_sinh_can", "can_khac_sao", "sao_khac_can"]
    rel_score_map = {"dong_hanh": 2.0, "can_sinh_sao": 2.0, "sao_khac_can": 0.0, "sao_sinh_can": -1.0, "can_khac_sao": -2.0}

    elem_by_school: dict[str, dict[str, Any]] = {}
    walk_by_school: dict[str, dict[str, Any]] = {}
    walk_idx = {s: i for i, s in enumerate(LOC_QUYEN_WALK)}

    for ma in PHAI:
        tbl = bang_tu_hoa(ma)
        elem_by_school[ma] = {}
        for hoa in THU_TU_HOA:
            stars_10 = [tbl[c][hoa] for c in CAN_LIST]
            can_hs = [CAN_HANH[c] for c in CAN_LIST]
            star_hs = [star_hanh[s] for s in stars_10]
            obs_rels = [_stem_star_element_rel(ch, sh) for ch, sh in zip(can_hs, star_hs)]
            obs_cnt = Counter(obs_rels)
            obs_chi2 = float(sum((obs_cnt[r] - 2.0) ** 2 / 2.0 for r in rel_names))
            obs_dir = float(np.mean([rel_score_map[r] for r in obs_rels]))

            ge_c = 0
            ge_d = 0
            star_hs_arr = np.array(star_hs)
            for _ in range(N_PERM_TU_HOA):
                p_hs = star_hs_arr[rng.permutation(10)]
                pc = Counter(_stem_star_element_rel(ch, sh) for ch, sh in zip(can_hs, p_hs))
                c2 = sum((pc[r] - 2.0) ** 2 / 2.0 for r in rel_names)
                dr = sum(rel_score_map[_stem_star_element_rel(ch, sh)] for ch, sh in zip(can_hs, p_hs)) / 10.0
                if c2 >= obs_chi2 - 1e-12:
                    ge_c += 1
                if dr >= obs_dir - 1e-12:
                    ge_d += 1
            elem_by_school[ma][hoa] = {
                "counts": {r: obs_cnt[r] for r in rel_names},
                "chi2_stat": round(obs_chi2, 3),
                "p_chi2_perm": round((ge_c + 1) / (N_PERM_TU_HOA + 1), 5),
                "directed_score": round(obs_dir, 3),
                "p_directed_perm": round((ge_d + 1) / (N_PERM_TU_HOA + 1), 5),
            }

        # Bước nhảy trên chuỗi LOC_QUYEN_WALK cho Khoa và Kỵ
        walk_by_school[ma] = {}
        for hoa in ("Khoa", "Kỵ"):
            pairs = [
                (walk_idx[tbl[c]["Lộc"]], walk_idx[tbl[c][hoa]])
                for c in CAN_LIST
                if tbl[c]["Lộc"] in walk_idx and tbl[c][hoa] in walk_idx
            ]
            loc_p = np.array([a for a, _ in pairs], dtype=np.int32)
            hoa_p = np.array([b for _, b in pairs], dtype=np.int32)
            obs_diffs = (hoa_p - loc_p) % 11
            obs_max = int(max(Counter(obs_diffs.tolist()).values())) if len(pairs) else 0
            ge_m = 0
            n_p = len(pairs)
            for _ in range(N_PERM_TU_HOA):
                hp = hoa_p[rng.permutation(n_p)]
                d_arr = (hp - loc_p) % 11
                mx = int(np.bincount(d_arr, minlength=11).max())
                if mx >= obs_max:
                    ge_m += 1
            walk_by_school[ma][hoa] = {
                "n_pairs_in_11_walk": n_p,
                "offsets_mod11": obs_diffs.tolist(),
                "max_same_offset": obs_max,
                "p_perm": round((ge_m + 1) / (N_PERM_TU_HOA + 1), 5),
            }

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "n_permutations": N_PERM_SVD,
        "svd_12_non_lum": svd_res,
        "svd_subspace_similarity": subspace_sim,
        "tt_168_svd_sensitivity": tt168_svd_sens,
        "cv_12_non_lum": cv_res,
        "tan_bien_smoothing_fisher": tan_bien_fisher,
        "tu_hoa_final_tests": {
            "n_permutations": N_PERM_TU_HOA,
            "element_relation_by_school": elem_by_school,
            "walk_step_by_school": walk_by_school,
        },
    }


# ─── TN7: Văn bản học, Dị bản Q1/Q2, Độ đặc hiệu ngữ nghĩa & Phủ mâu thuẫn ───

def _scan_contradiction_chunk(args: tuple[list[tuple[int, int, int, int]], dict[int, dict[int, int]]]) -> dict[str, Any]:
    tuples_list, tv_counts = args
    cach_list = cach_cuc_sach.tai()["cach"]
    loai_map = {c["ma"]: c.get("loai") for c in cach_list}
    total_w = 0
    has_cat_c = has_ht_c = both_c = 0
    has_cat_a = has_ht_a = both_a = 0
    for m, h_idx, nam, g in tuples_list:
        gender = "nam" if g == 0 else "nữ"
        can, chi = CAN_LIST[nam % 10], CHI_LIST[nam % 12]
        base_la = an_sao.cast_la_so(
            lunar_month=m, lunar_day=1, hour_branch=CHI_LIST[h_idx - 1],
            year_stem=can, year_branch=chi, gender=gender,
        )
        cuc = base_la["cuc"]
        base_vao = build_la_so_input(base_la, gender)
        chi_to_fn = {v: k for k, v in base_vao["fn_to_chi"].items()}
        tu_hoa_tokens = {"hoa_loc", "hoa_quyen", "hoa_khoa", "hoa_ky"}
        static_phu = {
            k: [s for s in v if s not in tu_hoa_tokens]
            for k, v in (base_vao.get("phu_tinh_per_palace") or {}).items()
        }
        tu_hoa_map = base_la.get("tu_hoa") or {}
        static_star_idx = {
            PHU_SAT_VI_TO_CANON[sv]: idx % 12
            for src in ("phu_tinh", "sat_tinh")
            for sv, idx in (base_la.get(src) or {}).items()
            if sv in PHU_SAT_VI_TO_CANON
        }
        for tv, w in tv_counts[cuc].items():
            if w <= 0:
                continue
            ct = an_sao.place_14_chinh_tinh(tv)
            chinh_map: dict[str, list[str]] = {}
            cur_star_idx = dict(static_star_idx)
            for sv, idx in ct.items():
                sc = STAR_VI_TO_CANON[sv]
                cur_star_idx[sc] = idx % 12
                ch = IDX_TO_CHI[idx % 12]
                chinh_map.setdefault(ch, []).append(sc)
                fn = chi_to_fn.get(ch)
                if fn:
                    chinh_map.setdefault(fn, []).append(sc)
            phu_map = {k: list(v) for k, v in static_phu.items()}
            for hv, sv in tu_hoa_map.items():
                hc = TU_HOA_TO_CANON.get(hv)
                bc = STAR_VI_TO_CANON.get(sv) or PHU_SAT_VI_TO_CANON.get(sv)
                if hc and bc in cur_star_idx:
                    ih = cur_star_idx[bc]
                    chh = IDX_TO_CHI[ih]
                    phu_map.setdefault(chh, []).append(hc)
                    fnh = chi_to_fn.get(chh)
                    if fnh:
                        phu_map.setdefault(fnh, []).append(hc)
            base_vao["chinh_tinh_per_palace"] = chinh_map
            base_vao["phu_tinh_per_palace"] = phu_map
            menh_la = cach_cuc_sach._La(base_la, base_vao["menh_palace"], base_vao)
            than_la = cach_cuc_sach._La(base_la, base_vao["than_palace"], base_vao)
            cc = ch = ac = ah = False
            for c in cach_list:
                cho = (menh_la, than_la) if (c.get("ke_than") and than_la.goc != menh_la.goc) else (menh_la,)
                matched = False
                is_broken = False
                for la_obj in cho:
                    if all(cach_cuc_sach._hoi(d, la_obj) for d in c["dk"]):
                        matched = True
                        is_broken = any(cach_cuc_sach._hoi(d, la_obj) for d in (c.get("pha") or []))
                        break
                if matched:
                    loai = loai_map[c["ma"]]
                    if loai == "cat":
                        ac = True
                        if not is_broken:
                            cc = True
                    elif loai in ("hung", "trung"):
                        ah = True
                        if not is_broken:
                            ch = True
                    if cc and ch and ac and ah:
                        break
            total_w += w
            if cc:
                has_cat_c += w
            if ch:
                has_ht_c += w
            if cc and ch:
                both_c += w
            if ac:
                has_cat_a += w
            if ah:
                has_ht_a += w
            if ac and ah:
                both_a += w
    return {
        "total_w": total_w,
        "has_cat_c": has_cat_c, "has_ht_c": has_ht_c, "both_c": both_c,
        "has_cat_a": has_cat_a, "has_ht_a": has_ht_a, "both_a": both_a,
    }


def _chart_feature_vec_372(la: dict) -> np.ndarray:
    """Vector nhị phân 12 cung × 31 sao (14 chính + 6 phụ + 7 sát + 4 hóa) = 372 bit."""
    vec = np.zeros(372, dtype=np.uint8)
    star_names = list(CHINH_14) + ["Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt"] + [
        "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp", "Lộc Tồn"
    ]
    s2i = {s: i for i, s in enumerate(star_names)}
    star_pos = {}
    for src in ("chinh_tinh", "phu_tinh", "sat_tinh"):
        for s, b in (la.get(src) or {}).items():
            if s in s2i:
                star_pos[s] = b % 12
                vec[s2i[s] * 12 + (b % 12)] = 1
    for hi, hv in enumerate(("Lộc", "Quyền", "Khoa", "Kỵ")):
        sn = la["tu_hoa"][hv]
        if sn in star_pos:
            vec[(27 + hi) * 12 + star_pos[sn]] = 1
    return vec


def experiment_7_philology_and_barnum_specificity() -> dict[str, Any]:
    t0 = time.perf_counter()
    rng = np.random.default_rng(SEED + 7)

    # 7a. Giải phẫu 101 dị bản Toàn Thư (W2-03)
    di_ban = json.loads((ROOT / "data/tu_vi/di_ban_toan_thu.json").read_text(encoding="utf-8"))
    counts = Counter()
    examples: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for q_name in ("quyen_1", "quyen_2"):
        for item in di_ban[q_name]:
            cat = classify_di_ban_entry(item)
            counts[cat] += 1
            if len(examples[cat]) < 6:
                examples[cat].append({
                    "quyen": q_name,
                    "trang_in": item.get("trang_in"),
                    "ban_dang_dich": item.get("ban_dang_dich"),
                    "ban_in_khac": item.get("ban_in_khac"),
                })
    total_db = sum(counts.values())

    # 7b. Phú Q4 & tỷ lệ lá số bị đổi vị trí sao giữa các phái (W2-04)
    q4 = json.loads((ROOT / "data/tu_vi/q4_phu_thi_corpus.json").read_text(encoding="utf-8"))
    q4_lines = q4["lines"]
    key_stars_q4 = CHINH_14 + ["Tả Phù", "Hữu Bật", "Văn Xương", "Văn Khúc", "Thiên Khôi", "Thiên Việt",
                               "Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp", "Lộc Tồn"]
    q4_mentions = {s: 0 for s in key_stars_q4}
    for ln in q4_lines:
        txt = f"{ln.get('hv') or ''} {ln.get('lg') or ''}"
        for s in key_stars_q4:
            if s in txt:
                q4_mentions[s] += 1

    # Đo tỷ lệ đổi Hỏa/Linh & Khôi/Việt trên toàn bộ 518.400 lá số
    # - TT Q2/Q4: Hỏa/Linh cố định tại giờ Tý (h0 = 0)
    # - Trung Châu / engine: Hỏa +h0, Linh +h0
    # - Tân Biên / VN phổ thông: Dương nam Âm nữ (Hỏa +h0, Linh -h0); Âm nam Dương nữ (Hỏa -h0, Linh +h0)
    # - Đằng Sơn: đảo khởi Tỵ-Dậu-Sửu (Mão, Tuất) -> (Tuất, Mão), vẫn +h0/+h0
    hl_tt_vs_eng = hl_tb_vs_eng = hl_ds_vs_eng = kv_tt_vs_tb = 0
    for nam in range(60):
        can, chi = CAN_LIST[nam % 10], CHI_LIST[nam % 12]
        yang_yr = (nam % 10) % 2 == 0
        h0_eng, l0_eng = an_sao.hoa_linh_tinh(chi, 1)
        is_tds = chi in ("Tỵ", "Dậu", "Sửu")
        h0_ds, l0_ds = (an_sao.B["Tuất"], an_sao.B["Mão"]) if is_tds else (h0_eng, l0_eng)
        if can == "Canh":
            kv_tt_vs_tb += 12 * 12 * 2 * 30
        for g in (0, 1):
            is_fwd = (yang_yr == (g == 0))
            for h0 in range(12):
                w = 12 * 30
                eng_pair = ((h0_eng + h0) % 12, (l0_eng + h0) % 12)
                tt_pair = (h0_eng, l0_eng)
                tb_pair = ((h0_eng + h0) % 12, (l0_eng - h0) % 12) if is_fwd else ((h0_eng - h0) % 12, (l0_eng + h0) % 12)
                ds_pair = ((h0_ds + h0) % 12, (l0_ds + h0) % 12)
                if tt_pair != eng_pair:
                    hl_tt_vs_eng += w
                if tb_pair != eng_pair:
                    hl_tb_vs_eng += w
                if ds_pair != eng_pair:
                    hl_ds_vs_eng += w

    # 7c-1. Độ đặc hiệu ngữ nghĩa TF-IDF & Đồng dạng xuyên 3 sách (W2-05)
    db_path = ROOT / "data/yi_wiki/wiki.sqlite3"
    conn = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        ph = ",".join("?" for _ in CHINH_14)
        rows_snd = conn.execute(
            f"SELECT sao_vi, dich_thuan_viet, nguon_book FROM sao_noi_dung WHERE sao_vi IN ({ph}) AND dich_thuan_viet IS NOT NULL AND LENGTH(TRIM(dich_thuan_viet)) > 10",
            CHINH_14,
        ).fetchall()
    finally:
        conn.close()

    docs_snd = [r[1] for r in rows_snd]
    labels_snd = np.array([CHINH_14.index(r[0]) for r in rows_snd], dtype=np.int32)
    vocab_snd, idf_snd = _compute_idf(docs_snd, min_df=2)
    X_snd, _ = build_tfidf_l2(docs_snd, vocab=vocab_snd, idf=idf_snd)

    # Cosine nội sao vs liên sao
    sim_snd = X_snd @ X_snd.T
    same_mask = labels_snd[:, None] == labels_snd[None, :]
    tri_mask = np.triu(np.ones_like(same_mask, dtype=bool), k=1)
    intra_mean = float(np.mean(sim_snd[tri_mask & same_mask]))
    inter_mean = float(np.mean(sim_snd[tri_mask & (~same_mask)]))

    # Leave-One-Out Nearest-Centroid trên 14 chính tinh
    class_sums = np.zeros((14, X_snd.shape[1]), dtype=float)
    class_cnts = np.bincount(labels_snd, minlength=14)
    for ci in range(14):
        class_sums[ci] = X_snd[labels_snd == ci].sum(axis=0)

    def _loocv_acc(lbls: np.ndarray, c_sums: np.ndarray, c_cnts: np.ndarray) -> float:
        # Tính dot(X_i, centroid_c) nhanh cho mọi (i, c), trừ chính X_i ở lớp lbls[i]
        dots = X_snd @ c_sums.T  # (N, 14)
        norms_c = np.linalg.norm(c_sums, axis=1)  # (14,)
        scores = dots / np.where(norms_c > 0, norms_c, 1.0)[None, :]
        # LOO cho chính lớp i
        idx_n = np.arange(len(lbls))
        num_self = dots[idx_n, lbls] - 1.0  # vì ||X_i|| = 1
        sum_self_sq = (norms_c[lbls] ** 2) - 2.0 * dots[idx_n, lbls] + 1.0
        den_self = np.sqrt(np.maximum(sum_self_sq, 1e-12))
        scores[idx_n, lbls] = num_self / den_self
        preds = np.argmax(scores, axis=1)
        return float(np.mean(preds == lbls))

    loocv_obs = _loocv_acc(labels_snd, class_sums, class_cnts)
    # 10.000 hoán vị nhãn sao (kiểm tra bằng chênh lệch intra-inter cosine + 10.000 cho nhanh và chính xác!)
    # Lưu ý: với 727 doc, tính ma trận tổng hợp 14×N bằng BLAS rất nhanh cho 10.000 lần?
    # Tính trace(L^T * sim_snd * L) / ... — dùng chính chỉ số intra - inter cosine cho 10.000 hoán vị nhãn!
    n_snd = len(labels_snd)
    obs_gap = intra_mean - inter_mean
    # Tính tổng intra từ một hoán vị nhãn bằng one-hot 14×N: sum(sim[same]) = sum_{c} L_c^T sim L_c - N
    ge_gap = 0
    sum_null_gap = 0.0
    n_same_pairs = int(np.sum(tri_mask & same_mask))
    n_diff_pairs = int(np.sum(tri_mask & (~same_mask)))
    tot_tri_sum = float(np.sum(sim_snd[tri_mask]))
    sim_snd32 = sim_snd.astype(np.float32)
    diag_sum = float(np.sum(np.diag(sim_snd32)))
    for _ in range(N_PERM_SEMANTIC):
        pl = rng.permutation(labels_snd)
        # Dùng bincount nhanh theo lớp
        intra_2 = 0.0
        for ci in range(14):
            idx_c = np.flatnonzero(pl == ci)
            intra_2 += float(np.sum(sim_snd32[np.ix_(idx_c, idx_c)]))
        intra_sum = 0.5 * (intra_2 - diag_sum)
        diff_sum = tot_tri_sum - intra_sum
        gap_p = (intra_sum / n_same_pairs) - (diff_sum / n_diff_pairs)
        sum_null_gap += gap_p
        if gap_p >= obs_gap - 1e-12:
            ge_gap += 1
    p_sem_gap = (ge_gap + 1) / (N_PERM_SEMANTIC + 1)

    # Đồng dạng xuyên 3 sách độc lập: Toàn Thư (Q1+Q2), Trung Châu (Q1), Tân Biên
    def _load_book_star_texts(paths_fields: list[tuple[str, str]]) -> dict[str, str]:
        buf: dict[str, list[str]] = {s: [] for s in CHINH_14}
        for rel_path, field in paths_fields:
            data = json.loads((ROOT / rel_path).read_text(encoding="utf-8"))
            for row in data["y"]:
                sc = row.get("sao")
                if sc not in STAR_CANON_TO_VI:
                    continue
                sv = STAR_CANON_TO_VI[sc]
                val = row.get(field)
                if isinstance(val, list):
                    buf[sv].extend(str(x) for x in val if x)
                elif val:
                    buf[sv].append(str(val))
        return {s: " ".join(buf[s]) for s in CHINH_14}

    bk_texts = {
        "ToanThu": _load_book_star_texts([("data/tu_vi/toan_thu_q1.json", "viet"), ("data/tu_vi/toan_thu_q2.json", "trich")]),
        "TrungChau": _load_book_star_texts([("data/tu_vi/trung_chau_q1.json", "viet")]),
        "TanBien": _load_book_star_texts([("data/tu_vi/tan_bien_cung.json", "loi")]),
    }
    all_42_docs = [bk_texts[b][s] for b in ("ToanThu", "TrungChau", "TanBien") for s in CHINH_14]
    v42, idf42 = _compute_idf(all_42_docs, min_df=2)
    X42, _ = build_tfidf_l2(all_42_docs, vocab=v42, idf=idf42)
    bk_vecs = {"ToanThu": X42[0:14], "TrungChau": X42[14:28], "TanBien": X42[28:42]}

    cross_book_align = {}
    for b1, b2 in (("ToanThu", "TrungChau"), ("ToanThu", "TanBien"), ("TrungChau", "TanBien")):
        C = bk_vecs[b1] @ bk_vecs[b2].T  # (14, 14)
        top1 = int(sum(int(np.argmax(C[i])) == i for i in range(14)))
        top3 = int(sum(i in np.argsort(-C[i])[:3] for i in range(14)))
        tr_obs = float(np.trace(C))
        off_mask = ~np.eye(14, dtype=bool)
        ge_tr = 0
        for _ in range(N_PERM_SEMANTIC):
            pi = rng.permutation(14)
            if float(np.sum(C[np.arange(14), pi])) >= tr_obs - 1e-12:
                ge_tr += 1
        cross_book_align[f"{b1}_vs_{b2}"] = {
            "diag_mean_cosine": round(tr_obs / 14.0, 4),
            "offdiag_mean_cosine": round(float(np.mean(C[off_mask])), 4),
            "top1_match": f"{top1}/14",
            "top1_pct": round(top1 / 14.0 * 100.0, 1),
            "top3_match": f"{top3}/14",
            "top3_pct": round(top3 / 14.0 * 100.0, 1),
            "p_trace_perm": round((ge_tr + 1) / (N_PERM_SEMANTIC + 1), 6),
        }

    # 7c-2. Tỷ lệ phủ mâu thuẫn cát–hung đồng thời trên 518.400 lá số
    tv_by_cuc = {c: {i: 0 for i in range(12)} for c in (2, 3, 4, 5, 6)}
    for c in (2, 3, 4, 5, 6):
        for d in range(1, 31):
            tv_by_cuc[c][lab1.tu_vi_closed_form(c, d)] += 1
    all_tuples = [(m, h, nam, g) for m in range(1, 13) for h in range(1, 13) for nam in range(60) for g in (0, 1)]
    n_workers = max(1, min(8, (os.cpu_count() or 2) - 2))
    chunks = [all_tuples[i::n_workers] for i in range(n_workers)]
    with ProcessPoolExecutor(max_workers=n_workers) as ex:
        parts = list(ex.map(_scan_contradiction_chunk, [(ch, tv_by_cuc) for ch in chunks]))
    tot_w = sum(p["total_w"] for p in parts)
    assert tot_w == 518_400
    s_cat_c = sum(p["has_cat_c"] for p in parts)
    s_ht_c = sum(p["has_ht_c"] for p in parts)
    s_both_c = sum(p["both_c"] for p in parts)
    s_cat_a = sum(p["has_cat_a"] for p in parts)
    s_ht_a = sum(p["has_ht_a"] for p in parts)
    s_both_a = sum(p["both_a"] for p in parts)

    # 7c-3. Khoảng cách Jaccard 20.000 cặp ngẫu nhiên & phép thử sụp đổ khi lệch giờ/lịch (4.000 mẫu)
    def _rand_birth_params(k: int) -> list[tuple[int, int, int, int, str]]:
        out = []
        for _ in range(k):
            m = int(rng.integers(1, 13))
            d = int(rng.integers(1, 31))
            h0 = int(rng.integers(0, 12))
            nam = int(rng.integers(0, 60))
            g = "nam" if int(rng.integers(0, 2)) == 0 else "nữ"
            out.append((m, d, h0, nam, g))
        return out

    def _chart_and_cach(m: int, d: int, h0: int, nam: int, g: str) -> tuple[dict, set[str], set[str]]:
        la = an_sao.cast_la_so(
            lunar_month=m, lunar_day=d, hour_branch=CHI_LIST[h0],
            year_stem=CAN_LIST[nam % 10], year_branch=CHI_LIST[nam % 12], gender=g,
        )
        res = cach_cuc_sach.ghep(la)
        tron = {x["ma"] for x in res if not x["bi_pha"]}
        all_s = {x["ma"] for x in res}
        return la, tron, all_s

    def _menh_main_set(la: dict) -> frozenset[str]:
        mi = la["menh_index"]
        return frozenset(s for s, b in la["chinh_tinh"].items() if b == mi)

    # Jaccard trên 20.000 cặp (lấy 4.000 lá độc lập -> ghép ngẫu nhiên 20.000 cặp để cực nhanh!)
    sample_4000 = _rand_birth_params(N_PERTURB_SAMPLES)
    s_vecs = np.empty((N_PERTURB_SAMPLES, 372), dtype=np.uint8)
    s_cach: list[set[str]] = []
    # Đồng thời chạy phép thử sụp đổ đầu vào trên chính 4.000 lá này
    hr_menh_changed = hr_jaccard_sum = hr_new_cnt_sum = 0.0
    dy_menh_changed = dy_jaccard_sum = dy_new_cnt_sum = 0.0
    hr_both_empty = dy_both_empty = 0
    for i, (m, d, h0, nam, g) in enumerate(sample_4000):
        la0, tron0, _ = _chart_and_cach(m, d, h0, nam, g)
        s_vecs[i] = _chart_feature_vec_372(la0)
        s_cach.append(tron0)
        m0 = _menh_main_set(la0)

        # Dịch giờ sinh + 1 chi
        la_h, tron_h, _ = _chart_and_cach(m, d, (h0 + 1) % 12, nam, g)
        if _menh_main_set(la_h) != m0:
            hr_menh_changed += 1
        u_h = tron0 | tron_h
        if u_h:
            hr_jaccard_sum += len(tron0 & tron_h) / len(u_h)
        else:
            hr_both_empty += 1
        hr_new_cnt_sum += len(tron_h)

        # Dịch ngày âm + 1 (nếu d==30 -> sang m+1, d=1; nếu m==12 -> sang nam+1)
        if d < 30:
            m2, d2, nam2 = m, d + 1, nam
        elif m < 12:
            m2, d2, nam2 = m + 1, 1, nam
        else:
            m2, d2, nam2 = 1, 1, (nam + 1) % 60
        la_d, tron_d, _ = _chart_and_cach(m2, d2, h0, nam2, g)
        if _menh_main_set(la_d) != m0:
            dy_menh_changed += 1
        u_d = tron0 | tron_d
        if u_d:
            dy_jaccard_sum += len(tron0 & tron_d) / len(u_d)
        else:
            dy_both_empty += 1
        dy_new_cnt_sum += len(tron_d)

    # 20.000 cặp Jaccard ngẫu nhiên
    ia = rng.integers(0, N_PERTURB_SAMPLES, size=N_JACCARD_PAIRS)
    ib = rng.integers(0, N_PERTURB_SAMPLES, size=N_JACCARD_PAIRS)
    same = ia == ib
    ib[same] = (ib[same] + 1) % N_PERTURB_SAMPLES
    A = s_vecs[ia].astype(np.int16)
    B = s_vecs[ib].astype(np.int16)
    inter_v = np.sum(A & B, axis=1)
    union_v = np.sum(A | B, axis=1)
    jacc_dist_vec = 1.0 - (inter_v / union_v)

    cach_jacc_dists = []
    for x, y in zip(ia.tolist(), ib.tolist()):
        sx, sy = s_cach[x], s_cach[y]
        u = sx | sy
        if u:
            cach_jacc_dists.append(1.0 - len(sx & sy) / len(u))

    return {
        "runtime_sec": round(time.perf_counter() - t0, 2),
        "di_ban_101": {
            "total": total_db,
            "counts": dict(counts),
            "pcts": {k: round(v / total_db * 100.0, 2) for k, v in counts.items()},
            "examples": dict(examples),
        },
        "q4_and_school_divergence": {
            "q4_total_lines": len(q4_lines),
            "q4_top_10_star_mentions": dict(sorted(q4_mentions.items(), key=lambda kv: -kv[1])[:10]),
            "divergence_on_518400_charts": {
                "hoa_linh_TT_fixed_vs_engine_pct": round(hl_tt_vs_eng / 518_400 * 100.0, 2),
                "hoa_linh_TanBien_vs_engine_pct": round(hl_tb_vs_eng / 518_400 * 100.0, 2),
                "hoa_linh_DangSon_vs_engine_pct": round(hl_ds_vs_eng / 518_400 * 100.0, 2),
                "khoi_viet_TT_vs_TanBien_pct": round(kv_tt_vs_tb / 518_400 * 100.0, 2),
            },
        },
        "semantic_specificity": {
            "n_permutations": N_PERM_SEMANTIC,
            "sao_noi_dung": {
                "n_docs": int(n_snd),
                "vocab_size": len(vocab_snd),
                "mean_intra_star_cosine": round(intra_mean, 4),
                "mean_inter_star_cosine": round(inter_mean, 4),
                "gap_obs": round(obs_gap, 4),
                "null_mean_gap": round(sum_null_gap / N_PERM_SEMANTIC, 6),
                "p_perm": round(p_sem_gap, 6),
                "loocv_accuracy": round(loocv_obs, 4),
                "loocv_random_baseline": round(1.0 / 14.0, 4),
            },
            "cross_book_alignment": cross_book_align,
        },
        "contradiction_and_perturbation": {
            "total_charts": tot_w,
            "has_cat_complete_pct": round(s_cat_c / tot_w * 100.0, 2),
            "has_hung_or_trung_complete_pct": round(s_ht_c / tot_w * 100.0, 2),
            "both_cat_and_hung_trung_complete_pct": round(s_both_c / tot_w * 100.0, 2),
            "has_cat_including_broken_pct": round(s_cat_a / tot_w * 100.0, 2),
            "has_hung_or_trung_including_broken_pct": round(s_ht_a / tot_w * 100.0, 2),
            "both_cat_and_hung_trung_including_broken_pct": round(s_both_a / tot_w * 100.0, 2),
            "pairwise_jaccard_20k": {
                "chart_372bit_mean_jaccard_distance": round(float(np.mean(jacc_dist_vec)), 4),
                "cach_cuc_mean_jaccard_distance": round(float(np.mean(cach_jacc_dists)), 4),
                "n_nonempty_cach_pairs": len(cach_jacc_dists),
            },
            "perturbation": {
                "n_samples": N_PERTURB_SAMPLES,
                "shift_hour_plus_1": {
                    "menh_main_stars_changed_pct": round(hr_menh_changed / N_PERTURB_SAMPLES * 100.0, 2),
                    "mean_cach_cuc_jaccard_similarity": round(hr_jaccard_sum / (N_PERTURB_SAMPLES - hr_both_empty), 4),
                    "mean_complete_cach_on_wrong_chart": round(hr_new_cnt_sum / N_PERTURB_SAMPLES, 3),
                },
                "shift_lunar_day_plus_1": {
                    "menh_main_stars_changed_pct": round(dy_menh_changed / N_PERTURB_SAMPLES * 100.0, 2),
                    "mean_cach_cuc_jaccard_similarity": round(dy_jaccard_sum / (N_PERTURB_SAMPLES - dy_both_empty), 4),
                    "mean_complete_cach_on_wrong_chart": round(dy_new_cnt_sum / N_PERTURB_SAMPLES, 3),
                },
            },
        },
    }


def run_all() -> dict[str, Any]:
    t0 = time.perf_counter()
    e4 = experiment_4_closed_algebra_and_info_theory()
    e5 = experiment_5_astronomy_jpl_and_calendar_traps()
    e6 = experiment_6_brightness_svd_and_tu_hoa_deep()
    e7 = experiment_7_philology_and_barnum_specificity()
    return {
        "meta": {
            "title": "Số liệu thực chứng Đợt 2 — Viện Tử Vi Thực Chứng (yi-tu-vi)",
            "generated_at_date": "2026-12-28",
            "seed": SEED,
            "total_runtime_sec": round(time.perf_counter() - t0, 2),
        },
        "experiment_4": e4,
        "experiment_5": e5,
        "experiment_6": e6,
        "experiment_7": e7,
    }


def main() -> int:
    res = run_all()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    e4, e5, e6, e7 = res["experiment_4"], res["experiment_5"], res["experiment_6"], res["experiment_7"]
    print(f"=== XONG ĐỢT 2 ({res['meta']['total_runtime_sec']}s) -> {OUT_JSON.relative_to(ROOT)} ===")
    print(f"[TN4] Nạp Âm Cục đóng sai: {len(e4['cuc_closed_form']['mismatches'])}/120 | "
          f"Tầng 5: {e4['info_theory_5_tiers'][-1]['n_distinct_states']}/518400 "
          f"({e4['info_theory_5_tiers'][-1]['entropy_bits']} / {e4['info_theory_5_tiers'][-1]['max_possible_bits']} bit)")
    print(f"[TN5] Chu kỳ Mộc={e5['astronomical_cycles']['jupiter_period_years']}y, "
          f"Thổ={e5['astronomical_cycles']['saturn_period_years']}y, "
          f"3×giao hội={e5['astronomical_cycles']['three_synodic_cycles_years']}y | "
          f"Pha Trăng MAE={e5['astronomical_cycles']['lunar_phase_mae_deg']}°")
    print(f"[TN5] VN vs CN lệch {e5['vn_vs_cn_calendar_diff']['days_any_diff']}/{e5['n_days_1900_2050']} ngày "
          f"({e5['vn_vs_cn_calendar_diff']['days_any_diff_pct']}%), "
          f"nhảy khuôn={e5['vn_vs_cn_calendar_diff']['slots_661824_khuon_changed_pct']}%, "
          f"lệch Tết={e5['vn_vs_cn_calendar_diff']['tet_diff_count']} năm")
    print(f"[TN5] Lịch sử 1900–2050 vs 518.400: TVD(144 khuôn)={e5['historical_vs_uniform_518400']['khuon_144_tvd']}, "
          f"maxΔ={e5['historical_vs_uniform_518400']['khuon_144_max_rel_diff_pct']}%")
    print(f"[TN5] Đồng hồ vs TST 1943–1975 HCM={e5['clock_vs_true_solar_time']['period_1943_1975']['ho chi minh']['changed_hour_or_day_pct']}%, "
          f"1976–2025 Đà Nẵng={e5['clock_vs_true_solar_time']['period_1976_2025']['da nang']['changed_hour_or_day_pct']}%")
    for bk in ("TT_161", "TB_168", "TC_168"):
        sv = e6["svd_12_non_lum"][bk]
        print(f"[TN6] SVD {bk}: s1={sv['s1_var_share']} (p={sv['p_s1']}), s1+s2={sv['s1_s2_var_share']} (p={sv['p_s1_s2']})")
    print(f"[TN6] Fisher TB vs TC p_gt={e6['tan_bien_smoothing_fisher']['TB_vs_TC']['p_greater']}, "
          f"TB vs TT p_gt={e6['tan_bien_smoothing_fisher']['TB_vs_TT']['p_greater']}")
    print(f"[TN7] Dị bản 101: {e7['di_ban_101']['counts']}")
    print(f"[TN7] Ngữ nghĩa LOOCV={e7['semantic_specificity']['sao_noi_dung']['loocv_accuracy']} "
          f"(baseline=0.0714, p={e7['semantic_specificity']['sao_noi_dung']['p_perm']})")
    print(f"[TN7] Phủ cả Cát & Hung/Trung (trọn): {e7['contradiction_and_perturbation']['both_cat_and_hung_trung_complete_pct']}% | "
          f"Lệch giờ +1: đổi Mệnh {e7['contradiction_and_perturbation']['perturbation']['shift_hour_plus_1']['menh_main_stars_changed_pct']}%, "
          f"Jaccard cách cục={e7['contradiction_and_perturbation']['perturbation']['shift_hour_plus_1']['mean_cach_cuc_jaccard_similarity']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
