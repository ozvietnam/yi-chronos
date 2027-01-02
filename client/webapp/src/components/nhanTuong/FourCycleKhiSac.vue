<script setup>
import { computed, ref } from "vue";

// Trích nguyên văn từ Băng Giám · Chương 7 (Khí Sắc) — nguồn tư liệu công cộng (zh.wikisource.org rev=2604930).
// Dùng như khung nhắc người đọc loại trừ thời điểm, ánh sáng và giấc ngủ trước khi tự quan sát sắc diện.
const CYCLES = [
  {
    id: "day",
    label: "Nhịp ngày",
    titleZh: "一日之氣色",
    quoteZh: "有一日之氣色，早透、晝滿、晚停、暮靜是也。",
    phases: [
      { name: "Sáng", note: "Tỏ rõ (早透)" },
      { name: "Trưa", note: "Sung mãn (晝滿)" },
      { name: "Chiều", note: "Lắng chậm (晚停)" },
      { name: "Tối", note: "Tĩnh tại (暮靜)" },
    ],
    practiceVi: "Trước khi nhận xét sắc mặt qua ảnh, kiểm lại giờ chụp và giấc ngủ đêm qua — mệt mỏi buổi tối không phải nét tướng cố định.",
  },
  {
    id: "month",
    label: "Nhịp tháng",
    titleZh: "一月之氣色",
    quoteZh: "有一月之氣色，朔後森發，望後隱躍是也。",
    phases: [
      { name: "Đầu tháng", note: "Khởi sắc (朔後)" },
      { name: "Cận rằm", note: "Lộ rõ (森發)" },
      { name: "Sau rằm", note: "Thu dịu (望後)" },
      { name: "Cuối tháng", note: "Lắng ẩn (隱躍)" },
    ],
    practiceVi: "Ẩn dụ theo tuần trăng nhắc ta nhìn cả chu kỳ sinh hoạt 30 ngày thay vì đánh giá vội trong một ngày nhiều áp lực.",
  },
  {
    id: "year",
    label: "Nhịp năm",
    titleZh: "一年之氣色",
    quoteZh: "有一年之氣色，春青、夏紅、秋黃、冬白是也。",
    phases: [
      { name: "Xuân", note: "Thanh dịu (春青)" },
      { name: "Hạ", note: "Ấm hồng (夏紅)" },
      { name: "Thu", note: "Dịu vàng (秋黃)" },
      { name: "Đông", note: "Sáng trầm (冬白)" },
    ],
    practiceVi: "Sắc da và tinh thần biến thiên theo mùa và thời tiết — đối chiếu cùng la bàn 24 tiết khí để điều tiết nghỉ ngơi.",
  },
  {
    id: "life",
    label: "Nhịp đời",
    titleZh: "終身之氣色",
    quoteZh: "有終身之氣色，少淡、長明、壯艷、老素是也。",
    phases: [
      { name: "Thiếu thời", note: "Thanh nhạt (少淡)" },
      { name: "Trưởng thành", note: "Sáng rõ (長明)" },
      { name: "Trung niên", note: "Đậm sức (壯艷)" },
      { name: "Tuổi già", note: "Điềm đạm (老素)" },
    ],
    practiceVi: "Mỗi chặng tuổi mang vẻ điềm tĩnh riêng; tuyệt đối không dùng tiêu chuẩn ngoại hình một lứa tuổi để đánh giá người khác.",
  },
];

const activeId = ref("day");
const activePhaseIdx = ref(0);
const activeCycle = computed(() => CYCLES.find((c) => c.id === activeId.value) || CYCLES[0]);
const activePhase = computed(() => activeCycle.value.phases[activePhaseIdx.value] || activeCycle.value.phases[0]);

function selectCycle(id) {
  activeId.value = id;
  activePhaseIdx.value = 0;
}

// 4 cung tròn đồng tâm (khe góc ~20,5° giữa 2 tâm đầu cung → hở sáng ~8px cả với đầu tròn) bắt đầu từ đỉnh 12h.
const QUAD_ARCS = [
  { idx: 0, d: "M 62.0 9.7 A 45 45 0 0 1 98.3 46.0", lx: 78.7, ly: 29.3 },
  { idx: 1, d: "M 98.3 62.0 A 45 45 0 0 1 62.0 98.3", lx: 78.7, ly: 78.7 },
  { idx: 2, d: "M 46.0 98.3 A 45 45 0 0 1 9.7 62.0", lx: 29.3, ly: 78.7 },
  { idx: 3, d: "M 9.7 46.0 A 45 45 0 0 1 46.0 9.7", lx: 29.3, ly: 29.3 },
];
</script>

