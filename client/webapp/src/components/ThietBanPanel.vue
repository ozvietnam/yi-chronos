<script setup>
import { ref, computed, onMounted, onBeforeUnmount, watch } from "vue";
import { activePerson, activeBirthDatetime } from "../stores/userDataStore.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { muiDangNhap } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import GioDongHo from "./GioDongHo.vue";

const NGUON_PHU_MAU_LABEL = {
  hien: "chính văn",
  phuc_than: "phục thần",
};
function formatNguonPhuMau(val) {
  return NGUON_PHU_MAU_LABEL[val] || val || "chính văn";
}
const now = new Date();
const hai = (n) => String(n ?? "").padStart(2, "0");
const defaultBirth = `${now.getFullYear()}-${hai(now.getMonth() + 1)}-${hai(now.getDate())}T08:30`;
const birthInput = ref(activeBirthDatetime.value ? activeBirthDatetime.value.slice(0, 16) : defaultBirth);
const gender = ref("nam");
let userEditedBirth = false;
function normalizeGender(raw) {
  const g = String(raw || "").trim().toLowerCase();
  if (g === "nữ" || g === "nu" || g === "female" || g === "f") return "nữ";
  if (g === "nam" || g === "male" || g === "m") return "nam";
  return "";
}
function onBirthInput() {
  userEditedBirth = true;
}
watch(
  activeBirthDatetime,
  (val) => {
    if (val && !userEditedBirth) birthInput.value = val.slice(0, 16);
  },
  { immediate: true },
);
watch(
  () => activePerson.value?.person_key,
  (newKey, oldKey) => {
    if (newKey && newKey !== oldKey) {
      userEditedBirth = false;
      if (activeBirthDatetime.value) birthInput.value = activeBirthDatetime.value.slice(0, 16);
    }
    const g = normalizeGender(activePerson.value?.gender);
    if (g) gender.value = g;
  },
);
watch(
  () => activePerson.value?.gender,
  (raw) => {
    const g = normalizeGender(raw);
    if (g) gender.value = g;
  },
  { immediate: true },
);

const NGU_AM_VI = {
  "宫": "Cung",
  "宮": "Cung",
  "商": "Thương",
  "角": "Giác",
  "徵": "Chủy",
  "羽": "Vũ",
};
const TICH_QUAI_VI = {
  "复": "Phục", "復": "Phục",
  "临": "Lâm", "臨": "Lâm",
  "泰": "Thái",
  "大壮": "Đại Tráng", "大壯": "Đại Tráng",
  "夬": "Quải",
  "乾": "Càn",
  "姤": "Cấu",
  "遁": "Độn", "遯": "Độn",
  "否": "Bĩ",
  "观": "Quan", "觀": "Quan",
  "剥": "Bác", "剝": "Bác",
  "坤": "Khôn",
};
const KHAO_KHAC_VI = {
  "初刻": "Sơ khắc",
  "正刻": "Chính khắc",
  "一刻": "Nhất khắc",
  "二刻": "Nhị khắc",
  "三刻": "Tam khắc",
  "四刻": "Tứ khắc",
  "五刻": "Ngũ khắc",
  "六刻": "Lục khắc",
  "七刻": "Thất khắc",
  "八刻": "Bát khắc",
};
function formatHanGloss(val, map) {
  const s = String(val ?? "").trim();
  if (!s) return "";
  const vi = map[s];
  return vi ? `${vi} (${s})` : s;
}
const chaChi = ref("");
const meChi = ref("");
const searchQuery = ref("");
const seqInput = ref("2472");

