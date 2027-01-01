<script setup>
// 🔬 Nhà của phái Tử Vi Đằng Sơn — "Tử Vi Hoàn Toàn Khoa Học"
// Gom các tác phẩm THẬT của phái: cấu trúc tính-được (/api/natal-universe) +
// lá số 3D nền vũ trụ + video Đại Vận + sách + NHỊP THÁNG (lưu nguyệt la-bàn-chú-ý).
// Paradigm: tính được TÍNH ≠ tính MỆNH; nhịp tháng = la bàn chú-ý, không phải bói.
import { ref, computed, watch } from "vue";
import { activeBirthDatetime, activePersonKey } from "../stores/userDataStore.js";
import { getNatalUniverse, getLuuNguyet } from "../lib/api";
import { muiCua } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { namAmLichHienTai } from "../lib/namAmLich.js";

const emit = defineEmits(["go-universe"]);
const data = ref(null);
const loading = ref(false);
const err = ref("");
const year = namAmLichHienTai();
let dataLuot = 0;
let rhythmLuot = 0;

const NHAN_CUNG = {
  "Nô Bộc": "Cộng sự",
  "(phụ tinh)": "Sao phụ",
};

const HANH_CLS = { thuy: "hanh-thuy", moc: "hanh-moc", hoa: "hanh-hoa", tho: "hanh-tho", kim: "hanh-kim" };
function hcls(s) {
  const k = { "thủy": "thuy", "mộc": "moc", "hỏa": "hoa", "thổ": "tho", "kim": "kim" }[(s || "").split("/")[0].trim()] || "kim";
  return HANH_CLS[k];
}
const HOA_CLS = { "Lộc": "hoa-loc", "Quyền": "hoa-quyen", "Khoa": "hoa-khoa", "Kỵ": "hoa-ky" };

function _errText(e) {
  return e?.status && e.message ? e.message : loiDeHieu(0);
}

async function load() {
  const at = activeBirthDatetime.value;
  if (!at) { err.value = "Chưa có ngày sinh — vào tab Hồ sơ chọn 'Bản thân' trước."; return; }
  const cuaLuot = ++dataLuot;
  loading.value = true; err.value = "";
  try {
    const res = await getNatalUniverse({ at, year });
    if (cuaLuot !== dataLuot) return;
    if (
      !res || typeof res !== "object" || Array.isArray(res)
      || !res.dia_ban || typeof res.dia_ban !== "object" || Array.isArray(res.dia_ban)
      || !Array.isArray(res.dia_ban.cung)
    ) {
      err.value = loiDeHieu(500);
      data.value = null;
      return;
    }
    data.value = res;
  } catch (e) {
    if (cuaLuot === dataLuot) err.value = _errText(e);
  } finally {
    if (cuaLuot === dataLuot) loading.value = false;
  }
}

// 🧭 Nhịp tháng (lưu nguyệt) — la bàn chú-ý, đa năm, load on click
const rhythm = ref(null);
const rLoading = ref(false);
const rErr = ref("");
const selYear = ref(null);
async function loadRhythm() {
  const at = activeBirthDatetime.value;
  if (!at) { rErr.value = "Chưa có ngày sinh — vào tab Hồ sơ chọn 'Bản thân' trước."; return; }
  const cuaLuot = ++rhythmLuot;
  rLoading.value = true; rErr.value = "";
  try {
    const res = await getLuuNguyet({ at, yearStart: year, yearEnd: year + 5 });
    if (cuaLuot !== rhythmLuot) return;
    if (!res || typeof res !== "object" || Array.isArray(res) || !Array.isArray(res.years)) {
      rErr.value = loiDeHieu(500);
      rhythm.value = null;
      selYear.value = null;
      return;
    }
    rhythm.value = res;
    selYear.value = res.years[0]?.year ?? year;
  } catch (e) {
    if (cuaLuot === rhythmLuot) rErr.value = _errText(e);
  } finally {
    if (cuaLuot === rhythmLuot) rLoading.value = false;
  }
}
const selYearData = computed(() => rhythm.value?.years?.find((y) => y.year === selYear.value) || null);
function pal(h) {
  const raw = String(h?.palace || "").trim();
  return NHAN_CUNG[raw] || raw || "—";
}

