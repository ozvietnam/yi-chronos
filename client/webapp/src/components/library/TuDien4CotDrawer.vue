<script setup>
/**
 * TuDien4CotDrawer — Ngăn kéo thu gọn trình bày Từ điển cổ thư 4 cột ngay trong sách đang đọc.
 * Toàn bộ dữ liệu đã được lọc đúng trường phái từ máy chủ để tránh trộn nghĩa đồng danh.
 */
import { computed } from "vue";

const props = defineProps({
  terms: {
    type: Array,
    default: () => [],
  },
  warnings: {
    type: Array,
    default: () => [],
  },
  subjectLabel: {
    type: String,
    default: "",
  },
});

const hasData = computed(() => props.terms.length > 0 || props.warnings.length > 0);

const SCHOOL_LABELS = {
  chu_dich: "Chu Dịch",
  dich_hoc: "Dịch học",
  tu_vi: "Tử Vi Đẩu Số",
  bat_tu: "Bát Tự",
  tu_binh: "Tử Bình",
  mai_hoa: "Mai Hoa",
  luc_hao: "Lục Hào",
  ky_mon: "Kỳ Môn Độn Giáp",
  dai_luc_nham: "Đại Lục Nhâm",
  thai_at: "Thái Ất Thần Số",
  ha_lac: "Hà Lạc",
  hoang_cuc: "Hoàng Cực Kinh Thế",
  thiet_ban: "Thiết Bản Thần Số",
  phong_thuy: "Phong Thủy",
  trach_nhat: "Trạch Nhật",
  dong_y_van_khi: "Đông Y · Ngũ Vận Lục Khí",
  nhan_tuong_hoc: "Nhân Tướng Học",
  than_so: "Thần Số học",
};

function schoolNames(tags) {
  if (!Array.isArray(tags) || !tags.length) return "Đa phái";
  return tags.map((t) => SCHOOL_LABELS[t] || t).join(" · ");
}
</script>

<template>
  <details class="td4" :data-count="terms.length">
    <summary class="td4-summary">
      <span>Từ điển cổ thư 4 cột trong sách này</span>
      <span class="td4-count">{{ terms.length }} mục</span>
      <span v-if="warnings.length" class="td4-warn-pill">
        {{ warnings.length }} lưu ý đồng danh
      </span>
    </summary>

    <div class="td4-panel">
      <p v-if="!hasData" class="td4-empty">
        Chưa ghi nhận thuật ngữ từ điển cổ thư 4 cột khớp với trường phái của cuốn sách này.
      </p>

      <template v-else>
        <p v-if="subjectLabel" class="td4-scope">
          Đang cô lập theo kệ môn <strong>{{ subjectLabel }}</strong> để tránh trộn nghĩa thuật ngữ đồng danh giữa các trường phái.
        </p>

        <section v-if="warnings.length" class="td4-warnings" aria-label="Phân giới đồng danh đa phái">
          <h4>Phân giới đồng danh dễ nhầm giữa các trường phái</h4>
          <ul>
            <li v-for="w in warnings" :key="w.pairId" class="td4-warn-item">
              <div class="td4-warn-title">{{ w.titleVi }}</div>
              <p class="td4-warn-rule"><strong>Ranh giới:</strong> {{ w.boundaryRuleVi }}</p>
              <p class="td4-warn-forbid"><strong>Tránh nhầm:</strong> {{ w.forbiddenConfusionVi }}</p>
              <div class="td4-warn-compare">
                <span>
                  <strong>{{ schoolNames(w.currentSchool?.schoolTags) }}:</strong>
                  {{ w.currentSchool?.domainMeaningVi }}
                </span>
                <span>
                  <strong>{{ schoolNames(w.otherSchool?.schoolTags) }}:</strong>
                  {{ w.otherSchool?.domainMeaningVi }}
                </span>
              </div>
            </li>
          </ul>
        </section>

        <div v-if="terms.length" class="td4-scroll">
          <table class="td4-table">
            <thead>
              <tr>
                <th scope="col">Chữ Hán cổ &amp; câu trích gốc</th>
                <th scope="col">Hán hiện đại &amp; bẫy dễ nhầm</th>
                <th scope="col">Âm Hán-Việt &amp; nghĩa gọn</th>
                <th scope="col">Giải nghĩa chuyên môn &amp; phân giới đa phái</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in terms" :key="item.id">
                <td class="td4-col-han">
                  <div class="td4-glyph">
                    {{ item.hanCo?.glyphTraditional }}
                    <span
                      v-if="item.hanCo?.glyphSimplified && item.hanCo.glyphSimplified !== item.hanCo?.glyphTraditional"
                      class="td4-glyph-simp"
                    >
                      ({{ item.hanCo.glyphSimplified }})
                    </span>
                  </div>
                  <blockquote v-if="item.hanCo?.sourceQuote" class="td4-quote">
                    {{ item.hanCo.sourceQuote }}
                  </blockquote>
                  <small v-if="item.hanCo?.sourceOrigin" class="td4-origin">
                    Nguồn: {{ item.hanCo.sourceOrigin }}
                  </small>
                </td>
                <td class="td4-col-modern">
                  <div v-if="item.hanThuong?.modernMandarin">{{ item.hanThuong.modernMandarin }}</div>
                  <p v-if="item.hanThuong?.modernFalseFriendZh" class="td4-false-zh">
                    <strong>Bẫy chữ:</strong> {{ item.hanThuong.modernFalseFriendZh }}
                  </p>
                </td>
                <td class="td4-col-vi">
                  <div class="td4-hanviet">{{ item.viet?.hanViet }}</div>
                  <div v-if="item.viet?.thuanVietNgan" class="td4-short">{{ item.viet.thuanVietNgan }}</div>
                  <div class="td4-tags">{{ schoolNames(item.schoolTags) }}</div>
                  <span v-if="item.homonymWarning" class="td4-warn-pill">Đồng danh đa phái</span>
                </td>
                <td class="td4-col-meaning">
                  <p v-if="item.vietGiaiNghia?.domainMeaningVi">{{ item.vietGiaiNghia.domainMeaningVi }}</p>
                  <p v-if="item.vietGiaiNghia?.falseFriendVi" class="td4-note">
                    <strong>Tránh hiểu sai:</strong> {{ item.vietGiaiNghia.falseFriendVi }}
                  </p>
                  <p v-if="item.vietGiaiNghia?.modernMechanismBridgeVi" class="td4-note">
                    <strong>Liên hệ cơ chế:</strong> {{ item.vietGiaiNghia.modernMechanismBridgeVi }}
                  </p>
                  <p v-if="item.homonymWarning" class="td4-homonym-inline">
                    <strong>Khác với {{ schoolNames(item.homonymWarning.otherSchoolTags) }}:</strong>
                    {{ item.homonymWarning.boundaryRuleVi }}
                  </p>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </template>
    </div>
  </details>
