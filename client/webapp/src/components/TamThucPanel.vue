<script setup>
import { ref, computed } from "vue";
import { muiDangNhap } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import GioDongHo from "./GioDongHo.vue";

const STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
const BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const activeTab = ref("dln");
const modeDln = ref("datetime");
const now = new Date();
const hai = (n) => String(n ?? "").padStart(2, "0");
const dlnDatetime = ref(`${now.getFullYear()}-${hai(now.getMonth() + 1)}-${hai(now.getDate())}T20:00`);
const dayStem = ref("Giáp");
const dayBranch = ref("Tý");
const hourBranch = ref("Tý");
const nguyetTuong = ref("Hợi");
const thaiAtYear = ref(now.getFullYear());

const dlnResult = ref(null);
const thaiAtResult = ref(null);
const loading = ref(false);
const error = ref("");
let reqSeq = 0;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);
const dlnDualCard = computed(() => {
  const first = dlnResult.value?.tam_truyen?.[0];
  return first ? layHinhTuongHanh(first.ngu_hanh) : null;
});
const thaiAtDualCard = computed(() => {
  const rawTen = typeof thaiAtResult.value?.thai_at?.ten === "string"
    ? thaiAtResult.value.thai_at.ten.trim()
    : "";
  const token = rawTen ? rawTen.split(/\s|\(/)[0] : "";
  if (!token || /^[1-8]$/.test(token)) return null;
  return layHinhTuongQuai(token);
});

async function runDaiLucNham() {
  const seq = ++reqSeq;
  loading.value = true;
  error.value = "";
  dlnResult.value = null;
  try {
    const body = modeDln.value === "datetime"
      ? { datetime_local: dlnDatetime.value, timezone: muiDangNhap(dlnDatetime.value) }
      : { day_stem: dayStem.value, day_branch: dayBranch.value, hour_branch: hourBranch.value, nguyet_tuong: nguyetTuong.value };
    const r = await fetch("/api/tam-thuc-thiet-ban/dai-luc-nham/lap", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (
      !d ||
      !asPlainObj(d.inputs) ||
      !Array.isArray(d.tam_truyen) ||
      !d.tam_truyen.every(asPlainObj) ||
      !Array.isArray(d.tu_khoa) ||
      !d.tu_khoa.every(asPlainObj)
    ) throw new Error(loiDeHieu(0));
    dlnResult.value = d;
  } catch (e) {
    if (seq === reqSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}

function formatGhiChuThaiAt(raw) {
  const text = typeof raw === "string" && raw
    ? raw
    : "chỉ số đại số rút gọn (chưa phải trọng số cổ điển 無天/無地/無人)";
  return text.includes("Vô Thiên")
    ? text
    : text.replace("無天/無地/無人", "Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人");
}

async function runThaiAt() {
  const seq = ++reqSeq;
  loading.value = true;
  error.value = "";
  thaiAtResult.value = null;
  try {
    const r = await fetch("/api/tam-thuc-thiet-ban/thai-at/tinh", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ year_ce: Number(thaiAtYear.value) }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (!d || !asPlainObj(d.thai_at) || !asPlainObj(d.toan_so)) throw new Error(loiDeHieu(0));
    thaiAtResult.value = d;
  } catch (e) {
    if (seq === reqSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}
</script>

<template>
  <section class="tt-panel" aria-label="Tam Thức">
    <header class="tt-header">
      <div>
        <h2 class="tt-title">Tam Thức</h2>
        <p class="tt-subtitle">
          Giải phẫu đại số <strong>720</strong> khóa Đại Lục Nhâm (9 Tông Môn, 12 Thiên Tướng) &
          chu kỳ <strong>72</strong> cục / <strong>360</strong> năm Thái Ất Niên Gia (kết nối Kỳ Môn).
        </p>
      </div>
      <div class="tt-badge">Tứ Khố Toàn Thư · cổ thư phạm vi công cộng</div>
    </header>

    <div class="tt-note">
      Phép đếm vòng quay lịch pháp cổ điển (chia vòng dư 12 / 60 / 72 / 360) phục vụ nghiên cứu cấu trúc;
      tuyệt đối không phán đoán vận mệnh quốc gia hay cá nhân.
    </div>

    <nav class="tt-tabs" role="tablist">
      <button type="button" :class="{ active: activeTab === 'dln' }" @click="activeTab = 'dln'">Đại Lục Nhâm (720 khóa)</button>
      <button type="button" :class="{ active: activeTab === 'ta' }" @click="activeTab = 'ta'">Thái Ất Thần Số (72 cục)</button>
    </nav>

    <div v-if="activeTab === 'dln'" class="tt-card">
      <div class="tt-mode-row">
        <label><input type="radio" value="datetime" v-model="modeDln" /> Theo giờ dương lịch</label>
        <label><input type="radio" value="manual" v-model="modeDln" /> Chọn trực tiếp Can/Chi/Nguyệt Tướng</label>
      </div>

      <details class="tt-base-rate-drawer" data-tier="3" data-test="tam-thuc-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (720 khóa)</summary>
        <p class="tt-base-rate" data-test="tam-thuc-base-rate-note">
          <b>Lưu ý tỷ lệ nền (720 khóa):</b> hệ chỉ có <code>623</code> cặp <em>(Tứ Khóa, Tam Truyền)</em> riêng biệt
          (<code>97</code> cặp trùng = <code>194/720</code> tức <code>26,94%</code> khóa). <em>Sơ Truyền</em> giữ nguyên
          trên cả <code>12/12</code> Nguyệt Tướng; phân bố không đều ở <em>Sơ Truyền</em> (Tỵ <code>84</code> vs Mùi
          <code>46</code>, <code>1,83×</code>), <em>Trung Truyền</em> (Hợi <code>102</code> vs Thìn <code>30</code>,
          <code>3,40×</code>) và <em>Mạt Truyền</em> (Dần <code>95</code> vs Dậu <code>38</code>, <code>2,50×</code>).
        </p>
      </details>

      <div v-if="modeDln === 'datetime'" class="tt-grid">
        <label class="tt-field">
          <span>Thời điểm chiêm</span>
          <input v-model="dlnDatetime" type="datetime-local" class="tt-dln-dt" />
        </label>
        <GioDongHo :sinh="dlnDatetime" chi-nho />
      </div>
      <div v-else class="tt-grid">
        <label class="tt-field">
          <span>Can ngày</span>
          <select v-model="dayStem"><option v-for="s in STEMS" :key="s" :value="s">{{ s }}</option></select>
        </label>
        <label class="tt-field">
          <span>Chi ngày</span>
          <select v-model="dayBranch"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
        <label class="tt-field">
          <span>Giờ chiêm</span>
          <select v-model="hourBranch"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
        <label class="tt-field">
          <span>Nguyệt Tướng</span>
          <select v-model="nguyetTuong"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
      </div>

      <button type="button" class="btn-primary tt-dln-run" :disabled="loading" @click="runDaiLucNham">
        {{ loading ? "Đang dựng bàn..." : "Lập bàn Đại Lục Nhâm" }}
      </button>

      <div v-if="dlnResult" class="tt-result">
        <p class="tt-meta">
          <strong>Tông Môn:</strong> {{ dlnResult.tong_mon }} ·
          <strong>Ngày:</strong> {{ dlnResult.inputs.day_ganzhi }} ·
          <strong>Nguyệt Tướng:</strong> {{ dlnResult.inputs.nguyet_tuong_name }} ·
          <strong>Tuần Không:</strong> {{ (Array.isArray(dlnResult.tuan_khong) ? dlnResult.tuan_khong : []).join(", ") }}
        </p>
        <h4>Tam Truyền</h4>
        <div class="tt-chip-row">
          <div v-for="t in dlnResult.tam_truyen" :key="t.bac" class="tt-chip">
            <strong>{{ t.bac }}:</strong> {{ t.chi }} ({{ t.ngu_hanh }} · {{ t.luc_than }}) — {{ t.thien_tuong }}
          </div>
        </div>
        <div v-if="dlnDualCard" class="tt-dual-card" data-test="dln-dual-imagery">
          <p class="tt-dual-kicker">Sơ Truyền · Hành {{ dlnDualCard.ten }} ({{ dlnDualCard.tang }})</p>
          <div class="tt-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ dlnDualCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ dlnDualCard.doi_song_2027 }}</p>
          </div>
          <p class="tt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ dlnDualCard.cam_lai }}</p>
        </div>
        <h4>Tứ Khóa</h4>
        <div class="tt-chip-row">
          <div v-for="k in dlnResult.tu_khoa" :key="k.khoa" class="tt-chip">
            <strong>Khóa {{ k.khoa }}:</strong> {{ k.tren }} / {{ k.duoi }} ({{ k.thien_tuong }})
          </div>
        </div>
      </div>
    </div>

    <div v-else class="tt-card">
      <div class="tt-grid">
        <label class="tt-field">
          <span>Năm Công lịch</span>
          <input v-model="thaiAtYear" type="number" min="-5000" max="5000" class="tt-ta-year" />
        </label>
      </div>
      <details class="tt-base-rate-drawer" data-tier="3" data-test="thai-at-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (360 năm)</summary>
        <p class="tt-base-rate" data-test="thai-at-base-rate-note">
          <b>Lưu ý tỷ lệ nền (360 năm, 1864–2223):</b> chu kỳ lặp đúng <code>5 × 72</code> cục (<code>45</code> năm mỗi
          cung Thái Ất); chỉ số rút gọn cho <em>Chủ &gt; Khách</em> <code>180/360</code> (<code>50,00%</code>),
          <em>Khách &gt; Chủ</em> <code>155/360</code> (<code>43,06%</code>), hòa <code>25/360</code> (<code>6,94%</code>).
          Riêng năm <code>2027</code> (Đinh Mùi) là cục <code>56/72</code>, cung <code>3</code> (Cấn), toán số
          <code>13 / 9 / 22</code>.
        </p>
      </details>
      <button type="button" class="btn-primary tt-ta-run" :disabled="loading" @click="runThaiAt">
        {{ loading ? "Đang tính..." : "Tính Thái Ất Niên Gia" }}
      </button>

      <div v-if="thaiAtResult" class="tt-result">
        <p>
          <strong>Năm {{ thaiAtResult.year_ce }} ({{ thaiAtResult.can_chi_nam }})</strong> ·
          Thượng Nguyên Tích Niên: <strong>{{ thaiAtResult.tich_nien }}</strong>
        </p>
        <div class="tt-chip-row">
          <div class="tt-chip"><strong>Cục 72:</strong> {{ thaiAtResult.cuc_72 }} / 72 ({{ thaiAtResult.nguyen_5 }})</div>
          <div class="tt-chip"><strong>Cung Thái Ất:</strong> {{ thaiAtResult.thai_at.cung }} — {{ thaiAtResult.thai_at.ten }} (năm {{ thaiAtResult.thai_at.nam_trong_cung }}/3)</div>
          <div class="tt-chip"><strong>Chủ Toán / Khách Toán:</strong> {{ thaiAtResult.toan_so.chu_toan }} / {{ thaiAtResult.toan_so.khach_toan }} ({{ thaiAtResult.toan_so.tuong_quan }})</div>
        </div>
        <div v-if="thaiAtDualCard" class="tt-dual-card" data-test="thai-at-dual-imagery">
          <p class="tt-dual-kicker">Cung Thái Ất · Quẻ {{ thaiAtDualCard.ten }} ({{ thaiAtDualCard.nhan }})</p>
          <div class="tt-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ thaiAtDualCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ thaiAtDualCard.doi_song_2027 }}</p>
          </div>
          <p class="tt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ thaiAtDualCard.cam_lai }}</p>
        </div>
        <p class="tt-muted">
          Ghi chú phép tính: {{ formatGhiChuThaiAt(thaiAtResult.toan_so.ghi_chu_phap) }}.
        </p>
      </div>
    </div>

    <p v-if="error" class="tt-error" role="alert">{{ error }}</p>

    <div class="tt-pdf-box" aria-label="Ấn phẩm PDF thực chứng Tam Thức">
      <span class="tt-muted">Ấn phẩm nghiên cứu mở (2 chuyên khảo · 4 trang A4):</span>
      <a
        class="tt-pdf-link"
        href="/api/library/restored-books/tam-thuc-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Tam Thức Thực Chứng v1.0</a>
    </div>
  </section>
</template>

<style scoped>
.tt-panel {
  background: var(--read-surface);
  color: var(--read-text);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 18px;
}
.tt-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.tt-title { margin: 0 0 4px; font-size: 1.25rem; color: var(--read-heading); }
.tt-subtitle { margin: 0; font-size: 0.9rem; color: var(--read-text-soft); }
.tt-badge {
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
.tt-note {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-cite-accent);
  color: var(--read-text-soft);
  padding: 8px 12px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.tt-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.tt-tabs button {
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
}
.tt-tabs button:hover {
  background: var(--read-overlay-hover);
  color: var(--read-heading);
}
.tt-tabs button.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: var(--read-border-strong);
  font-weight: 600;
}
.tt-card {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 14px;
}
.tt-mode-row { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 10px; font-size: 0.86rem; color: var(--read-text-soft); }
.tt-mode-row label { display: inline-flex; align-items: center; gap: 7px; cursor: pointer; }
.tt-mode-row input[type="radio"] {
  appearance: none;
  -webkit-appearance: none;
  box-sizing: border-box;
  width: 16px;
  height: 16px;
  min-width: 16px;
  min-height: 0;
  padding: 0;
  flex-shrink: 0;
  margin: 0;
  border: 1px solid var(--read-border-strong);
  border-radius: 50%;
  background: var(--read-bg-soft);
  display: inline-grid;
  place-content: center;
  cursor: pointer;
}
.tt-mode-row input[type="radio"]:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.tt-mode-row input[type="radio"]:checked { border-color: var(--read-han); }
.tt-mode-row input[type="radio"]:checked::after {
  content: "";
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--read-han);
}
.tt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; margin-bottom: 10px; }
.tt-field { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; color: var(--read-text-soft); }
.tt-field input, .tt-field select {
  padding: 6px 8px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-bg-soft);
  color: var(--read-text);
}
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
.tt-result { margin-top: 12px; border-top: 1px dashed var(--read-border-strong); padding-top: 10px; }
.tt-result h4 { margin: 8px 0 6px; color: var(--read-heading); }
.tt-meta { font-size: 0.9rem; margin: 0 0 8px; color: var(--read-text-soft); }
.tt-chip-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 8px; margin-bottom: 8px; }
.tt-chip {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 8px 10px;
  font-size: 0.84rem;
  color: var(--read-text);
}
.tt-muted { color: var(--read-text-dim); font-size: 0.82rem; margin: 4px 0 0; }
.tt-base-rate {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  color: var(--read-text-soft);
  padding: 8px 10px;
  font-size: 0.82rem;
  line-height: 1.48;
  margin: 6px 0 10px;
}
.tt-base-rate code { font-family: inherit; font-weight: 600; color: var(--read-text); }
.tt-error {
  color: var(--read-vermilion-text);
  background: var(--read-vermilion-soft);
  border: 1px solid var(--read-border);
  padding: 8px 10px;
  border-radius: 6px;
  font-size: 0.86rem;
}
.tt-pdf-box {
  margin-top: 12px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.tt-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.tt-dual-card {
  margin-top: 10px;
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.tt-dual-card .tt-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.tt-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.tt-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.tt-dual-card .tt-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.tt-base-rate-drawer { margin: 10px 0; }
.tt-base-rate-drawer > summary {
  cursor: pointer; font-size: 0.88em; font-weight: 600;
  color: var(--read-text-dim); padding: 4px 0;
}
.tt-base-rate-drawer > summary:focus-visible { outline: 2px solid var(--read-link); outline-offset: 2px; border-radius: 3px; }
</style>
