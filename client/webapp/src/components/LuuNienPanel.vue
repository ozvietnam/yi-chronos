<script setup>
/**
 * LuuNienPanel — Lưu Niên (năm) + Lưu Nguyệt (tháng) GROUNDED (2026-07-14: chuyển từ
 * luận-DeepSeek-ungrounded sang /api/tu-vi/van-han — Thể-Dụng + Tứ Hóa + sao CÓ NGUỒN).
 * Banner Đẩu Quân (Q2 p0088) giữ nguyên — tất định. Khung năm/tháng = van-han overview.
 */
import { ref, onMounted, computed, watch } from "vue";
import { tuviPersonKey, tuviPersonBirth, tuviPersonGender, tuviPersonName } from "../stores/tuviPersonStore.js";
import { kemTuHoaPhai, phaiTuHoa, tenPhaiDangChon } from "../composables/useTuHoaPhai.js";
import { kemMui, muiCua } from "../lib/dongHo.js";
import LuatVan from "./LuatVan.vue"

const viewMode = ref("year");      // 'year' | 'month'
const startYear = Math.max(2027, new Date().getFullYear());
const activeYear = ref(startYear);
const activeMonth = ref(1);
const years = ref([]);             // luu_nien_overview
const dauQuanData = ref(null);
const block = ref(null);           // grounded block cho năm/tháng đang chọn
const luan = ref("");
const loading = ref(false);
const luanBusy = ref(false);
const error = ref("");
const yearsError = ref("");

const HOA_COLOR = { "Lộc": "loc", "Quyền": "quyen", "Khoa": "khoa", "Kỵ": "ky" };
const litHoa = computed(() => (block.value?.tu_hoa_van || []).filter((h) => !h.cung.startsWith("(")));
// Lưu Tinh (Kình/Đà/Lộc/Khôi/Việt) — chỉ hiện sao có TRÙNG PHÙNG thật (quote-or-silence:
// không rác UI với sao không có tín hiệu gì đáng chú ý năm nay).
const luuTinhTrungPhung = computed(() => {
  const lt = block.value?.luu_tinh || {};
  return Object.entries(lt)
    .filter(([, info]) => info.trung_phung)
    .map(([sao, info]) => ({ sao, ...info }));
});
const MUC_LABEL = {
  manh_canh_bao: { text: "⚠️ mạnh — cảnh báo", cls: "canh-bao" },
  yeu: { text: "yếu", cls: "yeu" },
  tot_co_hoi: { text: "✨ tốt — cơ hội", cls: "co-hoi" },
};

let phienHoSo = 0;
let phienBlock = 0;
let phienDq = 0;
let phienLuan = 0;

function reqBase() {
  return kemTuHoaPhai(kemMui({ birth_datetime_local: tuviPersonBirth.value, gender: tuviPersonGender.value || "nam" }));
}
async function vanHan(payload) {
  const r = await fetch("/api/tu-vi/van-han", {
    method: "POST", headers: { "Content-Type": "application/json" }, credentials: "include",
    body: JSON.stringify({ ...reqBase(), ...payload }),
  });
  if (!r.ok) throw new Error(`HTTP ${r.status}`);
  const d = await r.json().catch(() => null);
  if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu Lưu Niên không hợp lệ.");
  return d;
}

async function loadDauQuan(maHoSo = phienHoSo) {
  const maDq = ++phienDq;
  if (!tuviPersonBirth.value) { dauQuanData.value = null; return; }
  try {
    const r = await fetch("/api/tu-vi/dau-quan", {
      method: "POST", headers: { "Content-Type": "application/json" }, credentials: "include",
      body: JSON.stringify({
        ...reqBase(),
        ...(tuviPersonKey.value ? { person_key: tuviPersonKey.value } : {}),
        luu_nguyet_year: activeYear.value,
      }),
    });
    if (maHoSo !== phienHoSo || maDq !== phienDq) return;
    if (!r.ok) { dauQuanData.value = null; return; }
    const resp = await r.json().catch(() => null);
    if (maHoSo !== phienHoSo || maDq !== phienDq) return;
    dauQuanData.value = resp && typeof resp === "object" && !Array.isArray(resp) && resp.status === "ok" ? resp : null;
  } catch (e) {
    if (maHoSo === phienHoSo && maDq === phienDq) dauQuanData.value = null;
  }
}

