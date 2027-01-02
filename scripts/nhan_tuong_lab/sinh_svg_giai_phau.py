#!/usr/bin/env python3
"""Sinh 4 sơ đồ giải phẫu SVG cho Viện Nhân Tướng Thực Chứng (0-LLM, thuần stdlib).

Sinh 4 sơ đồ giải phẫu SVG chuẩn cho Viện Nhân Tướng Thực Chứng (0-LLM, thuần stdlib)
và xuất đồng bộ ra `docs/nghien-cuu-nhan-tuong/hinh/*.svg`.

Bảng màu chuẩn Thư Viện Tống Bản & Giấy Dó (`client/webapp/src/styles/main.css`):
- Giấy dó ấm: #f5eee0 / #efe4cc
- Mực gỗ mun: #1f1b16 / #3b3127
- Vàng đồng (huyền kim): #b08942 / #d4b16a
- Son chu sa: #c94633
- Ngọc bích: #2f6f68
TUYỆT ĐỐI KHÔNG dùng tím AI (#6366f1, #8b5cf6, #a855f7, #7c3aed, #c4b5fd).
"""
from __future__ import annotations

import html
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "docs" / "nghien-cuu-nhan-tuong" / "hinh"

FORBIDDEN_PURPLE = ("#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd")
FORBIDDEN_TOKENS = ("t_now", "t_0", "Iron Rule", "Zero-Storage", "PII", "ADR-", "PUBLIC-DOMAIN", "A/L/W", "Cheirognomy", "Cheiromancy", "FACS")

PALETTE = {
    "bg": "#f5eee0",
    "bg_soft": "#efe4cc",
    "ink": "#1f1b16",
    "ink_soft": "#574a3c",
    "gold": "#b08942",
    "gold_soft": "#e5d1a3",
    "vermilion": "#c94633",
    "jade": "#2f6f68",
    "jade_soft": "#dceae7",
    "border": "#c9b896",
}


