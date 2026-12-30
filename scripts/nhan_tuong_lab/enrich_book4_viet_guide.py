#!/usr/bin/env python3
"""Bổ sung phần Dẫn đọc & Tóm lược tiếng Việt cho trọn bộ 13 chương Galton (1892),
mở rộng Phần II (Cheiro) và Phần III (3 kiểm định khoa học hiện đại),
cùng Từ điển 4 cột trong ấn phẩm #4:
`data/restored_books/nhan-tuong-tay-phuong-cheiro-galton/content.md`.

Nguyên tắc:
- Giữ nguyên 100% nguyên văn tiếng Anh Gutenberg #36979 để đối chiếu học thuật.
- Chạy lặp không nhân đôi (idempotent).
- Sạch 100% mã máy và giữ nghiêm thứ bậc `Hình < Khí < Thần < Tâm`.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BOOK4_MD = ROOT / "data" / "restored_books" / "nhan-tuong-tay-phuong-cheiro-galton" / "content.md"
BOOK4_MAN = ROOT / "data" / "restored_books" / "nhan-tuong-tay-phuong-cheiro-galton" / "manifest.json"
BOOK4_PDF = ROOT / "data" / "published" / "nhan-tuong-cheiro-galton-thuc-chung-v1.0.pdf"

MARKER = "**Dẫn đọc & Tóm lược tiếng Việt:**"

CHAPTER_GUIDES: dict[str, str] = {
    "### Chapter I · Introduction (Đặt vấn đề sinh trắc vân tay 1892)": (
        f"{MARKER} Galton mở đầu bằng một phân biệt cốt lõi cực kỳ tỉnh táo: trên lòng bàn tay có hai hệ đường khác hẳn nhau. "
        "Hệ thứ nhất là **đường chỉ gấp da** (*creases / folds*) — thứ giới xem chỉ tay chú ý nhưng theo Galton chúng chỉ xuất hiện nơi da gập nhiều nhất, "
        "giống nếp gấp trên áo cũ. Hệ thứ hai mới là đối tượng khoa học thực sự: **đường vân da đầu ngón** (*papillary ridges*) — nhỏ nhưng tạo hoa văn bền vững suốt đời.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Tách bạch rõ ràng sinh học thực chứng (nhận dạng qua vân tay) khỏi lối suy đoán vận mệnh qua nếp gấp bàn tay."
    ),
    "### Chapter II · Previous Use of Finger Prints (Lịch sử sử dụng dấu vân tay)": (
        f"{MARKER} Galton điểm lại lịch sử in dấu tay và dấu ngón tay làm chữ ký trên nhiều nền văn hóa (như dấu tay son trên công văn cổ ở Nhật Bản). "
        "Ông phân tích rằng phần lớn dấu tay cổ chỉ là vết bôi nhòe mang tính nghi lễ hoặc định danh sơ khai, chưa hề đạt tới mức ghi nhận rõ các đường vân mịn.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Trước thế kỷ XIX, chưa có công cụ in và phân loại khoa học đủ tinh để biến dấu vân tay thành bằng chứng nhận diện chuẩn."
    ),
    "### Chapter III · Methods of Printing (Phương pháp lấy dấu vân tay)": (
        f"{MARKER} Chương này hướng dẫn chi tiết cách tạo dấu vân rõ nét — từ phép thử nhanh trên kính/thép bóng dưới nguồn sáng nhỏ đến đối chiếu hai nguyên lý in nổi "
        "(phủ mực lên gờ vân) và in lõm (điền mực vào rãnh). Chất lượng ánh sáng và bề mặt phẳng quyết định hoàn toàn độ rõ của đường vân.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Ảnh mờ, rung tay hay phản sáng đều làm mất chi tiết — mọi đánh giá từ ảnh chụp thiếu sáng hoặc sai cự ly đều không đáng tin."
    ),
    "### Chapter IV · The Ridges and Their Uses (Đường vân da và chức năng sinh học)": (
        f"{MARKER} Mô tả giải phẫu bề mặt bàn tay (có cả ở người và khỉ), định nghĩa các **điểm đặc trưng nhỏ** (*minutiae*): chỗ chia nhánh, nối lại, đảo nhỏ khép kín, điểm mở/kết thúc. "
        "Galton còn chia lòng bàn tay thành ba hệ vân lớn (`Th`, `AB`, `BC`) chạy giữa các nếp gập cơ học.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Cấu trúc vân tay là kết quả phát triển giải phẫu nhằm tăng ma sát cầm nắm, không phải bản đồ tính cách bí ẩn."
    ),
    "### Chapter V · Patterns: Their Outlines and Cores (Ba họ vân tay Núi – Móc – Xoáy)": (
        f"{MARKER} Nhắc lại công trình tiên phong của Purkinje (1823) và kể lại thực nghiệm gian nan của chính Galton trên **504 cặp dấu vân ngón cái** (tổng 1.008 bản chụp phóng to 2,5 lần). "
        "Thử chia theo 60 nhóm nhỏ đều thất bại vì người phân loại tự mâu thuẫn sau vài ngày — bài học kinh điển về thiên kiến chủ quan của mắt người!\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Phân loại càng rườm rà thì sai số con người càng lớn; do đó ba họ gọn **Núi – Móc – Xoáy** (*Arch – Loop – Whorl*) bền vững hơn nhiều."
    ),
    "### Chapter VI · Persistence (Tính bền vững theo thời gian)": (
        f"{MARKER} Bằng chứng về độ bền suốt đời dựa trên mẫu đối chiếu nhiều năm cách nhau (khoảng 15 người, 20–30 đầu ngón), nhờ bộ sưu tập của Sir William Herschel tại Ấn Độ và mẫu sáp đóng năm 1874. "
        "Trung bình mỗi đầu ngón tay chứa khoảng **35 điểm mốc đặc trưng** phân bố đều trên bề mặt.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Vân tay bền vững nên là **dữ liệu định danh nhạy cảm** — tuyệt đối không lưu ảnh vân tay thô của người dùng lên máy chủ."
    ),
    "### Chapter VII · Evidential Value (Giá trị chứng cứ nhận dạng)": (
        f"{MARKER} Đặt câu hỏi xác suất: nếu hai dấu vân giống nhau, khả năng đến từ hai người khác nhau là bao nhiêu? Galton chỉ ra rằng **chỉ nhìn nhóm lớn (Núi/Móc/Xoáy)** thì độ phân biệt rất yếu "
        "(vì tới hai phần ba là vân Móc — chỉ chênh khoảng 1/20), nhưng nếu hai dấu *khác hẳn nhóm* thì chắc chắn không cùng một ngón.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Độ giống đại thể không đủ kết luận; khoa học đòi hỏi so khớp nhiều điểm đặc trưng độc lập chứ không dựa vào cảm giác na ná."
    ),
    "### Chapter VIII · Peculiarities of the Digits (Đặc trưng từng ngón tay)": (
        f"{MARKER} Công bố bảng thống kê kinh điển trên **5.000 ngón tay của 500 người**: **Núi (Arch) 6,5% · Móc (Loop) 67,5% · Xoáy (Whorl) 26,0%**. "
        "Quan trọng hơn, từng ngón có tỷ lệ rất khác nhau (Núi dao động 1–17%, Móc 53–90%, Xoáy 13–45%) — ví dụ ngón trỏ có tỷ lệ Núi cao nhất (17%), ngón út gần như toàn Móc (86–90%).\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Vì tỷ lệ thay đổi mạnh theo từng ngón, cấm lấy một nhãn chung áp bừa lên tính cách một người."
    ),
    "### Chapter IX · Methods of Indexing (Phương pháp lập chỉ mục phân loại)": (
        f"{MARKER} Giới thiệu cách mã hóa 10 đầu ngón tay bằng chuỗi 10 chữ cái (`a` Núi, `l` Móc chia trong/ngoài `i/o`, `w` Xoáy) để tra cứu nhanh trong kho hồ sơ lớn — "
        "nguyên tắc là *dựa vào vài khác biệt rõ ràng trên nhiều ngón* thay vì *soi quá sâu một ngón đơn lẻ*.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Tư duy hệ thống tốt ưu tiên tín hiệu rõ, ổn định và dễ kiểm chứng chéo."
    ),
    "### Chapter X · Personal Identification (Nhận dạng cá nhân thực tiễn)": (
        f"{MARKER} Bàn về khả năng ứng dụng dấu vân tay trong xác minh giấy tờ và pháp y thế kỷ XIX, thời mà kỹ thuật chụp ảnh và in ấn mới phổ cập. "
        "Galton tách hai giai đoạn độc lập: (1) tìm kiếm ứng viên trong chỉ mục và (2) so khớp tỉ mỉ trực tiếp.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Trong sản phẩm văn hóa – tự quán sát, nhận diện vân tay sinh trắc **phải đặt tách rời** khỏi lưu trữ dữ liệu cá nhân."
    ),
    "### Chapter XI · Heredity (Di truyền hình thái học)": (
        f"{MARKER} Khảo sát câu hỏi liệu mẫu vân tay có di truyền trong gia đình hay không. Galton nhấn mạnh khái niệm di truyền gồm cả tương đồng **anh chị em ruột** (đặc biệt cặp song sinh) bên cạnh cha mẹ – con cái, "
        "và đòi hỏi kiểm định thống kê thay vì kể chuyện rời rạc.\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Tương đồng hình thái trong gia đình là hiện tượng sinh học thống kê, không phải bằng chứng di truyền vận mệnh hay tài năng."
    ),
    "### Chapter XII · Races and Classes (Phản biện định kiến chủng tộc và giai cấp)": (
        f"{MARKER} Đây là chương rất đáng kính trọng về tinh thần trung thực khoa học. Galton thẳng thắn thừa nhận lúc đầu ông *tưởng* sẽ tìm thấy kiểu vân riêng của từng sắc tộc "
        "(Anh, Wales, Do Thái, Tây Phi, Basque), nhưng khi dữ liệu lớn lên, **thực chứng bác bỏ giả thuyết đó**: *“Không có bất kỳ mẫu vân tay đặc thù nào giúp suy ra quốc tịch, chủng tộc hay phẩm chất của một cá nhân.”*\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Khi dữ liệu phản bác định kiến, người làm khoa học phải từ bỏ định kiến — bài học quý giá nhất chống lại kỳ thị ngoại hình."
    ),
    "### Chapter XIII · Genera (Phân nhóm thống kê theo phân bố chuẩn)": (
        f"{MARKER} Khép lại cuốn sách bằng câu hỏi triết học – toán học: mẫu *điển hình* có tồn tại thật không? Galton dùng phép ví von bia bắn và **quy luật phân bố sai số Gauss** "
        "để chứng minh các biến thể số lượng đường vân quy tụ quanh trung tâm và thưa dần hai phía theo đơn vị sai số khả dĩ (*Probable Error — P.E.*).\n\n"
        "**Điểm rút ra cho người đọc hiện đại:** Mọi cá nhân đều nằm trên dải phân bố liên tục — không có khuôn mẫu người “chuẩn” hay “lệch” để phán xét sang hèn."
    ),
}

EXTRA_LEX_ROWS = """| Papillary ridges | Dermal friction lines | Vân da đầu ngón | Hệ đường gờ tăng ma sát, bền vững suốt đời. |
| Flexure creases | Palm fold lines | Nếp gấp lòng tay | Đường chỉ tay hình thành tại nơi da gập nhiều nhất. |
| Minutiae | Ridge forks & ends | Điểm mốc vân | Khoảng 35 chi tiết rẽ nhánh/ngắt đoạn trên mỗi ngón tay. |
| Probable Error (P.E.) | Gauss spread unit | Sai số khả dĩ | Đơn vị đo độ phân tán quanh giá trị trung tâm thống kê. |
| Cheirognomy | Seven hand types | Hình thái bàn tay | Khung mô tả văn hóa về 7 dáng tay lao động và thẩm mỹ. |
| Cheiromancy | Major palm creases | Đọc chỉ tay | Lối ẩn dụ tự phản tư qua ba đường Tâm – Trí – Sinh đạo. |"""

PART2_ADDON = """
**Bảy dáng bàn tay theo truyền thống Cheiro (đọc như ẩn dụ phong cách):**

