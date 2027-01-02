<script setup>
/**
 * HaoSpacedRepetition — Anki-style spaced repetition cho 343 hào card.
 *
 * Algorithm SM-2 đơn giản (Pyotr Wozniak 1985):
 *   - 4 ratings: Again (forget), Hard, Good, Easy
 *   - Track per card: ef (ease factor 1.3-2.5), interval (days), reps, due_date
 *   - State persist localStorage (no backend)
 *
 * UI:
 *   - Front: tên hào (Quẻ N TênQuẻ · Sơ Cửu)
 *   - Click "Show" → Back (Lời hào + tâm pháp)
 *   - 4 rating buttons → calculate next due
 *   - Daily limit: 20 new + reviewed today
 */
import { ref, computed, onMounted } from "vue";

const LS_KEY = "yi_hao_sr_v1";
const DAILY_LIMIT_NEW = 20;

const cards = ref([]);
const state = ref({});  // {card_id: {ef, interval, reps, due_iso}}
const loading = ref(false);
const error = ref("");

const currentIdx = ref(0);
const showBack = ref(false);
const sessionDone = ref(false);

// Stats
const stats = computed(() => {
  const today = new Date().toISOString().slice(0, 10);
  let learned = 0, due = 0, total = cards.value.length;
  for (const c of cards.value) {
    const s = state.value[c.card_id];
    if (s) {
      learned++;
      if (s.due_iso <= today) due++;
    }
  }
  return { learned, due, total, new_left: total - learned };
});

// Queue: due cards first, then new ones (cap DAILY_LIMIT_NEW)
const todayQueue = computed(() => {
  const today = new Date().toISOString().slice(0, 10);
  const dueCards = [];
  const newCards = [];
  for (const c of cards.value) {
    const s = state.value[c.card_id];
    if (s) {
      if (s.due_iso <= today) dueCards.push(c);
    } else {
      newCards.push(c);
    }
  }
  return [...dueCards, ...newCards.slice(0, DAILY_LIMIT_NEW)];
});

const currentCard = computed(() => todayQueue.value[currentIdx.value] || null);

function loadState() {
  try {
    const raw = localStorage.getItem(LS_KEY);
    if (raw) state.value = JSON.parse(raw);
  } catch (e) { /* ignore */ }
}

function saveState() {
  localStorage.setItem(LS_KEY, JSON.stringify(state.value));
}