def _header(width: int, height: int, title: str, subtitle: str, subtitle_size: str = "12") -> str:
    esc_t = html.escape(title, quote=True)
    esc_s = html.escape(subtitle, quote=True)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" role="img" aria-label="{esc_t}">
  <rect x="0" y="0" width="{width}" height="{height}" fill="{PALETTE['bg']}" rx="12"/>
  <rect x="12" y="12" width="{width - 24}" height="{height - 24}" fill="none" stroke="{PALETTE['border']}" stroke-width="1.5" rx="8"/>
  <text x="{width // 2}" y="42" text-anchor="middle" font-family="serif" font-size="20" font-weight="700" fill="{PALETTE['ink']}">{esc_t}</text>
  <text x="{width // 2}" y="64" text-anchor="middle" font-family="sans-serif" font-size="{subtitle_size}" fill="{PALETTE['ink_soft']}">{esc_s}</text>"""


def build_tam_dinh_ngu_quan_svg() -> str:
    w, h = 760, 480
    body = f"""
  <!-- Khuôn mặt trực diện (chuẩn 1,5 m) -->
  <g transform="translate(86, 92)">
    <text x="150" y="0" text-anchor="middle" font-family="sans-serif" font-size="12" font-weight="600" fill="{PALETTE['jade']}">Ảnh chân dung chuẩn (~1,5 m) — tỷ lệ ít méo</text>
    <ellipse cx="150" cy="182" rx="108" ry="142" fill="#fbf6ec" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <!-- 2 đường chia Tam Đình -->
    <line x1="26" y1="40" x2="274" y2="40" stroke="{PALETTE['vermilion']}" stroke-width="1.2" stroke-dasharray="5,4"/>
    <line x1="26" y1="128" x2="274" y2="128" stroke="{PALETTE['vermilion']}" stroke-width="1.2" stroke-dasharray="5,4"/>
    <line x1="26" y1="226" x2="274" y2="226" stroke="{PALETTE['vermilion']}" stroke-width="1.2" stroke-dasharray="5,4"/>
    <line x1="26" y1="324" x2="274" y2="324" stroke="{PALETTE['vermilion']}" stroke-width="1.2" stroke-dasharray="5,4"/>
    <!-- Trục đối xứng -->
    <line x1="150" y1="32" x2="150" y2="334" stroke="{PALETTE['gold']}" stroke-width="1.2" stroke-dasharray="3,4"/>
    <!-- Ngũ Quan: Tai (Thái Thính Quan) -->
    <ellipse cx="38" cy="176" rx="14" ry="42" fill="#f3e7d1" stroke="{PALETTE['ink']}" stroke-width="1.6"/>
    <ellipse cx="262" cy="176" rx="14" ry="42" fill="#f3e7d1" stroke="{PALETTE['ink']}" stroke-width="1.6"/>
    <!-- Mày (Bảo Thọ Quan) -->
    <path d="M 80 124 Q 108 110 136 122" fill="none" stroke="{PALETTE['ink']}" stroke-width="3.2" stroke-linecap="round"/>
    <path d="M 164 122 Q 192 110 220 124" fill="none" stroke="{PALETTE['ink']}" stroke-width="3.2" stroke-linecap="round"/>
    <!-- Mắt (Giám Sát Quan — Thần mục) -->
    <path d="M 82 152 Q 108 136 134 152 Q 108 164 82 152 Z" fill="#fffdf8" stroke="{PALETTE['jade']}" stroke-width="1.8"/>
    <circle cx="108" cy="150" r="8" fill="{PALETTE['ink']}"/>
    <circle cx="111" cy="147" r="2.5" fill="#fffdf8"/>
    <path d="M 166 152 Q 192 136 218 152 Q 192 164 166 152 Z" fill="#fffdf8" stroke="{PALETTE['jade']}" stroke-width="1.8"/>
    <circle cx="192" cy="150" r="8" fill="{PALETTE['ink']}"/>
    <circle cx="195" cy="147" r="2.5" fill="#fffdf8"/>
    <!-- Mũi (Thẩm Biện Quan) -->
    <path d="M 150 136 L 146 212 Q 150 222 154 212 L 150 136" fill="none" stroke="{PALETTE['ink']}" stroke-width="1.8"/>
    <path d="M 131 214 Q 150 229 169 214" fill="none" stroke="{PALETTE['ink']}" stroke-width="1.8"/>
    <!-- Miệng (Xuất Nạp Quan) -->
    <path d="M 112 262 Q 150 248 188 262 Q 150 278 112 262 Z" fill="#f0d7cc" stroke="{PALETTE['vermilion']}" stroke-width="1.8"/>
    <line x1="112" y1="262" x2="188" y2="262" stroke="{PALETTE['vermilion']}" stroke-width="1.1"/>
    <!-- Nhãn Tam Đình -->
    <text x="16" y="88" text-anchor="end" font-family="sans-serif" font-size="11" font-weight="600" fill="{PALETTE['vermilion']}">Thượng Đình</text>
    <text x="16" y="182" text-anchor="end" font-family="sans-serif" font-size="11" font-weight="600" fill="{PALETTE['vermilion']}">Trung Đình</text>
    <text x="16" y="280" text-anchor="end" font-family="sans-serif" font-size="11" font-weight="600" fill="{PALETTE['vermilion']}">Hạ Đình</text>
  </g>

  <!-- Bảng chú giải Ngũ Quan & Cảnh báo Selfie Ward 2018 -->
  <g transform="translate(376, 96)">
    <rect x="0" y="0" width="360" height="196" fill="{PALETTE['bg_soft']}" stroke="{PALETTE['border']}" stroke-width="1.2" rx="8"/>
    <text x="14" y="26" font-family="serif" font-size="13.5" font-weight="700" fill="{PALETTE['ink']}">Ngũ Quan (五官) — cấu trúc quan sát</text>
    <text x="14" y="52" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">1. Tai (Thái Thính Quan): thu nhận, lắng nghe</text>
    <text x="14" y="76" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">2. Mày (Bảo Thọ Quan): khí sắc &amp; nét cơ trán</text>
    <text x="14" y="100" font-family="sans-serif" font-size="10.8" fill="{PALETTE['jade']}" font-weight="600">3. Mắt (Giám Sát Quan): trọng tâm Thần (Băng Giám)</text>
    <text x="14" y="124" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">4. Mũi (Thẩm Biện Quan): trục giữa, dễ méo khi gần</text>
    <text x="14" y="148" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">5. Miệng (Xuất Nạp Quan): ngôn hành &amp; biểu cảm</text>
    <text x="14" y="176" font-family="sans-serif" font-size="10.2" fill="{PALETTE['ink_soft']}">Lưu ý: Băng Giám xếp Thần (ánh mắt) trên Hình tĩnh.</text>

    <rect x="0" y="212" width="360" height="130" fill="#fbf0ec" stroke="{PALETTE['vermilion']}" stroke-width="1.3" rx="8"/>
    <text x="14" y="236" font-family="sans-serif" font-size="11.2" font-weight="700" fill="{PALETTE['vermilion']}">Cảnh báo méo góc chụp selfie (Ward et al., 2018)</text>
    <rect x="14" y="252" width="110" height="16" fill="{PALETTE['jade']}" rx="4"/>
    <text x="134" y="264" font-family="sans-serif" font-size="10.6" fill="{PALETTE['ink']}">1,5 m (chuẩn): mũi ~100%</text>
    <rect x="14" y="278" width="143" height="16" fill="{PALETTE['vermilion']}" rx="4"/>
    <text x="167" y="290" font-family="sans-serif" font-size="10.6" fill="{PALETTE['ink']}">30 cm (selfie): rộng +~30%</text>
    <text x="14" y="317" font-family="sans-serif" font-size="10" fill="{PALETTE['ink_soft']}">JAMA Facial Plastic Surgery 2018: không đo tỷ lệ mũi</text>
    <text x="14" y="331" font-family="sans-serif" font-size="10" fill="{PALETTE['ink_soft']}">hay mặt tĩnh từ ảnh chụp cận tay duỗi ~30 cm.</text>
  </g>
