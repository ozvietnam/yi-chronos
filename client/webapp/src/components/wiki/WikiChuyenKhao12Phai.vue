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

const loading = ref(false);
const error = ref("");
const overview = ref(null);
const selectedAxis = ref("ALL");
const selectedSchool = ref("ALL");
const selectedSlug = ref("");
const detail = ref(null);
const loadingDetail = ref(false);
const activeScenarioId = ref("");
const simResult = ref(null);
const simLoading = ref(false);
let detailReqSeq = 0;
let simReqSeq = 0;

const axes = computed(() => overview.value?.axes || []);
const allMonographs = computed(() => overview.value?.monographs || []);
const workPackages = computed(() => overview.value?.work_packages || []);
const metrics = computed(() => overview.value?.metrics || null);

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
  const gap = 560 / n;
  const isWave = detail.value?.image_schema?.schema_type === "PHASE_WAVE_12";
  return list.map((node, i) => ({
    index: i,
    cx: Math.round(40 + gap * i + gap / 2),
    cy: isWave ? Math.round(160 - 26 * Math.sin((i / Math.max(n - 1, 1)) * Math.PI)) : 148,
    label: String(node.label_vi || "").slice(0, 18),
    role: String(node.role || "").slice(0, 22),
  }));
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
          my: Math.round((a.cy + b.cy) / 2 - 12),
          label: String(v.label_vi || ""),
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
    my: a.cy - 12,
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

async function loadOverview() {
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/wiki-12-tang/overview");
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    overview.value = await r.json();
    const first = overview.value.monographs?.[0];
    if (first) await openMonograph(first.slug);
  } catch (e) {
    error.value = `Chưa tải được chuyên khảo 12 phái: ${e.message || e}`;
  } finally {
    loading.value = false;
  }
}

