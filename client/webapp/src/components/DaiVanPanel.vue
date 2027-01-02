<script setup>
/**
 * DaiVanPanel — 12 Đại Vận GROUNDED (2026-07-14: chuyển từ luận-DeepSeek-ungrounded
 * sang endpoint /api/tu-vi/van-han: Thể-Dụng + Tứ Hóa rọi cung + sao CÓ NGUỒN + luận
 * biên-tập-từ-nguồn). Khung 12 vận = skeleton tất định (dai_van_overview), 0 bịa.
 */
import { ref, onMounted, watch } from "vue";
import { tuviPersonBirth, tuviPersonGender, tuviPersonName } from "../stores/tuviPersonStore.js";
import { activePersonKey } from "../stores/userDataStore.js";
import { kemTuHoaPhai, phaiTuHoa, tenPhaiDangChon } from "../composables/useTuHoaPhai.js";
import { kemMui, muiCua } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import LuatVan from "./LuatVan.vue"

const props = defineProps({
  comfort: { type: Boolean, default: false },
});

const cycles = ref([]);
const loading = ref(false);
const error = ref("");
const expanded = ref({});      // cycle_index → grounded block
const luan = ref({});          // cycle_index → luận text
const busy = ref({});          // cycle_index → đang tải
let phien = 0;
let phienCycle = {};

const HOA_COLOR = { "Lộc": "loc", "Quyền": "quyen", "Khoa": "khoa", "Kỵ": "ky" };
const NHAN_CUNG = { "Nô Bộc": "Cộng sự", "Cộng Sự": "Cộng sự", "(phụ tinh)": "Sao phụ" };

function tenCung(p) {
  const s = String(p ?? "").normalize("NFC").trim().replace(/nô\s+bộc/gi, "Cộng sự");
  return Object.hasOwn(NHAN_CUNG, s) ? NHAN_CUNG[s] : s;
}

function _errMsg(e) {
  if (e instanceof TypeError) return loiDeHieu(0);
  const m = typeof e?.message === "string" ? e.message.trim() : "";
  return m || loiDeHieu(0);
}

function _reasonMsg(d, fallback) {
  const r = typeof d?.reason === "string" ? d.reason.trim() : "";
  return r || fallback;
}

const PALACE_ICONS = {
  "Mệnh": "🎯", "Phụ Mẫu": "👴", "Phúc Đức": "✨", "Điền Trạch": "🏛",
  "Quan Lộc": "💼", "Nô Bộc": "🤝", "Cộng sự": "🤝", "Cộng Sự": "🤝",
  "Thiên Di": "🚀", "Tật Ách": "🩺", "Tài Bạch": "💰", "Tử Tức": "🧒",
  "Phu Thê": "💍", "Huynh Đệ": "👫",
};

function palaceIcon(p) {
  const s = tenCung(p);
  return Object.hasOwn(PALACE_ICONS, s) ? PALACE_ICONS[s] : "•";
}

async function loadOverview() {
  const ma = ++phien;
  phienCycle = {};
  cycles.value = []; expanded.value = {}; luan.value = {}; busy.value = {}; error.value = "";
  if (!tuviPersonBirth.value) {
    loading.value = false;
    error.value = "Chưa có ngày giờ sinh — chọn người ở tab Hồ sơ.";
    return;
  }
  loading.value = true;
  try {
    const resp = await fetch("/api/tu-vi/van-han", {
      method: "POST", headers: { "Content-Type": "application/json" }, credentials: "include",
      body: JSON.stringify(kemTuHoaPhai(kemMui({ birth_datetime_local: tuviPersonBirth.value,
        gender: tuviPersonGender.value || "nam", tang: "dai_van_overview" }))),
    });
    if (ma !== phien) return;
    if (!resp.ok) throw new Error(loiDeHieu(resp.status));
    const d = await resp.json().catch(() => null);
    if (ma !== phien) return;
    if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu Đại Vận không hợp lệ.");
    if (d.status !== "ok") throw new Error(_reasonMsg(d, "Máy chủ chưa trả về dữ liệu Đại Vận."));
    cycles.value = Array.isArray(d.cycles) ? d.cycles : [];
  } catch (e) {
    if (ma === phien) error.value = "Không tải được Đại Vận: " + _errMsg(e);
  } finally {
    if (ma === phien) loading.value = false;
  }
}