</svg>
"""
    return _header(w, h, "Giải phẫu Tam Đình & Ngũ Quan (hiện tại)", "Chuẩn đọc đồng dạng: Hình < Khí < Thần < Tâm · Không lưu ảnh hay dữ liệu sinh trắc") + body


def build_long_ban_tay_svg() -> str:
    w, h = 760, 480
    body = f"""
  <!-- Bàn tay phải (Cheiro 1894/1900 + tỷ lệ 2D:4D) -->
  <g transform="translate(36, 92)">
    <text x="140" y="0" text-anchor="middle" font-family="sans-serif" font-size="12.5" font-weight="600" fill="{PALETTE['jade']}">3 đường chính &amp; trục đo 2D:4D</text>
    <!-- Bàn tay cách điệu -->
    <path d="M 78 338 L 70 220 C 52 216 32 192 26 164 C 22 146 38 136 48 152 L 68 188 L 72 86 C 72 70 92 70 92 86 L 96 156 L 106 54 C 106 36 128 36 128 54 L 130 152 L 146 66 C 146 48 168 48 168 66 L 166 160 L 184 102 C 188 86 208 92 204 108 L 190 218 L 180 338 Z"
          fill="#fbf6ec" stroke="{PALETTE['ink']}" stroke-width="2" stroke-linejoin="round"/>
    <!-- Đo 2D (trỏ) và 4D (áp út) -->
    <line x1="82" y1="74" x2="82" y2="156" stroke="{PALETTE['gold']}" stroke-width="2.2"/>
    <line x1="157" y1="56" x2="157" y2="160" stroke="{PALETTE['gold']}" stroke-width="2.2"/>
    <circle cx="82" cy="74" r="3.5" fill="{PALETTE['gold']}"/>
    <circle cx="157" cy="56" r="3.5" fill="{PALETTE['gold']}"/>
    <text x="82" y="64" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="{PALETTE['gold']}">2D</text>
    <text x="157" y="45" text-anchor="middle" font-family="sans-serif" font-size="11" font-weight="700" fill="{PALETTE['gold']}">4D</text>
    <!-- Tâm đạo (Heart line) -->
    <path d="M 190 198 Q 145 190 96 174" fill="none" stroke="{PALETTE['vermilion']}" stroke-width="2.8" stroke-linecap="round"/>
    <text x="202" y="200" font-family="sans-serif" font-size="11.5" font-weight="700" fill="{PALETTE['vermilion']}">Tâm đạo (Heart)</text>
    <!-- Trí đạo (Head line) -->
    <path d="M 76 196 Q 130 206 180 232" fill="none" stroke="{PALETTE['jade']}" stroke-width="2.8" stroke-linecap="round"/>
    <text x="202" y="236" font-family="sans-serif" font-size="11.5" font-weight="700" fill="{PALETTE['jade']}">Trí đạo (Head)</text>
    <!-- Sinh đạo (Life line) -->
    <path d="M 76 198 Q 124 238 116 322" fill="none" stroke="{PALETTE['gold']}" stroke-width="2.8" stroke-linecap="round"/>
    <line x1="120" y1="314" x2="196" y2="314" stroke="{PALETTE['gold']}" stroke-width="1.1" stroke-dasharray="3,3"/>
    <text x="202" y="318" font-family="sans-serif" font-size="11.5" font-weight="700" fill="{PALETTE['gold']}">Sinh đạo (Life)</text>
    <!-- Gò chính -->
    <text x="90" y="170" font-family="sans-serif" font-size="9.5" fill="{PALETTE['ink_soft']}">Mộc</text>
    <text x="116" y="168" font-family="sans-serif" font-size="9.5" fill="{PALETTE['ink_soft']}">Thổ</text>
    <text x="148" y="172" font-family="sans-serif" font-size="9.5" fill="{PALETTE['ink_soft']}">Nhật</text>
    <text x="165" y="180" font-family="sans-serif" font-size="9.2" fill="{PALETTE['ink_soft']}">Thủy</text>
    <text x="84" y="270" font-family="sans-serif" font-size="9.5" fill="{PALETTE['ink_soft']}">Kim</text>
    <text x="138" y="286" font-family="sans-serif" font-size="9.2" fill="{PALETTE['ink_soft']}">Nguyệt</text>
  </g>

  <!-- Bảng giải thích Cheiro + giới hạn thực chứng -->
  <g transform="translate(358, 96)">
    <rect x="0" y="0" width="374" height="202" fill="{PALETTE['bg_soft']}" stroke="{PALETTE['border']}" stroke-width="1.2" rx="8"/>
    <text x="14" y="26" font-family="serif" font-size="13.5" font-weight="700" fill="{PALETTE['ink']}">Cheiro — Language of the Hand (1894/1900)</text>
    <text x="14" y="54" font-family="sans-serif" font-size="10.8" fill="{PALETTE['vermilion']}" font-weight="600">• Tâm đạo (Heart): biểu trưng tình cảm &amp; gắn kết</text>
    <text x="14" y="80" font-family="sans-serif" font-size="10.8" fill="{PALETTE['jade']}" font-weight="600">• Trí đạo (Head): biểu trưng cách suy nghĩ &amp; chú ý</text>
    <text x="14" y="106" font-family="sans-serif" font-size="10.8" fill="{PALETTE['gold']}" font-weight="600">• Sinh đạo (Life): KHÔNG đo tuổi thọ tuyệt đối</text>
    <text x="14" y="132" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">• 7 dáng bàn tay: Thực tiễn, Vuông, Mái chèo,</text>
    <text x="22" y="149" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">Triết lý, Thon, Mảnh, Hỗn hợp.</text>
    <text x="14" y="178" font-family="sans-serif" font-size="9.4" fill="{PALETTE['ink_soft']}">Nguồn công cộng: archive.org/details/cheiroslanguageo00hamo</text>

    <rect x="0" y="216" width="374" height="126" fill="{PALETTE['jade_soft']}" stroke="{PALETTE['jade']}" stroke-width="1.2" rx="8"/>
    <text x="14" y="240" font-family="sans-serif" font-size="12" font-weight="700" fill="{PALETTE['jade']}">Kiểm chứng khoa học &amp; giới hạn</text>
    <text x="14" y="264" font-family="sans-serif" font-size="10.6" fill="{PALETTE['ink']}">• Galton (1892): nếp gấp tay phản ánh độ co duỗi.</text>
    <text x="14" y="286" font-family="sans-serif" font-size="10.6" fill="{PALETTE['ink']}">• Hönekopp &amp; Watson (2010): 2D:4D tay phải rõ hơn;</text>
    <text x="22" y="303" font-family="sans-serif" font-size="10.6" fill="{PALETTE['ink']}">tự đo chỉ đạt ~46% độ tin cậy so với đo chuẩn.</text>
    <text x="14" y="325" font-family="sans-serif" font-size="10.2" fill="{PALETTE['ink_soft']}">• Không dùng chỉ tay thay thế chẩn đoán y khoa.</text>
  </g>
