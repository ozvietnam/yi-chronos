<script setup>
/**
 * UserPersonsPanel — CRUD UI for user_persons (DB-backed via /api/auth/my/persons).
 *
 * Hiển thị khi anh login. Mỗi user có namespace riêng (gia đình, đồng nghiệp, bạn bè).
 * Phân biệt với localStorage profiles (legacy, single-user) — đây là multi-user data
 * lưu vĩnh viễn trên server.
 */
import { ref, computed, onMounted } from "vue";
import {
  apiPersons,
  apiActivePersonKey,
  loadMyPersons,
  addMyPerson,
  updateMyPerson,
  deleteMyPerson,
  setActivePerson,
  isSyncing,
  syncError,
} from "../stores/userDataStore.js";
import { isAuthenticated, currentUser } from "../stores/authStore.js";
import { MUI_CHUNG, NUOC_SINH, muiDeLuu, nuocCua } from "../lib/dongHo.js";
import GioDongHo from "./GioDongHo.vue";

const RELATIONSHIPS = [
  { value: "self", label: "Bản thân", emoji: "👤" },
  { value: "spouse", label: "Vợ / Chồng", emoji: "💍" },
  { value: "child", label: "Con", emoji: "🧒" },
  { value: "parent", label: "Cha / Mẹ", emoji: "👴" },
  { value: "sibling", label: "Anh / Chị / Em", emoji: "👫" },
  { value: "colleague", label: "Đồng nghiệp", emoji: "💼" },
  { value: "friend", label: "Bạn", emoji: "🤝" },
  { value: "partner", label: "Người yêu", emoji: "💕" },
  { value: "other", label: "Khác", emoji: "👥" },
];

const newDraft = ref({
  person_key: "",
  name: "",
  relationship: "other",
  gender: "nam",
  birth_year: null,
  birth_datetime_local: "",
  timezone: "Asia/Ho_Chi_Minh",
  birth_place: "",
  notes: "",
});

const editingId = ref(null);
const editDraft = ref({});
const confirmDeleteId = ref(null);
const status = ref({ kind: "", message: "" });

function relationLabel(rel) {
  const r = RELATIONSHIPS.find((x) => x.value === rel);
  return r ? r.label : rel;
}

function generatePersonKey(name, relationship) {
  const base = (name || relationship || "person")
    .toLowerCase()
    .replace(/[^a-z0-9_]/g, "_")
    .replace(/_+/g, "_")
    .substring(0, 20);
  // Append random suffix to avoid collisions
  return `${base}_${Math.random().toString(36).substring(2, 6)}`;
}

async function submitNew() {
  status.value = { kind: "", message: "" };
  if (!newDraft.value.name) {
    status.value = { kind: "error", message: "Cần điền tên" };
    return;
  }
  if (!newDraft.value.person_key) {
    newDraft.value.person_key = generatePersonKey(
      newDraft.value.name, newDraft.value.relationship,
    );
  }
  try {
    await addMyPerson({
      ...newDraft.value,
      timezone: muiDeLuu(newDraft.value.birth_datetime_local, newDraft.value.timezone),
      birth_year: newDraft.value.birth_year || null,
      birth_datetime_local: newDraft.value.birth_datetime_local || null,
    });
    status.value = { kind: "success", message: `✓ Đã thêm ${newDraft.value.name}` };
    newDraft.value = {
      person_key: "", name: "", relationship: "other",
      gender: "nam", birth_year: null, birth_datetime_local: "",
      timezone: "Asia/Ho_Chi_Minh", birth_place: "", notes: "",
    };
  } catch (e) {
    status.value = { kind: "error", message: e.message };
  }
}

function startEdit(p) {
  editingId.value = p.id;
  editDraft.value = { ...p };
}

function cancelEdit() {
  editingId.value = null;
  editDraft.value = {};
}

async function saveEdit() {
  if (!editingId.value) return;
  try {
    const patch = {};
    for (const k of ["name", "relationship", "gender", "birth_year",
                     "birth_datetime_local", "timezone", "birth_place", "notes"]) {
      if (editDraft.value[k] !== undefined) patch[k] = editDraft.value[k];
    }
    patch.timezone = muiDeLuu(patch.birth_datetime_local, patch.timezone);
    await updateMyPerson(editingId.value, patch);
    status.value = { kind: "success", message: "✓ Đã cập nhật" };
    editingId.value = null;
    editDraft.value = {};
  } catch (e) {
    status.value = { kind: "error", message: e.message };
  }
}

