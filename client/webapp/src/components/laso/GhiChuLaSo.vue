<script setup>
/** Ba ghi chú dưới địa bàn: lời nhắc chăm sóc bản thân, độ sáng cả lá, và kiểu người theo giờ sinh (Thiên Quán phân cung). */
import { hoiTheoNguoi, useTheoLaSo } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, ngaySinh: { type: String, default: "" } });

const { ketQua: safetyCheck } = useTheoLaSo(() => props.laSo, () => hoiTheoNguoi("/api/tu-vi/safety-check"));
const { ketQua: chartStrength } = useTheoLaSo(() => props.laSo, () => hoiTheoNguoi("/api/tu-vi/chart-strength"));
const { ketQua: thienQuanArchetype } = useTheoLaSo(() => props.laSo, taiThienQuan);

async function taiThienQuan() {
  const birth = props.ngaySinh;
  if (!birth) return null;
  const [hh, mm] = (birth.split("T")[1] || "").split(":").map(Number);
  if (isNaN(hh)) return null;
  const hour = props.laSo.hour_branch;      // theo lá số đã lập, không đổi lại từ giờ trên giấy (ADR-0040)
  // Khắc by minute: 0-19 thượng, 20-39 trung, 40-59 hạ
  const khac = mm < 20 ? "thượng" : mm < 40 ? "trung" : "hạ";
  const r = await fetch(`/api/tu-vi/q4/thien-quan-archetype/${encodeURIComponent(hour)}/${encodeURIComponent(khac)}`);
  if (!r.ok) return null;
  const d = await r.json().catch(() => null);
  return d && typeof d === "object" && !Array.isArray(d) && d.status === "ok" && d.archetype && typeof d.archetype === "object" && !Array.isArray(d.archetype)
    ? { ...d.archetype, hour, khac }
    : null;
}
</script>