const CHI_12 = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const overview = ref(null);
const lapSo = ref(null);
const kaoKhac = ref(null);
const giaTac = ref(null);
const giaTacDualCards = computed(() => {
  const list = giaTac.value?.quai;
  if (!Array.isArray(list) || !list.length) return [];
  const normTru = (v) => (typeof v === "string" ? v.normalize("NFC").trim().toLocaleLowerCase("vi") : "");
  const row = list.find((q) => normTru(q?.tru) === "ngày") || list[0];
  const truRaw = typeof row?.tru === "string" ? row.tru.trim() : "";
  const truLabel = truRaw ? `${truRaw.charAt(0).toLocaleUpperCase("vi")}${truRaw.slice(1)}` : "Trụ chính";
  const upperRaw = typeof row?.upper === "string" ? row.upper.trim() : "";
  const lowerRaw = typeof row?.lower === "string" ? row.lower.trim() : "";
  const upper = upperRaw && !/^[1-8]$/.test(upperRaw) ? layHinhTuongQuai(upperRaw) : null;
  const lower = lowerRaw && !/^[1-8]$/.test(lowerRaw) ? layHinhTuongQuai(lowerRaw) : null;
  if (upper && lower && upper.ten === lower.ten) {
    return [{ key: `same-${upper.ten}`, kicker: `${truLabel} · Thượng & Hạ cùng quẻ · Quẻ ${upper.ten} (${upper.nhan})`, card: upper }];
  }
  const out = [];
  if (upper) out.push({ key: `u-${upper.ten}`, kicker: `${truLabel} · Quẻ Thượng · Quẻ ${upper.ten} (${upper.nhan})`, card: upper });
  if (lower) out.push({ key: `l-${lower.ten}`, kicker: `${truLabel} · Quẻ Hạ · Quẻ ${lower.ten} (${lower.nhan})`, card: lower });
  return out;
});
const verseResult = ref(null);
const searchResults = ref([]);
const loading = ref(false);
const error = ref("");
const activeTab = ref("lap-so");
const copyStatus = ref("");

watch(activeTab, () => { copyStatus.value = ""; });

function buildThietBanShareText(ls) {
  const bm = ls?.ban_menh;
  if (!bm) return "";
  const parts = [
    bm.tien_thien_menh_so != null ? `Tiên thiên: ${bm.tien_thien_menh_so}` : "",
    bm.ngu_am ? `Ngũ âm: ${formatHanGloss(bm.ngu_am, NGU_AM_VI)}` : "",
    bm.ban_menh_so != null ? `Bản mệnh số: ${bm.ban_menh_so}` : "",
    bm.thap_nhi_tich_quai ? `Tích quái: ${formatHanGloss(bm.thap_nhi_tich_quai, TICH_QUAI_VI)}` : "",
    bm.khao_khac ? `Khảo khắc: ${formatHanGloss(bm.khao_khac, KHAO_KHAC_VI)}` : "",
  ].filter(Boolean);
  if (!parts.length) return "";
  return [
    "Tóm tắt Bản Mệnh Thiết Bản (không kèm ngày/giờ sinh cá nhân)",
    parts.join(" · "),
    "Tra cứu tại kinhdich.online — đối chiếu văn bản cổ Thiết Bản Thần Số, không đoán vận.",
  ].join("\n");
}