<template>
  <section class="fc-wrap" role="region" aria-label="Bốn chu kỳ động của Khí Sắc theo Băng Giám chương 7">
    <div class="fc-head">
      <strong class="fc-title">Bốn chu kỳ động của Khí Sắc (<a href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf" target="_blank" rel="noopener noreferrer" class="fc-src-link">Băng Giám ch.7</a>)</strong>
      <span class="fc-zh">{{ activeCycle.titleZh }}</span>
    </div>

    <div class="fc-tabs" role="tablist" aria-label="Chọn chu kỳ quan sát Khí Sắc">
      <button
        v-for="c in CYCLES"
        :key="c.id"
        type="button"
        role="tab"
        :aria-selected="activeId === c.id"
        :class="['fc-tab', { 'is-active': activeId === c.id }]"
        @click="selectCycle(c.id)"
      >
        {{ c.label }}
      </button>
    </div>

    <blockquote class="fc-quote">{{ activeCycle.quoteZh }}</blockquote>

    <div class="fc-body-grid">
      <div class="fc-dial-wrap">
        <svg class="fc-dial-svg" viewBox="0 0 108 108" width="108" height="108" aria-hidden="true">
          <circle class="fc-dial-inner" cx="54" cy="54" r="29" stroke-width="1.2" />
          <path
            v-for="arc in QUAD_ARCS"
            :key="arc.idx"
            :d="arc.d"
            fill="none"
            stroke-width="8"
            stroke-linecap="round"
            :class="['fc-dial-arc', { 'is-active': activePhaseIdx === arc.idx }]"
            @click="activePhaseIdx = arc.idx"
          />
          <text
            v-for="arc in QUAD_ARCS"
            :key="`n-${arc.idx}`"
            :x="arc.lx"
            :y="arc.ly"
            text-anchor="middle"
            dominant-baseline="central"
            :class="['fc-dial-num', { 'is-active': activePhaseIdx === arc.idx }]"
          >
            {{ arc.idx + 1 }}
          </text>
        </svg>
        <div class="fc-dial-center" aria-hidden="true">
          <strong class="fc-dial-step">{{ activePhaseIdx + 1 }}/4</strong>
          <span class="fc-dial-name">{{ activePhase.name }}</span>
        </div>
      </div>

      <div class="fc-phases">
        <button
          v-for="(p, idx) in activeCycle.phases"
          :key="p.name"
          type="button"
          :aria-pressed="activePhaseIdx === idx"
          :class="['fc-phase', { 'is-active': activePhaseIdx === idx }]"
          @click="activePhaseIdx = idx"
        >
          <span class="fc-phase-idx">{{ idx + 1 }}</span>
          <div class="fc-phase-body">
            <strong>{{ p.name }}</strong>
            <span>{{ p.note }}</span>
          </div>
        </button>
      </div>
    </div>

    <p class="fc-practice" aria-live="polite">{{ activeCycle.practiceVi }}</p>
  </section>
</template>

<style scoped>
.fc-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.fc-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px;
}
.fc-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.fc-zh {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.fc-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.fc-tab {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.76rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.fc-tab:focus-visible,
.fc-phase:focus-visible,
.fc-dial-arc:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.fc-tab.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.fc-quote {
  margin: 0;
  padding: 6px 10px;
  border-left: 3px solid var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  border-radius: 4px;
  font-size: calc(0.8rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-heading, #f3e6c8);
}
.fc-body-grid {
  display: grid;
  grid-template-columns: 112px minmax(0, 1fr);
  gap: 10px;
  align-items: center;
}
.fc-dial-wrap {
  position: relative;
  width: 108px;
  height: 108px;
  margin: 0 auto;
}
.fc-dial-svg {
  width: 108px;
  height: 108px;
  display: block;
}
.fc-dial-inner {
  fill: var(--read-surface, #1c1611);
  stroke: var(--read-border, rgba(232, 190, 90, 0.21));
}
.fc-dial-arc {
  stroke: var(--read-border, rgba(232, 190, 90, 0.28));
  cursor: pointer;
  transition: stroke 220ms ease;
}
.fc-dial-arc.is-active {
  stroke: var(--read-han, #e8be5a);
}
.fc-dial-num {
  font-size: 9px;
  font-weight: 700;
  fill: var(--read-text-dim, #bfa98b);
  pointer-events: none;
}
.fc-dial-num.is-active {
  fill: var(--read-han, #e8be5a);
}
.fc-dial-center {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  padding: 0 28px;
  pointer-events: none;
}
.fc-dial-step {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-heading, #f3e6c8);
  font-variant-numeric: tabular-nums;
}
.fc-dial-name {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.2;
  color: var(--read-text-dim, #bfa98b);
}
.fc-phases {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 6px;
}
@media (max-width: 640px) {
  .fc-body-grid {
    grid-template-columns: 1fr;
  }
}
@media (prefers-reduced-motion: reduce) {
  .fc-dial-arc {
    transition: none;
  }
}
.fc-phase {
  display: flex;
  align-items: flex-start;
  gap: 6px;
  min-height: 44px;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  text-align: left;
  cursor: pointer;
}
.fc-phase.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.fc-phase-idx {
  width: 17px;
  height: 17px;
  border-radius: 999px;
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-han, #e8be5a);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}
.fc-phase-body {
  display: flex;
  flex-direction: column;
  gap: 1px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.fc-phase-body strong {
  color: var(--read-text, #f0e6d5);
}
.fc-practice {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}
.fc-src-link {
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
</style>
