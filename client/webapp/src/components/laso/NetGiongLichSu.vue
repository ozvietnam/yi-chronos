<script setup>
/** Lá số có nét giống ai trong lịch sử: nét giống về cấu trúc sao, không phải lời đoán. */
import { hoiTheoNguoi, useTheoLaSo } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, hien: { type: Boolean, default: false } });
const { ketQua: caseStudies, dangTai: caseLoading } = useTheoLaSo(() => props.laSo, () => hoiTheoNguoi("/api/tu-vi/case-studies/match"));
const POLARITY_LABEL_VI = {
  "cát": "✦ Thuận lợi (tham chiếu)",
  ambiguous_warning: "⚠ Hai chiều cần cân nhắc",
  "cát chí thánh": "✦ Chí thánh (tham chiếu tích cực)",
  "cát_dũng_mãnh": "✦ Dũng mãnh (tham chiếu)",
};
const POLARITY_CLASS = {
  "cát": "cát",
  ambiguous_warning: "ambiguous_warning",
  "cát chí thánh": "cat-chi-thanh",
  "cát_dũng_mãnh": "cát_dũng_mãnh",
};
function lopCucTinh(polarity) {
  return POLARITY_CLASS[polarity] || "neutral";
}
const SOURCE_REF_LABEL_VI = {
  primary: "Nguồn chính",
  secondary: "Nguồn bổ trợ",
  related: "Dẫn chiếu liên quan",
  khang_tiet_ref: "Tham chiếu Khang Tiết",
  q3_reference: "Tham chiếu Quyển 3",
  verified_by: "Đối chiếu",
};
function nhanCucTinh(m) {
  return POLARITY_LABEL_VI[m.polarity] || m.polarity_label_vi || m.polarity;
}
function nhanNguonDan(k) {
  return SOURCE_REF_LABEL_VI[k] || k;
}
</script>

<template>
  <!-- ── Case Studies — Lá số anh có nét giống ai (Q3+Q4) ──────── -->
  <template v-if="caseStudies && caseStudies.matches?.length">
    <section v-show="hien" class="case-studies-block">
      <h4 class="section-h">
        🏛️ Lá số anh có nét giống ai trong lịch sử
        <small class="case-paradigm-tag">Tham chiếu cổ tịch — Quyển 3 &amp; 4</small>
      </h4>
      <p class="case-warning">
        ⚠ Đây là <b>NÉT GIỐNG về cấu trúc sao</b>, không phải tiên tri "anh sẽ giống X".
        Cùng cấu trúc có 2 ngả — TÂM + thời + lựa chọn của anh quyết định.
      </p>
      <div v-for="(m, mi) in caseStudies.matches" :key="m.pattern_id" class="case-pattern-card"
           :class="'cpc-' + lopCucTinh(m.polarity)">
        <header class="cpc-head">
          <div class="cpc-title">
            <span class="cpc-badge" :class="'badge-' + lopCucTinh(m.polarity)">
              {{ nhanCucTinh(m) }}
            </span>
            <strong>{{ m.pattern_name }}</strong>
          </div>
          <small class="cpc-score">độ khớp {{ m.score }} · {{ m.pattern_name_zh }}</small>
        </header>
        <div class="cpc-reasons">
          <span v-for="(r, ri) in m.reasons" :key="ri" class="cpc-reason">{{ r }}</span>
        </div>
        <div v-if="m.key_phrase_hv" class="cpc-phrase">
          <em>« {{ m.key_phrase_hv }} »</em>
          <small v-if="m.key_phrase_zh">— {{ m.key_phrase_zh }}</small>
        </div>
        <div v-if="m.key_phrase_hv_tran" class="cpc-dual-phrase">
          <div class="cpc-voice cpc-voice-tran">
            <small>Trần Đoàn:</small> <em>« {{ m.key_phrase_hv_tran }} »</em>
          </div>
          <div class="cpc-voice cpc-voice-khang-tiet">
            <small>Khang Tiết bổ:</small> <em>« {{ m.key_phrase_hv_khang_tiet }} »</em>
          </div>
        </div>
        <p class="cpc-lesson">{{ m.lesson_short }}</p>
        <div class="cpc-figures">
          <article v-for="(f, fi) in m.figures.slice(0, 4)" :key="fi" class="figure-card">
            <header>
              <h6>{{ f.name_vi }} <small class="fc-zh">({{ f.name_zh }})</small></h6>
              <small class="fc-era">{{ f.era }}</small>
            </header>
            <p class="fc-title">{{ f.title }}</p>
            <p class="fc-lesson">{{ f.lesson }}</p>
          </article>
        </div>
        <p v-if="m.warning" class="cpc-warning">{{ m.warning }}</p>
        <details class="cpc-source">
          <summary>Nguồn dẫn</summary>
          <ul>
            <li v-for="(v, k) in m.source_ref" :key="k"><b>{{ nhanNguonDan(k) }}:</b> {{ v }}</li>
          </ul>
        </details>
      </div>
      <p v-if="caseStudies.paradigm_note" class="case-paradigm-note">
        💡 {{ caseStudies.paradigm_note }}
      </p>
    </section>
  </template>
  <template v-else-if="caseLoading">
    <p class="case-loading">Đang tìm nét giống lịch sử...</p>
  </template>
  <template v-else-if="caseStudies && !caseStudies.matches?.length">
    <p class="case-empty">
      🌿 Lá số không khớp mẫu cổ tịch nào trong bộ đối chiếu (Tử Phủ Dần hoặc Tử Phá Thìn Tuất).
      Mỗi lá số đều mang nét riêng, không cần so chiếu gò ép với nhân vật lịch sử.
    </p>
  </template>
