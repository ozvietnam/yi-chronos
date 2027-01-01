<script setup>
/**
 * NhatKyVanPanel — Phase 2A GOAL.
 * Ghi nhật ký việc thực + auto-snapshot 7 vòng quẻ.
 *
 * ⚠️ Iron Rule #4: KHÔNG predict cát/hung. Đây là SỔ GHI.
 * Sau N tháng/năm → pattern mining (Phase 3).
 */
import { ref, computed, onMounted, watch } from "vue";
import { isAuthenticated } from "../../stores/authStore.js";
import { loiDeHieu } from "../../lib/loiDeHieu.js";
import MoiDangKy from "../MoiDangKy.vue";

// Giờ của máy người xem, không phải giờ quốc tế (toISOString lệch 7 tiếng ở Việt Nam).
const luc = () => new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 16);

const entries = ref([]);
const stats = ref({});
const loading = ref(false);
const error = ref("");

// Form create
const form = ref({
  happened_at_iso: luc(),  // YYYY-MM-DDTHH:MM
  title: "",
  body: "",
  tags: "",
  importance: 3,
  sentiment: "chua_ro",
});

// Selected entry (drawer)
const selectedEntry = ref(null);

// Sentiment options
const SENTIMENT_OPTIONS = [
  { value: "chua_ro", label: "Chưa rõ", color: "var(--read-text-dim)" },
  { value: "thuan",   label: "Thuận",  color: "var(--read-green)" },
  { value: "binh",    label: "Bình",   color: "var(--read-han)" },
  { value: "nghich",  label: "Nghịch", color: "var(--read-vermilion-text)" },
];
const IMPORTANCE_OPTIONS = [
  { value: 1, label: "1 — nhỏ" },
  { value: 2, label: "2" },
  { value: 3, label: "3 — vừa" },
  { value: 4, label: "4" },
  { value: 5, label: "5 — rất lớn" },
];

let llmReqSeq = 0;
function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

async function loadEntries() {
  if (!isAuthenticated.value) return;
  error.value = "";
  loading.value = true;
  try {
    const r = await fetch("/api/yi-wiki/nhat-ky/list", { credentials: "include" });
    if (!r.ok) { error.value = loiDeHieu(r.status); return; }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!d || !Array.isArray(d.entries)) { error.value = loiDeHieu(0); return; }
    entries.value = d.entries;
    stats.value = asPlainObj(d.stats) || {};
  } catch {
    error.value = loiDeHieu(0);
  } finally {
    loading.value = false;
  }
}

async function createEntry() {
  if (!form.value.title.trim()) {
    error.value = "Bạn đặt cho việc này một cái tên nhé.";
    return;
  }
  error.value = "";
  loading.value = true;
  try {
    const body = {
      happened_at_iso: form.value.happened_at_iso.replace("T", " "),
      title: form.value.title,
      body: form.value.body,
      tags: form.value.tags.split(",").map(s => s.trim()).filter(Boolean),
      importance: parseInt(form.value.importance),
      sentiment: form.value.sentiment,
    };
    const r = await fetch("/api/yi-wiki/nhat-ky/create", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(body),
    });
    if (!r.ok) {
      error.value = loiDeHieu(r.status);
      return;
    }
    // Reset form
    form.value.title = "";
    form.value.body = "";
    form.value.tags = "";
    form.value.happened_at_iso = luc();
    await loadEntries();
  } catch {
    error.value = loiDeHieu(0);
  } finally {
    loading.value = false;
  }
}