- **Sơ đẳng (*Elementary*):** Bàn tay dày, ngón ngắn — gắn với phong cách thực tế, ưu tiên sự giản dị.
- **Vuông (*Square*):** Lòng tay và đầu ngón cân vuông — tượng trưng cho tính kỷ luật, trật tự, rõ ràng.
- **Xẻng (*Spatulate*):** Đầu ngón loe nhẹ — gợi hình năng lượng hành động, thích dịch chuyển, khám phá.
- **Triết gia (*Philosophic*):** Ngón dài, khớp rõ — gắn với thói quen suy ngẫm, cẩn trọng chi tiết.
- **Chóp nón (*Conic*):** Ngón thon dần — gợi nét cảm xúc nhạy bén, yêu cái đẹp và nhịp hài hòa.
- **Tâm linh (*Psychic*):** Bàn tay mảnh, mềm — hình tượng giàu trí tưởng tượng, chú trọng tinh thần.
- **Hỗn hợp (*Mixed*):** Pha trộn nhiều đặc điểm — nhắc rằng phần lớn con người linh hoạt, khó đóng khung một nhãn.

**Đối chiếu trung thực với Galton (1892, Chương I):** Khi đọc *Cheiro*, người đọc luôn nhớ hai hệ đường khác nhau — hình thái bàn tay và chỉ tay chỉ đóng vai trò **ngôn ngữ ẩn dụ để tự suy ngẫm**, không phải quy luật sinh học định sẵn nghề nghiệp hay tuổi thọ.
"""

PART3_REPLACEMENT = """## Phần III · Ba kiểm định khoa học hiện đại (Đối chứng chéo)

