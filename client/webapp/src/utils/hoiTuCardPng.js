/**
 * hoiTuCardPng.js — Vẽ thẻ tóm tắt Trang Hội Tụ · Đinh Mùi 2027 (1080×1350 PNG)
 * 100% cục bộ bằng Canvas 2D thuần (không mạng, không font ngoài, Zero-PII tuyệt đối).
 *
 * Bảo đảm an toàn:
 * - KHÔNG đọc hay in ngày sinh, giờ sinh, năm sinh, giới tính, tỉnh thành, tên, email, hay chuỗi `?birth=`.
 * - Chỉ dựng nội dung từ 4 trường đời thường trong `plain_overview`:
 *   `headline_vi`, `imagery_vi`, `tempo_vi`, `action_now_vi`.
 * - Lọc sạch `%`, mã nội bộ (`ADR-`, `TIER_`, `card-`), tên sách/dịch giả ngoài phạm vi PD,
 *   và thuật ngữ chuyên môn nặng (`dụng thần`, `kỵ thần`, `hỉ thần`...).
 * - Thu gọn `canvas` về `0×0` ngay sau khi xuất PNG trong khối `finally`.
 */

export const CARD_WIDTH = 1080;
export const CARD_HEIGHT = 1350;

export const CARD_LABEL = "BẢN TÓM TẮT HỘI TỤ · ĐINH MÙI 2027";
export const CARD_SUBTITLE = "Đọc đồng dạng 12 môn · Gọn rõ để tự soi trong 30 giây";
export const CARD_FOOTER = "12 môn Đông phương · Đọc đồng dạng, không đoán vận · Zero-PII · kinhdich.online";

const PALETTE = Object.freeze({
  paper: "#F8F4EC",
  paperCard: "#FFFDF8",
  paperSoft: "#F2ECE0",
  ink: "#1F1C18",
  inkSoft: "#4F473E",
  inkMuted: "#6B6053",
  vermilion: "#A62C2B",
  vermilionTint: "rgba(166, 44, 43, 0.08)",
  gold: "#B08D57",
  goldBorder: "rgba(176, 141, 87, 0.42)",
  goldStrong: "rgba(176, 141, 87, 0.72)",
});

const FONT_SERIF = 'Georgia, "Noto Serif", "Times New Roman", serif';
const FONT_SANS = 'system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';

const DEFAULT_COPY = Object.freeze({
  headline: "Thời điểm này hợp giữ nhịp ổn định và củng cố nền tảng.",
  imagery: "Giống dòng sông chảy êm giữa hai bờ kè vững — tựa đài kiểm soát giữ nhịp đều từng chặng.",
  tempo: "Tập trung hoàn thiện từng việc chính và giữ sức bền đều đặn.",
  actionNow: "Chọn một đầu việc ưu tiên hôm nay và giữ giờ nghỉ đều.",
});

const GENERIC_NAMES = new Set(["bản thân", "ban than", "self", "hồ sơ", "ho so", "khách", "guest", "user"]);

// Các mẫu cần xóa bỏ tuyệt đối trước khi vẽ lên ảnh
const PII_PATTERNS = [
  /[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}/gi,
  /[?&](?:birth|dob|email|name|gender|province|mien|longitude|tz|timezone|person_key)=[^\s&#]*/gi,
  /(?<![\p{L}\p{N}])(?:ngày sinh|giờ sinh|năm sinh|giới tính|tỉnh thành|họ tên|tên thật|email)\s*[:=]\s*[^\n.;,|]*/giu,
  /\b(?:19|20)\d{2}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2})?)?\b/g,
  /data:(?:image|audio)\/[^\s]*/gi,
];

const FORBIDDEN_PATTERNS = [
  /\d+(?:[.,]\d+)?\s*%/g,
  /%/g,
  /\bADR\s*-\s*[\w-]*/gi,
  /\bTIER_[A-Z0-9_]+\b/g,
  /\bcard-[a-z0-9-]+\b/gi,
  /\b(?:t_now|t_0|t_query|t_q|TRỤC\s+T_Q|Iron Rule|Zero-Storage|FACS|Cheirognomy)\b/gi,
  /(?<![\p{L}\p{N}])(?:Ngô\s+Tất\s+Tố|Kinh\s+Dịch\s+trọn\s+bộ|Nguyễn\s+Hiến\s+Lê|Nguyễn\s+Duy\s+Cần|Phan\s+Bội\s+Châu)(?![\p{L}\p{N}])/giu,
  /(?<![\p{L}\p{N}])(?:dụng thần|kỵ thần|hỉ thần|hỷ thần|kiêu thần|thực thần|thương quan|cung tài|trụ ngày|máy chủ)(?![\p{L}\p{N}])/giu,
];

