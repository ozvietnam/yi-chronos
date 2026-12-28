/**
 * Chia sách Markdown theo ranh giới Chương / Tiết / Tiêu đề thật thay cho cắt mù 20.000 ký tự
 * (khắc phục điểm nghẽn #7 từ PR #149 — không chặt đứt câu hoặc bảng biểu giữa chừng).
 */
const MAX_SECTION_CHARS = 24000;
const HEADING_RE = /^(?:#{1,2}\s+.+|(?:Chương|Quyển|Phần|Tiết|Mục|Hồi)\s+(?:\d+|[IVXLCDM]+)\b.*|(?:CHƯƠNG|QUYỂN|PHẦN)\s+.+)$/;

function cleanHeading(line) {
  return String(line || "")
    .replace(/^#{1,3}\s+/, "")
    .replace(/\*\*/g, "")
    .trim()
    .slice(0, 72);
}

/** Tách đoạn quá dài ở ranh giới đoạn văn (`\n\n`) hoặc dòng đơn (`\n`), không cắt giữa câu. */
function splitOversizedSection(title, content, maxChars = MAX_SECTION_CHARS) {
  if (content.length <= maxChars) return [{ title, content }];
  const blocks = content.split(/\n{2,}/);
  const parts = [];
  let buf = "";

  const flush = () => {
    const t = buf.trim();
    if (t) parts.push(t);
    buf = "";
  };

  for (const block of blocks) {
    const sep = buf ? "\n\n" : "";
    if (buf.length + sep.length + block.length <= maxChars) {
      buf += sep + block;
      continue;
    }
    flush();
    if (block.length <= maxChars) {
      buf = block;
      continue;
    }
    // Đoạn đơn lẻ vẫn dài hơn trần -> tách theo dòng đơn để giữ trọn câu/hàng bảng
    for (const line of block.split("\n")) {
      const lsep = buf ? "\n" : "";
      if (buf && buf.length + lsep.length + line.length > maxChars) {
        flush();
      }
      buf += (buf ? "\n" : "") + line;
    }
  }
  flush();

  if (parts.length <= 1) return [{ title, content }];
  return parts.map((p, idx) => ({
    title: `${title} (${idx + 1}/${parts.length})`,
    content: p,
  }));
}

/**
 * Chia `contentMd` thành mảng các mục `{ title, content }` theo Chương/Tiết thật.
 * @param {string} contentMd
 * @param {number} [maxChars=24000]
 * @returns {Array<{ title: string, content: string }>}
 */
export function chiaChuongSach(contentMd, maxChars = MAX_SECTION_CHARS) {
  const text = String(contentMd || "");
  if (!text.trim()) return [{ title: "Nội dung", content: "" }];

  const lines = text.split("\n");
  const rawSections = [];
  let curTitle = "Mở đầu";
  let curLines = [];

  for (const line of lines) {
    const trimmed = line.trim();
    if (trimmed && HEADING_RE.test(trimmed)) {
      const prevBody = curLines.join("\n").trim();
      if (prevBody) rawSections.push({ title: curTitle, content: prevBody });
      curTitle = cleanHeading(trimmed) || "Mục tiếp";
      curLines = [line];
    } else {
      curLines.push(line);
    }
  }
  const tailBody = curLines.join("\n").trim();
  if (tailBody) rawSections.push({ title: curTitle, content: tailBody });

  if (!rawSections.length) return [{ title: "Nội dung", content: text }];

  const result = [];
  for (const sec of rawSections) {
    // Gộp tiêu đề rỗng (chỉ 1 dòng heading) với phần tiếp nếu ngắn? Đã có heading + body trong curLines.
    for (const piece of splitOversizedSection(sec.title, sec.content, maxChars)) {
      result.push(piece);
    }
  }
  return result.length ? result : [{ title: "Nội dung", content: text }];
}
