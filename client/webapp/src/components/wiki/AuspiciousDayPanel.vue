<script setup>
/**
 * Lịch ngày của một tháng theo lịch pháp cổ truyền: mỗi ngày thuộc thần hoàng đạo hay hắc đạo nào,
 * giờ hoàng đạo, và ngày nào sách dặn tuổi của người xem nên tránh. Không chấm điểm, không xếp hạng.
 * Ngày sinh lấy từ hồ sơ đang xem; chưa có hồ sơ thì nhập tại chỗ.
 */
import { ref, computed, onMounted, watch } from "vue";
import { activePerson } from "../../stores/userDataStore.js";
import { kemMui } from "../../lib/dongHo.js";
import {
  TET_2027_MILESTONE,
  buildAuspiciousDaySummary,
  downloadAuspiciousDayIcs,
  downloadAuspiciousMonthIcs,
} from "../../lib/auspiciousIcsExport.js";

// Mặc định là tháng tới: người ta xem lịch cho việc sắp làm.
const _nay = new Date();
const _thangToi = new Date(_nay.getFullYear(), _nay.getMonth() + 1, 1);

const form = ref({ birth_date: "", birth_hour: 8, target_year: _thangToi.getFullYear(), target_month: _thangToi.getMonth() + 1 });
const result = ref(null);
const loading = ref(false);
const error = ref("");
const chiHoangDao = ref(false);
const ngayMo = ref(null);
const icsStatus = ref("");
const ctStatus = ref("");

let _lastSynced = null;
function syncBirthFromActive(force) {
  const dt = activePerson.value?.birth_datetime_local;
  if (!dt) return;
  const d = dt.split("T")[0];
  if (force || !form.value.birth_date || form.value.birth_date === _lastSynced) {
    form.value.birth_date = d;
    const hh = parseInt((dt.split("T")[1] || "").slice(0, 2), 10);
    if (!Number.isNaN(hh)) form.value.birth_hour = hh;
    _lastSynced = d;
  }
}
onMounted(() => syncBirthFromActive(false));
watch(() => activePerson.value?.person_key, () => { syncBirthFromActive(true); result.value = null; });

const coHoSo = computed(() => Boolean(activePerson.value?.birth_datetime_local));

function xemThangTet2027() {
  form.value.target_year = 2027;
  form.value.target_month = 2;
  if (form.value.birth_date) {
    compute();
  } else {
    error.value = "Bạn nhập ngày sinh trước đã để xem lịch tháng Tết Đinh Mùi (02/2027).";
  }
}

let computeReqSeq = 0;

async function compute() {
  if (!form.value.birth_date) { error.value = "Bạn nhập ngày sinh trước đã."; return; }
  const seq = ++computeReqSeq;
  loading.value = true;
  error.value = "";
  result.value = null;
  ngayMo.value = null;
  icsStatus.value = "";
  ctStatus.value = "";
  try {
    const birth_iso = `${form.value.birth_date}T${String(form.value.birth_hour).padStart(2, "0")}:00:00`;
    const r = await fetch("/api/yi-wiki/auspicious-day", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({ birth_iso, target_year: Number(form.value.target_year), target_month: Number(form.value.target_month) })),
    });
    if (seq !== computeReqSeq) return;
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== computeReqSeq) return;
    const d = raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
    if (!d || r.ok === false || d.status !== "ok" || !Array.isArray(d.cac_ngay)) {
      error.value = typeof d?.detail === "string" ? d.detail : (typeof d?.message === "string" ? d.message : "Chưa lập được lịch tháng.");
      return;
    }
    result.value = d;
  } catch {
    if (seq === computeReqSeq) error.value = "Chưa lập được lịch tháng. Bạn thử lại sau.";
  } finally {
    if (seq === computeReqSeq) loading.value = false;
  }
}

const cacNgay = computed(() => {
  const ds = result.value?.cac_ngay || [];
  return chiHoangDao.value ? ds.filter((d) => d.than.loai === "hoàng đạo" && !d.ky_tuoi) : ds;
});
const amLich = (a) => `${a.ngay}/${a.thang}${a.nhuan ? " nhuận" : ""}`;

watch(chiHoangDao, () => { icsStatus.value = ""; });
watch(ngayMo, () => { ctStatus.value = ""; });

function xuatLichThang() {
  if (!cacNgay.value.length || !result.value) return;
  try {
    const label = `Lịch ngày ${result.value.target}${chiHoangDao.value ? " (hoàng đạo)" : ""}`;
    const safeTarget = String(result.value.target || "").replace("/", "-");
    const info = downloadAuspiciousMonthIcs(cacNgay.value, result.value.tuoi, label, `lich-ngay-${safeTarget || "thang"}.ics`);
    icsStatus.value = `Đã tải ${cacNgay.value.length} ngày (${info.filename}).`;
  } catch {
    icsStatus.value = "Chưa xuất được tệp .ics.";
  }
}

