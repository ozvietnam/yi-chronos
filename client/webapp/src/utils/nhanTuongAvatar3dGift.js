/**
 * nhanTuongAvatar3dGift.js — Đặc tả Quà Avatar 3D Ngũ Hành & vẽ thẻ PNG 1080×1350 cục bộ.
 *
 * Nguyên tắc an toàn:
 * - Xử lý 100% tại trình duyệt bằng Canvas 2D: không dùng CDN ngoài, không gọi mạng, không gửi ảnh đi.
 * - Hỗ trợ cả nguồn 1 ảnh tĩnh (`single_image_static`) và 5 góc (`multi_angle_5`).
 * - Lời chúc tiếng Việt trung tính, an lành (không phán mệnh, không mê tín).
 * - Cung cấp `zeroizeGiftMeshCopy` để xóa trắng bản sao `Float32Array` khi đóng hoặc gỡ khung.
 */

import { sanitizeCardText } from "./nhanTuongCardPng.js";

export const GIFT_CARD_WIDTH = 1080;
export const GIFT_CARD_HEIGHT = 1350;

export const AVATAR_SOURCE_MODES = Object.freeze([
  "single_image_static",
  "multi_angle_5",
]);

const SOURCE_META = Object.freeze({
  single_image_static: Object.freeze({
    id: "single_image_static",
    labelVi: "1 ảnh tĩnh",
    badgeVi: "Nguồn: 1 ảnh tĩnh cục bộ",
    noteVi: "Dựng tượng khối mềm tham khảo từ một góc trực diện ngay trên thiết bị.",
    orbitMarkers: 1,
  }),
  multi_angle_5: Object.freeze({
    id: "multi_angle_5",
    labelVi: "5 góc 3D",
    badgeVi: "Nguồn: 5 góc 3D cục bộ",
    noteVi: "Tổng hợp góc nhìn đa chiều để xoay ngắm 360 độ ngay trên thiết bị.",
    orbitMarkers: 5,
  }),
});

export const NGU_HANH_ORDER = Object.freeze(["kim", "moc", "thuy", "hoa", "tho"]);

/**
 * 5 chất liệu Ngũ Hành chuẩn thương hiệu.
 * `primary` / `secondary` là cặp màu chất liệu gốc; `canvasText` luôn đạt tương phản >= 4.5:1 trên nền tối sơn mài.
 */
export const NGU_HANH_MATERIALS = Object.freeze({
  kim: Object.freeze({
    id: "kim",
    shortVi: "Kim",
    han: "金",
    nameVi: "Bạch Kim",
    primary: "#d8d4ca",
    secondary: "#9aa3ad",
    hanInk: "#14100c",
    canvasText: "#d8d4ca",
    roughness: 0.24,
    metalness: 0.86,
    blessingDefaultVi: "Chúc tâm sáng gọn ghẽ, nhịp sống rõ ràng và từng bước đi vững chãi mỗi ngày.",
  }),
  moc: Object.freeze({
    id: "moc",
    shortVi: "Mộc",
    han: "木",
    nameVi: "Ngọc Bích",
    primary: "#4e7d63",
    secondary: "#9ecbb3",
    hanInk: "#fffaf0",
    canvasText: "#9ecbb3",
    roughness: 0.36,
    metalness: 0.18,
    blessingDefaultVi: "Chúc sức bền xanh tươi, học hỏi thong dong và giữ được khoảng thở dịu dàng.",
  }),
  thuy: Object.freeze({
    id: "thuy",
    shortVi: "Thủy",
    han: "水",
    nameVi: "Mặc Lam",
    primary: "#2c4a5e",
    secondary: "#6f96aa",
    hanInk: "#fffaf0",
    canvasText: "#6f96aa",
    roughness: 0.22,
    metalness: 0.42,
    blessingDefaultVi: "Chúc lòng yên phẳng lặng, lắng nghe sâu sắc và uyển chuyển trước đổi thay.",
  }),
  hoa: Object.freeze({
    id: "hoa",
    shortVi: "Hỏa",
    han: "火",
    nameVi: "Chu Sa Đồng Đỏ",
    primary: "#b84a32",
    secondary: "#df8d64",
    hanInk: "#fffaf0",
    canvasText: "#df8d64",
    roughness: 0.34,
    metalness: 0.56,
    blessingDefaultVi: "Chúc nhiệt huyết ấm áp, giữ ngọn lửa vừa đủ để bền bỉ và an nhiên.",
  }),
  tho: Object.freeze({
    id: "tho",
    shortVi: "Thổ",
    han: "土",
    nameVi: "Sơn Mài Hổ Phách",
    primary: "#b68635",
    secondary: "#e8be5a",
    hanInk: "#14100c",
    canvasText: "#e8be5a",
    roughness: 0.28,
    metalness: 0.48,
    blessingDefaultVi: "Chúc nền nếp vững vàng, sống chậm chắc nhịp và bình an giữa bốn mùa.",
  }),
});

