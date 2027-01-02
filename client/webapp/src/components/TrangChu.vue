<script setup>
/**
 * Trang đầu (ADR-0031): người lạ vào là thấy trang này làm được gì và nhập được ngày sinh ngay;
 * bấm một nút là có lá số bằng lời thường, không cần tài khoản. Người đã có hồ sơ thì thấy luôn
 * lá số của mình. Phần đọc lấy từ /3-layer/from-birth (mở cho khách, không gọi máy viết).
 */
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, watch } from "vue";
import {
  consumeOpenSoulmateProfile,
  currentUser,
  isAuthenticated,
  sessionToken,
  setupProfile,
} from "../stores/authStore.js";
import { activePerson, loadMyPersons, personLabel, persons, setActivePerson } from "../stores/userDataStore.js";
import { addPerson, updatePerson } from "../stores/profileStore.js";
import { kemTuHoaPhai, phaiTuHoa } from "../composables/useTuHoaPhai.js";
import {
  concernToDomain,
  matchesGenderLens,
  useLifeStageGenderLens,
} from "../composables/useLifeStageGenderLens.js";
import { useReadingPrefs } from "../composables/useReadingPrefs.js";
import { fetchNumerologySnapshot, useSoulmateProfile } from "../composables/useSoulmateProfile.js";
import {
  CADENCE_BEATS,
  CONCERN_TO_DOMAIN,
  CONCERN_TO_EXACT_DILEMMA,
  computeCompletedBeatIds,
  pickActiveBridges,
  useSoulmateCadence,
} from "../composables/useSoulmateCadence.js";
import { requestOpenLocalMirrorTab } from "../utils/localMirrorBridge.js";
import { ghiBuoc } from "../lib/buoc.js";
import { gioSinhCho } from "../lib/gioSinhChon.js";
import { muiCua, muiDangNhap, nhoMui, resolvePersonTimezone } from "../lib/dongHo.js";
import { loiDeHieu, moDangKy, sangMuc } from "../lib/loiDeHieu.js";
import { tranhChuTinhMenh } from "../lib/tranhChuTinh.js";
import { renderMarkdown } from "../utils/tuviMarkdown.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import BonTheKetQua from "./BonTheKetQua.vue";
import GioDongHo from "./GioDongHo.vue";
import GopY from "./GopY.vue";
import HopTranhSao from "./HopTranhSao.vue";
import InlineStoryBridge from "./InlineStoryBridge.vue";
import KhayMotCham from "./KhayMotCham.vue";
import LaSoLuoi from "./LaSoLuoi.vue";
import LuuNguyet2027Card from "./LuuNguyet2027Card.vue";
import TongVan2027Card from "./TongVan2027Card.vue";
import MuoiHaiCung from "./MuoiHaiCung.vue";
import ONgaySinh from "./ONgaySinh.vue";
import PheuMoKhoa from "./PheuMoKhoa.vue";
import QuickTasksPanel from "./QuickTasksPanel.vue";
import ReturningFriendBanner from "./ReturningFriendBanner.vue";
import SoulNameMirrorCard from "./SoulNameMirrorCard.vue";
import TriKyContextCard from "./TriKyContextCard.vue";
import Tang8BatteryAlertCard from "./nhanTuong/Tang8BatteryAlertCard.vue";
import TietKhiGreetingCard from "./nhanTuong/TietKhiGreetingCard.vue";

const nhap = reactive({ ten: "", gioi: "", sinh: "" });
const loiSinh = ref("");
const baoLoi = ref("");
const nhapLai = ref(false);
const ketQua = ref(null);
const dangTai = ref(false);
const hong = ref("");
const viecNhanh = ref(null);
const ngayDangGo = ref("");   // ngày đã gõ dù chưa chọn giờ, đưa sang "Không nhớ giờ sinh?"
const vuaDien = ref("");      // giờ vừa nhận về từ "Tìm lại giờ sinh"
const oKetQua = ref(null);
const hopLaSoCo = ref(null);
const khayWrap = ref(null);
const triKyWrap = ref(null);
const triKyDetails = ref(null);
const pendingSoulmateScroll = ref(false);
const numerologySnapshot = ref(null);
const tranhDangXem = ref(null);
const van2027Tab = ref("tong-van");
const tabTongVan = ref(null);
const tabLuuNguyet = ref(null);
let luot = 0;
let lastFetchedCareerKey = "";
let lastFetchedNumerologyKey = "";

function numerologySig(name, birthDate) {
  const normName = String(name || "").normalize("NFC").replace(/\s+/g, " ").trim().toLowerCase();
  const normDate = String(birthDate || "").trim().slice(0, 10);
  return `${normName}|${normDate}`;
}

function chonTab2027(tab, moveFocus = false) {
  van2027Tab.value = tab;
  if (moveFocus) {
    (tab === "tong-van" ? tabTongVan.value : tabLuuNguyet.value)?.focus?.();
  }
}

const chuTinhMenh = computed(() => tranhChuTinhMenh(ketQua.value?.muoi_hai_cung));

const {
  stage: lifeStage,
  gender: lensGender,
  lens: lifeLens,
  autoLargeFont,
} = useLifeStageGenderLens(activePerson);
const { scale: readingScale } = useReadingPrefs();
const effectiveLargeFont = computed(() => autoLargeFont.value && readingScale.value < 1.15);
const largeFontStyle = computed(() => (effectiveLargeFont.value ? { "--reading-scale": "1.15" } : undefined));

function sanitizeScopePart(raw, fallback, maxLen = 28) {
  const cleaned = String(raw ?? "").trim().replace(/[^A-Za-z0-9_-]/g, "_");
  return (cleaned || fallback).slice(0, maxLen);
}

const realPersonKey = computed(() => (
  String(activePerson.value?.person_key || activePerson.value?.id || "self").trim() || "self"
));

// Backend #2165 nhận person_id: int (> 0) cho PATCH /api/auth/my/persons/{person_id}/layer.
// Nếu không có ID số nguyên dương thì để "" để useSoulmateProfile lưu cục bộ an toàn (0 HTTP 422).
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

const khayScopeKey = computed(() => {
  const safePersonKey = sanitizeScopePart(
    activePerson.value?.person_key || activePerson.value?.id,
    "self",
    36,
  );
  if (isAuthenticated.value) {
    const rawUserId = currentUser.value?.user_id ?? currentUser.value?.id;
    const hasUserId = rawUserId !== null && rawUserId !== undefined && String(rawUserId).trim() !== "";
    if (hasUserId) {
      return `u_${sanitizeScopePart(rawUserId, "0", 24)}_${safePersonKey}`;
    }
    return `anon_${safePersonKey}`;
  }
  return `guest_${safePersonKey}`;
});

const soulmateProfile = useSoulmateProfile({
  activePerson,
  userId: soulmateUserId,
  personId: numericPersonId,
  isLoggedIn: isAuthenticated,
});

const soulmateCadence = useSoulmateCadence({
  userId: soulmateUserId,
  personKey: realPersonKey,
  isAuthenticated,
  sessionLimit: 2,
});

const sessionCompletedBeats = ref([]);
const pendingSubmitBeats = ref([]);
const failedRetryBeats = ref([]);
const confirmingBeats = ref({});
const bridgeStatusNote = ref("");
const beatScopeKey = computed(() => `${khayScopeKey.value}:${String(numericPersonId.value || "")}`);

function addUniqueBeat(listRef, beatId) {
  if (!beatId || listRef.value.includes(beatId)) return;
  listRef.value = [...listRef.value, beatId];
}

function removeBeat(listRef, beatId) {
  if (!listRef.value.includes(beatId)) return;
  listRef.value = listRef.value.filter((id) => id !== beatId);
}

const completedBeatIds = computed(() =>
  computeCompletedBeatIds(soulmateProfile.layers.value, sessionCompletedBeats.value),
);

const trangChuBridges = computed(() => {
  const active = pickActiveBridges({
    completedIds: completedBeatIds.value,
    deferredIds: soulmateCadence.deferredIds.value,
    sessionLimit: 2,
  });
  const stickyIds = new Set([
    ...Object.keys(confirmingBeats.value),
    ...pendingSubmitBeats.value,
    ...failedRetryBeats.value,
  ]);
  if (!stickyIds.size) return active;
  const out = [];
  const seen = new Set();
  for (const beat of CADENCE_BEATS) {
    if (stickyIds.has(beat.id)) {
      out.push(beat);
      seen.add(beat.id);
    }
  }
  for (const beat of active) {
    if (out.length >= 2) break;
    if (!seen.has(beat.id)) {
      out.push(beat);
      seen.add(beat.id);
    }
  }
  return out;
});

const triKyCareer = computed(() => soulmateProfile.layers.value.career || null);
const triKyCareerRole = computed(() => triKyCareer.value?.role || "");
const triKyCalibration = computed(() => soulmateProfile.layers.value.calibration || null);
const triKyBatteryStatus = computed(() => soulmateProfile.layers.value.body_mirror?.battery_status || "chua_ghi");
const triKyBatteryPct = computed(() => soulmateProfile.layers.value.body_mirror?.battery_pct ?? null);
const soulmateCompletedCount = computed(() => soulmateProfile.completedCount.value);
const hasActiveDilemmaBridge = computed(() => trangChuBridges.value.some((b) => b.id === "beat_3_dilemma_check"));

