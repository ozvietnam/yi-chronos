<script>
let cardInstanceCounter = 0;
</script>

<script setup>
/**
 * Bù khuyết Ngũ hành & Thần Số Người Thương / Cộng Sự (Tầng 7, decisions/0063, decisions/0064).
 * Nguyên tắc Ba Không: không ô nhập tự do, không gọi LLM, không hiển thị phí dịch vụ.
 * Khớp hợp đồng build_tang_7_companions_summary; chỉ ghi số lượng phi định danh vào
 * vòng `circle` của `useSoulmateProfile` (Zero-PII) khi kết quả đến từ `companions` thật
 * hoặc khi bật tường minh `persistCircle` để ẩn lời mời lặp lại.
 */
import { computed, onBeforeUnmount, ref, watch } from "vue";
import { currentUser, isAuthenticated, sessionToken } from "../stores/authStore.js";
import { activePerson } from "../stores/userDataStore.js";
import { useSoulmateProfile } from "../composables/useSoulmateProfile.js";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const props = defineProps({
  summary: { type: Object, default: null },
  selfProfile: { type: Object, default: null },
  companions: { type: Array, default: () => [] },
  referenceYear: { type: Number, default: null },
  timezone: { type: String, default: "Asia/Ho_Chi_Minh" },
  endpoint: { type: String, default: "/api/cross-paradigm/bu-khuyet-tang-7" },
  persistCircle: { type: Boolean, default: false },
});

const instanceId = `bkt7-${++cardInstanceCounter}`;
const headingId = `${instanceId}-heading`;
const emptyHeadingId = `${instanceId}-empty-heading`;
const yearHeadingId = `${instanceId}-year-heading`;
const listHeadingId = `${instanceId}-list-heading`;

const API_BASE = (import.meta.env.VITE_API_BASE || "").trim().replace(/\/+$/, "");
const SAVED_BADGE_MS = 1500;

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

const savedCircleLayer = computed(() => soulmateProfile.layers.value?.circle || null);
const hasSavedCircle = computed(() => {
  const c = savedCircleLayer.value;
  if (!c || typeof c !== "object") return false;
  return Boolean(c.relation || c.label || (typeof c.count === "number" && c.count > 0));
});
const savedCircleCount = computed(() => {
  const n = savedCircleLayer.value?.count;
  return typeof n === "number" && Number.isInteger(n) && n > 0 ? n : 0;
});

const PD_RE = /public[-_\s]+domain/gi;
const RAW_SP_RE = /\bsp_[a-z0-9_]+/gi;
const RAW_URN_RE = /urn:y[i]:\S+/gi;
const CJK_RE = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+/g;

const RELATION_LABELS = Object.freeze({
  spouse: "Bạn đời / Người thương",
  child: "Con cái",
  partner: "Cộng sự",
});

const ELEMENT_LABELS = Object.freeze({
  kim: "Kim",
  "mộc": "Mộc",
  "thủy": "Thủy",
  "hỏa": "Hỏa",
  "thổ": "Thổ",
});

const VERDICT_LABELS = Object.freeze({
  "thuận": "Thuận đà",
  trung: "Ổn định",
  "hỗn tạp": "Đan xen",
  "thử thách": "Cần chắc bước",
});

const LINE_FACET_LABELS = Object.freeze([
  "Ngũ hành bù trừ",
  "Thần Số tương giao",
  "Nhịp phối hợp năm",
]);

