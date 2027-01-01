<script setup>
/**
 * PhuThaiViModal — hiển thị Phú Thái Vi (太微赋) — bài phú mở đầu Q1 Tử Vi
 * Đẩu Số Toàn Thư của Trần Đoàn / Phan Hy Doãn.
 *
 * Source: data/yi_publishing/translations/tuvidauso-zh/p0016 + p0017
 * Load via API: /api/yi-publishing/pages/tuvidauso-zh/16 + 17
 *
 * Hiển thị 2 lớp: Hán-Việt (italic) + Luận giải (main).
 */
import { ref, onMounted, onBeforeUnmount, watch } from "vue";
import WikiText from "./WikiText.vue";
import RefBlock from "./RefBlock.vue";

const props = defineProps({
  visible: { type: Boolean, default: false },
});
const emit = defineEmits(["close"]);

const loading = ref(false);
const error = ref("");
const passages = ref([]);  // [{hanviet, luangiai, giaithichdande}]
const sourceMeta = ref({
  book: "Tử Vi Đẩu Số Toàn Thư",
  hanzi: "紫微斗数全书",
  chapter: "Quyển 1 · Phú Thái Vi (太微赋)",
  author: "Trần Đoàn (Hy Di tiên sinh) — Phan Hy Doãn bổ tập",
  source_pages: "TVDSTT Q.1 — tr.16-17",
});

// View mode: which layers to show
const showHanViet = ref(true);
const showLuanGiai = ref(false);
const showDanDa = ref(true);   // default ON — đây là lớp chính cho người mới

let phien = 0;
let activeCtrl = null;
function abortActive() {
  phien += 1;
  const ctrl = activeCtrl;
  activeCtrl = null;
  ctrl?.abort();
  loading.value = false;
}
async function loadPhu() {
  abortActive();
  const so = phien;
  const ctrl = typeof AbortController === "function" ? new AbortController() : null;
  activeCtrl = ctrl;
  const fetchOpts = ctrl ? { signal: ctrl.signal } : undefined;
  loading.value = true;
  error.value = "";
  passages.value = [];
  try {
    // Try Layer 3 endpoint first (preferred — has all 3 layers)
    const r3 = await fetch("/api/yi-publishing/phu/phu-thai-vi", fetchOpts);
    if (so !== phien) return;
    if (r3.ok) {
      const d = await r3.json().catch(() => null);
      if (so !== phien) return;
      if (d && typeof d === "object" && !Array.isArray(d) && d.status === "ok" && Array.isArray(d.passages) && d.passages.length) {
        const clean = d.passages
          .filter((p) => p && typeof p === "object" && !Array.isArray(p))
          .map((p) => ({
            hanviet: p.hanviet || "",
            luangiai: p.luangiai || "",
            giaithichdande: p.giaithichdande || "",
          }));
        if (clean.length) {
          passages.value = clean;
          return;
        }
      }
    }
    // Fallback: load 2-layer from raw translation pages
    const out = [];
    for (const pg of [16, 17]) {
      const r = await fetch(`/api/yi-publishing/pages/tuvidauso-zh/${pg}`, fetchOpts);
      if (so !== phien) return;
      if (!r.ok) throw new Error(`HTTP ${r.status}`);
      const d = await r.json().catch(() => null);
      if (so !== phien) return;
      if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu trang Phú Thái Vi không hợp lệ.");
      if (d.status !== "ok") continue;
      for (const region of Array.isArray(d.regions) ? d.regions : []) {
        if (!region || !["text", "title", "paragraph"].includes(region.type)) continue;
        for (const line of Array.isArray(region.lines) ? region.lines : []) {
          const tr = line?.translation || {};
          const hv = tr.text_vi || "";
          const lg = tr.text_vi_luangiai || "";
          if (hv || lg) {
            out.push({ hanviet: hv, luangiai: lg, giaithichdande: "" });
          }
        }
      }
    }
    if (so === phien) passages.value = out;
  } catch (e) {
    if (so !== phien || e?.name === "AbortError") return;
    error.value = e?.message || String(e);
  } finally {
    if (activeCtrl === ctrl) activeCtrl = null;
    if (so === phien) loading.value = false;
  }
}

onMounted(() => {
  if (props.visible) loadPhu();
});

onBeforeUnmount(() => abortActive());

watch(() => props.visible, (v) => {
  if (v) {
    if (!passages.value.length) loadPhu();
  } else {
    abortActive();
  }
});
</script>

