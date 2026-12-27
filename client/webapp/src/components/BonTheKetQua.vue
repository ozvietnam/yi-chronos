<script setup>
/**
 * 4 thẻ kết quả đời thường tức thì (Đợt 2) — đặt ở vị trí số 1 ngay sau khi bấm "Xem lá số".
 * Dữ liệu lấy tất định từ `tom_tat_doi_thuong` (0đ LLM, giữ nguồn sách để bấm kiểm chứng).
 */
import { Briefcase, CalendarClock, ChevronDown, HeartHandshake, Sparkles } from "lucide-vue-next";

defineProps({
  tomTat: { type: Object, required: true },
  ten: { type: String, default: "Bạn" },
  sinh: { type: String, default: "" },
});
const emit = defineEmits(["xem-cung"]);

const ICONS = {
  cot_cach: Sparkles,
  viec_tien: Briefcase,
  tinh_cam: HeartHandshake,
  nam_nay: CalendarClock,
};
</script>

<template>
  <section class="btk" aria-label="Bức tranh lá số bằng lời thường">
    <div class="btk-head">
      <div class="btk-meta">
        <span v-if="tomTat.nam_am" class="btk-pill">Năm {{ tomTat.nam_am }}</span>
        <span v-if="tomTat.cuc" class="btk-pill">{{ tomTat.cuc }}</span>
        <span v-if="sinh" class="btk-pill btk-pill-soft">{{ sinh }}</span>
      </div>
      <div v-if="tomTat.dai_van" class="btk-van">
        <strong>Chặng {{ tomTat.dai_van.khoang_tuoi }}</strong>
        <span v-if="tomTat.dai_van.tuoi_mu"> ({{ tomTat.dai_van.tuoi_mu }} tuổi âm)</span>:
        trọng tâm ở <b>{{ tomTat.dai_van.chu_de_doi_song }}</b>.
      </div>
    </div>

    <div class="btk-grid">
      <article v-for="the in tomTat.bon_the" :key="the.ma" class="btk-card">
        <header class="btk-card-head">
          <span class="btk-icon" aria-hidden="true">
            <component :is="ICONS[the.ma] || Sparkles" :size="18" />
          </span>
          <h3>{{ the.tieu_de }}</h3>
        </header>

        <ul class="btk-list">
          <li v-for="(y, idx) in the.tom_tat" :key="idx">{{ y }}</li>
        </ul>

        <p class="btk-soi"><b>Tự soi:</b> {{ the.tu_soi }}</p>

        <footer class="btk-foot">
          <span class="btk-src">{{ the.nguon?.length ? `${the.nguon.length} căn cứ sách` : "Khung lá số" }}</span>
          <button type="button" class="btk-link" @click="emit('xem-cung', the.cung_goc)">
            Xem căn cứ cung này
            <ChevronDown :size="14" />
          </button>
        </footer>
      </article>
    </div>

    <p v-if="tomTat.loi_nhac" class="btk-note">{{ tomTat.loi_nhac }}</p>
  </section>
</template>

<style scoped>
.btk {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.btk-head {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 14px 16px;
  border: 1px solid var(--read-rule);
  border-radius: 12px;
  background: var(--read-cite-bg);
}
.btk-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.btk-pill {
  display: inline-flex;
  align-items: center;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--read-heading);
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  font-variant-numeric: tabular-nums;
}
.btk-pill-soft {
  color: var(--read-text-dim);
  font-weight: 500;
}
.btk-van {
  font-size: 0.96rem;
  color: var(--read-text);
  line-height: 1.5;
}
.btk-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
}
@media (min-width: 720px) {
  .btk-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 14px;
  }
}
.btk-card {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 16px;
  border: 1px solid var(--read-border);
  border-radius: 12px;
  background: var(--read-surface);
  color: var(--read-text);
}
.btk-card-head {
  display: flex;
  align-items: center;
  gap: 10px;
}
.btk-icon {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 8px;
  color: var(--read-heading);
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  flex: none;
}
.btk-card-head h3 {
  margin: 0;
  font-size: 1.02rem;
  color: var(--read-heading);
  line-height: 1.3;
}
.btk-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: 0.96rem;
  line-height: 1.55;
}
.btk-soi {
  margin: auto 0 0;
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--read-bg-soft);
  font-size: 0.9rem;
  color: var(--read-text-dim);
  line-height: 1.45;
}
.btk-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-top: 6px;
  border-top: 1px solid var(--read-border);
}
.btk-src {
  font-size: 0.82rem;
  color: var(--read-text-faint);
}
.btk-link {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-height: 40px;
  padding: 4px 8px;
  border: 0;
  background: transparent;
  color: var(--read-link);
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
}
.btk-link:hover,
.btk-link:focus-visible {
  text-decoration: underline;
  outline: none;
}
.btk-note {
  margin: 0;
  font-size: 0.86rem;
  color: var(--read-text-dim);
  text-align: center;
}
</style>
