<script setup>
/**
 * LuuVanDashboard — 7 vòng quẻ paradigm Khang Tiết.
 *
 * ⚠️ Iron Rule #4: KHÔNG hiển thị "cát/hung". Chỉ paradigm CẤU TRÚC.
 * Reference: docs/design/MAI-HOA-LUU-VAN-GOAL.md
 *
 * Input: solar datetime (dương lịch) — engine tự convert → lunar.
 * Hiển thị: SONG SONG dương + âm + can chi.
 * Auto-load: nếu user logged in → tự fetch birth từ profile DB.
 */
import { ref, computed, onMounted, watch } from "vue";
import HexagramSvg from "./diagrams/HexagramSvg.vue";
import { renderMarkdown, renderInline } from "../../lib/markdown.js";
import { authReady, isAuthenticated } from "../../stores/authStore.js";
import { useActivePersonBirth } from "../../stores/useActivePersonBirth.js";
import ActivePersonBar from "../ActivePersonBar.vue";
import { loiDeHieu } from "../../lib/loiDeHieu.js";
import { kemMui } from "../../lib/dongHo.js";

const CHUA_CO_NGAY = "Chưa có ngày sinh. Bạn nhập ở Trang đầu rồi quay lại đây nhé.";

// Solar birth input — empty default (sẽ thay khi auto-load từ user profile).
// Privacy 2026-05-27: KHÔNG hardcode founder.
const birthSolar = ref("");
const useNow = ref(true);
const nowSolar = ref("");

const autoLoadUser = ref(true);  // Try logged-in user first
const snapshot = ref(null);
const loading = ref(false);
const error = ref("");

const VONG_ORDER = [
  { key: "vong_1_khoi_sinh", color: "var(--read-han)", label: "1. Khởi Sinh" },
  { key: "vong_2_luu_nien", color: "var(--hanh-moc)", label: "2. Lưu Niên" },
  { key: "vong_3_luu_nguyet", color: "var(--hanh-thuy)", label: "3. Lưu Nguyệt" },
  { key: "vong_4_luu_nhat", color: "var(--read-han)", label: "4. Lưu Nhật" },
  { key: "vong_5_luu_thoi", color: "var(--read-vermilion-text)", label: "5. Lưu Thời" },
  { key: "vong_6_vu_tru", color: "var(--read-text-dim)", label: "6. Vũ trụ" },
  { key: "vong_7_cong_huong", color: "var(--read-vermilion-text)", label: "7. Cộng hưởng" },
];

const RELATION_COLOR = {
  "ti_hoa": "var(--read-text-dim)",
  "A_sinh_B": "var(--hanh-moc)",
  "B_sinh_A": "var(--hanh-moc)",
  "A_khac_B": "var(--hanh-tho)",
  "B_khac_A": "var(--hanh-tho)",
  "unknown": "var(--read-text-faint)",
};

async function loadSnapshot() {
  error.value = "";
  if (!birthSolar.value && !isAuthenticated.value) { error.value = CHUA_CO_NGAY; return; }
  loading.value = true;
  const body = {
    auto_load_user: autoLoadUser.value,
    birth_solar: birthSolar.value.replace("T", " "),
  };
  if (!useNow.value && nowSolar.value) {
    body.now_solar = nowSolar.value.replace("T", " ");
  }
  try {
    const r = await fetch("/api/yi-wiki/luu-van/snapshot", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(kemMui(body)),
    });
    if (!r.ok) {
      error.value = r.status === 400 ? CHUA_CO_NGAY : loiDeHieu(r.status);
      return;
    }
    snapshot.value = await r.json();
  } catch {
    error.value = loiDeHieu(0);
  } finally {
    loading.value = false;
  }
}

const calendarsBirth = computed(() => snapshot.value?.calendars?.birth);
const calendarsNow = computed(() => snapshot.value?.calendars?.now);

// V1 — LLM Tổng đọc
const llmNarrative = ref("");
const llmLoading = ref(false);
const llmError = ref("");
const llmMeta = ref(null);