watch(
  [activePersonKey, activeBirthDatetime, () => muiCua(activeBirthDatetime.value)],
  () => {
    dataLuot += 1;
    rhythmLuot += 1;
    data.value = null;
    loading.value = false;
    err.value = "";
    rhythm.value = null;
    rLoading.value = false;
    rErr.value = "";
    selYear.value = null;
  },
);
</script>

<template>
  <div class="ds">
    <header class="ds-head">
      <h2>🔬 Đằng Sơn — Tử Vi Hoàn Toàn Khoa Học</h2>
      <p class="ds-tag">Phái duy-lý / cấu-trúc · <b>tính được cái TÍNH, không tính sự VẬN HÀNH</b></p>
    </header>

    <div class="ds-paradigm">
      Lá số là một <b>hàm tất định</b> của thời điểm sinh — an sao, ngũ hành, Tứ Hóa, độ sáng đều
      <i>tính được tuyệt đối</i>. Nhưng cái tính-được ấy là <b>cấu trúc bẩm phú (TÍNH)</b>, không phải
      kết cục (MỆNH = động từ, việc bạn vận hành). Đọc đồng dạng — <b>không bói</b>.
    </div>

    <!-- Cấu trúc tính-được -->
    <section class="ds-card">
      <div class="ds-card-h">
        <h3>Cấu trúc tính-được của lá số</h3>
        <button class="ds-btn" :disabled="loading" @click="load">
          {{ loading ? "Đang tính…" : data ? "Tính lại" : "Lập hồ sơ tính-được" }}
        </button>
      </div>
      <p v-if="err" class="ds-err" role="alert">{{ err }}</p>

      <div v-if="data" class="ds-struct">
        <p class="ds-meta">
          Mệnh <b>{{ data.dia_ban.menh_chi }}</b> · Cục <b>{{ data.dia_ban.cuc }}</b> ·
          Tử Vi an <b>{{ data.dia_ban.tu_vi_chi }}</b> · {{ data.dia_ban.year_can_chi }}
        </p>
        <div class="ds-grid">
          <div v-for="c in data.dia_ban.cung" :key="c.chi" class="ds-cung" :class="{ menh: c.is_menh }">
            <div class="ds-chi">{{ c.chi }}<span v-if="c.is_menh" class="ds-menh">★ Mệnh</span></div>
            <div v-if="!c.chinh_tinh.length" class="ds-empty">vô chính diệu</div>
            <div v-for="st in c.chinh_tinh" :key="st.name" class="ds-sao" :class="hcls(st.ngu_hanh)">
              <span :class="{ dac: st.do_sang === 'đắc', ham: st.do_sang === 'hãm' }">{{ st.name }}</span>
              <span v-if="st.hoa" class="ds-hoa" :class="HOA_CLS[st.hoa]">{{ st.hoa }}</span>
              <span class="ds-ds">{{ st.do_sang }}</span>
            </div>
          </div>
        </div>
        <p v-if="data.luu_nien" class="ds-luu">
          🌗 Lá số "thở" theo năm — <b>{{ data.luu_nien.year }}</b> ({{ data.luu_nien.can_chi }}):
          lưu Hóa Lộc → <b>{{ data.luu_nien.tu_hoa['Lộc'] }}</b>, Quyền → {{ data.luu_nien.tu_hoa['Quyền'] }},
          Kỵ → {{ data.luu_nien.tu_hoa['Kỵ'] }}.
        </p>
      </div>
      <p v-else-if="!err" class="ds-hint">Bấm để hệ thống tính 14 chính tinh + ngũ hành + Tứ Hóa + độ sáng — hoàn toàn theo công thức cố định.</p>
    </section>

    <!-- 🧭 Nhịp tháng — la bàn chú-ý -->
    <section class="ds-card">
      <div class="ds-card-h">
        <h3>🧭 Nhịp tháng — la bàn chú-ý</h3>
        <button class="ds-btn" :disabled="rLoading" @click="loadRhythm">
          {{ rLoading ? "Đang tính…" : rhythm ? "Tính lại" : "Xem nhịp tháng" }}
        </button>
      </div>
      <p class="ds-paradigm-sm">
        Mỗi tháng âm, cấu trúc rọi sáng một cung: <b class="ds-txt-loc">Lộc</b> = cửa mở phía ngoài ·
        <b class="ds-txt-ky">Kỵ</b> = nút thắt phía trong. Đây là <i>la bàn chú-ý</i> — tháng này nên
        để tâm vào đâu — <b>không phải bói kết cục</b> (soi mịn chỉ dịch tiêu điểm, không co độ bất định).
      </p>
      <p v-if="rErr" class="ds-err" role="alert">{{ rErr }}</p>

      <div v-if="rhythm">
        <div class="ds-years">
          <button v-for="y in rhythm.years" :key="y.year" class="ds-year"
                  :class="{ on: y.year === selYear }" @click="selYear = y.year">
            {{ y.year }}<small>{{ y.year_stem }}</small>
          </button>
        </div>
        <div v-if="selYearData" class="ds-months">
          <div v-for="m in selYearData.months" :key="m.month" class="ds-month">
            <div class="ds-mhead">Tháng {{ m.month }}<span>{{ m.month_can_chi }}</span></div>
            <div class="ds-flow loc"><span class="dot"></span>{{ pal(m.hoa['Lộc']) }}</div>
            <div class="ds-flow ky"><span class="dot"></span>{{ pal(m.hoa['Kỵ']) }}</div>
          </div>
        </div>
      </div>
      <p v-else-if="!rErr" class="ds-hint">12 tháng × 6 năm tới — cung nào có Lộc hay Kỵ mỗi tháng đều do hệ thống tính sẵn. Dùng như lịch theo dõi: tháng nào nên chú tâm vào mảng nào.</p>
    </section>

    <!-- Tác phẩm của phái -->
    <section class="ds-card">
      <h3>Tác phẩm của phái</h3>
      <div class="ds-works">
        <button class="ds-work" @click="emit('go-universe')">
          <span class="ds-emoji">🌌</span>
          <span><b>Lá số trên nền vũ trụ THẬT (3D)</b><small>14 sao tính-được phủ lên thiên văn thật · xoay/zoom</small></span>
        </button>
        <a class="ds-work" href="/dai-van.html" target="_blank" rel="noopener">
          <span class="ds-emoji">🎬</span>
          <span><b>Video Đại Vận</b><small>phim khoa học 1-3 phút · thuyết minh · chủ thể đang nói thì sáng</small></span>
        </a>
      </div>
    </section>
  </div>
