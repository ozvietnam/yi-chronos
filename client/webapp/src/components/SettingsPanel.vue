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
import { useReadingPrefs } from "../composables/useReadingPrefs.js";

const props = defineProps({
  mode: { type: String, default: "personal" }, // 'personal' | 'admin'
});

const {
  theme: readingTheme,
  setTheme: setReadingTheme,
  incScale,
  decScale,
  resetScale,
  scalePct,
  leading,
  setLeading,
  leadingLabel,
} = useReadingPrefs();

const THEME_OPTIONS = [
  { id: "sepia", label: "Sơn mài hắc kim", desc: "Nền mun ấm, mực ngà, điểm hoàng kim" },
  { id: "paper", label: "Giấy dó Tống bản", desc: "Nền ngà sáng, mực tàu, dịu mắt ban ngày" },
  { id: "dark", label: "Đài quan tượng đêm", desc: "Huyền thanh trầm, êm mắt ban đêm" },
];

const LEADING_OPTIONS = [
  { id: "normal", label: "Gọn" },
  { id: "relaxed", label: "Vừa" },
  { id: "loose", label: "Rộng" },
];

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
  if (!isOwner.value) return;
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
  if (!isOwner.value) return;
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

onMounted(() => {
  if (isOwner.value && props.mode === "admin") {
    load();
    loadResendStatus();
  }
});
</script>

<template>
  <div class="settings-panel">
    <header v-if="mode === 'admin'" class="page-head">
      <h2>Khóa AI &amp; Email hệ thống</h2>
      <button v-if="isOwner" class="btn-ghost" @click="load" :disabled="loading">
        {{ loading ? "Đang tải…" : "Làm mới" }}
      </button>
    </header>
    <header v-else class="page-head">
      <h2>Cài đặt cá nhân</h2>
    </header>

    <p v-if="message" class="msg ok">{{ message }}</p>
    <p v-if="error" class="msg error" role="alert">{{ error }}</p>

    <!-- ───────── Giao diện & Cảnh đọc — ai cũng dùng được ───────── -->
    <section v-if="mode === 'personal'" class="section">
      <header><h3>Cảnh đọc &amp; cỡ chữ</h3></header>
      <p class="hint">Tùy chỉnh được lưu ngay trên trình duyệt của bạn.</p>
      <div class="theme-cards" role="group" aria-label="Chọn cảnh đọc">
        <button
          v-for="t in THEME_OPTIONS"
          :key="t.id"
          type="button"
          class="theme-card"
          :class="{ active: readingTheme === t.id }"
          :aria-pressed="readingTheme === t.id"
          @click="setReadingTheme(t.id)"
        >
          <strong>{{ t.label }}</strong>
          <small>{{ t.desc }}</small>
        </button>
      </div>
      <div class="reading-prefs-row">
        <div class="pref-group">
          <span class="label">Cỡ chữ</span>
          <div class="pref-controls">
            <button type="button" class="btn-ghost-sm" @click="decScale()">A−</button>
            <button type="button" class="btn-ghost-sm" @click="resetScale()">{{ scalePct() }}%</button>
            <button type="button" class="btn-ghost-sm" @click="incScale()">A+</button>
          </div>
        </div>
        <div class="pref-group">
          <span class="label">Khoảng dòng ({{ leadingLabel() }})</span>
          <div class="pref-controls">
            <button
              v-for="l in LEADING_OPTIONS"
              :key="l.id"
              type="button"
              class="btn-ghost-sm"
              :class="{ active: leading === l.id }"
              @click="setLeading(l.id)"
            >{{ l.label }}</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ───────── Personal section — ai cũng thấy ───────── -->
    <section v-if="mode === 'personal' && isAuthenticated" class="section">
      <header><h3>Tài khoản của bạn</h3></header>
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
        <p v-if="pwError" class="msg error" role="alert">{{ pwError }}</p>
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

    <p v-else-if="mode === 'personal'" class="msg">
      Bạn chưa đăng nhập. Bấm nút <b>Đăng nhập</b> ở góc trên-phải để vào hệ thống hoặc đăng ký tài khoản mới.
    </p>

    <!-- ───────── Owner-only section — AI providers ───────── -->
    <section v-if="isOwner && mode === 'admin'" class="section">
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
                <a :href="PROVIDER_DISPLAY[p.name].website" target="_blank" rel="noopener noreferrer">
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
    <section v-if="isOwner && mode === 'admin'" class="section">
      <header><h3>📧 Email (Resend) — gửi link đặt lại mật khẩu</h3></header>
      <p class="hint">
        Dùng để gửi email "Quên mật khẩu" cho user. Đăng ký tài khoản miễn phí tại
        <a href="https://resend.com" target="_blank" rel="noopener noreferrer">resend.com</a>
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
            <small>Lấy key tại: <a href="https://resend.com/api-keys" target="_blank" rel="noopener noreferrer">resend.com/api-keys</a></small>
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
.page-head h2 { margin: 0; font-family: var(--font-display); color: var(--read-heading); }
.theme-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
  gap: 0.65rem;
  margin-bottom: 0.9rem;
}
.theme-card {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  text-align: left;
  padding: 0.75rem 0.9rem;
  border-radius: 8px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  cursor: pointer;
  transition: border-color 150ms var(--ease-out-quart), background-color 150ms var(--ease-out-quart);
}
.theme-card strong { font-family: var(--font-display); font-size: 0.95rem; color: var(--read-heading); }
.theme-card small { font-size: 0.8rem; color: var(--read-text-dim); line-height: 1.4; }
.theme-card.active {
  border-color: var(--read-rule);
  background: var(--read-cite-bg);
}
.reading-prefs-row {
  display: flex;
  flex-wrap: wrap;
  gap: 1rem 1.8rem;
  align-items: center;
  padding: 0.7rem 0.9rem;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 8px;
}
.pref-group { display: flex; align-items: center; gap: 0.65rem; }
.pref-group .label { font-size: 0.85rem; color: var(--read-text-dim); font-weight: 600; }
.pref-controls { display: flex; gap: 0.35rem; }
.btn-ghost {
  padding: 0.4rem 0.85rem;
  background: var(--read-cite-bg);
  color: var(--read-heading);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.85rem;
}
.btn-ghost-sm {
  min-height: 32px;
  padding: 0.25rem 0.65rem;
  background: var(--read-overlay-hover);
  color: var(--read-text);
  border: 1px solid var(--read-border);
  border-radius: 5px;
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 600;
}
.btn-ghost-sm.active {
  background: var(--read-cite-bg);
  border-color: var(--read-rule);
  color: var(--read-heading);
}
.btn-primary {
  padding: 0.45rem 0.95rem;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  font-weight: 700;
  border: 1px solid var(--read-rule);
  border-radius: 6px;
  cursor: pointer;
  box-shadow: var(--read-btn-shadow);
}
.btn-primary:disabled { opacity: 0.45; cursor: not-allowed; }
.btn-test {
  padding: 0.35rem 0.8rem;
  background: var(--read-note-bg);
  color: var(--read-green);
  border: 1px solid var(--read-jade);
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}
.btn-test:disabled { opacity: 0.4; cursor: not-allowed; }