async function loadYears(maHoSo = phienHoSo) {
  if (!tuviPersonBirth.value) {
    years.value = [];
    yearsError.value = "Chưa có ngày giờ sinh — chọn người ở tab Hồ sơ.";
    return;
  }
  yearsError.value = "";
  try {
    const d = await vanHan({ tang: "luu_nien_overview", year: startYear, year_end: startYear + 4 });
    if (maHoSo !== phienHoSo) return;
    if (d.status === "ok") years.value = Array.isArray(d.years) ? d.years : [];
    else {
      years.value = [];
      yearsError.value = "Không tải được danh sách năm: " + (d.reason || d.status);
    }
  } catch (e) {
    if (maHoSo === phienHoSo) {
      years.value = [];
      yearsError.value = "Không tải được danh sách năm: " + (e?.message || e);
    }
  }
}

async function loadBlock(maHoSo = phienHoSo) {
  const maBlk = ++phienBlock;
  phienLuan += 1;
  luanBusy.value = false;
  if (!tuviPersonBirth.value) { block.value = null; luan.value = ""; loading.value = false; return; }
  loading.value = true; luan.value = ""; block.value = null; error.value = "";
  try {
    const payload = viewMode.value === "year"
      ? { tang: "luu_nien", year: activeYear.value, want_llm: false }
      : { tang: "luu_nguyet", year: activeYear.value, month: activeMonth.value, want_llm: false };
    const d = await vanHan(payload);
    if (maHoSo !== phienHoSo || maBlk !== phienBlock) return;
    if (d.status !== "ok") throw new Error(d.reason || d.status);
    block.value = d.block;
  } catch (e) {
    if (maHoSo === phienHoSo && maBlk === phienBlock) error.value = "Không tải được: " + (e?.message || e);
  } finally {
    if (maHoSo === phienHoSo && maBlk === phienBlock) loading.value = false;
  }
}

async function genLuan() {
  const maHoSo = phienHoSo;
  const maLuan = ++phienLuan;
  luanBusy.value = true; luan.value = "";
  try {
    const payload = viewMode.value === "year"
      ? { tang: "luu_nien", year: activeYear.value, want_llm: true }
      : { tang: "luu_nguyet", year: activeYear.value, month: activeMonth.value, want_llm: true };
    const d = await vanHan(payload);
    if (maHoSo !== phienHoSo || maLuan !== phienLuan) return;
    luan.value = d.luan || "(kho sách chưa đủ nguồn để luận — không suy đoán)";
  } catch (e) {
    if (maHoSo === phienHoSo && maLuan === phienLuan) luan.value = "Lỗi: " + (e?.message || e);
  } finally {
    if (maHoSo === phienHoSo && maLuan === phienLuan) luanBusy.value = false;
  }
}

async function init() {
  const maHoSo = ++phienHoSo;
  phienBlock += 1;
  phienDq += 1;
  phienLuan += 1;
  years.value = []; dauQuanData.value = null; block.value = null; luan.value = "";
  luanBusy.value = false; error.value = ""; yearsError.value = "";
  loading.value = Boolean(tuviPersonBirth.value);
  await Promise.all([loadYears(maHoSo), loadDauQuan(maHoSo)]);
  if (maHoSo !== phienHoSo) return;
  await loadBlock(maHoSo);
}
watch([tuviPersonBirth, tuviPersonGender, () => muiCua(tuviPersonBirth.value), phaiTuHoa], init);
watch([viewMode, activeYear, activeMonth], () => loadBlock(phienHoSo));
watch(activeYear, () => loadDauQuan(phienHoSo));
onMounted(init);
</script>