</svg>
"""
    return _header(w, h, "Bàn tay & 3 đường chỉ tay chính (Cheiro · 2D:4D)", "Đọc tham chiếu văn hóa kết hợp lưu ý thực chứng Galton 1892 & Hönekopp-Watson 2010") + body


def build_ba_ho_van_tay_svg() -> str:
    w, h = 760, 420
    body = f"""
  <!-- Arch (Vân cung / Núi) -->
  <g transform="translate(36, 98)">
    <rect x="0" y="0" width="214" height="232" fill="#fbf6ec" stroke="{PALETTE['border']}" stroke-width="1.4" rx="10"/>
    <text x="107" y="28" text-anchor="middle" font-family="serif" font-size="15" font-weight="700" fill="{PALETTE['ink']}">Arch (Vân Cung)</text>
    <text x="107" y="48" text-anchor="middle" font-family="sans-serif" font-size="12" fill="{PALETTE['jade']}" font-weight="600">Galton 1892: 6,5%</text>
    <path d="M 32 162 Q 107 148 182 162" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 30 144 Q 107 110 184 144" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 32 126 Q 107 78 182 126" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 38 108 Q 107 58 176 108" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 48 90 Q 107 54 166 90" fill="none" stroke="{PALETTE['ink']}" stroke-width="1.6"/>
    <text x="107" y="192" text-anchor="middle" font-family="sans-serif" font-size="11" fill="{PALETTE['ink_soft']}">0 Core · 0 Delta</text>
    <text x="107" y="210" text-anchor="middle" font-family="sans-serif" font-size="11" fill="{PALETTE['ink_soft']}">Poincaré index ≈ 0°</text>
  </g>

  <!-- Loop (Vân móc / Quai) -->
  <g transform="translate(273, 98)">
    <rect x="0" y="0" width="214" height="232" fill="#fbf6ec" stroke="{PALETTE['border']}" stroke-width="1.4" rx="10"/>
    <text x="107" y="28" text-anchor="middle" font-family="serif" font-size="15" font-weight="700" fill="{PALETTE['ink']}">Loop (Vân Móc / Đẩu)</text>
    <text x="107" y="48" text-anchor="middle" font-family="sans-serif" font-size="12" fill="{PALETTE['gold']}" font-weight="600">Galton 1892: 67,5%</text>
    <path d="M 34 156 Q 107 68 158 118 Q 168 136 142 152 Q 112 162 56 164" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 46 148 Q 106 86 142 122 Q 148 134 128 144 Q 104 150 68 152" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 60 140 Q 106 102 128 124 Q 130 132 114 136" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <path d="M 28 170 Q 107 158 186 172" fill="none" stroke="{PALETTE['ink']}" stroke-width="1.8"/>
    <circle cx="114" cy="126" r="5" fill="{PALETTE['vermilion']}"/>
    <polygon points="56,144 49,156 63,156" fill="{PALETTE['jade']}"/>
    <g transform="translate(38, 181)">
      <circle cx="6" cy="7" r="4" fill="{PALETTE['vermilion']}"/>
      <text x="16" y="11" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink_soft']}">1 Core</text>
      <polygon points="82,2.5 77,11 87,11" fill="{PALETTE['jade']}"/>
      <text x="93" y="11" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink_soft']}">1 Delta</text>
    </g>
    <text x="107" y="210" text-anchor="middle" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink_soft']}">Poincaré: +180° / −180°</text>
  </g>

  <!-- Whorl (Vân xoáy / Hoa tay) -->
  <g transform="translate(510, 98)">
    <rect x="0" y="0" width="214" height="232" fill="#fbf6ec" stroke="{PALETTE['border']}" stroke-width="1.4" rx="10"/>
    <text x="107" y="28" text-anchor="middle" font-family="serif" font-size="15" font-weight="700" fill="{PALETTE['ink']}">Whorl (Vân Xoáy / Loa)</text>
    <text x="107" y="48" text-anchor="middle" font-family="sans-serif" font-size="12" fill="{PALETTE['vermilion']}" font-weight="600">Galton 1892: 26,0%</text>
    <ellipse cx="107" cy="120" rx="58" ry="44" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <ellipse cx="107" cy="120" rx="44" ry="33" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <ellipse cx="107" cy="120" rx="30" ry="22" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <ellipse cx="107" cy="120" rx="16" ry="11" fill="none" stroke="{PALETTE['ink']}" stroke-width="2"/>
    <circle cx="107" cy="120" r="4.5" fill="{PALETTE['vermilion']}"/>
    <polygon points="40,148 33,160 47,160" fill="{PALETTE['jade']}"/>
    <polygon points="174,148 167,160 181,160" fill="{PALETTE['jade']}"/>
    <text x="107" y="192" text-anchor="middle" font-family="sans-serif" font-size="11" fill="{PALETTE['ink_soft']}">1–2 Core · 2 Delta</text>
    <text x="107" y="210" text-anchor="middle" font-family="sans-serif" font-size="11" fill="{PALETTE['ink_soft']}">Poincaré: +360° / 2×(−180°)</text>
  </g>

  <rect x="36" y="346" width="688" height="48" fill="{PALETTE['bg_soft']}" stroke="{PALETTE['gold']}" stroke-width="1.2" rx="8"/>
  <text x="380" y="367" text-anchor="middle" font-family="sans-serif" font-size="11.2" font-weight="600" fill="{PALETTE['ink']}">Galton (1892, Gutenberg #36979, N = 5.000 ngón): vân tay bất biến để nhận dạng sinh học,</text>
  <text x="380" y="384" text-anchor="middle" font-family="sans-serif" font-size="10.2" fill="{PALETTE['ink_soft']}">KHÔNG có bằng chứng suy ra khí chất, năng lực hay vận mệnh. Hệ thống KHÔNG lưu ảnh hay dữ liệu vân tay cá nhân.</text>
</svg>
"""
    return _header(w, h, "3 họ vân tay theo Francis Galton (1892)", "Phân loại hình thái Núi · Móc · Xoáy bằng chỉ số Poincaré (RAM tạm, hủy ngay)", subtitle_size="11.6") + body


def build_thap_hinh_khi_than_tam_svg() -> str:
    w, h = 760, 420
    body = f"""
  <!-- Tháp 4 tầng Hình < Khí < Thần < Tâm -->
  <g transform="translate(34, 98)">
    <polygon points="180,18 290,82 70,82" fill="{PALETTE['vermilion']}" stroke="{PALETTE['ink']}" stroke-width="1.5"/>
    <text x="180" y="66" text-anchor="middle" font-family="serif" font-size="14" font-weight="700" fill="#fffaf0">4. TÂM &amp; HÀNH</text>

    <polygon points="70,90 290,90 320,152 40,152" fill="{PALETTE['jade']}" stroke="{PALETTE['ink']}" stroke-width="1.5"/>
    <text x="180" y="128" text-anchor="middle" font-family="serif" font-size="13.5" font-weight="700" fill="#fffaf0">3. THẦN THÁI (Ánh mắt · Định tĩnh)</text>

    <polygon points="40,160 320,160 344,222 16,222" fill="{PALETTE['gold']}" stroke="{PALETTE['ink']}" stroke-width="1.5"/>
    <text x="180" y="198" text-anchor="middle" font-family="serif" font-size="13.5" font-weight="700" fill="#fffaf0">2. KHÍ SẮC (Thanh âm · Sinh lực)</text>

    <polygon points="16,230 344,230 364,290 -4,290" fill="{PALETTE['bg_soft']}" stroke="{PALETTE['ink']}" stroke-width="1.5"/>
    <text x="180" y="266" text-anchor="middle" font-family="serif" font-size="12.5" font-weight="700" fill="{PALETTE['ink']}">1. HÌNH TĨNH (Mặt · Bàn tay · Vân tay)</text>
  </g>

  <!-- Luồng 4 kênh + đối chiếu lá số ngày sinh -->
  <g transform="translate(412, 102)">
    <rect x="0" y="0" width="322" height="284" fill="{PALETTE['bg_soft']}" stroke="{PALETTE['border']}" stroke-width="1.3" rx="10"/>
    <text x="161" y="28" text-anchor="middle" font-family="serif" font-size="13.2" font-weight="700" fill="{PALETTE['ink']}">Hợp nhất 4 kênh (Hiện tại ↔ Ngày sinh)</text>

    <rect x="14" y="46" width="294" height="38" fill="#fbf6ec" stroke="{PALETTE['gold']}" rx="6"/>
    <text x="161" y="70" text-anchor="middle" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">(a) Mặt: Tam Đình · Ngũ Quan · Biểu cảm</text>

    <rect x="14" y="94" width="294" height="38" fill="#fbf6ec" stroke="{PALETTE['gold']}" rx="6"/>
    <text x="161" y="118" text-anchor="middle" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">(b) Tay: 2D:4D · 3 đường chỉ tay chính</text>

    <rect x="14" y="142" width="294" height="38" fill="#fbf6ec" stroke="{PALETTE['gold']}" rx="6"/>
    <text x="161" y="166" text-anchor="middle" font-family="sans-serif" font-size="10.8" fill="{PALETTE['ink']}">(c) Vân tay: Núi · Móc · Xoáy (Galton)</text>

    <rect x="14" y="190" width="294" height="38" fill="{PALETTE['jade_soft']}" stroke="{PALETTE['jade']}" rx="6"/>
    <text x="161" y="214" text-anchor="middle" font-family="sans-serif" font-size="10.8" font-weight="600" fill="{PALETTE['jade']}">(d) Thanh âm · Dáng điệu · Thần khí</text>

    <rect x="14" y="238" width="294" height="34" fill="#fbf0ec" stroke="{PALETTE['vermilion']}" rx="6"/>
    <text x="161" y="259" text-anchor="middle" font-family="sans-serif" font-size="10.4" font-weight="700" fill="{PALETTE['vermilion']}">Đối chiếu: Tử Vi / Bát Tự (tùy chọn)</text>
  </g>
</svg>
"""
    return _header(w, h, "Tháp 4 bậc Hình < Khí < Thần < Tâm", "Tuân Tử: 形不勝心，心不勝術 · Tâm Tướng Thiên: 心者貌之根 · Không lưu ảnh hay dữ liệu cá nhân") + body


def generate_all(out_dir: Path = OUT_DIR) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = {
        "tam-dinh-ngu-quan.svg": build_tam_dinh_ngu_quan_svg(),
        "long-ban-tay-cheiro.svg": build_long_ban_tay_svg(),
        "ba-ho-van-tay-galton.svg": build_ba_ho_van_tay_svg(),
        "thap-hinh-khi-than-tam.svg": build_thap_hinh_khi_than_tam_svg(),
    }
    written: list[Path] = []
    for name, content in files.items():
        ET.fromstring(content)
        low = content.lower()
        for bad in FORBIDDEN_PURPLE:
            if bad in low:
                raise ValueError(f"{name} contains forbidden purple {bad}")
        for tok in FORBIDDEN_TOKENS:
            if tok.lower() in low:
                raise ValueError(f"{name} contains forbidden token {tok}")
        path = out_dir / name
        path.write_text(content, encoding="utf-8")
        written.append(path)
    return written


if __name__ == "__main__":
    paths = generate_all()
    for p in paths:
        print(f"OK {p.relative_to(ROOT)} ({p.stat().st_size} bytes)")
