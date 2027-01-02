<script setup>
import { computed } from "vue";

// Thước Tự Soi Chuyển Hóa 4 Nấc (10% · 20% · 30% · 40%) — Quyết định 0053 Vòng 2.
// Thuần trình bày trong bộ nhớ tạm: không lưu trữ, không gọi mạng, không dùng thuật ngữ Hán Việt nghề.
const props = defineProps({
  ruler: {
    type: Object,
    required: true,
  },
});

const steps = computed(() =>
  Array.isArray(props.ruler?.bon_nac) ? props.ruler.bon_nac : [],
);

const statusClass = computed(() => {
  const code = props.ruler?.huong_chuyen_hoa_vi;
  if (code === "lam_trong") return "is-clear";
  if (code === "can_lang_lai") return "is-rest";
  return "is-neutral";
});

const statusBadge = computed(() => {
  const code = props.ruler?.huong_chuyen_hoa_vi;
  if (code === "lam_trong") return "Đang làm sáng rõ";
  if (code === "can_lang_lai") return "Nên lắng lại";
  return "Chưa đủ dấu hiệu";
});

const imagery = computed(() => {
  const ht = props.ruler?.hinh_tuong_de_lien_tuong;
  if (!ht || !ht.thien_nhien_vi || !ht.doi_song_2027_vi) return null;
  return ht;
});

function barTone(score) {
  if (score === 3) return "tone-bright";
  if (score === 2) return "tone-steady";
  if (score === 1) return "tone-dim";
  return "tone-empty";
}
</script>

<template>
  <section
    class="t4n-card"
    :class="statusClass"
    aria-label="Thước tự soi 4 nấc chuyển hóa"
  >
    <header class="t4n-head">
      <div class="t4n-title-row">
        <h3 class="t4n-title">
          {{ ruler.tieu_de_vi || "Thước tự soi 4 nấc chuyển hóa" }}
        </h3>
        <span class="t4n-badge">{{ statusBadge }}</span>
      </div>
      <p v-if="ruler.ket_luan_15s_vi" class="t4n-conclusion">
        {{ ruler.ket_luan_15s_vi }}
      </p>
      <p v-if="ruler.nut_that_goc_vi" class="t4n-bottleneck">
        <strong>Lưu ý nếp gốc:</strong> {{ ruler.nut_that_goc_vi }}
      </p>
    </header>

    <div v-if="imagery" class="t4n-imagery" role="note" aria-label="Hình ảnh dễ liên tưởng">
      <div class="t4n-imagery-head">Hình ảnh dễ liên tưởng</div>
      <div class="t4n-imagery-grid">
        <p class="t4n-img-item"><strong>Thiên nhiên:</strong> {{ imagery.thien_nhien_vi }}</p>
        <p class="t4n-img-item"><strong>Đời sống hiện đại:</strong> {{ imagery.doi_song_2027_vi }}</p>
      </div>
      <p v-if="imagery.cach_cam_lai_vi" class="t4n-img-drive">
        <strong>Cách cầm lái:</strong> {{ imagery.cach_cam_lai_vi }}
      </p>
    </div>

    <div class="t4n-score-row" v-if="ruler.diem_tong_trong_so !== null && ruler.diem_tong_trong_so !== undefined">
      <span class="t4n-score-label">Mức sáng tổng hợp (theo trọng số)</span>
      <strong class="t4n-score-val">{{ ruler.diem_tong_trong_so }}/100</strong>
    </div>

    <ol class="t4n-list">
      <li
        v-for="step in steps"
        :key="step.ma_nac"
        class="t4n-item"
        :class="{ 'is-focus': ruler.nac_can_cham_nhat === step.ma_nac && step.diem_soi > 0 }"
      >
        <div class="t4n-row-top">
          <span class="t4n-step-name">
            {{ step.ten_doi_thuong }}
            <small class="t4n-weight">({{ step.trong_so_pct }}%)</small>
          </span>
          <span class="t4n-level" :class="barTone(step.diem_soi)">
            {{ step.nhan_muc_vi }}
          </span>
        </div>
        <div class="t4n-track" aria-hidden="true">
          <span
            class="t4n-fill"
            :class="barTone(step.diem_soi)"
            :style="{ width: `${step.diem_soi > 0 ? Math.round((step.diem_soi / 3) * 100) : 0}%` }"
          />
        </div>
        <p class="t4n-obs">{{ step.dau_hieu_vi }}</p>
        <p class="t4n-action">{{ step.chuyen_hoa_vi }}</p>
      </li>
    </ol>

    <p v-if="ruler.nguyen_tac_trong_so_vi" class="t4n-foot">
      {{ ruler.nguyen_tac_trong_so_vi }}
    </p>
  </section>
