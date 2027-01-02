<script setup>
/**
 * Ngăn kéo bung TẠI CHỖ 2–3 Định Lý Gốc 5 tầng sát ngữ cảnh đang xem (`decisions/0059`).
 * 0 giật cuộn mất trang · dùng bộ đệm chung `taiDinhLyGoc()` · 0 LLM.
 */
import { onBeforeUnmount, ref, watch } from "vue";
import { taiDinhLyGoc, timDinhLyChoNguCanh } from "../lib/nguonSachTuVi.js";

const props = defineProps({
  open: { type: Boolean, default: false },
  contextKey: { type: String, default: "toan_cuc" },
  toiDa: { type: Number, default: 2 },
});

const NHAN_5_TANG = [
  ["bao_toan", "Phần bù trừ"],
  ["pho_thanh_troc", "Khi sáng và khi căng"],
  ["tien_trinh_ngu_uan", "Nhịp cảm xúc → phản ứng"],
  ["dong_khi_chieu_duyen", "Cách gặp đúng người"],
  ["khe_tinh_thuc", "Khe tỉnh thức"],
];

const dangTai = ref(false);
const loi = ref("");
const danhSach = ref([]);
let alive = true;
let seq = 0;

async function nap() {
  const cur = ++seq;
  dangTai.value = true;
  loi.value = "";
  try {
    const all = await taiDinhLyGoc();
    if (!alive || cur !== seq) return;
    danhSach.value = timDinhLyChoNguCanh(props.contextKey, all, props.toiDa);
  } catch {
    if (alive && cur === seq) {
      loi.value = "Chưa tải được nguyên lý vận hành lúc này. Bạn thử bấm lại sau nhé.";
    }
  } finally {
    if (alive && cur === seq) dangTai.value = false;
  }
}

watch(
  () => [props.open, props.contextKey],
  ([mo]) => {
    if (mo) void nap();
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  alive = false;
  seq += 1;
});
</script>

<template>
  <section v-if="open" class="dli-panel" role="region" aria-label="Nguyên lý vận hành năm tầng">
    <p v-if="dangTai" class="dli-note">Đang mở nguyên lý vận hành…</p>
    <p v-else-if="loi" class="dli-err" role="alert">{{ loi }}</p>
    <div v-else class="dli-list">
      <article v-for="item in danhSach" :key="item.id" class="dli-card">
        <header class="dli-card-head">
          <strong class="dli-title">{{ item.ten }}</strong>
          <span class="dli-mon">{{ (item.mon || "").trim() || "Tử Vi" }}</span>
        </header>
        <p v-if="item.tom_tat_doi_thuong" class="dli-short">{{ item.tom_tat_doi_thuong }}</p>
        <div
          v-if="item.tuong_thien_nhien || item.tuong_hien_dai_thuan || item.tuong_hien_dai_qua_tai"
          class="dli-ht"
        >
          <p v-if="item.tuong_thien_nhien"><b>Thiên nhiên:</b> {{ item.tuong_thien_nhien }}</p>
          <p v-if="item.tuong_hien_dai_thuan"><b>Khi thuận nhịp:</b> {{ item.tuong_hien_dai_thuan }}</p>
          <p v-if="item.tuong_hien_dai_qua_tai"><b>Khi quá tải:</b> {{ item.tuong_hien_dai_qua_tai }}</p>
        </div>
        <dl class="dli-tiers">
          <template v-for="[khoa, nhan] in NHAN_5_TANG" :key="khoa">
            <div v-if="item[khoa]" class="dli-tier" :class="{ 'dli-tier-khe': khoa === 'khe_tinh_thuc' }">
              <dt>{{ nhan }}</dt>
              <dd>{{ item[khoa] }}</dd>
            </div>
          </template>
        </dl>
      </article>
    </div>
  </section>
</template>

<style scoped>
.dli-panel {
  margin-top: 8px;
  padding: 10px 12px;
  border: 1px solid rgba(154, 116, 56, 0.34);
  border-radius: 8px;
  background: rgba(251, 247, 239, 0.92);
}
.dli-note,
.dli-err {
  margin: 0;
  font-size: calc(0.87rem * var(--btk-scale, 1));
  color: #5b4628;
}
.dli-err {
  color: #8c3b2b;
}
.dli-list {
  display: grid;
  gap: 8px;
}
.dli-card {
  padding: 9px 11px;
  border: 1px solid rgba(180, 150, 95, 0.28);
  border-radius: 6px;
  background: #fffdf9;
}
.dli-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
}
.dli-title {
  font-size: calc(0.9rem * var(--btk-scale, 1));
  color: #3c2f1c;
}
.dli-mon {
  font-size: calc(0.72rem * var(--btk-scale, 1));
  font-weight: 600;
  padding: 1px 8px;
  border-radius: 999px;
  border: 1px solid rgba(180, 150, 95, 0.32);
  background: rgba(242, 234, 216, 0.75);
  color: #6b5026;
}
.dli-short {
  margin: 4px 0 0;
  font-size: calc(0.86rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: #4f4331;
}
.dli-ht {
  margin-top: 6px;
  padding: 5px 8px;
  border-radius: 5px;
  background: rgba(245, 238, 223, 0.65);
}
.dli-ht p {
  margin: 2px 0;
  font-size: calc(0.83rem * var(--btk-scale, 1));
  line-height: 1.44;
  color: #362c1e;
}
.dli-tiers {
  margin: 6px 0 0;
  display: grid;
  gap: 5px;
}
.dli-tier dt {
  font-size: calc(0.77rem * var(--btk-scale, 1));
  font-weight: 700;
  color: #7b5d2b;
}
.dli-tier dd {
  margin: 0;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: #2f281d;
}
.dli-tier-khe {
  border-left: 3px solid #8a6a35;
  padding: 3px 0 3px 8px;
  background: rgba(242, 234, 216, 0.55);
  border-radius: 0 5px 5px 0;
}
</style>
