<script setup>
/**
 * Phễu chuyển đổi 3 nấc (Đợt 3) — biên tập phẳng theo gemini-frontend-design
 * kèm dải SVG 12 tháng Vận năm nay trừ giản theo research-visuals.
 */
import { computed, ref } from "vue";
import { BookOpen, CalendarRange, CheckCircle2, Lock, MessageCircle, Sparkles } from "lucide-vue-next";
import { isAuthenticated, sessionToken } from "../stores/authStore.js";
import { activePerson } from "../stores/userDataStore.js";
import { baoViDoi } from "../stores/viXu.js";
import { ghiBuoc } from "../lib/buoc.js";
import { moDangKy, sangMuc } from "../lib/loiDeHieu.js";
import NapXuQrModal from "./NapXuQrModal.vue";

const props = defineProps({
  tomTat: { type: Object, default: null },
  ten: { type: String, default: "Bạn" },
  muoiHai: { type: Array, default: () => [] },
});

const moDocThu = ref(false);
const vanNam = ref(null);
const dangMoVan = ref(false);
const loiVan = ref("");
const hienNap = ref(false);
const thieuXu = ref(0);
const sauKhiNap = ref(null);

const MUC_LUC = [
  "Tổng quan khí chất và nền tảng gốc",
  "Cốt cách Mệnh và Thân qua sách cổ",
  "Đường nghề nghiệp và môi trường hợp tính",
  "Cách kiếm, tiêu và giữ tiền",
  "Duyên nợ, gia đạo và người đồng hành",
  "Chỗ dễ vướng nhất cần quan sát sớm",
  "Thân thể và nhịp chăm sóc sức khỏe",
  "Tám chặng Đại vận mười năm",
  "Chi tiết vận năm nay và năm năm tới",
  "Phác đồ tự soi và lời khép lại",
];

const TRONG_TAM_CUNG = new Set(["menh", "quan_loc", "tai_bach", "phu_the", "thien_di"]);

const phanMotDocThu = computed(() => {
  const menh = props.muoiHai.find((c) => c.cung === "menh");
  const cau = menh?.cau?.find((x) => !x.benh_nang && !x.chua_chac);
  return {
    yDau: props.tomTat?.bon_the?.[0]?.tom_tat || [],
    cauSach: cau?.loi || "",
    nguonSach: cau?.nguon?.join(" · ") || "",
    tuSoi: menh?.tu_soi || "",
  };
});

const daiThangSvg = computed(() => {
  const ds = Array.isArray(vanNam.value?.muoi_hai_thang) ? vanNam.value.muoi_hai_thang : [];
  if (!ds.length) return [];
  const startX = 36;
  const endX = 684;
  const step = ds.length > 1 ? (endX - startX) / (ds.length - 1) : 0;
  return ds.map((th, i) => ({
    ...th,
    x: Math.round(startX + i * step),
    noiBat: TRONG_TAM_CUNG.has(th.cung) || /Mệnh|Quan|Tài/i.test(String(th.cung_ten || "")),
  }));
});

function batDocThu() {
  moDocThu.value = !moDocThu.value;
  if (moDocThu.value) ghiBuoc("mo_doc_thu");
}

