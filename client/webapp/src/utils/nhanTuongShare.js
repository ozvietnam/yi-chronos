/**
 * nhanTuongShare.js — Tạo bản đọc Nhân Tướng 4 tầng sạch để sao chép / chia sẻ.
 * Không chứa ảnh, âm thanh, dấu vân tay hay bất kỳ dữ liệu định danh cá nhân nào.
 */
export function formatShareableReading(rep, vm = null) {
  const ps = rep?.portrait_synthesis || {};
  const lines = ["YI-Chronos · Bản đọc Nhân Tướng 4 tầng (Tư liệu văn hóa tham khảo)"];
  if (ps.headline_vi) lines.push("", ps.headline_vi);
  if (Array.isArray(ps.four_layers) && ps.four_layers.length) {
    lines.push("");
    for (const item of ps.four_layers) {
      lines.push(`• ${item.layer} (${item.subtitle_vi}): ${item.summary_vi}`);
    }
  }
  if (vm && (vm.thanhScore > 0 || vm.amScore > 0)) {
    lines.push(
      "",
      `Đo nhịp giọng tức thời (không lưu âm): Thanh (lực phát) ${vm.thanhScore}/100 · Âm (độ lắng) ${vm.amScore}/100.`,
    );
  }
  if (ps.active_tiet_khi_khi_sac?.summary_vi) {
    lines.push("", `Nhịp tiết khí hiện hành: ${ps.active_tiet_khi_khi_sac.summary_vi}`);
  }
  if (Array.isArray(ps.seven_day_plan) && ps.seven_day_plan.length) {
    lines.push("", "Lộ trình tự rèn 7 ngày (Tâm chuyển Tướng):");
    for (const s of ps.seven_day_plan) {
      lines.push(`- ${s.slot}: ${s.action_vi}`);
    }
  }
  lines.push(
    "",
    "Lưu ý: Không lưu ảnh hay dữ liệu sinh trắc; không thay thế chẩn đoán y khoa.",
    "Tự đọc thử & tải 220 ấn phẩm cổ điển Nhân Tướng tại https://kinhdich.online",
  );
  return lines.join("\n");
}
