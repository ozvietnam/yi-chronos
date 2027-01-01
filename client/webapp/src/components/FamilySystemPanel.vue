<script setup>
import { computed, ref } from "vue";
import { postFamilyResonance } from "../lib/api";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import PersonPicker from "./PersonPicker.vue";
import {
  familyMembers as sharedFamilyMembers,
  weddingDatetime as sharedWedding,
  setFamily,
  clearFamily,
} from "../stores/familyStore.js";
import { muiCua } from "../lib/dongHo.js";

const ROLE_OPTIONS = [
  { value: "self", label: "Bản thân" },
  { value: "spouse", label: "Vợ / Chồng" },
  { value: "child", label: "Con" },
  { value: "parent", label: "Cha mẹ" },
  { value: "sibling", label: "Anh chị em" },
  { value: "boss", label: "Cấp trên" },
];
const DERIVED_HEX_LABEL = Object.freeze({
  chanh: "Chánh",
  ho: "Hỗ",
  bien: "Biến",
  giao: "Giao",
  phuc: "Phục",
  bao: "Báo",
});

const ELEMENT_COLOR = {
  kim: "var(--hanh-kim)",
  hỏa: "var(--read-vermilion-text)",
  mộc: "var(--read-green)",
  thủy: "var(--astro-water)",
  thổ: "var(--astro-earth)",
};

const INTERACTION_COLOR = {
  "đồng chi": "var(--astro-air)",
  "lục hợp": "var(--read-green)",
  "tam hợp": "var(--read-green)",
  "xung": "var(--read-vermilion-text)",
  "trung tính": "var(--read-text-dim)",
};

const CLASH_LABEL = {
  "khắc": "khắc",
  "đồng": "đồng hành",
  "sinh": "sinh",
  "neutral": "trung tính",
};

// Dùng bản nháp cục bộ để mở tab Gia đạo không tự tạo hồ sơ rỗng vào localStorage (YICHRONOS-344-P2-02).
const members = ref(
  sharedFamilyMembers.value.length > 0
    ? sharedFamilyMembers.value.map((m) => ({ ...m }))
    : [
        { role: "self", name: "", birth_year: null, birth_datetime_local: "" },
        { role: "spouse", name: "", birth_year: null, birth_datetime_local: "" },
      ],
);
const weddingDatetime = ref(sharedWedding.value || "");
const data = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const unifiedDualCards = computed(() => {
  const uh = data.value?.unified_household;
  if (!uh) return [];
  const upper = layHinhTuongQuai(uh.upper_trigram);
  const lower = layHinhTuongQuai(uh.lower_trigram);
  if (upper && lower && upper.so === lower.so) {
    return [{ key: "same", role: "Thượng & Hạ cùng quẻ", data: upper }];
  }
  const out = [];
  if (upper) out.push({ key: "upper", role: "Quẻ Thượng", data: upper });
  if (lower) out.push({ key: "lower", role: "Quẻ Hạ", data: lower });
  return out;
});

function addMember(role = "child") {
  members.value.push({ role, name: "", birth_year: 2020, birth_datetime_local: "" });
}

function removeMember(idx) {
  members.value.splice(idx, 1);
}

async function load() {
  errorMsg.value = "";
  loading.value = true;
  try {
    const cleanMembers = members.value
      .filter((m) => m.birth_year && m.name)
      .map((m) => ({
        role: m.role,
        name: m.name,
        birth_year: Number(m.birth_year),
        timezone: muiCua(m.birth_datetime_local),
        birth_datetime_local: m.birth_datetime_local
          ? (m.birth_datetime_local.length === 16
              ? m.birth_datetime_local + ":00"
              : m.birth_datetime_local)
          : null,
      }));
    if (cleanMembers.length === 0) {
      errorMsg.value = "Cần ít nhất 1 thành viên có tên + năm sinh";
      return;
    }
    const validToSave = members.value.filter((m) => m.birth_year && m.name);
    if (validToSave.length > 0) {
      setFamily(validToSave.map((m) => ({ ...m })), weddingDatetime.value || "");
      // Đồng bộ lại _person_id sau khi lưu để bấm Tính nhiều lần không nhân bản hồ sơ (YICHRONOS-344-P2-02).
      const saved = sharedFamilyMembers.value;
      validToSave.forEach((m, i) => {
        if (saved[i]?._person_id) m._person_id = saved[i]._person_id;
      });
    }
    const wedding = weddingDatetime.value
      ? (weddingDatetime.value.length === 16 ? weddingDatetime.value + ":00" : weddingDatetime.value)
      : null;
    const result = await postFamilyResonance({
      members: cleanMembers,
      weddingDatetimeLocal: wedding,
    });
    if (result.status === "ok") {
      data.value = result;
    } else {
      errorMsg.value = result.message || "Không tính được";
    }
  } catch (err) {
    const raw = String(err?.message || err || "");
    const status = err?.status || Number(/^HTTP\s+(\d{3})\b/.exec(raw)?.[1] || 0);
    if (!status || status >= 500 || status === 401 || status === 402 || status === 403 || status === 429) {
      errorMsg.value = loiDeHieu(status || 0);
    } else {
      let detail = "";
      const jIdx = raw.indexOf("{");
      if (jIdx !== -1) {
        try {
          const parsed = JSON.parse(raw.slice(jIdx));
          if (typeof parsed?.detail === "string") detail = parsed.detail;
          else if (typeof parsed?.message === "string") detail = parsed.message;
        } catch {
          detail = "";
        }
      } else {
        detail = raw.replace(/^HTTP\s+\d{3}:\s*/, "").trim();
      }
      errorMsg.value = loiDeHieu(status, detail);
    }
  } finally {
    loading.value = false;
  }
}

