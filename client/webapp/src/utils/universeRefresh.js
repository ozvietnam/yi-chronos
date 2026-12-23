/**
 * Khi nào App.vue gọi lại API "trạng thái vũ trụ": chỉ khi người dùng đang ở mục Vũ trụ và đã tới
 * hạn. Từ ADR-0030 dòng báo lỗi và nhãn phái cũng chỉ hiện ở mục ấy, nên các mục khác không cần
 * gọi, kể cả khi lượt trước hỏng.
 */
export function shouldRefreshUniverse({ onUniverseTab, pageHidden, msSinceLastLoad, refreshMs }) {
  return onUniverseTab && !pageHidden && msSinceLastLoad >= refreshMs;
}
