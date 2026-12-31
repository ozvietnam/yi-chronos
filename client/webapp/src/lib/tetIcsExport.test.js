import { describe, expect, it } from "vitest";
import { buildTetDayIcs, buildTetMultiDayIcs, buildTetScanShareText, escapeIcsText, foldIcsLine, formatUtcStamp, TET_2027_MILESTONE } from "./tetIcsExport.js";

describe("tetIcsExport (RFC 5545)", () => {
  it("thoát ký tự đặc biệt theo chuẩn RFC 5545", () => {
    expect(escapeIcsText("a, b; c\\d\ne")).toBe("a\\, b\\; c\\\\d\\ne");
    expect(escapeIcsText("Xuat hanh\rFAKE:PROP\u0000\u0007\u001B\u007F")).toBe("Xuat hanh\\nFAKE:PROP");
  });

  it("chặn tiêm CR/control char trong VEVENT, bỏ khung giờ ngoài biên và kiểm ngày hợp lệ", () => {
    const ics = buildTetDayIcs(
      {
        date: "2027-02-06",
        purpose_label_vi: "Xuất hành\rFAKE:YES\u0000",
        label_vi: "",
        auspicious_hours: [
          { branch: "Tý", time_range: "99:99–01:00", than: "Tư Mệnh" },
          { branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" },
        ],
      },
      new Date("invalid"),
    );
    expect(ics).not.toContain("\rFAKE:");
    expect(ics).not.toMatch(/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/); // eslint-disable-line no-control-regex
    expect(ics).not.toContain("Đánh giá: ");
    expect(ics).not.toContain("DTSTAMP:NaN");
    expect((ics.match(/BEGIN:VEVENT\r\n/g) || []).length).toBe(1);
    expect(() => buildTetDayIcs({ date: "bad-date" })).toThrow();
  });

  it("đổi giờ Việt Nam UTC+07:00 sang UTC và xử lý Giờ Tý qua nửa đêm", () => {
    const ics = buildTetDayIcs(
      {
        date: "2027-02-06",
        lunar: { label: "01/01" },
        can_chi: { day: "Mậu Thân" },
        purpose_label_vi: "Xuất hành đầu xuân",
        label_vi: "Rất tốt",
        directions: {
          hy_than: "Đông Nam",
          tai_than: "Bắc",
          hac_than: { in_heaven: false, direction_vi: "Đông Bắc", gua_vi: "Cấn" },
        },
        auspicious_hours: [
          { branch: "Tý", time_range: "23:00–00:59", than: "Tư Mệnh" },
          { branch: "Thìn", time_range: "07:00–08:59", than: "Thanh Long" },
        ],
      },
      new Date("2026-12-31T00:00:00Z"),
    );

    expect(ics.includes("\r\n")).toBe(true);
    expect(ics).toContain("BEGIN:VCALENDAR");
    expect(ics).toContain("END:VCALENDAR\r\n");
    // Kiểm tra chuẩn RFC 5545 §3.1: mỗi dòng <= 75 byte UTF-8 và gỡ gấp không mất chữ tiếng Việt
    const physicalLines = ics.split("\r\n").slice(0, -1);
    for (const line of physicalLines) {
      expect(Buffer.byteLength(line, "utf8")).toBeLessThanOrEqual(75);
    }
    const unfolded = ics.replace(/\r\n[ \t]/g, "");
    expect(unfolded).not.toContain("\uFFFD");
    // 23:00 +07 -> 16:00Z cùng ngày; 00:59 (+1p) +07 -> 18:00Z cùng ngày UTC
    expect(unfolded).toContain("DTSTART:20270206T160000Z");
    expect(unfolded).toContain("DTEND:20270206T180000Z");
    // 07:00 +07 -> 00:00Z; 08:59 (+1p) +07 -> 02:00Z
    expect(unfolded).toContain("DTSTART:20270206T000000Z");
    expect(unfolded).toContain("DTEND:20270206T020000Z");
    expect(unfolded).toContain("32/120");
    expect(unfolded).toContain("28/120");
    expect(unfolded).toContain("Hạc Thần: Đông Bắc (Cấn)");
    expect(formatUtcStamp(new Date("2026-12-31T05:06:07Z"))).toBe("20261231T050607Z");
  });

  it("gấp dòng RFC 5545 đúng ranh giới byte UTF-8 cho chữ tiếng Việt nhiều byte", () => {
    const sample = `DESCRIPTION:${"ệ".repeat(30)}${"ă".repeat(10)}`;
    const folded = foldIcsLine(sample, 75);
    expect(folded.length).toBeGreaterThan(1);
    for (const [idx, line] of folded.entries()) {
      expect(Buffer.byteLength(line, "utf8")).toBeLessThanOrEqual(75);
      if (idx > 0) expect(line.startsWith(" ")).toBe(true);
    }
    expect(folded.join("\r\n").replace(/\r\n /g, "")).toBe(sample);
  });

  it("rơi về sự kiện cả ngày khi không có khung giờ Hoàng Đạo", () => {
    const ics = buildTetDayIcs({
      date: "2027-02-07",
      purpose_label_vi: "Khai trương",
      label_vi: "Bình hòa",
      directions: { hy_than: "Đông Bắc", tai_than: "Nam" },
      auspicious_hours: [],
    });
    expect(ics).toContain("DTSTART;VALUE=DATE:20270207");
    expect(ics).toContain("DTEND;VALUE=DATE:20270208");
  });

  it("ghi rõ lưu ý Hạc Thần trùng hướng (không lặp tiền tố Lưu ý) và mốc thiên văn Đinh Mùi 2027", () => {
    const ics = buildTetDayIcs({
      date: "2027-02-06",
      purpose_label_vi: "Xuất hành đầu xuân",
      label_vi: "Rất thuận",
      directions: {
        hy_than: "Tây Nam",
        tai_than: "Chính Đông",
        hac_than: { in_heaven: false, direction_vi: "Chính Đông", gua_vi: "Chấn" },
        hac_than_overlap_note_vi: "Lưu ý: Hạc Thần đóng trùng phương Tài Thần — cần cân nhắc.",
      },
      auspicious_hours: [{ branch: "Dần", time_range: "03:00–04:59", than: "Minh Đường" }],
    });
    const unfolded = ics.replace(/\r\n[ \t]/g, "");
    expect(unfolded).toContain("Lưu ý: Hạc Thần đóng trùng phương Tài Thần");
    expect(unfolded).not.toContain("Lưu ý trùng hướng: Lưu ý:");
    expect(unfolded).toContain("Lập Xuân 04/02/2027 08:45:59");
    expect(unfolded).toContain("29 Chạp là 05/02/2027");
  });

  it("buildTetMultiDayIcs gộp nhiều ngày, trim trước khi sort, loại trùng ngày và từ chối danh sách rỗng", () => {
    const d1 = {
      date: " 2027-02-06 ",
      purpose_label_vi: "Xuất hành đầu xuân",
      auspicious_hours: [
        { branch: "Tý", time_range: "23:00–00:59", than: "Thanh Long" },
        { branch: "Dần", time_range: "03:00–04:59", than: "Minh Đường" },
      ],
    };
    const d2 = {
      date: "2027-02-07",
      purpose_label_vi: "Xuất hành đầu xuân",
      auspicious_hours: [],
    };
    const ics = buildTetMultiDayIcs([d2, d1, { ...d1, date: "2027-02-06" }]);
    const unfolded = ics.replace(/\r\n[ \t]/g, "");
    const uids = [...unfolded.matchAll(/^UID:(.+)$/gm)].map((m) => m[1]);
    expect(uids).toEqual([
      "tet-20270206-0@kinhdich.online",
      "tet-20270206-1@kinhdich.online",
      "tet-20270207-allday@kinhdich.online",
    ]);
    expect(() => buildTetMultiDayIcs([])).toThrow();
  });

  it("buildTetScanShareText thống nhất TET_2027_MILESTONE, loại trùng và không rò dữ liệu cá nhân", () => {
    const day1 = {
      date: " 2027-02-06 ",
      purpose_label_vi: "Xuất hành đầu xuân",
      lunar: { label: "Mùng 1/1" },
      can_chi: { day: "Nhâm Dần" },
      label_vi: "Rất thuận",
      directions: { hy_than: "Nam", tai_than: "Tây", hac_than: { in_heaven: false, direction_vi: "Tây" } },
      host_birth_datetime_local: "1992-08-15T09:00",
    };
    const day2 = {
      date: "2027-02-07",
      purpose_label_vi: "Xuất hành đầu xuân",
      directions: { hy_than: "Đông Nam", hac_than: { in_heaven: true } },
    };
    const text = buildTetScanShareText([day2, day1, { ...day1, date: "2027-02-06" }]);
    expect(text).toContain("Lịch Xuất hành đầu xuân (2 ngày");
    expect(text).toContain("- 2027-02-06 (Âm Mùng 1/1) · Nhâm Dần · Rất thuận · Hỷ Nam / Tài Tây / Hạc Tây");
    expect(text).toContain("Hạc trên trời");
    expect(text).toContain(TET_2027_MILESTONE);
    expect(text).toContain("Mùng 1 Tết 06/02/2027");
    expect(text).not.toContain("1992-08-15");
    expect(
      buildTetScanShareText([{ date: "2027-02-08", directions: { hac_than: { in_heaven: false } } }]),
    ).not.toContain("undefined");
    expect(buildTetScanShareText([])).toBe("");
    const dayIcs = buildTetDayIcs(day1).replace(/\r\n[ \t]/g, "");
    expect(dayIcs).toContain(TET_2027_MILESTONE);
  });
});
