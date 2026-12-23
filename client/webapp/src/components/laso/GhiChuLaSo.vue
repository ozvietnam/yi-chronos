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
  // Parse hour from birth — heuristic khắc by minute
  const time = birth.split("T")[1] || "";
  const [hh, mm] = time.split(":").map(Number);
  if (isNaN(hh)) return null;
  // Map hour → chi (rough): 23-1=Tý, 1-3=Sửu, ...
  const hourBranches = ["Tý","Sửu","Dần","Mão","Thìn","Tỵ","Ngọ","Mùi","Thân","Dậu","Tuất","Hợi"];
  let hourIdx;
  if (hh === 23 || hh === 0) hourIdx = 0;
  else hourIdx = Math.floor((hh + 1) / 2) % 12;
  const hour = hourBranches[hourIdx];
  // Khắc by minute: 0-19 thượng, 20-39 trung, 40-59 hạ
  const khac = mm < 20 ? "thượng" : mm < 40 ? "trung" : "hạ";
  const d = await fetch(`/api/tu-vi/q4/thien-quan-archetype/${encodeURIComponent(hour)}/${encodeURIComponent(khac)}`).then((r) => r.json());
  return d.status === "ok" ? { ...d.archetype, hour, khac } : null;
}
</script>

<template>
  <!-- ── Safety Check (Q1+Q3 dark warnings → gentle self-care) ─── -->
  <template v-if="safetyCheck && safetyCheck.patterns_triggered?.length">
    <section class="safety-block">
      <header class="sb-head">
        <h4>💚 Lưu ý chăm sóc bản thân</h4>
        <small>Iron Rule #6 — KHÔNG predict, chỉ là "dấu hiệu kích hoạt nhận thức"</small>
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
        <details class="sb-source">
          <summary>Câu sách gốc</summary>
          <em>« {{ p.key_phrase_hv }} »</em>
          <small>{{ p.key_phrase_zh }}</small>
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
        <h4>🎭 Archetype Thiên Quán Phân Cung — Q4 p0268-p0271</h4>
        <small>Giờ {{ thienQuanArchetype.hour }} · khắc {{ thienQuanArchetype.khac }}</small>
      </header>
      <div class="tq-body">
        <div class="tq-cung-name">
          <span class="tq-label">Cung archetype:</span>
          <strong>{{ thienQuanArchetype.cung_name }}</strong>
        </div>
        <p v-if="thienQuanArchetype.summary_vi" class="tq-summary">
          📜 {{ thienQuanArchetype.summary_vi }}
        </p>
        <details class="tq-detail">
          <summary>Chi tiết archetype (theo cổ kinh)</summary>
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
  background: linear-gradient(135deg, rgba(251, 191, 36, 0.06), rgba(20, 30, 45, 0.3));
  border: 1px solid rgba(251, 191, 36, 0.3);
  border-radius: 8px;
}
.tq-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; flex-wrap: wrap; }
.tq-head h4 { margin: 0; color: #fcd34d; font-size: 14px; }
.tq-head small { font-size: 11px; color: rgba(230, 238, 245, 0.55); font-style: italic; }
.tq-cung-name { margin: 8px 0; font-size: 14px; }
.tq-label { color: rgba(230, 238, 245, 0.55); margin-right: 6px; }
.tq-cung-name strong { color: #fcd34d; font-size: 16px; }
.tq-summary {
  margin: 8px 0;
  padding: 10px 12px;
  background: rgba(251, 191, 36, 0.08);
  border-left: 3px solid #fbbf24;
  border-radius: 0 4px 4px 0;
  font-size: 13px;
  color: var(--text-primary, #e6eef5);
  line-height: 1.6;
}
.tq-detail { margin: 8px 0; font-size: 12px; }
.tq-detail summary { cursor: pointer; color: #fcd34d; font-weight: 500; }
.tq-detail ul { margin: 6px 0 0 18px; padding: 0; }
.tq-detail li {
  color: var(--text-secondary, rgba(230, 238, 245, 0.82));
  margin: 3px 0;
  line-height: 1.55;
}
.tq-detail b { color: rgba(230, 238, 245, 0.55); font-weight: 500; }
.tq-iron-rule {
  margin: 10px 0 0;
  padding: 8px 12px;
  background: rgba(167, 139, 250, 0.06);
  border-left: 2px solid #a78bfa;
  font-size: 11.5px;
  color: rgba(230, 238, 245, 0.78);
  line-height: 1.55;
  font-style: italic;
  border-radius: 0 3px 3px 0;
}

/* ━━━━━━━━ Safety Block (Q1+Q3 dark warnings) ━━━━━━━━ */
.safety-block {
  margin: 18px 0;
  padding: 14px 16px;
  background: linear-gradient(135deg, rgba(90, 176, 122, 0.05), rgba(20, 30, 45, 0.3));
  border: 1px solid rgba(90, 176, 122, 0.3);
  border-radius: 8px;
}
.sb-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
.sb-head h4 { margin: 0; color: #88d39e; font-size: 14px; }
.sb-head small { font-size: 10.5px; color: rgba(230, 238, 245, 0.5); font-style: italic; }
.sb-pattern {
  margin: 10px 0;
  padding: 10px 12px;
  background: rgba(255, 255, 255, 0.02);
  border-left: 3px solid #5ab07a;
  border-radius: 0 4px 4px 0;
}
.sb-pattern-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 6px; }
.sb-pattern-head strong { color: var(--accent-gold-soft, #f5e6b1); font-size: 13px; }
.sb-pattern-head small { font-size: 10.5px; color: rgba(230, 238, 245, 0.5); }
.sb-gentle {
  margin: 6px 0;
  padding: 8px 10px;
  background: rgba(91, 229, 211, 0.05);
  border-left: 2px solid #5be5d3;
  font-size: 12.5px;
  color: var(--text-secondary, rgba(230, 238, 245, 0.85));
  line-height: 1.55;
  border-radius: 0 3px 3px 0;
}
.sb-when, .sb-tips {
  margin: 6px 0;
  font-size: 12px;
}
.sb-when small, .sb-tips small {
  color: rgba(230, 238, 245, 0.55);
  font-size: 11px;
}
.sb-when ul, .sb-tips ul {
  margin: 4px 0 0 18px;
  padding: 0;
}
.sb-when li, .sb-tips li {
  color: var(--text-secondary, rgba(230, 238, 245, 0.78));
  margin: 2px 0;
  line-height: 1.5;
}
.sb-source { margin-top: 6px; font-size: 11px; }
.sb-source summary { cursor: pointer; color: rgba(230, 238, 245, 0.5); }
.sb-source em { color: #f5e6b1; display: block; margin: 4px 0; }
.sb-source small { color: rgba(230, 238, 245, 0.5); }
.sb-paradigm {
  margin: 10px 0 0;
  padding: 8px 12px;
  background: rgba(167, 139, 250, 0.06);
  border-left: 2px solid #a78bfa;
  font-size: 11.5px;
  color: rgba(230, 238, 245, 0.78);
  line-height: 1.55;
  font-style: italic;
  border-radius: 0 3px 3px 0;
}

/* ━━━━━━━━ Chart Strength (Q2 p0102 Miếu Vượng Hãm) ━━━━━━━━ */
.chart-strength-block {
  margin: 18px 0;
  padding: 14px 16px;
  background: linear-gradient(135deg, rgba(91, 229, 211, 0.05), rgba(20, 30, 45, 0.3));
  border: 1px solid rgba(91, 229, 211, 0.25);
  border-radius: 8px;
}
.cs-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 10px; }
.cs-head h4 { margin: 0; font-size: 14px; color: var(--accent-gold-soft, #f5e6b1); }
.cs-source { font-size: 10.5px; color: rgba(230, 238, 245, 0.5); font-style: italic; }

.cs-score-row { margin-bottom: 12px; }
.cs-total {
  padding: 10px 14px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  gap: 14px;
}
.cs-strong { background: rgba(90, 176, 122, 0.12); border-left: 4px solid #5ab07a; }
.cs-balanced { background: rgba(148, 163, 184, 0.12); border-left: 4px solid #94a3b8; }
.cs-weak { background: rgba(214, 90, 74, 0.12); border-left: 4px solid #d65a4a; }

.cs-num { font-size: 24px; font-weight: 700; }
.cs-strong .cs-num { color: #5ab07a; }
.cs-balanced .cs-num { color: #cbd5e1; }
.cs-weak .cs-num { color: #d65a4a; }
.cs-verdict { font-size: 13px; color: var(--text-secondary, rgba(230, 238, 245, 0.85)); line-height: 1.5; }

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
  background: rgba(0, 0, 0, 0.18);
  border-left: 3px solid #94a3b8;
  border-radius: 0 4px 4px 0;
}
.cs-star-name {
  grid-column: 1; grid-row: 1;
  font-size: 12px;
  color: var(--accent-gold-soft, #f5e6b1);
  font-weight: 600;
}
.cs-star-meta {
  grid-column: 1; grid-row: 2;
  font-size: 10.5px;
  color: rgba(230, 238, 245, 0.62);
}
.cs-star-score {
  grid-column: 2; grid-row: 1 / span 2;
  font-size: 18px;
  font-weight: 700;
  align-self: center;
}
</style>
