/**
 * nhanTuongCardPng.js — Vẽ thẻ lưu niệm 2027 (1080×1350 PNG) 100% cục bộ bằng Canvas 2D.
 *
 * Bảo đảm an toàn:
 * - KHÔNG gửi dữ liệu qua mạng, KHÔNG gắn ảnh khuôn mặt/vân tay hay thông tin định danh.
 * - Chỉ vẽ nội dung tóm tắt phi định danh (Tầng 1, Thứ bậc 10/20/30/40%, 3 bước 7 ngày).
 * - Thu gọn canvas về 0×0 ngay sau khi xuất PNG trong khối `finally`.
 */

export const CARD_WIDTH = 1080;
export const CARD_HEIGHT = 1350;

const FORBIDDEN_RE = /t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-[\w-]+|card-nt-[\w-]+|data:image\/|data:audio\//gi;
const FONT_FAMILY = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';

const LAYER_WEIGHTS = [
  { key: "hinh", pct: 10, color: "#bfa98b" },
  { key: "khi", pct: 20, color: "#9ecbb3" },
  { key: "than", pct: 30, color: "#c9a86a" },
  { key: "tam", pct: 40, color: "#e8be5a" },
];

const STATION_ITEMS = [
  { key: "face", label: "Mặt", aliases: ["face", "mặt", "tướng mặt"] },
  { key: "palm", label: "Chỉ tay", aliases: ["palm", "chỉ tay"] },
  { key: "fp", label: "Vân tay", aliases: ["fp", "fingerprint", "vân tay"] },
  { key: "voice", label: "Thanh âm", aliases: ["voice", "thanh âm"] },
];

function resolveStationFlags(report, options) {
  const explicit = options?.stationFlags;
  if (explicit && typeof explicit === "object") {
    return {
      face: Boolean(explicit.face),
      palm: Boolean(explicit.palm),
      fp: Boolean(explicit.fp),
      voice: Boolean(explicit.voice),
    };
  }
  const source = report?.stationsUsed ?? report?.channelsUsed;
  if (source && typeof source === "object" && !Array.isArray(source)) {
    return {
      face: Boolean(source.face),
      palm: Boolean(source.palm),
      fp: Boolean(source.fp),
      voice: Boolean(source.voice),
    };
  }
  if (Array.isArray(source)) {
    const normalized = source
      .filter((s) => typeof s === "string")
      .map((s) => s.trim().toLowerCase());
    return {
      face: normalized.some((s) => STATION_ITEMS[0].aliases.includes(s)),
      palm: normalized.some((s) => STATION_ITEMS[1].aliases.includes(s)),
      fp: normalized.some((s) => STATION_ITEMS[2].aliases.includes(s)),
      voice: normalized.some((s) => STATION_ITEMS[3].aliases.includes(s)),
    };
  }
  return { face: false, palm: false, fp: false, voice: false };
}

function zeroizeCanvasSize(canvas) {
  if (!canvas) return;
  try {
    canvas.width = 0;
    canvas.height = 0;
  } catch {
    // Bỏ qua nếu môi trường không hỗ trợ thu hồi kích thước canvas
  }
}

function canvasToPngBlob(canvas) {
  return new Promise((resolve) => {
    try {
      canvas.toBlob((blob) => resolve(blob || null), "image/png");
    } catch {
      resolve(null);
    }
  });
}

function triggerBlobDownload(blob, filename) {
  if (typeof URL?.createObjectURL !== "function" || typeof document === "undefined") {
    return false;
  }
  const url = URL.createObjectURL(blob);
  let a = null;
  try {
    a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => {
      try {
        URL.revokeObjectURL?.(url);
      } catch {
        // Bỏ qua nếu môi trường giả lập đã giải phóng URL
      }
    }, 1000);
    return true;
  } catch {
    try {
      URL.revokeObjectURL?.(url);
    } catch {
      // Bỏ qua nếu môi trường giả lập không hỗ trợ thu hồi URL
    }
    return false;
  } finally {
    a?.remove?.();
  }
}

export function sanitizeCardText(val) {
  if (typeof val !== "string") return "";
  return val.replace(FORBIDDEN_RE, "").replace(/\s+/g, " ").trim();
}

