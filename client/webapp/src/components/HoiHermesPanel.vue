<script setup>
/**
 * HoiHermesPanel — Trang "Hỏi Hermes" đầy đủ (Anh chốt 2026-06-20).
 * Chọn sage muốn hỏi → Hội Đồng đa-sage luận cho người đang xem → xem TỪNG tiếng nói + tổng
 * hợp arbiter. Không chọn sage = Trọng tài tự định tuyến. Login-gated; tốn gói/free/xu.
 */
import { ref, computed, onMounted, onUnmounted, watch } from "vue";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { sessionToken } from "../stores/authStore.js";
import ActivePersonBar from "./ActivePersonBar.vue";

const sages = ref([]);
const picked = ref(new Set());      // tag sage user chọn; rỗng = auto (Trọng tài tự chọn)
const question = ref("");
const result = ref(null);
const loading = ref(false);
const err = ref("");
const elapsed = ref(0);             // giây đã chờ (council luận sâu chạy ngầm)
const LS_KEY = "yi_council_job";    // nhớ job đang chạy → quay lại vẫn tự hiện kết quả
const MAX_POLL_FAILS = 3;
let pollTimer = null, tickTimer = null;
let reqSeq = 0;

function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

function clearSavedJob() {
  try { localStorage.removeItem(LS_KEY); } catch { /* noop */ }
}

function stopTimers() {
  if (pollTimer) { clearTimeout(pollTimer); pollTimer = null; }
  if (tickTimer) { clearInterval(tickTimer); tickTimer = null; }
}

const personName = computed(() => (activePerson.value ? personLabel(activePerson.value) : "người đang xem"));
const personKey = computed(() => activePerson.value?.person_key || "self");
const hasBirth = computed(() => !!activePerson.value?.birth_datetime_local);

watch(personKey, () => {
  reqSeq += 1;
  stopTimers();
  loading.value = false;
  result.value = null;
  err.value = "";
  elapsed.value = 0;
  resumePending();
}, { flush: "sync" });

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

async function loadSages() {
  try {
    const r = await fetch("/api/hermes/sages", { headers: authHeaders(), credentials: "include" });
    if (!r.ok) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (d && Array.isArray(d.sages)) sages.value = d.sages;
  } catch { /* picker là tùy chọn — lỗi không chặn */ }
}

function toggle(tag) {
  const s = new Set(picked.value);
  s.has(tag) ? s.delete(tag) : s.add(tag);
  picked.value = s;
}

async function askCouncil() {
  if (!question.value.trim()) { err.value = "Bạn viết câu hỏi vào ô trên đã nhé."; return; }
  if (!hasBirth.value) { err.value = "Hồ sơ đang chọn chưa có giờ sinh nên chưa đọc được lá số."; return; }
  const seq = ++reqSeq;
  const targetKey = personKey.value;
  loading.value = true; err.value = ""; result.value = null; elapsed.value = 0;
  stopTimers();
  tickTimer = setInterval(() => { elapsed.value += 1; }, 1000);
  try {
    const agents = picked.value.size ? [...picked.value] : null;   // null = Trọng tài tự chọn
    const r = await fetch("/api/hermes/council/enqueue", {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ question: question.value, person_key: targetKey, agents }),
    });
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    const d = asPlainObj(raw);
    if (!r.ok) {
      err.value = typeof d?.detail === "string" ? d.detail : `Lỗi ${r.status}`;
      loading.value = false; stopTimers(); return;
    }
    if (!d) {
      err.value = "Dữ liệu trả về chưa hợp lệ. Bạn thử hỏi lại sau nhé.";
      loading.value = false; stopTimers(); return;
    }
    if (d.status !== "processing") {       // scope: ngoài miền / cần làm rõ → hiện lời mời luôn
      result.value = d; loading.value = false; stopTimers(); return;
    }
    if (typeof d.job_id !== "string" || !d.job_id) {
      err.value = "Chưa tạo được mã phiên đọc. Bạn thử lại sau nhé.";
      loading.value = false; stopTimers(); return;
    }
    try { localStorage.setItem(LS_KEY, JSON.stringify({ job_id: d.job_id, q: question.value, person_key: targetKey })); } catch { /* noop */ }
    pollJob(d.job_id, seq, targetKey, 0);
  } catch (e) {
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    err.value = String(e?.message || e); loading.value = false; stopTimers();
  }
}