function cleanText(raw) {
  return String(raw || "")
    .replace(PD_RE, "cổ thư phạm vi công cộng")
    .replace(RAW_SP_RE, "")
    .replace(RAW_URN_RE, "")
    .replace(CJK_RE, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

function formatElement(el) {
  const key = String(el || "").trim().toLowerCase();
  return ELEMENT_LABELS[key] || cleanText(el);
}

function formatVerdict(verdict) {
  const key = String(verdict || "").trim().toLowerCase();
  return VERDICT_LABELS[key] || cleanText(verdict) || "Ổn định";
}

function formatRelationLabel(item) {
  const direct = cleanText(item?.relation_label_vi || "");
  if (direct) return direct;
  const rel = String(item?.relation || "spouse").trim().toLowerCase();
  return RELATION_LABELS[rel] || "Người đồng hành";
}

function hasObjectContent(obj) {
  if (!obj || typeof obj !== "object" || Array.isArray(obj)) return false;
  return Object.values(obj).some((val) => {
    if (val === null || val === undefined) return false;
    if (typeof val === "string") return val.trim().length > 0;
    return true;
  });
}

function friendlyError(status) {
  if (status === 404) {
    return "Góc đối chiếu người đồng hành tạm chưa sẵn sàng. Bạn có thể ghé lại sau ít phút nhé.";
  }
  if (status === 429) {
    return "Bạn vừa thao tác khá nhanh. Xin nghỉ một nhịp rồi thử lại nhé.";
  }
  if (status === 400 || status === 422) {
    return "Thông tin ngày sinh chưa khớp định dạng. Bạn có thể kiểm tra lại hồ sơ rồi thử lại nhé.";
  }
  if (status === 503 || status >= 500 || !status) {
    return "Góc bù khuyết đang tạm bận hoặc mạng vừa gián đoạn. Xin chờ một chút rồi thử lại nhé.";
  }
  return "Chưa mở được phần đối chiếu lúc này. Xin thử lại sau ít giây nhé.";
}

function resolveEndpointUrl(rawEndpoint) {
  const ep = String(rawEndpoint || "").trim() || "/api/cross-paradigm/bu-khuyet-tang-7";
  if (/^https?:\/\//i.test(ep)) return ep;
  const normalizedPath = ep.startsWith("/") ? ep : `/${ep}`;
  return `${API_BASE}${normalizedPath}`;
}

function isValidYear(val) {
  return typeof val === "number" && Number.isInteger(val) && val >= 1900 && val <= 2100;
}

const fetchedSummary = ref(null);
const loading = ref(false);
const errorMsg = ref("");
const collapsedMap = ref({});
const showSavedBadge = ref(false);

let activeController = null;
let requestSeq = 0;
let savedBadgeTimer = null;

function clearSavedBadgeTimer() {
  if (savedBadgeTimer !== null) {
    clearTimeout(savedBadgeTimer);
    savedBadgeTimer = null;
  }
}

function flashSavedBadge() {
  clearSavedBadgeTimer();
  showSavedBadge.value = true;
  savedBadgeTimer = setTimeout(() => {
    showSavedBadge.value = false;
    savedBadgeTimer = null;
  }, SAVED_BADGE_MS);
}

function abortActive() {
  if (!activeController) return;
  try {
    activeController.abort();
  } catch {
    /* bỏ qua lỗi hủy yêu cầu */
  }
  activeController = null;
}

const hasExternalSummary = computed(() => {
  if (!props.summary || typeof props.summary !== "object" || Array.isArray(props.summary)) {
    return false;
  }
  return (
    Object.prototype.hasOwnProperty.call(props.summary, "items")
    || Object.prototype.hasOwnProperty.call(props.summary, "self_year_cross")
    || Object.prototype.hasOwnProperty.call(props.summary, "method_id")
  );
});

const validCompanions = computed(() =>
  (Array.isArray(props.companions) ? props.companions : []).filter(
    (entry) => entry && typeof entry === "object" && !Array.isArray(entry),
  ),
);

const shouldPersistCircle = computed(() =>
  Boolean(props.persistCircle || (!hasExternalSummary.value && validCompanions.value.length >= 1)),
);

const canAutoFetch = computed(
  () =>
    !hasExternalSummary.value
    && hasObjectContent(props.selfProfile)
    && validCompanions.value.length >= 1,
);

const activeSummary = computed(() => {
  if (hasExternalSummary.value) return props.summary;
  return fetchedSummary.value;
});

function buildRequestBody() {
  const tz = String(props.timezone || "").trim() || "Asia/Ho_Chi_Minh";
  const body = {
    self_profile: props.selfProfile,
    companions: validCompanions.value,
    timezone: tz,
  };
  if (isValidYear(props.referenceYear)) {
    body.reference_year = props.referenceYear;
  }
  return body;
}

async function fetchSummary() {
  if (!canAutoFetch.value) {
    abortActive();
    loading.value = false;
    errorMsg.value = "";
    fetchedSummary.value = null;
    return;
  }

  abortActive();
  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  activeController = controller;
  const seq = ++requestSeq;

  loading.value = true;
  errorMsg.value = "";

  try {
    const opts = {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      body: JSON.stringify(buildRequestBody()),
    };
    if (controller) opts.signal = controller.signal;

    const resp = await fetch(resolveEndpointUrl(props.endpoint), opts);
    if (seq !== requestSeq) return;
    if (!resp || !resp.ok) {
      fetchedSummary.value = null;
      errorMsg.value = friendlyError(resp?.status || 0);
      return;
    }

    const data = await resp.json().catch(() => null);
    if (seq !== requestSeq) return;
    const validShape =
      data
      && typeof data === "object"
      && !Array.isArray(data)
      && (Array.isArray(data.items) || (data.self_year_cross && typeof data.self_year_cross === "object"));
    if (!validShape) {
      fetchedSummary.value = null;
      errorMsg.value = friendlyError(500);
      return;
    }

    fetchedSummary.value = data;
    collapsedMap.value = {};
  } catch (err) {
    if (seq !== requestSeq || err?.name === "AbortError") return;
    fetchedSummary.value = null;
    errorMsg.value = friendlyError(0);
  } finally {
    if (seq === requestSeq) {
      activeController = null;
      loading.value = false;
    }
  }
}

const syncKey = computed(() => {
  if (hasExternalSummary.value) return "external";
  if (!canAutoFetch.value) return "empty";
  try {
    return JSON.stringify({
      ep: resolveEndpointUrl(props.endpoint),
      yr: isValidYear(props.referenceYear) ? props.referenceYear : null,
      tz: String(props.timezone || "").trim() || "Asia/Ho_Chi_Minh",
      self: props.selfProfile,
      comps: validCompanions.value,
    });
  } catch {
    return `fallback-${validCompanions.value.length}`;
  }
});

watch(
  syncKey,
  (nextKey) => {
    if (nextKey === "external") {
      abortActive();
      requestSeq += 1;
      loading.value = false;
      errorMsg.value = "";
      fetchedSummary.value = null;
      return;
    }
    if (nextKey === "empty") {
      abortActive();
      requestSeq += 1;
      loading.value = false;
      errorMsg.value = "";
      fetchedSummary.value = null;
      return;
    }
    fetchedSummary.value = null;
    fetchSummary();
  },
  { immediate: true },
);

watch(
  () => props.summary,
  () => {
    collapsedMap.value = {};
  },
);

onBeforeUnmount(() => {
  abortActive();
  clearSavedBadgeTimer();
  requestSeq += 1;
});

const selfCross = computed(() => {
  const sc = activeSummary.value?.self_year_cross;
  return sc && typeof sc === "object" ? sc : null;
});

const yearBadge = computed(() => {
  const yr = activeSummary.value?.reference_year ?? selfCross.value?.reference_year;
  const cc = cleanText(
    activeSummary.value?.reference_year_can_chi || selfCross.value?.reference_year_can_chi || "",
  );
  if (cc && yr) return `Năm ${cc} ${yr}`;
  if (yr) return `Năm ${yr}`;
  return "";
});

const overallNote = computed(() => cleanText(activeSummary.value?.overall_note || ""));

const solarBoundaryNote = computed(() =>
  cleanText(
    selfCross.value?.solar_term_boundary_note
    || activeSummary.value?.solar_term_boundary_note
    || "",
  ),
);

const topElements = computed(() =>
  (Array.isArray(activeSummary.value?.top_complement_elements)
    ? activeSummary.value.top_complement_elements
    : []
  )
    .map((el) => formatElement(el))
    .filter(Boolean),
);

const rawItems = computed(() =>
  (Array.isArray(activeSummary.value?.items) ? activeSummary.value.items : []).filter(
    (entry) => entry && typeof entry === "object",
  ),
);

const normalizedItems = computed(() =>
  rawItems.value.map((item, idx) => {
    const rel = String(item.relation || "spouse").trim().toLowerCase();
    const relationLabel = formatRelationLabel(item);
    const slotLabel = cleanText(item.slot_label || "") || `${relationLabel} #${idx + 1}`;
    const lines = (Array.isArray(item.ba_dong_bu_tru) ? item.ba_dong_bu_tru : [])
      .map((line) => cleanText(line))
      .filter(Boolean)
      .slice(0, 3);
    const harmony = item.harmony_score && typeof item.harmony_score === "object"
      ? item.harmony_score
      : {};
    const harmonyLabel = cleanText(harmony.harmony_label || "");
    const rawPct = typeof harmony.harmony_pct === "number" ? harmony.harmony_pct : 0;
    const harmonyPct = Math.max(0, Math.min(100, Math.round(rawPct)));
    const hasHarmonyScore = Boolean(harmonyLabel && harmonyLabel !== "Chưa đủ dữ liệu");
    const listenCount =
      typeof harmony.listen_points_count === "number" && harmony.listen_points_count > 0
        ? harmony.listen_points_count
        : 0;
    const harmonyTone =
      !hasHarmonyScore
        ? "neutral"
        : harmonyPct >= 70
          ? "high"
          : harmonyPct >= 50
            ? "mid"
            : "low";

    const nh = item.ngu_hanh_complement && typeof item.ngu_hanh_complement === "object"
      ? item.ngu_hanh_complement
      : {};
    const partnerHelpsSelf = (Array.isArray(nh.partner_helps_self) ? nh.partner_helps_self : [])
      .map(formatElement)
      .filter(Boolean);
    const selfHelpsPartner = (Array.isArray(nh.self_helps_partner) ? nh.self_helps_partner : [])
      .map(formatElement)
      .filter(Boolean);
    const yc = item.year_cross && typeof item.year_cross === "object" ? item.year_cross : {};
    const notes = (Array.isArray(item.data_completeness?.notes) ? item.data_completeness.notes : [])
      .map((n) => cleanText(n))
      .filter(Boolean);

    return {
      key: `${rel}-${item.slot_index || idx}-${idx}`,
      relation: rel,
      relationLabel,
      slotLabel,
      lines,
      harmonyLabel: harmonyLabel || "Chưa đủ dữ liệu",
      harmonyPct,
      hasHarmonyScore,
      harmonyTone,
      listenCount,
      scoreBasis: cleanText(harmony.score_basis || ""),
      partnerHelpsSelf,
      selfHelpsPartner,
      commonDungThan: Boolean(nh.common_dung_than && nh.self_dung_than),
      selfDungThanLabel: formatElement(nh.self_dung_than || ""),
      pairYearNote: cleanText(yc.pair_year_note || ""),
      priorityAction: cleanText(yc.priority_action || ""),
      selfPersonalYear: yc.self_personal_year ?? null,
      partnerPersonalYear: yc.partner_personal_year ?? null,
      framingNote: cleanText(item.framing_note || ""),
      notes,
    };
  }),
);

async function recordCircleCompletion(count) {
  if (!shouldPersistCircle.value) return;
  const safeCount = Math.max(1, Math.min(50, Math.trunc(Number(count) || 0)));
  if (safeCount < 1) return;
  const existing = soulmateProfile.layers.value?.circle || {};
  if (typeof existing.count === "number" && existing.count === safeCount) return;
  const payload = { count: safeCount };
  if (existing.relation) payload.relation = existing.relation;
  if (existing.label) payload.label = existing.label;
  const effectiveLoggedIn = Boolean(isAuthenticated.value);
  const effectivePersonId = numericPersonId.value;
  const res = await soulmateProfile.saveLayer("circle", payload, {
    userId: soulmateUserId.value,
    personId: effectivePersonId,
    isLoggedIn: effectiveLoggedIn,
    sessionToken: sessionToken.value || "",
    requireServer: Boolean(effectiveLoggedIn && effectivePersonId),
  });
  if (res?.ok && res.persisted !== "memory") {
    flashSavedBadge();
  }
}

watch(
  [() => normalizedItems.value.length, shouldPersistCircle, numericPersonId],
  ([len, canPersist]) => {
    if (len >= 1 && canPersist) {
      recordCircleCompletion(len);
    }
  },
  { immediate: true },
);

const showEmptyState = computed(
  () => !loading.value && !errorMsg.value && normalizedItems.value.length === 0 && !hasSavedCircle.value,
);

const showSavedCircleNotice = computed(
  () => !loading.value && !errorMsg.value && normalizedItems.value.length === 0 && hasSavedCircle.value,
);

function itemHeadingId(idx) {
  return `${instanceId}-item-${idx}-heading`;
}

function itemBodyId(idx) {
  return `${instanceId}-item-${idx}-body`;
}

function isExpanded(key) {
  return !collapsedMap.value[key];
}

function toggleItem(key) {
  collapsedMap.value = {
    ...collapsedMap.value,
    [key]: !collapsedMap.value[key],
  };
}

const drawerSources = computed(() => {
  const seen = new Set();
  const list = [];
  const candidates = [];
  if (Array.isArray(activeSummary.value?.sources)) {
    candidates.push(...activeSummary.value.sources);
  }
  if (Array.isArray(selfCross.value?.sources)) {
    candidates.push(...selfCross.value.sources);
  }
  for (const item of rawItems.value) {
    if (Array.isArray(item.sources)) candidates.push(...item.sources);
  }
  for (const src of candidates) {
    if (!src || typeof src !== "object") continue;
    const id = String(src.book_id || "").trim();
    const title = cleanText(src.title_vi || "");
    if (!id || !title || seen.has(id)) continue;
    seen.add(id);
    list.push({ kind: "book", id, title });
  }
  return list;
});

const drawerTitle = computed(() => {
  if (yearBadge.value) return `${yearBadge.value} · Tư liệu đối chiếu Tầng 7`;
  return "Tư liệu đối chiếu Tầng 7";
});

const drawerSummary = computed(() =>
  cleanText(selfCross.value?.summary_10s || overallNote.value || ""),
);

const drawerAction = computed(() => cleanText(selfCross.value?.priority_action || ""));

const drawerPrinciple = computed(() => {
  const parts = [
    solarBoundaryNote.value,
    cleanText(selfCross.value?.framing_note || rawItems.value[0]?.framing_note || ""),
  ].filter(Boolean);
  return parts.join(" ");
});

const drawerDetails = computed(() => {
  const details = [];
  const bridge = cleanText(selfCross.value?.element_bridge?.bridge_note || "");
  if (bridge) details.push(bridge);
  if (topElements.value.length) {
    details.push(`Các hành được tiếp sức nhiều nhất: ${topElements.value.join(", ")}.`);
  }
  const seenBasis = new Set();
  for (const item of normalizedItems.value) {
    if (item.scoreBasis && !seenBasis.has(item.scoreBasis)) {
      seenBasis.add(item.scoreBasis);
      details.push(item.scoreBasis);
    }
  }
  return details;
});

const showDrawer = computed(() => Boolean(activeSummary.value && drawerSources.value.length > 0));
</script>

<template>
  <section
    class="bkt7-wrap"
    role="region"
    :aria-labelledby="headingId"
    data-test="bu-khuyet-tang-7"
  >
    <header class="bkt7-head">
      <div class="bkt7-head-text">
        <p class="bkt7-kicker">Tầng 7 · Bù khuyết Ngũ hành &amp; Thần Số</p>
        <h2 :id="headingId" class="bkt7-title">Người thương &amp; Cộng sự</h2>
      </div>
      <div class="bkt7-head-badges">
        <span
          v-if="showSavedBadge"
          class="bkt7-saved-badge"
          data-test="bkt7-saved-badge"
          role="status"
          aria-live="polite"
        >
          ✓ Đã lưu vào hồ sơ
        </span>
        <span v-if="yearBadge" class="bkt7-year-pill" data-test="bkt7-year-badge">
          {{ yearBadge }}
        </span>
      </div>
    </header>

    <p v-if="overallNote" class="bkt7-overall" data-test="bkt7-overall-note">
      {{ overallNote }}
    </p>

    <p v-if="loading" class="bkt7-status" data-test="bkt7-loading" role="status">
      Đang đối chiếu nhịp bù trừ cho bạn và người đồng hành…
    </p>

    <div v-else-if="errorMsg" class="bkt7-error" data-test="bkt7-error" role="alert">
      <p>{{ errorMsg }}</p>
      <button
        v-if="canAutoFetch"
        type="button"
        class="bkt7-btn"
        data-test="bkt7-retry"
        @click="fetchSummary"
      >
        Thử lại
      </button>
    </div>

    <template v-else>
      <section
        v-if="selfCross"
        class="bkt7-year-cross"
        role="region"
        :aria-labelledby="yearHeadingId"
        data-test="bkt7-year-cross"
      >
        <h3 :id="yearHeadingId" class="bkt7-section-title">
          Giao thoa Năm Cá Nhân × Lưu Niên
        </h3>

        <div class="bkt7-chips">
          <span v-if="selfCross.personal_year !== null && selfCross.personal_year !== undefined" class="bkt7-chip">
            Năm Cá Nhân {{ selfCross.personal_year }}
            <template v-if="selfCross.personal_year_element">
              · hành {{ formatElement(selfCross.personal_year_element) }}
            </template>
          </span>
          <span v-if="selfCross.reference_year_can_chi" class="bkt7-chip">
            Lưu Niên {{ cleanText(selfCross.reference_year_can_chi) }} · {{ formatVerdict(selfCross.luu_nien_verdict) }}
          </span>
          <span v-if="selfCross.dung_than_element" class="bkt7-chip bkt7-chip--jade">
            Dụng Thần {{ formatElement(selfCross.dung_than_element) }}
          </span>
          <span v-if="selfCross.lap_xuan_local_date" class="bkt7-chip bkt7-chip--muted">
            Lập Xuân {{ cleanText(selfCross.lap_xuan_local_date) }}
          </span>
        </div>

        <p v-if="cleanText(selfCross.summary_10s)" class="bkt7-summary-text">
          {{ cleanText(selfCross.summary_10s) }}
        </p>

        <p v-if="cleanText(selfCross.priority_action)" class="bkt7-action-box">
          {{ cleanText(selfCross.priority_action) }}
        </p>

        <p
          v-if="cleanText(selfCross.element_bridge?.bridge_note)"
          class="bkt7-bridge-note"
        >
          {{ cleanText(selfCross.element_bridge.bridge_note) }}
        </p>

        <p v-if="solarBoundaryNote" class="bkt7-boundary" data-test="bkt7-boundary-note">
          {{ solarBoundaryNote }}
        </p>
      </section>

      <div v-if="topElements.length && normalizedItems.length" class="bkt7-top-els">
        <span class="bkt7-top-label">Hành được tiếp sức nhiều nhất:</span>
        <span v-for="el in topElements" :key="el" class="bkt7-chip bkt7-chip--jade">
          {{ el }}
        </span>
      </div>

      <section
        v-if="normalizedItems.length"
        class="bkt7-list-wrap"
        role="region"
        :aria-labelledby="listHeadingId"
      >
        <h3 :id="listHeadingId" class="bkt7-section-title">
          3 dòng bù trừ theo từng người đồng hành
        </h3>

        <div class="bkt7-list">
          <article
            v-for="(item, idx) in normalizedItems"
            :key="item.key"
            class="bkt7-item"
            role="region"
            :aria-labelledby="itemHeadingId(idx)"
            :data-relation="item.relation"
            :data-test="`bkt7-item-${idx}`"
          >
            <div class="bkt7-item-head">
              <div class="bkt7-item-meta">
                <span class="bkt7-role-badge" :data-role-type="item.relation">
                  {{ item.relationLabel }}
                </span>
                <h4 :id="itemHeadingId(idx)" class="bkt7-item-title">
                  {{ item.slotLabel }}
                </h4>
              </div>

              <div class="bkt7-item-actions">
                <span
                  class="bkt7-harmony-pill"
                  :class="`bkt7-harmony-pill--${item.harmonyTone}`"
                  data-test="bkt7-harmony-pill"
                >
                  {{ item.harmonyLabel }}
                  <template v-if="item.hasHarmonyScore">
                    · {{ item.harmonyPct }}%
                  </template>
                </span>
                <span v-if="item.listenCount > 0" class="bkt7-listen-pill" data-test="bkt7-listen-pill">
                  Cần lắng nghe: {{ item.listenCount }} điểm
                </span>
                <span v-else-if="item.hasHarmonyScore" class="bkt7-listen-pill bkt7-listen-pill--calm" data-test="bkt7-listen-pill">
                  Nhịp khá êm
                </span>

                <button
                  type="button"
                  class="bkt7-btn bkt7-toggle-btn"
                  :aria-expanded="isExpanded(item.key) ? 'true' : 'false'"
                  :aria-controls="itemBodyId(idx)"
                  :data-test="`bkt7-toggle-${idx}`"
                  @click="toggleItem(item.key)"
                >
                  {{ isExpanded(item.key) ? "Thu gọn" : "Xem tiếp" }}
                </button>
              </div>
            </div>

            <div
              :id="itemBodyId(idx)"
              v-show="isExpanded(item.key)"
              :hidden="!isExpanded(item.key)"
              class="bkt7-item-body"
              :data-test="`bkt7-body-${idx}`"
            >
              <div v-if="item.hasHarmonyScore" class="bkt7-meter-row">
                <div
                  class="bkt7-meter-track"
                  role="progressbar"
                  :aria-valuenow="item.harmonyPct"
                  aria-valuemin="0"
                  aria-valuemax="100"
                  :aria-label="`Nhịp hòa hợp ${item.slotLabel}`"
                >
                  <div
                    class="bkt7-meter-fill"
                    :class="`bkt7-meter-fill--${item.harmonyTone}`"
                    :style="{ width: `${item.harmonyPct}%` }"
                  />
                </div>
                <span class="bkt7-meter-caption">{{ item.harmonyPct }}%</span>
              </div>

              <ol v-if="item.lines.length" class="bkt7-lines" data-test="bkt7-three-lines">
                <li
                  v-for="(line, lineIdx) in item.lines"
                  :key="`${item.key}-line-${lineIdx}`"
                  class="bkt7-line-item"
                >
                  <span class="bkt7-line-facet">{{ LINE_FACET_LABELS[lineIdx] || `Ý ${lineIdx + 1}` }}</span>
                  <p class="bkt7-line-text">{{ line }}</p>
                </li>
              </ol>

              <div
                v-if="item.partnerHelpsSelf.length || item.selfHelpsPartner.length || item.commonDungThan"
                class="bkt7-comp-tags"
              >
                <span v-if="item.partnerHelpsSelf.length" class="bkt7-chip bkt7-chip--jade">
                  Bổ sung cho bạn: {{ item.partnerHelpsSelf.join(", ") }}
                </span>
                <span v-if="item.selfHelpsPartner.length" class="bkt7-chip">
                  Bạn tiếp sức lại: {{ item.selfHelpsPartner.join(", ") }}
                </span>
                <span v-if="item.commonDungThan" class="bkt7-chip bkt7-chip--jade">
                  Chung Dụng Thần {{ item.selfDungThanLabel }}
                </span>
              </div>

              <div v-if="item.pairYearNote || item.priorityAction" class="bkt7-pair-year">
                <div class="bkt7-pair-year-head">
                  <span>Giao thoa năm đôi</span>
                  <span v-if="item.selfPersonalYear !== null && item.partnerPersonalYear !== null" class="bkt7-py-pair">
                    Bạn: số {{ item.selfPersonalYear }} · Phía kia: số {{ item.partnerPersonalYear }}
                  </span>
                </div>
                <p v-if="item.pairYearNote" class="bkt7-pair-year-note">{{ item.pairYearNote }}</p>
                <p v-if="item.priorityAction" class="bkt7-pair-action">
                  Gợi ý nhỏ: {{ item.priorityAction }}
                </p>
              </div>

              <ul v-if="item.notes.length" class="bkt7-notes">
                <li v-for="(note, nIdx) in item.notes" :key="`${item.key}-n-${nIdx}`">
                  {{ note }}
                </li>
              </ul>

              <p v-if="item.framingNote" class="bkt7-framing">{{ item.framingNote }}</p>
            </div>
          </article>
        </div>
      </section>

      <div
        v-if="showEmptyState"
        class="bkt7-empty"
        role="region"
        :aria-labelledby="emptyHeadingId"
        data-test="bkt7-empty"
      >
        <h3 :id="emptyHeadingId" class="bkt7-empty-title">
          Mời bạn thêm một người thương hoặc cộng sự
        </h3>
        <p class="bkt7-empty-copy">
          Khi có ngày sinh của bạn đời, con cái hoặc cộng sự, góc này sẽ hiện 3 dòng bù trừ Ngũ hành
          và Thần Số cùng nhịp hòa hợp theo năm để hai bên hiểu nhau nhẹ nhàng hơn.
        </p>
      </div>

      <p
        v-else-if="showSavedCircleNotice"
        class="bkt7-saved-note"
        data-test="bkt7-saved-note"
      >
        Đã ghi nhận
        {{ savedCircleCount > 0 ? `${savedCircleCount} người đồng hành` : "hồ sơ người đồng hành" }}
        trong Sổ tay Hồ sơ Tri Kỷ.
      </p>

      <TruyXuat3LopDrawer
        v-if="showDrawer"
        class="bkt7-drawer"
        data-test="bkt7-drawer"
        :tieu-de="drawerTitle"
        :tom-tat10s="drawerSummary"
        :goi-y-hanh-dong="drawerAction"
        :nguyen-ly="drawerPrinciple"
        :chi-tiet-nguyen-ly="drawerDetails"
        :nguon-list="drawerSources"
      />
    </template>
  </section>
</template>

<style scoped>
.bkt7-wrap {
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

.bkt7-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.6rem;
}

.bkt7-head-text {
  min-width: 0;
}

.bkt7-kicker {
  margin: 0 0 0.2rem;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--read-accent);
}

.bkt7-title {
  margin: 0;
  font-size: 1.18rem;
  line-height: 1.35;
  color: var(--read-heading);
}

.bkt7-head-badges {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.bkt7-saved-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.24rem 0.62rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-green);
  font-size: 0.78rem;
  font-weight: 600;
}

.bkt7-saved-note {
  margin: 0;
  padding: 0.8rem 0.95rem;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  font-size: 0.9rem;
  line-height: 1.55;
}

.bkt7-year-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.24rem 0.68rem;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: 0.8rem;
  font-weight: 600;
}

