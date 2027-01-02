<script setup>
/**
 * WikiChuyenKhao12Phai — Màn đọc "Viện Nghiên Cứu Cổ Học 12 Tầng × Vòng 12 Góc" (0-LLM, công khai).
 *
 * Quy chuẩn an toàn giao diện:
 * - Thuần Việt, bảng màu Sơn Mài / Giấy Dó qua biến CSS chuẩn (`--read-*`).
 * - KHÔNG `v-html` (sơ đồ lực dựng trực tiếp bằng thẻ `<svg>` của Vue).
 * - KHÔNG `transition: all`, KHÔNG sắc tím AI, KHÔNG `backdrop-filter` trên khung bọc.
 */
import { computed, onMounted, ref } from "vue";
import WikiDebateGraph from "./WikiDebateGraph.vue";
import WikiLexiconSearch from "./WikiLexiconSearch.vue";
import WikiThuyetVanKinhTruyen from "./WikiThuyetVanKinhTruyen.vue";
import Adr0002PolyphonicCard from "./Adr0002PolyphonicCard.vue";
import { openBookSource, parseUrnLabel, replaceUrnsInText } from "../../utils/urnLabel.js";

const props = defineProps({
  showWorkPackages: { type: Boolean, default: false },
});

const CLAIM_LABEL = {
  QUESTION: "Câu hỏi gốc",
  CLAIM: "Luận điểm",
  EVIDENCE: "Bằng chứng sách",
  COUNTER: "Phản biện",
  REVERSAL_BOUNDARY: "Biên đảo chiều",
};

const TIER_LABEL = {
  TIER_1_12STRATA: "Bậc 1 · Đã đi đủ 12 tầng",
  TIER_2_LEGACY_PINNED: "Bậc 2 · Giữ câu sách cũ đã ghim",
  TIER_3_SILENCE: "Bậc 3 · Im lặng trung thực",
};

const ROLE_LABEL = {
  DONG_DANG: "Đồng dạng",
  SINH_TA: "Sinh trợ",
  KHAC_TA: "Khắc chế",
  TA_SINH: "Sinh xuất",
  TA_KHAC: "Tiết khắc",
};

const LICENSE_LABEL = {
  "PUBLIC-DOMAIN": "Tư liệu công cộng",
};

const SAMPLE_SPACE_LABEL = {
  SP_BAT_TU_STRATIFIED_720: "720 lá số mẫu phân tầng",
};

const QUOTE_TRANSLATION_VI = {
  "夫運者，人生之傳舍。": "Vận hạn giống như trạm dừng chân trên hành trình đời người.",
};

const CLASSICAL_TITLE_VI = {
  "三命通會・人生傳舍": "Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)",
};

const INTERNAL_TOKEN_RE = /(?:urn:yi:[a-z0-9_.:/\-]+|\b(?:SP_[A-Z0-9_]+|ADR-\d+|rule-[a-z0-9-]+|W\d{2}|PUBLIC-DOMAIN|_CAP_[A-Z0-9_]+)\b|(?<![a-z0-9_-])[a-z0-9_-]+\.(?:py|md)\b)/i;

function formatSampleSpace(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (SAMPLE_SPACE_LABEL[s]) return SAMPLE_SPACE_LABEL[s];
  return s.replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng");
}

function formatSourceUrn(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (s.includes("tam-menh-thong-hoi:p2:11365-11375")) {
    return "Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)";
  }
  if (/tam-menh-thong-hoi/i.test(s)) return "Tam Mệnh Thông Hội (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:tang-san-boc-dich/i.test(s)) return "Tăng San Bốc Dịch (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:ditiansui/i.test(s)) return "Trích Thiên Tủy (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:yuanhai/i.test(s)) return "Uyên Hải Tử Bình (cổ thư phạm vi công cộng)";
  if (/urn:yi:[a-z0-9_.:/\-]+/i.test(s)) {
    const parsed = parseUrnLabel(s);
    if (parsed.bookSlug && parsed.title) {
      return `${parsed.title} (cổ thư phạm vi công cộng)`;
    }
    return "Cổ thư phạm vi công cộng";
  }
  return s;
}

function formatClassicalSourceLabel(titleZh, urn) {
  const t = String(titleZh || "").trim();
  const u = String(urn || "").trim();
  if (CLASSICAL_TITLE_VI[t]) return CLASSICAL_TITLE_VI[t];
  if (u.includes("tam-menh-thong-hoi:p2:11365-11375")) {
    return "Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)";
  }
  if (t) return formatReaderText(t);
  return formatSourceUrn(u);
}

function quoteTranslationVi(quote) {
  const q = String(quote || "").trim();
  return QUOTE_TRANSLATION_VI[q] || "";
}

function sanitizeAdrContext(ctx) {
  if (!ctx || typeof ctx !== "object") return null;
  if (props.showWorkPackages) return ctx;
  const nextBase = ctx.base_rate && typeof ctx.base_rate === "object"
    ? {
        ...ctx.base_rate,
        sample_space_id: ctx.base_rate.sample_space_id
          ? formatSampleSpace(ctx.base_rate.sample_space_id)
          : ctx.base_rate.sample_space_id,
        guidance_vi: ctx.base_rate.guidance_vi
          ? formatReaderText(ctx.base_rate.guidance_vi)
          : ctx.base_rate.guidance_vi,
      }
    : ctx.base_rate;
  const nextVoices = Array.isArray(ctx.da_thanh_truong_phai)
    ? ctx.da_thanh_truong_phai.map((v) => {
        if (!v || typeof v !== "object") return v;
        const translated = quoteTranslationVi(v.source_quote_zh);
        const rawStmt = formatReaderText(v.statement_vi || "");
        const stmt = translated && !rawStmt.includes(translated)
          ? (rawStmt ? `${rawStmt} (Nghĩa: ${translated})` : translated)
          : rawStmt;
        return {
          ...v,
          statement_vi: stmt,
          source_urn: v.source_urn ? formatSourceUrn(v.source_urn) : v.source_urn,
        };
      })
    : ctx.da_thanh_truong_phai;
  return {
    ...ctx,
    base_rate: nextBase,
    da_thanh_truong_phai: nextVoices,
    author_respect_note_vi: ctx.author_respect_note_vi
      ? formatReaderText(ctx.author_respect_note_vi)
      : ctx.author_respect_note_vi,
  };
}

