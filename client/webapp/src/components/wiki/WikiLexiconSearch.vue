<script setup>
/**
 * WikiLexiconSearch — Ngăn tra cứu từ điển cổ học 4 cột (0-LLM, công khai).
 *
 * Hợp đồng API:
 *   GET /api/wiki-12-tang/lexicon/search?q=<str>&school=<str>&limit=20&offset=0
 *   -> { total, offset, limit, items: [...], schools: [{ id, label_vi, count }] }
 *
 * Quy chuẩn an toàn giao diện:
 * - Thuần Việt, biến màu Sơn Mài / Giấy Dó (`--read-*`), tương phản WCAG AA >= 4.5:1.
 * - KHÔNG `v-html`, KHÔNG `transition: all`, KHÔNG sắc tím AI.
 */
import { computed, onBeforeUnmount, onMounted, ref } from "vue";

const props = defineProps({
  schools: { type: Array, default: () => [] },
  showWorkPackages: { type: Boolean, default: false },
  formatText: { type: Function, default: (raw) => String(raw || "").trim() },
  formatLicense: {
    type: Function,
    default: (raw) => {
      const s = String(raw || "").trim();
      return s === "PUBLIC-DOMAIN" ? "Tư liệu công cộng" : s;
    },
  },
  pageSize: { type: Number, default: 20 },
});

const emit = defineEmits(["update:total"]);

const query = ref("");
const selectedSchool = ref("");
const items = ref([]);
const apiSchools = ref([]);
const total = ref(0);
const offset = ref(0);
const limit = ref(Math.max(1, Number(props.pageSize) || 20));
const loading = ref(false);
const error = ref("");
const hasLoaded = ref(false);

let debounceTimer = null;
let reqSeq = 0;

const schoolOptions = computed(() => {
  const source = apiSchools.value.length ? apiSchools.value : props.schools;
  return (Array.isArray(source) ? source : []).map((s) => ({
    id: String(s?.id || "").trim(),
    label_vi: String(s?.label_vi || s?.id || "").trim(),
    count: Number.isFinite(Number(s?.count)) ? Number(s.count) : null,
  })).filter((s) => s.id);
});

const schoolLabelMap = computed(() => {
  const map = {};
  for (const s of schoolOptions.value) {
    map[s.id] = s.label_vi;
  }
  return map;
});

const currentPage = computed(() => Math.floor(offset.value / limit.value) + 1);
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / limit.value)));
const rangeStart = computed(() => (total.value === 0 || !items.value.length ? 0 : offset.value + 1));
const rangeEnd = computed(() => (total.value === 0 || !items.value.length ? 0 : offset.value + items.value.length));
const canPrev = computed(() => offset.value > 0 && !loading.value);
const canNext = computed(() => offset.value + limit.value < total.value && !loading.value);

function clearDebounce() {
  if (debounceTimer !== null) {
    clearTimeout(debounceTimer);
    debounceTimer = null;
  }
}

function schoolLabelFor(item) {
  const direct = String(item?.school_label_vi || "").trim();
  if (direct) return direct;
  const id = String(item?.school || "").trim();
  return schoolLabelMap.value[id] || id || "Chưa gắn phái";
}

function licenseLabelFor(item) {
  const raw = String(item?.source_license_spdx || "").trim();
  if (!raw) return "";
  return props.formatLicense(raw);
}

function wavesTextFor(item) {
  if (!props.showWorkPackages) return "";
  const w = item?.waves;
  if (Array.isArray(w)) return w.filter(Boolean).join(", ");
  return typeof w === "string" ? w.trim() : "";
}

