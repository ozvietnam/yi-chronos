/**
 * tongVan2027CardPng.js — Vẽ thẻ ảnh Tổng Vận Đinh Mùi 2027 (1080×1350 PNG)
 * 100% cục bộ bằng Canvas 2D theo thẩm mỹ giấy dó.
 *
 * Bảo đảm Zero-PII tuyệt đối:
 * - Không gửi dữ liệu qua mạng; giải phóng canvas về 0×0 ngay sau khi tạo ảnh.
 * - Tuyệt đối không in ngày sinh, giờ sinh, năm sinh, giới tính, tỉnh thành, tên, email hay `?birth=`.
 * - Tự lọc sạch ký hiệu `%`, thuật ngữ chuyên sâu và tham chiếu bản quyền nếu lỡ xuất hiện.
 */

export const CARD_WIDTH = 1080;
export const CARD_HEIGHT = 1350;

export const CARD_PALETTE = Object.freeze({
  paper: "#F8F4EC",
  paperBand: "#F2ECE0",
  ink: "#1F1C18",
  inkSoft: "#4F473E",
  inkFaint: "#6E6357",
  seal: "#A62C2B",
  gold: "#B08D57",
});

export const CARD_TITLE = "TỔNG VẬN ĐINH MÙI 2027";
export const CARD_EYEBROW = "ẤN PHẨM ĐẦU XUÂN · ĐINH MÙI";
export const CARD_SUBTITLE = "Liên thông Bát Tự · Hà Lạc · Mai Hoa";
export const CARD_FOOTER = "Đọc đồng dạng · Không đoán vận · Zero-PII · kinhdich.online";
export const CARD_PRIVACY_NOTE = "Vẽ hoàn toàn tại máy · Không kèm ngày sinh";
export const DEFAULT_PNG_FILENAME = "yi-tong-van-dinh-mui-2027.png";

const SERIF_FONT = '"Noto Serif", "Times New Roman", Georgia, serif';
const SANS_FONT = '"Be Vietnam Pro", system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif';

const PII_KEYS = [
  "birth_datetime_local",
  "birthDatetimeLocal",
  "birth",
  "dob",
  "date_of_birth",
  "birth_date",
  "birth_time",
  "birth_year",
  "gender",
  "gioi_tinh",
  "timezone",
  "birth_province",
  "birthProvince",
  "birth_place",
  "province",
  "city",
  "location",
  "name",
  "full_name",
  "fullName",
  "username",
  "email",
  "phone",
  "url",
  "share_url",
  "query",
  "search",
];

const MAX_SANITIZE_INPUT_LEN = 4000;

const FORBIDDEN_TERM_RE = new RegExp(
  [
    "dụng\\s+thần",
    "hỉ\\s+thần",
    "hỷ\\s+thần",
    "kỵ\\s+thần",
    "nhật\\s+chủ",
    "đại\\s+vận",
    "hào\\s*\\d+\\s*động",
    "thể\\s+và\\s+dụng",
    "thể\\s+dụng\\s+tương\\s+hòa",
    "thể\\s+(?:khắc|sinh|tỷ|bình|hòa)\\s+dụng",
    "dụng\\s+(?:khắc|sinh|tỷ|bình|hòa)\\s+thể",
    "ngô\\s+tất\\s+tố",
    "kinh\\s+dịch\\s+trọn\\s+bộ",
    "nguyễn\\s+hiến\\s+lê",
    "xuân\\s+cang",
    "adr-[\\w-]+",
    "iron\\s+rule",
    "zero-storage",
  ].join("|"),
  "giu",
);

const SENTENCE_DROP_RE = new RegExp(
  [
    "dụng\\s+thần",
    "hỉ\\s+thần",
    "hỷ\\s+thần",
    "kỵ\\s+thần",
    "nhật\\s+chủ",
    "đại\\s+vận",
    "nội\\s+lực",
    "[%\\uFF05]",
    "hào\\s*\\d+\\s*động",
    "thể\\s+và\\s+dụng",
    "thể\\s+dụng\\s+tương\\s+hòa",
    "thể\\s+(?:khắc|sinh|tỷ|bình|hòa)\\s+dụng",
    "dụng\\s+(?:khắc|sinh|tỷ|bình|hòa)\\s+thể",
    "ngô\\s+tất\\s+tố",
    "lời\\s+hào",
    "lời\\s+quẻ",
    "tuổi\\s+âm",
    "\\d+\\s*[–-]\\s*\\d+\\s*tuổi",
    "(?<![\\p{L}\\p{N}])\\d{1,3}\\s*tuổi(?![\\p{L}\\p{N}])",
    "nền\\s+tết\\s*2027",
    "bồi\\s+đắp",
    "tiết\\s+chế",
  ].join("|"),
  "iu",
);