async function pollJob(jobId, seq, targetKey, fails = 0) {
  if (seq !== reqSeq || targetKey !== personKey.value) return;
  try {
    const r = await fetch(`/api/hermes/council/job/${encodeURIComponent(jobId)}`, { headers: authHeaders(), credentials: "include" });
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    if (r.status === 404) {
      err.value = "Không tìm thấy phiên đọc đang chờ. Bạn có thể gửi lại câu hỏi nhé.";
      loading.value = false; stopTimers(); clearSavedJob();
      return;
    }
    if (!r.ok) {
      if (fails + 1 >= MAX_POLL_FAILS) {
        err.value = "Chưa lấy được kết quả từ hội đồng. Bạn thử gửi lại sau nhé.";
        loading.value = false; stopTimers();
        return;
      }
      pollTimer = setTimeout(() => pollJob(jobId, seq, targetKey, fails + 1), 8000);
      return;
    }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    const d = asPlainObj(raw);
    if (!d) {
      if (fails + 1 >= MAX_POLL_FAILS) {
        err.value = "Dữ liệu kết quả chưa hợp lệ. Bạn thử gửi lại sau nhé.";
        loading.value = false; stopTimers();
        return;
      }
      pollTimer = setTimeout(() => pollJob(jobId, seq, targetKey, fails + 1), 8000);
      return;
    }
    if (d.state === "SUCCESS") {
      result.value = asPlainObj(d.result) || {}; loading.value = false; stopTimers();
      clearSavedJob();
      return;
    }
    if (d.state === "FAILURE") {
      err.value = "Hội đồng gặp trục trặc khi luận. Bạn thử hỏi lại sau nhé.";
      loading.value = false; stopTimers();
      clearSavedJob();
      return;
    }
    pollTimer = setTimeout(() => pollJob(jobId, seq, targetKey, 0), 5000);     // PENDING/STARTED → chờ tiếp
  } catch {
    if (seq !== reqSeq || targetKey !== personKey.value) return;
    if (fails + 1 >= MAX_POLL_FAILS) {
      err.value = "Mạng gián đoạn khi chờ kết quả. Bạn thử lại sau nhé.";
      loading.value = false; stopTimers();
      return;
    }
    pollTimer = setTimeout(() => pollJob(jobId, seq, targetKey, fails + 1), 8000);     // lỗi mạng tạm → thử lại
  }
}

function resumePending() {       // quay lại trang khi job còn chạy → chỉ nối lại nếu khớp đúng hồ sơ
  let saved = null;
  try { saved = JSON.parse(localStorage.getItem(LS_KEY) || "null"); } catch { clearSavedJob(); return; }
  if (!saved || typeof saved !== "object" || Array.isArray(saved) || typeof saved.job_id !== "string" || !saved.job_id || !saved.person_key) {
    if (saved !== null) clearSavedJob();
    return;
  }
  if (saved.person_key !== personKey.value) return;
  const seq = ++reqSeq;
  const targetKey = personKey.value;
  loading.value = true; elapsed.value = 0; question.value = saved.q || question.value;
  stopTimers();
  tickTimer = setInterval(() => { elapsed.value += 1; }, 1000);
  pollJob(saved.job_id, seq, targetKey, 0);
}

onMounted(() => { loadSages(); resumePending(); });
onUnmounted(() => { reqSeq += 1; stopTimers(); });
</script>

<template>
  <div class="hoi-hermes reading-surface">
    <header class="hh-head">
      <h2>Hỏi một câu của bạn</h2>
      <p class="hh-sub">Nhiều cách xem cùng đọc lá số của <b>{{ personName }}</b> theo câu bạn hỏi, rồi gộp lại thành một
        câu trả lời, có ghi chỗ các cách xem nói khác nhau. Không cần chọn môn, máy tự chọn môn hợp với câu hỏi. Đây là cách soi lại việc, không đoán trước.</p>
    </header>
    <ActivePersonBar />

    <!-- Chọn sage -->
    <div class="hh-pickers">
      <button v-for="s in sages" :key="s.tag" type="button"
        class="hh-chip" :class="{ on: picked.has(s.tag) }" @click="toggle(s.tag)">
        <span>{{ s.icon }}</span> {{ s.name_vi }}
      </button>
      <span v-if="!picked.size" class="hh-auto">↳ máy tự chọn môn</span>
      <span class="hh-auto">Chọn Mai Hoa thì máy gieo một quẻ theo đúng lúc bạn bấm hỏi. Lục Hào, Liên Hoa cần bạn tự gieo, mời vào mục của từng môn.</span>
    </div>

    <!-- Câu hỏi -->
    <textarea v-model="question" rows="3" class="hh-q"
      placeholder="Ví dụ: tôi đang phân vân có nên đổi việc, lá số của tôi cho thấy tôi hợp kiểu công việc nào?"></textarea>
    <div class="hh-actions">
      <button class="hh-ask" :disabled="loading" @click="askCouncil">
        {{ loading ? `Đang đọc… (${elapsed} giây)` : "Gửi câu hỏi" }}
      </button>
      <span v-if="picked.size && !loading" class="hh-note">Đã chọn {{ picked.size }} môn</span>
    </div>
    <p v-if="loading" class="hh-progress">Đang mở sách và đọc theo từng môn, cần <b>vài phút</b>.
      Bạn có thể xem mục khác rồi quay lại, câu trả lời sẽ <b>tự hiện</b>.</p>
    <p v-if="err" class="hh-err" role="alert">⚠ {{ err }}</p>

    <!-- Kết quả -->
    <div v-if="result" class="hh-result">
      <p v-if="result.status === 'denied'" class="hh-err">
        Hết lượt miễn phí hôm nay{{ result.xu_cost ? `. Hỏi thêm cần ${result.xu_cost} xu, ví của bạn đang có ${result.have ?? 0} xu` : "" }}.
      </p>
      <p v-else-if="result.status && result.status !== 'done'" class="hh-err">
        {{ result.reply || result.reason || result.status }}
      </p>
      <template v-else>
        <!-- Tổng hợp arbiter -->
        <section class="hh-synth">
          <h3>Câu trả lời chung
            <span v-if="result.paradigm_ok === false" class="hh-flag">⚠ có chỗ nói như đoán trước, xin đọc thận trọng</span>
            <span v-if="result.cached" class="hh-cached">đã hỏi hôm nay</span>
          </h3>
          <div class="hh-synth-body">{{ result.synthesis }}</div>
        </section>
        <!-- Tiếng nói từng sage -->
        <section v-if="result.voices && result.voices.length" class="hh-voices">
          <h4>Từng môn nói gì ({{ result.voices.length }})</h4>
          <details v-for="v in result.voices" :key="v.agent_id" class="hh-voice">
            <summary>{{ v.name || v.agent_id }}</summary>
            <div class="hh-voice-body">{{ v.content }}</div>
          </details>
        </section>
      </template>
    </div>
  </div>
