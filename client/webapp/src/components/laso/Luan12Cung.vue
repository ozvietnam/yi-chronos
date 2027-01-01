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
        :data-tag="interpretation.chart_summary.total_polarity_score >= 35 ? 'fav' :
                   interpretation.chart_summary.total_polarity_score <= 13 ? 'cha' : 'mid'">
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
        <!-- Tầng 1 (mở sẵn): tóm gọn đời thường + khe tự soi -->
        <div v-if="expandedPalace === r.palace_name && r.ngu_uan" class="ngu-uan-block" @click.stop>
          <h6 class="nu-title">Hiểu mình trong mảng {{ r.palace_name }}</h6>
          <div class="nu-summary">
            <p v-if="r.ngu_uan.goc_tham || r.ngu_uan.boi_canh" class="nu-goctham">
              <span class="nu-lbl">Nếp quen dễ vướng</span>
              {{ r.ngu_uan.goc_tham || r.ngu_uan.boi_canh }}
            </p>
            <p v-if="nuDuongRa(r.ngu_uan)" class="nu-duongra">
              <span class="nu-lbl nu-lbl-out">Một việc nhỏ để nhẹ lòng</span>
              {{ nuDuongRa(r.ngu_uan) }}
            </p>
          </div>
          <p v-if="r.ngu_uan.cau_hoi_tu_soi" class="nu-cauhoi">Tự soi: {{ r.ngu_uan.cau_hoi_tu_soi }}</p>
        </div>

        <!-- Tầng 2 (mặc định đóng): nền năng lượng sao–cung -->
        <details v-if="expandedPalace === r.palace_name && r.ngu_hanh && r.ngu_hanh.length"
                 class="l12-tier l12-t2" @click.stop>
          <summary>Vì sao nền năng lượng vận hành như vậy?</summary>
          <div class="ngu-hanh-block">
            <div v-for="nh in r.ngu_hanh" :key="nh.sao" class="nh-row">
              <div class="nh-badges">
                <span class="nh-badge" :data-hanh="nh.hanh_sao">
                  {{ nh.sao }} · {{ nh.am_duong_sao }} {{ nh.hanh_sao }}<template v-if="nh.hanh_phu"> /{{ nh.hanh_phu }}</template>
                </span>
                <span class="nh-arrow">{{ nh.quan_he.arrow }}</span>
                <span class="nh-badge" :data-hanh="nh.hanh_cung">
                  đất {{ nh.cung_chi }} · {{ nh.am_duong_cung }} {{ nh.hanh_cung }}
                </span>
                <span v-if="nh.hoa_khi" class="nh-hoakhi">khí gốc: {{ nh.hoa_khi }}</span>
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
        </details>

        <!-- Tầng 3 (mặc định đóng): Ngăn kéo học thuật & sách cổ -->
        <details v-if="expandedPalace === r.palace_name
                       && (r.ngu_uan
                           || cungReading?.palaces?.[r.palace_name]?.q1_passages?.length
                           || cungReading?.palaces?.[r.palace_name]?.q3_passages?.length)"
                 class="l12-tier l12-t3" @click.stop>
          <summary>📜 Xem nguyên văn sách cổ &amp; số trang</summary>
          <div class="l12-tier-body">
            <p v-if="r.ngu_uan?.sao_dinh_vi?.length" class="nu-more">
              Chân dung học thuật 8 lớp:
              <button
                v-for="sv in (r.ngu_uan.sao_dinh_vi || [])"
                :key="'lib' + sv.sao"
                type="button"
                class="nu-more-btn"
                @click.stop="emit('mo-thu-vien', sv.sao)"
              >📖 {{ sv.sao }}</button>
            </p>
            <p v-if="r.ngu_uan?.nhac_paradigm" class="nu-nhac">{{ r.ngu_uan.nhac_paradigm }}</p>
            <p v-if="cungReading?.palaces?.[r.palace_name]?.q1_passages?.length
                     || cungReading?.palaces?.[r.palace_name]?.q3_passages?.length"
               class="cung-lib-link">
              📚 Kiến thức gốc cung này (Phú Thái Vi · nghĩa sao×cung) —
              <button type="button" class="cung-lib-btn" @click="emit('mo-phu')">đọc trong Thư viện →</button>
            </p>
          </div>
        </details>
      </li>
    </ul>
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

