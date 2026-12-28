/**
 * Giá "luận sâu" (xu) lấy từ trường `xu_cost` của GET /api/wallet.
 *
 * Máy chủ trả một BẢNG GIÁ `{quick, council, deep}` (engine/xu_wallet.py: XU_COST); bản cũ trả
 * một con số. Trước 2026-12-04 giao diện in thẳng cả bảng ra màn hình
 * (`luận sâu 1 lượt = { "quick": 1, "council": 5, "deep": 99 } xu`).
 *
 * Không đọc được giá → trả `null` để giao diện ẩn dòng giá, không tự bịa một con số.
 */
export function deepCostXu(xuCost) {
  const isPrice = (v) => typeof v === "number" && Number.isFinite(v);
  if (isPrice(xuCost)) return xuCost;
  if (xuCost && typeof xuCost === "object" && isPrice(xuCost.deep)) return xuCost.deep;
  return null;
}

export function vanNamCostXu(xuPackages) {
  if (xuPackages && typeof xuPackages === "object" && typeof xuPackages.van_nam === "number") {
    return xuPackages.van_nam;
  }
  return 19;
}
