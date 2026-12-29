<script setup>
import { ref, onMounted } from "vue";
import {
  listProviders,
  setProviderKey,
  setProviderNotes,
  testProvider,
  resetProviderHealth,
  getResendStatus,
  setResendKey,
  testResendEmail,
  PLAN_TYPE_LABEL,
  PROVIDER_DISPLAY
} from "../composables/useSettings.js";
import { currentUser, currentPerson, isOwner, isAuthenticated, changePassword, logout } from "../stores/authStore.js";

// ── Personal section ────────────────────────────────────────────────────────
const pwForm = ref({ current: "", next: "", confirm: "" });
const pwBusy = ref(false);
const pwError = ref("");
const pwSuccess = ref("");

async function handleChangePassword() {
  pwError.value = ""; pwSuccess.value = "";
  if (!pwForm.value.next || pwForm.value.next.length < 6) {
    pwError.value = "Mật khẩu mới tối thiểu 6 ký tự"; return;
  }
  if (pwForm.value.next !== pwForm.value.confirm) {
    pwError.value = "Mật khẩu xác nhận không khớp"; return;
  }
  pwBusy.value = true;
  try {
    await changePassword(pwForm.value.current, pwForm.value.next);
    pwSuccess.value = "✓ Đổi mật khẩu thành công";
    pwForm.value = { current: "", next: "", confirm: "" };
    setTimeout(() => { pwSuccess.value = ""; }, 4000);
  } catch (e) {
    pwError.value = e?.message || "Đổi mật khẩu thất bại";
  } finally {
    pwBusy.value = false;
  }
}

async function handleLogoutClick() {
  await logout();
}

const providers = ref([]);
const loading = ref(false);
const error = ref("");
const message = ref("");

// Per-provider local edit state
const keyInput = ref({});       // {name: string}
const notesInput = ref({});     // {name: string}
const planTypeInput = ref({});  // {name: string}
const testResult = ref({});     // {name: {status, latency, response_preview, error}}
const testing = ref({});        // {name: boolean}
const saving = ref({});

const planTypeOptions = Object.entries(PLAN_TYPE_LABEL).map(([k, v]) => ({
  value: k, ...v
}));

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const r = await listProviders();
    providers.value = r.providers || [];
    // Initialize local form state from server data
    for (const p of providers.value) {
      if (notesInput.value[p.name] === undefined) {
        notesInput.value[p.name] = p.notes || "";
      }
      if (planTypeInput.value[p.name] === undefined) {
        planTypeInput.value[p.name] = p.plan_type || "";
      }
    }
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    loading.value = false;
  }
}

async function saveKey(p) {
  const key = (keyInput.value[p.name] || "").trim();
  if (!key) return;
  saving.value[p.name] = true;
  try {
    await setProviderKey(p.name, key);
    keyInput.value[p.name] = "";
    message.value = `✓ Đã lưu key cho ${p.display_name}`;
    await load();
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    saving.value[p.name] = false;
    setTimeout(() => { message.value = ""; }, 4000);
  }
}

async function saveNotes(p) {
  saving.value[p.name] = true;
  try {
    await setProviderNotes(p.name, {
      planType: planTypeInput.value[p.name] || null,
      notes: notesInput.value[p.name] || ""
    });
    message.value = `✓ Đã lưu note cho ${p.display_name}`;
    await load();
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    saving.value[p.name] = false;
    setTimeout(() => { message.value = ""; }, 4000);
  }
}

async function runTest(p) {
  testing.value[p.name] = true;
  testResult.value[p.name] = null;
  try {
    const r = await testProvider(p.name);
    testResult.value[p.name] = r;
  } catch (e) {
    testResult.value[p.name] = { status: "error", error: String(e.message || e) };
  } finally {
    testing.value[p.name] = false;
  }
}

async function resetHealthClick() {
  await resetProviderHealth();
  message.value = "✓ Đã reset trạng thái unhealthy của tất cả providers";
  await load();
  setTimeout(() => { message.value = ""; }, 4000);
}

// ── Resend (email gửi link "quên mật khẩu") ─────────────────────────────────
const resendConfigured = ref(false);
const resendKeyInput = ref("");
const resendSaving = ref(false);
const resendTesting = ref(false);
const resendTestResult = ref(null);

