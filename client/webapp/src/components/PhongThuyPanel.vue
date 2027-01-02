<script setup>
import { ref, computed, watch, onBeforeUnmount } from "vue";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import { buildTetScanShareText, downloadTetDayIcs, downloadTetMultiDayIcs } from "../lib/tetIcsExport.js";
import { activePerson } from "../stores/userDataStore.js";

const activeTab = ref("duong_trach");
const ptDualCards = computed(() => {
  const dt = dtResult.value;
  if (!dt) return [];
  const facing = layHinhTuongQuai(dt.la_ban?.quai);
  const cp = dt.bat_trach?.cung_phi;
  const rawQuai = typeof cp?.quai === "string" ? cp.quai.trim() : "";
  const rawLabel = typeof cp?.label === "string" ? cp.label.trim() : "";
  const labelToken = rawLabel ? rawLabel.split(/\s|\(/)[0] : "";
  const candidate = rawQuai || labelToken;
  const cungToken = /^[1-8]$/.test(candidate) ? "" : candidate;
  const kua = layHinhTuongQuai(cungToken);
  if (facing && kua && facing.so === kua.so) {
    return [{ key: "same", role: "Hướng nhà & Cung phi cùng quẻ", data: facing }];
  }
  const out = [];
  if (facing) out.push({ key: "facing", role: "Cung hướng nhà", data: facing });
  if (kua) out.push({ key: "kua", role: "Cung phi gia chủ", data: kua });
  return out;
});
const form = ref({
  facing_deg: 180,
  birth_year: 1988,
  gender: "nam",
  survey_year: Math.min(2100, Math.max(2027, new Date().getFullYear())),
  solar_month_index: 1,
  lat_deg: 21.03,
  magnetic_declination_deg: 0.0,
  trung_cung_mode: "classical",
});

const todayIso = (() => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
})();

const tnForm = ref({
  start_date: todayIso,
  days: 14,
  birth_year: 1988,
});

const tetForm = ref({
  target_date: "2027-02-06",
  purpose: "xuat_hanh",
  birth_year: 1988,
  gender: "nam",
  hour_branch: "Thìn",
  topic_vi: "Khai xuân & hướng đi năm mới",
});

const CHI_HOURS = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const xdForm = ref({
  host_year: 1988,
  target_year: 2027,
  min_guest_year: 1955,
  max_guest_year: 2010,
  top_k: 8,
});

const dtResult = ref(null);
const tnResult = ref(null);
const tetResult = ref(null);
const tetScanItems = ref([]);
const tetScanCopyStatus = ref("");
const tetPhongViResult = ref(null);
const tetQueResult = ref(null);
const xdResult = ref(null);
const xdCopyStatus = ref("");
const loading = ref(false);
const error = ref("");

// Tự đồng bộ năm sinh & giới tính từ hồ sơ đang chọn (khách hoặc tài khoản) để khỏi sửa tay 4 ô.
watch(
  () => [activePerson.value?.birth_datetime_local, activePerson.value?.gender],
  ([birth, g]) => {
    const m = /^(\d{4})/.exec(String(birth || "").trim());
    if (m) {
      const y = Number(m[1]);
      if (y >= 1900 && y <= 2100) {
        form.value.birth_year = y;
        tnForm.value.birth_year = y;
        tetForm.value.birth_year = y;
        xdForm.value.host_year = y;
      }
    }
    if (g != null && String(g).trim()) {
      const low = String(g).toLowerCase();
      const norm = low.includes("nữ") || low.includes("nu") ? "nữ" : "nam";
      form.value.gender = norm;
      tetForm.value.gender = norm;
    }
  },
  { immediate: true },
);

watch(activeTab, () => {
  xdCopyStatus.value = "";
  tetScanCopyStatus.value = "";
});

const TET_2027_DATES = Array.from({ length: 10 }, (_, idx) => {
  const d = 6 + idx;
  return `2027-02-${String(d).padStart(2, "0")}`;
});

watch(
  () => [tetForm.value.purpose, tetForm.value.birth_year],
  () => {
    tetScanItems.value = [];
    tetScanCopyStatus.value = "";
    tetResult.value = null;
  },
);

watch(
  () => [tetForm.value.birth_year, tetForm.value.gender],
  () => {
    tetPhongViResult.value = null;
  },
);

watch(
  () => [tetForm.value.target_date, tetForm.value.hour_branch, tetForm.value.topic_vi],
  () => {
    tetQueResult.value = null;
  },
);

const bandLabelVi = (band) => ({
  uu_tien_cao: "Ưu tiên cao",
  kha_hoa: "Khá hòa hợp",
  trung_binh_hoac_luu_y: "Trung bình / lưu ý",
  nen_tranh_xung: "Nên tránh xung",
}[band] || band);

const compassAngleStyle = computed(() => ({
  transform: `rotate(${Number(form.value.facing_deg) || 0}deg)`,
}));

const stripMdStars = (text) => String(text || "").replace(/\*/g, "");

const cungLabelVi = (num) => {
  const names = { 1: "Khảm (Bắc)", 2: "Khôn (Tây Nam)", 3: "Chấn (Đông)", 4: "Tốn (Đông Nam)", 5: "Trung cung", 6: "Càn (Tây Bắc)", 7: "Đoài (Tây)", 8: "Cấn (Đông Bắc)", 9: "Ly (Nam)" };
  return names[num] ? `Cung ${num} — ${names[num]}` : `Cung ${num}`;
};

const fmtNum = (val, digits = 1) =>
  Number(val ?? 0).toFixed(digits).replace(".", ",");

let actionSeq = 0;
let alive = true;

onBeforeUnmount(() => {
  alive = false;
  actionSeq += 1;
});

function asPlainObj(v) {
  return v && typeof v === "object" && !Array.isArray(v) ? v : null;
}

async function readJsonSafe(r) {
  try {
    return await r.json();
  } catch {
    return null;
  }
}

function errDetail(body) {
  return typeof body?.detail === "string" ? body.detail : undefined;
}

function isValidDuongTrach(d) {
  return Boolean(
    d &&
      asPlainObj(d.la_ban) &&
      asPlainObj(d.vat_ly_kien_truc?.metrics) &&
      asPlainObj(d.bat_trach?.cung_phi) &&
      asPlainObj(d.bat_trach?.du_nien) &&
      asPlainObj(d.phi_tinh) &&
      Array.isArray(d.phi_tinh.cells) &&
      d.phi_tinh.cells.every((c) => asPlainObj(c) && Array.isArray(c.flags)),
  );
}

function isValidTrachNhat(d) {
  return Boolean(
    d &&
      Array.isArray(d.items) &&
      d.items.every((it) =>
        asPlainObj(it) &&
        asPlainObj(it.lunar) &&
        asPlainObj(it.can_chi) &&
        asPlainObj(it.tiet_khi) &&
        asPlainObj(it.truc) &&
        asPlainObj(it.hoang_hac) &&
        asPlainObj(it.nhi_thap_bat_tu) &&
        Array.isArray(it.flags_ky),
      ),
  );
}