/* ── Interpretation list ─────────────────────────────────────────────── */
.interp-summary {
  font-weight: 400;
  font-size: 12px;
  letter-spacing: 0;
  text-transform: none;
  margin-left: 8px;
}
.interp-summary[data-tag="fav"] { color: var(--read-green); }
.interp-summary[data-tag="cha"] { color: var(--read-vermilion-text); }
.interp-summary[data-tag="mid"] { color: var(--read-text-dim); }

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
  background: var(--read-overlay-subtle);
}
.ic.favorable { color: var(--read-green); background: var(--read-note-bg); }
.ic.mixed { color: var(--read-han); background: var(--read-cite-bg); }
.ic.challenging { color: var(--read-vermilion-text); background: var(--read-vermilion-soft); }
.ic.empty { color: var(--read-text-dim); }
.ic b { font-weight: 700; }

.interp-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; }
.interp-row {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 8px 12px;
  cursor: pointer;
  transition: background 0.15s var(--ease-out-quart);
}
.interp-row:hover { background: var(--read-overlay-hover); }
.interp-row.tag-favorable { border-left: 3px solid var(--read-jade); }
.interp-row.tag-mixed { border-left: 3px solid var(--read-rule); }
.interp-row.tag-challenging { border-left: 3px solid var(--read-vermilion); }
.interp-row.tag-empty { border-left: 3px solid var(--read-border-strong); }
.interp-row header {
  display: flex;
  align-items: baseline;
  gap: 8px;
  flex-wrap: wrap;
}
.interp-row header strong {
  font-size: 13px;
  color: var(--read-heading);
}
.interp-row header small {
  font-size: 11px;
  color: var(--read-text-dim);
}
.interp-verdict {
  font-size: 10.5px;
  padding: 1px 7px;
  border-radius: 2px;
  background: var(--read-overlay-subtle);
  color: var(--read-text-soft);
  font-weight: 600;
}
.tag-favorable .interp-verdict { color: var(--read-green); background: var(--read-note-bg); }
.tag-mixed .interp-verdict { color: var(--read-han); background: var(--read-cite-bg); }
.tag-challenging .interp-verdict { color: var(--read-vermilion-text); background: var(--read-vermilion-soft); }
.interp-stars {
  margin-left: auto;
  font-style: italic;
}
.interp-reading {
  margin: 4px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text-soft);
}
.interp-paradigm-note {
  margin: 6px 0 10px 0;
  font-size: 12px;
  line-height: 1.5;
  font-style: italic;
  color: var(--read-text-dim);
  border-left: 2px solid var(--read-rule);
  padding-left: 8px;
}
/* ── ⚛ Khối nền Âm Dương Ngũ Hành (sinh khắc sao↔cung) ── */
.ngu-hanh-block {
  margin-top: 10px;
  padding: 9px 12px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  cursor: default;
}
.nh-row + .nh-row { margin-top: 8px; padding-top: 8px; border-top: 1px dashed var(--read-border); }
.nh-badges { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
.nh-badge {
  font-size: 11.5px;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  color: var(--read-text);
}
/* Màu 5 hành — khoáng sắc Đông phương, đủ tương phản 3 cảnh đọc */
.nh-badge[data-hanh="mộc"] { border-color: var(--hanh-moc); color: var(--hanh-moc); }
.nh-badge[data-hanh="hỏa"] { border-color: var(--hanh-hoa); color: var(--hanh-hoa); }
.nh-badge[data-hanh="thổ"] { border-color: var(--hanh-tho); color: var(--hanh-tho); }
.nh-badge[data-hanh="kim"] { border-color: var(--hanh-kim); color: var(--hanh-kim); }
.nh-badge[data-hanh="thủy"] { border-color: var(--hanh-thuy); color: var(--hanh-thuy); }
.nh-arrow { font-size: 11.5px; color: var(--read-text-dim); }
.nh-hoakhi {
  font-size: 11px;
  font-style: italic;
  color: var(--read-han);
}
.nh-nhandinh {
  margin: 6px 0 0 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text);
}
.nh-lech {
  margin: 5px 0 0 0;
  font-size: 11.5px;
  font-style: italic;
  line-height: 1.5;
  color: var(--read-text-dim);
}
.nh-hoagiai {
  margin: 6px 0 0 0;
  padding: 6px 9px;
  font-size: 12px;
  line-height: 1.55;
  border-left: 2px solid var(--read-jade);
  background: var(--read-note-bg);
  border-radius: 4px;
  color: var(--read-text-soft);
}
.nh-hoagiai b { color: var(--read-heading); }
.nh-hg-mota { display: block; margin-top: 2px; font-size: 11px; color: var(--read-text-dim); }
/* ── ☸ Khối Quán chiếu Ngũ Uẩn (Tử Vi Bôn Ba) — TÁCH LỚP 8 lớp ── */
.ngu-uan-block {
  margin-top: 10px;
  padding: 10px 12px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  cursor: default;
  color: var(--read-text);
}
.nu-title {
  margin: 0 0 8px 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-han);
  letter-spacing: 0.02em;
}
.nu-title small {
  font-weight: 400;
  color: var(--read-text-faint);
  margin-left: 6px;
}

