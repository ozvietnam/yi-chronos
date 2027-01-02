<script setup>
import { computed, ref } from "vue";

// Minh họa phân phối chuẩn lý thuyết gắn với báo cáo thực chứng 24 (Hönekopp & Watson, 2010):
// hai nhóm có độ lệch trung bình d trong khoảng 0,35–0,46 vẫn chồng lấp tới ~82%–86%.
// Khi tự đo bằng ảnh điện thoại (độ tin cậy xấp xỉ 46%), tín hiệu suy giảm thêm hệ số sqrt(0,46) ≈ 0,6782.
const PRESETS = [
  { id: "low", d: 0.35, label: "Lệch nhẹ (0,35)" },
  { id: "mid", d: 0.40, label: "Trung bình (0,40)" },
  { id: "high", d: 0.46, label: "Lệch rõ (0,46)" },
];

const activeD = ref(0.40);
const selfMeasured = ref(true);

function erfApprox(x) {
  const sign = x < 0 ? -1 : 1;
  const ax = Math.abs(x);
  const t = 1 / (1 + 0.3275911 * ax);
  const y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-ax * ax);
  return sign * y;
}

function normCdf(x) {
  return 0.5 * (1 + erfApprox(x / Math.SQRT2));
}

function pdf(x, mean) {
  const z = x - mean;
  return Math.exp(-0.5 * z * z) / Math.sqrt(2 * Math.PI);
}

const overlapPct = computed(() => 2 * normCdf(-activeD.value / 2) * 100);
const aucPct = computed(() => normCdf(activeD.value / Math.SQRT2) * 100);
const explainedPct = computed(() => {
  const rTrue = 0.10;
  const factor = selfMeasured.value ? Math.sqrt(0.46) : 1.0;
  const rObs = rTrue * factor;
  return rObs * rObs * 100;
});

function fmtVi(num, digits = 1) {
  return num.toFixed(digits).replace(".", ",");
}

const W = 260;
const H = 104;
const BASE_Y = 86;
const PEAK_H = 66;
const X_MIN = -3.4;
const X_MAX = 3.4;

function toSvgX(x) {
  return 10 + ((x - X_MIN) / (X_MAX - X_MIN)) * (W - 20);
}

function toSvgY(y) {
  return BASE_Y - (y / 0.41) * PEAK_H;
}

function curvePath(mean) {
  const pts = [];
  for (let i = 0; i <= 68; i += 1) {
    const x = X_MIN + (i / 68) * (X_MAX - X_MIN);
    pts.push(`${toSvgX(x).toFixed(1)},${toSvgY(pdf(x, mean)).toFixed(1)}`);
  }
  return `M ${pts.join(" L ")}`;
}

const overlapFillPath = computed(() => {
  const m1 = -activeD.value / 2;
  const m2 = activeD.value / 2;
  const pts = [];
  for (let i = 0; i <= 68; i += 1) {
    const x = X_MIN + (i / 68) * (X_MAX - X_MIN);
    const yMin = Math.min(pdf(x, m1), pdf(x, m2));
    pts.push(`${toSvgX(x).toFixed(1)},${toSvgY(yMin).toFixed(1)}`);
  }
  return `M ${toSvgX(X_MIN).toFixed(1)},${BASE_Y} L ${pts.join(" L ")} L ${toSvgX(X_MAX).toFixed(1)},${BASE_Y} Z`;
});

const curveA = computed(() => curvePath(-activeD.value / 2));
const curveB = computed(() => curvePath(activeD.value / 2));

const verdictVi = computed(() => {
  const ovl = fmtVi(overlapPct.value, 1);
  if (selfMeasured.value) {
    return `Hai nhóm vẫn trùng nhau khoảng ${ovl}%. Khi tự đo bằng ảnh điện thoại, sai số làm liên hệ giả định yếu còn giải thích khoảng ${fmtVi(explainedPct.value, 2)}% — không đủ để suy tính cách.`;
  }
  return `Ngay cả khi đo chuẩn trong phòng thí nghiệm, hai nhóm vẫn trùng nhau khoảng ${ovl}% — không thể lấy tỷ lệ hai ngón tay để dán nhãn từng người.`;
});
</script>

