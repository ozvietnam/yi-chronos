import { describe, expect, it } from "vitest";
import { buildTetDayIcs, buildTetMultiDayIcs } from "./tetIcsExport.js";

const UNFOLD = (ics) => ics.replace(/\r\n /g, "");
const ENC = new TextEncoder();

const SAMPLE_DAY_1 = {
  date: "2027-02-06",
  purpose_label_vi: "Xuất hành đầu xuân",
  label_vi: "Rất thuận",
  lunar: { label: "01/01" },
  can_chi: { day: "Bính Thìn" },
  directions: {
    hy_than: "Tây Nam",
    tai_than: "Chính Đông",
    hac_than: { in_heaven: false, direction_vi: "Chính Đông", gua_vi: "Chấn" },
    hac_than_overlap_note_vi: "Hạc Thần đóng trùng phương Tài Thần — cần cân nhắc.",
  },
  auspicious_hours: [
    { branch: "Tý", time_range: "23:00–00:59", than: "Thanh Long" },
    { branch: "Dần", time_range: "03:00–04:59", than: "Minh Đường" },
  ],
};

const SAMPLE_DAY_2 = {
  date: "2027-02-07",
  purpose_label_vi: "Xuất hành đầu xuân",
  label_vi: "Thuận lợi",
  lunar: { label: "02/01" },
  can_chi: { day: "Đinh Tỵ" },
  directions: {
    hy_than: "Chính Nam",
    tai_than: "Chính Đông",
    hac_than: { in_heaven: true },
  },
  auspicious_hours: [],
};

describe("Đợt 241 — tetIcsExport (cảnh báo trùng hướng Hạc Thần & xuất gói nhiều ngày)", () => {
  it("buildTetDayIcs ghi rõ lưu ý Hạc Thần trùng hướng, mốc 2027, quy đổi đúng Giờ Tý qua nửa đêm & gấp dòng <= 75 byte UTF-8", () => {
    const ics = buildTetDayIcs(SAMPLE_DAY_1, new Date("2026-12-31T00:00:00Z"));
    expect(ics.startsWith("BEGIN:VCALENDAR\r\n")).toBe(true);
    expect(ics.trimEnd().endsWith("END:VCALENDAR")).toBe(true);
    for (const line of ics.split("\r\n")) {
      expect(ENC.encode(line).length).toBeLessThanOrEqual(75);
    }
    const flat = UNFOLD(ics);
    expect(flat).toContain("Hạc Thần đóng trùng phương Tài Thần");
    expect(flat).toContain("Lập Xuân 04/02/2027 08:45:59");
    expect(flat).toContain("29 Chạp là 05/02/2027");
    // Giờ Tý 23:00–00:59 UTC+7 -> 16:00Z..18:00Z ngày 2027-02-06
    expect(flat).toContain("DTSTART:20270206T160000Z");
    expect(flat).toContain("DTEND:20270206T180000Z");
    expect(flat).toContain("UID:tet-20270206-0@kinhdich.online");
    expect(flat).toContain("UID:tet-20270206-1@kinhdich.online");
  });

  it("buildTetMultiDayIcs gộp nhiều ngày, loại trùng ngày, giữ đúng sự kiện từng ngày và từ chối danh sách rỗng", () => {
    const ics = buildTetMultiDayIcs([SAMPLE_DAY_2, SAMPLE_DAY_1, SAMPLE_DAY_1]);
    const flat = UNFOLD(ics);
    const uids = [...flat.matchAll(/^UID:(.+)$/gm)].map((m) => m[1]);
    expect(uids).toEqual([
      "tet-20270206-0@kinhdich.online",
      "tet-20270206-1@kinhdich.online",
      "tet-20270207-allday@kinhdich.online",
    ]);
    expect(flat).toContain("DTSTART;VALUE=DATE:20270207");
    expect(flat).toContain("DTEND;VALUE=DATE:20270208");
    expect(() => buildTetMultiDayIcs([])).toThrow();
  });
});
