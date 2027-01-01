/**
 * tuviPersonStore — chọn người để phân tích Tử Vi.
 *
 * MỘT NGUỒN SỰ THẬT (Anh chốt 2026-07-18): người đang xem = `activePerson`
 * của userDataStore (= hồ sơ tài khoản đang chọn). Muốn xem người khác →
 * chọn lại profile (setActivePerson). tuviPersonStore chỉ là VIEW mỏng lên
 * activePerson để các panel Tử Vi (DaiVan/LuuNien/CachCuc/PhuThaiVi/VanHan) dùng.
 * KHÔNG còn override riêng lệch với account picker.
 */
import { computed, ref, watch } from "vue";
import { currentPerson, isOwner, sessionToken } from "./authStore.js";
import { activePerson, personLabel } from "./userDataStore.js";

// activePerson (hồ sơ tài khoản đang chọn) LUÔN ưu tiên → hai picker không bao giờ lệch.
const tuviPerson = computed(() => activePerson.value || currentPerson.value || null);

export const tuviPersonKey = computed(() => {
  const p = tuviPerson.value;
  if (!p) return "_founder";
  return p.person_id || p.person_key || "_founder";
});

export const tuviPersonName = computed(() => {
  const p = tuviPerson.value;
  if (!p) return "Người đang xem";
  return personLabel(p);           // coi 'self'/'_founder'/rỗng như chưa có tên → nhãn quan hệ
});

export const tuviPersonBirth = computed(() => tuviPerson.value?.birth_datetime_local || "");
export const tuviPersonMui = computed(() => tuviPerson.value?.timezone || "Asia/Ho_Chi_Minh");
export const tuviPersonGender = computed(() => tuviPerson.value?.gender || "nam");

// ── Persons list cache ──────────────────────────────────────────────────────
const availablePersons = ref([]);
const loadingPersons = ref(false);

function _authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

export async function fetchAvailablePersons() {
  if (!isOwner.value) { availablePersons.value = []; return; }   // danh sách này chỉ chủ trang được đọc
  loadingPersons.value = true;
  try {
    const r = await fetch("/api/auth/persons", {
      headers: _authHeaders(),
      credentials: "include",
    });
    if (!r.ok) {
      // Guest fallback — empty (no leak of founder profile).
      // After 2026-05-27 privacy audit + Iron Rule #7: do NOT expose founder
      // birth to logged-out users. UI should prompt login instead.
      availablePersons.value = [];
      return;
    }
    const d = await r.json().catch(() => null);
    availablePersons.value = d && typeof d === "object" && !Array.isArray(d) && Array.isArray(d.persons) ? d.persons : [];
  } catch (e) {
    availablePersons.value = [];
  } finally {
    loadingPersons.value = false;
  }
}

// Auto-refresh persons list when auth changes.
watch(currentPerson, () => fetchAvailablePersons(), { immediate: false });

// ── Analyze API helpers ─────────────────────────────────────────────────────

async function _parseAnalysisResponse(r, { allow404 = false } = {}) {
  const body = await r.json().catch(() => null);
  const isPlainObj = body && typeof body === "object" && !Array.isArray(body);
  if (allow404 && r.status === 404) {
    return isPlainObj ? { ...body, status: "not_found" } : { status: "not_found" };
  }
  if (!r.ok) {
    const detail = isPlainObj && typeof body.detail === "string" ? body.detail : "";
    const message = isPlainObj && typeof body.message === "string" ? body.message : "";
    throw new Error(detail || message || `HTTP ${r.status}`);
  }
  if (!isPlainObj) {
    throw new Error("Dữ liệu phân tích không hợp lệ.");
  }
  return body;
}

export async function fetchCachedAnalysis(personKey, kind) {
  const r = await fetch(`/api/tu-vi/analyze/${encodeURIComponent(personKey)}/${kind}`, {
    headers: _authHeaders(),
    credentials: "include",
  });
  return _parseAnalysisResponse(r, { allow404: true });
}

export async function runAnalysis(personKey, kind, options = {}) {
  const defaultYear = Math.max(2026, new Date().getFullYear());
  const body = {
    person_key: personKey,
    luu_nien_start: options.luu_nien_start ?? defaultYear,
    luu_nien_end: options.luu_nien_end ?? (defaultYear + 4),
    luu_nguyet_year: options.luu_nguyet_year ?? defaultYear,
    phu_top_n: options.phu_top_n ?? 5,
    force: !!options.force,
  };
  // If person not in DB (ad-hoc), pass birth directly
  if (options.birth_datetime_local) {
    body.birth_datetime_local = options.birth_datetime_local;
    body.gender = options.gender;
    body.name = options.name;
    body.timezone = options.timezone || tuviPersonMui.value;
  }
  const r = await fetch(`/api/tu-vi/analyze/${kind}`, {
    method: "POST",
    headers: _authHeaders(),
    credentials: "include",
    body: JSON.stringify(body),
  });
  return _parseAnalysisResponse(r);
}