function isValidTetDay(d) {
  return Boolean(
    d &&
      typeof d.date === "string" &&
      asPlainObj(d.lunar) &&
      asPlainObj(d.can_chi) &&
      asPlainObj(d.truc) &&
      asPlainObj(d.hoang_hac) &&
      asPlainObj(d.directions) &&
      (d.directions.hac_than == null || asPlainObj(d.directions.hac_than)) &&
      (d.flags_ky == null || Array.isArray(d.flags_ky)) &&
      (d.auspicious_hours == null || (Array.isArray(d.auspicious_hours) && d.auspicious_hours.every(asPlainObj))),
  );
}

function isValidTetPhongVi(d) {
  return Boolean(
    d &&
      asPlainObj(d.cung_phi) &&
      Array.isArray(d.cat_directions) &&
      Array.isArray(d.hung_directions) &&
      asPlainObj(d.tet_day_directions) &&
      asPlainObj(d.phi_tinh),
  );
}

function isValidTetQue(d) {
  return Boolean(d && typeof d.date === "string" && typeof d.chinh_quai === "string");
}

function isValidXongDat(d) {
  if (!d || !asPlainObj(d.host)) return false;
  if (
    d.top_guests != null &&
    (!Array.isArray(d.top_guests) ||
      !d.top_guests.every((g) => asPlainObj(g) && asPlainObj(g.guest) && (g.reasons == null || Array.isArray(g.reasons))))
  ) {
    return false;
  }
  if (d.base_rate_3600 != null) {
    if (!asPlainObj(d.base_rate_3600?.no_clash) || !asPlainObj(d.base_rate_3600?.bands?.uu_tien_cao)) return false;
  }
  return true;
}

function switchTab(tab) {
  actionSeq += 1;
  loading.value = false;
  activeTab.value = tab;
  error.value = "";
}

