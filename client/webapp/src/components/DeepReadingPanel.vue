<script setup>
/**
 * DeepReadingPanel — "Luận Sâu Trọn Đời" (99 xu) cho người đang xem.
 * Bài đọc sâu chạy ngầm (mirror Hội Đồng nhưng KHÔNG câu hỏi/sage): bấm → chạy ngầm
 * 30-90s → poll → hiện bản văn xuôi đầy đủ. Login-gated; trừ 99 xu (hoàn nếu lỗi).
 */
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { sessionToken } from "../stores/authStore.js";
import BaiDocSau from "./BaiDocSau.vue";
import NapXuQrModal from "./NapXuQrModal.vue";
import ActivePersonBar from "./ActivePersonBar.vue";
import { ghiBuoc } from "../lib/buoc.js";

const result = ref(null);
const loading = ref(false);
const err = ref("");
const elapsed = ref(0);
const showTopup = ref(false);
const pdfBusy = ref(false);
const pdfErr = ref("");
ghiBuoc("mo_bai_xu");
const LS_KEY = "yi_deep_reading_job";   // nhớ job đang chạy → quay lại tự hiện
let pollTimer = null, tickTimer = null;
let loadSeq = 0;
let pollSeq = 0;
let pollFails = 0;
const MAX_POLL_FAILS = 3;

function stopTimers() {
  if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; }
  if (tickTimer) { clearInterval(tickTimer); tickTimer = null; }
}
async function parseJsonObj(r) {
  const d = await r.json().catch(() => null);
  return d && typeof d === "object" && !Array.isArray(d) ? d : null;
}
function clearSavedJob() {
  try { localStorage.removeItem(LS_KEY); } catch { /* noop */ }
}

const personName = computed(() => (activePerson.value ? personLabel(activePerson.value) : "người đang xem"));
const personKey = computed(() => activePerson.value?.person_key || "self");
const hasBirth = computed(() => !!activePerson.value?.birth_datetime_local);

const LABELS = {
  khai_de: "Mở bài", menh_than: "Con người: Mệnh và Thân", canh_bao: "Chỗ dễ vướng", ket_tam_an: "Khép lại", dan_nhap: "Dẫn nhập", tong_quan: "Tổng quan", menh_cuc: "Mệnh cục",
  tinh_cach: "Tính cách", ban_menh: "Bản mệnh", su_nghiep: "Sự nghiệp", quan_loc: "Quan lộc",
  tai_loc: "Tài lộc", tai_bach: "Tài bạch", tinh_duyen: "Tình duyên", phu_the: "Phu thê",
  gia_dao: "Gia đạo", tu_tuc: "Tử tức", suc_khoe: "Sức khỏe", tat_ach: "Tật ách",
  phuc_duc: "Phúc đức", dai_van: "Mười năm đang đi", luu_nien: "Lưu niên", loi_khuyen: "Lời khuyên",
  ket: "Lời kết", ket_luan: "Lời kết",
};
function humanize(k) {
  return LABELS[k] || String(k).replace(/_/g, " ").replace(/^\w/, (c) => c.toUpperCase());
}
function asText(v) {
  if (v == null) return "";
  if (typeof v === "string") return v;
  if (Array.isArray(v)) return v.map(asText).filter(Boolean).join("\n");
  if (typeof v === "object") return Object.values(v).map(asText).filter(Boolean).join("\n");
  return String(v);
}
const sections = computed(() => {
  const phe = result.value?.phe_menh;
  if (!phe) return [];
  if (typeof phe === "string") return phe.trim() ? [{ label: "Phê mệnh", text: phe.trim() }] : [];
  if (typeof phe !== "object") return [];
  return Object.entries(phe)
    .map(([k, v]) => ({ label: humanize(k), text: asText(v).trim() }))
    .filter((s) => s.text);
});

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

// Nạp bản ĐÃ LƯU (miễn phí) khi mở panel / đổi người → không phải luận lại + trả xu lần nữa.
async function loadLatest() {
  const seq = ++loadSeq;
  if (!hasBirth.value) return;
  try {
    const r = await fetch(`/api/hermes/deep-reading/latest?person_key=${encodeURIComponent(personKey.value)}`,
      { headers: authHeaders(), credentials: "include" });
    if (seq !== loadSeq || !r.ok) return;
    const d = await parseJsonObj(r);
    if (seq !== loadSeq || !d) return;
    if (d.status === "done" && d.phe_menh) result.value = d;
  } catch { /* im lặng — chỉ là nạp sẵn */ }
}

