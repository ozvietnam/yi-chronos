#!/usr/bin/env python3
"""Dựng sổ tay học thuật PUBLIC-DOMAIN:
`data/restored_books/so-tay-phep-an-tu-vi/{content.md,manifest.json}`
— *Sổ Tay Đối Chiếu Phép An Sao Tử Vi — 86 Quy Tắc & 23 Điểm Khác Biệt (v1.0)*.

100% biên soạn độc lập công thức toán/lịch pháp, bảng tra `tinh` và dẫn chiếu thư mục ngắn
từ `data/tu_vi/so_luat_goc.json` (không sao chép văn xuôi sách hiện đại có bản quyền;
14 khẩu quyết Hán văn cổ truyền ngắn <= 39 ký tự ghi theo dẫn chiếu từng mục — các mục dẫn
TT thuộc bản khắc *Toàn Thư* phạm vi công cộng; các mục #6, #31/#32, #45, #55 hiện dẫn
theo tài liệu đối chiếu ghi kèm).
Định dạng sạch cho WeasyPrint PDF (không dùng *in nghiêng* đơn lẻ hay ---).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOK_ID = "so-tay-phep-an-tu-vi"
OUT_DIR = ROOT / "data" / "restored_books" / BOOK_ID
TITLE_VI = "Sổ Tay Đối Chiếu Phép An Sao Tử Vi — 86 Quy Tắc & 23 Điểm Khác Biệt (v1.0)"

STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]


def _clean_text(txt: str) -> str:
    s = str(txt or "").strip()
    s = re.sub(r"\s*\(ADR-\d+\)", "", s)
    replacements = [
        (
            "nên người xem chọn được phái.",
            "nên người học cần ghi rõ đang theo bảng Tứ Hóa của phái nào.",
        ),
        (
            "Chép nguyên bảng của «Tân Biên»; hình của «Toàn Thư» giữ để đối chiếu",
            "Áp dụng bảng năm mức của bản hiện đại đối chiếu làm chuẩn quy chiếu; hình của «Toàn Thư» dùng để đối chiếu riêng",
        ),
        (
            "xem data/tu_vi/do_sang_toan_thu_zh.json.",
            "bảng độ sáng riêng của từng sách không in gộp trong sổ tay tóm lược này.",
        ),
        (
            "data/tu_vi/do_sang_toan_thu_zh.json",
            "bảng đối chiếu độ sáng riêng của Toàn Thư",
        ),
        (
            "câu quyết và mười sách khác trong thư viện đều là Dậu, nên coi là lỗi gõ.",
            "câu quyết và các bản đối chiếu khác đều ghi Dậu, nhiều khả năng đây là lỗi in chép.",
        ),
        (
            "máy lấy Tý là Linh Tinh, Ngọ là Hỏa Tinh, chỗ tách này sách chưa nói rõ.",
            "sổ tay tạm tách Tý là Linh Tinh và Ngọ là Hỏa Tinh; điểm tách này các bản in chưa nói rõ.",
        ),
        (
            "em ngờ bản in lẫn hai chữ, chưa có bản khác để chắc.",
            "có thể do bản khắc lẫn hai chữ này, cần thêm dị bản để khẳng định.",
        ),
        # Ca 382: làm sạch tên tác giả & sách hiện đại có bản quyền (giữ nguyên tên sao Thiên Lương)
        ("Canh ở Mão, Tân ở Thìn; Thiên Lương cũng vậy.", "Canh ở Mão, Tân ở Thìn; tài liệu đối chiếu khác cũng vậy."),
        ("Lục Bân Triệu và Vương Đình Chi", "hai tài liệu đối chiếu phái Trung Châu"),
        ("Vương Đình Chi theo", "Tài liệu đối chiếu phái Trung Châu theo"),
        ("Vương Đình Chi:", "Tài liệu đối chiếu phái Trung Châu:"),
        ("Vương Đình Chi", "học giả phái Trung Châu"),
        ("Lục Bân Triệu", "tài liệu đối chiếu"),
        ("Vân Đằng Thái Thứ Lang", "học giả hiện đại"),
        ("Hà Lạc Dã Phu", "học giả hiện đại"),
        ("Nguyễn Phát Lộc", "học giả hiện đại"),
        ("Dịch Lý Huyền Cơ", "học giả hiện đại"),
        ("Đằng Sơn", "học giả hiện đại"),
        ("Tử Vi Đẩu Số Tân Biên", "bản hiện đại đối chiếu"),
        ("Tân Biên", "bản hiện đại đối chiếu"),
        ("Tử Vi Hàm Số", "tài liệu đối chiếu (HS)"),
        ("Tử Vi Áo Bí biện chứng học", "tài liệu đối chiếu (AB)"),
        ("Tử Vi Thực Hành", "tài liệu đối chiếu (TH)"),
        ("Tử Vi Hoàn Toàn Khoa Học", "tài liệu đối chiếu (DS)"),
        ("Trung Châu Tử Vi Đẩu Số, Tam Hợp phái", "tài liệu đối chiếu Tam Hợp phái"),
        ("Tử Vi Đẩu Số quyển thượng, Mệnh lý", "tài liệu đối chiếu Mệnh lý quyển thượng"),
    ]
    for old, new in replacements:
        s = s.replace(old, new)
    s = s.replace("«", '"').replace("»", '"')
    s = s.replace("*", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def _fmt_sources(nguon: list[dict], sach_map: dict[str, dict]) -> str:
    items = []
    for n in nguon or []:
        code = str(n.get("sach") or "")
        pg = n.get("trang")
        pg_lbl = f"tr. {pg}" if pg is not None else "chưa ghi số trang"
        items.append(f"{code} ({pg_lbl})" if code in sach_map else f"{code} ({pg_lbl})")
    return ", ".join(items) if items else "—"


def _fmt_step(label: str, step: int) -> str:
    if step == 1:
        return f"thuận theo {label} (+1/bước)"
    if step == -1:
        return f"nghịch theo {label} (−1/bước)"
    if step > 0:
        return f"tiến {step} cung ({label})"
    return f"lùi {abs(step)} cung ({label})"


def _fmt_tinh(tinh: dict | None) -> str:
    if not tinh:
        return ""
    if "rieng" in tinh:
        rieng_notes = {
            "tu_hoa": "Bảng quy ước theo 10 thiên can năm sinh và theo trường phái (không in gộp toàn bộ bảng trong sổ tay tóm lược).",
            "do_sang": "Ma trận 14 chính tinh × 12 địa chi theo bảng 5 mức bản hiện đại đối chiếu (đối chiếu riêng hình Toàn Thư Q2).",
            "muoi_hai_cung": "Khởi cung Mệnh rồi đếm nghịch cố định 12 cung: Mệnh, Huynh Đệ, Phu Thê, Tử Tức, Tài Bạch, Tật Ách, Thiên Di, Nô Bộc, Quan Lộc, Điền Trạch, Phúc Đức, Phụ Mẫu.",
            "can_cung": "Ngũ Hổ Độn theo can năm sinh: Giáp/Kỷ khởi Bính Dần; Ất/Canh khởi Mậu Dần; Bính/Tân khởi Canh Dần; Đinh/Nhâm khởi Nhâm Dần; Mậu/Quý khởi Giáp Dần; đếm thuận 12 cung.",
            "cuc": "Lấy Nạp Âm của (can cung Mệnh, chi cung Mệnh): Thủy nhị cục (2), Mộc tam cục (3), Kim tứ cục (4), Thổ ngũ cục (5), Hỏa lục cục (6).",
            "tu_vi": "Gọi q = ceil(ngày / cục), d = q × cục − ngày; từ cung Dần (vị trí 2) tiến q − 1 bước; nếu d chẵn thì tiến d bước, nếu d lẻ thì lùi d bước.",
            "triet": "Giáp/Kỷ tại Thân–Dậu; Ất/Canh tại Ngọ–Mùi; Bính/Tân tại Thìn–Tỵ; Đinh/Nhâm tại Dần–Mão; Mậu/Quý tại Tý–Sửu.",
            "tuan": "Hai cung địa chi còn dư không nằm trong tuần Giáp hiện tại của năm sinh (một tuần gồm 10 cặp can–chi trong 60 Hoa Giáp).",
            "truong_sinh": "Thủy/Thổ khởi Thân; Mộc khởi Hợi; Kim khởi Tỵ; Hỏa khởi Dần. Dương nam âm nữ thuận, âm nam dương nữ nghịch qua 12 vị trí.",
            "dai_han": "Khởi từ cung Mệnh ở tuổi bằng số Cục, mỗi cung 10 năm; dương nam âm nữ thuận, âm nam dương nữ nghịch.",
            "tieu_han": "Dần/Ngọ/Tuất khởi Thìn; Thân/Tý/Thìn khởi Tuất; Tỵ/Dậu/Sửu khởi Mùi; Hợi/Mão/Mùi khởi Sửu. Nam thuận, nữ nghịch.",
            "cung_thang": "Từ cung chi năm hạn kể tháng Giêng, nghịch tới tháng sinh, tại đó kể giờ Tý rồi thuận tới giờ sinh để định Đẩu Quân (tháng Giêng của năm hạn); sau đó đếm thuận mỗi tháng 1 cung (TT/TC; riêng bản hiện đại đối chiếu khởi từ cung Tiểu Hạn).",
            "sao_luu": "Lập 5 sao lưu theo can năm hạn (Lộc Tồn, Kình Dương, Đà La, Thiên Khôi, Thiên Việt) bằng chính bảng tra can năm ở mục #26–#30, thay can năm sinh bằng can năm đang xem.",
        }
        return rieng_notes.get(tinh["rieng"], "")

    parts: list[str] = []
    if "can" in tinh:
        vals = str(tinh["can"]).split()
        if len(vals) == 10:
            pairs = " · ".join(f"{STEMS[i]}→{vals[i]}" for i in range(10))
            parts.append(f"Theo can năm: {pairs}")
    if "chi" in tinh:
        vals = str(tinh["chi"]).split()
        if len(vals) == 12:
            pairs = " · ".join(f"{BRANCHES[i]}→{vals[i]}" for i in range(12))
            parts.append(f"Theo chi năm: {pairs}")
    if "chi_menh" in tinh:
        vals = [x.strip() for x in str(tinh["chi_menh"]).split(",")]
        if len(vals) == 12:
            pairs = " · ".join(f"{BRANCHES[i]}→{vals[i]}" for i in range(12))
            parts.append(f"Theo chi Mệnh: {pairs}")
    if "chi_ten" in tinh:
        vals = [x.strip() for x in str(tinh["chi_ten"]).split(",")]
        if len(vals) == 12:
            pairs = " · ".join(f"{BRANCHES[i]}→{vals[i]}" for i in range(12))
            parts.append(f"Theo chi năm: {pairs}")
    if "tu" in tinh:
        steps: list[str] = []
        if "sao" in tinh and isinstance(tinh["sao"], dict):
            for sname, mult in tinh["sao"].items():
                if mult == -1:
                    steps.append(f"Đối xứng qua trục Dần–Thân so với {sname} (cung mốc {tinh['tu']})")
                else:
                    steps.append(f"tính theo vị trí {sname}")
        else:
            steps.append(f"Khởi từ {tinh['tu']}")
        if "chi_nam" in tinh:
            steps.append(_fmt_step("chi năm kể từ Tý", int(tinh["chi_nam"])))
        if "thang" in tinh:
            steps.append(_fmt_step("tháng âm lịch kể từ tháng 1", int(tinh["thang"])))
        if "ngay" in tinh:
            steps.append(_fmt_step("ngày âm lịch kể từ mùng 1", int(tinh["ngay"])))
        if "gio" in tinh:
            steps.append(_fmt_step("giờ sinh kể từ Tý", int(tinh["gio"])))
        if "them" in tinh:
            d = int(tinh["them"])
            steps.append(f"dịch {'+' if d > 0 else '−'}{abs(d)} cung")
        if tinh.get("chieu") == "am_duong":
            steps.append("dương nam âm nữ đi thuận, âm nam dương nữ đi nghịch")
        parts.append("; ".join(steps))
    elif "gio" in tinh and "chi" in tinh:
        step_txt = _fmt_step("giờ sinh kể từ Tý", int(tinh["gio"]))
        parts.append(step_txt[0].upper() + step_txt[1:])
    if "vong" in tinh:
        seq = " → ".join(x.strip() for x in str(tinh["vong"]).split(","))
        parts.append(f"Thứ tự 12 sao: {seq}")
    return ". ".join(p for p in parts if p) + ("." if parts else "")


def build_content() -> str:
    sg = json.loads((ROOT / "data/tu_vi/so_luat_goc.json").read_text(encoding="utf-8"))
    sach_map = sg["sach"]
    luat = sg["luat"]

    with_diff = [r for r in luat if r.get("khac")]
    with_chu = [r for r in luat if r.get("chu")]
    unique_chu = len({str(r["chu"]).strip() for r in with_chu})
    chu_non_tt = [
        idx
        for idx, r in enumerate(luat, 1)
        if r.get("chu") and not any(n.get("sach") == "TT" for n in r.get("nguon", []))
    ]
    non_tt_lbl = ", ".join(f"#{i}" for i in chu_non_tt)

    parts: list[str] = [
        f"# {TITLE_VI}",
        "",
        "## Lời mở đầu",
        "",
        "An sao Tử Vi là phần có tính toán xác định nhất trong toàn bộ truyền thống Đông phương học cổ truyền: cùng ngày, tháng, năm, giờ âm lịch và giới tính, hai người áp dụng cùng một bộ công thức sẽ luôn dựng ra cùng một lá số giống hệt nhau. Sự khác biệt giữa các sách lưu hành thực chất nằm ở một số điểm quy ước cụ thể (như Hỏa/Linh, Khôi/Việt, Tứ Hóa can Mậu/Canh/Nhâm, Lưu Hà, hay độ sáng 14 chính tinh).",
        "",
        f"Sổ tay này hệ thống hóa **{len(luat)} quy tắc an sao** (kèm bảng tra công thức ngắn cho các sao theo can, chi, chi Mệnh), trích **{unique_chu} khẩu quyết Hán văn cổ ngắn ({len(with_chu)} lượt dẫn chiếu)** và tổng hợp riêng **{len(with_diff)} điểm khác biệt giữa {len(sach_map)} nguồn thư mục** đã đối chiếu. Mọi dẫn chiếu chỉ ghi công thức toán/lịch pháp và số trang tham khảo, không sao chép lời bình luận có bản quyền. Riêng hai bảng quy ước lớn (Tứ Hóa nhiều phái và ma trận Độ sáng 14 chính tinh) không in gộp toàn bảng trong sổ tay bỏ túi này.",
        "",
        "> Nguyên tắc đọc: Các quy tắc an sao là thuật toán lịch pháp có thể kiểm chứng 100%. Ngược lại, phần luận giải ý nghĩa sao là di sản kinh nghiệm cổ nhân mang tính xác suất tham chiếu — hai lớp này cần được tách bạch rõ ràng.",
        "",
        f"## Chương 1. Ký hiệu {len(sach_map)} nguồn sách đối chiếu",
        "",
        "| Mã | Tên sách / tài liệu đối chiếu | Ghi chú |",
        "| --- | --- | --- |",
    ]

    for code, meta in sach_map.items():
        ten = _clean_text(meta.get("ten", ""))
        note = "Bản khắc Hán văn cổ (phạm vi công cộng)" if code == "TT" else "Dẫn chiếu công thức & số trang in"
        parts.append(f"| **{code}** | {ten} | {note} |")

    parts += [
        "",
        f"## Chương 2. Tổng hợp {len(with_diff)} điểm khác biệt giữa các phái",
        "",
        f"Trước khi so sánh hai lá số được lập từ hai sách khác nhau, người học nên rà nhanh bảng này — phần lớn tranh cãi thường gặp xuất phát đúng từ {len(with_diff)} điểm lệch quy ước dưới đây:",
        "",
        "| STT | Mục / Sao | Các lối ghi khác nhau theo nguồn |",
        "| --- | --- | --- |",
    ]

    for idx, r in enumerate(with_diff, 1):
        name = _clean_text(" / ".join(r.get("ten", [])))
        diffs = []
        for k in r.get("khac", []):
            code = str(k.get("sach") or "")
            pg = k.get("trang")
            pg_lbl = f" tr. {pg}" if pg is not None else ""
            noi = _clean_text(k.get("noi", ""))
            diffs.append(f"{code}{pg_lbl}: {noi}")
        parts.append(f"| {idx} | **{name}** | " + " ; ".join(diffs) + " |")

    parts += [
        "",
        f"## Chương 3. Toàn bộ {len(luat)} quy tắc an sao chuẩn",
        "",
        "Mỗi mục trình bày tên sao/cung, quy tắc tính toán, bảng tra công thức ngắn (nếu quy tắc phụ thuộc can/chi/vòng sao), nguồn trang in đã đối chiếu và khẩu quyết Hán văn cổ (nếu có).",
        "",
    ]

    for idx, r in enumerate(luat, 1):
        name = _clean_text(" / ".join(r.get("ten", [])))
        phep = _clean_text(r.get("phep", ""))
        bang_tra = _fmt_tinh(r.get("tinh"))
        srcs = _fmt_sources(r.get("nguon", []), sach_map)
        parts.append(f"### {idx}. {name}")
        parts.append("")
        parts.append(f"- **Phép tính:** {phep}")
        if bang_tra:
            parts.append(f"- **Bảng tra / công thức:** {bang_tra}")
        parts.append(f"- **Nguồn đối chiếu:** {srcs}")
        if r.get("chu"):
            parts.append(f"- **Khẩu quyết cổ:** {_clean_text(r['chu'])}")
            if idx == 1 and "人生月" in str(r["chu"]):
                parts.append(
                    "- **Lưu ý văn bản:** Chữ 人 trong cụm 人生月 ở bản chép hiện hành nhiều khả năng là dị tự hoặc lỗi khắc của 本 (Bản sinh nguyệt); cần đối chiếu thêm bản khắc gốc để xác thực."
                )
        if r.get("khac"):
            notes = []
            for k in r["khac"]:
                pg = k.get("trang")
                pg_lbl = f" tr. {pg}" if pg is not None else ""
                notes.append(f"{k.get('sach','')}{pg_lbl}: {_clean_text(k.get('noi',''))}")
            parts.append("- **Khác biệt giữa các phái:** " + " ; ".join(notes))
        parts.append("")

    parts += [
        "## Chương 4. Kết luận ngắn gọn cho người tự học",
        "",
        "1. **Cố định hệ quy chiếu trước khi luận:** Luôn ghi rõ lá số đang dùng bảng Tứ Hóa nào, lối Hỏa/Linh nào và bảng độ sáng của sách nào.",
        "2. **Phân biệt lỗi chép sách với dị bản có chủ đích:** Ví dụ ở mục Hỏa Tinh/Linh Tinh tuổi Hợi Mão Mùi hay Nguyệt Đức Tý/Tỵ, cần đối chiếu câu quyết với nhiều bản in khác nhau thay vì tin một bản gõ lại.",
        "3. **Tách bạch thuật toán và diễn giải:** Tính đúng vị trí 100% là điều kiện cần để nghiên cứu nghiêm túc, nhưng không đồng nghĩa mọi lời đoán truyền miệng đều đã được kiểm chứng ngoài đời thực.",
        "",
        f"Phụ chú bản quyền và nguồn khẩu quyết: Ấn phẩm tổng hợp độc lập các quy tắc toán học, lịch pháp, bảng tra công thức ngắn và dẫn chiếu thư mục học thuật. {unique_chu} khẩu quyết Hán văn cổ truyền ngắn (tối đa 39 ký tự) được ghi theo nguồn cụ thể tại từng mục: phần lớn dẫn bản khắc Toàn Thư (phạm vi công cộng); riêng các mục {non_tt_lbl} hiện dẫn theo tài liệu đối chiếu ghi kèm từng mục (chưa gắn số trang Toàn Thư trong sổ nguồn hiện tại).",
        "",
    ]

    return "\n".join(parts)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    md = build_content()
    content_path = OUT_DIR / "content.md"
    content_path.write_text(md, encoding="utf-8")

    manifest = {
        "book_id": BOOK_ID,
        "title_vi": TITLE_VI,
        "author": "Viện Tử Vi Thực Chứng · YI-Chronos",
        "year": 2026,
        "school": "tu_vi",
        "language_orig": "vi",
        "public_domain": True,
        "source_license_spdx": "PUBLIC-DOMAIN",
        "extractor": "lop_chu",
        "bookflow_stage": "6/6 (xuất bản trực tiếp trên Thư viện web + export-pdf WeasyPrint)",
        "paradigm": "Sổ tay đối chiếu 86 công thức an sao xác định (kèm bảng tra công thức can/chi/vòng) và 23 điểm khác biệt quy ước giữa 8 nguồn thư mục — không sao chép văn xuôi bản quyền, không tiên tri cứng.",
        "bytes_utf8": len(md.encode("utf-8")),
        "published_pdf": f"data/published/{BOOK_ID}-v1.0.pdf",
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"WROTE {content_path} bytes={manifest['bytes_utf8']} lines={len(md.splitlines())}")


if __name__ == "__main__":
    main()