# -*- coding: utf-8 -*-
"""Lõi Tháp Đồng Nguyên 12 Tầng × Vòng 12 Góc Tham Chiếu cho `yi-chronos` (Chặng 1, 0-LLM).

Thuần thư viện chuẩn Python 3.12+ (0 thư viện ngoài):
- 6 bảng SQLite song song bảng cũ (`PRAGMA foreign_keys = ON`, không chạm bảng cũ).
- Sổ đăng ký Vòng 12 Góc (`3 Trục × 4 Góc = 12 Trường Phái`, khép bằng `nhan_tuong_hoc` tại `t_now`).
- Cổng bản quyền thương mại fail-closed (chặn `CC-BY-NC*`, `ZONE_B*`, `INTERNAL*`, rỗng).
- Bộ giải AST vị từ khai báo (`evaluate_rule_ast`) fail-closed thay thế tệp Python viết tay từng cuốn.
- Bộ định tuyến thay lõi sống 3 bậc (`route_progressive_reading`: `1 vào - 1 nghỉ`).
- Chốt chặn chất lượng đơn điệu (`verify_monotonic_ratchet`: bắt buộc `After >= Before`).
- Bộ dựng sơ đồ hình tượng SVG thông số hóa 0-LLM (`render_image_schema_svg`, màu Sơn Mài / Giấy Dó).
"""
from __future__ import annotations

import html
import json
import math
import sqlite3
import textwrap
import time
from types import MappingProxyType
from typing import Any, Mapping, Sequence

EPISTEMIC_TIERS: tuple[str, ...] = (
    "TIER_A_DERIVABLE",
    "TIER_B_MEASURED_CORPUS",
    "TIER_C_HERITAGE_CONSENSUS",
    "TIER_D_AXIOM_UNPROVEN",
)

ROOT_RELATIONS: tuple[str, ...] = (
    "DONG_DANG",
    "SINH_TA",
    "TA_SINH",
    "KHAC_TA",
    "TA_KHAC",
)

KHI_VECTORS: tuple[str, ...] = (
    "HOI_TU",
    "PHAT_TAN",
    "XUNG_KICH",
    "KIM_GIU",
    "CHUYEN_HOA",
)

RHETORIC_OPERATORS: tuple[str, ...] = (
    "TINH_LUOC",
    "HO_VAN",
    "DOI_NGAU_BIEN_PHAP",
    "TA_TUONG_NGON_LY",
    "CU_DAU_DA_NGHIA",
    "CA_QUYET_KHOA_VAN",
    "TIEN_HAU_TUONG_PHAN",
)

IMAGE_SCHEMA_TYPES: tuple[str, ...] = (
    "FORCE_VECTOR_FIELD",
    "PHASE_WAVE_12",
    "CONTAINER_BOUNDARY",
    "BALANCE_FULCRUM",
    "ROOT_BRANCH_FLOW",
    "OBSERVER_MIRROR",
)

COMMERCIAL_CLEAN_LICENSES: frozenset[str] = frozenset(
    {"PUBLIC-DOMAIN", "CC0-1.0", "CC-BY-4.0", "MIT", "Apache-2.0", "ISC"}
)

TWELVE_REFERENCE_ANGLES: tuple[dict[str, Any], ...] = (
    {
        "axis_id": "TRUC_1_MENH_LY_T0",
        "label_vi": "Mệnh lý khởi sinh (Bản đồ cấu trúc lúc chào đời)",
        "schools": ("bat_tu", "tu_vi", "ha_lac", "thiet_ban"),
    },
    {
        "axis_id": "TRUC_2_CHIEM_SU_TQ",
        "label_vi": "Chiêm sự biến dịch (Cắt lát sự việc lúc vừa động)",
        "schools": ("chu_dich", "mai_hoa", "luc_hao", "ky_mon"),
    },
    {
        "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
        "label_vi": "Thực tại hiện trường (Thiên · Địa · Nội thân · Ngoại tướng đang sống)",
        "schools": ("hoang_cuc", "phong_thuy", "dong_y_van_khi", "nhan_tuong_hoc"),
    },
)