.bkt7-overall {
  margin: 0;
  color: var(--read-text-soft);
  font-size: 0.94rem;
  line-height: 1.6;
}

.bkt7-status {
  margin: 0;
  padding: 0.9rem 1rem;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  font-size: 0.92rem;
}

.bkt7-error {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.9rem 1rem;
  border-radius: 10px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.9rem;
  line-height: 1.5;
}

.bkt7-error p {
  margin: 0;
  flex: 1 1 220px;
}

.bkt7-year-cross {
  display: flex;
  flex-direction: column;
  gap: 0.65rem;
  padding: 0.95rem 1rem;
  border-radius: 12px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}

.bkt7-section-title {
  margin: 0;
  font-size: 0.98rem;
  line-height: 1.35;
  color: var(--read-heading);
}

.bkt7-chips,
.bkt7-top-els,
.bkt7-comp-tags {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.bkt7-top-label {
  font-size: 0.84rem;
  color: var(--read-text-dim);
}

.bkt7-chip {
  display: inline-flex;
  align-items: center;
  padding: 0.18rem 0.56rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: 0.78rem;
  font-weight: 600;
}

.bkt7-chip--jade {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.bkt7-chip--muted {
  background: var(--read-surface);
  color: var(--read-text-dim);
}

.bkt7-summary-text {
  margin: 0;
  font-size: 0.94rem;
  line-height: 1.65;
  color: var(--read-text);
}

.bkt7-action-box {
  margin: 0;
  padding: 0.6rem 0.8rem;
  border-left: 3px solid var(--read-note-accent);
  border-radius: 0 8px 8px 0;
  background: var(--read-note-bg);
  color: var(--read-text-soft);
  font-size: 0.9rem;
  line-height: 1.55;
}

.bkt7-bridge-note {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.55;
  color: var(--read-text-soft);
}

.bkt7-boundary {
  margin: 0;
  padding-top: 0.45rem;
  border-top: 1px solid var(--read-border);
  font-size: 0.82rem;
  line-height: 1.5;
  color: var(--read-text-dim);
}

.bkt7-list-wrap {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.bkt7-list {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.bkt7-item {
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  overflow: hidden;
}

.bkt7-item-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.65rem;
  padding: 0.85rem 1rem;
  background: var(--read-bg-soft);
}

.bkt7-item-meta {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.5rem;
  min-width: 0;
}

.bkt7-role-badge {
  display: inline-flex;
  align-items: center;
  padding: 0.16rem 0.52rem;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-accent);
  font-size: 0.75rem;
  font-weight: 700;
}

.bkt7-item-title {
  margin: 0;
  font-size: 1rem;
  line-height: 1.3;
  color: var(--read-heading);
}

.bkt7-item-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem;
}

.bkt7-harmony-pill,
.bkt7-listen-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.18rem 0.56rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  font-size: 0.76rem;
  font-weight: 600;
}