/** Ngắt dòng an toàn theo chiều rộng điểm ảnh (có cắt dấu "…" khi vượt `maxLines`). */
export function wrapCardLines(ctx, text, maxWidth, maxLines = 3) {
  const clean = sanitizeCardText(text);
  if (!clean) return [];
  const words = clean.split(" ");
  const lines = [];
  let current = "";
  let truncated = false;

  for (let i = 0; i < words.length; i += 1) {
    const candidate = current ? `${current} ${words[i]}` : words[i];
    const width = typeof ctx?.measureText === "function" ? ctx.measureText(candidate).width : candidate.length * 10;
    if (width <= maxWidth || !current) {
      current = candidate;
    } else {
      lines.push(current);
      current = words[i];
      if (lines.length === maxLines - 1) {
        const rest = [current, ...words.slice(i + 1)].join(" ");
        const restWidth = typeof ctx?.measureText === "function" ? ctx.measureText(rest).width : rest.length * 10;
        if (restWidth <= maxWidth) {
          lines.push(rest);
          return lines;
        }
        let clipped = current;
        while (clipped.length > 4) {
          const testLine = `${clipped}…`;
          const tw = typeof ctx?.measureText === "function" ? ctx.measureText(testLine).width : testLine.length * 10;
          if (tw <= maxWidth) break;
          clipped = clipped.slice(0, -1).trimEnd();
        }
        lines.push(`${clipped}…`);
        truncated = true;
        break;
      }
    }
  }
  if (!truncated && current) lines.push(current);
  return lines.slice(0, maxLines);
}

function drawRoundedRect(ctx, x, y, w, h, r) {
  ctx.beginPath();
  ctx.moveTo(x + r, y);
  ctx.lineTo(x + w - r, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + r);
  ctx.lineTo(x + w, y + h - r);
  ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
  ctx.lineTo(x + r, y + h);
  ctx.quadraticCurveTo(x, y + h, x, y + h - r);
  ctx.lineTo(x, y + r);
  ctx.quadraticCurveTo(x, y, x + r, y);
  ctx.closePath();
}

function drawTextLines(ctx, lines, x, startY, lineHeight) {
  let y = startY;
  for (const line of lines) {
    ctx.fillText(line, x, y);
    y += lineHeight;
  }
  return y;
}