### Kiểm định 1 · Hiệu ứng biến dạng ảnh selfie cận cảnh
**Nguồn:** Ward, Ward, Fried & Paskhover (2018), *JAMA Facial Plastic Surgery*.

Ảnh chụp selfie ở cự ly gần khoảng **30 cm** tạo biến dạng phối cảnh làm chiều rộng mũi trông lớn hơn khoảng **29–30%** so với ảnh chân dung chuẩn ở cự ly **1,5 m**. Vì thế, mọi nhận định hình học khuôn mặt dựa trên ảnh selfie cận đều bị khóa tự động khi có dữ liệu cự ly hoặc góc máy đi kèm.

### Kiểm định 2 · Cơ mặt phản ánh cảm xúc thoáng qua, không phản ánh đạo đức
**Nguồn:** Ekman & Friesen (1978), *Facial Action Coding System (FACS)*.

Hệ mã hóa chuyển động cơ mặt chứng minh cái cau mày, ánh mắt nheo hay khóe miệng trùng chỉ mã hóa **cảm xúc, sự tập trung hoặc mệt mỏi tại một khoảnh khắc**, hoàn toàn không mã hóa thiện – ác hay vận mệnh dài hạn của con người.

### Kiểm định 3 · Độ tin cậy thấp của phép tự đo tỷ số ngón tay
**Nguồn:** Hönekopp & Watson (2010), *American Journal of Human Biology*.