async function loadResendStatus() {
  try {
    const r = await getResendStatus();
    resendConfigured.value = !!r.configured;
  } catch (e) { /* owner-only endpoint — guest 403 im lặng bỏ qua */ }
}

async function saveResendKey() {
  const key = resendKeyInput.value.trim();
  if (!key) return;
  resendSaving.value = true;
  try {
    await setResendKey(key);
    resendKeyInput.value = "";
    message.value = "✓ Đã lưu Resend API key";
    await loadResendStatus();
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    resendSaving.value = false;
    setTimeout(() => { message.value = ""; }, 4000);
  }
}

async function runResendTest() {
  resendTesting.value = true;
  resendTestResult.value = null;
  try {
    resendTestResult.value = await testResendEmail();
  } catch (e) {
    resendTestResult.value = { status: "error", detail: String(e.message || e) };
  } finally {
    resendTesting.value = false;
  }
}

onMounted(() => { load(); if (isOwner.value) loadResendStatus(); });
</script>

<template>
  <div class="settings-panel">
    <header class="page-head">
      <h2>⚙️ Cài đặt</h2>
      <button class="btn-ghost" @click="load" :disabled="loading">
        {{ loading ? "Đang tải…" : "↻ Làm mới" }}
      </button>
    </header>

    <p v-if="message" class="msg ok">{{ message }}</p>
    <p v-if="error" class="msg error">{{ error }}</p>

    <!-- ───────── Personal section — ai cũng thấy ───────── -->
    <section v-if="isAuthenticated" class="section">
      <header><h3>👤 Tài khoản của bạn</h3></header>
      <div class="account-grid">
        <div><span class="label">Email</span><span>{{ currentUser?.email }}</span></div>
        <div><span class="label">Tên hiển thị</span><span>{{ currentUser?.display_name }}</span></div>
        <div><span class="label">Vai trò</span><span>{{ currentUser?.role === 'owner' ? 'Chủ hệ thống' : 'Người dùng' }}</span></div>
        <div v-if="currentPerson">
          <span class="label">Hồ sơ mặc định</span>
          <span>{{ currentPerson.name }} · {{ currentPerson.birth_datetime_local?.slice(0,10) }}</span>
        </div>
      </div>

      <h4 class="sub-h">🔒 Đổi mật khẩu</h4>
      <form class="pw-form" @submit.prevent="handleChangePassword">
        <label>Mật khẩu hiện tại
          <input v-model="pwForm.current" type="password" required />
        </label>
        <label>Mật khẩu mới (≥ 6 ký tự)
          <input v-model="pwForm.next" type="password" required minlength="6" />
        </label>
        <label>Xác nhận mật khẩu mới
          <input v-model="pwForm.confirm" type="password" required minlength="6" />
        </label>
        <p v-if="pwError" class="msg error">{{ pwError }}</p>
        <p v-if="pwSuccess" class="msg ok">{{ pwSuccess }}</p>
        <div class="pw-actions">
          <button type="submit" class="btn-primary" :disabled="pwBusy">
            {{ pwBusy ? "⏳ Đang đổi..." : "Đổi mật khẩu" }}
          </button>
          <button type="button" class="btn-ghost-sm" @click="handleLogoutClick">Đăng xuất</button>
        </div>
      </form>

      <p class="hint">
        Quản lý người thân và hồ sơ xem lá số: mở mục <b>Hồ sơ</b> ở thanh điều hướng trên cùng.
      </p>
    </section>

    <p v-else class="msg">
      Bạn chưa đăng nhập. Bấm nút <b>Đăng nhập</b> ở góc trên-phải để vào hệ thống hoặc đăng ký tài khoản mới.
    </p>

    <!-- ───────── Owner-only section — AI providers ───────── -->
    <section v-if="isOwner" class="section">
      <header>
        <h3>🔑 AI Providers (API Keys + Ghi chú)</h3>
        <button class="btn-ghost-sm" @click="resetHealthClick">
          Reset unhealthy marks
        </button>
      </header>
      <p class="hint">
        Quản lý các nhà cung cấp LLM. Ollama (local) tự kết nối — chỉ cần cài
        <code>ollama serve</code> ở port 11434. Các provider cloud cần API key.
      </p>

      <div class="providers-list">
        <article
          v-for="p in providers"
          :key="p.name"
          class="provider-card"
          :class="{ configured: p.is_configured, unhealthy: p.is_unhealthy }"
        >
          <header class="pc-head">
            <div class="pc-title">
              <strong>{{ PROVIDER_DISPLAY[p.name]?.name || p.display_name }}</strong>
              <code class="pc-key">{{ p.name }}</code>
            </div>
            <div class="pc-status">
              <span v-if="p.is_configured" class="badge ok">✓ Configured</span>
              <span v-else class="badge off">✗ Chưa configure</span>
              <span v-if="p.is_unhealthy" class="badge warn">
                ⚠️ Unhealthy: {{ p.unhealthy_reason || "" }}
              </span>
            </div>
          </header>

          <div class="pc-meta">
            <div>
              <span class="ml">Default model:</span>
              <code>{{ p.default_model }}</code>
            </div>
            <details class="models-list" v-if="p.available_models?.length">
              <summary>{{ p.available_models.length }} models có sẵn</summary>
              <ul>
                <li v-for="m in p.available_models" :key="m"><code>{{ m }}</code></li>
              </ul>
            </details>
          </div>

          <!-- API Key input (skip for Ollama / mock) -->
          <div v-if="p.name !== 'ollama' && p.name !== 'mock'" class="pc-row">
            <label>
              <span>API Key {{ p.is_configured ? "(đã có — nhập để thay)" : "" }}:</span>
              <div class="key-row">
                <input
                  v-model="keyInput[p.name]"
                  type="password"
                  :placeholder="p.is_configured ? '••••••••••••••••' : 'sk-... hoặc API key của anh'"
                  autocomplete="off"
                />
                <button class="btn-primary" :disabled="!keyInput[p.name]?.trim() || saving[p.name]"
                        @click="saveKey(p)">
                  Lưu key
                </button>
              </div>
              <small v-if="PROVIDER_DISPLAY[p.name]?.website">
                Lấy key tại:
                <a :href="PROVIDER_DISPLAY[p.name].website" target="_blank">
                  {{ PROVIDER_DISPLAY[p.name].website }}
                </a>
              </small>
            </label>
          </div>

          <!-- Plan type -->
          <div class="pc-row">
            <label>
              <span>Loại plan:</span>
              <select v-model="planTypeInput[p.name]" @change="saveNotes(p)">
                <option value="">(chưa chọn)</option>
                <option v-for="opt in planTypeOptions" :key="opt.value" :value="opt.value">
                  {{ opt.label }}
                </option>
              </select>
              <small v-if="planTypeInput[p.name]" class="plan-desc">
                {{ PLAN_TYPE_LABEL[planTypeInput[p.name]]?.desc }}
              </small>
            </label>
          </div>

          <!-- Free-form notes -->
          <div class="pc-row">
            <label>
              <span>Ghi chú (anh ghi gì cũng được — quota, billing, mục đích...):</span>
              <textarea
                v-model="notesInput[p.name]"
                rows="2"
                placeholder="VD: $20/tháng coding plan · dùng cho conflict review · còn 90% quota"
                @blur="saveNotes(p)"
              ></textarea>
            </label>
          </div>

          <!-- Test button -->
          <div class="pc-row test-row">
            <button class="btn-test" :disabled="testing[p.name] || !p.is_configured" @click="runTest(p)">
              {{ testing[p.name] ? "Đang test..." : "🧪 Test kết nối" }}
            </button>
            <div v-if="testResult[p.name]" class="test-result"
                 :class="`tr-${testResult[p.name].status}`">
              <span v-if="testResult[p.name].status === 'ok'">
                ✓ OK · {{ testResult[p.name].latency_seconds }}s ·
                model <code>{{ testResult[p.name].model }}</code><br/>
                <em>"{{ testResult[p.name].response_preview }}"</em>
              </span>
              <span v-else-if="testResult[p.name].status === 'not_configured'">
                ⚠️ Provider chưa configured (thiếu key hoặc server tắt)
              </span>
              <span v-else>
                ✗ {{ testResult[p.name].error }}
              </span>
            </div>
          </div>
        </article>
      </div>
    </section>

    <!-- ───────── Owner-only section — Resend (email "quên mật khẩu") ───────── -->
    <section v-if="isOwner" class="section">
      <header><h3>📧 Email (Resend) — gửi link đặt lại mật khẩu</h3></header>
      <p class="hint">
        Dùng để gửi email "Quên mật khẩu" cho user. Đăng ký tài khoản miễn phí tại
        <a href="https://resend.com" target="_blank">resend.com</a>
        (100 email/ngày · 3000/tháng free), lấy API key rồi dán vào đây.
      </p>

      <article class="provider-card" :class="{ configured: resendConfigured }">
        <header class="pc-head">
          <div class="pc-title"><strong>Resend</strong></div>
          <div class="pc-status">
            <span v-if="resendConfigured" class="badge ok">✓ Configured</span>
            <span v-else class="badge off">✗ Chưa configure</span>
          </div>
        </header>

        <div class="pc-row">
          <label>
            <span>API Key {{ resendConfigured ? "(đã có — nhập để thay)" : "" }}:</span>
            <div class="key-row">
              <input
                v-model="resendKeyInput"
                type="password"
                placeholder="re_..."
                autocomplete="off"
              />
              <button class="btn-primary" :disabled="!resendKeyInput.trim() || resendSaving"
                      @click="saveResendKey">
                Lưu key
              </button>
            </div>
            <small>Lấy key tại: <a href="https://resend.com/api-keys" target="_blank">resend.com/api-keys</a></small>
          </label>
        </div>

        <div class="pc-row test-row">
          <button class="btn-test" :disabled="resendTesting || !resendConfigured" @click="runResendTest">
            {{ resendTesting ? "Đang gửi..." : "🧪 Gửi email test tới tôi" }}
          </button>
          <div v-if="resendTestResult" class="test-result"
               :class="resendTestResult.status === 'ok' ? 'tr-ok' : 'tr-error'">
            <span v-if="resendTestResult.status === 'ok'">
              ✓ Đã gửi — kiểm tra hộp thư {{ currentUser?.email }}
            </span>
            <span v-else>✗ {{ resendTestResult.detail || 'Gửi thất bại' }}</span>
          </div>
        </div>
      </article>
    </section>
  </div>
