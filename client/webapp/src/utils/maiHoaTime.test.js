import { describe, expect, it } from "vitest";

import {
  EARTHLY_BRANCHES,
  TRIGRAM_BITS,
  TRIGRAM_BY_NUMBER,
  buildFormulaText,
  computeMaiHoaState,
  hourBranchNumber,
  safeMod,
  noonOfMaiHoaDay,
  zonedDateParts,
} from "./maiHoaTime.js";

describe("safeMod", () => {
  it("returns modulo when remainder is 0", () => {
    expect(safeMod(8, 8)).toBe(8);
    expect(safeMod(16, 8)).toBe(8);
    expect(safeMod(6, 6)).toBe(6);
  });
  it("returns normal remainder otherwise", () => {
    expect(safeMod(7, 8)).toBe(7);
    expect(safeMod(13, 8)).toBe(5);
    expect(safeMod(1, 6)).toBe(1);
  });
});

describe("EARTHLY_BRANCHES", () => {
  it("has all 12 branches in canonical order", () => {
    expect(EARTHLY_BRANCHES).toEqual([
      "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
      "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
    ]);
  });
});

describe("TRIGRAM_BY_NUMBER + TRIGRAM_BITS", () => {
  it("maps 8 trigrams in tiên-thiên order", () => {
    expect(TRIGRAM_BY_NUMBER[1]).toBe("Càn");
    expect(TRIGRAM_BY_NUMBER[8]).toBe("Khôn");
  });
  it("each trigram has 3 bits", () => {
    for (const name of Object.values(TRIGRAM_BY_NUMBER)) {
      expect(TRIGRAM_BITS[name]).toMatch(/^[01]{3}$/);
    }
  });
});

describe("hourBranchNumber", () => {
  it("Tý hour spans 23-00:59 → branch 1", () => {
    expect(hourBranchNumber(23)).toBe(1);
    expect(hourBranchNumber(0)).toBe(1);
  });
  it("Sửu = 1-3 → branch 2", () => {
    expect(hourBranchNumber(1)).toBe(2);
    expect(hourBranchNumber(2)).toBe(2);
  });
  it("Ngọ = 11-13 → branch 7", () => {
    expect(hourBranchNumber(11)).toBe(7);
    expect(hourBranchNumber(12)).toBe(7);
  });
  it("Hợi = 21-23 → branch 12", () => {
    expect(hourBranchNumber(21)).toBe(12);
    expect(hourBranchNumber(22)).toBe(12);
  });
});

describe("zonedDateParts", () => {
  it("decomposes a UTC date into local parts in Asia/Ho_Chi_Minh", () => {
    const dt = new Date("2026-05-11T03:00:00Z"); // 10:00 in Hanoi
    const parts = zonedDateParts(dt, "Asia/Ho_Chi_Minh");
    expect(parts.year).toBe(2026);
    expect(parts.month).toBe(5);
    expect(parts.day).toBe(11);
    expect(parts.hour).toBe(10);
  });
});

const AM = { year_chi: "Ngọ", month: 3, day: 25 };   // 11/5/2026 dương lịch

describe("computeMaiHoaState", () => {
  it("computes upper/lower/moving using Niên-Nguyệt-Nhật-Thời formula", () => {
    // 2026-05-11 10:00 Hà Nội = 25 tháng 3 năm Bính Ngọ: năm 7, tháng 3, ngày 25, giờ Tỵ 6
    const dt = new Date("2026-05-11T03:00:00Z");
    const state = computeMaiHoaState(dt, "Asia/Ho_Chi_Minh", AM);
    expect(state.yearNum).toBe(7);
    expect(state.monthNum).toBe(3);
    expect(state.dayNum).toBe(25);
    expect(state.hourNum).toBe(6);
    // upper = (7 + 3 + 25) % 8 = 35 % 8 = 3 → Ly
    expect(state.upper).toBe(3);
    expect(state.upperTrigram).toBe("Ly");
    // lower = 41 % 8 = 1 → Càn
    expect(state.lower).toBe(1);
    expect(state.lowerTrigram).toBe("Càn");
    // moving = 41 % 6 = 5
    expect(state.moving).toBe(5);
  });

  it.each([
    ["2026-12-24T09:00:00+07:00", "2026-12-24T12:00"],
    ["2027-02-05T22:59:00+07:00", "2027-02-05T12:00"],
    ["2027-02-05T23:00:00+07:00", "2027-02-06T12:00"],   // giờ Tý đã là ngày sau
    ["2027-02-06T00:30:00+07:00", "2027-02-06T12:00"],
  ])("lúc %s thì hỏi ngày âm lịch của %s", (luc, ngay) => {
    expect(noonOfMaiHoaDay(new Date(luc), "Asia/Ho_Chi_Minh")).toBe(ngay);
  });

  it("never returns trigram 0", () => {
    const dt = new Date("2024-01-01T00:00:00Z");
    const state = computeMaiHoaState(dt, "UTC", AM);
    expect(state.upper).toBeGreaterThanOrEqual(1);
    expect(state.upper).toBeLessThanOrEqual(8);
    expect(state.lower).toBeGreaterThanOrEqual(1);
    expect(state.lower).toBeLessThanOrEqual(8);
    expect(state.moving).toBeGreaterThanOrEqual(1);
    expect(state.moving).toBeLessThanOrEqual(6);
  });

  it("hour branch label reflects hourNum index", () => {
    const dt = new Date("2026-05-11T03:00:00Z");
    const state = computeMaiHoaState(dt, "Asia/Ho_Chi_Minh", AM);
    expect(state.hourBranch).toBe(EARTHLY_BRANCHES[state.hourNum - 1]);
  });
});

describe("buildFormulaText", () => {
  it("includes the three formula lines", () => {
    const state = computeMaiHoaState(
      new Date("2026-05-11T03:00:00Z"),
      "Asia/Ho_Chi_Minh",
      AM
    );
    const text = buildFormulaText(state);
    expect(text.upper).toMatch(/chia 8 lấy dư = \d+/);
    expect(text.lower).toMatch(/chia 8 lấy dư = \d+/);
    expect(text.moving).toMatch(/chia 6 lấy dư = \d+/);
  });
});