</template>

<style scoped>
.t4n-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.24));
  border-radius: 12px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.t4n-card.is-clear {
  border-top: 3px solid var(--read-jade-soft, #9ecbb3);
}
.t4n-card.is-rest {
  border-top: 3px solid var(--read-rule, #d9a944);
}
.t4n-card.is-neutral {
  border-top: 3px solid var(--read-border, rgba(232, 190, 90, 0.35));
}
.t4n-head {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.t4n-title-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.t4n-title {
  margin: 0;
  font-size: calc(0.98rem * var(--reading-scale, 1));
  color: var(--read-heading, #fffaf0);
  font-family: var(--font-display, Georgia, serif);
}
.t4n-badge {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.35));
  color: var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
}
.t4n-conclusion {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
}
.t4n-bottleneck {
  margin: 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-dim, #bfa98b);
}
.t4n-score-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
  border-top: 1px dashed var(--read-border, rgba(232, 190, 90, 0.2));
  padding-top: 6px;
}
.t4n-score-val {
  color: var(--read-han, #e8be5a);
}
.t4n-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 8px;
}
.t4n-item {
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.18));
  border-radius: 9px;
  padding: 8px 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.t4n-item.is-focus {
  border-color: var(--read-rule, #d9a944);
}
.t4n-row-top {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 6px;
}
.t4n-step-name {
  font-size: calc(0.88rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-heading, #fffaf0);
}
.t4n-weight {
  font-weight: 400;
  color: var(--read-text-dim, #bfa98b);
}
.t4n-level {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
}
.t4n-level.tone-bright {
  color: var(--read-jade-soft, #7fa892);
}
.t4n-level.tone-steady {
  color: var(--read-han, #b98520);
}
.t4n-level.tone-dim {
  color: var(--read-vermilion-text, #f27e68);
}
.t4n-level.tone-empty {
  color: var(--read-text-dim, #bfa98b);
}
.t4n-imagery {
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.24));
  border-left: 3px solid var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.t4n-imagery-head {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-han, #e8be5a);
}
.t4n-imagery-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 6px;
}
.t4n-img-item,
.t4n-img-drive {
  margin: 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text-soft, #e0d2bc);
}
.t4n-img-drive {
  color: var(--read-text, #f0e6d5);
}
.t4n-track {
  height: 6px;
  border-radius: 999px;
  background: rgba(160, 130, 80, 0.18);
  overflow: hidden;
}
.t4n-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
}
.t4n-fill.tone-bright {
  background: var(--read-jade-soft, #4b8a6b);
}
.t4n-fill.tone-steady {
  background: var(--read-rule, #c7952d);
}
.t4n-fill.tone-dim {
  background: var(--read-vermilion-text, #c4523c);
}
.t4n-fill.tone-empty {
  background: transparent;
}
.t4n-obs {
  margin: 2px 0 0;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-soft, #e0d2bc);
}
.t4n-action {
  margin: 0;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
.t4n-foot {
  margin: 0;
  padding-top: 6px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.18));
  font-size: calc(0.8rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
</style>
