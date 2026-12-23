<script setup>
/** Luận mười hai cung: mỗi cung một dòng, bấm thì mở nền ngũ hành và phần tự soi. Nghĩa chung của sao nằm ở Thư viện. */
import { ref } from "vue";
import { hoiTheoNguoi, khoaNguoi, useTheoLaSo } from "./useTheoLaSo.js";

const props = defineProps({ laSo: { type: Object, required: true }, interpretation: { type: Object, default: null } });
const emit = defineEmits(["mo-thu-vien", "mo-phu"]);

const expandedPalace = ref(null);
const { ketQua: cungReading } = useTheoLaSo(() => props.laSo, async () => {
  if (!khoaNguoi()) return null;
  const luu = await fetch(`/api/tu-vi/analyze/${encodeURIComponent(khoaNguoi())}/cung_reading`).then((r) => r.json());
  return luu.status === "ok" ? luu : hoiTheoNguoi("/api/tu-vi/analyze/cung_reading");
});

// ☸ Ngũ Uẩn — chọn 1 dòng "hướng tu tập" cho phần tóm gọn (v3 duong_ra → fallback v2)
function nuDuongRa(nu) {
  if (!nu) return "";
  if (nu.duong_ra) return nu.duong_ra;
  if ((nu.can_de_phat_huy || []).length) return nu.can_de_phat_huy.join(" ");
  return nu.nhac_paradigm || "";
}
</script>