.bkt7-harmony-pill--high {
  background: var(--read-note-bg);
  color: var(--read-green);
}

.bkt7-harmony-pill--mid {
  background: var(--read-cite-bg);
  color: var(--read-cite-accent);
}

.bkt7-harmony-pill--low {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}

.bkt7-harmony-pill--neutral {
  background: var(--read-surface);
  color: var(--read-text-dim);
}

.bkt7-listen-pill {
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
}

.bkt7-listen-pill--calm {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.bkt7-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 0.85rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-heading);
  font: inherit;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 160ms ease-out;
}

.bkt7-btn:hover {
  background: var(--read-overlay-hover);
}

.bkt7-btn:focus-visible {
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

.bkt7-item-body {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.9rem 1rem 1rem;
  border-top: 1px solid var(--read-border);
}

.bkt7-meter-row {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.bkt7-meter-track {
  flex: 1 1 auto;
  height: 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  overflow: hidden;
}

.bkt7-meter-fill {
  height: 100%;
  border-radius: 999px;
  transition: width 200ms ease-out;
}

.bkt7-meter-fill--high {
  background: var(--read-jade);
}

.bkt7-meter-fill--mid {
  background: var(--read-accent);
}

.bkt7-meter-fill--low {
  background: var(--read-vermilion);
}

.bkt7-meter-caption {
  flex: 0 0 auto;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--read-text-dim);
}

.bkt7-lines {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 0.65rem;
}

.bkt7-line-item {
  padding: 0.7rem 0.8rem;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
}

.bkt7-line-facet {
  display: block;
  margin-bottom: 0.25rem;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.02em;
  color: var(--read-accent);
}

.bkt7-line-text {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.55;
  color: var(--read-text);
}

.bkt7-pair-year {
  display: flex;
  flex-direction: column;
  gap: 0.3rem;
  padding: 0.7rem 0.85rem;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
}

.bkt7-pair-year-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.4rem;
  font-size: 0.8rem;
  font-weight: 700;
  color: var(--read-heading);
}

