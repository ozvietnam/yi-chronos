<script setup>
/**
 * 4 thẻ kết quả đời thường tức thì (Đợt 2) — nâng cấp biên tập theo gemini-frontend-design
 * và biểu đồ trục 8 chặng đại vận SVG trừ giản theo research-visuals (0đ LLM).
 */
import { computed, reactive, ref, watch } from "vue";
import { BookOpen, ChevronDown, Compass } from "lucide-vue-next";
import { bonTranhBinhPhong } from "../lib/tranhChuTinh.js";
import { giaiMaNguonSach } from "../lib/nguonSachTuVi.js";
import DinhLyInlineDrawer from "./DinhLyInlineDrawer.vue";
import TuViBookSourceModal from "./TuViBookSourceModal.vue";

const props = defineProps({
  tomTat: { type: Object, required: true },
  ten: { type: String, default: "Bạn" },
  sinh: { type: String, default: "" },
  muoiHai: { type: Array, default: () => [] },
});
const emit = defineEmits(["xem-cung", "xem-tranh"]);

const tranhThe = computed(() => bonTranhBinhPhong(props.tomTat.bon_the, props.muoiHai));

const dongThongTin = computed(() => {
  const phan = [];
  if (props.tomTat.nam_am) phan.push(`Năm ${props.tomTat.nam_am}`);
  if (props.tomTat.cuc) phan.push(props.tomTat.cuc);
  if (props.sinh) phan.push(props.sinh);
  return phan.join(" · ");
});

const changList = computed(() => {
  const ds = Array.isArray(props.tomTat.cac_chang_dai_van) ? props.tomTat.cac_chang_dai_van : [];
  if (ds.length < 2) return [];
  const startX = 48;
  const endX = 712;
  const step = (endX - startX) / Math.max(1, ds.length - 1);
  return ds.map((c, i) => ({ ...c, x: Math.round(startX + i * step) }));
});

const activeX = computed(() => {
  const hit = changList.value.find((c) => c.dang_di);
  return hit ? hit.x : 48;
});

function hienTenCung(s) {
  return String(s ?? "").replaceAll("Nô Bộc", "Cộng sự");
}

function tachDam(text) {
  const s = hienTenCung(text);
  if (!s.includes("**")) return [{ text: s, bold: false }];
  const parts = [];
  const re = /\*\*([^\n]+?)\*\*/g;
  let last = 0;
  let m;
  while ((m = re.exec(s)) !== null) {
    if (m.index > last) parts.push({ text: s.slice(last, m.index), bold: false });
    parts.push({ text: m[1], bold: true });
    last = re.lastIndex;
  }
  if (last < s.length) parts.push({ text: s.slice(last), bold: false });
  return parts.length ? parts : [{ text: s, bold: false }];
}

function tachY(text) {
  const s = hienTenCung(text);
  const m = /^([^,;:]{3,36})([,;:]\s*)(.+)$/.exec(s);
  if (!m || ((m[1].match(/\*\*/g) || []).length % 2 !== 0)) {
    return { dau: "", sau: s };
  }
  return { dau: (m[1] + m[2]).replace(/\*\*([^\n]+?)\*\*/g, "$1"), sau: m[3] };
}

const moNguyenLy = reactive({});
const modalSach = ref({
  open: false,
  title: "",
  citation: "",
  quoteText: "",
  bookId: "",
  pageHint: null,
  sourceNote: "",
  isPd: true,
});

watch(() => props.tomTat, () => {
  Object.keys(moNguyenLy).forEach((k) => delete moNguyenLy[k]);
  modalSach.value.open = false;
});

function batTatNguyenLy(ma) {
  moNguyenLy[ma] = !moNguyenLy[ma];
}

function moNguonThe(the) {
  const nguonArr = Array.isArray(the?.nguon) ? the.nguon.filter(Boolean) : [];
  const dau = nguonArr[0] || "Tử Vi Đẩu Số Toàn Thư";
  const info = giaiMaNguonSach(dau);
  modalSach.value = {
    open: true,
    title: info.title,
    citation: nguonArr.join(" · ") || "Đối chiếu từ khung lá số và sách gốc",
    quoteText: Array.isArray(the?.tom_tat) ? the.tom_tat.map((y) => hienTenCung(y).replace(/\*\*([^\n]+?)\*\*/g, "$1")).join(" ") : "",
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: `Mảng đang xem: ${hienTenCung(the?.tieu_de || "")}.`,
    isPd: info.isPd,
  };
}
</script>