function formatRole(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (ROLE_LABEL[s]) return ROLE_LABEL[s];
  if (/^ADR-\d+$/i.test(s)) return "Nguyên tắc tham chiếu";
  return formatReaderText(s);
}

function formatLicense(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  return LICENSE_LABEL[s] || s;
}

function cleanClauseTokens(text) {
  return text
    .replace(/ {2,}/g, " ")
    .replace(/\bSP_BAT_TU_STRATIFIED_720\b/g, "720 lá số mẫu phân tầng")
    .replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng")
    .replace(/三命通會・人生傳舍/g, "Tam Mệnh Thông Hội — chương Luận Vận")
    .replace(/夫運者，人生之傳舍。/g, "Vận hạn giống như trạm dừng chân trên hành trình đời người.")
    .replace(/\bPUBLIC-DOMAIN\b/gi, "tư liệu công cộng")
    .replace(/ ?& ?Khung ADR-\d+/gi, "")
    .replace(/ ?& ?ADR-\d+\b/gi, "")
    .replace(/ theo ADR-\d+/gi, "")
    .replace(/ADR-\d+:? ?/gi, "")
    .replace(/bổ sung cho `?rule-[a-z0-9-]+`? mà/gi, (m) => (m[0] === "B" ? "Bổ sung mà" : "bổ sung mà"))
    .replace(/`?rule-[a-z0-9-]+`?/gi, "")
    .replace(/gói W\d{2}\b/gi, "")
    .replace(/trong W\d{2}\.\.W\d{2}/gi, "trong kho tư liệu")
    .replace(/\bW\d{2}\.\.W\d{2}\b/gi, "kho tư liệu")
    .replace(/\bW\d{2}\b/gi, "")
    .replace(/(?:urn:yi:repo:|(?<![/a-z0-9_.-]))(?:engine|data|docs|scripts)\/[a-z0-9_/.-]+(?::L\d+(?:-L\d+)?)?/gi, "")
    .replace(/urn:yi:repo:[a-z0-9_/.-]*(?::L\d+(?:-L\d+)?)?/gi, "")
    .replace(/urn:yi:[a-z0-9_.:/\-]+/gi, (tok) => parseUrnsFallback(tok))
    .replace(/(?<![a-z0-9_-])[a-z0-9_-]+\.(?:py|md)(?::L\d+(?:-L\d+)?)?\b/gi, "")
    .replace(/\b_CAP_[A-Z0-9_]+\b/g, "ngưỡng cấu hình")
    .replace(/\btrả None\b/g, "để trống")
    .replace(/ {2,}/g, " ")
    .replace(/ ([:;,.])/g, "$1")
    .replace(/\( /g, "(")
    .trim();
}

function parseUrnsFallback(tok) {
  return replaceUrnsInText(tok);
}

function detailBookMeta(d) {
  if (d?.book_title_vi) return { title: d.book_title_vi, bookSlug: d.book_slug || null };
  if (d?.cts_urn) return parseUrnLabel(d.cts_urn);
  return { title: "", bookSlug: null };
}

function formatReaderText(raw) {
  const s = String(raw || "").trim();
  if (!s || props.showWorkPackages) return s;

  // Quét tuyến tính O(n) — không dùng lượng từ \s* chồng lấn (tránh ReDoS) và KHÔNG đụng dấu `..`
  let out = s
    .replace(/\bSP_BAT_TU_STRATIFIED_720\b/g, "720 lá số mẫu phân tầng")
    .replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng")
    .replace(/三命通會・人生傳舍/g, "Tam Mệnh Thông Hội — chương Luận Vận")
    .replace(/夫運者，人生之傳舍。/g, "Vận hạn giống như trạm dừng chân trên hành trình đời người.")
    .replace(/^W\d{2} · rule-[a-z0-9-]+ · /i, "");
  out = out.replace(/\([^()]*\)/g, (group) => {
    const inner = group.slice(1, -1);
    if (!INTERNAL_TOKEN_RE.test(inner)) return group;
    const kept = [];
    for (const part of inner.split(";")) {
      const p = part.trim();
      if (!p) continue;
      if (/chẩn đoán|y khoa|sức khỏe|xác suất|kinh nghiệm|quan sát|tôn trọng tác giả/i.test(p)) {
        const cleaned = cleanClauseTokens(p).replace(/^[,;:\s]+|[,;:\s]+$/g, "");
        if (cleaned) kept.push(cleaned);
      } else if (/kế thừa nguyên văn/i.test(p)) {
        kept.push("kinh nghiệm cổ nhân mang tính xác suất, tham chiếu đa chiều");
      } else if (!INTERNAL_TOKEN_RE.test(p)) {
        kept.push(p);
      }
    }
    if (!kept.length) return "";
    return `(${kept.join("; ")})`;
  });
  out = cleanClauseTokens(out)
    .replace(/\(\s*\)/g, "")
    .replace(/ {2,}/g, " ")
    .replace(/ ([:;,.])/g, "$1")
    .replace(/\(\s+/g, "(")
    .replace(/\s+\)/g, ")")
    .trim();
  return out || s;
}

function wrapLines(text, maxChars = 15, maxLines = 2) {
  const words = String(text || "").trim().split(/\s+/).filter(Boolean);
  if (!words.length) return [];
  const lines = [];
  let current = "";
  let truncated = false;
  for (const w of words) {
    const candidate = current ? `${current} ${w}` : w;
    if (candidate.length <= maxChars || !current) {
      current = candidate;
    } else if (lines.length + 1 < maxLines) {
      lines.push(current);
      current = w;
    } else {
      truncated = true;
      break;
    }
  }
  if (current) lines.push(current);
  if (truncated && lines.length) {
    const last = lines[lines.length - 1];
    lines[lines.length - 1] = last.endsWith("…") ? last : `${last}…`;
  }
  return lines;
}

const loading = ref(false);
const error = ref("");
const overview = ref(null);
const activeMode = ref("monographs");
const lexiconTotal = ref(null);
const selectedAxis = ref("ALL");
const selectedSchool = ref("ALL");
const selectedSlug = ref("");
const detail = ref(null);
const loadingDetail = ref(false);
const activeScenarioId = ref("");
const simResult = ref(null);
const simLoading = ref(false);
const exportingPdf = ref(false);
const pdfError = ref("");
const pdfSuccess = ref("");
let detailReqSeq = 0;
let simReqSeq = 0;
let pdfReqSeq = 0;

const axes = computed(() => overview.value?.axes || []);
const allSchools = computed(() => axes.value.flatMap((a) => (a.schools || []).map((s) => ({ ...s, axis_id: a.axis_id }))));
const allMonographs = computed(() => overview.value?.monographs || []);
const workPackages = computed(() => overview.value?.work_packages || []);
const metrics = computed(() => overview.value?.metrics || null);
const readerAdrContext = computed(() => sanitizeAdrContext(detail.value?.adr0002_context));
const lexiconTabLabel = computed(() => `Tra cứu từ điển (${lexiconTotal.value !== null ? lexiconTotal.value : 560} mục)`);

const visibleSchools = computed(() => {
  if (selectedAxis.value === "ALL") {
    return axes.value.flatMap((a) => a.schools.map((s) => ({ ...s, axis_id: a.axis_id })));
  }
  const ax = axes.value.find((a) => a.axis_id === selectedAxis.value);
  return (ax?.schools || []).map((s) => ({ ...s, axis_id: ax.axis_id }));
});

const filteredMonographs = computed(() => {
  return allMonographs.value.filter((m) => {
    if (selectedAxis.value !== "ALL" && m.axis_id !== selectedAxis.value) return false;
    if (selectedSchool.value !== "ALL" && m.school !== selectedSchool.value) return false;
    return true;
  });
});

const schemaNodes = computed(() => {
  const raw = detail.value?.image_schema?.nodes || [];
  const list = raw.slice(0, 6);
  const n = list.length || 1;
  const gap = 600 / n;
  const pillW = Math.min(132, Math.max(92, Math.floor(gap - 14)));
  const isWave = detail.value?.image_schema?.schema_type === "PHASE_WAVE_12";
  return list.map((node, i) => {
    const cleanLabel = formatReaderText(node.label_vi);
    const labelLines = wrapLines(cleanLabel, n >= 5 ? 12 : 16, 2);
    const pillH = labelLines.length > 1 ? 58 : 44;
    const roleText = formatRole(node.role);
    const roleLines = wrapLines(roleText, n >= 5 ? 14 : 18, 2);
    return {
      index: i,
      cx: Math.round(40 + gap * i + gap / 2),
      cy: isWave ? Math.round(132 - 24 * Math.sin((i / Math.max(n - 1, 1)) * Math.PI)) : 128,
      w: pillW,
      h: pillH,
      label: cleanLabel,
      labelLines,
      role: roleText,
      roleLines,
    };
  });
});

const schemaEdges = computed(() => {
  const nodes = schemaNodes.value;
  const raw = detail.value?.image_schema?.vectors || [];
  if (raw.length) {
    return raw
      .filter((v) => nodes[v.from] && nodes[v.to])
      .map((v, i) => {
        const a = nodes[v.from];
        const b = nodes[v.to];
        return {
          key: i,
          x1: a.cx,
          y1: a.cy,
          x2: b.cx,
          y2: b.cy,
          mx: Math.round((a.cx + b.cx) / 2),
          my: Math.round(Math.min(a.cy, b.cy) - Math.max(a.h, b.h) / 2 - 14),
          label: String(v.label_vi || "").trim(),
        };
      });
  }
  return nodes.slice(0, -1).map((a, i) => ({
    key: i,
    x1: a.cx,
    y1: a.cy,
    x2: nodes[i + 1].cx,
    y2: nodes[i + 1].cy,
    mx: Math.round((a.cx + nodes[i + 1].cx) / 2),
    my: Math.min(a.cy, nodes[i + 1].cy) - 36,
    label: "",
  }));
});

const projectionRows = computed(() => {
  const map = detail.value?.cross_school_projections || {};
  return Object.entries(map).map(([schoolId, info]) => ({
    schoolId,
    label_vi: info.label_vi,
    axis_id: info.axis_id,
    term: info.term,
  }));
});

function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

async function loadOverview() {
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/wiki-12-tang/overview");
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const data = asPlainObj(raw);
    if (!data) throw new Error("Dữ liệu tổng quan chuyên khảo không hợp lệ.");
    const monographs = Array.isArray(data.monographs) ? data.monographs : [];
    overview.value = { ...data, monographs };
    const first = monographs[0];
    if (first?.slug) await openMonograph(first.slug);
  } catch (e) {
    error.value = `Chưa tải được chuyên khảo 12 phái: ${e?.message || e}`;
  } finally {
    loading.value = false;
  }
}

