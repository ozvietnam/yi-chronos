<script setup>
/** Dải đại vận mười năm và bảng lưu sao của năm đang xem. */
import { HOA_COLOR } from "./hangSo.js";

const HOA_CLASS = { 'Lộc': 'hoa-loc', 'Quyền': 'hoa-quyen', 'Khoa': 'hoa-khoa', 'Kỵ': 'hoa-ky' };
const hoaClass = (h) => HOA_CLASS[h] || '';

defineProps({ laSo: { type: Object, required: true }, luuTru: { type: Object, default: null } });
</script>

<template>
  <!-- ── Đại Vận strip ────────────────────────────────────── -->
  <h4 class="section-h">Đại Vận — chu kỳ 10 năm</h4>
  <ol class="dv-list">
    <li v-for="c in laSo.dai_van.slice(0, 10)" :key="c.cycle_index" class="dv-cell"
      :class="{ 'is-current': luuTru && luuTru.dai_han_cycle.cycle_index === c.cycle_index }">
      <strong>V{{ c.cycle_index }}</strong>
      <span class="dv-branch">{{ c.branch }}</span>
      <small>{{ c.start_age }}–{{ c.end_age }}t</small>
    </li>
  </ol>

  <!-- ── Lưu Trú Sao (target year transit) ───────────────────── -->
  <template v-if="luuTru">
    <h4 class="section-h">Lưu Trú Sao — vận năm {{ luuTru.target_year }} ({{ luuTru.target_stem }} {{ luuTru.target_branch }})</h4>
    <div class="luu-tru-card">
      <div class="lt-row">
        <div class="lt-cell">
          <span class="lt-label">Tuổi tại năm</span>
          <strong>{{ luuTru.age_at_year }}</strong>
        </div>
        <div class="lt-cell">
          <span class="lt-label">Đại Vận hiện tại</span>
          <strong>V{{ luuTru.dai_han_cycle.cycle_index }} · {{ luuTru.dai_han_cycle.branch }}</strong>
          <small>vị trí {{ luuTru.dai_han_intra_cung + 1 }}/10</small>
        </div>
        <div class="lt-cell">
          <span class="lt-label">Tiểu Hạn</span>
          <strong>{{ luuTru.tieu_han_branch }}</strong>
        </div>
      </div>

      <h6 class="lt-h">Lưu Tứ Hóa — năm {{ luuTru.target_year }}</h6>
      <ul class="lt-hoa-list">
        <li v-for="(star, hoa) in luuTru.luu_tu_hoa" :key="hoa"
          class="lt-hoa-item" :class="hoaClass(hoa)">
          <span class="lt-hoa-tag">
            Lưu {{ hoa }}
          </span>
          <em>{{ star }}</em>
        </li>
      </ul>

      <h6 class="lt-h">Lưu sao theo Thiên Can năm {{ luuTru.target_stem }}</h6>
      <div class="lt-stars-grid">
        <div class="lt-star-cell"><span>Lưu Lộc Tồn</span><b>{{ luuTru.luu_loc_ton }}</b></div>
        <div class="lt-star-cell"><span>Lưu Kình Dương</span><b>{{ luuTru.luu_kinh_duong }}</b></div>
        <div class="lt-star-cell"><span>Lưu Đà La</span><b>{{ luuTru.luu_da_la }}</b></div>
        <div class="lt-star-cell"><span>Lưu Thiên Khôi</span><b>{{ luuTru.luu_thien_khoi }}</b></div>
        <div class="lt-star-cell"><span>Lưu Thiên Việt</span><b>{{ luuTru.luu_thien_viet }}</b></div>
      </div>
    </div>
  </template>
</template>

<style scoped>
/* ── Stars ── */
.star {
  display: flex;
  align-items: center;
  gap: 3px;
  line-height: 1.35;
  font-size: 11.5px;
  min-width: 0;
}

/* ── Đại Vận strip ───────────────────────────────────────────────────── */
.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}
.dv-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(80px, 1fr));
  gap: 5px;
}
.dv-cell {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 6px 8px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 1px;
}
.dv-cell strong {
  font-size: 10px;
  color: var(--read-han);
}
.dv-branch {
  font-size: 13px;
  color: var(--read-heading);
  font-weight: 700;
}
.dv-cell small {
  font-size: 9.5px;
  color: var(--read-text-dim);
}

/* ── Lưu Trú Sao card ────────────────────────────────────────────────── */
.luu-tru-card {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  padding: 14px;
}
.lt-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
  margin-bottom: 14px;
}
.lt-cell {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px 10px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 5px;
}
.lt-label {
  font-size: 10px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 600;
}
.lt-cell strong {
  font-size: 15px;
  color: var(--read-heading);
}
.lt-cell small {
  font-size: 11px;
  color: var(--read-text-dim);
}
.lt-h {
  margin: 12px 0 6px 0;
  font-size: 11px;
  color: var(--read-jade-soft);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 700;
}
.lt-hoa-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 6px;
}
.lt-hoa-item {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 5px 9px;
  display: flex;
  gap: 6px;
  align-items: center;
  font-size: 12px;
}
.lt-hoa-item.hoa-loc { border-color: var(--read-jade); }
.lt-hoa-item.hoa-loc .lt-hoa-tag { background: var(--read-note-bg); color: var(--read-green); }
.lt-hoa-item.hoa-quyen { border-color: var(--read-rule); }
.lt-hoa-item.hoa-quyen .lt-hoa-tag { background: var(--read-cite-bg); color: var(--read-han); }
.lt-hoa-item.hoa-khoa { border-color: var(--read-jade); }
.lt-hoa-item.hoa-khoa .lt-hoa-tag { background: var(--read-note-bg); color: var(--read-jade-soft); }
.lt-hoa-item.hoa-ky { border-color: var(--read-vermilion); }
.lt-hoa-item.hoa-ky .lt-hoa-tag { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.lt-hoa-tag {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 2px;
  font-weight: 700;
}
.lt-hoa-item em { color: var(--read-text); font-style: normal; }
.lt-stars-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(130px, 1fr));
  gap: 6px;
}
.lt-star-cell {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 4px;
  padding: 5px 9px;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 11.5px;
}
.lt-star-cell span { color: var(--read-text-dim); }
.lt-star-cell b { color: var(--read-heading); }

/* ── Đại Vận current cycle highlight ─────────────────────────────────── */
.dv-cell.is-current {
  background: var(--read-note-bg);
  border-color: var(--read-jade);
  box-shadow: 0 0 0 1px var(--read-border-strong);
}

/* LỚP bung — <details> */

@media (max-width: 920px) {
  .star { font-size: 10px; }
  .lt-row { grid-template-columns: 1fr; }
}

@media (max-width: 640px) {
  .star { font-size: 9px; }
}
</style>
