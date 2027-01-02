<script setup>
import { computed, ref } from "vue";

// Mô phỏng quang học lỗ kim hiệu chuẩn 1 điểm theo Ward et al. (2018), JAMA Facial Plastic Surgery:
// độ lệch mặt phẳng đầu mũi delta = 8,122 cm so với mặt phẳng gò má giúp khớp mức phóng đại mũi +29,7%
// ở cự ly 30 cm so với chuẩn chân dung 150 cm. Thuần tính toán cục bộ, không lưu trữ hay gửi mạng.
const NOSE_OFFSET_CM = 8.122;
const REF_DIST_CM = 150;
const REF_RATIO = REF_DIST_CM / (REF_DIST_CM - NOSE_OFFSET_CM);

const PRESETS = [
  { cm: 30, label: "30 cm (cầm tay)" },
  { cm: 50, label: "50 cm (ngưỡng)" },
  { cm: 100, label: "1,0 m" },
  { cm: 150, label: "1,5 m (chuẩn)" },
];

const distanceCm = ref(30);

const inflationPct = computed(() => {
  const d = Math.max(25, Math.min(200, Number(distanceCm.value) || REF_DIST_CM));
  const ratio = d / (d - NOSE_OFFSET_CM);
  return ((ratio / REF_RATIO) - 1) * 100;
});

const isDistorted = computed(() => distanceCm.value <= 50);

const inflationLabel = computed(() => {
  const v = inflationPct.value;
  if (Math.abs(v) < 0.15) return "0,0% (chuẩn)";
  return `${v >= 0 ? "+" : ""}${v.toFixed(1).replace(".", ",")}%`;
});

// Quy đổi bề rộng mũi hiển thị trong SVG (chuẩn 1,5 m = 24 px; kẹp an toàn để không tràn khung)
const noseHalfWidth = computed(() => {
  const scale = 1 + inflationPct.value / 100;
  return Math.max(9.5, Math.min(18.5, 12 * scale));
});

const barWidthPct = computed(() => {
  const clamped = Math.max(0, Math.min(40, inflationPct.value + 5));
  return (clamped / 40) * 100;
});

const verdictVi = computed(() => {
  if (distanceCm.value <= 35) {
    return "Cầm sát như tự chụp khiến sống mũi và vùng giữa mặt trông phồng rõ (~+30%); hệ thống tạm khóa đo tỷ lệ mặt tĩnh.";
  }
  if (distanceCm.value <= 50) {
    return "Vẫn nằm trong vùng méo góc gần; nên lùi máy hoặc nhờ người chụp ở khoảng cách 1,5 m.";
  }
  if (distanceCm.value < 120) {
    return "Độ méo đã giảm đáng kể, phù hợp xem tổng thể bố cục khuôn mặt hơn là so từng đường nhỏ.";
  }
  return "Cự ly cân đối cho ảnh chân dung — phối cảnh ít bị biến dạng nhất.";
});

// Tọa độ điểm cho đường cong phối cảnh 30 → 200 cm trong viewBox 240 × 90
const curvePoints = computed(() => {
  const pts = [];
  for (let d = 30; d <= 200; d += 10) {
    const r = d / (d - NOSE_OFFSET_CM);
    const pct = ((r / REF_RATIO) - 1) * 100;
    const x = 18 + ((d - 30) / 170) * 204;
    const y = 72 - ((pct + 4) / 36) * 56;
    pts.push(`${x.toFixed(1)},${y.toFixed(1)}`);
  }
  return pts.join(" ");
});

const activePoint = computed(() => {
  const d = Math.max(30, Math.min(200, Number(distanceCm.value) || 30));
  const x = 18 + ((d - 30) / 170) * 204;
  const y = 72 - ((inflationPct.value + 4) / 36) * 56;
  return { x: x.toFixed(1), y: y.toFixed(1) };
});
</script>

