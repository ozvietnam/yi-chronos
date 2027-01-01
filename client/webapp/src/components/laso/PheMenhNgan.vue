<script setup>
/** Bài đọc sâu năm phần, miễn phí: câu sách thật do máy chủ in, lời giải do máy viết (ADR-0021). */
import { ref, watch } from "vue";
import BaiDocSau from "../BaiDocSau.vue";
import { khoaNguoi } from "./useTheoLaSo.js";

defineProps({ hien: { type: Boolean, default: false } });

const pheMenh = ref(null);
const pheMenhLoading = ref(false);
let phien = 0;
watch(khoaNguoi, () => { phien += 1; pheMenh.value = null; pheMenhLoading.value = false; });   // bài của ai chỉ hiện dưới lá của người ấy

function asPlainObj(data) {
  return data && typeof data === "object" && !Array.isArray(data) ? data : null;
}

async function loadPheMenh(force = false) {
  const personKey = khoaNguoi();
  if (!personKey) return;
  const so = ++phien;
  pheMenhLoading.value = true;
  let ra;
  try {
    if (!force) {
      const cacheResp = await fetch(`/api/tu-vi/analyze/${encodeURIComponent(personKey)}/phe_menh`);
      if (so !== phien || personKey !== khoaNguoi()) return;
      if (cacheResp.ok) {
        let raw = null;
        try { raw = await cacheResp.json(); } catch { raw = null; }
        ra = asPlainObj(raw);
      } else {
        ra = null;
      }
      if (so !== phien || personKey !== khoaNguoi()) return;
    }
    if (!ra || ra.status !== "ok" || !asPlainObj(ra?.phe_menh) || force) {
      const postResp = await fetch("/api/tu-vi/analyze/phe_menh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ person_key: personKey, force }),
      });
      if (so !== phien || personKey !== khoaNguoi()) return;
      let rawBody = null;
      try { rawBody = await postResp.json(); } catch { rawBody = null; }
      const body = asPlainObj(rawBody);
      if (!postResp.ok || body?.status !== "ok" || !asPlainObj(body?.phe_menh)) {
        const msg = typeof body?.message === "string" ? body.message : "";
        ra = {
          error: (typeof body?.detail === "string" ? body.detail : null)
            || msg
            || (!postResp.ok ? `HTTP ${postResp.status}` : "Dữ liệu phê mệnh không hợp lệ."),
        };
      } else {
        ra = body;
      }
    }
  } catch (e) {
    ra = { error: String(e?.message || e) };
  }
  if (so !== phien || personKey !== khoaNguoi()) return;
  pheMenh.value = ra;
  pheMenhLoading.value = false;
}
</script>

<template>
  <!-- ── Đọc sâu 5 phần: câu sách thật do máy chủ in, lời giải do máy viết (ADR-0021) ── -->
  <section v-show="hien" class="phe-menh-block">
    <header class="pm-head">
      <h4>📜 Đọc sâu lá số: câu sách và lời giải</h4>
      <div class="pm-actions">
        <button v-if="(!pheMenh || pheMenh.error) && !pheMenhLoading" class="pm-btn" @click="loadPheMenh(false)">
          {{ pheMenh?.error ? "↻ Thử lại" : "✨ Tạo phê mệnh" }}
        </button>
        <button v-if="pheMenh && !pheMenh.error && !pheMenhLoading" class="pm-btn pm-regen" @click="loadPheMenh(true)">
          🔄 Viết lại
        </button>
      </div>
    </header>

    <p v-if="!pheMenh && !pheMenhLoading" class="pm-intro">
      Mỗi phần mở bằng câu sách thật hợp với lá số này, có tên sách và số trang, rồi giải nghĩa bằng lời thường.
      Để soi mình, không để đoán trước. Khoảng một phút, miễn phí.
    </p>

    <p v-if="pheMenhLoading" class="pm-loading">
      ⏳ Đang chọn câu sách và viết lời giải... (khoảng một phút)
    </p>

    <p v-if="pheMenh?.error" class="pm-error" role="alert">⚠ {{ pheMenh.error }}</p>

    <div v-if="pheMenh?.phe_menh && !pheMenh.error" class="pm-content">
      <article v-if="pheMenh.phe_menh.khai_de" class="pm-section pm-khai-de">
        <h5>🌅 Mở bài</h5>
        <BaiDocSau :text="pheMenh.phe_menh.khai_de" />
      </article>
      <article v-if="pheMenh.phe_menh.menh_than" class="pm-section pm-menh-than">
        <h5>🪞 Con người: Mệnh và Thân</h5>
        <BaiDocSau :text="pheMenh.phe_menh.menh_than" />
      </article>
      <article v-if="pheMenh.phe_menh.dai_van" class="pm-section pm-dai-van">
        <h5>🌊 Mười năm đang đi</h5>
        <BaiDocSau :text="pheMenh.phe_menh.dai_van" />
      </article>
      <article v-if="pheMenh.phe_menh.canh_bao" class="pm-section pm-canh-bao">
        <h5>💚 Chỗ dễ vướng</h5>
        <BaiDocSau :text="pheMenh.phe_menh.canh_bao" />
      </article>
      <article v-if="pheMenh.phe_menh.ket_tam_an" class="pm-section pm-tam-an">
        <h5>🌸 Khép lại</h5>
        <BaiDocSau :text="pheMenh.phe_menh.ket_tam_an" />
      </article>
      <p v-if="pheMenh.paradigm_note" class="pm-paradigm">💡 {{ pheMenh.paradigm_note }}</p>
    </div>
  </section>
