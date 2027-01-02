<script setup>
/**
 * Phễu chuyển đổi 3 nấc (Đợt 3) — biên tập phẳng theo gemini-frontend-design
 * kèm dải SVG 12 tháng Vận năm nay trừ giản theo research-visuals.
 */
import { computed, ref, watch } from "vue";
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
  showPricing: { type: Boolean, default: false },
});

const moDocThu = ref(false);
const moBangGia = ref(props.showPricing);
watch(() => props.showPricing, (v) => { moBangGia.value = v; });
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
  "Tám chặng mười năm",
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
    <div class="pmk-teaser yi-double-frame yi-corners">
      <div class="pmk-teaser-head">
        <div class="pmk-book-cover yi-art-mat" aria-hidden="true">
          <img
            src="/art/bich-hoa-dai-van.webp"
            alt=""
            class="pmk-book-img"
            loading="lazy"
            decoding="async"
          />
          <span class="pmk-book-spine"></span>
        </div>

        <div class="pmk-teaser-copy">
          <h3>Sổ tay luận giải lá số của {{ ten }}</h3>
          <p>Xem trước mục lục 10 chương và đọc thử miễn phí Phần 1 từ đúng lá số của bạn.</p>
        </div>
        <button type="button" class="pmk-btn-outline pmk-teaser-cta" @click="batDocThu">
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

    <div class="pmk-upgrade-bar">
      <button
        type="button"
        class="pmk-btn-outline pmk-upgrade-toggle"
        data-test="pmk-upgrade-toggle"
        :aria-expanded="String(moBangGia)"
        aria-controls="pmk-pricing-panel"
        @click="moBangGia = !moBangGia"
      >
        {{ moBangGia ? "Ẩn tùy chọn nâng cấp" : "Xem tùy chọn nâng cấp" }}
      </button>
    </div>

    <div
      id="pmk-pricing-panel"
      v-show="moBangGia"
      class="pmk-pricing-panel"
      data-test="pmk-pricing-panel"
      :aria-hidden="moBangGia ? undefined : 'true'"
      :inert="!moBangGia || undefined"
    >
      <div class="pmk-tiers" :class="{ 'pmk-tiers-2': isAuthenticated }">
        <article v-if="!isAuthenticated" class="pmk-tier">
          <div class="pmk-price"><span>Miễn phí</span><strong>0đ</strong></div>
          <h4>Lưu lá số và hỏi thử</h4>
          <p>Lưu hồ sơ lâu dài, nhận <b>10 lượt hỏi nhanh/ngày</b> và quà điểm danh chào mừng.</p>
          <button type="button" class="pmk-btn-outline" @click="hoiChuyenGia">
            <MessageCircle :size="16" />
            Đăng ký miễn phí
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

        <article class="pmk-tier pmk-tier-hot yi-corners">
          <div class="pmk-price"><span>Trọn bộ 10 chương</span><strong>99 xu</strong></div>
          <h4>Sổ tay đời người và PDF</h4>
          <p>Phân tích sâu trọn lá số: bốn trụ, các thế sao, 8 chặng mười năm, 5 năm tới và tải <b>sách PDF</b> mang tên bạn.</p>
          <button type="button" class="pmk-btn-gold" @click="moSoTay99">
            <Sparkles :size="16" />
            Mở Sổ Tay + PDF (99 xu)
          </button>
        </article>
      </div>
      <p class="pmk-rate-note">Quy đổi: 1 xu = 1.000đ · Mở một lần, lưu lâu dài trong tài khoản.</p>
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
  gap: 20px;
}
.pmk-teaser {
  padding: 22px 24px;
  border-radius: 10px;
  background:
    var(--read-chiaroscuro),
    radial-gradient(ellipse 60% 80% at 0% 0%, var(--read-vermilion-soft), transparent 62%),
    linear-gradient(160deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
}
.pmk-teaser-head {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr) auto;
  align-items: center;
  gap: 18px 22px;
}
.pmk-book-cover {
  position: relative;
  width: 98px;
  padding: 5px;
  border-radius: 2px 6px 6px 2px;
  overflow: hidden;
  flex: none;
}
.pmk-book-img {
  display: block;
  width: 100%;
  aspect-ratio: 480 / 519;
  object-fit: cover;
  border-radius: 1px 3px 3px 1px;
}
.pmk-book-spine {
  position: absolute;
  top: 5px;
  bottom: 5px;
  left: 11px;
  width: 5px;
  border-left: 1px solid var(--read-han);
  background: repeating-linear-gradient(
    180deg,
    transparent 0px,
    transparent 12px,
    var(--read-han) 12px,
    var(--read-han) 14px,
    transparent 14px,
    transparent 24px
  );
  opacity: 0.85;
  pointer-events: none;
}
.pmk-book-spine::before {
  content: "";
  position: absolute;
  top: 0;
  bottom: 0;
  left: -7px;
  width: 6px;
  background: repeating-linear-gradient(
    180deg,
    transparent 0px,
    transparent 12px,
    var(--read-han) 12px,
    var(--read-han) 13.5px,
    transparent 13.5px,
    transparent 24px
  );
}
.pmk-teaser-copy {
  max-width: 58ch;
  min-width: 0;
}
.pmk-teaser-head h3 {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: 1.32rem;
  font-weight: 800;
  color: var(--read-heading);
}
.pmk-teaser-head p {
  margin: 0;
  font-size: 0.96rem;
  color: var(--read-text-soft);
}
.pmk-preview {
  display: grid;
  grid-template-columns: 1fr;
  gap: 24px;
  margin-top: 20px;
  padding-top: 20px;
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
  font-weight: 700;
  color: var(--read-han);
}
.pmk-sample p {
  margin: 8px 0 0;
  font-size: 1rem;
  line-height: 1.65;
  color: var(--read-text-soft);
}
.pmk-quote {
  margin: 12px 0 0;
  padding: 10px 14px;
  border-left: 3px solid var(--read-rule);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  font-size: 1rem;
  font-family: var(--font-display);
  color: var(--read-heading);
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
  font-weight: 700;
}
.pmk-toc-ic {
  flex: none;
  color: var(--read-han);
}