function xuatGioNgay(day) {
  if (!day || !result.value) return;
  try {
    const info = downloadAuspiciousDayIcs(day, result.value.tuoi);
    ctStatus.value = `Đã tải giờ hoàng đạo (${info.filename}).`;
  } catch {
    ctStatus.value = "Chưa xuất được tệp .ics cho ngày này.";
  }
}

async function saoChepNgay(day) {
  if (!day || !result.value) return;
  const text = buildAuspiciousDaySummary(day, result.value.tuoi);
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    ctStatus.value = "Đã sao chép tóm tắt ngày (không kèm ngày sinh).";
  } catch {
    ctStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}
</script>

<template>
  <div class="ln-panel">
    <header class="ln-dau">
      <h2>Lịch ngày theo sách: hoàng đạo, hắc đạo, ngày kỵ tuổi</h2>
      <p class="ln-dan">
        Mục này chép lại điều sách lịch ghi cho từng ngày của một tháng: ngày thuộc thần hoàng đạo hay hắc đạo nào, giờ
        hoàng đạo trong ngày, và những ngày sách dặn tuổi của bạn nên tránh. Máy không chấm điểm, không xếp hạng ngày;
        chọn ngày nào cho việc gì là việc của người xem lịch.
      </p>
    </header>

    <section class="ln-form">
      <p v-if="coHoSo" class="ln-ho-so">
        Ngày sinh lấy từ hồ sơ đang xem: <b>{{ form.birth_date.split("-").reverse().join("/") }}</b>.
      </p>
      <label v-else>Ngày sinh (dương lịch)
        <input v-model="form.birth_date" type="date" />
      </label>
      <label>Năm cần xem
        <input v-model.number="form.target_year" type="number" min="1900" max="2100" />
      </label>
      <label>Tháng (dương lịch)
        <select v-model.number="form.target_month">
          <option v-for="m in 12" :key="m" :value="m">Tháng {{ m }}</option>
        </select>
      </label>
      <button class="ln-nut" :disabled="loading" @click="compute">{{ loading ? "Đang lập…" : "Xem lịch tháng" }}</button>
      <button type="button" class="ln-nut ln-nut-phu" :disabled="loading" @click="xemThangTet2027">Tháng Tết 2027 (02/2027)</button>
    </section>

    <p v-if="error" class="ln-loi" role="alert">{{ error }}</p>

    <template v-if="result">
      <section class="ln-khoi">
        <h3>Tuổi {{ result.tuoi.can }} {{ result.tuoi.chi }} (năm âm lịch {{ result.tuoi.nam_am_lich }})</h3>
        <p>
          Sách viết: «{{ result.tuoi.cau }}»<template v-if="result.tuoi.trang_cau"> (tr. {{ result.tuoi.trang_cau }})</template>. Bảng «những ngày kỵ cho các tuổi»<template v-if="result.tuoi.trang">
          (tr. {{ result.tuoi.trang }})</template> ghi cho tuổi này bốn ngày: <b>{{ result.tuoi.ngay_ky.join(", ") }}</b>.
        </p>
        <p v-if="result.tuoi.in_sai" class="ln-nho">{{ result.tuoi.in_sai }}</p>
        <p>
          Tháng {{ Number(result.target.split("/")[0]) }}/{{ result.target.split("/")[1] }}: {{ result.dem.hoang_dao }} ngày hoàng đạo, {{ result.dem.hac_dao }} ngày hắc đạo;
          {{ result.dem.ky_tuoi }} ngày rơi vào bốn ngày kỵ của tuổi.
        </p>
        <p v-if="result.target === '02/2027'" class="ln-tet-banner" role="note" data-test="auspicious-tet-2027-banner">
          {{ TET_2027_MILESTONE }}
        </p>
      </section>

      <section class="ln-khoi">
        <div class="ln-loc-bar">
          <label class="ln-loc"><input v-model="chiHoangDao" type="checkbox" /> Chỉ hiện ngày hoàng đạo không kỵ tuổi ({{ result.dem.hoang_dao_khong_ky }} ngày)</label>
          <button
            type="button"
            class="ln-nut ln-nut-nho ln-nut-phu"
            data-test="auspicious-month-ics-btn"
            :disabled="!cacNgay.length"
            @click="xuatLichThang"
          >Xuất {{ cacNgay.length }} ngày (.ics)</button>
          <span v-if="icsStatus" class="ln-nho" role="status" aria-live="polite" data-test="auspicious-month-ics-status">{{ icsStatus }}</span>
        </div>
        <table class="ln-bang">
          <thead>
            <tr><th>Dương lịch</th><th>Âm lịch</th><th>Can chi ngày</th><th>Thần của ngày</th><th>Giờ hoàng đạo</th></tr>
          </thead>
          <tbody>
            <template v-for="d in cacNgay" :key="d.date">
              <tr :class="{ 'ln-hoang': d.than.loai === 'hoàng đạo', 'ln-ky': d.ky_tuoi }" @click="ngayMo = ngayMo === d.date ? null : d.date">
                <td>{{ d.ngay }}/{{ Number(result.target.split("/")[0]) }} <small>{{ d.thu }}</small></td>
                <td>{{ amLich(d.am_lich) }}</td>
                <td>{{ d.can }} {{ d.chi }} <b v-if="d.ky_tuoi" class="ln-nhan-ky">kỵ tuổi {{ result.tuoi.can }} {{ result.tuoi.chi }}</b></td>
                <td>{{ d.than.ten }} <small>({{ d.than.loai }})</small></td>
                <td><small>{{ d.gio_hoang_dao.map((g) => g.chi).join(", ") }}</small></td>
              </tr>
              <tr v-if="ngayMo === d.date" class="ln-chi-tiet">
                <td colspan="5">
                  <p>Sách ghi về {{ d.than.ten }} {{ d.than.loai }}: «{{ d.than.cau }}»<template v-if="d.than.trang"> (tr. {{ d.than.trang }})</template></p>
                  <p>Giờ hoàng đạo của ngày {{ d.chi }}:
                    <span v-for="(g, i) in d.gio_hoang_dao" :key="g.chi">{{ i ? " · " : "" }}{{ g.chi }} ({{ g.gio }}, {{ g.than }})</span>.
                  </p>
                  <p v-if="d.ky_tuoi">Ngày {{ d.can }} {{ d.chi }} nằm trong bốn ngày<template v-if="result.tuoi.trang"> bảng tr. {{ result.tuoi.trang }}</template><template v-else> kỵ</template> ghi cho tuổi {{ result.tuoi.can }} {{ result.tuoi.chi }}.</p>
                  <div class="ln-ct-actions">
                    <button
                      type="button"
                      class="ln-nut ln-nut-nho ln-nut-phu"
                      data-test="auspicious-day-ics-btn"
                      @click.stop="xuatGioNgay(d)"
                    >Lưu giờ hoàng đạo (.ics)</button>
                    <button
                      type="button"
                      class="ln-nut ln-nut-nho ln-nut-phu"
                      data-test="auspicious-day-copy-btn"
                      @click.stop="saoChepNgay(d)"
                    >Sao chép tóm tắt ngày</button>
                    <span v-if="ctStatus" class="ln-nho" role="status" aria-live="polite" data-test="auspicious-day-status">{{ ctStatus }}</span>
                  </div>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
        <p class="ln-nho">Bấm vào một ngày để xem lời sách về thần của ngày ấy và giờ hoàng đạo kèm khung giờ.</p>
      </section>

      <section class="ln-khoi ln-nguon">
        <h3>Sách tính thế nào</h3>
        <p>Ngày: «{{ result.cach_tinh.ngay.cau }}»<template v-if="result.cach_tinh.ngay.trang"> (tr. {{ result.cach_tinh.ngay.trang }})</template>; các tháng sau khởi ở Dần, Thìn, Ngọ, Thân, Tuất. Từ ngày Thanh long đi thuận mười hai chi: {{ result.vong.map((v) => v.ten).join(" → ") }}.</p>
        <p>Giờ: «{{ result.cach_tinh.gio.cau }}»<template v-if="result.cach_tinh.gio.trang"> (tr. {{ result.cach_tinh.gio.trang }})</template>.</p>
        <p>Về hắc đạo, sách dặn: «{{ result.cach_tinh.hac_dao.cau }}»<template v-if="result.cach_tinh.hac_dao.trang"> (tr. {{ result.cach_tinh.hac_dao.trang }})</template></p>
        <p>{{ result.doi_chieu.giong }} Nhận xét chung về cả phép này: «{{ result.doi_chieu.cau }}» ({{ result.doi_chieu.sach }}<template v-if="result.doi_chieu.trang">, tr. {{ result.doi_chieu.trang }}</template>).</p>
        <p class="ln-nho">{{ result.cho_sach_lech }}</p>
        <p class="ln-nho">{{ result.quy_uoc }}</p>
        <p class="ln-nho">Nguồn: {{ result.nguon }}. {{ result.ghi_chu }}</p>
      </section>
    </template>

    <p class="ln-pdf-wrap" data-test="auspicious-tet-2027-pdf-wrap">
      <span>Ấn phẩm nghiên cứu mở (14 trang A4):</span>
      <a
        class="ln-pdf-link"
        data-test="auspicious-tet-2027-pdf"
        href="/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >Tải Cẩm nang Trạch Nhật &amp; Xông Đất Tết 2027 (PDF)</a>
    </p>
  </div>