</template>

<style scoped>
/* ━━━━━━━━ Đọc sâu 5 phần ━━━━━━━━ */
.phe-menh-block {
  margin: 18px 0;
  padding: 16px 18px;
  background: linear-gradient(180deg, var(--read-cite-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border);
  border-radius: 8px;
}
.pm-head { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
.pm-head h4 { margin: 0; color: var(--read-heading); font-size: 14px; }
/* Thân cư — trọng tâm & hậu vận (grounded, có nguồn) */
.pm-actions { display: flex; align-items: center; gap: 8px; }
.pm-btn {
  background: var(--read-btn-grad);
  border: none;
  color: var(--read-btn-fg);
  padding: 6px 14px;
  border-radius: 5px;
  font-size: 12px;
  cursor: pointer;
  font-weight: 600;
  box-shadow: var(--read-btn-shadow);
  transition: transform 0.15s var(--ease-out-quart);
}
.pm-btn:hover { transform: translateY(-1px); }
.pm-regen { background: var(--read-cite-bg); border: 1px solid var(--read-rule); color: var(--read-han); box-shadow: none; }

.pm-intro {
  font-size: 12.5px;
  color: var(--read-text-soft);
  line-height: 1.55;
  margin: 8px 0 0;
}
.pm-intro b { color: var(--read-heading); }
.pm-loading { font-size: 13px; color: var(--read-han); font-style: italic; padding: 12px; }
.pm-error { font-size: 12.5px; color: var(--read-vermilion-text); padding: 10px; background: var(--read-vermilion-soft); border-radius: 4px; }

.pm-content { display: flex; flex-direction: column; gap: 10px; margin-top: 10px; }
.pm-section {
  padding: 12px 14px;
  background: var(--read-surface);
  border-left: 3px solid var(--read-border-strong);
  border-radius: 0 5px 5px 0;
}
.pm-khai-de { border-left-color: var(--read-han); }
.pm-menh-than { border-left-color: var(--read-jade); }
.pm-dai-van { border-left-color: var(--read-rule); }
.pm-canh-bao { border-left-color: var(--read-green); }
.pm-tam-an { border-left-color: var(--read-vermilion); }

.pm-section h5 {
  margin: 0 0 6px;
  font-size: 12.5px;
  font-weight: 600;
}
.pm-khai-de h5 { color: var(--read-han); }
.pm-menh-than h5 { color: var(--read-jade-soft); }
.pm-dai-van h5 { color: var(--read-heading); }
.pm-canh-bao h5 { color: var(--read-green); }
.pm-tam-an h5 { color: var(--read-vermilion-text); }

.pm-paradigm {
  margin: 10px 0 0;
  padding: 8px 12px;
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-jade);
  font-size: 11.5px;
  color: var(--read-text-soft);
  line-height: 1.55;
  font-style: italic;
  border-radius: 0 3px 3px 0;
}
</style>