const roleLabel = (role) =>
  ROLE_OPTIONS.find((o) => o.value === role)?.label || role;

const overlayItems = computed(() => data.value?.thai_tue_overlay || []);
const bridges = computed(() => data.value?.bridges || []);
const unifiedSig = computed(() => data.value?.unified_household?.member_signatures || []);
</script>

<template>
  <section class="panel fs-panel">
    <div class="panel-title">
      <span>Hệ thống Gia đạo — đa chủ thể</span>
      <small>4 phương pháp hợp nhất</small>
    </div>

    <p class="fs-note">
      Một người không phải hòn đảo. Khi bạn có vợ/chồng và con, năng lượng cộng hưởng.
      Hệ thống tính: <b>(1)</b> Quẻ Gia Đạo từ ngày cưới · <b>(2)</b> Thái Tuế Nhập Quái —
      chi sinh từng người ánh vào lá số · <b>(3)</b> Số học Mai Hoa hợp nhất ·
      <b>(4)</b> Nhịp ngũ hành trung gian — phát hiện ai làm cầu nối thông quan.
    </p>

    <div class="fs-form">
      <h5>Thành viên gia đình</h5>
      <div v-for="(m, idx) in members" :key="idx" class="member-row">
        <select v-model="m.role">
          <option v-for="opt in ROLE_OPTIONS" :key="opt.value" :value="opt.value">
            {{ opt.label }}
          </option>
        </select>
        <input v-model="m.name" type="text" placeholder="Tên" />
        <input v-model.number="m.birth_year" type="number" min="1900" max="2100" placeholder="Năm" />
        <PersonPicker v-model="m.birth_datetime_local" label="Chọn hồ sơ"
          @picked="p => { m.name = p.name || m.name; const yr = parseInt(String(p.birth_datetime_local || '').slice(0, 4)); if (yr) m.birth_year = yr; }" />
        <button type="button" class="del-btn" aria-label="Xóa thành viên" @click="removeMember(idx)" v-if="members.length > 1">×</button>
      </div>
      <div class="add-row">
        <button class="add-btn" @click="addMember('child')">+ Thêm con</button>
        <button class="add-btn" @click="addMember('parent')">+ Thêm cha mẹ</button>
        <button class="add-btn" @click="addMember('sibling')">+ Thêm anh chị em</button>
      </div>

      <h5>Ngày cưới (tuỳ chọn — cho Quẻ Gia Đạo)</h5>
      <input v-model="weddingDatetime" type="datetime-local" step="60" />

      <button class="apply-btn" @click="load" :disabled="loading">
        {{ loading ? "Đang tính..." : "Tính cộng hưởng gia đình" }}
      </button>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <template v-if="data">
      <!-- Method 1: Marriage / Self natal -->
      <div class="fs-row">
        <div v-if="data.self_natal" class="natal-card">
          <h6>Quẻ bản mệnh chủ hộ</h6>
          <strong>{{ data.self_natal.primary_name }}</strong>
          <small>quẻ {{ data.self_natal.primary_king_wen }} · {{ data.self_natal.primary_binary }}</small>
          <span class="meta">{{ data.self_natal.upper_trigram }} / {{ data.self_natal.lower_trigram }}</span>
        </div>
        <div v-if="data.marriage_hexagram" class="natal-card marriage">
          <h6>Quẻ Gia Đạo (ngày cưới)</h6>
          <strong>{{ data.marriage_hexagram.primary_name }}</strong>
          <small>quẻ {{ data.marriage_hexagram.primary_king_wen }} · {{ data.marriage_hexagram.primary_binary }}</small>
          <span class="meta">{{ data.marriage_hexagram.upper_trigram }} / {{ data.marriage_hexagram.lower_trigram }}</span>
        </div>
      </div>

      <!-- Method 2: Thái Tuế overlay -->
      <h5 v-if="overlayItems.length">Thái Tuế Nhập Quái — chi sinh các thành viên</h5>
      <ul class="overlay-list">
        <li v-for="(item, i) in overlayItems" :key="i"
          :style="{ borderLeftColor: INTERACTION_COLOR[item.interaction] }">
          <div class="ov-head">
            <strong>{{ item.member_role_vi }} · {{ item.member_name }}</strong>
            <span class="ov-branch">chi {{ item.member_year_branch }}</span>
            <span class="ov-luc-than" v-if="item.luc_than_target !== '—'">
              vai trò: {{ item.luc_than_target }}
            </span>
            <span class="ov-int" :style="{ color: INTERACTION_COLOR[item.interaction] }">
              {{ item.interaction }} ({{ item.score >= 0 ? '+' : '' }}{{ item.score }})
            </span>
          </div>
          <div class="ov-expl">{{ item.explanation }}</div>
        </li>
      </ul>

      <!-- Method 3: Unified household -->
      <h5>Số học Mai Hoa hợp nhất</h5>
      <div class="unified-block">
        <div class="unified-result">
          <h6>Quẻ hợp nhất gia đạo</h6>
          <strong>{{ data.unified_household.primary_name }}</strong>
          <small>quẻ {{ data.unified_household.primary_king_wen }} · {{ data.unified_household.primary_binary }}</small>
          <div class="derived-row">
            <span v-for="key in ['chanh', 'ho', 'bien', 'giao', 'phuc', 'bao']" :key="key" class="d-cell">
              <span class="dk">{{ DERIVED_HEX_LABEL[key] || key }}</span>
              <span class="dn">{{ data.unified_household.derived_hexagrams[key].name_vi }}</span>
            </span>
          </div>
          <div v-if="unifiedDualCards.length" class="fs-dual-imagery" data-test="family-dual-imagery">
            <div v-for="card in unifiedDualCards" :key="card.key" class="fs-dual-card">
              <p class="fs-dual-kicker">{{ card.role }} · Quẻ {{ card.data.ten }} ({{ card.data.nhan }})</p>
              <div class="fs-dual-grid">
                <p><strong>Thiên nhiên:</strong> {{ card.data.thien_nhien }}</p>
                <p><strong>Đời sống 2027:</strong> {{ card.data.doi_song_2027 }}</p>
              </div>
              <p class="fs-dual-lai"><strong>Cách giữ nhịp:</strong> {{ card.data.cam_lai }}</p>
            </div>
          </div>
        </div>
        <details class="fs-tier3-drawer" data-tier="3" data-test="family-mod-formula-drawer">
          <summary>Chi tiết phép tính số lý &amp; lấy dư (mở rộng)</summary>
          <div class="formula">
            <div>
              Số lý của từng thành viên =
              <span>chỉ số chi năm sinh + tháng âm lịch + ngày âm lịch</span>
            </div>
            <ul class="sig-list">
              <li v-for="s in unifiedSig" :key="s.name">
                {{ roleLabel(s.role) }} <b>{{ s.name }}</b>:
                chi <b>{{ s.year_branch }}</b> ({{ s.year_branch_idx }})
                · âm lịch {{ s.lunar_day }}/{{ s.lunar_month }}
                → <b>{{ s.signature_sum }}</b>
              </li>
            </ul>
            <div class="formula-line">
              <span>
                Quẻ trên (các thành viên người lớn, chưa tính con): tổng
                <b>{{ data.unified_household.sum_excluding_children }} chia 8 lấy dư (dư 0 lấy 8) = {{ data.unified_household.upper_num }}</b>
                ({{ data.unified_household.upper_trigram }})
              </span>
            </div>
            <div class="formula-line">
              <span>
                Quẻ dưới (cả nhà gồm con): tổng
                <b>{{ data.unified_household.sum_full }} chia 8 lấy dư (dư 0 lấy 8) = {{ data.unified_household.lower_num }}</b>
                ({{ data.unified_household.lower_trigram }})
              </span>
            </div>
            <div class="formula-line">
              <span>Hào động: tổng {{ data.unified_household.sum_full }} chia 6 lấy dư (dư 0 lấy 6) = <b>{{ data.unified_household.moving_line }}</b></span>
            </div>
          </div>
        </details>
      </div>

      <!-- Method 4: Bridges -->
      <h5>Cầu nối ngũ hành (Nhịp ngũ hành trung gian)</h5>
      <ul class="bridges-list">
        <li v-for="(b, i) in bridges" :key="i" :class="['bridge', `clash-${b.clash_type}`]">
          <span class="b-pair">
            <span :style="{ color: ELEMENT_COLOR[b.element_a] }">{{ b.pair_a }} ({{ b.element_a }})</span>
            <span class="b-vs">↔</span>
            <span :style="{ color: ELEMENT_COLOR[b.element_b] }">{{ b.pair_b }} ({{ b.element_b }})</span>
          </span>
          <span class="b-clash">{{ CLASH_LABEL[b.clash_type] }}</span>
          <span v-if="b.bridge_member" class="b-bridge">
            ✓ <b>{{ b.bridge_member }}</b> ({{ b.bridge_element }}) thông quan: {{ b.bridge_path }}
          </span>
          <span v-else-if="b.clash_type === 'khắc'" class="b-no-bridge">
            ✗ chưa có thành viên thông quan
          </span>
        </li>
      </ul>
    </template>
  </section>
