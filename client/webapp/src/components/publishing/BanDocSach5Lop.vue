<script setup>
/**
 * BanDocSach5Lop — Bàn đọc sách cổ 5 lớp, tương thích kép:
 *   1) Ưu tiên dữ liệu `layout.five_layer` từ máy chủ (PR #151).
 *   2) Dự phòng tự khâu câu cổ văn từ `layout.regions` theo dấu `。！？；`,
 *      bỏ lặp lời bình trùng nhau giữa các dòng liền kề, và tự đo mức trùng
 *      phiên âm Hán-Việt (>= 70%) để gắn cảnh báo trung thực.
 */
import { computed, ref } from "vue";

const props = defineProps({
  layout: { type: Object, default: null },
  bookId: { type: String, default: "" },
  pageNum: { type: Number, default: 1 },
  pageImageUrl: { type: String, default: "" },
});

const emit = defineEmits(["select-source-line"]);

const activePassageId = ref(null);
const visibleLayers = ref({
  1: true,
  2: true,
  3: true,
  4: true,
  5: true,
});

const LAYER_TOGGLES = [
  { id: 1, label: "1 · Chữ Hán gốc" },
  { id: 2, label: "2 · Âm Hán-Việt" },
  { id: 3, label: "3 · Dịch nghĩa" },
  { id: 4, label: "4 · Từ điển & Quy luật" },
  { id: 5, label: "5 · Liên hệ hiện đại" },
];

const IGNORED_REGION_TYPES = new Set(["page_header", "page_footer", "page_number"]);
const CJK_RE = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]/;
const SENTENCE_SPLIT_RE = /([^。！？；]*[。！？；]+[」』”’）)]*|[^。！？；]+$)/g;
const LEADING_CLOSERS_RE = /^([」』”’）)]+)(.*)$/;
const SENTENCE_END_RE = /[。！？；][」』”’）)]*$/;
const VI_SENTENCE_SPLIT_RE = /(?<=[.!?。！？；])\s+/;

function toggleLayer(id) {
  visibleLayers.value = {
    ...visibleLayers.value,
    [id]: !visibleLayers.value[id],
  };
}

function normalizeHanSpacing(text) {
  return String(text || "")
    .replace(/\r?\n+/g, "")
    .replace(/([\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff，。！？；：、（）「」『』])\s+(?=[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff，。！？；：、（）「」『』])/g, "$1")
    .trim();
}

function normalizeCompare(text) {
  return String(text || "")
    .toLowerCase()
    .replace(/\s+/g, " ")
    .trim();
}

function dedupeConsecutive(parts) {
  const out = [];
  let prevNorm = "";
  for (const raw of parts) {
    const clean = String(raw || "").trim();
    if (!clean) continue;
    const norm = normalizeCompare(clean);
    if (!norm || norm === prevNorm) continue;
    out.push(clean);
    prevNorm = norm;
  }
  return out;
}