async function toggleCycle(ci) {
  if (expanded.value[ci] || busy.value[ci]) {
    phienCycle[ci] = (phienCycle[ci] || 0) + 1;
    expanded.value = { ...expanded.value, [ci]: null };
    busy.value = { ...busy.value, [ci]: false };
    return;
  }
  const ma = phien;
  const maC = (phienCycle[ci] = (phienCycle[ci] || 0) + 1);
  busy.value = { ...busy.value, [ci]: true };
  try {
    const resp = await fetch("/api/tu-vi/van-han", {
      method: "POST", headers: { "Content-Type": "application/json" }, credentials: "include",
      body: JSON.stringify(kemTuHoaPhai(kemMui({ birth_datetime_local: tuviPersonBirth.value,
        gender: tuviPersonGender.value || "nam", tang: "dai_van", cycle_index: ci, want_llm: false }))),
    });
    if (ma !== phien || maC !== phienCycle[ci]) return;
    if (!resp.ok) throw new Error(loiDeHieu(resp.status));
    const d = await resp.json().catch(() => null);
    if (ma !== phien || maC !== phienCycle[ci]) return;
    if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu Đại Vận không hợp lệ.");
    const okBlock = d.block && typeof d.block === "object" && !Array.isArray(d.block) ? d.block : null;
    expanded.value = {
      ...expanded.value,
      [ci]: d.status === "ok" && okBlock
        ? okBlock
        : { error: _reasonMsg(d, d.status === "ok" ? "Dữ liệu đại vận trống." : "Máy chủ chưa trả về dữ liệu Đại Vận.") },
    };
  } catch (e) {
    if (ma === phien && maC === phienCycle[ci]) expanded.value = { ...expanded.value, [ci]: { error: _errMsg(e) } };
  } finally {
    if (ma === phien && maC === phienCycle[ci]) busy.value = { ...busy.value, [ci]: false };
  }
}

async function genLuan(ci) {
  const ma = phien;
  busy.value = { ...busy.value, ["l" + ci]: true };
  try {
    const resp = await fetch("/api/tu-vi/van-han", {
      method: "POST", headers: { "Content-Type": "application/json" }, credentials: "include",
      body: JSON.stringify(kemTuHoaPhai(kemMui({ birth_datetime_local: tuviPersonBirth.value,
        gender: tuviPersonGender.value || "nam", tang: "dai_van", cycle_index: ci, want_llm: true }))),
    });
    if (ma !== phien) return;
    if (!resp.ok) throw new Error(loiDeHieu(resp.status));
    const d = await resp.json().catch(() => null);
    if (ma !== phien) return;
    if (!d || typeof d !== "object" || Array.isArray(d)) throw new Error("Dữ liệu luận Đại Vận không hợp lệ.");
    luan.value = { ...luan.value, [ci]: d.luan || "(kho sách chưa đủ nguồn để luận — không suy đoán)" };
  } catch (e) {
    if (ma === phien) luan.value = { ...luan.value, [ci]: "Lỗi: " + _errMsg(e) };
  } finally {
    if (ma === phien) busy.value = { ...busy.value, ["l" + ci]: false };
  }
}

function litHoa(blk) {
  return (Array.isArray(blk?.tu_hoa_van) ? blk.tu_hoa_van : [])
    .filter((h) => h && typeof h.cung === "string" && h.cung.trim() && !h.cung.trim().startsWith("("));
}

watch([activePersonKey, tuviPersonBirth, tuviPersonGender, () => muiCua(tuviPersonBirth.value), phaiTuHoa], loadOverview);
onMounted(loadOverview);
</script>