</template>

<style scoped>
.fs-panel { display: flex; flex-direction: column; gap: 12px; }

.fs-note {
  font-size: 0.82rem; color: var(--read-text-dim);
  border-left: 2px solid var(--read-border-strong); padding-left: 10px;
  margin: 0; line-height: 1.5;
}

h5 {
  margin: 6px 0 0 0; font-size: 0.85rem;
  color: var(--read-text-soft); text-transform: uppercase;
  letter-spacing: 0.4px; font-weight: 600;
}
h6 {
  margin: 0 0 4px 0; font-size: 0.74rem;
  color: var(--read-text-dim); text-transform: uppercase; letter-spacing: 0.4px;
}

.fs-form {
  display: flex; flex-direction: column; gap: 8px;
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
}

.member-row {
  display: grid;
  grid-template-columns: 124px minmax(124px, 1fr) 124px minmax(160px, 1.2fr) 36px;
  gap: 6px; align-items: center;
}

.member-row select,
.member-row input,
.fs-form > input[type="datetime-local"] {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-heading); border-radius: 5px; padding: 5px 7px; font-size: 0.82rem;
  width: 100%; min-width: 0; box-sizing: border-box;
}

.del-btn {
  background: var(--read-vermilion-soft); border: 1px solid var(--read-vermilion);
  color: var(--read-vermilion-text); padding: 3px 8px; border-radius: 4px;
  font-size: 0.9rem; cursor: pointer; line-height: 1;
}