</template>

<style scoped>
.hoi-hermes { max-width: 920px; margin: 0 auto; padding: 12px 0 24px; background: transparent; color: var(--read-text); }
.hh-head h2 { margin: 0 0 .35rem; font-family: var(--font-display); font-size: 1.45rem; color: var(--read-heading); }
.hh-sub { color: var(--read-text-dim); font-size: .9375rem; line-height: 1.65; max-width: 70ch; }
.hh-pickers { display: flex; flex-wrap: wrap; gap: .45rem; align-items: center; margin: 1rem 0; }
.hh-chip { min-height: 36px; padding: .35rem .8rem; border: 1px solid var(--read-border); background: transparent;
  border-radius: 6px; cursor: pointer; color: var(--read-text); font-size: .875rem; }
.hh-chip:hover { border-color: var(--read-rule); color: var(--read-heading); }
.hh-chip.on { background: var(--read-cite-bg); color: var(--read-heading); border-color: var(--read-rule); font-weight: 600; }
.hh-auto { font-size: .84rem; color: var(--read-text-dim); font-style: italic; }
.hh-q { width: 100%; font-family: inherit; font-size: 1rem; padding: .7rem .8rem; border-radius: 8px;
  border: 1px solid var(--read-border); background: var(--read-bg-soft); color: var(--read-text); box-sizing: border-box; }
.hh-q:focus { outline: none; border-color: var(--read-rule); }
.hh-actions { display: flex; gap: .8rem; align-items: center; margin: .7rem 0; flex-wrap: wrap; }
.hh-ask { min-height: 44px; padding: .6rem 1.35rem; border: 1px solid var(--read-rule); border-radius: 8px; font-weight: 700; font-size: .95rem;
  cursor: pointer; background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); }
.hh-ask:hover:not(:disabled) { opacity: .92; }
.hh-ask:disabled { opacity: .6; cursor: wait; }
.hh-note { font-size: .875rem; color: var(--read-text-dim); }
.hh-err { color: var(--accent-red); background: var(--read-cite-bg); border-left: 2px solid var(--accent-red); padding: .55rem .8rem; border-radius: 0 6px 6px 0; }
.hh-progress { color: var(--read-text-dim); background: var(--read-bg-soft); border-left: 2px solid var(--read-rule);
  padding: .6rem .85rem; border-radius: 0 6px 6px 0; font-size: .9rem; line-height: 1.6; }
.hh-result { margin-top: 1.2rem; }
.hh-synth { border: 0; border-left: 2px solid var(--read-rule);
  padding: .85rem 0 .85rem 1.1rem; background: var(--read-cite-bg); border-radius: 0 6px 6px 0; }
.hh-synth h3 { margin: 0 0 .5rem; font-family: var(--font-display); font-size: 1.15rem; color: var(--read-heading); display: flex; gap: .6rem; align-items: center; flex-wrap: wrap; }
.hh-synth-body { white-space: pre-wrap; line-height: 1.75; font-size: 1rem; color: var(--read-text); max-width: 70ch; }
.hh-flag { font-size: .8rem; color: var(--accent-red); font-weight: 500; }
.hh-cached { font-size: .78rem; color: var(--read-text-dim); font-weight: 400; }
.hh-voices { margin-top: 1.2rem; }
.hh-voices h4 { margin: 0 0 .5rem; font-family: var(--font-display); font-size: 1rem; color: var(--read-heading); }
.hh-voice { border: 0; border-top: 1px solid var(--read-border); padding: .2rem 0; }
.hh-voice:last-of-type { border-bottom: 1px solid var(--read-border); }
.hh-voice summary { cursor: pointer; padding: .55rem 0; font-weight: 600; font-size: .95rem; color: var(--read-heading); }
.hh-voice-body { white-space: pre-wrap; line-height: 1.7; font-size: .95rem; padding: .2rem 0 .7rem; max-width: 70ch; }
</style>
