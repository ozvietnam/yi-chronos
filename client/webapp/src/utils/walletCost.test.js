import { describe, expect, it } from "vitest";
import { deepCostXu } from "./walletCost.js";

describe("deepCostXu — giá 'luận sâu' hiển thị trong Ví xu", () => {
  it("đọc giá từ bảng giá mà /api/wallet trả về", () => {
    // Đúng hình dạng máy chủ trả (engine/xu_wallet.py: XU_COST)
    expect(deepCostXu({ quick: 1, council: 5, deep: 99 })).toBe(99);
  });

  it("vẫn nhận bản cũ: xu_cost là một con số", () => {
    expect(deepCostXu(30)).toBe(30);
  });

  it("không biết giá thì trả null — giao diện ẩn dòng giá, không bịa số", () => {
    for (const odd of [undefined, null, {}, { deep: "99" }, { deep: NaN }, "99", [], NaN, true]) {
      expect(deepCostXu(odd)).toBeNull();
    }
  });
});