SCHOOL_PROJECTION_REGISTRY: Mapping[str, dict[str, Any]] = MappingProxyType(
    {
        "bat_tu": {
            "label_vi": "Bát Tự (Tử Bình)",
            "axis_id": "TRUC_1_MENH_LY_T0",
            "mode": "MENH_LY",
            "coordinate_system": "4 trụ thời gian quanh Nhật Chủ (Can ngày) × Âm/Dương",
            "projections": {
                "DONG_DANG": "Tỷ Kiên / Kiếp Tài",
                "SINH_TA": "Chính Ấn / Thiên Ấn",
                "TA_SINH": "Thực Thần / Thương Quan",
                "KHAC_TA": "Chính Quan / Thất Sát",
                "TA_KHAC": "Chính Tài / Thiên Tài",
            },
            "isolation_rule": "Bắt buộc kiểm ngưỡng đảo chiều phi tuyến (vượng cực >= 80% nêu song song hai nhà, không tự đổi dụng thần theo ADR-0042).",
        },
        "tu_vi": {
            "label_vi": "Tử Vi Đẩu Số",
            "axis_id": "TRUC_1_MENH_LY_T0",
            "mode": "MENH_LY",
            "coordinate_system": "2 vòng cứng 14 chính tinh (144 khuôn) × 12 cung × Tứ Hóa",
            "projections": {
                "DONG_DANG": "Đồng khí / Miếu vượng bản vị",
                "SINH_TA": "Tam hợp tương sinh / Hóa Lộc-Khoa",
                "TA_SINH": "Phát dụng / Hóa Quyền",
                "KHAC_TA": "Xung chiếu sát tinh / Hóa Kỵ",
                "TA_KHAC": "Đế / Tướng / Ấn chế hóa",
            },
            "isolation_rule": "Bảng độ sáng và Tứ Hóa khóa riêng theo từng phái (Tân Biên / Toàn Thư / Trung Châu).",
        },
        "ha_lac": {
            "label_vi": "Bát Tự Hà Lạc",
            "axis_id": "TRUC_1_MENH_LY_T0",
            "mode": "MENH_LY",
            "coordinate_system": "Tiên Thiên / Hậu Thiên quẻ từ Can Chi sinh & Nguyên Đường",
            "projections": {
                "DONG_DANG": "Bình hòa hào",
                "SINH_TA": "Được trợ khí",
                "TA_SINH": "Phát lộ tài năng",
                "KHAC_TA": "Thử thách rèn lực",
                "TA_KHAC": "Quản trị hoàn cảnh",
            },
            "isolation_rule": "Quẻ lập theo số Hà Lạc riêng, không trộn cách gieo Mai Hoa.",
        },
        "thiet_ban": {
            "label_vi": "Thiết Bản Thần Số",
            "axis_id": "TRUC_1_MENH_LY_T0",
            "mode": "MENH_LY",
            "coordinate_system": "Khảo khắc + Điều văn theo vị trí bản in gốc",
            "projections": {
                "DONG_DANG": "Ứng nhịp bình",
                "SINH_TA": "Trợ duyên",
                "TA_SINH": "Xuất lực",
                "KHAC_TA": "Cảnh tỉnh biến",
                "TA_KHAC": "Chủ động hóa",
            },
            "isolation_rule": "Mỗi số điều văn khóa cứng đúng vị trí bản in gốc (ADR-0013); chưa đủ bảng nạp quái thì không bịa số.",
        },
        "chu_dich": {
            "label_vi": "Chu Dịch",
            "axis_id": "TRUC_2_CHIEM_SU_TQ",
            "mode": "CHIEM_SU",
            "coordinate_system": "64 quẻ × 6 hào vị (Tiên Thiên / Hậu Thiên)",
            "projections": {
                "DONG_DANG": "Tỷ hòa hào vị",
                "SINH_TA": "Tương ứng thừa",
                "TA_SINH": "Phát tiết hành",
                "KHAC_TA": "Trở lực nghịch vị",
                "TA_KHAC": "Chế ngự hiểm",
            },
            "isolation_rule": "Không trộn danh pháp sao Tử Vi hay Thập Thần vào lời quẻ.",
        },
        "mai_hoa": {
            "label_vi": "Mai Hoa Dịch Số",
            "axis_id": "TRUC_2_CHIEM_SU_TQ",
            "mode": "CHIEM_SU",
            "coordinate_system": "2 quái Thể–Dụng + Hào động + Ngoại ứng thời điểm",
            "projections": {
                "DONG_DANG": "Tỷ hòa (Thể Dụng đồng hành)",
                "SINH_TA": "Dụng sinh Thể (tiến ích)",
                "TA_SINH": "Thể sinh Dụng (tiết hao)",
                "KHAC_TA": "Dụng khắc Thể (áp lực)",
                "TA_KHAC": "Thể khắc Dụng (cầm quyền)",
            },
            "isolation_rule": "Cấm đọc rời dấu ngoài khỏi Thể–Dụng (Thập Ứng); hội đồng chỉ gieo khi khách chọn môn (ADR-0044).",
        },
        "luc_hao": {
            "label_vi": "Lục Hào (Kinh Phòng Nạp Giáp)",
            "axis_id": "TRUC_2_CHIEM_SU_TQ",
            "mode": "CHIEM_SU",
            "coordinate_system": "6 hào Nạp Giáp quanh Thế–Ứng & Nguyệt Kiến / Nhật Thần",
            "projections": {
                "DONG_DANG": "Huynh Đệ",
                "SINH_TA": "Phụ Mẫu",
                "TA_SINH": "Tử Tôn",
                "KHAC_TA": "Quan Quỷ",
                "TA_KHAC": "Thê Tài",
            },
            "isolation_rule": "Giữ riêng bảng Bát Cung / Lục Thân, không gán vào Mai Hoa.",
        },
        "ky_mon": {
            "label_vi": "Kỳ Môn Độn Giáp",
            "axis_id": "TRUC_2_CHIEM_SU_TQ",
            "mode": "CHIEM_SU",
            "coordinate_system": "9 cung Lạc Thư Hậu Thiên (Thiên/Địa bàn, Bát Môn, Cửu Tinh, Bát Thần)",
            "projections": {
                "DONG_DANG": "Tỷ hòa cung–môn",
                "SINH_TA": "Môn/Cung sinh Khách-Chủ",
                "TA_SINH": "Sinh xuất hao khí",
                "KHAC_TA": "Bức khắc / Bế tắc",
                "TA_KHAC": "Chế phục nắm thế",
            },
            "isolation_rule": "Đọc theo bàn không-thời gian theo khắc, không trộn cung Tử Vi.",
        },
        "hoang_cuc": {
            "label_vi": "Hoàng Cực Kinh Thế",
            "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
            "mode": "VU_TRU_CHU_KY",
            "coordinate_system": "Tiên Thiên 64 quẻ × Nguyên–Hội–Vận–Thế",
            "projections": {
                "DONG_DANG": "Đồng khí",
                "SINH_TA": "Thuận trưởng",
                "TA_SINH": "Dẫn xuất",
                "KHAC_TA": "Tiêu giảm",
                "TA_KHAC": "Điều tiết",
            },
            "isolation_rule": "Giữ lăng kính Quan Vật thịnh suy, không ép thành lá số cá nhân.",
        },
        "phong_thuy": {
            "label_vi": "Phong Thủy (Loan đầu / Lý khí)",
            "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
            "mode": "KHONG_GIAN",
            "coordinate_system": "Địa hình Loan đầu + phương vị Lạc Thư / Bát Trạch / Huyền Không",
            "projections": {
                "DONG_DANG": "Vượng khí đồng cung",
                "SINH_TA": "Sinh khí bồi đắp",
                "TA_SINH": "Thoát khí cần tụ",
                "KHAC_TA": "Sát khí xung trực",
                "TA_KHAC": "Chế sát dẫn dòng",
            },
            "isolation_rule": "Luôn xét đồng thời hình thể thực địa và khí thời điểm.",
        },
        "dong_y_van_khi": {
            "label_vi": "Đông Y Vận Khí",
            "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
            "mode": "SINH_HOC",
            "coordinate_system": "Ngũ vận Lục khí × 5 Tạng / 6 Phủ theo tiết khí thực",
            "projections": {
                "DONG_DANG": "Tạng phủ bình hòa",
                "SINH_TA": "Mẫu sinh tử bồi bổ",
                "TA_SINH": "Tử đạo mẫu tiết thực",
                "KHAC_TA": "Tương thừa / vũ gây lệch",
                "TA_KHAC": "Tương khắc giữ ngưỡng",
            },
            "isolation_rule": "Chỉ cung cấp khung nhận thức nhịp sinh học, không thay chẩn đoán y khoa.",
        },
        "nhan_tuong_hoc": {
            "label_vi": "Nhân Tướng Học (Hình · Khí · Thần · Thanh · Tâm Tướng)",
            "axis_id": "TRUC_3_HIEN_TRUONG_TNOW",
            "mode": "NHAN_TUONG_HIEN_TRUONG",
            "coordinate_system": "Tam Đình × Ngũ Quan × Ngũ Hành Hình–Khí–Thần–Thanh–Tâm (hiện trường lúc xem)",
            "projections": {
                "DONG_DANG": "Hình–Khí–Thần hợp nhất",
                "SINH_TA": "Tâm dưỡng Thần, Thần định Khí",
                "TA_SINH": "Thần phát ra Thanh & Ngôn hành",
                "KHAC_TA": "Hình cục đới khắc / Lộ thần tán khí",
                "TA_KHAC": "Thần chế Hình / Tâm chuyển Tướng",
            },
            "isolation_rule": (
                "Khóa thứ bậc Hình < Khí < Thần < Tâm; cấm kỳ thị ngoại hình bẩm sinh, "
                "cấm phán định mệnh sang hèn từ nét mặt tĩnh, cấm lưu dữ liệu sinh trắc PII ra kho công khai."
            ),
        },
    }
)