async function callLLMTongDoc() {
  llmError.value = "";
  llmNarrative.value = "";
  llmMeta.value = null;
  if (authReady.value && !isAuthenticated.value) {
    llmError.value = "Bạn cần đăng nhập để mở phần đọc liền thành một bài.";
    return;
  }
  llmLoading.value = true;
  try {
    const body = {};
    if (birthSolar.value) body.birth_solar = birthSolar.value.replace("T", " ");
    if (!useNow.value && nowSolar.value) body.now_solar = nowSolar.value.replace("T", " ");
    const r = await fetch("/api/yi-wiki/luu-van/llm-tong-doc", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(kemMui(body)),
    });
    if (!r.ok) {
      llmError.value = r.status === 400 ? CHUA_CO_NGAY : loiDeHieu(r.status);
      return;
    }
    const d = await r.json();
    llmNarrative.value = d.narrative || "Máy chưa viết được bài này. Bạn thử lại sau ít phút.";
    llmMeta.value = { patterns: d.patterns_count };
  } catch {
    llmError.value = loiDeHieu(0);
  } finally {
    llmLoading.value = false;
  }
}

// Drawer chi tiết quẻ (Cải tiến B)
const drawerHexagram = ref(null);
const drawerLoading = ref(false);
const drawerError = ref("");

async function openDrawer(vongKey) {
  const v = snapshot.value?.[vongKey];
  if (!v?.chinh?.number) return;
  drawerHexagram.value = { loading: true, vongLabel: v.paradigm_meta.ten, movingLine: v.moving_line };
  drawerLoading.value = true;
  drawerError.value = "";
  try {
    const r = await fetch(`/api/yi-wiki/kinh-dich/que/${v.chinh.number}`);
    if (!r.ok) { drawerError.value = loiDeHieu(r.status); drawerHexagram.value = null; return; }
    const data = await r.json();
    drawerHexagram.value = { ...data, vongLabel: v.paradigm_meta.ten, movingLine: v.moving_line };
  } catch {
    drawerError.value = loiDeHieu(0);
    drawerHexagram.value = null;
  } finally {
    drawerLoading.value = false;
  }
}
function closeDrawer() {
  drawerHexagram.value = null;
}

// Lightweight markdown renderer cho narrative
// renderInline + renderMarkdown now imported from ../../lib/markdown.js
// — escape-first + scheme-safe links (was: local renderInline escaped HTML but
// renderMarkdown plain lines could carry javascript: links → XSS #22).

onMounted(loadSnapshot);
const BIRTH_SOURCE_LABEL = {
  solar_input: "Ngày giờ dương lịch bạn nhập",
  lunar_input: "Ngày giờ âm lịch bạn nhập",
  unknown: "Chưa xác định",
};
const GIAO_THOA_LABEL = Object.freeze({
  khoi_sinh_vs_luu_nien: "Khởi sinh ↔ Lưu niên",
  khoi_sinh_vs_luu_nguyet: "Khởi sinh ↔ Lưu nguyệt",
  khoi_sinh_vs_luu_nhat: "Khởi sinh ↔ Lưu nhật",
  khoi_sinh_vs_vu_tru: "Khởi sinh ↔ Vũ trụ",
  luu_nien_vs_luu_nguyet: "Lưu niên ↔ Lưu nguyệt",
  luu_nhat_vs_vu_tru: "Lưu nhật ↔ Vũ trụ",
});

function formatGiaoThoaKey(k) {
  if (typeof k === "string" && Object.hasOwn(GIAO_THOA_LABEL, k)) return GIAO_THOA_LABEL[k];
  return String(k || "").replace(/_/g, " ");
}

function formatBirthSource(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (BIRTH_SOURCE_LABEL[s]) return BIRTH_SOURCE_LABEL[s];
  if (s.startsWith("user_profile:")) return "Hồ sơ tài khoản";
  return s;
}

// MỘT NGUỒN: ngày sinh (dương) auto-điền từ hồ sơ tài khoản; đổi profile → force + chạy lại.
useActivePersonBirth(birthSolar, { onReady: loadSnapshot });
</script>

