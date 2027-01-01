/**
 * Năm âm lịch Việt Nam (mốc mùng 1 Tết UTC+7, đối chứng trực tiếp
 * `engine.yi_wiki.lich_conversion.solar_to_lunar` — KHÔNG dùng `en-u-ca-chinese`
 * vốn chạy UTC+8 nên lệch 1 ngày ở Tết Đinh Mùi 2027-02-06).
 */
export const TET_VN_DATES = Object.freeze({
  2020: "2020-01-25",
  2021: "2021-02-12",
  2022: "2022-02-01",
  2023: "2023-01-22",
  2024: "2024-02-10",
  2025: "2025-01-29",
  2026: "2026-02-17",
  2027: "2027-02-06",
  2028: "2028-01-26",
  2029: "2029-02-13",
  2030: "2030-02-03",
  2031: "2031-01-23",
  2032: "2032-02-11",
  2033: "2033-01-31",
  2034: "2034-02-19",
  2035: "2035-02-08",
  2036: "2036-01-28",
  2037: "2037-02-15",
  2038: "2038-02-04",
  2039: "2039-01-24",
  2040: "2040-02-12",
  2041: "2041-02-01",
  2042: "2042-01-22",
  2043: "2043-02-10",
  2044: "2044-01-30",
  2045: "2045-02-17",
});

/**
 * Định dạng YYYY-MM-DD theo múi giờ Việt Nam (Asia/Ho_Chi_Minh, UTC+7).
 */
export function ngayVnIso(now = new Date()) {
  const dt = now instanceof Date ? now : new Date(now);
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat("en-CA", {
      timeZone: "Asia/Ho_Chi_Minh",
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
    })
      .formatToParts(dt)
      .map((p) => [p.type, p.value]),
  );
  return `${parts.year}-${parts.month}-${parts.day}`;
}

/**
 * Trả năm âm lịch Việt Nam hiện tại (`2027-01-01` → `2026`, `2027-02-06` → `2027`).
 * Ngoài dải bảng `2020..2045`, fallback an toàn về năm dương theo giờ VN.
 */
export function namAmLichHienTai(now = new Date()) {
  const iso = ngayVnIso(now);
  const solarYear = Number(iso.slice(0, 4));
  const tetIso = TET_VN_DATES[solarYear];
  if (tetIso && iso < tetIso) return solarYear - 1;
  return solarYear;
}

/**
 * Tính tuổi mụ (`nam_am_hien_tai - nam_sinh + 1`) từ chuỗi ngày sinh ISO.
 * Lưu ý: `birthYear` tách trực tiếp từ `YYYY-...` (fallback an toàn nếu chuỗi hợp lệ).
 */
export function tuoiMuHienTai(birthDatetimeLocal, now = new Date()) {
  const m = /^\s*(\d{4})-/.exec(String(birthDatetimeLocal || ""));
  if (!m) return null;
  const birthYear = Number(m[1]);
  if (!Number.isFinite(birthYear) || birthYear < 1850 || birthYear > 2149) return null;
  return namAmLichHienTai(now) - birthYear + 1;
}