</template>

<style scoped>
.ln-panel { padding: 0.5rem 0; color: var(--read-text); }
.ln-dau h2 { margin: 0 0 0.45rem; font-family: var(--font-display); color: var(--read-heading); font-size: 1.25rem; }
.ln-dan, .ln-khoi p { font-size: 0.9375rem; line-height: 1.65; color: var(--read-text-soft); margin: 0 0 0.65rem; }
.ln-form { display: flex; gap: 0.85rem; flex-wrap: wrap; align-items: flex-end; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; padding: 0.95rem 1rem; margin-bottom: 1.1rem; }
.ln-form label { display: flex; flex-direction: column; font-size: 0.875rem; color: var(--read-text-dim); gap: 0.25rem; }
.ln-form input, .ln-form select { min-height: 40px; padding: 0.4rem 0.6rem; background: var(--read-bg); border: 1px solid var(--read-border); color: var(--read-text); border-radius: 6px; font-size: 0.9rem; font-variant-numeric: tabular-nums; }
.ln-ho-so { flex-basis: 100%; margin: 0; font-size: 0.9rem; color: var(--read-text-soft); }
.ln-nut { min-height: 40px; padding: 0.5rem 1.2rem; border-radius: 6px; border: 1px solid var(--read-btn-bg); background: var(--read-btn-bg); color: var(--read-btn-fg); font-weight: 700; cursor: pointer; }
.ln-nut:disabled { opacity: 0.6; cursor: wait; }
.ln-nut-phu { background: var(--read-cite-bg); color: var(--read-heading); border-color: var(--read-border-strong, var(--read-border)); }
.ln-nut-phu:hover:not(:disabled) { background: var(--read-surface); }
.ln-loi { color: var(--read-vermilion-text); font-size: 0.9rem; }
.ln-khoi { margin-bottom: 1.15rem; }
.ln-khoi h3 { margin: 0 0 0.45rem; font-family: var(--font-display); font-size: 1.05rem; color: var(--read-heading); }
.ln-loc-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 0.65rem; margin-bottom: 0.55rem; }
.ln-loc { display: flex; gap: 0.45rem; align-items: center; font-size: 0.9rem; color: var(--read-text-soft); }
.ln-nut-nho { min-height: 36px; padding: 0.3rem 0.75rem; font-size: 0.84rem; font-weight: 600; }
.ln-ct-actions { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; margin-top: 0.45rem; }
.ln-loc input { width: auto; min-height: 0; margin: 0; accent-color: var(--read-rule); }
.ln-bang { width: 100%; border-collapse: collapse; font-size: 0.9rem; font-variant-numeric: tabular-nums; }
.ln-bang th, .ln-bang td { text-align: left; padding: 0.45rem 0.55rem; border-bottom: 1px solid var(--read-border); vertical-align: top; }
.ln-bang th { font-size: 0.8125rem; font-weight: 600; color: var(--read-text-dim); }
.ln-bang tbody tr { cursor: pointer; }
.ln-bang tbody tr:hover { background: var(--read-bg-soft); }
.ln-bang tr.ln-hoang td:nth-child(4) { color: var(--read-heading); font-weight: 600; }
.ln-bang tr.ln-ky td { background: var(--read-cite-bg); }
.ln-nhan-ky { display: inline-block; margin-left: 0.35rem; font-size: 0.78rem; font-weight: 600; color: var(--read-vermilion-text); }
.ln-chi-tiet td { background: var(--read-bg-soft); cursor: default; }
.ln-chi-tiet p { margin: 0.2rem 0; font-size: 0.875rem; }
.ln-nho { font-size: 0.84rem !important; color: var(--read-text-dim) !important; }
.ln-tet-banner { padding: 0.55rem 0.75rem; border-left: 3px solid var(--read-rule); border-radius: 6px; background: var(--read-cite-bg); color: var(--read-text); font-size: 0.875rem; }
.ln-pdf-wrap { display: flex; flex-wrap: wrap; align-items: center; gap: 0.5rem; margin: 1rem 0 0; padding: 0.65rem 0.85rem; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-surface-elevated, var(--read-bg-soft)); font-size: 0.875rem; color: var(--read-text-dim); }
.ln-pdf-link { color: var(--read-han, var(--read-heading)); font-weight: 600; text-decoration: underline; }
@media (max-width: 640px) {
  .ln-bang th:nth-child(5), .ln-bang td:nth-child(5) { display: none; }
}
</style>