<template>
  <div class="lvd">
    <header class="lvd-head">
      <h3>🌀 Bảy vòng quẻ của bạn</h3>
      <p class="lvd-subtitle">
        Bảy quẻ, từ quẻ của ngày sinh tới quẻ của giờ này, đặt cạnh nhau để soi lại mình. <b>Không đoán tốt xấu.</b>
      </p>
    </header>

    <div class="lvd-form">
      <label class="form-toggle">
        <input type="checkbox" v-model="autoLoadUser" />
        Lấy ngày sinh từ hồ sơ của tôi
      </label>

      <ActivePersonBar />

      <label class="form-toggle">
        <input type="checkbox" v-model="useNow" />
        Xem cho lúc này (bỏ chọn để xem thời điểm khác)
      </label>
      <div v-if="!useNow" class="form-row">
        <span class="form-label">⏰ Bây giờ (dương):</span>
        <input type="datetime-local" v-model="nowSolar" />
      </div>

      <button class="btn-load" @click="loadSnapshot" :disabled="loading">
        {{ loading ? 'Đang tính…' : 'Xem bảy vòng' }}
      </button>
    </div>

    <div v-if="error" class="lvd-error" role="alert">{{ error }}</div>

    <!-- Lịch song song -->
    <div v-if="calendarsBirth && calendarsNow" class="lvd-calendars">
      <div class="cal-card">
        <div class="cal-head">📅 Sinh</div>
        <div class="cal-grid">
          <div><span>Dương:</span> <code>{{ calendarsBirth.solar }}</code></div>
          <div><span>Âm:</span> <code>{{ calendarsBirth.lunar }}{{ calendarsBirth.is_leap ? ' (nhuận)' : '' }}</code></div>
          <div><span>Năm:</span> <b>{{ calendarsBirth.year_can_chi }}</b></div>
          <div><span>Giờ:</span> <b>{{ calendarsBirth.hour_chi }}</b></div>
        </div>
      </div>
      <div class="cal-card">
        <div class="cal-head">⏰ Bây giờ</div>
        <div class="cal-grid">
          <div><span>Dương:</span> <code>{{ calendarsNow.solar }}</code></div>
          <div><span>Âm:</span> <code>{{ calendarsNow.lunar }}{{ calendarsNow.is_leap ? ' (nhuận)' : '' }}</code></div>
          <div><span>Năm:</span> <b>{{ calendarsNow.year_can_chi }}</b></div>
          <div><span>Giờ:</span> <b>{{ calendarsNow.hour_chi }}</b></div>
        </div>
      </div>
    </div>

    <!-- 7 vòng -->
    <div v-if="snapshot" class="lvd-grid">
      <div v-for="(vong, i) in VONG_ORDER" :key="vong.key" class="vong-card"
           :style="{borderTopColor: vong.color}"
           @click="openDrawer(vong.key)" :title="'Bấm để mở chi tiết quẻ'">
        <div class="vong-header">
          <span class="vong-label" :style="{color: vong.color}">{{ vong.label }}</span>
          <span class="vong-doi-moi">{{ snapshot[vong.key].paradigm_meta.doi_moi_khi }}</span>
        </div>
        <div class="vong-svg">
          <HexagramSvg
            :upper="snapshot[vong.key].chinh.upper"
            :lower="snapshot[vong.key].chinh.lower"
            :moving-line="snapshot[vong.key].moving_line"
            :size="80" :show-label="false" />
        </div>
        <div class="vong-name">
          <span v-if="snapshot[vong.key].chinh.number">#{{ snapshot[vong.key].chinh.number }} </span>
          {{ snapshot[vong.key].chinh.name_vi || snapshot[vong.key].chinh.name }}
          <span v-if="snapshot[vong.key].chinh.name_zh && snapshot[vong.key].chinh.name_zh !== '?'" class="vn-zh">{{ snapshot[vong.key].chinh.name_zh }}</span>
        </div>
        <div class="vong-struct">{{ snapshot[vong.key].chinh.name }}</div>
        <div class="vong-meta">
          <span>Hào động: <b>{{ snapshot[vong.key].moving_line }}</b></span>
        </div>

        <!-- Luận giải CỐT (mới) -->
        <div v-if="snapshot[vong.key].luan_giai?.loi_kinh" class="vong-luan">
          <div class="vong-han" v-if="snapshot[vong.key].luan_giai.loi_kinh">
            <span class="lbl">📜</span> {{ snapshot[vong.key].luan_giai.loi_kinh }}
          </div>
          <div class="vong-dich" v-if="snapshot[vong.key].luan_giai.loi_kinh_dich">
            <i>{{ snapshot[vong.key].luan_giai.loi_kinh_dich }}</i>
          </div>
          <div class="vong-hao" v-if="snapshot[vong.key].luan_giai.hao_brief">
            <span class="lbl">▸</span>
            <span v-html="renderInline(snapshot[vong.key].luan_giai.hao_brief)"></span>
          </div>
          <details v-if="snapshot[vong.key].luan_giai.tom_cot" class="vong-tom">
            <summary>📖 Tóm cốt và hướng đọc</summary>
            <p class="tom-cot">{{ snapshot[vong.key].luan_giai.tom_cot }}</p>
            <p class="paradigm-line"><b>Hướng đọc:</b> {{ snapshot[vong.key].paradigm_meta.paradigm }}</p>
          </details>
        </div>

        <div class="vong-bien-ho">
          <span>Biến: <code>{{ snapshot[vong.key].bien.name }}</code></span>
          <span>Hỗ: <code>{{ snapshot[vong.key].ho.name }}</code></span>
        </div>
      </div>
    </div>

    <!-- V2 — Patterns insight box -->
    <div v-if="snapshot?.patterns?.length" class="lvd-patterns">
      <h4>🔮 Các mẫu lặp nhận diện ({{ snapshot.patterns.length }})</h4>
      <div v-for="(p, i) in snapshot.patterns" :key="i" class="pattern-card" :class="`sev-${p.severity}`">
        <div class="p-label">{{ p.label }}</div>
        <div class="p-detail">{{ p.detail }}</div>
      </div>
    </div>

    <!-- V1 — LLM Tổng đọc -->
    <div v-if="snapshot" class="lvd-llm-section">
      <div class="llm-header">
        <h4>Đọc bảy quẻ liền thành một bài</h4>
        <button class="btn-llm" @click="callLLMTongDoc" :disabled="llmLoading">
          {{ llmLoading ? 'Đang viết, chừng nửa phút…' : (llmNarrative ? 'Viết lại' : 'Đọc liền thành một bài') }}
        </button>
      </div>
      <div v-if="llmError" class="lvd-error" role="alert">{{ llmError }}</div>
      <div v-if="llmNarrative" class="llm-result">
        <div v-if="llmMeta" class="llm-meta">
          Số mẫu lặp đối chiếu: {{ llmMeta.patterns }}
        </div>
        <article class="llm-narrative" v-html="renderMarkdown(llmNarrative)"></article>
      </div>
    </div>

    <!-- Tổng đọc rule-based (fallback narrative) -->
    <div v-if="snapshot?.tong_doc" class="lvd-tong-doc">
      <h4>📖 Tổng đọc — 7 vòng kể chuyện gì?</h4>
      <article v-html="renderMarkdown(snapshot.tong_doc.narrative)"></article>
    </div>

    <!-- Giao thoa -->
    <div v-if="snapshot" class="lvd-giao-thoa">
      <h4>⚡ Giao thoa Ngũ hành (KHÔNG cát/hung — chỉ cấu trúc)</h4>
      <table class="gt-table">
        <thead>
          <tr>
            <th>Cặp quẻ</th>
            <th>Thể ↔ Thể</th>
            <th>Dụng ↔ Dụng</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="(gt, k) in snapshot.giao_thoa" :key="k">
            <td><b>{{ formatGiaoThoaKey(k) }}</b><br><small>{{ gt.que_A }} ↔ {{ gt.que_B }}</small></td>
            <td>
              <div>
                <span :style="{color: RELATION_COLOR[gt.the_vs_the.relation]}">●</span>
                {{ gt.the_vs_the.label_vi }}
              </div>
              <div v-if="gt.the_vs_the.paradigm_rich" class="gt-rich">{{ gt.the_vs_the.paradigm_rich }}</div>
            </td>
            <td>
              <div>
                <span :style="{color: RELATION_COLOR[gt.dung_vs_dung.relation]}">●</span>
                {{ gt.dung_vs_dung.label_vi }}
              </div>
              <div v-if="gt.dung_vs_dung.paradigm_rich" class="gt-rich">{{ gt.dung_vs_dung.paradigm_rich }}</div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Drawer chi tiết quẻ (Cải tiến B) -->
    <aside v-if="drawerHexagram" class="lvd-drawer">
      <div class="ldr-head">
        <button type="button" class="ldr-close" aria-label="Đóng" @click="closeDrawer">✕</button>
        <span class="ldr-title">
          <small>{{ drawerHexagram.vongLabel }} · hào động {{ drawerHexagram.movingLine }}</small>
          <span v-if="drawerHexagram.number">#{{ drawerHexagram.number }} {{ drawerHexagram.name_vi }} {{ drawerHexagram.name_zh }}</span>
        </span>
      </div>
      <div class="ldr-body">
        <div v-if="drawerLoading" class="ldr-status">Đang đọc quẻ...</div>
        <div v-if="drawerError" class="ldr-error" role="alert">{{ drawerError }}</div>
        <article v-if="drawerHexagram.body_markdown" v-html="renderMarkdown(drawerHexagram.body_markdown)"></article>
      </div>
    </aside>

    <!-- Paradigm footer -->
    <div v-if="snapshot" class="lvd-foot">
      <p>
        <b>Nguyên tắc Tổ sư Khang Tiết</b>: <i>"Quan vật chí huyền chí vi, lý chỉ dị minh"</i> — Trần Đoàn.
        {{ snapshot._paradigm_note }}
      </p>
      <p v-if="snapshot.birth_source" class="src">
        Nguồn sinh thần: <span>{{ formatBirthSource(snapshot.birth_source) }}</span>
      </p>
    </div>
  </div>