.add-row { display: flex; gap: 6px; flex-wrap: wrap; }
.add-btn {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  color: var(--read-text-soft); padding: 5px 12px; border-radius: 5px;
  font-size: 0.78rem; cursor: pointer;
}

.apply-btn {
  background: var(--read-cite-bg); border: 1px solid var(--read-border-strong);
  color: var(--read-han); padding: 8px 16px; border-radius: 6px;
  font-size: 0.85rem; font-weight: 600; cursor: pointer;
}
.apply-btn:disabled { opacity: 0.5; cursor: not-allowed; }

.fs-row {
  display: grid; grid-template-columns: 1fr 1fr; gap: 8px;
}

.natal-card {
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border);
  border-radius: 8px; padding: 8px 10px;
  display: flex; flex-direction: column; gap: 2px;
}
.natal-card.marriage { border-color: var(--read-border-strong); background: var(--read-cite-bg); }
.natal-card strong { font-size: 1.1rem; color: var(--read-han); }
.natal-card small { color: var(--read-text-dim); font-size: 0.72rem; }
.natal-card .meta { font-size: 0.78rem; color: var(--read-text-dim); margin-top: 4px; }

.overlay-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 4px;
}
.overlay-list li {
  background: var(--read-overlay-subtle); border-left: 3px solid;
  border-radius: 0 6px 6px 0; padding: 6px 10px;
}
.ov-head {
  display: flex; gap: 8px; align-items: baseline; flex-wrap: wrap;
  font-size: 0.82rem;
}
.ov-head strong { color: var(--read-han); }
.ov-branch { color: var(--read-text-dim); font-family: ui-monospace, monospace; font-size: 0.74rem; }
.ov-luc-than { font-size: 0.74rem; color: var(--read-text-dim); }
.ov-int { font-weight: 700; margin-left: auto; }
.ov-expl { font-size: 0.78rem; color: var(--read-text-soft); margin-top: 3px; }

