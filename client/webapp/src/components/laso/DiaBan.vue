<script setup>
/**
 * Địa bàn 4×4: mười hai cung vòng ngoài (Tỵ Ngọ Mùi Thân / Thìn…Dậu / Mão…Tuất / Dần Sửu Tý Hợi), bốn ô giữa là thông tin chung.
 * "Cơ bản" chỉ hiện chính tinh và Tứ Hóa; "Nâng cao" hiện đủ mọi lớp sao và vận.
 */
import { computed, ref } from "vue";
import AnhSao from "./AnhSao.vue";
import {
  BRANCH_ELEMENT, BRANCH_NAMES, BRANCH_TO_GRID, CHINH_TINH_HANH, ELEMENT_COLOR, HOA_COLOR, HOA_TAT, THIEN_MA_MAP,
} from "./hangSo.js";
import { useTheAnhSao } from "./theAnhSao.js";

const props = defineProps({
  laSo: { type: Object, required: true },
  luuTru: { type: Object, default: null },
  thanCu: { type: Object, default: null },
  thangAm: { type: [String, Number], default: "" },
});
const emit = defineEmits(["mo-thu-vien"]);

const cheDo = defineModel("cheDo", { type: String, default: "co_ban" });
const theDangMo = ref(null);
const { theCuaSao } = useTheAnhSao();

// Đại Vận lookup: branch_index → cycle info {start_age, end_age, cycle_index}
const dvByBranch = computed(() => {
  const out = {};
  for (const c of props.laSo.dai_van) out[c.branch_index] = c;
  return out;
});

// Thiên Mã branch index (từ năm chi)
const thienMaBranch = computed(() => {
  const idx = BRANCH_NAMES.indexOf(props.laSo.year_branch);
  return idx >= 0 ? THIEN_MA_MAP[idx] : null;
});

// ── Derived: build per-cell content (palace info + stars at that branch).
const cellByBranch = computed(() => {
  const out = {};
  for (let i = 0; i < 12; i++) {
    out[i] = {
      palace: null,
      chinh: [],
      phu: [],
      sat: [],
      q2: [],
      bacSi: [],
      tuongTinh: [],
      saoLe: [],
      khongVong: [],
      hoa: [],
      trangSinh: null,
      tieuVan: null,
      nguyetVan: null,
    };
  }

  // Palace assignment.
  for (const p of props.laSo.palaces) {
    out[p.branch_index].palace = p;
  }

  // Star → branch reverse maps.
  const stars = props.laSo.chinh_tinh;
  const phu = props.laSo.phu_tinh;
  const sat = props.laSo.sat_tinh;
  const tuhoa = props.laSo.tu_hoa;
  // Star name → hoa label
  const starHoa = {};
  for (const [hoa, star] of Object.entries(tuhoa)) {
    starHoa[star] = hoa;
  }

  const doSang = props.laSo.do_sang || {};
  for (const [name, idx] of Object.entries(stars)) {
    const hoa = starHoa[name];
    out[idx].chinh.push({ name, hoa, ds: doSang[name] || null });
  }
  for (const [name, idx] of Object.entries(phu)) {
    const hoa = starHoa[name];
    out[idx].phu.push({ name, hoa });
  }
  for (const [name, idx] of Object.entries(sat)) {
    out[idx].sat.push({ name });
  }
  // Thiên Mã (computed từ năm chi)
  if (thienMaBranch.value !== null) {
    out[thienMaBranch.value].sat.push({ name: 'Thiên Mã' });
  }

  // Q2 sao bộ — thâm nhuần Quyển 2 (12 sao Thái Tuế + 10 sao phụ)
  const thaiTueBelt = props.laSo.thai_tue_belt || {};
  for (const [name, idx] of Object.entries(thaiTueBelt)) {
    out[idx].q2.push({ name, group: "thai_tue" });
  }
  const saoQ2 = props.laSo.sao_q2 || {};
  for (const [name, idx] of Object.entries(saoQ2)) {
    out[idx].q2.push({ name, group: "phu_q2" });
  }

  // Q3 sao bộ — vòng Bác Sĩ, vòng Tướng Tinh, sao lẻ và Không Vong.
  // Các nhóm này có nhiều ảnh đang/chuẩn bị vẽ; chỉ hiện trong cung mà sao thật sự an tới.
  for (const [name, idx] of Object.entries(props.laSo.bac_si_belt || {})) {
    out[idx]?.bacSi.push({ name, group: "bac_si" });
  }
  for (const [name, idx] of Object.entries(props.laSo.tuong_tinh_belt || {})) {
    out[idx]?.tuongTinh.push({ name, group: "tuong_tinh" });
  }
  for (const [name, idx] of Object.entries(props.laSo.sao_le || {})) {
    out[idx]?.saoLe.push({ name, group: "sao_le" });
  }
  for (const idx of props.laSo.triet || []) {
    out[idx]?.khongVong.push({ name: "Triệt", group: "triet" });
  }
  for (const idx of props.laSo.tuan || []) {
    out[idx]?.khongVong.push({ name: "Tuần", group: "tuan" });
  }

  // Vòng Trường Sinh — 1 sao/cung (Trường Sinh, Mộc Dục, … Dưỡng)
  for (const [name, idx] of Object.entries(props.laSo.trang_sinh || {})) {
    if (out[idx]) out[idx].trangSinh = name;
  }
  // Năm tiểu vận (năm-chi) + nguyệt vận (tháng lưu nguyệt) — {branch_index: value}
  for (const [idx, chi] of Object.entries(props.laSo.tieu_van || {})) {
    if (out[idx]) out[idx].tieuVan = chi;
  }
  for (const [idx, month] of Object.entries(props.laSo.nguyet_van || {})) {
    if (out[idx]) out[idx].nguyetVan = month;
  }

  return out;
});