.msg {
  margin: 0 0 1rem;
  padding: 0.5rem 0.75rem;
  border-radius: 6px;
  font-size: 0.9rem;
}
.msg.ok { background: var(--read-note-bg); color: var(--read-green); border-left: 2px solid var(--read-jade); }
.msg.error { background: var(--read-vermilion-soft); color: var(--read-red); border-left: 2px solid var(--read-vermilion); }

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
.pw-form input:focus { outline: none; border-color: var(--read-rule); }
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
  background: var(--read-bg-soft);
  padding: 0.1rem 0.3rem;
  border-radius: 3px;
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
  background: var(--read-bg-soft);
  padding: 0.1rem 0.4rem;
  border-radius: 3px;
  color: var(--read-text-dim);
  font-size: 0.75rem;
}
.pc-status { display: flex; gap: 0.4rem; align-items: center; flex-wrap: wrap; }
.badge {
  padding: 0.15rem 0.5rem;
  border-radius: 3px;
  font-size: 0.72rem;
}
.badge.ok { background: var(--read-note-bg); color: var(--read-green); }
.badge.off { background: var(--read-overlay-hover); color: var(--read-text-dim); }
.badge.warn { background: var(--read-cite-bg); color: var(--read-han); }

.pc-meta {
  margin-bottom: 0.75rem;
  font-size: 0.78rem;
  color: var(--read-text-dim);
}
.ml { color: var(--read-text-faint); margin-right: 0.3rem; }
.pc-meta code {
  background: var(--read-bg-soft);
  padding: 0.1rem 0.3rem;
  border-radius: 3px;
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
.test-result.tr-ok { background: var(--read-note-bg); color: var(--read-green); }
.test-result.tr-error { background: var(--read-vermilion-soft); color: var(--read-red); }
.test-result.tr-not_configured { background: var(--read-cite-bg); color: var(--read-han); }
.test-result em { color: var(--read-text-soft); }
.test-result code {
  background: var(--read-bg-soft);
  padding: 0.1rem 0.3rem;
  border-radius: 3px;
}
</style>