async function fetchLexicon() {
  const seq = ++reqSeq;
  const reqOffset = offset.value;
  const reqLimit = limit.value;
  loading.value = true;
  error.value = "";

  const params = new URLSearchParams();
  const q = query.value.trim().slice(0, 120);
  if (q) params.set("q", q);
  if (selectedSchool.value) params.set("school", selectedSchool.value);
  params.set("limit", String(reqLimit));
  params.set("offset", String(reqOffset));

  try {
    const r = await fetch(`/api/wiki-12-tang/lexicon/search?${params.toString()}`);
    if (!r.ok) {
      throw new Error(`Máy chủ trả mã ${r.status}`);
    }
    const data = await r.json().catch(() => null);
    if (seq !== reqSeq) return;
    if (!data || typeof data !== "object" || Array.isArray(data)) {
      throw new Error("Dữ liệu từ điển 4 cột không hợp lệ.");
    }

    const list = Array.isArray(data.items) ? data.items : [];
    const parsedTotal = Number(data?.total);
    const parsedOffset = Number(data?.offset);
    const parsedLimit = Number(data?.limit);

    items.value = list;
    total.value = Number.isFinite(parsedTotal) && parsedTotal >= 0 ? parsedTotal : list.length;
    offset.value = Number.isFinite(parsedOffset) && parsedOffset >= 0 ? parsedOffset : reqOffset;
    limit.value = Number.isFinite(parsedLimit) && parsedLimit > 0 ? parsedLimit : reqLimit;
    if (Array.isArray(data?.schools) && data.schools.length) {
      apiSchools.value = data.schools;
    }
    hasLoaded.value = true;
    const corpusTotal = Number(data?.total_corpus);
    if (Number.isFinite(corpusTotal) && corpusTotal >= 0) {
      emit("update:total", corpusTotal);
    }
  } catch (e) {
    if (seq !== reqSeq) return;
    items.value = [];
    total.value = 0;
    error.value = `Chưa tải được từ điển 4 cột: ${e?.message || e}`;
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
    fetchLexicon();
  }, 200);
}

function clearQuery() {
  query.value = "";
  offset.value = 0;
  clearDebounce();
  fetchLexicon();
}

function onSchoolChange(ev) {
  selectedSchool.value = ev.target.value;
  offset.value = 0;
  clearDebounce();
  fetchLexicon();
}

function goPrev() {
  if (!canPrev.value) return;
  offset.value = Math.max(0, offset.value - limit.value);
  clearDebounce();
  fetchLexicon();
}

function goNext() {
  if (!canNext.value) return;
  offset.value = offset.value + limit.value;
  clearDebounce();
  fetchLexicon();
}

onMounted(() => {
  fetchLexicon();
});

onBeforeUnmount(() => {
  clearDebounce();
  reqSeq += 1;
});
</script>

<template>
  <section class="ck12-lx" data-test="wiki-lexicon-search" aria-label="Tra cứu từ điển 4 cột · trường phái &amp; nguồn">
    <div class="ck12-lx-head">
      <div>
        <h3>Tra cứu từ điển 4 cột · trường phái &amp; nguồn</h3>
        <p class="ck12-lx-sub">
          Tìm theo tiếng Việt có dấu, không dấu hoặc chữ Hán cổ / thường để đối chiếu nhanh giữa 12 trường phái.
        </p>
      </div>
      <div class="ck12-lx-badge-wrap">
        <span class="ck12-lx-count-badge">
          {{ hasLoaded ? `${total} mục khớp` : "Đang đồng bộ…" }}
        </span>
      </div>
    </div>

    <div class="ck12-lx-controls">
      <div class="ck12-lx-field ck12-lx-field-grow">
        <label for="ck12-lx-q">Từ khóa tra cứu</label>
        <div class="ck12-lx-input-row">
          <input
            id="ck12-lx-q"
            type="search"
            class="ck12-lx-input"
            :value="query"
            maxlength="120"
            placeholder="Ví dụ: trung hoa, 中和, điều hậu, nhật chủ…"
            autocomplete="off"
            @input="onQueryInput"
          />
          <button
            v-if="query"
            type="button"
            class="ck12-lx-clear"
            @click="clearQuery"
          >
            Xóa
          </button>
        </div>
      </div>

      <div class="ck12-lx-field">
        <label for="ck12-lx-school">Trường phái</label>
        <select
          id="ck12-lx-school"
          class="ck12-lx-select"
          :value="selectedSchool"
          @change="onSchoolChange"
        >
          <option value="">Tất cả trường phái</option>
          <option v-for="s in schoolOptions" :key="s.id" :value="s.id">
            {{ s.label_vi }}<template v-if="s.count !== null"> ({{ s.count }})</template>
          </option>
        </select>
      </div>
    </div>

    <p v-if="error" class="ck12-lx-err" role="alert">
      {{ error }}
      <button type="button" class="ck12-lx-retry" @click="fetchLexicon">Thử lại</button>
    </p>

    <div v-else-if="loading && !hasLoaded" class="ck12-lx-status" aria-live="polite">
      Đang tải danh mục từ điển cổ học…
    </div>

    <template v-else>
      <div class="ck12-lx-meta" aria-live="polite">
        <span v-if="loading">Đang tìm kiếm…</span>
        <span v-else-if="total > 0">
          Hiển thị <b>{{ rangeStart }}–{{ rangeEnd }}</b> / <b>{{ total }}</b> mục
        </span>
        <span v-else>Không có mục từ nào khớp điều kiện lọc.</span>
      </div>

      <div v-if="items.length" class="ck12-lx-scroll" :aria-busy="loading ? 'true' : 'false'">
        <table class="ck12-lx-table">
          <thead>
            <tr>
              <th>Hán cổ</th>
              <th>Hán thường</th>
              <th class="ck12-lx-col-hv">Âm Hán–Việt</th>
              <th class="ck12-lx-col-meaning">Giải nghĩa thuần Việt</th>
              <th>Trường phái &amp; nguồn</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(item, idx) in items" :key="`${item.school || 's'}-${item.han_co || idx}-${offset + idx}`">
              <td data-label="Hán cổ" lang="zh-Hant" class="ck12-lx-han">{{ item.han_co || "—" }}</td>
              <td data-label="Hán thường" lang="zh-Hant" class="ck12-lx-han-plain">{{ item.han_thuong || "—" }}</td>
              <td data-label="Âm Hán–Việt" class="ck12-lx-col-hv"><b>{{ item.viet_han_viet || "—" }}</b></td>
              <td data-label="Giải nghĩa thuần Việt" class="ck12-lx-col-meaning">{{ props.formatText(item.viet_giai_nghia || "—") }}</td>
              <td data-label="Trường phái & nguồn" class="ck12-lx-school-col">
                <div class="ck12-lx-school-meta">
                  <span class="ck12-lx-school-tag">{{ schoolLabelFor(item) }}</span>
                  <span v-if="licenseLabelFor(item)" class="ck12-lx-lic">{{ licenseLabelFor(item) }}</span>
                  <span v-if="wavesTextFor(item)" class="ck12-lx-waves">{{ wavesTextFor(item) }}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-else-if="!loading" class="ck12-lx-empty" data-test="lexicon-empty">
        <p><b>Chưa tìm thấy mục từ phù hợp.</b></p>
        <p class="ck12-lx-sub">
          Hãy thử gõ ngắn hơn, bỏ dấu tiếng Việt, chuyển sang chữ Hán cổ hoặc đổi bộ lọc về “Tất cả trường phái”.
        </p>
      </div>

      <nav v-if="total > 0" class="ck12-lx-pager" aria-label="Phân trang từ điển">
        <button type="button" class="ck12-lx-page-btn" :disabled="!canPrev" @click="goPrev">
          Trang trước
        </button>
        <span class="ck12-lx-page-info">Trang {{ currentPage }} / {{ totalPages }}</span>
        <button type="button" class="ck12-lx-page-btn" :disabled="!canNext" @click="goNext">
          Trang sau
        </button>
      </nav>
    </template>
  </section>