<template>
  <section class="sdl-card" role="region" aria-label="Mô phỏng méo góc chụp theo cự ly máy ảnh">
    <div class="sdl-head">
      <h4 class="sdl-title">Vì sao ảnh chụp gần làm lệch tỷ lệ mũi?</h4>
      <span class="sdl-badge" :class="{ 'is-warn': isDistorted }">
        {{ isDistorted ? "Đang méo phối cảnh" : "Cự ly an toàn" }}
      </span>
    </div>

    <div class="sdl-presets" role="group" aria-label="Chọn nhanh cự ly máy ảnh">
      <button
        v-for="p in PRESETS"
        :key="p.cm"
        type="button"
        class="sdl-chip"
        :class="{ 'is-active': distanceCm === p.cm }"
        :aria-pressed="distanceCm === p.cm"
        @click="distanceCm = p.cm"
      >
        {{ p.label }}
      </button>
    </div>

    <label class="sdl-slider-row">
      <span class="sdl-slider-label">
        Cự ly máy ảnh: <strong>{{ distanceCm }} cm</strong>
      </span>
      <input
        v-model.number="distanceCm"
        type="range"
        min="30"
        max="200"
        step="5"
        aria-label="Thanh trượt cự ly máy ảnh từ 30 đến 200 cm"
      />
    </label>

    <div class="sdl-visuals">
      <figure class="sdl-fig">
        <svg viewBox="0 0 136 128" width="136" height="128" role="img" aria-label="Hình minh họa độ nở vùng mũi theo cự ly">
          <!-- Khuôn mặt chuẩn -->
          <ellipse cx="68" cy="64" rx="40" ry="50" class="sdl-face-outline" />
          <!-- Hai mắt -->
          <ellipse cx="50" cy="52" rx="7" ry="4" class="sdl-eye" />
          <ellipse cx="86" cy="52" rx="7" ry="4" class="sdl-eye" />
          <circle cx="50" cy="52" r="2" class="sdl-pupil" />
          <circle cx="86" cy="52" r="2" class="sdl-pupil" />
          <!-- Sống mũi co giãn theo phối cảnh -->
          <path
            :d="`M 68 44 L ${(68 - noseHalfWidth).toFixed(1)} 78 Q 68 85 ${(68 + noseHalfWidth).toFixed(1)} 78 Z`"
            class="sdl-nose"
            :class="{ 'is-warn': isDistorted }"
          />
          <!-- Đường nét đứt chuẩn 1,5 m -->
          <line x1="56" y1="86" x2="80" y2="86" class="sdl-ref-line" />
          <!-- Miệng -->
          <path d="M 54 95 Q 68 100 82 95" class="sdl-mouth" />
          <text x="68" y="122" text-anchor="middle" class="sdl-svg-cap">
            Mũi: {{ inflationLabel }}
          </text>
        </svg>
      </figure>

      <div class="sdl-metrics">
        <div class="sdl-kpi-row">
          <span class="sdl-kpi-label">Độ lệch rộng vùng mũi (so với 1,5 m)</span>
          <strong class="sdl-kpi-val" :class="{ 'is-warn': isDistorted }">{{ inflationLabel }}</strong>
        </div>
        <div class="sdl-bar-track" aria-hidden="true">
          <div
            class="sdl-bar-fill"
            :class="{ 'is-warn': isDistorted }"
            :style="{ width: `${barWidthPct}%` }"
          />
        </div>

        <svg viewBox="0 0 240 90" class="sdl-curve" role="img" aria-label="Đường cong độ lệch phối cảnh từ 30 cm đến 200 cm">
          <line x1="18" y1="72" x2="222" y2="72" class="sdl-axis" />
          <line x1="18" y1="16" x2="18" y2="72" class="sdl-axis" />
          <polyline :points="curvePoints" class="sdl-polyline" />
          <circle :cx="activePoint.x" :cy="activePoint.y" r="4.2" class="sdl-dot" :class="{ 'is-warn': isDistorted }" />
          <text x="18" y="85" class="sdl-axis-txt">30 cm</text>
          <text x="120" y="85" text-anchor="middle" class="sdl-axis-txt">115 cm</text>
          <text x="196" y="85" class="sdl-axis-txt">200 cm</text>
          <text x="22" y="13" class="sdl-axis-txt">+30%</text>
        </svg>
      </div>
    </div>

    <p class="sdl-note" aria-live="polite">{{ verdictVi }}</p>
    <p class="sdl-foot">
      Mô phỏng quang học lỗ kim hiệu chuẩn 1 điểm theo Ward và cộng sự (2018), <em>JAMA Facial Plastic Surgery</em> (chụp 30 cm so với chuẩn 1,5 m) — không thay thế phép đo quang trắc đa điểm.
    </p>
  </section>