const grid = computed(() => {
  // 4x4 grid: each cell is either { type: 'palace', cell: ... } or { type: 'center' }.
  const out = Array.from({ length: 4 }, () => Array(4).fill(null));
  for (const [branchIdx, [r, c]] of Object.entries(BRANCH_TO_GRID)) {
    out[r][c] = { type: "palace", branchIndex: +branchIdx, ...cellByBranch.value[+branchIdx] };
  }
  // Center 2x2:
  out[1][1] = { type: "center-tl" };
  out[1][2] = { type: "center-tr" };
  out[2][1] = { type: "center-bl" };
  out[2][2] = { type: "center-br" };
  return out;
});
</script>

<template>
  <!-- Chế độ hiển thị địa bàn: Cơ bản (gọn) ↔ Nâng cao (đủ 9 lớp) -->
  <div class="chart-mode-bar">
    <span class="cmb-label">Địa bàn:</span>
    <div class="cmb-toggle">
      <button :class="{ on: cheDo === 'co_ban' }" @click="cheDo = 'co_ban'"
              title="Gọn: chính tinh + Tứ Hóa + Mệnh/Thân">Cơ bản</button>
      <button :class="{ on: cheDo === 'nang_cao' }" @click="cheDo = 'nang_cao'"
              title="Đủ: + độ sáng, phụ/sát tinh, Trường Sinh, tiểu/nguyệt vận, thần sát">Nâng cao</button>
    </div>
    <span class="cmb-hint">{{ cheDo === 'co_ban' ? 'chỉ 14 chính tinh + Tứ Hóa (dễ nhìn)' : 'hiện đủ mọi lớp sao & vận' }}</span>
  </div>

  <div class="laso-grid" :class="{ 'mode-co-ban': cheDo === 'co_ban' }">
    <template v-for="(row, r) in grid" :key="r">
      <div
        v-for="(cell, c) in row"
        :key="`${r}-${c}`"
        class="laso-cell"
        :class="{
          center: cell.type?.startsWith('center'),
          [`pos-${cell.branchIndex}`]: cell.type === 'palace',
          'is-menh': cell.palace?.name === 'Mệnh',
          'is-than': cell.branchIndex === laSo.than_index,
        }"
      >
        <template v-if="cell.type === 'palace'">
          <!-- Header: element chip · branch — palace name — DV age -->
          <header class="cell-head">
            <div class="cell-head-left">
              <span class="elem-chip"
                :style="{ background: ELEMENT_COLOR[BRANCH_ELEMENT[cell.branchIndex]] + '30',
                          color: ELEMENT_COLOR[BRANCH_ELEMENT[cell.branchIndex]],
                          borderColor: ELEMENT_COLOR[BRANCH_ELEMENT[cell.branchIndex]] + '60' }">
                {{ BRANCH_ELEMENT[cell.branchIndex][0] }}
              </span>
              <span class="cell-branch">
                <span v-if="cell.palace?.can" class="cell-can">{{ cell.palace.can }}</span>{{ BRANCH_NAMES[cell.branchIndex] }}
              </span>
            </div>
            <span class="cell-palace"
              :class="{ 'is-menh-label': cell.palace?.name === 'Mệnh',
                         'is-than-label': cell.branchIndex === laSo.than_index && cell.palace?.name !== 'Mệnh' }">
              {{ cell.palace?.name }}
              <span v-if="cell.palace?.name === 'Mệnh' && cell.branchIndex === laSo.than_index"> ·身</span>
            </span>
            <span v-if="dvByBranch[cell.branchIndex]" class="dv-age-badge">
              {{ dvByBranch[cell.branchIndex].start_age }}
            </span>
          </header>

          <!-- Chính tinh — lớn, có màu ngũ hành -->
          <ul class="stars chinh">
            <li v-for="s in cell.chinh" :key="s.name" class="star chinh-tinh"
                :style="{ color: ELEMENT_COLOR[CHINH_TINH_HANH[s.name]] || '#f5e6b1' }">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
              <span v-if="cheDo === 'nang_cao' && s.ds" class="ds-badge" :style="{ color: s.ds.color, borderColor: s.ds.color }"
                :title="s.ds.label">{{ s.ds.abbrev }}</span>
              <span v-if="s.hoa" class="hoa-badge"
                :style="{ background: HOA_COLOR[s.hoa] + '33', color: HOA_COLOR[s.hoa], borderColor: HOA_COLOR[s.hoa] }">
                {{ HOA_TAT[s.hoa] }}
              </span>
            </li>
          </ul>

          <!-- Phụ tinh + sát tinh + q2 — CHỈ chế độ Nâng cao (gọn ở Cơ bản) -->
          <ul v-if="cheDo === 'nang_cao' && cell.phu.length" class="stars phu">
            <li v-for="s in cell.phu" :key="s.name" class="star phu-tinh">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
              <span v-if="s.hoa" class="hoa-badge"
                :style="{ background: HOA_COLOR[s.hoa] + '33', color: HOA_COLOR[s.hoa] }">
                {{ HOA_TAT[s.hoa] }}
              </span>
            </li>
          </ul>
          <ul v-if="cheDo === 'nang_cao' && cell.sat.length" class="stars sat">
            <li v-for="s in cell.sat" :key="s.name" class="star sat-tinh"
                :class="{ 'loc-ton': s.name === 'Lộc Tồn', 'thien-ma': s.name === 'Thiên Mã' }">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
            </li>
          </ul>
          <ul v-if="cheDo === 'nang_cao' && cell.q2?.length" class="stars q2">
            <li v-for="s in cell.q2" :key="s.name"
                :class="['star','q2-tinh', s.group === 'thai_tue' ? 'thai-tue' : 'phu-q2']">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
            </li>
          </ul>
          <ul v-if="cheDo === 'nang_cao' && cell.bacSi?.length" class="stars q3 bac-si">
            <li v-for="s in cell.bacSi" :key="s.name" class="star q3-tinh bac-si-tinh">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
            </li>
          </ul>
          <ul v-if="cheDo === 'nang_cao' && cell.tuongTinh?.length" class="stars q3 tuong-tinh">
            <li v-for="s in cell.tuongTinh" :key="s.name" class="star q3-tinh tuong-tinh-tinh">
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
            </li>
          </ul>
          <ul v-if="cheDo === 'nang_cao' && (cell.saoLe?.length || cell.khongVong?.length)" class="stars q3 sao-le">
            <li
              v-for="s in [...(cell.saoLe || []), ...(cell.khongVong || [])]"
              :key="`${s.group}-${s.name}`"
              :class="['star', 'q3-tinh', 'sao-le-tinh', `group-${s.group}`]"
            >
              <AnhSao :the="theCuaSao(s)" :ten="s.name" @mo="theDangMo = $event" />
              {{ s.name }}
            </li>
          </ul>

          <!-- Footer badges -->
          <div class="cell-foot">
            <span v-if="cheDo === 'nang_cao' && cell.tieuVan" class="tieuvan-mark"
                  title="Năm tiểu vận (tiểu hạn ở những năm mang chi này)">{{ cell.tieuVan }}</span>
            <span v-if="cell.palace?.name === 'Mệnh'" class="menh-mark">★ MỆNH</span>
            <span v-if="cell.branchIndex === laSo.than_index && cell.palace?.name !== 'Mệnh'" class="than-mark">身 THÂN</span>
            <span v-if="cheDo === 'nang_cao' && cell.branchIndex === laSo.dau_quan_index" class="dauquan-mark"
                  title="Đẩu Quân (nguyệt tướng): cung khởi tháng Giêng khi xem vận tháng, tính cho năm sinh">斗</span>
            <span v-if="cheDo === 'nang_cao' && cell.trangSinh" class="trangsinh-mark"
                  title="Vòng Trường Sinh">{{ cell.trangSinh }}</span>
            <span v-if="cheDo === 'nang_cao' && cell.nguyetVan" class="nguyetvan-mark"
                  :title="`Nguyệt vận (lưu nguyệt ${laSo.nguyet_van_year || ''})`">T.{{ cell.nguyetVan }}</span>
          </div>
        </template>
        <template v-else-if="cell.type === 'center-tl'">
          <div class="center-info center-title">
            <div class="ct-logo">紫微</div>
            <div class="ct-sub">Tử Vi Đẩu Số · Bắc Phái</div>
            <div class="ct-cuc">{{ laSo.cuc_name }}</div>
            <div class="ct-row">
              <span class="ci-label">Mệnh</span>
              <b>{{ laSo.menh_branch }}</b>
              <span class="ci-label" style="margin-left:8px">Thân</span>
              <b>{{ laSo.than_branch }}</b>
            </div>
            <div class="ct-row" v-if="laSo.menh_chu">
              <span class="ci-label">Mệnh chủ</span>
              <b>{{ laSo.menh_chu }}</b>
            </div>
            <div class="ct-row" v-if="laSo.than_chu">
              <span class="ci-label">Thân chủ</span>
              <b>{{ laSo.than_chu }}</b>
            </div>
            <div class="ct-row" v-if="thanCu?.than_cung"
                 :title="thanCu.menh_than_dong_cung ? 'Mệnh – Thân đồng cung' : 'Thân đóng tại cung ' + thanCu.than_cung">
              <span class="ci-label">Thân cư</span>
              <b>{{ thanCu.than_cung }}<span v-if="thanCu.menh_than_dong_cung" class="tc-dong" title="Mệnh–Thân đồng cung">⊙</span></b>
            </div>
          </div>
        </template>
        <template v-else-if="cell.type === 'center-tr'">
          <div class="center-info">
            <div class="ci-row">
              <span class="ci-label">Năm</span>
              <span>{{ laSo.year_stem }} {{ laSo.year_branch }}</span>
            </div>
            <div class="ci-row">
              <span class="ci-label">Tháng âm</span>
              <span>{{ thangAm }}</span>
            </div>
            <div class="ci-row">
              <span class="ci-label">Ngày âm</span>
              <span>{{ laSo.lunar_day }}</span>
            </div>
            <div class="ci-row">
              <span class="ci-label">Giờ</span>
              <span>{{ laSo.hour_branch }} · {{ laSo.gender }}</span>
            </div>
          </div>
        </template>
        <template v-else-if="cell.type === 'center-bl'">
          <div class="center-info center-hoa">
            <div class="ci-hoa-title">Tứ Hóa năm {{ laSo.year_stem }}</div>
            <div class="hoa-line" v-for="(star, hoa) in laSo.tu_hoa" :key="hoa">
              <span class="hoa-tag" :style="{ background: HOA_COLOR[hoa] + '30', color: HOA_COLOR[hoa], borderColor: HOA_COLOR[hoa] + '60' }">
                {{ hoa }}
              </span>
              <em>{{ star }}</em>
            </div>
          </div>
        </template>
        <template v-else-if="cell.type === 'center-br'">
          <div class="center-info center-dv-mini">
            <div class="ci-hoa-title">Đại Vận</div>
            <div v-for="c in laSo.dai_van.slice(0, 6)" :key="c.cycle_index"
              class="dv-mini-row"
              :class="{ 'dv-current': luuTru && luuTru.dai_han_cycle?.cycle_index === c.cycle_index }">
              <span class="dv-mini-age">{{ c.start_age }}</span>
              <span class="dv-mini-branch">{{ c.branch }}</span>
            </div>
          </div>
        </template>
      </div>
    </template>
  </div>

  <Teleport to="body">
    <div
      v-if="theDangMo"
      class="tv-oracle-lightbox"
      role="dialog"
      aria-modal="true"
      :aria-label="`Ảnh lớn ${theDangMo.title}`"
      @click.self="theDangMo = null"
    >
      <button class="tv-oracle-lightbox-close" type="button" @click="theDangMo = null">×</button>
      <figure>
        <img :src="theDangMo.full_image || theDangMo.image" :alt="theDangMo.title" />
        <figcaption>
          <strong>{{ theDangMo.title }}</strong>
          <span>{{ theDangMo.interpretation }}</span>
          <button type="button" class="tv-oracle-lib-btn"
            @click="emit('mo-thu-vien', theDangMo.title); theDangMo = null">
            📚 Xem {{ theDangMo.title }} trong Thư viện (nghĩa · nguồn · Ngũ Uẩn) →
          </button>
        </figcaption>
      </figure>
    </div>
  </Teleport>