const ROLE_LAYER_TO_API = Object.freeze({
  chu_dn: "chu_dn",
  quan_ly: "quan_ly",
  chuyen_gia: "chuyen_gia",
  nhan_vien: "nhan_vien_vp",
  sinh_vien: "sinh_vien_chuyen_nghe",
  tu_do: "tu_do_noi_tro",
});
const IND_LAYER_TO_API = Object.freeze({
  thuong_mai_xnk: "thuong_mai_xnk",
  tai_chinh_bds: "tai_chinh_bds",
  cong_nghe_sx: "cong_nghe_san_xuat",
  y_duoc_giao_duc: "y_duoc_giao_duc_tu_van",
  nghe_thuat_tt: "nghe_thuat_truyen_thong",
  dich_vu_doi_song: "dich_vu_doi_song",
});

function buildCareerContextPayload(careerLayer) {
  if (!careerLayer || typeof careerLayer !== "object") return null;
  const rawRole = typeof careerLayer.role === "string" ? careerLayer.role.trim() : "";
  const rawInd = typeof careerLayer.industry === "string" ? careerLayer.industry.trim() : "";
  const role = rawRole && Object.hasOwn(ROLE_LAYER_TO_API, rawRole) ? ROLE_LAYER_TO_API[rawRole] : "";
  const industry = rawInd && Object.hasOwn(IND_LAYER_TO_API, rawInd) ? IND_LAYER_TO_API[rawInd] : "";
  if (!role && !industry) return null;
  const out = {};
  if (role) out.role = role;
  if (industry) out.industry = industry;
  return out;
}

const careerContextPayload = computed(() => buildCareerContextPayload(triKyCareer.value));
const careerContextKey = computed(() => (careerContextPayload.value ? JSON.stringify(careerContextPayload.value) : ""));
const soulFullBirthName = computed(() => soulmateProfile.layers.value.full_name?.full_birth_name || "");
const soulCurrentName = computed(() => soulmateProfile.layers.value.full_name?.current_name || "");
const soulBirthDate = computed(
  () => soulmateProfile.effectiveBirthDate.value || activePerson.value?.birth_datetime_local?.slice(0, 10) || "",
);
const activeNumerologySnapshot = computed(() => {
  const entry = numerologySnapshot.value;
  if (!entry || !entry.snapshot) return null;
  return entry.signature === numerologySig(soulFullBirthName.value, soulBirthDate.value)
    ? entry.snapshot
    : null;
});
const NUM_ALLOWED_0063 = new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]);
const bonTheNumerologyContext = computed(() => {
  const s = activeNumerologySnapshot.value;
  if (!s || typeof s !== "object") return null;
  const out = {};
  for (const k of ["soul_urge", "personality"]) {
    const raw = s[k];
    if (raw === null || raw === undefined || raw === "" || typeof raw === "boolean") continue;
    const n = Number(raw);
    if (Number.isInteger(n) && NUM_ALLOWED_0063.has(n)) out[k] = n;
  }
  return Object.keys(out).length ? out : null;
});
const numerologyContextKey = computed(() => (
  bonTheNumerologyContext.value ? JSON.stringify(bonTheNumerologyContext.value) : ""
));
const soulBirthProvince = computed(() => tinhHienTai.value || soulmateProfile.layers.value.location?.birth_place || "");
const effectivePersonTimezone = computed(() => (
  activePerson.value?.birth_datetime_local
    ? resolvePersonTimezone(activePerson.value)
    : (activePerson.value?.timezone || "")
));

function markSessionBeatDone(beatId) {
  if (!beatId || sessionCompletedBeats.value.includes(beatId)) return;
  sessionCompletedBeats.value = [...sessionCompletedBeats.value, beatId];
}

function startBeatConfirm(beatId, message = "") {
  if (!beatId) return;
  removeBeat(pendingSubmitBeats, beatId);
  removeBeat(failedRetryBeats, beatId);
  confirmingBeats.value = {
    ...confirmingBeats.value,
    [beatId]: message || "Đã lưu vào hồ sơ — bạn có thể xem hoặc đổi lại trong Sổ tay Hồ sơ Tri Kỷ.",
  };
}

function markBeatSubmitFailed(beatId, message) {
  removeBeat(pendingSubmitBeats, beatId);
  addUniqueBeat(failedRetryBeats, beatId);
  bridgeStatusNote.value = message;
}

function onBridgeHidden({ beatId }) {
  if (!beatId) return;
  if (Object.hasOwn(confirmingBeats.value, beatId)) {
    const next = { ...confirmingBeats.value };
    delete next[beatId];
    confirmingBeats.value = next;
  }
  markSessionBeatDone(beatId);
}

async function onBonTheUpdateCareer(payload) {
  const role = typeof payload?.role === "string" ? payload.role.trim() : "";
  const industry = typeof payload?.industry === "string" ? payload.industry.trim() : "";
  try {
    await soulmateProfile.saveLayer(
      "career",
      { role, industry },
      {
        userId: soulmateUserId.value,
        personId: numericPersonId.value,
        isLoggedIn: isAuthenticated.value,
        sessionToken: sessionToken.value || "",
      },
    );
  } catch {
    // Giữ nhịp đọc 0-LLM tức thì trên Thẻ 2 khi lưu nền lỗi mạng.
  }
}

async function onBonTheUpdateCalibration(payload) {
  const prev = soulmateProfile.layers.value.calibration || {};
  const prevCards = prev.answered_cards && typeof prev.answered_cards === "object" ? prev.answered_cards : {};
  const nextCards = payload?.answered_cards && typeof payload.answered_cards === "object"
    ? { ...prevCards, ...payload.answered_cards }
    : prevCards;
  const outcome = payload?.outcome === "dung" || payload?.outcome === "chua_khop"
    ? payload.outcome
    : (prev.outcome || "");
  try {
    await soulmateProfile.saveLayer(
      "calibration",
      { ...prev, ...(outcome ? { outcome } : {}), answered_cards: nextCards },
      {
        userId: soulmateUserId.value,
        personId: numericPersonId.value,
        isLoggedIn: isAuthenticated.value,
        sessionToken: sessionToken.value || "",
      },
    );
  } catch {
    // Không chặn phản hồi ứng nghiệm tại chỗ khi lưu nền lỗi mạng.
  }
}

function bridgeInitialData(beatId) {
  const layers = soulmateProfile.layers.value || {};
  if (beatId === "beat_1_name") {
    return {
      full_birth_name: layers.full_name?.full_birth_name || activePerson.value?.name || "",
      current_name: layers.full_name?.current_name || "",
      birth_date: soulmateProfile.effectiveBirthDate.value || activePerson.value?.birth_datetime_local?.slice(0, 10) || "",
    };
  }
  if (beatId === "beat_2_career_place") {
    return {
      role: layers.career?.role || "",
      industry: layers.career?.industry || "",
      province: layers.location?.living_city || tinhHienTai.value || "",
    };
  }
  if (beatId === "beat_3_dilemma_check") {
    return {
      nod: layers.calibration?.outcome === "dung"
        ? "dung"
        : (layers.calibration?.outcome === "chua_khop" ? "khac" : ""),
      concern: "",
    };
  }
  return {};
}

function openMirrorTab() {
  requestOpenLocalMirrorTab();
  sangMuc("nhan-tuong");
}

function openFamilyTab() {
  sangMuc("family");
}

function openTimGioSinhFromBridge() {
  viecNhanh.value?.openTask("quiz", {
    ngay: activePerson.value?.birth_datetime_local?.slice(0, 10) || ngayDangGo.value,
    gioi: activePerson.value?.gender || nhap.gioi,
  });
}