</template>

<style scoped>
.settings-panel {
  padding: 1rem;
  color: var(--read-text);
  max-width: 980px;
  margin: 0 auto;
}
.page-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}
.page-head h2 { margin: 0; color: var(--read-jade-soft); }
.btn-ghost {
  padding: 0.4rem 0.85rem;
  background: var(--read-cite-bg);
  color: var(--read-jade-soft);
  border: 1px solid var(--read-border-strong);
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}
.btn-ghost-sm {
  padding: 0.25rem 0.6rem;
  background: var(--read-overlay-hover);
  color: var(--read-text-dim);
  border: none;
  border-radius: 3px;
  cursor: pointer;
  font-size: 0.75rem;
}
.btn-primary {
  padding: 0.4rem 0.85rem;
  background: var(--read-han);
  color: var(--read-btn-fg);
  font-weight: 600;
  border: none;
  border-radius: 4px;
  cursor: pointer;
}
.btn-primary:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-test {
  padding: 0.35rem 0.8rem;
  background: rgba(34, 197, 94, 0.15);
  color: var(--read-green);
  border: 1px solid rgba(34, 197, 94, 0.3);
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}
.btn-test:disabled { opacity: 0.4; cursor: not-allowed; }

.msg {
  margin: 0 0 1rem;
  padding: 0.5rem 0.75rem;
  border-radius: 4px;
  font-size: 0.9rem;
}
.msg.ok { background: rgba(34, 197, 94, 0.15); color: var(--read-green); }
.msg.error { background: rgba(239, 68, 68, 0.1); color: var(--read-red); }

