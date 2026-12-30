<script setup>
import { computed, ref } from "vue";

const props = defineProps({
  fingers: {
    type: Object,
    default: () => ({}),
  },
});

// Số liệu gốc nguyên văn từ Sir Francis Galton, "Finger Prints" (1892),
// Chương VIII, Table I (N = 5.000 ngón tay / 500 người, Project Gutenberg #36979).
const GALTON_TABLE_I = {
  right: [
    { key: "R1", label: "Ngón Cái", arch: 3, loop: 53, whorl: 44 },
    { key: "R2", label: "Ngón Trỏ", arch: 17, loop: 53, whorl: 30 },
    { key: "R3", label: "Ngón Giữa", arch: 7, loop: 78, whorl: 15 },
    { key: "R4", label: "Ngón Áp út", arch: 2, loop: 53, whorl: 45 },
    { key: "R5", label: "Ngón Út", arch: 1, loop: 86, whorl: 13 },
  ],
  left: [
    { key: "L1", label: "Ngón Cái", arch: 5, loop: 65, whorl: 30 },
    { key: "L2", label: "Ngón Trỏ", arch: 17, loop: 55, whorl: 28 },
    { key: "L3", label: "Ngón Giữa", arch: 8, loop: 76, whorl: 16 },
    { key: "L4", label: "Ngón Áp út", arch: 3, loop: 66, whorl: 31 },
    { key: "L5", label: "Ngón Út", arch: 2, loop: 90, whorl: 8 },
  ],
};

const PATTERN_META = {
  arch: { name: "Núi", color: "var(--read-han, #e8be5a)" },
  loop: { name: "Móc", color: "var(--read-jade, #6fa388)" },
  whorl: { name: "Xoáy", color: "var(--read-vermilion, #b8321f)" },
};

const activeHand = ref("right");

const rows = computed(() =>
  GALTON_TABLE_I[activeHand.value].map((d) => {
    const picked = props.fingers?.[d.key];
    const validPick = picked && PATTERN_META[picked] ? picked : null;
    return {
      ...d,
      picked: validPick,
      pickedLabel: validPick ? PATTERN_META[validPick].name : "",
      pickedPct: validPick ? d[validPick] : null,
    };
  }),
);
</script>

<template>
  <section class="gf-wrap" role="region" aria-label="Phân bố chuẩn từng ngón tay theo Galton 1892 (5.000 ngón)">
    <div class="gf-top">
      <div class="gf-tabs" role="tablist" aria-label="Chọn bàn tay đối chiếu">
        <button
          type="button"
          role="tab"
          :aria-selected="activeHand === 'right'"
          :class="['gf-tab', { 'is-active': activeHand === 'right' }]"
          @click="activeHand = 'right'"
        >
          Tay Phải
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeHand === 'left'"
          :class="['gf-tab', { 'is-active': activeHand === 'left' }]"
          @click="activeHand = 'left'"
        >
          Tay Trái
        </button>
      </div>
      <div class="gf-legend" aria-hidden="true">
        <span><i class="gf-dot" style="background: var(--read-han, #e8be5a)" />Núi</span>
        <span><i class="gf-dot" style="background: var(--read-jade, #6fa388)" />Móc</span>
        <span><i class="gf-dot" style="background: var(--read-vermilion, #b8321f)" />Xoáy</span>
      </div>
    </div>

    <ul class="gf-list">
      <li v-for="r in rows" :key="r.key" class="gf-row">
        <div class="gf-row-head">
          <span class="gf-finger">{{ r.label }}</span>
          <span v-if="r.picked" class="gf-pick">Bạn chọn: {{ r.pickedLabel }} · {{ r.pickedPct }}%</span>
          <span v-else class="gf-nums">{{ r.arch }}% / {{ r.loop }}% / {{ r.whorl }}%</span>
        </div>
        <svg class="gf-bar-svg" viewBox="0 0 100 10" preserveAspectRatio="none" aria-hidden="true">
          <rect x="0" y="0" :width="r.arch" height="10" fill="var(--read-han, #e8be5a)" :opacity="r.picked && r.picked !== 'arch' ? 0.35 : 0.92" />
          <rect :x="r.arch" y="0" :width="r.loop" height="10" fill="var(--read-jade, #6fa388)" :opacity="r.picked && r.picked !== 'loop' ? 0.35 : 0.92" />
          <rect :x="r.arch + r.loop" y="0" :width="r.whorl" height="10" fill="var(--read-vermilion, #b8321f)" :opacity="r.picked && r.picked !== 'whorl' ? 0.35 : 0.92" />
        </svg>
      </li>
    </ul>

    <p class="gf-note">
      Nguồn: <strong>Galton (1892), Chương VIII — Bảng I</strong> (500 người · 5.000 ngón; toàn mẫu: Núi 6,5% · Móc 67,5% · Xoáy 26,0%).
      Tỷ lệ đổi mạnh theo từng ngón (ngón trỏ có Núi 17%, ngón út có Móc 86–90%), nên không lấy một mẫu vân lẻ để gán tính cách hay số phận.
    </p>
  </section>
</template>

<style scoped>
.gf-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.gf-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}
.gf-tabs { display: flex; gap: 6px; flex-wrap: wrap; }
.gf-tab {
  padding: 5px 9px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}
.gf-tab.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.gf-legend {
  display: flex;
  gap: 10px;
  font-size: 0.76rem;
  color: var(--read-text-dim, #bfa98b);
}
.gf-legend span { display: inline-flex; align-items: center; gap: 4px; }
.gf-dot { width: 8px; height: 8px; border-radius: 99px; display: inline-block; }
.gf-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.gf-row { display: flex; flex-direction: column; gap: 3px; }
.gf-row-head {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.gf-finger { font-size: 0.82rem; font-weight: 700; color: var(--read-text, #f0e6d5); }
.gf-pick { font-size: 0.76rem; font-weight: 600; color: var(--read-han, #e8be5a); }
.gf-nums { font-size: 0.75rem; color: var(--read-text-dim, #bfa98b); font-variant-numeric: tabular-nums; }
.gf-bar-svg { width: 100%; height: 10px; display: block; border-radius: 99px; overflow: hidden; }
.gf-note { margin: 0; font-size: 0.76rem; line-height: 1.45; color: var(--read-text-dim, #bfa98b); }
</style>
