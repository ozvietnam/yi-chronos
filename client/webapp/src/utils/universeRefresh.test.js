/**
 * Tests for shouldRefreshUniverse — làm mới dữ liệu vũ trụ đúng lúc, và dòng báo lỗi dùng chung
 * phải tự hết khi máy chủ bình thường trở lại, dù người dùng đang ở mục nào.
 */

import { describe, expect, it } from "vitest";

import { shouldRefreshUniverse } from "./universeRefresh.js";

const DUE = { msSinceLastLoad: 120000, refreshMs: 120000 };
const base = { onUniverseTab: true, pageHidden: false, lastLoadFailed: false, ...DUE };

describe("shouldRefreshUniverse", () => {
  it("đang ở mục Vũ trụ, trang đang hiện, tới hạn → làm mới", () => {
    expect(shouldRefreshUniverse(base)).toBe(true);
  });

  it("chưa tới hạn thì chưa làm mới", () => {
    expect(shouldRefreshUniverse({ ...base, msSinceLastLoad: 119999 })).toBe(false);
  });

  it("ở mục khác và lượt trước tải được → không gọi API nền", () => {
    expect(shouldRefreshUniverse({ ...base, onUniverseTab: false })).toBe(false);
  });

  it("lượt trước HỎNG → thử lại ở mọi mục (dòng báo lỗi hiện ở mọi mục nên phải tự hết)", () => {
    expect(shouldRefreshUniverse({ ...base, onUniverseTab: false, lastLoadFailed: true })).toBe(true);
  });

  it("lượt trước hỏng nhưng chưa tới hạn → chưa thử lại (không dội máy chủ đang lỗi)", () => {
    expect(
      shouldRefreshUniverse({ ...base, onUniverseTab: false, lastLoadFailed: true, msSinceLastLoad: 1000 }),
    ).toBe(false);
  });

  it("trang đang ẩn thì không bao giờ gọi, kể cả khi lượt trước hỏng", () => {
    expect(shouldRefreshUniverse({ ...base, pageHidden: true })).toBe(false);
    expect(shouldRefreshUniverse({ ...base, pageHidden: true, lastLoadFailed: true })).toBe(false);
  });
});