.bkt7-py-pair {
  font-weight: 600;
  color: var(--read-cite-accent);
}

.bkt7-pair-year-note,
.bkt7-pair-action {
  margin: 0;
  font-size: 0.86rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}

.bkt7-pair-action {
  font-weight: 600;
  color: var(--read-note-accent);
}

.bkt7-notes {
  margin: 0;
  padding-left: 1.15rem;
  font-size: 0.82rem;
  line-height: 1.5;
  color: var(--read-text-dim);
}

.bkt7-framing {
  margin: 0;
  font-size: 0.8rem;
  line-height: 1.48;
  color: var(--read-text-dim);
}

.bkt7-empty {
  padding: 1.1rem;
  border-radius: 12px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-bg-soft);
  text-align: left;
}

.bkt7-empty-title {
  margin: 0 0 0.35rem;
  font-size: 1rem;
  color: var(--read-heading);
}

.bkt7-empty-copy {
  margin: 0;
  font-size: 0.92rem;
  line-height: 1.6;
  color: var(--read-text-soft);
}

@media (max-width: 820px) {
  .bkt7-lines {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 480px) {
  .bkt7-wrap {
    padding: 0.9rem;
  }
  .bkt7-item-head {
    padding: 0.75rem 0.85rem;
  }
  .bkt7-item-body {
    padding: 0.8rem 0.85rem 0.9rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .bkt7-btn,
  .bkt7-meter-fill {
    transition: none;
  }
}
</style>