<template>
  <div v-if="visible" class="ptv-modal-backdrop" @click.self="emit('close')">
    <div class="ptv-modal">
      <header class="ptv-head">
        <div>
          <h2>📜 Phú Thái Vi</h2>
          <p class="ptv-hanzi">{{ sourceMeta.hanzi.substring(0, 5) }} 太微赋</p>
        </div>
        <button class="ptv-close" @click="emit('close')" aria-label="Đóng">✕</button>
      </header>

      <div class="ptv-meta">
        <div><b>{{ sourceMeta.book }}</b> · {{ sourceMeta.chapter }}</div>
        <div class="ptv-author">{{ sourceMeta.author }}</div>
      </div>
      <RefBlock kind="cite">{{ sourceMeta.source_pages }}</RefBlock>

      <div class="ptv-intro">
        <p>
          <em>Phú Thái Vi</em> là bài phú mở đầu Quyển 1 của <b>Tử Vi Đẩu Số Toàn Thư</b>, đặt nền móng
          cho toàn bộ học thuyết. Đây là <b>QUY TẮC CHUNG cho mọi lá số</b> (không phải lá số riêng anh).
          Mỗi câu là một <b>nguyên lý đoán mệnh</b> được Trần Đoàn cô đọng hơn 1000 năm trước.
        </p>
      </div>

      <!-- Layer toggle — chọn cách đọc -->
      <div class="ptv-layer-toggle">
        <label :class="{ active: showDanDa }">
          <input type="checkbox" v-model="showDanDa" />
          🟢 Giải thích dân dã <small>(người mới nên đọc)</small>
        </label>
        <label :class="{ active: showLuanGiai }">
          <input type="checkbox" v-model="showLuanGiai" />
          🟡 Luận giải học thuật <small>(có thuật ngữ Tử Vi)</small>
        </label>
        <label :class="{ active: showHanViet }">
          <input type="checkbox" v-model="showHanViet" />
          📜 Hán-Việt nguyên văn <small>(đối chiếu)</small>
        </label>
      </div>

      <div v-if="loading" class="ptv-loading">Đang tải Phú...</div>
      <div v-if="error" class="ptv-error" role="alert">Lỗi: {{ error }}</div>

      <div v-if="passages.length" class="ptv-passages">
        <div v-for="(p, idx) in passages" :key="idx" class="ptv-passage">
          <p class="ptv-hanviet" v-if="showHanViet && p.hanviet">
            <span class="ptv-marker">音</span>
            <span>{{ p.hanviet }}</span>
          </p>
          <p class="ptv-luangiai" v-if="showLuanGiai && p.luangiai">
            <span class="ptv-marker">義</span>
            <WikiText :text="p.luangiai" />
          </p>
          <p class="ptv-danda" v-if="showDanDa && p.giaithichdande">
            <span class="ptv-marker ptv-marker-danda">解</span>
            <WikiText :text="p.giaithichdande" />
          </p>
          <p class="ptv-danda ptv-danda-missing" v-else-if="showDanDa && !p.giaithichdande">
            <em>(chưa có giải thích dân dã)</em>
          </p>
        </div>
      </div>

      <footer class="ptv-foot">
        <small>
          📚 Phú này là <b>tuyên ngôn nền tảng</b> của Tử Vi Đẩu Số.
          Dùng để đối chiếu khi luận đoán mệnh — mỗi câu là 1 quy tắc.
        </small>
        <button class="ptv-close-btn" @click="emit('close')">Đóng</button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.ptv-modal-backdrop {
  position: fixed; inset: 0;
  background: rgba(0, 0, 0, 0.85);
  backdrop-filter: blur(6px);
  z-index: 2000;
  display: flex; justify-content: center; align-items: center;
  padding: 1rem;
}
.ptv-modal {
  background: var(--read-surface);
  color: var(--read-text);
  border: 2px solid var(--read-border-strong);
  border-radius: 10px;
  max-width: 820px;
  width: 100%;
  max-height: 92vh;
  display: flex; flex-direction: column;
  box-shadow: 0 30px 90px rgba(0, 0, 0, 0.7);
  font-family: "Charter", "Iowan Old Style", Georgia, serif;
}
.ptv-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  padding: 1.2rem 1.5rem 0.5rem;
  border-bottom: 2px solid var(--read-border-strong);
}
.ptv-head h2 { margin: 0; color: var(--read-heading); font-size: 1.6rem; }
.ptv-hanzi {
  margin: 0.2rem 0 0;
  font-family: "Songti SC", "Noto Serif CJK SC", serif;
  color: var(--read-han); font-size: 1.1rem; letter-spacing: 0.1em;
}
.ptv-close {
  background: none; border: none; font-size: 1.3rem;
  color: var(--read-text-dim); cursor: pointer; padding: 0.3rem 0.5rem;
}
.ptv-close:hover { color: var(--read-heading); }