</template>

<style scoped>
.sdl-card {
  padding: 12px 13px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.sdl-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.sdl-title {
  margin: 0;
  font-size: calc(0.88rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #f3e6c8);
}
.sdl-badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-jade, #6fa388);
  border: 1px solid var(--read-jade, #6fa388);
}
.sdl-badge.is-warn {
  color: var(--read-han, #e8be5a);
  border-color: var(--read-han, #e8be5a);
}
.sdl-presets {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.sdl-chip {
  min-height: 44px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.sdl-chip:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.sdl-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}
.sdl-slider-row {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.sdl-slider-label {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
}
.sdl-slider-row input[type="range"] {
  width: 100%;
  accent-color: var(--read-han, #e8be5a);
}
.sdl-slider-row input[type="range"]:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
  border-radius: 4px;
}
.sdl-visuals {
  display: grid;
  grid-template-columns: 140px 1fr;
  gap: 10px;
  align-items: center;
}
@media (max-width: 520px) {
  .sdl-visuals {
    grid-template-columns: 1fr;
    justify-items: center;
  }
  .sdl-metrics {
    width: 100%;
  }
}
.sdl-fig {
  margin: 0;
  display: flex;
  justify-content: center;
}
.sdl-face-outline {
  fill: var(--read-bg-soft, #16110d);
  stroke: var(--read-border, rgba(232, 190, 90, 0.35));
  stroke-width: 1.8;
}
.sdl-eye {
  fill: var(--read-surface, #1c1611);
  stroke: var(--read-text-dim, #bfa98b);
  stroke-width: 1.2;
}
.sdl-pupil {
  fill: var(--read-heading, #f3e6c8);
}
.sdl-nose {
  fill: var(--read-jade, #6fa388);
  fill-opacity: 0.25;
  stroke: var(--read-jade, #6fa388);
  stroke-width: 1.6;
  transition: d 120ms ease;
}
.sdl-nose.is-warn {
  fill: var(--read-han, #e8be5a);
  stroke: var(--read-han, #e8be5a);
}
.sdl-ref-line {
  stroke: var(--read-text-dim, #bfa98b);
  stroke-width: 1.1;
  stroke-dasharray: 2.5 2.5;
}
.sdl-mouth {
  fill: none;
  stroke: var(--read-text-soft, #e0d2bc);
  stroke-width: 1.5;
  stroke-linecap: round;
}
.sdl-svg-cap {
  font-size: 10px;
  font-weight: 600;
  fill: var(--read-heading, #f3e6c8);
}
.sdl-metrics {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.sdl-kpi-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.sdl-kpi-label {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.sdl-kpi-val {
  font-size: calc(0.96rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
  color: var(--read-jade, #6fa388);
}
.sdl-kpi-val.is-warn {
  color: var(--read-han, #e8be5a);
}
.sdl-bar-track {
  height: 7px;
  border-radius: 99px;
  background: var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}
.sdl-bar-fill {
  height: 100%;
  border-radius: 99px;
  background: var(--read-jade, #6fa388);
  transition: width 150ms ease;
}
.sdl-bar-fill.is-warn {
  background: var(--read-han, #e8be5a);
}
.sdl-curve {
  width: 100%;
  height: auto;
  display: block;
}
.sdl-axis {
  stroke: var(--read-border, rgba(232, 190, 90, 0.3));
  stroke-width: 1;
}
.sdl-polyline {
  fill: none;
  stroke: var(--read-jade, #6fa388);
  stroke-width: 2;
}
.sdl-dot {
  fill: var(--read-jade, #6fa388);
  stroke: var(--read-bg-soft, #16110d);
  stroke-width: 1.4;
}
.sdl-dot.is-warn {
  fill: var(--read-han, #e8be5a);
}
.sdl-axis-txt {
  font-size: 8.5px;
  fill: var(--read-text-dim, #bfa98b);
}
.sdl-note {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.44;
  color: var(--read-text, #f0e6d5);
}
.sdl-foot {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
</style>