async function openMonograph(slug) {
  const seq = ++detailReqSeq;
  selectedSlug.value = slug;
  loadingDetail.value = true;
  simResult.value = null;
  activeScenarioId.value = "";
  try {
    const r = await fetch(`/api/wiki-12-tang/monographs/${encodeURIComponent(slug)}`);
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    const data = await r.json();
    if (seq !== detailReqSeq) return;
    detail.value = data;
    const firstSc = detail.value?.demo_scenarios?.[0];
    if (firstSc) await runScenario(firstSc);
  } catch (e) {
    if (seq !== detailReqSeq) return;
    error.value = `Chưa mở được chi tiết chuyên khảo: ${e.message || e}`;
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
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    const data = await r.json();
    if (seq !== simReqSeq) return;
    simResult.value = data;
  } catch (e) {
    if (seq !== simReqSeq) return;
    simResult.value = { tier: "TIER_3_SILENCE", silence_reason: String(e.message || e), tier1_cards: [], retired_atom_ids: [] };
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
            <span class="ck12-mono-title">{{ m.title_vi }}</span>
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
          <div class="ck12-kicker">
            <span>{{ detail.school_label_vi }}</span>
            <span>· {{ detail.source_license_spdx }}</span>
            <span v-if="detail.is_diamond_complete" class="ck12-badge-diamond">Chuẩn Kim Cương 12 tầng</span>
          </div>
          <h3>{{ detail.title_vi }}</h3>
          <p class="ck12-summary">{{ detail.summary_vi }}</p>
          <blockquote v-if="detail.source_quote_zh" class="ck12-quote">
            <span lang="zh-Hant" class="ck12-han">{{ detail.source_quote_zh }}</span>
            <cite>{{ detail.title_zh }} — {{ detail.cts_urn }}</cite>
          </blockquote>
        </div>

        <!-- Phần 2: Bối cảnh, Giải nén chữ cổ & Từ điển 4 cột -->
        <div v-if="detail.author_context" class="ck12-card">
          <h4>Bối cảnh lịch sử &amp; điều người xưa đang phản biện</h4>
          <p><b>Thời kỳ &amp; tác giả:</b> {{ detail.author_context.era_vi }} · {{ detail.author_context.authors_vi }}</p>
          <p><b>Tiên đề đặt nền:</b> {{ detail.author_context.foundational_axioms_vi }}</p>
          <p><b>Phản biện lối cũ:</b> {{ detail.author_context.polemical_target_vi }}</p>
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
                  <td>{{ r.implicit_premise_vi }}</td>
                  <td>{{ r.modern_meaning_vi }}</td>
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

        <!-- Phần 3: Sơ đồ lực SVG trực tiếp (không v-html) & Mạch lập luận -->
        <div v-if="schemaNodes.length" class="ck12-card">
          <h4>{{ detail.image_schema.title_vi }}</h4>
          <p class="ck12-dim">{{ detail.image_schema.source_image_vi }}</p>
          <svg
            class="ck12-svg"
            viewBox="0 0 640 260"
            role="img"
            :aria-label="detail.image_schema.title_vi"
          >
            <rect width="640" height="260" rx="12" fill="#FAF6EE" stroke="#B0893E" stroke-width="1.5" />
            <line
              v-for="e in schemaEdges"
              :key="'e-' + e.key"
              :x1="e.x1"
              :y1="e.y1"
              :x2="e.x2"
              :y2="e.y2"
              stroke="#8C2D19"
              stroke-width="1.8"
              stroke-dasharray="5 3"
            />
            <text
              v-for="e in schemaEdges.filter((x) => x.label)"
              :key="'t-' + e.key"
              :x="e.mx"
              :y="e.my"
              text-anchor="middle"
              font-size="10"
              fill="#8C2D19"
            >
              {{ e.label }}
            </text>
            <g v-for="n in schemaNodes" :key="n.index">
              <circle
                :cx="n.cx"
                :cy="n.cy"
                r="38"
                :fill="n.index === 0 ? '#8C2D19' : '#EFE4CF'"
                stroke="#B0893E"
                stroke-width="1.5"
              />
              <text
                :x="n.cx"
                :y="n.cy + 4"
                text-anchor="middle"
                font-size="11"
                font-weight="600"
                :fill="n.index === 0 ? '#FAF6EE' : '#1F1A17'"
              >
                {{ n.label }}
              </text>
              <text
                v-if="n.role"
                :x="n.cx"
                :y="n.cy + 56"
                text-anchor="middle"
                font-size="10"
                fill="#6B5E52"
              >
                {{ n.role }}
              </text>
            </g>
            <text x="620" y="242" text-anchor="end" font-size="10" fill="#6B5E52">
              Sơ đồ lực thông số hóa · không gọi trí tuệ nhân tạo
            </text>
          </svg>
        </div>

        <div v-if="detail.discourse_claims?.length" class="ck12-card">
          <h4>Mạch lập luận &amp; ranh giới tự dừng</h4>
          <ul class="ck12-claims">
            <li v-for="c in detail.discourse_claims" :key="c.claim_id" :data-type="c.claim_type">
              <span class="ck12-claim-tag">{{ CLAIM_LABEL[c.claim_type] || c.claim_type }}</span>
              <span>{{ c.statement_vi }}</span>
            </li>
          </ul>
          <p v-if="detail.epistemic_stop_boundary_vi" class="ck12-stop">
            <b>Điểm dừng trung thực:</b> {{ detail.epistemic_stop_boundary_vi }}
          </p>
        </div>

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
              {{ sc.label_vi }}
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
              Câu cũ đã cho nghỉ tự động: <code>{{ simResult.retired_atom_ids.join(", ") }}</code>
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
                <td>{{ wp.title_vi }}<small class="ck12-wp-file">{{ wp.target_file }}</small></td>
                <td>{{ wp.diamond_monographs_done }}</td>
                <td>{{ wp.published_cards_done }}</td>
                <td>{{ wp.wave_rules_available }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </details>
    </template>
  </section>
</template>

<style scoped>
.ck12 { display: grid; gap: 16px; color: var(--read-text, #1f1a17); }
.ck12-head { display: flex; flex-wrap: wrap; justify-content: space-between; gap: 12px; align-items: flex-end; }
.ck12-head h2 { margin: 0 0 4px; color: var(--read-heading, #8c2d19); font-size: 1.25rem; }
.ck12-sub, .ck12-dim { margin: 0; color: var(--read-text-dim, #6b5e52); font-size: 0.9rem; line-height: 1.5; }
.ck12-stats { display: flex; flex-wrap: wrap; gap: 10px; font-size: 0.85rem; }
.ck12-stats span { padding: 4px 10px; border: 1px solid var(--read-border, #d8cab3); border-radius: 6px; background: var(--read-surface, #faf6ee); }
.ck12-err { color: #8c2d19; font-weight: 600; }

.ck12-nav { display: grid; gap: 10px; }
.ck12-axes, .ck12-schools, .ck12-sim-btns { display: flex; flex-wrap: wrap; gap: 8px; }
.ck12-axes button, .ck12-chip {
  min-height: 36px; padding: 5px 12px; border: 1px solid var(--read-border, #d8cab3);
  border-radius: 6px; background: var(--read-surface, #faf6ee); color: var(--read-text, #1f1a17);
  cursor: pointer; font-size: 0.86rem; transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-axes button.active, .ck12-chip.active {
  border-color: #8c2d19; background: #8c2d19; color: #faf6ee; font-weight: 600;
}

.ck12-mono-list { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; }
.ck12-mono-item {
  display: grid; gap: 4px; text-align: left; padding: 10px 12px;
  border: 1px solid var(--read-border, #d8cab3); border-radius: 8px;
  background: var(--read-surface, #faf6ee); color: var(--read-text, #1f1a17);
  cursor: pointer; transition: border-color 140ms ease;
}
.ck12-mono-item.active { border-color: #8c2d19; box-shadow: inset 3px 0 0 #8c2d19; }
.ck12-mono-title { font-weight: 600; font-size: 0.92rem; line-height: 1.35; }
.ck12-mono-meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; font-size: 0.8rem; color: var(--read-text-dim, #6b5e52); }

.ck12-badge-diamond { padding: 1px 7px; border-radius: 4px; background: #8c2d19; color: #faf6ee; font-size: 0.72rem; font-weight: 600; }
.ck12-badge-seed { padding: 1px 7px; border-radius: 4px; border: 1px solid #b0893e; color: #7a5c22; font-size: 0.72rem; }
.ck12-badge-rev { margin-left: 8px; padding: 2px 8px; border-radius: 4px; background: #b0893e; color: #1f1a17; font-size: 0.76rem; font-weight: 700; }

.ck12-body { display: grid; gap: 14px; }
.ck12-title-box, .ck12-card {
  padding: 16px; border: 1px solid var(--read-border, #d8cab3); border-radius: 10px;
  background: var(--read-surface, #faf6ee);
}
.ck12-kicker { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; font-size: 0.8rem; color: var(--read-text-dim, #6b5e52); }
.ck12-title-box h3 { margin: 6px 0; color: var(--read-heading, #8c2d19); font-size: 1.2rem; }
.ck12-summary { margin: 0 0 10px; line-height: 1.6; }
.ck12-quote { margin: 10px 0 0; padding: 10px 14px; border-left: 3px solid #b0893e; background: rgba(176, 137, 62, 0.08); }
.ck12-quote cite { display: block; margin-top: 4px; font-size: 0.78rem; color: var(--read-text-dim, #6b5e52); font-style: normal; }
.ck12-han { color: var(--read-han, #5c2012); font-size: 1.06em; }
.ck12-card h4 { margin: 0 0 8px; color: var(--read-heading, #8c2d19); font-size: 1rem; }
.ck12-card p { margin: 6px 0; line-height: 1.55; }

.ck12-scroll { overflow-x: auto; }
.ck12-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.ck12-table th, .ck12-table td { padding: 8px 10px; border-top: 1px solid var(--read-border, #e5dac5); text-align: left; vertical-align: top; }
.ck12-table thead th { border-top: 0; color: var(--read-text-dim, #6b5e52); font-weight: 700; }

.ck12-svg { width: 100%; max-width: 680px; height: auto; display: block; margin-top: 8px; }
.ck12-claims { list-style: none; padding: 0; margin: 0; display: grid; gap: 8px; }
.ck12-claims li { display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; line-height: 1.5; }
.ck12-claim-tag { padding: 2px 7px; border-radius: 4px; border: 1px solid #b0893e; font-size: 0.74rem; font-weight: 600; color: #7a5c22; white-space: nowrap; }
.ck12-stop { margin-top: 10px; padding-top: 8px; border-top: 1px dashed var(--read-border, #d8cab3); font-size: 0.88rem; color: var(--read-text-dim, #6b5e52); }

.ck12-sim { border-color: #b0893e; }
.ck12-sim-out { margin-top: 10px; padding: 12px; border-radius: 8px; background: rgba(140, 45, 25, 0.05); }
.ck12-sim-tier { margin: 0 0 6px; font-size: 0.9rem; }
.ck12-retired { margin: 6px 0 0; font-size: 0.82rem; color: var(--read-text-dim, #6b5e52); }
.ck12-wp-file { display: block; color: var(--read-text-dim, #6b5e52); font-size: 0.76rem; }
</style>