</template>

<style scoped>
/* Chế độ hiển thị địa bàn (Cơ bản gọn / Nâng cao đủ) */
.chart-mode-bar { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin: 4px 0 8px; }
.cmb-label { font-size: 12px; color: rgba(230,238,245,0.6); font-weight: 600; }
.cmb-toggle { display: inline-flex; border: 1px solid rgba(232,201,90,0.35); border-radius: 8px; overflow: hidden; }
.cmb-toggle button { padding: 5px 14px; font-size: 12.5px; font-weight: 600; border: none; cursor: pointer;
  background: transparent; color: rgba(230,238,245,0.55); }
.cmb-toggle button.on { background: rgba(232,201,90,0.18); color: #e8c95a; }
.cmb-hint { font-size: 11px; color: rgba(230,238,245,0.4); font-style: italic; }

/* Cổng "Đọc sâu" — mở các khối luận nặng */

.laso-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: repeat(4, minmax(150px, auto));
  gap: 3px;
  background: rgba(232, 201, 90, 0.06);
  padding: 4px;
  border-radius: 6px;
  border: 1px solid rgba(232, 201, 90, 0.25);
  box-shadow: 0 0 0 3px rgba(232, 201, 90, 0.04), inset 0 0 40px rgba(0,0,0,0.3);
}
/* Cơ bản: ít sao → ô thấp hơn, địa bàn gọn hơn */
.laso-grid.mode-co-ban { grid-template-rows: repeat(4, minmax(100px, auto)); }