.section { margin-bottom: 2rem; }
.section header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
.section header h3 { margin: 0; color: var(--read-text-soft); }

.account-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.5rem 1.5rem;
  margin: 0.5rem 0 1rem;
}
.account-grid > div {
  padding: 0.35rem 0; border-bottom: 1px solid var(--read-border-strong);
  display: flex; justify-content: space-between; gap: 0.5rem;
}
.account-grid .label { color: var(--read-text-dim); font-weight: 600; }
.sub-h { margin: 1rem 0 0.5rem; color: var(--read-han); font-size: 0.95rem; }
.pw-form {
  display: flex; flex-direction: column; gap: 0.5rem;
  max-width: 480px;
}
.pw-form label {
  display: flex; flex-direction: column; gap: 0.2rem;
  font-size: 0.85rem; color: var(--read-text-soft);
}
.pw-form input {
  background: var(--read-bg-soft); border: 1px solid var(--read-border);
  border-radius: 4px; padding: 0.45rem 0.6rem;
  color: var(--read-heading); font-size: 0.9rem;
}
.pw-form input:focus { outline: none; border-color: #f59e0b; }
.pw-actions { display: flex; gap: 0.5rem; margin-top: 0.3rem; }
@media (max-width: 600px) {
  .account-grid { grid-template-columns: 1fr; }
}
.hint {
  color: var(--read-text-dim);
  font-size: 0.85rem;
  margin: 0 0 1rem;
}
.hint code {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.3rem;
  border-radius: 2px;
  font-size: 0.78rem;
}

.providers-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}
.provider-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 0.85rem 1rem;
}
.provider-card.configured { border-left: 3px solid var(--read-green); }
.provider-card.unhealthy { border-left: 3px solid var(--read-red); }