Tỷ số chiều dài ngón trỏ trên ngón áp út (`2D:4D`) khi người dùng tự đo không có thước chuẩn chỉ đạt độ tin cậy lặp lại khoảng **~46%** — quá thấp để dùng làm căn cứ suy đoán năng lực, khí chất hay tính cách cá nhân.
"""


def enrich() -> bool:
    raw = BOOK4_MD.read_text(encoding="utf-8")
    if MARKER in raw:
        print("SKIP: Book #4 already enriched.")
        return False

    updated = raw
    for heading, guide in CHAPTER_GUIDES.items():
        if heading not in updated:
            raise ValueError(f"Thiếu đề mục: {heading}")
        updated = updated.replace(heading, f"{heading}\n\n{guide}\n", 1)

    lex_anchor = "| Whorl (26.0%) | Concentric & spiral | Vân Xoáy | Đường vân tạo vòng tròn hoặc xoắn ốc khép kín. |"
    if lex_anchor not in updated:
        raise ValueError("Thiếu dòng Whorl trong bảng Từ điển 4 cột")
    updated = updated.replace(lex_anchor, f"{lex_anchor}\n{EXTRA_LEX_ROWS}", 1)

    part2_anchor = "**Khẳng định đạo đức bắt buộc:** độ dài đường Sinh đạo tuyệt đối không đo tuổi thọ hay dự báo tai họa."
    if part2_anchor not in updated:
        raise ValueError("Thiếu câu chốt Phần II")
    updated = updated.replace(part2_anchor, f"{part2_anchor}\n{PART2_ADDON}", 1)

    p3_start = updated.index("## Phần III · Ba kiểm định khoa học hiện đại (Đối chứng chéo)")
    stop_anchor = updated.index("**Giới hạn nhận thức:**", p3_start)
    updated = updated[:p3_start] + PART3_REPLACEMENT + "\n" + updated[stop_anchor:]

    BOOK4_MD.write_text(updated.rstrip() + "\n", encoding="utf-8")
    print(f"OK enriched {BOOK4_MD.name}: {len(raw)} -> {len(updated)} chars")
    return True


def rebuild_pdf() -> None:
    lab = str(Path(__file__).resolve().parent)
    if lab not in sys.path:
        sys.path.insert(0, lab)
    import build_4_editions_0051 as b4
    import fitz

    md = BOOK4_MD.read_text(encoding="utf-8")
    man = json.loads(BOOK4_MAN.read_text(encoding="utf-8"))
    plates = [
        ("long-ban-tay-cheiro.svg", "Bàn tay & 3 đường chỉ chính (Cheiro 1900)"),
        ("ba-ho-van-tay-galton.svg", "Ba họ vân tay chuẩn (Galton 1892)"),
    ]
    subtitle = "Nguyên tác Gutenberg #36979 · Dẫn đọc tiếng Việt 13/13 chương & 3 kiểm định hiện đại"

    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in md, f"Book #4 content.md chứa chuỗi cấm {bad!r}"
    for svg_fn, _ in plates:
        svg_raw = (b4.SVG_DIR / svg_fn).read_text(encoding="utf-8")
        for bad in b4.FORBIDDEN_TERMS:
            assert bad not in svg_raw, f"{svg_fn} chứa chuỗi cấm {bad!r}"

    pages, nbytes = b4._render_book_pdf(man["title_vi"], subtitle, man["author"], md, plates, BOOK4_PDF)
    with fitz.open(BOOK4_PDF) as doc:
        pdf_txt = "\n".join(pg.get_text("text") for pg in doc)
    for bad in b4.FORBIDDEN_TERMS:
        assert bad not in pdf_txt, f"{BOOK4_PDF.name} vẫn chứa {bad!r}"
    assert not re.findall(r"\b(\d+)\.\s+\1\.\s", pdf_txt), "Phát hiện danh sách đánh số kép!"

    man["chars"] = len(md)
    man["total_pages"] = pages
    man["pdf_bytes"] = nbytes
    BOOK4_MAN.write_text(json.dumps(man, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"OK pdf={BOOK4_PDF.name} ({pages} pages, {nbytes}B) | fitz_jargon=0 | double_num=[]")


if __name__ == "__main__":
    enrich()
    rebuild_pdf()
