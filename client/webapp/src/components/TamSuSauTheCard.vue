<script>
let panelUidCounter = 0;
</script>

<script setup>
/**
 * 6 Thẻ Tâm Sự Đời Thực (decisions/0062, decisions/0064).
 * Nguyên tắc Ba Không: không ô chat nhập tự do, không gọi LLM, không bảng giá.
 * 0ms hiển thị ngay 6 thẻ mặc định khi chưa chọn; chọn xong lưu chỉ `card_id` phi định danh
 * qua `useSoulmateProfile` (Zero-PII) rồi ẩn vĩnh viễn lưới 6 nút để không hỏi lại.
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { currentUser, isAuthenticated, sessionToken } from "../stores/authStore.js";
import { activePerson } from "../stores/userDataStore.js";
import { useSoulmateProfile } from "../composables/useSoulmateProfile.js";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const props = defineProps({
  birthDatetimeLocal: { type: String, default: "" },
  gender: { type: String, default: "" },
  fullBirthName: { type: String, default: "" },
  currentName: { type: String, default: "" },
  asOfIso: { type: String, default: "" },
  referenceYear: { type: Number, default: null },
  timezone: { type: String, default: "Asia/Ho_Chi_Minh" },
  birthProvince: { type: String, default: "" },
  birthLongitude: { type: [Number, String], default: null },
});

const DEFAULT_CARDS = Object.freeze([
  {
    id: "mo_rong_lam_an",
    title: "Mở rộng làm ăn",
    subtitle: "Cân nhắc tung sản phẩm, ký kết hay tăng quy mô",
    short_prompt: "Khi nào nên bước rộng, bước chậm?",
    icon: "compass",
  },
  {
    id: "doi_viec",
    title: "Đổi việc",
    subtitle: "Soi nhịp chuyển chỗ làm, đổi vai trò hoặc học nghề mới",
    short_prompt: "Nên đi ngay hay bồi đắp thêm?",
    icon: "route",
  },
  {
    id: "giu_an_toan_tien",
    title: "Giữ an toàn tiền",
    subtitle: "Bảo vệ dòng tiền, dự phòng và tránh quyết định vội",
    short_prompt: "Giữ chặt chỗ nào, mở nhẹ chỗ nào?",
    icon: "shield",
  },
  {
    id: "go_khuc_mac_tinh_cam",
    title: "Gỡ khúc mắc tình cảm",
    subtitle: "Lắng nghe, mở lời và giữ hòa khí trong quan hệ gần",
    short_prompt: "Nói sao để cả hai nhẹ lòng?",
    icon: "heart",
  },
  {
    id: "huong_di_con_cai",
    title: "Hướng đi con cái",
    subtitle: "Đồng hành chuyện học hành, nếp sống và khích lệ con",
    short_prompt: "Nâng đỡ con theo nhịp nào?",
    icon: "sprout",
  },
  {
    id: "hoi_phuc_nang_luong",
    title: "Hồi phục năng lượng",
    subtitle: "Sắp lại giấc ngủ, nhịp nghỉ và khoảng thở cho bản thân",
    short_prompt: "Tuần này nạp lại sức ở đâu?",
    icon: "leaf",
  },
]);

const API_BASE = (import.meta.env.VITE_API_BASE || "").trim().replace(/\/+$/, "");
const SAVED_BADGE_MS = 1500;
const VALID_CONCERN_IDS = new Set(DEFAULT_CARDS.map((c) => c.id));

const numericPersonId = computed(() => {
  const raw = activePerson.value?.id;
  if (typeof raw === "number" && Number.isInteger(raw) && raw > 0) return raw;
  const s = String(raw ?? "").trim();
  return /^[1-9]\d*$/.test(s) ? Number(s) : "";
});

const soulmateUserId = computed(() => {
  const raw = currentUser.value?.user_id ?? currentUser.value?.id;
  return raw !== null && raw !== undefined ? raw : "";
});

const soulmateProfile = useSoulmateProfile({
  activePerson,
  userId: soulmateUserId,
  personId: numericPersonId,
  isLoggedIn: isAuthenticated,
});

const savedCardId = computed(() => {
  const raw = String(soulmateProfile.layers.value?.dilemma?.concern || "").trim();
  return VALID_CONCERN_IDS.has(raw) ? raw : "";
});

const PD_RE = /public[-_\s]+domain/gi;
const RAW_SP_RE = /\bsp_[a-z0-9_]+/gi;
const RAW_URN_RE = /urn:yi:\S+/gi;
const CJK_RE = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+/g;

function cleanText(raw) {
  return String(raw || "")
    .replace(PD_RE, "cổ thư phạm vi công cộng")
    .replace(RAW_SP_RE, "")
    .replace(RAW_URN_RE, "")
    .replace(CJK_RE, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

function normalizeCard(item) {
  if (!item || typeof item !== "object") return null;
  const id = String(item.id || "").trim();
  const title = cleanText(item.title || "");
  if (!id || !title) return null;
  return {
    id,
    title,
    subtitle: cleanText(item.subtitle || ""),
    short_prompt: cleanText(item.short_prompt || ""),
    icon: String(item.icon || "compass").trim(),
  };
}

function friendlyError(status) {
  if (status === 429) {
    return "Bạn vừa chạm khá nhanh. Xin nghỉ một nhịp rồi thử lại nhé.";
  }
  if (status === 400 || status === 422) {
    return "Thông tin ngày giờ sinh chưa khớp định dạng. Bạn có thể kiểm tra lại rồi chạm lại thẻ để xem nhịp tuần này.";
  }
  if (status === 503 || status >= 500 || !status) {
    return "Góc soi nhanh đang tạm bận hoặc mạng vừa gián đoạn. Xin chờ một chút rồi chạm lại thẻ nhé.";
  }
  return "Chưa mở được phần giải đáp lúc này. Xin thử chạm lại thẻ sau ít giây.";
}

panelUidCounter += 1;
const panelLabelId = `ts6-panel-label-${panelUidCounter}`;
const cards = ref(DEFAULT_CARDS.map((c) => ({ ...c })));
const activeCardId = ref(savedCardId.value);
const loading = ref(false);
const errorMsg = ref("");
const result = ref(null);
const showSavedBadge = ref(false);
const savingGraceActive = ref(false);
const cardRefs = new Map();

const hideCardGrid = computed(
  () => Boolean(savedCardId.value) && !savingGraceActive.value,
);

let listController = null;
let resolveController = null;
let resolveSeq = 0;
let savedBadgeTimer = null;
let internalSavingId = "";

function clearSavedBadgeTimer() {
  if (savedBadgeTimer !== null) {
    clearTimeout(savedBadgeTimer);
    savedBadgeTimer = null;
  }
}

function startSavedGraceWindow() {
  clearSavedBadgeTimer();
  showSavedBadge.value = true;
  savingGraceActive.value = true;
  savedBadgeTimer = setTimeout(() => {
    showSavedBadge.value = false;
    savingGraceActive.value = false;
    savedBadgeTimer = null;
  }, SAVED_BADGE_MS);
}

function setCardRef(id, el) {
  if (el) cardRefs.set(id, el);
  else cardRefs.delete(id);
}

function abortController(ctrl) {
  if (!ctrl) return;
  try {
    ctrl.abort();
  } catch {
    /* ignore abort error */
  }
}

