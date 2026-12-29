<script setup>
import { ref, onMounted } from "vue";
import { muiDangNhap } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import GioDongHo from "./GioDongHo.vue";

const now = new Date();
const hai = (n) => String(n ?? "").padStart(2, "0");
const birthInput = ref(`${now.getFullYear()}-${hai(now.getMonth() + 1)}-${hai(now.getDate())}T08:30`);
const gender = ref("nam");
const chaChi = ref("");
const meChi = ref("");
const searchQuery = ref("");
const seqInput = ref("2472");

const CHI_12 = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const overview = ref(null);
const lapSo = ref(null);
const kaoKhac = ref(null);
const giaTac = ref(null);
const verseResult = ref(null);
const searchResults = ref([]);
const loading = ref(false);
const error = ref("");
const activeTab = ref("lap-so");

onMounted(async () => {
  try {
    const r = await fetch("/api/thiet-ban/stats");
    if (r.ok) {
      overview.value = await r.json();
    } else {
      const r2 = await fetch("/api/tam-thuc-thiet-ban/thiet-ban/overview");
      if (r2.ok) overview.value = await r2.json();
    }
  } catch {
    // Khởi tạo nền im lặng khi máy chủ chưa sẵn sàng
  }
});

async function runLapSo() {
  loading.value = true;
  error.value = "";
  lapSo.value = null;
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
    if (!r.ok) throw new Error(loiDeHieu(r.status, (await r.json().catch(() => ({}))).detail));
    lapSo.value = await r.json();
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}

async function runKaoKhac() {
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
    if (!r.ok) throw new Error(loiDeHieu(r.status, (await r.json().catch(() => ({}))).detail));
    kaoKhac.value = await r.json();
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}

async function runGiaTac() {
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
    if (!r.ok) throw new Error(loiDeHieu(r.status, (await r.json().catch(() => ({}))).detail));
    giaTac.value = await r.json();
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}

async function lookupVerse() {
  error.value = "";
  verseResult.value = null;
  const no = Number(seqInput.value);
  if (!Number.isInteger(no) || no < 1 || no > 13000) {
    error.value = "Số điều văn cần nằm trong khoảng 1–13.000.";
    return;
  }
  try {
    const r = await fetch(`/api/thiet-ban/verse/${no}`);
    if (!r.ok) throw new Error(loiDeHieu(r.status, (await r.json().catch(() => ({}))).detail));
    const j = await r.json();
    verseResult.value = j.verse || null;
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  }
}

async function runSearch() {
  error.value = "";
  searchResults.value = [];
  const q = searchQuery.value.trim();
  if (!q) return;
  try {
    const r = await fetch(`/api/thiet-ban/search?q=${encodeURIComponent(q)}&limit=15`);
    if (!r.ok) throw new Error(loiDeHieu(r.status, (await r.json().catch(() => ({}))).detail));
    const j = await r.json();
    searchResults.value = j.results || [];
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  }
}
</script>

<template>
  <section class="tb-panel" aria-label="Thiết Bản Thần Số">
    <header class="tb-header">
      <div>
        <h2 class="tb-title">Thiết Bản Thần Số (鐵板神數)</h2>
        <p class="tb-subtitle">
          Kho đối chiếu bản in gốc <strong>18.767</strong> điều văn (12.009 bản chính + 6.758 bản đồ giải) ·
          Khung <strong>Khảo Khắc</strong> (96 sơ khắc 8×12 / 120 tiểu khắc 10×12).
        </p>
      </div>
      <div class="tb-badge">PUBLIC-DOMAIN · Đọc cấu trúc</div>
    </header>

    <div class="tb-note">
      Nguyên tắc đối chiếu nguồn: chỉ hiển thị con số và câu trích thật từ bản in gốc đã kiểm chứng;
      xem đây là tư liệu cổ số tham khảo, không phải phán định số phận.
    </div>

    <div class="tb-stats" v-if="overview">
      <div class="tb-stat-card">
        <span class="tb-stat-label">Điều văn bản chính / tổng kho</span>
        <strong class="tb-stat-val">{{ overview.total ? `${overview.total} (bản chính)` : (overview.corpus?.db_present && overview.corpus?.table_present && overview.corpus?.tong_dieu_van ? overview.corpus.tong_dieu_van : "—") }}</strong>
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
          <input v-model="birthInput" type="datetime-local" class="tb-input-birth" />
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
      <pre class="tb-json">{{ JSON.stringify(lapSo.ban_menh, null, 2) }}</pre>
    </div>

    <div v-if="activeTab === 'kao-khac' && kaoKhac" class="tb-result">
      <h3>Kết quả Khảo Khắc (考刻)</h3>
      <p><strong>Trụ năm:</strong> {{ kaoKhac.nam_tru }} · <strong>Quẻ:</strong> {{ kaoKhac.que }} · <strong>Trạng thái:</strong> {{ kaoKhac.ket_qua }}</p>
      <p v-if="kaoKhac.sinh_tieu_du_doan"><strong>Hào Phụ Mẫu dự đoán:</strong> {{ kaoKhac.sinh_tieu_du_doan }} ({{ kaoKhac.nguon_phu_mau }})</p>
      <p v-if="kaoKhac.adr_0002_note" class="tb-muted">{{ kaoKhac.adr_0002_note }}</p>
    </div>

    <div v-if="activeTab === 'gia-tac' && giaTac" class="tb-result">
      <h3>Kết quả Bát Quái Gia Tắc</h3>
      <pre class="tb-json">{{ JSON.stringify(giaTac, null, 2) }}</pre>
    </div>

    <div v-if="activeTab === 'tra-cuu' && verseResult" class="tb-result">
      <h3>Điều số {{ verseResult.seq_no }} ({{ verseResult.volume }})</h3>
      <p class="tb-zh">{{ verseResult.zh }}</p>
      <p v-if="verseResult.vi">{{ verseResult.vi }}</p>
      <p class="tb-muted">Độ tin đối chiếu: {{ verseResult.do_tin }}</p>
    </div>

    <ul v-if="activeTab === 'tra-cuu' && searchResults.length" class="tb-list">
      <li v-for="item in searchResults" :key="item.seq_no">
        <strong>#{{ item.seq_no }}</strong> ({{ item.volume }}): {{ item.zh }}
        <span v-if="item.vi" class="tb-muted"> — {{ item.vi }}</span>
      </li>
    </ul>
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
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.tb-title { margin: 0 0 4px; font-size: 1.25rem; color: var(--read-heading); }
.tb-subtitle { margin: 0; font-size: 0.9rem; color: var(--read-text-soft); }
.tb-badge {
  background: var(--read-note-bg);
  color: var(--read-green);
  border: 1px solid var(--read-border);
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  white-space: nowrap;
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
.tb-json {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  padding: 10px;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 0.8rem;
  max-height: 260px;
}
.tb-zh { font-size: 1.05rem; color: var(--read-han); }
.tb-muted { color: var(--read-text-dim); font-size: 0.82rem; }
.tb-list { padding-left: 18px; font-size: 0.88rem; color: var(--read-text-soft); }
</style>
