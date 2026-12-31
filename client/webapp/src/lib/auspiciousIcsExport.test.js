import { describe, expect, it } from "vitest";
import {
  parseAuspiciousHourRange,
  buildAuspiciousDayIcs,
  buildAuspiciousMonthIcs,
  buildAuspiciousDaySummary,
} from "./auspiciousIcsExport.js";

const SAMPLE_TUOI = { can: "Canh", chi: "Ngọ", nam_am_lich: 1990 };

const SAMPLE_DAY_WITH_TY = {
  date: "2027-02-06",
  ngay: 6,
  thu: "Thứ Bảy",
  am_lich: { ngay: 1, thang: 1, nam: 2027, nhuan: false },
  can: "Giáp",
  chi: "Thìn",
  than: {
    ten: "Kim quỹ",
    loai: "hoàng đạo",
    cau: "rất lợi cho việc hôn nhân cưới gả.",
    trang: 36,
  },
  ky_tuoi: false,
  gio_hoang_dao: [
    { chi: "Tý", gio: "23–1 giờ", than: "Thanh long", loai: "hoàng đạo" },
    { chi: "Dần", gio: "3–5 giờ", than: "Kim quỹ", loai: "hoàng đạo" },
  ],
};

const SAMPLE_DAY_KY = {
  date: "2027-02-02",
  ngay: 2,
  thu: "Thứ Ba",
  am_lich: { ngay: 26, thang: 12, nam: 2026, nhuan: false },
  can: "Canh",
  chi: "Tý",
  than: {
    ten: "Thiên hình",
    loai: "hắc đạo",
    cau: "không lợi cho nhiều việc\r\n;chú thích,phẩy\u0007",
    trang: 37,
  },
  ky_tuoi: true,
  gio_hoang_dao: [
    { chi: "Ngọ", gio: "11–13 giờ", than: "Kim quỹ", loai: "hoàng đạo" },
  ],
};

const FIXED_NOW = new Date("2027-01-01T00:00:00Z");

describe("parseAuspiciousHourRange", () => {
  it("đọc đúng định dạng engine '23–1 giờ' và '15-17 giờ' cũng như 'HH:MM–HH:MM'", () => {
    expect(parseAuspiciousHourRange("23–1 giờ")).toEqual({ sh: 23, sm: 0, eh: 1, em: 0 });
    expect(parseAuspiciousHourRange("15-17 giờ")).toEqual({ sh: 15, sm: 0, eh: 17, em: 0 });
    expect(parseAuspiciousHourRange("07:30–09:00")).toEqual({ sh: 7, sm: 30, eh: 9, em: 0 });
    expect(parseAuspiciousHourRange("25–27 giờ")).toBeNull();
    expect(parseAuspiciousHourRange("invalid")).toBeNull();
  });
});

describe("buildAuspiciousDayIcs", () => {
  it("xuất đúng chuẩn RFC 5545 CRLF, dòng <= 75 byte UTF-8 và xử lý giờ Tý qua nửa đêm", () => {
    const ics = buildAuspiciousDayIcs(SAMPLE_DAY_WITH_TY, SAMPLE_TUOI, FIXED_NOW);
    expect(ics.endsWith("\r\n")).toBe(true);
    const enc = new TextEncoder();
    for (const line of ics.split("\r\n")) {
      expect(enc.encode(line).length).toBeLessThanOrEqual(75);
    }
    const unfolded = ics.replace(/\r\n /g, "");
    // 23:00 VN ngày 06/02/2027 = 16:00Z ngày 06/02/2027
    // 01:00 VN ngày 07/02/2027 = 18:00Z ngày 06/02/2027
    expect(unfolded).toContain("UID:yi-chronos-hd-20270206-ty@kinhdich.online");
    expect(unfolded).toContain("DTSTART:20270206T160000Z");
    expect(unfolded).toContain("DTEND:20270206T180000Z");
    // 03:00 VN ngày 06/02/2027 = 20:00Z ngày 05/02/2027
    expect(unfolded).toContain("DTSTART:20270205T200000Z");
    expect(unfolded).toContain("DTEND:20270205T220000Z");
    expect(unfolded).toContain("qua nửa đêm");
    expect(unfolded).not.toMatch(/1990|birth|person_key|XUẤT SẮC|RẤT TỐT|CẤM|Score|điểm \d/i);
  });

  it("từ chối ngày không hợp lệ như 2027-02-30", () => {
    expect(() => buildAuspiciousDayIcs({ ...SAMPLE_DAY_WITH_TY, date: "2027-02-30" }, SAMPLE_TUOI, FIXED_NOW)).toThrow();
  });
});