async function onBridgeSubmit({ beatId, payload }) {
  const capturedScope = beatScopeKey.value;
  const saveOpts = {
    userId: soulmateUserId.value,
    personId: numericPersonId.value,
    isLoggedIn: isAuthenticated.value,
    sessionToken: sessionToken.value || "",
    requireServer: true,
  };
  if (beatId === "beat_1_name") {
    const birthName = String(payload?.full_birth_name || "").trim();
    const currentName = String(payload?.current_name || "").trim();
    if (!birthName) {
      bridgeStatusNote.value = "Bạn điền họ tên khai sinh trước khi lưu nhé.";
      return;
    }
    addUniqueBeat(pendingSubmitBeats, beatId);
    removeBeat(failedRetryBeats, beatId);
    const saveRes = await soulmateProfile.saveLayer(
      "full_name",
      { full_birth_name: birthName, current_name: currentName },
      saveOpts,
    );
    if (beatScopeKey.value !== capturedScope) return;
    if (!saveRes?.ok) {
      markBeatSubmitFailed(beatId, "Chưa lưu được tên gọi lúc này, bạn thử lại sau một nhịp nhé.");
      return;
    }
    const birthDate = soulmateProfile.effectiveBirthDate.value
      || activePerson.value?.birth_datetime_local?.slice(0, 10)
      || "";
    const numRes = await fetchNumerologySnapshot({
      fullBirthName: birthName,
      currentName,
      birthDate,
    });
    if (beatScopeKey.value !== capturedScope) return;
    if (numRes.ok && numRes.snapshot) {
      numerologySnapshot.value = {
        signature: numerologySig(birthName, birthDate),
        snapshot: numRes.snapshot,
      };
    } else {
      numerologySnapshot.value = null;
    }
    if (numRes.ok && numRes.snapshot?.personal_year_2027) {
      bridgeStatusNote.value = `${numRes.message} Năm cá nhân 2027: số ${numRes.snapshot.personal_year_2027}.`;
    } else {
      bridgeStatusNote.value = numRes.message || "Đã lưu họ tên cho hồ sơ này.";
    }
    startBeatConfirm("beat_1_name", "Đã lưu tên gọi vào hồ sơ.");
    return;
  }
  if (beatId === "beat_2_career_place") {
    const hasCareer = Boolean(payload?.role || payload?.industry);
    const hasLivingCity = Boolean(payload?.province);
    if (!hasCareer && !hasLivingCity) {
      bridgeStatusNote.value = "Bạn chọn ít nhất một vai trò, mảng nghề hoặc nơi đang sống nhé.";
      return;
    }
    addUniqueBeat(pendingSubmitBeats, beatId);
    removeBeat(failedRetryBeats, beatId);
    let allOk = true;
    if (hasCareer) {
      const prevCareer = soulmateProfile.layers.value.career || {};
      const careerRes = await soulmateProfile.saveLayer(
        "career",
        {
          role: payload.role || prevCareer.role || "",
          industry: payload.industry || prevCareer.industry || "",
        },
        saveOpts,
      );
      if (beatScopeKey.value !== capturedScope) return;
      if (!careerRes?.ok) allOk = false;
    }
    if (hasLivingCity) {
      // Chỉ cập nhật location.living_city (nơi đang sống), KHÔNG gọi onKhayProvince để tránh ghi đè birth_province (nơi sinh)!
      const prevLoc = soulmateProfile.layers.value.location || {};
      const locRes = await soulmateProfile.saveLayer(
        "location",
        { ...prevLoc, living_city: payload.province },
        saveOpts,
      );
      if (beatScopeKey.value !== capturedScope) return;
      if (!locRes?.ok) allOk = false;
    }
    if (!allOk) {
      markBeatSubmitFailed(
        beatId,
        "Chưa lưu được đầy đủ công việc và nơi đang sống lúc này, bạn thử lại sau nhé.",
      );
      return;
    }
    bridgeStatusNote.value = hasCareer && hasLivingCity
      ? "Đã lưu bối cảnh công việc và nơi đang sống cho hồ sơ này."
      : hasLivingCity
        ? "Đã lưu nơi đang sống cho hồ sơ này (giữ nguyên nơi sinh tính giờ Mặt Trời)."
        : "Đã lưu bối cảnh công việc cho hồ sơ này.";
    startBeatConfirm("beat_2_career_place", "Đã lưu bối cảnh công việc và nơi ở.");
    return;
  }
  if (beatId === "beat_3_dilemma_check") {
    const concernId = String(payload?.concern || "").trim();
    const hasNod = payload?.nod === "dung" || payload?.nod === "khac";
    if (!concernId && !hasNod) {
      bridgeStatusNote.value = "Bạn chọn một cảm nhận hoặc mối bận tâm trước khi ghi nhận nhé.";
      return;
    }
    addUniqueBeat(pendingSubmitBeats, beatId);
    removeBeat(failedRetryBeats, beatId);
    let allOk = true;
    if (concernId) {
      const prevDilemma = soulmateProfile.layers.value.dilemma || {};
      const dilemmaPatch = { ...prevDilemma, concern: concernId };
      const exactDilemma = CONCERN_TO_EXACT_DILEMMA[concernId];
      if (exactDilemma) dilemmaPatch.active_dilemma = exactDilemma;
      const dilemmaRes = await soulmateProfile.saveLayer("dilemma", dilemmaPatch, saveOpts);
      if (beatScopeKey.value !== capturedScope) return;
      if (!dilemmaRes?.ok) allOk = false;
    }
    if (hasNod) {
      const outcome = payload.nod === "dung" ? "dung" : "chua_khop";
      const prevCal = soulmateProfile.layers.value.calibration || {};
      const calRes = await soulmateProfile.saveLayer("calibration", { ...prevCal, outcome }, saveOpts);
      if (beatScopeKey.value !== capturedScope) return;
      if (!calRes?.ok) allOk = false;
      if (isAuthenticated.value) {
        const domain = CONCERN_TO_DOMAIN[concernId] || khayDomain.value;
        try {
          const headers = { "Content-Type": "application/json" };
          if (sessionToken.value) headers["X-Session-Token"] = sessionToken.value;
          const fbRes = await fetch("/api/cross-paradigm/trang-hoi-tu/ung-nghiem", {
            method: "POST",
            headers,
            credentials: "include",
            body: JSON.stringify({
              outcome,
              domain,
              person_key: realPersonKey.value,
              zi_convention: "auto",
              query_topic: "",
              concordance_pct: null,
              snapshot_digest: "",
              note: "",
            }),
          });
          if (beatScopeKey.value !== capturedScope) return;
          if (!fbRes?.ok) allOk = false;
        } catch {
          if (beatScopeKey.value !== capturedScope) return;
          allOk = false;
        }
      }
    }
    if (!allOk) {
      markBeatSubmitFailed(beatId, "Chưa ghi nhận được đầy đủ lúc này, bạn thử lại sau nhé.");
      return;
    }
    bridgeStatusNote.value = "Đã ghi nhận phản hồi để mạch đọc sát thực tế hơn.";
    startBeatConfirm("beat_3_dilemma_check", "Đã ghi nhận cảm nhận vào hồ sơ.");
    return;
  }
  if (beatId === "beat_4_season_return") {
    addUniqueBeat(pendingSubmitBeats, beatId);
    removeBeat(failedRetryBeats, beatId);
    const prevJournal = soulmateProfile.layers.value.journal || {};
    const journalRes = await soulmateProfile.saveLayer(
      "journal",
      { ...prevJournal, season_opt_in: true },
      saveOpts,
    );
    if (beatScopeKey.value !== capturedScope) return;
    if (!journalRes?.ok) {
      markBeatSubmitFailed(beatId, "Chưa lưu được lời hẹn lúc này, bạn thử lại sau nhé.");
      return;
    }
    bridgeStatusNote.value = "Đã giữ lại lời hẹn cho đầu tháng Âm lịch tới.";
    startBeatConfirm("beat_4_season_return", "Đã lưu lời hẹn vào hồ sơ.");
  }
}

function onBridgeDefer({ beatId }) {
  removeBeat(pendingSubmitBeats, beatId);
  removeBeat(failedRetryBeats, beatId);
  soulmateCadence.deferBeat(beatId);
}

function readKhayStorage(scopeKey) {
  if (typeof window === "undefined" || !scopeKey || scopeKey.startsWith("anon_")) return {};
  try {
    const raw = window.localStorage.getItem(`yi.mot-cham.v1:${scopeKey}`);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === "object" && !Array.isArray(parsed) ? parsed : {};
  } catch {
    return {};
  }
}

const concernChon = ref("");
const tinhChon = ref("");
const tinhDaChon = ref(false);
const tinhHienTai = computed(() => (
  tinhDaChon.value
    ? tinhChon.value
    : (activePerson.value?.birth_province || activePerson.value?.birth_place || "")
));
const khayDomain = computed(() => concernToDomain(concernChon.value, "tong_quan"));

function hydrateKhayFromScope(scopeKey) {
  const stored = readKhayStorage(scopeKey);
  concernChon.value = typeof stored.concern === "string" ? stored.concern.trim() : "";
  if (typeof stored.birthProvince === "string") {
    tinhChon.value = stored.birthProvince.trim();
    tinhDaChon.value = true;
  } else {
    tinhChon.value = "";
    tinhDaChon.value = false;
  }
  sessionCompletedBeats.value = [];
  pendingSubmitBeats.value = [];
  failedRetryBeats.value = [];
  confirmingBeats.value = {};
  bridgeStatusNote.value = "";
  numerologySnapshot.value = null;
}

function onNumerologyUpdated(numRes) {
  if (numRes?.ok && numRes.snapshot) {
    numerologySnapshot.value = {
      signature: numerologySig(soulFullBirthName.value, soulBirthDate.value),
      snapshot: numRes.snapshot,
    };
  } else {
    numerologySnapshot.value = null;
  }
}

watch([soulFullBirthName, soulBirthDate], () => {
  numerologySnapshot.value = null;
});

async function openSoulmateDiary() {
  if (triKyDetails.value) {
    triKyDetails.value.open = true;
  }
  await nextTick();
  const el = triKyWrap.value || document.getElementById("ho-so-tri-ky");
  el?.scrollIntoView?.({ behavior: "smooth", block: "start" });
  const target = el?.querySelector("summary, button:not([disabled]), [tabindex]") || el;
  target?.focus?.({ preventScroll: true });
}

watch([khayScopeKey, numericPersonId], ([scope]) => hydrateKhayFromScope(scope), { immediate: true });

function onKhayConcern(val) {
  concernChon.value = String(val || "");
}

function onKhayProvince(val) {
  const next = String(val || "").trim();
  tinhChon.value = next;
  tinhDaChon.value = true;
  if (!isAuthenticated.value && activePerson.value?.id) {
    updatePerson(activePerson.value.id, { birth_province: next });
  }
}

async function onOpenSoulmateProfile() {
  consumeOpenSoulmateProfile();
  await nextTick();
  const el = khayWrap.value || document.getElementById("khay-mot-cham") || triKyWrap.value;
  if (!el) {
    pendingSoulmateScroll.value = !hienO.value;
    return;
  }
  if (triKyDetails.value) {
    triKyDetails.value.open = true;
  }
  pendingSoulmateScroll.value = false;
  el.scrollIntoView?.({ behavior: "smooth", block: "center" });
  const target = el.querySelector("button:not([disabled]), select:not([disabled]), [tabindex]") || el;
  target?.focus?.({ preventScroll: true });
}

function lamSachVanBan(s) {
  return String(s ?? "")
    .replace(/\*\*([^\n]+?)\*\*/g, "$1")
    .replaceAll("Nô Bộc", "Cộng sự")
    .replace(/\s+/g, " ")
    .trim();
}

