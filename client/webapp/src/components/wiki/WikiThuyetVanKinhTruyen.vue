<script setup>
/**
 * WikiThuyetVanKinhTruyen — Ngăn tra cứu 0-LLM cho:
 *  - Thuyết Văn Giải Tự (15 quyển · 540 bộ thủ · 9.823 mục chữ + Tự bạt Lục Thư)
 *  - Kinh Truyện Thích Từ (10 quyển · 160 hư từ cổ văn kèm bẫy dịch nhầm)
 *
 * Quy chuẩn an toàn giao diện:
 * - Thuần Việt, Sơn Mài / Giấy Dó (`--read-*`), không `v-html`, không `transition: all`, không sắc tím AI.
 */
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";

const props = defineProps({
  mode: { type: String, default: "shuowen" }, // "shuowen" | "particles"
  formatLicense: {
    type: Function,
    default: (raw) => {
      const s = String(raw || "").trim();
      return s === "PUBLIC-DOMAIN" ? "Tư liệu công cộng" : s;
    },
  },
  pageSize: { type: Number, default: 24 },
});

const OPERATOR_LABELS_VI = {
  CAUSAL_INFERENCE: "Quan hệ nhân quả · suy luận",
  CONCESSIVE_PIVOT: "Nhượng bộ · chuyển ý",
  NEGATIVE_MODAL: "Phủ định · ngăn cấm",
  INTERROGATIVE_RHETORICAL: "Nghi vấn · tu từ",
  UNLESS_REVERSAL: "Trừ phi · đảo điều kiện",
  WHEN_CONDITION: "Điều kiện · mốc xảy ra",
  TEMPORAL_ASPECT: "Thì thể · thời gian",
  UNIVERSAL_SCOPE: "Phạm vi toàn thể · nhấn mạnh hết",
  COORDINATING_CONNECTOR: "Liên kết đẳng lập · nối ý",
  EMPHATIC_PARTICLE: "Trợ từ nhấn mạnh · phát ngữ",
  INVARIANT_OVERRIDE: "Chốt kết · khẳng định bất biến",
};

const query = ref("");
const selectedVolume = ref("");
const selectedRadical = ref("");
const selectedOperator = ref("");
const offset = ref(0);
const limit = ref(Math.max(1, Number(props.pageSize) || 24));
const loading = ref(false);
const pendingSync = ref(false);
const error = ref("");
const hasLoaded = ref(false);

const swData = ref(null);
const ktData = ref(null);

let debounceTimer = null;
let reqSeq = 0;

function clearDebounce() {
  if (debounceTimer !== null) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
}

function opLabel(opId) {
  const k = String(opId || "").trim().toUpperCase();
  return OPERATOR_LABELS_VI[k] || k || "Hư từ cổ văn";
}

function resetFilters() {
  query.value = "";
  selectedVolume.value = "";
  selectedRadical.value = "";
  selectedOperator.value = "";
  offset.value = 0;
}

const isShuowen = computed(() => props.mode === "shuowen");
const swOverview = computed(() => swData.value?.overview || {});
const swVolumes = computed(() => (Array.isArray(swOverview.value?.volumes) ? swOverview.value.volumes : []));
const swRadicals = computed(() => (Array.isArray(swData.value?.radicals) ? swData.value.radicals : []));
const swEntries = computed(() => (Array.isArray(swData.value?.entries) ? swData.value.entries : []));
const swPostface = computed(() => swOverview.value?.luc_thu_postface || {});
const swPostfaceClean = computed(() =>
  String(swPostface.value?.postface_vi || "")
    .replace(/^#{1,6}\s*/gm, "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .trim(),
);

const ktVolumes = computed(() => (Array.isArray(ktData.value?.volumes) ? ktData.value.volumes : []));
const ktOperators = computed(() => (Array.isArray(ktData.value?.operators) ? ktData.value.operators : []));
const ktItems = computed(() => (Array.isArray(ktData.value?.items) ? ktData.value.items : []));

const totalCount = computed(() => {
  if (isShuowen.value) {
    const rTot = Number(swData.value?.radicals_total || 0);
    const eTot = Number(swData.value?.entries_total || 0);
    return Math.max(rTot, eTot);
  }
  return Number(ktData.value?.total || 0);
});

const currentPage = computed(() => Math.floor(offset.value / limit.value) + 1);
const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / limit.value)));
const canPrev = computed(() => offset.value > 0 && !loading.value);
const canNext = computed(() => offset.value + limit.value < totalCount.value && !loading.value);

