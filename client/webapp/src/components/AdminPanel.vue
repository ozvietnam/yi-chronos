<script setup>
/**
 * AdminPanel — owner-only management dashboard.
 *
 * 3 sub-tabs: Dashboard / Users / Audit log
 */
import { ref, onMounted, onBeforeUnmount, computed, watch } from "vue";
import BuocDiPanel from "./BuocDiPanel.vue";
import { sessionToken, currentUser, isOwner, registerUser } from "../stores/authStore.js";

const props = defineProps({
  initialSubTab: { type: String, default: "dashboard" },
  navNonce: { type: Number, default: 0 },
});
const VALID_SUB_TABS = new Set(["dashboard", "users", "audit", "vip", "xu", "activity", "buoc"]);
const subTab = ref(VALID_SUB_TABS.has(props.initialSubTab) ? props.initialSubTab : "dashboard");
watch(
  [() => props.initialSubTab, () => props.navNonce],
  ([val]) => {
    if (val && VALID_SUB_TABS.has(val)) subTab.value = val;
  }
);

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

let alive = true;
onBeforeUnmount(() => {
  alive = false;
});

function asPlainObj(v) {
  return v && typeof v === "object" && !Array.isArray(v) ? v : null;
}

async function readJsonSafe(r) {
  try {
    return await r.json();
  } catch {
    return null;
  }
}

function errMsg(d, fallback) {
  return typeof d?.detail === "string" && d.detail.trim() ? d.detail : fallback;
}

// ── Dashboard ──────────────────────────────────────────────────────────────
const dashboardData = ref(null);
const dashboardLoading = ref(false);
const dashboardError = ref("");

async function loadDashboard() {
  dashboardLoading.value = true; dashboardError.value = "";
  try {
    const r = await fetch("/api/admin/dashboard", { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok) { dashboardError.value = errMsg(d, "Lỗi tải dashboard"); return; }
    if (!d || !asPlainObj(d.kpis)) { dashboardError.value = "Phản hồi dashboard chưa hợp lệ"; return; }
    dashboardData.value = {
      ...d,
      top_users: Array.isArray(d.top_users) ? d.top_users.filter(asPlainObj) : [],
    };
  } catch (e) { if (alive) dashboardError.value = e?.message || String(e); }
  finally { if (alive) dashboardLoading.value = false; }
}

// Build inline SVG line chart for signup_trend
const trendChart = computed(() => {
  const rawTrend = dashboardData.value?.signup_trend;
  const trend = Array.isArray(rawTrend) ? rawTrend.filter(asPlainObj) : [];
  if (!trend.length) return null;
  const W = 540, H = 70, P = 20;
  const max = Math.max(1, ...trend.map(t => Number(t.count) || 0));
  const dx = trend.length > 1 ? (W - 2 * P) / (trend.length - 1) : 0;
  const points = trend.map((t, i) => {
    const x = P + i * dx;
    const y = H - P - ((Number(t.count) || 0) / max) * (H - 2 * P);
    return [x, y, t];
  });
  const poly = points.map(p => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
  return { W, H, P, max, points, poly };
});

// ── Users ──────────────────────────────────────────────────────────────────
const usersData = ref({ users: [], total: 0 });
const usersLoading = ref(false);
const usersError = ref("");
const userSearch = ref("");
const userRoleFilter = ref("");
const userStatusFilter = ref("");
const userBirthYear = ref("");
const userSort = ref("created_at_desc");
const userLimit = ref(50);
const userOffset = ref(0);
const selectedUserId = ref(null);
const userDetail = ref(null);
const userDetailLoading = ref(false);
// ── Xu: owner cộng/trừ ví user ──
const xuDelta = ref(null);
const xuReason = ref("");
const xuBusy = ref(false);
const xuMsg = ref("");
async function adjustXu(userId) {
  if (!xuDelta.value) return;
  if (!xuReason.value.trim()) { xuMsg.value = "Cần lý do (audit)."; return; }
  xuBusy.value = true; xuMsg.value = "";
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(userId)}/xu`, {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ delta: xuDelta.value, reason: xuReason.value.trim() }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok) { xuMsg.value = errMsg(d, `Lỗi ${r.status}`); return; }
    if (!d || typeof d.delta_applied !== "number" || !Number.isFinite(d.delta_applied) || typeof d.balance !== "number" || !Number.isFinite(d.balance)) {
      xuMsg.value = "Phản hồi chỉnh xu chưa hợp lệ";
      return;
    }
    xuMsg.value = `Đã ${d.delta_applied >= 0 ? "cộng" : "trừ"} ${Math.abs(d.delta_applied)} xu → số dư ${d.balance}.`;
    xuDelta.value = null; xuReason.value = "";
    await openUserDetail(userId);   // refresh số dư + sổ cái
  } catch (e) { if (alive) xuMsg.value = String(e?.message || e); }
  finally { if (alive) xuBusy.value = false; }
}
const selectedUserIds = ref(new Set());
const bulkAction = ref("clear_cache");
const bulkBusy = ref(false);

async function loadUsers() {
  usersLoading.value = true; usersError.value = "";
  try {
    const qs = new URLSearchParams({
      search: userSearch.value,
      role: userRoleFilter.value,
      status: userStatusFilter.value,
      sort: userSort.value,
      limit: userLimit.value,
      offset: userOffset.value,
    });
    if (userBirthYear.value) qs.set("birth_year", userBirthYear.value);
    const r = await fetch(`/api/admin/users?${qs}`, { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok) { usersError.value = errMsg(d, "Lỗi tải users"); return; }
    if (!d || !Array.isArray(d.users)) { usersError.value = "Phản hồi danh sách users chưa hợp lệ"; return; }
    const validUsers = d.users.filter(asPlainObj);
    const totalNum = Number(d.total);
    usersData.value = { ...d, users: validUsers, total: Number.isFinite(totalNum) && totalNum >= 0 ? totalNum : validUsers.length };
  } catch (e) { if (alive) usersError.value = e?.message || String(e); }
  finally { if (alive) usersLoading.value = false; }
}

// ── Tạo tài khoản mới (dời từ modal UserBadge sang 1 nơi duy nhất) ───────────
const showCreateUser = ref(false);
const newUserForm = ref({ email: "", display_name: "", password: "", role: "user" });
const newUserBusy = ref(false);
const newUserError = ref("");
const newUserSuccess = ref("");
async function submitCreateUser() {
  newUserError.value = "";
  newUserSuccess.value = "";
  if (!newUserForm.value.email.trim() || !newUserForm.value.password) {
    newUserError.value = "Email và mật khẩu là bắt buộc.";
    return;
  }
  if (newUserForm.value.password.length < 8) {
    newUserError.value = "Mật khẩu tối thiểu 8 ký tự.";
    return;
  }
  newUserBusy.value = true;
  try {
    const emailCreated = newUserForm.value.email.trim();
    await registerUser({
      email: emailCreated,
      display_name: newUserForm.value.display_name.trim() || emailCreated,
      password: newUserForm.value.password,
      role: newUserForm.value.role,
    });
    newUserSuccess.value = `Đã tạo tài khoản ${emailCreated}.`;
    newUserForm.value = { email: "", display_name: "", password: "", role: "user" };
    await loadUsers();
  } catch (e) {
    newUserError.value = e?.message || "Không tạo được tài khoản mới.";
  } finally {
    newUserBusy.value = false;
  }
}

async function openUserDetail(userId) {
  selectedUserId.value = userId;
  userDetail.value = null;
  userDetailLoading.value = true;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(userId)}`, { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive || selectedUserId.value !== userId) return;
    if (r.ok && d && asPlainObj(d.user) && Array.isArray(d.persons) && Array.isArray(d.recent_castings)) {
      const xuObj = asPlainObj(d.xu);
      userDetail.value = {
        ...d,
        persons: d.persons.filter(asPlainObj),
        recent_castings: d.recent_castings.filter(asPlainObj),
        xu: xuObj
          ? { ...xuObj, ledger: Array.isArray(xuObj.ledger) ? xuObj.ledger.filter(asPlainObj) : [] }
          : null,
      };
    } else usersError.value = errMsg(d, "Không tải được chi tiết user");
  } catch (e) {
    if (alive && selectedUserId.value === userId) usersError.value = e?.message || String(e);
  } finally {
    if (alive && selectedUserId.value === userId) userDetailLoading.value = false;
  }
}

function closeUserDetail() {
  selectedUserId.value = null;
  userDetail.value = null;
}

async function toggleRole(user) {
  const newRole = user.role === "owner" ? "user" : "owner";
  if (!confirm(`Đổi vai trò ${user.email} từ "${user.role}" sang "${newRole}"?`)) return;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}`, {
      method: "PATCH", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ role: newRole }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && d) { if (!alive) return; await loadUsers(); if (!alive) return; if (selectedUserId.value === user.user_id) openUserDetail(user.user_id); }
    else alert(errMsg(d, "Lỗi đổi role"));
  } catch (e) { alert(e?.message || "Lỗi đổi role"); }
}

async function resetPassword(user) {
  if (!confirm(`Reset mật khẩu ${user.email}? Một mật khẩu tạm sẽ được tạo và user phải đổi ngay khi login.`)) return;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}`, {
      method: "PATCH", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ reset_password: true }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && typeof d?.temp_password === "string" && d.temp_password) {
      alert(`✅ Mật khẩu tạm: ${d.temp_password}\n\n⚠️ COPY NGAY — không hiện lại!`);
      await loadUsers();
    } else alert(errMsg(d, "Lỗi reset password"));
  } catch (e) { alert(e?.message || "Lỗi reset password"); }
}

async function deleteUser(user) {
  if (!confirm(`⚠️ XOÁ vĩnh viễn ${user.email} (và toàn bộ persons + castings + cache)?\n\nKhông thể hoàn tác!`)) return;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}`, {
      method: "DELETE", headers: authHeaders(), credentials: "include",
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && d) {
      const wiped = Array.isArray(d.person_keys_wiped) ? d.person_keys_wiped : [];
      alert(`✅ Đã xoá. Cache cleared: ${wiped.join(", ") || "(none)"}`);
      closeUserDetail();
      await loadUsers();
    } else alert(errMsg(d, "Lỗi xoá"));
  } catch (e) { alert(e?.message || "Lỗi xoá"); }
}

async function toggleSuspend(user) {
  const willSuspend = !user.is_suspended;
  let reason = "";
  if (willSuspend) {
    reason = prompt(`Lý do tạm khoá ${user.email}?`, "");
    if (reason === null) return; // cancelled
  } else {
    if (!confirm(`Mở khoá ${user.email}?`)) return;
  }
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}/suspend`, {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ is_suspended: willSuspend, reason }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && d) {
      await loadUsers();
      if (selectedUserId.value === user.user_id) openUserDetail(user.user_id);
    } else alert(errMsg(d, "Lỗi"));
  } catch (e) { alert(e?.message || "Lỗi"); }
}