/* TÓM GỌN — nổi bật, luôn hiện (gốc tham + 1 dòng hướng tu tập) */
.nu-summary {
  margin: 0 0 8px 0;
  padding: 8px 10px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-cite-accent);
  border-radius: 4px;
}
.nu-goctham, .nu-duongra {
  margin: 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-text);
}
.nu-duongra { margin-top: 5px; }
.nu-lbl {
  display: inline-block;
  font-size: calc(10.5px * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
  margin-right: 6px;
}
.nu-lbl-out { color: var(--read-note-accent); }

/* LỚP bung — <details> */
.nu-cauhoi {
  margin: 5px 0 0 0;
  font-size: calc(12px * var(--reading-scale, 1));
  line-height: 1.55;
  font-style: italic;
  color: var(--read-text);
  border-left: 2px solid var(--read-rule);
  padding-left: 8px;
}
.nu-nhac {
  margin: 8px 0 0 0;
  font-size: calc(11.5px * var(--reading-scale, 1));
  font-style: italic;
  color: var(--read-text-faint);
}
.nu-more {
  margin: 6px 0 0 0;
  font-size: calc(12.5px * var(--reading-scale, 1));
  color: var(--read-text-dim);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.nu-more-btn {
  font-size: calc(12.5px * var(--reading-scale, 1));
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: transparent;
  color: var(--read-link);
  cursor: pointer;
}
.nu-more-btn:hover {
  background: var(--read-overlay-hover);
}
/* Nút nối kiến thức nền → Thư viện (thay tường trích sách Q1/Q3 cũ) */
.cung-lib-link { margin: 8px 0 0; font-size: 12px; color: var(--read-text-dim); }
.cung-lib-btn { background: none; border: none; padding: 0; cursor: pointer;
  color: var(--read-link); font-size: 12px; font-weight: 600; text-decoration: underline; }
.cung-lib-btn:hover { color: var(--read-heading); }
.l12-tier {
  margin-top: 8px;
  padding-top: 6px;
  border-top: 1px dashed var(--read-border);
  cursor: default;
}
.l12-tier > summary {
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  color: var(--read-text-soft);
}
.l12-tier > summary:hover { color: var(--read-han); }
.l12-tier-body { margin-top: 6px; }
</style>