<template>
  <section class="fre-card" role="region" aria-label="Minh họa độ chồng lấp tỷ lệ ngón trỏ và ngón áp út">
    <div class="fre-head">
      <h4 class="fre-title">Vì sao tỷ lệ ngón trỏ – áp út không đoán được tính cách?</h4>
      <span class="fre-badge">Chồng lấp {{ fmtVi(overlapPct, 1) }}%</span>
    </div>

    <div class="fre-controls">
      <div class="fre-chips" role="group" aria-label="Mức chênh lệch trung bình giữa hai nhóm">
        <button
          v-for="p in PRESETS"
          :key="p.id"
          type="button"
          class="fre-chip"
          :class="{ 'is-active': activeD === p.d }"
          :aria-pressed="activeD === p.d"
          @click="activeD = p.d"
        >
          {{ p.label }}
        </button>
      </div>

      <label class="fre-toggle">
        <input v-model="selfMeasured" type="checkbox" />
        <span>Đang tự đo bằng ảnh điện thoại (độ tin cậy ~46%)</span>
      </label>
    </div>

    <svg
      :viewBox="`0 0 ${W} ${H}`"
      class="fre-svg"
      role="img"
      :aria-label="`Hai đường cong phân phối trùng nhau khoảng ${fmtVi(overlapPct, 1)}%`"
    >
      <line x1="10" :y1="BASE_Y" :x2="W - 10" :y2="BASE_Y" class="fre-axis" />
      <path :d="overlapFillPath" class="fre-overlap" />
      <path :d="curveA" class="fre-curve fre-curve-a" />
      <path :d="curveB" class="fre-curve fre-curve-b" />
      <text x="12" :y="H - 4" class="fre-axis-txt">Thấp hơn</text>
      <text :x="W / 2" :y="H - 4" text-anchor="middle" class="fre-axis-txt">Vùng trùng nhau ({{ fmtVi(overlapPct, 1) }}%)</text>
      <text :x="W - 12" :y="H - 4" text-anchor="end" class="fre-axis-txt">Cao hơn</text>
    </svg>

    <div class="fre-kpis">
      <div class="fre-kpi">
        <span class="fre-kpi-lbl">Mức trùng giữa hai nhóm</span>
        <strong class="fre-kpi-val">{{ fmtVi(overlapPct, 2) }}%</strong>
      </div>
      <div class="fre-kpi">
        <span class="fre-kpi-lbl">Xác suất phân biệt cặp ngẫu nhiên</span>
        <strong class="fre-kpi-val">{{ fmtVi(aucPct, 2) }}%</strong>
      </div>
      <div class="fre-kpi">
        <span class="fre-kpi-lbl">Phần giải thích được (liên hệ yếu)</span>
        <strong class="fre-kpi-val is-accent">{{ fmtVi(explainedPct, 2) }}%</strong>
      </div>
    </div>

    <p class="fre-note" aria-live="polite">{{ verdictVi }}</p>
    <p class="fre-foot">
      Minh họa phân phối chuẩn lý thuyết dựa trên dải chênh lệch thường gặp trong nghiên cứu tổng hợp của Hönekopp và Watson (2010), <em>Am. J. Hum. Biol.</em> — thuần tính cục bộ, không lưu dữ liệu cá nhân.
    </p>
  </section>
</template>

<style scoped>
.fre-card {
  padding: 12px 13px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 9px;
}
.fre-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.fre-title {
  margin: 0;
  font-size: calc(0.87rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #f3e6c8);
}
.fre-badge {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-han, #e8be5a);
  border: 1px solid var(--read-han, #e8be5a);
  font-variant-numeric: tabular-nums;
}
.fre-controls {
  display: flex;
  flex-direction: column;
  gap: 7px;
}
.fre-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.fre-chip {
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
.fre-chip:focus-visible,
.fre-toggle input:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.fre-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}
.fre-toggle {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: calc(0.76rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
  cursor: pointer;
}
.fre-toggle input {
  accent-color: var(--read-han, #e8be5a);
}
.fre-svg {
  width: 100%;
  height: auto;
  display: block;
}
.fre-axis {
  stroke: var(--read-border, rgba(232, 190, 90, 0.3));
  stroke-width: 1;
}
.fre-overlap {
  fill: var(--read-han, #e8be5a);
  fill-opacity: 0.22;
}
.fre-curve {
  fill: none;
  stroke-width: 2;
}
.fre-curve-a {
  stroke: var(--read-han, #e8be5a);
}
.fre-curve-b {
  stroke: var(--read-jade, #6fa388);
}
.fre-axis-txt {
  font-size: 8.5px;
  fill: var(--read-text-dim, #bfa98b);
}
.fre-kpis {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 480px) {
  .fre-kpis {
    grid-template-columns: 1fr;
  }
}
.fre-kpi {
  padding: 6px 8px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.16));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.fre-kpi-lbl {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.fre-kpi-val {
  font-size: calc(0.92rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
  color: var(--read-heading, #f3e6c8);
}
.fre-kpi-val.is-accent {
  color: var(--read-jade, #6fa388);
}
.fre-note {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.44;
  color: var(--read-text, #f0e6d5);
}
.fre-foot {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
</style>
