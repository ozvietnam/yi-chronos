<script setup>
/**
 * Lịch ngày của một tháng theo sách «Chọn việc theo lịch âm»: mỗi ngày thuộc thần hoàng đạo hay hắc đạo nào,
 * giờ hoàng đạo, và ngày nào sách dặn tuổi của người xem nên tránh. Không chấm điểm, không xếp hạng.
 * Ngày sinh lấy từ hồ sơ đang xem; chưa có hồ sơ thì nhập tại chỗ.
 */
import { ref, computed, onMounted, watch } from "vue";
import { activePerson } from "../../stores/userDataStore.js";

// Mặc định là tháng tới: người ta xem lịch cho việc sắp làm.
const _nay = new Date();
const _thangToi = new Date(_nay.getFullYear(), _nay.getMonth() + 1, 1);

const form = ref({ birth_date: "", birth_hour: 8, target_year: _thangToi.getFullYear(), target_month: _thangToi.getMonth() + 1 });
const result = ref(null);
const loading = ref(false);
const error = ref("");
const chiHoangDao = ref(false);
const ngayMo = ref(null);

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

async function compute() {
  if (!form.value.birth_date) { error.value = "Bạn nhập ngày sinh trước đã."; return; }
  loading.value = true;
  error.value = "";
  result.value = null;
  ngayMo.value = null;
  try {
    const birth_iso = `${form.value.birth_date}T${String(form.value.birth_hour).padStart(2, "0")}:00:00`;
    const r = await fetch("/api/yi-wiki/auspicious-day", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ birth_iso, target_year: Number(form.value.target_year), target_month: Number(form.value.target_month) }),
    });
    const d = await r.json();
    if (d.status !== "ok") { error.value = d.message || "Chưa lập được lịch tháng."; return; }
    result.value = d;
  } catch (e) {
    error.value = "Chưa lập được lịch tháng. Bạn thử lại sau.";
  } finally {
    loading.value = false;
  }
}

const cacNgay = computed(() => {
  const ds = result.value?.cac_ngay || [];
  return chiHoangDao.value ? ds.filter((d) => d.than.loai === "hoàng đạo" && !d.ky_tuoi) : ds;
});
const amLich = (a) => `${a.ngay}/${a.thang}${a.nhuan ? " nhuận" : ""}`;
</script>

<template>
  <div class="ln-panel">
    <header class="ln-dau">
      <h2>📅 Lịch ngày theo sách: hoàng đạo, hắc đạo, ngày kỵ tuổi</h2>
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
    </section>

    <p v-if="error" class="ln-loi">{{ error }}</p>

    <template v-if="result">
      <section class="ln-khoi">
        <h3>Tuổi {{ result.tuoi.can }} {{ result.tuoi.chi }} (năm âm lịch {{ result.tuoi.nam_am_lich }})</h3>
        <p>
          Sách viết: «{{ result.tuoi.cau }}» (tr. {{ result.tuoi.trang_cau }}). Bảng «những ngày kỵ cho các tuổi»
          (tr. {{ result.tuoi.trang }}) ghi cho tuổi này bốn ngày: <b>{{ result.tuoi.ngay_ky.join(", ") }}</b>.
        </p>
        <p v-if="result.tuoi.in_sai" class="ln-nho">{{ result.tuoi.in_sai }}</p>
        <p>
          Tháng {{ Number(result.target.split("/")[0]) }}/{{ result.target.split("/")[1] }}: {{ result.dem.hoang_dao }} ngày hoàng đạo, {{ result.dem.hac_dao }} ngày hắc đạo;
          {{ result.dem.ky_tuoi }} ngày rơi vào bốn ngày kỵ của tuổi.
        </p>
      </section>

      <section class="ln-khoi">
        <label class="ln-loc"><input v-model="chiHoangDao" type="checkbox" /> Chỉ hiện ngày hoàng đạo không kỵ tuổi ({{ result.dem.hoang_dao_khong_ky }} ngày)</label>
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
                  <p>Sách ghi về {{ d.than.ten }} {{ d.than.loai }}: «{{ d.than.cau }}» (tr. {{ d.than.trang }})</p>
                  <p>Giờ hoàng đạo của ngày {{ d.chi }}:
                    <span v-for="(g, i) in d.gio_hoang_dao" :key="g.chi">{{ i ? " · " : "" }}{{ g.chi }} ({{ g.gio }}, {{ g.than }})</span>.
                  </p>
                  <p v-if="d.ky_tuoi">Ngày {{ d.can }} {{ d.chi }} nằm trong bốn ngày bảng tr. {{ result.tuoi.trang }} ghi cho tuổi {{ result.tuoi.can }} {{ result.tuoi.chi }}.</p>
                </td>
              </tr>
            </template>
          </tbody>
        </table>
        <p class="ln-nho">Bấm vào một ngày để xem lời sách về thần của ngày ấy và giờ hoàng đạo kèm khung giờ.</p>
      </section>

      <section class="ln-khoi ln-nguon">
        <h3>Sách tính thế nào</h3>
        <p>Ngày: «{{ result.cach_tinh.ngay.cau }}» (tr. {{ result.cach_tinh.ngay.trang }}); các tháng sau khởi ở Dần, Thìn, Ngọ, Thân, Tuất. Từ ngày Thanh long đi thuận mười hai chi: {{ result.vong.map((v) => v.ten).join(" → ") }}.</p>
        <p>Giờ: «{{ result.cach_tinh.gio.cau }}» (tr. {{ result.cach_tinh.gio.trang }}).</p>
        <p>Về hắc đạo, sách dặn: «{{ result.cach_tinh.hac_dao.cau }}» (tr. {{ result.cach_tinh.hac_dao.trang }})</p>
        <p>{{ result.doi_chieu.giong }} Tác giả sách ấy nhận xét về cả phép này: «{{ result.doi_chieu.cau }}» ({{ result.doi_chieu.sach }}, tr. {{ result.doi_chieu.trang }}).</p>
        <p class="ln-nho">{{ result.cho_sach_lech }}</p>
        <p class="ln-nho">{{ result.quy_uoc }}</p>
        <p class="ln-nho">Nguồn: {{ result.nguon }}. {{ result.ghi_chu }}</p>
      </section>
    </template>
  </div>
