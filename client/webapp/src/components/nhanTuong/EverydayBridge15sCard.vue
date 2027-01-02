<script setup>
import { computed } from "vue";

// Thẻ đọc nhanh 15 giây đối chiếu hôm nay với hạt giống lúc sinh (Quyết định 0052).
// Thuần trình bày trong bộ nhớ tạm: không lưu trữ, không gọi mạng, không dùng thuật ngữ máy.
const props = defineProps({
  bridge: {
    type: Object,
    required: true,
  },
});

const statusClass = computed(() => {
  const code = props.bridge?.trang_thai_lam_trong_hay_duc;
  if (code === "dang_lam_trong") return "is-clear";
  if (code === "can_nghi_hoi_suc") return "is-rest";
  if (code === "tam_nhieu_anh_sang") return "is-light";
  return "is-neutral";
});

const signs = computed(() => {
  const d = props.bridge?.hom_nay_3_dau_hieu;
  if (!d || typeof d !== "object") return [];
  return [
    { key: "khi_sac", label: "Sắc mặt", value: d.khi_sac },
    { key: "than_thai", label: "Thần thái", value: d.than_thai },
    { key: "giong_noi", label: "Giọng nói", value: d.giong_noi },
  ].filter((item) => Boolean(item.value));
});
</script>

<template>
  <section
    class="eb15-card"
    :class="statusClass"
    aria-label="Đọc nhanh 15 giây đối chiếu hôm nay với lúc sinh"
  >
    <header class="eb15-head">
      <div class="eb15-title-row">
        <h3 class="eb15-title">
          {{ bridge.tieu_de_15s || "Hôm nay bạn đang làm sáng hay mờ nét riêng lúc sinh?" }}
        </h3>
        <span v-if="bridge.nhan_trang_thai_vi" class="eb15-badge">
          {{ bridge.nhan_trang_thai_vi }}
        </span>
      </div>
      <p v-if="bridge.mot_cau_doi_chieu_15s" class="eb15-sentence">
        {{ bridge.mot_cau_doi_chieu_15s }}
      </p>
    </header>

    <p v-if="bridge.hat_giong_luc_sinh_vi" class="eb15-seed">
      <strong>Nét gốc lúc sinh:</strong> {{ bridge.hat_giong_luc_sinh_vi }}
    </p>

    <div v-if="signs.length" class="eb15-signs" role="list" aria-label="Ba dấu hiệu hôm nay">
      <div v-for="item in signs" :key="item.key" class="eb15-sign" role="listitem">
        <span class="eb15-sign-lbl">{{ item.label }}</span>
        <span class="eb15-sign-val">{{ item.value }}</span>
      </div>
    </div>

    <p v-if="bridge.mot_viec_hom_nay_vi" class="eb15-action">
      <strong>Một việc nhẹ hôm nay:</strong> {{ bridge.mot_viec_hom_nay_vi }}
    </p>
  </section>
</template>

<style scoped>
.eb15-card {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.24));
  border-left: 3px solid var(--read-han, #e8be5a);
  border-radius: 12px;
  padding: 14px 16px;
  display: grid;
  gap: 10px;
}

.eb15-card.is-clear {
  border-left-color: var(--read-jade, #6fa388);
}

.eb15-card.is-rest {
  border-left-color: var(--read-vermilion-text, #f27e68);
}

.eb15-card.is-light {
  border-left-color: var(--read-han, #e8be5a);
}

.eb15-head {
  display: grid;
  gap: 6px;
}

.eb15-title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.eb15-title {
  margin: 0;
  font-size: calc(0.98rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-text, #f0e6d5);
  line-height: 1.35;
}

.eb15-badge {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.3));
  color: var(--read-han, #e8be5a);
  background: transparent;
}

.eb15-card.is-clear .eb15-badge {
  color: var(--read-jade, #6fa388);
  border-color: var(--read-jade, #6fa388);
}

.eb15-card.is-rest .eb15-badge {
  color: var(--read-vermilion-text, #f27e68);
  border-color: var(--read-vermilion-text, #f27e68);
}

.eb15-sentence {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}

.eb15-seed {
  margin: 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-dim, #bfa98b);
}

.eb15-signs {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 8px;
}

.eb15-sign {
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.2));
  display: grid;
  gap: 2px;
}

.eb15-sign-lbl {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-dim, #bfa98b);
}

.eb15-sign-val {
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text, #f0e6d5);
}

.eb15-action {
  margin: 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
  padding-top: 6px;
  border-top: 1px dashed var(--read-border, rgba(232, 190, 90, 0.22));
}
</style>