async function rerunPipeline(user) {
  if (!confirm(`Chạy lại 4 phép phân tích cho ${user.email}?\n(cost ~$0.02, ~25s nền)`)) return;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}/rerun-pipeline`, {
      method: "POST", headers: authHeaders(), credentials: "include",
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && d) alert(`⏳ Đã queue. ${d.person_key || ""} sẽ có data mới trong ~30s.`);
    else alert(errMsg(d, "Lỗi"));
  } catch (e) { alert(e?.message || "Lỗi"); }
}

async function clearUserCache(user) {
  if (!confirm(`Xoá toàn bộ cache phân tích của ${user.email}?\n(Disk free + bắt user phải chạy lại)`)) return;
  try {
    const r = await fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}/cache`, {
      method: "DELETE", headers: authHeaders(), credentials: "include",
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && d) {
      const paths = Array.isArray(d.deleted_paths) ? d.deleted_paths : [];
      alert(`✅ Đã xoá: ${paths.join(", ") || "(không có gì)"}`);
      if (selectedUserId.value === user.user_id) openUserDetail(user.user_id);
    } else alert(errMsg(d, "Lỗi"));
  } catch (e) { alert(e?.message || "Lỗi"); }
}

function viewUserPdf(user) {
  fetch(`/api/admin/users/${encodeURIComponent(user.user_id)}/report-pdf`, {
    headers: authHeaders(), credentials: "include",
  })
    .then(async (r) => {
      if (r.ok) {
        const ct = (r.headers?.get?.("content-type") || "").toLowerCase();
        if (ct.includes("text/html")) throw new Error("Phản hồi PDF không hợp lệ (HTML).");
        return r.blob();
      }
      const e = asPlainObj(await readJsonSafe(r));
      throw new Error(errMsg(e, `Lỗi tải PDF (${r.status})`));
    })
    .then(blob => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `admin-bao-cao-uid${user.user_id}.pdf`;
      a.click();
      URL.revokeObjectURL(url);
    })
    .catch(e => alert(e?.message || "Lỗi tải PDF"));
}

function toggleUserSelect(uid) {
  if (selectedUserIds.value.has(uid)) selectedUserIds.value.delete(uid);
  else selectedUserIds.value.add(uid);
  // Force reactivity
  selectedUserIds.value = new Set(selectedUserIds.value);
}

function selectAllVisible() {
  const all = new Set(usersData.value.users.map(u => u.user_id));
  selectedUserIds.value = all;
}

function clearSelection() {
  selectedUserIds.value = new Set();
}