async function runDeep(force = false) {
  if (!hasBirth.value) { err.value = "Người đang xem chưa có giờ sinh — chọn người có giờ sinh để luận."; return; }
  const pk = personKey.value;
  const seq = ++loadSeq;
  const pSeq = ++pollSeq;
  pollFails = 0;
  loading.value = true; err.value = ""; result.value = null; elapsed.value = 0;
  stopTimers();
  tickTimer = setInterval(() => { elapsed.value += 1; }, 1000);
  try {
    const r = await fetch("/api/hermes/deep-reading/enqueue", {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ person_key: pk, force }),
    });
    if (seq !== loadSeq) return;
    const d = await parseJsonObj(r);
    if (seq !== loadSeq) return;
    if (!r.ok) {
      err.value = (d && typeof d.detail === "string" && d.detail) || `Lỗi ${r.status}`;
      loading.value = false; stopTimers(); return;
    }
    if (!d) {
      err.value = "Dữ liệu bài đọc sâu không hợp lệ.";
      loading.value = false; stopTimers(); return;
    }
    if (d.status !== "processing") {     // precheck fail (not_synced/missing_birth/denied) → hiện luôn
      result.value = d; loading.value = false; stopTimers(); return;
    }
    if (!d.job_id) {
      err.value = "Máy chủ không trả mã tác vụ đọc sâu.";
      loading.value = false; stopTimers(); return;
    }
    try { localStorage.setItem(LS_KEY, JSON.stringify({ job_id: d.job_id, person_key: pk })); } catch { /* noop */ }
    if (pSeq !== pollSeq) return;
    pollJob(d.job_id, pSeq);
  } catch (e) {
    if (seq === loadSeq) { err.value = String(e?.message || e); loading.value = false; stopTimers(); }
  }
}

async function pollJob(jobId, pSeq = pollSeq) {
  if (pSeq !== pollSeq) return;
  try {
    const r = await fetch(`/api/hermes/deep-reading/job/${encodeURIComponent(jobId)}`, { headers: authHeaders(), credentials: "include" });
    if (pSeq !== pollSeq) return;
    if (r.status === 404) {
      err.value = "Không tìm thấy tiến trình bài đọc sâu. Bạn thử mở lại sau nhé.";
      loading.value = false; stopTimers(); clearSavedJob();
      return;
    }
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    const d = await parseJsonObj(r);
    if (pSeq !== pollSeq) return;
    if (!d) throw new Error("non_json");
    pollFails = 0;
    if (d.state === "SUCCESS") {
      if (d.result?.phe_menh) ghiBuoc("nhan_bai_xu");
      result.value = d.result && typeof d.result === "object" && !Array.isArray(d.result) ? d.result : {};
      loading.value = false; stopTimers(); clearSavedJob();
      return;
    }
    if (d.state === "FAILURE") {
      err.value = "Hệ thống gặp trục trặc khi soạn bài. Bạn thử lại sau ít phút nhé (nếu đã trừ xu sẽ được hoàn lại).";
      loading.value = false; stopTimers(); clearSavedJob();
      return;
    }
    pollTimer = setTimeout(() => pollJob(jobId, pSeq), 5000);     // PENDING/STARTED → chờ tiếp
  } catch {
    if (pSeq !== pollSeq) return;
    pollFails += 1;
    if (pollFails >= MAX_POLL_FAILS) {
      err.value = "Không kiểm tra được tiến trình bài đọc sâu. Bạn thử tải lại trang sau ít phút.";
      loading.value = false; stopTimers();
      return;
    }
    pollTimer = setTimeout(() => pollJob(jobId, pSeq), 8000);     // lỗi mạng tạm → thử lại có trần
  }
}

function resumePending() {     // quay lại trang khi job còn chạy → tiếp tục poll, tự hiện
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(LS_KEY) || "null"); } catch { saved = null; }
  if (saved && saved.job_id && !saved.person_key) {
    clearSavedJob();
    return;
  }
  if (saved && saved.job_id && saved.person_key === personKey.value) {
    const pSeq = ++pollSeq;
    pollFails = 0;
    loading.value = true; elapsed.value = 0;
    stopTimers();
    tickTimer = setInterval(() => { elapsed.value += 1; }, 1000);
    pollJob(saved.job_id, pSeq);
  }
}