const tinhSinh = computed(() =>
  typeof props.birthProvince === "string" ? props.birthProvince.trim().slice(0, 80) : "",
);

const kinhDoSinh = computed(() => {
  const raw = props.birthLongitude;
  if (raw === null || raw === undefined || typeof raw === "boolean") return null;
  if (typeof raw === "string" && !raw.trim()) return null;
  const n = Number(raw);
  if (!Number.isFinite(n) || n < -180 || n > 180) return null;
  return n === 0 ? 0 : n;
});

function buildPayload(cardId) {
  const tz = String(props.timezone || "").trim() || "Asia/Ho_Chi_Minh";
  const body = { card_id: cardId, timezone: tz };
  const bdt = String(props.birthDatetimeLocal || "").trim();
  const g = String(props.gender || "").trim();
  const fullName = String(props.fullBirthName || "").trim();
  const curName = String(props.currentName || "").trim();
  const asOf = String(props.asOfIso || "").trim();
  if (bdt) body.birth_datetime_local = bdt;
  if (g) body.gender = g;
  if (fullName) body.full_birth_name = fullName;
  if (curName) body.current_name = curName;
  if (asOf) body.as_of_iso = asOf;
  if (tinhSinh.value) body.birth_province = tinhSinh.value;
  if (kinhDoSinh.value !== null) body.birth_longitude = kinhDoSinh.value;
  if (
    typeof props.referenceYear === "number"
    && Number.isInteger(props.referenceYear)
    && props.referenceYear >= 1900
    && props.referenceYear <= 2100
  ) {
    body.reference_year = props.referenceYear;
  }
  return body;
}