/** Vẽ thẻ 2027 chuẩn Sơn mài (1080×1350) lên `canvas` cục bộ. Trả về `true` nếu vẽ thành công. */
export function drawMirrorCardToCanvas(canvas, report, options = {}) {
  if (!canvas || !report) return false;
  const ctx = options.ctx || canvas.getContext?.("2d");
  if (!ctx) return false;

  canvas.width = CARD_WIDTH;
  canvas.height = CARD_HEIGHT;

  // Nền Sơn mài hắc kim & khung chỉ vàng mảnh
  ctx.fillStyle = "#16110d";
  ctx.fillRect(0, 0, CARD_WIDTH, CARD_HEIGHT);

  drawRoundedRect(ctx, 44, 44, CARD_WIDTH - 88, CARD_HEIGHT - 88, 28);
  ctx.fillStyle = "#1c1611";
  ctx.fill();
  ctx.strokeStyle = "rgba(232, 190, 90, 0.42)";
  ctx.lineWidth = 2;
  ctx.stroke();

  const left = 92;
  const innerW = CARD_WIDTH - 184;

  // Header
  ctx.textBaseline = "top";
  ctx.fillStyle = "#e8be5a";
  ctx.font = `700 22px ${FONT_FAMILY}`;
  ctx.fillText("YI-CHRONOS · VIỆN NHÂN TƯỚNG THỰC CHỨNG", left, 84);

  ctx.fillStyle = "#9ecbb3";
  ctx.font = `600 18px ${FONT_FAMILY}`;
  ctx.fillText("Tự soi 100% tại máy · Không ảnh cá nhân", left, 116);

  // Hàng 4 nhãn trạm (Mặt · Chỉ tay · Vân tay · Thanh âm)
  const stationFlags = resolveStationFlags(report, options);
  const chipRowY = 152;
  const chipH = 34;
  const chipGap = 12;
  const chipW = (innerW - chipGap * (STATION_ITEMS.length - 1)) / STATION_ITEMS.length;
  ctx.font = `600 17px ${FONT_FAMILY}`;
  for (let i = 0; i < STATION_ITEMS.length; i += 1) {
    const station = STATION_ITEMS[i];
    const active = Boolean(stationFlags[station.key]);
    const chipX = left + i * (chipW + chipGap);
    const dimColor = "rgba(240,230,213,0.55)";

    drawRoundedRect(ctx, chipX, chipRowY, chipW, chipH, 17);
    ctx.fillStyle = "#16110d";
    ctx.fill();
    ctx.strokeStyle = active ? "#e8be5a" : dimColor;
    ctx.lineWidth = active ? 1.5 : 1;
    ctx.stroke();

    const labelW = typeof ctx.measureText === "function"
      ? ctx.measureText(station.label).width
      : station.label.length * 9;
    const contentX = Math.max(chipX + 12, Math.round(chipX + (chipW - (8 + 10 + labelW)) / 2));

    drawRoundedRect(ctx, contentX, chipRowY + 13, 8, 8, 4);
    ctx.fillStyle = active ? "#9ecbb3" : dimColor;
    ctx.fill();

    ctx.fillStyle = active ? "#e8be5a" : dimColor;
    ctx.fillText(station.label, contentX + 18, chipRowY + 9);
  }

  // Tầng 1 Card
  let y = 204;
  drawRoundedRect(ctx, left, y, innerW, 322, 18);
  ctx.fillStyle = "#16110d";
  ctx.fill();
  ctx.strokeStyle = "rgba(232, 190, 90, 0.28)";
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = "#e8be5a";
  ctx.font = `700 19px ${FONT_FAMILY}`;
  ctx.fillText("TẦNG 1 · GÓC NHÌN ĐỜI THƯỜNG 2027", left + 30, y + 24);

  ctx.fillStyle = "#f3e6c8";
  ctx.font = `700 32px ${FONT_FAMILY}`;
  const headlineLines = wrapCardLines(ctx, report.tier1?.headline_vi || "", innerW - 60, 2);
  let ty = drawTextLines(ctx, headlineLines, left + 30, y + 62, 40);

  ctx.fillStyle = "#d8c9b0";
  ctx.font = `400 22px ${FONT_FAMILY}`;
  const imagery = [
    report.tier1?.imagery_nature_vi ? `Giống ${report.tier1.imagery_nature_vi}` : "",
    report.tier1?.imagery_modern_vi ? `tựa ${report.tier1.imagery_modern_vi}.` : "",
  ].filter(Boolean).join(" — ");
  const imgLines = wrapCardLines(ctx, imagery, innerW - 60, 2);
  ty = drawTextLines(ctx, imgLines, left + 30, ty + 10, 30);

  ctx.fillStyle = "#f0e6d5";
  ctx.font = `600 21px ${FONT_FAMILY}`;
  const actionLines = wrapCardLines(ctx, `Gợi ý hôm nay: ${report.tier1?.action_now_vi || ""}`, innerW - 60, 3);
  drawTextLines(ctx, actionLines, left + 30, Math.max(ty + 14, y + 210), 28);

  // Tầng 2: Thứ bậc 10% < 20% < 30% < 40%
  y = 554;
  ctx.fillStyle = "#e8be5a";
  ctx.font = `700 19px ${FONT_FAMILY}`;
  ctx.fillText("TẦNG 2 · THỨ BẬC HÌNH (10%) < KHÍ (20%) < THẦN (30%) < TÂM (40%)", left, y);
  y += 36;

  const layers = Array.isArray(report.tier2?.layers) ? report.tier2.layers : [];
  for (let i = 0; i < LAYER_WEIGHTS.length; i += 1) {
    const meta = LAYER_WEIGHTS[i];
    const layer = layers.find((l) => l.key === meta.key) || { label: `${meta.pct}%`, detail: "" };
    drawRoundedRect(ctx, left, y, innerW, 90, 14);
    ctx.fillStyle = "#16110d";
    ctx.fill();
    ctx.strokeStyle = "rgba(232, 190, 90, 0.18)";
    ctx.lineWidth = 1;
    ctx.stroke();

    ctx.fillStyle = meta.color;
    ctx.font = `700 20px ${FONT_FAMILY}`;
    ctx.fillText(sanitizeCardText(layer.label), left + 22, y + 15);

    // Thanh tỷ trọng 10/20/30/40%
    const barX = left + innerW - 210;
    ctx.fillStyle = "rgba(240, 230, 213, 0.12)";
    ctx.fillRect(barX, y + 21, 184, 10);
    ctx.fillStyle = meta.color;
    ctx.fillRect(barX, y + 21, Math.round((184 * meta.pct) / 40), 10);

    ctx.fillStyle = "#e0d2bc";
    ctx.font = `400 18px ${FONT_FAMILY}`;
    const dLines = wrapCardLines(ctx, layer.detail, innerW - 44, 2);
    drawTextLines(ctx, dLines, left + 22, y + 43, 21);

    y += 102;
  }

  // Tầng 3: Thực hành 7 ngày
  y = 1006;
  ctx.fillStyle = "#e8be5a";
  ctx.font = `700 19px ${FONT_FAMILY}`;
  ctx.fillText("TẦNG 3 · THỰC HÀNH 7 NGÀY TỰ CHUYỂN HÓA", left, y);
  y += 34;

  const habits = Array.isArray(report.tier3?.habits) ? report.tier3.habits.slice(0, 3) : [];
  for (let i = 0; i < habits.length; i += 1) {
    ctx.fillStyle = "#9ecbb3";
    ctx.font = `700 20px ${FONT_FAMILY}`;
    ctx.fillText(`${i + 1}.`, left + 4, y + 2);

    ctx.fillStyle = "#f0e6d5";
    ctx.font = `400 20px ${FONT_FAMILY}`;
    const hLines = wrapCardLines(ctx, habits[i], innerW - 38, 2);
    y = drawTextLines(ctx, hLines, left + 36, y, 27) + 12;
  }

  // Footer
  const rawDate = report.generatedAt ? new Date(report.generatedAt) : new Date();
  const dateStr = sanitizeCardText(options.dateLabel) || (Number.isNaN(rawDate.getTime()) ? "" : rawDate.toLocaleDateString("vi-VN"));
  ctx.fillStyle = "#bfa98b";
  ctx.font = `400 18px ${FONT_FAMILY}`;
  const footer = [
    dateStr ? `Ngày xuất: ${dateStr}` : "",
    "Đọc để tự quan sát & điều chỉnh thói quen",
    "kinhdich.online",
  ].filter(Boolean).join(" · ");
  ctx.fillText(footer, left, CARD_HEIGHT - 96);

  return true;
}