describe("buildAuspiciousMonthIcs", () => {
  it("sắp tăng, khử trùng ngày, lọc ký tự điều khiển CRLF/control-char và giữ cảnh báo kỵ tuổi", () => {
    const ics = buildAuspiciousMonthIcs(
      [SAMPLE_DAY_WITH_TY, { ...SAMPLE_DAY_KY, date: " 2027-02-02 " }, SAMPLE_DAY_WITH_TY],
      SAMPLE_TUOI,
      "Lịch tháng 02/2027",
      FIXED_NOW,
    );
    const unfolded = ics.replace(/\r\n /g, "");
    const starts = [...unfolded.matchAll(/DTSTART;VALUE=DATE:(\d{8})/g)].map((m) => m[1]);
    expect(starts).toEqual(["20270202", "20270206"]);
    expect(unfolded).toContain("DTEND;VALUE=DATE:20270203");
    expect(unfolded).toContain("DTEND;VALUE=DATE:20270207");
    expect(unfolded).toContain("\\;chú thích\\,phẩy");
    expect(unfolded).not.toContain("\u0007");
    expect(unfolded).toContain("kỵ Canh Ngọ");
    expect(unfolded).not.toMatch(/1990|birth|person_key|XUẤT SẮC|RẤT TỐT|CẤM|Score|điểm \d/i);
  });
});

describe("buildAuspiciousDaySummary", () => {
  it("tạo ghi chú ngắn không chứa PII và không chứa từ xếp hạng", () => {
    const text = buildAuspiciousDaySummary(SAMPLE_DAY_WITH_TY, SAMPLE_TUOI);
    expect(text).toContain("06/02/2027");
    expect(text).toContain("Âm lịch 1/1");
    expect(text).toContain("Giáp Thìn");
    expect(text).toContain("Tý (23–1 giờ)");
    expect(text).toContain("kinhdich.online");
    expect(text).not.toMatch(/1990|birth|person_key|XUẤT SẮC|RẤT TỐT|CẤM|Score|điểm \d/i);
  });

  it("giữ cảnh báo kỵ tuổi và không rớt lỗi khi caller truyền tuoi=null, day.than rỗng hoặc nowDate hỏng", () => {
    const ics = buildAuspiciousMonthIcs([SAMPLE_DAY_KY], null, "Kiểm biên", new Date("invalid"));
    const unfolded = ics.replace(/\r\n /g, "");
    expect(unfolded).toContain("[kỵ tuổi]");
    expect(unfolded).toContain("kỵ tuổi đang xem");
    expect(unfolded).toMatch(/DTSTAMP:\d{8}T\d{6}Z/);

    const bareSummary = buildAuspiciousDaySummary({ ...SAMPLE_DAY_KY, than: null }, null);
    expect(bareSummary).not.toContain("()");
    expect(bareSummary).toContain("kỵ tuổi đang xem");
  });

  it("gắn đúng mốc thiên văn Tết Đinh Mùi 2027 cho tháng 02/2027 và không gắn sang năm/tháng khác", () => {
    const dayIcs = buildAuspiciousDayIcs(SAMPLE_DAY_WITH_TY, SAMPLE_TUOI, FIXED_NOW).replace(/\r\n /g, "");
    expect(dayIcs).toContain("Lập Xuân 04/02/2027 08:45:59");
    expect(dayIcs).toContain("29 Chạp là 05/02/2027 (không có đêm 30)");
    expect(dayIcs).toContain("Mùng 1 Tết 06/02/2027");

    const monthIcs = buildAuspiciousMonthIcs([SAMPLE_DAY_WITH_TY], SAMPLE_TUOI, "02/2027", FIXED_NOW).replace(/\r\n /g, "");
    expect(monthIcs).toContain("Lập Xuân 04/02/2027 08:45:59");

    const summary2027 = buildAuspiciousDaySummary(SAMPLE_DAY_WITH_TY, SAMPLE_TUOI);
    expect(summary2027).toContain("29 Chạp là 05/02/2027");

    const otherDay = { ...SAMPLE_DAY_WITH_TY, date: "2026-08-15" };
    expect(buildAuspiciousDayIcs(otherDay, SAMPLE_TUOI, FIXED_NOW)).not.toContain("29 Chạp");
    expect(buildAuspiciousMonthIcs([otherDay], SAMPLE_TUOI, "08/2026", FIXED_NOW)).not.toContain("29 Chạp");
    expect(buildAuspiciousDaySummary(otherDay, SAMPLE_TUOI)).not.toContain("29 Chạp");
  });
});