async function syncCards() {
  abortController(listController);
  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  listController = controller;
  try {
    const opts = controller
      ? { method: "GET", headers: { Accept: "application/json" }, signal: controller.signal }
      : { method: "GET", headers: { Accept: "application/json" } };
    const resp = await fetch(`${API_BASE}/api/cross-paradigm/tam-su-6-the/cards`, opts);
    if (!resp || !resp.ok) return;
    const data = await resp.json().catch(() => null);
    const list = Array.isArray(data?.cards) ? data.cards.map(normalizeCard).filter(Boolean) : [];
    if (list.length === 6) {
      cards.value = list;
    }
  } catch {
    /* giữ nguyên 6 thẻ mặc định khi ngoại tuyến */
  } finally {
    if (listController === controller) listController = null;
  }
}

function captureProfileSnapshot() {
  return {
    userId: soulmateUserId.value,
    personId: numericPersonId.value,
    isLoggedIn: Boolean(isAuthenticated.value),
    sessionToken: sessionToken.value || "",
    personKey: String(activePerson.value?.person_key ?? activePerson.value?.id ?? ""),
  };
}

function isSameProfileSnapshot(snap) {
  if (!snap) return false;
  const currentPersonKey = String(activePerson.value?.person_key ?? activePerson.value?.id ?? "");
  return (
    snap.isLoggedIn === Boolean(isAuthenticated.value)
    && snap.userId === soulmateUserId.value
    && snap.personId === numericPersonId.value
    && snap.personKey === currentPersonKey
  );
}

async function persistCardSelection(cleanId, seq, snapshot = captureProfileSnapshot()) {
  if (!VALID_CONCERN_IDS.has(cleanId)) return;
  if (!isSameProfileSnapshot(snapshot)) return;
  const effectiveLoggedIn = Boolean(snapshot.isLoggedIn);
  const effectiveUserId = snapshot.userId;
  const effectivePersonId = snapshot.personId;
  const effectiveSessionToken = snapshot.sessionToken || "";
  const isMemoryOnly = effectiveLoggedIn && !effectivePersonId;
  const existing = soulmateProfile.layers.value?.dilemma || {};
  savingGraceActive.value = true;
  internalSavingId = cleanId;
  try {
    const payload = { concern: cleanId };
    if (existing.active_dilemma) payload.active_dilemma = existing.active_dilemma;
    if (existing.deadline_hint) payload.deadline_hint = existing.deadline_hint;
    const saveRes =
      existing.concern === cleanId
        ? (isMemoryOnly ? { ok: false, persisted: "memory" } : { ok: true })
        : await soulmateProfile.saveLayer("dilemma", payload, {
            userId: effectiveUserId,
            personId: effectivePersonId,
            isLoggedIn: effectiveLoggedIn,
            sessionToken: effectiveSessionToken,
            requireServer: Boolean(effectiveLoggedIn && effectivePersonId),
          });
    if (seq !== resolveSeq) return;
    if (
      saveRes?.ok
      && saveRes.persisted !== "memory"
      && (!effectiveLoggedIn || Boolean(effectivePersonId))
      && isSameProfileSnapshot(snapshot)
    ) {
      startSavedGraceWindow();
    } else {
      savingGraceActive.value = false;
      showSavedBadge.value = false;
    }
  } finally {
    if (internalSavingId === cleanId) internalSavingId = "";
  }
}