async function copyBanMenh() {
  const text = buildThietBanShareText(lapSo.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép tóm tắt Bản Mệnh (không kèm ngày giờ sinh).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

const hasBanMenhCopyText = computed(() => Boolean(buildThietBanShareText(lapSo.value)));
const banMenhMuc = computed(() => {
  const list = lapSo.value?.ban_menh?.ban_menh_dieu_van?.muc;
  if (!Array.isArray(list)) return [];
  return list.filter((x) => x && (String(x.vi || "").trim() || String(x.dieu_van || "").trim()));
});

const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);
let actionSeq = 0;
let verseSeq = 0;
let searchSeq = 0;
let alive = true;

onBeforeUnmount(() => {
  alive = false;
  actionSeq += 1;
  verseSeq += 1;
  searchSeq += 1;
});
onMounted(async () => {
  try {
    const r = await fetch("/api/thiet-ban/stats");
    if (!alive) return;
    if (r.ok) {
      let raw = null;
      try { raw = await r.json(); } catch { raw = null; }
      const d = asPlainObj(raw);
      if (alive && d) overview.value = d;
    } else {
      const r2 = await fetch("/api/tam-thuc-thiet-ban/thiet-ban/overview");
      if (!alive) return;
      if (r2.ok) {
        let raw = null;
        try { raw = await r2.json(); } catch { raw = null; }
        const d = asPlainObj(raw);
        if (alive && d) overview.value = d;
      }
    }
  } catch {
    // Khởi tạo nền im lặng khi máy chủ chưa sẵn sàng
  }
});

async function runLapSo() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  lapSo.value = null;
  copyStatus.value = "";
  try {
    const r = await fetch("/api/thiet-ban/lap-so", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        birth_datetime_local: birthInput.value,
        gender: gender.value,
        timezone: muiDangNhap(birthInput.value),
        max_age: 60,
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== actionSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (!d) throw new Error(loiDeHieu(0));
    lapSo.value = d;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runKaoKhac() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  kaoKhac.value = null;
  try {
    const r = await fetch("/api/thiet-ban/kao-khac", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        birth_datetime_local: birthInput.value,
        cha_chi: chaChi.value || null,
        me_chi: meChi.value || null,
        timezone: muiDangNhap(birthInput.value),
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== actionSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (!d) throw new Error(loiDeHieu(0));
    kaoKhac.value = d;
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function runGiaTac() {
  const seq = ++actionSeq;
  loading.value = true;
  error.value = "";
  giaTac.value = null;
  try {
    const r = await fetch("/api/thiet-ban/bat-quai-gia-tac", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        birth_datetime_local: birthInput.value,
        timezone: muiDangNhap(birthInput.value),
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== actionSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (!d) throw new Error(loiDeHieu(0));
    giaTac.value = {
      ...d,
      quai: Array.isArray(d.quai) ? d.quai.filter(asPlainObj) : [],
    };
  } catch (e) {
    if (alive && seq === actionSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === actionSeq) loading.value = false;
  }
}

async function lookupVerse() {
  const seq = ++verseSeq;
  error.value = "";
  verseResult.value = null;
  const no = Number(seqInput.value);
  if (!Number.isInteger(no) || no < 1 || no > 13000) {
    error.value = "Số điều văn cần nằm trong khoảng 1–13.000.";
    return;
  }
  try {
    const r = await fetch(`/api/thiet-ban/verse/${no}`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== verseSeq) return;
    const j = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof j?.detail === "string" ? j.detail : ""));
    if (!j || !asPlainObj(j.verse)) throw new Error(loiDeHieu(0));
    verseResult.value = j.verse;
  } catch (e) {
    if (alive && seq === verseSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  }
}

async function runSearch() {
  const seq = ++searchSeq;
  error.value = "";
  searchResults.value = [];
  const q = searchQuery.value.trim();
  if (!q) return;
  try {
    const r = await fetch(`/api/thiet-ban/search?q=${encodeURIComponent(q)}&limit=15`);
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== searchSeq) return;
    const j = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof j?.detail === "string" ? j.detail : ""));
    if (!j || !Array.isArray(j.results)) throw new Error(loiDeHieu(0));
    searchResults.value = j.results.filter(asPlainObj);
  } catch (e) {
    if (alive && seq === searchSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  }
}
</script>

<template>
  <section class="tb-panel" aria-label="Thiết Bản Thần Số">
    <header class="tb-header">
      <div>
        <p class="tb-title">Thiết Bản Thần Số</p>
        <p class="tb-subtitle">
          Kho đối chiếu bản in gốc <strong>18.767</strong> điều văn (12.009 bản chính + 6.758 bản đồ giải) ·
          Khung <strong>Khảo Khắc</strong> (96 sơ khắc 8×12 / 120 tiểu khắc 10×12).
        </p>
      </div>
      <div class="tb-badge">Cổ thư phạm vi công cộng · Đọc cấu trúc</div>
    </header>

    <div class="tb-note">
      Nguyên tắc đối chiếu nguồn: chỉ hiển thị con số và câu trích thật từ bản in gốc đã kiểm chứng;
      xem đây là tư liệu cổ số tham khảo, không phải phán định số phận.
    </div>

    <div class="tb-stats" v-if="overview">
      <div class="tb-stat-card">
        <span class="tb-stat-label">Điều văn bản chính / tổng kho</span>
        <strong class="tb-stat-val">{{ overview.total ? `${overview.total} (bản chính)` : (overview.corpus?.ready && overview.corpus?.tong_dieu_van ? overview.corpus.tong_dieu_van : "—") }}</strong>
      </div>
      <div class="tb-stat-card">
        <span class="tb-stat-label">Khung Khảo Khắc</span>
        <strong class="tb-stat-val">96 / 120 khắc</strong>
      </div>
      <div class="tb-stat-card">
        <span class="tb-stat-label">Dải số bản chính</span>
        <strong class="tb-stat-val">991 – 13.000</strong>
      </div>
    </div>

    <ActivePersonBar />

    <nav class="tb-tabs" role="tablist">
      <button type="button" :class="{ active: activeTab === 'lap-so' }" @click="activeTab = 'lap-so'">Lập Số Bản Mệnh</button>
      <button type="button" :class="{ active: activeTab === 'kao-khac' }" @click="activeTab = 'kao-khac'">Khảo Khắc 120</button>
      <button type="button" :class="{ active: activeTab === 'gia-tac' }" @click="activeTab = 'gia-tac'">Bát Quái Gia Tắc</button>
      <button type="button" :class="{ active: activeTab === 'tra-cuu' }" @click="activeTab = 'tra-cuu'">Tra Điều Văn</button>
    </nav>

    <div class="tb-form-card" v-if="activeTab !== 'tra-cuu'">
      <div class="tb-grid">
        <label class="tb-field">
          <span>Ngày giờ sinh (dương lịch)</span>
          <input v-model="birthInput" type="datetime-local" class="tb-input-birth" @input="onBirthInput" />
        </label>
        <label class="tb-field" v-if="activeTab === 'lap-so'">
          <span>Giới tính</span>
          <select v-model="gender" class="tb-select-gender">
            <option value="nam">Nam</option>
            <option value="nữ">Nữ</option>
          </select>
        </label>
        <label class="tb-field" v-if="activeTab === 'kao-khac'">
          <span>Địa chi năm sinh cha</span>
          <select v-model="chaChi" class="tb-select-cha">
            <option value="">(Chưa chọn)</option>
            <option v-for="c in CHI_12" :key="c" :value="c">{{ c }}</option>
          </select>
        </label>
        <label class="tb-field" v-if="activeTab === 'kao-khac'">
          <span>Địa chi năm sinh mẹ</span>
          <select v-model="meChi" class="tb-select-me">
            <option value="">(Chưa chọn)</option>
            <option v-for="c in CHI_12" :key="c" :value="c">{{ c }}</option>
          </select>
        </label>
      </div>

      <GioDongHo :sinh="birthInput" chi-nho />

      <details v-if="activeTab === 'lap-so'" class="tb-base-rate-drawer" data-tier="3" data-test="thiet-ban-lap-so-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (Lập Số)</summary>
        <p class="tb-base-rate" data-test="thiet-ban-lap-so-base-rate">
          <b>Lưu ý tỷ lệ nền (Lập Số):</b> bảng gốc có <code>750</code> mã Bản Mệnh (<code>181–930</code>) và
          <code>1.500</code> ô Sơ/Chính Khắc (<code>1.499</code> ô nguyên bản + <code>1</code> ô bù đối xứng
          <code>Chính khắc · mã 700 → quẻ Độn</code>; <code>749/749</code> cặp đảo 6 hào). Có <code>256/288</code> (<code>88,89%</code>)
          nhóm độ lệch đủ 4 hạng mục (<code>32/288 = 11,11%</code> thiếu: tài năng <code>18</code>, tài vận
          <code>8</code>, huynh đệ <code>6</code>).
        </p>
      </details>
      <details v-else-if="activeTab === 'kao-khac'" class="tb-base-rate-drawer" data-tier="3" data-test="thiet-ban-kao-khac-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (60 Hoa Giáp)</summary>
        <p class="tb-base-rate" data-test="thiet-ban-kao-khac-base-rate">
          <b>Lưu ý tỷ lệ nền (60 Hoa Giáp):</b> Khảo Khắc chỉ sinh <code>27/64</code> (<code>42,19%</code>) quẻ
          (hạ quái <code>4/8</code>: Cấn <code>25</code>, Khôn <code>12</code>, Càn <code>12</code>, Tốn <code>11</code>;
          vắng Chấn/Khảm/Đoài/Ly). Tuổi gợi ý tập trung ở Tỵ <code>12</code>, Ngọ <code>9</code>, Hợi <code>9</code>
          (<code>30/60 = 50,00%</code>) và vắng Dần/Thân/Dậu (<code>0/60</code>); mức trùng ngẫu nhiên với cha hoặc mẹ
          là <code>15,97%</code> (<code>9/144 = 6,25%</code> cặp cha–mẹ đều trượt).
        </p>
      </details>

      <div class="tb-actions">
        <button v-if="activeTab === 'lap-so'" type="button" class="btn-primary tb-run-btn" :disabled="loading" @click="runLapSo">
          {{ loading ? "Đang tính..." : "Lập số Thiết Bản" }}
        </button>
        <button v-else-if="activeTab === 'kao-khac'" type="button" class="btn-primary tb-run-btn" :disabled="loading" @click="runKaoKhac">
          {{ loading ? "Đang đối chiếu..." : "Đối chiếu Khảo Khắc" }}
        </button>
        <button v-else type="button" class="btn-primary tb-run-btn" :disabled="loading" @click="runGiaTac">
          {{ loading ? "Đang tính..." : "Tính Bát Quái Gia Tắc" }}
        </button>
      </div>
    </div>

    <div class="tb-form-card" v-else>
      <div class="tb-grid">
        <label class="tb-field">
          <span>Tra theo số điều (1–13.000)</span>
          <div class="tb-inline">
            <input v-model="seqInput" type="number" min="1" max="13000" class="tb-input-seq" />
            <button type="button" class="btn-primary tb-lookup-btn" @click="lookupVerse">Tra số</button>
          </div>
        </label>
        <label class="tb-field">
          <span>Tìm từ khóa (chữ Hán hoặc tiếng Việt)</span>
          <div class="tb-inline">
            <input v-model="searchQuery" type="text" placeholder="vd: 父母 hoặc gia đạo" class="tb-input-search" />
            <button type="button" class="btn-primary tb-search-btn" @click="runSearch">Tìm</button>
          </div>
        </label>
      </div>
    </div>

    <p v-if="error" class="tb-error" role="alert">{{ error }}</p>

    <div v-if="activeTab === 'lap-so' && lapSo" class="tb-result">
      <h3>Bản Mệnh Thiết Bản</h3>
      <div v-if="lapSo.ban_menh" class="tb-bm-meta">
        <span v-if="lapSo.ban_menh.tien_thien_menh_so != null" class="tb-chip">
          Tiên thiên: <strong>{{ lapSo.ban_menh.tien_thien_menh_so }}</strong>
        </span>
        <span v-if="lapSo.ban_menh.ngu_am" class="tb-chip">
          Ngũ âm: <strong>{{ formatHanGloss(lapSo.ban_menh.ngu_am, NGU_AM_VI) }}</strong>
        </span>
        <span v-if="lapSo.ban_menh.ban_menh_so != null" class="tb-chip">
          Bản mệnh số: <strong>{{ lapSo.ban_menh.ban_menh_so }}</strong>
        </span>
        <span v-if="lapSo.ban_menh.thap_nhi_tich_quai" class="tb-chip">
          Tích quái: <strong>{{ formatHanGloss(lapSo.ban_menh.thap_nhi_tich_quai, TICH_QUAI_VI) }}</strong>
        </span>
        <span v-if="lapSo.ban_menh.khao_khac" class="tb-chip">
          Khảo khắc: <strong>{{ formatHanGloss(lapSo.ban_menh.khao_khac, KHAO_KHAC_VI) }}</strong>
        </span>
      </div>
      <div v-if="hasBanMenhCopyText" class="tb-copy-row">
        <button type="button" class="tb-copy-btn" data-test="tb-copy-btn" @click="copyBanMenh">
          Sao chép tóm tắt Bản Mệnh
        </button>
        <span v-if="copyStatus" class="tb-muted" role="status" aria-live="polite" data-test="tb-copy-status">{{ copyStatus }}</span>
      </div>
      <div v-if="banMenhMuc.length" class="tb-dv-list">
        <div v-for="(m, i) in banMenhMuc" :key="'bm-' + i" class="tb-dv-item">
          <span class="tb-dv-tag">{{ m.muc }}</span>
          <div class="tb-dv-body">
            <div v-if="m.vi" class="tb-dv-vi">{{ m.vi }}</div>
            <div v-if="m.dieu_van" :class="m.vi ? 'tb-dv-orig' : 'tb-zh'">{{ m.dieu_van }}</div>
          </div>
          <span v-if="m.so != null" class="tb-dv-num">#{{ m.so }}</span>
        </div>
      </div>
      <p v-else-if="lapSo.ban_menh?.ghi_chu" class="tb-muted">{{ lapSo.ban_menh.ghi_chu }}</p>
      <p v-if="lapSo.ban_menh?.nguyen_tac || lapSo.ban_menh?.paradigm" class="tb-muted">{{ lapSo.ban_menh.nguyen_tac || lapSo.ban_menh.paradigm }}</p>
      <details class="tb-raw-toggle">
        <summary>Xem dữ liệu gốc (dành cho đối chiếu kỹ thuật)</summary>
        <pre class="tb-json">{{ JSON.stringify(lapSo.ban_menh, null, 2) }}</pre>
      </details>
    </div>

    <div v-if="activeTab === 'kao-khac' && kaoKhac" class="tb-result">
      <h3>Kết quả Khảo Khắc</h3>
      <p><strong>Trụ năm:</strong> {{ kaoKhac.nam_tru }} · <strong>Quẻ:</strong> {{ kaoKhac.que }} · <strong>Trạng thái:</strong> {{ kaoKhac.ket_qua }}</p>
      <p v-if="kaoKhac.sinh_tieu_du_doan"><strong>Hào Phụ Mẫu dự đoán:</strong> {{ kaoKhac.sinh_tieu_du_doan }} ({{ formatNguonPhuMau(kaoKhac.nguon_phu_mau) }})</p>
      <div v-if="kaoKhac.cha || kaoKhac.me" class="tb-dv-list">
        <div v-if="kaoKhac.cha" class="tb-dv-item">
          <span class="tb-dv-tag">Cha</span>
          <div class="tb-dv-body">
            <div v-if="kaoKhac.cha.vi" class="tb-dv-vi">{{ kaoKhac.cha.vi }}</div>
            <div v-if="kaoKhac.cha.dieu_van_chuan" :class="kaoKhac.cha.vi ? 'tb-dv-orig' : 'tb-zh'">{{ kaoKhac.cha.dieu_van_chuan }}</div>
          </div>
          <span v-if="kaoKhac.cha.mat_so != null" class="tb-dv-num">#{{ kaoKhac.cha.mat_so }}</span>
        </div>
        <div v-if="kaoKhac.me" class="tb-dv-item">
          <span class="tb-dv-tag">Mẹ</span>
          <div class="tb-dv-body">
            <div v-if="kaoKhac.me.vi" class="tb-dv-vi">{{ kaoKhac.me.vi }}</div>
            <div v-if="kaoKhac.me.dieu_van_chuan" :class="kaoKhac.me.vi ? 'tb-dv-orig' : 'tb-zh'">{{ kaoKhac.me.dieu_van_chuan }}</div>
          </div>
          <span v-if="kaoKhac.me.mat_so != null" class="tb-dv-num">#{{ kaoKhac.me.mat_so }}</span>
        </div>
      </div>
      <p v-if="kaoKhac.adr_0002_note" class="tb-muted">{{ kaoKhac.adr_0002_note }}</p>
    </div>

    <div v-if="activeTab === 'gia-tac' && giaTac" class="tb-result">
      <h3>Kết quả Bát Quái Gia Tắc</h3>
      <div v-if="giaTac.quai?.length" class="tb-dv-list">
        <div v-for="(q, i) in giaTac.quai" :key="'gt-' + i" class="tb-dv-item">
          <span class="tb-dv-tag">{{ q.tru }} · {{ q.que }}</span>
          <div class="tb-dv-body">
            <div v-if="q.vi" class="tb-dv-vi">{{ q.vi }}</div>
            <div v-else class="tb-muted">Bản dịch tiếng Việt đang chờ đối chiếu — tạm hiển thị nguyên văn Hán tự.</div>
            <div v-if="q.dieu_van" :class="q.vi ? 'tb-dv-orig' : 'tb-zh'">{{ q.dieu_van }}</div>
          </div>
          <span v-if="q.so != null" class="tb-dv-num">#{{ q.so }}</span>
        </div>
      </div>
      <div v-if="giaTacDualCards.length" class="tb-dual-imagery" data-test="thiet-ban-dual-imagery">
        <article v-for="item in giaTacDualCards" :key="item.key" class="tb-dual-card">
          <p class="tb-dual-kicker">{{ item.kicker }}</p>
          <div class="tb-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
          </div>
          <p class="tb-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
        </article>
      </div>
      <details class="tb-raw-toggle">
        <summary>Xem dữ liệu gốc (dành cho đối chiếu kỹ thuật)</summary>
        <pre class="tb-json">{{ JSON.stringify(giaTac, null, 2) }}</pre>
      </details>
    </div>

    <div v-if="activeTab === 'tra-cuu' && verseResult" class="tb-result">
      <h3>Điều số {{ verseResult.seq_no }} ({{ verseResult.volume }})</h3>
      <p v-if="verseResult.vi" class="tb-dv-vi">{{ verseResult.vi }}</p>
      <p :class="verseResult.vi ? 'tb-dv-orig' : 'tb-zh'">{{ verseResult.zh }}</p>
      <p class="tb-muted">Độ tin đối chiếu: {{ verseResult.do_tin }}</p>
    </div>

    <ul v-if="activeTab === 'tra-cuu' && searchResults.length" class="tb-list">
      <li v-for="item in searchResults" :key="item.seq_no">
        <strong>#{{ item.seq_no }}</strong> ({{ item.volume }}):
        <span v-if="item.vi" class="tb-dv-vi">{{ item.vi }}</span>
        <span :class="item.vi ? 'tb-dv-orig' : 'tb-zh'"> {{ item.zh }}</span>
      </li>
    </ul>

    <div class="tb-pdf-box" aria-label="Ấn phẩm PDF thực chứng Thiết Bản và Kỳ Môn">
      <span class="tb-muted">Ấn phẩm nghiên cứu mở (4 chuyên khảo · 10 trang A4):</span>
      <a
        class="tb-pdf-link"
        href="/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Thiết Bản &amp; Kỳ Môn Thực Chứng v1.0</a>
    </div>
  </section>
</template>

<style scoped>
.tb-panel {
  background: var(--read-surface);
  color: var(--read-text);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 18px;
}
.tb-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.tb-title { margin: 0 0 4px; font-size: 1.25rem; font-weight: 700; color: var(--read-heading); }
.tb-subtitle { margin: 0; font-size: 0.9rem; color: var(--read-text-soft); }
.tb-badge {
  background: var(--read-note-bg);
  color: var(--read-green);
  border: 1px solid var(--read-border);
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  max-width: 100%;
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.3;
}
.tb-note {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-cite-accent);
  color: var(--read-text-soft);
  padding: 8px 12px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.tb-stats {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
  margin-bottom: 14px;
}
.tb-stat-card {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.tb-stat-label { font-size: 0.78rem; color: var(--read-text-dim); }
.tb-stat-val { font-size: 1.05rem; color: var(--read-han); }
.tb-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.tb-tabs button {
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
  font-size: 0.86rem;
}
.tb-tabs button:hover {
  background: var(--read-overlay-hover);
  color: var(--read-heading);
}
.tb-tabs button.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: var(--read-border-strong);
  font-weight: 600;
}
.tb-form-card {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 12px;
}
.tb-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; }
.tb-field { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; color: var(--read-text-soft); }
.tb-field input, .tb-field select {
  padding: 6px 8px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-bg-soft);
  color: var(--read-text);
}
.tb-inline { display: flex; gap: 6px; }
.tb-inline input { flex: 1; }
.tb-actions { margin-top: 10px; }
.btn-primary {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  padding: 7px 14px;
  font-weight: 600;
  cursor: pointer;
}
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.tb-error {
  color: var(--read-vermilion-text);
  background: var(--read-vermilion-soft);
  border: 1px solid var(--read-border);
  padding: 8px 10px;
  border-radius: 6px;
  font-size: 0.86rem;
}
.tb-result {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 12px;
  margin-top: 10px;
}
.tb-result h3 { margin: 0 0 8px; color: var(--read-heading); }
.tb-bm-meta { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }
.tb-copy-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 12px; }
.tb-copy-btn {
  min-height: 36px;
  padding: 0.35rem 0.85rem;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font: inherit;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.tb-copy-btn:hover { background: var(--read-cite-bg); border-color: var(--read-border-strong, var(--read-border)); }
.tb-chip {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 999px;
  padding: 4px 10px;
  font-size: 0.82rem;
  color: var(--read-text-soft);
}
.tb-chip strong { color: var(--read-han); }
.tb-dv-list { display: flex; flex-direction: column; gap: 8px; margin: 10px 0; }
.tb-dv-item {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px 12px;
}
.tb-dv-tag {
  flex: 0 0 auto;
  min-width: 72px;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-han);
}
.tb-dv-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 3px; }
.tb-dv-vi { color: var(--read-text); font-size: 0.94rem; line-height: 1.5; }
.tb-dv-orig { color: var(--read-text-dim); font-size: 0.78rem; line-height: 1.4; }
.tb-dv-num {
  flex: 0 0 auto;
  font-size: 0.74rem;
  color: var(--read-text-dim);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 1px 6px;
}
.tb-raw-toggle { margin-top: 10px; }
.tb-raw-toggle summary {
  cursor: pointer;
  font-size: 0.8rem;
  color: var(--read-text-dim);
  user-select: none;
}
.tb-json {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  padding: 10px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 0.8rem;
  max-height: 260px;
  margin-top: 6px;
}
.tb-zh { font-size: 1.02rem; color: var(--read-han); }
.tb-muted { color: var(--read-text-dim); font-size: 0.82rem; }
.tb-base-rate {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  color: var(--read-text-soft);
  padding: 8px 10px;
  font-size: 0.82rem;
  line-height: 1.48;
  margin: 10px 0 0;
}
.tb-base-rate code { font-family: inherit; font-weight: 600; color: var(--read-text); }
.tb-list { padding-left: 18px; font-size: 0.88rem; color: var(--read-text-soft); display: flex; flex-direction: column; gap: 6px; }
.tb-pdf-box {
  margin-top: 14px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.tb-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.tb-base-rate-drawer { margin: 10px 0; }
.tb-base-rate-drawer > summary {
  cursor: pointer; font-size: 0.88em; font-weight: 600;
  color: var(--read-text-dim); padding: 4px 0;
}
.tb-base-rate-drawer > summary:focus-visible { outline: 2px solid var(--read-link); outline-offset: 2px; border-radius: 3px; }
.tb-dual-imagery {
  margin: 12px 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
  gap: 10px;
}
.tb-dual-card {
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.tb-dual-card .tb-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.tb-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.tb-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.tb-dual-card .tb-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
</style>