<template>
  <div class="ln-wrap">
    <header class="ln-head">
      <div>
        <h2>📅 Lưu Niên · Lưu Nguyệt — {{ tuviPersonName }}</h2>
        <p>Đọc theo <b>Thể-Dụng</b>: cung nguyên cục VẬN HÀNH thế nào trong năm/tháng ấy. Nội dung <b>có nguồn</b>, không bịa.</p>
      </div>
      <button class="ln-refresh" @click="init" :disabled="loading">{{ loading ? "⏳" : "🔄" }}</button>
    </header>

    <p v-if="error || yearsError" class="ln-error" role="alert">{{ error || yearsError }}</p>
    <p v-if="tenPhaiDangChon">Tứ Hóa theo bảng: <b>{{ tenPhaiDangChon }}</b></p>

    <!-- Đẩu Quân banner (tất định) -->
    <div v-if="dauQuanData?.dau_quan_year" class="dq-banner">
      <div class="dq-head">
        <span class="dq-title">⭐ Đẩu Quân năm {{ dauQuanData.year }} ({{ dauQuanData.year_branch }})</span>
        <span class="dq-source">Tử Vi Đẩu Số Toàn Thư</span>
      </div>
      <p>Đẩu Quân năm tại <b>{{ dauQuanData.dau_quan_year.dau_quan_branch }}</b>
        (cung <b>{{ dauQuanData.dau_quan_year.palace }}</b>) — mốc khởi lưu nguyệt.</p>
      <details v-if="dauQuanData.dau_quan_year.trace" class="dq-trace">
        <summary>Cách tính</summary>
        <ol><li v-for="(t, i) in dauQuanData.dau_quan_year.trace" :key="i">{{ t }}</li></ol>
      </details>
    </div>

    <!-- Chọn năm / tháng -->
    <div class="ln-toggle">
      <button :class="{ active: viewMode === 'year' }" @click="viewMode = 'year'">Vận Năm</button>
      <button :class="{ active: viewMode === 'month' }" @click="viewMode = 'month'">Vận Tháng</button>
    </div>
    <div class="ln-picker">
      <div class="ln-years">
        <button v-for="y in years" :key="y.year" class="ln-yr" :class="{ active: activeYear === y.year }"
          @click="activeYear = y.year" :title="`${y.year_can_chi} · cung ${y.cung_the}`">
          {{ y.year }}<small>{{ y.branch }}</small>
        </button>
      </div>
      <div v-if="viewMode === 'month'" class="ln-months">
        <button v-for="m in 12" :key="m" class="ln-mo" :class="{ active: activeMonth === m }" @click="activeMonth = m">T{{ m }}</button>
      </div>
    </div>

    <!-- Block grounded -->
    <div v-if="loading" class="ln-loading">Đang tra nguồn…</div>
    <div v-else-if="block" class="ln-result">
      <p v-if="block.bao_tram_dai_van" class="ln-baotram">🌗 <b>Trong Đại Vận V{{ block.bao_tram_dai_van.cycle_index }}</b> (tuổi {{ block.bao_tram_dai_van.khoang_tuoi[0] }}–{{ block.bao_tram_dai_van.khoang_tuoi[1] }}) — cung {{ block.bao_tram_dai_van.cung }}<span v-if="block.bao_tram_dai_van.sao.length"> ({{ block.bao_tram_dai_van.sao.join(', ') }})</span>. Tầng này là một bước trong đại vận đó.</p>
      <p v-if="block.am_lich" class="ln-amlich">📆 Dương lịch tháng {{ block.month }}/{{ block.year }} <b>≈ âm lịch tháng {{ block.am_lich.thang }}, năm {{ block.am_lich.nam_can_chi }}</b></p>
      <p class="ln-thedung"><b>an Mệnh tại {{ block.vi_tri }}</b> — {{ block.dien_giai_the_dung }}</p>
      <div v-if="litHoa.length" class="ln-hoa-grid">
        <div v-for="h in litHoa" :key="h.hoa" class="ln-hoa" :data-hoa="HOA_COLOR[h.hoa]">
          <b>{{ h.hoa }}</b> {{ h.sao }} → {{ h.cung }}<small>{{ h.nghia }}</small>
        </div>
      </div>
      <div v-if="viewMode === 'year' && luuTinhTrungPhung.length" class="ln-tp-block">
        <b class="ln-tp-title">🔁 Trùng phùng năm nay</b>
        <div v-for="tp in luuTinhTrungPhung" :key="tp.sao" class="ln-tp-item" :data-muc="MUC_LABEL[tp.trung_phung.muc]?.cls">
          <div class="ln-tp-head">
            <span>Lưu {{ tp.sao }} tại {{ tp.vi_tri }} ({{ tp.cung }}) — {{ tp.trung_phung.kieu === 'trung_diep' ? 'trùng điệp' : 'xung chiếu' }} bản mệnh</span>
            <span class="ln-tp-muc">{{ MUC_LABEL[tp.trung_phung.muc]?.text }}</span>
          </div>
          <p>{{ tp.trung_phung.y_nghia }}</p>
          <span class="ln-src">📖 {{ tp.trung_phung.nguon }}</span>
        </div>
      </div>
      <div class="ln-luan-zone">
        <button v-if="!luan && !block.chua_co_nguon" class="ln-luan-btn" :disabled="luanBusy" @click="genLuan">
          {{ luanBusy ? "Đang luận…" : "✍️ Luận vận này" }}
        </button>
        <div v-if="luan" class="ln-luan">{{ luan }}</div>
      </div>
      <LuatVan :block="block" />
      <details class="ln-sources">
        <summary>📚 Chi tiết &amp; dẫn sách</summary>
        <div class="ln-sao">
          <template v-if="block.sao_nguon?.length">
            <div v-for="(s, i) in block.sao_nguon" :key="i" class="ln-sao-item">
              <p><b>{{ s.sao }}:</b> {{ s.dich }}</p><span class="ln-src">📖 {{ s.nguon }}</span>
            </div>
          </template>
          <p v-else class="ln-chuanguon">Kho sách chưa có nội dung đã duyệt cho cung này — để trống.</p>
        </div>
      </details>
    </div>
  </div>