async function openCard(cardId, { persist = true } = {}) {
  const cleanId = String(cardId || "").trim();
  if (!cleanId) return;

  const profileSnapshot = captureProfileSnapshot();
  abortController(resolveController);
  clearSavedBadgeTimer();
  showSavedBadge.value = false;
  savingGraceActive.value = false;
  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  resolveController = controller;
  const seq = ++resolveSeq;

  activeCardId.value = cleanId;
  loading.value = true;
  errorMsg.value = "";
  result.value = null;

  try {
    const opts = {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(buildPayload(cleanId)),
    };
    if (controller) opts.signal = controller.signal;

    const resp = await fetch(`${API_BASE}/api/cross-paradigm/tam-su-6-the`, opts);
    if (seq !== resolveSeq) return;
    if (!isSameProfileSnapshot(profileSnapshot)) {
      activeCardId.value = savedCardId.value;
      return;
    }
    if (!resp || !resp.ok) {
      errorMsg.value = friendlyError(resp?.status || 0);
      return;
    }
    const data = await resp.json().catch(() => null);
    if (seq !== resolveSeq) return;
    if (!isSameProfileSnapshot(profileSnapshot)) {
      activeCardId.value = savedCardId.value;
      return;
    }
    if (!data || typeof data !== "object" || !cleanText(data.tom_tat_10s)) {
      errorMsg.value = friendlyError(500);
      return;
    }
    result.value = data;
    if (persist) {
      await persistCardSelection(cleanId, seq, profileSnapshot);
    }
  } catch (err) {
    if (seq !== resolveSeq || err?.name === "AbortError") return;
    if (!isSameProfileSnapshot(profileSnapshot)) {
      activeCardId.value = savedCardId.value;
      return;
    }
    errorMsg.value = friendlyError(0);
  } finally {
    if (seq === resolveSeq) {
      resolveController = null;
      loading.value = false;
    }
  }
}

function dismissResult() {
  if (hideCardGrid.value) return;
  const prevId = activeCardId.value;
  abortController(resolveController);
  clearSavedBadgeTimer();
  resolveController = null;
  resolveSeq += 1;
  showSavedBadge.value = false;
  savingGraceActive.value = false;
  if (savedCardId.value) {
    loading.value = false;
    errorMsg.value = "";
    return;
  }
  activeCardId.value = "";
  loading.value = false;
  errorMsg.value = "";
  result.value = null;
  nextTick(() => {
    const btn = cardRefs.get(prevId);
    if (btn && btn.isConnected) btn.focus();
  });
}

function onPanelKeydown(e) {
  if (!activeCardId.value || hideCardGrid.value || e.defaultPrevented) return;
  e.preventDefault();
  dismissResult();
}

const activeCardMeta = computed(
  () => cards.value.find((c) => c.id === activeCardId.value) || null,
);

const drawerTitle = computed(() => {
  const fromApi = cleanText(result.value?.card?.title || "");
  if (fromApi) return fromApi;
  return activeCardMeta.value?.title || "Góc soi nhanh tuần này";
});

const drawerSummary = computed(() => cleanText(result.value?.tom_tat_10s || ""));

const actionItems = computed(() =>
  (Array.isArray(result.value?.hanh_dong_tuan_nay) ? result.value.hanh_dong_tuan_nay : [])
    .map((item) => cleanText(item))
    .filter(Boolean),
);

const drawerActionHint = computed(() => actionItems.value[0] || "");

const drawerPrinciple = computed(() => {
  const parts = [
    cleanText(result.value?.boundary_note || ""),
    cleanText(result.value?.framing_note || ""),
  ].filter(Boolean);
  return parts.join(" ");
});