<template>
  <section class="btk" aria-label="Bức tranh lá số bằng lời thường">
    <div class="btk-head">
      <p v-if="dongThongTin" class="btk-meta">{{ dongThongTin }}</p>
      <p v-if="tomTat.dai_van" class="btk-van">
        <strong>Chặng {{ tomTat.dai_van.khoang_tuoi }}</strong>
        <span v-if="tomTat.dai_van.tuoi_mu"> ({{ tomTat.dai_van.tuoi_mu }} tuổi âm)</span>:
        trọng tâm xoay quanh <b>{{ hienTenCung(tomTat.dai_van.chu_de_doi_song) }}</b>.
      </p>

      <div v-if="changList.length >= 2" class="btk-timeline-wrap">
        <svg
          class="btk-timeline"
          viewBox="0 0 760 92"
          role="img"
          aria-label="Trục các chặng đại vận mười năm"
        >
          <defs>
            <linearGradient id="btkGoldAxis" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" style="stop-color: var(--read-rule)" />
              <stop offset="65%" style="stop-color: var(--read-han)" />
              <stop offset="100%" style="stop-color: var(--read-vermilion)" />
            </linearGradient>
          </defs>
          <line x1="48" y1="46" x2="712" y2="46" class="btk-axis" />
          <line x1="48" y1="46" :x2="activeX" y2="46" class="btk-axis-done" />
          <g v-for="ch in changList" :key="`${ch.bat_dau}-${ch.cung}`" :class="{ active: ch.dang_di, past: ch.x < activeX }">
            <text :x="ch.x" y="23" text-anchor="middle" class="btk-svg-age">{{ ch.khoang_tuoi }}</text>
            <circle v-if="ch.dang_di" :cx="ch.x" cy="46" r="13" class="btk-svg-halo" />
            <circle :cx="ch.x" cy="46" :r="ch.dang_di ? 6.5 : 4" class="btk-svg-dot" />
            <text :x="ch.x" y="75" text-anchor="middle" class="btk-svg-label">{{ hienTenCung(ch.nhan_ngan || ch.cung_ten) }}</text>
          </g>
        </svg>
      </div>
    </div>

    <div class="btk-grid">
      <article v-for="(the, i) in tomTat.bon_the" :key="the.ma" class="btk-card yi-corners" :style="{ '--stagger': `${i * 55}ms` }">
        <header class="btk-card-head">
          <button
            v-if="tranhThe[i]"
            type="button"
            class="btk-cameo yi-art-mat"
            :aria-label="`Ngắm họa đồ ${tranhThe[i].ten}`"
            @click="emit('xem-tranh', tranhThe[i])"
          >
            <img :src="tranhThe[i].image" :alt="`Họa đồ ${tranhThe[i].ten}`" loading="lazy" decoding="async" />
          </button>
          <div class="btk-head-text">
            <h3>{{ hienTenCung(the.tieu_de) }}</h3>
          </div>
        </header>

        <ul class="btk-list">
          <li v-for="(y, idx) in the.tom_tat" :key="idx">
            <strong v-if="tachY(y).dau" class="btk-lead">{{ tachY(y).dau }}</strong><span><template v-for="(seg, si) in tachDam(tachY(y).sau)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></span>
          </li>
        </ul>

        <p class="btk-soi"><b>Tự soi:</b> <template v-for="(seg, si) in tachDam(the.tu_soi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></p>

        <div class="btk-actions" role="group" aria-label="Truy xuất tại chỗ">
          <button
            type="button"
            class="btk-pill"
            :aria-expanded="Boolean(moNguyenLy[the.ma])"
            @click="batTatNguyenLy(the.ma)"
          >
            <Compass :size="15" aria-hidden="true" />
            Nguyên lý vận hành
          </button>
          <button
            type="button"
            class="btk-pill btk-pill-src"
            @click="moNguonThe(the)"
          >
            <BookOpen :size="15" aria-hidden="true" />
            Nguồn sách &amp; Trích dẫn gốc
          </button>
        </div>

        <DinhLyInlineDrawer :open="Boolean(moNguyenLy[the.ma])" :context-key="the.ma" :toi-da="2" />

        <footer class="btk-foot">
          <span class="btk-src">{{ the.nguon?.length ? `${the.nguon.length} căn cứ sách` : "Khung lá số" }}</span>
          <button type="button" class="btk-link" @click="emit('xem-cung', the.cung_goc)">
            Xem căn cứ cung này
            <ChevronDown :size="16" class="btk-link-ic" />
          </button>
        </footer>
      </article>
    </div>

    <p v-if="tomTat.loi_nhac" class="btk-note">{{ tomTat.loi_nhac }}</p>

    <TuViBookSourceModal
      :open="modalSach.open"
      :title="modalSach.title"
      :citation="modalSach.citation"
      quote-label="Tóm tắt đang xem (không phải nguyên văn cổ thư)"
      :quote-text="modalSach.quoteText"
      :book-id="modalSach.bookId"
      :page-hint="modalSach.pageHint"
      :source-note="modalSach.sourceNote"
      :is-pd="modalSach.isPd"
      @close="modalSach.open = false"
    />
  </section>
</template>

<style scoped>
@keyframes yiCardIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes yiPulseHalo {
  0%, 100% { opacity: 0.42; transform: scale(1); }
  50% { opacity: 0.85; transform: scale(1.18); }
}