async function openMonograph(slug) {
  const seq = ++detailReqSeq;
  pdfReqSeq += 1;
  simReqSeq += 1;
  selectedSlug.value = slug;
  loadingDetail.value = true;
  error.value = "";
  simResult.value = null;
  simLoading.value = false;
  activeScenarioId.value = "";
  exportingPdf.value = false;
  pdfError.value = "";
  pdfSuccess.value = "";
  try {
    const r = await fetch(`/api/wiki-12-tang/monographs/${encodeURIComponent(slug)}`);
    if (seq !== detailReqSeq) return;
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const data = asPlainObj(raw);
    if (seq !== detailReqSeq) return;
    if (!data) throw new Error("Dữ liệu chi tiết chuyên khảo không hợp lệ.");
    detail.value = data;
    const scenarios = Array.isArray(detail.value.demo_scenarios) ? detail.value.demo_scenarios : [];
    if (scenarios[0]) await runScenario(scenarios[0]);
  } catch (e) {
    if (seq !== detailReqSeq) return;
    error.value = `Chưa mở được chi tiết chuyên khảo: ${e?.message || e}`;
    detail.value = null;
  } finally {
    if (seq === detailReqSeq) loadingDetail.value = false;
  }
}

async function runScenario(sc) {
  if (!detail.value) return;
  const seq = ++simReqSeq;
  activeScenarioId.value = sc.id;
  simLoading.value = true;
  try {
    const r = await fetch("/api/wiki-12-tang/simulate-route", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ school: detail.value.school, facts: sc.facts || {} }),
    });
    if (seq !== simReqSeq) return;
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const data = asPlainObj(raw);
    if (seq !== simReqSeq) return;
    if (!data) throw new Error("Dữ liệu mô phỏng không hợp lệ.");
    simResult.value = data;
  } catch (e) {
    if (seq !== simReqSeq) return;
    simResult.value = { tier: "TIER_3_SILENCE", silence_reason: String(e?.message || e), tier1_cards: [], retired_atom_ids: [] };
  } finally {
    if (seq === simReqSeq) simLoading.value = false;
  }
}