const drawerPrincipleDetails = computed(() => {
  const details = actionItems.value.slice(1);
  const sig = result.value?.signals;
  if (sig && typeof sig === "object") {
    const bestDay = sig.trach_nhat?.best_day;
    if (bestDay?.date && bestDay?.truc) {
      const note = bestDay.compat_note ? ` — ${cleanText(bestDay.compat_note)}` : "";
      details.push(
        `Ngày thuận gần nhất: ${cleanText(bestDay.can_chi_day || bestDay.date)} (trực ${cleanText(bestDay.truc)})${note}.`,
      );
    }
    const km = sig.ky_mon;
    if (km?.best_direction && km?.mon) {
      details.push(
        `Hướng tham chiếu Kỳ Môn: ${cleanText(km.best_direction)} (cửa ${cleanText(km.mon)} — ${cleanText(km.mon_friendly || "")}).`,
      );
    }
    const mh = sig.mai_hoa;
    if (mh?.chanh && mh?.bien) {
      details.push(`Nhịp quẻ Mai Hoa: ${cleanText(mh.chanh)} chuyển sang ${cleanText(mh.bien)}.`);
    }
    const ln = sig.luu_nguyet;
    if (ln?.year_can_chi) {
      details.push(cleanText(ln.note_vi || `Khung năm ${ln.year_can_chi}.`));
    }
  }
  return details.map((line) => cleanText(line)).filter(Boolean);
});

const drawerSources = computed(() =>
  (Array.isArray(result.value?.sources) ? result.value.sources : [])
    .filter((item) => item && typeof item === "object")
    .map((item) => ({
      kind: "book",
      id: String(item.book_id || "").trim(),
      title: cleanText(item.title_vi || ""),
    }))
    .filter((item) => item.id && item.title),
);

const yearBadge = computed(() => {
  const cc = cleanText(result.value?.reference_year_can_chi || "");
  const yr = result.value?.reference_year;
  if (cc && yr) return `Năm ${cc} ${yr}`;
  if (yr) return `Năm ${yr}`;
  return "";
});

watch(savedCardId, (nextId, prevId) => {
  if (nextId === prevId) return;
  if (nextId && nextId === internalSavingId) return;
  clearSavedBadgeTimer();
  showSavedBadge.value = false;
  savingGraceActive.value = false;
  if (nextId) {
    openCard(nextId, { persist: false });
  } else {
    abortController(resolveController);
    resolveController = null;
    resolveSeq += 1;
    activeCardId.value = "";
    loading.value = false;
    errorMsg.value = "";
    result.value = null;
    syncCards();
  }
});

watch(
  () => [
    props.birthDatetimeLocal,
    props.gender,
    props.fullBirthName,
    props.currentName,
    props.asOfIso,
    props.referenceYear,
    props.timezone,
    tinhSinh.value,
    kinhDoSinh.value,
  ],
  (nextVals, prevVals) => {
    const changed = nextVals.some((val, idx) => val !== prevVals?.[idx]);
    if (!changed) return;
    const targetCardId = activeCardId.value || savedCardId.value;
    if (targetCardId) {
      openCard(targetCardId, { persist: false });
    } else {
      result.value = null;
      errorMsg.value = "";
    }
  },
);

onMounted(() => {
  if (savedCardId.value) {
    openCard(savedCardId.value, { persist: false });
  } else {
    syncCards();
  }
});

onBeforeUnmount(() => {
  abortController(listController);
  abortController(resolveController);
  clearSavedBadgeTimer();
  listController = null;
  resolveController = null;
  resolveSeq += 1;
});
</script>