async function taiPdf() {
  if (pdfBusy.value) return;
  pdfBusy.value = true;
  pdfErr.value = "";
  ghiBuoc("tai_pdf_99");
  try {
    const r = await fetch(`/api/hermes/deep-reading/pdf?person_key=${encodeURIComponent(personKey.value)}`, {
      headers: authHeaders(),
      credentials: "include",
    });
    if (!r.ok) {
      const d = await r.json().catch(() => ({}));
      pdfErr.value = d.detail || "Chưa xuất được tệp PDF lúc này. Xin thử lại sau.";
      return;
    }
    const blob = await r.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "so-tay-luan-giai-la-so.pdf";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  } catch {
    pdfErr.value = "Mạng bị gián đoạn khi tải PDF. Xin thử lại.";
  } finally {
    pdfBusy.value = false;
  }
}

function onNapXong() {
  showTopup.value = false;
  runDeep(false);
}

onMounted(() => { loadLatest(); resumePending(); });
// Đổi người đang xem → hủy mọi phiên đọc/poll cũ + nạp bản đã lưu của người mới (nếu có).
watch(personKey, () => {
  loadSeq += 1;
  pollSeq += 1;
  pollFails = 0;
  stopTimers();
  loading.value = false;
  result.value = null;
  err.value = "";
  loadLatest();
});
onUnmounted(() => { loadSeq += 1; pollSeq += 1; stopTimers(); });
</script>

<template>
  <div class="deep-reading reading-surface">
    <header class="dr-head">
      <h2>Bài đọc sâu cả lá số</h2>
      <p class="dr-sub">Một bài viết riêng cho lá số của <b>{{ personName }}</b>: bốn trụ ngày sinh, các thế sao,
        từng cung chính, tám chặng mười năm và năm năm tới. Bài có câu sách thật, ghi tên sách và số trang, kèm lời giải bằng lời thường.
        Bài để soi mình, <b>không đoán trước</b>. Viết xong thì lưu lại, mở bao nhiêu lần cũng không mất thêm xu.</p>
    </header>
    <ActivePersonBar />

    <div v-if="!(result && result.status === 'done')" class="dr-actions">
      <button class="dr-run" :disabled="loading || !hasBirth" @click="runDeep(false)">
        {{ loading ? `Đang viết bài… (${elapsed} giây)` : "Viết bài cho tôi (99 xu)" }}
      </button>
      <span v-if="!hasBirth" class="dr-note">Hồ sơ đang chọn chưa có giờ sinh.</span>
    </div>
    <p v-if="loading" class="dr-progress">Đang mở sách và viết, thường mất <b>một đến hai phút</b>.
      Bạn có thể xem mục khác rồi quay lại, bài sẽ <b>tự hiện</b>. Bài hỏng thì không trừ xu.</p>
    <p v-if="err" class="dr-err" role="alert">⚠ {{ err }}</p>

    <div v-if="result" class="dr-result">
      <div v-if="result.status === 'insufficient_xu' || result.code === 402" class="dr-err">
        <p style="margin: 0 0 .6rem">
          Bài này cần <b>{{ result.need || 99 }} xu</b>, ví của bạn đang có {{ result.have ?? 0 }} xu
          (thiếu <b>{{ Math.max(1, (result.need || 99) - (result.have ?? 0)) }} xu</b>).
        </p>
        <button class="dr-run" type="button" @click="showTopup = true">
          Nạp thêm {{ Math.max(1, (result.need || 99) - (result.have ?? 0)) }} xu qua mã QR để mở ngay
        </button>
      </div>
      <p v-else-if="result.status === 'denied' || result.code === 403" class="dr-err">
        Chưa mở được bài đọc sâu.<span v-if="result.reason"> ({{ result.reason }})</span>
      </p>
      <p v-else-if="result.code === 404 || result.status === 'not_synced'" class="dr-err">
        Chưa đọc được hồ sơ này. Bạn thử tải lại trang.
      </p>
      <p v-else-if="result.code === 422 || result.status === 'missing_birth'" class="dr-err">
        Người đang xem thiếu giờ sinh.
      </p>
      <p v-else-if="result.status && result.status !== 'done'" class="dr-err">
        {{ result.reason || result.status }}
      </p>
      <template v-else>
        <section v-for="(s, i) in sections" :key="i" class="dr-sec reading-surface">
          <h3>{{ s.label }}</h3>
          <BaiDocSau class="reading-prose" :text="s.text" />
        </section>
        <p v-if="!sections.length" class="dr-note">Bài viết ra bị trống. Bạn thử lại giúp.</p>
        <p v-if="result.paradigm_note" class="dr-paradigm">{{ result.paradigm_note }}</p>
        <div v-if="sections.length" class="dr-actions">
          <p class="dr-note">Bài đã lưu, mở lại <b>không mất xu</b>.</p>
          <button class="dr-pdf" type="button" :disabled="pdfBusy" @click="taiPdf">
            {{ pdfBusy ? "Đang tạo PDF…" : "Tải bản sách PDF lưu giữ" }}
          </button>
          <button class="dr-rerun" :disabled="loading" @click="runDeep(true)">
            Viết bài mới (99 xu)
          </button>
        </div>
        <p v-if="pdfErr" class="dr-err" role="alert">{{ pdfErr }}</p>
      </template>
    </div>
    <NapXuQrModal
      v-if="showTopup"
      :thieu-xu="Math.max(1, ((result && result.need) || 99) - ((result && result.have) || 0))"
      @close="showTopup = false"
      @done="onNapXong"
    />
  </div>