<template>
  <div class="dv-wrap" :class="{ 'dv-comfort': props.comfort }">
    <header class="dv-head">
      <div>
        <h2>🌗 12 Đại Vận — {{ tuviPersonName }}</h2>
        <p>Mỗi đại vận = 10 năm. Đọc theo <b>Thể-Dụng</b>: cung nguyên cục (Thể) VẬN HÀNH thế nào trong 10 năm ấy (Dụng). Nội dung sao <b>có nguồn</b>, không bịa.</p>
      </div>
      <button class="dv-refresh" @click="loadOverview" :disabled="loading">{{ loading ? "⏳" : "🔄" }}</button>
    </header>

    <div v-if="loading" class="dv-loading">Đang tải…</div>
    <div v-if="error" class="dv-error" role="alert"><p>{{ error }}</p></div>

    <p v-if="tenPhaiDangChon">Tứ Hóa theo bảng: <b>{{ tenPhaiDangChon }}</b></p>

    <div v-if="cycles.length" class="dv-timeline">
      <div v-for="c in cycles" :key="c.cycle_index" class="dv-card" :class="{ 'is-expanded': expanded[c.cycle_index] }">
        <div class="dv-head-row" @click="toggleCycle(c.cycle_index)">
          <div class="dv-left">
            <span class="dv-num">V{{ c.cycle_index }}</span>
            <div class="dv-age-range"><strong>tuổi {{ c.start_age }}-{{ c.end_age }}</strong></div>
          </div>
          <div class="dv-mid">
            <span class="dv-branch">{{ c.branch }}</span>
            <span class="dv-palace">{{ palaceIcon(c.cung_the) }} {{ tenCung(c.cung_the) }}</span>
          </div>
          <div class="dv-right">
            <div class="dv-stars">
              <span v-for="s in c.sao" :key="s" class="dv-star">{{ s }}</span>
              <span v-if="!c.sao?.length" class="dv-empty-star">(vô chính tinh)</span>
              <span v-if="c.sao_muon_xung" class="dv-empty-star">mượn xung</span>
            </div>
          </div>
          <span class="dv-toggle">{{ expanded[c.cycle_index] ? '▾' : '▸' }}</span>
        </div>

        <div v-if="busy[c.cycle_index]" class="dv-body"><p class="dv-loading">Đang tra nguồn…</p></div>
        <div v-else-if="expanded[c.cycle_index]" class="dv-body">
          <p v-if="expanded[c.cycle_index].error" class="dv-error" role="alert">{{ expanded[c.cycle_index].error }}</p>
          <template v-else>
            <p class="dv-thedung">{{ expanded[c.cycle_index].dien_giai_the_dung }}</p>
            <div v-if="litHoa(expanded[c.cycle_index]).length" class="dv-hoa-grid">
              <div v-for="h in litHoa(expanded[c.cycle_index])" :key="h.hoa" class="dv-hoa" :data-hoa="HOA_COLOR[h.hoa]">
                <b>{{ h.hoa }}</b> {{ h.sao }} → {{ tenCung(h.cung) }}<small>{{ h.nghia }}</small>
              </div>
            </div>
            <div class="dv-luan-zone">
              <button v-if="!luan[c.cycle_index] && !expanded[c.cycle_index].chua_co_nguon"
                class="dv-luan-btn" :disabled="busy['l'+c.cycle_index]" @click="genLuan(c.cycle_index)">
                {{ busy['l'+c.cycle_index] ? "Đang luận…" : "✍️ Luận đại vận này" }}
              </button>
              <div v-if="luan[c.cycle_index]" class="dv-luan">{{ luan[c.cycle_index] }}</div>
            </div>
            <LuatVan :block="expanded[c.cycle_index]" />
            <details class="dv-sources">
              <summary>📚 Chi tiết &amp; dẫn sách</summary>
              <div class="dv-sao">
                <template v-if="expanded[c.cycle_index].sao_nguon?.length">
                  <div v-for="(s, i) in expanded[c.cycle_index].sao_nguon" :key="i" class="dv-sao-item">
                    <p><b>{{ s.sao }}:</b> {{ s.dich }}</p><span class="dv-src">📖 {{ s.nguon }}</span>
                  </div>
                </template>
                <p v-else class="dv-chuanguon">Kho sách chưa có nội dung đã duyệt cho cung này — để trống.</p>
              </div>
            </details>
          </template>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.dv-wrap { --btk-scale: 1; padding: 1rem 1.5rem; max-width: 980px; margin: 0 auto; color: var(--read-text); font-size: calc(1rem * var(--btk-scale, 1)); }