function selectAxis(axisId) {
  selectedAxis.value = axisId;
  selectedSchool.value = "ALL";
}

function selectSchool(schoolId) {
  selectedSchool.value = selectedSchool.value === schoolId ? "ALL" : schoolId;
  const hit = filteredMonographs.value[0];
  if (hit && hit.slug !== selectedSlug.value) openMonograph(hit.slug);
}

function pdfErrorMessage(status) {
  if (status === 503) return "Máy chủ chưa sẵn sàng xuất PDF. Vui lòng thử lại sau ít phút.";
  if (status === 403) return "Bạn chưa có quyền xuất PDF cho chuyên khảo này.";
  if (status === 404) return "Chưa tìm thấy bản PDF cho chuyên khảo này.";
  return `Chưa xuất được PDF chuyên khảo (mã lỗi ${status}). Vui lòng thử lại sau.`;
}

function sanitizePdfFilename(raw, fallback) {
  const cleaned = String(raw || "")
    .split(/[/\\]/)
    .pop()
    .replace(/[^a-zA-Z0-9._-]+/g, "-")
    .replace(/^[.-]+|[.-]+$/g, "");
  if (!cleaned) return fallback;
  return /\.pdf$/i.test(cleaned) ? cleaned : `${cleaned}.pdf`;
}

function parsePdfFilename(headerVal, fallback) {
  const h = String(headerVal || "");
  if (!h) return fallback;
  const m = h.match(/filename\*?=(?:UTF-8'')?"?([^";\r\n]+)"?/i);
  if (!m?.[1]) return fallback;
  let candidate = m[1].trim();
  try {
    candidate = decodeURIComponent(candidate);
  } catch {
    // Giữ nguyên chuỗi thô nếu mã hóa phần trăm lỗi
  }
  return sanitizePdfFilename(candidate, fallback);
}

async function exportPdf() {
  const slug = String(detail.value?.slug || selectedSlug.value || "").trim();
  if (!slug || exportingPdf.value) return;
  const seq = ++pdfReqSeq;
  exportingPdf.value = true;
  pdfError.value = "";
  pdfSuccess.value = "";
  let objectUrl = "";
  let link = null;
  try {
    const r = await fetch(`/api/wiki-12-tang/monographs/${encodeURIComponent(slug)}/export-pdf`);
    if (seq !== pdfReqSeq || slug !== selectedSlug.value) return;
    if (!r.ok) {
      pdfError.value = pdfErrorMessage(r.status);
      return;
    }
    const contentType = String(r.headers?.get?.("content-type") || "").toLowerCase();
    if (!contentType.includes("application/pdf")) {
      pdfError.value = "Tệp máy chủ trả về không đúng định dạng PDF. Vui lòng thử lại sau.";
      return;
    }
    const blob = await r.blob();
    if (seq !== pdfReqSeq || slug !== selectedSlug.value) return;
    const safeSlug = slug.replace(/[^a-z0-9-_]+/gi, "-").replace(/^-+|-+$/g, "") || "chuyen-khao";
    const fallbackName = `yi-chronos-${safeSlug}.pdf`;
    const filename = parsePdfFilename(r.headers?.get?.("content-disposition"), fallbackName);
    objectUrl = URL.createObjectURL(blob);
    link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    pdfSuccess.value = `Đã tải xuống tệp ${filename}.`;
  } catch (e) {
    if (seq !== pdfReqSeq || slug !== selectedSlug.value) return;
    pdfError.value = `Chưa kết nối được cổng xuất PDF: ${e?.message || e}`;
  } finally {
    if (link && link.parentNode) link.parentNode.removeChild(link);
    if (objectUrl) URL.revokeObjectURL(objectUrl);
    if (seq === pdfReqSeq) exportingPdf.value = false;
  }
}

onMounted(loadOverview);
</script>