<template>
  <section
    class="ts6-wrap"
    data-test="tam-su-6-the"
    aria-label="6 thẻ tâm sự đời thực"
  >
    <header class="ts6-head">
      <div class="ts6-head-text">
        <p class="ts6-kicker">
          {{ hideCardGrid ? "Đã lưu trong hồ sơ · Đổi lại tại Sổ tay Hồ sơ Tri Kỷ" : "Chạm một chạm · Không cần nhập câu hỏi" }}
        </p>
        <h2 class="ts6-title">
          {{ hideCardGrid ? drawerTitle : "Bạn đang bận lòng điều gì tuần này?" }}
        </h2>
      </div>
    </header>

    <div
      v-if="!hideCardGrid"
      class="ts6-grid"
      data-test="ts6-card-grid"
      role="group"
      aria-label="Chọn một trong 6 thẻ tâm sự"
    >
      <button
        v-for="card in cards"
        :key="card.id"
        :ref="(el) => setCardRef(card.id, el)"
        type="button"
        class="ts6-card-btn"
        :class="{ 'ts6-card-btn--active': activeCardId === card.id }"
        :data-card-id="card.id"
        :aria-pressed="activeCardId === card.id ? 'true' : 'false'"
        @click="openCard(card.id)"
      >
        <span class="ts6-icon" aria-hidden="true">
          <svg v-if="card.icon === 'compass'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="12" cy="12" r="9" />
            <polygon points="10,14 14,10 15.5,8.5 11.5,10 10,14" />
          </svg>
          <svg v-else-if="card.icon === 'route'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <circle cx="6" cy="19" r="2.2" />
            <circle cx="18" cy="5" r="2.2" />
            <path d="M8.2 19h5.3a3.5 3.5 0 0 0 0-7h-3a3.5 3.5 0 0 1 0-7H15.8" />
          </svg>
          <svg v-else-if="card.icon === 'shield'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 3l7 3v5c0 4.8-3 8.2-7 10-4-1.8-7-5.2-7-10V6l7-3z" />
            <path d="M9.5 12l1.8 1.8L15 10" />
          </svg>
          <svg v-else-if="card.icon === 'heart'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 20s-7-4.4-7-10a4.2 4.2 0 0 1 7-2.9A4.2 4.2 0 0 1 19 10c0 5.6-7 10-7 10z" />
          </svg>
          <svg v-else-if="card.icon === 'sprout'" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 20V11" />
            <path d="M12 12c0-4-3.2-6-6.5-6 0 3.3 2.1 6 6.5 6z" />
            <path d="M12 14c0-3.6 2.8-5.5 6.5-5.5 0 3.1-2.2 5.5-6.5 5.5z" />
          </svg>
          <svg v-else viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
            <path d="M6 19C6 11 11 5 19 5c0 8-6 13-13 14z" />
            <path d="M6 19l8-8" />
          </svg>
        </span>
        <span class="ts6-card-body">
          <span class="ts6-card-title">{{ card.title }}</span>
          <span class="ts6-card-prompt">{{ card.short_prompt || card.subtitle }}</span>
        </span>
      </button>
    </div>

    <div
      v-if="activeCardId"
      class="ts6-panel"
      data-test="ts6-result-panel"
      role="region"
      :aria-labelledby="panelLabelId"
      aria-live="polite"
      @keydown.esc="onPanelKeydown"
    >
      <div class="ts6-panel-bar">
        <div class="ts6-panel-meta">
          <span :id="panelLabelId" class="ts6-panel-label">{{ drawerTitle }}</span>
          <span v-if="yearBadge" class="ts6-year-pill">{{ yearBadge }}</span>
          <span
            v-if="showSavedBadge"
            class="ts6-saved-badge"
            data-test="ts6-saved-badge"
            role="status"
            aria-live="polite"
          >
            ✓ Đã lưu vào hồ sơ
          </span>
        </div>
        <button
          v-if="!hideCardGrid"
          type="button"
          class="ts6-dismiss-btn"
          data-test="ts6-dismiss"
          @click="dismissResult"
        >
          Để lúc khác
        </button>
      </div>

      <p v-if="loading" class="ts6-status" data-test="ts6-loading" role="status">
        Đang soi nhịp tuần này cho bạn…
      </p>

      <div v-else-if="errorMsg" class="ts6-error" data-test="ts6-error" role="alert">
        <p>{{ errorMsg }}</p>
        <button
          type="button"
          class="ts6-retry-btn"
          data-test="ts6-retry"
          @click="openCard(activeCardId, { persist: !savedCardId })"
        >
          Chạm thử lại
        </button>
      </div>

      <TruyXuat3LopDrawer
        v-else-if="result"
        :tieu-de="drawerTitle"
        :tom-tat10s="drawerSummary"
        :goi-y-hanh-dong="drawerActionHint"
        :nguyen-ly="drawerPrinciple"
        :chi-tiet-nguyen-ly="drawerPrincipleDetails"
        :nguon-list="drawerSources"
      />
    </div>
  </section>