export const NGU_HANH_LIST = Object.freeze(NGU_HANH_ORDER.map((id) => NGU_HANH_MATERIALS[id]));

const FONT_FAMILY =
  'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';

export const sanitizeGiftText = sanitizeCardText;

function normalizeElement(element) {
  if (typeof element !== "string") return "tho";
  const key = element.trim().toLowerCase();
  return Object.prototype.hasOwnProperty.call(NGU_HANH_MATERIALS, key) ? key : "tho";
}

function normalizeSourceMode(sourceMode) {
  if (typeof sourceMode !== "string") return "single_image_static";
  const key = sourceMode.trim();
  return Object.prototype.hasOwnProperty.call(SOURCE_META, key) ? key : "single_image_static";
}

function clipGiftText(value, maxLen) {
  const clean = sanitizeGiftText(value);
  if (!clean || clean.length <= maxLen) return clean;
  return `${clean.slice(0, Math.max(1, maxLen - 1)).trimEnd()}…`;
}

/**
 * Chuẩn hóa điểm cân đối tham khảo:
 * - Giá trị trong khoảng `(0, 1]` được hiểu là tỷ lệ `0..1` và quy đổi sang thang `0..100`.
 * - Giá trị `> 1` (hoặc `<= 0`) được hiểu là điểm `0..100` và kẹp trong `[0, 100]`.
 * - Không phải số hữu hạn trả về `null`.
 */
function normalizeSymmetryScore(score) {
  if (typeof score !== "number" || !Number.isFinite(score)) return null;
  if (score > 0 && score <= 1) {
    return Math.round(score * 100);
  }
  return Math.max(0, Math.min(100, Math.round(score)));
}

/**
 * Xóa trắng bản sao lưới điểm `Float32Array` để không lưu vết dữ liệu hình học trên RAM.
 * Trả về `true` nếu đúng kiểu `Float32Array` và đã ghi 0 toàn bộ.
 */
export function zeroizeGiftMeshCopy(buf) {
  if (!buf || !ArrayBuffer.isView(buf) || buf.constructor?.name !== "Float32Array") {
    return false;
  }
  buf.fill(0);
  return true;
}

/**
 * Tạo đặc tả quà Avatar 3D Ngũ Hành chuẩn hóa, chấp nhận cả 2 chế độ nguồn.
 */
export function buildAvatarGiftSpec({
  sourceMode = "single_image_static",
  element = "tho",
  symmetryScore = null,
  solarTermVi = "",
  blessingVi = "",
  hasMesh478 = false,
} = {}) {
  const safeMode = normalizeSourceMode(sourceMode);
  const safeElement = normalizeElement(element);
  const sourceMeta = SOURCE_META[safeMode];
  const material = NGU_HANH_MATERIALS[safeElement];
  const safeScore = normalizeSymmetryScore(symmetryScore);
  const safeSolarTerm = sanitizeGiftText(solarTermVi) || "Bốn mùa an hòa";
  const safeBlessing = sanitizeGiftText(blessingVi) || material.blessingDefaultVi;
  const meshFlag = Boolean(hasMesh478);

  return {
    version: "0066b-v1",
    width: GIFT_CARD_WIDTH,
    height: GIFT_CARD_HEIGHT,
    sourceMode: safeMode,
    sourceLabelVi: sourceMeta.labelVi,
    sourceBadgeVi: sourceMeta.badgeVi,
    sourceNoteVi: sourceMeta.noteVi,
    orbitMarkers: sourceMeta.orbitMarkers,
    element: safeElement,
    material,
    symmetryScore: safeScore,
    symmetryLabelVi:
      safeScore === null
        ? "Cân đối tham khảo: Chưa ghi nhận"
        : `Cân đối tham khảo: ${safeScore}/100`,
    hasMesh478: meshFlag,
    meshNoteVi: meshFlag
      ? "Kèm bản sao lưới 478 điểm cục bộ (tự xóa trắng khi đóng)."
      : "Dựng tượng khối biểu trưng Ngũ Hành cục bộ.",
    solarTermVi: safeSolarTerm,
    blessingVi: safeBlessing,
    footerVi: "Tạo tại trình duyệt · Không gửi ảnh · kinhdich.online",
  };
}