</template>

<style scoped>
/* ── Đại Vận strip ───────────────────────────────────────────────────── */
.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}

/* ━━━━━━━━ Case Studies (Q3+Q4 historical figures) ━━━━━━━━ */
.case-studies-block {
  margin: 20px 0;
  padding: 16px 18px;
  background: linear-gradient(180deg, var(--read-cite-bg) 0%, var(--read-bg-soft) 100%);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.case-paradigm-tag {
  font-size: 11px;
  color: var(--read-text-dim);
  font-style: italic;
  margin-left: 8px;
}
.case-warning {
  background: var(--read-vermilion-soft);
  border-left: 3px solid var(--read-vermilion);
  padding: 8px 12px;
  font-size: 12.5px;
  color: var(--read-vermilion-text);
  margin: 8px 0 14px;
  line-height: 1.55;
  border-radius: 3px;
}
.case-warning b { color: var(--read-heading); }

.case-pattern-card {
  background: var(--read-surface);
  border-radius: 6px;
  padding: 12px 14px;
  margin: 10px 0;
  border-left: 4px solid var(--read-rule);
}
.cpc-cát, .cpc-cat-chi-thanh, .cpc-cát_dũng_mãnh { border-left-color: var(--read-jade); }
.cpc-ambiguous_warning { border-left-color: var(--read-rule); }
.cpc-hung { border-left-color: var(--read-vermilion); }

.cpc-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 8px;
  flex-wrap: wrap;
  gap: 6px;
}
.cpc-title { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.cpc-title strong { font-size: 14px; color: var(--read-heading); }
.cpc-badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 10.5px;
  letter-spacing: 0.03em;
}
.badge-cát, .badge-cat-chi-thanh, .badge-cát_dũng_mãnh {
  background: var(--read-note-bg);
  border: 1px solid var(--read-jade);
  color: var(--read-green);
}
.badge-ambiguous_warning {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  color: var(--read-han);
}
.badge-hung {
  background: var(--read-vermilion-soft);
  border: 1px solid var(--read-vermilion);
  color: var(--read-vermilion-text);
}
.cpc-score {
  font-size: 11px;
  color: var(--read-text-dim);
}

.cpc-reasons { display: flex; flex-wrap: wrap; gap: 5px; margin: 6px 0; }
.cpc-reason {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border-strong);
  color: var(--read-jade-soft);
  font-size: 10.5px;
  padding: 2px 8px;
  border-radius: 3px;
}

.cpc-phrase {
  margin: 8px 0;
  padding: 6px 12px;
  background: var(--read-bg-soft);
  border-left: 2px solid var(--read-rule);
  font-size: 12px;
  color: var(--read-text-soft);
  border-radius: 0 3px 3px 0;
}
.cpc-phrase em { color: var(--read-han); }
.cpc-phrase small { display: block; font-size: 10.5px; color: var(--read-text-dim); margin-top: 3px; }

.cpc-dual-phrase {
  margin: 10px 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
}
.cpc-voice {
  padding: 8px 10px;
  border-radius: 4px;
  font-size: 12px;
  line-height: 1.5;
}
.cpc-voice small { display: block; font-size: 10px; color: var(--read-text-dim); margin-bottom: 2px; }
.cpc-voice-tran { background: var(--read-note-bg); border-left: 2px solid var(--read-jade); color: var(--read-note-accent); }
.cpc-voice-khang-tiet { background: var(--read-cite-bg); border-left: 2px solid var(--read-rule); color: var(--read-text-soft); }
.cpc-voice em { font-style: italic; }
@media (max-width: 720px) { .cpc-dual-phrase { grid-template-columns: 1fr; } }

.cpc-lesson {
  margin: 8px 0;
  font-size: 13px;
  color: var(--read-text);
  line-height: 1.6;
}

.cpc-figures {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 8px;
  margin-top: 10px;
}
.figure-card {
  background: var(--read-surface-elevated);
  border-radius: 5px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
}
.figure-card header h6 {
  margin: 0;
  font-size: 13px;
  color: var(--read-heading);
}
.figure-card .fc-zh { font-size: 11px; color: var(--read-text-dim); font-weight: normal; }
.figure-card .fc-era { display: block; font-size: 10.5px; color: var(--read-text-dim); margin-top: 2px; }
.figure-card .fc-title {
  margin: 4px 0;
  font-size: 11px;
  color: var(--read-jade-soft);
}
.figure-card .fc-lesson {
  margin: 4px 0 0;
  font-size: 11.5px;
  color: var(--read-text-soft);
  line-height: 1.5;
}

.cpc-warning {
  margin: 10px 0 4px;
  padding: 7px 10px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-rule);
  font-size: 11.5px;
  color: var(--read-han);
  line-height: 1.5;
  border-radius: 0 3px 3px 0;
}

.cpc-source { margin-top: 8px; font-size: 11px; }
.cpc-source summary { cursor: pointer; color: var(--read-text-dim); }
.cpc-source ul { margin: 4px 0 0 16px; padding: 0; }
.cpc-source li { color: var(--read-text-soft); margin: 2px 0; }

.case-paradigm-note {
  margin: 12px 0 0;
  padding: 8px 12px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-rule);
  font-size: 12px;
  color: var(--read-text-soft);
  line-height: 1.6;
  font-style: italic;
}
.case-loading, .case-empty {
  font-size: 12.5px;
  color: var(--read-text-dim);
  font-style: italic;
  margin: 12px 0;
  padding: 8px 12px;
  background: var(--read-overlay-subtle);
  border-radius: 4px;
}
</style>
