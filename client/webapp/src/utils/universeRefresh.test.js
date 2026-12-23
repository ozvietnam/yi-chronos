/** Tests for shouldRefreshUniverse — chỉ gọi khi đang xem mục Vũ trụ và đã tới hạn. */

import { describe, expect, it } from "vitest";

import { shouldRefreshUniverse } from "./universeRefresh.js";

const DUE = { msSinceLastLoad: 120000, refreshMs: 120000 };
const base = { onUniverseTab: true, pageHidden: false, ...DUE };

describe("shouldRefreshUniverse", () => {
  it("đang ở mục Vũ trụ, trang đang hiện, tới hạn → làm mới", () => {
    expect(shouldRefreshUniverse(base)).toBe(true);
  });

  it("chưa tới hạn thì chưa làm mới", () => {
    expect(shouldRefreshUniverse({ ...base, msSinceLastLoad: 119999 })).toBe(false);
  });

  it("ở mục khác → không gọi API nền", () => {
    expect(shouldRefreshUniverse({ ...base, onUniverseTab: false })).toBe(false);
  });

  it("trang đang ẩn thì không gọi", () => {
    expect(shouldRefreshUniverse({ ...base, pageHidden: true })).toBe(false);
  });
});