</template>

<style scoped>
.deep-reading { max-width: 920px; margin: 0 auto; padding: 12px 0 24px; background: transparent; color: var(--read-text); }
.dr-head h2 { margin: 0 0 .35rem; font-family: var(--font-display); font-size: 1.45rem; color: var(--read-heading); }
.dr-sub { color: var(--read-text-dim); font-size: .9375rem; line-height: 1.65; max-width: 70ch; }
.dr-actions { display: flex; gap: .8rem; align-items: center; margin: 1.1rem 0 .45rem; flex-wrap: wrap; }
.dr-run { min-height: 44px; padding: .65rem 1.4rem; border: 1px solid var(--read-rule); border-radius: 8px; font-weight: 700; font-size: .95rem;
  cursor: pointer; background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); }
.dr-run:hover:not(:disabled) { opacity: .92; }
.dr-run:disabled { opacity: .6; cursor: wait; }
.dr-rerun { min-height: 40px; padding: .45rem .95rem; border: 1px solid var(--read-border); border-radius: 6px;
  background: transparent; color: var(--read-text-dim); cursor: pointer; font-size: .875rem; }
.dr-rerun:hover:not(:disabled) { border-color: var(--read-rule); color: var(--read-heading); }
.dr-rerun:disabled { opacity: .5; cursor: wait; }
.dr-pdf { padding: .48rem 1.05rem; border: 1px solid var(--read-rule); border-radius: 6px;
  background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); cursor: pointer; font-weight: 700; font-size: .9rem; min-height: 40px; }
.dr-pdf:disabled { opacity: .6; cursor: wait; }
.dr-note { font-size: .875rem; color: var(--read-text-dim); }
.dr-progress { color: var(--read-text-dim); background: var(--read-bg-soft); border-left: 2px solid var(--read-rule);
  padding: .6rem .85rem; border-radius: 0 6px 6px 0; font-size: .9rem; line-height: 1.6; margin: .6rem 0; }
.dr-err { color: var(--read-text); background: var(--read-cite-bg); border-left: 2px solid var(--accent-red); padding: .65rem .85rem; border-radius: 0 6px 6px 0; }
.dr-result { margin-top: 1.25rem; }
.dr-sec { border: 0; border-top: 1px solid var(--read-border); padding: 1.35rem 0; margin: 0; background: transparent; }
.dr-sec:last-of-type { border-bottom: 1px solid var(--read-border); }
.dr-sec h3 { margin: 0 0 .65rem; font-family: var(--font-display); font-size: 1.2rem; color: var(--read-heading); }
.dr-paradigm { margin-top: 1rem; font-size: calc(0.875rem * var(--reading-scale)); font-style: italic; color: var(--read-text-dim);
  line-height: var(--reading-line-height, 1.78); padding-top: .7rem; }

@media (max-width: 560px) {
  .deep-reading { padding-inline: 2px; }
  .dr-run { width: 100%; min-height: 48px; }
  .dr-sec { padding: 1rem 0; }
  .dr-sec h3 { font-size: calc(1.1rem * var(--reading-scale)); }
}
</style>
