/**
 * Năm âm lịch Việt Nam (`1900..2045`, mốc mùng 1 Tết UTC+7, đối chứng trực tiếp
 * `engine.yi_wiki.lich_conversion.solar_to_lunar` — KHÔNG dùng `en-u-ca-chinese`
 * vốn chạy UTC+8 nên lệch 1 ngày ở Tết Đinh Mùi `2027-02-06`).
 *
 * Quy ước giờ Tý sớm (`早子時` 23:00–23:59): dịch `+1` giờ trước khi lấy ngày VN
 * để khớp chính xác `engine.tu_vi.from_birth.nam_am_lich_hien_tai()`.
 */
export const TET_VN_DATES = Object.freeze({
  1900: "1900-01-31",
  1901: "1901-02-19",
  1902: "1902-02-08",
  1903: "1903-01-29",
  1904: "1904-02-16",
  1905: "1905-02-04",
  1906: "1906-01-25",
  1907: "1907-02-13",
  1908: "1908-02-02",
  1909: "1909-01-22",
  1910: "1910-02-10",
  1911: "1911-01-30",
  1912: "1912-02-18",
  1913: "1913-02-06",
  1914: "1914-01-26",
  1915: "1915-02-14",
  1916: "1916-02-03",
  1917: "1917-01-23",
  1918: "1918-02-11",
  1919: "1919-02-01",
  1920: "1920-02-20",
  1921: "1921-02-08",
  1922: "1922-01-28",
  1923: "1923-02-16",
  1924: "1924-02-05",
  1925: "1925-01-24",
  1926: "1926-02-13",
  1927: "1927-02-02",
  1928: "1928-01-23",
  1929: "1929-02-10",
  1930: "1930-01-30",
  1931: "1931-02-17",
  1932: "1932-02-06",
  1933: "1933-01-26",
  1934: "1934-02-14",
  1935: "1935-02-04",
  1936: "1936-01-24",
  1937: "1937-02-11",
  1938: "1938-01-31",
  1939: "1939-02-19",
  1940: "1940-02-08",
  1941: "1941-01-27",
  1942: "1942-02-15",
  1943: "1943-02-05",
  1944: "1944-01-25",
  1945: "1945-02-13",
  1946: "1946-02-02",
  1947: "1947-01-22",
  1948: "1948-02-10",
  1949: "1949-01-29",
  1950: "1950-02-17",
  1951: "1951-02-06",
  1952: "1952-01-27",
  1953: "1953-02-14",
  1954: "1954-02-03",
  1955: "1955-01-24",
  1956: "1956-02-12",
  1957: "1957-01-31",
  1958: "1958-02-18",
  1959: "1959-02-08",
  1960: "1960-01-28",
  1961: "1961-02-15",
  1962: "1962-02-05",
  1963: "1963-01-25",
  1964: "1964-02-13",
  1965: "1965-02-02",
  1966: "1966-01-21",
  1967: "1967-02-09",
  1968: "1968-01-30",
  1969: "1969-02-17",
  1970: "1970-02-06",
  1971: "1971-01-27",
  1972: "1972-02-15",
  1973: "1973-02-03",
  1974: "1974-01-23",
  1975: "1975-02-11",
  1976: "1976-01-31",
  1977: "1977-02-18",
  1978: "1978-02-07",
  1979: "1979-01-28",
  1980: "1980-02-16",
  1981: "1981-02-05",
  1982: "1982-01-25",
  1983: "1983-02-13",
  1984: "1984-02-02",
  1985: "1985-02-20",
  1986: "1986-02-09",
  1987: "1987-01-29",
  1988: "1988-02-17",
  1989: "1989-02-06",
  1990: "1990-01-27",
  1991: "1991-02-15",
  1992: "1992-02-04",
  1993: "1993-01-23",
  1994: "1994-02-10",
  1995: "1995-01-31",
  1996: "1996-02-19",
  1997: "1997-02-07",
  1998: "1998-01-28",
  1999: "1999-02-16",
  2000: "2000-02-05",
  2001: "2001-01-24",
  2002: "2002-02-12",
  2003: "2003-02-01",
  2004: "2004-01-22",
  2005: "2005-02-09",
  2006: "2006-01-29",
  2007: "2007-02-18",
  2008: "2008-02-07",
  2009: "2009-01-26",
  2010: "2010-02-14",
  2011: "2011-02-03",
  2012: "2012-01-23",
  2013: "2013-02-10",
  2014: "2014-01-31",
  2015: "2015-02-19",
  2016: "2016-02-08",
  2017: "2017-01-28",
  2018: "2018-02-16",
  2019: "2019-02-05",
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

const _ONE_HOUR_MS = 3600_000;

/**
 * Định dạng `YYYY-MM-DD` theo múi giờ Việt Nam (`Asia/Ho_Chi_Minh`, UTC+7).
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

function _namAmTuNgayIso(iso) {
  const solarYear = Number(iso.slice(0, 4));
  if (!Number.isFinite(solarYear)) return null;
  const tetIso = TET_VN_DATES[solarYear];
  if (tetIso && iso < tetIso) return solarYear - 1;
  return solarYear;
}

/**
 * Trả năm âm lịch Việt Nam tại thời điểm `now` (đổi sang năm mới lúc `23:00` đêm 30/29 Tết giờ VN).
 * Ngoài dải bảng `1900..2045`, fallback an toàn về năm dương theo giờ VN.
 */
export function namAmLichHienTai(now = new Date()) {
  const dt = now instanceof Date ? now : new Date(now);
  // Dịch +1h để 23:00 đêm Giao thừa (早子時) sang năm âm mới, khớp backend `nam_am_lich()`.
  const shifted = new Date(dt.getTime() + _ONE_HOUR_MS);
  return _namAmTuNgayIso(ngayVnIso(shifted));
}

/**
 * Lấy năm sinh âm lịch từ chuỗi ISO (hỗ trợ cả `Z`/offset và giờ Tý sớm `23:00` đêm áp Tết).
 */
export function namSinhAmLich(birthDatetimeLocal) {
  const raw = String(birthDatetimeLocal || "").trim().replace(" ", "T");
  if (!raw) return null;
  // Nếu có offset/Z tường minh, quy đổi về giờ VN rồi +1h cho quy ước 早子時.
  if (/(?:Z|[+-]\d{2}:?\d{2})$/i.test(raw)) {
    const dt = new Date(raw);
    if (Number.isNaN(dt.getTime())) return null;
    const yr = _namAmTuNgayIso(ngayVnIso(new Date(dt.getTime() + _ONE_HOUR_MS)));
    return yr !== null && yr >= 1850 && yr <= 2149 ? yr : null;
  }
  const m = /^(\d{4})-(\d{2})-(\d{2})(?:T(\d{2}):(\d{2}))?/.exec(raw);
  if (!m) return null;
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  const h = m[4] !== undefined ? Number(m[4]) : 12;
  if (!Number.isFinite(y) || y < 1850 || y > 2149) return null;
  let iso = `${m[1]}-${m[2]}-${m[3]}`;
  if (h >= 23) {
    const next = new Date(Date.UTC(y, mo - 1, d) + 24 * _ONE_HOUR_MS);
    iso = next.toISOString().slice(0, 10);
  }
  return _namAmTuNgayIso(iso);
}

/**
 * Tính tuổi mụ (`nam_am_hien_tai - nam_sinh_am + 1`).
 * Ưu tiên `birthLunarYear` nếu backend cung cấp sẵn; nếu không thì tính từ `TET_VN_DATES` (`1900..2045`).
 */
export function tuoiMuHienTai(birthDatetimeLocal, now = new Date(), birthLunarYear = null) {
  const hasExplicit =
    Number.isInteger(birthLunarYear) && birthLunarYear >= 1850 && birthLunarYear <= 2149;
  const birthYear = hasExplicit ? birthLunarYear : namSinhAmLich(birthDatetimeLocal);
  if (birthYear === null) return null;
  const curYear = namAmLichHienTai(now);
  if (curYear === null) return null;
  return curYear - birthYear + 1;
}