.dv-wrap.dv-comfort { --btk-scale: 1.15; }
.dv-head { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 1px solid var(--read-border); padding-bottom: 0.7rem; margin-bottom: 1rem; }
.dv-head h2 { margin: 0 0 0.2rem 0; color: var(--read-han); font-size: calc(1.3rem * var(--btk-scale, 1)); }
.dv-head p { margin: 0; font-size: calc(0.85rem * var(--btk-scale, 1)); color: var(--read-text-dim); line-height: 1.5; }
.dv-refresh { background: var(--read-surface); border: 1px solid var(--read-border); color: var(--read-text-soft); padding: 0.4rem 0.7rem; border-radius: 4px; cursor: pointer; font: inherit; }
.dv-loading { text-align: center; padding: 1rem; color: var(--read-text-dim); }
.dv-error { color: var(--read-vermilion-text); padding: 0.6rem; background: var(--read-vermilion-soft); border-radius: 4px; }
.dv-timeline { display: flex; flex-direction: column; gap: 0.5rem; }
.dv-card { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 6px; overflow: hidden; }
.dv-card.is-expanded { border-color: var(--read-rule); }
.dv-head-row { display: grid; grid-template-columns: auto 1fr 2fr auto; gap: 0.8rem; align-items: center; padding: 0.6rem 0.9rem; cursor: pointer; }
.dv-left { display: flex; align-items: center; gap: 0.5rem; }
.dv-num { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); border: 1px solid var(--read-vermilion); width: 32px; height: 32px; border-radius: 50%; display: inline-flex; align-items: center; justify-content: center; font-size: calc(0.8rem * var(--btk-scale, 1)); font-weight: 700; }
.dv-age-range strong { color: var(--read-heading); font-size: calc(0.9rem * var(--btk-scale, 1)); }
.dv-mid { display: flex; align-items: center; gap: 0.4rem; }
.dv-branch { background: var(--read-bg-soft); border: 1px solid var(--read-border-strong); padding: 2px 8px; border-radius: 3px; color: var(--read-han); font-weight: 600; font-size: calc(0.85rem * var(--btk-scale, 1)); }
.dv-palace { font-size: calc(0.8rem * var(--btk-scale, 1)); color: var(--read-text-dim); }
.dv-right { display: flex; justify-content: flex-end; }
.dv-stars { display: flex; flex-wrap: wrap; gap: 0.25rem; justify-content: flex-end; }
.dv-star { background: var(--read-note-bg); color: var(--read-green); padding: 1px 6px; border-radius: 3px; font-size: calc(0.75rem * var(--btk-scale, 1)); }
.dv-empty-star { color: var(--read-text-faint); font-size: calc(0.75rem * var(--btk-scale, 1)); font-style: italic; }
.dv-toggle { color: var(--read-text-dim); font-size: calc(0.85rem * var(--btk-scale, 1)); }
.dv-body { padding: 0.8rem 0.9rem 1rem; border-top: 1px solid var(--read-border); background: var(--read-bg-soft); }
.dv-thedung { margin: 0 0 0.5rem; font-size: calc(0.9rem * var(--btk-scale, 1)); line-height: 1.6; color: var(--read-text); }
.dv-hoa-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr)); gap: 6px; margin-bottom: 0.7rem; }
.dv-hoa { border: 1px solid var(--read-border); border-left-width: 3px; border-radius: 6px; padding: 5px 9px; font-size: calc(0.78rem * var(--btk-scale, 1)); color: var(--read-text-soft); background: var(--read-surface); }
.dv-hoa small { display: block; color: var(--read-text-dim); margin-top: 2px; font-size: calc(0.75rem * var(--btk-scale, 1)); }
.dv-hoa[data-hoa="loc"] { border-left-color: var(--read-jade); }
.dv-hoa[data-hoa="quyen"] { border-left-color: var(--read-rule); }
.dv-hoa[data-hoa="khoa"] { border-left-color: var(--hanh-thuy); }
.dv-hoa[data-hoa="ky"] { border-left-color: var(--read-vermilion); }
.dv-sao-item { padding: 5px 0; border-top: 1px solid var(--read-border); }
.dv-sao-item:first-of-type { border-top: none; }
.dv-sao-item p { margin: 0; font-size: calc(0.85rem * var(--btk-scale, 1)); line-height: 1.55; color: var(--read-text-soft); }
.dv-src { font-size: calc(0.75rem * var(--btk-scale, 1)); color: var(--read-text-faint); }
.dv-chuanguon { font-size: calc(0.82rem * var(--btk-scale, 1)); font-style: italic; color: var(--read-text-faint); }
.dv-luan-zone { margin-top: 0.7rem; }
.dv-luan-btn { padding: 6px 12px; border-radius: 6px; cursor: pointer; border: 1px solid var(--read-border-strong); background: var(--read-cite-bg); color: var(--read-han); font-size: calc(0.82rem * var(--btk-scale, 1)); font-weight: 600; }
.dv-luan-btn:disabled { opacity: 0.6; }
.dv-luan { margin-top: 0.6rem; padding: 0.85rem 1rem; border-radius: 8px; background: var(--read-surface); border-left: 3px solid var(--read-rule); font-size: calc(0.9rem * var(--btk-scale, 1)); line-height: 1.75; color: var(--read-text); white-space: pre-wrap; }
.dv-sources { margin-top: 0.7rem; }
.dv-sources > summary { cursor: pointer; font-size: calc(0.78rem * var(--btk-scale, 1)); color: var(--read-text-dim); }
.dv-sources > summary + * { margin-top: 0.5rem; }
@media (max-width: 700px) { .dv-head-row { grid-template-columns: auto 1fr; } .dv-mid, .dv-right { grid-column: 1 / -1; justify-content: flex-start; } }
</style>