</template>

<style scoped>
.ds { color: var(--read-text); font-size: 15px; line-height: 1.6; }
.ds-head h2 { color: var(--read-han); font-size: 22px; margin: .2em 0 .15em; }
.ds-tag { color: var(--read-text-dim); margin: 0 0 14px; font-size: 14px; }
.ds-paradigm { background: var(--read-cite-bg); border: 1px solid var(--read-border-strong); border-radius: 10px; padding: 13px 16px; margin: 0 0 18px; font-size: 14.5px; color: var(--read-text); }
.ds-card { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 12px; padding: 16px 18px; margin: 0 0 16px; }
.ds-card-h { display: flex; justify-content: space-between; align-items: center; gap: 12px; flex-wrap: wrap; }
.ds-card h3 { color: var(--read-han); font-size: 16.5px; margin: .1em 0 .5em; }
.ds-card-h h3 { margin: 0; }
.ds-btn { border: 1px solid var(--read-border-strong); background: var(--read-cite-bg); color: var(--read-han); border-radius: 999px; padding: 7px 16px; font-size: 13.5px; font-weight: 700; cursor: pointer; }
.ds-btn:hover:not(:disabled) { background: var(--read-overlay-hover); }
.ds-btn:disabled { opacity: .6; cursor: default; }
.ds-err { color: var(--read-vermilion-text); font-size: 13.5px; }
.ds-hint { color: var(--read-text-dim); font-size: 13.5px; }
.ds-meta { color: var(--read-text-soft); margin: 6px 0 12px; font-size: 14px; }
.ds-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px, 1fr)); gap: 8px; }
.ds-cung { background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; padding: 8px 10px; }
.ds-cung.menh { border-color: var(--read-rule); box-shadow: 0 0 0 1px var(--read-border-strong); }
.ds-chi { color: var(--read-text-dim); font-size: 12.5px; margin-bottom: 4px; display: flex; justify-content: space-between; }
.ds-menh { color: var(--read-han); font-weight: 700; }
.ds-empty { color: var(--read-text-faint); font-style: italic; font-size: 13px; }
.ds-sao { display: flex; align-items: center; gap: 6px; font-weight: 600; font-size: 14.5px; margin: 2px 0; color: var(--read-text); }
.ds-sao.hanh-thuy { color: var(--hanh-thuy); }
.ds-sao.hanh-moc { color: var(--hanh-moc); }
.ds-sao.hanh-hoa { color: var(--hanh-hoa); }
.ds-sao.hanh-tho { color: var(--hanh-tho); }
.ds-sao.hanh-kim { color: var(--hanh-kim); }
.ds-sao .dac { font-size: 15.5px; font-weight: 800; }
.ds-sao .ham { opacity: .68; }
.ds-hoa { font-size: 10px; font-weight: 700; padding: 1px 5px; border-radius: 4px; border: 1px solid var(--read-border); }
.ds-hoa.hoa-loc { background: var(--read-note-bg); color: var(--read-green); border-color: var(--read-jade); }
.ds-hoa.hoa-quyen { background: var(--read-cite-bg); color: var(--read-han); border-color: var(--read-rule); }
.ds-hoa.hoa-khoa { background: var(--read-note-bg); color: var(--read-jade-soft); border-color: var(--read-jade); }
.ds-hoa.hoa-ky { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); border-color: var(--read-vermilion); }
.ds-ds { color: var(--read-text-faint); font-size: 11px; font-style: italic; }
.ds-luu { background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; padding: 10px 12px; margin-top: 12px; font-size: 14px; color: var(--read-text-soft); }
.ds-paradigm-sm { color: var(--read-text-soft); font-size: 13.5px; margin: 2px 0 12px; line-height: 1.5; }
.ds-txt-loc { color: var(--read-green); }
.ds-txt-ky { color: var(--read-vermilion-text); }
.ds-years { display: flex; flex-wrap: wrap; gap: 7px; margin: 4px 0 12px; }
.ds-year { background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-text-soft); border-radius: 8px; padding: 5px 12px; font-size: 13.5px; font-weight: 700; cursor: pointer; display: flex; flex-direction: column; align-items: center; line-height: 1.15; }
.ds-year small { color: var(--read-text-dim); font-size: 10px; font-weight: 400; }
.ds-year.on { border-color: var(--read-rule); color: var(--read-han); background: var(--read-cite-bg); }
.ds-months { display: grid; grid-template-columns: repeat(auto-fill, minmax(134px, 1fr)); gap: 8px; }
.ds-month { background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; padding: 8px 10px; }
.ds-mhead { color: var(--read-heading); font-size: 13px; font-weight: 700; margin-bottom: 5px; display: flex; justify-content: space-between; align-items: baseline; }
.ds-mhead span { color: var(--read-text-dim); font-weight: 400; font-size: 11px; }
.ds-flow { display: flex; align-items: center; gap: 6px; font-size: 13.5px; margin: 2px 0; }
.ds-flow .dot { width: 7px; height: 7px; border-radius: 50%; flex: none; }
.ds-flow.loc { color: var(--read-green); } .ds-flow.loc .dot { background: var(--read-jade); }
.ds-flow.ky { color: var(--read-vermilion-text); } .ds-flow.ky .dot { background: var(--read-vermilion); }
.ds-works { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.ds-work { display: flex; align-items: center; gap: 12px; text-align: left; text-decoration: none; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 10px; padding: 13px 15px; color: var(--read-text); cursor: pointer; }
.ds-work:hover { border-color: var(--read-rule); background: var(--read-overlay-hover); }
.ds-work .ds-emoji { font-size: 26px; }
.ds-work b { display: block; color: var(--read-han); font-size: 14.5px; }
.ds-work small { color: var(--read-text-dim); font-size: 12.5px; }
@media (max-width: 620px) { .ds-works { grid-template-columns: 1fr; } }
</style>