async function confirmDelete(p) {
  if (confirmDeleteId.value !== p.id) {
    confirmDeleteId.value = p.id;
    return;
  }
  confirmDeleteId.value = null;
  try {
    await deleteMyPerson(p.id);
    status.value = { kind: "success", message: `Đã xoá hồ sơ ${p.name}.` };
  } catch (e) {
    status.value = { kind: "error", message: e.message };
  }
}

async function setActive(p) {
  setActivePerson(p.person_key);
  status.value = { kind: "success", message: `Đang xem hồ sơ của ${p.name}.` };
}

onMounted(() => {
  if (isAuthenticated.value) {
    loadMyPersons();
  }
});
</script>

<template>
  <div class="upp-wrap">
    <header class="upp-head">
      <div>
        <h2>Hồ sơ đã lưu</h2>
        <p>
          <template v-if="isAuthenticated">
            Tài khoản: <b>{{ currentUser?.display_name }}</b> ({{ currentUser?.email }})
            · Đồng bộ tự động giữa các thiết bị.
          </template>
          <template v-else>
            <b>Chưa đăng nhập</b> — bấm "Đăng nhập" ở góc phải trên cùng để xem hồ sơ đã lưu.
          </template>
        </p>
      </div>
      <button v-if="isAuthenticated" class="upp-refresh"
              @click="loadMyPersons" :disabled="isSyncing"
              :title="isSyncing ? 'Đang đồng bộ...' : 'Tải lại từ máy chủ'">
        {{ isSyncing ? "Đang tải…" : "Tải lại" }}
      </button>
    </header>

    <div v-if="status.message" :class="['upp-status', `upp-status-${status.kind}`]">
      {{ status.message }}
    </div>
    <div v-if="syncError" class="upp-status upp-status-error" role="alert">
      Lỗi đồng bộ: {{ syncError }}
    </div>

    <div v-if="!isAuthenticated" class="upp-guest">
      <p>Khi bạn đăng nhập, mục này sẽ hiện hồ sơ người thân đã lưu.</p>
    </div>

    <template v-else>
      <!-- Persons list -->
      <section class="upp-persons">
        <h3>{{ apiPersons.length }} hồ sơ</h3>
        <p v-if="!apiPersons.length" class="upp-empty">
          Chưa có hồ sơ nào — thêm bằng mẫu bên dưới.
        </p>
        <div v-for="p in apiPersons" :key="p.id" class="upp-card"
             :class="{ active: apiActivePersonKey === p.person_key }">
          <template v-if="editingId !== p.id">
            <div class="upp-card-head">
              <div class="upp-name">
                <span class="upp-rel">{{ relationLabel(p.relationship) }}</span>
                <strong>{{ p.name }}</strong>
                <span v-if="apiActivePersonKey === p.person_key" class="upp-active-tag">Đang xem</span>
              </div>
              <div class="upp-actions">
                <button @click="setActive(p)" :disabled="apiActivePersonKey === p.person_key"
                        :title="apiActivePersonKey === p.person_key ? 'Đang xem hồ sơ này' : 'Chọn để xem lá số'">
                  {{ apiActivePersonKey === p.person_key ? "Đang dùng" : "Chọn" }}
                </button>
                <button @click="startEdit(p)" title="Sửa">Sửa</button>
                <button @click="confirmDelete(p)" class="upp-danger" title="Xoá">
                  {{ confirmDeleteId === p.id ? "Xác nhận xoá" : "Xoá" }}
                </button>
                <button v-if="confirmDeleteId === p.id" @click="confirmDeleteId = null">Huỷ</button>
              </div>
            </div>
            <div class="upp-card-body">
              <span><b>Sinh thần:</b> {{ p.birth_datetime_local || `năm ${p.birth_year}` || "—" }}</span>
              <span><b>Giới tính:</b> {{ p.gender || "—" }}</span>
              <span v-if="p.birth_place"><b>Nơi sinh:</b> {{ p.birth_place }}</span>
              <p v-if="p.notes" class="upp-notes">{{ p.notes }}</p>
            </div>
          </template>
          <template v-else>
            <div class="upp-edit-grid">
              <label>Tên
                <input v-model="editDraft.name" type="text" />
              </label>
              <label>Quan hệ
                <select v-model="editDraft.relationship">
                  <option v-for="r in RELATIONSHIPS" :key="r.value" :value="r.value">
                    {{ r.label }}
                  </option>
                </select>
              </label>
              <label>Giới tính
                <select v-model="editDraft.gender">
                  <option value="nam">Nam</option>
                  <option value="nữ">Nữ</option>
                </select>
              </label>
              <label>Năm sinh
                <input v-model.number="editDraft.birth_year" type="number" min="1900" max="2100" />
              </label>
              <label class="upp-full">Sinh thần đầy đủ (giờ)
                <input v-model="editDraft.birth_datetime_local" type="datetime-local" />
              </label>
              <GioDongHo v-if="nuocCua(editDraft.timezone) === MUI_CHUNG" class="upp-full" :sinh="editDraft.birth_datetime_local || ''" chi-nho />
              <label>Sinh ở nước nào
                <select :value="nuocCua(editDraft.timezone)" @change="(e) => (editDraft.timezone = e.target.value)">
                  <option v-for="[m, t] in NUOC_SINH" :key="m" :value="m">{{ t }}</option>
                  <option v-if="!NUOC_SINH.some(([m]) => m === nuocCua(editDraft.timezone))" :value="editDraft.timezone">{{ editDraft.timezone }}</option>
                </select>
              </label>
              <label>Nơi sinh
                <input v-model="editDraft.birth_place" type="text" />
              </label>
              <label class="upp-full">Ghi chú
                <textarea v-model="editDraft.notes" rows="2"></textarea>
              </label>
              <div class="upp-edit-actions upp-full">
                <button @click="cancelEdit" class="upp-secondary">Huỷ</button>
                <button @click="saveEdit" class="upp-primary">💾 Lưu</button>
              </div>
            </div>
          </template>
        </div>
      </section>

      <!-- New person form -->
      <section class="upp-new">
        <h3>+ Thêm hồ sơ mới</h3>
        <div class="upp-edit-grid">
          <label class="upp-full">Tên đầy đủ <span class="req">*</span>
            <input v-model="newDraft.name" type="text" placeholder="vd: Nguyễn Văn A" />
          </label>
          <label>Quan hệ với bạn
            <select v-model="newDraft.relationship">
              <option v-for="r in RELATIONSHIPS" :key="r.value" :value="r.value">
                {{ r.label }}
              </option>
            </select>
          </label>
          <label>Giới tính
            <select v-model="newDraft.gender">
              <option value="nam">Nam</option>
              <option value="nữ">Nữ</option>
            </select>
          </label>
          <label>Năm sinh
            <input v-model.number="newDraft.birth_year" type="number" min="1900" max="2100" placeholder="1992" />
          </label>
          <label class="upp-full">Ngày giờ sinh đầy đủ
            <input v-model="newDraft.birth_datetime_local" type="datetime-local" />
          </label>
          <GioDongHo class="upp-full" :sinh="newDraft.birth_datetime_local" chi-nho />
          <label>Nơi sinh
            <input v-model="newDraft.birth_place" type="text" placeholder="vd: TP.HCM" />
          </label>
          <label class="upp-full">Ghi chú
            <textarea v-model="newDraft.notes" rows="2" placeholder="Đặc điểm, lưu ý..."></textarea>
          </label>
          <button @click="submitNew" class="upp-primary upp-full">+ Thêm hồ sơ</button>
        </div>
      </section>
    </template>
  </div>