.ptv-meta {
  padding: 0.5rem 1.5rem;
  font-size: 0.82rem;
  color: var(--read-text-dim);
  border-bottom: 1px dashed var(--read-border-strong);
}
.ptv-meta b { color: var(--read-heading); }
.ptv-author { font-style: italic; margin-top: 0.15rem; }

.ptv-intro {
  padding: 0.7rem 1.5rem;
  font-size: 0.88rem;
  color: var(--read-text-soft);
  background: var(--read-cite-bg);
  border-bottom: 1px solid var(--read-border);
}
.ptv-intro p { margin: 0; line-height: 1.7; }
.ptv-intro em { color: var(--read-han); font-weight: 600; }
.ptv-intro b { color: var(--read-heading); }

.ptv-passages {
  flex: 1; overflow-y: auto;
  padding: 0.7rem 1.5rem 0.8rem;
}
.ptv-passage {
  margin: 0.45rem 0;
  padding: 0.55rem 0.7rem;
  background: var(--read-bg-soft);
  border-left: 3px solid var(--read-border-strong);
  border-radius: 0 4px 4px 0;
  page-break-inside: avoid;
}
.ptv-hanviet, .ptv-luangiai {
  margin: 0;
  display: flex; gap: 0.4rem; align-items: flex-start;
  line-height: 1.6;
}
.ptv-hanviet {
  font-style: italic;
  color: var(--read-han);
  font-size: 0.92rem;
  border-bottom: 1px dashed var(--read-border);
  padding-bottom: 0.35rem;
  margin-bottom: 0.35rem;
}
.ptv-luangiai {
  color: var(--read-text);
  font-size: 1rem;
}
.ptv-marker {
  font-family: "Songti SC", serif;
  font-style: normal;
  font-weight: 700;
  color: var(--read-vermilion-text);
  font-size: 0.95em;
  flex-shrink: 0;
  width: 1.3em;
}

/* Layer toggle */
.ptv-layer-toggle {
  display: flex; flex-wrap: wrap;
  gap: 0.5rem;
  padding: 0.6rem 1.5rem;
  border-bottom: 1px solid var(--read-border);
  background: var(--read-overlay-subtle);
}
.ptv-layer-toggle label {
  display: inline-flex; align-items: center; gap: 0.35rem;
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  padding: 0.3rem 0.7rem;
  border-radius: 4px;
  cursor: pointer; font-size: 0.78rem;
  color: var(--read-text-soft);
  transition: background-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart);
  user-select: none;
}
.ptv-layer-toggle label.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: var(--read-rule);
}
.ptv-layer-toggle label small {
  opacity: 0.8; font-size: 0.72rem;
}
.ptv-layer-toggle input[type="checkbox"] { accent-color: var(--read-rule); }

/* Layer 3 — Giải thích dân dã */
.ptv-danda {
  margin: 0.35rem 0 0 0;
  display: flex; gap: 0.4rem; align-items: flex-start;
  line-height: 1.65;
  color: var(--read-text);
  font-size: 1rem;
  background: var(--read-note-bg);
  padding: 0.4rem 0.55rem;
  border-radius: 3px;
  border-left: 3px solid var(--read-jade);
}
.ptv-marker-danda {
  color: var(--read-jade-soft);
}
.ptv-danda-missing {
  color: var(--read-text-dim);
  font-style: italic;
  background: transparent;
  border-left: 3px solid var(--read-border);
}

.ptv-loading, .ptv-error {
  padding: 1.5rem;
  text-align: center;
  color: var(--read-text-dim);
}
.ptv-error { color: var(--read-vermilion-text); }

.ptv-foot {
  padding: 0.75rem 1.5rem;
  border-top: 1px solid var(--read-border);
  display: flex; justify-content: space-between; align-items: center;
  background: var(--read-bg-soft);
}
.ptv-foot small { color: var(--read-text-dim); font-size: 0.75rem; max-width: 70%; }
.ptv-foot small b { color: var(--read-heading); }
.ptv-close-btn {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg); border: none;
  padding: 0.5rem 1.1rem;
  border-radius: 4px;
  cursor: pointer;
  font-family: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  box-shadow: var(--read-btn-shadow);
}
.ptv-close-btn:hover { filter: brightness(1.06); }
</style>