/**
 * Chia sẻ 1 chạm trên di động (Web Share API) hoặc tải trực tiếp PNG làm phương án dự phòng.
 * Trả về `{ mode: "shared" | "cancelled" | "downloaded" | "failed" }`.
 */
export async function shareOrDownloadMirrorCardPng(
  report,
  filename = "yi-the-tu-soi-2027.png",
  options = {},
) {
  if (typeof document === "undefined" || !report) {
    return { mode: "failed" };
  }
  const canvas = document.createElement("canvas");
  try {
    const drew = drawMirrorCardToCanvas(canvas, report, options);
    if (!drew || typeof canvas.toBlob !== "function") {
      return { mode: "failed" };
    }
    const blob = await canvasToPngBlob(canvas);
    if (!blob) {
      return { mode: "failed" };
    }

    const nav = typeof navigator !== "undefined" ? navigator : null;
    if (
      nav
      && typeof nav.share === "function"
      && typeof File === "function"
      && typeof nav.canShare === "function"
    ) {
      try {
        const file = new File([blob], filename, { type: "image/png" });
        if (nav.canShare({ files: [file] }) === true) {
          try {
            await nav.share({ files: [file], title: "Thẻ tự soi 2027" });
            return { mode: "shared" };
          } catch (err) {
            if (err?.name === "AbortError") {
              return { mode: "cancelled" };
            }
            // Lỗi chia sẻ khác -> chuyển sang tải xuống PNG
          }
        }
      } catch {
        // Lỗi khởi tạo File/canShare -> chuyển sang tải xuống PNG
      }
    }

    return triggerBlobDownload(blob, filename) ? { mode: "downloaded" } : { mode: "failed" };
  } catch {
    return { mode: "failed" };
  } finally {
    zeroizeCanvasSize(canvas);
  }
}

/** Xuất thẻ 2027 (PNG) tải trực tiếp về máy khách rồi giải phóng canvas ngay. */
export async function exportMirrorCardPng(report, filename = "yi-the-tu-soi-2027.png", options = {}) {
  if (typeof document === "undefined" || !report) {
    return false;
  }
  const canvas = document.createElement("canvas");
  try {
    const drew = drawMirrorCardToCanvas(canvas, report, options);
    if (!drew || typeof canvas.toBlob !== "function") {
      return false;
    }
    const blob = await canvasToPngBlob(canvas);
    if (!blob) {
      return false;
    }
    return triggerBlobDownload(blob, filename);
  } catch {
    return false;
  } finally {
    zeroizeCanvasSize(canvas);
  }
}