.laso-cell {
  background: rgba(12, 18, 28, 0.75);
  border: 1px solid rgba(255, 255, 255, 0.07);
  border-radius: 3px;
  padding: 5px 6px 4px;
  font-size: 11px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  position: relative;
  overflow: hidden;
}
.laso-cell.center {
  background: rgba(20, 28, 42, 0.9);
  border-color: rgba(232, 201, 90, 0.15);
}
.laso-cell.is-menh {
  background: rgba(232, 201, 90, 0.09);
  border-color: rgba(232, 201, 90, 0.55);
  box-shadow: 0 0 8px rgba(232, 201, 90, 0.15) inset;
}
.laso-cell.is-than:not(.is-menh) {
  border-left: 2px solid #d65a78;
}

/* ── Palace cell header ── */
.cell-head {
  display: flex;
  align-items: center;
  gap: 4px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.07);
  padding-bottom: 4px;
  margin-bottom: 3px;
}
.cell-head-left { display: flex; align-items: center; gap: 3px; flex-shrink: 0; }
.elem-chip {
  font-size: 8px;
  font-weight: 800;
  padding: 0 3px;
  border-radius: 2px;
  border: 1px solid;
  line-height: 14px;
  letter-spacing: 0;
}
.cell-branch {
  font-size: 9.5px;
  color: rgba(230, 238, 245, 0.45);
  font-weight: 700;
  letter-spacing: 0.3px;
}
/* Can cung (Ngũ Hổ Độn) — "Đinh" trước địa chi → can-chi đầy đủ */
.cell-can {
  color: rgba(232, 201, 90, 0.5);
  margin-right: 2px;
  font-weight: 600;
}
/* Độ sáng chính tinh (Miếu/Vượng/Đắc/Bình/Lạc/Hãm) — badge (H)/(Đ) cạnh tên sao */
.ds-badge {
  font-size: 8px;
  font-weight: 800;
  border: 1px solid;
  border-radius: 2px;
  padding: 0 2px;
  margin-left: 2px;
  line-height: 1.35;
  vertical-align: middle;
  opacity: 0.92;
}
.cell-palace {
  flex: 1;
  font-size: 11.5px;
  color: rgba(245, 230, 177, 0.85);
  font-weight: 700;
  text-align: center;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.cell-palace.is-menh-label { color: #e8c95a; font-size: 12px; }
.cell-palace.is-than-label { color: #f5a5b5; }
.dv-age-badge {
  flex-shrink: 0;
  font-size: 10px;
  font-weight: 800;
  color: rgba(232, 201, 90, 0.6);
  background: rgba(232, 201, 90, 0.08);
  border-radius: 2px;
  padding: 0 4px;
  line-height: 16px;
  min-width: 20px;
  text-align: center;
}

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
.chinh-tinh { font-weight: 800; font-size: 12px; line-height: 1.4; }
.phu-tinh { color: #7dd3fc; font-size: 10.5px; }
.stars.sat { display: flex; flex-wrap: wrap; gap: 2px; margin-top: 2px; }
.sat-tinh {
  color: #fca5a5; font-size: 9.5px;
  padding: 1px 4px; border-radius: 2px;
  background: rgba(252, 165, 165, 0.10);
}
.sat-tinh.loc-ton {
  color: #86efac; font-weight: 700;
  background: rgba(134, 239, 172, 0.14);
  border: 1px solid rgba(134, 239, 172, 0.30);
}
.sat-tinh.thien-ma {
  color: #fde68a; font-weight: 600;
  background: rgba(253, 230, 138, 0.13);
  border: 1px solid rgba(253, 230, 138, 0.30);
}
.stars.q2 {
  margin-top: 3px; padding-top: 3px;
  border-top: 1px dashed rgba(168, 85, 247, 0.25);
  display: flex; flex-wrap: wrap; gap: 2px;
}
.q2-tinh {
  font-size: 9px; padding: 1px 4px; border-radius: 2px;
  font-family: ui-sans-serif, sans-serif;
}
.q2-tinh.thai-tue {
  background: rgba(168, 85, 247, 0.18); color: #c084fc;
}
.q2-tinh.phu-q2 {
  background: rgba(34, 211, 238, 0.15); color: #67e8f9;
}
.stars.q3 {
  display: flex;
  flex-wrap: wrap;
  gap: 2px;
  margin-top: 2px;
}
.q3-tinh {
  font-size: 8.8px;
  padding: 1px 4px;
  border-radius: 2px;
  color: rgba(230, 238, 245, 0.78);
  background: rgba(148, 163, 184, 0.11);
  border: 1px solid rgba(148, 163, 184, 0.16);
}
.bac-si-tinh {
  color: #a7f3d0;
  background: rgba(16, 185, 129, 0.12);
  border-color: rgba(16, 185, 129, 0.22);
}
.tuong-tinh-tinh {
  color: #fcd34d;
  background: rgba(245, 158, 11, 0.12);
  border-color: rgba(245, 158, 11, 0.22);
}
.sao-le-tinh {
  color: #c4b5fd;
  background: rgba(139, 92, 246, 0.12);
  border-color: rgba(139, 92, 246, 0.22);
}
.sao-le-tinh.group-triet {
  color: #fecaca;
  background: rgba(239, 68, 68, 0.14);
  border-color: rgba(239, 68, 68, 0.28);
}
.sao-le-tinh.group-tuan {
  color: #fed7aa;
  background: rgba(249, 115, 22, 0.13);
  border-color: rgba(249, 115, 22, 0.25);
}

.hoa-badge {
  display: inline-block;
  font-size: 8.5px;
  padding: 0 4px;
  border-radius: 2px;
  border: 1px solid;
  font-weight: 700;
}

/* ── Cell footer badges ── */
.cell-foot {
  margin-top: auto;
  display: flex;
  gap: 4px;
  padding-top: 2px;
  flex-wrap: wrap;
  align-items: center;
}
/* Năm tiểu vận — địa chi nhỏ, đáy trái (như giáo cụ) */
.tieuvan-mark {
  font-size: 8.5px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 2px;
  line-height: 14px;
  background: rgba(148, 163, 184, 0.12);
  color: #aab6c4;
}
/* Nguyệt vận — tháng lưu nguyệt, đáy phải */
.nguyetvan-mark {
  font-size: 8.5px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 2px;
  line-height: 14px;
  background: rgba(124, 132, 248, 0.14);
  color: #a5abf5;
}
.menh-mark, .than-mark, .dauquan-mark {
  font-size: 8.5px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 2px;
  line-height: 14px;
}
.menh-mark  { background: rgba(232, 201, 90, 0.2); color: #e8c95a; }
.than-mark  { background: rgba(214, 90, 120, 0.2); color: #f5a5b5; }
.dauquan-mark { background: rgba(56, 189, 248, 0.15); color: #7dd3fc; font-family: "Songti SC", serif; }
/* Vòng Trường Sinh — đẩy về phải đáy ô (như giáo cụ địa bàn) */
.trangsinh-mark {
  margin-left: auto;
  font-size: 8.5px;
  font-weight: 700;
  padding: 1px 4px;
  border-radius: 2px;
  line-height: 14px;
  background: rgba(91, 229, 211, 0.14);
  color: #7fd8cb;
  white-space: nowrap;
}

/* ── Center cells ── */
.center-info {
  display: flex;
  flex-direction: column;
  gap: 3px;
  font-size: 11px;
  height: 100%;
  padding: 2px;
}

/* TL: title / cục / mệnh thân */
.center-title {
  align-items: center;
  text-align: center;
  justify-content: center;
}
.ct-logo {
  font-size: 22px;
  font-weight: 900;
  color: #e8c95a;
  font-family: "Songti SC", "SimSun", serif;
  letter-spacing: 2px;
  line-height: 1;
}
.ct-sub {
  font-size: 8.5px;
  color: rgba(245, 230, 177, 0.4);
  letter-spacing: 0.5px;
  text-transform: uppercase;
  margin-bottom: 4px;
}
.ct-cuc {
  font-size: 11px;
  font-weight: 700;
  color: #f5e6b1;
  padding: 2px 8px;
  border: 1px solid rgba(232, 201, 90, 0.3);
  border-radius: 3px;
  background: rgba(232, 201, 90, 0.07);
  margin-bottom: 3px;
}
.ct-row {
  font-size: 10px;
  display: flex;
  align-items: center;
  gap: 4px;
  justify-content: center;
}
.ct-row b { color: #f5e6b1; font-size: 11px; }

/* TR: birth detail rows */
.ci-row {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 10.5px;
}
.ci-row span:last-child { color: #e6eef5; }

.ci-label {
  font-size: 8.5px;
  color: rgba(230, 238, 245, 0.38);
  text-transform: uppercase;
  letter-spacing: 0.4px;
  flex-shrink: 0;
}

/* BL: Tứ Hóa */
.ci-hoa-title {
  font-size: 9px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: rgba(230, 238, 245, 0.4);
  margin-bottom: 2px;
}
.hoa-line {
  display: flex;
  gap: 5px;
  font-size: 10.5px;
  align-items: center;
}
.hoa-line em {
  color: rgba(230, 238, 245, 0.85);
  font-style: normal;
}
.hoa-tag {
  font-size: 9px;
  padding: 1px 5px;
  border-radius: 2px;
  border: 1px solid;
  font-weight: 700;
  min-width: 32px;
  text-align: center;
}

/* BR: Đại Vận mini */
.center-dv-mini { justify-content: flex-start; }
.dv-mini-row {
  display: flex;
  gap: 6px;
  align-items: center;
  font-size: 10px;
  padding: 1px 4px;
  border-radius: 2px;
}
.dv-mini-row.dv-current {
  background: rgba(232, 201, 90, 0.15);
  border-left: 2px solid #e8c95a;
}
.dv-mini-age { color: rgba(232, 201, 90, 0.7); font-weight: 700; min-width: 20px; }
.dv-mini-branch { color: #e6eef5; font-weight: 600; }

/* LỚP bung — <details> */

.tv-oracle-lightbox {
  position: fixed;
  inset: 0;
  z-index: 3000;
  display: grid;
  place-items: center;
  padding: 28px;
  background: rgba(0, 0, 0, 0.86);
  backdrop-filter: blur(6px);
}
.tv-oracle-lightbox-close {
  position: fixed;
  top: 18px;
  right: 18px;
  width: 38px;
  height: 38px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 8px;
  background: rgba(15, 23, 42, 0.88);
  color: #e5e7eb;
  font-size: 24px;
  cursor: pointer;
}
.tv-oracle-lightbox figure {
  display: grid;
  grid-template-columns: minmax(260px, 520px) minmax(260px, 420px);
  gap: 18px;
  align-items: center;
  max-width: min(1080px, 100%);
  max-height: 92vh;
  margin: 0;
}
.tv-oracle-lightbox img {
  display: block;
  width: 100%;
  max-height: 92vh;
  object-fit: contain;
  border-radius: 10px;
  background: #050b12;
  box-shadow: 0 30px 90px rgba(0, 0, 0, 0.72);
}
.tv-oracle-lightbox figcaption {
  display: grid;
  gap: 10px;
  padding: 18px;
  border: 1px solid rgba(232, 201, 90, 0.25);
  border-radius: 8px;
  background: rgba(10, 18, 28, 0.86);
}
.tv-oracle-lightbox figcaption strong {
  color: var(--accent-gold-soft, #f5e6b1);
  font-size: 24px;
}
.tv-oracle-lightbox figcaption span {
  color: rgba(230, 238, 245, 0.82);
  font-size: 14px;
  line-height: 1.65;
}
.tv-oracle-lib-btn {
  display: inline-block; margin-top: 12px; padding: 8px 16px; border-radius: 8px;
  font-size: 13px; font-weight: 600; cursor: pointer;
  background: rgba(143, 176, 208, 0.14); border: 1px solid rgba(143, 176, 208, 0.4); color: #b9d3ea;
}
.tv-oracle-lib-btn:hover { background: rgba(143, 176, 208, 0.24); }

@media (max-width: 920px) {
  .laso-grid { grid-template-rows: repeat(4, minmax(120px, auto)); }
  .laso-cell { font-size: 10px; }
  .star { font-size: 10px; }
}

@media (max-width: 520px) {
  .tv-oracle-lightbox {
    padding: 52px 14px 18px;
  }
  .tv-oracle-lightbox figure {
    grid-template-columns: 1fr;
    overflow-y: auto;
  }
  .tv-oracle-lightbox img {
    max-height: 72vh;
  }
}

@media (max-width: 640px) {
  .laso-grid {
    grid-template-columns: repeat(4, 1fr);
    grid-template-rows: repeat(4, minmax(85px, auto));
  }
  .star { font-size: 9px; }
  .cell-palace { font-size: 10px; }
}
/* Thân cư — trọng tâm & hậu vận (grounded, có nguồn) */
.tc-dong { color: #86efac; margin-left: 2px; }
</style>
