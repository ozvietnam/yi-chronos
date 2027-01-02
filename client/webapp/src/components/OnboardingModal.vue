<script setup>
/**
 * OnboardingModal — hiển thị 1 lần sau khi user đăng ký / hoặc login lần đầu chưa setup.
 *
 * Yêu cầu nhập: tên hiển thị, giới tính, ngày-giờ sinh, nơi sinh (tuỳ chọn).
 * Lưu vào user_persons (person_key='self'). Lần sau login không phải nhập lại.
 */
import { ref, computed } from "vue";
import {
  currentUser, currentPerson, needsProfileSetup, setupProfile, isAuthenticated,
} from "../stores/authStore.js";
import { fetchAvailablePersons } from "../stores/tuviPersonStore.js";
import { persons as hoSoKhach } from "../stores/profileStore.js";
import { loadMyPersons } from "../stores/userDataStore.js";
import { ghiBuoc } from "../lib/buoc.js";
import { MUI_CHUNG, muiDeLuu } from "../lib/dongHo.js";
import GioDongHo from "./GioDongHo.vue";
import ONgaySinh from "./ONgaySinh.vue";

const visible = computed(() => isAuthenticated.value && needsProfileSetup.value);

const form = ref({
  name: "",
  gender: "nam",
  sinh: "", // YYYY-MM-DDTHH:mm
  birth_place: "",
  timezone: "Asia/Ho_Chi_Minh",
});
const busy = ref(false);
const error = ref("");
const loiSinh = ref("");

// Khách vừa xem lá số rồi mới đăng ký: điền sẵn ngày sinh họ đã nhập, để họ xem lại rồi bấm lưu
// (không tự lưu: máy có thể dùng chung, hồ sơ trong máy chưa chắc là của người vừa đăng ký).
function prefillName() {
  const cu = hoSoKhach.value.find((p) => p.role === "self" && p.birth_datetime_local);
  if (cu && !form.value.sinh) {
    form.value.sinh = cu.birth_datetime_local.slice(0, 16);
    if (["nam", "nữ"].includes(cu.gender)) form.value.gender = cu.gender;
    if (cu.name && cu.name !== "Bạn") form.value.name = cu.name;
  }
  if (!form.value.name && currentUser.value?.display_name) {
    form.value.name = currentUser.value.display_name;
  }
}

async function submit() {
  error.value = "";
  if (loiSinh.value) {
    error.value = loiSinh.value;
    return;
  }
  if (!form.value.gender) {
    error.value = "Vui lòng chọn giới tính";
    return;
  }
  busy.value = true;
  try {
    const birth_datetime_local = `${form.value.sinh}:00`;
    const r = await setupProfile({
      name: form.value.name || currentUser.value?.display_name,
      gender: form.value.gender,
      birth_datetime_local,
      timezone: muiDeLuu(form.value.sinh, form.value.timezone),
      birth_place: form.value.birth_place || null,
    });
    // Refresh available persons so dropdown tử vi update ngay
    ghiBuoc("luu_ho_so");
    await Promise.all([fetchAvailablePersons(), loadMyPersons()]);
    // Notify user that auto-pipeline started in background
    if (r?.auto_pipeline_started) {
      // Stay open with success banner for ~3s so user reads the message
      autoPipelineMsg.value = "Đã lưu hồ sơ. Lá số của bạn đã sẵn sàng.";
      setTimeout(() => { autoPipelineMsg.value = ""; }, 3500);
    }
  } catch (e) {
    error.value = e.message || "Không lưu được hồ sơ";
  } finally {
    busy.value = false;
  }
}
const autoPipelineMsg = ref("");

function skip() {
  // Tạm thời ẩn modal — nhưng flag vẫn true ở backend; lần load /me sau vẫn show lại
  needsProfileSetup.value = false;
}

// Trigger prefill khi visible thay đổi
import { watch } from "vue";
watch(visible, (v) => { if (v) prefillName(); }, { immediate: true });
</script>