async function runBulkAction() {
  const ids = Array.from(selectedUserIds.value);
  if (!ids.length) { alert("Chưa chọn user nào"); return; }
  const labels = { delete: "XOÁ VĨNH VIỄN", suspend: "Tạm khoá", unsuspend: "Mở khoá",
                   reset_password: "Reset mật khẩu", clear_cache: "Xoá cache" };
  if (!confirm(`${labels[bulkAction.value]} ${ids.length} user?\n\nIDs: ${ids.join(", ")}`)) return;
  let reason = "";
  if (bulkAction.value === "suspend") {
    reason = prompt("Lý do (chung cho tất cả):", "") || "";
  }
  bulkBusy.value = true;
  try {
    const r = await fetch("/api/admin/users/bulk", {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ user_ids: ids, action: bulkAction.value, reason }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (r.ok && Array.isArray(d?.results)) {
      const resList = d.results.filter(asPlainObj);
      const ok = resList.filter(x => x.status === "ok").length;
      const err = resList.length - ok;
      alert(`✅ ${ok} thành công, ${err} lỗi`);
      clearSelection();
      await loadUsers();
    } else alert(errMsg(d, "Lỗi thực thi hàng loạt"));
  } catch (e) { alert(e?.message || "Lỗi thực thi hàng loạt"); }
  finally { if (alive) bulkBusy.value = false; }
}

// Cost summary
const costsData = ref(null);
const costsLoading = ref(false);
async function loadCosts() {
  costsLoading.value = true;
  try {
    const r = await fetch("/api/admin/costs", { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (r.ok && d && Array.isArray(d.breakdown)) {
      costsData.value = { ...d, breakdown: d.breakdown.filter(asPlainObj) };
    } else dashboardError.value = errMsg(d, "Lỗi tải chi phí");
  } catch (e) {
    if (alive) dashboardError.value = e?.message || "Lỗi tải chi phí";
  } finally { if (alive) costsLoading.value = false; }
}

function exportCsv() {
  // Use fetch + blob để gửi auth header (download via <a> không gửi header tự nhiên)
  fetch("/api/admin/export-csv", { headers: authHeaders(), credentials: "include" })
    .then(async (r) => {
      if (!r.ok) {
        const d = asPlainObj(await readJsonSafe(r));
        throw new Error(errMsg(d, `Lỗi xuất CSV (${r.status})`));
      }
      const ct = (r.headers?.get?.("content-type") || "").toLowerCase();
      if (ct.includes("text/html")) throw new Error("Phản hồi CSV không hợp lệ (HTML).");
      return r.blob();
    })
    .then(blob => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `yi-users-${new Date().toISOString().slice(0,10)}.csv`;
      a.click();
      URL.revokeObjectURL(url);
    })
    .catch(e => alert(e?.message || "Lỗi xuất CSV"));
}

// ── Audit log ──────────────────────────────────────────────────────────────
const auditData = ref({ entries: [], total: 0 });
const auditLoading = ref(false);
const auditError = ref("");
const auditActionFilter = ref("");
const auditOffset = ref(0);
const auditLimit = ref(100);

async function loadAudit() {
  auditLoading.value = true; auditError.value = "";
  try {
    const qs = new URLSearchParams({
      action: auditActionFilter.value,
      limit: auditLimit.value,
      offset: auditOffset.value,
    });
    const r = await fetch(`/api/admin/audit-log?${qs}`, { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok) { auditError.value = errMsg(d, "Lỗi tải audit"); return; }
    if (!d || !Array.isArray(d.entries)) { auditError.value = "Phản hồi audit chưa hợp lệ"; return; }
    const validEntries = d.entries.filter(asPlainObj);
    const totalNum = Number(d.total);
    auditData.value = { ...d, entries: validEntries, total: Number.isFinite(totalNum) && totalNum >= 0 ? totalNum : validEntries.length };
  } catch (e) { if (alive) auditError.value = e?.message || String(e); }
  finally { if (alive) auditLoading.value = false; }
}

// ── VIP subscriptions ──────────────────────────────────────────────────────
const vipCatalog = ref([]);
const vipSubscriptions = ref([]);
const vipUsers = ref([]);
const vipLoading = ref(false);
const vipError = ref("");
const vipFilterFeature = ref("");
const vipSearch = ref("");

// Grant form modal state
const vipGrantOpen = ref(false);
const vipGrantSaving = ref(false);
const vipGrantError = ref("");
const vipGrantForm = ref({
  user_id: null,
  user_label: "",
  feature_id: "tu_vi_phe_menh_sau",
  tier: "vip1",
  enabled: true,
  expires_date: "",       // YYYY-MM-DD (UI) → convert to unix
  remaining_uses: "",     // empty = unlimited
  notes: "",
});

async function loadVipData() {
  vipLoading.value = true; vipError.value = "";
  try {
    const qs = new URLSearchParams();
    if (vipFilterFeature.value) qs.set("feature_id", vipFilterFeature.value);
    const [subRes, usrRes] = await Promise.all([
      fetch(`/api/admin/subscriptions?${qs}`, { headers: authHeaders(), credentials: "include" }),
      fetch("/api/admin/users-list-for-vip", { headers: authHeaders(), credentials: "include" }),
    ]);
    const subData = asPlainObj(await readJsonSafe(subRes));
    const usrData = asPlainObj(await readJsonSafe(usrRes));
    if (!alive) return;
    if (!subRes.ok) { vipError.value = errMsg(subData, "Lỗi tải subscriptions"); return; }
    if (!usrRes.ok) { vipError.value = errMsg(usrData, "Lỗi tải users"); return; }
    if (!subData || !usrData) { vipError.value = "Phản hồi VIP chưa hợp lệ"; return; }
    vipCatalog.value = Array.isArray(subData.catalog) ? subData.catalog.filter(asPlainObj) : [];
    vipSubscriptions.value = Array.isArray(subData.subscriptions) ? subData.subscriptions.filter(asPlainObj) : [];
    vipUsers.value = Array.isArray(usrData.users) ? usrData.users.filter(asPlainObj) : [];
  } catch (e) { if (alive) vipError.value = e?.message || String(e); }
  finally { if (alive) vipLoading.value = false; }
}

const vipSubscriptionsFiltered = computed(() => {
  const q = vipSearch.value.trim().toLowerCase();
  if (!q) return vipSubscriptions.value;
  return vipSubscriptions.value.filter(s =>
    (s.email || "").toLowerCase().includes(q) ||
    (s.display_name || "").toLowerCase().includes(q) ||
    String(s.user_id).includes(q),
  );
});

function vipFeatureName(featureId) {
  const f = vipCatalog.value.find(x => x.feature_id === featureId);
  return f ? f.name_vi : featureId;
}

function vipExpiryLabel(expiresAt) {
  if (!expiresAt) return "Không hết hạn";
  const now = Math.floor(Date.now() / 1000);
  const diff = expiresAt - now;
  if (diff < 0) return `⏰ Hết hạn ${fmtRelative(expiresAt)}`;
  if (diff < 86400) return `⚠️ Hết hạn trong ${Math.floor(diff / 3600)}h`;
  return new Date(expiresAt * 1000).toLocaleDateString("vi");
}

function vipStatusBadge(sub) {
  if (!sub.enabled) return { label: "Tắt", cls: "vip-badge-off" };
  const now = Math.floor(Date.now() / 1000);
  if (sub.expires_at && now > sub.expires_at) return { label: "Hết hạn", cls: "vip-badge-expired" };
  if (sub.remaining_uses !== null && sub.remaining_uses <= 0) return { label: "Hết lượt", cls: "vip-badge-expired" };
  return { label: "Đang bật", cls: "vip-badge-on" };
}

function openVipGrant(existing = null) {
  vipGrantError.value = "";
  if (existing) {
    vipGrantForm.value = {
      user_id: existing.user_id,
      user_label: `${existing.email} (${existing.display_name || "—"})`,
      feature_id: existing.feature_id,
      tier: existing.tier || "vip1",
      enabled: existing.enabled,
      expires_date: existing.expires_at
        ? new Date(existing.expires_at * 1000).toISOString().slice(0, 10)
        : "",
      remaining_uses: existing.remaining_uses != null ? String(existing.remaining_uses) : "",
      notes: existing.notes || "",
    };
  } else {
    vipGrantForm.value = {
      user_id: null, user_label: "",
      feature_id: vipCatalog.value[0]?.feature_id || "tu_vi_phe_menh_sau",
      tier: "vip1", enabled: true,
      expires_date: "", remaining_uses: "10", notes: "",
    };
  }
  vipGrantOpen.value = true;
}

function pickVipUser(u) {
  vipGrantForm.value.user_id = u.user_id;
  vipGrantForm.value.user_label = `${u.email} (${u.display_name || u.role || "—"})`;
}

async function saveVipGrant() {
  vipGrantError.value = "";
  if (!vipGrantForm.value.user_id) { vipGrantError.value = "Chọn user trước"; return; }
  if (!vipGrantForm.value.feature_id) { vipGrantError.value = "Chọn feature"; return; }
  let expires_at = null;
  if (vipGrantForm.value.expires_date) {
    expires_at = Math.floor(new Date(vipGrantForm.value.expires_date + "T23:59:59").getTime() / 1000);
  }
  let remaining_uses = null;
  if (vipGrantForm.value.remaining_uses !== "" && vipGrantForm.value.remaining_uses !== null) {
    const n = parseInt(vipGrantForm.value.remaining_uses, 10);
    if (Number.isFinite(n)) remaining_uses = n;
  }
  vipGrantSaving.value = true;
  try {
    const r = await fetch("/api/admin/subscriptions/grant", {
      method: "POST",
      headers: authHeaders(), credentials: "include",
      body: JSON.stringify({
        user_id: vipGrantForm.value.user_id,
        feature_id: vipGrantForm.value.feature_id,
        tier: vipGrantForm.value.tier,
        enabled: vipGrantForm.value.enabled,
        expires_at,
        remaining_uses,
        notes: vipGrantForm.value.notes || null,
      }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok || d?.status !== "ok") { vipGrantError.value = errMsg(d, typeof d?.error === "string" ? d.error : "Lỗi lưu"); return; }
    vipGrantOpen.value = false;
    await loadVipData();
  } catch (e) { if (alive) vipGrantError.value = e?.message || String(e); }
  finally { if (alive) vipGrantSaving.value = false; }
}

async function toggleVipSub(sub) {
  const payload = {
    user_id: sub.user_id,
    feature_id: sub.feature_id,
    tier: sub.tier || "vip1",
    enabled: !sub.enabled,
    expires_at: sub.expires_at || null,
    remaining_uses: sub.remaining_uses,
    notes: sub.notes || null,
  };
  try {
    const r = await fetch("/api/admin/subscriptions/grant", {
      method: "POST",
      headers: authHeaders(), credentials: "include",
      body: JSON.stringify(payload),
    });
    if (!alive) return;
    if (r.ok) await loadVipData();
    else {
      const d = asPlainObj(await readJsonSafe(r));
      if (alive) vipError.value = errMsg(d, `Lỗi cập nhật VIP (${r.status})`);
    }
  } catch (e) {
    if (alive) vipError.value = e?.message || "Lỗi cập nhật VIP";
  }
}

async function revokeVipSub(sub) {
  if (!confirm(`Tắt VIP "${vipFeatureName(sub.feature_id)}" của ${sub.email}?`)) return;
  try {
    const r = await fetch("/api/admin/subscriptions/revoke", {
      method: "POST",
      headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ user_id: sub.user_id, feature_id: sub.feature_id }),
    });
    if (!alive) return;
    if (r.ok) await loadVipData();
    else {
      const d = asPlainObj(await readJsonSafe(r));
      if (alive) vipError.value = errMsg(d, `Lỗi thu hồi VIP (${r.status})`);
    }
  } catch (e) {
    if (alive) vipError.value = e?.message || "Lỗi thu hồi VIP";
  }
}

// ── Init based on tab ──────────────────────────────────────────────────────
// ── Xu / Doanh thu (monetization) ──
const xuOverview = ref(null);
const xuTx = ref([]);
const xuTabLoading = ref(false);
const promoCodes = ref([]);
const promoForm = ref({ code: "", xu: 50, campaign: "", per_user_once: true, max_total: null });
const promoMsg = ref("");
const promoBusy = ref(false);
function isValidXuOverview(o) {
  return Boolean(
    o &&
      o.status === "ok" &&
      asPlainObj(o.by_category) &&
      typeof o.xu_vnd === "number" &&
      Number.isFinite(o.xu_vnd) &&
      asPlainObj(o.fees),
  );
}
async function loadXuTab() {
  xuTabLoading.value = true;
  promoMsg.value = "";
  try {
    const [oRes, tRes, pRes] = await Promise.all([
      fetch("/api/admin/xu/overview", { headers: authHeaders(), credentials: "include" }),
      fetch("/api/admin/xu/transactions?limit=80", { headers: authHeaders(), credentials: "include" }),
      fetch("/api/admin/promo/codes", { headers: authHeaders(), credentials: "include" }),
    ]);
    const [o, t, p] = await Promise.all([readJsonSafe(oRes), readJsonSafe(tRes), readJsonSafe(pRes)]);
    if (!alive) return;
    const oObj = asPlainObj(o);
    const tObj = asPlainObj(t);
    const pObj = asPlainObj(p);
    const oOk = oRes.ok && isValidXuOverview(oObj);
    const tOk = tRes.ok && tObj?.status === "ok" && Array.isArray(tObj.transactions);
    const pOk = pRes.ok && pObj?.status === "ok" && Array.isArray(pObj.codes);
    if (oOk) xuOverview.value = oObj;
    if (tOk) xuTx.value = tObj.transactions.filter(asPlainObj);
    if (pOk) promoCodes.value = pObj.codes.filter(asPlainObj);
    if (!oOk || !tOk || !pOk) {
      promoMsg.value = "Một phần dữ liệu Xu chưa tải được — vui lòng thử lại.";
    }
  } catch (e) {
    if (alive) promoMsg.value = String(e?.message || e);
  } finally { if (alive) xuTabLoading.value = false; }
}
async function createPromo() {
  const f = promoForm.value;
  if (!f.code.trim() || !f.xu) { promoMsg.value = "Cần mã + số xu."; return; }
  promoBusy.value = true; promoMsg.value = "";
  try {
    const r = await fetch("/api/admin/promo/codes", {
      method: "POST", headers: authHeaders(), credentials: "include",
      body: JSON.stringify({ code: f.code.trim(), xu: f.xu, campaign: f.campaign.trim(),
        per_user_once: f.per_user_once, max_total: f.max_total || null }),
    });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (!r.ok) { promoMsg.value = errMsg(d, `Lỗi ${r.status}`); return; }
    const created = asPlainObj(d?.code);
    if (!created || typeof created.code !== "string" || !created.code || typeof created.xu !== "number" || !Number.isFinite(created.xu)) { promoMsg.value = "Phản hồi tạo mã chưa hợp lệ."; return; }
    promoMsg.value = `Đã tạo mã ${created.code} (+${created.xu} xu).`;
    promoForm.value = { code: "", xu: 50, campaign: "", per_user_once: true, max_total: null };
    await loadXuTab();
  } catch (e) { if (alive) promoMsg.value = String(e?.message || e); }
  finally { if (alive) promoBusy.value = false; }
}
async function togglePromo(code) {
  try {
    const r = await fetch(`/api/admin/promo/codes/${encodeURIComponent(code)}/toggle`, {
      method: "POST", headers: authHeaders(), credentials: "include" });
    if (!alive) return;
    if (!r.ok) {
      const d = asPlainObj(await readJsonSafe(r));
      if (alive) promoMsg.value = errMsg(d, `Lỗi cập nhật mã (${r.status})`);
      return;
    }
    await loadXuTab();
  } catch (e) { if (alive) promoMsg.value = String(e?.message || e); }
}
const XU_CAT_LABEL = {
  topup: "💳 Nạp (IAP/AppChat)", council: "⚖️ Hội Đồng", giao_duyen: "💞 Giao duyên",
  quick: "💭 Hỏi nhanh", daily_bonus: "🎁 Thưởng", admin: "🛠️ Admin chỉnh",
  refund: "↩️ Hoàn", spend_other: "• Khác",
};
function xuCatLabel(c) { return Object.hasOwn(XU_CAT_LABEL, c) ? XU_CAT_LABEL[c] : c; }

// ── Nhật ký hỏi-đáp (hoạt động user) ──
const activity = ref([]);
const activityMethod = ref("");
const activityLoading = ref(false);
const activityDetail = ref(null);
const METHOD_LABEL = {
  hermes_council: "⚖️ Hội Đồng", hermes_quick: "💭 Hỏi nhanh",
  cross_paradigm_couple_sync: "💞 So đôi", cross_paradigm_hon_nhan: "💞 Hôn nhân",
  mai_hoa: "🌸 Mai Hoa", bat_tu: "🎋 Bát Tự", tu_vi: "🌌 Tử Vi", chieu_dom: "🪞 Chiếu Đởm",
};
function methodLabel(m) { return Object.hasOwn(METHOD_LABEL, m) ? METHOD_LABEL[m] : m; }
async function loadActivity() {
  activityLoading.value = true; activityDetail.value = null;
  try {
    const qs = new URLSearchParams({ limit: "60" });
    if (activityMethod.value) qs.set("method", activityMethod.value);
    const r = await fetch(`/api/admin/activity?${qs}`, { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (r.ok && d?.status === "ok" && Array.isArray(d.activity)) activity.value = d.activity.filter(asPlainObj);
  } catch { /* ignore */ }
  finally { if (alive) activityLoading.value = false; }
}
async function viewActivity(id) {
  if (activityDetail.value && activityDetail.value.id === id) { activityDetail.value = null; return; }
  try {
    const r = await fetch(`/api/admin/activity/${encodeURIComponent(id)}`, { headers: authHeaders(), credentials: "include" });
    const d = asPlainObj(await readJsonSafe(r));
    if (!alive) return;
    if (r.ok && d?.status === "ok") activityDetail.value = d;
  } catch { /* ignore */ }
}

watch(subTab, (newTab) => {
  if (newTab === "dashboard" && !dashboardData.value) loadDashboard();
  if (newTab === "users" && !usersData.value.users.length) loadUsers();
  if (newTab === "audit" && !auditData.value.entries.length) loadAudit();
  if (newTab === "vip" && !vipSubscriptions.value.length && !vipCatalog.value.length) loadVipData();
  if (newTab === "xu" && !xuOverview.value) loadXuTab();
  if (newTab === "activity" && !activity.value.length) loadActivity();
}, { immediate: false });

onMounted(() => {
  if (!isOwner.value) return;
  if (subTab.value === "users") loadUsers();
  else if (subTab.value === "audit") loadAudit();
  else if (subTab.value === "vip") loadVipData();
  else if (subTab.value === "xu") loadXuTab();
  else if (subTab.value === "activity") loadActivity();
  else if (subTab.value !== "buoc") loadDashboard();
});

// Format helpers
function fmtTime(ts) {
  if (!ts) return "—";
  return new Date(ts * 1000).toLocaleString("vi", { dateStyle: "short", timeStyle: "short" });
}
function fmtRelative(ts) {
  if (!ts) return "—";
  const diff = Date.now() / 1000 - ts;
  if (diff < 60) return `${Math.floor(diff)}s trước`;
  if (diff < 3600) return `${Math.floor(diff / 60)}p trước`;
  if (diff < 86400) return `${Math.floor(diff / 3600)}h trước`;
  return `${Math.floor(diff / 86400)}d trước`;
}
const actionIcon = {
  login_ok: "🔓", login_fail: "🚫", signup: "✨", logout: "👋",
  change_password: "🔐", setup_profile: "👤",
  admin_set_role: "👑", admin_reset_pwd: "🔑", admin_delete_user: "🗑",
  admin_update_user: "✏️",
};
</script>

<template>
  <div v-if="!isOwner" class="ap-no-access">
    <h2>Khu vực dành riêng cho quản trị viên</h2>
    <p>Tài khoản hiện tại không có quyền truy cập khu vực quản trị.</p>
  </div>

  <div v-else class="ap-wrap">
    <header class="ap-head">
      <h2>Bảng điều khiển quản trị</h2>
      <p>Quản lý người dùng · nhật ký kiểm toán · cấu hình hệ thống</p>
    </header>

    <nav class="ap-sub-tabs">
      <button :class="{ active: subTab === 'dashboard' }" @click="subTab = 'dashboard'">Tổng quan</button>
      <button :class="{ active: subTab === 'users' }" @click="subTab = 'users'">Người dùng</button>
      <button :class="{ active: subTab === 'audit' }" @click="subTab = 'audit'">Nhật ký</button>
      <button :class="{ active: subTab === 'vip' }" @click="subTab = 'vip'">Gói VIP (lưu trữ)</button>
      <button :class="{ active: subTab === 'xu' }" @click="subTab = 'xu'">Doanh thu / Xu</button>
      <button :class="{ active: subTab === 'activity' }" @click="subTab = 'activity'">Hỏi đáp</button>
      <button :class="{ active: subTab === 'buoc' }" @click="subTab = 'buoc'">Khách dừng ở đâu</button>
    </nav>

    <BuocDiPanel v-if="subTab === 'buoc'" class="ap-section" :headers="authHeaders()" />

    <!-- ─── DASHBOARD ─────────────────────────────────────────────────────── -->
    <section v-if="subTab === 'dashboard'" class="ap-section">
      <button class="ap-refresh" @click="loadDashboard" :disabled="dashboardLoading">
        {{ dashboardLoading ? "Đang tải…" : "Làm mới" }}
      </button>
      <p v-if="dashboardError" class="ap-error" role="alert">{{ dashboardError }}</p>

      <div v-if="dashboardData" class="ap-kpi-grid">
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.total_users }}</span><span class="ap-kpi-l">Người dùng</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.signups_30d }}</span><span class="ap-kpi-l">Đăng ký 30 ngày</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.signups_7d }}</span><span class="ap-kpi-l">Đăng ký 7 ngày</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.active_7d }}</span><span class="ap-kpi-l">Hoạt động 7 ngày</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.total_persons }}</span><span class="ap-kpi-l">Hồ sơ lá số</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.kpis.total_castings }}</span><span class="ap-kpi-l">Lượt gieo quẻ</span></div>
        <div class="ap-kpi"><span class="ap-kpi-v">{{ dashboardData.disk_usage_mb }} MB</span><span class="ap-kpi-l">Bộ nhớ đệm ổ đĩa</span></div>
        <div class="ap-kpi" :class="{ warn: dashboardData.kpis.failed_logins_7d > 5 }">
          <span class="ap-kpi-v">{{ dashboardData.kpis.failed_logins_7d }}</span>
          <span class="ap-kpi-l">Login fail 7 ngày</span>
        </div>
        <div class="ap-kpi" :class="{ warn: dashboardData.kpis.suspended_users > 0 }">
          <span class="ap-kpi-v">{{ dashboardData.kpis.suspended_users || 0 }}</span>
          <span class="ap-kpi-l">Đang khoá</span>
        </div>
      </div>

      <!-- Cost summary -->
      <div class="ap-card">
        <h3>
          💰 Chi phí DeepSeek (lifetime)
          <button class="ap-btn-mini" @click="loadCosts">{{ costsLoading ? "⏳" : "↻" }}</button>
        </h3>
        <p v-if="!costsData" class="ap-empty">Bấm ↻ để load (scan disk có thể mất 1-2s)</p>
        <div v-else>
          <p><b>Tổng: ${{ Number(costsData.total_cost_usd || 0).toFixed(4) }}</b> · {{ costsData.total_files_scanned }} files</p>
          <table class="ap-table">
            <thead><tr><th>Người dùng</th><th>Chi phí (USD)</th><th>Tệp</th></tr></thead>
            <tbody>
              <tr v-for="b in costsData.breakdown.slice(0, 10)" :key="b.user_id">
                <td>{{ b.email }}</td>
                <td>${{ Number(b.cost_usd || 0).toFixed(4) }}</td>
                <td>{{ b.files_count }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div v-if="trendChart" class="ap-card">
        <h3>📈 Signup trend — 30 ngày qua</h3>
        <svg :width="trendChart.W" :height="trendChart.H" viewBox="0 0 540 70" preserveAspectRatio="none">
          <polyline :points="trendChart.poly" fill="none" stroke="#f59e0b" stroke-width="2" />
          <circle v-for="(p, i) in trendChart.points" :key="i"
                  :cx="p[0]" :cy="p[1]" r="2.5" fill="var(--read-han)">
            <title>{{ p[2].label }}: {{ p[2].count }} signup</title>
          </circle>
        </svg>
        <small class="ap-trend-axis">Hôm nay ← → 30 ngày trước · max/day: {{ trendChart.max }}</small>
      </div>

      <div v-if="dashboardData?.top_users?.length" class="ap-card">
        <h3>🏆 Top users by castings</h3>
        <table class="ap-table">
          <thead><tr><th>Email</th><th>Vai trò</th><th>Lượt gieo</th><th>Hồ sơ</th><th>Đăng nhập gần nhất</th></tr></thead>
          <tbody>
            <tr v-for="u in dashboardData.top_users" :key="u.user_id">
              <td>{{ u.email }}</td>
              <td><span class="ap-role-pill" :class="u.role">{{ u.role }}</span></td>
              <td>{{ u.castings_count }}</td>
              <td>{{ u.persons_count }}</td>
              <td>{{ fmtRelative(u.last_login_at) }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <!-- ─── USERS ─────────────────────────────────────────────────────────── -->
    <section v-if="subTab === 'users'" class="ap-section">
      <form v-if="showCreateUser" class="ap-create-form" @submit.prevent="submitCreateUser">
        <h3>Tạo tài khoản mới</h3>
        <div class="ap-create-grid">
          <label>Email
            <input v-model="newUserForm.email" type="email" required placeholder="email@example.com" />
          </label>
          <label>Tên hiển thị
            <input v-model="newUserForm.display_name" type="text" placeholder="Họ tên" />
          </label>
          <label>Mật khẩu (≥ 8 ký tự)
            <input v-model="newUserForm.password" type="password" minlength="8" required autocomplete="new-password" />
          </label>
          <label>Vai trò
            <select v-model="newUserForm.role">
              <option value="user">Thành viên</option>
            </select>
          </label>
        </div>
        <small>Tài khoản mới luôn khởi tạo ở vai trò Thành viên. Để nâng quyền Chủ hệ thống, dùng mục sửa vai trò tài khoản trong danh sách.</small>
        <p v-if="newUserError" class="ap-error" role="alert">{{ newUserError }}</p>
        <p v-if="newUserSuccess" class="ap-ok">{{ newUserSuccess }}</p>
        <button type="submit" class="ap-btn-create" :disabled="newUserBusy">
          {{ newUserBusy ? "Đang tạo…" : "Xác nhận tạo tài khoản" }}
        </button>
      </form>
      <div class="ap-toolbar">
        <button type="button" class="ap-btn-create" @click="showCreateUser = !showCreateUser">
          {{ showCreateUser ? "Đóng form tạo tài khoản" : "+ Tạo tài khoản mới" }}
        </button>
        <input v-model="userSearch" placeholder="Tìm email / tên…"
               @input="userOffset = 0; loadUsers()" />
        <select v-model="userRoleFilter" @change="userOffset = 0; loadUsers()">
          <option value="">Tất cả vai trò</option>
          <option value="owner">Chủ hệ thống</option>
          <option value="user">Thành viên</option>
        </select>
        <select v-model="userStatusFilter" @change="userOffset = 0; loadUsers()">
          <option value="">Tất cả trạng thái</option>
          <option value="active">Hoạt động</option>
          <option value="suspended">Đã khoá</option>
          <option value="inactive_30d">Chưa đăng nhập &gt; 30 ngày</option>
        </select>
        <input v-model="userBirthYear" type="number" placeholder="Năm sinh (1990)"
               style="width: 130px" @input="userOffset = 0; loadUsers()" />
        <select v-model="userSort" @change="loadUsers">
          <option value="created_at_desc">Mới nhất</option>
          <option value="created_at_asc">Cũ nhất</option>
          <option value="last_login_desc">Đăng nhập gần đây</option>
          <option value="email_asc">Email A–Z</option>
          <option value="castings_desc">Nhiều lượt gieo</option>
        </select>
        <button class="ap-btn-ghost" @click="loadUsers">🔄</button>
        <button class="ap-btn-ghost" @click="exportCsv">📥 CSV</button>
      </div>

      <!-- Bulk action bar — hiện khi có chọn -->
      <div v-if="selectedUserIds.size > 0" class="ap-bulk-bar">
        <span><b>{{ selectedUserIds.size }}</b> user đã chọn</span>
        <select v-model="bulkAction">
          <option value="clear_cache">🧹 Xoá cache</option>
          <option value="suspend">🚫 Tạm khoá</option>
          <option value="unsuspend">🔓 Mở khoá</option>
          <option value="reset_password">Đặt lại mật khẩu</option>
          <option value="delete">🗑 Xoá vĩnh viễn</option>
        </select>
        <button class="ap-btn-warn" @click="runBulkAction" :disabled="bulkBusy">
          {{ bulkBusy ? "⏳ Đang chạy..." : "▶ Thực hiện" }}
        </button>
        <button class="ap-btn-ghost" @click="clearSelection">Bỏ chọn</button>
      </div>

      <p v-if="usersError" class="ap-error" role="alert">{{ usersError }}</p>
      <p class="ap-meta">{{ usersData.total }} users tổng cộng</p>

      <table class="ap-table ap-table-clickable">
        <thead>
          <tr>
            <th><button class="ap-btn-mini" @click="selectAllVisible" title="Chọn tất cả trang này">☑</button></th>
            <th>#</th><th>Email</th><th>Tên</th><th>Vai trò</th><th>TT</th>
            <th>Lượt gieo</th><th>Hồ sơ</th><th>Đăng nhập gần nhất</th><th>Thao tác</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in usersData.users" :key="u.user_id"
              :class="{ selected: selectedUserId === u.user_id, must_change: u.must_change_password, suspended: u.is_suspended }">
            <td><input type="checkbox" :checked="selectedUserIds.has(u.user_id)" @change="toggleUserSelect(u.user_id)" /></td>
            <td>{{ u.user_id }}</td>
            <td>
              <a href="#" @click.prevent="openUserDetail(u.user_id)">{{ u.email }}</a>
              <span v-if="u.must_change_password" class="ap-flag" title="Phải đổi mật khẩu">⚠️</span>
            </td>
            <td>{{ u.display_name }}</td>
            <td><span class="ap-role-pill" :class="u.role">{{ u.role === 'owner' ? '👑' : 'U' }}</span></td>
            <td>
              <span v-if="u.is_suspended" class="ap-status-pill suspended" :title="u.suspend_reason">🚫 Khoá</span>
              <span v-else class="ap-status-pill active">✓</span>
            </td>
            <td>{{ u.castings_count }}</td>
            <td>{{ u.persons_count }}</td>
            <td><small>{{ fmtRelative(u.last_login_at) }}</small></td>
            <td class="ap-actions">
              <button class="ap-btn-sm" @click="rerunPipeline(u)" title="Chạy lại 4 phép phân tích">🔁</button>
              <button class="ap-btn-sm" @click="viewUserPdf(u)" title="Tải PDF lá số của user">📄</button>
              <button class="ap-btn-sm" @click="clearUserCache(u)" title="Xoá cache">🧹</button>
              <button class="ap-btn-sm" :class="u.is_suspended ? 'ap-btn-ok' : 'ap-btn-warn'"
                      @click="toggleSuspend(u)" :title="u.is_suspended ? 'Mở khoá' : 'Khoá'">
                {{ u.is_suspended ? '🔓' : '🚫' }}
              </button>
              <button class="ap-btn-sm" @click="toggleRole(u)" title="Toggle role">
                {{ u.role === 'owner' ? '👤' : '👑' }}
              </button>
              <button class="ap-btn-sm" @click="resetPassword(u)" title="Reset password">🔑</button>
              <button class="ap-btn-sm ap-btn-danger" @click="deleteUser(u)" title="Xoá">🗑</button>
            </td>
          </tr>
        </tbody>
      </table>

      <!-- Pagination -->
      <div v-if="usersData.total > userLimit" class="ap-pagination">
        <button :disabled="userOffset === 0" @click="userOffset = Math.max(0, userOffset - userLimit); loadUsers()">◀</button>
        <span>{{ userOffset + 1 }} - {{ Math.min(userOffset + userLimit, usersData.total) }} / {{ usersData.total }}</span>
        <button :disabled="userOffset + userLimit >= usersData.total"
                @click="userOffset += userLimit; loadUsers()">▶</button>
      </div>

      <!-- User detail drawer -->
      <Teleport to="body">
        <div v-if="selectedUserId" class="ap-drawer-backdrop" @click.self="closeUserDetail">
          <div class="ap-drawer">
            <button type="button" class="ap-drawer-close" aria-label="Đóng" @click="closeUserDetail">✕</button>
            <div v-if="userDetailLoading" class="ap-loading">Đang tải...</div>
            <div v-else-if="userDetail">
              <h3>
                {{ userDetail.user.email }}
                <span v-if="userDetail.user.is_suspended" class="ap-status-pill suspended">🚫 Khoá</span>
              </h3>
              <div class="ap-detail-grid">
                <div><span>Mã người dùng</span><b>{{ userDetail.user.user_id }}</b></div>
                <div><span>Tên</span><b>{{ userDetail.user.display_name }}</b></div>
                <div><span>Vai trò</span><b>{{ userDetail.user.role }}</b></div>
                <div><span>Tạo lúc</span><b>{{ fmtTime(userDetail.user.created_at) }}</b></div>
                <div><span>Đăng nhập gần nhất</span><b>{{ fmtRelative(userDetail.user.last_login_at) }}</b></div>
                <div><span>Phải đổi mật khẩu</span><b>{{ userDetail.user.must_change_password ? 'Có' : 'Không' }}</b></div>
                <div><span>Bộ nhớ đệm</span><b>{{ userDetail.cache_size_mb }} MB</b></div>
                <div><span>Chi phí tích luỹ</span><b>${{ Number(userDetail.total_cost_usd || 0).toFixed(4) }}</b></div>
                <div><span>Tổng lượt gieo</span><b>{{ userDetail.castings_total }}</b></div>
                <div v-if="userDetail.user.is_suspended" class="ap-suspend-info">
                  <span>Lý do khoá</span><b>{{ userDetail.user.suspend_reason || '—' }}</b>
                </div>
              </div>

              <div class="ap-quick-actions">
                <button class="ap-btn-warn" @click="rerunPipeline(userDetail.user)">Chạy lại quy trình</button>
                <button class="ap-btn-ghost" @click="viewUserPdf(userDetail.user)">Tải PDF</button>
                <button class="ap-btn-ghost" @click="clearUserCache(userDetail.user)">Xoá bộ nhớ đệm</button>
                <button class="ap-btn-warn" @click="toggleSuspend(userDetail.user)">
                  {{ userDetail.user.is_suspended ? '🔓 Mở khoá' : '🚫 Khoá' }}
                </button>
              </div>

              <h4>🪙 Ví Xu — số dư <b>{{ userDetail.xu?.balance ?? 0 }}</b> xu</h4>
              <div class="ap-xu-adjust">
                <input type="number" v-model.number="xuDelta" placeholder="± xu (vd 50 / -20)" class="ap-xu-in" />
                <input v-model="xuReason" placeholder="Lý do (bắt buộc — audit)" class="ap-xu-in ap-xu-reason" />
                <button class="ap-btn-warn" :disabled="xuBusy || !xuDelta" @click="adjustXu(userDetail.user.user_id)">
                  {{ xuBusy ? '…' : 'Cộng/Trừ xu' }}
                </button>
              </div>
              <p v-if="xuMsg" class="ap-xu-msg">{{ xuMsg }}</p>
              <details v-if="userDetail.xu?.ledger?.length" class="ap-xu-ledger">
                <summary>Lịch sử xu ({{ userDetail.xu.ledger.length }})</summary>
                <ul class="ap-list">
                  <li v-for="(l,i) in userDetail.xu.ledger" :key="i">
                    <strong :class="l.delta >= 0 ? 'xu-plus' : 'xu-minus'">{{ l.delta >= 0 ? '+' : '' }}{{ l.delta }}</strong>
                    <small>→ {{ l.balance_after }} · {{ l.reason }} · {{ fmtTime(l.ts) }}</small>
                  </li>
                </ul>
              </details>

              <h4>👥 Persons ({{ userDetail.persons.length }})</h4>
              <ul class="ap-list">
                <li v-for="p in userDetail.persons" :key="p.id">
                  <strong>{{ p.name }}</strong>
                  <small>({{ p.relationship }}) · {{ p.gender }} · sinh {{ p.birth_datetime_local }}</small>
                </li>
                <li v-if="!userDetail.persons.length" class="ap-empty">Chưa có person nào</li>
              </ul>

              <h4>🎴 Gieo quẻ gần đây ({{ userDetail.recent_castings.length }})</h4>
              <ul class="ap-list">
                <li v-for="c in userDetail.recent_castings" :key="c.id">
                  <span class="ap-method">{{ c.method }}</span>
                  <small>{{ c.question || '(không có câu hỏi)' }} · {{ fmtRelative(c.created_at) }}</small>
                  <span v-if="c.verdict" class="ap-verdict">{{ c.verdict }}</span>
                </li>
                <li v-if="!userDetail.recent_castings.length" class="ap-empty">Chưa có gieo quẻ nào</li>
              </ul>
            </div>
          </div>
        </div>
      </Teleport>
    </section>

    <!-- ─── AUDIT LOG ─────────────────────────────────────────────────────── -->
    <section v-if="subTab === 'audit'" class="ap-section">
      <div class="ap-toolbar">
        <select v-model="auditActionFilter" @change="auditOffset = 0; loadAudit()">
          <option value="">Tất cả action</option>
          <option value="login_ok">✓ Login</option>
          <option value="login_fail">✗ Login fail</option>
          <option value="signup">+ Signup</option>
          <option value="logout">Logout</option>
          <option value="change_password">Đổi password</option>
          <option value="setup_profile">Setup profile</option>
          <option value="admin_reset_pwd">Admin: reset pwd</option>
          <option value="admin_update_user">Admin: update user</option>
          <option value="admin_delete_user">Admin: delete user</option>
        </select>
        <button class="ap-btn-ghost" @click="loadAudit">🔄</button>
      </div>

      <p v-if="auditError" class="ap-error" role="alert">{{ auditError }}</p>
      <p class="ap-meta">{{ auditData.total }} entries</p>

      <table class="ap-table">
        <thead>
          <tr><th></th><th>Thời gian</th><th>Hành động</th><th>Email</th><th>Mã ND</th><th>IP</th><th>Chi tiết</th></tr>
        </thead>
        <tbody>
          <tr v-for="e in auditData.entries" :key="e.id">
            <td>{{ Object.hasOwn(actionIcon, e.action) ? actionIcon[e.action] : '·' }}</td>
            <td><small>{{ fmtTime(e.created_at) }}</small></td>
            <td>{{ e.action }}</td>
            <td>{{ e.target_email || '—' }}</td>
            <td>{{ e.user_id || e.actor_user_id || '—' }}</td>
            <td><small>{{ e.ip_address || '—' }}</small></td>
            <td><small class="ap-truncate">{{ e.details ? JSON.stringify(e.details) : '' }}</small></td>
          </tr>
        </tbody>
      </table>

      <div v-if="auditData.total > auditLimit" class="ap-pagination">
        <button :disabled="auditOffset === 0" @click="auditOffset = Math.max(0, auditOffset - auditLimit); loadAudit()">◀</button>
        <span>{{ auditOffset + 1 }} - {{ Math.min(auditOffset + auditLimit, auditData.total) }} / {{ auditData.total }}</span>
        <button :disabled="auditOffset + auditLimit >= auditData.total"
                @click="auditOffset += auditLimit; loadAudit()">▶</button>
      </div>
    </section>

    <!-- ─── VIP / SUBSCRIPTIONS ───────────────────────────────────────────── -->
    <section v-if="subTab === 'vip'" class="ap-section">
      <p class="ap-vip-legacy">
        🗄 <b>Gói VIP đã ngừng dùng</b> (2026-07-27) — hệ thống chỉ còn <b>MỘT loại tiền: XU</b>.
        Bảng dưới giữ lại để <b>tra cứu lịch sử</b>; cấp gói ở đây <b>không còn tác dụng</b>.
        Muốn cho user dùng dịch vụ → sang tab <b>💰 Doanh thu / Xu</b> (hoặc Users → Ví Xu) để <b>cấp xu</b>.
      </p>
      <div class="ap-toolbar">
        <select v-model="vipFilterFeature" @change="loadVipData()">
          <option value="">Tất cả feature</option>
          <option v-for="f in vipCatalog" :key="f.feature_id" :value="f.feature_id">
            {{ f.name_vi }}
          </option>
        </select>
        <input v-model="vipSearch" type="search" placeholder="🔎 email / tên / user_id" />
        <button class="ap-btn-primary" @click="openVipGrant(null)">➕ Cấp VIP mới</button>
        <button class="ap-btn-ghost" @click="loadVipData">🔄</button>
      </div>

      <p v-if="vipError" class="ap-error" role="alert">{{ vipError }}</p>
      <p v-if="vipLoading" class="ap-loading">⏳ Đang tải…</p>

      <!-- Feature catalog summary -->
      <div class="vip-catalog">
        <h4>📚 Catalog tính năng VIP</h4>
        <ul>
          <li v-for="f in vipCatalog" :key="f.feature_id">
            <strong>{{ f.name_vi }}</strong>
            <span class="vip-meta">tier: {{ f.tier_required }} · ~${{ f.cost_estimate_usd }}/lần · ~{{ f.approx_duration_sec }}s</span>
            <br/><small>{{ f.description }}</small>
          </li>
        </ul>
      </div>

      <p class="ap-meta">{{ vipSubscriptionsFiltered.length }} / {{ vipSubscriptions.length }} subscriptions</p>

      <table class="ap-table vip-table">
        <thead>
          <tr>
            <th>Người dùng</th>
            <th>Tính năng</th>
            <th>Hạng</th>
            <th>Trạng thái</th>
            <th>Lượt còn / đã dùng</th>
            <th>Hết hạn</th>
            <th>Cấp lúc</th>
            <th>Hành động</th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="!vipSubscriptionsFiltered.length && !vipLoading">
            <td colspan="8" class="vip-empty">Chưa có subscription nào. Bấm "➕ Cấp VIP mới" để bắt đầu.</td>
          </tr>
          <tr v-for="s in vipSubscriptionsFiltered" :key="s.user_id + '_' + s.feature_id">
            <td>
              <div><strong>{{ s.email }}</strong></div>
              <small>{{ s.display_name || '—' }} · #{{ s.user_id }}</small>
            </td>
            <td><small>{{ vipFeatureName(s.feature_id) }}</small></td>
            <td><span class="vip-tier">{{ s.tier }}</span></td>
            <td>
              <span class="vip-badge" :class="vipStatusBadge(s).cls">
                {{ vipStatusBadge(s).label }}
              </span>
            </td>
            <td>
              <span v-if="s.remaining_uses === null">∞ / {{ s.total_uses }}</span>
              <span v-else>{{ s.remaining_uses }} / {{ s.total_uses }}</span>
            </td>
            <td><small>{{ vipExpiryLabel(s.expires_at) }}</small></td>
            <td><small>{{ fmtTime(s.granted_at) }}</small></td>
            <td class="vip-actions">
              <button class="ap-btn-tiny" @click="toggleVipSub(s)" :title="s.enabled ? 'Tắt' : 'Bật'">
                {{ s.enabled ? '⏸ Tắt' : '▶ Bật' }}
              </button>
              <button class="ap-btn-tiny" @click="openVipGrant(s)" title="Chỉnh sửa">✏️</button>
              <button class="ap-btn-tiny ap-btn-danger" @click="revokeVipSub(s)" title="Thu hồi">🗑</button>
            </td>
          </tr>
        </tbody>
      </table>
    </section>

    <!-- ─── 💰 DOANH THU / XU (monetization, đồng bộ AppChat) ──────────────── -->
    <section v-if="subTab === 'xu'" class="ap-section">
      <p v-if="!xuTabLoading && promoMsg" class="ap-xu-msg">{{ promoMsg }}</p>
      <div v-if="xuTabLoading" class="ap-loading">Đang tải doanh thu…</div>
      <template v-else-if="xuOverview">
        <div class="ap-xu-cards">
          <div class="ap-xu-card revenue">
            <span class="ap-xu-num">{{ (xuOverview.revenue_vnd || 0).toLocaleString('vi-VN') }}₫</span>
            <span class="ap-xu-lbl">Doanh thu nạp · {{ xuOverview.revenue_xu }} xu (IAP/AppChat)</span>
          </div>
          <div class="ap-xu-card">
            <span class="ap-xu-num">{{ xuOverview.circulating }}</span>
            <span class="ap-xu-lbl">Xu lưu hành · {{ xuOverview.n_wallets }} ví</span>
          </div>
          <div class="ap-xu-card">
            <span class="ap-xu-num">{{ xuOverview.spent_total }}</span>
            <span class="ap-xu-lbl">Xu đã tiêu (thu phí)</span>
          </div>
          <div class="ap-xu-card">
            <span class="ap-xu-num">{{ xuOverview.bonus_given_xu }}</span>
            <span class="ap-xu-lbl">Xu thưởng đã phát</span>
          </div>
        </div>

        <h4>💸 Xu tiêu theo hoạt động</h4>
        <ul class="ap-list">
          <li v-for="cat in ['council','giao_duyen','quick','spend_other']" :key="cat">
            <template v-if="xuOverview.by_category[cat] && xuOverview.by_category[cat].spent">
              <strong>{{ xuCatLabel(cat) }}</strong>
              <small>{{ xuOverview.by_category[cat].spent }} xu · {{ xuOverview.by_category[cat].n }} lượt</small>
            </template>
          </li>
        </ul>

        <h4>🏷️ Cấu trúc phí (1 xu = {{ xuOverview.xu_vnd.toLocaleString('vi-VN') }}₫ · đồng bộ AppChat)</h4>
        <div class="ap-xu-fees">
          <span class="ap-fee">Hỏi nhanh {{ xuOverview.fees.quick }} xu (free {{ xuOverview.fees.free_quick_per_day }}/ngày)</span>
          <span class="ap-fee">Hội Đồng {{ xuOverview.fees.council }} xu</span>
          <span class="ap-fee">Giao duyên {{ xuOverview.fees.giao_duyen }} xu</span>
          <span class="ap-fee">Luận sâu {{ xuOverview.fees.deep }} xu</span>
          <span class="ap-fee">Thưởng {{ xuOverview.fees.daily_bonus }} xu/ngày × {{ xuOverview.fees.welcome_days }}n</span>
        </div>

        <h4>📒 Sổ giao dịch toàn hệ ({{ xuTx.length }}) <button class="ap-btn-ghost ap-refresh" @click="loadXuTab">🔄</button></h4>
        <table class="ap-xu-tx">
          <thead><tr><th>Khi</th><th>User</th><th>Hoạt động</th><th>Δ xu</th><th>Số dư</th></tr></thead>
          <tbody>
            <tr v-for="(t,i) in xuTx" :key="i">
              <td><small>{{ fmtTime(t.ts) }}</small></td>
              <td><small>{{ t.email || ('#'+t.user_id) }}</small></td>
              <td><small>{{ xuCatLabel(t.cat) }}</small></td>
              <td><strong :class="t.delta >= 0 ? 'xu-plus' : 'xu-minus'">{{ t.delta >= 0 ? '+' : '' }}{{ t.delta }}</strong></td>
              <td><small>{{ t.balance_after }}</small></td>
            </tr>
            <tr v-if="!xuTx.length"><td colspan="5" class="ap-empty">Chưa có giao dịch</td></tr>
          </tbody>
        </table>

        <h4>🎟️ Mã khuyến mãi — chiến dịch tặng xu</h4>
        <div class="ap-promo-create">
          <input v-model="promoForm.code" placeholder="MÃ (vd OZFREIGHT)" class="ap-xu-in" style="width:160px" />
          <input type="number" v-model.number="promoForm.xu" placeholder="xu" class="ap-xu-in" style="width:80px" />
          <input v-model="promoForm.campaign" placeholder="Tên chiến dịch" class="ap-xu-in" style="flex:1;min-width:140px" />
          <label class="ap-promo-once"><input type="checkbox" v-model="promoForm.per_user_once" /> 1 lần/user</label>
          <input type="number" v-model.number="promoForm.max_total" placeholder="Cap (∞)" class="ap-xu-in" style="width:90px" />
          <button class="ap-btn-warn" :disabled="promoBusy" @click="createPromo">Tạo mã</button>
        </div>
        <table class="ap-xu-tx" v-if="promoCodes.length">
          <thead><tr><th>Mã</th><th>Xu</th><th>Chiến dịch</th><th>Đã đổi</th><th>Xu phát</th><th>Đổi cuối</th><th></th></tr></thead>
          <tbody>
            <tr v-for="c in promoCodes" :key="c.code">
              <td><strong>{{ c.code }}</strong></td>
              <td class="xu-plus">+{{ c.xu }}</td>
              <td><small>{{ c.campaign || '—' }}</small></td>
              <td><small>{{ c.used_count }}{{ c.max_total ? '/' + c.max_total : '' }}{{ c.per_user_once ? ' · 1/user' : '' }}</small></td>
              <td><small class="xu-plus">{{ c.xu_issued }}</small></td>
              <td><small>{{ c.last_redeemed ? fmtTime(c.last_redeemed) : '—' }}</small></td>
              <td><button class="ap-btn-ghost ap-refresh" @click="togglePromo(c.code)">{{ c.active ? '🟢' : '⚪' }}</button></td>
            </tr>
          </tbody>
        </table>
      </template>
    </section>

    <!-- ─── 💬 NHẬT KÝ HỎI-ĐÁP (hoạt động user) ───────────────────────────── -->
    <section v-if="subTab === 'activity'" class="ap-section">
      <div class="ap-act-bar">
        <select v-model="activityMethod" @change="loadActivity" class="ap-xu-in" style="width:auto">
          <option value="">Tất cả phương pháp</option>
          <option value="hermes_council">⚖️ Hội Đồng</option>
          <option value="hermes_quick">💭 Hỏi nhanh</option>
          <option value="cross_paradigm_couple_sync">💞 So đôi</option>
          <option value="tu_vi">🌌 Tử Vi</option>
          <option value="bat_tu">🎋 Bát Tự</option>
          <option value="mai_hoa">🌸 Mai Hoa</option>
        </select>
        <button class="ap-btn-ghost ap-refresh" @click="loadActivity">🔄</button>
        <small class="ap-act-note">Nhật ký lưu ở <code>user_castings</code> · chat nổi ở <code>sessions</code> · hội đồng ở <code>council_sessions</code></small>
      </div>
      <div v-if="activityLoading" class="ap-loading">Đang tải…</div>
      <table class="ap-xu-tx" v-else>
        <thead><tr><th>Khi</th><th>User</th><th>Phương pháp</th><th>Câu hỏi</th><th>Xu</th><th>Cờ</th></tr></thead>
        <tbody>
          <template v-for="a in activity" :key="a.id">
            <tr class="ap-act-row" @click="viewActivity(a.id)">
              <td><small>{{ fmtTime(a.created_at) }}</small></td>
              <td><small>{{ a.email || ('#' + a.user_id) }}</small></td>
              <td><small>{{ methodLabel(a.method) }}</small></td>
              <td><small>{{ (a.question || '').slice(0, 64) }}</small></td>
              <td><small class="xu-minus">{{ a.xu ? '-' + a.xu : '' }}</small></td>
              <td><small>{{ a.verdict === 'paradigm_flag' ? '⚠' : '' }}</small></td>
            </tr>
            <tr v-if="activityDetail && activityDetail.id === a.id" :key="'d' + a.id">
              <td colspan="6" class="ap-act-detail">
                <div><b>Hỏi:</b> {{ activityDetail.question }}</div>
                <div class="ap-act-answer"><b>Đáp:</b> {{ activityDetail.answer || '(không có nội dung văn bản — xem result_json)' }}</div>
              </td>
            </tr>
          </template>
          <tr v-if="!activity.length"><td colspan="6" class="ap-empty">Chưa có lượt hỏi-đáp</td></tr>
        </tbody>
      </table>
    </section>

    <!-- ─── GRANT VIP MODAL ───────────────────────────────────────────────── -->
    <div v-if="vipGrantOpen" class="vip-modal-overlay" @click.self="vipGrantOpen = false">
      <div class="vip-modal">
        <h3>{{ vipGrantForm.user_id ? '✏️ Cập nhật VIP' : '➕ Cấp VIP mới' }}</h3>

        <div class="vip-form-row">
          <label>User</label>
          <div class="vip-user-picker">
            <input v-if="vipGrantForm.user_id"
                   :value="vipGrantForm.user_label" readonly
                   @click="vipGrantForm.user_id = null; vipGrantForm.user_label = ''" />
            <select v-else @change="e => { const u = vipUsers.find(x => x.user_id == e.target.value); if (u) pickVipUser(u); }">
              <option value="">— Chọn user —</option>
              <option v-for="u in vipUsers" :key="u.user_id" :value="u.user_id">
                {{ u.email }} ({{ u.display_name || u.role }})
              </option>
            </select>
          </div>
        </div>

        <div class="vip-form-row">
          <label>Feature</label>
          <select v-model="vipGrantForm.feature_id">
            <option v-for="f in vipCatalog" :key="f.feature_id" :value="f.feature_id">
              {{ f.name_vi }} ({{ f.tier_required }})
            </option>
          </select>
        </div>

        <div class="vip-form-row">
          <label>Tier</label>
          <select v-model="vipGrantForm.tier">
            <option value="vip1">VIP1</option>
            <option value="vip2">VIP2</option>
            <option value="vip3">VIP3</option>
          </select>
        </div>

        <div class="vip-form-row">
          <label>Trạng thái</label>
          <label class="vip-toggle">
            <input type="checkbox" v-model="vipGrantForm.enabled" />
            <span>{{ vipGrantForm.enabled ? '🟢 Đang bật' : '🔴 Đã tắt' }}</span>
          </label>
        </div>

        <div class="vip-form-row">
          <label>Ngày hết hạn</label>
          <input type="date" v-model="vipGrantForm.expires_date" />
          <small class="vip-hint">Bỏ trống = không hết hạn</small>
        </div>

        <div class="vip-form-row">
          <label>Số lượt còn</label>
          <input type="number" min="0" v-model="vipGrantForm.remaining_uses" placeholder="VD: 10" />
          <small class="vip-hint">Bỏ trống = không giới hạn lượt</small>
        </div>

        <div class="vip-form-row">
          <label>Ghi chú</label>
          <textarea v-model="vipGrantForm.notes" rows="2" placeholder="Lý do cấp / test / promo..."></textarea>
        </div>

        <p v-if="vipGrantError" class="ap-error" role="alert">{{ vipGrantError }}</p>

        <div class="vip-modal-actions">
          <button class="ap-btn-ghost" @click="vipGrantOpen = false" :disabled="vipGrantSaving">Huỷ</button>
          <button class="ap-btn-primary" @click="saveVipGrant" :disabled="vipGrantSaving">
            {{ vipGrantSaving ? '⏳ Đang lưu…' : '💾 Lưu' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.ap-no-access {
  padding: 3rem; text-align: center; color: var(--read-red);
}
.ap-wrap {
  padding: 1rem 1.5rem; color: var(--read-text);
  font-family: "Charter", "Iowan Old Style", Georgia, serif;
}
.ap-head h2 { margin: 0 0 0.2rem; color: var(--read-han); }
.ap-head p { margin: 0 0 1rem; color: var(--read-text-dim); font-size: 0.85rem; }

.ap-sub-tabs {
  display: flex; gap: 0; border-bottom: 1px solid var(--read-border); margin-bottom: 1rem;
}
.ap-sub-tabs button {
  background: transparent; border: none; color: var(--read-text-dim);
  padding: 0.6rem 1.2rem; cursor: pointer; font-size: 0.9rem; font-weight: 600;
  border-bottom: 2px solid transparent;
}
.ap-sub-tabs button:hover { color: var(--read-text-soft); }
.ap-sub-tabs button.active { color: var(--read-han); border-bottom-color: var(--read-border-strong); }

.ap-section { position: relative; }
.ap-vip-legacy { margin: 0 0 12px; padding: 9px 12px; border-radius: 8px; line-height: 1.6;
  border: 1px dashed var(--read-border-strong); background: var(--read-cite-bg);
  color: var(--read-text-dim, var(--read-text-soft)); font-size: .9rem; }
.ap-refresh {
  position: absolute; top: 0; right: 0;
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.3rem 0.6rem; border-radius: 4px; cursor: pointer; font-size: 0.8rem;
}

.ap-error { color: var(--read-red); padding: 0.5rem; background: var(--read-vermilion-soft); border-radius: 4px; }
.ap-loading { padding: 2rem; text-align: center; color: var(--read-text-dim); }
.ap-meta { color: var(--read-text-faint); font-size: 0.8rem; margin: 0 0 0.5rem; }

/* KPI cards */
.ap-kpi-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 0.6rem; margin: 1rem 0;
}
.ap-kpi {
  background: linear-gradient(135deg, var(--read-surface), var(--read-bg-soft));
  border: 1px solid var(--read-border); border-radius: 6px;
  padding: 0.7rem 0.9rem;
  display: flex; flex-direction: column;
}
.ap-kpi.warn { border-color: var(--read-border-strong); }
.ap-kpi-v { font-size: 1.4rem; font-weight: 700; color: var(--read-han); }
.ap-kpi-l { font-size: 0.75rem; color: var(--read-text-dim); margin-top: 0.2rem; }

.ap-card {
  background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 6px;
  padding: 0.8rem 1rem; margin: 0.8rem 0;
}
.ap-card h3 { margin: 0 0 0.5rem; color: var(--read-han); font-size: 1rem; }
.ap-card svg { display: block; width: 100%; max-width: 540px; }
.ap-trend-axis { display: block; color: var(--read-text-faint); font-size: 0.7rem; margin-top: 0.3rem; }

/* Table */
.ap-table { width: 100%; border-collapse: collapse; font-size: 0.85rem; }
.ap-table th { text-align: left; padding: 0.4rem 0.5rem; border-bottom: 1px solid var(--read-border); color: var(--read-text-dim); font-weight: 600; }
.ap-table td { padding: 0.4rem 0.5rem; border-bottom: 1px solid var(--read-border-strong); }
.ap-table tr:hover { background: var(--read-overlay-subtle); }
.ap-table-clickable tr.selected { background: var(--read-cite-bg); }
.ap-table tr.must_change td:nth-child(2) { color: var(--read-han); }
.ap-table small { color: var(--read-text-dim); font-size: 0.75rem; }
.ap-table a { color: var(--hanh-thuy); text-decoration: none; }
.ap-table a:hover { text-decoration: underline; }
.ap-truncate { display: inline-block; max-width: 200px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.ap-role-pill {
  padding: 1px 8px; border-radius: 10px; font-size: 0.7rem; font-weight: 600;
  background: var(--read-surface-elevated); color: var(--read-text-soft);
}
.ap-role-pill.owner { background: var(--read-btn-grad); color: var(--read-btn-fg); }

.ap-flag { color: var(--read-han); margin-left: 0.3rem; }

/* Toolbar */
.ap-toolbar {
  display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; margin-bottom: 0.6rem;
}
.ap-toolbar input, .ap-toolbar select {
  background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-heading);
  padding: 0.35rem 0.5rem; border-radius: 4px; font-size: 0.85rem;
}
.ap-toolbar input { min-width: 200px; }
.ap-btn-ghost {
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.35rem 0.7rem; border-radius: 4px; cursor: pointer; font-size: 0.82rem;
}
.ap-btn-ghost:hover { background: var(--read-surface-elevated); }

/* Actions */
.ap-actions { display: flex; gap: 0.2rem; }
.ap-btn-sm {
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  width: 26px; height: 26px; border-radius: 4px; cursor: pointer; font-size: 0.85rem;
}
.ap-btn-sm:hover { background: var(--read-surface-elevated); }
.ap-btn-danger { background: var(--read-vermilion-soft); border-color: var(--read-vermilion); }
.ap-btn-danger:hover { background: color-mix(in srgb, var(--read-vermilion) 26%, transparent); }
.ap-btn-warn { background: var(--read-cite-bg); border-color: var(--read-border-strong); color: var(--read-han); }
.ap-btn-warn:hover { background: color-mix(in srgb, var(--read-han) 24%, transparent); }
.ap-btn-ok { background: var(--read-note-bg); border-color: var(--read-jade); color: var(--read-green); }
.ap-btn-ok:hover { background: color-mix(in srgb, var(--read-jade) 24%, transparent); }
.ap-btn-mini {
  background: transparent; border: 1px solid var(--read-border); color: var(--read-text-soft);
  width: 22px; height: 22px; border-radius: 3px; cursor: pointer; font-size: 0.7rem;
  padding: 0;
}
.ap-btn-mini:hover { background: var(--read-surface-elevated); }

.ap-bulk-bar {
  display: flex; gap: 0.5rem; align-items: center;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 1px solid var(--read-border-strong); border-radius: 6px;
  padding: 0.5rem 0.8rem; margin-bottom: 0.6rem;
}
.ap-bulk-bar > span { color: var(--read-han); font-size: 0.85rem; }
.ap-bulk-bar select {
  background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-heading);
  padding: 0.3rem 0.5rem; border-radius: 4px;
}

.ap-status-pill {
  padding: 1px 6px; border-radius: 10px; font-size: 0.7rem; font-weight: 600;
}
.ap-status-pill.active { background: var(--read-note-bg); color: var(--read-green); }
.ap-status-pill.suspended { background: var(--read-vermilion-soft); color: var(--read-red); }

.ap-table tr.suspended td { opacity: 0.55; }
.ap-table tr.suspended td:nth-child(3) a { text-decoration: line-through; }

.ap-table th:first-child, .ap-table td:first-child { width: 26px; text-align: center; }

/* Pagination */
.ap-pagination {
  display: flex; gap: 0.5rem; align-items: center; justify-content: center;
  margin-top: 1rem; color: var(--read-text-dim); font-size: 0.85rem;
}
.ap-pagination button {
  background: var(--read-surface-elevated); border: 1px solid var(--read-border); color: var(--read-text-soft);
  padding: 0.3rem 0.8rem; border-radius: 4px; cursor: pointer;
}
.ap-pagination button:disabled { opacity: 0.4; cursor: not-allowed; }

/* Drawer */
.ap-drawer-backdrop {
  position: fixed; inset: 0; background: var(--read-surface); backdrop-filter: blur(4px);
  z-index: 2500; display: flex; justify-content: flex-end;
}
.ap-drawer {
  background: var(--read-bg-soft); border-left: 2px solid var(--read-border-strong);
  width: 100%; max-width: 540px; height: 100vh;
  padding: 1.5rem; overflow-y: auto;
  position: relative; color: var(--read-text);
  box-shadow: -10px 0 40px rgba(0,0,0,0.6);
}
.ap-drawer-close {
  position: absolute; top: 0.7rem; right: 0.8rem;
  background: var(--read-overlay-hover); border: none; color: var(--read-text-soft);
  width: 32px; height: 32px; border-radius: 4px; cursor: pointer;
}
.ap-drawer h3 { margin: 0 0 0.6rem; color: var(--read-han); }
.ap-drawer h4 { margin: 1rem 0 0.4rem; color: var(--read-han); font-size: 0.9rem; }
.ap-detail-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.3rem 1rem;
  margin: 0.6rem 0; font-size: 0.85rem;
}
.ap-detail-grid > div { padding: 0.2rem 0; border-bottom: 1px solid var(--read-border-strong); }
.ap-detail-grid span { color: var(--read-text-dim); margin-right: 0.5rem; }
.ap-suspend-info { grid-column: 1 / -1; color: var(--read-red); }

.ap-quick-actions {
  display: flex; gap: 0.4rem; flex-wrap: wrap; margin: 0.8rem 0;
  padding: 0.5rem; background: var(--read-cite-bg);
  border: 1px dashed var(--read-border); border-radius: 4px;
}
.ap-quick-actions button {
  padding: 0.4rem 0.7rem; border-radius: 4px; cursor: pointer; font-size: 0.82rem;
}
.ap-xu-adjust { display: flex; gap: 0.4rem; flex-wrap: wrap; align-items: center; margin: 0.5rem 0; }
.ap-xu-in { padding: 0.4rem 0.6rem; border-radius: 4px; border: 1px solid var(--read-border);
  background: var(--read-bg-soft); color: var(--read-text); font-size: 0.85rem; width: 150px; }
.ap-xu-reason { flex: 1; min-width: 160px; width: auto; }
.ap-xu-msg { font-size: 0.82rem; color: var(--read-green); margin: 0.3rem 0; }
.ap-xu-ledger { margin: 0.5rem 0; font-size: 0.85rem; }
.ap-xu-ledger summary { cursor: pointer; color: var(--read-text-dim); }
.xu-plus { color: var(--read-green); }
.xu-minus { color: var(--read-red); }
/* 💰 Dashboard doanh thu */
.ap-xu-cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 0.7rem; margin: 0.6rem 0 1rem; }
.ap-xu-card { padding: 0.9rem 1rem; border-radius: 8px; background: var(--read-bg-soft); border: 1px solid var(--read-border-strong); }
.ap-xu-card.revenue { border-color: var(--read-border-strong); background: var(--read-cite-bg); }
.ap-xu-num { display: block; font-size: 1.5rem; font-weight: 700; color: var(--read-heading); }
.ap-xu-card.revenue .ap-xu-num { color: var(--read-han); }
.ap-xu-lbl { font-size: 0.78rem; color: var(--read-text-dim); }
.ap-xu-fees { display: flex; flex-wrap: wrap; gap: 0.4rem; margin: 0.4rem 0 1rem; }
.ap-fee { font-size: 0.8rem; padding: 0.25rem 0.6rem; border: 1px solid var(--read-border); border-radius: 14px; color: var(--read-text-soft); }
.ap-xu-tx { width: 100%; border-collapse: collapse; font-size: 0.82rem; margin-top: 0.4rem; }
.ap-xu-tx th, .ap-xu-tx td { text-align: left; padding: 0.35rem 0.5rem; border-bottom: 1px solid var(--read-border-strong); }
.ap-xu-tx th { color: var(--read-text-dim); font-weight: 500; }
.ap-refresh { font-size: 0.75rem; padding: 0.1rem 0.4rem; }
.ap-promo-create { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: center; margin: 0.5rem 0; }
.ap-promo-once { font-size: 0.8rem; color: var(--read-text-soft); display: flex; align-items: center; gap: 0.25rem; }
.ap-act-bar { display: flex; gap: 0.5rem; align-items: center; flex-wrap: wrap; margin-bottom: 0.6rem; }
.ap-act-note { color: var(--read-text-faint); font-size: 0.74rem; }
.ap-act-note code { background: var(--read-surface); padding: 0.05rem 0.3rem; border-radius: 3px; }
.ap-act-row { cursor: pointer; }
.ap-act-row:hover { background: var(--read-overlay-hover); }
.ap-act-detail { background: var(--read-bg-soft); padding: 0.6rem 0.8rem; font-size: 0.85rem; line-height: 1.6; }
.ap-act-answer { margin-top: 0.4rem; white-space: pre-wrap; color: var(--read-text-soft); }
.ap-list { list-style: none; padding: 0; margin: 0; }
.ap-list li {
  padding: 0.35rem 0.5rem; border-bottom: 1px solid var(--read-border-strong);
  font-size: 0.82rem; display: flex; gap: 0.4rem; align-items: baseline;
}
.ap-list li small { color: var(--read-text-dim); }
.ap-empty { color: var(--read-text-faint); font-style: italic; }
.ap-method {
  background: var(--read-cite-bg); color: var(--hanh-thuy);
  padding: 1px 6px; border-radius: 3px; font-size: 0.72rem; font-family: monospace;
}
.ap-verdict {
  background: var(--read-cite-bg); color: var(--read-han);
  padding: 1px 6px; border-radius: 3px; font-size: 0.72rem;
  margin-left: auto;
}