async function fetchActive() {
  const seq = ++reqSeq;
  const modeSnap = props.mode;
  loading.value = true;
  pendingSync.value = false;
  error.value = "";

  const params = new URLSearchParams();
  const q = query.value.trim().slice(0, 120);
  if (q) params.set("q", q);
  params.set("limit", String(limit.value));
  params.set("offset", String(offset.value));

  let endpoint = "/api/wiki-12-tang/thuyet-van-540";
  if (modeSnap === "shuowen") {
    if (selectedVolume.value) params.set("volume", String(selectedVolume.value));
    if (selectedRadical.value) params.set("radical", selectedRadical.value);
  } else {
    endpoint = "/api/wiki-12-tang/kinh-truyen-160";
    if (selectedVolume.value) params.set("volume", selectedVolume.value);
    if (selectedOperator.value) params.set("operator", selectedOperator.value);
  }

  try {
    const r = await fetch(`${endpoint}?${params.toString()}`);
    if (seq !== reqSeq) return;
    if (r.status === 404) {
      pendingSync.value = true;
      hasLoaded.value = true;
      return;
    }
    if (!r.ok) throw new Error(`Máy chủ trả mã ${r.status}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const data = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (!data) throw new Error("Dữ liệu cổ học không hợp lệ.");
    if (modeSnap === "shuowen") swData.value = data;
    else ktData.value = data;
    hasLoaded.value = true;
  } catch (e) {
    if (seq !== reqSeq) return;
    error.value = `Chưa tải được dữ liệu cổ học: ${e?.message || e}`;
    hasLoaded.value = true;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}

function onQueryInput(ev) {
  query.value = String(ev.target.value || "").slice(0, 120);
  offset.value = 0;
  clearDebounce();
  debounceTimer = setTimeout(() => {
    debounceTimer = null;
    fetchActive();
  }, 200);
}

function onFilterChange() {
  offset.value = 0;
  clearDebounce();
  fetchActive();
}

function toggleRadical(rad) {
  selectedRadical.value = selectedRadical.value === rad ? "" : rad;
  offset.value = 0;
  clearDebounce();
  fetchActive();
}

function goPrev() {
  if (!canPrev.value) return;
  offset.value = Math.max(0, offset.value - limit.value);
  fetchActive();
}

function goNext() {
  if (!canNext.value) return;
  offset.value = offset.value + limit.value;
  fetchActive();
}

watch(
  () => props.mode,
  () => {
    clearDebounce();
    resetFilters();
    hasLoaded.value = false;
    fetchActive();
  },
);

onMounted(() => {
  fetchActive();
});

onBeforeUnmount(() => {
  clearDebounce();
  reqSeq += 1;
});
</script>

<template>
  <section class="ck12-ph" :data-test="isShuowen ? 'wiki-shuowen-540' : 'wiki-kinh-truyen-160'">
    <header class="ck12-ph-head">
      <div>
        <h3>{{ isShuowen ? "Thuyết Văn Giải Tự · 15 Quyển · 540 Bộ Thủ" : "Kinh Truyện Thích Từ · 160 Hư Từ Cổ Văn" }}</h3>
        <p class="ck12-ph-sub">
          <template v-if="isShuowen">
            Tra gốc tự điển Đông Hán (Hứa Thận, 100 CN): 540 bộ thủ giải nghĩa tiếng Việt kèm {{ swOverview.entries_total || 9823 }} mục chữ nguyên văn ({{ props.formatLicense(swData?.source_license_spdx || "PUBLIC-DOMAIN") }}).
          </template>
          <template v-else>
            Toàn bộ 160 hư từ ngữ pháp Tiên Tần (Vương Dẫn Chi, 1798, 10 quyển) giúp bẻ đúng cấu trúc câu cổ và tránh bẫy hiểu nhầm sang chữ Hán hiện đại.
          </template>
        </p>
      </div>
      <div class="ck12-ph-badges">
        <span v-if="isShuowen" class="ck12-ph-badge">
          {{ swData ? `${swData.radicals_total ?? 0} bộ thủ · ${swData.entries_total ?? 0} chữ` : "540 bộ · 9.823 chữ" }}
        </span>
        <span v-else class="ck12-ph-badge">
          {{ ktData ? `${ktData.total ?? 0} / ${ktData.catalog_total ?? 160} hư từ` : "160 hư từ" }}
        </span>
      </div>
    </header>

    <div class="ck12-ph-controls">
      <div class="ck12-ph-field ck12-ph-grow">
        <label for="ck12-ph-q">Tìm theo chữ Hán, âm Hán–Việt hoặc nghĩa</label>
        <div class="ck12-ph-input-row">
          <input
            id="ck12-ph-q"
            type="search"
            class="ck12-ph-input"
            :value="query"
            maxlength="120"
            :placeholder="isShuowen ? 'Ví dụ: 牛, ngưu, thảo, thủy, nhật…' : 'Ví dụ: 雖, 惟, viết, phủ định…'"
            autocomplete="off"
            @input="onQueryInput"
          />
          <button v-if="query" type="button" class="ck12-ph-btn" @click="query = ''; onFilterChange()">Xóa</button>
        </div>
      </div>

      <div v-if="isShuowen" class="ck12-ph-field">
        <label for="ck12-ph-vol-sw">Quyển (01–15)</label>
        <select id="ck12-ph-vol-sw" v-model="selectedVolume" class="ck12-ph-select" @change="onFilterChange">
          <option value="">Tất cả 15 quyển</option>
          <option v-for="v in swVolumes" :key="v.volume" :value="String(v.volume)">
            {{ v.title_vi || `Quyển ${v.volume}` }} ({{ v.radicals_count }} bộ · {{ v.entries_count }} chữ)
          </option>
        </select>
      </div>

      <template v-else>
        <div class="ck12-ph-field">
          <label for="ck12-ph-vol-kt">Quyển</label>
          <select id="ck12-ph-vol-kt" v-model="selectedVolume" class="ck12-ph-select" @change="onFilterChange">
            <option value="">Tất cả 10 quyển</option>
            <option v-for="v in ktVolumes" :key="v.volume" :value="v.volume">{{ v.volume }} ({{ v.count }})</option>
          </select>
        </div>
        <div class="ck12-ph-field">
          <label for="ck12-ph-op">Chức năng ngữ pháp</label>
          <select id="ck12-ph-op" v-model="selectedOperator" class="ck12-ph-select" @change="onFilterChange">
            <option value="">Mọi chức năng</option>
            <option v-for="o in ktOperators" :key="o.id" :value="o.id">{{ o.label_vi }} ({{ o.count }})</option>
          </select>
        </div>
      </template>
    </div>

    <div v-if="isShuowen && selectedRadical" class="ck12-ph-active-filter">
      <span>Đang lọc theo bộ thủ: <b lang="zh-Hant" class="ck12-ph-han">{{ selectedRadical }}</b></span>
      <button type="button" class="ck12-ph-btn" @click="toggleRadical(selectedRadical)">Bỏ lọc bộ thủ</button>
    </div>

    <p v-if="pendingSync" class="ck12-ph-note" data-test="philology-pending-sync">
      Kho dữ liệu Thuyết Văn 540 bộ &amp; Kinh Truyện 160 hư từ đang chờ đồng bộ từ bản phát hành mới nhất.
    </p>
    <p v-else-if="error" class="ck12-ph-err" role="alert">
      {{ error }}
      <button type="button" class="ck12-ph-btn" @click="fetchActive">Thử lại</button>
    </p>
    <p v-else-if="loading && !hasLoaded" class="ck12-ph-sub">Đang nạp tư liệu cổ văn…</p>

    <template v-else-if="isShuowen && swData">
      <details v-if="swPostfaceClean" class="ck12-ph-card">
        <summary><b>{{ swPostface.title_vi || "Tựa Quyển 15 — Lục Thư" }}</b></summary>
        <p class="ck12-ph-prose">{{ swPostfaceClean }}</p>
      </details>

      <div v-if="swRadicals.length" class="ck12-ph-section">
        <h4>Bộ thủ ({{ swData.radicals_total }} mục khớp · bấm vào bộ thủ để xem tất cả chữ thuộc bộ)</h4>
        <div class="ck12-ph-rad-grid">
          <button
            v-for="r in swRadicals"
            :key="r.radical"
            type="button"
            class="ck12-ph-rad-card"
            :class="{ active: selectedRadical === r.radical }"
            @click="toggleRadical(r.radical)"
          >
            <div class="ck12-ph-rad-top">
              <span lang="zh-Hant" class="ck12-ph-glyph">{{ r.head_char || r.radical }}</span>
              <div>
                <b>{{ r.radical }} · {{ r.han_viet }}</b>
                <small class="ck12-ph-dim">Quyển {{ r.volume }} · {{ r.nhom_bo || "Bộ thủ" }}</small>
              </div>
            </div>
            <p class="ck12-ph-def">{{ r.nghia_viet }}</p>
            <p v-if="r.head_shuowen_zh" lang="zh-Hant" class="ck12-ph-zh">{{ r.head_shuowen_zh }}</p>
          </button>
        </div>
      </div>

      <div v-if="swEntries.length" class="ck12-ph-section">
        <h4>Mục chữ nguyên bản Thuyết Văn ({{ swData.entries_total }} chữ)</h4>
        <div class="ck12-ph-scroll">
          <table class="ck12-ph-table">
            <thead>
              <tr>
                <th>Chữ</th>
                <th>Bộ</th>
                <th>Quyển</th>
                <th>Nguyên giải Thuyết Văn</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(e, idx) in swEntries" :key="`${e.c || e.char}-${idx}`">
                <td lang="zh-Hant" class="ck12-ph-glyph-sm">{{ e.c || e.char }}</td>
                <td lang="zh-Hant">{{ e.r || e.radical }}</td>
                <td>Q.{{ e.v || e.volume }}</td>
                <td lang="zh-Hant">{{ e.z || e.shuowen_zh }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      <p v-if="!swRadicals.length && !swEntries.length && hasLoaded" class="ck12-ph-sub">
        Không tìm thấy bộ thủ hoặc mục chữ nào phù hợp điều kiện lọc hiện tại.
      </p>
    </template>

    <template v-else-if="!isShuowen && ktData">
      <div v-if="ktItems.length" class="ck12-ph-kt-grid">
        <article v-for="it in ktItems" :key="it.order" class="ck12-ph-kt-card">
          <header class="ck12-ph-kt-head">
            <span lang="zh-Hant" class="ck12-ph-glyph">{{ (it.tokens || [it.primary_token]).join(" / ") }}</span>
            <div>
              <b>#{{ it.order }} · {{ it.han_viet }}</b>
              <small class="ck12-ph-dim">{{ it.volume }} · {{ opLabel(it.operator) }}</small>
            </div>
          </header>
          <p class="ck12-ph-def"><b>Nghĩa học thuật:</b> {{ it.gloss_vi }}</p>
          <p v-if="it.false_friend_vi" class="ck12-ph-trap"><b>Bẫy dịch nhầm hiện đại:</b> {{ it.false_friend_vi }}</p>
          <details v-if="it.source_quote_zh" class="ck12-ph-cite">
            <summary>Xem nguyên văn Kinh Truyện</summary>
            <p lang="zh-Hant" class="ck12-ph-zh">{{ it.source_quote_zh }}</p>
          </details>
        </article>
      </div>
      <p v-else-if="hasLoaded" class="ck12-ph-sub">Không tìm thấy hư từ phù hợp bộ lọc hiện tại.</p>
    </template>

    <nav v-if="!error && !pendingSync && totalCount > limit" class="ck12-ph-pager" aria-label="Phân trang tư liệu cổ văn">
      <button type="button" class="ck12-ph-btn" :disabled="!canPrev" @click="goPrev">Trang trước</button>
      <span class="ck12-ph-sub">Trang {{ currentPage }} / {{ totalPages }}</span>
      <button type="button" class="ck12-ph-btn" :disabled="!canNext" @click="goNext">Trang sau</button>
    </nav>
  </section>
</template>

<style scoped>
.ck12-ph { display: grid; gap: 14px; color: var(--read-text, #efe5d4); }
.ck12-ph-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-end; gap: 10px; }
.ck12-ph-head h3 { margin: 0 0 4px; color: var(--read-heading, #fffaf0); font-size: 1.1rem; }
.ck12-ph-sub, .ck12-ph-dim { margin: 0; color: var(--read-text-dim, #baa78b); font-size: 0.85rem; display: block; line-height: 1.45; }
.ck12-ph-badge { padding: 4px 10px; border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46)); border-radius: 6px; background: var(--read-surface, #1b1510); color: var(--read-accent, #f3c95b); font-size: 0.82rem; font-weight: 600; }

.ck12-ph-controls { display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; }
.ck12-ph-field { display: grid; gap: 4px; min-width: 190px; }
.ck12-ph-grow { flex: 1 1 260px; }
.ck12-ph-field label { font-size: 0.8rem; color: var(--read-text-dim, #baa78b); font-weight: 600; }
.ck12-ph-input-row { display: flex; gap: 6px; }
.ck12-ph-input, .ck12-ph-select {
  width: 100%; min-height: 36px; padding: 6px 10px; border-radius: 6px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  background: var(--read-bg-soft, #15110d); color: var(--read-text, #efe5d4); font-size: 0.88rem;
}
.ck12-ph-btn {
  min-height: 36px; padding: 5px 12px; border-radius: 6px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  background: var(--read-surface, #1b1510); color: var(--read-text, #efe5d4);
  cursor: pointer; font-size: 0.84rem; transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-ph-btn:disabled { opacity: 0.5; cursor: not-allowed; }
.ck12-ph-btn:focus-visible { outline: 2px solid var(--read-accent, #f3c95b); outline-offset: 2px; }

.ck12-ph-active-filter { display: flex; align-items: center; gap: 10px; padding: 8px 12px; border-radius: 8px; background: var(--read-cite-bg, rgba(243, 201, 91, 0.11)); }
.ck12-ph-note { padding: 10px 12px; border-radius: 8px; border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46)); background: var(--read-surface, #1b1510); color: var(--read-accent, #f3c95b); }
.ck12-ph-err { color: var(--read-vermilion-text, #ff7862); font-weight: 600; }
.ck12-ph-card { padding: 12px 14px; border-radius: 8px; border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); background: var(--read-surface, #1b1510); }
.ck12-ph-prose { margin: 10px 0 0; white-space: pre-line; line-height: 1.6; font-size: 0.88rem; }

.ck12-ph-section { display: grid; gap: 8px; }
.ck12-ph-section h4 { margin: 0; color: var(--read-accent, #f3c95b); font-size: 0.96rem; }
.ck12-ph-rad-grid, .ck12-ph-kt-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(260px, 1fr)); gap: 10px; }
.ck12-ph-rad-card, .ck12-ph-kt-card {
  display: grid; gap: 6px; text-align: left; padding: 12px; border-radius: 8px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  background: var(--read-surface, #1b1510); color: var(--read-text, #efe5d4);
}
.ck12-ph-rad-card { cursor: pointer; transition: border-color 140ms ease, background-color 140ms ease; }
.ck12-ph-rad-card:hover { background: var(--read-surface-elevated, #241c15); }
.ck12-ph-rad-card.active { border-color: var(--read-accent, #f3c95b); box-shadow: inset 3px 0 0 var(--read-accent, #f3c95b); }
.ck12-ph-rad-top, .ck12-ph-kt-head { display: flex; gap: 10px; align-items: center; }
.ck12-ph-glyph { font-size: 1.5rem; color: var(--read-han, #f3c95b); font-family: "Songti TC", "Noto Serif CJK TC", serif; line-height: 1.2; }
.ck12-ph-glyph-sm { font-size: 1.15rem; color: var(--read-han, #f3c95b); font-weight: 700; }
.ck12-ph-han { color: var(--read-han, #f3c95b); }
.ck12-ph-def { margin: 0; font-size: 0.86rem; line-height: 1.5; }
.ck12-ph-trap { margin: 0; font-size: 0.83rem; color: var(--read-vermilion-text, #f3a699); line-height: 1.45; }
.ck12-ph-zh { margin: 0; font-size: 0.82rem; color: var(--read-text-dim, #baa78b); line-height: 1.45; }
.ck12-ph-cite { font-size: 0.8rem; color: var(--read-text-dim, #baa78b); }
.ck12-ph-cite summary { cursor: pointer; color: var(--read-accent, #f3c95b); }

.ck12-ph-scroll { overflow-x: auto; border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); border-radius: 8px; }
.ck12-ph-table { width: 100%; border-collapse: collapse; font-size: 0.86rem; background: var(--read-surface, #1b1510); }
.ck12-ph-table th, .ck12-ph-table td { padding: 8px 10px; border-top: 1px solid var(--read-border, rgba(243, 201, 91, 0.22)); text-align: left; vertical-align: top; }
.ck12-ph-table thead th { border-top: 0; color: var(--read-text-dim, #baa78b); font-weight: 700; }
.ck12-ph-pager { display: flex; align-items: center; gap: 12px; }
</style>