<template>
  <!-- ── Interpretation — 12 cung readings ───────────────────── -->
  <template v-if="interpretation">
    <h4 class="section-h">
      Luận giải 12 cung
      <small class="interp-summary"
        :data-tag="interpretation.chart_summary.total_polarity_score >= 5 ? 'fav' :
                   interpretation.chart_summary.total_polarity_score <= -5 ? 'cha' : 'mid'">
        · {{ interpretation.chart_summary.verdict }}
      </small>
    </h4>
    <div class="interp-counts">
      <span class="ic favorable">⬆ Bối cảnh thuận: <b>{{ interpretation.chart_summary.favorable_palaces }}</b></span>
      <span class="ic mixed">⇆ Đan xen: <b>{{ interpretation.chart_summary.mixed_palaces }}</b></span>
      <span class="ic challenging">⬇ Bài khó: <b>{{ interpretation.chart_summary.challenging_palaces }}</b></span>
      <span class="ic empty">○ Bối cảnh mở: <b>{{ interpretation.chart_summary.empty_palaces }}</b></span>
    </div>
    <p v-if="interpretation.paradigm_note" class="interp-paradigm-note">{{ interpretation.paradigm_note }}</p>

    <ul class="interp-list">
      <li v-for="r in interpretation.palace_readings" :key="r.palace_name"
        class="interp-row" :class="`tag-${r.polarity_tag}`"
        @click="expandedPalace = expandedPalace === r.palace_name ? null : r.palace_name">
        <header>
          <strong>{{ r.palace_name }}</strong>
          <small>@ {{ r.branch }}</small>
          <span class="interp-verdict">{{ r.polarity_tag === 'favorable' ? '✓ Thuận đà'
            : r.polarity_tag === 'challenging' ? '⚒ Bài khó'
            : r.polarity_tag === 'mixed' ? '⇆ Đan xen'
            : '○ Mở' }}</span>
          <small class="interp-stars">{{ r.chinh_tinh.join(', ') || '(không chính tinh)' }}</small>
        </header>
        <p class="interp-reading">{{ r.main_reading }}</p>
        <!-- ⚛ Nền Âm Dương Ngũ Hành — sao đứng trên đất cung (sinh khắc) -->
        <div v-if="expandedPalace === r.palace_name && r.ngu_hanh && r.ngu_hanh.length"
             class="ngu-hanh-block" @click.stop>
          <div v-for="nh in r.ngu_hanh" :key="nh.sao" class="nh-row">
            <div class="nh-badges">
              <span class="nh-badge" :data-hanh="nh.hanh_sao">
                {{ nh.sao }} · {{ nh.am_duong_sao }} {{ nh.hanh_sao }}<template v-if="nh.hanh_phu"> /{{ nh.hanh_phu }}</template>
              </span>
              <span class="nh-arrow">{{ nh.quan_he.arrow }}</span>
              <span class="nh-badge" :data-hanh="nh.hanh_cung">
                đất {{ nh.cung_chi }} · {{ nh.am_duong_cung }} {{ nh.hanh_cung }}
              </span>
              <span v-if="nh.hoa_khi" class="nh-hoakhi">hóa khí: {{ nh.hoa_khi }}</span>
            </div>
            <p class="nh-nhandinh">{{ nh.nhan_dinh }}</p>
            <p v-if="nh.ghi_chu_lech" class="nh-lech">⚖ {{ nh.ghi_chu_lech }}</p>
            <p v-if="nh.hoa_giai" class="nh-hoagiai">
              🌿 Lối cân bằng — chế: <b :data-hanh="nh.hoa_giai.che">{{ nh.hoa_giai.che }}</b> ·
              hóa (thông quan): <b :data-hanh="nh.hoa_giai.hoa">{{ nh.hoa_giai.hoa }}</b>.
              <span class="nh-hg-mota">Thế khắc không bế tắc — để ý sao/cung mang hai hành này làm đòn bẩy cân bằng.</span>
            </p>
          </div>
        </div>
        <!-- ☸ Quán chiếu Ngũ Uẩn — TÁCH LỚP (v3 8 lớp): tóm gọn nổi, chi tiết bung -->
        <div v-if="expandedPalace === r.palace_name && r.ngu_uan" class="ngu-uan-block" @click.stop>
          <h6 class="nu-title">☸ Quán chiếu Ngũ Uẩn <small>{{ r.ngu_uan.school }}</small></h6>

          <!-- TÓM GỌN (mặc định hiện): Gốc Tham + 1 dòng hướng tu tập -->
          <div class="nu-summary">
            <p v-if="r.ngu_uan.goc_tham || r.ngu_uan.boi_canh" class="nu-goctham">
              <span class="nu-lbl">Gốc tham</span>
              {{ r.ngu_uan.goc_tham || r.ngu_uan.boi_canh }}
            </p>
            <p v-if="nuDuongRa(r.ngu_uan)" class="nu-duongra">
              <span class="nu-lbl nu-lbl-out">Hướng tu tập</span>
              {{ nuDuongRa(r.ngu_uan) }}
            </p>
          </div>

          <!-- Chi tiết 8 lớp DỒN VỀ thư viện (feedback Anh 2026-07-01: lá số
               nhiều chữ nhỏ nhiều chiều đọc mệt — cung chỉ giữ tóm gọn) -->
          <p class="nu-more">
            ☸ Chân dung đầy đủ 8 lớp:
            <button
              v-for="sv in (r.ngu_uan.sao_dinh_vi || [])"
              :key="'lib' + sv.sao"
              type="button"
              class="nu-more-btn"
              @click.stop="emit('mo-thu-vien', sv.sao)"
            >📖 {{ sv.sao }}</button>
          </p>

          <p v-if="r.ngu_uan.cau_hoi_tu_soi" class="nu-cauhoi">Tự soi: {{ r.ngu_uan.cau_hoi_tu_soi }}</p>
          <p class="nu-nhac">{{ r.ngu_uan.nhac_paradigm }}</p>
        </div>
        <!-- star_details (nghĩa sao chung) + ảnh context DỜI SANG THƯ VIỆN
             (Anh chốt 2026-07-03 "làm triệt để": bung-cung chỉ giữ chân dung Ngũ Uẩn
             RIÊNG của lá số + nút nối; nghĩa sao chung + ảnh xem ở Thư viện sao.) -->
        <!-- Kiến thức nền (trích Phú Thái Vi / sao×cung) DỜI SANG THƯ VIỆN. -->
        <p v-if="expandedPalace === r.palace_name
                 && (cungReading?.palaces?.[r.palace_name]?.q1_passages?.length
                     || cungReading?.palaces?.[r.palace_name]?.q3_passages?.length)"
           class="cung-lib-link" @click.stop>
          📚 Kiến thức gốc cung này (Phú Thái Vi · nghĩa sao×cung) —
          <button type="button" class="cung-lib-btn" @click="emit('mo-phu')">đọc trong Thư viện →</button>
        </p>
      </li>
    </ul>
  </template>
</template>

<style scoped>
/* ── Đại Vận strip ───────────────────────────────────────────────────── */
.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--text-muted, rgba(230, 238, 245, 0.55));
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}