function layYChinhDau(the, gender) {
  const ds = Array.isArray(the?.tom_tat) ? the.tom_tat : [];
  for (const item of ds) {
    const clean = lamSachVanBan(item);
    if (clean && matchesGenderLens(clean, gender)) return clean;
  }
  return "";
}

const guongBanNgaPoints = computed(() => {
  const kq = ketQua.value;
  if (!kq) return [];
  const gender = lensGender.value;
  const diem = [];

  if (Array.isArray(kq.ban_nga) && kq.ban_nga.length) {
    for (const raw of kq.ban_nga) {
      const text = typeof raw === "string"
        ? lamSachVanBan(raw)
        : lamSachVanBan(raw?.noi_dung || raw?.mo_ta || raw?.text || "");
      const label = typeof raw === "object" && raw?.nhan ? lamSachVanBan(raw.nhan) : "Điểm cốt lõi";
      if (text && matchesGenderLens(text, gender)) diem.push({ label, text });
      if (diem.length >= 3) return diem;
    }
  }

  const bonThe = Array.isArray(kq.tom_tat_doi_thuong?.bon_the) ? kq.tom_tat_doi_thuong.bon_the : [];
  const theCotCach = bonThe.find((t) => t?.ma === "cot_cach") || bonThe[0];
  const theViecTien = bonThe.find((t) => t?.ma === "viec_tien");
  const theKhac = bonThe.find((t) => t?.ma && t.ma !== theCotCach?.ma && t.ma !== "viec_tien");

  const y1 = layYChinhDau(theCotCach, gender) || lamSachVanBan(chuTinhMenh.value?.danhHieu);
  if (y1 && matchesGenderLens(y1, gender)) {
    diem.push({ label: "Tính cách gốc", text: y1 });
  }

  const lensLabel = lamSachVanBan(lifeLens.value?.label);
  const priorities = (lifeLens.value?.priorities || [])
    .map((p) => lamSachVanBan(p))
    .filter((p) => p && matchesGenderLens(p, gender))
    .slice(0, 2);
  if (lensLabel && priorities.length) {
    diem.push({ label: `Trọng tâm (${lensLabel})`, text: priorities.join(" · ") });
  } else if (kq.tom_tat_doi_thuong?.dai_van?.chu_de_doi_song) {
    const chuDe = lamSachVanBan(kq.tom_tat_doi_thuong.dai_van.chu_de_doi_song);
    if (chuDe && matchesGenderLens(chuDe, gender)) {
      diem.push({ label: "Nhịp đang đi", text: `Xoay quanh ${chuDe}.` });
    }
  }

  const y3 =
    layYChinhDau(theViecTien, gender) ||
    layYChinhDau(theKhac, gender) ||
    (chuTinhMenh.value?.phuTinh || chuTinhMenh.value?.ten
      ? `Nền tính gắn với chủ tinh ${lamSachVanBan(chuTinhMenh.value.phuTinh || chuTinhMenh.value.ten)}.`
      : "");
  if (y3 && matchesGenderLens(y3, gender) && !diem.some((d) => d.text === y3)) {
    diem.push({ label: theViecTien ? "Công việc & nguồn lực" : "Nét nhận diện", text: y3 });
  }

  return diem.slice(0, 3);
});

const duHoSo = computed(() => !!activePerson.value?.birth_datetime_local && ["nam", "nữ"].includes(activePerson.value?.gender));
const hienO = computed(() => nhapLai.value || !duHoSo.value);
const sinhHien = computed(() => {
  const k = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}:\d{2})/.exec(activePerson.value?.birth_datetime_local || "");
  return k ? `${k[3]}/${k[2]}/${k[1]} · ${k[4]}` : "";
});

function moO() {
  const p = activePerson.value;
  Object.assign(nhap, { ten: p?.name || "", gioi: p?.gender || "", sinh: p?.birth_datetime_local?.slice(0, 16) || "" });
}
moO();

async function xem() {
  baoLoi.value = loiSinh.value || (nhap.gioi ? "" : "Xin chọn nam hay nữ. Vận của nam và nữ đi theo hai chiều khác nhau.");
  if (baoLoi.value) return;
  ghiBuoc("xem_la_so");
  const ten = nhap.ten.trim() || "Bạn";
  try {
    if (isAuthenticated.value) {
      await setupProfile({ name: ten, gender: nhap.gioi, birth_datetime_local: `${nhap.sinh}:00`, timezone: muiDangNhap(nhap.sinh) });
      await loadMyPersons();
    } else {
      const hoSo = { name: ten, role: "self", gender: nhap.gioi, birth_datetime_local: nhap.sinh, birth_year: +nhap.sinh.slice(0, 4), timezone: muiDangNhap(nhap.sinh) };
      const cu = persons.value.find((p) => p.role === "self");
      if (cu) updatePerson(cu.id, hoSo);
      setActivePerson(cu ? cu.id : addPerson(hoSo).id);
    }
    nhapLai.value = false;
    vuaDien.value = "";
  } catch (e) {
    baoLoi.value = e.message || loiDeHieu(0);
  }
}

async function tai({ keepResult = false } = {}) {
  const cuaLuot = ++luot;
  const careerCtx = careerContextPayload.value;
  const nextCareerKey = careerContextKey.value;
  const numCtx = bonTheNumerologyContext.value;
  const nextNumKey = numerologyContextKey.value;
  if (!keepResult) {
    ketQua.value = null;
    hong.value = "";
  }
  if (!duHoSo.value) {
    lastFetchedCareerKey = "";
    lastFetchedNumerologyKey = "";
    return;
  }
  if (!keepResult) {
    dangTai.value = true;
  }
  lastFetchedCareerKey = nextCareerKey;
  lastFetchedNumerologyKey = nextNumKey;
  try {
    const p = activePerson.value;
    const reqBody = {
      birth_datetime_local: p.birth_datetime_local.slice(0, 16),
      timezone: muiCua(p.birth_datetime_local),
      gender: p.gender,
    };
    if (careerCtx) {
      reqBody.career_context = careerCtx;
    }
    if (numCtx) {
      reqBody.numerology_context = numCtx;
    }
    const r = await fetch("/api/tu-vi/3-layer/from-birth", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemTuHoaPhai(reqBody)),
    });
    const d = await r.json().catch(() => ({}));
    if (cuaLuot !== luot) return;
    if (!r.ok || !d.muoi_hai_cung?.length) {
      if (!keepResult) hong.value = loiDeHieu(r.ok ? 500 : r.status, d.detail);
      return;
    }
    ketQua.value = d;
    ghiBuoc("thay_la_so");
  } catch {
    if (cuaLuot === luot && !keepResult) hong.value = loiDeHieu(0);
  } finally {
    if (cuaLuot === luot && !keepResult) dangTai.value = false;
  }
}
onMounted(() => {
  moO();
  window.addEventListener("yi:open-soulmate-profile", onOpenSoulmateProfile);
  if (consumeOpenSoulmateProfile()) {
    void onOpenSoulmateProfile();
  }
});
onBeforeUnmount(() => {
  window.removeEventListener("yi:open-soulmate-profile", onOpenSoulmateProfile);
});
watch([ketQua, khayWrap], ([kq, wrap]) => {
  if (pendingSoulmateScroll.value && kq && wrap) {
    void onOpenSoulmateProfile();
  }
});
watch(
  [
    () => activePerson.value?.birth_datetime_local,
    () => activePerson.value?.gender,
    () => activePerson.value?.person_key,
    () => activePerson.value?.name,
  ],
  () => {
    moO();
  }
);
watch(
  [() => activePerson.value?.birth_datetime_local, () => activePerson.value?.gender, () => activePerson.value?.person_key, () => activePerson.value?.timezone, phaiTuHoa],
  () => {
    void tai();
  },
  { immediate: true },
);
watch(careerContextKey, (nextKey) => {
  if (!duHoSo.value || !ketQua.value || nextKey === lastFetchedCareerKey) return;
  void tai({ keepResult: true });
});
watch(numerologyContextKey, (nextKey) => {
  if (!duHoSo.value || !ketQua.value || nextKey === lastFetchedNumerologyKey) return;
  void tai({ keepResult: true });
});
watch(hienO, async (hien) => {
  if (hien) {
    pendingSoulmateScroll.value = false;
    moO();
  } else {
    await nextTick();
    oKetQua.value?.scrollIntoView?.({ block: "start" });
  }
});

// Chọn xong một giờ ở "Tìm lại giờ sinh" (ở trang này hay mục khác): mở ô nhập, điền sẵn, để người dùng tự bấm xem.
watch(gioSinhCho, async (c) => {
  if (!c) return;
  gioSinhCho.value = null;
  nhapLai.value = true;
  await nextTick();
  await nextTick();   // chờ lượt `moO()` của watch(hienO) xong rồi mới điền đè
  Object.assign(nhap, { sinh: c.sinh, gioi: c.gioi });
  if (c.timezone) nhoMui(c.sinh, c.timezone);
  vuaDien.value = `giờ ${c.gio}${c.daLui ? " (ô trên ghi giờ đồng hồ năm ấy)" : ""}`;
  baoLoi.value = "";
}, { immediate: true });