.btk {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.btk-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 20px 24px 18px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  border-top: 2px solid var(--read-rule);
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
}
.btk-meta {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-van {
  margin: 0;
  font-size: 1.08rem;
  color: var(--read-text-soft);
  line-height: 1.55;
  max-width: 65ch;
}
.btk-van strong {
  color: var(--read-han);
  font-weight: 700;
}
.btk-van b {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-timeline-wrap {
  margin-top: 10px;
  padding-top: 14px;
  border-top: 1px solid var(--read-border);
  width: 100%;
  overflow-x: auto;
}
.btk-timeline {
  display: block;
  width: 100%;
  min-width: 560px;
  height: auto;
  overflow: visible;
}
.btk-axis {
  stroke: var(--read-border-strong);
  stroke-width: 1.5;
}
.btk-axis-done {
  stroke: url(#btkGoldAxis);
  stroke-width: 2.2;
  stroke-linecap: round;
}
.btk-svg-age {
  font-family: var(--font-sans);
  font-size: 13px;
  fill: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-svg-label {
  font-family: var(--font-display);
  font-size: 13px;
  fill: var(--read-text-soft);
}
.btk-svg-dot {
  fill: var(--read-surface-elevated);
  stroke: var(--read-rule);
  stroke-width: 1.6;
}
g.past .btk-svg-dot {
  fill: var(--read-han);
  stroke: var(--read-surface);
  stroke-width: 1.4;
}
.btk-svg-halo {
  fill: var(--read-vermilion-soft);
  stroke: var(--read-vermilion);
  stroke-width: 1.4;
  transform-box: fill-box;
  transform-origin: center;
  animation: yiPulseHalo 2.6s ease-in-out infinite;
}
g.active .btk-svg-age {
  fill: var(--read-vermilion-text);
  font-weight: 700;
}
g.active .btk-svg-dot {
  fill: var(--read-vermilion);
  stroke: var(--read-surface-elevated);
  stroke-width: 2;
}
g.active .btk-svg-label {
  fill: var(--read-heading);
  font-weight: 700;
}

.btk-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 720px) {
  .btk-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.btk-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px 22px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  animation: yiCardIn 280ms var(--ease-out-quart) both;
  animation-delay: var(--stagger, 0ms);
  transition: transform 200ms var(--ease-out-quart),
              border-color 200ms var(--ease-out-quart),
              box-shadow 200ms var(--ease-out-quart);
}
.btk-card:hover {
  transform: translateY(-2px);
  border-color: var(--read-rule);
}
.btk-card-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 13px;
  border-bottom: 1px solid var(--read-border);
}
.btk-cameo {
  width: 50px;
  height: 75px;
  flex: none;
  padding: 3px;
  border-radius: 4px;
  cursor: pointer;
  overflow: hidden;
  transition: transform 180ms var(--ease-out-quart), border-color 180ms var(--ease-out-quart);
}
.btk-cameo:hover,
.btk-cameo:focus-visible {
  transform: scale(1.04);
  border-color: var(--read-han);
  outline: none;
}
.btk-cameo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 2px;
}
.btk-head-text {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
}
.btk-card-head h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.22rem;
  font-weight: 700;
  color: var(--read-heading);
  line-height: 1.28;
}
.btk-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: 0.98rem;
  line-height: 1.58;
  color: var(--read-text-soft);
}
.btk-list li::marker {
  color: var(--read-han);
}
.btk-lead {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-soi {
  margin: auto 0 0;
  padding: 10px 14px;
  border-left: 3px solid var(--read-rule);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  font-size: 0.875rem;
  color: var(--read-text-soft);
  line-height: 1.55;
}
.btk-soi b {
  color: var(--read-han);
}
.btk-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.btk-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft, #f7f1e5);
  color: var(--read-heading);
  font: inherit;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.btk-pill-src {
  background: var(--read-cite-bg);
  color: var(--read-han);
}
.btk-pill:hover,
.btk-pill:focus-visible {
  border-color: var(--read-rule);
  outline: 2px solid var(--read-rule);
  outline-offset: 1px;
}
.btk-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-top: 6px;
}
.btk-src {
  font-size: 0.84rem;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 40px;
  padding: 4px 0;
  border: 0;
  background: transparent;
  color: var(--read-han);
  font: inherit;
  font-size: 0.875rem;
  font-weight: 700;
  cursor: pointer;
  transition: color 160ms var(--ease-out-quart);
}
.btk-link-ic {
  transition: transform 180ms var(--ease-out-quart);
}
.btk-link:hover,
.btk-link:focus-visible {
  color: var(--read-heading);
  text-decoration: underline;
  text-underline-offset: 4px;
  outline: none;
}
.btk-card:hover .btk-link-ic {
  transform: translateY(2px);
}
.btk-note {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
@media (max-width: 560px) {
  .btk-head { padding: 16px 18px; }
  .btk-card { padding: 18px; }
}
@media (prefers-reduced-motion: reduce) {
  .btk-card,
  .btk-svg-halo {
    animation: none;
  }
  .btk-card,
  .btk-link,
  .btk-link-ic {
    transition: none;
  }
  .btk-card:hover,
  .btk-card:hover .btk-link-ic {
    transform: none;
  }
}
</style>