</template>

<style scoped>
.lvd {
  padding: 1rem;
  background: var(--read-overlay-subtle);
  border-radius: 8px;
  margin: 0.5rem 0;
}
small { font-size: 0.75rem; }
.lvd-head h3 { margin: 0; color: var(--read-han); font-size: 1.05rem; }
.lvd-subtitle {
  color: var(--read-text-dim); font-style: italic; font-size: 0.85rem;
  margin: 0.3rem 0 0.8rem;
}
.lvd-form {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-radius: 6px; padding: 0.6rem 0.9rem; margin-bottom: 1rem;
}
.form-row {
  display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; margin: 0.3rem 0;
}
.form-label { color: var(--read-han); font-size: 0.85rem; min-width: 130px; font-weight: 600; }
.form-row input[type=datetime-local] {
  background: var(--read-bg-soft); color: var(--read-text, #e9dcc6);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.34));
  padding: 0.3rem 0.5rem; border-radius: 4px; font-size: 0.85rem;
}
.form-hint { color: var(--read-text-faint); font-size: 0.75rem; font-style: italic; }
.form-toggle input[type=checkbox] { width: 20px; min-width: 20px; height: 20px; min-height: 0; margin: 0; flex: none; }
.form-toggle {
  font-size: 0.82rem; color: var(--read-text-soft); display: flex; align-items: center; gap: 0.35rem;
  margin: 0.3rem 0; cursor: pointer;
}
.btn-load {
  background: var(--read-cite-bg); border: 1px solid var(--read-border, rgba(201, 161, 74, 0.34));
  color: var(--read-heading, #f3e6c8); padding: 0.45rem 1rem; border-radius: 5px; cursor: pointer;
  font-size: 0.88rem; margin-top: 0.4rem;
}
.btn-load:hover { background: var(--read-border, rgba(201, 161, 74, 0.34)); }
.lvd-error {
  color: var(--read-red); padding: 0.5rem 0.8rem;
  background: var(--read-vermilion-soft);
  border-left: 2px solid var(--read-red);
  border-radius: 4px; margin-bottom: 0.5rem;
}

/* Lịch song song */
.lvd-calendars {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem; margin-bottom: 1rem;
}
.cal-card {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-radius: 5px; padding: 0.5rem 0.7rem;
}
.cal-head { color: var(--read-han); font-weight: 600; font-size: 0.85rem; margin-bottom: 0.3rem; }
.cal-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.2rem 0.6rem;
  font-size: 0.8rem; color: var(--read-text-soft);
}
.cal-grid span { color: var(--read-text-dim); margin-right: 0.3rem; }
.cal-grid b { color: var(--read-han); }
.cal-grid code {
  background: var(--read-cite-bg); padding: 1px 4px; border-radius: 3px;
  color: var(--read-heading, #f3e6c8); font-size: 0.78rem;
}

.lvd-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 0.6rem;
}
.vong-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-cite-bg);
  border-top: 3px solid var(--read-han);
  border-radius: 6px;
  padding: 0.6rem 0.7rem;
  display: flex; flex-direction: column; gap: 0.3rem;
  cursor: pointer; transition: background-color .15s, border-color .15s, color .15s;
}
.vong-card:hover {
  background: var(--read-cite-bg);
  border-color: var(--read-border);
  transform: translateY(-1px);
}
.vong-header { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 0.2rem 0.5rem; }
.vong-label { font-weight: 600; font-size: 0.85rem; }
.vong-doi-moi { font-size: 0.75rem; color: var(--read-text-faint); font-style: italic; text-align: right; line-height: 1.35; }
.vong-svg { text-align: center; margin: 0.2rem 0; }
.vong-name { color: var(--read-han); font-size: 0.95rem; text-align: center; font-weight: 600; }
.vong-meta { font-size: 0.78rem; color: var(--read-text-soft); text-align: center; }
.vong-bien-ho {
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 0.2rem 0.5rem;
  font-size: 0.75rem; color: var(--read-text-dim); line-height: 1.4;
  margin-top: 0.2rem;
}
.vong-bien-ho code {
  background: var(--read-cite-bg); padding: 1px 4px; border-radius: 3px;
  color: var(--read-heading, #f3e6c8); font-size: 0.75rem;
}
.vong-paradigm { margin-top: 0.3rem; font-size: 0.78rem; }
.vong-paradigm summary { color: var(--read-text-dim); cursor: pointer; font-size: 0.75rem; }
.vong-paradigm p { color: var(--read-text-soft); margin: 0.3rem 0; line-height: 1.4; }
.vong-paradigm i { color: var(--read-han); }

/* CỐT: luận giải Lời Kinh + hào động */
.vong-struct {
  text-align: center; font-size: 0.75rem; color: var(--read-text-faint); margin-top: -0.1rem;
}
.vn-zh { font-size: 0.85rem; color: var(--read-han, #d9b977); margin-left: 0.2rem; }
.vong-luan {
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-border-strong);
  padding: 0.4rem 0.5rem; margin: 0.4rem 0;
  font-size: 0.78rem; line-height: 1.5;
}
.vong-han {
  color: var(--read-han); font-weight: 600; margin-bottom: 0.2rem;
}
.vong-han .lbl { color: var(--read-han); margin-right: 0.25rem; }
.vong-dich { color: var(--read-text-soft); margin-bottom: 0.3rem; font-size: 0.78rem; }
.vong-dich i { color: var(--read-text, #e9dcc6); font-style: italic; }
.vong-hao {
  color: var(--read-heading, #f3e6c8);
  border-top: 1px dashed var(--read-cite-bg);
  padding-top: 0.3rem;
  margin-top: 0.3rem;
  line-height: 1.5;
}
.vong-hao .lbl { color: var(--read-han, #d9b977); }
.vong-hao :deep(b) { color: var(--read-han); }
.vong-hao :deep(i) { color: var(--read-han); }
.vong-tom { margin-top: 0.4rem; }
.vong-tom summary { color: var(--read-text-dim); cursor: pointer; font-size: 0.75rem; line-height: 1.4; }
.vong-tom .tom-cot { color: var(--read-text-soft); font-size: 0.75rem; margin: 0.3rem 0; line-height: 1.5; }
.vong-tom .paradigm-line { color: var(--read-text-dim); font-size: 0.75rem; font-style: italic; line-height: 1.45; }
.vong-tom .paradigm-line b { color: var(--read-han); font-style: normal; }

/* TỔNG ĐỌC narrative */
.lvd-tong-doc {
  margin-top: 1.5rem;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 1rem 1.2rem;
}
.lvd-tong-doc h4 {
  color: var(--read-han); margin: 0 0 0.5rem; font-size: 1rem;
}
.lvd-tong-doc article :deep(h2) {
  color: var(--read-han); font-size: 0.95rem; margin: 1rem 0 0.4rem;
  border-bottom: 1px solid var(--read-border); padding-bottom: 0.2rem;
}
.lvd-tong-doc article :deep(p) {
  color: var(--read-text-soft); line-height: 1.65; margin: 0.4rem 0; font-size: 0.88rem;
}
.lvd-tong-doc article :deep(b) { color: var(--read-han); }
.lvd-tong-doc article :deep(i) { color: var(--read-han); }
.lvd-tong-doc article :deep(code) {
  background: var(--read-cite-bg); color: var(--read-heading, #f3e6c8);
  padding: 1px 5px; border-radius: 3px; font-size: 0.85rem;
}
.lvd-tong-doc article :deep(blockquote) {
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-han);
  padding: 0.4rem 0.7rem; margin: 0.5rem 0;
  font-style: italic; color: var(--read-heading);
}
.lvd-tong-doc article :deep(ul) {
  padding-left: 1.4rem; line-height: 1.6; color: var(--read-text-soft);
}
.lvd-tong-doc article :deep(li) { margin: 0.2rem 0; }

.lvd-giao-thoa { margin-top: 1.2rem; overflow-x: auto; }
.lvd-giao-thoa h4 { color: var(--read-han, #d9b977); font-size: 0.95rem; margin: 0 0 0.4rem; }
.gt-table { width: 100%; border-collapse: collapse; font-size: 0.83rem; }
.gt-table th, .gt-table td {
  border: 1px solid var(--read-cite-bg);
  padding: 0.35rem 0.55rem; text-align: left; vertical-align: top;
}
.gt-table th { background: var(--read-cite-bg); color: var(--read-heading, #f3e6c8); }
.gt-table td { color: var(--read-text-soft); }
.gt-table small { color: var(--read-text-faint); font-size: 0.75rem; }

.lvd-foot {
  margin-top: 1rem; padding: 0.6rem 0.8rem;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-han);
  font-size: 0.78rem; color: var(--read-text-soft); line-height: 1.5;
}
.lvd-foot b { color: var(--read-han); }
.lvd-foot i { color: var(--read-han); }
.lvd-foot .src { font-size: 0.75rem; color: var(--read-text-faint); margin-top: 0.3rem; line-height: 1.4; }
.lvd-foot code {
  background: var(--read-cite-bg); padding: 1px 4px; border-radius: 3px;
  color: var(--read-heading, #f3e6c8);
}

/* V2 — Patterns insight */
.lvd-patterns {
  margin-top: 1rem;
  background: var(--read-vermilion-soft);
  border: 1px solid color-mix(in srgb, var(--read-vermilion) 36%, transparent);
  border-radius: 8px; padding: 0.8rem 1rem;
}
.lvd-patterns h4 { color: var(--read-red); margin: 0 0 0.5rem; font-size: 0.95rem; }
.pattern-card {
  padding: 0.5rem 0.7rem; margin-bottom: 0.5rem; border-radius: 5px;
  border-left: 3px solid;
}
.pattern-card.sev-high { background: var(--read-vermilion-soft); border-color: var(--read-red); }
.pattern-card.sev-medium { background: var(--read-cite-bg); border-color: var(--read-han); }
.pattern-card.sev-low { background: var(--read-note-bg); border-color: var(--read-green); }
.p-label { font-weight: 600; color: var(--read-heading); font-size: 0.92rem; margin-bottom: 0.2rem; }
.p-detail { color: var(--read-text-soft); font-size: 0.82rem; line-height: 1.5; }

/* V1 — LLM section */
.lvd-llm-section {
  margin-top: 1rem;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.34));
  border-radius: 8px; padding: 0.8rem 1rem;
}
.llm-header { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem; }
.llm-header h4 { color: var(--read-heading, #f3e6c8); margin: 0; font-size: 0.95rem; }
.btn-llm {
  background: var(--read-cite-bg); border: 1px solid var(--read-rule, #c9a14a);
  color: var(--read-heading, #f3e6c8); padding: 0.45rem 0.95rem; border-radius: 5px; cursor: pointer; font-size: 0.85rem;
}
.btn-llm:hover { background: var(--accent-gold, #e8c95a); color: var(--read-btn-fg); }
.btn-llm:disabled { opacity: 0.6; cursor: wait; }
.llm-result { margin-top: 0.7rem; }
.llm-meta {
  font-size: 0.75rem; color: var(--read-text-dim); padding: 0.3rem 0.5rem;
  background: var(--read-overlay-subtle); border-radius: 4px; margin-bottom: 0.5rem;
  line-height: 1.4;
}
.llm-narrative :deep(h1), .llm-narrative :deep(h2), .llm-narrative :deep(h3) {
  color: var(--read-han); margin: 0.8rem 0 0.4rem;
}
.llm-narrative :deep(h1) { font-size: 1.1rem; }
.llm-narrative :deep(h2) { font-size: 1rem; border-bottom: 1px solid var(--read-border); padding-bottom: 0.15rem; }
.llm-narrative :deep(h3) { font-size: 0.92rem; }
.llm-narrative :deep(p) { color: var(--read-text); line-height: 1.7; margin: 0.5rem 0; font-size: 0.9rem; }
.llm-narrative :deep(b) { color: var(--read-han); }
.llm-narrative :deep(i) { color: var(--read-han); font-style: italic; }
.llm-narrative :deep(blockquote) {
  background: var(--read-cite-bg); border-left: 2px solid var(--read-han);
  padding: 0.4rem 0.7rem; margin: 0.5rem 0; font-style: italic; color: var(--read-heading);
}

/* V3 — paradigm_rich trong giao thoa */
.gt-rich {
  font-size: 0.75rem; color: var(--read-han); margin-top: 0.2rem;
  font-style: italic; line-height: 1.4;
}

/* Drawer chi tiết quẻ (Cải tiến B) */
.lvd-drawer {
  position: fixed; top: 60px; right: 0; bottom: 0; width: 540px; max-width: 92vw;
  background: var(--read-bg-soft); border-left: 2px solid var(--read-han); z-index: 200;
  display: flex; flex-direction: column; box-shadow: -4px 0 24px rgba(0,0,0,0.5);
}
.ldr-head {
  padding: 0.6rem 0.9rem; background: var(--read-surface-elevated); color: var(--read-heading);
  border-bottom: 1px solid var(--read-border);
  display: flex; gap: 0.7rem; align-items: center; flex-shrink: 0;
}
.ldr-close {
  background: var(--read-overlay-hover); border: 1px solid var(--read-border); color: var(--read-heading);
  padding: 0.25rem 0.6rem; border-radius: 4px; cursor: pointer; font-weight: bold;
}
.ldr-close:hover { background: var(--read-surface-elevated); }
.ldr-title { display: flex; flex-direction: column; line-height: 1.2; }
.ldr-title small { color: var(--read-han); font-size: 0.75rem; font-style: italic; line-height: 1.35; }
.ldr-title span { color: var(--read-han); font-weight: 600; }
.ldr-body { flex: 1; overflow-y: auto; padding: 1rem 1.2rem; }
.ldr-status, .ldr-error { padding: 1rem; text-align: center; color: var(--read-text-dim); }
.ldr-error { color: var(--read-red); }
.ldr-body :deep(h1) { font-size: 1.25rem; color: var(--read-han); margin: 0.5rem 0; }
.ldr-body :deep(h2) { font-size: 1.05rem; color: var(--read-han); margin: 1rem 0 0.4rem; border-bottom: 1px solid var(--read-border); padding-bottom: 0.2rem; }
.ldr-body :deep(h3) { font-size: 0.95rem; color: var(--read-han); margin: 0.7rem 0 0.3rem; }
.ldr-body :deep(p) { color: var(--read-text-soft); line-height: 1.6; margin: 0.4rem 0; font-size: 0.88rem; }
.ldr-body :deep(b) { color: var(--read-han); }
.ldr-body :deep(i) { color: var(--read-han); }
.ldr-body :deep(code) { background: var(--read-cite-bg); color: var(--read-heading, #f3e6c8); padding: 1px 5px; border-radius: 3px; font-size: 0.85rem; }
.ldr-body :deep(blockquote) {
  background: var(--read-cite-bg); border-left: 2px solid var(--read-han);
  padding: 0.4rem 0.7rem; margin: 0.5rem 0; color: var(--read-heading); font-style: italic;
}
.ldr-body :deep(table) { border-collapse: collapse; width: 100%; margin: 0.5rem 0; font-size: 0.82rem; }
.ldr-body :deep(th), .ldr-body :deep(td) {
  border: 1px solid var(--read-cite-bg); padding: 0.3rem 0.5rem; text-align: left; vertical-align: top;
}
.ldr-body :deep(th) { background: var(--read-cite-bg); color: var(--read-han); }
.ldr-body :deep(td) { color: var(--read-text-soft); }
.ldr-body :deep(ul) { padding-left: 1.3rem; line-height: 1.55; }
.ldr-body :deep(li) { color: var(--read-text-soft); margin: 0.2rem 0; }
.ldr-body :deep(hr) { border: 0; border-top: 1px dashed var(--read-border); margin: 1rem 0; }

@media (max-width: 700px) {
  .lvd-calendars { grid-template-columns: 1fr; }
  .cal-grid { grid-template-columns: 1fr; }
  .lvd-drawer { width: 100%; }
  .form-row input[type=datetime-local] { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .form-toggle { min-height: 44px; }
  .btn-load, .btn-llm, .ldr-close { min-height: 44px; }
  .ldr-body :deep(table) { display: block; overflow-x: auto; }
}
</style>