</template>

<style scoped>
.ln-wrap { padding: 1rem 1.5rem; max-width: 980px; margin: 0 auto; color: var(--read-text); }
.ln-head { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--read-border); padding-bottom: 0.7rem; margin-bottom: 1rem; }
.ln-head h2 { margin: 0 0 0.2rem; color: var(--read-han); font-size: 1.3rem; }
.ln-head p { margin: 0; font-size: 0.85rem; color: var(--read-text-dim); line-height: 1.5; }
.ln-refresh { background: var(--read-surface); border: 1px solid var(--read-border); color: var(--read-text-soft); padding: 0.4rem 0.7rem; border-radius: 4px; cursor: pointer; }
.ln-error { color: var(--read-vermilion-text); padding: 0.6rem; background: var(--read-vermilion-soft); border-radius: 4px; }
.ln-loading { text-align: center; padding: 1.2rem; color: var(--read-text-dim); }
.dq-banner { background: var(--read-cite-bg); border: 1px solid var(--read-border-strong); border-radius: 8px; padding: 0.7rem 0.9rem; margin-bottom: 1rem; }
.dq-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 0.3rem; }
.dq-title { color: var(--read-han); font-weight: 600; font-size: 0.92rem; }
.dq-source { font-size: 0.7rem; color: var(--read-text-faint); }
.dq-banner p { margin: 0; font-size: 0.85rem; line-height: 1.55; color: var(--read-text-soft); }
.dq-trace summary { cursor: pointer; font-size: 0.78rem; color: var(--read-link); margin-top: 0.4rem; }
.dq-trace ol { margin: 0.3rem 0 0; font-size: 0.8rem; color: var(--read-text-dim); }
.ln-toggle { display: flex; gap: 6px; margin-bottom: 0.8rem; }
.ln-toggle button { padding: 5px 16px; border-radius: 8px; border: 1px solid var(--read-border); background: var(--read-surface); color: var(--read-text-soft); cursor: pointer; font-weight: 600; font-size: 0.85rem; }
.ln-toggle button.active { border-color: var(--read-rule); color: var(--read-han); background: var(--read-cite-bg); }
.ln-picker { margin-bottom: 1rem; }
.ln-years, .ln-months { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }
.ln-yr { display: inline-flex; flex-direction: column; align-items: center; padding: 4px 12px; border-radius: 8px; border: 1px solid var(--read-border); background: var(--read-surface); color: var(--read-text-soft); cursor: pointer; font-size: 0.85rem; }
.ln-yr small { font-size: 0.65rem; color: var(--read-text-faint); }
.ln-yr.active, .ln-mo.active { border-color: var(--read-rule); color: var(--read-han); background: var(--read-cite-bg); }
.ln-mo { padding: 4px 10px; border-radius: 6px; border: 1px solid var(--read-border); background: var(--read-surface); color: var(--read-text-soft); cursor: pointer; font-size: 0.8rem; }
.ln-result { border: 1px solid var(--read-border); border-radius: 10px; padding: 0.9rem 1rem; background: var(--read-surface); }
.ln-baotram { margin: 0 0 0.5rem; padding: 6px 9px; border-radius: 6px; background: var(--read-cite-bg); border: 1px solid var(--read-border-strong); font-size: 0.82rem; line-height: 1.55; color: var(--read-text-soft); }
.ln-thedung { margin: 0 0 0.5rem; font-size: 0.9rem; line-height: 1.6; color: var(--read-text); }
.ln-hoa-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 6px; margin-bottom: 0.7rem; }
.ln-hoa { border: 1px solid var(--read-border); border-left-width: 3px; border-radius: 6px; padding: 5px 9px; font-size: 0.78rem; color: var(--read-text-soft); background: var(--read-bg-soft); }
.ln-hoa small { display: block; color: var(--read-text-dim); margin-top: 2px; }
.ln-hoa[data-hoa="loc"] { border-left-color: var(--read-jade); }
.ln-hoa[data-hoa="quyen"] { border-left-color: var(--read-rule); }
.ln-hoa[data-hoa="khoa"] { border-left-color: var(--hanh-thuy); }
.ln-hoa[data-hoa="ky"] { border-left-color: var(--read-vermilion); }
.ln-tp-block { margin-bottom: 0.7rem; }
.ln-tp-title { display: block; font-size: 0.8rem; color: var(--read-text-soft); margin-bottom: 6px; }
.ln-tp-item { border: 1px solid var(--read-border); border-left-width: 3px; border-radius: 6px; padding: 7px 10px; margin-bottom: 6px; font-size: 0.82rem; line-height: 1.55; color: var(--read-text-soft); background: var(--read-bg-soft); }
.ln-tp-item[data-muc="canh-bao"] { border-left-color: var(--read-vermilion); }
.ln-tp-item[data-muc="co-hoi"] { border-left-color: var(--read-jade); }
.ln-tp-item[data-muc="yeu"] { border-left-color: var(--read-border-strong); }
.ln-tp-head { display: flex; justify-content: space-between; align-items: baseline; gap: 8px; font-weight: 600; color: var(--read-heading); }
.ln-tp-muc { font-size: 0.72rem; font-weight: 600; white-space: nowrap; }
.ln-tp-item p { margin: 4px 0; }
.ln-sao-item { padding: 5px 0; border-top: 1px solid var(--read-border); }
.ln-sao-item:first-of-type { border-top: none; }
.ln-sao-item p { margin: 0; font-size: 0.85rem; line-height: 1.55; color: var(--read-text-soft); }
.ln-src { font-size: 0.7rem; color: var(--read-text-faint); }
.ln-chuanguon { font-size: 0.82rem; font-style: italic; color: var(--read-text-faint); }
.ln-luan-zone { margin-top: 0.7rem; }
.ln-luan-btn { padding: 6px 12px; border-radius: 6px; cursor: pointer; border: 1px solid var(--read-border-strong); background: var(--read-cite-bg); color: var(--read-han); font-size: 0.82rem; font-weight: 600; }
.ln-luan-btn:disabled { opacity: 0.6; }
.ln-luan { margin-top: 0.6rem; padding: 0.85rem 1rem; border-radius: 8px; background: var(--read-bg-soft); border-left: 3px solid var(--read-rule); font-size: 0.9rem; line-height: 1.75; color: var(--read-text); white-space: pre-wrap; }
.ln-amlich { margin: 0 0 0.4rem; font-size: 0.82rem; color: var(--read-text-soft); }
.ln-amlich b { color: var(--read-han); }
.ln-sources { margin-top: 0.7rem; }
.ln-sources > summary { cursor: pointer; font-size: 0.78rem; color: var(--read-text-dim); }
.ln-sources > summary + * { margin-top: 0.5rem; }
</style>