<template>
  <Teleport to="body">
    <div v-if="visible" class="ob-backdrop">
      <div class="ob-modal">
        <header>
          <h2>Chào mừng đến với YI-CHRONOS</h2>
          <p>
            Xem lại ngày giờ sinh rồi bấm lưu. Bạn chỉ nhập <b>một lần</b>, các mục đều dùng chung.
          </p>
        </header>

        <form @submit.prevent="submit" class="ob-form">
          <div class="ob-body">
            <label>
              <span>Tên hiển thị</span>
              <input v-model="form.name" type="text" placeholder="Vd: Nguyễn Văn A" />
            </label>

            <div class="ob-field">
              <span class="ob-nhan">Giới tính</span>
              <div class="ob-seg" role="group" aria-label="Giới tính">
                <button type="button" :class="{ active: form.gender === 'nam' }" :aria-pressed="form.gender === 'nam'" @click="form.gender = 'nam'">Nam</button>
                <button type="button" :class="{ active: form.gender === 'nữ' }" :aria-pressed="form.gender === 'nữ'" @click="form.gender = 'nữ'">Nữ</button>
              </div>
            </div>

            <div>
              <span class="ob-nhan">Ngày giờ sinh (chọn Dương lịch hoặc Âm lịch bên dưới)</span>
              <ONgaySinh v-model="form.sinh" @loi="(l) => (loiSinh = l)" />
              <GioDongHo v-if="form.timezone === MUI_CHUNG" :sinh="form.sinh" chi-nho />
            </div>

            <label>
              <span>Nơi sinh (tuỳ chọn)</span>
              <input v-model="form.birth_place" type="text" placeholder="Vd: TP. Hồ Chí Minh" />
            </label>

            <label>
              <span>Múi giờ</span>
              <select v-model="form.timezone">
                <option value="Asia/Ho_Chi_Minh">Việt Nam (GMT+7)</option>
                <option value="Asia/Bangkok">Bangkok (GMT+7)</option>
                <option value="Asia/Hong_Kong">Hong Kong (GMT+8)</option>
                <option value="Asia/Tokyo">Tokyo (GMT+9)</option>
                <option value="UTC">UTC</option>
              </select>
            </label>

            <p v-if="error" class="ob-error" role="alert">{{ error }}</p>
            <p v-if="autoPipelineMsg" class="ob-success">{{ autoPipelineMsg }}</p>

            <p class="ob-hint">
              Thông tin này chỉ mình bạn xem được.
              Muốn sửa thì vào mục <b>Hồ sơ</b>.
            </p>
          </div>

          <div class="ob-actions">
            <button type="button" class="ob-skip" @click="skip">Để sau</button>
            <button type="submit" class="ob-submit" :disabled="busy">
              {{ busy ? "Đang lưu..." : "Lưu và bắt đầu" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.ob-backdrop {
  position: fixed; inset: 0;
  background: rgba(0, 0, 0, 0.76);
  z-index: 3000;
  display: flex; justify-content: center; align-items: center;
  padding: 16px;
}
.ob-modal {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 1.25rem 1.45rem;
  max-width: 520px; width: 100%;
  color: var(--read-text);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5);
  max-height: calc(100vh - 32px);
  max-height: calc(100dvh - 32px);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-sizing: border-box;
}
.ob-modal header {
  flex-shrink: 0;
}
.ob-modal header h2 {
  margin: 0 0 0.4rem;
  font-family: var(--font-display);
  color: var(--read-heading);
  font-size: 1.3rem;
}
.ob-modal header p {
  margin: 0 0 0.85rem; font-size: 0.9rem; color: var(--read-text-dim); line-height: 1.5;
}
.ob-form {
  display: flex;
  flex-direction: column;
  flex: 1 1 auto;
  min-height: 0;
  overflow: hidden;
}
.ob-body {
  flex: 1 1 auto;
  min-height: 0;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
  padding: 0 2px 0.6rem 0;
}
.ob-form label {
  display: flex; flex-direction: column; gap: 0.25rem;
  font-size: 0.875rem; color: var(--read-text-dim);
}
.ob-form label > span {
  font-weight: 600; color: var(--read-heading); font-size: 0.875rem;
  text-transform: none; letter-spacing: 0;
}
.ob-nhan {
  display: block;
  margin-bottom: 0.3rem;
  font-weight: 600;
  color: var(--read-heading);
  font-size: 0.875rem;
}
.ob-seg {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.5rem;
}
.ob-seg button {
  min-height: 42px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  color: var(--read-text);
  font-size: 0.9375rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart), color 140ms var(--ease-out-quart);
}
.ob-seg button.active {
  background: var(--read-cite-bg);
  border-color: var(--read-rule);
  color: var(--read-heading);
}
.ob-form input, .ob-form select {
  min-height: 42px;
  background: var(--read-bg-soft); border: 1px solid var(--read-border);
  border-radius: 6px; padding: 0.5rem 0.65rem;
  color: var(--read-text); font-size: 0.9375rem;
}
.ob-form input:focus, .ob-form select:focus {
  outline: none; border-color: var(--read-rule);
}
.ob-row {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.7rem;
}

.ob-error {
  color: var(--read-red); background: var(--read-cite-bg);
  border: 1px solid var(--read-red);
  padding: 0.45rem 0.65rem; border-radius: 6px;
  margin: 0; font-size: 0.875rem;
}
.ob-success {
  color: var(--read-note-accent); background: var(--read-note-bg);
  border: 1px solid var(--read-note-accent);
  padding: 0.45rem 0.65rem; border-radius: 6px;
  margin: 0; font-size: 0.875rem;
}
.ob-actions {
  flex-shrink: 0;
  display: flex;
  gap: 0.6rem;
  justify-content: flex-end;
  margin-top: 0;
  padding-top: 0.75rem;
  border-top: 1px solid var(--read-border);
  background: var(--read-surface);
}
.ob-skip {
  min-height: 44px;
  background: transparent; border: 1px solid var(--read-border); color: var(--read-text-dim);
  padding: 0.5rem 0.95rem; border-radius: 6px; cursor: pointer; font-size: 0.9rem;
}
.ob-skip:hover { color: var(--read-heading); border-color: var(--read-rule); }
.ob-submit {
  min-height: 44px;
  background: var(--read-btn-grad); border: 1px solid var(--read-rule);
  color: var(--read-btn-fg); padding: 0.5rem 1.2rem; border-radius: 6px;
  cursor: pointer; font-size: 0.9375rem; font-weight: 700;
  box-shadow: var(--read-btn-shadow);
}
.ob-submit:hover:not(:disabled) { opacity: 0.92; }
.ob-submit:disabled { opacity: 0.6; cursor: not-allowed; }

.ob-hint {
  margin: 0.25rem 0 0; padding-top: 0.65rem; border-top: 1px solid var(--read-border);
  font-size: 0.84rem; color: var(--read-text-dim); line-height: 1.45;
}

@media (max-width: 600px) {
  .ob-row { grid-template-columns: 1fr; }
  .ob-modal { padding: 1rem 1.05rem; }
}
</style>