</template>

<style scoped>
.upp-wrap { padding: 1rem 1.2rem; max-width: 920px; margin: 0 auto; }
.upp-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  border-bottom: 1px solid var(--read-border); padding-bottom: 0.7rem; margin-bottom: 1rem;
}
.upp-head h2 { margin: 0 0 0.2rem 0; color: var(--read-han); font-size: 1.3rem; }
.upp-head p { margin: 0; font-size: 0.82rem; color: var(--read-text-dim); line-height: 1.5; max-width: 600px; }
.upp-head b { color: var(--read-text-soft); }
.upp-refresh {
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.4rem 0.8rem; border-radius: 4px; cursor: pointer; font-size: 0.85rem;
}
.upp-refresh:hover:not(:disabled) { background: var(--read-surface-elevated); }
.upp-refresh:disabled { opacity: 0.5; cursor: not-allowed; }

.upp-status {
  padding: 0.45rem 0.7rem; border-radius: 4px; margin-bottom: 0.8rem; font-size: 0.85rem;
}
.upp-status-success { background: var(--read-note-bg); border: 1px solid var(--read-jade); color: var(--read-green); }
.upp-status-error { background: var(--read-vermilion-soft); border: 1px solid var(--read-vermilion); color: var(--read-red); }

.upp-guest {
  padding: 1.5rem; background: var(--read-surface); border-radius: 6px; text-align: center; color: var(--read-text-dim);
}