const PERCENT_RE = /[-+]?\d{1,12}(?:[.,]\d{1,6})?\s*[%\uFF05]|[%\uFF05]/g;
const BIRTH_QUERY_PRESENT_RE = /birth\s*=/i;
const BIRTH_URL_RE = /https?:\/\/[^\s"'<>)]*[?&]birth\s*=[^\s"'<>)]*/giu;
const BIRTH_QUERY_FALLBACK_RE = /[?&]?\bbirth\s*=[^\s"'<>)]*/giu;
const EMAIL_RE = /[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,128}\.[a-z]{2,24}/giu;
const EMAIL_TEST_RE = /[a-z0-9._%+-]{1,64}@[a-z0-9.-]{1,128}\.[a-z]{2,24}/iu;
const ISO_DATETIME_RE = /\b\d{4}[-/]\d{1,2}[-/]\d{1,2}(?:[T\s]\d{1,2}:\d{2}(?::\d{2}(?:\.\d{1,9})?)?)?(?:Z|[+-]\d{2}:?\d{2})?\b/giu;
const ISO_DATE_TEST_RE = /\b\d{4}[-/]\d{1,2}[-/]\d{1,2}/;
const DMY_DATE_RE = /\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b/gu;
const DMY_DATE_TEST_RE = /\b\d{1,2}[-/]\d{1,2}[-/]\d{2,4}\b/;
const TIME_RE = /(?<!\d)(?:T)?\d{1,2}:\d{2}(?::\d{2}(?:\.\d{1,9})?)?(?:Z|[+-]\d{2}:?\d{2})?(?!\d)/giu;
const AGE_PAREN_RE = /\(\s*\d{1,3}\s*[–-]\s*\d{1,3}\s*tuổi\s*\)/giu;
const AGE_TEXT_RE = /tuổi\s+(?:âm\s+)?\d{1,3}|\d{1,3}\s*[–-]\s*\d{1,3}\s*tuổi|(?<![\p{L}\p{N}])\d{1,3}\s*tuổi(?![\p{L}\p{N}])/giu;
const GENDER_PHRASE_RE = /giới\s+tính\s*[:=-]?\s*(?:nam|nữ|nu|male|female|m|f)(?![\p{L}\p{N}])/giu;
const PDF_REF_RE = /\b[\w-]{1,128}\.pdf\b/giu;
const NON_2027_YEAR_RE = /(?<![\p{L}\p{N}])(?:1[89]\d{2}|20(?:[01]\d|2[0-689]|[3-9]\d)|21\d{2})(?![\p{L}\p{N}])/gu;

const VERDICT_ACTIONS = {
  "thuận": [
    "Chọn 1–2 mục tiêu trọng tâm nhất trong năm để dồn lực triển khai dứt điểm.",
    "Giữ lịch rà soát cuối mỗi quý để đà tiến bền vững, tránh vội vàng.",
  ],
  "thuận nhẹ": [
    "Mở rộng kế hoạch từng bước nhỏ, tận dụng nhịp hỗ trợ đều đặn trong năm.",
    "Ưu tiên học hỏi, củng cố kỹ năng nền tảng và giữ nếp sinh hoạt điều độ.",
  ],
  "hỗn tạp": [
    "Chọn lọc việc cốt lõi trước khi nhận thêm cam kết mới.",
    "Chia nhỏ mục tiêu theo từng chặng và giữ khoảng nghỉ để bền sức.",
  ],
  "thử thách": [
    "Giữ biên an toàn về thời gian, sức khỏe và tài chính trước khi mở rộng.",
    "Hoàn thiện việc đang dở, giảm nhịp ôm đồm và trao đổi rõ ràng với cộng sự.",
  ],
  "nghịch": [
    "Giữ biên an toàn về thời gian, sức khỏe và tài chính trước khi mở rộng.",
    "Hoàn thiện việc đang dở, giảm nhịp ôm đồm và trao đổi rõ ràng với cộng sự.",
  ],
  "default": [
    "Chủ động đặt nhịp làm việc rõ ràng theo mục tiêu thực tế của từng quý.",
    "Dành một buổi cuối tháng tự soi lại tiến độ để điều chỉnh nhẹ nhàng.",
  ],
};

function escapeRegExp(str) {
  return String(str).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function collectBlockedLiterals(data) {
  const blocked = new Set();
  if (!data || typeof data !== "object") return [];

  const addCandidate = (raw, isGender = false) => {
    if (typeof raw !== "string") return;
    const val = raw.normalize("NFC").trim();
    if (!val) return;
    if (isGender) {
      const low = val.toLowerCase();
      if (low === "nữ" || low === "nu" || low === "female" || low === "f") {
        blocked.add("nữ");
        blocked.add("nu");
        if (low === "female") blocked.add("female");
      } else if (low === "nam" || low === "male" || low === "m") {
        blocked.add("nam");
        if (low === "male") blocked.add("male");
      }
      return;
    }
    if (val.length < 2) return;
    blocked.add(val);
    // Nếu là chuỗi ngày sinh ISO có giờ, chặn thêm phần ngày YYYY-MM-DD
    const datePart = /^(\d{4}-\d{2}-\d{2})/.exec(val);
    if (datePart) blocked.add(datePart[1]);
  };

  const scan = (obj, depth = 0) => {
    if (!obj || typeof obj !== "object" || depth > 2) return;
    for (const key of PII_KEYS) {
      if (key in obj) addCandidate(obj[key], key === "gender" || key === "gioi_tinh");
    }
    for (const nestedKey of ["profile", "input", "user", "meta", "request"]) {
      if (obj[nestedKey] && typeof obj[nestedKey] === "object") {
        scan(obj[nestedKey], depth + 1);
      }
    }
  };

  scan(data);
  return Array.from(blocked);
}

function buildLiteralPattern(literal) {
  const esc = escapeRegExp(literal);
  const left = /^[\p{L}\p{N}]/u.test(literal) ? "(?<![\\p{L}\\p{N}])" : "";
  const right = /[\p{L}\p{N}]$/u.test(literal) ? "(?![\\p{L}\\p{N}])" : "";
  const isShortCapWord = (
    literal.length <= 4
    && !/\s/.test(literal)
    && literal !== literal.toLowerCase()
    && !/^(?:nam|nữ|nu|male|female)$/iu.test(literal)
  );
  if (isShortCapWord) {
    const upper = literal.toUpperCase();
    const body = upper !== literal ? `(?:${esc}|${escapeRegExp(upper)})` : esc;
    return new RegExp(`${left}${body}${right}`, "gu");
  }
  return new RegExp(`${left}${esc}${right}`, "giu");
}

function normalizePunctuation(text) {
  let s = text
    .replace(/\s+/g, " ")
    .replace(/\(\s*[;,.:–—-]*\s*\)/g, "");
  for (let pass = 0; pass < 2; pass += 1) {
    s = s
      .replace(/\s+([,.;:!?])/g, "$1")
      .replace(/(?:[,;:]\s*){2,}/g, ", ")
      .replace(/([,;:])\s*([.;:!?])/g, "$2")
      .replace(/(?<![\p{L}\p{N}])(?:với|và|cho|tại|theo|của)(?![\p{L}\p{N}])\s*(?=[.,;!?]|$)/giu, "");
  }
  return s
    .replace(/\s+([,.;:!?])/g, "$1")
    .replace(/(?:[,;:]\s*){2,}/g, ", ")
    .replace(/([,;:])\s*([.;:!?])/g, "$2")
    .replace(/\(\s+/g, "(")
    .replace(/\s+\)/g, ")")
    .replace(/^[\s,;:.–—-]+/, "")
    .replace(/\s+/g, " ")
    .trim();
}

/**
 * Làm sạch chuỗi trước khi vẽ lên thẻ 2027 (chặn PII, `%`/`％`, thuật ngữ chuyên sâu và tên dịch giả hiện đại).
 */
export function sanitizeTongVanCardText(raw, blockedLiterals = []) {
  if (typeof raw !== "string") return "";
  let s = raw.slice(0, MAX_SANITIZE_INPUT_LEN).normalize("NFC").replace(/\s+/g, " ");

  // Chạy regex có cấu trúc trước để không cắt nửa timestamp ISO hay URL chứa birth=
  if (BIRTH_QUERY_PRESENT_RE.test(s)) {
    s = s.replace(BIRTH_URL_RE, " ").replace(BIRTH_QUERY_FALLBACK_RE, " ");
  }
  if (s.includes("@")) {
    s = s.replace(EMAIL_RE, " ");
  }
  s = s
    .replace(ISO_DATETIME_RE, " ")
    .replace(DMY_DATE_RE, " ")
    .replace(TIME_RE, " ")
    .replace(AGE_PAREN_RE, " ")
    .replace(AGE_TEXT_RE, " ")
    .replace(GENDER_PHRASE_RE, " ")
    .replace(/giới\s+tính/giu, " ");

  if (/\.pdf\b/i.test(s)) {
    s = s.replace(PDF_REF_RE, " ");
  }
  if (s.includes("%") || s.includes("\uFF05")) {
    s = s.replace(PERCENT_RE, " ");
  }

  s = s
    .replace(FORBIDDEN_TERM_RE, " ")
    .replace(NON_2027_YEAR_RE, " ");

  for (const literal of blockedLiterals) {
    if (!literal || literal.length < 2) continue;
    s = s.replace(buildLiteralPattern(literal), " ");
  }

  return normalizePunctuation(s);
}

function capFirst(text) {
  if (!text) return "";
  return text[0].toUpperCase() + text.slice(1);
}

function ensurePeriod(text) {
  if (!text) return "";
  return /[.!?…]$/.test(text) ? text : `${text}.`;
}

function containsBlockedLiteral(sentence, blockedLiterals) {
  for (const literal of blockedLiterals) {
    if (!literal || literal.length < 2) continue;
    if (buildLiteralPattern(literal).test(sentence)) return true;
  }
  return false;
}

function extractCleanSummarySentence(rawSummary, blockedLiterals, rhythmLower) {
  if (typeof rawSummary !== "string" || !rawSummary.trim()) return "";
  const sentences = rawSummary.slice(0, MAX_SANITIZE_INPUT_LEN).normalize("NFC").split(/(?<=[.!?])\s+/);
  for (const sen of sentences) {
    if (SENTENCE_DROP_RE.test(sen)) continue;
    if (
      BIRTH_QUERY_PRESENT_RE.test(sen)
      || (sen.includes("@") && EMAIL_TEST_RE.test(sen))
      || ISO_DATE_TEST_RE.test(sen)
      || DMY_DATE_TEST_RE.test(sen)
      || containsBlockedLiteral(sen, blockedLiterals)
    ) {
      continue;
    }
    const clean = ensurePeriod(capFirst(sanitizeTongVanCardText(sen, blockedLiterals)));
    if (!clean || clean.length < 10) continue;
    if (rhythmLower && clean.toLowerCase().includes(rhythmLower)) continue;
    return clean;
  }
  return "";
}

function extractSafeHexagram(maiHoa, blockedLiterals) {
  if (!maiHoa || typeof maiHoa !== "object") return "";
  const chanh = sanitizeTongVanCardText(maiHoa.chanh_quai, blockedLiterals).slice(0, 32);
  const bien = sanitizeTongVanCardText(maiHoa.bien_quai, blockedLiterals).slice(0, 32);
  if (!chanh) return "";
  if (bien && bien !== chanh) return `${chanh} → ${bien}`;
  return chanh;
}

function pickEverydayActions(batTu) {
  const code = String(batTu?.verdict || "").normalize("NFC").trim().toLowerCase();
  if (code && VERDICT_ACTIONS[code]) return [...VERDICT_ACTIONS[code]];
  const label = String(batTu?.verdict_label_vi || "").normalize("NFC").toLowerCase();
  if (label.includes("quá tải")) return [...VERDICT_ACTIONS["thử thách"]];
  if (label.includes("hỗn") || label.includes("chọn lọc")) return [...VERDICT_ACTIONS["hỗn tạp"]];
  if (label.includes("hỗ trợ nhẹ")) return [...VERDICT_ACTIONS["thuận nhẹ"]];
  if (label.includes("bồi đắp")) return [...VERDICT_ACTIONS["thuận"]];
  return [...VERDICT_ACTIONS.default];
}

/**
 * Dựng dữ liệu dòng chữ sạch, Zero-PII để vẽ lên thẻ ảnh Tết Đinh Mùi 2027.
 */
export function buildTongVan2027CardLines(data) {
  const src = data && typeof data === "object" ? data : {};
  const blocked = collectBlockedLiterals(src);
  const batTu = src.bat_tu && typeof src.bat_tu === "object" ? src.bat_tu : {};
  const maiHoa = src.mai_hoa_tet && typeof src.mai_hoa_tet === "object" ? src.mai_hoa_tet : {};
  const synthesis = src.synthesis && typeof src.synthesis === "object" ? src.synthesis : {};

  const rawVerdict = sanitizeTongVanCardText(batTu.verdict_label_vi, blocked);
  const cleanVerdict = ensurePeriod(capFirst(rawVerdict));
  const cleanSummary = extractCleanSummarySentence(
    synthesis.plain_summary_vi,
    blocked,
    rawVerdict.toLowerCase(),
  );

  const rhythm = cleanVerdict
    || cleanSummary
    || "Nhịp năm Đinh Mùi 2027 cân đối — chủ động quan sát và điều chỉnh từng bước.";

  const balanceClean = sanitizeTongVanCardText(batTu.thanh_troc_label_vi, blocked);
  let rhythmDetail = "";
  if (cleanVerdict && cleanSummary) {
    rhythmDetail = cleanSummary;
  } else if (balanceClean) {
    rhythmDetail = `Trạng thái chung: ${ensurePeriod(balanceClean)}`;
  }

  const hexagram = extractSafeHexagram(maiHoa, blocked);
  const actions = pickEverydayActions(batTu)
    .slice(0, 2)
    .map((item) => ensurePeriod(sanitizeTongVanCardText(item, blocked)))
    .filter(Boolean);

  const lines = [
    CARD_EYEBROW,
    CARD_TITLE,
    CARD_SUBTITLE,
    "NHỊP NĂM",
    rhythm,
    rhythmDetail,
    hexagram ? "QUẺ TẾT KHAI XUÂN" : "",
    hexagram,
    "GỢI Ý HÀNH ĐỘNG",
    ...actions,
    CARD_FOOTER,
    CARD_PRIVACY_NOTE,
  ].filter(Boolean);

  return {
    eyebrow: CARD_EYEBROW,
    title: CARD_TITLE,
    subtitle: CARD_SUBTITLE,
    rhythmLabel: "NHỊP NĂM",
    rhythm,
    rhythmDetail,
    hexagramLabel: hexagram ? "QUẺ TẾT KHAI XUÂN" : "",
    hexagram,
    actionsLabel: "GỢI Ý HÀNH ĐỘNG",
    actions,
    footer: CARD_FOOTER,
    privacyNote: CARD_PRIVACY_NOTE,
    lines,
  };
}

function measureWidth(ctx, text) {
  if (typeof ctx?.measureText === "function") return ctx.measureText(text).width;
  return text.length * 12;
}

function splitLongToken(ctx, token, maxWidth) {
  const parts = [];
  let buf = "";
  for (const ch of token) {
    const next = buf + ch;
    if (measureWidth(ctx, next) <= maxWidth || !buf) {
      buf = next;
    } else {
      parts.push(buf);
      buf = ch;
    }
  }
  if (buf) parts.push(buf);
  return parts;
}

function clipWithEllipsis(ctx, text, maxWidth) {
  if (measureWidth(ctx, text) <= maxWidth) return text;
  if (measureWidth(ctx, "…") > maxWidth) return "…";
  let lo = 0;
  let hi = text.length;
  let best = "";
  while (lo <= hi) {
    const mid = (lo + hi) >> 1;
    const candidate = `${text.slice(0, mid).trimEnd()}…`;
    if (measureWidth(ctx, candidate) <= maxWidth) {
      best = candidate;
      lo = mid + 1;
    } else {
      hi = mid - 1;
    }
  }
  return best || "…";
}

/** Ngắt dòng an toàn theo chiều rộng điểm ảnh ở 1080px, không tràn biên. */
export function wrapCardLines(ctx, text, maxWidth, maxLines = 3) {
  if (maxLines <= 0 || maxWidth <= 0) return [];
  const clean = typeof text === "string" ? text.replace(/\s+/g, " ").trim() : "";
  if (!clean) return [];
  if (maxLines === 1) {
    return [clipWithEllipsis(ctx, clean, maxWidth)];
  }
  const rawWords = clean.split(" ");
  const words = [];
  for (const w of rawWords) {
    if (measureWidth(ctx, w) > maxWidth) {
      words.push(...splitLongToken(ctx, w, maxWidth));
    } else {
      words.push(w);
    }
  }

  const lines = [];
  let current = "";
  let truncated = false;

  for (let i = 0; i < words.length; i += 1) {
    const candidate = current ? `${current} ${words[i]}` : words[i];
    if (measureWidth(ctx, candidate) <= maxWidth || !current) {
      current = candidate;
    } else {
      lines.push(current);
      current = words[i];
      if (lines.length === maxLines - 1) {
        const rest = [current, ...words.slice(i + 1)].join(" ");
        lines.push(clipWithEllipsis(ctx, rest, maxWidth));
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

function drawCornerBrackets(ctx, x, y, w, h, len, color) {
  ctx.strokeStyle = color;
  ctx.lineWidth = 3;
  // Trên trái
  ctx.beginPath();
  ctx.moveTo(x, y + len);
  ctx.lineTo(x, y);
  ctx.lineTo(x + len, y);
  ctx.stroke();
  // Trên phải
  ctx.beginPath();
  ctx.moveTo(x + w - len, y);
  ctx.lineTo(x + w, y);
  ctx.lineTo(x + w, y + len);
  ctx.stroke();
  // Dưới trái
  ctx.beginPath();
  ctx.moveTo(x, y + h - len);
  ctx.lineTo(x, y + h);
  ctx.lineTo(x + len, y + h);
  ctx.stroke();
  // Dưới phải
  ctx.beginPath();
  ctx.moveTo(x + w - len, y + h);
  ctx.lineTo(x + w, y + h);
  ctx.lineTo(x + w, y + h - len);
  ctx.stroke();
}

function drawDividerWithDiamond(ctx, x, y, w, color) {
  const mid = x + w / 2;
  ctx.strokeStyle = color;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(x, y);
  ctx.lineTo(mid - 18, y);
  ctx.moveTo(mid + 18, y);
  ctx.lineTo(x + w, y);
  ctx.stroke();

  ctx.fillStyle = color;
  ctx.beginPath();
  ctx.moveTo(mid, y - 7);
  ctx.lineTo(mid + 7, y);
  ctx.lineTo(mid, y + 7);
  ctx.lineTo(mid - 7, y);
  ctx.closePath();
  ctx.fill();
}

function drawTextLines(ctx, lines, x, startY, lineHeight) {
  let y = startY;
  for (const line of lines) {
    ctx.fillText(line, x, y);
    y += lineHeight;
  }
  return y;
}

/**
 * Vẽ thẻ ảnh Tổng Vận Đinh Mùi 2027 (1080×1350) lên Canvas 2D theo thẩm mỹ giấy dó.
 */
export function renderTongVan2027CardPng(data, options = {}) {
  const card = buildTongVan2027CardLines(data);
  const canvas = options.canvas || (typeof document !== "undefined" ? document.createElement("canvas") : null);
  const ctx = options.ctx || canvas?.getContext?.("2d") || null;

  if (!canvas || !ctx) {
    return { ok: false, width: 0, height: 0, canvas: null, card };
  }

  canvas.width = CARD_WIDTH;
  canvas.height = CARD_HEIGHT;

  // Nền giấy dó ấm & vân giấy ngang mảnh
  ctx.fillStyle = CARD_PALETTE.paper;
  ctx.fillRect(0, 0, CARD_WIDTH, CARD_HEIGHT);

  ctx.strokeStyle = "rgba(176, 141, 87, 0.08)";
  ctx.lineWidth = 1;
  for (let ly = 24; ly < CARD_HEIGHT; ly += 28) {
    ctx.beginPath();
    ctx.moveTo(0, ly);
    ctx.lineTo(CARD_WIDTH, ly);
    ctx.stroke();
  }

  // Khung kép vàng kim trầm & góc son ấn
  ctx.strokeStyle = CARD_PALETTE.gold;
  ctx.lineWidth = 3;
  ctx.strokeRect(42, 42, CARD_WIDTH - 84, CARD_HEIGHT - 84);

  ctx.strokeStyle = "rgba(176, 141, 87, 0.58)";
  ctx.lineWidth = 1.5;
  ctx.strokeRect(56, 56, CARD_WIDTH - 112, CARD_HEIGHT - 112);

  drawCornerBrackets(ctx, 34, 34, CARD_WIDTH - 68, CARD_HEIGHT - 68, 30, CARD_PALETTE.seal);

  const left = 104;
  const innerW = CARD_WIDTH - 208;
  ctx.textBaseline = "top";
  if ("textAlign" in ctx) ctx.textAlign = "left";

  // Con dấu son ấn góc phải trên
  const sealSize = 96;
  const sealX = CARD_WIDTH - left - sealSize;
  const sealY = 104;
  drawRoundedRect(ctx, sealX, sealY, sealSize, sealSize, 10);
  ctx.fillStyle = CARD_PALETTE.seal;
  ctx.fill();
  ctx.strokeStyle = CARD_PALETTE.paper;
  ctx.lineWidth = 2;
  ctx.strokeRect(sealX + 7, sealY + 7, sealSize - 14, sealSize - 14);

  ctx.fillStyle = CARD_PALETTE.paper;
  ctx.font = `700 22px ${SERIF_FONT}`;
  if ("textAlign" in ctx) ctx.textAlign = "center";
  ctx.fillText("ĐINH", sealX + sealSize / 2, sealY + 20);
  ctx.fillText("MÙI", sealX + sealSize / 2, sealY + 50);
  if ("textAlign" in ctx) ctx.textAlign = "left";

  // Phần đầu ấn phẩm
  ctx.fillStyle = CARD_PALETTE.seal;
  ctx.font = `700 22px ${SANS_FONT}`;
  ctx.fillText(card.eyebrow, left, 108);

  ctx.fillStyle = CARD_PALETTE.ink;
  ctx.font = `700 50px ${SERIF_FONT}`;
  const titleLines = wrapCardLines(ctx, card.title, innerW - sealSize - 28, 2);
  let y = drawTextLines(ctx, titleLines, left, 150, 62);

  ctx.fillStyle = CARD_PALETTE.inkSoft;
  ctx.font = `500 24px ${SANS_FONT}`;
  ctx.fillText(card.subtitle, left, Math.max(y + 10, 226));

  y = Math.max(y + 66, 286);
  drawDividerWithDiamond(ctx, left, y, innerW, CARD_PALETTE.gold);

  // Khối 1: Nhịp năm
  y += 44;
  ctx.fillStyle = CARD_PALETTE.seal;
  ctx.font = `700 21px ${SANS_FONT}`;
  ctx.fillText(card.rhythmLabel, left, y);
  y += 40;

  ctx.fillStyle = CARD_PALETTE.ink;
  ctx.font = `700 34px ${SERIF_FONT}`;
  const rhythmLines = wrapCardLines(ctx, card.rhythm, innerW, 3);
  y = drawTextLines(ctx, rhythmLines, left, y, 46);

  if (card.rhythmDetail) {
    y += 16;
    ctx.fillStyle = CARD_PALETTE.inkSoft;
    ctx.font = `400 25px ${SANS_FONT}`;
    const detailLines = wrapCardLines(ctx, card.rhythmDetail, innerW, 3);
    y = drawTextLines(ctx, detailLines, left, y, 36);
  }

  // Khối 2: Quẻ Tết khai xuân (nếu có tên quẻ gọn)
  if (card.hexagram) {
    y = Math.max(y + 34, 620);
    const boxH = 156;
    drawRoundedRect(ctx, left, y, innerW, boxH, 12);
    ctx.fillStyle = CARD_PALETTE.paperBand;
    ctx.fill();
    ctx.strokeStyle = CARD_PALETTE.gold;
    ctx.lineWidth = 1.5;
    ctx.stroke();

    ctx.fillStyle = CARD_PALETTE.seal;
    ctx.fillRect(left, y + 18, 6, boxH - 36);

    ctx.fillStyle = CARD_PALETTE.seal;
    ctx.font = `700 20px ${SANS_FONT}`;
    ctx.fillText(card.hexagramLabel, left + 34, y + 24);

    ctx.fillStyle = CARD_PALETTE.ink;
    ctx.font = `700 42px ${SERIF_FONT}`;
    const hexLines = wrapCardLines(ctx, card.hexagram, innerW - 68, 1);
    drawTextLines(ctx, hexLines, left + 34, y + 60, 50);

    ctx.fillStyle = CARD_PALETTE.inkSoft;
    ctx.font = `400 21px ${SANS_FONT}`;
    ctx.fillText("Hình ảnh tham chiếu nhịp đầu xuân", left + 34, y + 114);
    y += boxH;
  }

  // Khối 3: 1–2 gợi ý hành động đời thường
  y = Math.max(y + 38, 820);
  ctx.fillStyle = CARD_PALETTE.seal;
  ctx.font = `700 21px ${SANS_FONT}`;
  ctx.fillText(card.actionsLabel, left, y);
  y += 38;

  for (let i = 0; i < card.actions.length; i += 1) {
    const num = String(i + 1).padStart(2, "0");
    drawRoundedRect(ctx, left, y + 2, 48, 36, 6);
    ctx.fillStyle = CARD_PALETTE.seal;
    ctx.fill();

    ctx.fillStyle = CARD_PALETTE.paper;
    ctx.font = `700 19px ${SANS_FONT}`;
    if ("textAlign" in ctx) ctx.textAlign = "center";
    ctx.fillText(num, left + 24, y + 9);
    if ("textAlign" in ctx) ctx.textAlign = "left";

    ctx.fillStyle = CARD_PALETTE.ink;
    ctx.font = `500 26px ${SANS_FONT}`;
    const actionLines = wrapCardLines(ctx, card.actions[i], innerW - 68, 2);
    const nextY = drawTextLines(ctx, actionLines, left + 68, y, 36);
    y = Math.max(nextY + 24, y + 76);
  }

  // Chân trang
  const footerRuleY = CARD_HEIGHT - 178;
  ctx.strokeStyle = CARD_PALETTE.gold;
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(left, footerRuleY);
  ctx.lineTo(left + innerW, footerRuleY);
  ctx.stroke();

  if ("textAlign" in ctx) ctx.textAlign = "center";
  ctx.fillStyle = CARD_PALETTE.inkSoft;
  ctx.font = `600 22px ${SANS_FONT}`;
  const footerLines = wrapCardLines(ctx, card.footer, innerW, 2);
  const footerEndY = drawTextLines(ctx, footerLines, CARD_WIDTH / 2, footerRuleY + 26, 29);

  ctx.fillStyle = CARD_PALETTE.inkFaint;
  ctx.font = `400 18px ${SANS_FONT}`;
  ctx.fillText(card.privacyNote, CARD_WIDTH / 2, Math.max(footerRuleY + 68, footerEndY + 8));
  if ("textAlign" in ctx) ctx.textAlign = "left";

  return { ok: true, width: CARD_WIDTH, height: CARD_HEIGHT, canvas, card };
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

/**
 * Xuất thẻ ảnh Tổng Vận Đinh Mùi 2027 (PNG 1080×1350):
 * Ưu tiên `navigator.share` khi trình duyệt cho phép chia sẻ tệp PNG, nếu không sẽ tải xuống trực tiếp.
 */
export async function downloadTongVan2027CardPng(
  data,
  filename = DEFAULT_PNG_FILENAME,
  options = {},
) {
  const doc = options.documentObj || (typeof document !== "undefined" ? document : null);
  const nav = options.navigatorObj || (typeof navigator !== "undefined" ? navigator : null);
  const urlApi = options.urlObj || (typeof URL !== "undefined" ? URL : null);

  if (!doc || !data) {
    return { ok: false, method: "unsupported", filename };
  }

  const safeFilename = String(filename || DEFAULT_PNG_FILENAME)
    .replace(/[^a-zA-Z0-9._-]/g, "-")
    .replace(/-+/g, "-") || DEFAULT_PNG_FILENAME;

  const canvas = doc.createElement("canvas");
  let blob = null;
  try {
    const rendered = renderTongVan2027CardPng(data, { canvas, ctx: options.ctx });
    if (!rendered.ok) {
      return { ok: false, method: "unsupported", filename: safeFilename };
    }
    blob = await canvasToPngBlob(canvas);
  } finally {
    try {
      canvas.width = 0;
      canvas.height = 0;
    } catch {
      // Bỏ qua nếu môi trường không hỗ trợ thu hồi kích thước canvas
    }
  }

  if (!blob) {
    return { ok: false, method: "unsupported", filename: safeFilename };
  }

  const allowShare = options.preferShare !== false;
  if (allowShare && nav && typeof nav.share === "function" && typeof File === "function") {
    try {
      const file = new File([blob], safeFilename, { type: "image/png" });
      const canShare = typeof nav.canShare === "function" ? nav.canShare({ files: [file] }) : false;
      if (canShare) {
        await nav.share({
          title: "Tổng Vận Đinh Mùi 2027",
          text: CARD_FOOTER,
          files: [file],
        });
        return { ok: true, method: "share", filename: safeFilename };
      }
    } catch (err) {
      if (err?.name === "AbortError") {
        return { ok: false, method: "cancelled", filename: safeFilename };
      }
      // Rơi xuống tải PNG trực tiếp nếu chia sẻ bị trình duyệt từ chối
    }
  }

  if (!urlApi || typeof urlApi.createObjectURL !== "function") {
    return { ok: false, method: "unsupported", filename: safeFilename };
  }

  const objectUrl = urlApi.createObjectURL(blob);
  const a = doc.createElement("a");
  try {
    a.href = objectUrl;
    a.download = safeFilename;
    doc.body?.appendChild?.(a);
    a.click();
    setTimeout(() => urlApi.revokeObjectURL?.(objectUrl), 1000);
    return { ok: true, method: "download", filename: safeFilename };
  } catch {
    urlApi.revokeObjectURL?.(objectUrl);
    return { ok: false, method: "unsupported", filename: safeFilename };
  } finally {
    a.remove?.();
  }
}