.unified-block {
  background: var(--read-overlay-subtle); padding: 10px; border-radius: 8px;
  display: flex; flex-direction: column; gap: 10px;
}
.fs-tier3-drawer {
  border-top: 1px solid var(--read-border);
  padding-top: 6px;
}
.fs-tier3-drawer > summary {
  cursor: pointer;
  color: var(--read-text-dim);
  font-size: 0.78rem;
  font-weight: 600;
}
.fs-tier3-drawer[open] > summary {
  margin-bottom: 6px;
}
.formula {
  font-size: 0.8rem; color: var(--read-text-soft); line-height: 1.5;
  display: flex; flex-direction: column; gap: 6px;
}
.formula code {
  background: var(--read-overlay-subtle); padding: 1px 5px; border-radius: 3px;
  font-size: 0.74rem;
}
.sig-list {
  list-style: disc inside; margin: 0; padding: 4px 0;
  font-size: 0.74rem; color: var(--read-text-soft);
}
.sig-list b { color: var(--read-han); }
.formula-line {
  font-size: 0.78rem; color: var(--read-text-soft);
  padding: 3px 6px; background: var(--read-cite-bg); border-radius: 4px;
}
.formula-line b { color: var(--read-han); }

.unified-result {
  background: var(--read-cite-bg); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 8px 10px;
  display: flex; flex-direction: column; gap: 4px;
}
.fs-dual-imagery {
  margin-top: 8px;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(260px, 100%), 1fr));
  gap: 8px;
}
.fs-dual-card {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.fs-dual-card .fs-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.fs-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.fs-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.fs-dual-card .fs-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.unified-result > strong { font-size: 1.1rem; color: var(--read-han); }
.unified-result small { color: var(--read-text-dim); font-size: 0.72rem; }

.derived-row { display: flex; gap: 4px; flex-wrap: wrap; margin-top: 6px; }
.d-cell {
  display: flex; gap: 4px; align-items: baseline;
  background: var(--read-overlay-subtle); padding: 2px 6px; border-radius: 3px;
  font-size: 0.7rem;
}
.d-cell .dk { color: var(--read-text-dim); text-transform: uppercase; }
.d-cell .dn { color: var(--read-text-soft); }

.bridges-list {
  list-style: none; margin: 0; padding: 0;
  display: flex; flex-direction: column; gap: 3px;
}
.bridge {
  background: var(--read-overlay-subtle); padding: 6px 10px; border-radius: 5px;
  display: flex; gap: 10px; align-items: center; flex-wrap: wrap;
  font-size: 0.82rem;
}
.bridge.clash-khắc { background: var(--read-vermilion-soft); border: 1px solid color-mix(in srgb, var(--read-vermilion) 36%, transparent); }
.bridge.clash-sinh { background: var(--read-note-bg); border: 1px solid color-mix(in srgb, var(--read-jade) 34%, transparent); }
.bridge.clash-đồng { background: var(--read-cite-bg); border: 1px solid var(--read-border); }

.b-pair { display: flex; gap: 4px; align-items: center; }
.b-vs { color: var(--read-text-faint); }
.b-clash {
  text-transform: uppercase; letter-spacing: 0.4px;
  font-size: 0.7rem; padding: 1px 6px; border-radius: 3px;
  background: var(--read-overlay-subtle); color: var(--read-text-dim);
}
.b-bridge { color: var(--read-jade-soft); font-size: 0.78rem; }
.b-bridge b { color: var(--read-jade-soft); }
.b-no-bridge { color: var(--read-vermilion-text); font-size: 0.78rem; font-style: italic; }

@media (max-width: 720px) {
  .member-row {
    grid-template-columns: 1fr;
    gap: 8px;
    padding: 10px;
    border: 1px solid var(--read-border);
    border-radius: 8px;
    background: var(--read-bg-soft);
  }
  .member-row select,
  .member-row input,
  .member-row :deep(.pp),
  .member-row :deep(.pp-sel),
  .fs-form > input[type="datetime-local"] {
    width: 100%;
    min-width: 0;
    min-height: 44px;
    box-sizing: border-box;
  }
  .member-row :deep(.pp) {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
  }
  .member-row :deep(.pp-sel) {
    flex: 1 1 100%;
  }
  .del-btn {
    width: 100%;
    min-height: 44px;
  }
  .fs-row {
    grid-template-columns: 1fr;
  }
}
</style>
