// Chuẩn hóa chuỗi tiếng Việt bỏ dấu để tìm kiếm tự nhiên (vd. "tuan tu" khớp "Tuân Tử").
export function foldVi(raw) {
  return String(raw || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d")
    .replace(/Đ/g, "d")
    .toLowerCase()
    .trim();
}