function authHeaders(json = false) {
  const h = json ? { "Content-Type": "application/json" } : {};
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

async function moVanNam() {
  if (!isAuthenticated.value) {
    moDangKy("signup");
    return;
  }
  const personKey = activePerson.value?.person_key || "self";
  dangMoVan.value = true;
  loiVan.value = "";
  ghiBuoc("mo_van_nam");
  try {
    const r = await fetch("/api/hermes/van-nam-nhanh", {
      method: "POST",
      headers: authHeaders(true),
      credentials: "include",
      body: JSON.stringify({ person_key: personKey }),
    });
    const d = await r.json().catch(() => ({}));
    if (r.status === 402) {
      thieuXu.value = Number(d.missing || Math.max(1, (d.need || 19) - (d.have || 0)));
      sauKhiNap.value = () => moVanNam();
      hienNap.value = true;
      return;
    }
    if (!r.ok) {
      loiVan.value = d.detail || "Chưa mở được bài Vận năm nay. Xin thử lại.";
      return;
    }
    vanNam.value = d;
    baoViDoi();
    ghiBuoc("nhan_van_nam");
  } catch {
    loiVan.value = "Mạng bị gián đoạn. Xin thử lại sau ít phút.";
  } finally {
    dangMoVan.value = false;
  }
}

function moSoTay99() {
  if (!isAuthenticated.value) {
    moDangKy("signup");
    return;
  }
  sangMuc("deep-reading");
}

function hoiChuyenGia() {
  if (!isAuthenticated.value) {
    moDangKy("signup");
    return;
  }
  sangMuc("hoi-hermes");
}

function onNapXong() {
  hienNap.value = false;
  const tiep = sauKhiNap.value;
  sauKhiNap.value = null;
  if (typeof tiep === "function") tiep();
}
</script>

<template>
  <section class="pmk" aria-label="Đọc sâu và mở khóa">
    <div class="pmk-teaser">
      <div class="pmk-teaser-head">
        <div class="pmk-teaser-copy">
          <h3>Sổ Tay Vận Hành Lá Số Của {{ ten }}</h3>
          <p>Xem trước mục lục 10 chương và đọc thử miễn phí Phần 1 từ đúng lá số của bạn.</p>
        </div>
        <button type="button" class="pmk-btn-outline" @click="batDocThu">
          <BookOpen :size="16" />
          {{ moDocThu ? "Thu gọn bản thử" : "Đọc thử Phần 1" }}
        </button>
      </div>

      <div v-if="moDocThu" class="pmk-preview">
        <div class="pmk-sample">
          <p class="pmk-sample-label">Phần 1 mở miễn phí</p>
          <p v-for="(y, i) in phanMotDocThu.yDau" :key="i">{{ y }}</p>
          <blockquote v-if="phanMotDocThu.cauSach" class="pmk-quote">
            «{{ phanMotDocThu.cauSach }}»
            <cite v-if="phanMotDocThu.nguonSach">{{ phanMotDocThu.nguonSach }}</cite>
          </blockquote>
          <p v-if="phanMotDocThu.tuSoi" class="pmk-soi"><b>Câu hỏi tự soi:</b> {{ phanMotDocThu.tuSoi }}</p>
        </div>

        <ol class="pmk-toc">
          <li v-for="(tenChuong, i) in MUC_LUC" :key="i" :class="{ open: i === 0 }">
            <CheckCircle2 v-if="i === 0" :size="15" class="pmk-toc-ic" />
            <Lock v-else :size="14" class="pmk-toc-ic" />
            <span>{{ tenChuong }}</span>
          </li>
        </ol>
      </div>
    </div>

    <div class="pmk-tiers">
      <article class="pmk-tier">
        <div class="pmk-price"><span>Miễn phí</span><strong>0đ</strong></div>
        <h4>Lưu lá số và hỏi thử</h4>
        <p>Lưu hồ sơ lâu dài, nhận <b>10 lượt hỏi nhanh/ngày</b> và quà điểm danh chào mừng.</p>
        <button type="button" class="pmk-btn-outline" @click="hoiChuyenGia">
          <MessageCircle :size="16" />
          {{ isAuthenticated ? "Hỏi một câu ngay" : "Đăng ký miễn phí" }}
        </button>
      </article>

      <article class="pmk-tier">
        <div class="pmk-price"><span>Mở nhanh</span><strong>19 xu</strong></div>
        <h4>Vận năm nay 12 tháng</h4>
        <p>Bản đồ từng tháng âm lịch kèm điểm cần chú ý và câu sách đối chiếu. Mở một lần xem mãi.</p>
        <button type="button" class="pmk-btn-outline" :disabled="dangMoVan" @click="moVanNam">
          <CalendarRange :size="16" />
          {{ dangMoVan ? "Đang mở…" : (vanNam ? "Xem lại Vận năm nay" : "Mở ngay (19 xu)") }}
        </button>
      </article>

      <article class="pmk-tier pmk-tier-hot">
        <div class="pmk-price"><span>Trọn bộ 10 chương</span><strong>99 xu</strong></div>
        <h4>Sổ tay đời người và PDF</h4>
        <p>Phân tích sâu trọn lá số: bốn trụ, các thế sao, 8 chặng đại vận, 5 năm tới và tải <b>sách PDF</b> mang tên bạn.</p>
        <button type="button" class="pmk-btn-gold" @click="moSoTay99">
          <Sparkles :size="16" />
          Mở Sổ Tay + PDF (99 xu)
        </button>
      </article>
    </div>

    <p v-if="loiVan" class="pmk-err" role="alert">{{ loiVan }}</p>

    <section v-if="vanNam" class="pmk-vannam" aria-label="Kết quả Vận năm nay">
      <div class="pmk-vn-head">
        <h4>Vận năm {{ vanNam.target_year }} ({{ vanNam.nam_can_chi }})</h4>
        <span class="pmk-vn-cung">{{ vanNam.cung_nam_ten }}</span>
      </div>
      <p class="pmk-vn-intro">{{ vanNam.tong_quan }}</p>

      <div v-if="daiThangSvg.length" class="pmk-vn-svg-wrap">
        <svg class="pmk-vn-svg" viewBox="0 0 720 68" role="img" aria-label="Dải nhịp mười hai tháng năm nay">
          <line x1="36" y1="34" x2="684" y2="34" class="pmk-svg-axis" />
          <g v-for="th in daiThangSvg" :key="th.thang_duong" :class="{ hot: th.noiBat }">
            <circle v-if="th.noiBat" :cx="th.x" cy="34" r="9" class="pmk-svg-ring" />
            <circle :cx="th.x" cy="34" :r="th.noiBat ? 4.5 : 3" class="pmk-svg-dot" />
            <text :x="th.x" y="16" text-anchor="middle" class="pmk-svg-top">T{{ th.thang_duong }}</text>
            <text :x="th.x" y="58" text-anchor="middle" class="pmk-svg-bot">Âm {{ th.thang_am }}</text>
          </g>
        </svg>
      </div>

      <div class="pmk-months">
        <div v-for="th in vanNam.muoi_hai_thang" :key="th.thang_duong" class="pmk-month">
          <div class="pmk-m-top">
            <strong>Tháng {{ th.thang_duong }}</strong>
            <small>Âm T.{{ th.thang_am }}</small>
          </div>
          <div class="pmk-m-cung">{{ th.cung_ten }}</div>
          <p v-if="th.sao?.length" class="pmk-m-sao">{{ th.sao.join(", ") }}</p>
          <p v-if="th.goi_y" class="pmk-m-tip">{{ th.goi_y }}</p>
        </div>
      </div>
    </section>

    <NapXuQrModal
      v-if="hienNap"
      :thieu-xu="thieuXu"
      @close="hienNap = false; sauKhiNap = null"
      @done="onNapXong"
    />
  </section>
</template>

<style scoped>
.pmk {
  display: flex;
  flex-direction: column;
  gap: 24px;
}
.pmk-teaser {
  padding: 20px 0 4px;
  border-top: 1px solid var(--read-border);
}
.pmk-teaser-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 14px;
}
.pmk-teaser-copy {
  max-width: 58ch;
}
.pmk-teaser-head h3 {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--read-heading);
}
.pmk-teaser-head p {
  margin: 0;
  font-size: 1rem;
  color: var(--read-text-dim);
}
.pmk-preview {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  margin-top: 20px;
  padding: 20px 0;
  border-top: 1px solid var(--read-border);
}
@media (min-width: 720px) {
  .pmk-preview {
    grid-template-columns: 1.35fr 1fr;
  }
}
.pmk-sample-label {
  margin: 0 0 8px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-heading);
}
.pmk-sample p {
  margin: 8px 0 0;
  font-size: 1rem;
  line-height: 1.65;
}
.pmk-quote {
  margin: 12px 0 0;
  padding: 4px 0 4px 14px;
  border-left: 2px solid var(--read-rule);
  font-size: 1rem;
  font-family: var(--font-display);
  color: var(--read-text);
}
.pmk-quote cite {
  display: block;
  margin-top: 4px;
  font-family: var(--font-sans);
  font-style: normal;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.pmk-soi {
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.pmk-toc {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  font-size: 0.875rem;
}
.pmk-toc li {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 0;
  border-bottom: 1px solid var(--read-border);
  color: var(--read-text-dim);
}
.pmk-toc li:last-child {
  border-bottom: 0;
}
.pmk-toc li.open {
  color: var(--read-heading);
  font-weight: 600;
}
.pmk-toc-ic {
  flex: none;
  opacity: 0.85;
}

.pmk-tiers {
  display: grid;
  grid-template-columns: 1fr;
  border-top: 1px solid var(--read-border);
  border-bottom: 1px solid var(--read-border);
}
@media (min-width: 720px) {
  .pmk-tiers {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
.pmk-tier {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 22px 0;
  border-bottom: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text);
}
.pmk-tier:last-child {
  border-bottom: 0;
}
@media (min-width: 720px) {
  .pmk-tier {
    padding: 22px 20px;
    border-bottom: 0;
    border-right: 1px solid var(--read-border);
  }
  .pmk-tier:first-child {
    padding-left: 0;
  }
  .pmk-tier:last-child {
    padding-right: 0;
    border-right: 0;
  }
  .pmk-tier-hot {
    padding: 22px 20px !important;
  }
}
.pmk-tier-hot {
  border-top: 2px solid var(--accent-gold);
  background: var(--read-cite-bg);
  padding-inline: 16px;
}
.pmk-price {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.pmk-price strong {
  font-size: 1.125rem;
  font-weight: 700;
  color: var(--read-heading);
  font-variant-numeric: tabular-nums;
}
.pmk-tier h4 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.125rem;
  font-weight: 600;
  color: var(--read-heading);
}
.pmk-tier p {
  margin: 0 0 10px;
  font-size: 0.875rem;
  color: var(--read-text-dim);
  line-height: 1.55;
  flex: 1;
}

.pmk-btn-outline,
.pmk-btn-gold {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 10px 16px;
  border-radius: 8px;
  font: inherit;
  font-size: 0.875rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 180ms cubic-bezier(0.22, 1, 0.36, 1),
              border-color 180ms cubic-bezier(0.22, 1, 0.36, 1),
              color 180ms cubic-bezier(0.22, 1, 0.36, 1);
}
.pmk-btn-outline {
  border: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text);
}
.pmk-btn-outline:hover {
  border-color: var(--read-rule);
  color: var(--read-heading);
}
.pmk-btn-gold {
  border: 1px solid var(--accent-gold);
  background: var(--accent-gold);
  color: var(--bg-app);
  font-weight: 700;
}
.pmk-btn-gold:hover {
  background: var(--accent-gold-soft);
  border-color: var(--accent-gold-soft);
}
.pmk-btn-outline:disabled,
.pmk-btn-gold:disabled {
  opacity: 0.6;
  cursor: wait;
}

.pmk-err {
  margin: 0;
  color: var(--accent-red);
  font-size: 0.875rem;
}
.pmk-vannam {
  padding-top: 12px;
  border-top: 1px solid var(--read-rule);
  color: var(--read-text);
}
.pmk-vn-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 6px;
}
.pmk-vn-head h4 {
  margin: 0;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 1.125rem;
}
.pmk-vn-cung {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-link);
}
.pmk-vn-intro {
  margin: 0 0 14px;
  font-size: 1rem;
  color: var(--read-text-dim);
  max-width: 65ch;
}
.pmk-vn-svg-wrap {
  width: 100%;
  overflow-x: auto;
  margin-bottom: 12px;
}
.pmk-vn-svg {
  display: block;
  width: 100%;
  min-width: 540px;
  height: auto;
}
.pmk-svg-axis {
  stroke: var(--read-border);
  stroke-width: 1.5;
}
.pmk-svg-dot {
  fill: var(--read-border);
  stroke: var(--read-bg);
  stroke-width: 1.5;
}
.pmk-svg-ring {
  fill: none;
  stroke: var(--accent-gold);
  stroke-width: 1.25;
  opacity: 0.45;
}
.pmk-svg-top,
.pmk-svg-bot {
  font-family: var(--font-sans);
  font-size: 13px;
  fill: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
g.hot .pmk-svg-dot {
  fill: var(--accent-gold);
}
g.hot .pmk-svg-top {
  fill: var(--read-heading);
  font-weight: 600;
}
.pmk-months {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 0 20px;
  border-top: 1px solid var(--read-border);
}
@media (min-width: 720px) {
  .pmk-months {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}
.pmk-month {
  padding: 12px 0;
  border-bottom: 1px solid var(--read-border);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.pmk-m-top {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 0.875rem;
  font-variant-numeric: tabular-nums;
}
.pmk-m-top small {
  color: var(--read-text-dim);
  font-size: 0.875rem;
}
.pmk-m-cung {
  font-weight: 600;
  font-size: 1rem;
  color: var(--read-heading);
}
.pmk-m-sao {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.pmk-m-tip {
  margin: 0;
  font-size: 0.875rem;
  line-height: 1.45;
}
@media (prefers-reduced-motion: reduce) {
  .pmk-btn-outline,
  .pmk-btn-gold {
    transition: none;
  }
}
</style>