<template>
  <section class="ck12" data-test="wiki-chuyen-khao-12">
    <header class="ck12-head">
      <div>
        <h2>Viện nghiên cứu cổ học 12 tầng · Vòng 12 góc tham chiếu</h2>
        <p class="ck12-sub">
          Đi trọn từ nguyên văn sách cổ miền công cộng → bối cảnh người viết → giải nén chữ cô đọng → sơ đồ lực → quy tắc kiểm được trên lá số thật.
        </p>
      </div>
      <div v-if="metrics" class="ck12-stats" aria-label="Tóm tắt tiến độ">
        <span><b>{{ metrics.diamond_monographs_count }}/{{ metrics.monographs_total }}</b> đủ 12 tầng</span>
        <span><b>{{ metrics.grounded_schools_count }}/12</b> môn có căn cứ</span>
        <span><b>{{ metrics.published_cards_count }}</b> thẻ quy tắc</span>
      </div>
    </header>

    <p v-if="error" class="ck12-err" role="alert">{{ error }}</p>
    <p v-else-if="loading" class="ck12-dim">Đang tải chuyên khảo 12 phái…</p>

    <template v-else-if="overview">
      <!-- Chuyển ngăn: Chuyên khảo / Tra cứu từ điển -->
      <div class="ck12-modes" role="tablist" aria-label="Chế độ xem Viện nghiên cứu">
        <button
          type="button"
          role="tab"
          :aria-selected="activeMode === 'monographs' ? 'true' : 'false'"
          :class="{ active: activeMode === 'monographs' }"
          @click="activeMode = 'monographs'"
        >
          Chuyên khảo 12 phái
        </button>
        <button
          type="button"
          role="tab"
          data-test="tab-lexicon-search"
          :aria-selected="activeMode === 'lexicon' ? 'true' : 'false'"
          :class="{ active: activeMode === 'lexicon' }"
          @click="activeMode = 'lexicon'"
        >
          {{ lexiconTabLabel }}
        </button>
        <button
          type="button"
          role="tab"
          data-test="tab-shuowen-540"
          :aria-selected="activeMode === 'shuowen' ? 'true' : 'false'"
          :class="{ active: activeMode === 'shuowen' }"
          @click="activeMode = 'shuowen'"
        >
          Thuyết Văn 540 bộ
        </button>
        <button
          type="button"
          role="tab"
          data-test="tab-kinh-truyen-160"
          :aria-selected="activeMode === 'particles' ? 'true' : 'false'"
          :class="{ active: activeMode === 'particles' }"
          @click="activeMode = 'particles'"
        >
          160 Hư từ Kinh Truyện
        </button>
      </div>

      <WikiLexiconSearch
        v-if="activeMode === 'lexicon'"
        :schools="allSchools"
        :show-work-packages="props.showWorkPackages"
        :format-text="formatReaderText"
        :format-license="formatLicense"
        @update:total="lexiconTotal = $event"
      />
      <WikiThuyetVanKinhTruyen
        v-else-if="activeMode === 'shuowen' || activeMode === 'particles'"
        :mode="activeMode"
        :format-license="formatLicense"
      />

      <template v-else>
      <!-- Phần 1: Vòng 12 góc (3 trục × 4 môn) -->
      <div class="ck12-nav">
        <div class="ck12-axes" role="tablist" aria-label="Ba trục thời gian">
          <button type="button" :class="{ active: selectedAxis === 'ALL' }" @click="selectAxis('ALL')">Cả 12 phái</button>
          <button
            v-for="ax in axes"
            :key="ax.axis_id"
            type="button"
            :class="{ active: selectedAxis === ax.axis_id }"
            @click="selectAxis(ax.axis_id)"
          >
            {{ ax.label_vi }}
          </button>
        </div>

        <div class="ck12-schools" aria-label="Chọn trường phái">
          <button
            v-for="s in visibleSchools"
            :key="s.id"
            type="button"
            class="ck12-chip"
            :class="{ active: selectedSchool === s.id }"
            @click="selectSchool(s.id)"
          >
            {{ s.label_vi }}
          </button>
        </div>

        <div class="ck12-mono-list">
          <button
            v-for="m in filteredMonographs"
            :key="m.slug"
            type="button"
            class="ck12-mono-item"
            :class="{ active: m.slug === selectedSlug }"
            @click="openMonograph(m.slug)"
          >
            <span class="ck12-mono-title">{{ formatReaderText(m.title_vi) }}</span>
            <span class="ck12-mono-meta">
              {{ m.school_label_vi }}
              <b v-if="m.is_diamond_complete" class="ck12-badge-diamond">Đủ 12 tầng</b>
              <span v-else class="ck12-badge-seed">Hạt giống</span>
            </span>
          </button>
        </div>
      </div>

      <!-- Chi tiết chuyên khảo -->
      <div v-if="loadingDetail" class="ck12-dim">Đang mở chuyên khảo…</div>
      <article v-else-if="detail" class="ck12-body">
        <div class="ck12-title-box">
          <div class="ck12-kicker-row">
            <div class="ck12-kicker">
              <span>{{ detail.school_label_vi }}</span>
              <span>· {{ formatLicense(detail.source_license_spdx) }}</span>
              <span v-if="detail.is_diamond_complete" class="ck12-badge-diamond">Chuẩn Kim Cương 12 tầng</span>
            </div>
            <button
              type="button"
              class="ck12-pdf-btn"
              data-test="btn-export-pdf"
              :disabled="exportingPdf"
              @click="exportPdf"
            >
              {{ exportingPdf ? "Đang xuất PDF…" : "Xuất PDF chuyên khảo" }}
            </button>
          </div>
          <p v-if="pdfError" class="ck12-pdf-msg ck12-err" role="alert" data-test="pdf-error">{{ pdfError }}</p>
          <p v-else-if="pdfSuccess" class="ck12-pdf-msg ck12-ok" role="status" data-test="pdf-success">{{ pdfSuccess }}</p>
          <h3>{{ formatReaderText(detail.title_vi) }}</h3>
          <p class="ck12-summary">{{ formatReaderText(detail.summary_vi) }}</p>
          <blockquote v-if="detail.source_quote_zh" class="ck12-quote">
            <span lang="zh-Hant" class="ck12-han">{{ detail.source_quote_zh }}</span>
            <p v-if="quoteTranslationVi(detail.source_quote_zh)" class="ck12-quote-vi" data-test="ck12-quote-vi">
              {{ quoteTranslationVi(detail.source_quote_zh) }}
            </p>
            <cite data-test="ck12-quote-cite">
              <button
                v-if="!props.showWorkPackages && detailBookMeta(detail).bookSlug"
                type="button"
                class="ck12-book-link"
                @click="openBookSource(detailBookMeta(detail).bookSlug, detailBookMeta(detail).title || formatClassicalSourceLabel(detail.title_zh, detail.cts_urn))"
              >
                {{ formatClassicalSourceLabel(detail.title_zh, detail.cts_urn) }}
              </button>
              <template v-else>{{ formatClassicalSourceLabel(detail.title_zh, detail.cts_urn) }}</template>
              <a class="ck12-source-link" href="/thu-vien">Xem tại thư viện</a>
              <template v-if="props.showWorkPackages && detail.cts_urn"> — {{ detail.cts_urn }}</template>
            </cite>
          </blockquote>
          <Adr0002PolyphonicCard v-if="readerAdrContext" :context="readerAdrContext" compact />
        </div>

        <!-- Phần 2: Bối cảnh, Giải nén chữ cổ & Từ điển 4 cột -->
        <div v-if="detail.author_context" class="ck12-card">
          <h4>Bối cảnh lịch sử &amp; điều người xưa đang phản biện</h4>
          <p><b>Thời kỳ &amp; tác giả:</b> {{ formatReaderText(detail.author_context.era_vi) }} · {{ formatReaderText(detail.author_context.authors_vi) }}</p>
          <p><b>Tiên đề đặt nền:</b> {{ formatReaderText(detail.author_context.foundational_axioms_vi) }}</p>
          <p><b>Phản biện lối cũ:</b> {{ formatReaderText(detail.author_context.polemical_target_vi) }}</p>
        </div>

        <div v-if="detail.rhetoric_unpacking?.length" class="ck12-card">
          <h4>Giải nén cách nén chữ của cổ nhân</h4>
          <div class="ck12-scroll">
            <table class="ck12-table">
              <thead>
                <tr>
                  <th>Cụm cổ văn</th>
                  <th>Tiền đề ẩn sau ít chữ</th>
                  <th>Ý nghĩa hiện đại</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(r, idx) in detail.rhetoric_unpacking" :key="idx">
                  <td lang="zh-Hant" class="ck12-han">{{ r.han_snippet }}</td>
                  <td>{{ formatReaderText(r.implicit_premise_vi) }}</td>
                  <td>{{ formatReaderText(r.modern_meaning_vi) }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div v-if="detail.lexicon_4col?.length" class="ck12-card">
          <h4>Từ điển cổ học 4 cột</h4>
          <div class="ck12-scroll">
            <table class="ck12-table">
              <thead>
                <tr>
                  <th>Hán cổ</th>
                  <th>Hán thường</th>
                  <th>Âm Hán–Việt</th>
                  <th>Giải nghĩa thuần Việt</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="(lx, idx) in detail.lexicon_4col" :key="idx">
                  <td lang="zh-Hant" class="ck12-han">{{ lx.han_co }}</td>
                  <td lang="zh-Hant">{{ lx.han_thuong }}</td>
                  <td><b>{{ lx.viet_han_viet }}</b></td>
                  <td>{{ lx.viet_giai_nghia }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div
          v-if="detail.char_etymology_chars?.length || detail.classical_particles?.length"
          class="ck12-card"
          data-test="luc-thu-panel"
        >
          <h4>Tự điển chữ đơn Lục Thư &amp; hư từ bẻ câu cổ văn</h4>
          <div v-if="detail.classical_particles?.length" class="ck12-particles" data-test="classical-particles">
            <span v-for="(pt, idx) in detail.classical_particles" :key="idx" class="ck12-pt-chip">
              <strong lang="zh-Hant" class="ck12-han">{{ pt.token }}</strong>
              <span>{{ pt.hanViet }}</span>
              <span v-if="pt.glossVi" class="ck12-dim">— {{ pt.glossVi }}</span>
            </span>
          </div>
          <div v-if="detail.char_etymology_chars?.length" class="ck12-etym-grid">
            <article v-for="ch in detail.char_etymology_chars" :key="ch.char" class="ck12-etym-item">
              <header class="ck12-etym-head">
                <span lang="zh-Hant" class="ck12-etym-glyph">{{ ch.char }}</span>
                <b>{{ ch.hanViet }}</b>
                <span class="ck12-claim-tag">{{ ch.lucThuLabelVi || ch.lucThu }}</span>
              </header>
              <dl class="ck12-etym-dl">
                <div v-if="ch.lucThuLabelVi || ch.lucThu"><dt>Lục Thư</dt><dd>{{ ch.lucThuLabelVi || ch.lucThu }}</dd></div>
                <div v-if="ch.etymologySource"><dt>Nguồn gốc</dt><dd>{{ ch.etymologySource }}</dd></div>
                <div v-if="ch.ancientCoreSenseVi"><dt>Nghĩa gốc</dt><dd>{{ ch.ancientCoreSenseVi }}</dd></div>
                <div v-if="ch.eraOrSchoolShifts?.length"><dt>Biến nghĩa đa phái</dt><dd>{{ ch.eraOrSchoolShifts.join(" · ") }}</dd></div>
                <div v-if="ch.modernFalseFriendVi"><dt>Bẫy dịch nhầm hiện đại</dt><dd class="ck12-trap">{{ ch.modernFalseFriendVi }}</dd></div>
              </dl>
            </article>
          </div>
        </div>

        <!-- Phần 3: Sơ đồ lực SVG trực tiếp (không v-html) & Mạch lập luận -->
        <div v-if="schemaNodes.length" class="ck12-card">
          <h4>{{ detail.image_schema.title_vi }}</h4>
          <p class="ck12-dim">{{ formatReaderText(detail.image_schema.source_image_vi) }}</p>
          <svg
            class="ck12-svg"
            viewBox="0 0 680 264"
            role="img"
            :aria-label="detail.image_schema.title_vi"
          >
            <rect
              x="1"
              y="1"
              width="678"
              height="262"
              rx="12"
              fill="var(--read-bg-soft, #15110d)"
              stroke="var(--read-border-strong, rgba(243, 201, 91, 0.46))"
              stroke-width="1.25"
            />
            <line
              v-for="e in schemaEdges"
              :key="'e-' + e.key"
              :x1="e.x1"
              :y1="e.y1"
              :x2="e.x2"
              :y2="e.y2"
              stroke="var(--read-accent, #f3c95b)"
              stroke-opacity="0.72"
              stroke-width="1.8"
              stroke-dasharray="5 4"
            />
            <text
              v-for="e in schemaEdges.filter((x) => x.label)"
              :key="'t-' + e.key"
              :x="e.mx"
              :y="e.my"
              text-anchor="middle"
              font-size="11"
              font-weight="600"
              fill="var(--read-han, #f3c95b)"
            >
              {{ e.label }}
            </text>
            <g v-for="n in schemaNodes" :key="n.index">
              <title>{{ n.label }}{{ n.role ? ` — ${n.role}` : "" }}</title>
              <rect
                :x="n.cx - n.w / 2"
                :y="n.cy - n.h / 2"
                :width="n.w"
                :height="n.h"
                rx="10"
                :fill="n.index === 0 ? '#a62b1a' : 'var(--read-surface-elevated, #241c15)'"
                :stroke="n.index === 0 ? 'var(--read-accent, #f3c95b)' : 'var(--read-border-strong, rgba(243, 201, 91, 0.46))'"
                stroke-width="1.4"
              />
              <text
                :x="n.cx"
                :y="n.cy - (n.labelLines.length - 1) * 7 + 4"
                text-anchor="middle"
                font-size="11.5"
                font-weight="600"
                :fill="n.index === 0 ? '#fffaf0' : 'var(--read-heading, #fffaf0)'"
              >
                <tspan
                  v-for="(ln, li) in n.labelLines"
                  :key="'l-' + li"
                  :x="n.cx"
                  :dy="li === 0 ? 0 : 14"
                >
                  {{ ln }}
                </tspan>
              </text>
              <text
                v-if="n.roleLines.length"
                :x="n.cx"
                :y="n.cy + n.h / 2 + 19"
                text-anchor="middle"
                font-size="10.5"
                fill="var(--read-text-dim, #baa78b)"
              >
                <tspan
                  v-for="(rl, ri) in n.roleLines"
                  :key="'r-' + ri"
                  :x="n.cx"
                  :dy="ri === 0 ? 0 : 14"
                >
                  {{ rl }}
                </tspan>
              </text>
            </g>
            <text x="660" y="246" text-anchor="end" font-size="10.5" fill="var(--read-text-faint, #a18e73)">
              Sơ đồ lực thông số hóa · không gọi trí tuệ nhân tạo
            </text>
          </svg>
        </div>

        <div v-if="detail.discourse_claims?.length" class="ck12-card">
          <h4>Mạch lập luận &amp; ranh giới tự dừng</h4>
          <ul class="ck12-claims">
            <li v-for="c in detail.discourse_claims" :key="c.claim_id" :data-type="c.claim_type">
              <span class="ck12-claim-tag">{{ CLAIM_LABEL[c.claim_type] || c.claim_type }}</span>
              <span>{{ formatReaderText(c.statement_vi) }}</span>
            </li>
          </ul>
          <p v-if="detail.epistemic_stop_boundary_vi" class="ck12-stop">
            <b>Điểm dừng trung thực:</b> {{ formatReaderText(detail.epistemic_stop_boundary_vi) }}
          </p>
        </div>

        <WikiDebateGraph
          v-if="detail.slug"
          :slug="detail.slug"
          :show-work-packages="props.showWorkPackages"
          :format-text="formatReaderText"
          :format-license="formatLicense"
        />

        <!-- Phần 4: Bàn thử nghiệm sống (1 câu mới vào — 1 câu cũ nghỉ) -->
        <div v-if="detail.demo_scenarios?.length" class="ck12-card ck12-sim" data-test="simulate-box">
          <h4>Bàn thử nghiệm sống: 1 câu mới vào — 1 câu cũ nghỉ</h4>
          <div class="ck12-sim-btns">
            <button
              v-for="sc in detail.demo_scenarios"
              :key="sc.id"
              type="button"
              class="ck12-chip"
              :class="{ active: activeScenarioId === sc.id }"
              @click="runScenario(sc)"
            >
              {{ formatReaderText(sc.label_vi) }}
            </button>
          </div>
          <p v-if="simLoading" class="ck12-dim">Đang kiểm quy tắc…</p>
          <div v-else-if="simResult" class="ck12-sim-out">
            <p class="ck12-sim-tier">
              <b>{{ TIER_LABEL[simResult.tier] || simResult.tier }}</b>
              <span v-if="simResult.tier1_cards?.[0]?.is_reversed" class="ck12-badge-rev">Đã đảo chiều phi tuyến</span>
            </p>
            <p v-if="simResult.tier1_cards?.[0]">
              {{ simResult.tier1_cards[0].active_statement_vi }}
            </p>
            <p v-if="simResult.retired_atom_ids?.length" class="ck12-retired">
              <template v-if="props.showWorkPackages">
                Câu cũ đã cho nghỉ tự động: <code>{{ simResult.retired_atom_ids.join(", ") }}</code>
              </template>
              <template v-else>
                Đã tự động thay thế {{ simResult.retired_atom_ids.length }} quy tắc cũ bằng cấu trúc 12 tầng mới.
              </template>
            </p>
          </div>
        </div>

        <!-- Chiếu đồng nguyên 12 phái -->
        <details v-if="projectionRows.length" class="ck12-card">
          <summary><b>Cùng một gốc nguyên lý chiếu sang 12 trường phái</b></summary>
          <div class="ck12-scroll">
            <table class="ck12-table">
              <thead>
                <tr>
                  <th>Trường phái</th>
                  <th>Danh pháp tương ứng (cô lập đúng phái)</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in projectionRows" :key="row.schoolId">
                  <td>{{ row.label_vi }}</td>
                  <td>{{ row.term }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </details>
      </article>

      <!-- Tiến độ 5 gói chỉ hiển thị cho chủ trang (ẩn đường dẫn kho nội bộ với khách) -->
      <details v-if="props.showWorkPackages && workPackages.length" class="ck12-card ck12-wp">
        <summary><b>Tiến độ 5 gói xây dựng kho chuyên khảo (W-STRATA-01 → 05)</b></summary>
        <div class="ck12-scroll">
          <table class="ck12-table">
            <thead>
              <tr>
                <th>Gói</th>
                <th>Phạm vi</th>
                <th>Đủ 12 tầng</th>
                <th>Thẻ</th>
                <th>Quy luật W01..W04 chờ biên</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="wp in workPackages" :key="wp.id">
                <td><b>{{ wp.id }}</b></td>
                <td>{{ wp.title_vi }}</td>
                <td>{{ wp.diamond_monographs_done }}</td>
                <td>{{ wp.published_cards_done }}</td>
                <td>{{ wp.wave_rules_available }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </details>
      </template>
    </template>
  </section>
</template>

<style scoped>
.ck12 { display: grid; gap: 16px; color: var(--read-text, #efe5d4); }
.ck12-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; align-items: flex-end; }
.ck12-head h2 { margin: 0 0 4px; color: var(--read-heading, #fffaf0); font-size: 1.25rem; }
.ck12-sub, .ck12-dim { margin: 0; color: var(--read-text-dim, #baa78b); font-size: 0.9rem; line-height: 1.5; }
.ck12-stats { display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.85rem; }
.ck12-stats span { padding: 4px 10px; border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); border-radius: 6px; background: var(--read-surface, #1b1510); color: var(--read-text, #efe5d4); }
.ck12-err { color: var(--read-vermilion-text, #ff7862); font-weight: 600; }

.ck12-nav { display: grid; gap: 10px; }
.ck12-modes, .ck12-axes, .ck12-schools, .ck12-sim-btns { display: flex; flex-wrap: wrap; gap: 8px; }
.ck12-modes button, .ck12-axes button, .ck12-chip {
  min-height: 36px; padding: 5px 12px; border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  border-radius: 6px; background: var(--read-surface, #1b1510); color: var(--read-text, #efe5d4);
  cursor: pointer; font-size: 0.86rem; transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-modes button:hover, .ck12-axes button:hover, .ck12-chip:hover { border-color: var(--read-border-strong, rgba(243, 201, 91, 0.46)); }
.ck12-modes button.active, .ck12-axes button.active, .ck12-chip.active {
  border-color: var(--read-accent, #f3c95b); background: #a62b1a; color: #fffaf0; font-weight: 600;
}
.ck12-kicker-row { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 10px; }
.ck12-pdf-btn {
  min-height: 34px; padding: 5px 12px; border: 1px solid var(--read-accent, #f3c95b);
  border-radius: 6px; background: var(--read-btn-bg, #f0c24b); color: var(--read-btn-fg, #140f0a);
  cursor: pointer; font-size: 0.82rem; font-weight: 700; white-space: nowrap;
  transition: opacity 140ms ease, border-color 140ms ease;
}
.ck12-pdf-btn:hover:not(:disabled) { opacity: 0.9; }
.ck12-pdf-btn:disabled { opacity: 0.55; cursor: not-allowed; }
.ck12-pdf-btn:focus-visible, .ck12-modes button:focus-visible { outline: 2px solid var(--read-accent, #f3c95b); outline-offset: 2px; }
.ck12-pdf-msg { margin: 8px 0 0; font-size: 0.85rem; }
.ck12-ok { color: var(--read-green, #9adcb0); font-weight: 600; }

.ck12-mono-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; }
.ck12-mono-item {
  display: grid; gap: 4px; text-align: left; padding: 10px 12px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); border-radius: 8px;
  background: var(--read-surface, #1b1510); color: var(--read-text, #efe5d4);
  cursor: pointer; transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-mono-item:hover { background: var(--read-surface-elevated, #241c15); }
.ck12-mono-item.active { border-color: var(--read-accent, #f3c95b); box-shadow: inset 3px 0 0 var(--read-accent, #f3c95b); }
.ck12-mono-title { font-weight: 600; font-size: 0.92rem; line-height: 1.35; color: var(--read-heading, #fffaf0); }
.ck12-mono-meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 0.8rem; color: var(--read-text-dim, #baa78b); }

.ck12-badge-diamond { padding: 1px 7px; border-radius: 4px; background: #a62b1a; color: #fffaf0; font-size: 0.72rem; font-weight: 600; }
.ck12-badge-seed { padding: 1px 7px; border-radius: 4px; border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46)); color: var(--read-accent, #f3c95b); font-size: 0.72rem; }
.ck12-badge-rev { margin-left: 8px; padding: 2px 8px; border-radius: 4px; background: var(--read-btn-bg, #f0c24b); color: var(--read-btn-fg, #140f0a); font-size: 0.76rem; font-weight: 700; }

.ck12-body { display: grid; gap: 14px; }
.ck12-title-box, .ck12-card {
  padding: 16px; border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); border-radius: 10px;
  background: var(--read-surface, #1b1510);
}
.ck12-kicker { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 0.8rem; color: var(--read-text-dim, #baa78b); }
.ck12-title-box h3 { margin: 6px 0; color: var(--read-heading, #fffaf0); font-size: 1.2rem; }
.ck12-summary { margin: 0 0 10px; line-height: 1.6; color: var(--read-text, #efe5d4); }
.ck12-quote { margin: 10px 0 0; padding: 10px 14px; border-left: 3px solid var(--read-accent, #f3c95b); background: var(--read-cite-bg, rgba(243, 201, 91, 0.11)); }
.ck12-quote cite { display: block; margin-top: 4px; font-size: 0.78rem; color: var(--read-text-dim, #baa78b); font-style: normal; }
.ck12-book-link {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--read-han, #f3c95b);
  font: inherit;
  text-decoration: underline;
  text-underline-offset: 2px;
  cursor: pointer;
}
.ck12-book-link:hover { color: var(--read-heading, #fffaf0); }
.ck12-quote-vi { margin: 6px 0 0; font-size: 0.9rem; line-height: 1.5; color: var(--read-text, #efe5d4); }
.ck12-source-link { margin-left: 8px; color: var(--read-accent, #f3c95b); text-decoration: underline; font-weight: 600; }
.ck12-han { color: var(--read-han, #f3c95b); font-size: 1.06em; }
.ck12-card h4 { margin: 0 0 8px; color: var(--read-accent, #f3c95b); font-size: 1rem; }
.ck12-card p { margin: 6px 0; line-height: 1.55; color: var(--read-text, #efe5d4); }

.ck12-scroll { overflow-x: auto; }
.ck12-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.ck12-table th, .ck12-table td { padding: 8px 10px; border-top: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); text-align: left; vertical-align: top; }
.ck12-table thead th { border-top: 0; color: var(--read-text-dim, #baa78b); font-weight: 700; }

.ck12-svg { width: 100%; max-width: 720px; height: auto; display: block; margin-top: 8px; }
.ck12-claims { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
.ck12-claims li { display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; line-height: 1.5; }
.ck12-claim-tag { padding: 2px 7px; border-radius: 4px; border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46)); font-size: 0.74rem; font-weight: 600; color: var(--read-accent, #f3c95b); white-space: nowrap; }
.ck12-stop { margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--read-border, rgba(243, 201, 91, 0.22)); font-size: 0.88rem; color: var(--read-text-dim, #baa78b); }

.ck12-sim { border-color: var(--read-border-strong, rgba(243, 201, 91, 0.46)); }
.ck12-sim-out { margin-top: 10px; padding: 12px; border-radius: 8px; background: var(--read-vermilion-soft, rgba(217, 72, 50, 0.16)); }
.ck12-sim-tier { margin: 0 0 6px; font-size: 0.9rem; }
.ck12-retired { margin: 6px 0 0; font-size: 0.82rem; color: var(--read-text-dim, #baa78b); }
.ck12-particles { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 10px; }
.ck12-pt-chip {
  display: inline-flex; flex-wrap: wrap; gap: 4px; align-items: baseline;
  padding: 3px 8px; border-radius: 6px; font-size: 0.8rem;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  background: var(--read-cite-bg, rgba(243, 201, 91, 0.11));
}
.ck12-etym-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 10px; }
.ck12-etym-item {
  padding: 10px 12px; border-radius: 8px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  background: var(--read-bg-soft, #15110d);
}
.ck12-etym-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 6px; }
.ck12-etym-glyph { font-size: 1.35rem; color: var(--read-han, #f3c95b); font-family: "Songti TC", "Noto Serif CJK TC", serif; }
.ck12-etym-dl { margin: 0; display: grid; gap: 4px; font-size: 0.82rem; }
.ck12-etym-dl dt { font-weight: 700; color: var(--read-han, #f3c95b); font-size: 0.74rem; }
.ck12-etym-dl dd { margin: 0; color: var(--read-text, #efe5d4); line-height: 1.45; }
.ck12-trap { color: var(--read-vermilion-text, #f3a699); }
</style>
