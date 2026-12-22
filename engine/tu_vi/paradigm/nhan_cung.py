"""Nhàn cung — bảng 8 sao trong «Tử Vi Đẩu Số Toàn Thư», quyển 2, mục 定十二宮星辰落閒.

Bảng chép theo bản chữ Hán (`tuvidauso-zh.pdf`, trang in 76, xem ảnh trang ngày 2026-12-23):
    紫微在子辰亥为闲宫，贪狼在寅申为闲宫，天相在辰戌为闲宫，七杀在辰亥为闲宫，
    天梁在巳酉为闲宫，天机在巳为闲宫，破军在巳申为闲宫，武曲在申为闲宫。
Bản Vũ Tài Lục (trang 63–64 của tệp) chép cùng bảng nhưng sót Dậu (酉) của Thiên Lương. Bài ca trong
cùng sách cũng dùng chữ này: 擎羊一曜落闲宫, 火铃在命落闲宫, 天梁遇火落闲宫.

Khoá `nhan_cung` (không dấu) giữ nguyên. Tên gọi đã sửa ngày 2026-12-22 sau khi xem bản in:
- Tiêu đề mục trong tệp PDF in **NHÀN CUNG**, câu mở là "những danh từ Nhàn Cung hoặc Lạc
  Nhàn"; phần thân lại gõ "nhân cung" (lỗi đánh máy của bản in điện tử này). Trang 66 cùng
  sách viết "Thiên Cơ … ở nhàn cung (tức cung Tị)" — đúng trường hợp có trong bảng dưới.
- Bước dọn chữ bằng máy còn đổi luôn tiêu đề thành "Nhân Cung" → kho ý ghi sai theo.
- Bản cũ của tệp này gọi là "Nhân Cung — đất đắc địa nghịch lý — Trần Đoàn dạy":
  chữ "nghịch lý" là máy thêm để giải thích chỗ bản in tự mâu thuẫn; câu "giảm đến 80%…"
  nằm trong đoạn bình của soạn giả Vũ Tài Lục ("chắc câu thơ trên bị thất lạc…"), không
  phải câu của Toàn Thư, nên KHÔNG ghi "Trần Đoàn dạy".

Sách chỉ ghi cho 8 sao; 6 chính tinh còn lại (Thiên Đồng, Thiên Phủ, Thái Âm, Thái Dương,
Liêm Trinh, Cự Môn) sách nói "không thấy ghi" — KHÔNG có dữ liệu.
"""
from __future__ import annotations

# Mapping: star_canonical → các cung sách xếp là nhàn cung của sao đó
# Cung dùng canonical lowercase chi: ty, suu, dan, mao, thin, ty, ngo, mui, than, dau, tuat, hoi
# (Tý = ty; Tỵ = tÿ — em phân biệt qua chu kỳ encoding nếu cần)
NHAN_CUNG: dict[str, list[str]] = {
    "tu_vi":        ["ty", "thin", "hoi"],       # Tử Vi ở Tí, Thìn, Hợi
    "tham_lang":    ["dan", "than"],             # Tham Lang ở Dần, Thân
    "thien_tuong":  ["thin", "tuat"],            # Thiên Tướng ở Thìn, Tuất
    "that_sat":     ["thin", "hoi"],             # Thất Sát ở Thìn, Hợi
    "thien_luong":  ["ti", "dau"],                # Thiên Lương ở Tỵ, Dậu (天梁在巳酉)
    "thien_co":     ["ti"],                       # Thiên Cơ ở Tỵ
    "pha_quan":     ["ti", "than"],              # Phá Quân ở Tỵ, Thân
    "vu_khuc":      ["than"],                     # Vũ Khúc ở Thân
}
# Quy ước canonical chi TOÀN HỆ THỐNG (khớp la_so_input_builder.CHI_VI_TO_CANON,
# thien_luong.CHI_VI, to_hop_cung.CHI_RING): "ty" = Tý (子), "ti" = Tỵ (巳) —
# 2 chi KHÁC NHAU. Fix 2026-07-17: 3 dòng trên trước đây dùng "ty" cho vị trí
# Tỵ (đụng độ với "ty"=Tý của Tử Vi) — engine sẽ báo nhàn cung SAI cung.

CITATION = ("Tử Vi Đẩu Số Toàn Thư, quyển 2, mục «Định thập nhị cung tinh thần lạc nhàn» "
            "(bản chữ Hán, trang 76; bản Vũ Tài Lục, trang 63–64)")
# Lời bình của soạn giả ở trang 64, chép đúng chữ (bản in gõ "nhân cung"):
LOI_BINH = ("Vào nhân cung khả năng tốt sẽ bị giảm đến 80% hoặc nó sẽ gây thành tính kỳ quặc mà "
            "hỏng việc, nhân cung nghĩa bóng của thất vị thất nghiệp.")


def is_nhan_cung(sao: str, cung: str) -> tuple[bool, str]:
    """Sao có đứng ở nhàn cung theo bảng 8 sao của Toàn Thư không.

    Args:
        sao: canonical star name (vd "tu_vi", "tham_lang")
        cung: canonical chi (vd "ty", "thin")

    Returns:
        (is_nhan_cung, citation_or_reason)
    """
    sao_norm = sao.lower().strip().replace(" ", "_")
    cung_norm = cung.lower().strip()
    cungs = NHAN_CUNG.get(sao_norm, [])
    if cung_norm in cungs:
        from ..viet_names import vi_star, vi_chi
        return True, (
            f"Nhàn cung: {vi_star(sao_norm)} ở {vi_chi(cung_norm)}. Sách Toàn Thư xếp vị trí này "
            f"vào «nhàn cung»; bản Vũ Tài Lục giải là «thất vị» (sao không ở đúng chỗ của mình). "
            f"Nên đọc cùng độ sáng và các sao hội chiếu, không kết luận riêng từ dòng này. "
            f"Nguồn: {CITATION}"
        )
    return False, "không ở nhàn cung"