function tokenizeVi(text) {
  return String(text || "")
    .toLowerCase()
    .replace(/[-_·.,;:!?。！？；，、()（）[\]「」『』“”"'/]+/g, " ")
    .split(/\s+/)
    .filter(Boolean);
}

function computeTransliterationOverlap(layer2, layer3) {
  const hvTokens = tokenizeVi(layer2);
  const viTokens = tokenizeVi(layer3);
  if (!hvTokens.length || !viTokens.length) return 0;
  const hvSet = new Set(hvTokens);
  let matched = 0;
  for (const tok of viTokens) {
    if (hvSet.has(tok)) matched += 1;
  }
  return Number((matched / viTokens.length).toFixed(3));
}

function hasResidualCjk(text) {
  return CJK_RE.test(String(text || ""));
}

function extractLineHanViet(line) {
  return String(
    line?.am_han_viet ||
      line?.han_viet ||
      line?.transliteration ||
      line?.translation?.am_han_viet ||
      line?.translation?.han_viet ||
      line?.translation?.transliteration ||
      ""
  ).trim();
}

function resolveSourceLocation(regionId, sourceLineIds) {
  const regions = props.layout?.regions || [];
  const lineIdSet = new Set(Array.isArray(sourceLineIds) ? sourceLineIds : []);
  let regionIdx = -1;
  let lineIdx = 0;

  if (regionId) {
    regionIdx = regions.findIndex((r) => r?.region_id === regionId);
  }
  if (regionIdx === -1 && lineIdSet.size > 0) {
    regionIdx = regions.findIndex((r) =>
      (r?.lines || []).some((l) => lineIdSet.has(l?.line_id))
    );
  }
  if (regionIdx >= 0) {
    const lines = regions[regionIdx]?.lines || [];
    const foundLine = lines.findIndex((l) => lineIdSet.has(l?.line_id));
    if (foundLine >= 0) lineIdx = foundLine;
  } else {
    regionIdx = 0;
  }

  return {
    regionIdx,
    lineIdx,
    regionId: regionId || regions[regionIdx]?.region_id || "",
    sourceLineIds: Array.isArray(sourceLineIds) ? sourceLineIds : [],
  };
}

function splitByCount(text, count) {
  const clean = String(text || "").trim();
  if (!clean || count <= 1) return [clean];
  const parts = clean.split(VI_SENTENCE_SPLIT_RE).map((s) => s.trim()).filter(Boolean);
  if (parts.length === count) return parts;
  // Không đủ căn cứ chia tách: gắn trọn vào vế đầu để tránh lặp văn bản.
  const out = [clean];
  for (let i = 1; i < count; i += 1) out.push("");
  return out;
}

function stitchFallbackPassages(regions) {
  const passages = [];
  let seq = 0;

  regions.forEach((region, regionIdx) => {
    if (!region || IGNORED_REGION_TYPES.has(region.type)) return;
    const lines = region.lines || [];
    if (!lines.length) return;

    let buf = null;
    let lastRegionViNorm = "";
    let lastRegionPassage = null;

    const flush = () => {
      if (!buf) return;
      const layer1 = normalizeHanSpacing(buf.hanParts.join(""));
      const layer2 = dedupeConsecutive(buf.hvParts).join(" ");
      let layer3 = dedupeConsecutive(buf.viParts).join(" ");
      if (!layer1 && !layer3) {
        buf = null;
        return;
      }
      seq += 1;
      const computedOverlap = computeTransliterationOverlap(layer2, layer3);
      const overlap =
        buf.explicitOverlap !== null ? buf.explicitOverlap : computedOverlap;
      const isTranslit = Boolean(
        buf.explicitTranslit ||
          overlap >= 0.7
      );
      const codes = new Set(buf.qualityCodes);

      // Khử lặp lời bình giữa 2 câu riêng biệt đứng liền kề trong cùng region
      const viNorm = normalizeCompare(layer3);
      let isRepeatedCommentary = false;
      if (viNorm && lastRegionViNorm && viNorm === lastRegionViNorm) {
        layer3 = "";
        isRepeatedCommentary = true;
        codes.add("repeated_commentary");
      } else if (viNorm) {
        lastRegionViNorm = viNorm;
      }

      if (isTranslit) codes.add("transliteration_only");
      if (layer3 && hasResidualCjk(layer3)) codes.add("residual_cjk");
      if (!layer3 && !isRepeatedCommentary) codes.add("missing_translation");

      const passage = {
        passage_id: `fallback-${region.region_id || regionIdx}-${seq}`,
        region_id: region.region_id || `r-${regionIdx}`,
        regionIdx,
        lineIdx: buf.firstLineIdx,
        source_line_ids: buf.sourceLineIds,
        layer1_han_co: layer1,
        layer2_am_han_viet: layer2,
        layer3_dich_nghia_vi: layer3,
        layer4_terms: [],
        layer4_rule: "",
        layer5_modern: "",
        is_transliteration_only: isTranslit,
        is_repeated_commentary: isRepeatedCommentary,
        transliteration_overlap: overlap,
        quality_codes: Array.from(codes),
        is_clean_translation: Boolean(
          layer3 &&
            !isTranslit &&
            !isRepeatedCommentary &&
            !hasResidualCjk(layer3)
        ),
        isFallback: true,
      };
      passages.push(passage);
      lastRegionPassage = passage;
      buf = null;
    };

    const ensureBuf = (lineIdx) => {
      if (!buf) {
        buf = {
          hanParts: [],
          hvParts: [],
          viParts: [],
          sourceLineIds: [],
          firstLineIdx: lineIdx,
          explicitOverlap: null,
          explicitTranslit: false,
          qualityCodes: [],
        };
      }
    };

    lines.forEach((line, lineIdx) => {
      const rawHan = String(line?.source_text || "").trim();
      const rawHv = extractLineHanViet(line);
      const rawVi = String(line?.translation?.text_vi || "").trim();
      if (!rawHan && !rawVi) return;

      const segments = rawHan ? rawHan.match(SENTENCE_SPLIT_RE) || [rawHan] : [""];
      const cleanSegs = segments.map((s) => s.trim()).filter(Boolean);
      const activeSegs = cleanSegs.length ? cleanSegs : [""];
      const hvSegs = splitByCount(rawHv, activeSegs.length);
      const viSegs = splitByCount(rawVi, activeSegs.length);

      activeSegs.forEach((rawSeg, segIdx) => {
        let seg = rawSeg;
        // Nếu dòng mới bắt đầu bằng dấu ngoặc đóng (」』”’）)) sau câu vừa kết thúc, gắn vào câu trước
        if (!buf && lastRegionPassage && seg) {
          const m = seg.match(LEADING_CLOSERS_RE);
          if (m) {
            lastRegionPassage.layer1_han_co = normalizeHanSpacing(
              `${lastRegionPassage.layer1_han_co}${m[1]}`
            );
            if (line?.line_id && !lastRegionPassage.source_line_ids.includes(line.line_id)) {
              lastRegionPassage.source_line_ids.push(line.line_id);
            }
            seg = m[2].trim();
            if (!seg && !viSegs[segIdx] && !hvSegs[segIdx]) {
              return;
            }
          }
        }

        ensureBuf(lineIdx);
        if (seg) buf.hanParts.push(seg);
        if (hvSegs[segIdx]) buf.hvParts.push(hvSegs[segIdx]);
        if (viSegs[segIdx]) buf.viParts.push(viSegs[segIdx]);
        if (line?.line_id && !buf.sourceLineIds.includes(line.line_id)) {
          buf.sourceLineIds.push(line.line_id);
        }
        if (
          typeof line?.translation?.transliteration_overlap === "number" &&
          (buf.explicitOverlap === null ||
            line.translation.transliteration_overlap > buf.explicitOverlap)
        ) {
          buf.explicitOverlap = line.translation.transliteration_overlap;
        }
        if (
          typeof line?.transliteration_overlap === "number" &&
          (buf.explicitOverlap === null ||
            line.transliteration_overlap > buf.explicitOverlap)
        ) {
          buf.explicitOverlap = line.transliteration_overlap;
        }
        if (
          line?.translation?.is_transliteration_only ||
          line?.is_transliteration_only
        ) {
          buf.explicitTranslit = true;
        }
        const codes = line?.translation?.quality_codes || line?.quality_codes || [];
        if (Array.isArray(codes)) {
          buf.qualityCodes.push(...codes);
        }
        if (SENTENCE_END_RE.test(seg)) {
          flush();
        }
      });
    });

    flush();
  });

  return passages;
}

const hasServerFiveLayer = computed(() =>
  Boolean(props.layout?.five_layer?.passages?.length)
);

const passages = computed(() => {
  if (hasServerFiveLayer.value) {
    return props.layout.five_layer.passages.map((p, idx) => {
      const loc = resolveSourceLocation(p.region_id, p.source_line_ids);
      const layer1 = p.han_co_text ?? p.layer1_han_co ?? "";
      const layer2 = p.am_han_viet ?? p.layer2_am_han_viet ?? "";
      const layer3 = p.vi_text ?? p.layer3_dich_nghia_vi ?? "";
      const overlap =
        typeof p.transliteration_overlap === "number"
          ? p.transliteration_overlap
          : computeTransliterationOverlap(layer2, layer3);
      const isTranslit = Boolean(p.is_transliteration_only || overlap >= 0.7);
      const codes = Array.isArray(p.quality_codes) ? p.quality_codes : [];
      const hasCjkLeft = Boolean(layer3 && hasResidualCjk(layer3));
      const isRepeated =
        codes.includes("repeated_commentary") ||
        codes.includes("DUPLICATE_COMMENTARY");
      return {
        ...p,
        passage_id: p.passage_id || `srv-${idx + 1}`,
        regionIdx: loc.regionIdx,
        lineIdx: loc.lineIdx,
        region_id: loc.regionId,
        source_line_ids: loc.sourceLineIds,
        layer1_han_co: layer1,
        layer2_am_han_viet: layer2,
        layer3_dich_nghia_vi: layer3,
        layer4_terms: Array.isArray(p.layer4_terms) ? p.layer4_terms : [],
        is_transliteration_only: isTranslit,
        is_repeated_commentary: isRepeated,
        transliteration_overlap: overlap,
        quality_codes: codes,
        is_clean_translation:
          typeof p.is_clean_translation === "boolean"
            ? p.is_clean_translation && !isTranslit && !hasCjkLeft && !isRepeated
            : Boolean(layer3 && !isTranslit && !hasCjkLeft && !isRepeated),
        isFallback: false,
      };
    });
  }
  return stitchFallbackPassages(props.layout?.regions || []);
});

const suaHanApplied = computed(() => {
  const raw = props.layout?.five_layer?.sua_han_applied;
  if (typeof raw === "number") return raw;
  return raw ? 1 : 0;
});

const summary = computed(() => {
  const srv = props.layout?.five_layer?.summary;
  const computedClean = passages.value.filter((p) => p.is_clean_translation).length;
  const computedWarnings = passages.value.filter((p) => p.is_transliteration_only).length;
  if (hasServerFiveLayer.value && srv) {
    const srvClean = typeof srv.clean_passages === "number" ? srv.clean_passages : computedClean;
    const srvWarn =
      typeof srv.transliteration_warnings === "number"
        ? srv.transliteration_warnings
        : computedWarnings;
    return {
      total_passages: srv.total_passages ?? passages.value.length,
      clean_passages: Math.min(srvClean, computedClean),
      transliteration_warnings: Math.max(srvWarn, computedWarnings),
    };
  }
  return {
    total_passages: passages.value.length,
    clean_passages: computedClean,
    transliteration_warnings: computedWarnings,
  };
});

function formatOverlapPct(val) {
  if (typeof val !== "number" || !Number.isFinite(val) || val <= 0) return "";
  return `${Math.round(val * 100)}%`;
}

function statusChip(passage) {
  if (passage.is_transliteration_only) {
    return { label: "Cần dịch nghĩa", tone: "warn" };
  }
  if (passage.is_repeated_commentary) {
    return { label: "Trùng lời bình", tone: "warn" };
  }
  if (!passage.layer3_dich_nghia_vi) {
    return { label: "Chưa dịch", tone: "muted" };
  }
  if (hasResidualCjk(passage.layer3_dich_nghia_vi)) {
    return { label: "Còn chữ Hán", tone: "warn" };
  }
  if (passage.is_clean_translation) {
    return { label: "Câu sạch", tone: "clean" };
  }
  return { label: "Cần rà soát", tone: "muted" };
}

function onSelectSource(passage) {
  activePassageId.value = passage.passage_id;
  emit("select-source-line", {
    regionIdx: passage.regionIdx,
    lineIdx: passage.lineIdx,
    regionId: passage.region_id,
    sourceLineIds: passage.source_line_ids,
  });
}
</script>

<template>
  <section class="b5-root reading-surface" :data-book-id="bookId || undefined">
    <!-- Thanh tóm tắt & bật/tắt 5 lớp đọc -->
    <div class="b5-topbar">
      <div class="b5-summary" aria-label="Tóm tắt chất lượng trang đọc">
        <span class="b5-stat">
          <strong class="b5-num">{{ summary.total_passages }}</strong> câu đã khâu
        </span>
        <span class="b5-stat b5-stat-clean">
          <strong class="b5-num">{{ summary.clean_passages }}</strong> câu sạch
        </span>
        <span
          v-if="summary.transliteration_warnings > 0"
          class="b5-stat b5-stat-warn"
        >
          <strong class="b5-num">{{ summary.transliteration_warnings }}</strong> cảnh báo phiên âm
        </span>
        <span v-if="suaHanApplied > 0" class="b5-stat b5-stat-han">
          <strong class="b5-num">{{ suaHanApplied }}</strong> chỗ hiệu đính chữ Hán
        </span>
        <span class="b5-source-tag">
          {{ hasServerFiveLayer ? "Bản đọc 5 lớp từ máy chủ" : "Tự khâu từ dòng quét" }}
        </span>
      </div>

      <div class="b5-toggles" role="group" aria-label="Chọn lớp hiển thị">
        <button
          v-for="item in LAYER_TOGGLES"
          :key="item.id"
          type="button"
          class="b5-toggle"
          :class="{ active: visibleLayers[item.id] }"
          :aria-pressed="visibleLayers[item.id]"
          @click="toggleLayer(item.id)"
        >
          {{ item.label }}
        </button>
      </div>
    </div>

    <!-- Nội dung 2 cột: ảnh quét gốc + danh sách thẻ câu 5 lớp -->
    <div class="b5-body">
      <aside class="b5-scan-pane">
        <div class="b5-scan-head">
          <span>Ảnh trang gốc</span>
          <span class="b5-num">Trang {{ pageNum }}</span>
        </div>
        <div v-if="pageImageUrl" class="b5-scan-frame">
          <img
            :src="pageImageUrl"
            :alt="`Trang quét gốc số ${pageNum}`"
            class="b5-scan-img"
            loading="lazy"
          />
        </div>
        <div v-else class="b5-scan-empty">
          Chưa có ảnh quét cho trang {{ pageNum }}.
        </div>
      </aside>

      <div class="b5-passages">
        <div v-if="!passages.length" class="b5-empty">
          Trang này chưa có đoạn văn cổ nào để hiển thị 5 lớp.
        </div>

        <article
          v-for="(p, idx) in passages"
          :key="p.passage_id"
          class="b5-card"
          :class="{
            active: activePassageId === p.passage_id,
            warn: p.is_transliteration_only,
          }"
        >
          <header class="b5-card-head">
            <span class="b5-idx b5-num">#{{ idx + 1 }}</span>
            <span class="b5-chip" :class="`b5-chip-${statusChip(p).tone}`">
              {{ statusChip(p).label }}
            </span>
            <span v-if="p.region_id" class="b5-region-meta">
              {{ p.region_id }}
              <template v-if="p.source_line_ids?.length">
                · <span class="b5-num">{{ p.source_line_ids.length }}</span> dòng
              </template>
            </span>
            <button
              type="button"
              class="b5-jump-btn"
              @click="onSelectSource(p)"
              title="Nhảy tới đúng vùng và dòng chữ trên ảnh gốc"
            >
              Đối chiếu ảnh gốc
            </button>
          </header>

          <!-- Lớp 1: Chữ Hán gốc -->
          <div v-if="visibleLayers[1]" class="b5-layer b5-layer-1">
            <span class="b5-layer-label">1 · Chữ Hán gốc</span>
            <p class="b5-han-text" lang="zh-Hant">
              {{ p.layer1_han_co || "—" }}
            </p>
          </div>

          <!-- Lớp 2: Âm Hán-Việt -->
          <div v-if="visibleLayers[2]" class="b5-layer b5-layer-2">
            <span class="b5-layer-label">2 · Âm Hán-Việt</span>
            <p v-if="p.layer2_am_han_viet" class="b5-hv-text">
              {{ p.layer2_am_han_viet }}
            </p>
            <p v-else class="b5-muted">Chưa có âm Hán-Việt cho câu này.</p>
          </div>

          <!-- Lớp 3: Dịch nghĩa -->
          <div v-if="visibleLayers[3]" class="b5-layer b5-layer-3">
            <span class="b5-layer-label">3 · Dịch nghĩa</span>
            <div v-if="p.is_transliteration_only" class="b5-translit-alert" role="alert">
              <span>Đang hiện âm Hán-Việt — cần bản dịch nghĩa</span>
              <span v-if="formatOverlapPct(p.transliteration_overlap)" class="b5-num b5-overlap">
                trùng {{ formatOverlapPct(p.transliteration_overlap) }}
              </span>
            </div>
            <p v-if="p.layer3_dich_nghia_vi" class="b5-vi-text">
              {{ p.layer3_dich_nghia_vi }}
            </p>
            <p v-else-if="p.is_repeated_commentary" class="b5-repeat-note">
              Lời bình trùng câu ngay trên — cần tách ý dịch riêng
            </p>
            <p v-else class="b5-muted">Chưa có bản dịch tiếng Việt.</p>
          </div>

          <!-- Lớp 4: Từ điển & Quy luật -->
          <div
            v-if="visibleLayers[4] && (p.layer4_terms?.length || p.layer4_rule)"
            class="b5-layer b5-layer-4"
          >
            <span class="b5-layer-label">4 · Từ điển & Quy luật</span>

            <div v-if="p.layer4_terms?.length" class="b5-table-wrap">
              <table class="b5-term-table">
                <thead>
                  <tr>
                    <th>Chữ Hán cổ</th>
                    <th>Hán hiện đại & bẫy dễ nhầm</th>
                    <th>Hán-Việt</th>
                    <th>Giải nghĩa chuyên môn</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(term, ti) in p.layer4_terms"
                    :key="`${p.passage_id}-t-${ti}`"
                    :title="term.source_urn ? `Nguồn: ${term.source_urn}` : undefined"
                  >
                    <td class="b5-term-han">{{ term.han_co || "—" }}</td>
                    <td class="b5-term-modern">{{ term.han_thuong || "—" }}</td>
                    <td class="b5-term-hv">{{ term.viet || "—" }}</td>
                    <td class="b5-term-desc">
                      {{ term.giai_nghia || "—" }}
                      <span v-if="term.source_urn" class="b5-term-urn">
                        ({{ term.source_urn }})
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>

            <blockquote v-if="p.layer4_rule" class="b5-rule-box">
              <strong>Quy luật:</strong> {{ p.layer4_rule }}
            </blockquote>
          </div>

          <!-- Lớp 5: Liên hệ hiện đại (đọc đồng dạng, không đoán vận) -->
          <div v-if="visibleLayers[5] && p.layer5_modern" class="b5-layer b5-layer-5">
            <span class="b5-layer-label">5 · Liên hệ hiện đại (đọc đồng dạng)</span>
            <p class="b5-modern-text">{{ p.layer5_modern }}</p>
          </div>
        </article>
      </div>
    </div>
  </section>
</template>

<style scoped>
.b5-root {
  display: flex;
  flex-direction: column;
  flex: 1;
  min-height: 0;
  overflow: hidden;
  background: var(--read-bg, #1d1813);
  color: var(--read-text, #e9dcc6);
}

.b5-num {
  font-variant-numeric: tabular-nums;
}

.b5-topbar {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  padding: 0.75rem 1.1rem;
  background: var(--read-bg-soft, #241d16);
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  flex-shrink: 0;
}

.b5-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.55rem 0.9rem;
  font-size: 0.82rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
}

.b5-stat strong {
  color: var(--read-heading, #f3e6c8);
}

.b5-stat-clean strong {
  color: var(--read-note-accent, #a9c8a0);
}

.b5-stat-warn {
  color: var(--read-vermilion-text);
}

.b5-stat-warn strong {
  color: var(--read-vermilion-text);
}

.b5-stat-han strong {
  color: var(--read-han, #d9b977);
}

.b5-source-tag {
  margin-left: auto;
  padding: 0.16rem 0.55rem;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
  color: var(--read-cite-accent, #d9b977);
  font-size: 0.72rem;
}

.b5-toggles {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.b5-toggle {
  padding: 0.34rem 0.72rem;
  border-radius: 6px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  background: transparent;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  font-size: 0.79rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 0.16s ease, border-color 0.16s ease, color 0.16s ease;
}

.b5-toggle:hover {
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
}

.b5-toggle.active {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.14));
  border-color: var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}

/* 2 cột đáp ứng */
.b5-body {
  flex: 1;
  min-height: 0;
  display: grid;
  grid-template-columns: minmax(260px, 0.85fr) minmax(0, 1.35fr);
  gap: 0;
  overflow: hidden;
}

.b5-scan-pane {
  display: flex;
  flex-direction: column;
  min-height: 0;
  padding: 0.9rem 1rem;
  background: var(--read-bg-soft, #241d16);
  border-right: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  overflow-y: auto;
}

.b5-scan-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.65rem;
  font-size: 0.78rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
  letter-spacing: 0.03em;
  position: sticky;
  top: 0;
  background: var(--read-bg-soft, #241d16);
  padding: 0.2rem 0 0.45rem;
  z-index: 2;
}

.b5-scan-frame {
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
  overflow: hidden;
  background: #efe7d5;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
}

.b5-scan-img {
  display: block;
  width: 100%;
  height: auto;
}

.b5-scan-empty {
  padding: 2rem 1rem;
  text-align: center;
  border: 1px dashed var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 8px;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
  font-size: 0.85rem;
}

/* Cột thẻ câu 5 lớp */
.b5-passages {
  overflow-y: auto;
  padding: 1rem 1.25rem 2rem;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.b5-empty {
  padding: 2.5rem 1.25rem;
  text-align: center;
  border: 1px dashed var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 10px;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
}

.b5-card {
  background: var(--read-surface, #221b14);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 10px;
  padding: 0.95rem 1.15rem;
  display: flex;
  flex-direction: column;
  gap: 0.72rem;
  transition: border-color 0.16s ease, box-shadow 0.16s ease;
}

.b5-card:hover {
  border-color: var(--read-rule, #c9a14a);
}

.b5-card.active {
  border-color: var(--accent-gold, #e8c95a);
  box-shadow: 0 0 0 1px rgba(232, 201, 90, 0.3);
}

.b5-card.warn {
  border-left: 3px solid var(--read-vermilion);
}

.b5-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  padding-bottom: 0.45rem;
  border-bottom: 1px solid var(--read-border);
}

.b5-idx {
  font-size: 0.76rem;
  font-weight: 700;
  color: var(--read-rule, #c9a14a);
}

.b5-chip {
  font-size: 0.7rem;
  font-weight: 600;
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  border: 1px solid transparent;
}

.b5-chip-clean {
  background: var(--read-note-bg, rgba(141, 178, 148, 0.12));
  border-color: var(--read-jade);
  color: var(--read-note-accent, #a9c8a0);
}

.b5-chip-warn {
  background: var(--read-vermilion-soft);
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
}

.b5-chip-muted {
  background: var(--read-overlay-hover);
  border-color: var(--read-border);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.72));
}

.b5-region-meta {
  font-size: 0.72rem;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
}

.b5-jump-btn {
  margin-left: auto;
  padding: 0.24rem 0.6rem;
  border-radius: 5px;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
  color: var(--read-heading, #f3e6c8);
  font-size: 0.74rem;
  cursor: pointer;
  transition: background-color 0.16s ease, border-color 0.16s ease;
}

.b5-jump-btn:hover {
  background: var(--read-cite-bg);
  border-color: var(--read-rule, #c9a14a);
}

.b5-layer {
  display: flex;
  flex-direction: column;
  gap: 0.24rem;
}

.b5-layer-label {
  font-size: 0.69rem;
  letter-spacing: 0.05em;
  text-transform: uppercase;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
  font-weight: 600;
}

.b5-han-text {
  margin: 0;
  font-family: "Source Han Serif SC", "Noto Serif CJK SC", "Songti SC", serif;
  font-size: calc(1.22rem * var(--reading-scale, 1));
  line-height: 1.75;
  color: var(--read-han, #d9b977);
  letter-spacing: 0.04em;
}

.b5-hv-text {
  margin: 0;
  font-style: italic;
  font-size: calc(0.95rem * var(--reading-scale, 1));
  line-height: 1.65;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
}

.b5-vi-text {
  margin: 0;
  font-family: "Charter", "Iowan Old Style", "Georgia", "Noto Serif", serif;
  font-size: calc(1.02rem * var(--reading-scale, 1));
  line-height: 1.75;
  color: var(--read-text, #e9dcc6);
}

.b5-muted {
  margin: 0;
  font-size: 0.85rem;
  font-style: italic;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
}

.b5-translit-alert {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  align-self: flex-start;
  padding: 0.3rem 0.65rem;
  border-radius: 6px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.79rem;
  font-weight: 600;
}

.b5-repeat-note {
  margin: 0;
  display: inline-block;
  align-self: flex-start;
  padding: 0.26rem 0.6rem;
  border-radius: 6px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.08));
  color: var(--read-text-dim, rgba(233, 220, 198, 0.78));
  font-size: 0.82rem;
  font-style: italic;
}

.b5-overlap {
  padding: 0.06rem 0.4rem;
  border-radius: 4px;
  background: var(--read-vermilion-soft);
  font-size: 0.72rem;
}

/* Bảng 4 cột lớp 4 */
.b5-table-wrap {
  overflow-x: auto;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  border-radius: 6px;
}

.b5-term-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.82rem;
}

.b5-term-table th {
  text-align: left;
  padding: 0.42rem 0.6rem;
  background: var(--read-bg-soft, #241d16);
  color: var(--read-cite-accent, #d9b977);
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  font-weight: 600;
  white-space: nowrap;
}

.b5-term-table td {
  padding: 0.42rem 0.6rem;
  border-bottom: 1px solid var(--read-border);
  vertical-align: top;
  line-height: 1.5;
}

.b5-term-table tr:last-child td {
  border-bottom: none;
}

.b5-term-han {
  font-family: "Source Han Serif SC", "Noto Serif CJK SC", "Songti SC", serif;
  color: var(--read-han, #d9b977);
  font-size: 0.96rem;
  white-space: nowrap;
}

.b5-term-modern {
  font-family: "Source Han Serif SC", "Noto Serif CJK SC", "Songti SC", serif;
  color: var(--read-heading, #f3e6c8);
}

.b5-term-hv {
  font-weight: 600;
  color: var(--read-text, #e9dcc6);
  white-space: nowrap;
}

.b5-term-urn {
  display: inline-block;
  margin-left: 0.3rem;
  font-size: 0.72rem;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
}

.b5-rule-box {
  margin: 0.35rem 0 0;
  padding: 0.5rem 0.75rem;
  border-left: 3px solid var(--read-cite-accent, #d9b977);
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
  border-radius: 0 6px 6px 0;
  font-size: 0.86rem;
  line-height: 1.6;
  color: var(--read-text, #e9dcc6);
}

.b5-rule-box strong {
  color: var(--read-cite-accent, #d9b977);
}

/* Lớp 5 */
.b5-layer-5 {
  padding: 0.55rem 0.8rem;
  border-left: 3px solid var(--read-note-accent, #a9c8a0);
  background: var(--read-note-bg, rgba(141, 178, 148, 0.1));
  border-radius: 0 6px 6px 0;
}

.b5-modern-text {
  margin: 0;
  font-size: 0.9rem;
  line-height: 1.65;
  color: var(--read-text, #e9dcc6);
}

/* Màn hẹp <= 900px xếp dọc gọn */
@media (max-width: 900px) {
  .b5-body {
    grid-template-columns: 1fr;
    overflow-y: auto;
  }

  .b5-scan-pane {
    border-right: none;
    border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
    max-height: 46vh;
  }

  .b5-passages {
    overflow-y: visible;
    padding: 0.85rem;
  }

  .b5-source-tag {
    margin-left: 0;
  }
}
</style>

<style>
[data-reading="paper"] .b5-root .b5-stat-warn,
[data-reading="paper"] .b5-root .b5-stat-warn strong {
  color: var(--read-vermilion-text);
}

[data-reading="paper"] .b5-root .b5-chip-warn {
  background: #fbf0ec;
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
}

[data-reading="paper"] .b5-root .b5-translit-alert {
  background: #fbf0ec;
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
}

[data-reading="paper"] .b5-root .b5-overlap {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}

[data-reading="paper"] .b5-root .b5-repeat-note {
  background: #faf3e5;
  border-color: var(--read-border-strong);
  color: var(--read-han);
}
</style>