</template>

<style scoped>
.td4 {
  margin: 0 0 0.9rem;
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  border-radius: 8px;
  background: var(--read-bg-soft, rgba(36, 29, 22, 0.9));
  color: var(--read-text, #e9dcc6);
}
.td4-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem 0.6rem;
  padding: 0.65rem 0.85rem;
  cursor: pointer;
  font-weight: 600;
  color: var(--read-heading, #f3e6c8);
  font-size: calc(0.9rem * var(--reading-scale, 1));
  list-style: none;
}
.td4-summary::-webkit-details-marker {
  display: none;
}
.td4-summary::before {
  content: "▸";
  color: var(--read-rule, #c9a14a);
  font-size: 0.95em;
}
.td4[open] > .td4-summary::before {
  content: "▾";
}
.td4-count {
  font-size: calc(0.76rem * var(--reading-scale, 1));
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.14));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  color: var(--read-han, #d9b977);
  font-weight: 500;
}
.td4-warn-pill {
  display: inline-block;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  padding: 0.1rem 0.45rem;
  border-radius: 999px;
  background: var(--read-note-bg, rgba(141, 178, 148, 0.14));
  border: 1px solid var(--read-note-accent, #a9c8a0);
  color: var(--read-note-accent, #a9c8a0);
  font-weight: 500;
}
.td4-panel {
  border-top: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  padding: 0.75rem 0.85rem;
}
.td4-empty,
.td4-scope {
  margin: 0 0 0.7rem;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-text-dim, rgba(233, 220, 198, 0.76));
  line-height: 1.55;
}
.td4-warnings {
  margin-bottom: 0.85rem;
  padding: 0.65rem 0.75rem;
  border-left: 3px solid var(--read-cite-accent, #d9b977);
  border-radius: 6px;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
}
.td4-warnings h4 {
  margin: 0 0 0.45rem;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-heading, #f3e6c8);
}
.td4-warnings ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
}
.td4-warn-item {
  font-size: calc(0.82rem * var(--reading-scale, 1));
  line-height: 1.5;
}
.td4-warn-title {
  font-weight: 600;
  color: var(--read-han, #d9b977);
}
.td4-warn-rule,
.td4-warn-forbid {
  margin: 0.18rem 0;
  color: var(--read-text, #e9dcc6);
}
.td4-warn-compare {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.4rem 0.75rem;
  margin-top: 0.25rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.8));
}
.td4-scroll {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}
.td4-table {
  width: 100%;
  min-width: 760px;
  border-collapse: collapse;
  font-size: calc(0.83rem * var(--reading-scale, 1));
  line-height: 1.55;
}
.td4-table th,
.td4-table td {
  padding: 0.6rem 0.65rem;
  text-align: left;
  vertical-align: top;
  border-top: 1px solid var(--read-border, rgba(201, 161, 74, 0.2));
}
.td4-table thead th {
  border-top: 0;
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
  background: var(--read-surface, rgba(34, 27, 20, 0.95));
  font-size: calc(0.8rem * var(--reading-scale, 1));
}
.td4-glyph {
  font-size: calc(1.06rem * var(--reading-scale, 1));
  color: var(--read-han, #d9b977);
  font-weight: 600;
}
.td4-glyph-simp {
  font-size: 0.84em;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.75));
  font-weight: 400;
}
.td4-quote {
  margin: 0.3rem 0;
  padding: 0.2rem 0.45rem;
  border-left: 2px solid var(--read-rule, #c9a14a);
  color: var(--read-text-dim, rgba(233, 220, 198, 0.82));
  font-size: calc(0.8rem * var(--reading-scale, 1));
}
.td4-origin {
  display: block;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.58));
  font-size: calc(0.75rem * var(--reading-scale, 1));
}
.td4-false-zh,
.td4-note,
.td4-homonym-inline {
  margin: 0.3rem 0 0;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.82));
  font-size: calc(0.8rem * var(--reading-scale, 1));
}
.td4-hanviet {
  font-weight: 700;
  color: var(--read-heading, #f3e6c8);
}
.td4-short {
  margin-top: 0.18rem;
  color: var(--read-text, #e9dcc6);
}
.td4-tags {
  margin: 0.28rem 0 0.22rem;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-faint, rgba(233, 220, 198, 0.62));
}
.td4-col-meaning p {
  margin: 0;
}
.td4-col-meaning p + p {
  margin-top: 0.3rem;
}
</style>