.upp-persons, .upp-new {
  margin-bottom: 1.5rem;
}
.upp-persons h3, .upp-new h3 {
  margin: 0 0 0.6rem 0; color: var(--read-text-soft); font-size: 1.05rem; font-weight: 600;
  border-left: 3px solid var(--read-han); padding-left: 0.5rem;
}
.upp-empty { color: var(--read-text-faint); font-style: italic; padding: 0.5rem 0; }

.upp-card {
  background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 6px;
  padding: 0.7rem 0.9rem; margin-bottom: 0.6rem; transition: background-color 0.15s var(--ease-out-quart), border-color 0.15s var(--ease-out-quart), color 0.15s var(--ease-out-quart), opacity 0.15s var(--ease-out-quart), transform 0.15s var(--ease-out-quart);
}
.upp-card.active { border-color: var(--read-han); box-shadow: 0 0 0 2px rgba(253, 230, 138, 0.15); }
.upp-card-head {
  display: flex; justify-content: space-between; align-items: center;
  margin-bottom: 0.4rem;
}
.upp-name { display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; }
.upp-rel { font-size: 0.78rem; color: var(--read-text-dim); }
.upp-name strong { color: var(--read-heading); font-size: 1rem; }
.upp-active-tag {
  background: var(--read-btn-bg); color: var(--read-btn-fg);
  padding: 2px 8px; border-radius: 4px; font-size: 0.72rem; font-weight: 700;
}
.upp-actions { display: flex; gap: 0.35rem; flex-wrap: wrap; }
.upp-actions button {
  background: transparent; border: 1px solid var(--read-border); color: var(--read-text-soft);
  min-height: 30px; padding: 2px 9px; border-radius: 4px; cursor: pointer; font-size: 0.78rem;
}
.upp-actions button:hover:not(:disabled) { background: var(--read-surface-elevated); color: var(--read-heading); }
.upp-actions button:disabled { opacity: 0.55; cursor: not-allowed; }
.upp-actions .upp-danger { color: var(--read-red); }
.upp-actions .upp-danger:hover { background: var(--read-vermilion-soft); border-color: var(--read-vermilion); }

.upp-card-body {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 0.3rem 0.9rem; font-size: 0.82rem; color: var(--read-text-soft);
}
.upp-card-body b { color: var(--read-text-dim); font-weight: 500; }
.upp-card-body code { background: var(--read-bg-soft); padding: 1px 4px; border-radius: 2px; font-size: 0.75rem; }
.upp-notes {
  grid-column: 1 / -1;
  margin: 0.3rem 0 0 0; padding: 0.4rem 0.6rem;
  background: var(--read-overlay-hover); border-left: 2px solid var(--read-border);
  border-radius: 0 3px 3px 0; font-size: 0.78rem; color: var(--read-text-dim);
}

.upp-edit-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.6rem;
}
.upp-edit-grid label {
  display: flex; flex-direction: column; gap: 0.2rem;
  font-size: 0.78rem; color: var(--read-text-dim);
}
.upp-edit-grid input, .upp-edit-grid select, .upp-edit-grid textarea {
  background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-text);
  padding: 0.4rem 0.55rem; border-radius: 4px; font-size: 0.88rem; font-family: inherit;
}
.upp-edit-grid input:focus, .upp-edit-grid select:focus, .upp-edit-grid textarea:focus {
  outline: none; border-color: var(--read-han);
}
.upp-edit-grid textarea { resize: vertical; }
.upp-full { grid-column: 1 / -1; }
.req { color: var(--read-red); }
.upp-edit-actions {
  display: flex; justify-content: flex-end; gap: 0.5rem; margin-top: 0.4rem;
}
.upp-primary, .upp-secondary {
  padding: 0.5rem 1.1rem; border: none; border-radius: 4px; cursor: pointer;
  font-size: 0.88rem; font-weight: 600;
}
.upp-primary {
  background: var(--read-btn-grad); color: var(--read-btn-fg);
  border: 1px solid var(--read-rule);
  box-shadow: var(--read-btn-shadow);
}
.upp-primary:hover { opacity: 0.92; }
.upp-secondary { background: var(--read-surface-elevated); color: var(--read-text-soft); }
.upp-secondary:hover { background: var(--read-surface-elevated); }
</style>