async function updateOutcome(entry, outcome, sentiment) {
  try {
    const r = await fetch(`/api/yi-wiki/nhat-ky/update-outcome/${entry.id}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ outcome, sentiment }),
    });
    if (!r.ok) { error.value = loiDeHieu(r.status); return; }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!d || !asPlainObj(d.entry)) { error.value = loiDeHieu(0); return; }
    await loadEntries();
    if (selectedEntry.value?.id === entry.id) {
      selectedEntry.value = d.entry;
    }
  } catch {
    error.value = loiDeHieu(0);
  }
}

async function deleteEntry(entry) {
  if (!confirm(`Xoá "${entry.title}" khỏi nhật ký?`)) return;
  try {
    const r = await fetch(`/api/yi-wiki/nhat-ky/delete/${entry.id}`, {
      method: "DELETE",
      credentials: "include",
    });
    if (!r.ok) { error.value = loiDeHieu(r.status); return; }
    if (selectedEntry.value?.id === entry.id) selectedEntry.value = null;
    await loadEntries();
  } catch {
    error.value = loiDeHieu(0);
  }
}

function sentimentColor(s) {
  return SENTIMENT_OPTIONS.find(o => o.value === s)?.color || "var(--read-text-dim)";
}
function sentimentLabel(s) {
  return SENTIMENT_OPTIONS.find(o => o.value === s)?.label || s;
}

function formatDate(iso) {
  return iso.replace("T", " ").slice(0, 16);
}

function getSnapshotSummary(entry) {
  const snap = entry.luu_van_snapshot || {};
  const items = [];
  for (let i = 1; i <= 7; i++) {
    const key = Object.keys(snap).find(k => k.startsWith(`vong_${i}_`));
    if (key && snap[key]?.chinh) {
      const c = snap[key].chinh;
      items.push({
        label: snap[key].paradigm_meta?.ten || `Vòng ${i}`,
        name: c.name_vi || c.name,
        zh: c.name_zh,
        number: c.number,
        hao: snap[key].moving_line,
      });
    }
  }
  return items;
}

const outcomeForm = ref({});
function openOutcome(entry) {
  llmReqSeq += 1;
  outcomeForm.value = { ...entry, _outcome: entry.outcome || "", _sentiment: entry.sentiment || "chua_ro" };
  selectedEntry.value = entry;
  llmReadback.value = "";
  llmReadbackLoading.value = false;
  llmReadbackError.value = "";
}
function saveOutcome() {
  if (!selectedEntry.value) return;
  updateOutcome(selectedEntry.value, outcomeForm.value._outcome, outcomeForm.value._sentiment);
}

// V5 — LLM đọc lại
const llmReadback = ref("");
const llmReadbackLoading = ref(false);
const llmReadbackError = ref("");

async function callLLMReadback() {
  if (!selectedEntry.value) return;
  const seq = ++llmReqSeq;
  const targetId = selectedEntry.value.id;
  llmReadbackLoading.value = true;
  llmReadbackError.value = "";
  llmReadback.value = "";
  try {
    const r = await fetch("/api/yi-wiki/nhat-ky/llm-doc-lai", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ entry_id: targetId }),
    });
    if (seq !== llmReqSeq) return;
    if (!r.ok) {
      llmReadbackError.value = loiDeHieu(r.status);
      return;
    }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== llmReqSeq) return;
    const d = asPlainObj(raw);
    if (!d) {
      llmReadbackError.value = loiDeHieu(0);
      return;
    }
    llmReadback.value = typeof d.narrative === "string" && d.narrative ? d.narrative : "Máy chưa viết được bài này. Bạn thử lại sau ít phút.";
  } catch {
    if (seq === llmReqSeq) llmReadbackError.value = loiDeHieu(0);
  } finally {
    if (seq === llmReqSeq) llmReadbackLoading.value = false;
  }
}

function renderMd(s) {
  if (!s) return "";
  return s
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/_([^_]+)_/g, "<i>$1</i>")
    .replace(/\n/g, "<br>");
}

onMounted(loadEntries);
watch(isAuthenticated, loadEntries);
</script>

<template>
  <div class="nky">
    <header class="nky-head">
      <h3>📓 Nhật ký của bạn</h3>
      <p class="subtitle">
        Ghi lại một việc đã xảy ra, máy giữ kèm bảy quẻ của lúc ấy. Vài tháng sau đọc lại sẽ thấy điều lặp lại. <b>Không đoán tốt xấu.</b>
      </p>
    </header>

    <!-- Stats -->
    <div v-if="stats.total" class="nky-stats">
      <span><b>{{ stats.total }}</b> việc đã ghi</span>
      <span v-for="(n, s) in stats.by_sentiment" :key="s">
        <span :style="{color: sentimentColor(s)}">●</span> {{ sentimentLabel(s) }}: {{ n }}
      </span>
    </div>

    <!-- Form Create -->
    <MoiDangKy v-if="!isAuthenticated" ten="Nhật ký của bạn" gi="Ghi lại việc đã xảy ra, vài tháng sau đọc lại để thấy điều lặp lại." />
    <details v-else class="nky-form" open>
      <summary>✍️ Ghi việc mới</summary>
      <div class="form-grid">
        <label>
          <span>Tên việc <span class="req">*</span></span>
          <input v-model="form.title" placeholder="Ví dụ: họp gia đình, đổi việc, ký hợp đồng" />
        </label>
        <label>
          <span>Thời điểm xảy ra</span>
          <input type="datetime-local" v-model="form.happened_at_iso" />
        </label>
        <label class="full">
          <span>Nội dung (tùy chọn)</span>
          <textarea v-model="form.body" rows="2" placeholder="Bối cảnh, người liên quan..."></textarea>
        </label>
        <label>
          <span>Nhãn, cách nhau bằng dấu phẩy</span>
          <input v-model="form.tags" placeholder="gia đình, công việc" />
        </label>
        <label>
          <span>Mức quan trọng</span>
          <select v-model="form.importance">
            <option v-for="o in IMPORTANCE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
          </select>
        </label>
        <label>
          <span>Lúc này thấy thế nào</span>
          <select v-model="form.sentiment">
            <option v-for="o in SENTIMENT_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
          </select>
        </label>
      </div>
      <button class="btn-save" @click="createEntry" :disabled="loading">
        {{ loading ? 'Đang lưu…' : 'Lưu kèm bảy quẻ' }}
      </button>
    </details>

    <div v-if="error" class="nky-error" role="alert">{{ error }}</div>

    <!-- Timeline list -->
    <div v-if="entries.length" class="nky-timeline">
      <h4>{{ entries.length }} việc gần nhất</h4>
      <div v-for="e in entries" :key="e.id" class="entry-card"
           :class="{ active: selectedEntry?.id === e.id }"
           @click="openOutcome(e)">
        <div class="e-header">
          <span class="e-time">{{ formatDate(e.happened_at_iso) }}</span>
          <span class="e-imp" :title="`Quan trọng ${e.importance}/5`">
            {{ '★'.repeat(e.importance) }}<span class="dim">{{ '☆'.repeat(5 - e.importance) }}</span>
          </span>
          <span class="e-sent" :style="{color: sentimentColor(e.sentiment)}">● {{ sentimentLabel(e.sentiment) }}</span>
        </div>
        <div class="e-title">{{ e.title }}</div>
        <div v-if="e.tags?.length" class="e-tags">
          <code v-for="t in e.tags" :key="t">{{ t }}</code>
        </div>
        <div class="e-snapshot">
          <span v-for="(s, i) in getSnapshotSummary(e)" :key="i" class="snap-pill"
                :title="`${s.label} — hào động ${s.hao}`">
            <small>#{{ s.number }}</small> {{ s.name }}<sup v-if="s.zh && s.zh !== '?'" class="zh">{{ s.zh }}</sup>
          </span>
        </div>
      </div>
    </div>

    <div v-else-if="!loading && isAuthenticated" class="nky-empty">
      Chưa ghi việc nào. Bạn thử ghi việc đầu tiên ở ô bên trên nhé.
    </div>

    <!-- Drawer chi tiết -->
    <aside v-if="selectedEntry" class="nky-drawer">
      <div class="drawer-head">
        <button type="button" class="drawer-close" aria-label="Đóng" @click="selectedEntry = null">✕</button>
        <span class="drawer-title">{{ selectedEntry.title }}</span>
      </div>
      <div class="drawer-body">
        <p class="drawer-time">📅 {{ formatDate(selectedEntry.happened_at_iso) }}</p>
        <p v-if="selectedEntry.body" class="drawer-body-text">{{ selectedEntry.body }}</p>

        <h5>7 vòng quẻ tại thời điểm</h5>
        <div class="drawer-snap-grid">
          <div v-for="(s, i) in getSnapshotSummary(selectedEntry)" :key="i" class="dsg-cell">
            <div class="dsg-label">{{ s.label }}</div>
            <div class="dsg-name">#{{ s.number }} {{ s.name }}<sup v-if="s.zh && s.zh !== '?'">{{ s.zh }}</sup></div>
            <div class="dsg-hao">Hào động: <b>{{ s.hao }}</b></div>
          </div>
        </div>

        <h5>Cập nhật kết quả thực tế (sau khi việc xong)</h5>
        <label>
          <span>Kết quả thực tế</span>
          <textarea v-model="outcomeForm._outcome" rows="3" placeholder="Việc đã xong, kết quả thế nào..."></textarea>
        </label>
        <label>
          <span>Cảm nhận cuối</span>
          <select v-model="outcomeForm._sentiment">
            <option v-for="o in SENTIMENT_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option>
          </select>
        </label>
        <div class="drawer-actions">
          <button class="btn-save" @click="saveOutcome">💾 Lưu kết quả</button>
          <button class="btn-llm" @click="callLLMReadback" :disabled="llmReadbackLoading">
            {{ llmReadbackLoading ? '⏳ Đang đọc...' : '🤖 Tổng hợp đọc lại' }}
          </button>
          <button class="btn-del" @click="deleteEntry(selectedEntry)">🗑 Xóa</button>
        </div>

        <!-- V5 — LLM readback result -->
        <div v-if="llmReadbackError" class="nky-error" role="alert">{{ llmReadbackError }}</div>
        <div v-if="llmReadback" class="llm-readback">
          <h5>📜 Phản chiếu sự việc theo lời quẻ</h5>
          <article v-html="renderMd(llmReadback)"></article>
        </div>
      </div>
    </aside>
  </div>
</template>

<style scoped>
.nky {
  padding: 1rem;
  background: var(--read-overlay-subtle);
  border-radius: 8px;
  margin: 0.5rem 0;
  position: relative;
}
.nky-head h3 { margin: 0; color: var(--read-green); font-size: 1rem; }
.subtitle { color: var(--read-text-dim); font-style: italic; font-size: 0.82rem; margin: 0.3rem 0 0.8rem; }

.nky-stats {
  display: flex; gap: 1rem; flex-wrap: wrap; padding: 0.5rem 0.8rem;
  background: var(--read-note-bg); border-radius: 5px;
  font-size: 0.82rem; color: var(--read-text-soft); margin-bottom: 0.8rem;
}

.nky-form {
  background: var(--read-note-bg);
  border: 1px solid color-mix(in srgb, var(--read-jade) 34%, transparent);
  border-radius: 6px;
  padding: 0.5rem 0.8rem 0.8rem;
  margin-bottom: 1rem;
}
.nky-form summary { cursor: pointer; color: var(--read-green); font-weight: 600; padding: 0.3rem 0; }
.form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem; margin-top: 0.5rem; }
.form-grid label.full { grid-column: span 2; }
.form-grid label { display: flex; flex-direction: column; gap: 0.2rem; font-size: 0.8rem; color: var(--read-text-soft); }
.form-grid input, .form-grid textarea, .form-grid select {
  background: var(--read-bg-soft); color: var(--read-text); border: 1px solid var(--read-border-strong);
  padding: 0.3rem 0.5rem; border-radius: 4px; font-size: 0.85rem;
}
.form-grid .req { color: var(--read-red); }
.btn-save, .btn-del {
  padding: 0.4rem 0.9rem; border-radius: 5px; cursor: pointer; font-size: 0.85rem;
  margin-top: 0.5rem; border: none;
}
.btn-save { background: var(--read-note-bg); border: 1px solid var(--read-jade); color: var(--read-green); }
.btn-save:hover { background: color-mix(in srgb, var(--read-jade) 24%, transparent); }
.btn-del { background: var(--read-vermilion-soft); border: 1px solid var(--read-vermilion); color: var(--read-red); margin-left: 0.5rem; }
.btn-del:hover { background: color-mix(in srgb, var(--read-vermilion) 26%, transparent); }

.nky-error { color: var(--read-red); padding: 0.4rem 0.8rem; background: var(--read-vermilion-soft); border-left: 2px solid var(--read-red); border-radius: 4px; margin-bottom: 0.5rem; }
.nky-empty { padding: 2rem; text-align: center; color: var(--read-text-faint); font-style: italic; }

.nky-timeline h4 { color: var(--read-han); margin: 0 0 0.5rem; font-size: 0.95rem; }
.entry-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-green);
  border-radius: 5px; padding: 0.55rem 0.75rem; margin-bottom: 0.45rem;
  cursor: pointer; transition: background-color .15s var(--ease-out-quart), border-color .15s var(--ease-out-quart), color .15s var(--ease-out-quart), opacity .15s var(--ease-out-quart), transform .15s var(--ease-out-quart);
}
.entry-card:hover { background: var(--read-note-bg); }
.entry-card.active { background: var(--read-note-bg); border-left-color: var(--read-han); }
.e-header { display: flex; gap: 0.6rem; align-items: center; font-size: 0.75rem; margin-bottom: 0.2rem; flex-wrap: wrap; }
.e-time { color: var(--read-text-dim); font-family: monospace; }
.e-imp { color: var(--read-han); letter-spacing: 1px; }
.e-imp .dim { color: var(--read-text-faint); }
.e-sent { font-size: 0.75rem; }
.e-title { color: var(--read-han); font-weight: 600; margin-bottom: 0.2rem; font-size: 0.93rem; }
.e-tags { display: flex; gap: 0.3rem; flex-wrap: wrap; margin-bottom: 0.3rem; }
.e-tags code { background: var(--read-note-bg); color: var(--read-jade-soft); padding: 1px 5px; border-radius: 3px; font-size: 0.7rem; }
.e-snapshot { display: flex; flex-wrap: wrap; gap: 0.25rem; }
.snap-pill {
  background: var(--read-cite-bg); color: var(--read-han);
  padding: 1px 5px; border-radius: 3px; font-size: 0.7rem;
  border: 1px solid var(--read-border);
}
.snap-pill small { color: var(--read-han); margin-right: 2px; }
.snap-pill sup.zh { color: var(--read-jade-soft); font-size: 0.7em; }

/* Drawer */
.nky-drawer {
  position: fixed; top: 60px; right: 0; bottom: 0; width: 480px; max-width: 90vw;
  background: var(--read-bg-soft); border-left: 2px solid var(--read-green); z-index: 100;
  display: flex; flex-direction: column; box-shadow: -4px 0 20px rgba(0,0,0,0.4);
}
.drawer-head {
  padding: 0.6rem 0.9rem; background: #064e3b; color: white;
  display: flex; gap: 0.7rem; align-items: center;
}
.drawer-close {
  background: var(--read-overlay-hover); border: none; color: white;
  padding: 0.25rem 0.6rem; border-radius: 4px; cursor: pointer;
}
.drawer-close:hover { background: var(--read-surface-elevated); }
.drawer-title { font-weight: 600; }
.drawer-body { flex: 1; overflow-y: auto; padding: 1rem; }
.drawer-time { color: var(--read-text-dim); font-family: monospace; margin: 0 0 0.5rem; }
.drawer-body-text { color: var(--read-text-soft); background: var(--read-overlay-subtle); padding: 0.5rem 0.7rem; border-radius: 4px; line-height: 1.5; }
.drawer-body h5 { color: var(--read-han); margin: 1rem 0 0.4rem; font-size: 0.9rem; }
.drawer-snap-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 0.4rem; }
.dsg-cell { background: var(--read-cite-bg); border: 1px solid var(--read-border); border-radius: 4px; padding: 0.4rem 0.55rem; font-size: 0.78rem; }
.dsg-label { color: var(--read-text-dim); font-size: 0.7rem; }
.dsg-name { color: var(--read-han); font-weight: 600; margin: 0.15rem 0; }
.dsg-hao { color: var(--read-text-soft); font-size: 0.75rem; }
.drawer-body label { display: flex; flex-direction: column; gap: 0.2rem; font-size: 0.82rem; color: var(--read-text-soft); margin: 0.5rem 0; }
.drawer-body textarea, .drawer-body select {
  background: var(--read-bg-soft); color: var(--read-text); border: 1px solid var(--read-border-strong);
  padding: 0.3rem 0.5rem; border-radius: 4px;
}
.drawer-actions { display: flex; gap: 0.5rem; margin-top: 0.8rem; flex-wrap: wrap; }
.btn-llm {
  background: var(--read-cite-bg); border: 1px solid var(--read-rule);
  color: var(--read-jade-soft); padding: 0.4rem 0.85rem; border-radius: 5px; cursor: pointer; font-size: 0.85rem;
}
.btn-llm:hover { background: var(--read-cite-bg); }
.btn-llm:disabled { opacity: 0.6; cursor: wait; }
.llm-readback {
  margin-top: 1rem; padding: 0.7rem 0.9rem;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 1px solid var(--read-border-strong); border-radius: 6px;
}
.llm-readback h5 { color: var(--read-jade-soft); margin: 0 0 0.5rem; font-size: 0.92rem; }
.llm-readback article { color: var(--read-text); line-height: 1.65; font-size: 0.88rem; }
.llm-readback :deep(b) { color: var(--read-han); }
.llm-readback :deep(i) { color: var(--read-han); }

@media (max-width: 700px) {
  .form-grid { grid-template-columns: 1fr; }
  .form-grid label.full { grid-column: span 1; }
  .nky-drawer { width: 100%; }
  .drawer-snap-grid { grid-template-columns: 1fr; }
}
</style>