COSMOLOGY_ROOT_SEEDS: tuple[dict[str, Any], ...] = (
    {
        "root_id": "ROOT_CYCLE",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "Chu kỳ quay thật (29,53d trăng · 365,24d năm · trễ nhiệt 20–25d)",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "Chu kỳ thiên văn thực nghiệm làm nền cho 12 tháng, 24 tiết khí và năm can chi.",
    },
    {
        "root_id": "ROOT_POLARITY",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "Hai nửa âm–dương & 12 quẻ tiêu tức đi trước ánh sáng (r = 0,99)",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "Suy từ độ dài ban ngày & pha nhiệt mùa theo vĩ độ Bắc bán cầu.",
    },
    {
        "root_id": "ROOT_BINARY",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "Chia đôi nhị phân 1 → 2 → 4 → 8 → 64 (Z_2^6)",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "Mỗi hào mang 1 bit âm/dương; 6 hào phủ trọn 64 trạng thái.",
    },
    {
        "root_id": "ROOT_FIVE_PHASES",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "5 vector pha Ngũ hành Z_5 (sinh–khắc–chế–hóa + phản khắc cực biên)",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "Phép cộng bước +1 (sinh) và +2 (khắc) trên vòng 5 trạng thái.",
    },
    {
        "root_id": "ROOT_D12_MOD60",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "Đối xứng D_12 (Xung 180°, Tam hợp 120°, Hợp/Hại gương) & BCNN(10,12)=60",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "10 Thiên Can × 12 Địa Chi ghép chẵn lẻ tạo 60 hoa giáp khép kín.",
    },
    {
        "root_id": "ROOT_FRACTAL_SCALE",
        "kind": "DERIVABLE_ROOT",
        "label_vi": "Đồng dạng đa quy mô (12·30·12·30 / năm–tháng–ngày–giờ)",
        "epistemic_tier": "TIER_A_DERIVABLE",
        "formula_note": "Cùng một bộ toán tử pha áp dụng xuyên nhiều bậc thời gian.",
    },
    {
        "root_id": "AXIOM_ISOMORPHISM",
        "kind": "UNPROVEN_AXIOM",
        "label_vi": "Tiên đề Functor đồng dạng: cấu trúc thời điểm sinh/động tương ứng cấu trúc Tính (tương ứng ≠ nhân quả định mệnh)",
        "epistemic_tier": "TIER_D_AXIOM_UNPROVEN",
        "formula_note": "Ranh giới trung thực bắt buộc: không được trình bày như định luật nhân quả đã chứng minh.",
    },
)