</template>

<style scoped>
.ln-panel { padding: 0.5rem 0; color: var(--read-text, #e2e8f0); }
.ln-dau h2 { margin: 0 0 0.4rem; color: var(--read-heading, #fbbf24); font-size: 1.1rem; }
.ln-dan, .ln-khoi p { font-size: 0.9rem; line-height: 1.65; color: var(--read-text-soft, #cbd5e1); margin: 0 0 0.6rem; }
.ln-form { display: flex; gap: 0.8rem; flex-wrap: wrap; align-items: flex-end; background: var(--read-bg-soft, rgba(15,23,42,0.55)); border: 1px solid var(--read-border, rgba(255,255,255,0.12)); border-radius: 6px; padding: 0.85rem 1rem; margin-bottom: 1rem; }
.ln-form label { display: flex; flex-direction: column; font-size: 0.8rem; color: var(--read-text-dim, #94a3b8); gap: 0.2rem; }
.ln-form input, .ln-form select { padding: 0.4rem 0.55rem; background: transparent; border: 1px solid var(--read-border, rgba(255,255,255,0.2)); color: var(--read-text, #e2e8f0); border-radius: 4px; font-size: 0.9rem; }
.ln-ho-so { flex-basis: 100%; margin: 0; font-size: 0.88rem; color: var(--read-text-soft, #cbd5e1); }
.ln-nut { padding: 0.5rem 1.1rem; border-radius: 4px; border: 1px solid var(--read-heading, #fbbf24); background: transparent; color: var(--read-heading, #fbbf24); font-weight: 600; cursor: pointer; }
.ln-nut:disabled { opacity: 0.6; cursor: wait; }
.ln-loi { color: #f87171; font-size: 0.9rem; }
.ln-khoi { margin-bottom: 1.1rem; }
.ln-khoi h3 { margin: 0 0 0.4rem; font-size: 1rem; color: var(--read-heading, #fbbf24); }
.ln-loc { display: flex; gap: 0.4rem; align-items: center; font-size: 0.88rem; margin-bottom: 0.5rem; color: var(--read-text-soft, #cbd5e1); }
.ln-bang { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.ln-bang th, .ln-bang td { text-align: left; padding: 0.38rem 0.5rem; border-bottom: 1px solid var(--read-border, rgba(255,255,255,0.1)); vertical-align: top; }
.ln-bang th { font-size: 0.76rem; text-transform: uppercase; letter-spacing: 0.03em; color: var(--read-text-dim, #94a3b8); }
.ln-bang tbody tr { cursor: pointer; }
.ln-bang tr.ln-hoang td:nth-child(4) { color: var(--read-heading, #fbbf24); }
.ln-bang tr.ln-ky td { background: rgba(248, 113, 113, 0.08); }
.ln-nhan-ky { display: inline-block; margin-left: 0.35rem; font-size: 0.74rem; font-weight: 600; color: #f87171; }
.ln-chi-tiet td { background: var(--read-bg-soft, rgba(15,23,42,0.4)); cursor: default; }
.ln-chi-tiet p { margin: 0.2rem 0; font-size: 0.86rem; }
.ln-nho { font-size: 0.82rem !important; color: var(--read-text-dim, #94a3b8) !important; }
@media (max-width: 640px) {
  .ln-bang th:nth-child(5), .ln-bang td:nth-child(5) { display: none; }
}
</style>