async function loadCards() {
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/yi-wiki/kinh-dich/cards");
    if (!r.ok) throw new Error(`HTTP ${r.status}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (!d || !Array.isArray(d.cards)) throw new Error("Dữ liệu thẻ ôn tập không hợp lệ.");
    cards.value = d.cards;
  } catch (e) {
    error.value = String(e?.message || e);
  } finally {
    loading.value = false;
  }
}

// SM-2 simplified
function rate(quality) {
  // 0 = again, 3 = hard, 4 = good, 5 = easy
  const card = currentCard.value;
  if (!card) return;
  const s = state.value[card.card_id] || { ef: 2.5, interval: 0, reps: 0 };

  if (quality < 3) {
    // Again — reset
    s.reps = 0;
    s.interval = 1;
  } else {
    s.reps += 1;
    if (s.reps === 1) s.interval = 1;
    else if (s.reps === 2) s.interval = 6;
    else s.interval = Math.round(s.interval * s.ef);
    s.ef = Math.max(1.3, s.ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02)));
  }

  const due = new Date();
  due.setDate(due.getDate() + s.interval);
  s.due_iso = due.toISOString().slice(0, 10);
  state.value[card.card_id] = s;
  saveState();

  // Next card
  showBack.value = false;
  currentIdx.value++;
  if (currentIdx.value >= todayQueue.value.length) {
    sessionDone.value = true;
  }
}

function restart() {
  currentIdx.value = 0;
  showBack.value = false;
  sessionDone.value = false;
}

function resetAll() {
  if (!confirm("Xoá toàn bộ tiến độ ôn tập? (Thẻ đã học sẽ quay lại trạng thái 'mới')")) return;
  state.value = {};
  saveState();
  restart();
}

// Markdown rendering for back content
function renderBack(text) {
  if (!text) return "";
  return text
    .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
    .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
    .replace(/_([^_]+)_/g, "<i>$1</i>")
    .replace(/\n/g, "<br>");
}

onMounted(() => {
  loadState();
  loadCards();
});
</script>

<template>
  <div class="hsr">
    <header class="hsr-head">
      <h3>🎴 Học 343 Hào — Ôn Tập Lặp Lại</h3>
      <div class="hsr-stats">
        <span><b>{{ stats.learned }}</b>/{{ stats.total }} đã học</span>
        <span class="due"><b>{{ stats.due }}</b> đến hạn ôn</span>
        <span>{{ stats.new_left }} chưa học</span>
        <button class="btn-reset" @click="resetAll" title="Xoá toàn bộ tiến độ ôn tập">↻ Đặt lại</button>
      </div>
    </header>

    <div v-if="loading" class="hsr-status">Đang tải thẻ...</div>
    <div v-if="error" class="hsr-error" role="alert">{{ error }}</div>

    <div v-if="!loading && !error">
      <div v-if="sessionDone || !currentCard" class="hsr-done">
        <p>✨ Hoàn thành phiên hôm nay! Quay lại sau hoặc đặt lại để học thêm.</p>
        <button @click="restart">↻ Học lại</button>
      </div>

      <div v-else class="hsr-card-wrap">
        <div class="hsr-progress">
          {{ currentIdx + 1 }} / {{ todayQueue.length }} hôm nay
        </div>

        <div class="hsr-card">
          <div class="hsr-front">
            <div class="card-prompt">{{ currentCard.front }}</div>
            <div class="card-meta" :title="currentCard.lookup_key ? `Mã tra cứu: ${currentCard.lookup_key}` : undefined">
              {{ currentCard.hexagram_structure }} · Hào {{ currentCard.hao_num }}
            </div>
          </div>

          <div v-if="!showBack" class="hsr-show-back">
            <button class="btn-show" @click="showBack = true">Hiển thị lời hào + tâm pháp</button>
          </div>

          <div v-else class="hsr-back" v-html="renderBack(currentCard.back)"></div>
        </div>

        <div v-if="showBack" class="hsr-actions">
          <button class="btn-rate btn-again" @click="rate(0)">
            <b>Quên</b><br><small>1 ngày</small>
          </button>
          <button class="btn-rate btn-hard" @click="rate(3)">
            <b>Khó</b><br><small>~6 ngày</small>
          </button>
          <button class="btn-rate btn-good" @click="rate(4)">
            <b>Ổn</b><br><small>~15 ngày</small>
          </button>
          <button class="btn-rate btn-easy" @click="rate(5)">
            <b>Dễ</b><br><small>~25 ngày</small>
          </button>
        </div>
      </div>
    </div>

    <p class="hsr-foot">
      ⓘ Lặp lại ngắt quãng (SM-2). Tiến độ được lưu trên trình duyệt này. Mỗi ngày tối đa {{ DAILY_LIMIT_NEW }} thẻ mới.
    </p>
  </div>
</template>

<style scoped>
.hsr {
  padding: 1rem;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 8px;
  margin: 0.5rem 0;
}
.hsr-head {
  display: flex; align-items: center; justify-content: space-between;
  flex-wrap: wrap; gap: 0.8rem; margin-bottom: 0.6rem;
}
.hsr-head h3 { margin: 0; color: var(--read-jade-soft); font-size: 1rem; }
.hsr-stats {
  display: flex; gap: 0.8rem; font-size: 0.85rem; align-items: center; flex-wrap: wrap;
}
.hsr-stats span { color: var(--read-text-soft); }
.hsr-stats .due { color: var(--read-han); }
.btn-reset {
  background: var(--read-vermilion-soft); border: 1px solid color-mix(in srgb, var(--read-vermilion) 40%, transparent);
  color: var(--read-vermilion-text); padding: 0.2rem 0.5rem; border-radius: 4px; cursor: pointer;
  font-size: 0.75rem;
}
.hsr-status, .hsr-error {
  padding: 1rem; text-align: center; color: var(--read-text-dim);
}
.hsr-done {
  text-align: center; padding: 2rem; color: var(--read-text-dim);
}
.hsr-done button {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 0.45rem 1rem; border-radius: 6px; cursor: pointer;
  margin-top: 0.5rem;
}
.hsr-progress {
  color: var(--read-text-dim); font-size: 0.85rem; margin-bottom: 0.4rem;
}
.hsr-card {
  background: var(--read-bg-soft); border-radius: 8px;
  border: 1px solid var(--read-border);
  padding: 1.2rem;
  min-height: 250px;
}
.hsr-front .card-prompt {
  font-size: 1.4rem; font-weight: 600; color: var(--read-han); text-align: center;
  margin-bottom: 0.5rem;
}
.hsr-front .card-meta {
  font-size: 0.85rem; color: var(--read-text-dim); text-align: center;
  margin-bottom: 1rem;
}
.hsr-show-back { text-align: center; margin: 1rem 0; }
.btn-show {
  background: var(--read-btn-grad); border: none;
  color: var(--read-btn-fg); font-weight: 600; padding: 0.6rem 1.5rem; border-radius: 6px; cursor: pointer;
  font-size: 0.95rem;
}
.hsr-back {
  background: var(--read-cite-bg); border-left: 2px solid var(--read-han);
  padding: 0.8rem 1rem; border-radius: 4px;
  font-size: 0.92rem; line-height: 1.6; color: var(--read-text);
}
.hsr-back :deep(b) { color: var(--read-han); }
.hsr-back :deep(i) { color: var(--read-text-soft); }
.hsr-actions {
  display: grid; grid-template-columns: repeat(4, 1fr); gap: 0.4rem;
  margin-top: 1rem;
}
.btn-rate {
  padding: 0.55rem 0.25rem; border-radius: 6px; cursor: pointer; border: 1px solid var(--read-border);
  text-align: center; font-size: 0.85rem; transition: filter 150ms var(--ease-out-quart);
  font-weight: 600;
}
.btn-rate:hover { filter: brightness(1.08); }
.btn-rate small { opacity: 0.85; font-size: 0.75rem; font-weight: 400; }
.btn-again { background: var(--read-vermilion); color: #fffaf0; border-color: var(--read-vermilion); }
.btn-hard { background: var(--read-cite-bg); color: var(--read-han); border-color: var(--read-han); }
.btn-good { background: var(--read-jade); color: #fffaf0; border-color: var(--read-jade); }
.btn-easy { background: var(--hanh-thuy); color: #fffaf0; border-color: var(--hanh-thuy); }
.hsr-foot {
  margin-top: 0.6rem; font-size: 0.75rem; color: var(--read-text-faint);
}
</style>