STRATA12_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS cosmology_roots (
  root_id TEXT PRIMARY KEY,
  kind TEXT NOT NULL CHECK (kind IN ('DERIVABLE_ROOT', 'UNPROVEN_AXIOM')),
  label_vi TEXT NOT NULL,
  epistemic_tier TEXT NOT NULL CHECK (epistemic_tier IN (
    'TIER_A_DERIVABLE', 'TIER_B_MEASURED_CORPUS', 'TIER_C_HERITAGE_CONSENSUS', 'TIER_D_AXIOM_UNPROVEN'
  )),
  formula_note TEXT NOT NULL,
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS wiki_monographs (
  monograph_id INTEGER PRIMARY KEY AUTOINCREMENT,
  slug TEXT NOT NULL UNIQUE,
  kind TEXT NOT NULL CHECK (kind IN (
    'CONCEPT', 'PRINCIPLE', 'RHETORIC_PATTERN', 'SCHOOL_DEBATE', 'AUTHOR_DOSSIER', 'HISTORICAL_CASE'
  )),
  school TEXT NOT NULL,
  title_vi TEXT NOT NULL,
  title_zh TEXT,
  cts_urn TEXT NOT NULL,
  source_license_spdx TEXT NOT NULL CHECK (length(trim(source_license_spdx)) > 0),
  epistemic_tier TEXT NOT NULL CHECK (epistemic_tier IN (
    'TIER_A_DERIVABLE', 'TIER_B_MEASURED_CORPUS', 'TIER_C_HERITAGE_CONSENSUS', 'TIER_D_AXIOM_UNPROVEN'
  )),
  rhetoric_operators_json TEXT NOT NULL DEFAULT '[]',
  source_quote_zh TEXT NOT NULL,
  summary_vi TEXT NOT NULL,
  replaces_legacy_ids_json TEXT NOT NULL DEFAULT '[]',
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published')),
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS discourse_claims (
  claim_id TEXT PRIMARY KEY,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id) ON DELETE CASCADE,
  claim_type TEXT NOT NULL CHECK (claim_type IN (
    'QUESTION', 'CLAIM', 'EVIDENCE', 'CONTEXT', 'COUNTER', 'REVERSAL_BOUNDARY'
  )),
  school TEXT NOT NULL,
  statement_vi TEXT NOT NULL,
  source_urn TEXT,
  source_quote_zh TEXT,
  epistemic_tier TEXT NOT NULL CHECK (epistemic_tier IN (
    'TIER_A_DERIVABLE', 'TIER_B_MEASURED_CORPUS', 'TIER_C_HERITAGE_CONSENSUS', 'TIER_D_AXIOM_UNPROVEN'
  )),
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS discourse_edges (
  edge_id INTEGER PRIMARY KEY AUTOINCREMENT,
  from_claim_id TEXT NOT NULL REFERENCES discourse_claims(claim_id) ON DELETE CASCADE,
  to_claim_id TEXT NOT NULL REFERENCES discourse_claims(claim_id) ON DELETE CASCADE,
  relation TEXT NOT NULL CHECK (relation IN (
    'SUPPORTS', 'QUALIFIES', 'OPPOSES', 'REVERSES_UNDER',
    'DERIVED_FROM_AXIOM', 'ISOMORPHIC_WITH'
  )),
  rationale_vi TEXT,
  UNIQUE(from_claim_id, to_claim_id, relation)
);

CREATE TABLE IF NOT EXISTS image_schemas (
  schema_id INTEGER PRIMARY KEY AUTOINCREMENT,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id) ON DELETE CASCADE,
  schema_type TEXT NOT NULL CHECK (schema_type IN (
    'FORCE_VECTOR_FIELD', 'PHASE_WAVE_12', 'CONTAINER_BOUNDARY',
    'BALANCE_FULCRUM', 'ROOT_BRANCH_FLOW', 'OBSERVER_MIRROR'
  )),
  title_vi TEXT NOT NULL,
  source_image_vi TEXT NOT NULL,
  nodes_json TEXT NOT NULL,
  vectors_json TEXT NOT NULL,
  structural_mappings_json TEXT NOT NULL,
  rendered_svg TEXT,
  updated_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS compiled_rule_cards (
  card_id TEXT PRIMARY KEY,
  monograph_id INTEGER NOT NULL REFERENCES wiki_monographs(monograph_id) ON DELETE CASCADE,
  school TEXT NOT NULL,
  cts_urn TEXT NOT NULL,
  root_principle_id TEXT NOT NULL REFERENCES cosmology_roots(root_id),
  root_relation TEXT CHECK (root_relation IN ('DONG_DANG', 'SINH_TA', 'TA_SINH', 'KHAC_TA', 'TA_KHAC')),
  khi_vector TEXT CHECK (khi_vector IN ('HOI_TU', 'PHAT_TAN', 'XUNG_KICH', 'KIM_GIU', 'CHUYEN_HOA')),
  epistemic_tier TEXT NOT NULL CHECK (epistemic_tier IN (
    'TIER_A_DERIVABLE', 'TIER_B_MEASURED_CORPUS', 'TIER_C_HERITAGE_CONSENSUS', 'TIER_D_AXIOM_UNPROVEN'
  )),
  when_ast_json TEXT NOT NULL,
  unless_reversal_ast_json TEXT,
  primary_statement_vi TEXT NOT NULL,
  reversed_statement_vi TEXT,
  why_root_vi TEXT NOT NULL,
  replaces_legacy_atom_ids_json TEXT NOT NULL DEFAULT '[]',
  source_license_spdx TEXT NOT NULL CHECK (length(trim(source_license_spdx)) > 0),
  exact_span_verified INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'reviewed', 'published')),
  updated_at INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_compiled_rule_cards_school_status
  ON compiled_rule_cards(school, status);
CREATE INDEX IF NOT EXISTS idx_wiki_monographs_school_status
  ON wiki_monographs(school, status);
"""


def is_commercial_clean_license(spdx: str | None) -> bool:
    """Fail-closed: chỉ trả True khi mã giấy phép SPDX đã dọn trắng nằm trong danh sách sạch thương mại."""
    if not isinstance(spdx, str):
        return False
    return spdx.strip() in COMMERCIAL_CLEAN_LICENSES


def project_root_relation(
    root_relation: str,
    schools: Sequence[str] | None = None,
) -> dict[str, dict[str, str]]:
    """Chiếu 1 quan hệ gốc sang danh pháp cô lập của từng trường phái trong vòng 12 góc."""
    if root_relation not in ROOT_RELATIONS:
        raise ValueError(f"Quan hệ gốc không hợp lệ: {root_relation!r}")
    targets = tuple(schools) if schools is not None else tuple(SCHOOL_PROJECTION_REGISTRY.keys())
    out: dict[str, dict[str, str]] = {}
    for s in targets:
        meta = SCHOOL_PROJECTION_REGISTRY.get(s)
        if not meta:
            raise ValueError(f"Trường phái không nằm trong sổ đăng ký 12 góc: {s!r}")
        out[s] = {
            "label_vi": meta["label_vi"],
            "axis_id": meta["axis_id"],
            "term": meta["projections"][root_relation],
            "isolation_rule": meta["isolation_rule"],
        }
    return out


def init_strata12_schema(conn: sqlite3.Connection) -> None:
    """Khởi tạo 6 bảng Tháp 12 Tầng song song với các bảng cũ (bật `foreign_keys = ON`)."""
    conn.execute("PRAGMA foreign_keys = ON")
    conn.executescript(STRATA12_SCHEMA_SQL)
    conn.commit()


def seed_cosmology_roots(conn: sqlite3.Connection, *, now: int | None = None) -> int:
    """Nạp 6 gốc toán/thiên văn `TIER_A` + 1 tiên đề `TIER_D` (idempotent)."""
    ts = int(time.time() if now is None else now)
    conn.execute("PRAGMA foreign_keys = ON")
    for row in COSMOLOGY_ROOT_SEEDS:
        conn.execute(
            """
            INSERT INTO cosmology_roots (root_id, kind, label_vi, epistemic_tier, formula_note, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(root_id) DO UPDATE SET
              kind = excluded.kind,
              label_vi = excluded.label_vi,
              epistemic_tier = excluded.epistemic_tier,
              formula_note = excluded.formula_note,
              updated_at = excluded.updated_at
            """,
            (
                row["root_id"],
                row["kind"],
                row["label_vi"],
                row["epistemic_tier"],
                row["formula_note"],
                ts,
            ),
        )
    conn.commit()
    return len(COSMOLOGY_ROOT_SEEDS)


def upsert_monograph(
    conn: sqlite3.Connection,
    monograph: Mapping[str, Any],
    *,
    now: int | None = None,
) -> int:
    """Thêm hoặc cập nhật 1 chuyên khảo Wiki và trả về `monograph_id`."""
    ts = int(time.time() if now is None else now)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(
        """
        INSERT INTO wiki_monographs (
          slug, kind, school, title_vi, title_zh, cts_urn, source_license_spdx,
          epistemic_tier, rhetoric_operators_json, source_quote_zh, summary_vi,
          replaces_legacy_ids_json, status, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(slug) DO UPDATE SET
          kind = excluded.kind,
          school = excluded.school,
          title_vi = excluded.title_vi,
          title_zh = excluded.title_zh,
          cts_urn = excluded.cts_urn,
          source_license_spdx = excluded.source_license_spdx,
          epistemic_tier = excluded.epistemic_tier,
          rhetoric_operators_json = excluded.rhetoric_operators_json,
          source_quote_zh = excluded.source_quote_zh,
          summary_vi = excluded.summary_vi,
          replaces_legacy_ids_json = excluded.replaces_legacy_ids_json,
          status = excluded.status,
          updated_at = excluded.updated_at
        """,
        (
            monograph["slug"],
            monograph["kind"],
            monograph["school"],
            monograph["title_vi"],
            monograph.get("title_zh"),
            monograph["cts_urn"],
            monograph["source_license_spdx"],
            monograph["epistemic_tier"],
            json.dumps(list(monograph.get("rhetoric_operators") or ()), ensure_ascii=False),
            monograph["source_quote_zh"],
            monograph["summary_vi"],
            json.dumps(list(monograph.get("replaces_legacy_ids") or ()), ensure_ascii=False),
            monograph.get("status", "draft"),
            ts,
        ),
    )
    row = conn.execute(
        "SELECT monograph_id FROM wiki_monographs WHERE slug = ?",
        (monograph["slug"],),
    ).fetchone()
    conn.commit()
    if row is None:
        raise RuntimeError(f"Không lấy được monograph_id cho slug={monograph['slug']!r}")
    return int(row[0])


def upsert_compiled_rule_card(
    conn: sqlite3.Connection,
    card: Mapping[str, Any],
    monograph_id: int,
    *,
    now: int | None = None,
) -> str:
    """Thêm hoặc cập nhật 1 thẻ vị từ khả tính (`CompiledRuleCard`)."""
    ts = int(time.time() if now is None else now)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute(
        """
        INSERT INTO compiled_rule_cards (
          card_id, monograph_id, school, cts_urn, root_principle_id,
          root_relation, khi_vector, epistemic_tier, when_ast_json,
          unless_reversal_ast_json, primary_statement_vi, reversed_statement_vi,
          why_root_vi, replaces_legacy_atom_ids_json, source_license_spdx,
          exact_span_verified, status, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(card_id) DO UPDATE SET
          monograph_id = excluded.monograph_id,
          school = excluded.school,
          cts_urn = excluded.cts_urn,
          root_principle_id = excluded.root_principle_id,
          root_relation = excluded.root_relation,
          khi_vector = excluded.khi_vector,
          epistemic_tier = excluded.epistemic_tier,
          when_ast_json = excluded.when_ast_json,
          unless_reversal_ast_json = excluded.unless_reversal_ast_json,
          primary_statement_vi = excluded.primary_statement_vi,
          reversed_statement_vi = excluded.reversed_statement_vi,
          why_root_vi = excluded.why_root_vi,
          replaces_legacy_atom_ids_json = excluded.replaces_legacy_atom_ids_json,
          source_license_spdx = excluded.source_license_spdx,
          exact_span_verified = excluded.exact_span_verified,
          status = excluded.status,
          updated_at = excluded.updated_at
        """,
        (
            card["card_id"],
            monograph_id,
            card["school"],
            card["cts_urn"],
            card["root_principle_id"],
            card.get("root_relation"),
            card.get("khi_vector"),
            card["epistemic_tier"],
            json.dumps(card["when_ast"], ensure_ascii=False),
            json.dumps(card["unless_reversal_ast"], ensure_ascii=False)
            if card.get("unless_reversal_ast") is not None
            else None,
            card["primary_statement_vi"],
            card.get("reversed_statement_vi"),
            card["why_root_vi"],
            json.dumps(list(card.get("replaces_legacy_atom_ids") or ()), ensure_ascii=False),
            card["source_license_spdx"],
            1 if card.get("exact_span_verified") else 0,
            card.get("status", "draft"),
            ts,
        ),
    )
    conn.commit()
    return str(card["card_id"])


def load_published_rule_cards(
    conn: sqlite3.Connection,
    *,
    school: str | None = None,
) -> list[dict[str, Any]]:
    """Đọc các thẻ vị từ ở trạng thái `published` từ SQLite (tùy chọn lọc theo `school`)."""
    sql = """
        SELECT card_id, monograph_id, school, cts_urn, root_principle_id,
               root_relation, khi_vector, epistemic_tier, when_ast_json,
               unless_reversal_ast_json, primary_statement_vi, reversed_statement_vi,
               why_root_vi, replaces_legacy_atom_ids_json, source_license_spdx,
               exact_span_verified, status
        FROM compiled_rule_cards
        WHERE status = 'published'
    """
    params: list[Any] = []
    if school is not None:
        sql += " AND school = ?"
        params.append(school)
    sql += " ORDER BY card_id"
    out: list[dict[str, Any]] = []
    for row in conn.execute(sql, params).fetchall():
        out.append(
            {
                "card_id": row[0],
                "monograph_id": row[1],
                "school": row[2],
                "cts_urn": row[3],
                "root_principle_id": row[4],
                "root_relation": row[5],
                "khi_vector": row[6],
                "epistemic_tier": row[7],
                "when_ast": json.loads(row[8]),
                "unless_reversal_ast": json.loads(row[9]) if row[9] else None,
                "primary_statement_vi": row[10],
                "reversed_statement_vi": row[11],
                "why_root_vi": row[12],
                "replaces_legacy_atom_ids": json.loads(row[13]),
                "source_license_spdx": row[14],
                "exact_span_verified": bool(row[15]),
                "status": row[16],
            }
        )
    return out


_MISSING = object()


def _is_finite_number(val: Any) -> bool:
    return isinstance(val, (int, float)) and not isinstance(val, bool) and math.isfinite(val)


def _lookup_field(facts: Mapping[str, Any], field: Any) -> Any:
    if not isinstance(field, str) or not field.strip():
        return _MISSING
    cur: Any = facts
    for part in field.split("."):
        if isinstance(cur, Mapping) and part in cur:
            cur = cur[part]
        else:
            return _MISSING
    return cur


def _strict_eq(actual: Any, expected: Any) -> bool | None:
    """So sánh bằng nghiêm ngặt: tách biệt bool/số và fail-closed (None) với NaN/Inf."""
    if isinstance(actual, float) and not math.isfinite(actual):
        return None
    if isinstance(expected, float) and not math.isfinite(expected):
        return None
    if isinstance(actual, bool) != isinstance(expected, bool):
        return False
    return actual == expected


def _eval_ast(
    ast: Any,
    facts: Mapping[str, Any] | None,
    *,
    depth: int = 0,
    max_depth: int = 16,
) -> bool | None:
    """Bộ giải 3 trạng thái: True / False / None (lỗi hoặc vi phạm fail-closed; NOT không lật None thành True)."""
    if depth < 0 or depth > max_depth or not isinstance(ast, Mapping) or not isinstance(facts, Mapping):
        return None
    op = ast.get("op")
    if not isinstance(op, str):
        return None

    if op == "ALL":
        args = ast.get("args")
        if not isinstance(args, list) or not args:
            return None
        results = [_eval_ast(sub, facts, depth=depth + 1, max_depth=max_depth) for sub in args]
        if any(r is None for r in results):
            return None
        return all(r is True for r in results)
    if op == "ANY":
        args = ast.get("args")
        if not isinstance(args, list) or not args:
            return None
        results = [_eval_ast(sub, facts, depth=depth + 1, max_depth=max_depth) for sub in args]
        if any(r is None for r in results):
            return None
        return any(r is True for r in results)
    if op == "NOT":
        sub = ast.get("arg")
        if not isinstance(sub, Mapping):
            return None
        r = _eval_ast(sub, facts, depth=depth + 1, max_depth=max_depth)
        return None if r is None else (not r)

    if op not in ("HAS_KEY", "EQ", "NEQ", "IN", "GTE", "LTE", "GT", "LT", "CONTAINS_ALL", "CONTAINS_ANY"):
        return None

    actual = _lookup_field(facts, ast.get("field"))
    if op == "HAS_KEY":
        return actual is not _MISSING and actual is not None
    if actual is _MISSING:
        return False

    if op == "EQ":
        return _strict_eq(actual, ast.get("value"))
    if op == "NEQ":
        eq = _strict_eq(actual, ast.get("value"))
        return None if eq is None else (not eq)
    if op == "IN":
        values = ast.get("values")
        if not isinstance(values, (list, tuple, set, frozenset)) or not values:
            return None
        if isinstance(actual, float) and not math.isfinite(actual):
            return None
        if any(isinstance(v, float) and not math.isfinite(v) for v in values):
            return None
        return any(_strict_eq(actual, v) is True for v in values)
    if op in ("GTE", "LTE", "GT", "LT"):
        expected = ast.get("value")
        if not (_is_finite_number(actual) and _is_finite_number(expected)):
            return None
        if op == "GTE":
            return actual >= expected
        if op == "LTE":
            return actual <= expected
        if op == "GT":
            return actual > expected
        return actual < expected
    if op == "CONTAINS_ALL":
        values = ast.get("values")
        if not isinstance(actual, (list, tuple, set, frozenset)) or not isinstance(values, (list, tuple)) or not values:
            return None
        if any(isinstance(x, float) and not math.isfinite(x) for x in actual):
            return None
        if any(isinstance(v, float) and not math.isfinite(v) for v in values):
            return None
        return all(any(_strict_eq(item, v) is True for item in actual) for v in values)
    if op == "CONTAINS_ANY":
        values = ast.get("values")
        if not isinstance(actual, (list, tuple, set, frozenset)) or not isinstance(values, (list, tuple)) or not values:
            return None
        if any(isinstance(x, float) and not math.isfinite(x) for x in actual):
            return None
        if any(isinstance(v, float) and not math.isfinite(v) for v in values):
            return None
        return any(any(_strict_eq(item, v) is True for item in actual) for v in values)
    return None


def evaluate_rule_ast(
    ast: Any,
    facts: Mapping[str, Any] | None,
    *,
    depth: int = 0,
    max_depth: int = 16,
) -> bool:
    """Bộ giải AST vị từ khai báo (fail-closed: lỗi, độ sâu âm/vượt trần, toán tử lạ, NaN/Inf, bool số đều trả False, kể cả bên trong NOT)."""
    return _eval_ast(ast, facts, depth=depth, max_depth=max_depth) is True


def route_progressive_reading(
    school: str,
    facts: Mapping[str, Any] | None,
    compiled_cards: Sequence[Mapping[str, Any]],
    legacy_atoms: Sequence[Mapping[str, Any]] = (),
    *,
    is_paid_reading: bool = True,
) -> dict[str, Any]:
    """Định tuyến Thay Lõi Sống 3 Bậc (`1 vào - 1 nghỉ`).

    - Bậc 1 (`TIER_1_12STRATA`): thẻ `published`, đúng `school`, `exact_span_verified=True`,
      sạch bản quyền thương mại (mặc định `is_paid_reading=True`, không cho thẻ tự hạ cờ),
      khớp `when_ast`; tự bẻ sang `reversed_statement_vi` khi trúng `unless_reversal_ast`.
    - Bậc 2 (`TIER_2_LEGACY_PINNED`): atom cũ cùng `school`, đã ghim nguồn, chưa bị thu hồi.
    - Bậc 3 (`TIER_3_SILENCE`): im lặng trung thực khi không có nguồn sạch hợp lệ.
    """
    if not isinstance(school, str) or school not in SCHOOL_PROJECTION_REGISTRY:
        return {
            "tier": "TIER_3_SILENCE",
            "tier1_cards": [],
            "tier2_legacy_atoms": [],
            "retired_atom_ids": [],
            "silence_reason": f"unknown_school:{school}",
        }

    tier1_cards: list[dict[str, Any]] = []
    retired_ids: set[Any] = set()
    blocked_license = False

    for card in compiled_cards:
        if not isinstance(card, Mapping):
            continue
        if card.get("school") != school or card.get("status") != "published":
            continue
        if card.get("exact_span_verified") is not True:
            continue
        if is_paid_reading and not is_commercial_clean_license(card.get("source_license_spdx")):
            blocked_license = True
            continue
        if not evaluate_rule_ast(card.get("when_ast"), facts or {}):
            continue

        rev_ast = card.get("unless_reversal_ast")
        rev_text = (card.get("reversed_statement_vi") or "").strip()
        is_reversed = bool(rev_ast and rev_text and evaluate_rule_ast(rev_ast, facts or {}))
        active_text = rev_text if is_reversed else str(card.get("primary_statement_vi") or "").strip()
        if not active_text:
            continue

        replaces = card.get("replaces_legacy_atom_ids") or ()
        for aid in replaces:
            retired_ids.add(aid)

        tier1_cards.append(
            {
                "card_id": card.get("card_id"),
                "school": school,
                "cts_urn": card.get("cts_urn"),
                "root_principle_id": card.get("root_principle_id"),
                "root_relation": card.get("root_relation"),
                "khi_vector": card.get("khi_vector"),
                "epistemic_tier": card.get("epistemic_tier"),
                "active_statement_vi": active_text,
                "is_reversed": is_reversed,
                "why_root_vi": str(card.get("why_root_vi") or "").strip(),
                "source_license_spdx": card.get("source_license_spdx"),
                "replaces_legacy_atom_ids": list(replaces),
            }
        )

    tier2_atoms: list[dict[str, Any]] = []
    for atom in legacy_atoms:
        if not isinstance(atom, Mapping):
            continue
        if atom.get("school") != school:
            continue
        if not (atom.get("pinned") is True or atom.get("la_loi_sach") is True):
            continue
        aid = atom.get("atom_id")
        if aid in retired_ids:
            continue
        if is_paid_reading and not is_commercial_clean_license(atom.get("source_license_spdx")):
            blocked_license = True
            continue
        tier2_atoms.append(dict(atom))

    if tier1_cards:
        tier = "TIER_1_12STRATA"
        reason = None
    elif tier2_atoms:
        tier = "TIER_2_LEGACY_PINNED"
        reason = None
    else:
        tier = "TIER_3_SILENCE"
        reason = "commercial_license_blocked" if blocked_license else "no_grounded_match"

    return {
        "tier": tier,
        "tier1_cards": tier1_cards,
        "tier2_legacy_atoms": tier2_atoms,
        "retired_atom_ids": sorted(retired_ids, key=lambda x: str(x)),
        "silence_reason": reason,
    }


def verify_monotonic_ratchet(
    before: Mapping[str, Any],
    after: Mapping[str, Any],
) -> dict[str, Any]:
    """Chốt chặn chất lượng đơn điệu: mọi chặng xây lại phải thỏa `After >= Before`."""
    specs = (
        ("pinned_coverage_pct", "gte"),
        ("unpinned_leak_pct", "lte"),
        ("cross_school_leak_pct", "lte"),
        ("grounded_schools_count", "gte"),
    )
    violations: list[str] = []
    deltas: dict[str, float] = {}
    for key, direction in specs:
        b = before.get(key) if isinstance(before, Mapping) else None
        a = after.get(key) if isinstance(after, Mapping) else None
        if not (_is_finite_number(b) and _is_finite_number(a)):
            violations.append(f"Chỉ số {key} thiếu hoặc không hữu hạn (before={b!r}, after={a!r})")
            continue
        deltas[key] = round(float(a) - float(b), 4)
        if direction == "gte" and a < b:
            violations.append(f"{key} bị thụt lùi: {b} -> {a}")
        if direction == "lte" and a > b:
            violations.append(f"{key} bị tăng xấu: {b} -> {a}")
    return {"ok": len(violations) == 0, "violations": violations, "deltas": deltas}


def _wrap_svg_text(text: str, width: int, max_lines: int) -> list[str]:
    """Xuống dòng theo ranh giới từ (hỗ trợ ngắt sau `/` và `_` không làm lệch khoảng trắng)."""
    if len(text) <= width:
        return [text]
    atoms: list[str] = []
    buf = ""
    for ch in text:
        if ch.isspace():
            if buf:
                atoms.append(buf)
                buf = ""
            if atoms and atoms[-1].isspace():
                atoms[-1] += ch
            else:
                atoms.append(ch)
        else:
            buf += ch
            if ch in "/_":
                atoms.append(buf)
                buf = ""
    if buf:
        atoms.append(buf)

    lines: list[str] = []
    cur = ""
    for tok in atoms:
        if tok.isspace():
            if cur and len(cur) + len(tok) <= width:
                cur += tok
            elif cur:
                lines.append(cur.rstrip())
                cur = ""
            continue
        if not cur:
            while len(tok) > width:
                lines.append(tok[:width])
                tok = tok[width:]
            cur = tok
        elif len(cur) + len(tok) <= width:
            cur += tok
        else:
            lines.append(cur.rstrip())
            while len(tok) > width:
                lines.append(tok[:width])
                tok = tok[width:]
            cur = tok
    if cur:
        lines.append(cur.rstrip())

    if len(lines) > max_lines:
        merged_tail = ""
        for part in lines[max_lines - 1 :]:
            if not merged_tail:
                merged_tail = part
            elif merged_tail.endswith(("/", "_")):
                merged_tail += part
            else:
                merged_tail += " " + part
        lines = [*lines[: max_lines - 1], merged_tail[: max(4, width - 1)].rstrip() + "…"]
    return lines or [text]


def render_image_schema_svg(spec: Mapping[str, Any]) -> str:
    """Biên dịch sơ đồ hình tượng hóa thành SVG thông số hóa 0-LLM (Sơn Mài / Giấy Dó, thoát XSS)."""
    schema_type = spec.get("schema_type")
    if schema_type not in IMAGE_SCHEMA_TYPES:
        raise ValueError(f"Loại sơ đồ hình tượng không hợp lệ: {schema_type!r}")
    title = html.escape(str(spec.get("title_vi") or schema_type), quote=True)
    subtitle = html.escape(str(spec.get("source_image_vi") or ""), quote=True)
    nodes = [n for n in (spec.get("nodes") or ()) if isinstance(n, Mapping)][:6]

    bg = "#FAF6EE"
    ink = "#1F1A17"
    lacquer = "#8C2D19"
    gold = "#B0893E"
    muted = "#6B5E52"

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 260" role="img" aria-label="' + title + '">',
        f'<rect width="640" height="260" rx="12" fill="{bg}" stroke="{gold}" stroke-width="1.5"/>',
        f'<text x="24" y="34" font-family="Georgia, serif" font-size="17" font-weight="700" fill="{lacquer}">{title}</text>',
        f'<text x="24" y="54" font-family="system-ui, sans-serif" font-size="12" fill="{muted}">{subtitle}</text>',
        f'<line x1="24" y1="66" x2="616" y2="66" stroke="{gold}" stroke-opacity="0.45" stroke-width="1"/>',
    ]

    if nodes:
        n = len(nodes)
        gap = 560 / max(n, 1)
        for i, node in enumerate(nodes):
            cx = 40 + gap * i + gap / 2
            cy = 152 if schema_type != "PHASE_WAVE_12" else (156 - 28 * math.sin((i / max(n - 1, 1)) * math.pi))
            raw_label = " ".join(str(node.get("label_vi") or f"Nút {i + 1}").split())
            raw_role = " ".join(str(node.get("role") or "").split())
            fill = lacquer if i == 0 else ("#F3EBDD" if i % 2 else "#EFE4CF")
            text_fill = bg if i == 0 else ink
            if i < n - 1:
                nx = 40 + gap * (i + 1) + gap / 2
                ny = 152 if schema_type != "PHASE_WAVE_12" else (156 - 28 * math.sin(((i + 1) / max(n - 1, 1)) * math.pi))
                parts.append(f'<line x1="{cx:.1f}" y1="{cy:.1f}" x2="{nx:.1f}" y2="{ny:.1f}" stroke="{lacquer}" stroke-width="1.6" stroke-dasharray="4 3"/>')
            parts.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="34" fill="{fill}" stroke="{gold}" stroke-width="1.5"/>')
            if len(raw_label) <= 18:
                label = html.escape(raw_label, quote=True)
                parts.append(f'<text x="{cx:.1f}" y="{cy + 4:.1f}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="{text_fill}">{label}</text>')
            else:
                label_lines = _wrap_svg_text(raw_label, width=13, max_lines=3)
                top_y = cy + 4 - (len(label_lines) - 1) * 5.5
                tspans = "".join(
                    f'<tspan x="{cx:.1f}" dy="{"0" if li == 0 else "11"}">{html.escape(ln, quote=True)}</tspan>'
                    for li, ln in enumerate(label_lines)
                )
                parts.append(f'<text x="{cx:.1f}" y="{top_y:.1f}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="9.5" font-weight="600" fill="{text_fill}">{tspans}</text>')
            if raw_role:
                if len(raw_role) <= 20:
                    role = html.escape(raw_role, quote=True)
                    parts.append(f'<text x="{cx:.1f}" y="{cy + 52:.1f}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10" fill="{muted}">{role}</text>')
                else:
                    role_w = min(20, max(14, int(gap // 5.8)))
                    role_lines = _wrap_svg_text(raw_role, width=role_w, max_lines=2)
                    tspans = "".join(
                        f'<tspan x="{cx:.1f}" dy="{"0" if ri == 0 else "12"}">{html.escape(ln, quote=True)}</tspan>'
                        for ri, ln in enumerate(role_lines)
                    )
                    parts.append(f'<text x="{cx:.1f}" y="{cy + 51:.1f}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="9.5" fill="{muted}">{tspans}</text>')
    else:
        parts.append(f'<text x="320" y="155" text-anchor="middle" font-family="system-ui, sans-serif" font-size="13" fill="{muted}">Chưa có nút cấu trúc để vẽ</text>')

    parts.append(f'<text x="616" y="242" text-anchor="end" font-family="system-ui, sans-serif" font-size="10" fill="{muted}">{html.escape(schema_type, quote=True)} · 0-LLM SVG</text>')
    parts.append("</svg>")
    return "\n".join(parts)