</template>

<style scoped>
.ck12-lx {
  display: grid;
  gap: 14px;
  padding: 16px;
  border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  border-radius: 10px;
  background: var(--read-surface, #1b1510);
  color: var(--read-text, #efe5d4);
}
.ck12-lx-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
}
.ck12-lx-head h3 {
  margin: 0 0 4px;
  color: var(--read-heading, #fffaf0);
  font-size: 1.12rem;
}
.ck12-lx-sub {
  margin: 0;
  color: var(--read-text-dim, #baa78b);
  font-size: 0.88rem;
  line-height: 1.5;
}
.ck12-lx-count-badge {
  display: inline-block;
  padding: 4px 10px;
  border-radius: 6px;
  background: var(--read-btn-bg, #f0c24b);
  color: var(--read-btn-fg, #140f0a);
  font-size: 0.82rem;
  font-weight: 700;
}

.ck12-lx-controls {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: flex-end;
}
.ck12-lx-field {
  display: grid;
  gap: 5px;
  min-width: 200px;
}
.ck12-lx-field-grow {
  flex: 1 1 280px;
}
.ck12-lx-field label {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--read-text-dim, #baa78b);
}
.ck12-lx-input-row {
  display: flex;
  gap: 8px;
}
.ck12-lx-input,
.ck12-lx-select {
  min-height: 38px;
  width: 100%;
  padding: 6px 11px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  border-radius: 6px;
  background: var(--read-bg-soft, #15110d);
  color: var(--read-heading, #fffaf0);
  font-size: 0.9rem;
  transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-lx-input::placeholder {
  color: var(--read-text-dim, #baa78b);
}
.ck12-lx-input:focus-visible,
.ck12-lx-select:focus-visible,
.ck12-lx-clear:focus-visible,
.ck12-lx-page-btn:focus-visible,
.ck12-lx-retry:focus-visible {
  outline: 2px solid var(--read-accent, #f3c95b);
  outline-offset: 2px;
}
.ck12-lx-clear,
.ck12-lx-page-btn,
.ck12-lx-retry {
  min-height: 38px;
  padding: 6px 13px;
  border: 1px solid var(--read-border-strong, rgba(243, 201, 91, 0.46));
  border-radius: 6px;
  background: var(--read-surface-elevated, #241c15);
  color: var(--read-heading, #fffaf0);
  cursor: pointer;
  font-size: 0.85rem;
  font-weight: 600;
  white-space: nowrap;
  transition: border-color 140ms ease, background-color 140ms ease;
}
.ck12-lx-clear:hover,
.ck12-lx-retry:hover,
.ck12-lx-page-btn:hover:not(:disabled) {
  border-color: var(--read-accent, #f3c95b);
  background: #a62b1a;
  color: #fffaf0;
}
.ck12-lx-page-btn:disabled {
  opacity: 0.48;
  cursor: not-allowed;
}

.ck12-lx-err {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  margin: 0;
  padding: 10px 12px;
  border: 1px solid var(--read-vermilion-text, #ff7862);
  border-radius: 8px;
  background: var(--read-vermilion-soft, rgba(217, 72, 50, 0.16));
  color: var(--read-vermilion-text, #ff7862);
  font-weight: 600;
  font-size: 0.88rem;
}
.ck12-lx-status,
.ck12-lx-meta {
  font-size: 0.85rem;
  color: var(--read-text-dim, #baa78b);
}
.ck12-lx-scroll {
  overflow-x: auto;
}
.ck12-lx-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.88rem;
}
.ck12-lx-table th,
.ck12-lx-table td {
  padding: 9px 10px;
  border-top: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
  text-align: left;
  vertical-align: top;
  line-height: 1.48;
}
.ck12-lx-table thead th {
  border-top: 0;
  color: var(--read-text-dim, #baa78b);
  font-weight: 700;
}
.ck12-lx-han {
  color: var(--read-han, #f3c95b);
  font-size: 1.06em;
  white-space: nowrap;
}
.ck12-lx-han-plain {
  white-space: nowrap;
}
.ck12-lx-col-hv {
  white-space: nowrap;
}
.ck12-lx-col-meaning {
  min-width: 220px;
}
.ck12-lx-school-col {
  min-width: 132px;
}
.ck12-lx-school-meta {
  display: grid;
  gap: 3px;
}
.ck12-lx-school-tag {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--read-heading, #fffaf0);
}
.ck12-lx-lic {
  font-size: 0.74rem;
  color: var(--read-text-dim, #baa78b);
}
.ck12-lx-waves {
  font-size: 0.72rem;
  color: var(--read-accent, #f3c95b);
}

.ck12-lx-empty {
  padding: 18px 14px;
  border: 1px dashed var(--read-border-strong, rgba(243, 201, 91, 0.46));
  border-radius: 8px;
  background: var(--read-bg-soft, #15110d);
  text-align: center;
}
.ck12-lx-empty p {
  margin: 4px 0;
}
.ck12-lx-pager {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding-top: 4px;
}
.ck12-lx-page-info {
  font-size: 0.86rem;
  font-weight: 600;
  color: var(--read-text-soft, #dfd1ba);
}

@media (max-width: 640px) {
  .ck12-lx-scroll {
    overflow-x: visible;
  }
  .ck12-lx-table,
  .ck12-lx-table tbody {
    display: grid;
    gap: 10px;
  }
  .ck12-lx-table thead {
    position: absolute;
    width: 1px;
    height: 1px;
    overflow: hidden;
    clip-path: inset(50%);
    white-space: nowrap;
  }
  .ck12-lx-table tbody tr {
    display: grid;
    gap: 6px;
    padding: 12px;
    border: 1px solid var(--read-border, rgba(243, 201, 91, 0.22));
    border-radius: 8px;
    background: var(--read-bg-soft, #15110d);
  }
  .ck12-lx-table tbody td {
    display: grid;
    grid-template-columns: 112px minmax(0, 1fr);
    gap: 8px;
    align-items: start;
    padding: 0;
    border-top: 0;
    min-width: 0;
    white-space: normal;
    word-break: break-word;
  }
  .ck12-lx-table tbody td::before {
    content: attr(data-label);
    font-size: 0.76rem;
    font-weight: 700;
    color: var(--read-text-dim, #baa78b);
    line-height: 1.45;
  }
  .ck12-lx-col-meaning,
  .ck12-lx-school-col {
    min-width: 0;
  }
}
</style>
