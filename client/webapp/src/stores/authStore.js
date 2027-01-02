/**
 * Auth store — current user + session token.
 *
 * Calls `/api/auth/me` on init. If logged in, exposes `currentUser` + `currentPerson`.
 * If guest, `currentUser` is null AND `currentPerson` is null — we do NOT
 * fall back to the founder profile anymore (that leaked anh's birth data
 * to every visitor). Panels prompt guests to log in or enter their own birth.
 */
import { ref, computed } from "vue";
import { clearSoulmateSessionState } from "../composables/useSoulmateProfile.js";
import { clearSoulmateCadenceState } from "../composables/useSoulmateCadence.js";

const STORAGE_KEY = "yi-chronos-auth-v1";
const MOT_CHAM_PREFIX = "yi.mot-cham.v1:";

export const currentUser = ref(null);
export const currentPerson = ref(null);
export const sessionToken = ref(null);
export const pendingOpenSoulmate = ref(false);

export function requestOpenSoulmateProfile() {
  pendingOpenSoulmate.value = true;
}

export function consumeOpenSoulmateProfile() {
  if (!pendingOpenSoulmate.value) return false;
  pendingOpenSoulmate.value = false;
  return true;
}
const isLoadingAuth = ref(false);
// Đã biết chắc người đang xem là khách hay có tài khoản (lượt /me đầu tiên đã xong).
export const authReady = ref(false);
const authError = ref("");

let authSeq = 0;

function asPlainObj(v) {
  return v && typeof v === "object" && !Array.isArray(v) ? v : null;
}

function _readDetail(d, fallback) {
  return typeof d?.detail === "string" && d.detail.trim() ? d.detail : fallback;
}

async function _readJsonSafe(r) {
  try {
    return await r.json();
  } catch {
    return null;
  }
}

function _clearPendingJobKeys() {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.removeItem("yi_council_job");
    window.localStorage.removeItem("yi_deep_reading_job");
    const motChamKeys = [];
    for (let i = 0; i < window.localStorage.length; i += 1) {
      const k = window.localStorage.key(i);
      if (k && k.startsWith(MOT_CHAM_PREFIX)) motChamKeys.push(k);
    }
    for (const k of motChamKeys) window.localStorage.removeItem(k);
  } catch {}
  clearSoulmateSessionState();
  clearSoulmateCadenceState();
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
    if (!raw) return null;
    const obj = asPlainObj(JSON.parse(raw));
    return obj && typeof obj.token === "string" && obj.token.trim() ? obj : null;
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
  const seq = ++authSeq;
  isLoadingAuth.value = true;
  authError.value = "";
  try {
    const r = await fetch("/api/auth/me", {
      headers: _authHeaders(),
      credentials: "include",
    });
    if (seq !== authSeq) return;
    const d = asPlainObj(await _readJsonSafe(r));
    if (seq !== authSeq) return;
    if (r.ok && d && d.status === "ok" && asPlainObj(d.user)) {
      currentUser.value = d.user;
      currentPerson.value = asPlainObj(d.person);
      needsProfileSetup.value = !!d.needs_profile_setup;
    } else {
      // Guest — no person, no fallback (was leaking founder data).
      currentUser.value = null;
      currentPerson.value = null;
      needsProfileSetup.value = false;
      if (!d || (r.ok && d.status === "ok" && !asPlainObj(d.user))) {
        authError.value = "Phản hồi phiên đăng nhập chưa hợp lệ";
      }
    }
  } catch (err) {
    if (seq !== authSeq) return;
    authError.value = err?.message || String(err);
    currentUser.value = null;
    currentPerson.value = null;
    needsProfileSetup.value = false;
  } finally {
    if (seq === authSeq) {
      isLoadingAuth.value = false;
      authReady.value = true;
    }
  }
}

export async function login(email, password) {
  let seq = ++authSeq;
  isLoadingAuth.value = true;
  authError.value = "";
  try {
    const r = await fetch("/api/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify({ email, password }),
    });
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng nhập đã thay đổi" };
    const d = asPlainObj(await _readJsonSafe(r));
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng nhập đã thay đổi" };
    if (!r.ok) {
      authError.value = _readDetail(d, "Đăng nhập thất bại");
      return { ok: false, error: authError.value };
    }
    if (!d || !asPlainObj(d.user) || typeof d.session_token !== "string" || !d.session_token.trim()) {
      authError.value = "Phản hồi đăng nhập chưa hợp lệ";
      return { ok: false, error: authError.value };
    }
    currentUser.value = d.user;
    currentPerson.value = asPlainObj(d.person);
    sessionToken.value = d.session_token;
    _clearPendingJobKeys();
    _persist();
    // After login refetch /me to know if onboarding still needed
    const mePromise = loadCurrentUser();
    seq = authSeq;
    await mePromise;
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng nhập đã thay đổi" };
    return { ok: true, user: d.user };
  } catch (err) {
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng nhập đã thay đổi" };
    authError.value = err?.message || String(err);
    return { ok: false, error: authError.value };
  } finally {
    if (seq === authSeq) {
      isLoadingAuth.value = false;
      if (!authReady.value) authReady.value = true;
    }
  }
}

