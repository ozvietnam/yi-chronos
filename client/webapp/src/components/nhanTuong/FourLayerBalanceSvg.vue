<script setup>
import { computed } from "vue";

const props = defineProps({
  selfieBlocked: { type: Boolean, default: false },
  lowLight: { type: Boolean, default: false },
  sleepDeprived: { type: Boolean, default: false },
  calmSteady: { type: Boolean, default: false },
});

const rows = computed(() => [
  {
    key: "tam",
    label: "4. Tâm & Nếp sống",
    status: "Đòn bẩy cao nhất",
    width: 240,
    color: "var(--read-vermilion-text, #f27e68)",
    muted: false,
  },
  {
    key: "than",
    label: "3. Thần thái",
    status: props.sleepDeprived
      ? "Cần hồi phục giấc ngủ"
      : props.calmSteady
        ? "Định tĩnh rõ rệt"
        : "Trọng tâm quan sát",
    width: props.sleepDeprived ? 148 : 204,
    color: "var(--read-jade, #6fa388)",
    muted: props.sleepDeprived,
  },
  {
    key: "khi",
    label: "2. Khí sắc & Thanh âm",
    status: props.lowLight
      ? "Tạm gác do ánh sáng"
      : "Biến thiên theo mùa",
    width: props.lowLight ? 92 : 148,
    color: "var(--read-han, #e8be5a)",
    muted: props.lowLight,
  },
  {
    key: "hinh",
    label: "1. Hình tĩnh (tham chiếu)",
    status: props.selfieBlocked
      ? "Tạm khóa do góc gần"
      : "Xếp sau Tâm–Thần–Khí",
    width: props.selfieBlocked ? 48 : 88,
    color: "var(--read-text-dim, #bfa98b)",
    muted: props.selfieBlocked,
  },
]);
</script>

<template>
  <figure
    class="fl-wrap"
    role="region"
    aria-label="Sơ đồ tỷ trọng ưu tiên 4 tầng Hình nhỏ hơn Khí nhỏ hơn Thần nhỏ hơn Tâm"
  >
    <ul class="fl-list">
      <li v-for="r in rows" :key="r.key" class="fl-row">
        <div class="fl-head">
          <span class="fl-label">{{ r.label }}</span>
          <span class="fl-status" :class="{ 'is-muted': r.muted }">{{ r.status }}</span>
        </div>
        <svg class="fl-bar-svg" viewBox="0 0 244 12" preserveAspectRatio="none" aria-hidden="true">
          <rect x="0" y="0" width="244" height="12" class="fl-track" />
          <rect
            x="0"
            y="0"
            :width="r.width"
            height="12"
            :fill="r.color"
            :opacity="r.muted ? 0.36 : 1"
          />
        </svg>
      </li>
    </ul>
    <figcaption class="fl-caption">
      Tỷ trọng ưu tiên tham chiếu theo cổ học (<strong>Hình &lt; Khí &lt; Thần &lt; Tâm</strong>) — không phải điểm chấm đẹp xấu hay vận mệnh cố định.
    </figcaption>
  </figure>
</template>

<style scoped>
.fl-wrap {
  margin: 12px 0;
  padding: 12px 14px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  background: var(--read-surface, #1c1611);
}
.fl-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.fl-row {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.fl-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 2px 8px;
}
.fl-label {
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 700;
  line-height: 1.3;
}
.fl-status {
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.3;
}
.fl-status.is-muted {
  color: var(--read-text-dim, #bfa98b);
}
.fl-bar-svg {
  width: 100%;
  height: 10px;
  display: block;
  border-radius: 99px;
  overflow: hidden;
}
.fl-track {
  fill: var(--read-border, rgba(232, 190, 90, 0.21));
  opacity: 0.45;
}
.fl-caption {
  margin-top: 10px;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
  line-height: 1.4;
}
</style>
