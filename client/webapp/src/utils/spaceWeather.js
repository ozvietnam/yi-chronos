/**
 * Ô "Kp" (chỉ số địa từ) trên trang chủ — chỉ hiện con số khi đó là số đo thật của NOAA.
 *
 *  - Nguồn dự phòng (NOAA lỗi và máy chủ không còn số thật nào đủ gần) → hiện "--". Con số 2.0
 *    mà máy chủ gửi kèm lúc đó là giá trị điền chỗ, không phải số đo; hiện ra là đánh lừa người xem.
 *  - Số thật nhưng cũ (NOAA đang lỗi nên dùng lại số gần nhất, hoặc bảng của NOAA đứng yên quá
 *    12 giờ) → vẫn hiện, kèm chữ "số cũ".
 */
export function kpMetric(spaceWeather) {
  const empty = { label: "Kp", value: "--", note: "địa từ" };
  const kp = spaceWeather?.kp_index;
  if (typeof kp !== "number" || !Number.isFinite(kp)) return empty;
  if (String(spaceWeather.source || "").endsWith("_FALLBACK")) {
    return { ...empty, note: "địa từ · chưa có số" };
  }
  return { label: "Kp", value: kp, note: spaceWeather.stale ? "địa từ · số cũ" : "địa từ" };
}