<template>
  <!-- ── Safety Check (Q1+Q3 dark warnings → gentle self-care) ─── -->
  <template v-if="safetyCheck && safetyCheck.patterns_triggered?.length">
    <section class="safety-block">
      <header class="sb-head">
        <h4>💚 Lưu ý chăm sóc bản thân</h4>
        <small>Nguyên tắc đọc đồng dạng — không dự đoán định mệnh, chỉ là "dấu hiệu nhắc mình quan tâm bản thân"</small>
      </header>
      <div v-for="p in safetyCheck.patterns_triggered" :key="p.id" class="sb-pattern">
        <header class="sb-pattern-head">
          <strong>{{ p.title }}</strong>
          <small>{{ p.source }}</small>
        </header>
        <p class="sb-gentle">{{ p.gentle_message }}</p>
        <div v-if="p.which_dai_van?.length" class="sb-when">
          <small>Khi nào cần chú ý:</small>
          <ul>
            <li v-for="(d, di) in p.which_dai_van" :key="di">{{ d }}</li>
          </ul>
        </div>
        <div class="sb-tips">
          <small>Gợi ý chăm sóc:</small>
          <ul>
            <li v-for="(t, ti) in p.self_care_tips" :key="ti">{{ t }}</li>
          </ul>
        </div>
        <details v-if="p.key_phrase_hv || p.key_phrase_zh" class="sb-source">
          <summary>Câu sách gốc</summary>
          <em v-if="p.key_phrase_hv">« {{ p.key_phrase_hv }} »</em>
          <small v-if="p.key_phrase_zh">{{ p.key_phrase_zh }}</small>
        </details>
      </div>
      <p class="sb-paradigm">💡 {{ safetyCheck.note }}</p>
    </section>
  </template>

  <!-- ── Chart Strength (Q2 p0102 Miếu Vượng Hãm) ────────────── -->
  <template v-if="chartStrength">
    <section class="chart-strength-block">
      <header class="cs-head">
        <h4>⚖️ Sức mạnh tổng thể lá số (Miếu Vượng Hãm)</h4>
        <small class="cs-source">{{ chartStrength.source }}</small>
      </header>
      <div class="cs-score-row">
        <div class="cs-total" :class="{
          'cs-strong': chartStrength.total_score >= 15,
          'cs-balanced': chartStrength.total_score >= 0 && chartStrength.total_score < 15,
          'cs-weak': chartStrength.total_score < 0,
        }">
          <span class="cs-num">{{ chartStrength.total_score > 0 ? '+' : '' }}{{ chartStrength.total_score }}</span>
          <span class="cs-verdict">{{ chartStrength.verdict }}</span>
        </div>
      </div>
      <div class="cs-grid">
        <div v-for="s in chartStrength.stars" :key="s.star" class="cs-star-cell"
             :style="{ borderLeftColor: s.color }">
          <span class="cs-star-name">{{ s.star }}</span>
          <span class="cs-star-meta">{{ s.branch }} · <b :style="{ color: s.color }">{{ s.level }}</b></span>
          <span class="cs-star-score" :style="{ color: s.color }">
            {{ s.score > 0 ? '+' : '' }}{{ s.score }}
          </span>
        </div>
      </div>
    </section>
  </template>

  <!-- ── Q4 Thiên Quán Archetype (36 archetypes typology — chỉ giờ sinh) ── -->
  <template v-if="thienQuanArchetype">
    <section class="tq-archetype-block">
      <header class="tq-head">
        <h4>🎭 Hình mẫu Thiên Quán Phân Cung — Quyển 4</h4>
        <small>Giờ {{ thienQuanArchetype.hour }} · khắc {{ thienQuanArchetype.khac }}</small>
      </header>
      <div class="tq-body">
        <div class="tq-cung-name">
          <span class="tq-label">Cung hình mẫu:</span>
          <strong>{{ thienQuanArchetype.cung_name }}</strong>
        </div>
        <p v-if="thienQuanArchetype.summary_vi" class="tq-summary">
          📜 {{ thienQuanArchetype.summary_vi }}
        </p>
        <details class="tq-detail">
          <summary>Chi tiết hình mẫu (theo cổ kinh)</summary>
          <ul>
            <li v-if="thienQuanArchetype.khac_phu_mau"><b>Khắc phụ mẫu:</b> {{ thienQuanArchetype.khac_phu_mau }}</li>
            <li v-if="thienQuanArchetype.luc_than"><b>Lục thân:</b> {{ thienQuanArchetype.luc_than }}</li>
            <li v-if="thienQuanArchetype.su_nghiep"><b>Sự nghiệp:</b> {{ thienQuanArchetype.su_nghiep }}</li>
            <li v-if="thienQuanArchetype.y_loc"><b>Y lộc:</b> {{ thienQuanArchetype.y_loc }}</li>
            <li v-if="thienQuanArchetype.to_nghiep"><b>Tổ nghiệp:</b> {{ thienQuanArchetype.to_nghiep }}</li>
            <li v-if="thienQuanArchetype.tu_tuc"><b>Tử tức:</b> {{ thienQuanArchetype.tu_tuc }}</li>
            <li v-if="thienQuanArchetype.tinh_cach"><b>Tính cách:</b> {{ thienQuanArchetype.tinh_cach }}</li>
            <li v-if="thienQuanArchetype.khuyen"><b>Khuyên:</b> {{ thienQuanArchetype.khuyen }}</li>
            <li><b>Nguồn:</b> {{ thienQuanArchetype.source_ref }}</li>
          </ul>
        </details>
        <p class="tq-iron-rule">⚠ {{ thienQuanArchetype.iron_rule_note }}</p>
      </div>
    </section>
  </template>
</template>

<style scoped>
/* ── Stars ── */
.stars { list-style: none; margin: 0; padding: 0; }
.star {
  display: flex;
  align-items: center;
  gap: 3px;
  line-height: 1.35;
  font-size: 11.5px;
  min-width: 0;
}

/* LỚP bung — <details> */

@media (max-width: 920px) {
  .star { font-size: 10px; }
}

@media (max-width: 640px) {
  .star { font-size: 9px; }
}

/* ━━━━━━━━ Q4 Thiên Quán Archetype ━━━━━━━━ */
.tq-archetype-block {
  margin: 18px 0;
  padding: 14px 16px;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.tq-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; flex-wrap: wrap; }
.tq-head h4 { margin: 0; color: var(--read-han); font-size: 14px; }
.tq-head small { font-size: 11px; color: var(--read-text-dim); font-style: italic; }
.tq-cung-name { margin: 8px 0; font-size: 14px; }
.tq-label { color: var(--read-text-dim); margin-right: 6px; }
.tq-cung-name strong { color: var(--read-han); font-size: 16px; }
.tq-summary {
  margin: 8px 0;
  padding: 10px 12px;
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-han);
  border-radius: 0 4px 4px 0;
  font-size: 13px;
  color: var(--read-text);
  line-height: 1.6;
}
.tq-detail { margin: 8px 0; font-size: 12px; }
.tq-detail summary { cursor: pointer; color: var(--read-han); font-weight: 500; }
.tq-detail ul { margin: 6px 0 0 18px; padding: 0; }
.tq-detail li {
  color: var(--text-secondary, var(--read-text-soft));
  margin: 3px 0;
  line-height: 1.55;
}
.tq-detail b { color: var(--read-text-dim); font-weight: 500; }
.tq-iron-rule {
  margin: 10px 0 0;
  padding: 8px 12px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-rule);
  font-size: 11.5px;
  color: var(--read-text-soft);
  line-height: 1.55;
  font-style: italic;
  border-radius: 0 3px 3px 0;
}

