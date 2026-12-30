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
    color: "#c94633",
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
    color: "#2f6f68",
    muted: props.sleepDeprived,
  },
  {
    key: "khi",
    label: "2. Khí sắc & Thanh âm",
    status: props.lowLight
      ? "Tạm gác do ánh sáng"
      : "Biến thiên theo mùa",
    width: props.lowLight ? 92 : 148,
    color: "#b08942",
    muted: props.lowLight,
  },
  {
    key: "hinh",
    label: "1. Hình tĩnh (tham chiếu)",
    status: props.selfieBlocked
      ? "Tạm khóa do góc gần"
      : "Xếp sau Tâm–Thần–Khí",
    width: props.selfieBlocked ? 48 : 88,
    color: "#8c8375",
    muted: props.selfieBlocked,
  },
]);
</script>

<template>
  <figure class="fl-wrap">
    <svg
      class="fl-svg"
      viewBox="0 0 606 156"
      role="img"
      aria-label="Sơ đồ tỷ trọng ưu tiên 4 tầng Hình nhỏ hơn Khí nhỏ hơn Thần nhỏ hơn Tâm"
    >
      <g v-for="(r, idx) in rows" :key="r.key" :transform="`translate(0, ${10 + idx * 36})`">
        <text x="6" y="18" class="fl-label">{{ r.label }}</text>
        <rect x="188" y="6" width="244" height="16" rx="8" class="fl-track" />
        <rect
          x="188"
          y="6"
          :width="r.width"
          height="16"
          rx="8"
          :fill="r.color"
          :opacity="r.muted ? 0.36 : 0.88"
        />
        <text x="440" y="18" class="fl-status" :class="{ 'is-muted': r.muted }">
          {{ r.status }}
        </text>
      </g>
    </svg>
    <figcaption class="fl-caption">
      Tỷ trọng ưu tiên tham chiếu theo cổ học (<strong>Hình &lt; Khí &lt; Thần &lt; Tâm</strong>) — không phải điểm chấm đẹp xấu hay vận mệnh cố định.
    </figcaption>
  </figure>
</template>

<style scoped>
.fl-wrap {
  margin: 12px 0;
  padding: 12px 14px;
  border: 1px solid var(--read-border, rgba(176, 137, 66, 0.35));
  border-radius: 12px;
  background: var(--read-surface, #fbf6ec);
}
.fl-svg {
  width: 100%;
  max-width: 600px;
  height: auto;
  display: block;
}
.fl-label {
  fill: var(--read-text, #1f1b16);
  font-size: 12px;
  font-weight: 700;
}
.fl-track {
  fill: var(--read-border, rgba(176, 137, 66, 0.2));
  opacity: 0.35;
}
.fl-status {
  fill: var(--read-text, #1f1b16);
  font-size: 11px;
  font-weight: 600;
}
.fl-status.is-muted {
  fill: var(--read-text-dim, #5b4d3c);
}
.fl-caption {
  margin-top: 6px;
  font-size: 0.82rem;
  color: var(--read-text-dim, #5b4d3c);
  line-height: 1.4;
}
</style>
