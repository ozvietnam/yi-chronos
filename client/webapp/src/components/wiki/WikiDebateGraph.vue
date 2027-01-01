<script setup>
/**
 * WikiDebateGraph — Phả hệ học giả & bản đồ tranh biện tương tác SVG thuần Vue (0-LLM).
 *
 * Hợp đồng API:
 *   GET /api/wiki-12-tang/monographs/{slug}/debate-graph
 *   -> { slug, school, claims, edges, author_node, citations, inferred }
 *
 * Quy chuẩn an toàn giao diện:
 * - Thuần Vue `<svg>` (TUYỆT ĐỐI KHÔNG `v-html`).
 * - KHÔNG `transition: all`, KHÔNG sắc tím AI.
 * - Mọi văn bản chạy qua `formatText` / `formatLicense` để ẩn mã nội bộ (W01..W05, ADR-*, rule-*).
 */
import { computed, onBeforeUnmount, ref, useId, watch } from "vue";

const AUTHOR_NODE_ID = "__AUTHOR__";
const SVG_W = 880;

const CLAIM_LABEL = {
  QUESTION: "Câu hỏi gốc",
  CLAIM: "Luận điểm",
  EVIDENCE: "Bằng chứng sách",
  COUNTER: "Phản biện",
  REVERSAL_BOUNDARY: "Biên đảo chiều",
};

const RELATION_LABEL = {
  SUPPORTS: "Hỗ trợ",
  SUPPORT: "Hỗ trợ",
  OPPOSES: "Đối lập",
  REVERSES_UNDER: "Đảo chiều khi",
  SEQUENCES: "Thứ tự lập luận",
  COUNTERS: "Phản biện",
  COUNTER: "Phản biện",
  REFUTES: "Bác bỏ",
  QUALIFIES: "Giới hạn",
  REVERSES: "Đảo chiều",
  GROUNDS: "Làm căn cứ",
  AUTHORED: "Khởi lập luận",
  FOLLOWS: "Thứ tự lập luận",
  SEQUENCE: "Thứ tự lập luận",
  NEXT: "Thứ tự lập luận",
  INFERRED_ORDER: "Thứ tự lập luận",
};

const props = defineProps({
  slug: { type: String, required: true },
  showWorkPackages: { type: Boolean, default: false },
  formatText: { type: Function, default: (raw) => String(raw || "").trim() },
  formatLicense: {
    type: Function,
    default: (raw) => {
      const s = String(raw || "").trim();
      return s === "PUBLIC-DOMAIN" ? "Tư liệu công cộng" : s;
    },
  },
});

const rawUid = useId();
const markerSolidId = computed(() => `ck12-dg-arrow-solid-${rawUid}`);
const markerDashedId = computed(() => `ck12-dg-arrow-dashed-${rawUid}`);

const loading = ref(false);
const error = ref("");
const graph = ref(null);
const selectedNodeId = ref("");
let reqSeq = 0;

function cleanText(raw) {
  return props.formatText(String(raw || "").trim());
}

function cleanLicense(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  return props.formatLicense(s);
}

function safeExternalUrl(raw) {
  const s = String(raw || "").trim();
  return /^https?:\/\//i.test(s) ? s : "";
}