function escapeRegExp(str) {
  return String(str).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function collectBlockedTermsFromObject(input, extraTerms = []) {
  const terms = new Set();
  const add = (val) => {
    if (typeof val !== "string") return;
    const trimmed = val.trim();
    if (trimmed.length >= 2) terms.add(trimmed);
  };

  if (Array.isArray(extraTerms)) {
    for (const t of extraTerms) add(t);
  }

  if (!input || typeof input !== "object") return Array.from(terms);

  if (typeof input.email === "string") add(input.email);
  if (typeof input.birth_province === "string") add(input.birth_province);
  if (typeof input.share_url === "string") add(input.share_url);
  if (typeof input.query_topic === "string" && input.query_topic.trim().length >= 4) add(input.query_topic);

  if (typeof input.birth_datetime_local === "string" && input.birth_datetime_local.trim()) {
    const raw = input.birth_datetime_local.trim();
    add(raw);
    const dm = raw.match(/^(\d{4})-(\d{2})-(\d{2})/);
    if (dm) {
      add(`${dm[1]}-${dm[2]}-${dm[3]}`);
      add(`${dm[3]}/${dm[2]}/${dm[1]}`);
      if (dm[1] !== "2027") add(dm[1]);
    }
    const tm = raw.match(/[T ](\d{2}:\d{2})/);
    if (tm) add(tm[1]);
  }
  if (typeof input.birth_date === "string" && input.birth_date.trim()) {
    const raw = input.birth_date.trim();
    add(raw);
    const dm = raw.match(/^(\d{4})-(\d{2})-(\d{2})/);
    if (dm) {
      add(`${dm[3]}/${dm[2]}/${dm[1]}`);
      if (dm[1] !== "2027") add(dm[1]);
    }
  }
  if (typeof input.birth_time === "string" && input.birth_time.trim()) add(input.birth_time);
  if (input.birth_year != null) {
    const yr = String(input.birth_year).trim();
    if (/^(?:19|20)\d{2}$/.test(yr) && yr !== "2027") add(yr);
  }
  if (typeof input.display_name === "string") {
    const name = input.display_name.trim();
    const isGeneric = GENERIC_NAMES.has(name.toLowerCase());
    if (!isGeneric && (name.includes(" ") || name.length >= 4)) add(name);
  }

  return Array.from(terms).sort((a, b) => b.length - a.length);
}

/** Lọc sạch ký tự `%`, mã nội bộ `ADR-`, tên sách non-PD, thuật ngữ chuyên môn và PII nếu lỡ xuất hiện. */
export function sanitizeHoiTuCardText(val, options = {}) {
  if (typeof val !== "string") return "";
  let out = val.replace(/\s+/g, " ").trim();
  if (!out) return "";

  const blockedTerms = Array.isArray(options.blockedTerms)
    ? [...options.blockedTerms].filter((t) => typeof t === "string" && t.trim().length >= 2).sort((a, b) => b.length - a.length)
    : [];

  for (const term of blockedTerms) {
    const cleanTerm = term.trim();
    const escaped = escapeRegExp(cleanTerm);
    const useBoundary = /^[\p{L}\p{N}]/u.test(cleanTerm) && /[\p{L}\p{N}]$/u.test(cleanTerm) && !cleanTerm.includes("@");
    const re = useBoundary
      ? new RegExp(`(?<![\\p{L}\\p{N}])${escaped}(?![\\p{L}\\p{N}])`, "giu")
      : new RegExp(escaped, "giu");
    out = out.replace(re, "");
  }

  for (const re of PII_PATTERNS) {
    out = out.replace(re, "");
  }
  for (const re of FORBIDDEN_PATTERNS) {
    out = out.replace(re, "");
  }

  return out
    .replace(/\(\s*[,;:\-\s]*\)/g, "")
    .replace(/\[\s*[,;:\-\s]*\]/g, "")
    .replace(/\s+([,.;:!?])/g, "$1")
    .replace(/([,;:])\s*([,.;:])/g, "$2")
    .replace(/([—–-])\s*([.,;:])/g, "$2")
    .replace(/^[,;:\-–—\s]+/, "")
    .replace(/[,;:\-–—\s]+$/, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

/**
 * Dựng dữ liệu dòng chữ Zero-PII cho thẻ ảnh Hội Tụ 2027.
 * Chấp nhận trực tiếp `plain_overview` hoặc đối tượng `report` có `report.plain_overview`;
 * bỏ qua hoàn toàn mọi trường định danh cá nhân (ngày/giờ/năm sinh, giới tính, tỉnh thành, tên, email).
 */
export function buildHoiTuCardLines(input, options = {}) {
  const source = input?.plain_overview && typeof input.plain_overview === "object"
    ? input.plain_overview
    : (input && typeof input === "object" ? input : {});
  const blockedTerms = collectBlockedTermsFromObject(input, options.blockedTerms);
  const sanitize = (v, fallback) => {
    const cleaned = sanitizeHoiTuCardText(v, { blockedTerms });
    return cleaned || fallback;
  };

  const headline = sanitize(source.headline_vi, DEFAULT_COPY.headline);
  const imagery = sanitize(source.imagery_vi, DEFAULT_COPY.imagery);
  const tempo = sanitize(source.tempo_vi, DEFAULT_COPY.tempo);
  const actionNow = sanitize(source.action_now_vi, DEFAULT_COPY.actionNow);

  return {
    label: CARD_LABEL,
    subtitle: CARD_SUBTITLE,
    headline,
    imagery,
    tempo,
    actionNow,
    footer: CARD_FOOTER,
    lines: [CARD_LABEL, headline, imagery, tempo, actionNow, CARD_FOOTER],
  };
}

/** Ngắt dòng an toàn theo độ rộng điểm ảnh (cắt dấu "…" nếu vượt `maxLines`). */
export function wrapCardLines(ctx, text, maxWidth, maxLines = 3) {
  const clean = typeof text === "string" ? text.replace(/\s+/g, " ").trim() : "";
  if (!clean) return [];
  const words = clean.split(" ");
  const lines = [];
  let current = "";
  let truncated = false;

  const measure = (s) => (typeof ctx?.measureText === "function" ? ctx.measureText(s).width : s.length * 10);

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
        while (clipped.length > 4 && measure(`${clipped}…`) > maxWidth) {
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

function drawOrnamentRule(ctx, left, width, y) {
  const mid = left + width / 2;
  ctx.strokeStyle = PALETTE.goldBorder;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(left, y);
  ctx.lineTo(mid - 20, y);
  ctx.moveTo(mid + 20, y);
  ctx.lineTo(left + width, y);
  ctx.stroke();

  ctx.fillStyle = PALETTE.gold;
  ctx.beginPath();
  ctx.moveTo(mid, y - 6);
  ctx.lineTo(mid + 6, y);
  ctx.lineTo(mid, y + 6);
  ctx.lineTo(mid - 6, y);
  ctx.closePath();
  ctx.fill();
}

/**
 * Vẽ thẻ Hội Tụ 2027 (1080×1350) nền giấy dó ấm (`#F8F4EC`) lên `canvas` cục bộ.
 * Không tạo bất kỳ kết nối mạng nào.
 */
export function renderHoiTuCardPng(input, options = {}) {
  const card = buildHoiTuCardLines(input, options);
  const canvas = options.canvas || (typeof document !== "undefined" ? document.createElement("canvas") : null);
  if (!canvas) return { ok: false, width: CARD_WIDTH, height: CARD_HEIGHT, lines: card.lines, card, canvas: null };

  const ctx = options.ctx || canvas.getContext?.("2d");
  if (!ctx) return { ok: false, width: CARD_WIDTH, height: CARD_HEIGHT, lines: card.lines, card, canvas };

  canvas.width = CARD_WIDTH;
  canvas.height = CARD_HEIGHT;

  // Nền giấy dó ấm
  ctx.fillStyle = PALETTE.paper;
  ctx.fillRect(0, 0, CARD_WIDTH, CARD_HEIGHT);

  // Khung viền kép vàng kim trầm
  drawRoundedRect(ctx, 36, 36, CARD_WIDTH - 72, CARD_HEIGHT - 72, 22);
  ctx.strokeStyle = PALETTE.goldStrong;
  ctx.lineWidth = 2.5;
  ctx.stroke();

  drawRoundedRect(ctx, 50, 50, CARD_WIDTH - 100, CARD_HEIGHT - 100, 14);
  ctx.strokeStyle = PALETTE.goldBorder;
  ctx.lineWidth = 1.25;
  ctx.stroke();

  const left = 92;
  const innerW = CARD_WIDTH - left * 2;
  ctx.textBaseline = "top";

  // Ấn son "會" góc phải trên
  const sealSize = 64;
  const sealX = left + innerW - sealSize;
  const sealY = 86;
  drawRoundedRect(ctx, sealX, sealY, sealSize, sealSize, 8);
  ctx.fillStyle = PALETTE.vermilion;
  ctx.fill();
  ctx.fillStyle = PALETTE.paper;
  ctx.font = `700 34px ${FONT_SERIF}`;
  const sealChar = "會";
  const sealCharW = typeof ctx.measureText === "function" ? ctx.measureText(sealChar).width : 32;
  ctx.fillText(sealChar, sealX + (sealSize - sealCharW) / 2, sealY + 13);

  // Nhãn đầu thẻ
  ctx.fillStyle = PALETTE.vermilion;
  ctx.font = `700 22px ${FONT_SANS}`;
  ctx.fillText(card.label, left, 92);

  ctx.fillStyle = PALETTE.inkMuted;
  ctx.font = `500 20px ${FONT_SANS}`;
  ctx.fillText(card.subtitle, left, 130);

  let y = 186;
  drawOrnamentRule(ctx, left, innerW, y);
  y += 42;

  // Tiêu đề chính (headline_vi)
  ctx.fillStyle = PALETTE.ink;
  ctx.font = `700 44px ${FONT_SERIF}`;
  const headlineLines = wrapCardLines(ctx, card.headline, innerW, 3);
  y = drawTextLines(ctx, headlineLines, left, y, 58) + 34;

  // Hộp hình ảnh dễ liên tưởng (decisions/0054)
  ctx.font = `italic 28px ${FONT_SERIF}`;
  const imageryLines = wrapCardLines(ctx, card.imagery, innerW - 68, 5);
  const imgBoxH = Math.max(168, 86 + imageryLines.length * 42);
  drawRoundedRect(ctx, left, y, innerW, imgBoxH, 14);
  ctx.fillStyle = PALETTE.paperSoft;
  ctx.fill();
  ctx.strokeStyle = PALETTE.goldBorder;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  // Thanh nhấn vàng kim trầm bên trái
  drawRoundedRect(ctx, left, y, 8, imgBoxH, 4);
  ctx.fillStyle = PALETTE.gold;
  ctx.fill();

  ctx.fillStyle = PALETTE.gold;
  ctx.font = `700 18px ${FONT_SANS}`;
  ctx.fillText("HÌNH ẢNH DỄ LIÊN TƯỞNG", left + 34, y + 26);

  ctx.fillStyle = PALETTE.ink;
  ctx.font = `italic 28px ${FONT_SERIF}`;
  drawTextLines(ctx, imageryLines, left + 34, y + 60, 42);
  y += imgBoxH + 34;

  // Khối 1: Nhịp thực tế lúc này (tempo_vi)
  ctx.font = `400 26px ${FONT_SANS}`;
  const tempoLines = wrapCardLines(ctx, card.tempo, innerW - 68, 4);
  const tempoBoxH = Math.max(150, 86 + tempoLines.length * 38);
  drawRoundedRect(ctx, left, y, innerW, tempoBoxH, 14);
  ctx.fillStyle = PALETTE.paperCard;
  ctx.fill();
  ctx.strokeStyle = PALETTE.goldBorder;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  ctx.fillStyle = PALETTE.gold;
  ctx.font = `700 19px ${FONT_SANS}`;
  ctx.fillText("01 · NHỊP THỰC TẾ LÚC NÀY", left + 34, y + 26);

  ctx.fillStyle = PALETTE.inkSoft;
  ctx.font = `400 26px ${FONT_SANS}`;
  drawTextLines(ctx, tempoLines, left + 34, y + 62, 38);
  y += tempoBoxH + 24;

  // Khối 2: Việc làm ngay (action_now_vi)
  ctx.font = `500 26px ${FONT_SANS}`;
  const actionLines = wrapCardLines(ctx, card.actionNow, innerW - 68, 4);
  const actionBoxH = Math.max(156, 86 + actionLines.length * 38);
  drawRoundedRect(ctx, left, y, innerW, actionBoxH, 14);
  ctx.fillStyle = PALETTE.vermilionTint;
  ctx.fill();
  ctx.strokeStyle = PALETTE.vermilion;
  ctx.lineWidth = 1.5;
  ctx.stroke();

  drawRoundedRect(ctx, left, y, 8, actionBoxH, 4);
  ctx.fillStyle = PALETTE.vermilion;
  ctx.fill();

  ctx.fillStyle = PALETTE.vermilion;
  ctx.font = `700 19px ${FONT_SANS}`;
  ctx.fillText("02 · MỘT VIỆC LÀM NGAY", left + 34, y + 26);

  ctx.fillStyle = PALETTE.ink;
  ctx.font = `500 26px ${FONT_SANS}`;
  drawTextLines(ctx, actionLines, left + 34, y + 62, 38);

  // Chân trang chuẩn Zero-PII
  const footerRuleY = CARD_HEIGHT - 146;
  drawOrnamentRule(ctx, left, innerW, footerRuleY);

  ctx.fillStyle = PALETTE.inkSoft;
  ctx.font = `600 19px ${FONT_SANS}`;
  const footerLines = wrapCardLines(ctx, card.footer, innerW, 2);
  let fy = CARD_HEIGHT - 116;
  for (const line of footerLines) {
    const lw = typeof ctx.measureText === "function" ? ctx.measureText(line).width : line.length * 10;
    const fx = Math.max(left, left + (innerW - lw) / 2);
    ctx.fillText(line, fx, fy);
    fy += 28;
  }

  return { ok: true, width: CARD_WIDTH, height: CARD_HEIGHT, lines: card.lines, card, canvas };
}

function canvasToPngBlob(canvas) {
  return new Promise((resolve) => {
    if (!canvas || typeof canvas.toBlob !== "function") {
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

async function tryWebShare(blob, filename) {
  const nav = typeof navigator !== "undefined" ? navigator : null;
  if (!nav || typeof nav.share !== "function" || typeof File !== "function") return null;
  try {
    const file = new File([blob], filename, { type: "image/png" });
    if (typeof nav.canShare === "function" && !nav.canShare({ files: [file] })) return null;
    await nav.share({ files: [file], title: CARD_LABEL, text: CARD_FOOTER });
    return { ok: true, method: "share", filename };
  } catch (err) {
    if (err?.name === "AbortError") return { ok: true, method: "share-cancelled", filename };
    return null;
  }
}

function tryAnchorDownload(blob, filename) {
  if (typeof document === "undefined" || typeof URL?.createObjectURL !== "function") return false;
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  try {
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    return true;
  } catch {
    URL.revokeObjectURL(url);
    return false;
  } finally {
    a.remove();
  }
}

/**
 * Vẽ thẻ PNG 1080×1350 tại máy rồi tải về (hoặc mở Web Share API làm phương án dự phòng).
 * Luôn giải phóng bộ nhớ canvas (`width = 0; height = 0`) trong `finally`.
 */
export async function downloadHoiTuCardPng(input, options = {}) {
  const filename = options.filename || "yi-hoi-tu-dinh-mui-2027.png";
  if (typeof document === "undefined" && !options.canvas) {
    return { ok: false, method: "none", filename };
  }

  let canvas = null;
  try {
    const rendered = renderHoiTuCardPng(input, options);
    canvas = rendered.canvas;
    if (!rendered.ok || !canvas) return { ok: false, method: "none", filename };

    const blob = await canvasToPngBlob(canvas);
    if (!blob) return { ok: false, method: "none", filename };

    if (options.preferShare) {
      const shared = await tryWebShare(blob, filename);
      if (shared) return shared;
    }

    if (tryAnchorDownload(blob, filename)) {
      return { ok: true, method: "download", filename };
    }

    const fallbackShared = await tryWebShare(blob, filename);
    if (fallbackShared) return fallbackShared;

    return { ok: false, method: "none", filename };
  } catch {
    return { ok: false, method: "none", filename };
  } finally {
    if (canvas) {
      try {
        canvas.width = 0;
        canvas.height = 0;
      } catch {
        // Bỏ qua nếu môi trường không hỗ trợ thu hồi kích thước canvas
      }
    }
  }
}
