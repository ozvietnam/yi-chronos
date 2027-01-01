#!/usr/bin/env python3
"""Biên dịch 2 ấn bản thực chứng tự chủ lên kệ Thư viện web (`data/restored_books/` -> `6/6` PDF).

100% nghiên cứu thực chứng tự chủ của YI-Chronos (tái lập từ `docs/nghien-cuu-bat-tu/` và
`docs/nghien-cuu-tet-2027/`), tuyệt đối không chứa bản dịch tiếng Việt hiện đại có bản quyền.
Bản xuất bản lọc sạch đường dẫn mã nguồn, nhánh git, PR, lộ trình nội bộ và thẻ kỹ thuật
máy để an toàn cho độc giả mà không sửa đổi báo cáo nghiên cứu gốc.

Chạy:
    .venv/bin/python3 scripts/build_pd_research_library_editions.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT_ROOT = ROOT / "data/restored_books"

_REL_LINK_RE = re.compile(r"\[([^\]]+)\]\((?!https?://|mailto:|#)([^)]+)\)")
_DEV_LINE_RE = re.compile(
    r"^\s*(?:-\s+\*\*(?:Nhánh|Mô-đun|Mã nguồn|Kịch bản|Nguồn `PUBLIC-DOMAIN`|Mở rộng nền tỷ lệ|Nhánh gốc|Cách tái lập|Tệp|Vá lỗi|Dữ liệu gốc tái lập|Dữ liệu số gốc|Mã tái lập|Bộ kiểm chứng chéo|Kiểm thử khóa nhất quán|Ngày thực hiện|Nguyên tắc)\b"
    r"|>\s*\*\*(?:Kính gửi|Người báo cáo|Ngày hoàn tất|Kỷ luật tái lập|Người viết|Nhánh|Kịch bản tái lập|Dữ liệu nguồn):"
    r"|##\s+4\.\s*Tái lập & Kiểm thử tự động\s*$"
    r"|.*PYTHONPATH=.*|.*pytest\s+tests/|.*không chỉnh sửa\*\*\s*bất kỳ mã nguồn|.*dln-tu-khoa-va-quan-he-chu-khach)"
)
_INLINE_CLEAN_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\|cos v1\|"), "abs(cos v1)"),
    (re.compile(r"\*\(liên kết kích hoạt khi\s*`?#\d+`?\s*gộp\)\*"), ""),
    (re.compile(r"\(đã gắn cảnh báo song song tại\s*`?#\d+`?\s*&\s*`?#\d+`?\)"), ""),
    (re.compile(r"\(đã gộp `PR\s*#\d+`\)"), ""),
    (re.compile(r"PR\s*`?#\d+`?"), ""),
    (re.compile(r"sau\s*`?#\d+`?\s*:\s*"), ""),
    (re.compile(r"`?agy/[a-zA-Z0-9._/-]+`?"), ""),
    (re.compile(r"\(nền `origin/main\s*@\s*[a-f0-9]+`\)"), ""),
    (re.compile(r"`?origin/main\s*@\s*[a-f0-9]+`?"), ""),
    # Thay thế theo ngữ cảnh trước khi quét đường dẫn tổng quát
    (re.compile(r"`?core/tiet_khi\.py`?"), "bộ tính tiết khí"),
    (re.compile(r"\s*\(`?data/ephemeris/de440s\.bsp`?\)"), ""),
    (re.compile(r"`?data/ephemeris/de440s\.bsp`?"), "tệp lịch thiên văn JPL DE440s"),
    (re.compile(r"`?data/restored_books/?`?"), "kho sách phục dựng"),
    (re.compile(r"`?data/seeds/danh_si_ha_lac\.json`?"), "bộ hồ sơ danh sĩ cổ"),
    (re.compile(r"`?data/than_so/master/compatibility_matrix\.json`?"), "ma trận tương hợp Thần Số"),
    (re.compile(r"`?engine/sky\.py`?"), "bộ tính thiên văn"),
    (re.compile(r"`?engine/gio_sinh/tim_gio\.py`?"), "bộ đối chiếu giờ sinh"),
    (re.compile(r"`?engine/ha_lac/tim_gio\.py`?"), "bộ đối chiếu giờ sinh"),
    (re.compile(r"`?engine/than_so/compatibility\.py`?(?:,\s*`?report_html\.py`?,\s*`?report_pdf\.py`?)?"), "bộ tính và xuất báo cáo tương hợp Thần Số"),
    (re.compile(r"`?engine/bat_tu/compatibility\.py`?"), "bộ tính tương hợp Bát Tự"),
    (re.compile(r"`?engine/bat_tu/thap_than\.py`?"), "bộ tính Thập Thần"),
    (re.compile(r"`?engine/than_so/cycles\.py`?"), "bộ tính chu kỳ Thần Số"),
    (re.compile(r"`?engine/phong_thuy/tet_xuat_hanh\.py`?"), "bộ lịch xuất hành Tết"),
    (re.compile(r"`?engine/bat_tu/?(?![a-zA-Z0-9_])`?"), "mô-đun kiểm chứng Bát Tự"),
    (re.compile(r"tách rõ 2 thông điệp\s*`?overall\.base_rate_note`?,\s*hiển thị trực tiếp tại\s*`?QuickTasksPanel\.vue`?"), "hiển thị rõ tỷ lệ nền trực tiếp trên giao diện luận giải"),
    (re.compile(r"hiển thị trực tiếp trên\s*`?ThanSoPanel\.vue`?"), "hiển thị trực tiếp trên màn hình Thần Số học"),
    (re.compile(r"`?report_html\.py`?,\s*`?report_pdf\.py`?"), "báo cáo web và PDF"),
    (re.compile(r"`?report_html\.py`?|`?report_pdf\.py`?"), "báo cáo"),
    (re.compile(r"`?ThanSoPanel\.vue`?"), "màn hình Thần Số học"),
    (re.compile(r"`?QuickTasksPanel\.vue`?"), "màn hình tác vụ nhanh"),
    (re.compile(r"`?overall\.base_rate_note`?"), "ghi chú tỷ lệ nền"),
    (re.compile(r"`?scripts/bat_tu_lab/[^`]*`?\s*(?:→|->)\s*`?docs/nghien-cuu-bat-tu/[^`]*`?"), "bộ số liệu thực chứng tự chủ"),
    (re.compile(r"`?(?:engine|scripts|tests|docs|data|core|api|client)/[^`\s),;]+`?"), "bộ dữ liệu kiểm chứng"),
    (re.compile(r"\b(?:engine|scripts|tests|docs|data|core|api|client)/[a-zA-Z0-9_./:-]+"), "bộ dữ liệu kiểm chứng"),
    (re.compile(r"`?so-lieu-[a-zA-Z0-9_.-]+\.json`?"), "bộ số liệu thực chứng"),
    (re.compile(r"`?danh_si_ha_lac\.json`?"), "bộ hồ sơ danh sĩ cổ"),
    (re.compile(r"`?base_rate_empirical\.json`?"), "bảng tỷ lệ nền thực nghiệm"),
    (re.compile(r"`?measure_monograph_base_rates\.py(?::\d+(?:-\d+)?)?`?"), "bộ đo tỷ lệ nền"),
    (re.compile(r"`?trach_nhat\.py`?"), "mô-đun lịch pháp"),
    (re.compile(r"`?tim_gio\.py`?"), "bộ đối chiếu giờ sinh"),
    (re.compile(r"`?vat_ly_kien_truc\.py`?"), "mô hình vật lý kiến trúc"),
    (re.compile(r"`?menh_hop_cach\.py`?"), "bộ xét hợp cách Hà Lạc"),
    (re.compile(r"`?benh_thuoc_detector\.py`?"), "bộ nhận diện bệnh–thuốc"),
    (re.compile(r"`?gieo_duyen\.py`?"), "bộ gieo duyên hợp tuổi"),
    (re.compile(r"`?compatibility\.py`?"), "bộ tính tương hợp"),
    (re.compile(r"`?hoa_cong\.py`?"), "bộ tính hóa công"),
    (re.compile(r"`?suc_khoe\.py`?"), "bộ luận sức khỏe"),
    (re.compile(r"`?hoa_giai\.py`?"), "bộ gợi ý điều hòa"),
    (re.compile(r"`?di_biet_sach\.py`?"), "bảng dị biệt sách cổ"),
    (re.compile(r"`?so_doi_song_ty_le\.py`?"), "bảng tỷ lệ sổ đời sống"),
    (re.compile(r"`?\bcast\.py`?"), "bộ lập lá số"),
    (re.compile(r"`?test_kiem_chung_bat_tu_dot_\d+\.py`?\s*\([^)]*\)"), "đã qua kiểm thử tự động"),
    (re.compile(r"`?test_kiem_chung_bat_tu_dot_\d+\.py`?"), "bộ kiểm thử tự động"),
    (re.compile(r"`?kiem_chung_bat_tu_dot_\d+\.py`?"), "kịch bản đo thực chứng"),
    (re.compile(r"\s*\(`?zero_pii:\s*true`?\)"), ""),
    (re.compile(r"\s*\(`?zero_llm:\s*true`?\)"), ""),
    (re.compile(r"`?zero_pii:\s*true`?"), "không dữ liệu cá nhân"),
    (re.compile(r"`?zero_llm:\s*true`?"), "không gọi mô hình ngôn ngữ trả phí"),
    (re.compile(r"\|\s*Năm\s*\|\s*Can/Chi\s*\|"), "| Năm | Địa chi |"),
    (re.compile(r"`?EXIT=0`?"), "thành công"),
    (re.compile(r"\(\s*`?(?:0[\s-]?LLM|Zero-PII)`?\s*\)"), ""),
    (re.compile(r"`?(?:0[\s-]?LLM|Zero-PII)`?\s*[·,/\s]*"), ""),
    (re.compile(r"`?PUBLIC-DOMAIN`?"), "phạm vi công cộng"),
    (re.compile(r"`?TIER_C_HERITAGE_CONSENSUS`?"), "quy ước cổ thư"),
    (re.compile(r"`?TIER_C`?"), "quy ước cổ thư"),
    # Không ăn dấu backtick mở của cụm đa từ kiểu `ADR-0002 (chỉ đạo ...)`
    (re.compile(r"`ADR-\d+[^`]*`"), "chuẩn học thuật trích dẫn minh bạch"),
    (re.compile(r"`?ADR-\d+`?\s*[·,/\s]*"), ""),
    (re.compile(r"\(`?Iron Rules?\s*#[0-9/#]+\s*`?\)"), ""),
    (re.compile(r"`?Iron Rules?\s*#[0-9/#]+`?"), "nguyên tắc đọc đồng dạng"),
    (re.compile(r"`?W\d+-\d+`?"), "bài kiểm định lịch sử"),
    (re.compile(r"\bPull Request\b"), "bản cập nhật"),
    (re.compile(r"\bpytest\b"), "bộ kiểm thử"),
    (re.compile(r"Kiểm thử \(`bộ kiểm thử`\)"), "Kiểm thử"),
    (re.compile(r"(?<![A-Za-z0-9-])(\d{2})-[A-Z0-9-]+\.md\b"), r"Chuyên khảo \1"),
    (re.compile(r"Ý nghĩa cho CEO:"), "Ý nghĩa thực tiễn:"),
    (re.compile(r"\(Dành cho chủ dự án\)"), ""),
    (re.compile(r"\bchủ dự án\b"), "ban biên tập"),
    (re.compile(r"\bcho CEO\b"), "cho độc giả"),
    (re.compile(r"\bCEO Anh Thắng\b"), "ban biên tập"),
    (re.compile(r"\bCEO\b"), "người đọc"),
    (re.compile(r"bởi\s*`?yi-bat-tu`?"), "bởi Viện Bát Tự Thực Chứng"),
    (re.compile(r"\b`?yi-chronos`?\b"), "YI-Chronos"),
    (re.compile(r"\b`?yi-bat-tu`?\b"), "Viện Bát Tự Thực Chứng"),
    (re.compile(r"\b`?yi-tu-vi`?\b"), "Viện Tử Vi Thực Chứng"),
    (re.compile(r"\(\s*nhánh\s*\)"), ""),
    (re.compile(r"\bnhánh\s*,"), ""),
    (re.compile(r"Ma trận\s+ma trận tương hợp Thần Số"), "Ma trận tương hợp Thần Số"),
    (re.compile(r"chuẩn\s+chuẩn học thuật trích dẫn minh bạch"), "chuẩn học thuật trích dẫn minh bạch"),
    (re.compile(r"Viện Bát Tự Thực Chứng\s*·\s*Viện Bát Tự Thực Chứng"), "Viện Bát Tự Thực Chứng"),
    (re.compile(r"(\*\*|\|\s*)bộ đối chiếu giờ sinh\b"), r"\1Bộ đối chiếu giờ sinh"),
    (re.compile(r"Bộ ghép đôi bộ tính tương hợp"), "Bộ ghép đôi tương hợp"),
    (re.compile(r"mô-đun ghép đôi bộ tính tương hợp"), "bộ ghép đôi tương hợp"),
    (re.compile(r"cặp bộ tính tương hợp"), "cặp hàm tương hợp"),
    (re.compile(r"Mô-đun bộ xét hợp cách Hà Lạc"), "Bộ xét hợp cách Hà Lạc"),
    (re.compile(r"so-lieu-dot-\*\.json"), "bộ số liệu thực chứng"),
    (re.compile(r"docs/nghien-cuu-bat-tu/so-lieu-dot-\d+\.json"), "bộ số liệu thực chứng"),
    (re.compile(r"so-lieu-dot-\d+\.json"), "bộ số liệu thực chứng"),
    (re.compile(r"core/true_solar_time\.py"), "bộ tính Giờ Mặt Trời thật"),
    (re.compile(r"core/doi_gio\.py"), "bộ quy đổi giờ lịch sử"),
    (re.compile(r"core/tiet_khi\.py"), "bộ tính tiết khí"),
    (re.compile(r"core/lunar_calendar\.py"), "bộ lịch âm dương"),
    (re.compile(r"engine/phong_thuy/trach_nhat\.py"), "bộ tính Trạch Nhật"),
    (re.compile(r"engine/phong_thuy/tet_xuat_hanh\.py"), "bộ tính ngày Tết"),
    (re.compile(r"\boverlap_note_present_days\b"), "số ngày có cảnh báo trùng phương"),
    (re.compile(r"\bminute_loop_cross_check_ok\s*=\s*true\b"), "đã đối chiếu chéo vòng lặp từng phút"),
    (re.compile(r"\bADR-0040\b"), "quy chuẩn đổi giờ lịch sử"),
    (re.compile(r"hệ\s+mô-đun kiểm chứng Bát Tự"), "mô-đun kiểm chứng Bát Tự"),
    (re.compile(r"bộ dữ liệu kiểm chứng\s*(?:→|->)\s*bộ dữ liệu kiểm chứng"), "bộ số liệu thực chứng"),
    (re.compile(r"hệ hệ thống đối soát"), "bộ kiểm chứng"),
    (re.compile(r"(?:bộ dữ liệu kiểm chứng,\s*){2,}bộ dữ liệu kiểm chứng"), "bộ dữ liệu kiểm chứng"),
    (re.compile(r"tham khảo\s*\(quy ước cổ thư\)"), "tham khảo cổ thư"),
    (re.compile(r"—\s*đã đồng bộ sau\s+`#917`\s*&\s*`#922`"), "— đã đồng bộ sau hiệu đính"),
    (re.compile(r"—\s*đã khử\s+`2`\s+lỗi cấu trúc ở\s+`#917`\s*&\s*`#922`"), "— đã khử `2` lỗi cấu trúc sau hiệu đính"),
    (re.compile(r"\s*\(dự phòng trung tính\s+`#917`\)"), " (dự phòng trung tính)"),
    (re.compile(r"sau\s+`#917`\s*\(khử trùng\)\s*và\s+`#922`\s*\(dùng chung\s+`resolve_thap_than_element(?:\(\))?`\)"), "sau khi khử trùng và dùng chung hàm tra thập thần"),
    (re.compile(r"\(giảm\s+`215`\s+bộ sau\s+`#917`\+`#922`\)"), "(giảm `215` bộ sau hiệu đính)"),
    (re.compile(r"\(đã xong từ\s+`#917`\):"), "(đã hiệu đính):"),
    (re.compile(r"Sau khi\s+`#922`\s+sửa lỗi"), "Sau khi sửa lỗi"),
    (re.compile(r"\*\(trước\s+`#922`:"), "*(trước hiệu đính:"),
    (re.compile(r"`#917`\s*\+\s*`#922`\s*đã khử trọn"), "Bản hiệu đính đã khử trọn"),
    (re.compile(r"\b40 Đợt\b"), "40 Chặng"),
    (re.compile(r"\|\s*Đợt\s*\|"), "| Chặng |"),
    (re.compile(r"\bĐợt(?=\s+\d+)"), "Chặng"),
    # Ca 382: làm sạch tên hàm nội bộ, nhãn vận hành, jargon thống kê & tác giả hiện đại có bản quyền
    (re.compile(r"tim_gio\._nam_am_nay"), "biến năm âm hiện tại"),
    (re.compile(r"can_phe_minh"), "số can phe mình"),
    (re.compile(r"chi_thang_phe_minh"), "số chi tháng phe mình"),
    (re.compile(r"chi_phe_minh"), "số chi phe mình"),
    (re.compile(r"\bphe_minh\b"), "tỷ lệ phe mình"),
    (re.compile(r"\bBANG_DIEU_HAU\b"), "bảng Điều hầu"),
    (re.compile(r"Bảng Phân Loại 3 Cột Tổng Hợp \(Chặng 1 \+ Chặng 2\) cho ban biên tập", re.I), "Bảng Phân Loại 3 Cột Tổng Hợp (Chặng 1 + Chặng 2)"),
    (re.compile(r"Bảng Phân Loại 3 Cột cho ban biên tập", re.I), "Bảng Phân Loại 3 Cột Tổng Hợp"),
    (re.compile(r"chỉ đạo ban biên tập 28/12/2026", re.I), "nguyên tắc học thuật"),
    (re.compile(r"5 Khuyến Nghị Bàn Giao Cho `?YI-Chronos`?", re.I), "5 Khuyến Nghị Kiến Trúc Tổng Hợp"),
    (re.compile(r"Bàn Giao Cho `?YI-Chronos`?", re.I), "Kiến Trúc Tổng Hợp"),
    (re.compile(r"ban biên tập", re.I), "nhóm nghiên cứu"),
    (re.compile(r"Kho dữ liệu cục bộ", re.I), "kho tư liệu cổ tịch"),
    (re.compile(r"28/12/2026"), "12/2026"),
    (re.compile(r"p_Bonf_(\d+)"), r"p hiệu chỉnh (×\1)"),
    (re.compile(r"\bp_Bonf\b"), "p hiệu chỉnh"),
    (re.compile(r"α_Bonf"), "α hiệu chỉnh"),
    (re.compile(r"\bBonferroni\b"), "hiệu chỉnh đa giả thuyết"),
    (re.compile(r"\bBonf\b"), "đa giả thuyết"),
    (re.compile(r"\bAUROC\b"), "độ phân biệt ROC"),
    (re.compile(r"\bLOOCV\b"), "kiểm chéo từng mẫu"),
    (re.compile(r"Dự Đoán Theo Tứ Trụ\s*\([^)]*\)", re.I), "tài liệu Tứ Trụ hiện đại"),
    (re.compile(r"Dự Đoán Theo Tứ Trụ", re.I), "tài liệu Tứ Trụ hiện đại"),
    (re.compile(r"Tân Biên đối chiếu", re.I), "bản hiện đại đối chiếu"),
    (re.compile(r"Tân Biên", re.I), "bản hiện đại đối chiếu"),
    (re.compile(r"(\d+)\s+lá\s+\*?Thiệu V[ĩỹ] Hoa\*?", re.I), r"\1 lá mẫu đối chiếu"),
    (re.compile(r"bộ\s+\*?Thiệu V[ĩỹ] Hoa\*?", re.I), "bộ đối chiếu hiện đại"),
    (re.compile(r"bảng\s+\*?Thiệu V[ĩỹ] Hoa\*?", re.I), "bảng đối chiếu hiện đại"),
    (re.compile(r"sách\s+\*?Thiệu V[ĩỹ] Hoa\*?", re.I), "tài liệu đối chiếu hiện đại"),
    (re.compile(r"Thiệu V[ĩỹ] Hoa", re.I), "học giả hiện đại"),
    (re.compile(r"(\d+)\s+lá\s+\*?học giả hiện đại\*?", re.I), r"\1 lá mẫu đối chiếu"),
    (re.compile(r"Xuân Cang", re.I), "học giả hiện đại"),
    (re.compile(r"Tử Vi Hàm Số", re.I), "sách đối chiếu"),
    (re.compile(r"de440s\.bsp", re.I), "JPL DE440s"),
    (re.compile(r"de421\.bsp", re.I), "JPL DE421"),
    # P2: làm sạch định danh snake_case nội bộ trong bản xuất bản Bát Tự
    (re.compile(r"\bphu_uc_route\b"), "nhóm quy tắc Phù Ức"),
    (re.compile(r"\bsuc_dung_than\b"), "sức Dụng thần"),
    (re.compile(r"\bnguyen_luu_trace\b"), "dấu vết Nguyên Lưu"),
    (re.compile(r"\btong_cach_route\b"), "nhóm quy tắc Tòng Cách"),
    (re.compile(r"\bvuong_suy_dao_nghich\b"), "đảo nghịch vượng–suy"),
    (re.compile(r"\bnu_menh\b"), "nữ mệnh"),
    (re.compile(r"\bearly_zi\b"), "giờ Tý sớm"),
    (re.compile(r"\blate_zi\b"), "giờ Tý muộn"),
    (re.compile(r"\bn_full\b"), "cỡ mẫu đầy đủ"),
    (re.compile(r"\bmc_p\b"), "p mô phỏng"),
    (re.compile(r"\bfirst_202\b"), "202 dòng đầu"),
    (re.compile(r"\bfirst_219\b"), "219 dòng đầu"),
    (re.compile(r"\ball_386\b"), "đủ 386 dòng"),
    (re.compile(r"\ball_353\b"), "đủ 353 dòng"),
    (re.compile(r"\bp_raw\b"), "p gốc"),
    (re.compile(r"\bp_strat\b"), "p phân tầng"),
    (re.compile(r"\bOR_adj\b"), "tỷ số chênh hiệu chỉnh"),
    (re.compile(r"\braw_thuoc_present_rate\b"), "tỷ lệ có thuốc thô"),
    (re.compile(r"\bthuoc_present\b"), "có thuốc"),
    (re.compile(r"\breduce_number\b"), "rút gọn số"),
    (re.compile(r"\bn_moc\b"), "số mốc"),
    (re.compile(r"\bday_nap_am\b"), "Nạp Âm ngày"),
    (re.compile(r"\byear_nap_am\b"), "Nạp Âm năm"),
    (re.compile(r"\bday_pillar\b"), "trụ ngày"),
    (re.compile(r"\byear_pillar\b"), "trụ năm"),
    (re.compile(r"\bmonth_pillar\b"), "trụ tháng"),
    (re.compile(r"\bhanh_dau\b"), "hành đầu"),
    (re.compile(r"\blay_cung\b"), "lấy cung"),
    (re.compile(r"\bdung_than_elements\b"), "ngũ hành Dụng thần"),
    (re.compile(r"\bdung_than\b"), "Dụng thần"),
    (re.compile(r"\bky_than\b"), "Kỵ thần"),
    (re.compile(r"\bcontainment_min\b"), "mức trùng tối thiểu"),
    (re.compile(r"\bkhong_hop_cach\b"), "không hợp cách"),
    (re.compile(r"\bentry_idx\b"), "chỉ số mục"),
    (re.compile(r"\bxuat_hanh\b"), "xuất hành"),
    (re.compile(r"\bkhai_truong\b"), "khai trương"),
    (re.compile(r"\bevaluate_tet_day\b"), "hàm đánh giá ngày Tết"),
    (re.compile(r"\bmarriage_years\b"), "năm kết hôn"),
    (re.compile(r"\bhn_nam_chi_ngay\b"), "hôn nhân theo chi ngày nam"),
    (re.compile(r"\bbranch_353\b"), "353 dòng theo chi"),
    (re.compile(r"\bchua_tach\b"), "chưa tách"),
    (re.compile(r"\bdieu_hau\b"), "Điều hầu"),
    (re.compile(r"\bcach_doc_thu_hai\b"), "cách đọc thứ hai"),
    (re.compile(r"\bvan_nghe\b"), "văn nghệ"),
    (re.compile(r"\bquan_chinh_khoa\b"), "quan chính khoa"),
    (re.compile(r"\bvan_nam\b"), "vận năm"),
    (re.compile(r"\bphong_luu\b"), "phong lưu"),
    (re.compile(r"\bkeep_master\b"), "giữ bản gốc"),
    (re.compile(r"\bco_goc\b"), "có gốc"),
    (re.compile(r"\bbi_dung\b"), "bị dùng"),
    (re.compile(r"\btn_quy_nhan\b"), "quý nhân"),
    (re.compile(r"\bSO_NAM_HAN\b"), "số năm hạn"),
    (re.compile(r"\bHAO_DANG_VI\b"), "hào đương vị"),
    (re.compile(r"\bCHO_SACH_LECH\b"), "chỗ sách lệch"),
    (re.compile(r"\bPATH_NHUOC_THIEU_TRO\b"), "nhánh nhược thiếu trợ"),
    (re.compile(r"\bALL_PATHS\b"), "mọi nhánh"),
    (re.compile(r"\bSVH_61\b"), "61 lá mẫu"),
    (re.compile(r"\btan_da\b"), "Tản Đà"),
    (re.compile(r"\bnguyen_hien_le\b"), "Nguyễn Hiền Lê"),
    (re.compile(r"\bto_hoai\b"), "Tô Hoài"),
    # [385-PDF-02]: dọn sạch tên biến/hàm/hằng số Python, ghi chép kỹ thuật & JSON còn sót
    (re.compile(r"Số liệu JSON"), "Tệp số liệu"),
    (re.compile(r"tn17_life_modules_and_errata\.classical_errata_manifest\.entries"), "mục sổ đính chính các lá sách cổ"),
    (re.compile(r"\bclassical_errata_manifest\b"), "sổ đính chính cổ thư"),
    (re.compile(r"extract_tu_tru\s+không trả\s+`?nap_am`?/`?element`?"), "hàm tách tứ trụ không trả về Nạp Âm hoặc ngũ hành"),
    (re.compile(r"personal_year\(day,\s*month,\s*2027\)"), "hàm tính năm cá nhân (ngày, tháng, 2027)"),
    (re.compile(r"min\(death_year,\s*birth_year\s*\+\s*80\)"), "giá trị nhỏ hơn giữa năm mất và năm sinh cộng 80"),
    (re.compile(r"giữ bản gốc=True"), "giữ số chủ = đúng"),
    (re.compile(r"giữ bản gốc=False"), "giữ số chủ = sai"),
    (re.compile(r"NAP_AM_RING\s*=\s*\('kim',\s*'thủy',\s*'hỏa',\s*'thổ',\s*'mộc'\)"), "vòng Nạp Âm = ('kim', 'thủy', 'hỏa', 'thổ', 'mộc')"),
    (re.compile(r"hành_nạp_âm\s*=\s*NAP_AM_RING\[\(\(c // 2\) \+ \(\(z // 2\) % 3\)\) % 5\]"), "hành nạp âm = vòng Nạp Âm[(⌊c/2⌋ + (⌊z/2⌋ mod 3)) mod 5]"),
    (re.compile(r"lấy cung\.nap_am"), "Nạp Âm của hàm lấy cung"),
    (re.compile(r"compatibility\.NAP_AM_MAP"), "bảng Nạp Âm của bộ tương hợp"),
    (re.compile(r"\bNAP_AM_MAP\b"), "bảng tra Nạp Âm"),
    (re.compile(r"\bNAP_AM_RING\b"), "vòng Nạp Âm"),
    (re.compile(r"do_vuong\.chỗ sách lệch\s*=\s*9"), "bảng độ vượng (chỗ sách lệch) = 9"),
    (re.compile(r"cach_cuc\.chỗ sách lệch\s*=\s*10"), "bảng cách cục (chỗ sách lệch) = 10"),
    (re.compile(r"cach_cuc\.CHO_SACH_LECH_DAC_BIET\s*=\s*7"), "bảng cách cục đặc biệt (chỗ sách lệch) = 7"),
    (re.compile(r"Dụng thần\.chỗ sách lệch\s*=\s*5"), "bảng Dụng thần (chỗ sách lệch) = 5"),
    (re.compile(r"than_sat\.in_sai\s*=\s*9"), "bảng thần sát (lỗi in) = 9"),
    (re.compile(r"counts\.ti_kiep"), "số đếm Tỷ–Kiếp"),
    (re.compile(r"all_quai_have_4_cat_4_hung\s*=\s*true"), "mọi quẻ đều đủ 4 hướng cát và 4 hướng hung"),
    (re.compile(r"có thuốc\s*=\s*False"), "không có thuốc"),
    (re.compile(r"\bis_tong\s*=\s*True\b"), "thuộc cách Tòng"),
    (re.compile(r"Hoàng Đạo\s*\(`?True`?\)"), "Hoàng Đạo"),
    (re.compile(r"Hắc Đạo\s*\(`?False`?\)"), "Hắc Đạo"),
    (re.compile(r"TODO:\s*cross-ref TNK từ hoa_cong"), "chưa đối chiếu Thiên Nguyên Khí từ phần hóa công"),
    (re.compile(r"\(\*TODO\*\)|\(`TODO`\)"), "(*chưa cài đặt*)"),
    (re.compile(r"raw\s*=\s*rút gọn số\(month\)\s*\+\s*rút gọn số\(day\)\s*\+\s*rút gọn số\(2027\)"), "tổng thô = rút gọn số(tháng) + rút gọn số(ngày) + rút gọn số(2027)"),
    (re.compile(r"rút gọn số\(raw,\s*"), "rút gọn số(tổng thô, "),
    (re.compile(r"Asia/Ho_Chi_Minh"), "múi giờ Việt Nam (Hồ Chí Minh, UTC+7)"),
    (re.compile(r"\b20_000\b"), "20.000"),
    (re.compile(r"\b(?:seed|SEED)\s*=\s*(\d+)\b"), r"hạt giống ngẫu nhiên \1"),
    (re.compile(r"\b2 seed độc lập\b"), "2 hạt giống ngẫu nhiên độc lập"),
    (re.compile(r"\bHai seed độc lập\b"), "Hai hạt giống ngẫu nhiên độc lập"),
    (re.compile(r"\bmỗi seed độc lập\b"), "mỗi hạt giống ngẫu nhiên độc lập"),
    (re.compile(r"×\s*2\s+seed\b"), "× 2 hạt giống ngẫu nhiên"),
    (re.compile(r"\bSeed\s+(`?(?:loi_hao|lời hào)`?)"), r"Dữ liệu khởi tạo \1"),
    (re.compile(r"\bphủ seed\s+(`?TC3`?)"), r"phủ dữ liệu khởi tạo \1"),
    (re.compile(r"\bNhóm\s*&\s*Seed\b"), "Nhóm & Hạt giống ngẫu nhiên"),
    (re.compile(r"\bSpouse Check\b"), "Kiểm tra cung phối"),
    (re.compile(r"0/binh_hoa"), "0 / bình hòa"),
    (re.compile(r"3/rat_thuan"), "3 / rất thuận"),
    (re.compile(r"2/thuan"), "2 / thuận"),
    (re.compile(r"1/thuan"), "1 / thuận"),
    (re.compile(r"NHƯỢC_THIẾU_TRỢ_CHUNG\s*\(`?nhánh nhược thiếu trợ`?\)"), "nhánh nhược thiếu trợ chung"),
    (re.compile(r"NHƯỢC_THIẾU_TRỢ_CHUNG"), "nhánh nhược thiếu trợ chung"),
    (re.compile(r"NHƯỢC_TÀI_TRÙNG_ĐIỆP_ẤN_BỊ_KHẮC"), "nhánh nhược, tài trùng điệp, ấn bị khắc"),
    (re.compile(r"\$D_4\$|\bD_4\b"), "D₄"),
    (re.compile(r"R²_1"), "R²₁"),
    (re.compile(r"α_family"), "α nhóm"),
    (re.compile(r"α_strict"), "α chặt"),
    (re.compile(r"α_per_test"), "α từng phép kiểm"),
    (re.compile(r"Δ_ĐạiVận"), "Δ Đại Vận"),
    (re.compile(r"Δ_LưuNiên"), "Δ Lưu Niên"),
    (re.compile(r"Δ_ĐV"), "Δ ĐV"),
    (re.compile(r"Δ_LN"), "Δ LN"),
    (re.compile(r"\bp_max_6\b"), "p cực đại (6 mốc)"),
    (re.compile(r"\bp_label_perm\b"), "p hoán vị nhãn"),
    (re.compile(r"\bp_chart_phe_perm\b"), "p hoán vị phe cấp lá"),
    (re.compile(r"\bp_k\b"), "pₖ"),
    (re.compile(r"\bTY_LE_PHAN_TRAM\b"), "tỷ lệ phần trăm"),
    (re.compile(r"\bCHO_SACH_LECH_DAC_BIET\b"), "chỗ sách lệch (cách đặc biệt)"),
    (re.compile(r"\bGOOD_NAME_HEXAGRAMS\b"), "danh sách quẻ tên tốt"),
    (re.compile(r"\bHAO_KHONG_DANG_VI\b"), "bảng hào không đương vị"),
    (re.compile(r"\bDIA_THRESHOLD\b"), "ngưỡng Địa"),
    (re.compile(r"\bTANG_CAN_DO\b"), "bảng Tàng Can theo độ hoàng đạo"),
    (re.compile(r"\bSAO_DA_GO\b"), "các sao đã gỡ bỏ"),
    (re.compile(r"\bTTT_json_219\b"), "bộ 219 lá Trích Thiên Tủy"),
    (re.compile(r"\bTTT_219\b"), "219 lá Trích Thiên Tủy"),
    (re.compile(r"\bSVH_engine_61\b"), "bộ 61 lá mẫu đối chiếu"),
    (re.compile(r"\bL0_sample\b"), "L0 (mẫu)"),
    (re.compile(r"\bL1_sample\b"), "L1 (mẫu)"),
    (re.compile(r"\bL0_full\b"), "L0 (toàn bộ)"),
    (re.compile(r"\bOR_MH\b"), "tỷ số chênh Mantel–Haenszel"),
    (re.compile(r"\b_NGUONG_NGHIENG\b"), "ngưỡng nghiêng"),
    (re.compile(r"\b_NGUONG_RO\b"), "ngưỡng rõ ràng"),
    (re.compile(r"\b_DO_DOC\b"), "hệ số độ dốc"),
    (re.compile(r"\b_TRAN\b"), "trần xác suất"),
    (re.compile(r"\b_spouse_check\b"), "bước đối chiếu cung phối"),
    (re.compile(r"\bresolve_thap_than_element\b"), "hàm tra ngũ hành thập thần"),
    (re.compile(r"\banalyze_compatibility\b"), "hàm phân tích tương hợp"),
    (re.compile(r"\bhl_menh_hop_cach_grade\b"), "bậc hợp cách Hà Lạc"),
    (re.compile(r"\bthuc_thuong_ti_kiep_tai\b"), "Thực–Thương và Tỷ–Kiếp tài"),
    (re.compile(r"\btc_nam_tai_nhieu_than_nhuoc\b"), "tài chính nam tài nhiều thân nhược"),
    (re.compile(r"\btc_tai_vuong_than_nhuoc\b"), "tài chính tài vượng thân nhược"),
    (re.compile(r"\btv_tai_nhieu_van_ti_kiep\b"), "tư vấn tài nhiều vận tỷ kiếp"),
    (re.compile(r"\btv_tai_nhieu_nha_cua\b"), "tư vấn tài nhiều nhà cửa"),
    (re.compile(r"\btv_tai_nhieu_can_an\b"), "tư vấn tài nhiều cần ấn"),
    (re.compile(r"\btc_thuong_quan_tai_nghe\b"), "tài chính Thương Quan tài nghệ"),
    (re.compile(r"\btc_thuong_quan_kieu\b"), "tài chính Thương Quan kiêu"),
    (re.compile(r"\bhn_nam_tai_nhieu\b"), "hôn nhân nam tài nhiều"),
    (re.compile(r"\bhn_thuong_quan\b"), "hôn nhân Thương Quan"),
    (re.compile(r"\bexact_cov_share_pct\b"), "tỷ trọng phương sai chính xác"),
    (re.compile(r"\bthien_khac_dia_xung\b"), "thiên khắc địa xung"),
    (re.compile(r"\bngay_xung_khac_nam\b"), "ngày xung khắc năm"),
    (re.compile(r"\bvan_xung_de_cuong\b"), "vận xung đề cương"),
    (re.compile(r"\bany_xung_hinh_hai\b"), "có bất kỳ Xung, Hình hoặc Hại"),
    (re.compile(r"\bthien_nguyen_khi\b"), "Thiên nguyên khí"),
    (re.compile(r"\bdieu_hau_hanh_dau\b"), "hành đầu Điều hầu"),
    (re.compile(r"\bdung_than_element\b"), "hành Dụng thần"),
    (re.compile(r"\bky_than_elements\b"), "ngũ hành Kỵ thần"),
    (re.compile(r"\bdanh_gia_nhat_chu\b"), "hàm đánh giá nhật chủ"),
    (re.compile(r"\btue_van_cung_gap\b"), "tuế vận cùng gặp"),
    (re.compile(r"\btu_vi_plus_bat_tu\b"), "Tử Vi + Bát Tự"),
    (re.compile(r"\btu_vi_plus_ha_lac\b"), "Tử Vi + Hà Lạc"),
    (re.compile(r"\bbenh_thuoc_grade\b"), "bậc Bệnh–Thuốc"),
    (re.compile(r"\bcompatible_years\b"), "các năm tương hợp"),
    (re.compile(r"\bcount_histogram\b"), "phân bố tần suất"),
    (re.compile(r"\bdia_nguyen_khi\b"), "Địa nguyên khí"),
    (re.compile(r"\bfull_day_jaccard\b"), "độ trùng Jaccard trọn ngày"),
    (re.compile(r"\bhl_nguyen_duong\b"), "hào Nguyên Đường"),
    (re.compile(r"\bnguyen_element\b"), "hành nguyên đầu"),
    (re.compile(r"\bphan_phuc_ngam\b"), "phản/phục ngâm"),
    (re.compile(r"\bcat_hung_score\b"), "điểm cát–hung"),
    (re.compile(r"\bcombined_all_3\b"), "gộp cả 3 môn"),
    (re.compile(r"\bextract_tu_tru\b"), "hàm tách tứ trụ"),
    (re.compile(r"\bhl_tien_thien\b"), "quẻ Tiên Thiên"),
    (re.compile(r"\bso_tiet_sxtwl\b"), "chỉ số tiết khí"),
    (re.compile(r"\bcach_cuc_chinh\b"), "cách cục chính"),
    (re.compile(r"\bcach_dac_biet\b"), "cách đặc biệt"),
    (re.compile(r"\bhl_hau_thien\b"), "quẻ Hậu Thiên"),
    (re.compile(r"\bmenh_hop_cach\b"), "bộ xét hợp cách Hà Lạc"),
    (re.compile(r"\bpersonal_year\b"), "năm cá nhân"),
    (re.compile(r"\bsummary_score\b"), "điểm tổng hợp"),
    (re.compile(r"\btinh_do_vuong\b"), "hàm tính độ vượng"),
    (re.compile(r"\bvuong_nhuoc_40\b"), "vượng/nhược (ngưỡng 40%)"),
    (re.compile(r"\badverse_year\b"), "năm biến cố"),
    (re.compile(r"\bdung_bi_khac\b"), "Dụng thần bị khắc"),
    (re.compile(r"\blap_xuan_iso\b"), "thời điểm Lập Xuân ISO"),
    (re.compile(r"\bpriority_dir\b"), "hướng ưu tiên"),
    (re.compile(r"\bsau_dong_chi\b"), "cờ sau Đông Chí"),
    (re.compile(r"\bstrength_tag\b"), "nhãn độ vượng"),
    (re.compile(r"\bstrong_clean\b"), "mạnh và sạch"),
    (re.compile(r"\bthap_than_of\b"), "hàm xác định thập thần"),
    (re.compile(r"\bdi_biet_sach\b"), "bảng dị biệt sách cổ"),
    (re.compile(r"\bdm_too_weak\b"), "nhật chủ quá nhược"),
    (re.compile(r"\bcuc_vuong_80\b"), "cực vượng (≥ 80%)"),
    (re.compile(r"\btien_reduced\b"), "số rút gọn Tiên Thiên"),
    (re.compile(r"\btn_khac_menh\b"), "Thai nguyên khắc mệnh"),
    (re.compile(r"\btn_sinh_menh\b"), "Thai nguyên sinh mệnh"),
    (re.compile(r"\bchu_bi_chan\b"), "chữ bị chặn"),
    (re.compile(r"\bdia_reduced\b"), "số rút gọn Địa"),
    (re.compile(r"\bkhanh_tuong\b"), "khanh tướng"),
    (re.compile(r"\bkhong_co_gi\b"), "không có gì"),
    (re.compile(r"\btu_vi_only\b"), "chỉ Tử Vi"),
    (re.compile(r"\bbat_tu_only\b"), "chỉ Bát Tự"),
    (re.compile(r"\bha_lac_only\b"), "chỉ Hà Lạc"),
    (re.compile(r"\bcast_bat_tu\b"), "hàm lập lá số Bát Tự"),
    (re.compile(r"\bblocked_el\b"), "hành bị tắc mạch"),
    (re.compile(r"\bbirth_year\b"), "năm sinh"),
    (re.compile(r"\bdeath_year\b"), "năm mất"),
    (re.compile(r"\bgiao_van\b"), "giao vận"),
    (re.compile(r"\bban_menh\b"), "năm bản mệnh"),
    (re.compile(r"\bnhap_mo\b"), "nhập mộ"),
    (re.compile(r"\bpeak_year\b"), "năm thành tựu"),
    (re.compile(r"\bngoi_thu\b"), "ngôi thứ gia đình"),
    (re.compile(r"\bvan_TU_DEN\b"), "biên độ vận tốt–xấu"),
    (re.compile(r"\btrung_binh\b"), "trung bình"),
    (re.compile(r"\bphu_quy\b"), "phú quý"),
    (re.compile(r"\bgieo_duyen\b"), "gieo duyên"),
    (re.compile(r"\bsuc_khoe\b"), "sức khỏe"),
    (re.compile(r"\bhoa_cong\b"), "hóa công"),
    (re.compile(r"\bdo_vuong\b"), "độ vượng"),
    (re.compile(r"\bcach_cuc\b"), "cách cục"),
    (re.compile(r"\bthan_sat\b"), "thần sát"),
    (re.compile(r"\bin_sai\b"), "in sai"),
    (re.compile(r"\bnap_am\b"), "Nạp Âm"),
    (re.compile(r"\bcm_xung\b"), "Cung mệnh xung"),
    (re.compile(r"\bphu_uc\b"), "Phù Ức"),
    (re.compile(r"\btong_cach\b"), "Tòng Cách"),
    (re.compile(r"\brat_thuan\b"), "rất thuận"),
    (re.compile(r"\bbinh_hoa\b"), "bình hòa"),
    (re.compile(r"\bcan_nhac\b"), "cân nhắc"),
    (re.compile(r"\bhy_than\b"), "Hỷ Thần"),
    (re.compile(r"\btai_than\b"), "Tài Thần"),
    (re.compile(r"\bluu_y\b"), "lưu ý"),
    (re.compile(r"\bkhó_đoán\b"), "khó đoán"),
    (re.compile(r"\brất_hung\b"), "rất hung"),
    (re.compile(r"\btien_raw\b"), "tổng thô Tiên Thiên"),
    (re.compile(r"\bdia_raw\b"), "tổng thô Địa"),
    (re.compile(r"\bca_hai\b"), "cả hai"),
    (re.compile(r"\bloi_hao\b"), "lời hào"),
    (re.compile(r"\btc10_quan_chung\b"), "TC10 (quần chúng)"),
    (re.compile(r"\btc1_ten_que\b"), "TC1 (tên quẻ)"),
    (re.compile(r"\btc2_vi_tri_nd\b"), "TC2 (vị trí Nguyên Đường)"),
    (re.compile(r"\btc3_loi_hao_nd\b"), "TC3 (lời hào Nguyên Đường)"),
    (re.compile(r"\btc4_nguyet_lenh\b"), "TC4 (nguyệt lệnh)"),
    (re.compile(r"\btc5_yem_tro\b"), "TC5 (yểm trợ)"),
    (re.compile(r"\btc6_so_am_duong\b"), "TC6 (số âm dương)"),
    (re.compile(r"\btc7_hanh_menh\b"), "TC7 (hành mệnh)"),
    (re.compile(r"\btc8_dang_vi\b"), "TC8 (đương vị)"),
    (re.compile(r"\btc9_can_nam\b"), "TC9 (can năm)"),
    (re.compile(r"\bnhieu_con\b"), "nhiều con"),
    (re.compile(r"\bit_con\b"), "ít con"),
    (re.compile(r"\bti_kiep\b"), "Tỷ–Kiếp"),
    (re.compile(r"\bthong_can\b"), "thông căn"),
    (re.compile(r"\bvn_match\b"), "số ca khớp vượng–nhược"),
    (re.compile(r"\bpath_id\b"), "mã nhánh"),
    (re.compile(r"\bluu_chain\b"), "chuỗi sinh xuất"),
    (re.compile(r"\bdiem_dich\b"), "điểm đích"),
    (re.compile(r"\bkhac_any\b"), "có Cái đầu hoặc Tiết cước"),
    (re.compile(r"\bcai_dau\b"), "Cái đầu"),
    (re.compile(r"\btiet_cuoc\b"), "Tiết cước"),
    (re.compile(r"\bcung_lo\b"), "cùng lộ"),
    (re.compile(r"\berr_0\b"), "sai số 0%"),
    (re.compile(r"\berr_15\b"), "sai số 15%"),
    (re.compile(r"\berr_30\b"), "sai số 30%"),
    (re.compile(r"\berr_50\b"), "sai số 50%"),
    (re.compile(r"\bbat_tu\b"), "Bát Tự"),
    (re.compile(r"\bha_lac\b"), "Hà Lạc"),
    (re.compile(r"\b[Dd]ocstring\b|\bDOCSTRING\b"), "chú thích kỹ thuật"),
    (re.compile(r"luôn truyền\s+`?None`?"), "luôn truyền giá trị rỗng"),
    (re.compile(r"\b([Hh])àm\s+(`?)hàm\b"), r"\2\1àm"),
    (re.compile(r"\bHỆ SỐ\s+`hệ số độ dốc = 0\.21`"), "HỆ SỐ ĐỘ DỐC = 0.21"),
    (re.compile(r"\bmúi giờ\s+`múi giờ Việt Nam \(Hồ Chí Minh, UTC\+7\)`"), "`múi giờ Việt Nam (Hồ Chí Minh, UTC+7)`"),
    (re.compile(r"\bBộ lõi\s+(\*\*)Lõi Bất Biến\b"), r"\1Bộ Lõi Bất Biến"),
    # P2: khử cụm lặp kể cả khi bị chắn bởi backtick hoặc dấu **
    (re.compile(r"hiệu chỉnh\s+([`*_]+)hiệu chỉnh\b", re.I), r"\1hiệu chỉnh"),
    (re.compile(r"hiệu chỉnh\s+hiệu chỉnh\b", re.I), "hiệu chỉnh"),
    (re.compile(r"bảng\s+([`*_]*)bảng Điều hầu", re.I), r"\1bảng Điều hầu"),
    (re.compile(r"lịch thiên văn\s+([`*_]*)lịch thiên văn\b", re.I), r"\1lịch thiên văn"),
    (re.compile(r"\(\s*[·,;/\s]*\)"), ""),
    (re.compile(r"\s+\)"), ")"),
    (re.compile(r"\(\s+"), "("),
    (re.compile(r"\s+([.,;:])"), r"\1"),
)


def _strip_first_h1(md: str) -> str:
    lines = md.splitlines()
    for i, ln in enumerate(lines):
        if ln.startswith("# "):
            return "\n".join(lines[i + 1 :]).lstrip()
    return md


def _collapse_inner_spaces(line: str) -> str:
    m = re.match(r"^(\s*)(.*)$", line)
    if not m:
        return line
    indent, body = m.group(1), m.group(2)
    return indent + re.sub(r" {2,}", " ", body)


def _balance_backticks(line: str) -> str:
    # Nếu dòng có số dấu ` lẻ (do bỏ mã nội bộ trong cụm), gỡ cặp rỗng hoặc bỏ dấu ` thừa an toàn
    cleaned = re.sub(r"`\s*`", " ", line)
    cleaned = _collapse_inner_spaces(cleaned).rstrip()
    if cleaned.count("`") % 2 != 0:
        idx = cleaned.find("`")
        if idx >= 0 and re.match(r"^`\s*\(", cleaned[idx:]):
            cleaned = cleaned[:idx] + cleaned[idx + 1 :]
        elif cleaned.count("`") == 1:
            cleaned = cleaned.replace("`", "")
        else:
            last = cleaned.rfind("`")
            cleaned = cleaned[:last] + cleaned[last + 1 :]
    return cleaned


def _clean_md_for_reader(
    md: str,
    *,
    drop_section_prefixes: tuple[str, ...] = (),
    flatten_headings: bool = True,
) -> str:
    out: list[str] = []
    in_fence = False
    skip_section = False
    for raw_line in md.splitlines():
        if raw_line.lstrip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue

        if re.match(r"^##\s+", raw_line):
            if any(raw_line.strip().startswith(pref) for pref in drop_section_prefixes):
                skip_section = True
                continue
            skip_section = False
        if skip_section:
            if raw_line.strip().startswith("> *Lưu ý nhận thức:*"):
                skip_section = False
            else:
                continue

        if _DEV_LINE_RE.match(raw_line):
            continue

        line = _REL_LINK_RE.sub(r"\1", raw_line)
        for pat, repl in _INLINE_CLEAN_RULES:
            line = pat.sub(repl, line)
        line = _balance_backticks(line)
        line = _collapse_inner_spaces(line).rstrip()

        # Hạ bậc ## -> ### và chặn tối đa ở ### khi biên dịch sang content.md web reader
        if flatten_headings and re.match(r"^#{1,6}\s+", line):
            body = re.sub(r"^#{1,6}\s+", "", line)
            line = f"### {body}"

        if line.strip() == ">":
            continue
        out.append(line)

    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _build_edition(
    *,
    book_id: str,
    title_vi: str,
    author: str,
    school: str,
    description: str,
    sources: list[tuple[str, str]],
    drop_section_prefixes: tuple[str, ...] = (),
    published_pdf: str | None = None,
) -> None:
    book_dir = OUT_ROOT / book_id
    book_dir.mkdir(parents=True, exist_ok=True)
    parts: list[str] = [
        f"# {title_vi}",
        "",
        f"> **{author}** · Ấn bản thực chứng tự chủ (phạm vi công cộng, YI-Chronos, 12/2026). {description}",
        "",
    ]
    for rel_path, heading in sources:
        src = ROOT / rel_path
        if not src.is_file():
            raise FileNotFoundError(f"Thiếu nguồn: {src}")
        cleaned = _clean_md_for_reader(
            _strip_first_h1(src.read_text(encoding="utf-8")),
            drop_section_prefixes=drop_section_prefixes,
        )
        parts.extend([f"## {heading}", "", cleaned, ""])

    content = "\n".join(parts).strip() + "\n"
    (book_dir / "content.md").write_text(content, encoding="utf-8")

    manifest_path = book_dir / "manifest.json"
    existing_manifest: dict[str, object] = {}
    if manifest_path.is_file():
        try:
            loaded = json.loads(manifest_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                existing_manifest = loaded
        except json.JSONDecodeError:
            existing_manifest = {}

    manifest = {
        **existing_manifest,
        "book_id": book_id,
        "title_vi": title_vi,
        "author": author,
        "year": 2026,
        "school": school,
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": str(existing_manifest.get("bookflow_stage") or "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)"),
        "paradigm": "Thực chứng thiên văn JPL DE440s, tỷ lệ nền Wilson 95% & kiểm định bác bỏ — không tiên tri cứng.",
        "bytes_utf8": len(content.encode("utf-8")),
    }
    if published_pdf:
        manifest["published_pdf"] = published_pdf
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"OK {book_id}: {len(content.encode('utf-8'))} B")


def main(*, only_book_ids: set[str] | None = None) -> int:
    if only_book_ids is None or "bat-tu-thuc-chung-tong-hop" in only_book_ids:
        _build_edition(
            book_id="bat-tu-thuc-chung-tong-hop",
            title_vi="Bát Tự Thực Chứng — Tổng Tập 40 Chuyên Khảo (v15.0)",
            author="Viện Bát Tự Thực Chứng · YI-Chronos",
            school="bat_tu",
            description="Tổng hợp 40 chuyên khảo đo đạc không gian 518.400 bộ, khí hậu, Barnum, kiểm mù giờ sinh, Hà Lạc, Dạ Tý, Kỳ Môn hai phái, Thần Số 1900–2050, Bát Trạch, Phi Tinh, 354 ngày Đinh Mùi 2027, Giờ Mặt Trời thật, đổi giờ 1943–1975, 51 kỳ Lập Xuân, Trạch Nhật 151 năm, 3 mục đích Tết / Hỷ–Tài–Hạc, 12 Tiết Kepler & khởi vận, La bàn 24 Sơn 360°, Vật lý kiến trúc Đông/Tây Tứ, Vòng Trường Sinh 12 cung, Thập Thần / Khuyết Ngũ Hành, Tàng Can 30° / Tuần Không Vong, Xung–Hợp–Hại / Tam Hợp / Ngũ Hợp, kiểm định 386 lời bình Trích Thiên Tủy, giải phẫu cơ chế Lục Xung Đại Vận, nền Thái Tuế Đinh Mùi 2027, Thông Căn, kiểm toán 249 luật Sổ Đời Sống, trọn bộ 36/36 sao Thần Sát phi giới tính, Nạp Âm (kiểm định cụm lá), thiên lệch độ dài ghi chép & thứ tự tiểu sử, đấu trường 4 quy tắc cổ điển sạch cụm, giải mã nghịch lý Điều hầu & định lý va chạm Nguyệt lệnh, đối sánh Cùng Thông Bảo Giám trên 518.400 bộ, kiểm toán 3 mô-đun sống / 61 lá mẫu đối chiếu, kiểm toán Phù ức / Nguyên Lưu, Cái đầu / Tiết cước / TQGQ–QSHT, Cách cục / Thai nguyên · Cung mệnh & đối chiếu Tòng Cách, Bệnh–Thuốc và giải tích điểm nền Hợp Hôn.",
            published_pdf="data/published/bat-tu-thuc-chung-tong-hop-v15.0.pdf",
            sources=[
                ("docs/nghien-cuu-bat-tu/README.md", "Tổng Quan Phương Pháp Luận"),
                ("docs/nghien-cuu-bat-tu/01-GIAI-PHAU-TOAN-HOC-KHI-HAU-VA-3-PHEP-THU-BAC-BO.md", "Chuyên khảo 1 — Toán Học, Khí Hậu & 3 Phép Thử Bác Bỏ"),
                ("docs/nghien-cuu-bat-tu/02-DO-MONG-MANH-BARNUM-THOI-GIAN-VA-KIEM-MU-LICH-SU.md", "Chuyên khảo 2 — Barnum Thời Gian & Kiểm Mù Lịch Sử"),
                ("docs/nghien-cuu-bat-tu/03-PHAP-Y-VAN-BAN-THAC-THONG-TIN-VA-TONG-KET-SU-MENH-11-THI-NGHIEM.md", "Chuyên khảo 3 — Pháp Y Văn Bản & Tổng Kết 11 Thí Nghiệm"),
                ("docs/nghien-cuu-bat-tu/04-KIEM-MU-TIM-GIO-SINH-VA-LOI-BAT-BIEN-12-CANH.md", "Chuyên khảo 4 — Kiểm Mù Tìm Giờ Sinh & Lời Bất Biến 12 Canh"),
                ("docs/nghien-cuu-bat-tu/05-GIAI-PHAU-THUC-CHUNG-BAT-TU-HA-LAC-VA-QUY-DAO-384-HAO.md", "Chuyên khảo 5 — Bát Tự Hà Lạc & Quỹ Đạo 384 Hào"),
                ("docs/nghien-cuu-bat-tu/06-KIEM-CHUNG-LUC-THONG-KE-N300-BENH-THUOC-VA-KIEM-TOAN-12-MO-DUN.md", "Chuyên khảo 6 — Thống Kê N=300, Bệnh–Thuốc & 12 Mô-đun"),
                ("docs/nghien-cuu-bat-tu/07-DO-NEN-TUONG-HOP-BAT-TU-THAN-SO-VA-TET-2027.md", "Chuyên khảo 7 — Phân Bố Nền Tương Hợp Bát Tự, Thần Số & Tết 2027"),
                ("docs/nghien-cuu-bat-tu/08-DO-NHAY-DA-TY-VA-THANG-GIENG-2027.md", "Chuyên khảo 8 — Độ Nhạy Giờ Dạ Tý 23h & Tháng Giêng 2027"),
                ("docs/nghien-cuu-bat-tu/09-KY-MON-HAI-PHAI-VA-MA-TRAN-60-TUOI-TET-2027.md", "Chuyên khảo 9 — Kỳ Môn Hai Phái & Ma Trận 60 Hoa Giáp Tết 2027"),
                ("docs/nghien-cuu-bat-tu/10-NAM-2027-THAN-SO-11-LAP-XUAN-VA-10-NHAT-CHU.md", "Chuyên khảo 10 — Năm 2027: Thần Số 11/2, Lập Xuân vs Tết & 10 Nhật Chủ"),
                ("docs/nghien-cuu-bat-tu/11-BAT-TRACH-PHI-TINH-2027-VA-TY-LE-NEN-8-HUONG.md", "Chuyên khảo 11 — Bát Trạch Cung Phi, Phi Tinh 2027 & Tỷ Lệ Nền 8 Hướng"),
                ("docs/nghien-cuu-bat-tu/12-THAN-SO-3-CONG-THUC-VA-TY-LE-NEN-1900-2050.md", "Chuyên khảo 12 — Thần Số Học 1900–2050: 3 Công Thức & Phân Bố Nền"),
                ("docs/nghien-cuu-bat-tu/13-TOAN-CANH-NAM-DINH-MUI-2027-354-NGAY-VA-3600-CAP-XONG-DAT.md", "Chuyên khảo 13 — Toàn Cảnh 354 Ngày Đinh Mùi 2027 & 3.600 Cặp Xông Đất"),
                ("docs/nghien-cuu-bat-tu/14-GIO-MAT-TROI-THAT-6-MOC-VA-LICH-SU-DOI-GIO-1943-1975.md", "Chuyên khảo 14 — Giờ Mặt Trời Thật 2027 & Lịch Sử Đổi Giờ 1943–1975"),
                ("docs/nghien-cuu-bat-tu/15-LAP-XUAN-51-NAM-2000-2050-VA-4-MUA-KEPLER.md", "Chuyên khảo 15 — 51 Kỳ Lập Xuân (2000–2050) & 4 Mùa Kepler"),
                ("docs/nghien-cuu-bat-tu/16-TY-LE-NEN-TRACH-NHAT-151-NAM-VA-3-KIEM-DINH-DOC-LAP.md", "Chuyên khảo 16 — Trạch Nhật Hiệp Kỷ 151 Năm (55.152 Ngày) & 3 Kiểm Định Độc Lập"),
                ("docs/nghien-cuu-bat-tu/17-TY-LE-NEN-3-MUC-DICH-TET-VA-BAT-DOI-XUNG-8-HUONG-HY-TAI-HAC.md", "Chuyên khảo 17 — 3 Mục Đích Tết (10 Năm) & Bất Đối Xứng Hỷ–Tài–Hạc Thần"),
                ("docs/nghien-cuu-bat-tu/18-KEPLER-12-TIET-TUOI-KHOI-VAN-VA-KIEM-DINH-MCNEMAR-55-LA.md", "Chuyên khảo 18 — 12 Tiết Kepler, Tuổi Khởi Đại Vận & Kiểm Định McNemar 55 Lá"),
                ("docs/nghien-cuu-bat-tu/19-LA-BAN-24-SON-360-DO-VA-XAC-SUAT-NHAY-SON-DO-TU-THIEN.md", "Chuyên khảo 19 — La Bàn 24 Sơn 360° & Xác Suất Nhảy Sơn Do Từ Thiên"),
                ("docs/nghien-cuu-bat-tu/20-VAT-LY-KIEN-TRUC-360-DO-VA-CHENH-LECH-DONG-TU-TAY-TU.md", "Chuyên khảo 20 — Vật Lý Kiến Trúc 360° & Chênh Lệch Đông Tứ vs Tây Tứ"),
                ("docs/nghien-cuu-bat-tu/21-VONG-TRUONG-SINH-12-CUNG-TUONG-QUAN-TANG-CAN-VA-MAU-THUAN-THO.md", "Chuyên khảo 21 — Vòng Trường Sinh 12 Cung, Tàng Can 30° & Đảo Pha Thổ"),
                ("docs/nghien-cuu-bat-tu/22-PHAN-BO-THAP-THAN-VA-KHUYET-NGU-HANH-518400-BO.md", "Chuyên khảo 22 — Phân Bố Thập Thần & Khuyết Ngũ Hành Trên 518.400 Bộ"),
                ("docs/nghien-cuu-bat-tu/23-KHUYET-NGU-HANH-TANG-CAN-VA-TUAN-KHONG-VONG-518400-BO.md", "Chuyên khảo 23 — Khuyết Ngũ Hành (Tàng Can 30°) & Tuần Không Vong"),
                ("docs/nghien-cuu-bat-tu/24-TY-LE-NEN-XUNG-HOP-HAI-TAM-HOP-TU-HINH-VA-NGU-HOP-518400-BO.md", "Chuyên khảo 24 — Tỷ Lệ Nền Xung–Hợp–Hại, Tam Hợp, Tự Hình & Ngũ Hợp"),
                ("docs/nghien-cuu-bat-tu/25-KIEM-DINH-KHONG-VONG-TAM-HOP-XUNG-VA-TRUONG-SINH-386-LOI-BINH.md", "Chuyên khảo 25 — Kiểm Định Không Vong, Tam Hợp, Lục Xung & Trường Sinh"),
                ("docs/nghien-cuu-bat-tu/26-GIAI-PHAU-CO-CHE-LUC-XUNG-DAI-VAN-VA-LOOCV-353-DONG.md", "Chuyên khảo 26 — Giải Phẫu Cơ Chế Lục Xung Đại Vận & Kiểm Chứng Ngoài Mẫu"),
                ("docs/nghien-cuu-bat-tu/27-KIEM-DINH-THIEN-KHAC-DIA-XUNG-PHUC-NGAM-VA-THAI-TUE-2027.md", "Chuyên khảo 27 — Kiểm Định TKĐX, Phục Ngâm & Nền Thái Tuế Đinh Mùi 2027"),
                ("docs/nghien-cuu-bat-tu/28-KIEM-DINH-8-SAO-THAN-SAT-VA-THONG-CAN-518400-BO.md", "Chuyên khảo 28 — Kiểm Định 8 Sao Thần Sát & Thông Căn Trên 518.400 Bộ"),
                ("docs/nghien-cuu-bat-tu/29-KIEM-TOAN-249-LUAT-SO-DOI-SONG-VA-BO-NGAY-29-31.md", "Chuyên khảo 29 — Kiểm Toán 249 Luật Sổ Đời Sống & Lỗi Bỏ Ngày 29–31"),
                ("docs/nghien-cuu-bat-tu/30-KIEM-DINH-36-SAO-THAN-SAT-VA-NAP-AM-518400-BO.md", "Chuyên khảo 30 — Khép Kín 36/36 Sao Thần Sát & Kiểm Định Nạp Âm"),
                ("docs/nghien-cuu-bat-tu/31-KIEM-DINH-CUM-LA-NAP-AM-NAM-DAI-VAN-VA-LUC-XUNG.md", "Chuyên khảo 31 — Kiểm Định Cụm Lá Nạp Âm Năm–Đại Vận vs Lục Xung"),
                ("docs/nghien-cuu-bat-tu/32-THIEN-LECH-DO-DAI-GHI-CHEP-VA-THU-TU-LOI-BINH-386-DONG.md", "Chuyên khảo 32 — Thiên Lệch Độ Dài Ghi Chép & Thứ Tự Lời Bình"),
                ("docs/nghien-cuu-bat-tu/33-DAU-TRUONG-4-QUY-TAC-SACH-CUM-VA-THU-TU-TIEU-SU.md", "Chuyên khảo 33 — Đấu Trường 4 Quy Tắc Sạch Cụm & Thứ Tự Tiểu Sử"),
                ("docs/nghien-cuu-bat-tu/34-GIAI-MA-NGHICH-LY-DIEU-HAU-VA-DINH-LY-XUNG-NGUYET-LENH.md", "Chuyên khảo 34 — Giải Mã Nghịch Lý Điều Hầu & Va Chạm Nguyệt Lệnh"),
                ("docs/nghien-cuu-bat-tu/35-DOI-SANH-CUNG-THONG-BAO-GIAM-VA-DINH-LY-518400-BO.md", "Chuyên khảo 35 — Đối Sánh Cùng Thông Bảo Giám & Định Lý 518.400 Bộ"),
                ("docs/nghien-cuu-bat-tu/36-KIEM-TOAN-3-MO-DUN-SONG-VA-61-LA-THIEU-VI-HOA.md", "Chuyên khảo 36 — Kiểm Toán 3 Mô-đun Sống & 61 Lá Mẫu Đối Chiếu"),
                ("docs/nghien-cuu-bat-tu/37-KIEM-TOAN-PHU-UC-ROUTE-VA-NGUYEN-LUU-TRACE.md", "Chuyên khảo 37 — Kiểm Toán Lộ Trình Phù Ức & Nguyên Lưu"),
                ("docs/nghien-cuu-bat-tu/38-KIEM-DINH-CAI-DAU-TIET-CUOC-TQGQ-QSHT-VA-SUC-DUNG-THAN.md", "Chuyên khảo 38 — Kiểm Định Cái Đầu/Tiết Cước, TQGQ/QSHT & Độ Có Lực Dụng Thần"),
                ("docs/nghien-cuu-bat-tu/39-KIEM-TOAN-CACH-CUC-LAY-CUNG-VA-DOI-CHIEU-TONG-CACH.md", "Chuyên khảo 39 — Kiểm Toán Cách Cục, Thai Nguyên · Cung Mệnh & Đối Chiếu Tòng Cách"),
                ("docs/nghien-cuu-bat-tu/40-KIEM-TOAN-BENH-THUOC-VA-GIAI-TICH-HOP-HON.md", "Chuyên khảo 40 — Kiểm Toán Bệnh–Thuốc (518.400 Bộ) & Giải Tích Điểm Nền Hợp Hôn"),
            ],
        )
    if only_book_ids is None or "trach-nhat-xong-dat-tet-2027" in only_book_ids:
        _build_edition(
            book_id="trach-nhat-xong-dat-tet-2027",
            title_vi="Trạch Nhật, Xuất Hành & Xông Đất Tết Đinh Mùi 2027 (Thực Chứng)",
            author="Viện Bát Tự Thực Chứng · YI-Chronos",
            school="lich_phong_thuy",
            description="Quy chiếu Hiệp Kỷ Biện Phương Thư (phạm vi công cộng), Hạc Thần 60 Hoa Giáp và tỷ lệ nền 3.600 cặp Hoa Giáp.",
            published_pdf="data/published/trach-nhat-xong-dat-tet-2027-v1.0.pdf",
            sources=[
                ("docs/nghien-cuu-tet-2027/01-TET-DINH-MUI-2027-XUAT-HANH-KHAI-TRUONG.md", "Phần 1 — Xuất Hành, Khai Trương & Mở Hàng Tết Đinh Mùi 2027"),
                ("docs/nghien-cuu-tet-2027/04-XONG-DAT-KHAI-TRUONG-VA-TY-LE-NEN-60-TUOI-2027.md", "Phần 2 — Xông Đất & Tỷ Lệ Nền 3.600 Cặp Hoa Giáp 2027"),
                ("docs/nghien-cuu-tet-2027/02-KIEM-CHUNG-THAN-SO-PYTAGO-CHALDEAN-BARNUM.md", "Phụ lục — Kiểm Chứng Barnum Thần Số Học Pytago & Chaldean"),
            ],
            drop_section_prefixes=("## 3. Đợt 11",),
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