function wrapLines(text, maxChars = 22, maxLines = 2) {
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

function isAuthorToken(id) {
  const s = String(id || "").trim().toLowerCase();
  return s === "author" || s === "author_node" || s === "__author__";
}

function claimTypeLabel(raw) {
  const key = String(raw || "").trim().toUpperCase();
  return CLAIM_LABEL[key] || cleanText(raw) || "Luận điểm";
}

const claims = computed(() => (Array.isArray(graph.value?.claims) ? graph.value.claims.filter(Boolean) : []));
const rawEdges = computed(() => (Array.isArray(graph.value?.edges) ? graph.value.edges.filter(Boolean) : []));
const authorNodeData = computed(() => {
  const a = graph.value?.author_node;
  return a && typeof a === "object" && (a.authors_vi || a.era_vi || a.foundational_axioms_vi || a.polemical_target_vi)
    ? a
    : null;
});
const citations = computed(() => (Array.isArray(graph.value?.citations) ? graph.value.citations.filter(Boolean) : []));
const graphInferred = computed(() => {
  const count = Number(graph.value?.inferred_edges);
  return (Number.isFinite(count) && count > 0) || Boolean(graph.value?.inferred);
});

const hasContent = computed(() => Boolean(authorNodeData.value || claims.value.length || citations.value.length));

const authorBox = computed(() => {
  if (!authorNodeData.value) return null;
  const authors = cleanText(authorNodeData.value.authors_vi || "Học giả khởi nguồn");
  const era = cleanText(authorNodeData.value.era_vi || "");
  const titleLines = wrapLines(authors, 46, 2);
  const subtitleLines = wrapLines(era, 52, 1);
  const isTwoLineTitle = titleLines.length > 1;
  const w = 440;
  const h = isTwoLineTitle ? 88 : 68;
  const x = Math.round((SVG_W - w) / 2);
  const y = 20;
  return {
    id: AUTHOR_NODE_ID,
    x,
    y,
    w,
    h,
    cx: Math.round(x + w / 2),
    cy: Math.round(y + h / 2),
    titleLines,
    subtitleLines,
    titleY: isTwoLineTitle ? y + 28 : y + 28,
    subtitleY: isTwoLineTitle ? y + 66 : y + 49,
    authors,
    era,
  };
});

const claimBoxes = computed(() => {
  const list = claims.value;
  if (!list.length) return [];
  const cols = list.length <= 1 ? 1 : list.length === 2 ? 2 : 3;
  const nodeW = cols === 1 ? 320 : cols === 2 ? 260 : 196;
  const nodeH = 74;
  const gapX = cols === 1 ? 0 : cols === 2 ? 124 : 112;
  const gapY = 66;
  const startY = authorBox.value ? authorBox.value.y + authorBox.value.h + 64 : 52;

  return list.map((c, idx) => {
    const row = Math.floor(idx / cols);
    const col = idx % cols;
    const itemsInRow = Math.min(cols, list.length - row * cols);
    const rowW = itemsInRow * nodeW + (itemsInRow - 1) * gapX;
    const rowStartX = Math.round((SVG_W - rowW) / 2);
    const x = rowStartX + col * (nodeW + gapX);
    const y = startY + row * (nodeH + gapY);
    const cleanStatement = cleanText(c.statement_vi || "");
    const typeLabel = claimTypeLabel(c.claim_type);
    return {
      id: String(c.claim_id || `claim-${idx}`),
      raw: c,
      row,
      col,
      x,
      y,
      w: nodeW,
      h: nodeH,
      cx: Math.round(x + nodeW / 2),
      cy: Math.round(y + nodeH / 2),
      typeLabel,
      lines: wrapLines(cleanStatement, cols === 1 ? 38 : cols === 2 ? 30 : 22, 2),
      statement: cleanStatement,
    };
  });
});

const svgHeight = computed(() => {
  let bottom = 120;
  if (authorBox.value) bottom = Math.max(bottom, authorBox.value.y + authorBox.value.h + 34);
  for (const b of claimBoxes.value) {
    bottom = Math.max(bottom, b.y + b.h + 36);
  }
  return Math.max(200, bottom);
});

const nodeLookup = computed(() => {
  const map = new Map();
  if (authorBox.value) map.set(AUTHOR_NODE_ID, { kind: "author", ...authorBox.value });
  for (const b of claimBoxes.value) map.set(b.id, { kind: "claim", ...b });
  return map;
});

function resolveNode(id) {
  if (isAuthorToken(id) && authorBox.value) return nodeLookup.value.get(AUTHOR_NODE_ID);
  return nodeLookup.value.get(String(id || "")) || null;
}

function estimateLabelWidth(text) {
  const s = String(text || "");
  return Math.max(44, Math.round(s.length * 6.4 + 14));
}

function buildEdgePath(a, b) {
  if (a.kind === "author" || a.cy + a.h / 2 < b.cy - b.h / 2) {
    const x1 = a.cx;
    const y1 = a.y + a.h;
    const x2 = b.cx;
    const y2 = b.y - 3;
    const midY = Math.round((y1 + y2) / 2);
    return {
      d: `M ${x1} ${y1} Q ${Math.round((x1 + x2) / 2)} ${midY} ${x2} ${y2}`,
      lx: Math.round((x1 + x2) / 2),
      ly: midY,
    };
  }
  if (Math.abs(a.cy - b.cy) < 10) {
    const goingRight = b.cx >= a.cx;
    const dist = Math.abs(b.col - a.col);
    if (dist > 1) {
      const x1 = a.cx;
      const y1 = a.y;
      const x2 = b.cx;
      const y2 = b.y - 3;
      const ctrlY = Math.min(a.y, b.y) - 54;
      const apexY = Math.round(0.25 * y1 + 0.5 * ctrlY + 0.25 * y2);
      return {
        d: `M ${x1} ${y1} Q ${Math.round((x1 + x2) / 2)} ${ctrlY} ${x2} ${y2}`,
        lx: Math.round((x1 + x2) / 2),
        ly: apexY,
      };
    }
    const x1 = goingRight ? a.x + a.w : a.x;
    const y1 = a.cy;
    const x2 = goingRight ? b.x - 3 : b.x + b.w + 3;
    const y2 = b.cy;
    return {
      d: `M ${x1} ${y1} L ${x2} ${y2}`,
      lx: Math.round((x1 + x2) / 2),
      ly: y1 - 12,
    };
  }
  const goingDown = b.cy > a.cy;
  const x1 = a.cx;
  const y1 = goingDown ? a.y + a.h : a.y;
  const x2 = b.cx;
  const y2 = goingDown ? b.y - 3 : b.y + b.h + 3;
  const midY = Math.round((y1 + y2) / 2);
  return {
    d: `M ${x1} ${y1} Q ${Math.round((x1 + x2) / 2)} ${midY} ${x2} ${y2}`,
    lx: Math.round((x1 + x2) / 2),
    ly: midY,
  };
}

const edgeItems = computed(() => {
  const result = [];
  const hasExplicitAuthorEdge = rawEdges.value.some((e) => isAuthorToken(e.from_claim_id));
  const incomingClaimIds = new Set();

  rawEdges.value.forEach((e, idx) => {
    const a = resolveNode(e.from_claim_id);
    const b = resolveNode(e.to_claim_id);
    if (!a || !b || a.id === b.id) return;
    if (b.kind === "claim") incomingClaimIds.add(b.id);
    const isInferred = Boolean(e.inferred);
    const relKey = String(e.relation || "").trim().toUpperCase();
    const label = RELATION_LABEL[relKey] || (isInferred ? "Thứ tự lập luận" : cleanText(e.relation || ""));
    const rationale = cleanText(e.rationale_vi || "");
    const geom = buildEdgePath(a, b);
    result.push({
      key: String(e.edge_id || `edge-${idx}-${a.id}-${b.id}`),
      fromId: a.id,
      toId: b.id,
      fromLabel: a.kind === "author" ? a.authors : a.typeLabel,
      toLabel: b.kind === "author" ? b.authors : b.typeLabel,
      inferred: isInferred,
      label,
      labelW: label ? estimateLabelWidth(label) : 0,
      rationale,
      ...geom,
    });
  });

  if (authorBox.value && claimBoxes.value.length && !hasExplicitAuthorEdge) {
    const roots = claimBoxes.value.filter((b) => !incomingClaimIds.has(b.id));
    const targets = roots.length ? roots : [claimBoxes.value[0]];
    const showLabel = targets.length <= 2;
    targets.forEach((b, idx) => {
      const geom = buildEdgePath(authorBox.value, b);
      const label = showLabel ? "Khởi lập luận" : "";
      result.push({
        key: `author-link-${idx}-${b.id}`,
        fromId: AUTHOR_NODE_ID,
        toId: b.id,
        fromLabel: authorBox.value.authors,
        toLabel: b.typeLabel,
        inferred: true,
        label,
        labelW: label ? estimateLabelWidth(label) : 0,
        rationale: "",
        ...geom,
      });
    });
  }

  return result;
});

const selectedClaim = computed(() => claimBoxes.value.find((b) => b.id === selectedNodeId.value) || null);
const isAuthorSelected = computed(() => selectedNodeId.value === AUTHOR_NODE_ID && Boolean(authorBox.value));

const selectedNodeEdges = computed(() => {
  if (!selectedNodeId.value) return [];
  return edgeItems.value.filter((e) => e.fromId === selectedNodeId.value || e.toId === selectedNodeId.value);
});

const hasInferredEdges = computed(() => graphInferred.value || edgeItems.value.some((e) => e.inferred));

function selectNode(id) {
  selectedNodeId.value = id;
}

async function loadGraph(slug) {
  if (!slug) {
    graph.value = null;
    selectedNodeId.value = "";
    return;
  }
  const seq = ++reqSeq;
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch(`/api/wiki-12-tang/monographs/${encodeURIComponent(slug)}/debate-graph`);
    if (seq !== reqSeq) return;
    if (!r.ok) {
      throw new Error(`Máy chủ trả mã ${r.status}`);
    }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const data = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (!data) {
      throw new Error("Dữ liệu bản đồ tranh biện không hợp lệ.");
    }
    graph.value = data;
    const firstClaim = Array.isArray(data?.claims) ? data.claims.find(Boolean) : null;
    if (firstClaim?.claim_id) {
      selectedNodeId.value = String(firstClaim.claim_id);
    } else if (data?.author_node && (data.author_node.authors_vi || data.author_node.era_vi)) {
      selectedNodeId.value = AUTHOR_NODE_ID;
    } else {
      selectedNodeId.value = "";
    }
  } catch (e) {
    if (seq !== reqSeq) return;
    graph.value = null;
    selectedNodeId.value = "";
    error.value = `Chưa tải được bản đồ tranh biện: ${e?.message || e}`;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}

watch(
  () => props.slug,
  (slug) => {
    loadGraph(slug);
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  reqSeq += 1;
});
</script>

<template>
  <section
    v-if="loading || error || hasContent"
    class="ck12-dg"
    data-test="wiki-debate-graph"
    aria-label="Phả hệ học giả và bản đồ tranh biện"
  >
    <div class="ck12-dg-head">
      <div>
        <h4>Phả hệ học giả &amp; bản đồ tranh biện</h4>
        <p class="ck12-dg-sub">
          Bấm vào nút tác giả hoặc từng luận điểm để xem lập luận chi tiết và nguồn trích dẫn miền công cộng.
        </p>
      </div>
      <span v-if="hasInferredEdges" class="ck12-dg-inferred-pill">
        Có liên kết thứ tự lập luận
      </span>
    </div>

    <p v-if="error" class="ck12-dg-err" role="alert">
      {{ error }}
      <button type="button" class="ck12-dg-retry" @click="loadGraph(props.slug)">Thử lại</button>
    </p>
    <p v-else-if="loading" class="ck12-dg-sub" aria-live="polite">Đang dựng bản đồ tranh biện…</p>

    <template v-else-if="hasContent">
      <div v-if="authorBox || claimBoxes.length" class="ck12-dg-canvas-wrap">
        <svg
          class="ck12-dg-svg"
          :viewBox="`0 0 ${SVG_W} ${svgHeight}`"
          role="group"
          aria-label="Sơ đồ tác giả và các nút tranh biện"
        >
          <defs>
            <marker
              :id="markerSolidId"
              viewBox="0 0 10 10"
              refX="8.5"
              refY="5"
              markerWidth="6.5"
              markerHeight="6.5"
              orient="auto-start-reverse"
            >
              <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--read-accent, #f3c95b)" />
            </marker>
            <marker
              :id="markerDashedId"
              viewBox="0 0 10 10"
              refX="8.5"
              refY="5"
              markerWidth="6.5"
              markerHeight="6.5"
              orient="auto-start-reverse"
            >
              <path d="M 0 1 L 10 5 L 0 9 z" fill="var(--read-text-dim, #baa78b)" />
            </marker>
          </defs>

          <rect
            x="1"
            y="1"
            :width="SVG_W - 2"
            :height="svgHeight - 2"
            rx="12"
            fill="var(--read-bg-soft, #15110d)"
            stroke="var(--read-border-strong, rgba(243, 201, 91, 0.46))"
            stroke-width="1.25"
          />

          <g class="ck12-dg-edges">
            <g v-for="e in edgeItems" :key="e.key" class="ck12-dg-edge">
              <title v-if="e.rationale">{{ e.label }}: {{ e.rationale }}</title>
              <path
                :d="e.d"
                fill="none"
                :stroke="e.inferred ? 'var(--read-text-dim, #baa78b)' : 'var(--read-accent, #f3c95b)'"
                :stroke-width="e.inferred ? '1.6' : '2'"
                :stroke-dasharray="e.inferred ? '6 4' : null"
                :marker-end="`url(#${e.inferred ? markerDashedId : markerSolidId})`"
              />
            </g>
          </g>

          <g class="ck12-dg-nodes">
            <!-- Nút tác giả ở đỉnh -->
            <g
              v-if="authorBox"
              class="ck12-dg-node"
              data-test="debate-node-author"
              role="button"
              tabindex="0"
              :aria-pressed="isAuthorSelected ? 'true' : 'false'"
              :aria-label="`Tác giả: ${authorBox.authors}`"
              @click="selectNode(AUTHOR_NODE_ID)"
              @keydown.enter.prevent="selectNode(AUTHOR_NODE_ID)"
              @keydown.space.prevent="selectNode(AUTHOR_NODE_ID)"
            >
              <title>{{ authorBox.authors }}{{ authorBox.era ? ` — ${authorBox.era}` : "" }}</title>
              <rect
                :x="authorBox.x"
                :y="authorBox.y"
                :width="authorBox.w"
                :height="authorBox.h"
                rx="10"
                fill="#a62b1a"
                :stroke="isAuthorSelected ? '#fffaf0' : 'var(--read-accent, #f3c95b)'"
                :stroke-width="isAuthorSelected ? '2.6' : '1.6'"
              />
              <text
                :x="authorBox.cx"
                :y="authorBox.titleY"
                text-anchor="middle"
                font-size="12.5"
                font-weight="700"
                fill="#fffaf0"
              >
                <tspan
                  v-for="(ln, li) in authorBox.titleLines"
                  :key="'au-' + li"
                  :x="authorBox.cx"
                  :dy="li === 0 ? 0 : 16"
                >
                  {{ ln }}
                </tspan>
              </text>
              <text
                v-if="authorBox.subtitleLines.length"
                :x="authorBox.cx"
                :y="authorBox.subtitleY"
                text-anchor="middle"
                font-size="10.8"
                fill="#fffaf0"
                fill-opacity="0.92"
              >
                <tspan v-for="(ln, li) in authorBox.subtitleLines" :key="'er-' + li" :x="authorBox.cx">{{ ln }}</tspan>
              </text>
            </g>

            <!-- Các nút luận điểm -->
            <g
              v-for="n in claimBoxes"
              :key="n.id"
              class="ck12-dg-node"
              :data-test="`debate-node-${n.id}`"
              role="button"
              tabindex="0"
              :aria-pressed="selectedNodeId === n.id ? 'true' : 'false'"
              :aria-label="`${n.typeLabel}: ${n.statement}`"
              @click="selectNode(n.id)"
              @keydown.enter.prevent="selectNode(n.id)"
              @keydown.space.prevent="selectNode(n.id)"
            >
              <title>{{ n.typeLabel }}: {{ n.statement }}</title>
              <rect
                :x="n.x"
                :y="n.y"
                :width="n.w"
                :height="n.h"
                rx="10"
                fill="var(--read-surface-elevated, #241c15)"
                :stroke="selectedNodeId === n.id ? 'var(--read-vermilion, #d94832)' : 'var(--read-border-strong, rgba(243, 201, 91, 0.46))'"
                :stroke-width="selectedNodeId === n.id ? '2.6' : '1.4'"
              />
              <text
                :x="n.cx"
                :y="n.y + 21"
                text-anchor="middle"
                font-size="10.2"
                font-weight="700"
                :fill="selectedNodeId === n.id ? 'var(--read-vermilion-text, #ff7862)' : 'var(--read-accent, #f3c95b)'"
              >
                {{ n.typeLabel }}
              </text>
              <text
                :x="n.cx"
                :y="n.y + (n.lines.length > 1 ? 42 : 49)"
                text-anchor="middle"
                font-size="11.2"
                fill="var(--read-heading, #fffaf0)"
              >
                <tspan
                  v-for="(ln, li) in n.lines"
                  :key="`${n.id}-l-${li}`"
                  :x="n.cx"
                  :dy="li === 0 ? 0 : 15"
                >
                  {{ ln }}
                </tspan>
              </text>
            </g>
          </g>

          <!-- Nhãn cạnh vẽ sau nút để không bao giờ bị ô chữ nhật che khuất -->
          <g class="ck12-dg-edge-labels">
            <g
              v-for="e in edgeItems.filter((item) => item.label)"
              :key="'lbl-' + e.key"
              class="ck12-dg-edge-label"
            >
              <title v-if="e.rationale">{{ e.label }}: {{ e.rationale }}</title>
              <rect
                :x="e.lx - e.labelW / 2"
                :y="e.ly - 10"
                :width="e.labelW"
                height="20"
                rx="5"
                fill="var(--read-bg-soft, #15110d)"
                stroke="var(--read-border, rgba(243, 201, 91, 0.22))"
                stroke-width="1"
              />
              <text
                :x="e.lx"
                :y="e.ly + 4"
                text-anchor="middle"
                font-size="10.5"
                font-weight="600"
                :fill="e.inferred ? 'var(--read-text-dim, #baa78b)' : 'var(--read-han, #f3c95b)'"
              >
                {{ e.label }}
              </text>
            </g>
          </g>
        </svg>

        <div class="ck12-dg-legend">
          <span class="ck12-dg-legend-item">
            <span class="ck12-dg-line-solid" aria-hidden="true"></span>
            Liên kết tường minh
          </span>
          <span class="ck12-dg-legend-item">
            <span class="ck12-dg-line-dashed" aria-hidden="true"></span>
            Thứ tự lập luận (suy diễn)
          </span>
        </div>
      </div>

      <!-- Ngăn soi chi tiết nút đang chọn -->
      <div v-if="isAuthorSelected" class="ck12-dg-detail" data-test="debate-detail-panel">
        <div class="ck12-dg-detail-head">
          <span class="ck12-dg-role-badge">Tác giả &amp; bối cảnh</span>
          <strong>{{ authorBox.authors }}</strong>
          <span v-if="authorBox.era" class="ck12-dg-era">· {{ authorBox.era }}</span>
        </div>
        <p v-if="authorNodeData.foundational_axioms_vi">
          <b>Tiên đề đặt nền:</b> {{ cleanText(authorNodeData.foundational_axioms_vi) }}
        </p>
        <p v-if="authorNodeData.polemical_target_vi">
          <b>Mục tiêu phản biện:</b> {{ cleanText(authorNodeData.polemical_target_vi) }}
        </p>
      </div>

      <div v-else-if="selectedClaim" class="ck12-dg-detail" data-test="debate-detail-panel">
        <div class="ck12-dg-detail-head">
          <span class="ck12-dg-role-badge">{{ selectedClaim.typeLabel }}</span>
          <code v-if="props.showWorkPackages" class="ck12-dg-id">{{ selectedClaim.id }}</code>
        </div>
        <p class="ck12-dg-statement">{{ selectedClaim.statement }}</p>
        <ul v-if="selectedNodeEdges.length" class="ck12-dg-rel-list">
          <li v-for="e in selectedNodeEdges" :key="'rel-' + e.key">
            <span class="ck12-dg-rel-kind" :class="{ inferred: e.inferred }">
              {{ e.label || (e.inferred ? "Thứ tự lập luận" : "Liên kết") }}
            </span>
            <span v-if="e.fromId === selectedClaim.id">→ {{ e.toLabel }}</span>
            <span v-else>← {{ e.fromLabel }}</span>
            <span v-if="e.rationale" class="ck12-dg-rationale">· {{ e.rationale }}</span>
          </li>
        </ul>
      </div>

      <!-- Nguồn trích dẫn công cộng -->
      <div v-if="citations.length" class="ck12-dg-cites" data-test="debate-citations">
        <h5>Nguồn trích dẫn &amp; giấy phép</h5>
        <ul class="ck12-dg-cite-list">
          <li v-for="(cit, idx) in citations" :key="idx" class="ck12-dg-cite-item">
            <div class="ck12-dg-cite-top">
              <strong v-if="cit.title_zh" lang="zh-Hant" class="ck12-dg-han">{{ cit.title_zh }}</strong>
              <span v-if="cit.source_license_spdx" class="ck12-dg-lic">
                {{ cleanLicense(cit.source_license_spdx) }}
              </span>
            </div>
            <blockquote v-if="cit.source_quote_zh" lang="zh-Hant" class="ck12-dg-quote">
              {{ cit.source_quote_zh }}
            </blockquote>
            <p v-if="cit.source_note_vi" class="ck12-dg-sub">{{ cleanText(cit.source_note_vi) }}</p>
            <div class="ck12-dg-cite-foot">
              <a
                v-if="safeExternalUrl(cit.primary_source_url)"
                :href="safeExternalUrl(cit.primary_source_url)"
                target="_blank"
                rel="noopener noreferrer"
                class="ck12-dg-link"
              >
                Xem nguồn nguyên bản công cộng ↗
              </a>
              <code v-if="props.showWorkPackages && cit.cts_urn" class="ck12-dg-urn">{{ cit.cts_urn }}</code>
            </div>
          </li>
        </ul>
      </div>
    </template>
  </section>
</template>

<style scoped>
.ck12-dg {
  display: grid;
  gap: 12px;
  padding: 16px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  border-radius: 10px;
  background: var(--read-surface, #1b1510);
  color: var(--read-text, #efe5d4);
}
.ck12-dg-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 8px;
  align-items: flex-start;
}
.ck12-dg-head h4 {
  margin: 0 0 4px;
  color: var(--read-accent, #f3c95b);
  font-size: 1rem;
}
.ck12-dg-sub {
  margin: 0;
  color: var(--read-text-dim, #baa78b);
  font-size: 0.87rem;
  line-height: 1.5;
}
.ck12-dg-inferred-pill {
  padding: 2px 8px;
  border-radius: 4px;
  background: var(--read-btn-bg, #f0c24b);
  color: var(--read-btn-fg, #140f0a);
  font-size: 0.75rem;
  font-weight: 700;
}
.ck12-dg-err {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin: 0;
  color: var(--read-vermilion-text, #ff7862);
  font-weight: 600;
  font-size: 0.88rem;
}
.ck12-dg-retry {
  min-height: 32px;
  padding: 4px 10px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  border-radius: 6px;
  background: var(--read-surface-elevated, #241c15);
  color: var(--read-heading, #fffaf0);
  cursor: pointer;
  font-size: 0.82rem;
}

.ck12-dg-canvas-wrap {
  display: grid;
  gap: 8px;
}
.ck12-dg-svg {
  width: 100%;
  max-width: 880px;
  height: auto;
  display: block;
}
.ck12-dg-edge-labels {
  pointer-events: none;
}
.ck12-dg-node {
  cursor: pointer;
}
.ck12-dg-node:focus-visible rect {
  outline: 2px solid var(--read-accent, #f3c95b);
  outline-offset: 2px;
}
.ck12-dg-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 14px;
  font-size: 0.8rem;
  color: var(--read-text-dim, #baa78b);
}
.ck12-dg-legend-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.ck12-dg-line-solid,
.ck12-dg-line-dashed {
  display: inline-block;
  width: 24px;
  height: 0;
}
.ck12-dg-line-solid {
  border-top: 2px solid var(--read-accent, #f3c95b);
}
.ck12-dg-line-dashed {
  border-top: 2px dashed var(--read-text-dim, #baa78b);
}

.ck12-dg-detail {
  display: grid;
  gap: 8px;
  padding: 12px 14px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  border-radius: 8px;
  background: var(--read-bg-soft, #15110d);
}
.ck12-dg-detail p {
  margin: 0;
  line-height: 1.55;
  color: var(--read-text, #efe5d4);
}
.ck12-dg-detail-head {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.ck12-dg-role-badge {
  padding: 2px 8px;
  border-radius: 4px;
  background: #a62b1a;
  color: #fffaf0;
  font-size: 0.74rem;
  font-weight: 700;
}
.ck12-dg-era,
.ck12-dg-id {
  font-size: 0.8rem;
  color: var(--read-text-dim, #baa78b);
}
.ck12-dg-statement {
  font-size: 0.92rem;
}
.ck12-dg-rel-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.ck12-dg-rel-list li {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 5px;
  font-size: 0.8rem;
  color: var(--read-text-soft, #dfd1ba);
}
.ck12-dg-rel-kind {
  padding: 1px 6px;
  border-radius: 4px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  color: var(--read-accent, #f3c95b);
  font-size: 0.72rem;
  font-weight: 600;
  white-space: nowrap;
  flex-shrink: 0;
}
.ck12-dg-rel-kind.inferred {
  border-style: dashed;
  color: var(--read-text-dim, #baa78b);
}
.ck12-dg-rationale {
  color: var(--read-text-dim, #baa78b);
  font-size: 0.78rem;
}

.ck12-dg-cites {
  display: grid;
  gap: 8px;
  padding-top: 8px;
  border-top: 1px dashed var(--read-border, rgba(243, 201, 91, 0.22));
}
.ck12-dg-cites h5 {
  margin: 0;
  font-size: 0.9rem;
  color: var(--read-heading, #fffaf0);
}
.ck12-dg-cite-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  gap: 8px;
}
.ck12-dg-cite-item {
  display: grid;
  gap: 5px;
  padding: 10px 12px;
  border-radius: 8px;
  background: var(--read-cite-bg, rgba(243, 201, 91, 0.11));
  border-left: 3px solid var(--read-cite-accent, #e2b448);
}
.ck12-dg-cite-top {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}
.ck12-dg-han {
  color: var(--read-han, #f3c95b);
  font-size: 0.98rem;
}
.ck12-dg-lic {
  padding: 1px 7px;
  border-radius: 4px;
  background: var(--read-btn-bg, #f0c24b);
  color: var(--read-btn-fg, #140f0a);
  font-size: 0.72rem;
  font-weight: 700;
}
.ck12-dg-quote {
  margin: 0;
  color: var(--read-heading, #fffaf0);
  font-size: 0.92rem;
  line-height: 1.5;
}
.ck12-dg-cite-foot {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
}
.ck12-dg-link {
  color: var(--read-link, #f3c95b);
  font-size: 0.82rem;
  font-weight: 600;
  text-decoration: underline;
}
.ck12-dg-urn {
  font-size: 0.74rem;
  color: var(--read-text-dim, #baa78b);
}
</style>