.pmk-upgrade-bar {
  display: flex;
  justify-content: center;
}
.pmk-upgrade-toggle {
  min-height: 44px;
  padding: 8px 18px;
  border-color: var(--read-border);
  background: transparent;
  color: var(--read-text-soft);
  font-size: 0.9rem;
  font-weight: 600;
}
.pmk-upgrade-toggle:hover {
  border-color: var(--read-han);
  color: var(--read-heading);
  background: var(--read-surface-elevated);
}
.pmk-pricing-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pmk-tiers {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 720px) {
  .pmk-upgrade-bar {
  display: flex;
  justify-content: center;
}
.pmk-upgrade-toggle {
  min-height: 44px;
  padding: 8px 18px;
  border-color: var(--read-border);
  background: transparent;
  color: var(--read-text-soft);
  font-size: 0.9rem;
  font-weight: 600;
}
.pmk-upgrade-toggle:hover {
  border-color: var(--read-han);
  color: var(--read-heading);
  background: var(--read-surface-elevated);
}
.pmk-pricing-panel {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.pmk-tiers {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .pmk-tiers.pmk-tiers-2 {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.pmk-rate-note {
  margin: -8px 0 0;
  font-size: 0.82rem;
  color: var(--read-text-dim);
  text-align: center;
}
.pmk-tier {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 20px 20px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  transition: transform 200ms var(--ease-out-quart), border-color 200ms var(--ease-out-quart);
}
.pmk-tier:hover {
  transform: translateY(-2px);
  border-color: var(--read-border-strong);
}
.pmk-tier-hot {
  border: 1.5px solid var(--read-rule);
  background:
    var(--read-chiaroscuro),
    radial-gradient(ellipse 80% 60% at 50% 0%, var(--read-vermilion-soft), transparent 68%),
    linear-gradient(168deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
}
.pmk-price {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-dim);
}
.pmk-tier-hot .pmk-price span {
  color: var(--read-vermilion-text);
  font-weight: 700;
}
.pmk-price strong {
  font-family: var(--font-display);
  font-size: 1.65rem;
  font-weight: 800;
  line-height: 1;
  color: var(--read-heading);
  font-variant-numeric: tabular-nums;
}
.pmk-tier-hot .pmk-price strong {
  font-size: 1.85rem;
  color: var(--read-han);
}
.pmk-tier h4 {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 700;
  color: var(--read-heading);
}
.pmk-tier p {
  margin: 0 0 8px;
  font-size: 0.9rem;
  color: var(--read-text-soft);
  line-height: 1.55;
  flex: 1;
}

.pmk-btn-outline,
.pmk-btn-gold {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 46px;
  padding: 10px 18px;
  border-radius: 6px;
  font: inherit;
  font-size: 0.92rem;
  font-weight: 700;
  cursor: pointer;
  transition: background-color 180ms var(--ease-out-quart),
              border-color 180ms var(--ease-out-quart),
              color 180ms var(--ease-out-quart),
              transform 140ms var(--ease-spring),
              filter 160ms var(--ease-out-quart);
}
.pmk-btn-outline:active,
.pmk-btn-gold:active {
  transform: scale(0.98);
}
.pmk-btn-outline {
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-heading);
}
.pmk-btn-outline:hover {
  border-color: var(--read-han);
  color: var(--read-han);
}
.pmk-btn-gold {
  border: 1px solid var(--read-btn-bg);
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  box-shadow: var(--read-btn-shadow);
}
.pmk-btn-gold:hover {
  filter: brightness(1.06);
}
.pmk-btn-outline:disabled,
.pmk-btn-gold:disabled {
  opacity: 0.6;
  cursor: wait;
}

.pmk-err {
  margin: 0;
  color: var(--read-red);
  font-size: 0.9rem;
}
.pmk-vannam {
  padding: 20px 24px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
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
  font-size: 1.2rem;
}
.pmk-vn-cung {
  font-size: 0.875rem;
  font-weight: 700;
  color: var(--read-han);
}
.pmk-vn-intro {
  margin: 0 0 14px;
  font-size: 1rem;
  color: var(--read-text-soft);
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
  stroke-width: 2;
}
.pmk-svg-dot {
  fill: var(--read-surface-elevated);
  stroke: var(--read-border-strong);
  stroke-width: 1.5;
}
.pmk-svg-ring {
  fill: var(--read-vermilion-soft);
  stroke: var(--read-vermilion);
  stroke-width: 1.25;
}
.pmk-svg-top,
.pmk-svg-bot {
  font-family: var(--font-sans);
  font-size: 13px;
  fill: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
g.hot .pmk-svg-dot {
  fill: var(--read-vermilion);
  stroke: var(--read-han);
}
g.hot .pmk-svg-top {
  fill: var(--read-heading);
  font-weight: 700;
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
  font-weight: 700;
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
  color: var(--read-text-soft);
}
@media (max-width: 719px) {
  .pmk-teaser-head {
    grid-template-columns: 80px minmax(0, 1fr);
  }
  .pmk-book-cover {
    width: 80px;
  }
  .pmk-teaser-cta {
    grid-column: 1 / -1;
    width: 100%;
  }
}
@media (max-width: 560px) {
  .pmk-teaser { padding: 18px; }
}
@media (prefers-reduced-motion: reduce) {
  .pmk-tier,
  .pmk-btn-outline,
  .pmk-btn-gold {
    transition: none;
  }
  .pmk-tier:hover,
  .pmk-btn-outline:active,
  .pmk-btn-gold:active {
    transform: none;
  }
}
</style>