</template>

<style scoped>
.ts6-wrap {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1.15rem;
  border-radius: 14px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
}

.ts6-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  justify-content: space-between;
  gap: 0.5rem;
}

.ts6-kicker {
  margin: 0 0 0.25rem;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--read-accent);
}

.ts6-title {
  margin: 0;
  font-size: 1.18rem;
  line-height: 1.35;
  color: var(--read-heading);
}

.ts6-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.75rem;
}

.ts6-card-btn {
  display: flex;
  align-items: flex-start;
  gap: 0.7rem;
  width: 100%;
  min-height: 76px;
  padding: 0.85rem 0.9rem;
  border-radius: 12px;
  border: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
  color: var(--read-text);
  text-align: left;
  font: inherit;
  cursor: pointer;
  transition: background-color 160ms ease-out, border-color 160ms ease-out, transform 160ms ease-out;
}

.ts6-card-btn:hover {
  background: var(--read-overlay-hover);
  border-color: var(--read-border-strong);
  transform: translateY(-1px);
}

.ts6-card-btn:focus-visible {
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

.ts6-card-btn--active {
  background: var(--read-cite-bg);
  border-color: var(--read-border-strong);
}

.ts6-icon {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 9px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-accent);
}

.ts6-icon svg {
  width: 18px;
  height: 18px;
}

.ts6-card-body {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  min-width: 0;
}

.ts6-card-title {
  font-size: 0.96rem;
  font-weight: 700;
  line-height: 1.3;
  color: var(--read-heading);
}

.ts6-card-prompt {
  font-size: 0.82rem;
  line-height: 1.42;
  color: var(--read-text-dim);
}

.ts6-panel {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.95rem;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
}

.ts6-panel-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.5rem;
}

.ts6-panel-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.ts6-panel-label {
  font-size: 0.92rem;
  font-weight: 700;
  color: var(--read-heading);
}

.ts6-year-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.16rem 0.55rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: 0.76rem;
  font-weight: 600;
}

.ts6-saved-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.16rem 0.55rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-green);
  font-size: 0.76rem;
  font-weight: 600;
}

.ts6-dismiss-btn,
.ts6-retry-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 0.9rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-heading);
  font: inherit;
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 160ms ease-out;
}

.ts6-dismiss-btn:hover,
.ts6-retry-btn:hover {
  background: var(--read-overlay-hover);
}

.ts6-dismiss-btn:focus-visible,
.ts6-retry-btn:focus-visible {
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

.ts6-status {
  margin: 0;
  padding: 0.85rem 1rem;
  border-radius: 8px;
  background: var(--read-surface);
  color: var(--read-text-soft);
  font-size: 0.92rem;
}

.ts6-error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.85rem 1rem;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.9rem;
  line-height: 1.5;
}

.ts6-error p {
  margin: 0;
  flex: 1 1 220px;
}

@media (max-width: 760px) {
  .ts6-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 440px) {
  .ts6-wrap {
    padding: 0.9rem;
  }
  .ts6-grid {
    grid-template-columns: 1fr;
  }
}

@media (prefers-reduced-motion: reduce) {
  .ts6-card-btn,
  .ts6-dismiss-btn,
  .ts6-retry-btn {
    transition: none;
  }
  .ts6-card-btn:hover {
    transform: none;
  }
}
</style>
