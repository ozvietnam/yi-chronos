"""Lớp tinh hoa (thử, 2026-12-20): mỗi cặp sao × cung có một "trang tinh hoa" soạn sẵn.

Vì sao: kho chỉ giữ mảnh trích rời (67.503 ý; ~9% có giải nghĩa dùng được, 1,3% có "vì sao"),
nên mỗi lần mở lá số máy bê nguyên đống mảnh ra. Học từ hs-code-api ("đọc một lần" mỗi chương rồi
lưu lại) và mẫu "LLM Wiki" (biên dịch nguồn thành trang theo chủ đề): soạn MỘT lần, kiểm bằng máy,
người duyệt, rồi lúc đọc chỉ ghép trang.

Kỷ luật:
- Mọi câu trong trang phải trỏ về mã ý (atom_id) có trong nguyên liệu; câu nào không trỏ được → máy chặn.
- Ý không ghim được (ADR-0004) chỉ được dùng như "diễn giải / đúc kết", không bao giờ là lời sách.
- Điều kiện (đồng cung, giáp, hội chiếu, miếu hãm…) do MÁY kiểm trên lá số, không để AI phán.
- Đọc đồng dạng (Iron Rule #4/#6/#8/#9): không đoán giàu nghèo, sống chết.
"""
