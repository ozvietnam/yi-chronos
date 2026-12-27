<script setup>
/**
 * Phễu chuyển đổi 3 nấc (Đợt 3) — ngay dưới 4 thẻ kết quả miễn phí trên Trang đầu:
 *   Nấc 1 (0đ): Đọc thử Phần 1 + Mục lục 10 chương + Hỏi thử câu đang vướng
 *   Nấc 2 (19 xu): Mở nhanh Vận Năm Nay & 12 Tháng Tới (mở ngay tại chỗ, thiếu xu → bật QR Demo/thật)
 *   Nấc 3 (99 xu): Sổ Tay Vận Hành Trọn Đời + Sách PDF lưu giữ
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
  "Cốt cách Mệnh – Thân qua sách cổ",
  "Đường nghề nghiệp và môi trường hợp tính",
  "Cách kiếm, tiêu và giữ tiền",
  "Duyên nợ, gia đạo và người đồng hành",
  "Chỗ dễ vướng nhất cần quan sát sớm",
  "Thân thể và nhịp chăm sóc sức khỏe",
  "Tám chặng Đại vận mười năm",
  "Chi tiết vận năm nay & năm năm tới",
  "Phác đồ tự soi và lời khép lại",
];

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
        <div>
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
          <span class="pmk-tag">Phần 1 · Mở miễn phí</span>
          <p v-for="(y, i) in phanMotDocThu.yDau" :key="i">{{ y }}</p>
          <blockquote v-if="phanMotDocThu.cauSach" class="pmk-quote">
            «{{ phanMotDocThu.cauSach }}»
            <cite v-if="phanMotDocThu.nguonSach">— {{ phanMotDocThu.nguonSach }}</cite>
          </blockquote>
          <p v-if="phanMotDocThu.tuSoi" class="pmk-soi"><b>Câu hỏi tự soi:</b> {{ phanMotDocThu.tuSoi }}</p>
        </div>

        <ol class="pmk-toc">
          <li v-for="(tenChuong, i) in MUC_LUC" :key="i" :class="{ open: i === 0 }">
            <CheckCircle2 v-if="i === 0" :size="15" />
            <Lock v-else :size="14" />
            <span>{{ tenChuong }}</span>
          </li>
        </ol>
      </div>
    </div>

    <div class="pmk-tiers">
      <!-- Nấc 1: Miễn phí -->
      <article class="pmk-tier">
        <div class="pmk-price">Miễn phí <span>0đ</span></div>
        <h4>Lưu lá số & Hỏi thử</h4>
        <p>Lưu hồ sơ lâu dài, nhận <b>10 lượt hỏi nhanh/ngày</b> và quà điểm danh chào mừng.</p>
        <button type="button" class="pmk-btn-outline" @click="hoiChuyenGia">
          <MessageCircle :size="16" />
          {{ isAuthenticated ? "Hỏi một câu ngay" : "Đăng ký miễn phí" }}
        </button>
      </article>

      <!-- Nấc 2: 19 xu -->
      <article class="pmk-tier pmk-tier-mid">
        <div class="pmk-price">Mở nhanh <span>19 xu</span></div>
        <h4>Vận Năm Nay & 12 Tháng</h4>
        <p>Bản đồ chi tiết năm nay theo từng tháng âm lịch, kèm điểm cần chú ý và câu sách đối chiếu. Mở 1 lần xem mãi.</p>
        <button type="button" class="pmk-btn-outline" :disabled="dangMoVan" @click="moVanNam">
          <CalendarRange :size="16" />
          {{ dangMoVan ? "Đang mở…" : (vanNam ? "Xem lại Vận năm nay" : "Mở ngay (19 xu)") }}
        </button>
      </article>

      <!-- Nấc 3: 99 xu -->
      <article class="pmk-tier pmk-tier-hot">
        <span class="pmk-ribbon">Trọn bộ</span>
        <div class="pmk-price">Sổ Tay Đời Người <span>99 xu</span></div>
        <h4>10 Chương + Tệp PDF</h4>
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
        <span class="pmk-tag">{{ vanNam.cung_nam_ten }}</span>
      </div>
      <p class="pmk-vn-intro">{{ vanNam.tong_quan }}</p>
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
.pmk { display: flex; flex-direction: column; gap: 16px; }
.pmk-teaser {
  padding: 18px; border: 1px solid var(--read-rule); border-radius: 12px;
  background: var(--read-surface); color: var(--read-text);
}
.pmk-teaser-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 12px; }
.pmk-teaser-head h3 { margin: 0 0 4px; color: var(--read-heading); }
.pmk-teaser-head p { margin: 0; font-size: 0.94rem; color: var(--read-text-dim); }
.pmk-preview { display: grid; grid-template-columns: 1fr; gap: 14px; margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--read-border); }
@media (min-width: 720px) { .pmk-preview { grid-template-columns: 1.3fr 1fr; } }
.pmk-sample p { margin: 8px 0 0; font-size: 0.94rem; line-height: 1.55; }
.pmk-tag {
  display: inline-block; padding: 2px 10px; border-radius: 999px;
  font-size: 0.78rem; font-weight: 700; color: var(--read-heading);
  background: var(--read-cite-bg); border: 1px solid var(--read-rule);
}
.pmk-quote {
  margin: 10px 0 0; padding: 8px 12px; border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft); border-radius: 0 8px 8px 0; font-size: 0.92rem;
}
.pmk-quote cite { display: block; margin-top: 4px; font-style: normal; font-size: 0.8rem; color: var(--read-text-dim); }
.pmk-soi { font-style: italic; color: var(--read-text-dim); }
.pmk-toc { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 6px; font-size: 0.88rem; }
.pmk-toc li { display: flex; align-items: center; gap: 8px; padding: 5px 8px; border-radius: 6px; color: var(--read-text-dim); background: var(--read-bg-soft); }
.pmk-toc li.open { color: var(--read-heading); font-weight: 600; background: var(--read-cite-bg); }

.pmk-tiers { display: grid; grid-template-columns: 1fr; gap: 12px; }
@media (min-width: 720px) { .pmk-tiers { grid-template-columns: repeat(3, minmax(0, 1fr)); } }
.pmk-tier {
  position: relative; display: flex; flex-direction: column; gap: 8px;
  padding: 16px; border: 1px solid var(--read-border); border-radius: 12px;
  background: var(--read-surface); color: var(--read-text);
}
.pmk-tier-hot { border-color: var(--accent-gold); background: var(--read-cite-bg); }
.pmk-ribbon {
  position: absolute; top: -10px; right: 12px; padding: 2px 10px; border-radius: 999px;
  background: var(--accent-gold); color: var(--bg-app); font-size: 0.74rem; font-weight: 700;
}
.pmk-price { font-size: 0.84rem; color: var(--read-text-dim); display: flex; justify-content: space-between; align-items: baseline; }
.pmk-price span { font-size: 1.05rem; font-weight: 700; color: var(--read-heading); font-variant-numeric: tabular-nums; }
.pmk-tier h4 { margin: 0; font-size: 1.02rem; color: var(--read-heading); }
.pmk-tier p { margin: 0 0 8px; font-size: 0.9rem; color: var(--read-text-dim); line-height: 1.5; flex: 1; }

.pmk-btn-outline, .pmk-btn-gold {
  display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  min-height: 44px; padding: 9px 14px; border-radius: 8px; font: inherit; font-size: 0.92rem; font-weight: 600; cursor: pointer;
}
.pmk-btn-outline { border: 1px solid var(--read-border); background: transparent; color: var(--read-text); }
.pmk-btn-outline:hover { border-color: var(--read-rule); color: var(--read-heading); }
.pmk-btn-gold { border: 1px solid var(--accent-gold); background: var(--accent-gold); color: var(--bg-app); font-weight: 700; }
.pmk-btn-outline:disabled, .pmk-btn-gold:disabled { opacity: 0.6; cursor: wait; }

.pmk-err { margin: 0; color: var(--accent-red); font-size: 0.92rem; }
.pmk-vannam {
  padding: 18px; border: 1px solid var(--read-rule); border-radius: 12px;
  background: var(--read-surface); color: var(--read-text);
}
.pmk-vn-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 6px; }
.pmk-vn-head h4 { margin: 0; color: var(--read-heading); font-size: 1.08rem; }
.pmk-vn-intro { margin: 0 0 12px; font-size: 0.94rem; color: var(--read-text-dim); }
.pmk-months { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (min-width: 720px) { .pmk-months { grid-template-columns: repeat(4, minmax(0, 1fr)); } }
.pmk-month {
  padding: 10px; border: 1px solid var(--read-border); border-radius: 8px;
  background: var(--read-bg-soft); display: flex; flex-direction: column; gap: 4px;
}
.pmk-m-top { display: flex; justify-content: space-between; align-items: baseline; font-size: 0.88rem; }
.pmk-m-top small { color: var(--read-text-faint); font-size: 0.78rem; }
.pmk-m-cung { font-weight: 700; font-size: 0.9rem; color: var(--read-heading); }
.pmk-m-sao { margin: 0; font-size: 0.8rem; color: var(--read-text-dim); }
.pmk-m-tip { margin: 0; font-size: 0.82rem; line-height: 1.4; }
</style>
