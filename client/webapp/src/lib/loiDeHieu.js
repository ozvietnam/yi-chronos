/** Lỗi của máy chủ → câu người đọc hiểu được. Chi tiết kỹ thuật không hiện cho khách. */
export function loiDeHieu(status, detail) {
  if (status === 401 || status === 403) return "Phần này cần tài khoản. Đăng ký miễn phí rồi thử lại nhé.";
  if (status === 402) return "Tài khoản chưa đủ xu cho phần này.";
  if (status === 429) return "Bạn vừa thử khá nhiều lần. Xin chờ một lát rồi thử lại.";
  if (status >= 500 || !status) return "Máy chủ đang bận hoặc mạng bị rớt. Xin thử lại sau ít phút.";
  return typeof detail === "string" && detail ? detail : "Chưa làm được. Xin kiểm tra lại ngày giờ sinh.";
}
/** Mở ô đăng ký / đăng nhập từ bất kỳ đâu (UserBadge nghe sự kiện này). */
export const moDangKy = (the = "signup") => window.dispatchEvent(new CustomEvent("yi-mo-dang-ky", { detail: the }));
export const sangMuc = (muc) => window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: muc }));
