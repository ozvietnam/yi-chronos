/**
 * Auth store — current user + session token.
 *
 * Calls `/api/auth/me` on init. If logged in, exposes `currentUser` + `currentPerson`.
 * If guest, `currentUser` is null AND `currentPerson` is null — we do NOT
 * fall back to the founder profile anymore (that leaked anh's birth data
 * to every visitor). Panels prompt guests to log in or enter their own birth.
 */
import { ref, computed } from "vue";

const STORAGE_KEY = "yi-chronos-auth-v1";

export const currentUser = ref(null);
export const currentPerson = ref(null);
export const sessionToken = ref(null);
const isLoadingAuth = ref(false);
// Đã biết chắc người đang xem là khách hay có tài khoản (lượt /me đầu tiên đã xong).
export const authReady = ref(false);
const authError = ref("");

function _clearPendingJobKeys() {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.removeItem("yi_council_job");
    window.localStorage.removeItem("yi_deep_reading_job");
  } catch {}
}

function _persist() {
  if (typeof window === "undefined") return;
  if (sessionToken.value) {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify({ token: sessionToken.value }));
  } else {
    window.localStorage.removeItem(STORAGE_KEY);
  }
}

function _load() {
  if (typeof window === "undefined") return null;
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    return raw ? JSON.parse(raw) : null;
  } catch {
    return null;
  }
}

export const isAuthenticated = computed(() => !!currentUser.value);
export const isOwner = computed(() => currentUser.value?.role === "owner");

function _authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

async function loadCurrentUser() {
  isLoadingAuth.value = true;
  authError.value = "";
  try {
    const r = await fetch("/api/auth/me", {
      headers: _authHeaders(),
      credentials: "include",
    });
    const d = await r.json();
    if (d.status === "ok") {
      currentUser.value = d.user;
      currentPerson.value = d.person;
      needsProfileSetup.value = !!d.needs_profile_setup;
    } else {
      // Guest — no person, no fallback (was leaking founder data).
      currentUser.value = null;
      currentPerson.value = d.person || null;
      needsProfileSetup.value = false;
    }
  } catch (err) {
    authError.value = err?.message || String(err);
    currentUser.value = null;
  } finally {
    isLoadingAuth.value = false;
    authReady.value = true;
  }
}

export async function login(email, password) {
  isLoadingAuth.value = true;
  authError.value = "";
  try {
    const r = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ email, password }),
    });
    const d = await r.json();
    if (!r.ok) {
      authError.value = d?.detail || "Đăng nhập thất bại";
      return { ok: false, error: authError.value };
    }
    currentUser.value = d.user;
    currentPerson.value = d.person;
    sessionToken.value = d.session_token;
    _clearPendingJobKeys();
    _persist();
    // After login refetch /me to know if onboarding still needed
    await loadCurrentUser();
    return { ok: true, user: d.user };
  } catch (err) {
    authError.value = err?.message || String(err);
    return { ok: false, error: authError.value };
  } finally {
    isLoadingAuth.value = false;
  }
}

export async function logout() {
  try {
    await fetch("/api/auth/logout", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
    });
  } catch {}
  currentUser.value = null;
  currentPerson.value = null;
  sessionToken.value = null;
  _clearPendingJobKeys();
  _persist();
}

export async function listUsers() {
  const r = await fetch("/api/auth/users", {
    headers: _authHeaders(),
    credentials: "include",
  });
  if (!r.ok) throw new Error(`listUsers: ${r.status}`);
  return r.json();
}

export async function listPersons() {
  const r = await fetch("/api/auth/persons", {
    headers: _authHeaders(),
    credentials: "include",
  });
  if (!r.ok) throw new Error(`listPersons: ${r.status}`);
  return r.json();
}

export async function switchPerson(personId) {
  const r = await fetch("/api/auth/switch-person", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify({ person_id: personId }),
  });
  if (!r.ok) {
    const d = await r.json().catch(() => ({}));
    throw new Error(d.detail || `switchPerson: ${r.status}`);
  }
  const d = await r.json();
  currentPerson.value = d.person;
  return d;
}

export async function changePassword(currentPassword, newPassword) {
  const r = await fetch("/api/auth/change-password", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
  });
  const d = await r.json();
  if (!r.ok) throw new Error(d.detail || "Đổi mật khẩu thất bại");
  // Refresh me
  await loadCurrentUser();
  return d;
}

export async function registerUser(payload) {
  // payload: { email, display_name, password, default_person_id, role }
  const r = await fetch("/api/auth/register", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify(payload),
  });
  const d = await r.json();
  if (!r.ok) throw new Error(d.detail || "Tạo user thất bại");
  return d;
}

export const needsProfileSetup = ref(false);

export async function setupProfile(payload) {
  /* payload: { name?, gender, birth_datetime_local, timezone?, birth_place? } */
  const r = await fetch("/api/auth/setup-profile", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify(payload),
  });
  const d = await r.json();
  if (!r.ok) throw new Error(d.detail || "Setup profile thất bại");
  currentPerson.value = d.person;
  needsProfileSetup.value = false;
  return d;
}

export async function signup(email, displayName, password) {
  /* Public self-signup — no email verification, auto-login on success. */
  isLoadingAuth.value = true;
  authError.value = "";
  try {
    const r = await fetch("/api/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({
        email: email.trim().toLowerCase(),
        display_name: displayName.trim(),
        password,
      }),
    });
    const d = await r.json();
    if (!r.ok) {
      authError.value = d?.detail || "Đăng ký thất bại";
      return { ok: false, error: authError.value };
    }
    currentUser.value = d.user;
    currentPerson.value = d.person;
    sessionToken.value = d.session_token;
    _clearPendingJobKeys();
    _persist();
    // User mới signup → chắc chắn chưa có profile → bật flag
    needsProfileSetup.value = true;
    return { ok: true, user: d.user };
  } catch (err) {
    authError.value = err?.message || String(err);
    return { ok: false, error: authError.value };
  } finally {
    isLoadingAuth.value = false;
  }
}

export async function forgotPassword(email) {
  /* Public — không cần đăng nhập. Backend luôn trả message giống nhau dù email
     có tồn tại hay không (chống dò email), nên "ok: true" không có nghĩa là
     email chắc chắn tồn tại. */
  try {
    const r = await fetch("/api/auth/forgot-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email: email.trim().toLowerCase() }),
    });
    const d = await r.json();
    if (!r.ok) return { ok: false, error: d?.detail || "Gửi yêu cầu thất bại" };
    return { ok: true, message: d.message };
  } catch (err) {
    return { ok: false, error: err?.message || String(err) };
  }
}

export async function resetPassword(token, newPassword) {
  /* Public — token đến từ link trong email, không cần session. */
  try {
    const r = await fetch("/api/auth/reset-password", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token, new_password: newPassword }),
    });
    const d = await r.json();
    if (!r.ok) return { ok: false, error: d?.detail || "Đặt lại mật khẩu thất bại" };
    return { ok: true, message: d.message };
  } catch (err) {
    return { ok: false, error: err?.message || String(err) };
  }
}

// Bootstrap on import
(function bootstrap() {
  const saved = _load();
  if (saved?.token) sessionToken.value = saved.token;
  loadCurrentUser();
})();
