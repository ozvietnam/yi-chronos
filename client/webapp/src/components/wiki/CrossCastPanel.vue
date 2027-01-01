<script setup>
// Đặt vài quẻ gieo cùng dịp cạnh nhau. Chỉ kê lời hào và thế Thể, Dụng của từng quẻ: sách không dạy cộng nhiều quẻ thành một lời đoán.
import { ref } from "vue";
import { loiDeHieu } from "../../lib/loiDeHieu.js";

const lucNay = () => new Date(Date.now() - new Date().getTimezoneOffset() * 60_000).toISOString().slice(0, 16);
const moi = () => ({ label: "", luc: lucNay(), intent: "general" });
const cacViec = ref([]);
const que = ref([moi(), moi()]);
const kq = ref(null);
const loading = ref(false);
const error = ref("");

let soSeq = 0;
function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

fetch("/api/yi-wiki/intents")
  .then((r) => (r.ok ? r.json().catch(() => null) : null))
  .then((raw) => {
    const d = asPlainObj(raw);
    if (d?.status === "ok" && Array.isArray(d.intents)) cacViec.value = d.intents;
  })
  .catch(() => {});

async function so() {
  const seq = ++soSeq;
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/yi-wiki/correlate", { method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ entries: que.value.map((q, i) => ({ ...q, label: q.label.trim() || `Quẻ ${i + 1}` })) }) });
    if (seq !== soSeq) return;
    if (!r.ok) { error.value = loiDeHieu(r.status); return; }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== soSeq) return;
    const data = asPlainObj(raw);
    if (!data) { error.value = loiDeHieu(0); return; }
    kq.value = data;
  } catch {
    if (seq === soSeq) error.value = loiDeHieu(0);
  } finally {
    if (seq === soSeq) loading.value = false;
  }
}
</script>

<template>
  <div class="sq reading-surface">
    <p class="phu">Khi cùng một dịp bạn hỏi vài việc khác nhau, đặt các quẻ cạnh nhau để thấy chỗ giống và khác.</p>
    <div v-for="(q, i) in que" :key="i" class="sq-o">
      <label>Việc<input v-model="q.label" type="text" maxlength="120" :placeholder="`Quẻ ${i + 1}`" /></label>
      <label>Lúc nghĩ tới<input v-model="q.luc" type="datetime-local" /></label>
      <label>Loại việc<select v-model="q.intent"><option v-for="v in cacViec" :key="v.key" :value="v.key">{{ v.label }}</option></select></label>
      <button type="button" :disabled="que.length <= 2" :aria-label="`Bỏ quẻ ${i + 1}`" @click="que.splice(i, 1)">Bỏ</button>
    </div>
    <div class="sq-nut">
      <button type="button" class="chinh" :disabled="loading" @click="so">{{ loading ? "Đang xếp…" : "Đặt cạnh nhau" }}</button>
      <button type="button" :disabled="que.length >= 6" @click="que.push(moi())">Thêm một quẻ</button>
    </div>
    <p v-if="error" class="loi" role="alert">{{ error }}</p>
    <template v-if="kq">
      <p v-for="(nhan, ten) in kq.trung" :key="ten">Cùng ra quẻ {{ ten }}: {{ nhan.join(", ") }}.</p>
      <article v-for="h in kq.hang" :key="h.label + h.viec">
        <h4>{{ h.label }}: quẻ {{ h.que }}, hào {{ h.hao }} động</h4>
        <blockquote>{{ h.loi_hao }}</blockquote>
        <p>Bên bạn là {{ h.the }}, bên việc là {{ h.dung }}: {{ h.quan_he }}. Về cuối đổi sang quẻ {{ h.bien }}, quẻ ấy {{ h.cuoi }}.</p>
      </article>
    </template>
  </div>
</template>

<style scoped>
.sq { padding: 12px clamp(12px, 3vw, 20px) 16px; border: 1px solid var(--read-border); border-radius: 10px; }
.sq .phu { color: var(--read-text-dim); }
.sq .loi { color: var(--accent-red); }
.sq-o { display: grid; grid-template-columns: 1.4fr 1fr 1fr auto; gap: 10px; align-items: end; margin: 10px 0; }
.sq label { display: flex; flex-direction: column; gap: 4px; min-width: 0; font-size: calc(14px * var(--reading-scale)); line-height: 1.5; color: var(--read-text-dim); }
.sq input, .sq select { width: 100%; min-height: 46px; margin: 0; padding: 8px 10px; box-sizing: border-box; font: inherit; font-size: 16px; color: var(--read-text);
  background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; }
.sq button { min-height: 46px; padding: 10px 16px; font: inherit; line-height: 1.3; color: var(--read-text); background: transparent; border: 1px solid var(--read-border); border-radius: 8px; cursor: pointer; }
.sq button.chinh { color: var(--bg-app); background: var(--accent-gold); border-color: var(--accent-gold); font-weight: 700; }
.sq button:disabled { opacity: 0.5; cursor: default; }
.sq-nut { display: flex; flex-wrap: wrap; gap: 10px; }
.sq article { margin: 16px 0; }
.sq h4 { margin: 0 0 4px; }
.sq blockquote { margin: 6px 0; padding: 6px 12px; border-left: 3px solid var(--read-rule); background: var(--read-cite-bg); }
@media (max-width: 720px) { .sq-o { grid-template-columns: minmax(0, 1fr); padding-bottom: 12px; border-bottom: 1px solid var(--read-border); } }
</style>