.pc-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 0.5rem;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.pc-title { display: flex; align-items: baseline; gap: 0.5rem; }
.pc-title strong { color: var(--read-heading); font-size: 1rem; }
.pc-key {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.4rem;
  border-radius: 2px;
  color: var(--read-text-dim);
  font-size: 0.75rem;
}
.pc-status { display: flex; gap: 0.4rem; align-items: center; flex-wrap: wrap; }
.badge {
  padding: 0.15rem 0.5rem;
  border-radius: 3px;
  font-size: 0.72rem;
}
.badge.ok { background: rgba(34, 197, 94, 0.15); color: var(--read-green); }
.badge.off { background: var(--read-overlay-hover); color: var(--read-text-dim); }
.badge.warn { background: rgba(251, 191, 36, 0.15); color: var(--read-han); }

.pc-meta {
  margin-bottom: 0.75rem;
  font-size: 0.78rem;
  color: var(--read-text-dim);
}
.ml { color: var(--read-text-faint); margin-right: 0.3rem; }
.pc-meta code {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.3rem;
  border-radius: 2px;
}
.models-list {
  margin-top: 0.4rem;
  font-size: 0.75rem;
}
.models-list summary {
  cursor: pointer;
  color: var(--read-text-dim);
}
.models-list ul {
  list-style: none;
  padding: 0.3rem 0 0 0.5rem;
  margin: 0;
}
.models-list li { padding: 0.1rem 0; color: var(--read-text-soft); }

.pc-row {
  margin-bottom: 0.7rem;
}
.pc-row label {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  font-size: 0.82rem;
  color: var(--read-text-soft);
}
.pc-row label > span { color: var(--read-text-dim); font-size: 0.8rem; }
.pc-row label small { color: var(--read-text-faint); font-size: 0.72rem; }
.pc-row label small a { color: var(--hanh-thuy); text-decoration: underline; }
.plan-desc { font-style: italic; }

.key-row { display: flex; gap: 0.5rem; }
.key-row input {
  flex: 1;
  padding: 0.35rem 0.6rem;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  color: var(--read-text);
  border-radius: 4px;
  font-family: monospace;
}
select, textarea {
  padding: 0.35rem 0.6rem;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  color: var(--read-text);
  border-radius: 4px;
  font-family: inherit;
}
textarea { resize: vertical; min-height: 50px; }

.test-row {
  display: flex;
  gap: 0.6rem;
  align-items: flex-start;
  flex-wrap: wrap;
}
.test-result {
  flex: 1;
  padding: 0.4rem 0.6rem;
  border-radius: 4px;
  font-size: 0.82rem;
  min-width: 200px;
}
.test-result.tr-ok { background: rgba(34, 197, 94, 0.1); color: var(--read-green); }
.test-result.tr-error { background: rgba(239, 68, 68, 0.1); color: var(--read-red); }
.test-result.tr-not_configured { background: rgba(251, 191, 36, 0.1); color: var(--read-han); }
.test-result em { color: var(--read-text-soft); }
.test-result code {
  background: rgba(0, 0, 0, 0.3);
  padding: 0.1rem 0.3rem;
  border-radius: 2px;
}
</style>