const chuyen = computed(() => renderMarkdown(String(ketQua.value?.lop_1_chuyen_ve_anh || "").replace(/^\s*##? [^\n]*\n+/, "")));

const cungVuaMo = ref(null);
watch(ketQua, () => { cungVuaMo.value = null; });
async function docCung(cung, { cuon = true } = {}) {
  ghiBuoc("doc_cung");
  if (hopLaSoCo.value) hopLaSoCo.value.open = true;
  await nextTick();
  const muc = document.getElementById(`cung-${cung}`);
  if (!muc) return;
  muc.open = true;
  const ten = muc.querySelector(".mhc-ten")?.textContent?.trim() || cung;
  cungVuaMo.value = { id: cung, ten };
  await nextTick();
  if (cuon) muc.scrollIntoView({ block: "start", behavior: "smooth" });
}
function toiCungVuaMo() {
  const muc = cungVuaMo.value ? document.getElementById(`cung-${cungVuaMo.value.id}`) : null;
  if (!muc) return;
  muc.open = true;
  muc.scrollIntoView({ block: "start", behavior: "smooth" });
}
const bamCung = (e) => { if (e.target.closest?.(".mhc-cung > summary")) ghiBuoc("doc_cung"); };
</script>

<template>
  <div
    class="tc reading-surface"
    :class="{ 'tc-large-font': effectiveLargeFont }"
    :style="largeFontStyle"
    :data-life-stage="lifeStage"
  >
    <section v-if="hienO" class="tc-o yi-corners">
      <div class="tc-o-main">
        <div class="tc-intro">
          <div class="tc-title-row">
            <svg class="tc-brand-seal" viewBox="0 0 38 38" width="38" height="38" aria-hidden="true" focusable="false">
              <rect x="1.5" y="1.5" width="35" height="35" rx="3.5" fill="var(--read-vermilion-soft)" stroke="currentColor" stroke-width="1.6" />
              <rect x="4.5" y="4.5" width="29" height="29" rx="2" fill="none" stroke="currentColor" stroke-width="0.75" opacity="0.65" />
              <text x="19" y="17.2" text-anchor="middle" font-size="11.5" font-weight="800" fill="currentColor" letter-spacing="0.02em">紫</text>
              <text x="19" y="30.2" text-anchor="middle" font-size="11.5" font-weight="800" fill="currentColor" letter-spacing="0.02em">微</text>
            </svg>
            <h2 class="tc-title">Xem lá số của bạn</h2>
          </div>
          <span class="tc-rule-double" aria-hidden="true"></span>
          <p class="tc-lead">Nhập ngày giờ sinh Dương hoặc Âm lịch để đọc ngay 4 điểm cốt lõi về bạn, đối chiếu thẳng từ sách cổ.</p>
        </div>
        <form class="tc-form" novalidate @submit.prevent="xem">
          <div class="tc-hang">
            <label class="tc-ten">Họ và tên<input v-model="nhap.ten" type="text" maxlength="60" autocomplete="name" placeholder="Ví dụ: Nguyễn Minh Lan" /></label>
            <fieldset class="tc-seg-group">
              <legend>Giới tính</legend>
              <div class="tc-seg">
                <label v-for="g in ['nam', 'nữ']" :key="g" :class="{ on: nhap.gioi === g }">
                  <input v-model="nhap.gioi" type="radio" name="gioi" :value="g" />
                  <span>{{ g === "nam" ? "Nam" : "Nữ" }}</span>
                </label>
              </div>
            </fieldset>
          </div>
          <p class="tc-nhan">Ngày giờ sinh</p>
          <ONgaySinh v-model="nhap.sinh" @loi="(l) => (loiSinh = l)" @ngay="(n) => (ngayDangGo = n)" />
          <GioDongHo :sinh="nhap.sinh" chi-nho />
          <p v-if="vuaDien" class="tc-phu" role="status">Đã điền {{ vuaDien }} theo kết quả tìm giờ sinh. Bấm “Xem lá số” để mở lá số giờ này.</p>
          <p v-if="baoLoi" role="alert" class="tc-loi">{{ baoLoi }}</p>
          <div class="tc-nut">
            <button type="submit" class="chinh">Xem lá số</button>
            <button v-if="nhapLai" type="button" class="tc-thoi" @click="nhapLai = false">Thôi</button>
            <button type="button" class="link tc-link-right" @click="viecNhanh?.openTask('quiz', { ngay: ngayDangGo, gioi: nhap.gioi })">Không nhớ giờ sinh?</button>
          </div>
          <p v-if="!isAuthenticated" class="tc-phu">Ngày sinh chỉ dùng để tính lá số ngay lúc này, không lưu lại trên máy chủ.</p>
        </form>
      </div>

      <figure class="tc-o-art">
        <div class="tc-mural-frame yi-art-mat">
          <img
            src="/art/bich-hoa-tinh-ban.webp"
            alt="Bích họa Thiên bàn Thập Nhị Cung"
            class="tc-mural-img"
            loading="eager"
            decoding="async"
          />
          <svg class="tc-astrolabe" viewBox="0 0 280 280" aria-hidden="true" focusable="false">
            <circle cx="140" cy="140" r="126" fill="none" stroke="currentColor" stroke-width="0.9" />
            <circle cx="140" cy="140" r="96" fill="none" stroke="currentColor" stroke-width="0.8" stroke-dasharray="4 6" />
            <circle cx="140" cy="140" r="56" fill="none" stroke="currentColor" stroke-width="0.9" />
            <g stroke="currentColor" stroke-width="0.65" opacity="0.65">
              <line x1="140" y1="14" x2="140" y2="266" />
              <line x1="14" y1="140" x2="266" y2="140" />
              <line x1="51" y1="51" x2="229" y2="229" />
              <line x1="229" y1="51" x2="51" y2="229" />
            </g>
            <circle cx="140" cy="44" r="3" fill="var(--read-vermilion)" />
          </svg>
        </div>
        <figcaption class="tc-mural-cap">Vòng mười hai cung · Ba hướng chiếu về Mệnh</figcaption>
      </figure>
    </section>

    <div v-else ref="oKetQua" class="tc-kq">
      <div class="tc-dau yi-double-frame yi-corners" :class="{ 'tc-dau-diptych': !!ketQua }">
        <button
          v-if="ketQua"
          type="button"
          class="tc-portrait-btn yi-art-mat"
          :aria-label="`Ngắm họa đồ chủ tinh ${chuTinhMenh.ten}`"
          @click="tranhDangXem = chuTinhMenh"
        >
          <img
            :src="chuTinhMenh.image"
            :alt="`Họa đồ ${chuTinhMenh.ten}`"
            class="tc-portrait-img"
            loading="eager"
            decoding="async"
          />
        </button>

        <div class="tc-dau-main">
          <div class="tc-dau-top">
            <div class="tc-dau-title-wrap">
              <svg class="tc-seal" viewBox="0 0 40 40" aria-hidden="true" focusable="false">
                <rect x="1.5" y="1.5" width="37" height="37" rx="3.5" fill="var(--read-vermilion-soft)" stroke="currentColor" stroke-width="1.6" />
                <rect x="4.5" y="4.5" width="31" height="31" rx="2" fill="none" stroke="currentColor" stroke-width="0.75" opacity="0.6" />
                <text x="20" y="17.8" text-anchor="middle" font-size="8.2" font-weight="800" fill="currentColor">MỆNH</text>
                <text x="20" y="28.5" text-anchor="middle" font-size="8.2" font-weight="800" fill="currentColor">BÀN</text>
              </svg>
              <h2 class="tc-kq-title">Lá số của {{ personLabel(activePerson) }}</h2>
            </div>
            <ActivePersonBar v-if="isAuthenticated" hide-name />
            <button v-else type="button" class="tc-doi-ngay" @click="nhapLai = true">Xem ngày sinh khác</button>
          </div>

          <div v-if="ketQua" class="tc-dau-star">
            <p class="tc-star-line">
              <b>Chủ tinh tâm lá số: {{ chuTinhMenh.phuTinh || chuTinhMenh.ten }}</b>
              <span> — {{ chuTinhMenh.danhHieu }}</span>
            </p>
            <button type="button" class="tc-star-open" @click="tranhDangXem = chuTinhMenh">
              Xem tranh lớn &amp; hai mặt thuận – nghịch của sao →
            </button>
          </div>

          <GioDongHo v-if="!isAuthenticated" :sinh="activePerson?.birth_datetime_local || ''" />
        </div>
      </div>
      <p v-if="dangTai" class="tc-cho" role="status">Đang xếp sao và mở sách, chừng vài giây…</p>
      <p v-else-if="hong" role="alert" class="tc-loi">{{ hong }} <button type="button" @click="tai">Thử lại</button></p>
      <template v-else-if="ketQua">
        <ReturningFriendBanner
          :layers="soulmateProfile.layers.value"
          :person-label="personLabel(activePerson)"
          :scope-key="khayScopeKey"
          :completed-count="soulmateCompletedCount"
          @open-profile="openSoulmateDiary"
        />

        <section
          v-if="guongBanNgaPoints.length"
          class="tc-guong yi-corners"
          data-test="guong-ban-nga"
          aria-label="Gương Bản Ngã — 3 điểm cốt lõi"
        >
          <div class="tc-guong-head">
            <span class="tc-guong-eyebrow">Gương Bản Ngã</span>
            <h3 class="tc-guong-title">3 điểm cốt lõi về {{ personLabel(activePerson) }}</h3>
          </div>
          <ol class="tc-guong-list">
            <li v-for="(item, idx) in guongBanNgaPoints" :key="idx">
              <strong class="tc-guong-label">{{ item.label }}:</strong>
              <span>{{ item.text }}</span>
            </li>
          </ol>
          <p class="tc-guong-note">Mỗi góc nhìn là lời gợi mở để tự soi, không thay thế quyết định thực tế của bạn.</p>
        </section>

        <BonTheKetQua
          v-if="ketQua.tom_tat_doi_thuong"
          :tom-tat="ketQua.tom_tat_doi_thuong"
          :ten="personLabel(activePerson)"
          :sinh="sinhHien"
          :muoi-hai="ketQua.muoi_hai_cung"
          :initial-career="triKyCareer"
          :initial-calibration="triKyCalibration"
          :numerology-context="bonTheNumerologyContext"
          @xem-cung="(c) => docCung(c, { cuon: false })"
          @xem-tranh="(t) => (tranhDangXem = t)"
          @update-career="onBonTheUpdateCareer"
          @update-calibration="onBonTheUpdateCalibration"
        />
        <p v-if="cungVuaMo" class="tc-cung-cue" role="status">
          Đã mở sẵn cung <b>{{ cungVuaMo.ten }}</b> ở phần chi tiết bên dưới (không tự cuộn mất chỗ đang đọc).
          <button type="button" class="tc-cung-jump" @click="toiCungVuaMo">Đi tới cung {{ cungVuaMo.ten }} ↓</button>
        </p>

        <SoulNameMirrorCard
          :full-birth-name="soulFullBirthName"
          :current-name="soulCurrentName"
          :birth-date="soulBirthDate"
          :birth-datetime-local="activePerson?.birth_datetime_local || ''"
          :timezone="effectivePersonTimezone"
          :birth-province="soulBirthProvince"
          :birth-longitude="activePerson?.birth_longitude ?? null"
          :api-snapshot="activeNumerologySnapshot"
          @open-tim-gio-sinh="openTimGioSinhFromBridge"
        />

        <section
          id="khay-mot-cham"
          ref="khayWrap"
          class="tc-khay-wrap"
          tabindex="-1"
          aria-label="Hồ sơ & tùy chỉnh một chạm"
        >
          <KhayMotCham
            :active-person="activePerson"
            :user-id="soulmateUserId"
            :person-id="numericPersonId"
            :is-logged-in="isAuthenticated"
            :person-key="realPersonKey"
            :storage-key="khayScopeKey"
            :concern="concernChon"
            :birth-province="tinhHienTai"
            :domain="khayDomain"
            :show-feedback="!hasActiveDilemmaBridge"
            @update:concern="onKhayConcern"
            @update:birth-province="onKhayProvince"
          />
        </section>

        <PheuMoKhoa
          :tom-tat="ketQua.tom_tat_doi_thuong"
          :ten="personLabel(activePerson)"
          :muoi-hai="ketQua.muoi_hai_cung"
          :show-pricing="false"
        />

        <details ref="hopLaSoCo" class="tc-hoc-thuat" :open="!ketQua.tom_tat_doi_thuong">
          <summary>Xem bàn cờ lá số 12 cung &amp; Đối chiếu nguyên văn sách cổ</summary>
          <div class="tc-hoc-thuat-than">
            <LaSoLuoi :cung="ketQua.muoi_hai_cung" :than="ketQua.la_so_input?.than_palace" :ten="personLabel(activePerson)" :sinh="sinhHien" @chon="docCung" />
            <section class="tc-chuyen" v-html="chuyen"></section>
            <div @click.capture="bamCung"><MuoiHaiCung :cung="ketQua.muoi_hai_cung" :comfort="effectiveLargeFont" /></div>
          </div>
        </details>

        <div
          v-if="trangChuBridges.length || bridgeStatusNote"
          class="tc-bridges-wrap"
          data-test="tc-bridges-wrap"
        >
          <InlineStoryBridge
            v-for="bridge in trangChuBridges"
            :key="bridge.id"
            :beat="bridge"
            :scope-key="beatScopeKey"
            :saved="Boolean(confirmingBeats[bridge.id])"
            :confirmation-text="confirmingBeats[bridge.id] || ''"
            :initial-data="bridgeInitialData(bridge.id)"
            @bridge-submit="onBridgeSubmit"
            @bridge-defer="onBridgeDefer"
            @bridge-hidden="onBridgeHidden"
            @bridge-open-mirror="openMirrorTab"
            @bridge-open-family="openFamilyTab"
            @bridge-open-tim-gio-sinh="openTimGioSinhFromBridge"
          />
          <p v-if="bridgeStatusNote" class="tc-bridge-status" role="status" aria-live="polite">
            {{ bridgeStatusNote }}
          </p>
        </div>

        <section
          id="ho-so-tri-ky"
          ref="triKyWrap"
          class="tc-tri-ky-wrap"
          tabindex="-1"
          aria-label="Hồ sơ Bạn Tri Kỷ 9 tầng"
        >
          <details ref="triKyDetails" class="tc-tri-ky-details" data-test="tri-ky-details">
            <summary class="tc-tri-ky-summary" data-test="tri-ky-summary">
              <span>🌿 Sổ tay Hồ sơ Tri Kỷ ({{ soulmateCompletedCount }}/9 nét)</span>
              <span class="tc-tri-ky-chevron" aria-hidden="true">▾</span>
            </summary>
            <div class="tc-tri-ky-body">
              <TriKyContextCard
                :active-person="activePerson"
                :user-id="soulmateUserId"
                :person-id="numericPersonId"
                :is-logged-in="isAuthenticated"
                :session-token="sessionToken || ''"
                :yearly-open="Boolean(ketQua && van2027Tab === 'tong-van')"
                @numerology-updated="onNumerologyUpdated"
                @open-mirror="openMirrorTab"
              >
                <template #layer8="{ saveLayer, layerData, yearlyOpen }">
                  <Tang8BatteryAlertCard
                    :yearly-open="yearlyOpen"
                    :initial-sleep-band="layerData?.sleep_band || ''"
                    :initial-energy-level="layerData?.energy_level || ''"
                    @update-layer8="saveLayer"
                    @open-mirror="openMirrorTab"
                  />
                </template>
              </TriKyContextCard>
            </div>
          </details>
        </section>

        <GopY o-dau="trang-chu" />
      </template>
    </div>

    <section class="tc-tet" data-test="tet-2027-banner" aria-label="Vận năm Đinh Mùi 2027">
      <div class="tc-tet-head">
        <div class="tc-tet-copy">
          <h2 class="tc-tet-title">Vận năm Đinh Mùi 2027</h2>
          <p>Mùng 1 Tết · 06/02/2027 · Tra tổng vận 3 môn, nhịp 12 tháng âm lịch, hướng xuất hành (có lịch .ics) và xông đất đầu năm.</p>
        </div>
        <div class="tc-tet-actions">
          <button type="button" data-test="tet-2027-open-phong-thuy" @click="sangMuc('phong-thuy')">Xem Xuất Hành &amp; Xông Đất</button>
          <a
            class="tc-tet-pdf"
            data-test="tet-2027-pdf-link"
            href="/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf"
            target="_blank"
            rel="noopener noreferrer"
          >Tải cẩm nang Tết (PDF)</a>
        </div>
      </div>

      <TietKhiGreetingCard
        :career-role="triKyCareerRole"
        :battery-status="triKyBatteryStatus"
        :battery-pct="triKyBatteryPct"
        @open-mirror="openMirrorTab"
      />

      <div class="tc-tet-tabs" role="tablist" aria-label="Chọn góc xem Vận năm 2027">
        <button
          id="van-2027-tab-tong-van"
          ref="tabTongVan"
          type="button"
          role="tab"
          class="tc-tet-tab"
          :class="{ on: van2027Tab === 'tong-van' }"
          data-test="van-2027-tab-tong-van"
          :aria-selected="String(van2027Tab === 'tong-van')"
          aria-controls="van-2027-panel-tong-van"
          :tabindex="van2027Tab === 'tong-van' ? 0 : -1"
          @click="chonTab2027('tong-van')"
          @keydown.right.prevent="chonTab2027('luu-nguyet', true)"
          @keydown.left.prevent="chonTab2027('luu-nguyet', true)"
        >Tổng vận 3 môn</button>
        <button
          id="van-2027-tab-luu-nguyet"
          ref="tabLuuNguyet"
          type="button"
          role="tab"
          class="tc-tet-tab"
          :class="{ on: van2027Tab === 'luu-nguyet' }"
          data-test="van-2027-tab-luu-nguyet"
          :aria-selected="String(van2027Tab === 'luu-nguyet')"
          aria-controls="van-2027-panel-luu-nguyet"
          :tabindex="van2027Tab === 'luu-nguyet' ? 0 : -1"
          @click="chonTab2027('luu-nguyet')"
          @keydown.right.prevent="chonTab2027('tong-van', true)"
          @keydown.left.prevent="chonTab2027('tong-van', true)"
        >12 tháng âm lịch</button>
      </div>

      <div
        id="van-2027-panel-tong-van"
        v-show="van2027Tab === 'tong-van'"
        role="tabpanel"
        aria-labelledby="van-2027-tab-tong-van"
        class="tc-tet-tong-van"
        :aria-hidden="van2027Tab === 'tong-van' ? undefined : 'true'"
        :inert="van2027Tab !== 'tong-van' || undefined"
      >
        <TongVan2027Card
          :birth-datetime-local="activePerson?.birth_datetime_local?.slice(0, 16) || ''"
          :gender="activePerson?.gender || 'nam'"
          :timezone="activePerson?.timezone || ''"
          :birth-province="tinhHienTai"
          :birth-longitude="activePerson?.birth_longitude ?? null"
          :birth-mien="activePerson?.birth_mien || ''"
        />
      </div>
      <div
        id="van-2027-panel-luu-nguyet"
        v-show="van2027Tab === 'luu-nguyet'"
        role="tabpanel"
        aria-labelledby="van-2027-tab-luu-nguyet"
        class="tc-tet-luu-nguyet"
        :aria-hidden="van2027Tab === 'luu-nguyet' ? undefined : 'true'"
        :inert="van2027Tab !== 'luu-nguyet' || undefined"
      >
        <LuuNguyet2027Card
          :birth-datetime-local="activePerson?.birth_datetime_local?.slice(0, 16) || ''"
          :gender="activePerson?.gender || 'nam'"
          :comfort="effectiveLargeFont"
        />
      </div>
    </section>

    <HopTranhSao :tranh="tranhDangXem" :comfort="effectiveLargeFont" @close="tranhDangXem = null" />
    <QuickTasksPanel ref="viecNhanh" :collapsed="!hienO" />
  </div>
</template>

<style scoped>
@keyframes yiOrbitSlow {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
.tc {
  display: flex;
  flex-direction: column;
  gap: 28px;
  max-width: 1020px;
  margin: 0 auto;
  background: transparent;
  line-height: 1.65;
  color: var(--read-text);
}
.tc-o {
  position: relative;
  overflow: hidden;
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(260px, 0.85fr);
  align-items: stretch;
  gap: clamp(18px, 2.4vw, 30px);
  padding: clamp(18px, 2.4vw, 26px) clamp(20px, 2.8vw, 32px);
  border-radius: 12px;
  border: 1.5px solid var(--read-border-strong);
  background:
    var(--read-chiaroscuro),
    radial-gradient(ellipse 65% 60% at 6% 10%, var(--read-vermilion-soft), transparent 62%),
    linear-gradient(160deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
}
.tc-o-main {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
}
.tc-o-art {
  position: relative;
  z-index: 1;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
  justify-content: center;
}
.tc-mural-frame {
  position: relative;
  padding: 8px;
  border-radius: 8px;
  overflow: hidden;
}
.tc-mural-img {
  display: block;
  width: 100%;
  aspect-ratio: 4 / 4.6;
  max-height: 410px;
  object-fit: cover;
  object-position: center 45%;
  border-radius: 4px;
}
.tc-astrolabe {
  position: absolute;
  inset: 14px;
  width: calc(100% - 28px);
  height: calc(100% - 28px);
  color: var(--read-han);
  opacity: 0.30;
  pointer-events: none;
  animation: yiOrbitSlow 80s linear infinite;
}
.tc-mural-cap {
  text-align: center;
  font-family: var(--font-display);
  font-size: 0.84rem;
  font-style: italic;
  color: var(--read-text-dim);
}
.tc-intro {
  position: relative;
  z-index: 1;
  margin-bottom: 12px;
  max-width: 58ch;
}
.tc-title-row {
  display: flex;
  align-items: center;
  gap: 13px;
}
.tc-brand-seal {
  width: 38px;
  height: 38px;
  flex: none;
  color: var(--read-vermilion-text);
  font-family: var(--font-display);
}
.tc-form {
  position: relative;
  z-index: 1;
  display: flex;
  flex-direction: column;
  gap: 13px;
}
.tc-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 3.4vw, 2.55rem);
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.1;
  color: var(--read-heading);
}
.tc-rule-double {
  display: block;
  width: 100%;
  max-width: 240px;
  height: 5px;
  margin: 10px 0 11px;
  border-top: 1.5px solid var(--read-rule);
  border-bottom: 0.75px solid var(--read-border-strong);
  position: relative;
}
.tc-rule-double::before {
  content: "";
  position: absolute;
  left: 0;
  top: -1.5px;
  width: 38px;
  height: 1.5px;
  background: var(--read-vermilion);
}
.tc-lead {
  margin: 0;
  font-size: 0.96rem;
  line-height: 1.56;
  color: var(--read-text-soft);
}
.tc-hang {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-end;
  gap: 12px 16px;
}
.tc-ten {
  flex: 1 1 250px;
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-soft);
}
.tc-ten input {
  min-height: 46px;
  margin: 0;
  padding: 9px 14px;
  font: inherit;
  font-size: 1rem;
  font-weight: 500;
  color: var(--read-heading);
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  transition: border-color 180ms var(--ease-out-quart), box-shadow 180ms var(--ease-out-quart), background-color 180ms var(--ease-out-quart);
}
.tc-ten input::placeholder {
  color: var(--read-text-faint);
}
.tc-ten input:focus {
  outline: none;
  background: var(--read-surface-elevated);
  border-color: var(--read-rule);
  box-shadow: 0 0 0 2.5px var(--read-cite-bg);
}
.tc-seg-group {
  border: 0;
  margin: 0;
  padding: 0;
  min-width: 0;
}
.tc-seg-group legend {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-soft);
  padding: 0 0 5px;
}
.tc-seg {
  display: inline-grid;
  grid-template-columns: repeat(2, minmax(88px, 1fr));
  padding: 3px;
  gap: 3px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-bg-soft);
}
.tc-seg label {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 38px;
  padding: 0 16px;
  border-radius: 4px;
  font-size: 0.94rem;
  font-weight: 500;
  color: var(--read-text-dim);
  cursor: pointer;
  border: 1px solid transparent;
  transition: background-color 180ms var(--ease-out-quart),
              color 180ms var(--ease-out-quart),
              border-color 180ms var(--ease-out-quart);
}
.tc-seg label + label {
  border-left: 1px solid transparent;
}
.tc-seg label.on {
  background: var(--read-surface-elevated);
  border-color: var(--read-rule);
  color: var(--read-heading);
  font-weight: 700;
}
.tc-seg label span {
  display: inline;
  font-size: 0.9375rem;
  font-weight: inherit;
  text-transform: none;
  letter-spacing: 0;
  color: inherit;
}
.tc-seg input {
  position: absolute;
  opacity: 0;
  width: 1px;
  height: 1px;
  margin: 0;
  pointer-events: none;
}
.tc-seg label:focus-within {
  box-shadow: inset 0 0 0 2px var(--read-rule);
}
.tc-nhan {
  margin: 0 0 -6px;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--read-text-soft);
}
.tc-nut {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px 16px;
  margin-top: 2px;
}
.tc-nut button,
.tc-dau button,
.tc-loi button {
  min-height: 46px;
  padding: 10px 20px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-surface-elevated);
  color: var(--read-heading);
  font: inherit;
  font-size: 0.94rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 180ms var(--ease-out-quart),
              border-color 180ms var(--ease-out-quart),
              color 180ms var(--ease-out-quart),
              transform 140ms var(--ease-spring),
              filter 160ms var(--ease-out-quart);
}
.tc-nut button:active,
.tc-dau button:active {
  transform: scale(0.98);
}
.tc button.chinh {
  min-width: 196px;
  min-height: 48px;
  padding: 11px 28px;
  background: var(--read-btn-grad);
  border-color: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 700;
  font-size: 1rem;
  letter-spacing: 0.01em;
  box-shadow: var(--read-btn-shadow);
}
.tc button.chinh:hover {
  filter: brightness(1.06);
  transform: translateY(-1px);
}
.tc button.link {
  border-color: transparent;
  background: transparent;
  padding-inline: 4px;
  color: var(--read-link);
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 4px;
  box-shadow: none;
}
.tc-link-right {
  margin-left: auto;
}
.tc-doi-ngay {
  font-size: 0.875rem;
  min-height: 42px;
  padding: 8px 16px;
}
.tc-doi-ngay:hover {
  border-color: var(--read-han);
  color: var(--read-han);
}
.tc-phu {
  margin: 0;
  font-size: 0.875rem;
  color: var(--read-text-dim);
}
.tc-cho {
  margin: 0;
  font-size: 1rem;
  color: var(--read-text-dim);
}
.tc-cung-cue {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 12px;
  margin: 12px 0 0;
  padding: 10px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-text);
  font-size: 0.9rem;
}
.tc-cung-jump {
  min-height: 44px;
  padding: 6px 12px;
  border: 1px solid var(--read-rule);
  border-radius: 7px;
  background: var(--read-surface-elevated);
  color: var(--read-han);
  font: inherit;
  font-weight: 600;
  cursor: pointer;
}
.tc-loi {
  margin: 0;
  font-size: 1rem;
  color: var(--read-red);
}
.tc-kq {
  display: flex;
  flex-direction: column;
  gap: 24px;
  scroll-margin-top: 70px;
}
.tc-dau {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px 20px;
  padding: clamp(20px, 3vw, 28px) clamp(22px, 3vw, 30px);
  border-radius: 10px;
  background:
    var(--read-chiaroscuro),
    radial-gradient(ellipse 65% 80% at 0% 0%, var(--read-vermilion-soft), transparent 62%),
    linear-gradient(160deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
}
.tc-dau-diptych {
  display: grid;
  grid-template-columns: auto minmax(0, 1fr);
  align-items: center;
  gap: 22px 26px;
}
.tc-dau button.tc-portrait-btn {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 5px;
  width: 122px;
  min-height: 0;
  padding: 6px;
  border-radius: 6px;
  background: var(--read-art-mat);
  border: 1px solid var(--read-border-strong);
  cursor: pointer;
  overflow: hidden;
  transition: transform 200ms var(--ease-out-quart), border-color 200ms var(--ease-out-quart);
}
.tc-dau button.tc-portrait-btn:hover,
.tc-dau button.tc-portrait-btn:focus-visible {
  transform: translateY(-2px);
  border-color: var(--read-han);
  outline: none;
}
.tc-portrait-img {
  display: block;
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border-radius: 3px;
}
.tc-dau-main {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 0;
  width: 100%;
}
.tc-dau-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 18px;
}
.tc-dau-title-wrap {
  display: flex;
  align-items: center;
  gap: 14px;
  min-width: 0;
}
.tc-seal {
  width: 40px;
  height: 40px;
  flex: none;
  color: var(--read-vermilion-text);
  font-family: var(--font-display);
}
.tc-kq-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.85rem, 3.4vw, 2.45rem);
  font-weight: 800;
  letter-spacing: -0.02em;
  line-height: 1.12;
  color: var(--read-heading);
}
.tc-dau-star {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 8px 16px;
  padding-top: 10px;
  border-top: 1px solid var(--read-border);
}
.tc-star-line {
  margin: 0;
  font-size: 0.94rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.tc-star-line b {
  color: var(--read-heading);
  font-weight: 700;
}
.tc-dau button.tc-star-open {
  min-height: 36px;
  padding: 4px 0;
  border: 0;
  background: transparent;
  color: var(--read-han);
  font-size: 0.875rem;
  font-weight: 700;
  text-align: left;
  cursor: pointer;
  white-space: nowrap;
}
.tc-dau button.tc-star-open:hover {
  color: var(--read-heading);
  text-decoration: underline;
  text-underline-offset: 4px;
}
.tc-chuyen {
  padding: 20px 0;
  border-top: 1px solid var(--read-border);
  color: var(--read-text);
  max-width: 65ch;
}
.tc-chuyen :deep(p) {
  white-space: pre-line;
  font-size: 1rem;
}
.tc-chuyen :deep(li) {
  margin-left: 18px;
  font-size: 1rem;
}
.tc-kq :deep(.mhc) {
  margin: 0;
}
.tc-kq :deep(.mhc-cung) {
  scroll-margin-top: 70px;
}
.tc-hoc-thuat {
  border: 1px solid var(--read-border);
  border-radius: 14px;
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  padding: 0 22px;
}
.tc-hoc-thuat > summary {
  cursor: pointer;
  padding: 18px 0;
  font-family: var(--font-display);
  font-size: 1.05rem;
  font-weight: 700;
  color: var(--read-heading);
}
.tc-hoc-thuat-than {
  display: flex;
  flex-direction: column;
  gap: 20px;
  padding: 4px 0 22px;
}
@media (max-width: 859px) {
  .tc-o {
    grid-template-columns: 1fr;
  }
  .tc-o-art {
    order: -1;
  }
  .tc-mural-img {
    aspect-ratio: 16 / 9;
    max-height: 210px;
    object-position: center 42%;
  }
  .tc-astrolabe {
    display: none;
  }
}
@media (max-width: 560px) {
  .tc-dau-diptych {
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 16px;
  }
  .tc-dau button.tc-portrait-btn {
    width: 128px;
    padding: 5px;
    gap: 4px;
    margin-inline: auto;
  }
  .tc-dau-top {
    flex-direction: column;
    align-items: stretch;
    gap: 12px;
  }
  .tc-dau-title-wrap {
    justify-content: center;
  }
  .tc-dau-top .tc-doi-ngay {
    width: 100%;
    text-align: center;
  }
  .tc-dau-star {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  .tc-dau button.tc-star-open {
    white-space: normal;
  }
  .tc-seal {
    width: 36px;
    height: 36px;
  }
  .tc-kq-title {
    font-size: 1.6rem;
  }
  .tc-seg {
    display: grid;
    width: 100%;
  }
  .tc-seg-group {
    flex: 1 1 100%;
  }
  .tc :deep(.ons) {
    grid-template-columns: repeat(2, minmax(120px, 1fr));
  }
  .tc :deep(.ons > label:nth-child(3)) {
    grid-column: 1 / -1;
  }
  .tc :deep(.ons > label.ons-gio) {
    grid-column: span 1;
  }
  .tc :deep(.ons select),
  .tc :deep(.ons input) {
    min-width: 0;
    min-height: 44px;
    padding-inline: 10px;
    font-size: 0.94rem;
    box-sizing: border-box;
  }
  .tc-nut .chinh {
    flex: 1 1 100%;
  }
  .tc-link-right {
    margin-left: 0;
  }
  .tc-hoc-thuat {
    padding: 0 16px;
  }
}
.tc-lead {
  font-size: calc(0.96rem * var(--reading-scale, 1));
}
.tc-star-line {
  font-size: calc(0.94rem * var(--reading-scale, 1));
}
.tc-tet-copy p {
  font-size: calc(0.92rem * var(--reading-scale, 1));
}
.tc-khay-wrap,
.tc-tri-ky-wrap {
  scroll-margin-top: 72px;
}
.tc-khay-wrap:focus,
.tc-tri-ky-wrap:focus {
  outline: none;
}
.tc-tri-ky-details {
  border: 1px solid var(--read-border);
  border-radius: 12px;
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  padding: 0 16px;
}
.tc-tri-ky-summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  min-height: 44px;
  padding: 12px 0;
  cursor: pointer;
  list-style: none;
  font-family: var(--font-display);
  font-size: calc(1rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading);
}
.tc-tri-ky-summary::-webkit-details-marker {
  display: none;
}
.tc-tri-ky-summary:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
  border-radius: 8px;
}
.tc-tri-ky-chevron {
  flex: none;
  color: var(--read-text-dim);
  font-size: 0.9rem;
}
.tc-tri-ky-details[open] .tc-tri-ky-chevron {
  transform: rotate(180deg);
}
.tc-tri-ky-body {
  padding: 4px 0 16px;
}
.tc-bridges-wrap {
  display: flex;
  flex-direction: column;
  gap: 14px;
}
.tc-bridge-status {
  margin: 0;
  padding: 8px 12px;
  border-radius: 8px;
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: calc(0.86rem * var(--reading-scale, 1));
}
.tc-guong-note {
  margin: 4px 0 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-dim);
}
.tc-guong {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 18px 20px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-han);
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
}
.tc-guong-head {
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.tc-guong-eyebrow {
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}
.tc-guong-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(1.18rem * var(--reading-scale, 1));
  font-weight: 800;
  line-height: 1.3;
  color: var(--read-heading);
}
.tc-guong-list {
  margin: 0;
  padding-left: 20px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: calc(0.96rem * var(--reading-scale, 1));
  line-height: 1.55;
  color: var(--read-text-soft);
}
.tc-guong-list li::marker {
  color: var(--read-han);
  font-weight: 700;
}
.tc-guong-label {
  color: var(--read-heading);
  margin-right: 4px;
}
.tc-tet {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 18px 20px;
  border: 1px solid var(--read-border-strong);
  border-top: 2px solid var(--read-rule);
  border-radius: 12px;
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
}
.tc-tet-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px 18px;
}
.tc-tet-copy {
  flex: 1 1 280px;
}
.tc-tet-title {
  margin: 0 0 4px;
  font-family: var(--font-display);
  font-size: 1.18rem;
  font-weight: 800;
  color: var(--read-heading);
}
.tc-tet-copy p {
  margin: 0;
  font-size: 0.92rem;
  color: var(--read-text-dim);
}
.tc-tet-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.tc-tet-actions button,
.tc-tet-pdf {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 8px 14px;
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  background: var(--read-bg-soft);
  color: var(--read-text);
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
  box-sizing: border-box;
  transition: border-color 160ms var(--ease-out-quart), color 160ms var(--ease-out-quart);
}
.tc-tet-actions button:hover,
.tc-tet-pdf:hover {
  border-color: var(--read-rule);
  color: var(--read-heading);
}
.tc-tet-tabs {
  display: inline-grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 4px;
  padding: 4px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-bg-soft);
  max-width: 420px;
}
.tc-tet-tab {
  min-height: 44px;
  padding: 8px 14px;
  border: 1px solid transparent;
  border-radius: 6px;
  background: transparent;
  color: var(--read-text-dim);
  font: inherit;
  font-size: 0.9rem;
  font-weight: 600;
  cursor: pointer;
  transition: background-color 160ms var(--ease-out-quart),
              border-color 160ms var(--ease-out-quart),
              color 160ms var(--ease-out-quart);
}
.tc-tet-tab:hover {
  color: var(--read-heading);
}
.tc-tet-tab.on {
  background: var(--read-surface-elevated);
  border-color: var(--read-rule);
  color: var(--read-heading);
  font-weight: 700;
}
.tc-tet-tab:focus-visible,
.tc-tet-actions button:focus-visible,
.tc-tet-pdf:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.tc-tet-luu-nguyet,
.tc-tet-tong-van {
  min-width: 0;
}
.tc-tet :deep(.tv27),
.tc-tet :deep(.ln27) {
  border-color: var(--read-border);
}
@media (max-width: 560px) {
  .tc-tet {
    padding: 16px;
  }
  .tc-tet-tabs {
    max-width: none;
    width: 100%;
  }
  .tc-tet-actions {
    width: 100%;
  }
  .tc-tet-actions button,
  .tc-tet-pdf {
    flex: 1 1 auto;
    justify-content: center;
  }
}
@media (prefers-reduced-motion: reduce) {
  .tc-astrolabe {
    animation: none;
  }
  .tc-ten input,
  .tc-seg label,
  .tc-nut button,
  .tc-dau button,
  .tc-portrait-btn,
  .tc-tet-actions button,
  .tc-tet-pdf,
  .tc-tet-tab {
    transition: none;
  }
  .tc button.chinh:hover,
  .tc-nut button:active,
  .tc-dau button:active,
  .tc-portrait-btn:hover {
    transform: none;
  }
}
</style>