export async function logout() {
  authSeq += 1;
  try {
    await fetch("/api/auth/logout", {
      method: "POST",
      headers: _authHeaders(),
      credentials: "include",
    });
  } catch {}
  authSeq += 1;
  currentUser.value = null;
  currentPerson.value = null;
  sessionToken.value = null;
  needsProfileSetup.value = false;
  pendingOpenSoulmate.value = false;
  isLoadingAuth.value = false;
  authReady.value = true;
  _clearPendingJobKeys();
  _persist();
}

export async function listUsers() {
  const r = await fetch("/api/auth/users", {
    headers: _authHeaders(),
    credentials: "include",
  });
  if (!r.ok) throw new Error(`listUsers: ${r.status}`);
  const raw = await _readJsonSafe(r);
  if (!Array.isArray(raw) && !asPlainObj(raw)) throw new Error("listUsers: invalid payload");
  return raw;
}

export async function listPersons() {
  const r = await fetch("/api/auth/persons", {
    headers: _authHeaders(),
    credentials: "include",
  });
  if (!r.ok) throw new Error(`listPersons: ${r.status}`);
  const raw = await _readJsonSafe(r);
  if (!Array.isArray(raw) && !asPlainObj(raw)) throw new Error("listPersons: invalid payload");
  return raw;
}

export async function switchPerson(personId) {
  const seq = authSeq;
  const r = await fetch("/api/auth/switch-person", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify({ person_id: personId }),
  });
  const d = asPlainObj(await _readJsonSafe(r));
  if (!r.ok) {
    throw new Error(_readDetail(d, `switchPerson: ${r.status}`));
  }
  if (!d || !asPlainObj(d.person)) {
    throw new Error("Phản hồi đổi hồ sơ chưa hợp lệ");
  }
  if (seq === authSeq) currentPerson.value = d.person;
  return d;
}

export async function changePassword(currentPassword, newPassword) {
  const seq = authSeq;
  const r = await fetch("/api/auth/change-password", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify({ current_password: currentPassword, new_password: newPassword }),
  });
  const d = asPlainObj(await _readJsonSafe(r));
  if (!r.ok) throw new Error(_readDetail(d, "Đổi mật khẩu thất bại"));
  if (!d) throw new Error("Phản hồi đổi mật khẩu chưa hợp lệ");
  // Refresh me only if no newer auth transition superseded this session
  if (seq === authSeq) await loadCurrentUser();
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
  const d = asPlainObj(await _readJsonSafe(r));
  if (!r.ok) throw new Error(_readDetail(d, "Tạo user thất bại"));
  if (!d) throw new Error("Phản hồi tạo user chưa hợp lệ");
  return d;
}

export const needsProfileSetup = ref(false);

export async function setupProfile(payload) {
  /* payload: { name?, gender, birth_datetime_local, timezone?, birth_place? } */
  const seq = authSeq;
  const r = await fetch("/api/auth/setup-profile", {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify(payload),
  });
  const d = asPlainObj(await _readJsonSafe(r));
  if (!r.ok) throw new Error(_readDetail(d, "Setup profile thất bại"));
  if (!d || !asPlainObj(d.person)) throw new Error("Phản hồi thiết lập hồ sơ chưa hợp lệ");
  if (seq === authSeq) {
    currentPerson.value = d.person;
    needsProfileSetup.value = false;
  }
  return d;
}

export async function signup(email, displayName, password) {
  /* Public self-signup — no email verification, auto-login on success. */
  const seq = ++authSeq;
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
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng ký đã thay đổi" };
    const d = asPlainObj(await _readJsonSafe(r));
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng ký đã thay đổi" };
    if (!r.ok) {
      authError.value = _readDetail(d, "Đăng ký thất bại");
      return { ok: false, error: authError.value };
    }
    if (!d || !asPlainObj(d.user) || typeof d.session_token !== "string" || !d.session_token.trim()) {
      authError.value = "Phản hồi đăng ký chưa hợp lệ";
      return { ok: false, error: authError.value };
    }
    currentUser.value = d.user;
    currentPerson.value = asPlainObj(d.person);
    sessionToken.value = d.session_token;
    _clearPendingJobKeys();
    _persist();
    // User mới signup → chắc chắn chưa có profile → bật flag
    needsProfileSetup.value = true;
    authReady.value = true;
    return { ok: true, user: d.user };
  } catch (err) {
    if (seq !== authSeq) return { ok: false, error: "Phiên đăng ký đã thay đổi" };
    authError.value = err?.message || String(err);
    return { ok: false, error: authError.value };
  } finally {
    if (seq === authSeq) {
      isLoadingAuth.value = false;
      if (!authReady.value) authReady.value = true;
    }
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
    const d = asPlainObj(await _readJsonSafe(r));
    if (!r.ok) return { ok: false, error: _readDetail(d, "Gửi yêu cầu thất bại") };
    if (!d) return { ok: false, error: "Phản hồi chưa hợp lệ" };
    return { ok: true, message: typeof d.message === "string" ? d.message : "" };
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
    const d = asPlainObj(await _readJsonSafe(r));
    if (!r.ok) return { ok: false, error: _readDetail(d, "Đặt lại mật khẩu thất bại") };
    if (!d) return { ok: false, error: "Phản hồi chưa hợp lệ" };
    return { ok: true, message: typeof d.message === "string" ? d.message : "" };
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