async function runDuongTrach() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  try {
    const r = await fetch("/api/phong-thuy/duong-trach", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        facing_deg: Number(form.value.facing_deg),
        birth_year: Number(form.value.birth_year),
        gender: form.value.gender,
        survey_year: Number(form.value.survey_year),
        solar_month_index: Number(form.value.solar_month_index),
        lat_deg: Number(form.value.lat_deg),
        magnetic_declination_deg: Number(form.value.magnetic_declination_deg),
        trung_cung_mode: form.value.trung_cung_mode,
      }),
    });
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidDuongTrach(data)) throw new Error(loiDeHieu(0));
    dtResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runTrachNhat() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  try {
    const qs = new URLSearchParams({
      start_date: tnForm.value.start_date,
      days: String(tnForm.value.days),
    });
    if (tnForm.value.birth_year) qs.set("birth_year", String(tnForm.value.birth_year));
    const r = await fetch(`/api/phong-thuy/trach-nhat?${qs.toString()}`);
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidTrachNhat(data)) throw new Error(loiDeHieu(0));
    tnResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runTetXuatHanh() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  try {
    const qs = new URLSearchParams({
      target_date: tetForm.value.target_date,
      purpose: tetForm.value.purpose,
    });
    if (tetForm.value.birth_year) qs.set("birth_year", String(tetForm.value.birth_year));
    const r = await fetch(`/api/phong-thuy/tet-xuat-hanh?${qs.toString()}`);
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidTetDay(data)) throw new Error(loiDeHieu(0));
    tetResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runTetScan10Days() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  tetScanItems.value = [];
  tetScanCopyStatus.value = "";
  try {
    const results = await Promise.all(
      TET_2027_DATES.map(async (targetDate) => {
        const qs = new URLSearchParams({
          target_date: targetDate,
          purpose: tetForm.value.purpose,
        });
        if (tetForm.value.birth_year) qs.set("birth_year", String(tetForm.value.birth_year));
        const r = await fetch(`/api/phong-thuy/tet-xuat-hanh?${qs.toString()}`);
        if (!r.ok) {
          const body = asPlainObj(await readJsonSafe(r));
          throw new Error(loiDeHieu(r.status, errDetail(body)));
        }
        const item = asPlainObj(await readJsonSafe(r));
        if (!isValidTetDay(item)) throw new Error(loiDeHieu(0));
        return item;
      }),
    );
    if (!alive || seq !== actionSeq) return;
    tetScanItems.value = results;
    if (results.length) tetResult.value = results[0];
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

function selectScannedTetDay(item) {
  tetForm.value.target_date = item.date;
  tetResult.value = item;
}

async function runTetPhongVi2027() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  try {
    const qs = new URLSearchParams({
      birth_year: String(tetForm.value.birth_year || 1990),
      gender: tetForm.value.gender || "nam",
      survey_year: "2027",
      solar_month_index: "1",
    });
    const r = await fetch(`/api/phong-thuy/tet-phuong-vi-2027?${qs.toString()}`);
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidTetPhongVi(data)) throw new Error(loiDeHieu(0));
    tetPhongViResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runTetQueDauXuan() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  try {
    const qs = new URLSearchParams({
      target_date: tetForm.value.target_date,
      hour_branch: tetForm.value.hour_branch || "Thìn",
    });
    if ((tetForm.value.topic_vi || "").trim()) qs.set("topic_vi", tetForm.value.topic_vi.trim());
    const r = await fetch(`/api/phong-thuy/tet-que-dau-xuan?${qs.toString()}`);
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidTetQue(data)) throw new Error(loiDeHieu(0));
    tetQueResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

function exportTetDayIcs() {
  if (!tetResult.value) return;
  try {
    downloadTetDayIcs(tetResult.value);
  } catch (e) {
    error.value = e?.message || "Không thể xuất tệp lịch .ics.";
  }
}

function exportTetScanIcs() {
  if (!tetScanItems.value.length) return;
  try {
    downloadTetMultiDayIcs(tetScanItems.value, `xuat-hanh-tet-${tetScanItems.value[0].date}-${tetScanItems.value.length}ngay.ics`);
  } catch (e) {
    error.value = e?.message || "Không thể xuất gói lịch .ics.";
  }
}

async function copyTetScanSummary() {
  const txt = buildTetScanShareText(tetScanItems.value);
  if (!txt) return;
  tetScanCopyStatus.value = "";
  try {
    if (navigator?.clipboard?.writeText) {
      await navigator.clipboard.writeText(txt);
      tetScanCopyStatus.value = "Đã sao chép tóm tắt lịch Tết để gửi gia đình.";
    } else {
      tetScanCopyStatus.value = "Trình duyệt không hỗ trợ sao chép tự động.";
    }
  } catch {
    tetScanCopyStatus.value = "Không sao chép được — vui lòng chọn văn bản thủ công.";
  }
}

async function runXongDat() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  xdCopyStatus.value = "";
  try {
    const qs = new URLSearchParams({
      host_year: String(xdForm.value.host_year),
      target_year: String(xdForm.value.target_year),
      min_guest_year: String(xdForm.value.min_guest_year),
      max_guest_year: String(xdForm.value.max_guest_year),
      top_k: String(xdForm.value.top_k),
      include_base_rate: "true",
    });
    const r = await fetch(`/api/phong-thuy/xong-dat?${qs.toString()}`);
    if (!alive || seq !== actionSeq) return;
    if (!r.ok) {
      const body = asPlainObj(await readJsonSafe(r));
      if (!alive || seq !== actionSeq) return;
      throw new Error(loiDeHieu(r.status, errDetail(body)));
    }
    const data = asPlainObj(await readJsonSafe(r));
    if (!alive || seq !== actionSeq) return;
    if (!isValidXongDat(data)) throw new Error(loiDeHieu(0));
    xdResult.value = data;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

function buildXongDatShareText(res) {
  if (!res?.host) return "";
  const lines = [
    `Gợi ý tuổi Xông Đất Tết ${res.target_year} (${res.target_can_chi})`,
    `Gia chủ: ${res.host_year} (${res.host.can_chi} · ${res.host.nap_am})`,
    `Không lục xung: ${res.clean_no_clash_count}/${res.total_evaluated} năm khách`,
    "",
  ];
  (res.top_guests || []).forEach((g, idx) => {
    lines.push(`${idx + 1}. ${g.guest_year} (${g.guest.can_chi} · ${g.guest.nap_am}) — ${g.total_score}đ · ${bandLabelVi(g.band)}`);
  });
  lines.push(
    "",
    "Gợi ý mang tính tham khảo văn hóa truyền thống đầu xuân tại kinhdich.online (ưu tiên người vui vẻ, hòa hợp).",
  );
  return lines.join("\n");
}

async function copyXongDatSummary() {
  const txt = buildXongDatShareText(xdResult.value);
  if (!txt) return;
  xdCopyStatus.value = "";
  try {
    if (navigator?.clipboard?.writeText) {
      await navigator.clipboard.writeText(txt);
      xdCopyStatus.value = "Đã sao chép gợi ý Xông Đất để gửi gia đình.";
    } else {
      xdCopyStatus.value = "Trình duyệt không hỗ trợ sao chép tự động.";
    }
  } catch {
    xdCopyStatus.value = "Không sao chép được — vui lòng chọn văn bản thủ công.";
  }
}
</script>

<template>
  <section class="pt-panel">
    <header class="pt-header">
      <p class="pt-title">Phong Thủy Dương Trạch &amp; Trạch Nhật</p>
      <p class="pt-sub">
        Tách bạch rõ <strong>Vật lý kiến trúc đo được</strong> khỏi hệ quy ước truyền thống
        Bát Trạch, Phi Tinh và <em>Hiệp Kỷ Biện Phương Thư</em> (cổ thư phạm vi công cộng).
      </p>
      <div class="pt-tabs" role="tablist">
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'duong_trach'"
          class="pt-tab"
          :class="{ active: activeTab === 'duong_trach' }"
          @click="switchTab('duong_trach')"
        >
          Dương Trạch 360°
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'trach_nhat'"
          class="pt-tab"
          :class="{ active: activeTab === 'trach_nhat' }"
          @click="switchTab('trach_nhat')"
        >
          Trạch Nhật Hiệp Kỷ
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'tet_xuat_hanh'"
          class="pt-tab"
          :class="{ active: activeTab === 'tet_xuat_hanh' }"
          @click="switchTab('tet_xuat_hanh')"
        >
          Xuất Hành Tết 2027
        </button>
        <button
          type="button"
          role="tab"
          :aria-selected="activeTab === 'xong_dat'"
          class="pt-tab"
          :class="{ active: activeTab === 'xong_dat' }"
          @click="switchTab('xong_dat')"
        >
          Xông Đất Tết 2027
        </button>
      </div>
    </header>

    <div v-if="error" class="pt-error" role="alert">{{ error }}</div>

    <!-- TAB 1: DƯƠNG TRẠCH -->
    <div v-if="activeTab === 'duong_trach'" class="pt-body">
      <div class="pt-form-grid">
        <label>
          Góc hướng mặt tiền (°)
          <input v-model.number="form.facing_deg" type="number" min="0" max="359.9" step="0.5" />
        </label>
        <label>
          Năm sinh gia chủ
          <input v-model.number="form.birth_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Giới tính
          <select v-model="form.gender">
            <option value="nam">Nam</option>
            <option value="nữ">Nữ</option>
          </select>
        </label>
        <label>
          Vĩ độ nơi ở (°N)
          <select v-model.number="form.lat_deg">
            <option :value="21.03">Hà Nội (21,03°N)</option>
            <option :value="16.05">Đà Nẵng (16,05°N)</option>
            <option :value="10.82">TP.HCM (10,82°N)</option>
          </select>
        </label>
        <label>
          Năm / Tháng tiết khí
          <div class="pt-inline">
            <input v-model.number="form.survey_year" type="number" min="1864" max="2100" />
            <input v-model.number="form.solar_month_index" type="number" min="1" max="12" />
          </div>
        </label>
        <label>
          Quy ước Trung Cung (5)
          <select v-model="form.trung_cung_mode">
            <option value="classical">Cổ điển (5/9 Tây – 4/9 Đông)</option>
            <option value="balanced">Cân bằng (50/50)</option>
          </select>
        </label>
        <label>
          Độ lệch từ thiên văn (°)
          <input v-model.number="form.magnetic_declination_deg" type="number" min="-30" max="30" step="0.1" />
          <span class="pt-muted" data-test="la-ban-declination-ref">Gợi ý: TP.HCM −0,5° · Đà Nẵng −1,0° · Hà Nội −1,5° · Biên giới Bắc −2,0°</span>
        </label>
      </div>

      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runDuongTrach">
          {{ loading ? "Đang tính..." : "Phân tích Dương Trạch" }}
        </button>
      </div>

      <div v-if="dtResult" class="pt-results">
        <div class="pt-reconcile">{{ dtResult.reconciliation_tier_a_vs_c }}</div>

        <div class="pt-grid-3">
          <article class="pt-card">
            <h3>La bàn 24 Sơn</h3>
            <div class="pt-compass-wrap">
              <svg viewBox="0 0 120 120" class="pt-compass" aria-label="Kim la bàn phương hướng">
                <circle cx="60" cy="60" r="52" class="pt-compass-ring" />
                <text x="60" y="18" text-anchor="middle" font-size="9" class="pt-compass-n">Bắc 0°</text>
                <text x="60" y="110" text-anchor="middle" font-size="9" class="pt-compass-lbl">Nam 180°</text>
                <text x="106" y="63" text-anchor="middle" font-size="9" class="pt-compass-lbl">Đ</text>
                <text x="14" y="63" text-anchor="middle" font-size="9" class="pt-compass-lbl">T</text>
                <g :style="compassAngleStyle" style="transform-origin: 60px 60px">
                  <polygon points="60,22 55,60 65,60" class="pt-compass-ptr" />
                  <polygon points="60,96 55,60 65,60" class="pt-compass-tail" />
                </g>
              </svg>
            </div>
            <p><strong>Sơn {{ dtResult.la_ban.son }} ({{ dtResult.la_ban.han }})</strong> · Cung {{ dtResult.la_ban.quai }} ({{ dtResult.la_ban.phuong_vi }})</p>
            <p class="pt-muted">{{ dtResult.la_ban.boundary_note }}</p>
            <p class="pt-muted" data-test="la-ban-base-rate-note">
              Thực nghiệm hình học 360°: 40,00% vòng la bàn (144°) nằm vùng Kiêm hướng (33,33%) hoặc Đại Không Vong (6,67%) — nên hoàn toàn thường gặp.
              Tại Hà Nội (−1,5°), quên trừ độ lệch từ làm 10,00% hướng nhà đổi Sơn; nếu sai số đo ngẫu nhiên có độ lệch chuẩn σ = 3° (phân bố chuẩn), vùng sát ranh đổi Sơn tới 31,37% (so với 5,75% ở chính hướng).
            </p>
          </article>

          <article class="pt-card">
            <h3>Vật lý kiến trúc (đo được)</h3>
            <p class="pt-score">{{ fmtNum(dtResult.vat_ly_kien_truc.metrics.climate_score, 1) }} / 100</p>
            <p><strong>{{ dtResult.vat_ly_kien_truc.metrics.climate_grade }}</strong></p>
            <ul>
              <li>Tải nhiệt nắng chiều: {{ fmtNum(dtResult.vat_ly_kien_truc.metrics.afternoon_heat_risk, 1) }}</li>
              <li>Đón gió Đông Nam hè: {{ fmtNum(dtResult.vat_ly_kien_truc.metrics.cool_breeze_score, 1) }}</li>
              <li>Tỷ lệ vươn mái gợi ý: {{ fmtNum(dtResult.vat_ly_kien_truc.ideal_summer_overhang_ratio, 2) }}</li>
            </ul>
          </article>

          <article class="pt-card">
            <h3>Bát Trạch (quy ước truyền thống)</h3>
            <p><strong>{{ dtResult.bat_trach.cung_phi.label }}</strong></p>
            <p>Du niên hướng nhà: <strong>{{ dtResult.bat_trach.du_nien.ten }}</strong></p>
            <p class="pt-muted">{{ dtResult.bat_trach.du_nien.goi_y }}</p>
            <p class="pt-muted">{{ dtResult.bat_trach.base_rate_note }}</p>
          </article>
        </div>

        <div v-if="ptDualCards.length" class="pt-dual-imagery" data-test="phong-thuy-dual-imagery">
          <div v-for="card in ptDualCards" :key="card.key" class="pt-dual-card">
            <p class="pt-dual-kicker">{{ card.role }} · Quẻ {{ card.data.ten }} ({{ card.data.nhan }})</p>
            <div class="pt-dual-grid">
              <p><strong>Thiên nhiên:</strong> {{ card.data.thien_nhien }}</p>
              <p><strong>Đời sống 2027:</strong> {{ card.data.doi_song_2027 }}</p>
            </div>
            <p class="pt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ card.data.cam_lai }}</p>
          </div>
        </div>

        <article class="pt-card pt-loshu-wrap">
          <h3>Lạc Thư Cửu Cung Phi Tinh — Vận {{ dtResult.phi_tinh.van }} · Năm {{ dtResult.phi_tinh.year }} ({{ dtResult.phi_tinh.year_branch }})</h3>
          <div class="pt-loshu-grid">
            <div v-for="cell in dtResult.phi_tinh.cells" :key="cell.palace" class="pt-loshu-cell">
              <div class="pt-cell-head">{{ cell.quai }} · {{ cell.phuong_vi }}</div>
              <div class="pt-cell-stars">
                <span>Vận {{ cell.van_star }}</span>
                <strong>Năm {{ cell.year_star }}</strong>
                <span>Tháng {{ cell.month_star }}</span>
              </div>
              <div v-if="cell.flags?.length" class="pt-cell-flags">{{ cell.flags.join(" · ") }}</div>
            </div>
          </div>
          <p class="pt-muted">{{ dtResult.phi_tinh.epistemic_note }}</p>
          <p class="pt-muted" data-test="duong-trach-phi-tinh-base-rate">
            Tỷ lệ nền toàn chu kỳ Đại Tam Nguyên 180 năm (1864–2043 · 2.160 đồ bàn tháng):
            không có đồ bàn nào sạch 8/8 hướng (luôn có 3–5/8 hướng mang cờ · trung bình 3,78/8 = 47,22%).
            Theo hướng, Càn (Tây Bắc) mang cờ nhiều nhất (1.200/2.160 = 55,56%), Khảm và Đoài 50,00%, 5 hướng còn lại 44,44%.
            Mọi năm (180/180) đều có 1–3 lần Nhị Ngũ giao gia (55,56% số năm có 3 lần); 432/1.908 (22,64%) lượt Sao đương vận trùng 2/5.
          </p>
        </article>
      </div>
    </div>

    <!-- TAB 2: TRẠCH NHẬT -->
    <div v-else-if="activeTab === 'trach_nhat'" class="pt-body">
      <div class="pt-form-grid">
        <label>
          Ngày bắt đầu
          <input v-model="tnForm.start_date" type="date" />
        </label>
        <label>
          Số ngày quét (1–60)
          <input v-model.number="tnForm.days" type="number" min="1" max="60" />
        </label>
        <label>
          Năm sinh đối chiếu (tuỳ chọn)
          <input v-model.number="tnForm.birth_year" type="number" min="1900" max="2100" />
        </label>
      </div>
      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runTrachNhat">
          {{ loading ? "Đang tính..." : "Xem lịch Trạch Nhật" }}
        </button>
      </div>

      <div v-if="tnResult" class="pt-results">
        <p class="pt-reconcile">
          Tỷ lệ nền dải {{ tnResult.days }} ngày: Hoàng Đạo {{ fmtNum(tnResult.hoang_dao_rate * 100, 1) }}% ·
          Có cờ kỵ truyền thống {{ fmtNum(tnResult.flagged_ky_rate * 100, 1) }}%.
        </p>
        <div class="pt-table-wrap">
          <table class="pt-table">
            <thead>
              <tr>
                <th>Dương / Âm</th>
                <th>Can Chi ngày</th>
                <th>Trực</th>
                <th>Hoàng / Hắc</th>
                <th>28 Tú</th>
                <th>Ghi chú</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="it in tnResult.items" :key="it.date">
                <td>{{ it.date }}<br /><span class="pt-muted">Âm {{ it.lunar.label }}</span></td>
                <td>{{ it.can_chi.day }}<br /><span class="pt-muted">{{ it.tiet_khi.latest }}</span></td>
                <td>{{ it.truc.ten }}</td>
                <td :class="it.hoang_hac.is_hoang_dao ? 'pt-good' : 'pt-muted'">{{ it.hoang_hac.ten }}</td>
                <td>{{ it.nhi_thap_bat_tu.ten_day_du }}</td>
                <td>
                  <span v-if="it.flags_ky?.length">{{ it.flags_ky.join(", ") }}</span>
                  <span v-else>{{ it.summary_label }}</span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="pt-muted">{{ tnResult.epistemic_note }}</p>
      </div>
    </div>

    <!-- TAB 3: XUẤT HÀNH / KHAI TRƯƠNG / MỞ HÀNG TẾT 2027 -->
    <div v-else-if="activeTab === 'tet_xuat_hanh'" class="pt-body">
      <div class="pt-form-grid">
        <label>
          Ngày cần xem (mặc định Mùng 1 Tết 2027)
          <input v-model="tetForm.target_date" type="date" />
        </label>
        <label>
          Mục đích đầu xuân
          <select v-model="tetForm.purpose">
            <option value="xuat_hanh">Xuất hành đầu xuân</option>
            <option value="khai_truong">Khai trương</option>
            <option value="mo_hang">Mở hàng</option>
          </select>
        </label>
        <label>
          Năm sinh đối chiếu (tuỳ chọn)
          <input v-model.number="tetForm.birth_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Giới tính (xem Cung Phi)
          <select v-model="tetForm.gender" class="pt-tet-gender">
            <option value="nam">Nam</option>
            <option value="nữ">Nữ</option>
          </select>
        </label>
        <label>
          Giờ khởi quẻ đầu xuân
          <select v-model="tetForm.hour_branch" class="pt-tet-hour">
            <option v-for="chi in CHI_HOURS" :key="chi" :value="chi">Giờ {{ chi }}</option>
          </select>
        </label>
        <label>
          Chủ đề quẻ đầu xuân
          <input v-model="tetForm.topic_vi" type="text" maxlength="120" placeholder="Khai xuân &amp; hướng đi năm mới" />
        </label>
      </div>
      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runTetXuatHanh">
          {{ loading ? "Đang tính..." : "Xem ngày Xuất Hành / Khai Trương" }}
        </button>
        <button type="button" class="pt-tab pt-btn-scan10" :disabled="loading" @click="runTetScan10Days">
          Quét Mùng 1 → Mùng 10 Tết 2027
        </button>
        <button type="button" class="pt-tab pt-btn-tet-pv" :disabled="loading" @click="runTetPhongVi2027">
          Phương vị đầu năm 2027
        </button>
        <button type="button" class="pt-tab pt-btn-tet-que" :disabled="loading" @click="runTetQueDauXuan">
          Gieo quẻ đầu xuân
        </button>
      </div>
      <p class="pt-muted pt-tet-km-note">
        Đối chiếu hai phái Kỳ Môn dịp Tết Đinh Mùi 2027 (Sách Bổ và Đặt Nhuận): Mùng 1–7 đồng thuận 100%; tính chung cả 10 ngày đầu Tết phân kỳ cục 26,67% (32/120) / hướng 23,33% (28/120), tập trung vào Mùng 8–10.
      </p>
      <div class="pt-tet-overview" data-test="tet2027-year-summary">
        <strong>Toàn cảnh Đinh Mùi 2027:</strong> 354 ngày âm lịch (6 tháng đủ, 6 tháng thiếu, không nhuận) · 29 Chạp là 05/02/2027 (không có đêm 30) · Mùng 1 Tết 06/02/2027 · kết thúc 25/01/2028 · Lập Xuân 04/02/2027 08:45:59 (trước Tết 2 ngày).
        <details class="pt-tier3-drawer" data-tier="3" data-test="tet2027-base-rate-drawer">
          <summary>Đối chiếu tỷ lệ nền 150–151 năm (mở rộng)</summary>
          <div class="pt-tier3-body">
            <span class="pt-muted">Tỷ lệ nền cả năm: Hoàng Đạo 179/354 (50,56%) · có cờ kỵ 133/354 (37,57%) · Hoàng Đạo sạch cờ 107/354 (30,23%, 79 ngày điểm dương).</span>
            <br />
            <span class="pt-muted" data-test="hy-tai-hac-base-rate">Đối chiếu nền 151 năm (55.152 ngày): Hoàng Đạo 50,01% · Hoàng Đạo sạch cờ 30,98% (năm 2027 bình thường). Hỷ Thần chỉ ở 5/8 hướng (0% Bắc/Tây/Đông), Tài Thần ở 7/8 hướng (0% Đông Bắc, theo dị bản Lịch Vạn Sự); Hạc Thần trùng phương Hỷ/Tài 23,33% chu kỳ 60 Hoa Giáp (23,45% năm 2027) — khi xem chi tiết ngày, hệ thống nhắc song song.</span>
            <br />
            <span class="pt-muted" data-test="tet-150y-base-rate">Riêng Mùng 1 Tết (150 năm 1901–2050): tỷ lệ có cờ kỵ thấp hơn 4,33 lần so với cả năm 2027 (chỉ 13/150 = 8,67% mang cờ Nguyệt Phá so với 37,57%; sạch cờ 91,33% so với 62,43%; Hoàng Đạo sạch cờ 77/150 = 51,33%); giai đoạn 2024–2031 là chuỗi duy nhất 8 năm liên tiếp đều Rất thuận theo tiêu chí Xuất hành (đồng hạng chuỗi Hoàng Đạo sạch cờ 1901–1908).</span>
          </div>
        </details>
      </div>

      <div v-if="tetScanItems.length" class="pt-results pt-tet-scan">
        <div class="pt-actions pt-scan-actions">
          <button
            type="button"
            class="pt-tab pt-btn-tet-ics"
            data-test="tet-scan-ics-btn"
            @click="exportTetScanIcs"
          >
            Xuất cả {{ tetScanItems.length }} ngày (.ics)
          </button>
          <button
            type="button"
            class="pt-tab"
            data-test="tet-scan-copy-btn"
            @click="copyTetScanSummary"
          >
            Sao chép tóm tắt {{ tetScanItems.length }} ngày
          </button>
          <span
            v-if="tetScanCopyStatus"
            class="pt-muted"
            role="status"
            aria-live="polite"
            data-test="tet-scan-copy-status"
          >{{ tetScanCopyStatus }}</span>
        </div>
        <div class="pt-table-wrap">
          <table class="pt-table">
            <thead>
              <tr>
                <th>Dương / Âm</th>
                <th>Can Chi</th>
                <th>Trực · Hoàng/Hắc</th>
                <th>Đánh giá</th>
                <th>Hỷ / Tài / Hạc</th>
                <th>Chi tiết</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="it in tetScanItems"
                :key="it.date"
                class="pt-scan10-row"
                :class="{ 'pt-scan10-active': tetResult?.date === it.date }"
              >
                <td><strong>{{ it.date }}</strong><br /><span class="pt-muted">Âm {{ it.lunar.label }}</span></td>
                <td>{{ it.can_chi.day }}</td>
                <td>
                  {{ it.truc.ten }} ·
                  <span :class="it.hoang_hac.is_hoang_dao ? 'pt-good' : 'pt-muted'">{{ it.hoang_hac.ten }}</span>
                </td>
                <td>
                  {{ it.label_vi }}
                  <span v-if="it.flags_ky?.length" class="pt-cell-flags"><br />Lưu ý: {{ it.flags_ky.join(", ") }}</span>
                </td>
                <td class="pt-muted">
                  Hỷ: {{ it.directions?.hy_than }}<br />
                  Tài: {{ it.directions?.tai_than }}<template v-if="it.directions?.hac_than"><br />
                  Hạc: {{ it.directions.hac_than.in_heaven ? "Trên trời" : it.directions.hac_than.direction_vi }}</template>
                  <template v-if="it.directions?.hac_than_overlap_note_vi"><br />
                  <span class="pt-cell-flags" data-test="scan-overlap-warn">Trùng Hỷ/Tài</span></template>
                </td>
                <td>
                  <button type="button" class="pt-tab" @click="selectScannedTetDay(it)">Xem giờ</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="tetResult" class="pt-results">
        <p class="pt-reconcile">
          <strong>{{ tetResult.date }}</strong> (Âm {{ tetResult.lunar.label }} ·
          {{ tetResult.can_chi.day }}, năm {{ tetResult.can_chi.year }}) —
          {{ tetResult.purpose_label_vi }}: <strong>{{ tetResult.label_vi }}</strong>.
          <span v-if="tetResult.owner_compatibility?.ghi_chu"> {{ tetResult.owner_compatibility.ghi_chu }}</span>
        </p>
        <div class="pt-grid-3">
          <article class="pt-card">
            <h3>Trực &amp; Hoàng / Hắc Đạo</h3>
            <p>Trực <strong>{{ tetResult.truc.ten }}</strong> · <span :class="tetResult.hoang_hac.is_hoang_dao ? 'pt-good' : 'pt-muted'">{{ tetResult.hoang_hac.ten }}</span></p>
            <p class="pt-muted">Hợp: {{ tetResult.truc.hop }}</p>
            <p v-if="tetResult.flags_ky?.length" class="pt-cell-flags">Lưu ý: {{ tetResult.flags_ky.join(", ") }}</p>
            <p v-else class="pt-muted">{{ tetResult.purpose_note_vi }}</p>
          </article>
          <article class="pt-card">
            <h3>Phương hướng đầu xuân</h3>
            <ul>
              <li>Hỷ Thần: <strong>{{ tetResult.directions.hy_than }}</strong></li>
              <li>Tài Thần: <strong>{{ tetResult.directions.tai_than }}</strong></li>
              <li v-if="tetResult.directions.hac_than">
                Hạc Thần: <strong>{{ tetResult.directions.hac_than.in_heaven ? "Trên trời (bình hòa)" : `${tetResult.directions.hac_than.direction_vi} (${tetResult.directions.hac_than.gua_vi})` }}</strong>
              </li>
            </ul>
            <p v-if="tetResult.directions.hac_than_overlap_note_vi" class="pt-muted">{{ tetResult.directions.hac_than_overlap_note_vi }}</p>
          </article>
          <article class="pt-card">
            <h3>Giờ Hoàng Đạo ({{ tetResult.auspicious_hours?.length || 0 }} khung)</h3>
            <ul>
              <li v-for="hr in tetResult.auspicious_hours" :key="hr.branch">
                Giờ <strong>{{ hr.branch }}</strong> ({{ hr.time_range }}) — {{ hr.than }}
              </li>
            </ul>
          </article>
        </div>
        <p class="pt-muted">{{ tetResult.base_rate_note }}</p>
        <button type="button" class="pt-tab pt-btn-tet-ics" @click="exportTetDayIcs">
          Thêm vào lịch (.ics)
        </button>
      </div>

      <div v-if="tetPhongViResult" class="pt-results pt-tet-phongvi">
        <div class="pt-grid-3">
          <article class="pt-card">
            <h3>Cung Phi cá nhân ({{ tetPhongViResult.birth_year }})</h3>
            <p><strong>{{ tetPhongViResult.cung_phi.label }}</strong></p>
            <p class="pt-good">Hướng hợp: {{ tetPhongViResult.cat_directions.join(", ") }}</p>
            <p class="pt-muted">Hướng tránh: {{ tetPhongViResult.hung_directions.join(", ") }}</p>
            <p class="pt-muted" data-test="cung-phi-base-rate">
              Tỷ lệ nền: mỗi người luôn có đúng 4/8 hướng hợp (50%); theo quy ước Trung Cung 5 → Khôn/Cấn, 5/9 (55,56%) thuộc Tây Tứ Mệnh và 4/9 (44,44%) thuộc Đông Tứ Mệnh.
            </p>
          </article>
          <article class="pt-card">
            <h3>Mùng 1 Tết ({{ tetPhongViResult.tet_day_date }})</h3>
            <ul>
              <li>Hỷ Thần: <strong>{{ tetPhongViResult.tet_day_directions.hy_than }}</strong></li>
              <li>Tài Thần: <strong>{{ tetPhongViResult.tet_day_directions.tai_than }}</strong></li>
            </ul>
            <p class="pt-muted">{{ stripMdStars(tetPhongViResult.direction_variant_note_vi) }}</p>
          </article>
          <article class="pt-card">
            <h3>Phi Tinh năm {{ tetPhongViResult.survey_year }} (Vận {{ tetPhongViResult.phi_tinh.van }})</h3>
            <ul>
              <li>Trung cung năm: sao <strong>{{ tetPhongViResult.phi_tinh.year_center_star }}</strong></li>
              <li>Thái Tuế: <strong>{{ cungLabelVi(tetPhongViResult.phi_tinh.thai_tue_palace) }}</strong></li>
              <li>Tuế Phá: <strong>{{ cungLabelVi(tetPhongViResult.phi_tinh.tue_pha_palace) }}</strong></li>
              <li>Tam Sát: <strong>{{ cungLabelVi(tetPhongViResult.phi_tinh.tam_sat_palace) }}</strong></li>
            </ul>
          </article>
        </div>
        <p class="pt-muted" data-test="phi-tinh-base-rate">
          Tỷ lệ nền cảnh báo năm (toàn chu kỳ Đại Tam Nguyên 180 năm 1864–2043): mỗi năm luôn có 3–5/8 hướng mang cờ truyền thống (75/70/35 năm · trung bình 3,78/8 = 47,22%; riêng Càn Tây Bắc cao nhất 55,56%).
          <template v-if="tetPhongViResult.survey_year === 2027">
            Riêng năm Đinh Mùi 2027 (sao 9 nhập Trung Cung), có 4/8 hướng mang cờ (Bắc, Tây, Tây Nam, Đông Bắc) và 3 lần Nhị Ngũ giao gia (tháng tiết khí 3 Tây, 9 Bắc, 12 Tây), nên Đông Tứ còn 3/4 hướng hợp sạch cờ và Tây Tứ còn 1/4 (Tây Bắc).
          </template>
          Không có năm nào sạch cả 8/8 hướng — chỉ nên dùng làm gợi ý giữ sạch thoáng, gọn gàng và giảm ồn.
        </p>
        <p class="pt-muted">{{ stripMdStars(tetPhongViResult.epistemic_note) }}</p>
      </div>

      <div v-if="tetQueResult" class="pt-results pt-tet-que">
        <div class="pt-grid-3">
          <article class="pt-card">
            <h3>Quẻ đầu xuân (Mai Hoa)</h3>
            <p>Ngày <strong>{{ tetQueResult.date }}</strong> (Âm {{ tetQueResult.lunar_label }}) · Giờ <strong>{{ tetQueResult.hour_branch }}</strong></p>
            <p class="pt-muted">Chủ đề: {{ tetQueResult.topic_vi }}</p>
          </article>
          <article class="pt-card">
            <h3>Chính · Hỗ · Biến (Hào động {{ tetQueResult.moving_line }})</h3>
            <ul>
              <li>Chính quái: <strong>{{ tetQueResult.chinh_quai }}</strong></li>
              <li>Hỗ quái: <strong>{{ tetQueResult.ho_quai }}</strong></li>
              <li>Biến quái: <strong>{{ tetQueResult.bien_quai }}</strong></li>
            </ul>
          </article>
          <article class="pt-card">
            <h3>Thể ({{ tetQueResult.the_trigram }}) &amp; Dụng ({{ tetQueResult.dung_trigram }})</h3>
            <p><strong>{{ tetQueResult.the_dung_summary_vi }}</strong></p>
            <p class="pt-muted">Biến quái: {{ tetQueResult.bien_summary_vi }}</p>
          </article>
        </div>
        <p class="pt-muted">{{ stripMdStars(tetQueResult.note_vi) }}</p>
      </div>
    </div>

    <!-- TAB 4: XÔNG ĐẤT TẾT 2027 -->
    <div v-else class="pt-body">
      <div class="pt-form-grid">
        <label>
          Năm sinh gia chủ
          <input v-model.number="xdForm.host_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Năm Tết cần xem
          <input v-model.number="xdForm.target_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Từ năm sinh khách
          <input v-model.number="xdForm.min_guest_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Đến năm sinh khách
          <input v-model.number="xdForm.max_guest_year" type="number" min="1900" max="2100" />
        </label>
        <label>
          Số tuổi gợi ý (tối đa)
          <input v-model.number="xdForm.top_k" type="number" min="1" max="30" />
        </label>
      </div>
      <div class="pt-actions">
        <button type="button" class="pt-btn-primary" :disabled="loading" @click="runXongDat">
          {{ loading ? "Đang tính..." : "Gợi ý tuổi Xông Đất" }}
        </button>
      </div>
      <p class="pt-muted pt-xd-symmetry" data-test="xong-dat-symmetry-note">
        Đối chiếu toàn bộ 3.600 cặp Hoa Giáp năm Đinh Mùi 2027: điểm trung bình đồng đều 0,967 ở cả 12/12 tuổi gia chủ; riêng tuổi Mùi không xung 275/300 (91,67%), 11 tuổi khác 250/300 (83,33%).
      </p>
      <p class="pt-muted pt-xd-symmetry" data-test="xong-dat-216k-note">
        Quét trọn 60 năm Hoa Giáp (216.000 bộ ba): tỷ lệ không xung luôn 84,03%, còn nhóm ưu tiên cao dao động 482–568/3.600 (13,39%–15,78%). Năm 2027: Nhâm Ngọ hợp ưu tiên cao với 48/60 (80,00%) tuổi chủ; trong 548 cặp ưu tiên cao có 38 cặp khách Tuất hình Mùi (3 bộ Tam Hình Sửu–Mùi–Tuất) và 21 cặp phạm Trực Thái Tuế Mùi.
      </p>

      <div v-if="xdResult" class="pt-results">
        <p class="pt-reconcile">
          Gia chủ <strong>{{ xdResult.host_year }} ({{ xdResult.host.can_chi }} · {{ xdResult.host.nap_am }})</strong>
          xem Tết <strong>{{ xdResult.target_year }} ({{ xdResult.target_can_chi }})</strong>:
          có <strong>{{ xdResult.clean_no_clash_count }} / {{ xdResult.total_evaluated }}</strong> năm khách không lục xung.
          <template v-if="xdResult.base_rate_3600">
            Tỷ lệ nền toàn bộ {{ xdResult.base_rate_3600.total_pairs }} cặp Hoa Giáp:
            không xung {{ fmtNum(xdResult.base_rate_3600.no_clash.pct, 2) }}% ·
            ưu tiên cao {{ fmtNum(xdResult.base_rate_3600.bands.uu_tien_cao.pct, 2) }}%.
          </template>
        </p>
        <p v-if="xdResult.luu_y_pham_vi_loc" class="pt-muted pt-xd-symmetry" data-test="xong-dat-filter-note">
          {{ String(xdResult.luu_y_pham_vi_loc).replace(/(?:tại trường )?\bluu_y_hinh_hai\b/g, "ngay trong cột Cơ sở đối chiếu") }}
        </p>
        <div class="pt-actions pt-scan-actions">
          <button
            v-if="(xdResult.top_guests || []).length"
            type="button"
            class="pt-tab pt-btn-tet-ics"
            data-test="xong-dat-copy-btn"
            @click="copyXongDatSummary"
          >
            Sao chép gợi ý gửi gia đình
          </button>
          <span v-if="xdCopyStatus" class="pt-muted" role="status" aria-live="polite" data-test="xong-dat-copy-status">{{ xdCopyStatus }}</span>
        </div>
        <div class="pt-table-wrap">
          <table class="pt-table">
            <thead>
              <tr>
                <th>Năm khách</th>
                <th>Can Chi</th>
                <th>Nạp Âm</th>
                <th>Điểm</th>
                <th>Phân nhóm</th>
                <th>Cơ sở đối chiếu</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="g in xdResult.top_guests" :key="g.guest_year" class="pt-xd-row">
                <td><strong>{{ g.guest_year }}</strong></td>
                <td>{{ g.guest.can_chi }}</td>
                <td>{{ g.guest.nap_am }}</td>
                <td class="pt-good">{{ g.total_score }}</td>
                <td>{{ bandLabelVi(g.band) }}</td>
                <td>
                  <span>{{ (g.reasons || []).join("; ") }}</span>
                  <div v-if="Array.isArray(g.luu_y_hinh_hai) && g.luu_y_hinh_hai.length" class="pt-xd-notes" data-test="xong-dat-hinh-hai-notes">
                    <span v-for="note in g.luu_y_hinh_hai" :key="note" class="pt-xd-note-chip">Lưu ý: {{ note }}</span>
                  </div>
                </td>
              </tr>
              <tr v-if="!(xdResult.top_guests || []).length" class="pt-xd-empty">
                <td colspan="6" class="pt-muted">Chưa có tuổi khách phù hợp trong khoảng đã chọn — hãy nới rộng khoảng năm sinh.</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p class="pt-muted">{{ xdResult.disclaimer_vi || "Gợi ý theo quy ước văn hóa dân gian & Hiệp Kỷ để tham khảo chọn người vui vẻ, hòa hợp đầu năm — không phải phán định tốt/xấu tuyệt đối." }}</p>
      </div>
    </div>

    <div class="pt-pdf-box" aria-label="Ấn phẩm PDF Trạch Nhật Tết 2027">
      <p class="pt-pdf-note">Sổ tay phạm vi công cộng (30 ngày tháng Giêng, 60 Hoa Giáp Xông Đất &amp; 8 Cung Phi):</p>
      <div class="pt-pdf-quicklinks">
        <a
          href="/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf"
          target="_blank"
          rel="noopener noreferrer"
        >PDF: Trạch Nhật &amp; Xông Đất Tết 2027</a>
        <a
          href="/api/library/restored-books/phong-thuy-thuc-chung-tong-hop/export-pdf"
          target="_blank"
          rel="noopener noreferrer"
        >PDF: Tổng tập Phong Thủy Thực Chứng v1.0 (7 tr A4)</a>
      </div>
    </div>
  </section>
</template>

<style scoped>
.pt-panel {
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  background: var(--read-bg, #0e0b09);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 16px;
}
.pt-header .pt-title {
  margin: 0 0 6px;
  color: var(--read-han, #e8be5a);
  font-family: var(--font-display, Georgia, serif);
  font-size: 1.5em;
  font-weight: 700;
}
.pt-sub, .pt-muted {
  color: var(--read-text-dim, #bfa98b);
  font-size: 0.9rem;
}
.pt-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}
.pt-body {
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
}
.pt-header {
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
}
.pt-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
}
.pt-tab {
  box-sizing: border-box;
  max-width: 100%;
  min-width: 0;
  padding: 6px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text-soft, #e0d2bc);
  cursor: pointer;
}
.pt-tab:hover {
  background: var(--read-overlay-hover, rgba(232, 190, 90, 0.11));
}
.pt-tab.active {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-rule, #d9a944);
  font-weight: 600;
}
.pt-form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(170px, 100%), 1fr));
  gap: 10px;
  margin: 14px 0;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
}
.pt-form-grid label {
  display: flex;
  flex-direction: column;
  gap: 4px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  font-size: 0.85rem;
  color: var(--read-text-soft, #e0d2bc);
}
.pt-form-grid input,
.pt-form-grid select {
  width: 100%;
  min-width: 0;
  box-sizing: border-box;
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 6px;
  padding: 6px 8px;
  font-size: 0.9rem;
}
.pt-inline { display: flex; flex-wrap: wrap; gap: 6px; }
.pt-inline input { flex: 1 1 120px; width: 100%; min-width: 120px; }
.pt-btn-primary {
  box-sizing: border-box;
  max-width: 100%;
  min-width: 0;
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: 1px solid var(--read-rule, #d9a944);
  border-radius: 8px;
  padding: 8px 16px;
  font-weight: 600;
  cursor: pointer;
}
.pt-btn-primary:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.pt-error {
  margin-top: 10px;
  padding: 8px 12px;
  background: var(--read-vermilion-soft, rgba(184, 50, 31, 0.16));
  color: var(--read-vermilion-text, #f27e68);
  border: 1px solid var(--read-vermilion, #b8321f);
  border-radius: 8px;
}
.pt-reconcile {
  margin: 12px 0;
  padding: 10px 12px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  overflow-wrap: anywhere;
  border-left: 3px solid var(--read-rule, #d9a944);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.10));
  color: var(--read-text, #f0e6d5);
  border-radius: 4px;
}
.pt-grid-3 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 12px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
}
.pt-card {
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  overflow-wrap: anywhere;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 12px;
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
}
.pt-card h3 {
  margin: 0 0 8px;
  color: var(--read-han, #e8be5a);
}
.pt-compass { width: 112px; height: 112px; display: block; margin: 0 auto 8px; }
.pt-compass-ring { fill: var(--read-bg-soft, #16110d); stroke: var(--read-rule, #d9a944); stroke-width: 2; }
.pt-compass-n { fill: var(--read-vermilion-text, #f27e68); font-weight: 700; }
.pt-compass-lbl { fill: var(--read-text-dim, #bfa98b); }
.pt-compass-ptr { fill: var(--read-vermilion, #b8321f); }
.pt-compass-tail { fill: var(--read-han, #e8be5a); opacity: 0.65; }
.pt-score { font-size: 1.5rem; font-weight: 700; color: var(--read-jade-soft, #9ecbb3); margin: 4px 0; }
.pt-dual-imagery {
  margin-top: 12px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
  gap: 10px;
}
.pt-dual-card {
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-left: 3px solid var(--read-rule, #d9a944);
  background: var(--read-bg-soft, #16110d);
}
.pt-dual-card .pt-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading, #fffaf0);
}
.pt-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.pt-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft, #e0d2bc);
}
.pt-dual-card .pt-dual-lai {
  margin-top: 6px;
  color: var(--read-text, #f0e6d5);
}
.pt-loshu-wrap { margin-top: 12px; }
.pt-loshu-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
}
.pt-loshu-cell {
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 8px;
  padding: 8px;
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
}
.pt-cell-head { font-weight: 600; font-size: 0.85rem; color: var(--read-heading, #fffaf0); }
.pt-cell-stars { display: flex; flex-wrap: wrap; gap: 6px; font-size: 0.8rem; margin-top: 4px; color: var(--read-text-soft, #e0d2bc); }
.pt-cell-flags { margin-top: 4px; font-size: 0.75rem; color: var(--read-vermilion-text, #f27e68); }
.pt-results { min-width: 0; max-width: 100%; box-sizing: border-box; }
.pt-table-wrap { min-width: 0; max-width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; box-sizing: border-box; }
.pt-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; color: var(--read-text, #f0e6d5); }
.pt-table th, .pt-table td { border-bottom: 1px solid var(--read-border, rgba(232, 190, 90, 0.21)); padding: 6px 8px; text-align: left; }
.pt-table th { color: var(--read-han, #e8be5a); }
.pt-good { color: var(--read-green, #9ecbb3); font-weight: 600; }
.pt-btn-scan10,
.pt-btn-tet-pv,
.pt-btn-tet-que { margin-left: 0; }
.pt-tet-km-note { margin-top: 8px; min-width: 0; max-width: 100%; overflow-wrap: anywhere; }
.pt-tet-overview {
  margin: 8px 0 0;
  padding: 10px 12px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  overflow-wrap: anywhere;
  border-left: 3px solid var(--read-rule, #d9a944);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.10));
  color: var(--read-text, #f0e6d5);
  border-radius: 4px;
  font-size: 0.85rem;
  line-height: 1.5;
}
.pt-tier3-drawer {
  margin-top: 8px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  padding-top: 6px;
}
.pt-tier3-drawer > summary {
  cursor: pointer;
  color: var(--read-text-dim, #bfa98b);
  font-size: 0.82rem;
  font-weight: 600;
}
.pt-tier3-body {
  margin-top: 6px;
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
}
.pt-xd-symmetry { margin-top: 8px; }
.pt-xd-notes { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 4px; }
.pt-xd-note-chip {
  display: inline-block;
  padding: 2px 7px;
  border-radius: 6px;
  border: 1px solid var(--read-vermilion-text, #f27e68);
  color: var(--read-vermilion-text, #f27e68);
  font-size: 0.75rem;
  line-height: 1.35;
  overflow-wrap: anywhere;
}
.pt-scan10-active { background: var(--read-cite-bg, rgba(232, 190, 90, 0.12)); }
.pt-pdf-box {
  margin-top: 14px;
  padding: 10px 12px;
  min-width: 0;
  max-width: 100%;
  box-sizing: border-box;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
}
.pt-pdf-note { margin: 0; font-size: 0.84rem; color: var(--read-text-dim, #bfa98b); }
.pt-pdf-quicklinks { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; min-width: 0; max-width: 100%; }
.pt-scan-actions { margin-bottom: 8px; }
.pt-pdf-quicklinks a {
  display: inline-flex;
  align-items: center;
  max-width: 100%;
  box-sizing: border-box;
  overflow-wrap: anywhere;
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong, var(--read-border, rgba(232, 190, 90, 0.21)));
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #fffaf0);
  font-size: 0.82rem;
  font-weight: 600;
  text-decoration: none;
}
@media (max-width: 640px) {
  .pt-tabs { flex-wrap: wrap; }
  .pt-tab, .pt-btn-primary, .pt-pdf-quicklinks a {
    min-height: 44px;
    max-width: 100%;
    min-width: 0;
    box-sizing: border-box;
    white-space: normal;
    overflow-wrap: anywhere;
    text-align: center;
  }
  .pt-form-grid { grid-template-columns: 1fr; }
  .pt-form-grid label { width: 100%; min-width: 0; }
  .pt-form-grid input,
  .pt-form-grid select { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .pt-inline { flex-direction: column; }
  .pt-btn-scan10,
  .pt-btn-tet-pv,
  .pt-btn-tet-que { margin-left: 0; margin-top: 0; }
}
</style>
