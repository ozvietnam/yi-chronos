/**
 * Khi nào App.vue gọi lại API "trạng thái vũ trụ".
 *
 * Bình thường chỉ mục Vũ trụ dùng dữ liệu này, nên chỉ làm mới khi người dùng đang ở đó. Nhưng
 * lượt tải HỎNG để lại hai thứ hiện ở MỌI mục: dòng báo lỗi đỏ và nhãn phái trống ở đầu trang.
 * Vì vậy sau một lượt hỏng phải thử lại ở mọi mục — không thì dòng đỏ "kiểm tra backend" nằm
 * suốt buổi dù máy chủ đã bình thường trở lại.
 */
export function shouldRefreshUniverse({ onUniverseTab, pageHidden, lastLoadFailed, msSinceLastLoad, refreshMs }) {
  if (pageHidden) return false;
  if (!onUniverseTab && !lastLoadFailed) return false;
  return msSinceLastLoad >= refreshMs;
}