/* ── Interpretation list ─────────────────────────────────────────────── */
.interp-summary {
  font-weight: 400;
  font-size: 12px;
  letter-spacing: 0;
  text-transform: none;
  margin-left: 8px;
}
.interp-summary[data-tag="fav"] { color: #88d39e; }
.interp-summary[data-tag="cha"] { color: #f5b08c; }
.interp-summary[data-tag="mid"] { color: var(--text-muted, rgba(230, 238, 245, 0.55)); }

.interp-counts {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-bottom: 8px;
}
.ic {
  font-size: 11px;
  padding: 3px 9px;
  border-radius: 3px;
  background: rgba(255, 255, 255, 0.04);
}
.ic.favorable { color: #88d39e; background: rgba(90, 176, 122, 0.08); }
.ic.mixed { color: #c0a878; background: rgba(192, 168, 120, 0.08); }
.ic.challenging { color: #f5b08c; background: rgba(214, 90, 74, 0.08); }
.ic.empty { color: var(--text-muted, rgba(230, 238, 245, 0.5)); }
.ic b { font-weight: 700; }

.interp-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; }
.interp-row {
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid var(--border-soft, rgba(255, 255, 255, 0.08));
  border-radius: 6px;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.15s;
}
.interp-row:hover { background: rgba(255, 255, 255, 0.06); }
.interp-row.tag-favorable { border-left: 3px solid #5ab07a; }
.interp-row.tag-mixed { border-left: 3px solid #c0a878; }
.interp-row.tag-challenging { border-left: 3px solid #d65a4a; }
.interp-row.tag-empty { border-left: 3px solid rgba(255, 255, 255, 0.15); }
.interp-row header {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.interp-row header strong {
  font-size: 13px;
  color: var(--accent-gold-soft, #f5e6b1);
}
.interp-row header small {
  font-size: 11px;
  color: var(--text-muted, rgba(230, 238, 245, 0.5));
}
.interp-verdict {
  font-size: 10.5px;
  padding: 1px 7px;
  border-radius: 2px;
  background: rgba(255, 255, 255, 0.04);
  font-weight: 600;
}
.tag-favorable .interp-verdict { color: #88d39e; background: rgba(90, 176, 122, 0.12); }
.tag-mixed .interp-verdict { color: #c0a878; background: rgba(192, 168, 120, 0.12); }
.tag-challenging .interp-verdict { color: #f5b08c; background: rgba(214, 90, 74, 0.12); }
.interp-stars {
  margin-left: auto;
  font-style: italic;
}
.interp-reading {
  margin: 4px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--text-secondary, rgba(230, 238, 245, 0.78));
}
.interp-paradigm-note {
  margin: 6px 0 10px 0;
  font-size: 12px;
  line-height: 1.5;
  font-style: italic;
  color: var(--text-secondary, rgba(230, 238, 245, 0.66));
  border-left: 2px solid rgba(232, 201, 90, 0.35);
  padding-left: 8px;
}
/* ── ⚛ Khối nền Âm Dương Ngũ Hành (sinh khắc sao↔cung) ── */
.ngu-hanh-block {
  margin-top: 10px;
  padding: 9px 12px;
  background: rgba(0, 0, 0, 0.18);
  border: 1px solid var(--border-soft, rgba(255, 255, 255, 0.1));
  border-radius: 6px;
  cursor: default;
}
.nh-row + .nh-row { margin-top: 8px; padding-top: 8px; border-top: 1px dashed rgba(255,255,255,0.08); }
.nh-badges { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.nh-badge {
  font-size: 11.5px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  color: var(--text-primary, rgba(230, 238, 245, 0.9));
}
/* Màu 5 hành — theo bảng màu truyền thống, đủ tương phản nền tối */
.nh-badge[data-hanh="mộc"] { border-color: rgba(90, 176, 122, 0.55); color: #8fd6a6; }
.nh-badge[data-hanh="hỏa"] { border-color: rgba(214, 90, 74, 0.55); color: #f5a08c; }
.nh-badge[data-hanh="thổ"] { border-color: rgba(192, 168, 120, 0.6); color: #d9c08e; }
.nh-badge[data-hanh="kim"] { border-color: rgba(220, 220, 230, 0.45); color: #e3e6ee; }
.nh-badge[data-hanh="thủy"] { border-color: rgba(110, 160, 220, 0.55); color: #9cc3f0; }
.nh-arrow { font-size: 11.5px; color: var(--text-secondary, rgba(230, 238, 245, 0.65)); }
.nh-hoakhi {
  font-size: 11px;
  font-style: italic;
  color: var(--accent-gold, #e8c95a);
  opacity: 0.85;
}
.nh-nhandinh {
  margin: 6px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--text-secondary, rgba(230, 238, 245, 0.8));
}
.nh-lech {
  margin: 5px 0 0 0;
  font-size: 11.5px;
  font-style: italic;
  line-height: 1.5;
  color: var(--text-secondary, rgba(230, 238, 245, 0.6));
}
.nh-hoagiai {
  margin: 6px 0 0 0;
  padding: 6px 9px;
  font-size: 12px;
  line-height: 1.55;
  border-left: 2px solid var(--accent-gold, #5ab07a);
  background: rgba(90, 176, 122, 0.08);
  border-radius: 4px;
  color: var(--text-secondary, rgba(230, 238, 245, 0.82));
}
.nh-hoagiai b { color: var(--text-primary, rgba(230, 238, 245, 0.95)); }
.nh-hg-mota { display: block; margin-top: 2px; font-size: 11px; opacity: 0.8; }
/* ── ☸ Khối Quán chiếu Ngũ Uẩn (Tử Vi Bôn Ba) — TÁCH LỚP 8 lớp ── */
.ngu-uan-block {
  margin-top: 10px;
  padding: 10px 12px;
  background: var(--read-bg-soft, rgba(0, 0, 0, 0.22));
  border: 1px solid var(--read-border, rgba(232, 201, 90, 0.18));
  border-radius: 6px;
  cursor: default;
  color: var(--read-text, rgba(230, 238, 245, 0.9));
}
.nu-title {
  margin: 0 0 8px 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-han, #e8c95a);
  letter-spacing: 0.02em;
}
.nu-title small {
  font-weight: 400;
  color: var(--read-text-faint, rgba(230, 238, 245, 0.55));
  margin-left: 6px;
}

/* TÓM GỌN — nổi bật, luôn hiện (gốc tham + 1 dòng hướng tu tập) */
.nu-summary {
  margin: 0 0 8px 0;
  padding: 8px 10px;
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.10));
  border-left: 2px solid var(--read-cite-accent, #d9b977);
  border-radius: 4px;
}
.nu-goctham, .nu-duongra {
  margin: 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-text, rgba(230, 238, 245, 0.9));
}
.nu-duongra { margin-top: 5px; }
.nu-lbl {
  display: inline-block;
  font-size: calc(10.5px * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han, #d9b977);
  margin-right: 6px;
}
.nu-lbl-out { color: var(--read-note-accent, #a9c8a0); }

/* LỚP bung — <details> */
.nu-cauhoi {
  margin: 5px 0 0 0;
  font-size: calc(12px * var(--reading-scale, 1));
  line-height: 1.55;
}
.nu-cauhoi {
  font-style: italic;
  color: var(--read-text, rgba(230, 238, 245, 0.85));
  border-left: 2px solid var(--read-rule, rgba(232, 201, 90, 0.4));
  padding-left: 8px;
}
.nu-nhac {
  margin: 8px 0 0 0;
  font-size: calc(11.5px * var(--reading-scale, 1));
  font-style: italic;
  color: var(--read-text-faint, rgba(230, 238, 245, 0.55));
}
.nu-more {
  margin: 6px 0 0 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-text-muted, rgba(230, 238, 245, 0.7));
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.nu-more-btn {
  font-size: calc(12.5px * var(--reading-scale, 1));
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(230, 238, 245, 0.25));
  background: transparent;
  color: var(--read-accent, #7ec8e3);
  cursor: pointer;
}
.nu-more-btn:hover {
  border-color: var(--read-accent, #7ec8e3);
}
/* Nút nối kiến thức nền → Thư viện (thay tường trích sách Q1/Q3 cũ) */
.cung-lib-link { margin: 8px 0 0; font-size: 12px; color: rgba(230,238,245,0.6); }
.cung-lib-btn { background: none; border: none; padding: 0; cursor: pointer;
  color: #8fb0d0; font-size: 12px; font-weight: 600; text-decoration: underline; }
.cung-lib-btn:hover { color: #b9d3ea; }
</style>