/* ━━━━━━━━ Safety Block (Q1+Q3 dark warnings) ━━━━━━━━ */
.safety-block {
  margin: 18px 0;
  padding: 14px 16px;
  background: linear-gradient(135deg, var(--read-note-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.sb-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
.sb-head h4 { margin: 0; color: var(--read-green); font-size: 14px; }
.sb-head small { font-size: 10.5px; color: var(--read-text-dim); font-style: italic; }
.sb-pattern {
  margin: 10px 0;
  padding: 10px 12px;
  background: var(--read-overlay-subtle);
  border-left: 3px solid var(--read-jade);
  border-radius: 0 4px 4px 0;
}
.sb-pattern-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }
.sb-pattern-head strong { color: var(--read-heading); font-size: 13px; }
.sb-pattern-head small { font-size: 10.5px; color: var(--read-text-dim); }
.sb-gentle {
  margin: 6px 0;
  padding: 8px 10px;
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-jade);
  font-size: 12.5px;
  color: var(--text-secondary, var(--read-text-soft));
  line-height: 1.55;
  border-radius: 0 3px 3px 0;
}
.sb-when, .sb-tips {
  margin: 6px 0;
  font-size: 12px;
}
.sb-when small, .sb-tips small {
  color: var(--read-text-dim);
  font-size: 11px;
}
.sb-when ul, .sb-tips ul {
  margin: 4px 0 0 18px;
  padding: 0;
}
.sb-when li, .sb-tips li {
  color: var(--text-secondary, var(--read-text-soft));
  margin: 2px 0;
  line-height: 1.5;
}
.sb-source { margin-top: 6px; font-size: 11px; }
.sb-source summary { cursor: pointer; color: var(--read-text-dim); }
.sb-source em { color: var(--read-han); display: block; margin: 4px 0; }
.sb-source small { color: var(--read-text-dim); }
.sb-paradigm {
  margin: 10px 0 0;
  padding: 8px 12px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-rule);
  font-size: 11.5px;
  color: var(--read-text-soft);
  line-height: 1.55;
  font-style: italic;
  border-radius: 0 3px 3px 0;
}

/* ━━━━━━━━ Chart Strength (Q2 p0102 Miếu Vượng Hãm) ━━━━━━━━ */
.chart-strength-block {
  margin: 18px 0;
  padding: 14px 16px;
  background: linear-gradient(135deg, var(--read-note-bg), var(--read-bg-soft));
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.cs-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
.cs-head h4 { margin: 0; font-size: 14px; color: var(--read-heading); }
.cs-source { font-size: 10.5px; color: var(--read-text-dim); font-style: italic; }

.cs-score-row { margin-bottom: 12px; }
.cs-total {
  padding: 10px 14px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.cs-strong { background: var(--read-note-bg); border-left: 4px solid var(--read-jade); }
.cs-balanced { background: var(--read-overlay-subtle); border-left: 4px solid var(--read-border); }
.cs-weak { background: var(--read-vermilion-soft); border-left: 4px solid var(--read-vermilion); }

.cs-num { font-size: 24px; font-weight: 700; }
.cs-strong .cs-num { color: var(--read-green); }
.cs-balanced .cs-num { color: var(--read-text-soft); }
.cs-weak .cs-num { color: var(--read-vermilion-text); }
.cs-verdict { font-size: 13px; color: var(--read-text-soft); line-height: 1.5; }

.cs-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 6px;
}
.cs-star-cell {
  display: grid;
  grid-template-columns: 1fr auto;
  grid-template-rows: auto auto;
  gap: 2px;
  align-items: center;
  padding: 6px 10px;
  background: var(--read-surface);
  border-left: 3px solid var(--read-border);
  border-radius: 0 4px 4px 0;
}
.cs-star-name {
  grid-column: 1; grid-row: 1;
  font-size: 12px;
  color: var(--read-heading);
  font-weight: 600;
}
.cs-star-meta {
  grid-column: 1; grid-row: 2;
  font-size: 10.5px;
  color: var(--read-text-dim);
}
.cs-star-score {
  grid-column: 2; grid-row: 1 / span 2;
  font-size: 18px;
  font-weight: 700;
  align-self: center;
}
</style>