/* ─── VIP / Subscriptions ─── */
.vip-catalog {
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-cite-bg));
  border: 1px solid var(--read-border);
  border-radius: 6px; padding: 0.8rem 1rem; margin-bottom: 1rem;
}
.vip-catalog h4 { margin: 0 0 0.5rem; color: var(--read-han); font-size: 0.9rem; }
.vip-catalog ul { list-style: none; padding: 0; margin: 0; }
.vip-catalog li { padding: 0.4rem 0; border-bottom: 1px dashed var(--read-border); }
.vip-catalog li:last-child { border-bottom: none; }
.vip-catalog strong { color: var(--read-han); }
.vip-catalog small { color: var(--read-text-dim); }
.vip-meta {
  color: var(--read-han); font-size: 0.75rem; font-family: monospace; margin-left: 0.5rem;
}

.vip-table th, .vip-table td { vertical-align: top; }
.vip-empty { padding: 2rem; text-align: center; color: var(--read-text-faint); font-style: italic; }
.vip-tier {
  background: var(--read-btn-grad); color: var(--read-btn-fg);
  padding: 2px 8px; border-radius: 10px; font-size: 0.72rem; font-weight: 700;
  text-transform: uppercase;
}
.vip-badge {
  padding: 2px 8px; border-radius: 10px; font-size: 0.72rem; font-weight: 600;
}
.vip-badge-on { background: var(--read-note-bg); color: var(--read-green); }
.vip-badge-off { background: var(--read-overlay-hover); color: var(--read-text-dim); }
.vip-badge-expired { background: var(--read-vermilion-soft); color: var(--read-red); }
.vip-actions { display: flex; gap: 0.3rem; flex-wrap: wrap; }
.ap-btn-tiny {
  background: var(--read-surface-elevated); color: var(--read-text-soft); border: 1px solid var(--read-border);
  padding: 0.2rem 0.5rem; border-radius: 3px; cursor: pointer; font-size: 0.75rem;
}
.ap-btn-tiny:hover { background: var(--read-surface-elevated); }
.ap-btn-danger { color: var(--read-red); border-color: var(--read-vermilion); }
.ap-btn-danger:hover { background: var(--read-vermilion-soft); }
.ap-btn-primary {
  background: var(--read-btn-grad); color: var(--read-btn-fg);
  border: none; padding: 0.4rem 0.9rem; border-radius: 4px;
  cursor: pointer; font-weight: 700; font-size: 0.82rem;
}
.ap-btn-primary:hover { filter: brightness(1.1); }
.ap-btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