/** Ngắt dòng an toàn theo chiều rộng điểm ảnh, cắt bằng dấu "…" nếu vượt `maxLines`. */
export function wrapGiftLines(ctx, text, maxWidth, maxLines = 3) {
  const clean = sanitizeGiftText(text);
  if (!clean) return [];
  const words = clean.split(" ");
  const lines = [];
  let current = "";
  let truncated = false;

  const measure = (s) =>
    typeof ctx?.measureText === "function" ? ctx.measureText(s).width : s.length * 10;

  for (let i = 0; i < words.length; i += 1) {
    const candidate = current ? `${current} ${words[i]}` : words[i];
    if (measure(candidate) <= maxWidth || !current) {
      current = candidate;
    } else {
      lines.push(current);
      current = words[i];
      if (lines.length === maxLines - 1) {
        const rest = [current, ...words.slice(i + 1)].join(" ");
        if (measure(rest) <= maxWidth) {
          lines.push(rest);
          return lines;
        }
        let clipped = current;
        while (clipped.length > 3 && measure(`${clipped}…`) > maxWidth) {
          clipped = clipped.slice(0, -1).trimEnd();
        }
        lines.push(`${clipped}…`);
        truncated = true;
        break;
      }
    }
  }
  if (!truncated && current) {
    lines.push(current);
  }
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

function drawMedallionSculpture(ctx, cx, cy, material, orbitMarkers) {
  // Vầng sáng nền dịu (tùy chọn nếu canvas hỗ trợ gradient)
  if (typeof ctx.createRadialGradient === "function") {
    const halo = ctx.createRadialGradient(cx, cy - 16, 20, cx, cy, 240);
    halo.addColorStop(0, material.secondary);
    halo.addColorStop(0.45, material.primary);
    halo.addColorStop(1, "rgba(20, 16, 12, 0)");
    ctx.save?.();
    if ("globalAlpha" in ctx) ctx.globalAlpha = 0.28;
    ctx.fillStyle = halo;
    ctx.beginPath();
    ctx.arc?.(cx, cy, 240, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore?.();
  }

  // Hai vòng tròn đồng tâm biểu trưng nguồn 1 ảnh tĩnh / 5 góc 3D
  ctx.strokeStyle = material.secondary;
  ctx.lineWidth = 2.5;
  ctx.beginPath();
  ctx.arc?.(cx, cy, 198, 0, Math.PI * 2);
  ctx.stroke();

  ctx.strokeStyle = material.primary;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.arc?.(cx, cy, 168, 0, Math.PI * 2);
  ctx.stroke();

  const totalMarkers = orbitMarkers === 5 ? 5 : 1;
  for (let i = 0; i < totalMarkers; i += 1) {
    const angle = -Math.PI / 2 + (i * Math.PI * 2) / totalMarkers;
    const mx = cx + Math.cos(angle) * 198;
    const my = cy + Math.sin(angle) * 198;
    ctx.fillStyle = material.secondary;
    ctx.beginPath();
    ctx.arc?.(mx, my, totalMarkers === 5 ? 9 : 10, 0, Math.PI * 2);
    ctx.fill();
  }

  // Dáng tượng trừu tượng tối giản (đầu + vai + đế bán nguyệt)
  ctx.fillStyle = material.primary;
  ctx.strokeStyle = material.secondary;
  ctx.lineWidth = 3;

  // Khối vai mềm
  ctx.beginPath();
  ctx.arc?.(cx, cy + 126, 98, Math.PI, 0, false);
  ctx.closePath();
  ctx.fill();
  ctx.stroke();

  // Khối đầu cân đối
  ctx.beginPath();
  ctx.arc?.(cx, cy - 26, 62, 0, Math.PI * 2);
  ctx.fill();
  ctx.stroke();

  // Nét nhấn chữ Hán ngũ hành ở trung tâm đế (chọn màu mực đạt tương phản WCAG AA trên từng chất liệu)
  ctx.fillStyle = material.hanInk;
  ctx.font = `700 44px ${FONT_FAMILY}`;
  ctx.textAlign = "center";
  ctx.textBaseline = "middle";
  ctx.fillText(material.han, cx, cy + 78);
  ctx.textAlign = "left";
  ctx.textBaseline = "top";
}

function zeroizeCanvas(canvas) {
  if (!canvas) return;
  try {
    canvas.width = 0;
    canvas.height = 0;
  } catch {
    // Bỏ qua nếu môi trường giả lập khóa thuộc tính canvas
  }
}

function canvasToBlob(canvas) {
  return new Promise((resolve) => {
    if (typeof canvas?.toBlob !== "function") {
      resolve(null);
      return;
    }
    try {
      canvas.toBlob((blob) => resolve(blob || null), "image/png");
    } catch {
      resolve(null);
    }
  });
}

function triggerDownload(blob, filename) {
  if (!blob || typeof URL?.createObjectURL !== "function" || typeof document === "undefined") {
    return false;
  }
  const url = URL.createObjectURL(blob);
  let anchor = null;
  try {
    anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body?.appendChild?.(anchor);
    anchor.click?.();
    setTimeout(() => {
      try {
        URL.revokeObjectURL?.(url);
      } catch {
        // Bỏ qua lỗi giải phóng URL giả lập
      }
    }, 1000);
    return true;
  } catch {
    try {
      URL.revokeObjectURL?.(url);
    } catch {
      // Bỏ qua
    }
    return false;
  } finally {
    anchor?.remove?.();
  }
}

/**
 * Vẽ thẻ quà PNG 1080×1350 thuần trên Canvas nội bộ trình duyệt.
 * Fallback an toàn khi thiếu `canvas.getContext("2d")` (ví dụ jsdom).
 */
export async function renderAvatarGiftCardPng(specInput, options = {}) {
  const spec =
    specInput && specInput.material && specInput.sourceMode
      ? specInput
      : buildAvatarGiftSpec(specInput || {});

  const ownsCanvas = !options.canvas;
  const canvas =
    options.canvas ||
    (typeof document !== "undefined" && typeof document.createElement === "function"
      ? document.createElement("canvas")
      : null);

  if (!canvas) {
    return {
      ok: false,
      reason: "no_canvas",
      width: GIFT_CARD_WIDTH,
      height: GIFT_CARD_HEIGHT,
    };
  }

  let ctx = null;
  try {
    ctx = options.ctx || (typeof canvas.getContext === "function" ? canvas.getContext("2d") : null);
  } catch {
    ctx = null;
  }

  if (!ctx) {
    return {
      ok: false,
      reason: "no_canvas",
      width: GIFT_CARD_WIDTH,
      height: GIFT_CARD_HEIGHT,
    };
  }

  const filename =
    sanitizeGiftText(options.filename) ||
    `yi-avatar-3d-${spec.element}-${spec.sourceMode === "multi_angle_5" ? "5goc" : "1anh"}.png`;

  try {
    canvas.width = GIFT_CARD_WIDTH;
    canvas.height = GIFT_CARD_HEIGHT;

    const { material } = spec;
    const left = 84;
    const innerW = GIFT_CARD_WIDTH - left * 2;

    // Nền sơn mài ấm và khung viền kép
    ctx.fillStyle = "#14100c";
    ctx.fillRect(0, 0, GIFT_CARD_WIDTH, GIFT_CARD_HEIGHT);

    drawRoundedRect(ctx, 40, 40, GIFT_CARD_WIDTH - 80, GIFT_CARD_HEIGHT - 80, 28);
    ctx.fillStyle = "#1a1410";
    ctx.fill();
    ctx.strokeStyle = material.secondary;
    ctx.lineWidth = 2.5;
    ctx.stroke();

    drawRoundedRect(ctx, 56, 56, GIFT_CARD_WIDTH - 112, GIFT_CARD_HEIGHT - 112, 20);
    ctx.strokeStyle = material.primary;
    ctx.lineWidth = 1;
    ctx.stroke();

    // Đầu thẻ
    ctx.textBaseline = "top";
    ctx.textAlign = "left";
    ctx.fillStyle = material.canvasText;
    ctx.font = `700 22px ${FONT_FAMILY}`;
    ctx.fillText("YI-CHRONOS · QUÀ AVATAR 3D NGŨ HÀNH", left, 92);

    ctx.fillStyle = "#e0d2bc";
    ctx.font = `500 18px ${FONT_FAMILY}`;
    ctx.fillText("Tạo trực tiếp tại trình duyệt · Không ảnh cá nhân", left, 128);

    // Hàng nhãn nguồn và tiết khí
    drawRoundedRect(ctx, left, 174, 340, 46, 23);
    ctx.fillStyle = "#14100c";
    ctx.fill();
    ctx.strokeStyle = material.secondary;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = material.canvasText;
    ctx.font = `600 19px ${FONT_FAMILY}`;
    ctx.fillText(spec.sourceBadgeVi, left + 22, 187);

    const termText = clipGiftText(`Tiết khí: ${spec.solarTermVi}`, 40);
    drawRoundedRect(ctx, left + 360, 174, innerW - 360, 46, 23);
    ctx.fillStyle = "#14100c";
    ctx.fill();
    ctx.strokeStyle = material.primary;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#f0e6d5";
    ctx.font = `600 19px ${FONT_FAMILY}`;
    ctx.fillText(termText, left + 382, 187);

    // Cụm tạo hình tượng Ngũ Hành trung tâm
    drawMedallionSculpture(ctx, GIFT_CARD_WIDTH / 2, 500, material, spec.orbitMarkers);

    // Tên chất liệu & thông tin mô hình
    ctx.textAlign = "center";
    ctx.fillStyle = material.canvasText;
    ctx.font = `700 44px ${FONT_FAMILY}`;
    ctx.fillText(`${material.nameVi} (${material.shortVi})`, GIFT_CARD_WIDTH / 2, 744);

    ctx.fillStyle = "#e0d2bc";
    ctx.font = `500 21px ${FONT_FAMILY}`;
    ctx.fillText(spec.sourceNoteVi, GIFT_CARD_WIDTH / 2, 804);
    ctx.textAlign = "left";

    // Hộp thông số tham khảo
    drawRoundedRect(ctx, left, 862, innerW, 136, 18);
    ctx.fillStyle = "#14100c";
    ctx.fill();
    ctx.strokeStyle = material.primary;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = "#f0e6d5";
    ctx.font = `700 22px ${FONT_FAMILY}`;
    ctx.fillText(spec.symmetryLabelVi, left + 28, 888);

    const barX = left + 28;
    const barY = 924;
    const barW = innerW - 56;
    ctx.fillStyle = "rgba(240, 230, 213, 0.14)";
    ctx.fillRect(barX, barY, barW, 12);
    if (spec.symmetryScore !== null) {
      ctx.fillStyle = material.secondary;
      ctx.fillRect(barX, barY, Math.round((barW * spec.symmetryScore) / 100), 12);
    }

    ctx.fillStyle = "#e0d2bc";
    ctx.font = `400 18px ${FONT_FAMILY}`;
    ctx.fillText(spec.meshNoteVi, left + 28, 954);

    // Hộp lời chúc an lành
    drawRoundedRect(ctx, left, 1028, innerW, 178, 18);
    ctx.fillStyle = "#14100c";
    ctx.fill();
    ctx.strokeStyle = material.secondary;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = material.canvasText;
    ctx.font = `700 20px ${FONT_FAMILY}`;
    ctx.fillText("LỜI CHÚC AN LÀNH", left + 28, 1054);

    ctx.fillStyle = "#f0e6d5";
    ctx.font = `500 26px ${FONT_FAMILY}`;
    const blessingLines = wrapGiftLines(ctx, spec.blessingVi, innerW - 56, 3);
    let by = 1094;
    for (const line of blessingLines) {
      ctx.fillText(line, left + 28, by);
      by += 36;
    }

    // Chân thẻ
    const datePart = clipGiftText(options.dateLabel, 24);
    const footerLine = clipGiftText(
      [datePart ? `Ngày xuất: ${datePart}` : "", spec.footerVi].filter(Boolean).join(" · "),
      80,
    );
    ctx.fillStyle = "#d8d4ca";
    ctx.font = `400 18px ${FONT_FAMILY}`;
    ctx.textAlign = "center";
    ctx.fillText(footerLine, GIFT_CARD_WIDTH / 2, GIFT_CARD_HEIGHT - 96);
    ctx.textAlign = "left";

    let dataUrl = "";
    if (typeof canvas.toDataURL === "function") {
      try {
        dataUrl = canvas.toDataURL("image/png");
      } catch {
        dataUrl = "";
      }
    }

    const blob = await canvasToBlob(canvas);
    const downloaded = options.download ? triggerDownload(blob, filename) : false;

    return {
      ok: true,
      width: GIFT_CARD_WIDTH,
      height: GIFT_CARD_HEIGHT,
      element: spec.element,
      sourceMode: spec.sourceMode,
      filename,
      dataUrl,
      blob,
      downloaded,
    };
  } catch {
    return {
      ok: false,
      reason: "render_error",
      width: GIFT_CARD_WIDTH,
      height: GIFT_CARD_HEIGHT,
    };
  } finally {
    if (ownsCanvas && !options.keepCanvas) {
      zeroizeCanvas(canvas);
    }
  }
}