/* Modal */
.vip-modal-overlay {
  position: fixed; inset: 0; background: var(--read-bg-soft);
  display: flex; align-items: center; justify-content: center;
  z-index: 9999; padding: 1rem;
}
.vip-modal {
  background: var(--read-bg-soft); border: 1px solid var(--read-border-strong);
  border-radius: 8px; padding: 1.5rem; width: 100%; max-width: 480px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.5);
}
.vip-modal h3 { margin: 0 0 1rem; color: var(--read-han); }
.vip-form-row {
  display: flex; flex-direction: column; gap: 0.3rem; margin-bottom: 0.9rem;
}
.vip-form-row label {
  color: var(--read-text-dim); font-size: 0.78rem; font-weight: 600; text-transform: uppercase;
}
.vip-form-row input, .vip-form-row select, .vip-form-row textarea {
  background: var(--read-surface); border: 1px solid var(--read-border); color: var(--read-text);
  padding: 0.4rem 0.6rem; border-radius: 4px; font-size: 0.88rem;
  font-family: inherit;
}
.vip-form-row input:focus, .vip-form-row select:focus, .vip-form-row textarea:focus {
  outline: none; border-color: var(--read-border-strong);
}
.vip-hint { color: var(--read-text-faint); font-size: 0.7rem; font-style: italic; }
.vip-toggle {
  display: flex; align-items: center; gap: 0.5rem;
  flex-direction: row !important;
  color: var(--read-text-soft); font-size: 0.88rem; text-transform: none !important;
}
.vip-toggle input { width: auto; }
.vip-user-picker input[readonly] {
  cursor: pointer; background: var(--read-cite-bg);
}
.vip-modal-actions {
  display: flex; gap: 0.6rem; justify-content: flex-end; margin-top: 1rem;
}
.ap-btn-create {
  min-height: 44px;
  padding: 0.45rem 0.9rem; border-radius: 6px; border: 1px solid var(--read-border-strong);
  background: var(--read-btn-bg); color: var(--read-btn-fg); font-weight: 700;
  font-size: 0.84rem; cursor: pointer; white-space: nowrap;
}
.ap-btn-create:disabled { opacity: 0.55; cursor: not-allowed; }
.ap-create-form {
  margin-bottom: 1rem; padding: 0.9rem 1rem; border-radius: 8px;
  border: 1px solid var(--read-border-strong); background: var(--read-bg-soft);
  display: flex; flex-direction: column; gap: 0.7rem; align-items: flex-start;
}
.ap-create-form h3 { margin: 0; font-family: var(--font-display); color: var(--read-heading); font-size: 1rem; }
.ap-create-grid {
  width: 100%; display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 0.65rem;
}
.ap-create-grid label { display: flex; flex-direction: column; gap: 0.25rem; font-size: 0.8rem; color: var(--read-text-dim); }
.ap-create-grid input, .ap-create-grid select {
  background: var(--read-surface); border: 1px solid var(--read-border-strong);
  color: var(--read-text); padding: 0.45rem 0.6rem; border-radius: 6px; font-size: 0.86rem;
}
.ap-ok { margin: 0; color: var(--read-jade-soft); font-size: 0.85rem; }
</style>
