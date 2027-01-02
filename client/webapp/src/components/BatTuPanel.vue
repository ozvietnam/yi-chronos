<script setup>
import { computed, h, onBeforeUnmount, ref, watch } from "vue";
import { castBatTu, castHaLac, batTuHolistic, batTuLuanGiai, batTuLuuNien, batTuHonNhan, batTuSuNghiep, batTuTaiVan, batTuSucKhoe, batTuLucThan, haLacLuanGiai, downloadBatTuBaoMenhPdf } from "../lib/api";
import { useActivePersonBirth } from "../stores/useActivePersonBirth.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import { saveCasting, activePerson, apiPersons } from "../stores/userDataStore.js";
import { currentUser, isAuthenticated, sessionToken } from "../stores/authStore.js";
import HexagramImage from "./HexagramImage.vue";
import HexagramDetailModal from "./HexagramDetailModal.vue";
import RefBlock from "./RefBlock.vue";
import LoiSachList from "./LoiSachList.vue";
import NguyenLyLa from "./NguyenLyLa.vue";
import AuspiciousDayPanel from "./wiki/AuspiciousDayPanel.vue";
import TimGioSinh from "./TimGioSinh.vue";
import ONgaySinh from "./ONgaySinh.vue";
import Adr0002PolyphonicCard from "./wiki/Adr0002PolyphonicCard.vue";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";
import KhayMotCham from "./KhayMotCham.vue";
import TongVan2027Card from "./TongVan2027Card.vue";
import TamSuSauTheCard from "./TamSuSauTheCard.vue";
import BuKhuyetTang7Card from "./BuKhuyetTang7Card.vue";
import BatTuDeepCausalCard from "./BatTuDeepCausalCard.vue";
import { useHexagramModal } from "../composables/useHexagramModal";
import { openConceptPopup } from "../composables/useBatTuConceptPopup.js";
import { useReadingPrefs } from "../composables/useReadingPrefs.js";
import { ACTIVE_DILEMMAS, useSoulmateProfile } from "../composables/useSoulmateProfile.js";
import {
  CONCERN_CHIPS,
  matchesGenderLens,
  useLifeStageGenderLens,
} from "../composables/useLifeStageGenderLens.js";
import { muiCua, resolvePersonTimezone } from "../lib/dongHo.js";
import { buildPlainBatTuSummary, cachCucDualMetaphor, DUNG_THAN_PLAIN_LABELS, plainThapThan, plainThapThanHint } from "../lib/batTuPlainVi.js";

// ── State ─────────────────────────────────────────────────────────────────────

const inputBirth = ref("");
const inputGender = ref("nam");
const inputTimezone = computed(() => muiCua(inputBirth.value));   // theo hồ sơ (ADR-0040)
const showHourQuiz = ref(false);
const showNoHourModal = ref(false);
const noHourDate = ref("");
const noHourUnknown = ref(true);
const noHourGender = ref("nam");
const noHourLoading = ref(false);
const noHourError = ref("");
const noHourData = ref(null);

function openNoHourModal() {
  const existing = (inputBirth.value || "").slice(0, 10);
  if (/^\d{4}-\d{2}-\d{2}$/.test(existing)) noHourDate.value = existing;
  noHourUnknown.value = true;
  noHourGender.value = inputGender.value || "nam";
  noHourError.value = "";
  showNoHourModal.value = true;
}

function onNoHourDate(isoDate) {
  if (/^\d{4}-\d{2}-\d{2}$/.test(isoDate || "")) noHourDate.value = isoDate;
}

function onNoHourModelUpdate(v) {
  if (/^\d{4}-\d{2}-\d{2}/.test(v || "")) noHourDate.value = v.slice(0, 10);
}

async function runNoHourScan() {
  const day = (noHourDate.value || "").slice(0, 10);
  if (!/^\d{4}-\d{2}-\d{2}$/.test(day)) {
    noHourError.value = "Xin nhập ngày sinh hợp lệ (ngày / tháng / năm).";
    return;
  }
  noHourLoading.value = true;
  noHourError.value = "";
  try {
    const r = await fetch("/api/bat-tu/khong-gio-sinh", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        birth_date: day,
        gender: noHourGender.value,
        timezone: muiCua(day) || "Asia/Ho_Chi_Minh",
        include_ha_lac: true,
      }),
    });
    const d = await r.json().catch(() => ({}));
    if (!r.ok) {
      noHourError.value = d.detail || `Không quét được 12 canh giờ (HTTP ${r.status}).`;
      return;
    }
    noHourData.value = d;
  } catch (e) {
    noHourError.value = e?.message || "Lỗi kết nối máy chủ khi quét 12 canh giờ.";
  } finally {
    noHourLoading.value = false;
  }
}

const batTuData = ref(null);
const batTuPolyphonic = ref(null);
const haLacData = ref(null);
const copyTuTruStatus = ref("");
const selectedConcern = ref("");
const selectedBirthProvince = ref("");

const READING_PREFS_KEY = "yi.reading.prefs.v1";
const { scale: readingScale } = useReadingPrefs();

function hasSavedManualFontScale() {
  if (typeof window === "undefined") return false;
  try {
    const raw = window.localStorage.getItem(READING_PREFS_KEY);
    if (!raw) return false;
    const parsed = JSON.parse(raw);
    return Boolean(
      parsed &&
      typeof parsed === "object" &&
      typeof parsed.scale === "number" &&
      Number.isFinite(parsed.scale),
    );
  } catch {
    return false;
  }
}

const manualScaleLocked = ref(hasSavedManualFontScale() || Math.abs(readingScale.value - 1) > 0.001);
watch(readingScale, (val) => {
  if (typeof val === "number" && Number.isFinite(val)) {
    manualScaleLocked.value = true;
  }
});

const lensActivePerson = computed(() => {
  const base = activePerson.value && typeof activePerson.value === "object" ? activePerson.value : {};
  const merged = { ...base };
  if (inputBirth.value) merged.birth_datetime_local = inputBirth.value;
  if (inputGender.value) merged.gender = inputGender.value;
  if (selectedBirthProvince.value) merged.birth_province = selectedBirthProvince.value;
  return merged;
});

const {
  stage: lifeStage,
  gender: lensGender,
  lens: lifeLens,
  autoLargeFont,
  fontScale: lensFontScale,
  concernOrder,
} = useLifeStageGenderLens(lensActivePerson);

const PROFILE_CONCERN_TO_CHIP = Object.freeze({
  mo_rong_lam_an: "su_nghiep",
  doi_viec: "su_nghiep",
  giu_an_toan_tien: "tien_bac",
  go_khuc_mac_tinh_cam: "tinh_cam",
  huong_di_con_cai: "tinh_cam",
  hoi_phuc_nang_luong: "suc_khoe",
  su_nghiep: "su_nghiep",
  tien_bac: "tien_bac",
  tinh_cam: "tinh_cam",
  suc_khoe: "suc_khoe",
  quyet_dinh: "quyet_dinh",
});

const CHIP_TO_PROFILE_CONCERN = Object.freeze({
  su_nghiep: "mo_rong_lam_an",
  tien_bac: "giu_an_toan_tien",
  tinh_cam: "go_khuc_mac_tinh_cam",
  suc_khoe: "hoi_phuc_nang_luong",
  quyet_dinh: "quyet_dinh",
});

const DILEMMA_TO_CHIP = Object.freeze({
  ky_hop_dong: "quyet_dinh",
  hun_von: "tien_bac",
  doi_viec: "su_nghiep",
  mua_nha: "quyet_dinh",
  tinh_cam: "tinh_cam",
  can_pin: "suc_khoe",
});

const PROFILE_CONCERN_LABELS = Object.freeze({
  mo_rong_lam_an: "Mở rộng làm ăn",
  doi_viec: "Đổi việc",
  giu_an_toan_tien: "Giữ an toàn tiền",
  go_khuc_mac_tinh_cam: "Gỡ khúc mắc tình cảm",
  huong_di_con_cai: "Hướng đi con cái",
  hoi_phuc_nang_luong: "Hồi phục năng lượng",
  su_nghiep: "Sự nghiệp",
  tien_bac: "Tiền bạc",
  tinh_cam: "Tình cảm",
  suc_khoe: "Sức khỏe",
  quyet_dinh: "Quyết định",
});

const DILEMMA_LABEL_BY_ID = Object.freeze(
  Object.fromEntries(ACTIVE_DILEMMAS.map((item) => [item.id, item.label])),
);

function pickOwn(map, key) {
  if (typeof key !== "string" || !key) return "";
  return Object.hasOwn(map, key) ? map[key] : "";
}

const soulmateUserId = computed(() => {
  const raw = currentUser.value?.user_id ?? currentUser.value?.id;
  return raw !== null && raw !== undefined ? raw : "";
});

const numericPersonId = computed(() => {
  const raw = activePerson.value?.id;
  if (typeof raw === "number" && Number.isInteger(raw) && raw > 0) return raw;
  const s = String(raw ?? "").trim();
  return /^[1-9]\d*$/.test(s) ? Number(s) : "";
});

const soulmateProfile = useSoulmateProfile({
  activePerson,
  userId: soulmateUserId,
  personId: numericPersonId,
  isLoggedIn: isAuthenticated,
});

const profileLayers = computed(() => {
  const raw = soulmateProfile.layers.value;
  return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
});

const savedDilemmaLayer = computed(() => {
  const raw = profileLayers.value.dilemma;
  return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
});

const savedLocationLayer = computed(() => {
  const raw = profileLayers.value.location;
  return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
});

const savedCalibrationLayer = computed(() => {
  const raw = profileLayers.value.calibration;
  return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : {};
});

const savedProfileConcernId = computed(() => {
  const raw = String(savedDilemmaLayer.value.concern || "").trim();
  return Object.hasOwn(PROFILE_CONCERN_LABELS, raw) ? raw : "";
});

const savedActiveDilemmaId = computed(() => {
  const raw = String(savedDilemmaLayer.value.active_dilemma || "").trim();
  return Object.hasOwn(DILEMMA_LABEL_BY_ID, raw) ? raw : "";
});

const savedFocusChip = computed(() => (
  pickOwn(PROFILE_CONCERN_TO_CHIP, savedProfileConcernId.value)
  || pickOwn(DILEMMA_TO_CHIP, savedActiveDilemmaId.value)
  || ""
));

const savedFocusLabel = computed(() => (
  pickOwn(PROFILE_CONCERN_LABELS, savedProfileConcernId.value)
  || pickOwn(DILEMMA_LABEL_BY_ID, savedActiveDilemmaId.value)
  || ""
));

const hasSavedFocus = computed(() => Boolean(savedProfileConcernId.value || savedActiveDilemmaId.value));
const hasSavedCalibration = computed(() => Boolean(savedCalibrationLayer.value.outcome));
const effectiveConcern = computed(() => selectedConcern.value || savedFocusChip.value || "");
const khayConcernTouchedInSession = ref(false);
const khaySaveNotice = ref("");
let khaySaveSeq = 0;

watch(
  () => activePerson.value?.person_key || "",
  () => {
    selectedBirthProvince.value = "";
    selectedConcern.value = "";
    khayConcernTouchedInSession.value = false;
    khaySaveSeq += 1;
    khaySaveNotice.value = "";
  },
);

const effectiveFontScale = computed(() => {
  if (manualScaleLocked.value) return null;
  if (autoLargeFont.value && Number(lensFontScale.value) > 1) return Number(lensFontScale.value);
  return null;
});

const panelScaleStyle = computed(() =>
  effectiveFontScale.value ? { "--reading-scale": String(effectiveFontScale.value) } : undefined,
);

const activeTrayProvince = computed(
  () => selectedBirthProvince.value || activeBirthLocation().birthProvince || "",
);

const hasSavedProvince = computed(() => Boolean(
  activeTrayProvince.value
  || savedLocationLayer.value.birth_place
  || savedLocationLayer.value.living_city,
));

const showKhayMotCham = computed(() => {
  if (hasSavedFocus.value && hasSavedProvince.value && hasSavedCalibration.value) return false;
  if (hasSavedFocus.value && !khayConcernTouchedInSession.value) return false;
  return true;
});

function soulmateSaveOptions() {
  return {
    userId: soulmateUserId.value,
    personId: numericPersonId.value,
    isLoggedIn: isAuthenticated.value,
    sessionToken: sessionToken.value || "",
    requireServer: Boolean(isAuthenticated.value && numericPersonId.value),
  };
}

function formatKhaySaveError(res) {
  if (res?.status === 401 || res?.status === 403) {
    return "Bạn cần đăng nhập lại để lưu lựa chọn vào hồ sơ.";
  }
  return "Chưa lưu được lựa chọn vào hồ sơ lúc này, bạn thử lại sau nhé.";
}

async function persistKhayLayer(ringId, payload) {
  const seq = (khaySaveSeq += 1);
  khaySaveNotice.value = "";
  try {
    const res = await soulmateProfile.saveLayer(ringId, payload, soulmateSaveOptions());
    if (seq !== khaySaveSeq) return;
    if (!res?.ok) {
      khaySaveNotice.value = formatKhaySaveError(res);
    }
  } catch {
    if (seq !== khaySaveSeq) return;
    khaySaveNotice.value = formatKhaySaveError({ status: 0 });
  }
}

function saveFocusToSoulmate(chipId) {
  const cleanChip = String(chipId || "").trim();
  if (!cleanChip) {
    const existing = savedDilemmaLayer.value;
    if (!savedActiveDilemmaId.value && !existing.deadline_hint && savedProfileConcernId.value) {
      soulmateProfile.clearLayer("dilemma");
    }
    return;
  }
  const mappedConcern = pickOwn(CHIP_TO_PROFILE_CONCERN, cleanChip);
  if (!mappedConcern) return;
  const existing = savedDilemmaLayer.value;
  const payload = { concern: mappedConcern };
  if (savedActiveDilemmaId.value) payload.active_dilemma = savedActiveDilemmaId.value;
  if (typeof existing.deadline_hint === "string" && existing.deadline_hint.trim()) {
    payload.deadline_hint = existing.deadline_hint.trim();
  }
  persistKhayLayer("dilemma", payload);
}

function onKhayConcernChange(nextConcern) {
  const clean = typeof nextConcern === "string" ? nextConcern.trim() : "";
  selectedConcern.value = clean;
  if (clean) khayConcernTouchedInSession.value = true;
  saveFocusToSoulmate(clean);
}

function onKhayProvinceChange(nextProvince) {
  const clean = typeof nextProvince === "string" ? nextProvince.trim() : "";
  selectedBirthProvince.value = clean;
  if (!clean || clean === String(savedLocationLayer.value.birth_place || "").trim()) return;
  persistKhayLayer("location", { ...savedLocationLayer.value, birth_place: clean });
}

function onKhayFeedbackSaved(event) {
  const outcome = event?.outcome;
  if (outcome !== "dung" && outcome !== "chua_khop") return;
  const payload = { outcome };
  if (typeof savedCalibrationLayer.value.note === "string" && savedCalibrationLayer.value.note.trim()) {
    payload.note = savedCalibrationLayer.value.note.trim();
  }
  persistKhayLayer("calibration", payload);
}

function onKhaySavePerson(patch) {
  if (!patch || typeof patch !== "object") return;
  if (typeof patch.concern === "string") selectedConcern.value = patch.concern;
  if (typeof patch.birth_province === "string") selectedBirthProvince.value = patch.birth_province;
}

const TANG7_MAX_COMPANIONS = 12;
const TANG7_DATE_RE =
  /^\d{4}-\d{2}-\d{2}(?:[T ]\d{2}:\d{2}(?::\d{2}(?:\.\d{1,6})?)?(?:Z|[+-]\d{2}:?\d{2})?)?$/;

function isValidTang7Birth(rawBirth) {
  if (!rawBirth || rawBirth.length > 40 || !TANG7_DATE_RE.test(rawBirth)) return false;
  const year = Number(rawBirth.slice(0, 4));
  const month = Number(rawBirth.slice(5, 7));
  const day = Number(rawBirth.slice(8, 10));
  if (year < 1900 || year > 2100 || month < 1 || month > 12 || day < 1 || day > 31) return false;
  const probe = new Date(Date.UTC(year, month - 1, day));
  if (
    probe.getUTCFullYear() !== year
    || probe.getUTCMonth() + 1 !== month
    || probe.getUTCDate() !== day
  ) {
    return false;
  }
  if (rawBirth.length > 10) {
    const hh = Number(rawBirth.slice(11, 13));
    const mm = Number(rawBirth.slice(14, 16));
    const ss = rawBirth.charAt(16) === ":" ? Number(rawBirth.slice(17, 19)) : 0;
    if (hh > 23 || mm > 59 || ss > 59) return false;
    const offsetMatch = rawBirth.match(/([+-])(\d{2}):?(\d{2})$/);
    if (offsetMatch && (Number(offsetMatch[2]) > 23 || Number(offsetMatch[3]) > 59)) return false;
  }
  return true;
}
const TANG7_RELATION_MAP = Object.freeze({
  spouse: "spouse",
  wife: "spouse",
  husband: "spouse",
  crush: "spouse",
  vo_chong: "spouse",
  nguoi_thuong: "spouse",
  ban_doi: "spouse",
  child: "child",
  child_1: "child",
  child_2: "child",
  con: "child",
  con_cai: "child",
  partner: "partner",
  colleague: "partner",
  cong_su: "partner",
  doi_tac: "partner",
});
const TANG7_GENDER_MAP = Object.freeze({
  nam: "nam",
  male: "nam",
  m: "nam",
  "nữ": "nữ",
  nu: "nữ",
  female: "nữ",
  f: "nữ",
});
const tang7Open = ref(false);

watch(batTuData, (val) => {
  if (!val) tang7Open.value = false;
});
watch(() => activePerson.value?.person_key || "", () => {
  tang7Open.value = false;
});

const activeSolarLocation = computed(() => {
  const loc = activeBirthLocation();
  const p = activePerson.value || {};
  const profBirth = birthMinuteKey(p.birth_datetime_local);
  const curBirth = birthMinuteKey(inputBirth.value);
  if (profBirth && curBirth && profBirth !== curBirth) {
    return { birthProvince: "", birthLongitude: null };
  }
  const selectedProv = normalizeBirthProvince(selectedBirthProvince.value);
  if (selectedProv) {
    const sameProvince = loc.birthProvince && selectedProv === loc.birthProvince;
    return {
      birthProvince: selectedProv,
      birthLongitude: sameProvince ? loc.birthLongitude : null,
    };
  }
  return {
    birthProvince: loc.birthProvince || "",
    birthLongitude: loc.birthLongitude,
  };
});

const tang7SelfProfile = computed(() => {
  const birth = String(inputBirth.value || "").trim();
  if (!birth) return null;
  const rawGender = String(inputGender.value || "").normalize("NFC").trim().toLowerCase();
  const gender = TANG7_GENDER_MAP[rawGender];
  const profile = gender
    ? { birth_datetime_local: birth, gender, timezone: inputTimezone.value }
    : { birth_datetime_local: birth, timezone: inputTimezone.value };
  const { birthProvince, birthLongitude } = activeSolarLocation.value;
  if (birthProvince) profile.birth_province = birthProvince;
  if (birthLongitude !== null) profile.birth_longitude = birthLongitude;
  return profile;
});

const tang7Companions = computed(() => {
  if (!isAuthenticated.value || !Array.isArray(apiPersons.value)) return [];
  const activeKey = activePerson.value?.person_key || "";
  const out = [];
  for (const person of apiPersons.value) {
    if (!person || typeof person !== "object") continue;
    if (activeKey && person.person_key === activeKey) continue;
    const rawRel = String(person.relationship || person.role || "").normalize("NFC").trim().toLowerCase();
    if (!rawRel || rawRel === "self") continue;
    const relation = TANG7_RELATION_MAP[rawRel];
    if (!relation) continue;
    const rawBirth = String(person.birth_datetime_local || person.birth_date || "").trim();
    if (!isValidTang7Birth(rawBirth)) continue;
    const rawTz = typeof person.timezone === "string" ? person.timezone.trim() : "";
    const normalizedPerson = rawTz && rawTz.length <= 64
      ? { ...person, timezone: rawTz }
      : { ...person, timezone: "" };
    const item = {
      relation,
      birth_datetime_local: rawBirth,
      timezone: resolvePersonTimezone(normalizedPerson, rawBirth) || inputTimezone.value,
    };
    const rawGender = String(person.gender || "").normalize("NFC").trim().toLowerCase();
    const gender = TANG7_GENDER_MAP[rawGender];
    if (gender) item.gender = gender;
    const birthProvince = normalizeBirthProvince(person.birth_province || person.birth_place || "");
    if (birthProvince) item.birth_province = birthProvince;
    const birthLongitude = normalizeBirthLongitude(person.birth_longitude);
    if (birthLongitude !== null) item.birth_longitude = birthLongitude;
    out.push(item);
    if (out.length >= TANG7_MAX_COMPANIONS) break;
  }
  return out;
});

const tang7SummaryLabel = computed(() => {
  const count = tang7Companions.value.length;
  if (count > 0) {
    return `Người thương, Con cái & Cộng sự (Đã kết nối ${count} hồ sơ · Tầng 7)`;
  }
  return "Người thương, Con cái & Cộng sự (Tầng 7)";
});

const SAMPLE_SPACE_LABELS = Object.freeze({
  SP_BAT_TU_STRATIFIED_720: "720 lá số mẫu phân tầng",
});
const QUOTE_TRANSLATION_VI = Object.freeze({
  "夫運者，人生之傳舍。": "Vận hạn giống như trạm dừng chân trên hành trình đời người.",
});
function formatSampleSpaceLabel(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (SAMPLE_SPACE_LABELS[s]) return SAMPLE_SPACE_LABELS[s];
  return s.replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng");
}
function formatSourceUrnLabel(raw) {
  const s = String(raw || "").trim();
  if (!s) return "";
  if (s.includes("tam-menh-thong-hoi:p2:11365-11375")) {
    return "Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)";
  }
  if (/tam-menh-thong-hoi/i.test(s)) return "Tam Mệnh Thông Hội (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:tang-san-boc-dich/i.test(s)) return "Tăng San Bốc Dịch (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:ditiansui/i.test(s)) return "Trích Thiên Tủy (cổ thư phạm vi công cộng)";
  if (/urn:yi:wikisource:yuanhai/i.test(s)) return "Uyên Hải Tử Bình (cổ thư phạm vi công cộng)";
  if (/urn:yi:[a-z0-9:_/.-]+/i.test(s)) return "Cổ thư phạm vi công cộng";
  return s;
}
function sanitizePolyphonicText(raw) {
  return String(raw || "")
    .replace(/\bSP_BAT_TU_STRATIFIED_720\b/g, "720 lá số mẫu phân tầng")
    .replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng")
    .replace(/三命通會・人生傳舍/g, "Tam Mệnh Thông Hội — chương Luận Vận (cổ thư phạm vi công cộng)")
    .replace(/夫運者，人生之傳舍。/g, "Vận hạn giống như trạm dừng chân trên hành trình đời người.")
    .replace(/`?rule-[a-z0-9-]+`?/gi, "")
    .replace(/\bgói W\d{2}\b|\bW\d{2}\b/gi, "")
    .replace(/urn:yi:[a-z0-9:_/.-]+/gi, "cổ thư phạm vi công cộng")
    .replace(/ {2,}/g, " ")
    .replace(/ ([:;,.])/g, "$1")
    .trim();
}
const readerBatTuPolyphonic = computed(() => {
  const ctx = batTuPolyphonic.value;
  if (!ctx || typeof ctx !== "object") return null;
  const nextBase = ctx.base_rate && typeof ctx.base_rate === "object"
    ? {
        ...ctx.base_rate,
        sample_space_id: ctx.base_rate.sample_space_id
          ? formatSampleSpaceLabel(ctx.base_rate.sample_space_id)
          : ctx.base_rate.sample_space_id,
        guidance_vi: ctx.base_rate.guidance_vi
          ? sanitizePolyphonicText(ctx.base_rate.guidance_vi)
          : ctx.base_rate.guidance_vi,
      }
    : ctx.base_rate;
  const nextVoices = Array.isArray(ctx.da_thanh_truong_phai)
    ? ctx.da_thanh_truong_phai.map((v) => {
        if (!v || typeof v !== "object") return v;
        const quote = String(v.source_quote_zh || "").trim();
        const translated = QUOTE_TRANSLATION_VI[quote] || "";
        const rawStmt = sanitizePolyphonicText(v.statement_vi || "");
        const stmt = translated && !rawStmt.includes(translated)
          ? (rawStmt ? `${rawStmt} (Nghĩa: ${translated})` : translated)
          : rawStmt;
        return {
          ...v,
          statement_vi: stmt,
          source_urn: v.source_urn ? formatSourceUrnLabel(v.source_urn) : v.source_urn,
        };
      })
    : ctx.da_thanh_truong_phai;
  return {
    ...ctx,
    base_rate: nextBase,
    da_thanh_truong_phai: nextVoices,
    author_respect_note_vi: ctx.author_respect_note_vi
      ? sanitizePolyphonicText(ctx.author_respect_note_vi)
      : ctx.author_respect_note_vi,
  };
});

const FIRST_LAYER_GLOSSARY_ITEMS = Object.freeze([
  { term: "Thực Thần", gloss: "nét biểu đạt, tạo giá trị" },
  { term: "Chính Ấn", gloss: "nền học hỏi, nâng đỡ" },
  { term: "Kiếp Tài", gloss: "năng lượng cạnh tranh, chia sẻ" },
  { term: "Thất Sát", gloss: "áp lực rèn bản lĩnh" },
  { term: "Phù Ức", gloss: "bù chỗ mỏng, bớt chỗ dư" },
  { term: "Điều Hầu", gloss: "cân bằng nóng–lạnh theo mùa" },
]);

const firstLayerGlossary = computed(() => {
  const bt = batTuData.value;
  if (!bt) return [];
  const pieces = [];
  const ps = bt.tu_tru?.pillars || {};
  for (const pos of ["year", "month", "day", "hour"]) {
    const p = ps[pos];
    if (!p) continue;
    if (p.stem_thap_than) pieces.push(String(p.stem_thap_than));
    for (const h of p.hidden_stems_with_thap_than || []) {
      if (h?.thap_than) pieces.push(String(h.thap_than));
    }
  }
  if (bt.cach_cuc?.cach_name) pieces.push(String(bt.cach_cuc.cach_name));
  if (bt.dung_than?.dung_than_reason) pieces.push(String(bt.dung_than.dung_than_reason));
  if (bt.dung_than?.dung_than_role_vi) pieces.push(String(bt.dung_than.dung_than_role_vi));
  if (bt.dung_than?.cach_doc_thu_hai?.dung_than_reason) {
    pieces.push(String(bt.dung_than.cach_doc_thu_hai.dung_than_reason));
  }
  if (bt.dung_than?.dieu_hau) pieces.push("điều hầu");
  const methods = holisticData.value?.dung_than_method_plain;
  if (methods && typeof methods === "object") {
    for (const m of Object.values(methods)) {
      if (m?.classical_name) pieces.push(String(m.classical_name));
    }
  }
  const haystack = pieces.join(" | ").normalize("NFC").toLowerCase();
  return FIRST_LAYER_GLOSSARY_ITEMS.filter(({ term }) =>
    haystack.includes(term.normalize("NFC").toLowerCase()),
  );
});

watch(batTuData, async (val) => {
  if (!val || batTuPolyphonic.value) return;
  try {
    const r = await fetch("/api/wiki-12-tang/adr0002/polyphonic?school=bat_tu&only_divergent=true&limit=1");
    if (!r.ok) return;
    const d = await r.json();
    batTuPolyphonic.value = (d.items && d.items[0]) || null;
  } catch { /* hiển thị đối chiếu bổ sung — lỗi mạng không chặn lá số Bát Tự */ }
});
const luanGiaiData = ref(null);
const luanGiaiLoading = ref(false);
const luanGiaiError = ref("");
let luanGiaiSeq = 0;
let luanGiaiController = null;

function abortLuanGiai() {
  if (luanGiaiController) {
    luanGiaiController.abort();
    luanGiaiController = null;
  }
}

const BAO_MENH_PDF_FILENAME = "bao-menh-bat-tu.pdf";
const baoMenhPdfLoading = ref(false);
const baoMenhPdfError = ref("");
let baoMenhPdfSeq = 0;
let baoMenhPdfController = null;
const baoMenhPdfRevokeTimers = new Map();
const canDownloadBaoMenhPdf = computed(() =>
  Boolean(batTuData.value && String(inputBirth.value || "").trim()),
);
const hasBirthLocationForPdf = computed(() => {
  const loc = activeBirthLocation();
  return Boolean(loc.birthProvince || loc.birthLongitude !== null);
});

function clearBaoMenhPdfRevokeTimers() {
  for (const [timerId, objectUrl] of baoMenhPdfRevokeTimers.entries()) {
    clearTimeout(timerId);
    if (typeof URL !== "undefined" && typeof URL.revokeObjectURL === "function") {
      URL.revokeObjectURL(objectUrl);
    }
  }
  baoMenhPdfRevokeTimers.clear();
}

function abortBaoMenhPdf() {
  if (baoMenhPdfController) {
    baoMenhPdfController.abort();
    baoMenhPdfController = null;
  }
}

function resetBaoMenhPdfState() {
  baoMenhPdfSeq += 1;
  abortBaoMenhPdf();
  baoMenhPdfLoading.value = false;
  baoMenhPdfError.value = "";
}

onBeforeUnmount(() => {
  luanGiaiSeq += 1;
  abortLuanGiai();
  resetBaoMenhPdfState();
  clearBaoMenhPdfRevokeTimers();
});

function hasCausalText(raw) {
  if (typeof raw === "number") return Number.isFinite(raw);
  if (typeof raw !== "string") return false;
  return raw
    .replace(/\*{2,}/g, "")
    .replace(/[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+/g, "")
    .replace(/\(\s*\)/g, "")
    .trim().length > 0;
}

const luanSau0069 = computed(() => {
  const raw = luanGiaiData.value?.luan_sau_0069;
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  if (hasCausalText(raw.hinh_tuong_doi_song)) return raw;
  const chain = Array.isArray(raw.mach_nhan_qua) ? raw.mach_nhan_qua : [];
  return chain.some(
    (step) =>
      step &&
      typeof step === "object" &&
      !Array.isArray(step) &&
      hasCausalText(step.noi_dung),
  )
    ? raw
    : null;
});

watch(() => activePerson.value?.person_key || "", () => {
  luanGiaiSeq += 1;
  abortLuanGiai();
  luanGiaiData.value = null;
  luanGiaiLoading.value = false;
  luanGiaiError.value = "";
  resetBaoMenhPdfState();
});
const luuNienData = ref(null);
const luuNienLoading = ref(false);
const luuNienError = ref("");
const honNhanData = ref(null);
const honNhanLoading = ref(false);
const honNhanError = ref("");
const suNghiepData = ref(null);
const suNghiepLoading = ref(false);
const suNghiepError = ref("");
const taiVanData = ref(null);
const taiVanLoading = ref(false);
const taiVanError = ref("");
const sucKhoeData = ref(null);
const lucThanData = ref(null);
const lucThanLoading = ref(false);
const lucThanError = ref("");
const sucKhoeLoading = ref(false);
const sucKhoeError = ref("");
const haLacLuanData = ref(null);
const haLacLuanLoading = ref(false);
const haLacLuanError = ref("");
const loading = ref(false);
const errorMsg = ref("");

// Nhập ngày sinh 1 lần ở profile → tự điền + tự chạy kết quả; đổi profile → chạy lại người mới.
useActivePersonBirth(inputBirth, { onReady: castAll, genderRef: inputGender });

const { openSlug, openHexagram, closeHexagram } = useHexagramModal();

// ── Visual maps ──────────────────────────────────────────────────────────────

const ELEMENT_COLOR = {
  kim: "var(--hanh-kim)",
  hỏa: "var(--hanh-hoa)",
  mộc: "var(--hanh-moc)",
  thủy: "var(--hanh-thuy)",
  thổ: "var(--hanh-tho)",
};

const ELEMENT_GLYPH = {
  kim: "金", "mộc": "木", "thủy": "水", "hỏa": "火", "thổ": "土",
};

const THAP_THAN_COLOR = {
  "Tỷ Kiên":   "var(--read-text-soft)",
  "Kiếp Tài":  "var(--read-text-dim)",
  "Thực Thần": "var(--read-green)",
  "Thương Quan": "var(--read-jade-soft)",
  "Thiên Tài":  "var(--read-han)",
  "Chính Tài":  "var(--read-han)",
  "Thất Sát":   "var(--read-vermilion-text)",
  "Chính Quan": "var(--hanh-thuy)",
  "Thiên Ấn":   "var(--read-vermilion-text)",
  "Chính Ấn":   "var(--read-heading)",
  "Bản thân":   "var(--read-heading)",
};

// ── Actions ──────────────────────────────────────────────────────────────────

function birthMinuteKey(raw) {
  return typeof raw === "string" ? raw.trim().replace(" ", "T").slice(0, 16) : "";
}

function normalizeBirthProvince(raw) {
  return typeof raw === "string" ? raw.trim().slice(0, 80) : "";
}

function normalizeBirthLongitude(raw) {
  if (raw === null || raw === undefined || typeof raw === "boolean") return null;
  let numLon = Number.NaN;
  if (typeof raw === "number") {
    numLon = raw;
  } else if (typeof raw === "string") {
    const trimmed = raw.trim();
    if (trimmed) numLon = Number(trimmed);
  }
  if (!Number.isFinite(numLon) || numLon < -180 || numLon > 180) return null;
  return numLon === 0 ? 0 : numLon;
}

function activeBirthLocation() {
  const p = activePerson.value || {};
  const profBirth = birthMinuteKey(p.birth_datetime_local);
  const curBirth = birthMinuteKey(inputBirth.value);
  if (!profBirth || !curBirth || profBirth !== curBirth) {
    return { birthProvince: null, birthLongitude: null };
  }
  const birthProvince = normalizeBirthProvince(p.birth_province || p.birth_place || "") || null;
  const birthLongitude = normalizeBirthLongitude(p.birth_longitude);
  return { birthProvince, birthLongitude };
}

async function castAll() {
  if (!inputBirth.value) {
    errorMsg.value = "Cần nhập datetime sinh thần.";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  batTuData.value = null;
  tang7Open.value = false;
  haLacData.value = null;
  holisticData.value = null;
  luanGiaiData.value = null;
  luanGiaiLoading.value = false;
  luanGiaiError.value = "";
  copyTuTruStatus.value = "";
  const seq = (holisticSeq += 1);
  const lgSeq = (luanGiaiSeq += 1);
  abortLuanGiai();
  resetBaoMenhPdfState();
  const { birthProvince, birthLongitude } = activeBirthLocation();
  try {
    const [bt, hl, hol] = await Promise.all([
      castBatTu({
        birthDatetimeLocal: inputBirth.value,
        timezone: inputTimezone.value,
        gender: inputGender.value,
        birthProvince,
        birthLongitude,
      }),
      castHaLac({
        birthDatetimeLocal: inputBirth.value,
        timezone: inputTimezone.value,
        gender: inputGender.value,
      }),
      batTuHolistic({
        birthDatetimeLocal: inputBirth.value,
        timezone: inputTimezone.value,
        gender: inputGender.value,
        birthProvince,
        birthLongitude,
      }).catch(() => null),
    ]);
    batTuData.value = bt.bat_tu_state;
    haLacData.value = hl.ha_lac_state;
    if (seq === holisticSeq) holisticData.value = hol?.holistic || null;
    if (lgSeq === luanGiaiSeq && bt.bat_tu_state) {
      void loadLuanGiai({ silent: true });
    }

    // Auto-save to user_castings (silent — only if logged in)
    if (isAuthenticated.value && bt.bat_tu_state) {
      const dm = bt.bat_tu_state.tu_tru?.day_master;
      const cc = bt.bat_tu_state.cach_cuc?.cach_name;
      const verdict = `${dm?.stem || ""} ${dm?.element || ""}${cc ? " · " + cc : ""}`.trim();
      saveCasting({
        method: "bat_tu",
        subject_person_key: activePerson.value?.person_key || null,
        question: null,
        input_json: {
          birth_datetime_local: inputBirth.value,
          timezone: inputTimezone.value,
          gender: inputGender.value,
        },
        result_json: { bat_tu: bt, ha_lac: hl },
        verdict: verdict || null,
      });
    }
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    loading.value = false;
  }
}

function reset() {
  batTuData.value = null;
  tang7Open.value = false;
  haLacData.value = null;
  holisticData.value = null;
  holisticSeq += 1;
  luanGiaiSeq += 1;
  abortLuanGiai();
  luanGiaiData.value = null;
  luanGiaiLoading.value = false;
  luanGiaiError.value = "";
  resetBaoMenhPdfState();
  luuNienData.value = null;
  luuNienError.value = "";
  honNhanData.value = null;
  honNhanError.value = "";
  suNghiepData.value = null;
  suNghiepError.value = "";
  taiVanData.value = null;
  taiVanError.value = "";
  sucKhoeData.value = null;
  lucThanData.value = null;
  sucKhoeError.value = "";
  haLacLuanData.value = null;
  haLacLuanError.value = "";
  errorMsg.value = "";
  copyTuTruStatus.value = "";
}

async function loadLuanGiai({ silent = false } = {}) {
  if (!inputBirth.value) return;
  const seq = (luanGiaiSeq += 1);
  abortLuanGiai();
  const controller = typeof AbortController === "function" ? new AbortController() : null;
  luanGiaiController = controller;
  luanGiaiLoading.value = true;
  luanGiaiError.value = "";
  try {
    const nowYear = new Date().getFullYear();
    const referenceYear = Number.isInteger(nowYear) && nowYear >= 1 && nowYear <= 9999
      ? nowYear
      : undefined;
    const { birthProvince, birthLongitude } = activeBirthLocation();
    const r = await batTuLuanGiai({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
      referenceYear,
      birthProvince,
      birthLongitude,
      signal: controller?.signal,
    });
    if (seq !== luanGiaiSeq) return;
    luanGiaiData.value = r?.luan_giai || null;
  } catch (err) {
    if (seq !== luanGiaiSeq || err?.name === "AbortError" || controller?.signal?.aborted) return;
    if (!silent) luanGiaiError.value = err?.message || String(err);
  } finally {
    if (luanGiaiController === controller) luanGiaiController = null;
    if (seq === luanGiaiSeq) luanGiaiLoading.value = false;
  }
}

async function handleDownloadBaoMenhPdf() {
  const birth = String(inputBirth.value || "").trim();
  if (!birth || !batTuData.value || baoMenhPdfLoading.value) return;
  const seq = (baoMenhPdfSeq += 1);
  abortBaoMenhPdf();
  const controller = typeof AbortController === "function" ? new AbortController() : null;
  baoMenhPdfController = controller;
  baoMenhPdfLoading.value = true;
  baoMenhPdfError.value = "";
  const snapshotTimezone = inputTimezone.value;
  const snapshotGender = inputGender.value;
  const { birthProvince, birthLongitude } = activeBirthLocation();
  try {
    const blob = await downloadBatTuBaoMenhPdf({
      birthDatetimeLocal: birth,
      timezone: snapshotTimezone,
      gender: snapshotGender,
      birthProvince,
      birthLongitude,
      signal: controller?.signal,
    });
    if (seq !== baoMenhPdfSeq || controller?.signal?.aborted) return;
    if (typeof URL === "undefined" || typeof URL.createObjectURL !== "function") {
      throw new Error("Trình duyệt hiện tại chưa hỗ trợ tải tệp PDF.");
    }
    const objectUrl = URL.createObjectURL(blob);
    let link = null;
    let revokeScheduled = false;
    try {
      link = document.createElement("a");
      link.href = objectUrl;
      link.download = BAO_MENH_PDF_FILENAME;
      link.rel = "noopener";
      document.body.appendChild(link);
      link.click();
      if (typeof URL.revokeObjectURL === "function") {
        const timerId = setTimeout(() => {
          baoMenhPdfRevokeTimers.delete(timerId);
          URL.revokeObjectURL(objectUrl);
        }, 1000);
        baoMenhPdfRevokeTimers.set(timerId, objectUrl);
        revokeScheduled = true;
      }
    } finally {
      if (link?.parentNode) link.parentNode.removeChild(link);
      if (!revokeScheduled && typeof URL.revokeObjectURL === "function") {
        URL.revokeObjectURL(objectUrl);
      }
    }
  } catch (err) {
    if (seq !== baoMenhPdfSeq || err?.name === "AbortError" || controller?.signal?.aborted) return;
    baoMenhPdfError.value = err?.message || "Chưa tải được Báo Mệnh PDF lúc này. Xin thử lại sau ít phút.";
  } finally {
    if (baoMenhPdfController === controller) baoMenhPdfController = null;
    if (seq === baoMenhPdfSeq) baoMenhPdfLoading.value = false;
  }
}

async function loadLuuNien() {
  if (!inputBirth.value) return;
  luuNienLoading.value = true;
  luuNienError.value = "";
  try {
    const r = await batTuLuuNien({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    luuNienData.value = r.luu_nien;
  } catch (err) {
    luuNienError.value = err?.message || String(err);
  } finally {
    luuNienLoading.value = false;
  }
}

async function loadHonNhan() {
  if (!inputBirth.value) return;
  honNhanLoading.value = true;
  honNhanError.value = "";
  try {
    const r = await batTuHonNhan({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    honNhanData.value = r.hon_nhan;
  } catch (err) {
    honNhanError.value = err?.message || String(err);
  } finally {
    honNhanLoading.value = false;
  }
}

async function loadSuNghiep() {
  if (!inputBirth.value) return;
  suNghiepLoading.value = true;
  suNghiepError.value = "";
  try {
    const r = await batTuSuNghiep({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    suNghiepData.value = r.su_nghiep;
  } catch (err) {
    suNghiepError.value = err?.message || String(err);
  } finally {
    suNghiepLoading.value = false;
  }
}

async function loadTaiVan() {
  if (!inputBirth.value) return;
  taiVanLoading.value = true;
  taiVanError.value = "";
  try {
    const r = await batTuTaiVan({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    taiVanData.value = r.tai_van;
  } catch (err) {
    taiVanError.value = err?.message || String(err);
  } finally {
    taiVanLoading.value = false;
  }
}

async function loadSucKhoe() {
  if (!inputBirth.value) return;
  sucKhoeLoading.value = true;
  sucKhoeError.value = "";
  try {
    const r = await batTuSucKhoe({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    sucKhoeData.value = r.suc_khoe;
  } catch (err) {
    sucKhoeError.value = err?.message || String(err);
  } finally {
    sucKhoeLoading.value = false;
  }
}

async function loadLucThan() {
  if (!inputBirth.value) return;
  lucThanLoading.value = true;
  lucThanError.value = "";
  try {
    const r = await batTuLucThan({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    lucThanData.value = r.luc_than;
  } catch (err) {
    lucThanError.value = err?.message || String(err);
  } finally {
    lucThanLoading.value = false;
  }
}

async function loadHaLacLuan() {
  if (!inputBirth.value) return;
  haLacLuanLoading.value = true;
  haLacLuanError.value = "";
  try {
    const r = await haLacLuanGiai({
      birthDatetimeLocal: inputBirth.value,
      timezone: inputTimezone.value,
      gender: inputGender.value,
    });
    haLacLuanData.value = r.luan_giai;
  } catch (err) {
    haLacLuanError.value = err?.message || String(err);
  } finally {
    haLacLuanLoading.value = false;
  }
}


// ── Derived ──────────────────────────────────────────────────────────────────

const dayMasterStem = computed(() => batTuData.value?.tu_tru?.day_master?.stem);
const dayMasterElement = computed(() => batTuData.value?.tu_tru?.day_master?.element);

// Vượng suy theo phép tính điểm của sách (Thiệu Vĩ Hoa, tr. 331–355)
const vuongSuy = computed(() => batTuData.value?.ngu_hanh?.day_master_assessment);
const NHOM_THAP_THAN = [
  { khoa: 'ti_kiep', ten: 'Tỉ kiếp' }, { khoa: 'an', ten: 'Ấn' }, { khoa: 'thuc_thuong', ten: 'Thực thương' },
  { khoa: 'tai', ten: 'Tài' }, { khoa: 'quan_sat', ten: 'Quan sát' },
];
const TEN_TRU_VI = { year: 'trụ năm', month: 'trụ tháng', day: 'trụ ngày', hour: 'trụ giờ' };
const lamTron = (x) => Math.round(Number(x) * 10) / 10;
// "1990-03-06T03:19…" thành "06/03/1990".
const ngayViet = (iso) => {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(String(iso || ""));
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
};
const tenVan = (v) => `${v.ten_nhom || ''} ${v.element ? '(' + v.element + ')' : ''}`.trim();
const doNhomMax = computed(() => Math.max(...Object.values(vuongSuy.value?.do_theo_nhom || { x: 1 }), 1));
const nguHanhDo = computed(() => {
  const theoHanh = vuongSuy.value?.do_vuong?.theo_hanh;
  if (!theoHanh) return batTuData.value?.ngu_hanh?.counts || {};
  return Object.fromEntries(Object.entries(theoHanh).map(([hanh, v]) => [hanh, v.tong]));
});

const elementBarMax = computed(() => {
  if (!batTuData.value) return 1;
  return Math.max(...Object.values(nguHanhDo.value), 1);
});

const orderedPillars = computed(() => {
  if (!batTuData.value) return [];
  const ps = batTuData.value.tu_tru.pillars;
  return ["year", "month", "day", "hour"].map((pos) => ps[pos]);
});

function buildBatTuShareText(bt, hl, holistic = null) {
  const ps = bt?.tu_tru?.pillars;
  if (!ps) return "";
  const fmt = (p) => (p?.stem && p?.branch ? `${p.stem} ${p.branch}` : "");
  const parts = [
    fmt(ps.year) ? `Năm: ${fmt(ps.year)}` : "",
    fmt(ps.month) ? `Tháng: ${fmt(ps.month)}` : "",
    fmt(ps.day) ? `Ngày: ${fmt(ps.day)}` : "",
    fmt(ps.hour) ? `Giờ: ${fmt(ps.hour)}` : "",
  ].filter(Boolean);
  if (!parts.length) return "";
  const dm = bt?.tu_tru?.day_master;
  const lines = [
    "Tứ Trụ Bát Tự (không kèm ngày/giờ sinh cá nhân)",
    parts.join(" · "),
  ];
  if (dm?.stem) {
    const attr = [dm.element, dm.polarity].filter(Boolean).join(" ");
    lines.push(`Nhật Chủ: ${dm.stem}${attr ? ` (${attr})` : ""}`);
  }
  if (bt?.cach_cuc?.cach_name) {
    lines.push(`Cách cục (theo sách): ${bt.cach_cuc.cach_name}`);
    const ccDual = cachCucDualMetaphor(bt.cach_cuc.cach_name);
    if (ccDual) {
      lines.push(`Hình tượng Cách cục: ${ccDual.plainTitle} — ${ccDual.nature} / ${ccDual.modern}`);
    }
  }
  const tt = hl?.tien_thien_quai;
  const ht = hl?.hau_thien_quai;
  const hlParts = [
    tt?.name_vi ? `Tiên Thiên ${tt.name_vi}${tt.nguyen_duong_line ? ` (hào ${tt.nguyen_duong_line})` : ""}` : "",
    ht?.name_vi ? `Hậu Thiên ${ht.name_vi}${ht.nguyen_duong_line ? ` (hào ${ht.nguyen_duong_line})` : ""}` : "",
  ].filter(Boolean);
  if (hlParts.length) lines.push(`Hà Lạc: ${hlParts.join(" · ")}`);
  const htm = holistic?.hinh_tuong_mua;
  if (htm?.title_vi) lines.push(`Hình tượng theo mùa: ${htm.title_vi}`);
  if (htm?.tuong_doi_song_hien_dai) lines.push(`Đối chiếu đời sống 2027: ${htm.tuong_doi_song_hien_dai}`);
  if (holistic?.combo_checks?.summary_vi) {
    lines.push(`Tổ hợp 4 trụ: ${holistic.combo_checks.summary_vi}`);
  }
  const tkdxLabels = (holistic?.combo_checks?.thien_khac_dia_xung || []).map((x) => x?.label).filter(Boolean);
  if (tkdxLabels.length) lines.push(`Ngược cả can chi: ${tkdxLabels.join(", ")}`);
  const thvxLabels = (holistic?.combo_checks?.tham_hop_vong_xung || [])
    .filter((x) => x?.position && x?.branch)
    .map((x) => `${x.position} (${x.branch})`);
  if (thvxLabels.length) lines.push(`Hợp dịu xung: ${thvxLabels.join(", ")}`);
  const cn = holistic?.cau_noi_ba_mon;
  if (cn?.chu_dich?.full_name_vi) {
    const sym = cn.chu_dich.symbol ? `${cn.chu_dich.symbol} ` : "";
    lines.push(`Chu Dịch (quẻ tháng): ${sym}${cn.chu_dich.full_name_vi}`);
  }
  if (cn?.dong_y_nhip_song?.routine_vi) {
    lines.push(`Nhịp sinh hoạt theo mùa: ${cn.dong_y_nhip_song.routine_vi} (không thay thế y khoa)`);
  }
  const tk = holistic?.tiet_khi_plain;
  if (tk?.name_vi && tk?.tuong_doi_song_hien_dai) {
    lines.push(`Tiết khí sinh (${tk.name_vi}): ${tk.tuong_doi_song_hien_dai} (không thay thế y khoa)`);
  }
  const cg = holistic?.chi_gio_plain;
  if (cg?.branch && cg?.clock_range && cg?.nhip_dieu_tiet) {
    lines.push(`Nhịp giờ sinh (${cg.branch} · ${cg.clock_range}): ${cg.nhip_dieu_tiet} (không thay thế y khoa)`);
  }
  const na = holistic?.nap_am_plain;
  if (na?.canonical_name && na?.plain_label) {
    lines.push(`Nạp Âm năm (tham khảo): ${na.canonical_name} — ${na.plain_label}`);
  }
  const dmp = holistic?.day_master_plain;
  if (dmp?.canonical_name && dmp?.plain_label) {
    lines.push(`Nhật Chủ (đời thường): ${dmp.canonical_name} — ${dmp.plain_label}`);
  }
  const dung = holistic?.dung_than_plain?.dung;
  if (dung?.label_vi && dung?.role?.plain_label) {
    lines.push(`Hành cân bằng chính: ${dung.label_vi} (${dung.role.plain_label})`);
  }
  lines.push("Tra cứu tại kinhdich.online — đọc đồng dạng theo sách cổ, không đoán vận.");
  return lines.join("\n");
}

async function copyTuTru() {
  const text = buildBatTuShareText(batTuData.value, haLacData.value, holisticData.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyTuTruStatus.value = "Đã sao chép Tứ Trụ (không kèm ngày giờ sinh).";
  } catch {
    copyTuTruStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

const orderedDecades = computed(() => haLacData.value?.decade_trajectory || []);
const MODERN_SOURCE_RE = /xuân\s*cang|nguyễn\s*hiến\s*lê|bát\s*tự\s*hà\s*lạc|tám\s*chữ\s*hà\s*lạc|thiệu\s*vĩ\s*hoa|dự\s*đoán\s*(?:theo\s+)?tứ\s*trụ/i;
function safeLoiHaoSource(src) {
  const s = String(src || "").normalize("NFC").trim();
  if (!s) return "";
  return MODERN_SOURCE_RE.test(s) ? "Chu Dịch (nguyên bản chữ Hán cổ, phạm vi công cộng)" : s;
}
const holisticData = ref(null);
let holisticSeq = 0;
const plainSummary = computed(() => buildPlainBatTuSummary(batTuData.value));
const seasonalPair = computed(() => holisticData.value?.hinh_tuong_mua || null);
const threeBridge = computed(() => holisticData.value?.cau_noi_ba_mon || null);
const cachCucDual = computed(() => cachCucDualMetaphor(batTuData.value?.cach_cuc?.cach_name));
const specialPatternPlain = computed(() => holisticData.value?.special_pattern_plain || null);
const truongSinhPlainMap = computed(() => holisticData.value?.truong_sinh_plain || {});
const thanSatPlainMap = computed(() => holisticData.value?.than_sat_plain || {});
const napAmPlain = computed(() => holisticData.value?.nap_am_plain || null);
const tietKhiPlain = computed(() => holisticData.value?.tiet_khi_plain || null);
const chiGioPlain = computed(() => holisticData.value?.chi_gio_plain || null);
const dayMasterPlain = computed(() => holisticData.value?.day_master_plain || null);
const dayElementPlain = computed(() => holisticData.value?.day_element_plain || null);
const pillarsThapThanPlain = computed(() => holisticData.value?.pillars_thap_than_plain || {});
const dungThanPlainItems = computed(() => {
  const map = holisticData.value?.dung_than_plain;
  if (!map || typeof map !== "object") return [];
  return ["dung", "hy", "ky"]
    .map((code) => ({ code, item: map[code] }))
    .filter(({ item }) => item?.label_vi && item?.role?.plain_label && item?.role?.tuong_thien_nhien && item?.role?.tuong_doi_song_hien_dai);
});
const dungThanMethodPlainItems = computed(() => {
  const map = holisticData.value?.dung_than_method_plain;
  if (!map || typeof map !== "object") return [];
  return [
    { key: "primary", prefix: "Phép cân bằng chính", item: map.primary },
    { key: "climate", prefix: "Điều hòa theo mùa", item: map.climate },
    { key: "bridge", prefix: "Cầu nối khi có xung", item: map.bridge },
  ].filter(
    ({ item }) =>
      item?.plain_label &&
      item?.tuong_thien_nhien &&
      item?.tuong_doi_song_hien_dai,
  );
});
const dinhLyVanHanhItems = computed(() => {
  const list = holisticData.value?.dinh_ly_van_hanh;
  if (!Array.isArray(list)) return [];
  return list.filter((dl) => dl && typeof dl === "object" && dl.ten && dl.ly_do_khop);
});
function cleanParenLabel(raw) {
  let out = String(raw || "").trim();
  if (!out) return "";
  while (/\([^()]*\)/.test(out)) {
    out = out.replace(/\s*\(\s*([^()]*?)\s*\)\s*/g, (_, inner) => {
      const cleaned = inner.trim();
      return cleaned ? ` · ${cleaned} ` : " ";
    });
  }
  return out
    .replace(/^(?:\s*·\s*)+|(?:\s*·\s*)+$/g, "")
    .replace(/(?:\s*·\s*){2,}/g, " · ")
    .replace(/\s{2,}/g, " ")
    .trim();
}
const comboChips = computed(() => {
  const cc = holisticData.value?.combo_checks;
  if (!cc) return [];
  const chips = [];
  const seen = new Set();
  const pushChip = (text) => {
    const clean = String(text || "").replace(/\s{2,}/g, " ").trim();
    if (!clean || seen.has(clean)) return;
    seen.add(clean);
    chips.push(clean);
  };
  for (const h of cc.luc_hop || []) {
    if (h?.label && h?.element_vi) {
      pushChip(`Chi hòa giải: ${cleanParenLabel(h.label)} (${cleanParenLabel(h.element_vi)})`);
    }
  }
  for (const n of cc.ngu_hop_can || []) {
    if (n?.label && n?.element_vi) {
      pushChip(`Can kết nối: ${cleanParenLabel(n.label)} (${cleanParenLabel(n.element_vi)})`);
    }
  }
  for (const t of cc.tu_hinh || []) {
    if (t?.branch && t?.count) pushChip(`Tự lặp chi: ${cleanParenLabel(t.branch)} (×${t.count})`);
  }
  for (const th of cc.tam_hinh || []) {
    if (th?.label) pushChip(`Kéo căng bộ: ${cleanParenLabel(th.label)}`);
  }
  for (const lh of cc.luc_hai || []) {
    if (lh?.label) pushChip(`Vênh nhịp nhẹ: ${cleanParenLabel(lh.label)}`);
  }
  for (const lp of cc.luc_pha || []) {
    if (lp?.label) pushChip(`Đứt nhịp nhỏ: ${cleanParenLabel(lp.label)}`);
  }
  for (const cx of cc.thien_can_xung || []) {
    if (cx?.label) pushChip(`Can ngược hướng: ${cleanParenLabel(cx.label)}`);
  }
  for (const tk of cc.thien_khac_dia_xung || []) {
    if (tk?.label) pushChip(`Ngược cả can chi: ${cleanParenLabel(tk.label)}`);
  }
  for (const thvx of cc.tham_hop_vong_xung || []) {
    if (thvx?.position && thvx?.branch) {
      pushChip(`Hợp dịu xung: ${cleanParenLabel(thvx.position)} (${cleanParenLabel(thvx.branch)})`);
    }
  }
  return chips;
});
const truongSinhCalmItems = computed(() => {
  const pillars = batTuData.value?.truong_sinh?.pillars || {};
  const map = truongSinhPlainMap.value;
  const seen = new Set();
  const out = [];
  for (const [pos, p] of Object.entries(pillars)) {
    const phase = p?.phase;
    if (!["Bệnh", "Tử", "Mộ", "Tuyệt"].includes(phase) || seen.has(phase)) continue;
    const info = map[pos];
    if (!info) continue;
    seen.add(phase);
    out.push(info);
  }
  return out;
});

function cachCucPolarityClass(polarity) {
  if (!polarity) return "neutral";
  if (polarity.includes("lành") || polarity.includes("phú") || polarity.includes("quý")) return "favorable";
  if (polarity.includes("dữ") || polarity.includes("hung") || polarity.includes("phá")) return "challenging";
  return "mixed";
}

// ── Wiki popup helper — click any Thập Thần / Cách Cục / phase tag to look up
//    the canonical concept entry seeded from Thiệu Vĩ Hoa.
function openConcept(name) {
  if (!name) return;
  // Normalize: trim chinese-tail like "Chính Quan cách (正官格)" → "Chính Quan cách"
  const cleaned = String(name).replace(/\s*\([^)]+\)\s*$/, "").trim();
  openConceptPopup(cleaned);
}

// Format Mệnh Hợp Cách tiêu chuẩn key → label tiếng Việt

// Bộ dựng Markdown an toàn bằng VNode (`h`), không chèn chuỗi HTML thô.
function renderInlineNodes(text) {
  const src = String(text || "");
  const out = [];
  const tokenRe = /(\*\*([^*]+)\*\*|_([^_\n]+)_)/g;
  let last = 0;
  let m;
  while ((m = tokenRe.exec(src)) !== null) {
    if (m.index > last) out.push(src.slice(last, m.index));
    if (m[2] !== undefined) out.push(h("b", m[2]));
    else if (m[3] !== undefined) out.push(h("em", m[3]));
    last = m.index + m[0].length;
  }
  if (last < src.length) out.push(src.slice(last));
  return out;
}

function renderLineNodes(blockText) {
  const lines = String(blockText || "").split("\n");
  const out = [];
  lines.forEach((line, idx) => {
    if (idx > 0) out.push(h("br"));
    out.push(...renderInlineNodes(line));
  });
  return out;
}

const SafeMd = {
  name: "SafeMd",
  props: {
    source: { type: String, default: "" },
    tag: { type: String, default: "div" },
  },
  setup(p) {
    return () => {
      const raw = String(p.source || "").replace(/\r\n?/g, "\n").trim();
      if (!raw) return h(p.tag);
      const chunks = raw.split(/\n{2,}/).map((c) => c.trim()).filter(Boolean);
      const children = [];
      for (const chunk of chunks) {
        const lines = chunk.split("\n");
        let i = 0;
        while (i < lines.length) {
          const line = lines[i].trim();
          if (!line) {
            i += 1;
            continue;
          }
          if (line.startsWith("### ")) {
            children.push(h("h6", { class: "md-h6" }, renderInlineNodes(line.slice(4))));
            i += 1;
            continue;
          }
          if (line.startsWith("## ")) {
            children.push(h("h5", { class: "md-h5" }, renderInlineNodes(line.slice(3))));
            i += 1;
            continue;
          }
          if (line.startsWith("- ")) {
            const items = [];
            while (i < lines.length && lines[i].trim().startsWith("- ")) {
              items.push(h("li", renderInlineNodes(lines[i].trim().slice(2))));
              i += 1;
            }
            children.push(h("ul", { class: "md-ul" }, items));
            continue;
          }
          const para = [];
          while (i < lines.length) {
            const cur = lines[i].trim();
            if (!cur || cur.startsWith("### ") || cur.startsWith("## ") || cur.startsWith("- ")) break;
            para.push(lines[i]);
            i += 1;
          }
          if (para.length) children.push(h("p", renderLineNodes(para.join("\n"))));
        }
      }
      return h(p.tag, children);
    };
  },
};

function sanitizeReaderQuote(raw) {
  return String(raw || "")
    .replace(/PUBLIC[-_\s]+DOMAIN/gi, "cổ thư phạm vi công cộng")
    .replace(MODERN_SOURCE_RE, "hệ quy chiếu cổ truyền")
    .replace(/Thiệu\s+Vĩ\s+Hoa|Nguyễn\s+Văn\s+Mậu|NXB\s+Văn\s+h[óaà]|Trần\s+Viên|Học\s+Năng/gi, "tư liệu cổ truyền")
    .replace(/\bSP_[A-Z0-9_]+\b/g, "tập mẫu đối chứng")
    .replace(/urn:yi:[a-z0-9:_/.-]+/gi, "cổ thư phạm vi công cộng")
    .replace(/`?rule-[a-z0-9-]+`?/gi, "")
    .replace(/\b[a-z0-9]+(?:_[a-z0-9]+)+\b/g, "")
    .replace(/\s{2,}/g, " ")
    .replace(/\s+([,.;:!?])/g, "$1")
    .trim();
}

function filterGenderOk(text) {
  return matchesGenderLens(String(text || ""), lensGender.value);
}

const filteredDongDangSach = computed(() => {
  const list = batTuData.value?.dong_dang_sach;
  if (!Array.isArray(list)) return [];
  return list
    .map((d) => {
      if (!d || !filterGenderOk(d.y)) return null;
      const cacCau = (d.cac_cau || []).filter((c) => filterGenderOk(c?.cau));
      const noiKhac = (d.noi_khac || []).filter((c) => filterGenderOk(c?.cau));
      if (!cacCau.length && !noiKhac.length) return null;
      return { ...d, cac_cau: cacCau, noi_khac: noiKhac };
    })
    .filter(Boolean);
});

const filteredDiBietSach = computed(() => {
  const list = batTuData.value?.di_biet_sach;
  if (!Array.isArray(list)) return [];
  return list.filter((d) => {
    if (!d) return false;
    const text = [
      d.tieu_de,
      d.loi_tac_gia?.cau,
      d.sach_chuan?.cau,
      d.sach_chuan?.ket_qua,
      d.sach_khac?.cau,
      d.sach_khac?.ket_qua,
      d.ghi_chu,
    ].filter(Boolean).join(" ");
    return filterGenderOk(text);
  });
});

function filterLoiSachGoi(goi) {
  if (!goi || typeof goi !== "object") return goi;
  if (!lensGender.value) return goi;
  const keep = (item) => filterGenderOk(`${item?.cau || ""} ${item?.vi_sao || ""} ${item?.narrative || ""}`);
  return {
    ...goi,
    loi_sach: Array.isArray(goi.loi_sach) ? goi.loi_sach.filter(keep) : goi.loi_sach,
    loi_sach_rong: Array.isArray(goi.loi_sach_rong) ? goi.loi_sach_rong.filter(keep) : goi.loi_sach_rong,
  };
}

const filteredHonNhanLoiSach = computed(() => {
  const hn = honNhanData.value;
  if (!hn) return null;
  return filterLoiSachGoi({
    loi_sach: hn.loi_sach,
    loi_sach_rong: hn.loi_sach_rong,
    tom_dem: hn.overall,
  });
});

const filteredHonNhanSpecialStars = computed(() => {
  const raw = honNhanData.value?.special_stars;
  if (!raw || typeof raw !== "object") return {};
  return Object.fromEntries(
    Object.entries(raw).filter(([name, info]) =>
      filterGenderOk(`${name} ${info?.description || ""}`),
    ),
  );
});

const filteredNamHan = computed(() => {
  const list = luuNienData.value?.nam_han;
  if (!Array.isArray(list)) return [];
  return list.filter((h) => filterGenderOk(`${h?.cau || ""} ${h?.vi_sao || ""}`));
});

const CONCERN_LABEL_BY_ID = Object.freeze(
  Object.fromEntries(CONCERN_CHIPS.map((c) => [c.id, c.label])),
);

function findClassicalQuote(bookPattern) {
  const candidates = [];
  for (const d of filteredDongDangSach.value) {
    for (const c of [...(d.cac_cau || []), ...(d.noi_khac || [])]) {
      if (bookPattern.test(String(c?.sach || "")) && c?.cau) {
        candidates.push(c.cau);
      }
    }
  }
  for (const d of filteredDiBietSach.value) {
    for (const k of ["sach_chuan", "sach_khac"]) {
      if (bookPattern.test(String(d[k]?.sach || "")) && d[k]?.cau) {
        candidates.push(d[k].cau);
      }
    }
  }
  const clean = candidates
    .map((q) => sanitizeReaderQuote(q))
    .find((q) => q && filterGenderOk(q));
  return clean || "";
}

const caiToiDrawerTitle = computed(() => {
  const dm = batTuData.value?.tu_tru?.day_master;
  const cc = batTuData.value?.cach_cuc?.cach_name
    ? String(batTuData.value.cach_cuc.cach_name).replace(/\s*\([^)]*\)\s*$/, "")
    : "";
  const concernLabel = CONCERN_LABEL_BY_ID[effectiveConcern.value] || "";
  if (concernLabel) return `Cái Tôi (${dm?.stem || "Nhật Chủ"}) · ưu tiên ${concernLabel}`;
  if (dm?.stem) return `Cái Tôi: ${dm.stem} (${dm.element || ""})${cc ? ` · ${cc}` : ""}`.trim();
  return "Truy xuất 3 lớp cho lá số Bát Tự";
});

const caiToiDrawerSummary = computed(() => {
  if (!batTuData.value) return "";
  const parts = [];
  if (plainSummary.value?.headline) parts.push(plainSummary.value.headline);
  if (plainSummary.value?.balanceLine) parts.push(plainSummary.value.balanceLine);
  return sanitizeReaderQuote(parts.filter(filterGenderOk).join(" "));
});

const caiToiDrawerHint = computed(() => {
  const dt = batTuData.value?.dung_than;
  const concernLabel = CONCERN_LABEL_BY_ID[effectiveConcern.value] || "";
  const dungText = dt?.dung_than_element ? `Hành giữ nhịp cân bằng chính là ${dt.dung_than_element}` : "";
  const hyText = dt?.hy_than_element ? `hỗ trợ bởi ${dt.hy_than_element}` : "";
  const base = [dungText, hyText].filter(Boolean).join(", ");
  const focus = concernLabel ? `Khi ưu tiên mục ${concernLabel}, giữ nhịp vừa sức trước khi mở rộng.` : "Đọc đồng dạng để tự cân bằng sinh hoạt, không đoán vận.";
  return sanitizeReaderQuote([base ? `${base}.` : "", focus].filter((s) => s && filterGenderOk(s)).join(" "));
});

const caiToiDrawerPrinciple = computed(() => {
  const vs = vuongSuy.value;
  if (!vs?.strength_label) return "Đối chiếu thế cân bằng giữa bốn trụ, mùa sinh và hành hỗ trợ theo hệ quy chiếu cổ truyền.";
  return sanitizeReaderQuote(
    filterGenderOk(vs.loi_ket) ? vs.loi_ket : `Nhật chủ hiện ở mức ${vs.strength_label}.`,
  );
});

const caiToiDrawerDetails = computed(() => {
  const out = [];
  const dm = batTuData.value?.tu_tru?.day_master;
  if (dm?.stem) {
    out.push(sanitizeReaderQuote(`Nhật Chủ: ${dm.stem} (${dm.element || ""} ${dm.polarity || ""}).`.replace(/\s+\)/g, ")")));
  }
  const dt = batTuData.value?.dung_than;
  if (dt?.dung_than_reason && filterGenderOk(dt.dung_than_reason)) {
    out.push(sanitizeReaderQuote(dt.dung_than_reason));
  }
  if (seasonalPair.value?.tuong_doi_song_hien_dai && filterGenderOk(seasonalPair.value.tuong_doi_song_hien_dai)) {
    out.push(sanitizeReaderQuote(`Hình tượng theo mùa: ${seasonalPair.value.tuong_doi_song_hien_dai}.`));
  }
  if (luanGiaiData.value?.overview && filterGenderOk(luanGiaiData.value.overview)) {
    out.push(sanitizeReaderQuote(luanGiaiData.value.overview.replace(/[#*_]/g, "").slice(0, 220)));
  }
  return out.filter(Boolean);
});

const caiToiSources = computed(() => {
  if (!batTuData.value) return [];
  const dm = batTuData.value.tu_tru?.day_master;
  const dt = batTuData.value.dung_than;
  const cc = batTuData.value.cach_cuc;
  const list = [];

  const tttQuote =
    findClassicalQuote(/Trích Thiên Tủy/i) ||
    sanitizeReaderQuote(dt?.dung_than_reason || vuongSuy.value?.loi_ket || "");
  if (tttQuote && filterGenderOk(tttQuote)) {
    list.push({
      kind: "book",
      id: "bat-tu-trich-thien-tuy-nguyen-ban-pd",
      title: "Trích Thiên Tủy — Bản Nguyên Văn & Cổ Chú Kinh Điển",
      era: "Minh–Thanh",
      license: "Phạm vi công cộng",
      quote: tttQuote,
    });
  }

  const uhtbQuote = sanitizeReaderQuote(
    cc?.essence ||
      (dm?.stem ? `Cơ sở xét khí chất theo Nhật Chủ ${dm.stem} (${dm.element || ""}) và lệnh tháng.` : ""),
  );
  if (uhtbQuote && filterGenderOk(uhtbQuote)) {
    list.push({
      kind: "book",
      id: "bat-tu-uyen-hai-tu-binh-tuyen-tap-pd",
      title: "Uyên Hải Tử Bình — Tuyển Tập Cốt Lõi Mệnh Lý",
      era: "Tống–Minh",
      license: "Phạm vi công cộng",
      quote: uhtbQuote,
    });
  }

  const tmthQuote = sanitizeReaderQuote(
    batTuData.value.than_sat_loi_dan ||
      (batTuData.value.lay_cung?.menh_nam?.ten
        ? `Nạp âm năm ${batTuData.value.lay_cung.menh_nam.ten} đặt cạnh cân bằng dụng thần ${dt?.dung_than_element || ""}.`
        : dt?.dung_than_role_vi || ""),
  );
  if (tmthQuote && filterGenderOk(tmthQuote)) {
    list.push({
      kind: "book",
      id: "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd",
      title: "Tam Mệnh Thông Hội — Quyển 1 & 2",
      era: "Minh",
      license: "Phạm vi công cộng",
      quote: tmthQuote,
    });
  }

  const ctbgQuote = sanitizeReaderQuote(
    dt?.dieu_hau?.loi_o_la ||
      dt?.dieu_hau?.loi_sach ||
      seasonalPair.value?.title_vi ||
      dt?.dung_than_reason ||
      "",
  );
  if (ctbgQuote && filterGenderOk(ctbgQuote)) {
    list.push({
      kind: "book",
      id: "bat-tu-cung-thong-bao-giam-lan-giang-vong-pd",
      title: "Cùng Thông Bảo Giám (Lan Giang Võng)",
      era: "Minh–Thanh",
      license: "Phạm vi công cộng",
      quote: ctbgQuote,
    });
  }
  return list;
});

const priorityTopicOrder = computed(() => {
  const base = Array.isArray(concernOrder.value) && concernOrder.value.length
    ? concernOrder.value
    : ["su_nghiep", "tien_bac", "tinh_cam", "suc_khoe", "quyet_dinh"];
  const picked = effectiveConcern.value;
  if (picked && base.includes(picked)) {
    return [picked, ...base.filter((id) => id !== picked)];
  }
  return [...base];
});

const priorityCards = computed(() => {
  const bt = batTuData.value;
  if (!bt) return [];
  const dm = bt.tu_tru?.day_master;
  const dt = bt.dung_than;
  const map = {
    su_nghiep: {
      id: "su_nghiep",
      title: "Sự nghiệp & Vai trò",
      summary: sanitizeReaderQuote(
        bt.cach_cuc?.cach_name
          ? `Nhịp làm việc theo ${String(bt.cach_cuc.cach_name).replace(/\s*\([^)]*\)\s*$/, "")}; hành giữ cân bằng ${dt?.dung_than_element || "—"}.`
          : `Nhật Chủ ${dm?.stem || ""} (${dm?.element || ""}) ưu tiên hướng phù hợp hành ${dt?.dung_than_element || "—"}.`,
      ),
      actionLabel: suNghiepData.value ? "Đã tải Sự nghiệp" : "Xem mục Sự nghiệp",
      onAction: () => { if (!suNghiepData.value) loadSuNghiep(); },
    },
    tien_bac: {
      id: "tien_bac",
      title: "Tiền bạc & Nguồn lực",
      summary: sanitizeReaderQuote(
        `Giữ cân bằng giữa hành hỗ trợ (${dt?.hy_than_element || "—"}) và hành dễ quá tải (${dt?.ky_than_element || "—"}) khi phân bổ nguồn lực.`,
      ),
      actionLabel: taiVanData.value ? "Đã tải Tài vận" : "Xem mục Tài vận",
      onAction: () => { if (!taiVanData.value) loadTaiVan(); },
    },
    tinh_cam: {
      id: "tinh_cam",
      title: "Tình cảm & Gia đạo",
      summary: sanitizeReaderQuote(
        bt.tu_tru?.pillars?.day?.branch
          ? `Chi ngày ${bt.tu_tru.pillars.day.branch} làm nền cung phối hợp; đối chiếu nhịp giao tiếp thực tế trước khi kết luận.`
          : "Đối chiếu sự đồng điệu và ranh giới giao tiếp trong các mối quan hệ gần.",
      ),
      actionLabel: honNhanData.value ? "Đã tải Hôn nhân" : "Xem mục Hôn nhân",
      onAction: () => { if (!honNhanData.value) loadHonNhan(); },
    },
    suc_khoe: {
      id: "suc_khoe",
      title: "Sức khỏe & Nhịp sinh hoạt",
      summary: sanitizeReaderQuote(
        threeBridge.value?.dong_y_nhip_song?.routine_vi
          ? `${threeBridge.value.dong_y_nhip_song.routine_vi} (không thay thế y khoa)`
          : `Cân bằng nhiệt ẩm và giấc ngủ theo hành ${dt?.dung_than_element || "—"} (không thay thế y khoa).`,
      ),
      actionLabel: sucKhoeData.value ? "Đã tải Sức khỏe" : "Xem mục Sức khỏe",
      onAction: () => { if (!sucKhoeData.value) loadSucKhoe(); },
    },
    quyet_dinh: {
      id: "quyet_dinh",
      title: "Quyết định & Thời điểm 2027",
      summary: sanitizeReaderQuote(
        haLacData.value?.tien_thien_quai?.name_vi
          ? `Quẻ nền ${haLacData.value.tien_thien_quai.name_vi} chuyển sang ${haLacData.value.hau_thien_quai?.name_vi || "—"} — rà kỹ nhịp năm Đinh Mùi 2027.`
          : "Đặt năm Đinh Mùi 2027 cạnh thế lá số để chọn thời điểm hành động vững.",
      ),
      actionLabel: luuNienData.value ? "Đã tải Lưu niên" : "Xem Lưu niên 2027",
      onAction: () => { if (!luuNienData.value) loadLuuNien(); },
    },
  };
  return priorityTopicOrder.value
    .map((id, idx) => (map[id] ? { ...map[id], isTop: idx === 0 } : null))
    .filter((card) => card && filterGenderOk(card.summary));
});

function formatSolarDateTime(iso) {
  if (!iso) return "";
  // "2026-05-19T22:00" → "19/05/2026 22:00"
  const [d, t] = iso.split("T");
  if (!d) return iso;
  const [y, m, day] = d.split("-");
  const time = (t || "").slice(0, 5);
  return time ? `${day}/${m}/${y} ${time}` : `${day}/${m}/${y}`;
}

const lapXuanTruocTetNote = computed(() => {
  const data = batTuData.value;
  const lunar = data?.tu_tru?.lunar;
  const term = (data?.tu_tru?.solar_term?.name_vi || "").trim().toLowerCase();
  const solarYear = Number(String(data?.birth_datetime_local || "").slice(0, 4));
  const yearGz = data?.tu_tru?.ganzhi_raw?.year || "";
  if (!lunar || !yearGz || !Number.isFinite(solarYear)) return null;
  if (lunar.month === 12 && solarYear > Number(lunar.year) && (term === "lập xuân" || term === "vũ thủy")) {
    return {
      lunarDay: lunar.day,
      lunarMonth: lunar.month,
      lunarYear: lunar.year,
      solarYear,
      yearGz,
      termName: data.tu_tru.solar_term.name_vi,
    };
  }
  return null;
});

const doiGio1943Note = computed(() => {
  const data = batTuData.value;
  const solarYear = Number(String(data?.birth_datetime_local || "").slice(0, 4));
  if (!Number.isFinite(solarYear) || solarYear < 1943 || solarYear > 1975) return null;
  return { solarYear };
});
</script>

<template>
  <section
    class="panel bt-panel"
    :style="panelScaleStyle"
    :data-font-scale="effectiveFontScale ? String(effectiveFontScale) : undefined"
  >
    <div class="panel-title">
      <span>Bát Tự &amp; Hà Lạc Lý Số</span>
      <small>Hệ quy chiếu Tứ Trụ &amp; Hà Lạc cổ truyền</small>
    </div>

    <p class="bt-note">
      <b>Tứ Trụ</b> (Bát Tự) là bốn trụ năm, tháng, ngày, giờ; mỗi trụ một can một chi.
      <b>Hà Lạc</b> đổi tám chữ ấy thành <b>hai quẻ Kinh Dịch</b> (Tiên thiên, Hậu thiên)
      và <b>mười hai đại vận</b>, lập theo phép Hà Lạc cổ truyền.
    </p>

    <!-- Paradigm guard — Iron Rule #4 + #6: đọc đồng dạng, KHÔNG predict-tool -->
    <p class="bt-paradigm-note">
      🪷 <b>Cách đọc trang này</b>:
      Tứ Trụ ở đây không dùng để đoán giàu nghèo, được mất. Máy tính bốn trụ, vượng suy, dụng thần và
      đại vận theo hệ quy chiếu Tứ Trụ cổ truyền, kèm dẫn chiếu tư liệu. Biết lá số
      thừa gì, thiếu gì là để liệu cách sống cho cân. <small>Bấm vào các thẻ bên dưới để xem giải nghĩa.</small>
    </p>

    <div class="bt-hour-uncertain">
      <button class="bt-find-hour" type="button" @click="showHourQuiz = true">
        Không chắc giờ sinh? Tìm lại theo phép của sách
      </button>
      <button class="bt-find-hour bt-no-hour-btn" type="button" data-test="btn-khong-ro-gio" @click="openNoHourModal">
        Không rõ giờ sinh? Xem 12 canh giờ
      </button>
    </div>

    <ActivePersonBar />

    <div class="bt-form">
      <div class="bt-actions">
        <button class="apply-btn" @click="castAll" :disabled="loading">
          {{ loading ? "Đang luận..." : "Luận Bát Tự + Hà Lạc" }}
        </button>
        <button v-if="batTuData" class="secondary-btn" @click="copyTuTru" type="button" data-test="btn-copy-tu-tru">
          Sao chép Tứ Trụ
        </button>
        <button v-if="batTuData" class="secondary-btn" @click="reset" type="button">
          ✕ Luận lại
        </button>
        <span v-if="copyTuTruStatus" class="bt-copy-status" role="status" aria-live="polite" data-test="copy-tu-tru-status">
          {{ copyTuTruStatus }}
        </span>
      </div>
    </div>

    <p v-if="errorMsg" class="status-message error" role="alert">{{ errorMsg }}</p>

    <!-- ── Bát Tự results ──────────────────────────────────────────── -->
    <template v-if="batTuData">
      <!-- Sinh thần dương + âm + tiết khí -->
      <div class="birth-summary" v-if="batTuData.tu_tru?.lunar">
        <div class="bs-row">
          <span class="bs-label">☀ Dương lịch</span>
          <span class="bs-val">{{ formatSolarDateTime(batTuData.birth_datetime_local) }}</span>
          <span class="bs-weekday">· {{ batTuData.tu_tru.lunar.weekday_vi }}</span>
        </div>
        <div class="bs-row">
          <span class="bs-label">🌙 Âm lịch</span>
          <span class="bs-val">
            ngày {{ batTuData.tu_tru.lunar.day }} tháng {{ batTuData.tu_tru.lunar.month }}{{
              batTuData.tu_tru.lunar.is_leap_month ? ' (nhuận)' : ''
            }} năm {{ batTuData.tu_tru.lunar.year }}
          </span>
          <span class="bs-ganzhi">· {{ batTuData.tu_tru.ganzhi_raw.year }} niên</span>
        </div>
        <div class="bs-row" v-if="batTuData.tu_tru.solar_term">
          <span class="bs-label">🌾 Tiết khí</span>
          <span class="bs-val">{{ batTuData.tu_tru.solar_term.name_vi }}</span>
        </div>
      </div>
      <Adr0002PolyphonicCard v-if="readerBatTuPolyphonic" :context="readerBatTuPolyphonic" compact />
      <div
        v-if="batTuData.da_ty_dual_convention"
        class="dt-doc-hai bt-da-ty-note"
        data-test="da-ty-dual-convention"
      >
        <p class="ts-hai-cach">
          <strong>Lưu ý giờ Dạ Tý (23:00–23:59).</strong> {{ batTuData.da_ty_dual_convention.note_vi }}
        </p>
        <p class="dt-doc-hai-trio">
          Sang ngày mới: <b>{{ batTuData.da_ty_dual_convention.early_zi.day_pillar }}</b>
          (Dụng thần <b>{{ batTuData.da_ty_dual_convention.early_zi.dung_than_element }}</b>) ·
          Giữ ngày cũ: <b>{{ batTuData.da_ty_dual_convention.late_zi.day_pillar }}</b>
          (Dụng thần <b>{{ batTuData.da_ty_dual_convention.late_zi.dung_than_element }}</b>)
        </p>
      </div>
      <div
        v-if="lapXuanTruocTetNote"
        class="dt-doc-hai bt-da-ty-note bt-lap-xuan-note"
        data-test="lap-xuan-truoc-tet-note"
      >
        <p class="ts-hai-cach">
          <strong>Lưu ý giao thời Lập Xuân – Tết Nguyên Đán.</strong>
          Ngày sinh đang ở {{ lapXuanTruocTetNote.lunarDay }}/{{ lapXuanTruocTetNote.lunarMonth }} âm lịch năm
          {{ lapXuanTruocTetNote.lunarYear }} (chưa tới Mùng 1 Tết), nhưng đã qua tiết
          <b>{{ lapXuanTruocTetNote.termName }}</b> nên trụ năm Bát Tự đã chuyển sang
          <b>{{ lapXuanTruocTetNote.yearGz }}</b> ({{ lapXuanTruocTetNote.solarYear }}).
          Khi đối chiếu với lá số theo năm âm lịch, tên năm can chi sẽ lệch nhau 1 năm.
        </p>
      </div>
      <div
        v-if="doiGio1943Note"
        class="dt-doc-hai bt-da-ty-note bt-doi-gio-note"
        data-test="battu-doi-gio-note"
      >
        <p class="ts-hai-cach">
          <strong>Lưu ý đổi giờ lịch sử ({{ doiGio1943Note.solarYear }}).</strong>
          Trong giai đoạn 1943–1975, đồng hồ Việt Nam có nhiều đợt chạy sớm +1 đến +2 giờ (miền Nam
          79,90% số ngày, miền Bắc 30,82%; 49,07% ngày hai miền khác giờ và 5,28% ngày sổ múi giờ
          quốc tế lệch bảng sách cổ). Hãy chọn đúng tỉnh sinh (Bắc hay Nam vĩ tuyến 17) để hệ thống
          đối chiếu giờ lịch sử.
        </p>
      </div>
      <p class="bt-solar-note" data-test="battu-solar-note">
        Giờ Mặt Trời thật tại Việt Nam lệch −23 đến +34 phút so với UTC+7 tuỳ kinh độ và mùa (dịp
        Lập Xuân 2000–2050: Điện Biên lật Chi giờ 10/51 năm = 19,61%, Đà Nẵng 0/51 năm = 0,00%) —
        nên chọn đúng nơi sinh nếu giờ sinh sát ranh canh giờ lẻ.
      </p>

      <!-- ── Cái Tôi & nước đi 2027 (ADR-0059 / ADR-0060) ─────────── -->
      <section class="bt-cai-toi" data-test="battu-cai-toi-2027" aria-label="Cái Tôi và nước đi 2027">
        <header class="bt-cai-toi-head">
          <div>
            <span class="bt-cai-toi-eyebrow">{{ lifeLens.label }}<template v-if="lifeLens.ageRange !== 'chung'"> · {{ lifeLens.ageRange }} tuổi</template></span>
            <h3 class="bt-cai-toi-title">Cái Tôi &amp; nước đi 2027</h3>
          </div>
          <p v-if="effectiveFontScale" class="bt-font-scale-note" data-test="battu-font-scale-note">
            Tự gợi ý cỡ chữ +15% cho nhóm 56+ (giữ nguyên nếu bạn tự chỉnh)
          </p>
        </header>

        <p
          v-if="hasSavedFocus"
          class="bt-saved-focus-badge"
          role="status"
          data-test="battu-saved-focus-badge"
        >
          <span class="bt-saved-focus-mark">✓ Đã ghi nhớ trọng tâm</span>
          <span v-if="savedFocusLabel" class="bt-saved-focus-label">· {{ savedFocusLabel }}</span>
          <span v-if="!showKhayMotCham" class="bt-saved-focus-hint">
            — đổi lại trong Sổ tay Hồ sơ Tri Kỷ
          </span>
        </p>

        <ul class="bt-stage-priorities" data-test="battu-stage-priorities">
          <li v-for="item in lifeLens.priorities" :key="item">{{ item }}</li>
        </ul>

        <div class="bt-priority-grid" data-test="battu-priority-cards">
          <article
            v-for="card in priorityCards"
            :key="card.id"
            class="bt-priority-card"
            :class="{ 'is-top': card.isTop }"
            :data-concern="card.id"
            :data-priority="card.isTop ? 'top' : undefined"
          >
            <div class="bt-priority-card-head">
              <strong>{{ card.title }}</strong>
              <span v-if="card.isTop" class="bt-priority-badge">Ưu tiên trước</span>
            </div>
            <p class="bt-priority-text">{{ card.summary }}</p>
            <button type="button" class="bt-priority-btn" @click="card.onAction">
              {{ card.actionLabel }}
            </button>
          </article>
        </div>

        <TongVan2027Card
          :birth-datetime-local="inputBirth"
          :gender="inputGender"
          :timezone="inputTimezone"
          :birth-province="activeTrayProvince"
          :birth-longitude="activeBirthLocation().birthLongitude"
          :concern="effectiveConcern"
          :life-stage="lifeStage"
        />

        <KhayMotCham
          v-if="showKhayMotCham"
          :active-person="lensActivePerson"
          :user-id="soulmateUserId"
          :person-id="numericPersonId"
          :is-logged-in="isAuthenticated"
          :concern="effectiveConcern"
          :birth-province="activeTrayProvince"
          domain="tong_quan"
          :show-feedback="!hasSavedCalibration"
          :hide-answered="false"
          :on-save-person="onKhaySavePerson"
          @update:concern="onKhayConcernChange"
          @update:birth-province="onKhayProvinceChange"
          @feedback-saved="onKhayFeedbackSaved"
        />
        <p
          v-if="khaySaveNotice"
          class="bt-khay-save-notice"
          role="status"
          aria-live="polite"
          data-test="battu-khay-save-notice"
        >
          {{ khaySaveNotice }}
        </p>

        <div v-if="luanSau0069" data-test="battu-deep-causal-slot">
          <BatTuDeepCausalCard :luan-sau="luanSau0069" />
        </div>

        <TamSuSauTheCard
          :birth-datetime-local="inputBirth"
          :gender="inputGender"
          :timezone="inputTimezone"
          :birth-province="activeSolarLocation.birthProvince"
          :birth-longitude="activeSolarLocation.birthLongitude"
        />

        <details
          class="bt-tang7-details"
          data-test="battu-tang7-details"
          :open="tang7Open"
          @toggle="tang7Open = Boolean($event.currentTarget?.open)"
        >
          <summary class="bt-tang7-summary">
            {{ tang7SummaryLabel }}
          </summary>
          <div class="bt-tang7-body">
            <BuKhuyetTang7Card
              v-if="tang7Open"
              :self-profile="tang7SelfProfile"
              :companions="tang7Companions"
              :timezone="inputTimezone"
            />
          </div>
        </details>

        <TruyXuat3LopDrawer
          v-if="caiToiSources.length"
          data-test="battu-trace-drawer"
          :tieu-de="caiToiDrawerTitle"
          :tom-tat-10s="caiToiDrawerSummary"
          :goi-y-hanh-dong="caiToiDrawerHint"
          :nguyen-ly="caiToiDrawerPrinciple"
          :chi-tiet-nguyen-ly="caiToiDrawerDetails"
          :nguon-list="caiToiSources"
        />
      </section>

      <!-- ── Tầng 1 đời thường (ADR-0052) ────────────────────────── -->
      <section v-if="plainSummary" class="bt-plain-card" data-test="battu-plain-vi-card" aria-label="Tóm tắt đời thường">
        <header class="bt-plain-head">
          <span class="bt-plain-badge">Đọc nhanh · lời đời thường</span>
          <h4 class="bt-plain-title">{{ plainSummary.headline }}</h4>
          <p v-if="plainSummary.metaphor" class="bt-plain-metaphor">{{ plainSummary.metaphor }}</p>
        </header>
        <p v-if="plainSummary.balanceLine" class="bt-plain-balance">{{ plainSummary.balanceLine }}</p>
        <div v-if="seasonalPair || threeBridge || tietKhiPlain || chiGioPlain || dayMasterPlain || dayElementPlain || holisticData?.gio_mat_troi_that || holisticData?.combo_checks?.summary_vi || comboChips.length" class="bt-plain-imagery" data-test="battu-holistic-imagery">
          <p v-if="dayMasterPlain || dayElementPlain" class="bt-img-napam" data-test="battu-daymaster-plain">
            <template v-if="dayMasterPlain"><strong>Nhật Chủ ({{ dayMasterPlain.canonical_name }} · {{ dayMasterPlain.plain_label }}):</strong> {{ dayMasterPlain.tuong_thien_nhien }} · Đời sống 2027: {{ dayMasterPlain.tuong_doi_song_hien_dai }}. {{ dayMasterPlain.dieu_tiet }}</template>
            <template v-if="dayElementPlain">{{ dayMasterPlain ? ' ' : '' }}<strong>Hành {{ dayElementPlain.label_vi }} ({{ dayElementPlain.plain_role }}):</strong> Khi trội: {{ dayElementPlain.when_excess }} Khi nhẹ: {{ dayElementPlain.when_low }}</template>
          </p>
          <p v-if="seasonalPair?.title_vi" class="bt-img-nature">
            <strong>Hình tượng theo mùa:</strong> {{ seasonalPair.title_vi }}.
            <span v-if="seasonalPair.scene_vi"> {{ seasonalPair.scene_vi }}</span>
          </p>
          <p v-if="seasonalPair?.tuong_doi_song_hien_dai" class="bt-img-modern">
            <strong>Đối chiếu đời sống 2027:</strong> {{ seasonalPair.tuong_doi_song_hien_dai }}<template v-if="seasonalPair.co_che_can_bang_vi"> — {{ seasonalPair.co_che_can_bang_vi }}</template>
          </p>
          <p v-if="holisticData?.gio_mat_troi_that?.summary_vi" class="bt-img-solar">
            <strong>Giờ Mặt Trời thật:</strong> {{ holisticData.gio_mat_troi_that.summary_vi }}
          </p>
          <p v-if="holisticData?.combo_checks?.summary_vi" class="bt-img-combos" data-test="battu-combo-checks">
            <strong>Tổ hợp 4 trụ:</strong> {{ holisticData.combo_checks.summary_vi }}
          </p>
          <p v-if="comboChips.length" class="bt-combo-chips" data-test="battu-combo-chips">
            <span v-for="(chip, idx) in comboChips" :key="idx" class="bt-combo-chip">{{ chip }}</span>
          </p>
          <p v-if="tietKhiPlain" class="bt-img-tietkhi" data-test="battu-tietkhi-plain">
            <strong>Tiết khí sinh ({{ tietKhiPlain.name_vi }}):</strong> {{ tietKhiPlain.tuong_thien_nhien }} · Đời sống 2027: {{ tietKhiPlain.tuong_doi_song_hien_dai }}. {{ tietKhiPlain.nhip_sinh_hoat }} <small class="bt-img-guard">(không thay thế y khoa)</small>
          </p>
          <p v-if="chiGioPlain" class="bt-img-chigio" data-test="battu-chigio-plain">
            <strong>Nhịp giờ sinh ({{ chiGioPlain.branch }} · {{ chiGioPlain.clock_range }}):</strong> {{ chiGioPlain.tuong_thien_nhien }} · Đời sống 2027: {{ chiGioPlain.tuong_doi_song_hien_dai }}. {{ chiGioPlain.nhip_dieu_tiet }} <small class="bt-img-guard">(không thay thế y khoa)</small>
          </p>
          <div v-if="threeBridge" class="bt-three-bridge" data-test="battu-three-bridge">
            <p v-if="threeBridge.chu_dich?.full_name_vi" class="bt-img-iching">
              <strong>Chu Dịch (quẻ tháng):</strong>{{ ' ' }}<span v-if="threeBridge.chu_dich.symbol">{{ threeBridge.chu_dich.symbol }}{{ ' ' }}</span>{{ threeBridge.chu_dich.full_name_vi }}<template v-if="threeBridge.chu_dich.lesson_vi"> — {{ threeBridge.chu_dich.lesson_vi }}</template>
            </p>
            <p v-if="threeBridge.dong_y_nhip_song?.routine_vi" class="bt-img-dongy">
              <strong>Nhịp sinh hoạt Đông Y:</strong> {{ threeBridge.dong_y_nhip_song.routine_vi }}
              <small v-if="threeBridge.dong_y_nhip_song.medical_guard_vi" class="bt-img-guard"> ({{ threeBridge.dong_y_nhip_song.medical_guard_vi }})</small>
            </p>
          </div>
        </div>
        <div v-if="plainSummary.spectrum.length" class="bt-plain-spectrum" data-test="battu-plain-spectrum">
          <div v-for="axis in plainSummary.spectrum" :key="axis.key" class="bt-axis-row">
            <span class="bt-axis-label">{{ axis.label }}</span>
            <div class="bt-axis-track" aria-hidden="true">
              <div class="bt-axis-fill" :style="{ width: axis.percent + '%' }"></div>
            </div>
            <strong class="bt-axis-pct">{{ axis.percent }}%</strong>
          </div>
        </div>
        <div v-if="plainSummary.elementSummary.length" class="bt-plain-elements">
          <div v-for="item in plainSummary.elementSummary" :key="item.kind" class="bt-plain-el-chip" :data-kind="item.kind">
            <span class="bt-el-role">{{ item.title }}</span>
            <strong>{{ item.element }}</strong>
          </div>
        </div>
        <ul v-if="dungThanPlainItems.length" class="bt-glossary-list" data-test="battu-dungthan-plain">
          <li v-for="{ code, item } in dungThanPlainItems" :key="code">
            <strong>{{ item.role.plain_label }} ({{ item.label_vi }}):</strong> {{ item.role.tuong_thien_nhien }} · Đời sống 2027: {{ item.role.tuong_doi_song_hien_dai }}. {{ item.role.dieu_tiet }}
          </li>
        </ul>
        <ul v-if="dungThanMethodPlainItems.length" class="bt-glossary-list" data-test="battu-dungthan-method-plain">
          <li v-for="{ key, prefix, item } in dungThanMethodPlainItems" :key="key">
            <strong>{{ prefix }} — {{ item.plain_label }}{{ item.classical_name ? ` (${item.classical_name})` : "" }}:</strong>
            {{ item.tuong_thien_nhien ? `${item.tuong_thien_nhien} · ` : "" }}Đời sống 2027: {{ String(item.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ item.dieu_tiet ? ` ${item.dieu_tiet}` : "" }}
          </li>
        </ul>
        <p v-if="firstLayerGlossary.length" class="bt-first-glossary" data-test="battu-first-layer-glossary">
          <strong>Giải nghĩa nhanh:</strong>
          <template v-for="(item, idx) in firstLayerGlossary" :key="item.term">
            <template v-if="idx"> · </template>
            <span><b>{{ item.term }}</b> ({{ item.gloss }})</span>
          </template>
        </p>
        <p class="bt-plain-note">{{ plainSummary.framingNote }}</p>
        <details v-if="dinhLyVanHanhItems.length" class="bt-plain-classical" data-test="battu-dinh-ly-goc">
          <summary>Quy luật nền đang vận hành trên lá này ({{ dinhLyVanHanhItems.length }})</summary>
          <ul class="bt-glossary-list">
            <li v-for="(dl, idx) in dinhLyVanHanhItems" :key="dl.id || idx">
              <strong>{{ dl.ten }}</strong> ({{ dl.mon || "Bát Tự" }}): {{ dl.ly_do_khop }}<template v-if="dl.tom_tat_doi_thuong"> {{ dl.tom_tat_doi_thuong }}</template><template v-if="dl.tuong_thien_nhien"> Thiên nhiên: {{ dl.tuong_thien_nhien }}.</template><template v-if="dl.tuong_hien_dai_thuan"> Khi thuận: {{ dl.tuong_hien_dai_thuan }}.</template><template v-if="dl.tuong_hien_dai_qua_tai"> Khi quá tải: {{ dl.tuong_hien_dai_qua_tai }}.</template><template v-if="dl.khe_tinh_thuc"> Tự soi: {{ dl.khe_tinh_thuc }}</template>
            </li>
          </ul>
        </details>
        <details v-if="plainSummary.classicalGlossary.length" class="bt-plain-classical" data-test="battu-classical-drawer">
          <summary>Tầng 3 · Đối chiếu thuật ngữ Hán–Việt trên lá này</summary>
          <ul class="bt-glossary-list">
            <li v-for="item in plainSummary.classicalGlossary" :key="item.term">
              <button type="button" class="wiki-link bt-glossary-btn" @click="openConcept(item.term)">{{ item.term }}</button>
              <span> → <b>{{ item.plain }}</b>: {{ item.hint }}</span>
            </li>
          </ul>
        </details>
      </section>

      <!-- ── Ngăn học thuật 1 (mặc định đóng — ADR-0060) ──────────── -->
      <details class="bt-academic-drawer" data-test="battu-academic-drawer-1">
        <summary class="bt-academic-summary">
          📐 Học thuật 1 · Bảng Tứ Trụ, Ngũ Hành, Cách Cục &amp; Dụng Thần
        </summary>
        <div class="bt-academic-body">
      <h4 class="section-h">Tứ Trụ — 4 trụ</h4>
      <p v-if="batTuData.nguon_bon_tru" class="ts-nguon">
        Mỗi trụ ứng với ai, thời nào, sách ghi: «{{ batTuData.nguon_bon_tru.cau }}»; «{{ batTuData.nguon_bon_tru.cau_thoi }}»<template v-if="batTuData.nguon_bon_tru.trang"> (tr. {{ batTuData.nguon_bon_tru.trang }})</template>. Chỗ khác sách chép phép cổ: «{{ batTuData.nguon_bon_tru.cau_phep_co }}»<template v-if="batTuData.nguon_bon_tru.trang_phep_co"> (tr. {{ batTuData.nguon_bon_tru.trang_phep_co }})</template>.
      </p>
      <div class="pillar-grid">
        <article v-for="p in orderedPillars" :key="p.position"
          class="pillar-card" :class="{ 'is-day-master': p.position === 'day' }">
          <header class="pillar-head">
            <h5>{{ p.position_vi }}</h5>
            <small>{{ p.domain_vi }}</small>
          </header>
          <div class="pillar-stem-branch">
            <div class="pillar-stem"
              :style="{ background: 'var(--read-overlay-subtle)', color: ELEMENT_COLOR[p.stem_element] }">
              <span class="char">{{ p.stem }}</span>
              <small>{{ ELEMENT_GLYPH[p.stem_element] }} {{ p.stem_element }} ({{ p.stem_polarity }})</small>
            </div>
            <div class="pillar-branch"
              :style="{ background: 'var(--read-bg-soft)', color: ELEMENT_COLOR[p.branch_element] }">
              <span class="char">{{ p.branch }}</span>
              <small>{{ ELEMENT_GLYPH[p.branch_element] }} {{ p.branch_element }}</small>
            </div>
          </div>
          <div class="pillar-thapthan">
            <span class="tt-plain" :title="plainThapThanHint(p.stem_thap_than)">
              {{ plainThapThan(p.stem_thap_than) }}
            </span>
            <span class="tt-tag tt-tag-sub wiki-link"
              :style="{ borderColor: THAP_THAN_COLOR[p.stem_thap_than] || 'var(--read-border-strong)', color: THAP_THAN_COLOR[p.stem_thap_than] || 'var(--read-text-dim)' }"
              @click="openConcept(p.stem_thap_than)"
              :title="`Thuật ngữ cổ thư: ${p.stem_thap_than}`">
              {{ p.stem_thap_than }}
            </span>
            <small v-if="pillarsThapThanPlain[p.position]?.tuong_doi_song_hien_dai" class="hidden-hanviet" data-test="battu-pillar-tt-plain">
              {{ pillarsThapThanPlain[p.position].tuong_thien_nhien }} · {{ pillarsThapThanPlain[p.position].tuong_doi_song_hien_dai }}
            </small>
          </div>
          <ul class="pillar-hidden" v-if="p.hidden_stems_with_thap_than?.length">
            <li v-for="h in p.hidden_stems_with_thap_than" :key="h.stem">
              <em>{{ h.stem }}</em> → {{ plainThapThan(h.thap_than) }}
              <small class="hidden-hanviet">(<span class="wiki-link" @click="openConcept(h.thap_than)">{{ h.thap_than }}</span>)</small>
            </li>
          </ul>
        </article>
      </div>

      <template v-if="batTuData.nguyen_ly">
        <h4 class="section-h">Vì sao lá này đọc như vậy</h4>
        <NguyenLyLa :goi="batTuData.nguyen_ly" />
      </template>

      <h4 class="section-h">Nhật chủ vượng hay nhược: {{ dayMasterStem }} ({{ dayMasterElement }})</h4>
      <template v-if="vuongSuy && vuongSuy.do_vuong">
        <div class="dm-card">
          <div class="dm-strength" :data-tag="vuongSuy.strength_tag">
            <span class="dm-label">Kết quả</span>
            <strong>{{ vuongSuy.strength_label }}</strong>
            <small>Phe mình {{ vuongSuy.ty_le_phe_minh }}% · mốc của sách 40%</small>
          </div>
          <div class="dm-breakdown">
            <div v-for="n in NHOM_THAP_THAN" :key="n.khoa" class="dm-bar">
              <span class="dm-bar-label">{{ n.ten }} · {{ vuongSuy.hanh_theo_nhom[n.khoa] }}</span>
              <div class="dm-bar-track">
                <div class="dm-bar-fill" :style="{ width: (vuongSuy.do_theo_nhom[n.khoa] / doNhomMax * 100) + '%' }"></div>
              </div>
              <span class="dm-bar-value">{{ lamTron(vuongSuy.do_theo_nhom[n.khoa]) }} độ</span>
            </div>
          </div>
        </div>
        <p class="ts-loi-dan">{{ vuongSuy.loi_ket }} {{ vuongSuy.do_vuong.lenh.ly_do }}</p>
        <p class="ts-hai-cach" v-if="vuongSuy.loi_doc_hai" data-test="vuong-suy-hai-cach">
          <strong>Lá này nên đọc hai cách.</strong> {{ vuongSuy.loi_doc_hai }}
        </p>
        <p class="ts-hai-cach" v-if="vuongSuy.loi_doi_hanh" data-test="vuong-suy-doi-hanh">{{ vuongSuy.loi_doi_hanh }}</p>
        <details class="ts-sach" v-if="vuongSuy.doi_chieu_vi_du" data-test="doi-chieu-vi-du">
          <summary>Máy của trang trùng với sách tới đâu · đo trên lá các sách tự luận</summary>
          <p class="ts-cach-tra">{{ vuongSuy.doi_chieu_vi_du }}</p>
          <p class="ts-cach-tra" v-if="vuongSuy.doi_chieu_nha_khac">{{ vuongSuy.doi_chieu_nha_khac }}</p>
        </details>
        <details class="ts-sach">
          <summary>Cách tính từng bước · {{ vuongSuy.nguon }}</summary>
          <p class="ts-cach-tra">
            Sách chia vòng 360 độ cho tám chữ: mỗi can 36 độ, mỗi chi 30 độ chia cho các can tàng bên trong,
            rồi cộng trừ theo hợp, xung, sinh, khắc. Phe mình là hành của nhật chủ và hành sinh ra nó.
          </p>
          <ul class="dv-buoc">
            <li v-for="c in vuongSuy.do_vuong.can" :key="'can' + c.tru">
              <b>Can {{ c.can }}</b> ({{ TEN_TRU_VI[c.tru] }}, {{ c.hanh }}): còn {{ lamTron(c.do) }} độ.
              <span v-for="(b, i) in c.cac_buoc" :key="i"> {{ b }}</span>
            </li>
            <li v-for="c in vuongSuy.do_vuong.chi" :key="'chi' + c.tru">
              <b>Chi {{ c.chi }}</b> ({{ TEN_TRU_VI[c.tru] }}):
              <span v-for="(nn, i) in c.nhan_nguyen" :key="'n' + i"> {{ nn.can }} {{ lamTron(nn.do) }} độ ({{ nn.hanh }});</span>
              <span v-for="(b, i) in c.cac_buoc" :key="i"> {{ b }}</span>
            </li>
            <li v-for="(k, i) in vuongSuy.do_vuong.cuc_chi" :key="'cuc' + i">
              <b>{{ k.cac_chi.join(' – ') }}</b>: {{ k.loai }}<template v-if="k.hoa">, hoá {{ k.hanh }}, {{ k.do }} độ</template><template v-else-if="k.loai !== 'lục xung' && k.loai !== 'kẹp xung'">, không hoá</template>.
            </li>
            <li v-for="(h, i) in vuongSuy.do_vuong.hop_can" :key="'hop' + i">
              <b>{{ h.cac_can.join(' – ') }}</b>: {{ h.kieu }}<template v-if="h.hoa">, thành {{ h.hanh }}</template>.
            </li>
          </ul>
        </details>
      </template>

      <h4 class="section-h">Ngũ hành theo số độ</h4>
      <div class="elements-grid">
        <div v-for="(count, el) in nguHanhDo" :key="el" class="element-cell"
          :style="{ borderLeft: '3px solid ' + ELEMENT_COLOR[el] }">
          <span class="element-name" :style="{ color: ELEMENT_COLOR[el] }">{{ ELEMENT_GLYPH[el] }} {{ el }}</span>
          <strong>{{ lamTron(count) }}</strong>
          <div class="element-bar">
            <div :style="{ width: (count / elementBarMax * 100) + '%', background: ELEMENT_COLOR[el] }"></div>
          </div>
        </div>
      </div>
      <p class="dv-note" data-test="ngu-hanh-base-rate-note">
        <em>Tỷ lệ nền trên 518.400 lá Bát Tự (8 chữ gốc): 69,43% lá tự nhiên thiếu ít nhất 1 hành (chỉ 30,57% đủ cả 5 hành); Kim/Mộc 20,37%, Thủy 19,75%, Hỏa 19,14%, riêng Thổ 7,72%. Khi tính đủ Tàng Can 30°, tỷ lệ thực sự thiếu rơi xuống 18,71% (81,29% đủ cả 5 hành — tức 73,05% ca tưởng khuyết bề mặt đã đủ cả 5 hành; riêng Thổ chỉ 0,44%). Ngoài ra, 42,13% lá tự nhiên có ít nhất 1 trụ (Năm/Tháng/Giờ) phạm Tuần Không Vong (16,67%/trụ).</em>
      </p>
      <p class="dv-note" data-test="xung-hop-base-rate-note">
        <em>Xung–Hợp–Hại trên 518.400 lá: mỗi phép Lục Xung, Lục Hợp hay Lục Hại xuất hiện ở 40,34% lá (liền kề 22,97%), 64,35% lá tự nhiên có ít nhất 1 cặp Xung hoặc Hại, Ngũ Hợp 46,29%, Thuần Dương/Âm 12,50%; chỉ Tam Hợp hoặc Tam Hội đủ 3 chi (4,86%) mới thật sự hiếm. (Tham chiếu trên 386 lời bình cổ thư Trích Thiên Tủy — 353 dòng có địa chi, 283 dòng đơn chi, 269 dòng đủ can–chi: đại vận đơn chi có Lục Xung gắn với tỷ lệ vận thuận thấp hơn 29,14 điểm %, nhưng đây là quy ước văn bản cổ, chưa phải bằng chứng nhân quả đời thực.)</em>
      </p>
      <p class="dv-note" data-test="thai-tue-2027-base-rate-note">
        <em>Tỷ lệ nền năm Đinh Mùi 2027 (518.400 lá): nếu chỉ xét trụ Năm (tuổi), đã có 33,33% số tuổi (1/3 trên 518.400 tổ hợp) mang nhãn Trực/Xung/Hại/Hình (Mùi, Sửu, Tý, Tuất). Nếu quét cả 4 trụ: 80,25% (4/5) lá có ít nhất 1 trụ liên quan, 51,77% gặp Xung hoặc Hại, 12,63% gặp Thiên Khắc Địa Xung (Quý/Tân Sửu), 6,29% gặp Phục Ngâm. Trên 353 dòng có địa chi đại vận (269 dòng đủ cả can–chi) của cổ thư Trích Thiên Tủy, Phục Ngâm, Tự Hình và Lục Hại chưa thấy lệch có ý nghĩa thống kê (quy ước văn bản cổ, chưa phải bằng chứng đời thực).</em>
      </p>
      <p class="dv-note" data-test="thong-can-than-sat-base-rate-note">
        <em>Thông Căn, Thần Sát &amp; Nạp Âm (518.400 lá): 31,64% lá tự nhiên vô căn (không có Lộc, Trường Sinh hay Kho Mộ; 68,36% có ít nhất 1 gốc), nhóm Mộc/Kim gặp Lộc 35,81% so với Hỏa/Thổ/Thủy 22,97%. Nạp Âm giữa trụ Năm và trụ Ngày chia đều 20,00% tỷ hòa, 40,00% tương sinh và 40,00% tương khắc (độc lập hoàn toàn với Lục Xung). Trên 386 lời bình cổ thư Trích Thiên Tủy (219 lá), trọn bộ 36/36 sao Thần Sát phi giới tính có 0/36 sao vượt kiểm định đa giả thuyết (tổng sao lành/dữ và tương khắc Nạp Âm Năm–Ngày đều không lệch có ý nghĩa; chỉ phản ánh quy chiếu văn hóa – từ điển).</em>
      </p>

      <!-- ── Cách Cục ────────────────────────────────────────────── -->
      <template v-if="batTuData.cach_cuc">
        <h4 class="section-h">
          <span class="wiki-link" @click="openConcept('Cách Cục')">Cách cục</span>
          — lấy theo can ngày và chi tháng
        </h4>
        <article v-if="batTuData.extreme_pattern" class="cach-cuc-card" data-polarity="special">
          <header>
            <h3>{{ batTuData.extreme_pattern.name }}</h3>
            <span class="cc-polarity">cách đặc biệt</span>
          </header>
          <div v-if="specialPatternPlain" class="bt-cachcuc-dual" data-test="battu-special-dual">
            <p class="bt-dual-title"><strong>Lời đời thường:</strong> {{ specialPatternPlain.plain_label }}</p>
            <p class="bt-dual-line"><strong>Thiên nhiên:</strong> {{ specialPatternPlain.tuong_thien_nhien }}</p>
            <p class="bt-dual-line"><strong>Đời sống 2027:</strong> {{ specialPatternPlain.tuong_doi_song_hien_dai }} — {{ specialPatternPlain.dieu_tiet }}</p>
          </div>
          <p class="cc-essence">{{ batTuData.extreme_pattern.essence }}</p>
          <p class="cc-note" v-if="batTuData.extreme_pattern.ten_khac && batTuData.extreme_pattern.ten_khac.length">
            Sách còn gọi lá kiểu này là {{ batTuData.extreme_pattern.ten_khac.join(', ').toLowerCase() }}.
          </p>
          <details class="ts-sach">
            <summary>Điều kiện sách nêu · {{ batTuData.extreme_pattern.nguon }}</summary>
            <ul class="dv-buoc">
              <li v-for="(d, i) in batTuData.extreme_pattern.dieu_kien" :key="i">
                {{ d.noi_dung }} <b>Ở lá này:</b> {{ d.o_la }} <small v-if="d.trang">(tr. {{ d.trang }})</small>
              </li>
            </ul>
            <p class="ts-nguon">{{ batTuData.extreme_pattern.notes }}</p>
          </details>
          <p class="dv-note" data-test="special-pattern-base-rate-note">
            <em>Lưu ý thực chứng (518.400 bộ hợp lệ): hai cách nhận diện «cách đặc biệt» giữa hệ quy chiếu Tứ Trụ hiện đại (7,87%) và Trích Thiên Tủy (1,73%) gần như không trùng nhau (chỉ khớp 2.296 / 47.490 bộ = 4,83%); nên đọc rõ tên trường phái khi đối chiếu.</em>
          </p>
        </article>
        <article class="cach-cuc-card" :data-polarity="cachCucPolarityClass(batTuData.cach_cuc.polarity)">
          <header>
            <h3 class="wiki-link" @click="openConcept(batTuData.cach_cuc.cach_name)"
              :title="`Xem giải nghĩa Cách: ${batTuData.cach_cuc.cach_name}`">
              {{ batTuData.cach_cuc.cach_name }}
            </h3>
            <span class="cc-polarity" v-if="batTuData.extreme_pattern">cách phổ thông, để đối chiếu</span>
            <span class="cc-polarity" v-else-if="batTuData.cach_cuc.thau === false">sách để ngỏ, máy chọn</span>
          </header>
          <div v-if="cachCucDual" class="bt-cachcuc-dual" data-test="battu-cachcuc-dual">
            <p class="bt-dual-title"><strong>Lời đời thường:</strong> {{ cachCucDual.plainTitle }}</p>
            <p class="bt-dual-line"><strong>Thiên nhiên:</strong> {{ cachCucDual.nature }}</p>
            <p class="bt-dual-line"><strong>Đời sống 2027:</strong> {{ cachCucDual.modern }} — {{ cachCucDual.cue }}</p>
          </div>
          <p class="cc-essence">{{ batTuData.cach_cuc.essence }}</p>
          <p class="dv-note"
            v-if="batTuData.cach_cuc.thau === false || (batTuData.cach_cuc.cung_lo && batTuData.cach_cuc.cung_lo.length)"
            data-test="cach-cuc-open-choice-note">
            <em>Lưu ý thực chứng (518.400 bộ hợp lệ): 46,97% lá số chạm chỗ sách để ngỏ (40,83% không thấu can và 6,14% nhiều nhân nguyên cùng lộ), nên tên cách này phụ thuộc quy ước phụ của máy.</em>
          </p>
          <details class="ts-sach" v-if="batTuData.cach_cuc.tot">
            <summary>Sách đánh giá cách này thế nào<template v-if="batTuData.cach_cuc.trang_danh_gia"> · tr. {{ batTuData.cach_cuc.trang_danh_gia }}</template></summary>
            <p class="ts-cach-tra">Sách ghi là tốt:</p>
            <ul class="dv-buoc"><li v-for="(c, i) in batTuData.cach_cuc.tot" :key="'t' + i">{{ c }}</li></ul>
            <p class="ts-cach-tra">Sách ghi là xấu:</p>
            <ul class="dv-buoc"><li v-for="(c, i) in batTuData.cach_cuc.xau" :key="'x' + i">{{ c }}</li></ul>
            <p class="ts-nguon">{{ batTuData.cach_cuc.nguon }}. {{ batTuData.cach_cuc.note }}</p>
          </details>
        </article>
      </template>

      <!-- ── Hành cân bằng (Dụng Thần / Hỷ Thần / Kỵ Thần) ──────────── -->
      <h4 class="section-h">
        Hành giúp cân bằng
      </h4>
      <div class="dung-than-card">
        <div class="dt-trio">
          <div class="dt-cell dt-dung wiki-link"
            :style="{ background: 'var(--read-cite-bg)', borderColor: ELEMENT_COLOR[batTuData.dung_than.dung_than_element] }"
            @click="openConcept('Dụng Thần')"
            title="Xem giải nghĩa hành giúp cân bằng">
            <span class="dt-label">★ {{ DUNG_THAN_PLAIN_LABELS.dung.title }}</span>
            <strong :style="{ color: ELEMENT_COLOR[batTuData.dung_than.dung_than_element] }">
              {{ ELEMENT_GLYPH[batTuData.dung_than.dung_than_element] }} {{ batTuData.dung_than.dung_than_element }}
            </strong>
            <small>{{ batTuData.dung_than.dung_than_role_vi }}</small>
          </div>
          <div class="dt-cell dt-hy wiki-link"
            :style="{ background: 'var(--read-note-bg)', borderColor: ELEMENT_COLOR[batTuData.dung_than.hy_than_element] }"
            @click="openConcept('Hỷ Thần')"
            title="Xem giải nghĩa hành hỗ trợ thêm">
            <span class="dt-label">{{ DUNG_THAN_PLAIN_LABELS.hy.title }}</span>
            <strong :style="{ color: ELEMENT_COLOR[batTuData.dung_than.hy_than_element] }">
              {{ ELEMENT_GLYPH[batTuData.dung_than.hy_than_element] }} {{ batTuData.dung_than.hy_than_element }}
            </strong>
            <small>{{ batTuData.dung_than.hy_than_role_vi || 'hỗ trợ hướng cân bằng chính' }}</small>
          </div>
          <div class="dt-cell dt-ky wiki-link"
            :style="{ background: 'var(--read-vermilion-soft)', borderColor: 'var(--read-vermilion)' }"
            @click="openConcept('Kỵ Thần')"
            title="Xem giải nghĩa hành dễ quá tải">
            <span class="dt-label">⚠ {{ DUNG_THAN_PLAIN_LABELS.ky.title }}</span>
            <strong style="color: var(--read-vermilion-text)">
              {{ ELEMENT_GLYPH[batTuData.dung_than.ky_than_element] }} {{ batTuData.dung_than.ky_than_element }}
            </strong>
            <small>{{ batTuData.dung_than.ky_than_role_vi || 'dễ làm tổng thể lệch hơn' }}</small>
          </div>
        </div>
        <details class="ts-sach bt-dung-than-tier3" data-tier="3" data-test="battu-dung-than-tier3">
          <summary>Tầng 3 · Cơ sở cổ thư (Dụng thần · Hỉ thần · Kỵ thần), cách đọc thứ hai &amp; lưu ý điều hầu (cân bằng nóng–lạnh theo mùa)</summary>
          <p class="dt-reason">{{ batTuData.dung_than.dung_than_reason }}</p>
        <div class="dt-suc" v-if="batTuData.dung_than.suc" data-test="suc-dung-than">
          <p class="ts-hai-cach"><strong>Dụng thần có lực không?</strong>
            Sách dặn: «{{ batTuData.dung_than.suc.loi_sach[0].cau }}»<template v-if="batTuData.dung_than.suc.loi_sach[0].trang"> (tr. {{ batTuData.dung_than.suc.loi_sach[0].trang }})</template></p>
          <ul class="dt-suc-ke">
            <li v-for="(k, i) in batTuData.dung_than.suc.ke" :key="i">{{ k }}</li>
          </ul>
          <details class="ts-sach">
            <summary>Đọc mấy điều này thế nào<template v-if="batTuData.dung_than.suc.loi_sach[1]?.trang"> · tr. {{ batTuData.dung_than.suc.loi_sach[1].trang }}<template v-if="batTuData.dung_than.suc.loi_sach[2]?.trang">, {{ batTuData.dung_than.suc.loi_sach[2].trang }}</template></template></summary>
            <p class="ts-cach-tra" v-for="(c, i) in batTuData.dung_than.suc.loi_sach.slice(1)" :key="i">«{{ c.cau }}»<template v-if="c.trang"> (tr. {{ c.trang }})</template></p>
            <p class="ts-nguon">{{ batTuData.dung_than.suc.loi_dan }}</p>
          </details>
        </div>
        <div class="dt-doc-hai" v-if="batTuData.dung_than.cach_doc_thu_hai" data-test="dung-than-doc-hai">
          <p class="ts-hai-cach"><strong>Cách đọc thứ hai.</strong> {{ batTuData.dung_than.cach_doc_thu_hai.vi_sao }}</p>
          <p class="dt-doc-hai-trio">
            Dụng thần: <b>{{ batTuData.dung_than.cach_doc_thu_hai.dung_than_element }}</b>
            ({{ batTuData.dung_than.cach_doc_thu_hai.dung_than_role_vi }}) ·
            hỉ thần: <b>{{ batTuData.dung_than.cach_doc_thu_hai.hy_than_element }}</b> ·
            kỵ thần: <b>{{ batTuData.dung_than.cach_doc_thu_hai.ky_than_element }}</b>
          </p>
          <p class="dt-reason">{{ batTuData.dung_than.cach_doc_thu_hai.dung_than_reason }}</p>
          <p class="dt-reason" v-if="batTuData.dung_than.cach_doc_thu_hai.suc" data-test="suc-doc-hai">
            {{ batTuData.dung_than.cach_doc_thu_hai.suc.ke.join(' ') }}</p>
          <p class="ts-nguon" v-if="batTuData.dung_than.cach_doc_thu_hai.trung_dung_than">
            Hai cách đọc cùng ra một hành dụng thần.
          </p>
          <p class="ts-nguon" v-else>
            Hai cách đọc ra hai hành dụng thần khác nhau. Các mục bên dưới (nghề, phương, vận) đang dùng cách đọc
            thứ nhất; khi đọc nên nhớ còn cách thứ hai này.
          </p>
        </div>
        <p class="ts-loi-dan" v-if="(batTuData.dung_than.van_tot || []).length || (batTuData.dung_than.van_xau || []).length">
          <template v-if="(batTuData.dung_than.van_tot || []).length">
            Vận sách ghi là «tốt» cho trường hợp này: {{ batTuData.dung_than.van_tot.map(tenVan).join(', ') }}.
          </template>
          <template v-if="(batTuData.dung_than.van_xau || []).length">
            Vận sách ghi là «xấu»: {{ batTuData.dung_than.van_xau.map(tenVan).join(', ') }}.
          </template>
          <template v-if="batTuData.dung_than.van_trang">(tr. {{ batTuData.dung_than.van_trang }})</template>
        </p>
        <details class="ts-sach" v-if="batTuData.dung_than.dinh_nghia_hy_ky">
          <summary>Hỉ thần, kỵ thần lấy thế nào<template v-if="batTuData.dung_than.trang_dinh_nghia_hy_ky"> · tr. {{ batTuData.dung_than.trang_dinh_nghia_hy_ky }}</template></summary>
          <p class="ts-cach-tra">Sách định nghĩa: «{{ batTuData.dung_than.dinh_nghia_hy_ky }}»</p>
          <p class="ts-cach-tra">Ở lá này: {{ batTuData.dung_than.hy_ky_cach_lay }}.</p>
          <p class="ts-nguon">{{ batTuData.dung_than.note }}</p>
        </details>
        <p class="ts-hai-cach" v-if="batTuData.dung_than.dieu_hau?.loi_o_la" data-test="dieu-hau">
          <strong>Bảng dụng thần điều hầu (cân bằng nóng–lạnh theo mùa) của sách</strong><template v-if="batTuData.dung_than.dieu_hau.trang"> (tr. {{ batTuData.dung_than.dieu_hau.trang }})</template> ghi cho ngày
          {{ batTuData.dung_than.dieu_hau.can_ngay }} sinh tháng {{ batTuData.dung_than.dieu_hau.chi_thang }}:
          «{{ batTuData.dung_than.dieu_hau.loi_sach }}» {{ batTuData.dung_than.dieu_hau.loi_o_la }}
        </p>
        <details class="ts-sach" v-if="batTuData.dung_than.dieu_hau">
          <summary>Bảng điều hầu so với 61 lá sách tự luận<template v-if="batTuData.dung_than.dieu_hau.trang"> · tr. {{ batTuData.dung_than.dieu_hau.trang }}</template></summary>
          <p class="ts-cach-tra">
            Ngày {{ batTuData.dung_than.dieu_hau.can_ngay }} sinh tháng {{ batTuData.dung_than.dieu_hau.chi_thang }}
            (tháng {{ batTuData.dung_than.dieu_hau.thang }} theo tiết lệnh): {{ batTuData.dung_than.dieu_hau.loi_sach }}
          </p>
          <p class="ts-cach-tra" v-if="batTuData.dung_than.dieu_hau.loi_doi_chieu">{{ batTuData.dung_than.dieu_hau.loi_doi_chieu }}</p>
          <p class="ts-nguon">
            {{ batTuData.dung_than.dieu_hau.ghi_chu }}
            Tác giả viết: «{{ batTuData.dung_than.dieu_hau.loi_tac_gia }}»<template v-if="batTuData.dung_than.dieu_hau.trang_loi_tac_gia"> (tr. {{ batTuData.dung_than.dieu_hau.trang_loi_tac_gia }})</template>
          </p>
        </details>
        <p class="dv-note" v-if="batTuData.dung_than.dieu_hau" data-test="dieu-hau-base-rate-note">
          <template v-if="Number(batTuData.ngu_hanh?.day_master_assessment?.ty_le_phe_minh ?? 0) >= 80">
            <strong>Lưu ý lá cực vượng (phe mình {{ Number(batTuData.ngu_hanh.day_master_assessment.ty_le_phe_minh).toFixed(1).replace('.', ',') }}%, từ 80% trở lên):</strong>
            trên 36 lá cực vượng cổ thư Trích Thiên Tủy, 30/36 (83,33%) có bảng Điều hầu ngược phe mình (mức nền ngẫu nhiên là 60,00%; toàn tập 219 lá là 69,41%); nên thận trọng khi áp cứng bảng này.
          </template>
          <template v-if="[4, 5, 6].includes(batTuData.dung_than.dieu_hau.thang)">
            <strong>Lưu ý mùa Hạ (can đầu bảng điều hầu cổ truyền):</strong>
            chọn một địa chi thuộc hành Điều hầu chính tự đẩy xác suất xung ít nhất 1 trong 4 trụ lên 43,51% (so với 29,39% ngẫu nhiên, +14,12 điểm %) và xung chi tháng lên 26,67% (gấp 3,20 lần mức 8,33% ngẫu nhiên).
          </template>
          <template v-else-if="[10, 11, 12].includes(batTuData.dung_than.dieu_hau.thang)">
            <strong>Lưu ý mùa Đông (can đầu bảng điều hầu cổ truyền):</strong>
            chọn một địa chi thuộc hành Điều hầu chính tự đẩy xác suất xung ít nhất 1 trong 4 trụ lên 35,81% (so với 29,39% ngẫu nhiên, +6,42 điểm %) và xung chi tháng lên 16,67% (gấp 2,00 lần mức 8,33% ngẫu nhiên).
          </template>
          <em>Ghi chú đối chiếu (quy ước văn bản cổ, chưa phải bằng chứng nhân quả đời thực): số 33,89% / 43,51% / 35,81% (so với 29,39% ngẫu nhiên) đo trên can đầu tiên của 120 ô bảng điều hầu cổ truyền (518.400 bộ hợp lệ). Bản máy trích 101 ô Cùng Thông Bảo Giám chỉ khớp 56/101 (55,45%) ở can đầu (98,02% nếu tính trùng bất kỳ can nào) và trên 436.320 bộ hợp lệ chỉ chênh +0,62 điểm % (mùa Hạ +0,67 điểm %). Trên 40 lá mẫu Tứ Trụ cổ truyền, 15/40 (37,50%) ngược phe theo phép tính điểm máy (so với nhãn chữ của chính sách trên 29 lá có nhãn là 5/29, tức 17,24%).</em>
        </p>
        </details>
      </div>
        </div>
      </details>

      <!-- ── Ngăn học thuật 2 (mặc định đóng — ADR-0060) ──────────── -->
      <details class="bt-academic-drawer" data-test="battu-academic-drawer-2">
        <summary class="bt-academic-summary">
          🧭 Học thuật 2 · Vòng Trường Sinh, Thần Sát, Đại Vận &amp; Hà Lạc
        </summary>
        <div class="bt-academic-body">
      <!-- ── Vòng Trường Sinh ────────────────────────────────────── -->
      <h4 class="section-h">
        <span class="wiki-link" @click="openConcept('Vòng Trường Sinh')">Vòng Trường Sinh</span>: can ngày ở giai đoạn nào tại mỗi chi
      </h4>
      <div class="truongsinh-grid">
        <article v-for="(p, pos) in batTuData.truong_sinh.pillars" :key="pos"
          class="ts-cell wiki-link" data-score="mid"
          @click="openConcept(p.phase)"
          :title="truongSinhPlainMap[pos] ? `${truongSinhPlainMap[pos].plain_label} — Thiên nhiên: ${truongSinhPlainMap[pos].tuong_thien_nhien}; Đời sống 2027: ${truongSinhPlainMap[pos].tuong_doi_song_hien_dai}.` : `Xem giải nghĩa giai đoạn: ${p.phase}`">
          <header>
            <h6>{{ p.pillar_position_vi }}</h6>
            <small>{{ p.branch }}</small>
          </header>
          <strong>{{ p.phase }}</strong>
          <small v-if="truongSinhPlainMap[pos]" class="bt-ts-plain" data-test="battu-truongsinh-plain">
            {{ truongSinhPlainMap[pos].plain_label }}
          </small>
        </article>
      </div>
      <p v-if="truongSinhCalmItems.length" class="dv-note" data-test="battu-truongsinh-calm-note">
        <strong>Đọc tên cổ cho đúng:</strong>
        <template v-for="(item, idx) in truongSinhCalmItems" :key="item.phase_classical">
          <template v-if="idx"> · </template>
          <span><b>{{ item.phase_classical }}</b> = {{ item.plain_label }} ({{ item.meaning_vi }})</span>
        </template>
      </p>
      <p class="ts-total">
        Trường sinh của can ngày khởi tại {{ batTuData.truong_sinh.truong_sinh_start_branch }}.
        Sách kê mười hai giai đoạn theo thứ tự: trường sinh, mộc dục, quan đái, lâm quan, đế vượng, suy, bệnh,
        tử, mộ, tuyệt, thai, dưỡng.
      </p>
      <p class="dv-note" v-if="['Mậu', 'Kỷ'].includes(batTuData.truong_sinh.day_master_stem)" data-test="truong-sinh-tho-note">
        <em>Lưu ý trường phái: trang đang dùng quy ước Hỏa–Thổ đồng cung (Mậu khởi Dần, Kỷ khởi Dậu). Theo nhánh Thủy–Thổ đồng cung (Mậu khởi Thân, Kỷ khởi Mão), cả 12/12 trụ Mậu/Kỷ tự tọa đều đảo dấu giai đoạn.</em>
      </p>
      <p class="dv-note" v-if="['Ất', 'Đinh', 'Quý'].includes(batTuData.truong_sinh.day_master_stem)" data-test="truong-sinh-am-note">
        <em>Lưu ý thực chứng: với âm can đi nghịch (nhất là Ất, Đinh, Quý), vòng 12 giai đoạn gần như không bám lực Tàng Can 30° theo mùa (hệ số xác định 0,00%–1,20%, so với 46,65% ở dương can); nên ưu tiên đọc lệnh tháng và Tàng Can.</em>
      </p>

      <!-- ── Nạp âm, thai nguyên, cung mệnh (chương 5 và 8 của sách) ─────────── -->
      <template v-if="batTuData.lay_cung">
        <h4 class="section-h">Nạp âm, thai nguyên, cung mệnh</h4>
        <div class="lc-khoi">
          <p class="tn-narr">
            Mệnh năm: <b>{{ batTuData.lay_cung.menh_nam.ten }}</b> (nạp âm của trụ năm
            {{ batTuData.lay_cung.menh_nam.can }} {{ batTuData.lay_cung.menh_nam.chi }}, hành {{ batTuData.lay_cung.menh_nam.hanh }}).
            <span class="tn-loi-sach">«{{ batTuData.lay_cung.menh_nam.loi_sach }}» <small v-if="batTuData.lay_cung.menh_nam.trang">(tr. {{ batTuData.lay_cung.menh_nam.trang }})</small></span>
          </p>
          <div v-if="napAmPlain" class="bt-thansat-plain" data-test="battu-napam-plain">
            <p><strong>{{ napAmPlain.plain_label }}</strong> ({{ napAmPlain.canonical_name }}) — Thiên nhiên: {{ napAmPlain.tuong_thien_nhien }} · Đời sống 2027: {{ napAmPlain.tuong_doi_song_hien_dai }}</p>
            <p class="bt-ts-cue">{{ napAmPlain.dieu_tiet }} {{ napAmPlain.epistemic_note }}</p>
          </div>
          <p class="tn-narr">
            Nạp âm bốn trụ<template v-if="batTuData.lay_cung.trang_nap_am"> (bảng tr. {{ batTuData.lay_cung.trang_nap_am }})</template>:
            <span v-for="(n, pos, i) in batTuData.lay_cung.nap_am" :key="pos">{{ i ? " · " : "" }}{{ n.can }} {{ n.chi }}: {{ n.ten }}</span>.
          </p>
          <article v-for="k in ['thai_nguyen', 'cung_menh']" :key="k" class="lc-cung">
            <h6>
              {{ k === 'thai_nguyen' ? 'Thai nguyên' : 'Cung mệnh' }}:
              <b>{{ batTuData.lay_cung[k].can }} {{ batTuData.lay_cung[k].chi }}</b> <small>({{ batTuData.lay_cung[k].ten }})</small>
            </h6>
            <p class="ts-nguon">Cách lấy, theo sách: «{{ batTuData.lay_cung[k].cach_lay }}»<template v-if="batTuData.lay_cung[k].trang"> (tr. {{ batTuData.lay_cung[k].trang }})</template></p>
            <p v-if="batTuData.lay_cung[k].loi_cung" class="tn-narr">
              Sách ghi cho cung này: «{{ batTuData.lay_cung[k].loi_cung.cau }}» <small v-if="batTuData.lay_cung[k].loi_cung.trang">(tr. {{ batTuData.lay_cung[k].loi_cung.trang }})</small> <small>Mỗi cung ứng với khoảng một phần mười hai số lá.</small>
            </p>
            <p v-for="c in batTuData.lay_cung[k].loi_sach" :key="c.ma" class="tn-narr">
              «{{ c.cau }}» <small v-if="c.trang">(tr. {{ c.trang }})</small>
              <span class="tn-loi-sach">{{ c.vi_sao }} <small>Khoảng {{ Math.round(c.ty_le) }}% lá số cũng có dấu hiệu này.</small></span>
            </p>
          </article>
          <p class="ts-nguon">{{ batTuData.lay_cung.quy_uoc }}</p>
        </div>
      </template>

      <!-- ── Thần Sát ─────────────────────────────────────────────── -->
      <h4 class="section-h">
        <span class="wiki-link" @click="openConcept('Thần Sát')">Thần Sát</span>
        — sao phụ trong lá số, tra theo sách
      </h4>
      <p v-if="batTuData.than_sat_loi_dan" class="ts-loi-dan">{{ batTuData.than_sat_loi_dan }}</p>
      <div v-if="!batTuData.than_sat.length" class="ts-empty">
        Lá số này không có thần sát nào trong các sao sách có dạy cách tra.
      </div>
      <ul v-else class="than-sat-list">
        <li v-for="s in (batTuData.than_sat_theo_sao || [])" :key="s.ma" class="ts-star" :data-polarity="s.polarity">
          <div class="ts-star-head">
            <strong class="wiki-link" @click="openConcept(s.name)"
              :title="`Xem giải nghĩa sao: ${s.name}`">{{ s.name }}</strong>
            <span class="ts-polarity">{{ s.polarity }}</span>
          </div>
          <div v-if="thanSatPlainMap[s.ma]" class="bt-thansat-plain" data-test="battu-thansat-plain">
            <p><strong>{{ thanSatPlainMap[s.ma].plain_label }}</strong> — Thiên nhiên: {{ thanSatPlainMap[s.ma].tuong_thien_nhien }} · Đời sống 2027: {{ thanSatPlainMap[s.ma].tuong_doi_song_hien_dai }}</p>
            <p class="bt-ts-cue">{{ thanSatPlainMap[s.ma].dieu_tiet }}</p>
          </div>
          <p class="ts-where">
            <span v-for="(v, j) in s.vi_tri" :key="j">
              <template v-if="j"> · </template>trụ {{ v.ten_tru }} ({{ v.thay }}), tra từ {{ v.tra_tu }}
            </span>
          </p>
          <p v-for="(g, j) in [...new Set(s.vi_tri.map(v => v.ghi_them).filter(Boolean))]" :key="'g' + j"
            class="ts-ghi-them">{{ g }}</p>
          <details class="ts-sach">
            <summary>Sách ghi gì<template v-if="s.trang"> · tr. {{ s.trang }}</template></summary>
            <p class="ts-desc">{{ s.loi_sach }}</p>
            <p class="ts-cach-tra"><b>Cách tra:</b> {{ s.cach_tra }}</p>
            <p v-if="s.in_sai" class="ts-cach-tra"><b>Chỗ sách in sai:</b> {{ s.in_sai }}</p>
            <p class="ts-nguon">{{ s.nguon }}</p>
          </details>
        </li>
      </ul>
      <p v-if="batTuData.khong_vong" class="ts-khong-vong">
        Không vong của ngày sinh: <b>{{ batTuData.khong_vong.chi.join(', ') }}</b>
        <small> ({{ batTuData.khong_vong.nguon }})</small>
      </p>

      <!-- ── Các sách gặp nhau ở đâu, nói khác nhau ở đâu, xét trên lá này ───── -->
      <div v-if="filteredDiBietSach.length" class="db-khoi" data-test="cac-sach">
        <h5 class="lg-section-title">📚 Các sách gặp nhau và nói khác nhau ở đâu</h5>
        <p class="tn-narr">
          Trang này tính theo một sách làm chuẩn. Dưới đây là chỗ các sách khác trong thư viện nói giống và nói khác,
          kèm kết quả trên chính lá này nếu theo sách kia. Máy không phân xử bên nào đúng.
        </p>
        <details class="lc-cung">
          <summary>Chỗ các sách cùng nói ({{ filteredDongDangSach.length }})</summary>
          <p v-for="d in filteredDongDangSach" :key="d.y" class="tn-narr">
            <b>{{ d.y }}.</b>
            <span v-for="c in d.cac_cau" :key="c.sach" class="tn-loi-sach">{{ c.sach }}: «{{ c.cau }}»<template v-if="c.trang"> (tr. {{ c.trang }})</template></span>
            <span v-for="(c, ci) in d.noi_khac" :key="c.sach + (c.trang || ci)" class="tn-loi-sach">Nói khác: {{ c.sach }}: «{{ c.cau }}»<template v-if="c.trang"> (tr. {{ c.trang }})</template></span>
          </p>
        </details>
        <details v-for="d in filteredDiBietSach" :key="d.ma" class="lc-cung">
          <summary>Nói khác: {{ d.tieu_de }}</summary>
          <p v-if="d.loi_tac_gia" class="tn-narr">Sách làm chuẩn tự ghi: «{{ d.loi_tac_gia.cau }}» <small v-if="d.loi_tac_gia.trang">(tr. {{ d.loi_tac_gia.trang }})</small></p>
          <p v-for="k in ['sach_chuan', 'sach_khac']" :key="k" class="tn-narr">
            <b>{{ d[k].sach }}</b>: «{{ d[k].cau }}» <small v-if="d[k].trang">(tr. {{ d[k].trang }})</small>
            <span class="tn-loi-sach">{{ d[k].ket_qua }}</span>
          </p>
          <p v-if="d.ghi_chu" class="ts-nguon">{{ d.ghi_chu }}</p>
        </details>
      </div>

      <!-- ── Đại Vận ──────────────────────────────────────────────── -->
      <h4 class="section-h">
        <span class="wiki-link" @click="openConcept('Đại Vận')">Đại Vận</span>
        — chu kỳ 10 năm
      </h4>
      <p class="dv-meta">
        Hướng: <b>{{ batTuData.dai_van.direction_label }}</b> ·
        Tuổi bắt đầu vận: <b>{{ batTuData.dai_van.starting_age }}</b>
        <small v-if="batTuData.dai_van.starting_age_estimation !== 'tiet_khi_3day_rule'">(lấy tạm, vì chưa có giờ sinh)</small>
        <span v-if="batTuData.dai_van.distance_days_to_reference_tiet_khi !== null && batTuData.dai_van.distance_days_to_reference_tiet_khi !== undefined" class="dv-distance">
          · lúc sinh cách tiết {{ batTuData.dai_van.reference_tiet_khi_name || 'lệnh' }}<small v-if="batTuData.dai_van.reference_tiet_khi_date"> ({{ ngayViet(batTuData.dai_van.reference_tiet_khi_date) }})</small>
          {{ String(batTuData.dai_van.distance_days_to_reference_tiet_khi).replace('.', ',') }} ngày
        </span>
        <span v-if="batTuData.dai_van.khoi_van_chinh_xac" class="dv-distance">
          · tính kỹ: {{ batTuData.dai_van.khoi_van_chinh_xac.tuoi }} tuổi {{ batTuData.dai_van.khoi_van_chinh_xac.thang }} tháng
          {{ batTuData.dai_van.khoi_van_chinh_xac.ngay }} ngày, tức vào vận từ {{ ngayViet(batTuData.dai_van.khoi_van_chinh_xac.bat_dau_tu) }}
          <small>({{ batTuData.dai_van.khoi_van_chinh_xac.cach_tinh }})</small>
        </span>
      </p>
      <ol class="dai-van-list">
        <li v-for="c in batTuData.dai_van.cycles" :key="c.cycle_index" class="dv-cycle">
          <div class="dv-age">
            <strong>{{ c.start_age }}-{{ c.end_age }}</strong>
            <small>tuổi</small>
          </div>
          <div class="dv-stembr">
            <span class="dv-stem">{{ c.stem }}</span>
            <span class="dv-branch">{{ c.branch }}</span>
          </div>
          <span class="dv-index">V{{ c.cycle_index }}</span>
          <small v-if="c.stem_plain?.plain_label || c.nap_am_plain?.plain_label" class="dv-note" data-test="battu-daivan-plain">
            {{ [c.stem_plain?.plain_label, c.nap_am_plain?.plain_label].filter(Boolean).join(" · ") }}
          </small>
        </li>
      </ol>
      <p class="dv-note" v-if="batTuData.dai_van.starting_age_note">
        <em>{{ batTuData.dai_van.starting_age_note }}</em>
      </p>
      <p class="ts-hai-cach" v-if="batTuData.dai_van.khoi_van_dem_hai_dau?.narrative" data-test="khoi-van-hai-dau">{{ batTuData.dai_van.khoi_van_dem_hai_dau.narrative }}</p>
      <p class="dv-note" data-test="khoi-van-mcnemar-note">
        <em>Thực chứng hai lối đếm: trên 55 lá sách, đếm trọn giờ khớp 37/55 (67,27%) còn đếm cả hai đầu khớp 48/55 (87,27%, kiểm định đối xứng p = 0,019). Quét năm 2027 (8.760 lượt) có 31,28% chênh đúng 1 tuổi; riêng lối cả hai đầu có 0,94% ca mùa Hạ chạm mốc 11 tuổi.</em>
      </p>

    <!-- ── Hà Lạc results ──────────────────────────────────────────── -->
    <template v-if="haLacData">
      <h4 class="section-h ha-lac-h">
        ⭐ Hà Lạc: hai quẻ Tiên thiên, Hậu thiên
      </h4>
      <p class="ha-lac-intro">
        Trị số Dương (cộng các số lẻ) <b>{{ haLacData.number_pools.tien_raw }}</b>, rút thành mã số {{ haLacData.number_pools.tien_reduced }} ·
        Trị số Âm (cộng các số chẵn) <b>{{ haLacData.number_pools.dia_raw }}</b>, rút thành mã số {{ haLacData.number_pools.dia_reduced }}
        · Năm {{ haLacData.year_stem_polarity }} ({{ haLacData.gender }})<span v-if="haLacData.nguyen">, {{ haLacData.nguyen }}</span>.
        <span class="ts-nguon">Phép lập: hệ quy chiếu Hà Lạc cổ truyền.</span>
      </p>

      <div class="halac-quai-pair">
        <article class="halac-quai" data-which="tien">
          <header>
            <h5>Tiên thiên quái</h5>
            <small>ứng với tiền vận (sáu đại vận đầu)</small>
          </header>
          <div class="halac-quai-body" @click="openHexagram(haLacData.tien_thien_quai.king_wen_index)" title="Mở chi tiết quẻ">
            <HexagramImage :king-wen="haLacData.tien_thien_quai.king_wen_index" :size="80" />
            <div>
              <strong>{{ haLacData.tien_thien_quai.name_vi }}</strong>
              <small>quẻ {{ haLacData.tien_thien_quai.king_wen_index }}</small>
              <p>{{ haLacData.tien_thien_quai.upper_trigram }} trên, {{ haLacData.tien_thien_quai.lower_trigram }} dưới</p>
              <p class="nd-tag">🌟 Nguyên đường: <b>hào {{ haLacData.tien_thien_quai.nguyen_duong_line }}</b></p>
            </div>
          </div>
        </article>

        <div class="halac-arrow">→</div>

        <article class="halac-quai" data-which="hau">
          <header>
            <h5>Hậu thiên quái</h5>
            <small>ứng với hậu vận (sáu đại vận sau)</small>
          </header>
          <div class="halac-quai-body" @click="openHexagram(haLacData.hau_thien_quai.king_wen_index)" title="Mở chi tiết quẻ">
            <HexagramImage :king-wen="haLacData.hau_thien_quai.king_wen_index" :size="80" />
            <div>
              <strong>{{ haLacData.hau_thien_quai.name_vi }}</strong>
              <small>quẻ {{ haLacData.hau_thien_quai.king_wen_index }}</small>
              <p>{{ haLacData.hau_thien_quai.upper_trigram }} trên, {{ haLacData.hau_thien_quai.lower_trigram }} dưới</p>
              <p class="nd-tag">🌟 Nguyên đường: <b>hào {{ haLacData.hau_thien_quai.nguyen_duong_line }}</b></p>
            </div>
          </div>
        </article>
      </div>

      <!-- Hóa công, Nguyên khí, quẻ hỗ: phép tính theo sách, kèm câu sách khi lá có tín hiệu ấy (ADR-0037).
           Ba mục cũ (chấm điểm «mệnh hợp cách», «thời quẻ», «luận giải sâu») đã gỡ khỏi trang ngày 24/12/2026:
           xem docs/design/RA-SOAT-TU-TRU-2026-12-24.md. -->
      <div v-if="haLacData.hoa_cong_nguyen_khi || haLacData.ho_quai_tien" class="halac-tham-nhuan">
        <details v-if="haLacData.hoa_cong_nguyen_khi && !haLacData.hoa_cong_nguyen_khi._error" class="tn-block" open>
          <summary class="tn-summary">
            🌬 <b>Hóa công, Thiên nguyên khí, Địa nguyên khí</b>
            <span class="tn-tag">{{ haLacData.hoa_cong_nguyen_khi.verdict }}</span>
          </summary>
          <ul class="tn-list">
            <li v-for="k in ['hoa_cong', 'thien_nguyen_khi', 'dia_nguyen_khi']" :key="k"
                :class="['tn-item', haLacData.hoa_cong_nguyen_khi[k].present ? 'tn-pos' : 'tn-neutral']">
              <span class="tn-icon">{{ haLacData.hoa_cong_nguyen_khi[k].present ? '✓' : '·' }}</span>
              {{ haLacData.hoa_cong_nguyen_khi[k].narrative }}
              <span v-if="haLacData.hoa_cong_nguyen_khi[k].loi_sach" class="tn-loi-sach">
                Sách: «{{ haLacData.hoa_cong_nguyen_khi[k].loi_sach }}»<template v-if="haLacData.hoa_cong_nguyen_khi[k].trang"> (tr. {{ haLacData.hoa_cong_nguyen_khi[k].trang }})</template>.
                <small>Chừng {{ haLacData.hoa_cong_nguyen_khi[k].ty_le }}% số lá cũng có.</small>
              </span>
            </li>
            <li v-if="haLacData.hoa_cong_nguyen_khi.ca_hai?.loi_sach" class="tn-item tn-pos">
              <span class="tn-icon">✓</span>
              Lá có cả Thiên nguyên khí và Địa nguyên khí.
              <span class="tn-loi-sach">
                Sách: «{{ haLacData.hoa_cong_nguyen_khi.ca_hai.loi_sach }}»<template v-if="haLacData.hoa_cong_nguyen_khi.ca_hai.trang"> (tr. {{ haLacData.hoa_cong_nguyen_khi.ca_hai.trang }})</template>.
                <small>Chừng {{ haLacData.hoa_cong_nguyen_khi.ca_hai.ty_le }}% số lá cũng có.</small>
              </span>
            </li>
          </ul>
          <p class="tn-guard">{{ haLacData.hoa_cong_nguyen_khi.paradigm_guard }}</p>
        </details>

        <details v-if="haLacData.ho_quai_tien || haLacData.ho_quai_hau" class="tn-block">
          <summary class="tn-summary">🌀 <b>Hai quẻ hỗ</b></summary>
          <p v-if="haLacData.ho_quai_tien" class="tn-narr">{{ haLacData.ho_quai_tien.narrative }}</p>
          <p v-if="haLacData.ho_quai_hau" class="tn-narr">{{ haLacData.ho_quai_hau.narrative }}</p>
        </details>
      </div>

      <h4 class="section-h">Mười hai đại vận, cộng {{ haLacData.lifespan_span.total_years }} năm <small class="ts-nguon">(hào dương 9 năm, hào âm 6 năm; phép Hà Lạc cổ truyền)</small></h4>
      <ol class="trajectory">
        <li v-for="stage in orderedDecades" :key="stage.stage_index"
          class="traj-stage"
          :class="{ 'is-nd': stage.is_nguyen_duong, [`is-${stage.hexagram}`]: true, [`pol-${stage.polarity}`]: true }">
          <div class="traj-age">
            <strong>{{ stage.age_start }}-{{ stage.age_end }}</strong>
            <small>tuổi</small>
          </div>
          <div class="traj-info">
            <span class="traj-label">{{ stage.label }}</span>
            <span class="traj-meta">Đại vận thứ {{ stage.stage_index }}<template v-if="stage.is_nguyen_duong"> · hào nguyên đường</template></span>
            <details v-if="stage.loi_hao?.loi_kinh_nay || stage.loi_hao?.loi_kinh" class="bt-plain-classical" data-test="halac-loi-hao">
              <summary>Lời hào Kinh Dịch ({{ stage.loi_hao.quai || "quẻ" }} · hào {{ stage.loi_hao.hao || stage.line_position }})</summary>
              <p v-if="stage.loi_hao.loi_kinh_am"><strong>Âm đọc:</strong> {{ stage.loi_hao.loi_kinh_am }}</p>
              <p><strong>Nghĩa dễ hiểu:</strong> {{ stage.loi_hao.loi_kinh_nay || stage.loi_hao.loi_kinh }}</p>
              <p v-if="safeLoiHaoSource(stage.loi_hao.source)"><small>Nguồn: {{ safeLoiHaoSource(stage.loi_hao.source) }}</small></p>
            </details>
          </div>
        </li>
      </ol>

      <p v-if="haLacData.notes?.length" class="halac-notes-block">
        <b>Vì sao ra các hào này:</b>
        <span v-for="(n, i) in haLacData.notes" :key="i">{{ n.replace(/^rationale:\s*/, '') }} </span>
      </p>

      <p class="halac-interpretation">
        <b>Cách đọc:</b> {{ haLacData.interpretation_hint }}
      </p>

      <RefBlock kind="cite">{{ haLacData.source_ref }}</RefBlock>
    </template>
        </div>
      </details>
    </template>

    <!-- ── Luận Giải Tổng Hợp ──────────────────────────────────────────────
         Synthesizer engine — Thiệu Vĩ Hoa Q1 Chương 1-3 paradigm-tone narrative.
    -->
    <div v-if="batTuData" class="luan-giai-trigger">
      <div class="bt-lg-action-row">
        <button v-if="!luanGiaiData" class="apply-btn lg-trigger-btn"
          @click="loadLuanGiai()" :disabled="luanGiaiLoading">
          {{ luanGiaiLoading ? "Đang ghép bài luận..." : "📜 Bài luận tổng hợp Tứ Trụ" }}
        </button>
        <button
          v-if="canDownloadBaoMenhPdf"
          type="button"
          class="bt-bao-menh-pdf-btn"
          data-test="battu-bao-menh-pdf-btn"
          :disabled="baoMenhPdfLoading"
          @click="handleDownloadBaoMenhPdf"
        >
          {{ baoMenhPdfLoading ? "Đang tạo Báo Mệnh PDF..." : "Tải Báo Mệnh PDF" }}
        </button>
      </div>
      <p
        v-if="canDownloadBaoMenhPdf && hasBirthLocationForPdf"
        class="bt-bao-menh-pdf-location-note"
        data-test="battu-bao-menh-pdf-location-note"
      >
        Lưu ý: Báo Mệnh PDF đã áp giờ mặt trời thật cho Tứ Trụ theo nơi sinh (riêng phần Hà Lạc trong PDF hiện tính theo giờ đồng hồ múi giờ đã chọn).
      </p>
      <p v-if="luanGiaiError" class="status-message error" role="alert">{{ luanGiaiError }}</p>
      <p
        v-if="baoMenhPdfError"
        class="bt-bao-menh-pdf-error"
        role="alert"
        data-test="battu-bao-menh-pdf-error"
      >
        {{ baoMenhPdfError }}
      </p>
    </div>

    <template v-if="luanGiaiData">
      <h4 class="section-h lg-h">📜 Bài luận tổng hợp Tứ Trụ</h4>
      <p class="lg-paradigm">{{ luanGiaiData.paradigm_guard }}</p>

      <!-- Overview -->
      <SafeMd tag="div" class="lg-block lg-overview" :source="luanGiaiData.overview" />

      <!-- Cường độ Nhật Chủ -->
      <div class="lg-block">
        <h5 class="lg-section-title">⚖ Nhật chủ vượng hay nhược</h5>
        <div class="lg-strength-row" :data-tag="luanGiaiData.cuong_do_nhat_chu.tag">
          <span class="lg-tag">{{ luanGiaiData.cuong_do_nhat_chu.label }}</span>
          <small>Phe mình {{ luanGiaiData.cuong_do_nhat_chu.ty_le_phe_minh }}% · mốc của sách 40%</small>
        </div>
        <SafeMd tag="div" :source="luanGiaiData.cuong_do_nhat_chu.narrative" />
      </div>

      <!-- Ngũ Hành Balance -->
      <div class="lg-block">
        <h5 class="lg-section-title">🌳🔥🌍⚒️💧 Ngũ hành theo số độ</h5>
        <SafeMd tag="div" :source="luanGiaiData.ngu_hanh_balance.narrative" />
      </div>

      <!-- Cách Cục -->
      <div v-if="luanGiaiData.cach_cuc_luan.present" class="lg-block lg-cach-cuc">
        <h5 class="lg-section-title">🎴 Cách cục</h5>
        <SafeMd tag="div" :source="luanGiaiData.cach_cuc_luan.narrative" />
      </div>

      <!-- Extreme Pattern (Tòng / Hóa Khí / Five Special) — EDGE CASE -->
      <div v-if="luanGiaiData.extreme_pattern_luan" class="lg-block lg-extreme"
        :data-type="luanGiaiData.extreme_pattern_luan.type">
        <h5 class="lg-section-title">
          {{ luanGiaiData.extreme_pattern_luan.type_label }}
        </h5>
        <SafeMd tag="div" :source="luanGiaiData.extreme_pattern_luan.narrative" />
        <div class="lg-extreme-trio">
          <span class="lg-ext-cell lg-ext-dung">★ Dụng: <b>{{ luanGiaiData.extreme_pattern_luan.dung_than_element.toUpperCase() }}</b></span>
          <span class="lg-ext-cell lg-ext-hy">Hỉ: <b>{{ luanGiaiData.extreme_pattern_luan.hy_than_element.toUpperCase() }}</b></span>
          <span class="lg-ext-cell lg-ext-ky">⚠ Kỵ: <b>{{ luanGiaiData.extreme_pattern_luan.ky_than_element.toUpperCase() }}</b></span>
        </div>
        <small class="lg-ext-conf">{{ luanGiaiData.extreme_pattern_luan.nguon }}. {{ luanGiaiData.extreme_pattern_luan.notes }}</small>
      </div>

      <!-- Dụng Thần -->
      <div class="lg-block lg-dung-than">
        <h5 class="lg-section-title">★ Dụng thần, hỉ thần, kỵ thần</h5>
        <SafeMd tag="div" :source="luanGiaiData.dung_than_luan.narrative" />
      </div>

      <!-- Thập Thần dominant -->
      <div v-if="luanGiaiData.thap_than_pattern.profiles?.length" class="lg-block">
        <h5 class="lg-section-title">🌟 Mười thần lộ trên can: tâm tính và công năng</h5>
        <p class="lg-loi-dan">Sách: {{ luanGiaiData.thap_than_pattern.loi_dan }}</p>
        <article v-for="p in luanGiaiData.thap_than_pattern.profiles" :key="p.name" class="lg-tt-profile">
          <header>
            <strong class="wiki-link" @click="openConcept(p.name)">{{ p.name }}</strong>
            <span class="lg-tt-weight">{{ p.positions.join(", ") }} · {{ Math.round(p.weight) }} độ</span>
          </header>
          <p><b>Sách kê các việc thần này đại biểu</b>: «{{ p.dai_bieu }}»<template v-if="p.trang"> (tr. {{ p.trang }})</template></p>
          <p><b>Tâm tính sách ghi</b>: «{{ p.tich_cuc }}»<template v-if="p.tieu_cuc">; mặt dễ lệch: «{{ p.tieu_cuc }}»</template><template v-if="p.trang"> (tr. {{ p.trang }})</template></p>
          <SafeMd tag="div" class="lg-tt-cong-nang" :source="p.cong_nang" />
          <p v-if="p.pha_thi_lap" class="lg-tt-cong-nang">{{ p.pha_thi_lap }}</p>
        </article>
      </div>

      <!-- Favorable combinations -->
      <div v-if="luanGiaiData.favorable_combinations?.length" class="lg-block lg-favorable">
        <h5 class="lg-section-title">✦ Tổ hợp mười thần sách khen</h5>
        <article v-for="fc in luanGiaiData.favorable_combinations" :key="fc.name" class="lg-fc">
          <strong>✦ {{ fc.name }}</strong>
          <p>{{ fc.narrative }}</p>
        </article>
      </div>

      <!-- Warnings -->
      <div v-if="luanGiaiData.warnings?.length" class="lg-block lg-warnings">
        <h5 class="lg-section-title">⚠ Tổ hợp mười thần sách dặn dè chừng</h5>
        <article v-for="w in luanGiaiData.warnings" :key="w.name" class="lg-warn">
          <strong>⚠ {{ w.name }}</strong>
          <p>{{ w.narrative }}</p>
        </article>
      </div>

      <!-- Trường Sinh -->
      <div class="lg-block">
        <h5 class="lg-section-title">⏳ Vòng trường sinh của can ngày</h5>
        <SafeMd tag="div" :source="luanGiaiData.truong_sinh_luan.narrative" />
      </div>

      <!-- Thần Sát Highlights -->
      <div v-if="luanGiaiData.than_sat_highlights.present" class="lg-block">
        <h5 class="lg-section-title">✨ Thần sát</h5>
        <SafeMd tag="div" :source="luanGiaiData.than_sat_highlights.narrative" />
        <ul class="lg-stars">
          <li v-for="s in luanGiaiData.than_sat_highlights.highlights" :key="s.name"
            :data-polarity="s.polarity">
            <strong class="wiki-link" @click="openConcept(s.name)">{{ s.name }}</strong>
            <span class="lg-star-polarity">({{ s.polarity }})</span>
            <small>tại trụ {{ s.pillar }}</small>
          </li>
        </ul>
      </div>

      <!-- Đại Vận hiện tại -->
      <div class="lg-block lg-dv-current">
        <h5 class="lg-section-title">🌀 Đại vận đang đi</h5>
        <SafeMd tag="div" :source="luanGiaiData.dai_van_current.narrative" />
      </div>

      <!-- Bổ hướng (actionable) -->
      <div class="lg-block lg-bo-huong">
        <h5 class="lg-section-title">🎯 Bổ theo dụng thần</h5>
        <SafeMd tag="div" :source="luanGiaiData.bo_huong.narrative" />
        <div class="lg-bo-grid">
          <article v-for="(rec, key) in luanGiaiData.bo_huong.recommend" :key="key" class="lg-bo-cell"
            :data-role="key">
            <header>
              <strong>{{ key === 'dung' ? '★ Dụng thần' : 'Hỉ thần' }}: {{ rec.element }}</strong>
            </header>
            <div class="lg-bo-cat">
              <small>💼 Nghề</small>
              <span>{{ rec.nghe_nghiep.join(" · ") }}</span>
            </div>
            <div class="lg-bo-cat">
              <small>🎨 Màu</small>
              <span>{{ rec.mau_sac.join(" · ") }}</span>
            </div>
            <div class="lg-bo-cat">
              <small>🧭 Phương</small>
              <span>{{ rec.phuong_vi.join(" · ") }}</span>
            </div>
            <details class="ts-sach">
              <summary>Nguyên văn sách<template v-if="rec.trang"> · tr. {{ rec.trang }}</template></summary>
              <p class="ts-cach-tra">«{{ rec.loi_sach }}»</p>
            </details>
          </article>
        </div>
        <div v-if="luanGiaiData.bo_huong.tranh" class="lg-bo-tranh">
          <strong>Kỵ thần: {{ luanGiaiData.bo_huong.tranh.element }}</strong>.
          Phương sách xếp vào hành này: {{ luanGiaiData.bo_huong.tranh.phuong_vi.join(", ") }};
          màu: {{ luanGiaiData.bo_huong.tranh.mau_sac.join(", ") }}.
        </div>
      </div>

      <template v-if="luanGiaiData.muoi_than_tru">
        <LoiSachList :goi="filterLoiSachGoi(luanGiaiData.muoi_than_tru)" tieu-de="Mười thần ở từng trụ của lá này" />
        <p class="ts-nguon">{{ luanGiaiData.muoi_than_tru.cach_xet }} {{ luanGiaiData.muoi_than_tru.chua_chep }}</p>
      </template>

      <!-- Closing -->
      <template v-if="luanGiaiData.tinh_cach">
        <LoiSachList :goi="filterLoiSachGoi(luanGiaiData.tinh_cach)" tieu-de="Câu của chương «Tính cách» khớp với lá này" />
        <p class="ts-nguon">
          Tác giả mở chương: «{{ luanGiaiData.tinh_cach.loi_mo.cau }}»<template v-if="luanGiaiData.tinh_cach.loi_mo.trang"> (tr. {{ luanGiaiData.tinh_cach.loi_mo.trang }})</template>,
          và dặn ở cuối chương: «{{ luanGiaiData.tinh_cach.loi_dan.cau }}»<template v-if="luanGiaiData.tinh_cach.loi_dan.trang"> (tr. {{ luanGiaiData.tinh_cach.loi_dan.trang }})</template>.
          {{ luanGiaiData.tinh_cach.chua_chep }}
        </p>
      </template>

      <SafeMd tag="div" class="lg-block lg-closing" :source="luanGiaiData.closing" />
    </template>

    <!-- ── Lưu Niên — Năm hiện tại ──────────────────────────────────────────
         Engine luu_nien — phân tích năm + 12 tháng + Đại Vận hiện tại.
    -->
    <div v-if="batTuData" class="luu-nien-trigger">
      <button v-if="!luuNienData" class="apply-btn ln-trigger-btn"
        @click="loadLuuNien" :disabled="luuNienLoading">
        {{ luuNienLoading ? "Đang tính lưu niên..." : "🌀 Lưu niên: năm nay đặt cạnh lá số" }}
      </button>
      <p v-if="luuNienError" class="status-message error" role="alert">{{ luuNienError }}</p>
    </div>

    <template v-if="luuNienData">
      <h4 class="section-h ln-h">
        🌀 Lưu niên {{ luuNienData.target_year }}: năm
        <b class="ln-ganzhi">{{ luuNienData.luu_nien.stem }} {{ luuNienData.luu_nien.branch }}</b>
        đặt cạnh lá số
      </h4>
      <p class="lg-paradigm">{{ luuNienData.paradigm_guard }}</p>

      <!-- Overall verdict header -->
      <div class="lg-block ln-overall" :data-verdict="luuNienData.overall_verdict.verdict">
        <h5 class="lg-section-title">📊 Hành của năm so với dụng thần của lá</h5>
        <div class="ln-verdict-row">
          <span class="ln-verdict-tag">{{ luuNienData.overall_verdict.nhan }}</span>
          <small>Can năm là
            <span class="wiki-link" @click="openConcept(luuNienData.luu_nien.thap_than_vs_dm)">
              {{ luuNienData.luu_nien.thap_than_vs_dm }}
            </span>
            của nhật chủ · can {{ luuNienData.luu_nien.stem_element }}, chi {{ luuNienData.luu_nien.branch_element }}
          </small>
        </div>
        <SafeMd tag="div" :source="luuNienData.overall_verdict.narrative" />
        <p class="ts-hai-cach" v-if="luuNienData.nam_cach_doc_thu_hai" data-test="luu-nien-doc-hai">
          <strong>Theo cách đọc thứ hai</strong> ({{ luuNienData.nam_cach_doc_thu_hai.ten }}):
          {{ luuNienData.nam_cach_doc_thu_hai.narrative }}
          <template v-if="!luuNienData.nam_cach_doc_thu_hai.khac_cach_mot"> Hai cách đọc cho cùng một nhận xét về năm này.</template>
          <template v-if="luuNienData.nam_cach_doc_thu_hai.nam_han_them.length">
            Dấu hiệu «năm hạn» khớp thêm theo cách đọc này:
            <span v-for="x in luuNienData.nam_cach_doc_thu_hai.nam_han_them" :key="x.ma"> «{{ x.cau }}»<template v-if="x.trang"> (tr. {{ x.trang }})</template>. {{ x.vi_sao }}</span>
          </template>
          <template v-if="luuNienData.nam_cach_doc_thu_hai.nam_han_bo.length">
            Có {{ luuNienData.nam_cach_doc_thu_hai.nam_han_bo.length }} dấu hiệu «năm hạn» bên dưới chỉ khớp theo cách đọc thứ nhất.
          </template>
        </p>
      </div>

      <!-- Dấu hiệu «năm hạn» theo sách (tr. 652–657) -->
      <div class="lg-block">
        <h5 class="lg-section-title">📖 Dấu hiệu «năm hạn» sách kê</h5>
        <p>{{ luuNienData.nam_han_ghi_chu }}</p>
        <article v-for="h in filteredNamHan" :key="h.ma" class="lg-warn">
          <strong v-if="h.trang">tr. {{ h.trang }}</strong>
          <strong v-else>Dấu hiệu lưu niên</strong>
          <p>«{{ h.cau }}»</p>
          <p>{{ h.vi_sao }}</p>
        </article>
      </div>

      <!-- Tương tác Lưu Niên vs 4 trụ gốc -->
      <div class="lg-block">
        <h5 class="lg-section-title">⚖ Can chi của năm với bốn trụ</h5>
        <div class="ln-pillars-grid">
          <article v-for="(info, pos) in luuNienData.vs_chart.vs_pillars" :key="pos" class="ln-pillar-cell">
            <header>
              <strong>{{ info.pillar_position_vi }}</strong>
              <small>{{ info.natal_stem }} {{ info.natal_branch }}</small>
            </header>
            <div class="ln-inter-row" :data-polarity="info.stem_interaction.polarity">
              <small>Can</small>
              <span>{{ info.stem_interaction.narrative }}</span>
            </div>
            <div v-for="(ci, i) in info.chi_interactions" :key="i" class="ln-inter-row" :data-polarity="ci.polarity">
              <small>Chi</small>
              <span>{{ ci.narrative }}</span>
            </div>
            <div v-if="!info.chi_interactions.length" class="ln-inter-row" data-polarity="trung">
              <small>Chi</small>
              <span style="opacity:0.5">không lục hợp, xung, hình, hại</span>
            </div>
          </article>
        </div>
        <div v-if="luuNienData.vs_chart.tam_hop_detected.length" class="ln-tam-hop">
          <h6>🌀 Tam hợp, bán hợp với chi năm</h6>
          <p v-for="(th, i) in luuNienData.vs_chart.tam_hop_detected" :key="i">{{ th.narrative }}</p>
        </div>
      </div>

      <!-- Vs Đại Vận hiện tại -->
      <div v-if="luuNienData.vs_dai_van.current_dai_van" class="lg-block ln-vs-dv">
        <h5 class="lg-section-title">🌊 Năm này trong đại vận đang đi</h5>
        <SafeMd tag="div" :source="luuNienData.vs_dai_van.narrative" />
        <p v-if="luuNienData.vs_dai_van.tue_van_plain?.tuong_doi_song_hien_dai" class="dv-note" data-test="battu-tuevan-plain">
          <strong>Nhịp đời thường ({{ luuNienData.vs_dai_van.tue_van_plain.plain_label }}):</strong>
          {{ luuNienData.vs_dai_van.tue_van_plain.tuong_thien_nhien }} · Đời sống 2027: {{ luuNienData.vs_dai_van.tue_van_plain.tuong_doi_song_hien_dai }}.
          {{ luuNienData.vs_dai_van.tue_van_plain.dieu_tiet }}
        </p>
        <p v-if="luuNienData.vs_dai_van.tinh_lam_plain?.dieu_tiet" class="dv-note" data-test="battu-tinhlam-plain">
          <strong>{{ luuNienData.vs_dai_van.tinh_lam_plain.plain_label }}:</strong>
          {{ luuNienData.vs_dai_van.tinh_lam_plain.tuong_doi_song_hien_dai }}.
          {{ luuNienData.vs_dai_van.tinh_lam_plain.dieu_tiet }}
        </p>
      </div>

      <!-- 12 tháng Lưu Nguyệt -->
      <div v-if="luuNienData.luu_nguyet?.length" class="lg-block ln-luu-nguyet">
        <h5 class="lg-section-title">🗓 Mười hai tháng theo tiết khí</h5>
        <p class="ln-month-legend">
          <small>
            ✦ tháng mang hành <b>dụng thần</b> · ⚠ mang hành <b>kỵ thần</b> · ⚖ mang <b>cả hai</b> · · không mang hành nào trong hai
          </small>
        </p>
        <div class="ln-month-grid">
          <article v-for="m in luuNienData.luu_nguyet" :key="m.month_index" class="ln-month-cell"
            :data-verdict="m.verdict">
            <header>
              <strong>Tháng {{ m.month_index }}</strong>
              <small>{{ m.tiet_khi }}</small>
            </header>
            <div class="ln-month-gz">{{ m.stem }} {{ m.branch }}</div>
            <div class="ln-month-tt wiki-link" @click="openConcept(m.thap_than)">{{ m.thap_than }}</div>
            <div class="ln-month-marker" :title="m.nhan">{{ m.short_marker }}</div>
          </article>
        </div>
      </div>

      <!-- Bổ Hướng năm -->
      <div class="lg-block lg-bo-huong ln-bo">
        <h5 class="lg-section-title">🎯 Tháng nào mang hành dụng thần, kỵ thần</h5>
        <SafeMd tag="div" :source="luuNienData.bo_huong_nam.narrative" />
      </div>

      <!-- Closing -->
      <SafeMd tag="div" class="lg-block lg-closing" :source="luuNienData.closing" />
    </template>

    <!-- ── Hôn Nhân ─────────────────────────────────────────────────────────
         Engine hon_nhan — Cung Phối + Tài/Quan stars + thời điểm.
    -->
    <div v-if="batTuData" class="hn-trigger-section">
      <button v-if="!honNhanData" class="apply-btn hn-trigger-btn"
        @click="loadHonNhan" :disabled="honNhanLoading">
        {{ honNhanLoading ? "Đang tính mục hôn nhân..." : "💞 Hôn nhân: cung phối hôn, sao vợ, sao chồng" }}
      </button>
      <p v-if="honNhanError" class="status-message error" role="alert">{{ honNhanError }}</p>
    </div>

    <template v-if="honNhanData">
      <h4 class="section-h hn-h">💞 Hôn nhân: cung phối hôn và sao vợ, sao chồng</h4>
      <p class="lg-paradigm">{{ honNhanData.paradigm_guard }}</p>

      <div class="lg-block hn-cung-phoi">
        <h5 class="lg-section-title">
          🏠 Cung phối hôn:
          <span class="wiki-link" @click="openConcept(honNhanData.cung_phoi.branch)">
            chi ngày {{ honNhanData.cung_phoi.branch }}
          </span>
          ({{ honNhanData.cung_phoi.branch_element }})
        </h5>
        <p>{{ honNhanData.cung_phoi.trait_narrative }}</p>
        <p v-if="honNhanData.cung_phoi?.branch_element_plain?.plain_role && honNhanData.cung_phoi?.branch_element_plain?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-honnhan-cung-plain">
          <b>Đời thường 2027 ({{ honNhanData.cung_phoi.branch_element_plain.plain_role }}):</b> {{ String(honNhanData.cung_phoi.branch_element_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
        </p>
        <div v-if="honNhanData.cung_phoi.tang_can?.length" class="hn-tang-can">
          <small>Can tàng trong chi ngày:</small>
          <span v-for="t in honNhanData.cung_phoi.tang_can" :key="t.stem" class="hn-tang-item">
            {{ t.stem }} (<span class="wiki-link" @click="openConcept(t.thap_than)">{{ t.thap_than }}</span>)
          </span>
        </div>
        <div v-if="honNhanData.cung_phoi.interactions_with_other_pillars?.length" class="hn-interactions">
          <small>Chi ngày với ba chi còn lại:</small>
          <ul>
            <li v-for="(inter, i) in honNhanData.cung_phoi.interactions_with_other_pillars" :key="i">
              {{ inter.narrative }}
            </li>
          </ul>
        </div>
      </div>

      <div class="lg-block hn-partner-star">
        <h5 class="lg-section-title">⭐ {{ honNhanData.gender === "nam" ? "Sao vợ: tài" : "Sao chồng: quan, sát" }}</h5>
        <p class="lg-loi-dan">Sách viết: «{{ honNhanData.partner_star.loi_sach }}»<template v-if="honNhanData.partner_star.trang"> (tr. {{ honNhanData.partner_star.trang }})</template>.</p>
        <div v-if="honNhanData.partner_star.visible_positions?.length" class="hn-star-list">
          <small>Lộ trên can:</small>
          <ul><li v-for="(pos, i) in honNhanData.partner_star.visible_positions" :key="i">{{ pos }}</li></ul>
        </div>
        <div v-if="honNhanData.partner_star.hidden_positions?.length" class="hn-star-list">
          <small>Tàng trong chi:</small>
          <ul><li v-for="(pos, i) in honNhanData.partner_star.hidden_positions" :key="i">{{ pos }}</li></ul>
        </div>
        <p v-if="!honNhanData.partner_star.total_count">Lá không có sao này, cả trên can lẫn trong chi.</p>
        <p v-if="honNhanData.partner_star?.partner_element_plain?.plain_role && honNhanData.partner_star?.partner_element_plain?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-honnhan-star-plain">
          <b>Hành tương ứng đời thường 2027 ({{ honNhanData.partner_star.partner_element_plain.plain_role }}):</b> {{ String(honNhanData.partner_star.partner_element_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
        </p>
      </div>

      <LoiSachList
        :goi="filteredHonNhanLoiSach"
        tieu-de="Câu của chương «Hôn nhân» khớp với lá này" />

      <div v-if="Object.keys(filteredHonNhanSpecialStars).length" class="lg-block">
        <h5 class="lg-section-title">✨ Thần sát liên quan hôn nhân có trong lá</h5>
        <ul class="hn-stars">
          <li v-for="(info, name) in filteredHonNhanSpecialStars" :key="name">
            <strong class="wiki-link" @click="openConcept(name)">{{ name }}</strong>
            <span> ở trụ {{ info.pillar_vi }}. {{ info.description }} <small>({{ info.nguon }})</small></span>
            <div v-if="info?.plain_dual?.plain_label && info?.plain_dual?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-honnhan-special-plain">
              <b>Đời thường 2027 ({{ info.plain_dual.plain_label }}):</b> {{ String(info.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ info.plain_dual.dieu_tiet ? ` ${info.plain_dual.dieu_tiet}` : "" }}
            </div>
          </li>
        </ul>
      </div>

      <div class="lg-block hn-timing">
        <h5 class="lg-section-title">⏳ Vận cưới hỏi theo sách</h5>
        <p>{{ honNhanData.timing_suggestions.narrative }}</p>
        <div v-if="honNhanData.timing_suggestions.favorable_cycles?.length" class="hn-fav-cycles">
          <article v-for="c in honNhanData.timing_suggestions.favorable_cycles" :key="c.cycle_index" class="hn-cycle-cell">
            <header>
              <strong>{{ c.stem }} {{ c.branch }}</strong>
              <small>{{ c.start_age }}–{{ c.end_age }} tuổi</small>
            </header>
            <ul>
              <li v-for="(r, i) in c.reasons" :key="i">{{ r }}</li>
            </ul>
          </article>
        </div>
      </div>

      <details v-if="honNhanData.cho_sach_lech?.length" class="lg-block">
        <summary>Chỗ bản in có vẻ lệch ({{ honNhanData.cho_sach_lech.length }})</summary>
        <p v-for="(l, i) in honNhanData.cho_sach_lech" :key="i">
          <template v-if="l.trang">Tr. {{ l.trang }}, bản in ghi</template><template v-else>Bản in ghi</template> «{{ l.ban_in }}»; nên đọc là «{{ l.nen_doc }}». {{ l.ly_do }}
        </p>
      </details>

      <SafeMd tag="div" class="lg-block lg-closing" :source="honNhanData.closing" />
    </template>

    <!-- ── Sự Nghiệp ──────────────────────────────────────────────────────
         Engine su_nghiep — Cách Cục + Dụng Thần + Thập Thần patterns.
    -->
    <div v-if="batTuData" class="sn-trigger-section">
      <button v-if="!suNghiepData" class="apply-btn sn-trigger-btn"
        @click="loadSuNghiep" :disabled="suNghiepLoading">
        {{ suNghiepLoading ? "Đang tính mục sự nghiệp..." : "💼 Sự nghiệp: nghề theo dụng thần, quan vận" }}
      </button>
      <p v-if="suNghiepError" class="status-message error" role="alert">{{ suNghiepError }}</p>
    </div>

    <template v-if="suNghiepData">
      <h4 class="section-h sn-h">💼 Sự nghiệp: nghề theo hành của dụng thần, mười thần lộ trên can</h4>
      <p class="lg-paradigm">{{ suNghiepData.paradigm_guard }}</p>

      <div class="lg-block sn-rec">
        <h5 class="lg-section-title">🎯 Nghề và phương theo hành của dụng thần, hỉ thần</h5>
        <p>{{ suNghiepData.recommendations.narrative }}</p>
        <article v-for="n in suNghiepData.nghe_theo_hanh" :key="n.vai" class="sn-rec-cell"
          :data-role="n.vai === 'dụng thần' ? 'dung' : 'hy'">
          <header><strong>{{ n.name }}</strong></header>
          <p>{{ n.narrative }}</p>
          <p v-if="n.plain_dual?.plain_role && n.plain_dual?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-sunghiep-plain">
            <b>Đời thường 2027 ({{ n.plain_dual.plain_role }}):</b> {{ String(n.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
          </p>
        </article>
        <p v-if="suNghiepData.avoid.narrative" class="lg-loi-dan">{{ suNghiepData.avoid.narrative }}</p>
        <div class="ts-hai-cach" v-if="suNghiepData.nghe_cach_doc_thu_hai" data-test="su-nghiep-doc-hai">
          <strong>Theo cách đọc thứ hai</strong> ({{ suNghiepData.nghe_cach_doc_thu_hai.ten }}):
          <template v-if="suNghiepData.nghe_cach_doc_thu_hai.trung_dung_than">dụng thần vẫn là hành ấy, nghề và phương không đổi.</template>
          <template v-else>
            dụng thần là hành {{ suNghiepData.nghe_cach_doc_thu_hai.by_dung_than.element }}.
            {{ suNghiepData.nghe_cach_doc_thu_hai.by_dung_than.narrative }}
            <template v-if="suNghiepData.nghe_cach_doc_thu_hai.from_ky_than">
              Kỵ thần khi ấy là hành {{ suNghiepData.nghe_cach_doc_thu_hai.from_ky_than.element }}.
            </template>
          </template>
        </div>
        <p class="ts-hai-cach" v-if="suNghiepData.nghe_theo_dieu_hau" data-test="su-nghiep-dieu-hau">
          <strong>Theo bảng điều hầu</strong><template v-if="suNghiepData.nghe_theo_dieu_hau.trang_bang"> (tr. {{ suNghiepData.nghe_theo_dieu_hau.trang_bang }})</template>: can bảng ghi trước nhất là
          {{ suNghiepData.nghe_theo_dieu_hau.can_dau }}, hành {{ suNghiepData.nghe_theo_dieu_hau.element }}, khác với các hành ở trên.
          {{ suNghiepData.nghe_theo_dieu_hau.narrative }}
        </p>
        <p>{{ suNghiepData.cach_cuc_summary.narrative }}</p>
      </div>

      <div v-if="suNghiepData.dominant_thap_than_styles?.length" class="lg-block">
        <h5 class="lg-section-title">🔟 Mười thần lộ trên can và việc sách nói chúng đại biểu</h5>
        <p v-if="suNghiepData.loi_dan_muoi_than" class="lg-loi-dan">{{ suNghiepData.loi_dan_muoi_than }}</p>
        <ul>
          <li v-for="d in suNghiepData.dominant_thap_than_styles" :key="d.name">
            <strong class="wiki-link" @click="openConcept(d.name)">{{ d.name }}</strong>: {{ d.narrative }}
          </li>
        </ul>
      </div>

      <LoiSachList :goi="filterLoiSachGoi(suNghiepData)" tieu-de="Câu của chương «Quan vận» khớp với lá này" />
      <LoiSachList v-if="suNghiepData.cong_danh" :goi="filterLoiSachGoi(suNghiepData.cong_danh)"
        tieu-de="Câu của chương «Công danh» (học tập, thi cử, danh tiếng) khớp với lá này" data-test="cong-danh" />

      <div v-if="suNghiepData.timing_by_dai_van?.length" class="lg-block sn-timing">
        <h5 class="lg-section-title">⏳ Đại vận mang hành gì</h5>
        <p>{{ suNghiepData.loi_van.narrative }}</p>
        <div class="hn-fav-cycles">
          <article v-for="c in suNghiepData.timing_by_dai_van" :key="c.cycle_index" class="hn-cycle-cell">
            <header>
              <strong>{{ c.stem }} {{ c.branch }}</strong>
              <small>{{ c.start_age }}–{{ c.end_age }} tuổi · can {{ c.stem_element }}, chi {{ c.branch_element }}</small>
            </header>
            <ul v-if="c.reasons.length">
              <li v-for="(r, i) in c.reasons" :key="i">{{ r }}</li>
            </ul>
            <ul v-else><li>không trùng hành nào đang xét</li></ul>
          </article>
        </div>
      </div>

      <SafeMd tag="div" class="lg-block lg-closing" :source="suNghiepData.closing" />
    </template>

    <!-- ── Tài Vận ──────────────────────────────────────────────────────────
         Engine tai_van — Tài tinh + DM balance + 6 patterns + Đại Vận tài.
    -->
    <div v-if="batTuData" class="tv-trigger-section">
      <button v-if="!taiVanData" class="apply-btn tv-trigger-btn"
        @click="loadTaiVan" :disabled="taiVanLoading">
        {{ taiVanLoading ? "Đang tính mục tài vận..." : "💰 Tài vận: tài trong lá và trong đại vận" }}
      </button>
      <p v-if="taiVanError" class="status-message error" role="alert">{{ taiVanError }}</p>
    </div>

    <template v-if="taiVanData">
      <h4 class="section-h tv-h">💰 Tài vận: tài đứng ở đâu, nhật chủ có đủ sức với tài không</h4>
      <p class="lg-paradigm">{{ taiVanData.paradigm_guard }}</p>

      <div class="lg-block">
        <h5 class="lg-section-title">🗺 Tài trong lá</h5>
        <p>{{ taiVanData.tai_map.narrative }}</p>
        <div class="tv-map-row">
          <span class="tv-map-stat"><b>Chính tài</b>: {{ taiVanData.tai_map.total_chinh_tai }}</span>
          <span class="tv-map-stat"><b>Thiên tài</b>: {{ taiVanData.tai_map.total_thien_tai }}</span>
        </div>
        <p v-if="taiVanData.tai_map?.hanh_tai_plain?.plain_role && taiVanData.tai_map?.hanh_tai_plain?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-taivan-plain">
          <b>Hành Tài đời thường 2027 ({{ taiVanData.tai_map.hanh_tai_plain.plain_role }}):</b> {{ String(taiVanData.tai_map.hanh_tai_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
        </p>
      </div>

      <div class="lg-block">
        <h5 class="lg-section-title">⚖ Nhật chủ so với tài</h5>
        <p>{{ taiVanData.dm_tai_balance.narrative }}</p>
      </div>

      <LoiSachList :goi="filterLoiSachGoi(taiVanData)" tieu-de="Câu của chương «Tài vận» khớp với lá này" />

      <div v-if="taiVanData.dai_van_tai_timing?.length" class="lg-block tv-timing">
        <h5 class="lg-section-title">⏳ Đại vận mang hành gì</h5>
        <p>{{ taiVanData.loi_van.narrative }}</p>
        <div class="hn-fav-cycles">
          <article v-for="c in taiVanData.dai_van_tai_timing" :key="c.cycle_index" class="hn-cycle-cell">
            <header>
              <strong>{{ c.stem }} {{ c.branch }}</strong>
              <small>{{ c.start_age }}–{{ c.end_age }} tuổi · can {{ c.stem_element }}, chi {{ c.branch_element }}</small>
            </header>
            <ul v-if="c.reasons.length">
              <li v-for="(r, i) in c.reasons" :key="i">{{ r }}</li>
            </ul>
            <ul v-else><li>không trùng hành nào đang xét</li></ul>
          </article>
        </div>
      </div>

      <SafeMd tag="div" class="lg-block lg-closing" :source="taiVanData.closing" />
    </template>

    <!-- ── Sức Khỏe (Trung y cross-ref) ─────────────────────────────────────
         Engine suc_khoe — ngũ hành thừa/thiếu → tạng phủ + diet + lifestyle.
    -->
    <div v-if="batTuData" class="sk-trigger-section">
      <button v-if="!sucKhoeData" class="apply-btn sk-trigger-btn"
        @click="loadSucKhoe" :disabled="sucKhoeLoading">
        {{ sucKhoeLoading ? "Đang tính mục sức khỏe..." : "❤️‍🩹 Sức khỏe: ngũ hành và tạng phủ" }}
      </button>
      <p v-if="sucKhoeError" class="status-message error" role="alert">{{ sucKhoeError }}</p>
    </div>

    <template v-if="sucKhoeData">
      <h4 class="section-h sk-h">❤️‍🩹 Sức khỏe: ngũ hành của lá và tạng phủ sách xếp</h4>
      <p class="lg-paradigm">{{ sucKhoeData.paradigm_guard }}</p>

      <div class="lg-block">
        <h5 class="lg-section-title">📊 Số độ từng hành và tạng phủ ứng với nó</h5>
        <p>{{ sucKhoeData.imbalance.narrative }}</p>
        <table class="sk-table">
          <thead><tr><th>Hành</th><th>Số độ</th><th>Phần</th><th>Tạng phủ tương ứng</th></tr></thead>
          <tbody>
            <tr v-for="h in sucKhoeData.ngu_hanh_table" :key="h.element">
              <td><b>{{ h.element }}</b><small v-if="h.vai"> ({{ h.vai }})</small></td>
              <td>{{ h.do }}</td>
              <td>{{ h.ty_le }}%</td>
              <td>{{ h.loi_sach }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="lg-block">
        <h5 class="lg-section-title">🫀 Hai hành lệch nhất của lá</h5>
        <article v-for="w in sucKhoeData.tang_phu_warnings" :key="w.element" class="lg-warn">
          <strong>{{ w.name }}</strong>
          <p>{{ w.narrative }}</p>
          <p v-if="w.plain_dual?.plain_role && w.plain_dual?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-suckhoe-plain">
            <b>Nhịp cân bằng 2027 ({{ w.plain_dual.plain_role }}):</b> {{ String(w.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
          </p>
        </article>
        <p>{{ sucKhoeData.constitution.narrative }}</p>
        <p v-if="sucKhoeData.constitution?.plain_dual?.plain_role && sucKhoeData.constitution?.plain_dual?.tuong_doi_song_hien_dai" class="lg-paradigm" data-test="battu-suckhoe-const-plain">
          <b>Thể chất đời thường 2027 ({{ sucKhoeData.constitution.plain_dual.plain_role }}):</b> {{ String(sucKhoeData.constitution.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.
        </p>
      </div>

      <LoiSachList :goi="filterLoiSachGoi(sucKhoeData)" tieu-de="Câu của chương «Bệnh tật» khớp với lá này" />

      <SafeMd tag="div" class="lg-block lg-closing" :source="sucKhoeData.closing" />
    </template>

    <!-- ── Lục thân: cha mẹ, anh chị em, con cái (chương 12, 14, 16) ───────────────── -->
    <div v-if="batTuData" class="sk-trigger-section">
      <button v-if="!lucThanData" class="apply-btn lt-trigger-btn"
        @click="loadLucThan" :disabled="lucThanLoading">
        {{ lucThanLoading ? "Đang dò câu sách..." : "👪 Lục thân: cha mẹ, ông cha, anh chị em, con cái" }}
      </button>
      <p v-if="lucThanError" class="status-message error" role="alert">{{ lucThanError }}</p>
    </div>

    <template v-if="lucThanData">
      <h4 class="section-h sk-h">👪 Lục thân: cha mẹ, ông cha, anh chị em, con cái</h4>
      <p class="lg-paradigm">{{ lucThanData.paradigm_guard }}</p>

      <div class="lg-block">
        <h5 class="lg-section-title">🏛 Bốn trụ là bốn cung</h5>
        <p>Sách viết: «{{ lucThanData.loi_bon_cung.cau }}»<template v-if="lucThanData.loi_bon_cung.trang"> (tr. {{ lucThanData.loi_bon_cung.trang }})</template>.</p>
        <p class="ts-hai-cach" v-if="lucThanData.loi_bon_cung_nhap_mon" data-test="bon-cung-nhap-mon">{{ lucThanData.loi_bon_cung_nhap_mon.narrative }}</p>
        <ul class="hn-stars">
          <li v-for="c in lucThanData.pillar_overview" :key="c.pillar">
            <b>{{ c.label }}</b> ({{ c.stem }} {{ c.branch }}): {{ c.represents.join(", ") }}
            <small v-if="c.plain_dual?.plain_label && c.plain_dual?.tuong_doi_song_hien_dai" class="dv-note" data-test="battu-boncung-plain"> — {{ c.plain_dual.plain_label }}: {{ c.plain_dual.tuong_doi_song_hien_dai }}</small>
          </li>
        </ul>
      </div>

      <div class="lg-block">
        <h5 class="lg-section-title">⭐ Sao của từng người thân đứng ở đâu trong lá</h5>
        <template v-for="r in lucThanData.relations" :key="r.name">
          <SafeMd tag="div" :source="r.narrative" />
          <p v-if="r.plain_dual?.plain_label && r.plain_dual?.tuong_doi_song_hien_dai" class="dv-note" data-test="battu-lucthan-plain">
            <strong>{{ r.plain_dual.plain_label }}{{ r.plain_dual.classical_name ? ` (${r.plain_dual.classical_name})` : "" }}:</strong>
            {{ r.plain_dual.tuong_thien_nhien ? `${r.plain_dual.tuong_thien_nhien} · ` : "" }}Đời sống 2027: {{ String(r.plain_dual.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}.{{ r.plain_dual.dieu_tiet ? ` ${r.plain_dual.dieu_tiet}` : "" }}
          </p>
        </template>
      </div>

      <LoiSachList :goi="filterLoiSachGoi(lucThanData.cha_me)" tieu-de="Câu của chương «Cha mẹ» khớp với lá này" />
      <LoiSachList :goi="filterLoiSachGoi(lucThanData.to_nghiep)" tieu-de="Câu của chương «Tổ nghiệp của ông cha» khớp với lá này" />
      <p class="ts-nguon">
        Tác giả mở chương ấy bằng câu: «{{ lucThanData.loi_mo_to_nghiep.cau }}»<template v-if="lucThanData.loi_mo_to_nghiep.trang"> (tr. {{ lucThanData.loi_mo_to_nghiep.trang }})</template>.
        Các câu trên nói về đời ông cha và chuyện ở hay rời quê, không nói về người xem.
      </p>
      <LoiSachList :goi="filterLoiSachGoi(lucThanData.anh_em)" tieu-de="Câu của chương «Anh chị em» khớp với lá này" />
      <LoiSachList :goi="filterLoiSachGoi(lucThanData.con_cai)" tieu-de="Câu của chương «Con cái» khớp với lá này" />

      <p class="ts-nguon">{{ lucThanData.chua_doi_chieu }}</p>
      <SafeMd tag="div" class="lg-block lg-closing" :source="lucThanData.closing" />
    </template>

    <!-- ── Bát Tự Hà Lạc Luận Giải ─────────────────────────────────────────
         Engine ha_lac/luan_giai — Tiên + Hậu thiên + 12 hào trajectory.
    -->
    <div v-if="batTuData" class="hl-trigger-section">
      <button v-if="!haLacLuanData" class="apply-btn hl-trigger-btn"
        @click="loadHaLacLuan" :disabled="haLacLuanLoading">
        {{ haLacLuanLoading ? "Đang luận giải Hà Lạc..." : "🪷 Hà Lạc: hai quẻ và mười hai đại vận" }}
      </button>
      <p v-if="haLacLuanError" class="status-message error" role="alert">{{ haLacLuanError }}</p>
    </div>

    <template v-if="haLacLuanData">
      <h4 class="section-h hl-h">🪷 Hà Lạc: hai quẻ và mười hai đại vận</h4>
      <p class="lg-paradigm">{{ haLacLuanData.paradigm_guard }}</p>

      <!-- Overview -->
      <SafeMd tag="div" class="lg-block lg-overview" :source="haLacLuanData.overview" />

      <!-- Tiên thiên + Hậu thiên — 2 cột -->
      <div class="hl-quai-grid">
        <article class="hl-quai-cell hl-tien">
          <header>
            <h5>🌒 {{ haLacLuanData.tien_thien_luan.role }}</h5>
            <strong>{{ haLacLuanData.tien_thien_luan.name_vi }}</strong>
            <small>quẻ {{ haLacLuanData.tien_thien_luan.king_wen }}</small>
          </header>
          <div class="hl-quai-trigrams">
            <span class="wiki-link" @click="openConcept(haLacLuanData.tien_thien_luan.upper_trigram)">
              {{ haLacLuanData.tien_thien_luan.upper_trigram }}
            </span>
            <small>({{ haLacLuanData.tien_thien_luan.upper_element }})</small>
            <span class="hl-trigram-sep">/</span>
            <span class="wiki-link" @click="openConcept(haLacLuanData.tien_thien_luan.lower_trigram)">
              {{ haLacLuanData.tien_thien_luan.lower_trigram }}
            </span>
            <small>({{ haLacLuanData.tien_thien_luan.lower_element }})</small>
          </div>
          <div class="hl-nd">
            🌟 <b>Nguyên Đường</b>: hào {{ haLacLuanData.tien_thien_luan.nguyen_duong_line }}
            <small>{{ haLacLuanData.tien_thien_luan.nguyen_duong_phase }}</small>
          </div>
        </article>
        <article class="hl-quai-cell hl-hau">
          <header>
            <h5>☀ {{ haLacLuanData.hau_thien_luan.role }}</h5>
            <strong>{{ haLacLuanData.hau_thien_luan.name_vi }}</strong>
            <small>quẻ {{ haLacLuanData.hau_thien_luan.king_wen }}</small>
          </header>
          <div class="hl-quai-trigrams">
            <span class="wiki-link" @click="openConcept(haLacLuanData.hau_thien_luan.upper_trigram)">
              {{ haLacLuanData.hau_thien_luan.upper_trigram }}
            </span>
            <small>({{ haLacLuanData.hau_thien_luan.upper_element }})</small>
            <span class="hl-trigram-sep">/</span>
            <span class="wiki-link" @click="openConcept(haLacLuanData.hau_thien_luan.lower_trigram)">
              {{ haLacLuanData.hau_thien_luan.lower_trigram }}
            </span>
            <small>({{ haLacLuanData.hau_thien_luan.lower_element }})</small>
          </div>
          <div class="hl-nd">
            🌟 <b>Nguyên Đường</b>: hào {{ haLacLuanData.hau_thien_luan.nguyen_duong_line }}
            <small>{{ haLacLuanData.hau_thien_luan.nguyen_duong_phase }}</small>
          </div>
        </article>
      </div>

      <!-- Comparison -->
      <!-- Quỹ đạo 12 hào -->
      <div class="lg-block hl-trajectory">
        <h5 class="lg-section-title">🌀 Mười hai đại vận ({{ haLacLuanData.lifespan.total_years }} năm)</h5>
        <p>{{ haLacLuanData.trajectory_luan.summary_narrative }}</p>
        <SafeMd
          v-if="haLacLuanData.trajectory_luan.current"
          tag="div"
          class="hl-current-line"
          :source="haLacLuanData.trajectory_luan.current_narrative"
        />
        <ol class="hl-stages">
          <li v-for="s in haLacLuanData.trajectory_luan.stages" :key="s.stage_index"
            :data-hexagram="s.hexagram"
            :data-polarity="s.polarity"
            :class="{ 'is-nd': s.is_nguyen_duong, 'is-current': s.is_current }">
            <span class="hl-stage-marker">{{ s.is_current ? '★' : (s.is_nguyen_duong ? '●' : '·') }}</span>
            <span class="hl-stage-meta">
              Chặng {{ s.stage_index }} · {{ s.hexagram === 'tien' ? 'Tiên thiên' : 'Hậu thiên' }} hào {{ s.line_position }}
              · hào {{ s.polarity === 'yang' ? 'dương' : 'âm' }}, {{ s.years_span }} năm
              · tuổi {{ s.age_start }}-{{ s.age_end }}
            </span>
          </li>
        </ol>
      </div>

      <!-- Bổ hướng giai đoạn -->
      <div class="lg-block lg-bo-huong hl-bo">
        <h5 class="lg-section-title">🎯 Đại vận đang đi</h5>
        <SafeMd tag="div" :source="haLacLuanData.bo_huong_stage" />
        <template v-if="haLacLuanData.trajectory_luan.van_nam">
          <p class="tn-narr">
            Các quẻ năm của đại vận này. Sách viết: «{{ haLacLuanData.trajectory_luan.van_nam.loi_van_nam.cau }}»
            <template v-if="haLacLuanData.trajectory_luan.van_nam.loi_van_nam.trang">(tr. {{ haLacLuanData.trajectory_luan.van_nam.loi_van_nam.trang }})</template>
          </p>
          <table class="sk-table vn-bang">
            <thead><tr><th>Tuổi</th><th>Năm âm lịch</th><th>Quẻ năm</th><th>Hào chủ mệnh</th></tr></thead>
            <tbody>
              <tr v-for="n in haLacLuanData.trajectory_luan.van_nam.cac_nam" :key="n.tuoi"
                :class="{ 'vn-nam-nay': n.tuoi === haLacLuanData.trajectory_luan.van_nam.nam_nay.tuoi }">
                <td>{{ n.tuoi }}</td><td>{{ n.nam }}</td><td>{{ n.que }}</td><td>hào {{ n.hao_chu }}</td>
              </tr>
            </tbody>
          </table>
          <p class="tn-narr">
            Năm {{ haLacLuanData.trajectory_luan.van_nam.nam_nay.nam }} (quẻ {{ haLacLuanData.trajectory_luan.van_nam.nam_nay.que }}),
            các quẻ tháng: <span v-for="(t, i) in haLacLuanData.trajectory_luan.van_nam.van_thang" :key="t.hao">{{ i ? " · " : "" }}tháng {{ t.thang[0] }} và {{ t.thang[1] }}: {{ t.que }}</span>.
            Sách viết: «{{ haLacLuanData.trajectory_luan.van_nam.loi_van_thang.cau }}»<template v-if="haLacLuanData.trajectory_luan.van_nam.loi_van_thang.trang"> (tr. {{ haLacLuanData.trajectory_luan.van_nam.loi_van_thang.trang }})</template>
          </p>
          <p class="ts-nguon">{{ haLacLuanData.trajectory_luan.van_nam.ghi_chu }}</p>
        </template>
      </div>

      <!-- Closing -->
      <SafeMd tag="div" class="lg-block lg-closing" :source="haLacLuanData.closing" />
    </template>

    <!-- Citation + paradigm footer -->
    <template v-if="batTuData">
      <RefBlock kind="cite">
        Tổng hợp theo hệ quy chiếu Tứ Trụ &amp; Hà Lạc cổ truyền, đối chiếu các nguyên lý nền tảng
        (Tử Bình, Trích Thiên Tủy, Kinh Dịch).
      </RefBlock>
      <RefBlock kind="note">
        🪷 <em>Những mặt thiếu khuyết trong Tứ trụ có thể được nhận diện để điều tiết lối sống cân bằng,
        hài hòa hơn.</em>
      </RefBlock>
    </template>

    <div class="bt-pdf-box" aria-label="Ấn phẩm PDF Bát Tự và Trạch Nhật">
      <p class="bt-pdf-note">
        Ấn phẩm PDF phạm vi công cộng (tải trực tiếp từ Thư viện phục chế):
      </p>
      <div class="bt-pdf-quicklinks">
        <a
          href="/api/library/restored-books/bat-tu-thuc-chung-tong-hop/export-pdf"
          target="_blank"
          rel="noopener noreferrer"
        >PDF: Bát Tự Thực Chứng — Tổng Tập</a>
        <a
          href="/api/library/restored-books/trach-nhat-xong-dat-tet-2027/export-pdf"
          target="_blank"
          rel="noopener noreferrer"
        >PDF: Trạch Nhật &amp; Xông Đất Tết 2027</a>
      </div>
    </div>

    <!-- 📅 Chọn ngày tốt — Bát Tự + Mai Hoa + Hoàng Đạo -->
    <div class="bt-auspicious-section">
      <hr class="bt-divider" />
      <AuspiciousDayPanel />
    </div>

    <!-- Tìm lại giờ sinh (ADR-0033). Chọn một giờ thì sang trang đầu, điền sẵn vào ô ngày sinh. -->
    <div v-if="showHourQuiz" class="bt-modal-backdrop" @click.self="showHourQuiz = false">
      <div class="bt-modal">
        <button class="bt-modal-close" aria-label="Đóng" @click="showHourQuiz = false">✕</button>
        <TimGioSinh :ngay="(inputBirth || '').slice(0, 10)" :gioi="inputGender" @chon="showHourQuiz = false" />
      </div>
    </div>

    <!-- Quét 12 canh giờ khi khách không rõ giờ sinh — KHÔNG bịa mặc định 12:00 Ngọ. -->
    <div v-if="showNoHourModal" class="bt-modal-backdrop" @click.self="showNoHourModal = false">
      <div class="bt-modal bt-no-hour-modal" role="dialog" aria-modal="true" aria-label="Lõi bất biến 12 canh giờ">
        <button class="bt-modal-close" aria-label="Đóng" @click="showNoHourModal = false">✕</button>
        <h4 class="nh-title">Không rõ giờ sinh — Lõi bất biến 12 canh giờ</h4>
        <p class="nh-desc">
          Hệ thống quét đủ 12 canh giờ (Tý đến Hợi) của ngày sinh để tách phần chắc chắn đúng và phần biến đổi theo giờ, không tự gán 12:00 Ngọ.
        </p>
        <div class="nh-controls">
          <ONgaySinh
            :modelValue="noHourDate"
            :allowUnknownHour="true"
            :birthHourUnknown="noHourUnknown"
            @update:modelValue="onNoHourModelUpdate"
            @update:birthHourUnknown="noHourUnknown = $event"
            @ngay="onNoHourDate"
          />
          <label class="nh-gender">
            <span>Giới tính</span>
            <select v-model="noHourGender">
              <option value="nam">Nam</option>
              <option value="nữ">Nữ</option>
            </select>
          </label>
          <button class="apply-btn" type="button" data-test="btn-quet-12-canh" :disabled="noHourLoading" @click="runNoHourScan">
            {{ noHourLoading ? "Đang quét 12 canh…" : "Quét 12 canh giờ" }}
          </button>
        </div>
        <p v-if="!noHourUnknown" class="nh-note-sm">Đã chọn giờ cụ thể — hệ thống vẫn quét trọn 12 canh giờ của ngày này để bạn đối chiếu đầy đủ.</p>
        <p v-if="noHourError" class="status-message error" role="alert">{{ noHourError }}</p>
        <div v-if="noHourData" class="nh-result" data-test="nh-result">
          <p class="nh-warn" role="note">{{ noHourData.naive_noon_warning }}</p>
          <div class="nh-grid">
            <div class="nh-card">
              <b>Trụ Năm</b>
              <span>{{ (noHourData.invariant_pillars?.year?.values || []).join(" / ") }}</span>
              <small v-if="noHourData.invariant_pillars?.year?.lap_xuan_transition_in_day" class="nh-alert">Rơi đúng ngày Lập Xuân</small>
              <small v-if="noHourData.invariant_pillars?.year_nap_am_hanh_plain?.some((p) => p?.label_vi && p?.plain_role)" data-test="battu-nh-year-plain">
                {{ noHourData.invariant_pillars.year_nap_am_hanh_plain.map((p) => p?.label_vi && p?.plain_role ? `${p.label_vi}: ${p.plain_role}` : "").filter(Boolean).join(" · ") }}
              </small>
            </div>
            <div class="nh-card">
              <b>Trụ Tháng</b>
              <span>{{ (noHourData.invariant_pillars?.month?.values || []).join(" / ") }}</span>
              <small v-if="noHourData.invariant_pillars?.month?.exact_jie_transition_in_day" class="nh-alert">Rơi đúng ngày giao tiết khí</small>
            </div>
            <div class="nh-card">
              <b>Trụ Ngày</b>
              <span>{{ (noHourData.invariant_pillars?.day?.values || []).join(" / ") }}</span>
              <small v-if="noHourData.invariant_pillars?.day_nap_am_hanh_plain?.some((p) => p?.label_vi && p?.plain_role)" data-test="battu-nh-day-plain">
                {{ noHourData.invariant_pillars.day_nap_am_hanh_plain.map((p) => p?.label_vi && p?.plain_role ? `${p.label_vi}: ${p.plain_role}` : "").filter(Boolean).join(" · ") }}
              </small>
            </div>
            <div class="nh-card">
              <b>Dụng thần phổ biến</b>
              <span>{{ noHourData.dung_than_distribution?.modal_element }} ({{ Math.round((noHourData.dung_than_distribution?.modal_share || 0) * 100) }}%)</span>
              <small>Độ bất định: {{ noHourData.dung_than_distribution?.entropy_bits }} bit</small>
            </div>
            <div class="nh-card">
              <b>Vượng / Nhược</b>
              <span>{{ noHourData.vuong_nhuoc_distribution?.modal_tag }} ({{ Math.round((noHourData.vuong_nhuoc_distribution?.modal_share || 0) * 100) }}%)</span>
              <small>Độ bất định: {{ noHourData.vuong_nhuoc_distribution?.entropy_bits }} bit</small>
            </div>
            <div v-if="noHourData.ha_lac_distribution" class="nh-card">
              <b>Tiên Thiên Hà Lạc</b>
              <span>{{ noHourData.ha_lac_distribution.tien_thien_quai?.modal_value }} ({{ noHourData.ha_lac_distribution.tien_thien_quai?.n_unique }} quẻ khác nhau)</span>
              <small>Độ bất định: {{ noHourData.ha_lac_distribution.tien_thien_quai?.entropy_bits }} bit</small>
            </div>
          </div>
          <div class="nh-table-wrap">
            <table class="nh-table">
              <thead>
                <tr>
                  <th>Canh</th>
                  <th>Trụ Giờ</th>
                  <th>Vượng/Nhược</th>
                  <th>Dụng thần</th>
                  <th v-if="noHourData.ha_lac_distribution">Tiên Thiên</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="row in noHourData.hourly_details" :key="row.chi_gio">
                  <td>
                    <b>{{ row.chi_gio }}</b>
                    <div v-if="row.chi_gio_plain?.tuong_doi_song_hien_dai" data-test="battu-nh-plain"><small>{{ row.chi_gio_plain.clock_range ? `${row.chi_gio_plain.clock_range} · ` : "" }}{{ String(row.chi_gio_plain.tuong_doi_song_hien_dai).replace(/\.+$/, "") }}</small></div>
                  </td>
                  <td>{{ row.hour_pillar }}</td>
                  <td>{{ row.strength_tag }}</td>
                  <td>{{ row.dung_than_element }}</td>
                  <td v-if="noHourData.ha_lac_distribution">{{ row.tien_thien_quai }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-if="noHourData.hourly_details?.some((r) => r?.chi_gio_plain?.medical_disclaimer_vi)" class="nh-note-sm" data-test="battu-nh-medical-guard">
            {{ noHourData.hourly_details.find((r) => r?.chi_gio_plain?.medical_disclaimer_vi).chi_gio_plain.medical_disclaimer_vi }}
          </p>
        </div>
      </div>
    </div>

    <HexagramDetailModal
      v-if="openSlug"
      :slug="openSlug"
      @close="closeHexagram"
    />
  </section>
</template>

<style scoped>
.bt-panel { display: flex; flex-direction: column; gap: 14px; }
small { font-size: 12px; }

.sn-h { color: var(--read-heading); margin-top: 24px; border-top: 1px solid var(--read-border); padding-top: 16px; }

.bt-note {
  font-size: calc(15px * var(--reading-scale));
  color: var(--read-text-soft);
  border-left: 3px solid var(--read-han);
  padding-left: 12px;
  margin: 0;
  line-height: 1.7;
}
.bt-note b { color: var(--read-heading); }

.bt-solar-note {
  font-size: calc(13px * var(--reading-scale));
  color: var(--read-text-dim);
  margin: 6px 0 0;
  line-height: 1.5;
}

.bt-paradigm-note {
  font-size: calc(15px * var(--reading-scale));
  color: var(--read-text-soft);
  background: var(--read-note-bg);
  border-left: 3px solid var(--read-jade);
  padding: 10px 14px;
  margin: 0;
  line-height: 1.7;
  border-radius: 0 4px 4px 0;
}
.bt-paradigm-note b { color: var(--read-jade-soft); }
.bt-paradigm-note em { color: var(--hanh-thuy); font-style: italic; }
.bt-paradigm-note small { display: inline-block; margin-top: 4px; opacity: 0.7; font-size: 12px; }

/* Clickable wiki concept links */
.wiki-link {
  cursor: pointer;
  transition: filter 0.15s, text-shadow 0.15s;
}
.wiki-link:hover {
  filter: brightness(1.25);
  text-shadow: 0 0 8px currentColor;
}
.wiki-link:active {
  filter: brightness(0.9);
}

/* Citation/paradigm footers now rendered via <RefBlock> (.ref-cite / .ref-note in main.css) */

/* ── Luận Giải Tổng Hợp section ──────────────────────────────────────────── */
.luan-giai-trigger {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.bt-lg-action-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.lg-trigger-btn {
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-note-bg));
  border-color: var(--read-border);
  color: var(--read-heading);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.lg-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-border);
}
.bt-bao-menh-pdf-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0.55rem 1rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong, var(--read-border));
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-size: 0.86rem;
  font-weight: 600;
  letter-spacing: 0.15px;
  cursor: pointer;
  transition: background-color 0.15s ease, opacity 0.15s ease;
}
.bt-bao-menh-pdf-btn:hover:not(:disabled) {
  background: var(--read-surface);
}
.bt-bao-menh-pdf-btn:focus-visible {
  outline: 2px solid var(--read-accent, var(--read-heading));
  outline-offset: 2px;
}
.bt-bao-menh-pdf-btn:disabled {
  opacity: 0.65;
  cursor: wait;
}
.bt-bao-menh-pdf-location-note {
  margin: 0;
  color: var(--read-muted);
  font-size: 0.8rem;
  line-height: 1.45;
}
.bt-bao-menh-pdf-error {
  margin: 0;
  padding: 0.55rem 0.8rem;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion-text, var(--read-border));
  background: var(--read-note-bg, var(--read-bg-soft));
  color: var(--read-vermilion-text, var(--read-heading));
  font-size: 0.84rem;
  line-height: 1.45;
}

.lg-h {
  color: var(--read-heading);
  font-size: 14px;
  border-top: 1px dashed var(--read-border);
  padding-top: 18px;
  margin-top: 22px;
}
.lg-paradigm {
  font-size: 12px;
  color: var(--read-jade-soft);
  font-style: italic;
  border-left: 2px solid var(--read-jade);
  padding-left: 10px;
  margin: 0 0 14px 0;
  line-height: 1.55;
}

.lg-block {
  margin: 14px 0;
  padding: 12px 14px;
  background: var(--read-overlay-subtle);
  border-radius: 6px;
  border-left: 3px solid var(--read-border);
  line-height: 1.65;
  font-size: 13.5px;
}
.lg-block p { margin: 6px 0; }
.lg-block p:first-child { margin-top: 0; }
.lg-block p:last-child { margin-bottom: 0; }
.lg-block b { color: var(--read-heading); }

.lg-overview {
  background: var(--read-overlay-subtle);
  border-left-color: var(--read-border);
}

.lg-section-title {
  margin: 0 0 8px 0;
  font-size: 13px;
  color: var(--read-heading);
  font-weight: 700;
  letter-spacing: 0.3px;
}

.lg-strength-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 6px;
}
.lg-tag {
  font-size: 13px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 4px;
}
.lg-strength-row[data-tag="strong"] .lg-tag { background: var(--read-cite-bg); color: var(--read-han); }
.lg-strength-row[data-tag="weak"] .lg-tag { background: var(--read-note-bg); color: var(--read-jade-soft); }
.lg-strength-row[data-tag="balanced"] .lg-tag { background: var(--read-note-bg); color: var(--read-green); }
.lg-strength-row small { color: var(--read-text-dim); font-size: 12px; }

.lg-can-bo {
  background: var(--read-note-bg);
  padding: 6px 10px;
  border-radius: 4px;
  font-size: 12.5px;
}

.lg-cach-cuc { border-left-color: var(--hanh-thuy); }
.lg-dung-than { border-left-color: var(--read-border-strong); }

/* Extreme Pattern (Tòng / Hóa Khí / Five Special) — edge case */
.lg-extreme {
  border-left: 3px solid var(--read-han) !important;
  background: var(--read-cite-bg);
  position: relative;
}
.lg-extreme[data-type="special"] { border-left-color: var(--read-han) !important; }
.lg-extreme[data-type="hoa"] { border-left-color: var(--read-heading) !important; background: linear-gradient(135deg, var(--read-cite-bg), var(--read-note-bg)); }
.lg-extreme[data-type="tong"] { border-left-color: var(--read-vermilion) !important; background: linear-gradient(135deg, var(--read-vermilion-soft), var(--read-cite-bg)); }

.lg-extreme-trio {
  display: flex;
  gap: 8px;
  margin: 8px 0;
  flex-wrap: wrap;
}
.lg-ext-cell {
  background: var(--read-overlay-hover);
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
}
.lg-ext-dung { color: var(--read-han); }
.lg-ext-hy { color: var(--read-jade-soft); }
.lg-ext-ky { color: var(--read-vermilion-text); }
.lg-ext-conf {
  display: block;
  margin-top: 6px;
  font-size: 12px;
  color: var(--read-text-dim);
  font-family: ui-monospace, monospace;
  font-style: italic;
}

.lg-tt-profile {
  margin: 10px 0;
  padding: 9px 11px;
  background: var(--read-overlay-subtle);
  border-radius: 5px;
  border-left: 2px solid var(--hanh-thuy);
}
.lg-tt-profile header {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 4px;
}
.lg-tt-profile strong {
  color: var(--hanh-thuy);
  font-size: 14px;
}
.lg-tt-weight {
  font-size: 12px;
  color: var(--read-text-dim);
  background: var(--read-overlay-subtle);
  padding: 1px 6px;
  border-radius: 3px;
}
.lg-tt-profile p { margin: 4px 0; font-size: 12.5px; }
.lg-tt-cong-nang {
  font-size: 12px !important;
  color: var(--read-text-soft);
  background: var(--read-bg-soft);
  padding: 6px 8px;
  border-radius: 3px;
  margin-top: 5px !important;
}

.lg-favorable { border-left-color: var(--read-jade); }
.lg-fc {
  margin: 8px 0;
  padding: 8px 10px;
  background: var(--read-note-bg);
  border-radius: 4px;
}
.lg-fc strong { display: block; color: var(--read-green); font-size: 13px; margin-bottom: 3px; }
.lg-fc p { margin: 0; font-size: 12.5px; }

.lg-warnings { border-left-color: var(--read-vermilion); }
.lg-warn {
  margin: 8px 0;
  padding: 8px 10px;
  background: var(--read-vermilion-soft);
  border-radius: 4px;
}
.lg-warn strong { display: block; color: var(--read-vermilion-text); font-size: 13px; margin-bottom: 3px; }
.lg-warn p { margin: 0; font-size: 12.5px; }

.lg-thong-quan { border-left-color: var(--read-border); }

.lg-stars {
  list-style: none;
  margin: 8px 0 0 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.lg-stars li {
  background: var(--read-overlay-subtle);
  padding: 4px 9px;
  border-radius: 3px;
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 5px;
}
.lg-stars li[data-polarity="lành"] { color: var(--read-green); }
.lg-stars li[data-polarity="dữ"] { color: var(--read-vermilion-text); }
.lg-stars li[data-polarity="trung tính"] { color: var(--read-text-dim); }
.lg-stars small { color: var(--read-text-dim); font-size: 12px; }

.lg-dv-current { border-left-color: var(--read-border-strong); }

.lg-bo-huong { border-left-color: var(--read-jade); }
.lg-bo-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
  margin-top: 10px;
}
.lg-bo-cell {
  background: var(--read-note-bg);
  padding: 9px 11px;
  border-radius: 5px;
  border-left: 2px solid var(--read-jade);
}
.lg-bo-cell[data-role="dung"] {
  border-left-color: var(--read-heading);
  background: var(--read-overlay-subtle);
}
.lg-bo-cell header { margin-bottom: 6px; }
.lg-bo-cell header strong { color: var(--read-heading); font-size: 12.5px; }
.lg-bo-cell[data-role="hy"] header strong { color: var(--read-jade-soft); }
.lg-bo-cat {
  display: flex;
  gap: 7px;
  margin: 4px 0;
  font-size: 12px;
  line-height: 1.45;
}
.lg-bo-cat small {
  min-width: 60px;
  color: var(--read-text-dim);
  font-size: 12px;
  white-space: nowrap;
}
.lg-bo-cat span {
  color: var(--read-heading);
  flex: 1;
}
.lg-bo-tranh {
  margin-top: 10px;
  padding: 7px 10px;
  background: var(--read-vermilion-soft);
  border-radius: 4px;
  font-size: 12px;
  border-left: 2px solid var(--read-vermilion);
}
.lg-bo-tranh strong { color: var(--read-vermilion-text); }

.lg-closing {
  background: linear-gradient(180deg, var(--read-cite-bg), var(--read-note-bg));
  border-left-color: var(--read-border);
  font-style: italic;
  font-size: 13px;
  line-height: 1.7;
}

/* ── Lưu Niên section ────────────────────────────────────────────────────── */
.luu-nien-trigger {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ln-trigger-btn {
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-note-bg));
  border-color: var(--read-border);
  color: var(--read-heading);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.ln-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-border);
}

.ln-h {
  color: var(--read-heading);
  font-size: 14px;
  border-top: 1px dashed var(--read-border);
  padding-top: 18px;
  margin-top: 22px;
}
.ln-ganzhi {
  color: var(--read-heading);
  background: var(--read-cite-bg);
  padding: 2px 8px;
  border-radius: 3px;
  font-weight: 700;
}

.ln-overall {
  border-left-color: var(--read-border);
}
.ln-overall[data-verdict="thuận"] { border-left-color: var(--read-jade); background: var(--read-note-bg); }
.ln-overall[data-verdict="thuận nhẹ"] { border-left-color: var(--read-jade); background: var(--read-note-bg); }
.ln-overall[data-verdict="thử thách"] { border-left-color: var(--read-vermilion); background: var(--read-vermilion-soft); }
.ln-overall[data-verdict="hỗn tạp"] { border-left-color: var(--read-border-strong); background: var(--read-cite-bg); }

.ln-verdict-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  margin-bottom: 6px;
  flex-wrap: wrap;
}
.ln-verdict-tag {
  font-size: 12px;
  font-weight: 700;
  padding: 3px 10px;
  border-radius: 4px;
  background: var(--read-overlay-hover);
  letter-spacing: 0.5px;
}
.ln-overall[data-verdict="thuận"] .ln-verdict-tag { background: var(--read-note-bg); color: var(--read-green); }
.ln-overall[data-verdict="thuận nhẹ"] .ln-verdict-tag { background: var(--read-note-bg); color: var(--read-green); }
.ln-overall[data-verdict="thử thách"] .ln-verdict-tag { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.ln-overall[data-verdict="hỗn tạp"] .ln-verdict-tag { background: var(--read-cite-bg); color: var(--read-han); }
.ln-overall[data-verdict="trung tính"] .ln-verdict-tag { background: var(--read-overlay-hover); color: var(--read-text-dim); }
.ln-verdict-row small { color: var(--read-text-dim); font-size: 12px; }

.ln-pillars-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 8px;
  margin-top: 8px;
}
.ln-pillar-cell {
  background: var(--read-overlay-subtle);
  padding: 8px 10px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border);
}
.ln-pillar-cell header {
  display: flex;
  align-items: baseline;
  gap: 6px;
  margin-bottom: 5px;
}
.ln-pillar-cell header strong { font-size: 12px; color: var(--read-heading); }
.ln-pillar-cell header small { font-size: 12px; color: var(--read-heading); font-family: ui-monospace, monospace; }
.ln-inter-row {
  display: flex;
  gap: 5px;
  font-size: 12px;
  margin: 2px 0;
  align-items: baseline;
}
.ln-inter-row small {
  min-width: 24px;
  color: var(--read-text-dim);
  font-size: 12px;
}
.ln-inter-row[data-polarity="lành"] span { color: var(--read-green); }
.ln-inter-row[data-polarity="hung"] span { color: var(--read-vermilion-text); }
.ln-inter-row[data-polarity="trung"] span { color: var(--read-text-soft); }

.ln-tam-hop {
  margin-top: 10px;
  padding: 8px 10px;
  background: var(--read-cite-bg);
  border-radius: 4px;
  border-left: 2px solid var(--read-border-strong);
}
.ln-tam-hop h6 { margin: 0 0 4px 0; font-size: 12px; color: var(--read-heading); }
.ln-tam-hop p { margin: 3px 0; font-size: 12px; }

.ln-vs-dv { border-left-color: var(--read-jade); }

.ln-luu-nguyet { border-left-color: var(--read-border); }
.ln-month-legend {
  font-size: 12px !important;
  color: var(--read-text-dim);
  margin: 0 0 8px 0 !important;
}
.ln-month-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(115px, 1fr));
  gap: 6px;
}
.ln-month-cell {
  background: var(--read-overlay-subtle);
  padding: 7px 9px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border-strong);
  font-size: 12px;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ln-month-cell[data-verdict="thuận"] {
  border-left-color: var(--read-jade);
  background: var(--read-note-bg);
}
.ln-month-cell[data-verdict="thử thách"] {
  border-left-color: var(--read-vermilion);
  background: var(--read-vermilion-soft);
}
.ln-month-cell[data-verdict="hỗn tạp"] {
  border-left-color: var(--read-border-strong);
  background: var(--read-cite-bg);
}
.ln-month-cell header {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 5px;
}
.ln-month-cell header strong { font-size: 12px; color: var(--read-heading); }
.ln-month-cell header small { font-size: 12px; color: var(--read-text-dim); font-style: italic; }
.ln-month-gz {
  font-weight: 700;
  color: var(--read-heading);
  font-size: 12px;
  font-family: ui-monospace, monospace;
}
.ln-month-tt {
  font-size: 12px;
  color: var(--hanh-thuy);
}
.ln-month-marker {
  font-size: 12px;
  color: var(--read-text-dim);
  font-style: italic;
}

.ln-bo { border-left-color: var(--read-border); }

/* ── Hôn Nhân section ──────────────────────────────────────────────────── */
.hn-trigger-section, .sn-trigger-section {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.hn-trigger-btn {
  background: linear-gradient(135deg, var(--read-vermilion-soft), var(--read-cite-bg));
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.hn-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-vermilion);
}

.hn-h {
  color: var(--read-vermilion-text);
  font-size: 14px;
  border-top: 1px dashed var(--read-vermilion);
  padding-top: 18px;
  margin-top: 22px;
}

.hn-overall {
  border-left-color: var(--read-vermilion);
}
.hn-overall[data-label="thuận"] { border-left-color: var(--read-jade); background: var(--read-note-bg); }
.hn-overall[data-label="trung bình"] { border-left-color: var(--read-border-strong); background: var(--read-cite-bg); }
.hn-overall[data-label="thử thách"] { border-left-color: var(--read-vermilion); background: var(--read-vermilion-soft); }

.hn-verdict-row {
  display: flex; align-items: baseline; gap: 10px; margin-bottom: 5px;
}
.hn-verdict-tag {
  font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 4px;
  background: var(--read-vermilion-soft); color: var(--read-vermilion-text);
}
.hn-overall[data-label="thuận"] .hn-verdict-tag { background: var(--read-note-bg); color: var(--read-green); }
.hn-overall[data-label="thử thách"] .hn-verdict-tag { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }

.hn-tang-can {
  margin-top: 8px;
  padding: 6px 10px;
  background: var(--read-bg-soft);
  border-radius: 3px;
  display: flex; flex-wrap: wrap; gap: 6px; align-items: center;
}
.hn-tang-can small { color: var(--read-text-dim); font-size: 12px; }
.hn-tang-item {
  font-size: 12px;
  background: var(--read-overlay-subtle);
  padding: 2px 8px;
  border-radius: 3px;
}
.hn-tang-item em { color: var(--read-heading); font-style: normal; font-weight: 600; }

.hn-interactions ul, .hn-star-list ul {
  list-style: disc;
  margin: 4px 0 0 18px;
  padding: 0;
  font-size: 12px;
}
.hn-interactions li[data-polarity="lành"] { color: var(--read-green); }
.hn-interactions li[data-polarity="hung"] { color: var(--read-vermilion-text); }

.hn-dao-hoa {
  margin-top: 8px;
  padding: 6px 10px;
  background: var(--read-vermilion-soft);
  border-radius: 4px;
  font-size: 12.5px;
}

.hn-stars { list-style: none; padding: 0; margin: 0; display: flex; flex-wrap: wrap; gap: 6px; }
.hn-stars li {
  background: var(--read-overlay-subtle);
  padding: 4px 9px;
  border-radius: 3px;
  font-size: 12px;
  display: flex; gap: 5px; align-items: center;
}
.hn-stars li[data-polarity="lành"] strong { color: var(--read-green); }
.hn-stars li[data-polarity="dữ"] strong { color: var(--read-vermilion-text); }
.hn-stars li[data-polarity="trung tính"] strong { color: var(--read-text-dim); }
.hn-stars li span { color: var(--read-text-dim); font-size: 12px; }

.hn-timing { border-left-color: var(--read-vermilion); }
.hn-fav-cycles {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 8px;
  margin-top: 8px;
}
.hn-cycle-cell {
  background: var(--read-vermilion-soft);
  padding: 8px 10px;
  border-radius: 4px;
  border-left: 2px solid var(--read-vermilion);
}
.hn-cycle-cell header { display: flex; align-items: baseline; gap: 6px; margin-bottom: 4px; flex-wrap: wrap; }
.hn-cycle-cell header strong { font-size: 12px; color: var(--read-vermilion-text); }
.hn-cycle-cell header small { font-size: 12px; color: var(--read-text-dim); }
.hn-cycle-cell ul { margin: 0 0 0 16px; padding: 0; font-size: 12px; }
.hn-cycle-cell li { color: var(--read-text-soft); margin: 1px 0; }

/* ── Sự Nghiệp section ──────────────────────────────────────────────────── */
.sn-trigger-btn {
  background: linear-gradient(135deg, color-mix(in srgb, var(--hanh-thuy) 18%, transparent), var(--read-note-bg));
  border-color: color-mix(in srgb, var(--hanh-thuy) 40%, transparent);
  color: var(--hanh-thuy);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.sn-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: color-mix(in srgb, var(--hanh-thuy) 70%, transparent);
}

.sn-h {
  color: var(--hanh-thuy);
  font-size: 14px;
  border-top: 1px dashed color-mix(in srgb, var(--hanh-thuy) 30%, transparent);
  padding-top: 18px;
  margin-top: 22px;
}

.sn-cach { border-left-color: color-mix(in srgb, var(--hanh-thuy) 55%, transparent); }

.sn-pattern {
  margin: 8px 0;
  padding: 8px 10px;
  background: color-mix(in srgb, var(--hanh-thuy) 5%, transparent);
  border-radius: 4px;
  border-left: 2px solid color-mix(in srgb, var(--hanh-thuy) 40%, transparent);
}
.sn-pattern strong { display: block; color: var(--hanh-thuy); font-size: 13px; margin-bottom: 3px; }
.sn-pattern p { margin: 3px 0; font-size: 12.5px; }
.sn-hint {
  background: var(--read-bg-soft);
  padding: 4px 8px;
  border-radius: 3px;
  font-size: 12px !important;
  margin-top: 5px !important;
}
.sn-hint em { color: var(--read-heading); }

.sn-styles { list-style: none; padding: 0; margin: 0; }
.sn-styles li {
  margin: 5px 0;
  padding: 5px 9px;
  background: var(--read-overlay-subtle);
  border-radius: 3px;
  font-size: 12.5px;
}
.sn-styles strong { color: var(--hanh-thuy); }

.sn-rec { border-left-color: var(--read-jade); }
.sn-rec-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 10px;
  margin-top: 8px;
}
.sn-rec-cell {
  background: var(--read-note-bg);
  padding: 9px 11px;
  border-radius: 5px;
  border-left: 2px solid var(--read-jade);
}
.sn-rec-cell[data-role="dung"] {
  border-left-color: var(--read-heading);
  background: var(--read-overlay-subtle);
}
.sn-rec-cell header strong { font-size: 12.5px; color: var(--read-heading); }
.sn-rec-cell[data-role="hy"] header strong { color: var(--read-jade-soft); }
.sn-ind {
  margin: 4px 0;
  padding: 4px 0;
  border-bottom: 1px dashed var(--read-border);
}
.sn-ind:last-child { border-bottom: 0; }
.sn-ind strong { display: block; font-size: 12px; color: var(--read-heading); }
.sn-ind small { font-size: 12px; color: var(--read-text-dim); }

.sn-cach-list {
  margin-top: 10px;
  padding: 8px 10px;
  background: color-mix(in srgb, var(--hanh-thuy) 6%, transparent);
  border-radius: 4px;
}
.sn-cach-list h6 { margin: 0 0 4px 0; font-size: 12px; color: var(--hanh-thuy); text-transform: uppercase; letter-spacing: 0.5px; }
.sn-cach-list ul { margin: 0 0 0 18px; padding: 0; font-size: 12px; }

.sn-avoid { border-left-color: var(--read-vermilion); }
.sn-avoid-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex; flex-wrap: wrap; gap: 6px;
}
.sn-avoid-list li {
  background: var(--read-vermilion-soft);
  padding: 4px 9px;
  border-radius: 3px;
  font-size: 12px;
  color: var(--read-vermilion-text);
}

.sn-timing { border-left-color: color-mix(in srgb, var(--hanh-thuy) 50%, transparent); }
.sn-dv-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(105px, 1fr));
  gap: 6px;
  margin-top: 6px;
}
.sn-dv-cell {
  background: var(--read-overlay-subtle);
  padding: 6px 8px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border-strong);
  font-size: 12px;
  display: flex; flex-direction: column; gap: 3px;
}
.sn-dv-cell[data-verdict="thuận lợi"] {
  border-left-color: var(--read-jade);
  background: var(--read-note-bg);
}
.sn-dv-cell[data-verdict="thử thách"] {
  border-left-color: var(--read-vermilion);
  background: var(--read-vermilion-soft);
}
.sn-dv-cell[data-verdict="tích lũy"] {
  border-left-color: var(--read-jade);
  background: var(--read-note-bg);
}
.sn-dv-cell[data-verdict="hỗn tạp"] {
  border-left-color: var(--read-border-strong);
  background: var(--read-cite-bg);
}
.sn-dv-cell header { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; }
.sn-dv-cell header strong { font-size: 12px; color: var(--hanh-thuy); }
.sn-dv-cell header small { font-size: 12px; color: var(--read-text-dim); }
.sn-dv-gz { font-weight: 700; color: var(--read-heading); font-family: ui-monospace, monospace; font-size: 12px; }
.sn-dv-mark { font-size: 12px; color: var(--read-text-dim); font-style: italic; }

/* ── Bát Tự Hà Lạc section ──────────────────────────────────────────────── */
.hl-trigger-section {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.hl-trigger-btn {
  background: linear-gradient(135deg, var(--read-vermilion-soft), var(--read-cite-bg));
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.hl-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-vermilion);
}

.hl-h {
  color: var(--read-vermilion-text);
  font-size: 14px;
  border-top: 1px dashed var(--read-vermilion);
  padding-top: 18px;
  margin-top: 22px;
}

.hl-quai-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin: 14px 0;
}
.hl-quai-cell {
  background: var(--read-overlay-subtle);
  padding: 12px 14px;
  border-radius: 6px;
  border-left: 3px solid var(--read-vermilion);
}
.hl-quai-cell.hl-tien { border-left-color: var(--read-border); background: var(--read-cite-bg); }
.hl-quai-cell.hl-hau { border-left-color: var(--read-border); background: var(--read-overlay-subtle); }
.hl-quai-cell header {
  margin-bottom: 8px;
  border-bottom: 1px dashed var(--read-border);
  padding-bottom: 6px;
}
.hl-quai-cell header h5 {
  margin: 0 0 3px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.hl-quai-cell header strong {
  display: block;
  font-size: 17px;
  font-weight: 700;
  color: var(--read-heading);
  font-family: "Songti SC", "Noto Serif CJK SC", serif;
}
.hl-quai-cell.hl-tien header strong { color: var(--read-heading); }
.hl-quai-cell header small {
  color: var(--read-text-dim);
  font-size: 12px;
  font-family: ui-monospace, monospace;
}
.hl-quai-trigrams {
  display: flex;
  align-items: center;
  gap: 5px;
  font-size: 13px;
  margin-bottom: 6px;
}
.hl-quai-trigrams .wiki-link {
  color: var(--read-heading);
  font-weight: 600;
}
.hl-trigram-sep { color: var(--read-text-dim); font-size: 14px; }
.hl-quai-trigrams small { color: var(--read-text-dim); font-size: 12px; }
.hl-nd {
  margin-top: 4px;
  padding: 5px 8px;
  background: var(--read-overlay-subtle);
  border-radius: 3px;
  font-size: 12px;
}
.hl-nd b { color: var(--read-heading); }
.hl-nd small {
  display: block;
  margin-top: 2px;
  color: var(--read-text-soft);
  font-size: 12px;
  font-style: italic;
}

.hl-compare { border-left-color: var(--read-border); }
.hl-compare[data-pattern="tỷ hòa"], .hl-compare[data-pattern="Tiên sinh Hậu"] {
  border-left-color: var(--read-jade) !important;
  background: var(--read-note-bg);
}
.hl-compare[data-pattern*="khắc"] {
  border-left-color: var(--read-vermilion) !important;
  background: var(--read-vermilion-soft);
}
.hl-compare[data-pattern="trùng lặp"] {
  border-left-color: var(--read-border-strong) !important;
  background: var(--read-cite-bg);
}
.hl-pattern-tag {
  display: inline-block;
  padding: 3px 10px;
  border-radius: 4px;
  background: var(--read-overlay-hover);
  font-size: 12px;
  font-weight: 700;
  letter-spacing: 0.5px;
  margin-bottom: 6px;
}

.hl-trajectory { border-left-color: var(--read-vermilion); }
.hl-current-line {
  background: var(--read-overlay-subtle);
  padding: 8px 10px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border);
  margin: 8px 0 !important;
}
.hl-current-line b { color: var(--read-heading); }

.hl-stages {
  list-style: none;
  margin: 8px 0 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.hl-stages li {
  display: grid;
  grid-template-columns: 20px 220px 1fr;
  align-items: baseline;
  gap: 8px;
  padding: 4px 8px;
  background: var(--read-overlay-subtle);
  border-radius: 3px;
  font-size: 12px;
  border-left: 2px solid transparent;
}
.hl-stages li[data-hexagram="tien"] { border-left-color: var(--read-border); }
.hl-stages li[data-hexagram="hau"] { border-left-color: var(--read-border); }
.hl-stages li.is-nd {
  background: var(--read-overlay-subtle);
  border-left-color: var(--read-border) !important;
}
.hl-stages li.is-current {
  background: var(--read-vermilion-soft);
  border-left-color: var(--read-vermilion) !important;
  border: 1px solid var(--read-vermilion);
}
.hl-stage-marker {
  text-align: center;
  font-size: 13px;
}
.hl-stages li.is-nd .hl-stage-marker { color: var(--read-heading); }
.hl-stages li.is-current .hl-stage-marker { color: var(--read-vermilion-text); }
.hl-stage-meta {
  color: var(--read-text-soft);
  font-family: ui-monospace, monospace;
  font-size: 12px;
}
.hl-stage-label {
  color: var(--read-heading);
  font-size: 12px;
}

.hl-bo { border-left-color: var(--read-vermilion); }

/* ── Tài Vận section ──────────────────────────────────────────────────── */
.tv-trigger-section {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.tv-trigger-btn {
  background: var(--read-btn-grad);
  border: 1px solid var(--read-rule);
  color: var(--read-btn-fg);
  font-weight: 600;
  letter-spacing: 0.2px;
  box-shadow: var(--read-btn-shadow);
}
.tv-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-rule);
}

.tv-h {
  color: var(--read-han);
  font-size: 14px;
  border-top: 1px dashed var(--read-rule);
  padding-top: 18px;
  margin-top: 22px;
}

.tv-balance { border-left-color: var(--read-rule); }
.tv-balance[data-polarity="lành"] { border-left-color: var(--read-jade); background: var(--read-note-bg); }
.tv-balance[data-polarity="cảnh báo cao"] { border-left-color: var(--read-vermilion); background: var(--read-vermilion-soft); }
.tv-balance[data-polarity="trung tính"] { border-left-color: var(--read-border-strong); }

.tv-balance-row {
  display: flex; gap: 10px; align-items: baseline; margin-bottom: 5px;
}
.tv-balance-tag {
  font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 4px;
  background: var(--read-overlay-hover); letter-spacing: 0.4px;
}
.tv-balance[data-polarity="lành"] .tv-balance-tag { background: var(--read-note-bg); color: var(--read-green); }
.tv-balance[data-polarity="cảnh báo cao"] .tv-balance-tag { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.tv-balance-row small { color: var(--read-text-dim); font-size: 12px; }
.tv-recommend {
  margin-top: 6px;
  padding: 6px 9px;
  background: var(--read-note-bg);
  border-radius: 4px;
  font-size: 12.5px;
}
.tv-recommend b { color: var(--read-jade-soft); }

.tv-map-row {
  display: flex; gap: 12px; margin-bottom: 8px; flex-wrap: wrap;
}
.tv-map-stat {
  background: var(--read-cite-bg);
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
}
.tv-map-stat b { color: var(--read-han); }
.tv-positions {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex; flex-direction: column; gap: 4px;
}
.tv-positions li {
  font-size: 12px;
  padding: 4px 9px;
  border-radius: 3px;
  background: var(--read-overlay-subtle);
}
.tv-positions li[data-type="chinh"] strong { color: var(--read-green); }
.tv-positions li[data-type="thien"] strong { color: var(--read-han); }
.tv-positions em { color: var(--read-heading); font-style: normal; }

.tv-source {
  margin: 8px 0;
  padding: 10px 12px;
  background: var(--read-cite-bg);
  border-radius: 5px;
  border-left: 2px solid var(--read-rule);
}
.tv-source header {
  display: flex; align-items: baseline; gap: 8px; margin-bottom: 5px;
  border-bottom: 1px dashed var(--read-border); padding-bottom: 4px;
}
.tv-source strong { color: var(--read-han); font-size: 13px; }
.tv-source small {
  background: var(--read-cite-bg);
  color: var(--read-han);
  padding: 1px 7px;
  border-radius: 3px;
  font-size: 12px;
  font-weight: 700;
}
.tv-source p { margin: 3px 0; font-size: 12.5px; }
.tv-source b { color: var(--read-heading); }
.tv-source-ky b { color: var(--read-vermilion-text); }

.tv-pattern {
  margin: 8px 0;
  padding: 9px 11px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border-strong);
}
.tv-pattern[data-polarity="positive"] {
  background: var(--read-note-bg);
  border-left-color: var(--read-jade);
}
.tv-pattern[data-polarity="warning"] {
  background: var(--read-vermilion-soft);
  border-left-color: var(--read-vermilion);
}
.tv-pattern[data-polarity="neutral"] {
  background: var(--read-overlay-subtle);
  border-left-color: var(--read-border-strong);
}
.tv-pattern header {
  display: flex; align-items: baseline; gap: 10px; margin-bottom: 4px; flex-wrap: wrap;
}
.tv-pattern strong { font-size: 13px; }
.tv-pattern[data-polarity="positive"] strong { color: var(--read-green); }
.tv-pattern[data-polarity="warning"] strong { color: var(--read-vermilion-text); }
.tv-pattern[data-polarity="neutral"] strong { color: var(--read-text-dim); }
.tv-pattern-polarity {
  font-size: 12px;
  background: var(--read-overlay-hover);
  padding: 1px 7px;
  border-radius: 3px;
  font-style: italic;
}
.tv-pattern p { margin: 3px 0; font-size: 12.5px; }
.tv-actionable {
  background: var(--read-bg-soft);
  padding: 5px 8px;
  border-radius: 3px;
  font-size: 12px !important;
  margin-top: 5px !important;
}
.tv-actionable em { color: var(--read-heading); }

.tv-timing { border-left-color: var(--read-rule); }
.tv-legend { font-size: 12px !important; color: var(--read-text-dim); margin: 0 0 8px 0 !important; }

.tv-dv-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 8px;
}
.tv-dv-cell {
  background: var(--read-overlay-subtle);
  padding: 8px 10px;
  border-radius: 4px;
  border-left: 2px solid var(--read-border-strong);
  font-size: 12px;
  display: flex; flex-direction: column; gap: 3px;
}
.tv-dv-cell[data-verdict="tài lộc kích hoạt"] {
  border-left-color: var(--read-rule);
  background: var(--read-cite-bg);
}
.tv-dv-cell[data-verdict="tài lộc bình"] {
  border-left-color: var(--read-border-strong);
  background: var(--read-overlay-subtle);
}
.tv-dv-cell[data-verdict="tài lộc yên"] {
  border-left-color: var(--read-border-strong);
  background: var(--read-overlay-subtle);
}
.tv-dv-cell header { display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; }
.tv-dv-cell header strong { font-size: 12px; color: var(--read-han); }
.tv-dv-cell header small { font-size: 12px; color: var(--read-text-dim); }
.tv-dv-gz { font-weight: 700; color: var(--read-heading); font-family: ui-monospace, monospace; font-size: 12px; }
.tv-dv-verdict { font-size: 12px; color: var(--read-text-dim); font-style: italic; }
.tv-dv-reasons {
  margin: 4px 0 0 14px;
  padding: 0;
  font-size: 12px;
  color: var(--read-text-soft);
}

.tv-strategy { border-left-color: var(--read-rule); }
.tv-strategy ul { list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 4px; }
.tv-strategy li {
  padding: 5px 10px;
  border-radius: 3px;
  font-size: 12.5px;
  background: var(--read-overlay-subtle);
}
.tv-strategy li[data-polarity="positive"] {
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-jade);
}
.tv-strategy li[data-polarity="warning"] {
  background: var(--read-vermilion-soft);
  border-left: 2px solid var(--read-vermilion);
}

/* ── Sức Khỏe section ──────────────────────────────────────────────────── */
.sk-trigger-section {
  margin: 20px 0 4px 0;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.sk-trigger-btn {
  background: linear-gradient(135deg, var(--read-vermilion-soft), var(--read-note-bg));
  border-color: var(--read-vermilion);
  color: var(--read-vermilion-text);
  font-weight: 600;
  letter-spacing: 0.2px;
}
.sk-trigger-btn:hover:not(:disabled) {
  filter: brightness(1.18);
  border-color: var(--read-vermilion);
}
.sk-h {
  color: var(--read-vermilion-text);
  font-size: 14px;
  border-top: 1px dashed var(--read-vermilion);
  padding-top: 18px;
  margin-top: 22px;
}
.sk-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12px;
}
.sk-table th {
  text-align: left;
  padding: 4px 6px;
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.sk-table td {
  padding: 5px 6px;
  border-bottom: 1px solid var(--read-border);
}
.sk-table tr:hover { background: var(--read-overlay-subtle); }
.sk-constitution { border-left-color: var(--read-vermilion); }
.sk-warning {
  margin: 6px 0;
  padding: 7px 9px;
  border-radius: 4px;
}
.sk-warning[data-type="excess"] {
  background: var(--read-vermilion-soft);
  border-left: 2px solid var(--read-vermilion);
}
.sk-warning[data-type="deficient"] {
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-jade);
}
.sk-warning header { display: flex; gap: 8px; align-items: baseline; margin-bottom: 3px; }
.sk-warning[data-type="excess"] strong { color: var(--read-vermilion-text); font-size: 12.5px; }
.sk-warning[data-type="deficient"] strong { color: var(--read-jade-soft); font-size: 12.5px; }
.sk-warning small { color: var(--read-text-dim); font-size: 12px; }
.sk-warning p { margin: 0; font-size: 12px; }

.sk-dv-warn { border-left-color: var(--read-vermilion); }
.sk-dv-warn ul { margin: 0; padding: 0 0 0 18px; font-size: 12px; }
.sk-dv-warn em { color: var(--read-vermilion-text); font-style: normal; font-weight: 600; }

.sk-diet { border-left-color: var(--read-jade); }
.sk-diet-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  margin-top: 8px;
}
.sk-diet-cell {
  background: var(--read-note-bg);
  padding: 8px 10px;
  border-radius: 4px;
  border-left: 2px solid var(--read-jade);
}
.sk-diet-cell[data-role="dung"] {
  border-left-color: var(--read-heading);
  background: var(--read-overlay-subtle);
}
.sk-diet-cell header strong { font-size: 12px; color: var(--read-heading); }
.sk-diet-cell[data-role="hy"] header strong { color: var(--read-jade-soft); }
.sk-diet-cell small { display: block; font-size: 12px; color: var(--read-text-dim); margin: 3px 0; }
.sk-diet-cell ul { margin: 4px 0 0 18px; padding: 0; font-size: 12px; }
.sk-diet-avoid { color: var(--read-vermilion-text) !important; }

.sk-lifestyle { border-left-color: var(--read-jade); }

.bt-form {
  display: grid;
  grid-template-columns: 1.4fr 1fr 1fr;
  gap: 10px;
  background: var(--read-overlay-subtle);
  padding: 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
}
.bt-form label { display: flex; flex-direction: column; gap: 4px; }
.bt-form label span {
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  font-weight: 600;
}
.bt-actions {
  grid-column: 1 / -1;
  display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
}
.bt-copy-status {
  font-size: 0.84rem;
  color: var(--read-text-dim);
}

.birth-summary {
  margin: 12px 0 4px 0;
  padding: 10px 14px;
  background: var(--read-overlay-subtle);
  border-left: 3px solid var(--read-heading);
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.bs-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: baseline;
  font-size: 13px;
  line-height: 1.5;
}
.bs-label {
  min-width: 90px;
  color: var(--read-text-dim);
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.4px;
}
.bs-val {
  color: var(--read-heading);
  font-weight: 500;
}
.bs-weekday, .bs-ganzhi {
  color: var(--read-text-dim);
  font-size: 12px;
}
.bs-ganzhi {
  color: var(--read-heading);
  font-style: italic;
}

.section-h {
  margin: 14px 0 6px 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.6px;
  font-weight: 700;
}
.ha-lac-h { color: var(--read-heading); font-size: 14px; }

/* ── Pillars grid ──────────────────────────────────────────────────────── */
.pillar-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 10px;
}
.pillar-card {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 7px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.pillar-card.is-day-master {
  border-color: var(--read-border-strong);
  background: var(--read-cite-bg);
  box-shadow: 0 0 0 1px var(--read-border-strong);
}
.pillar-head h5 {
  margin: 0; font-size: 14px;
  color: var(--read-heading);
}
.pillar-head small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.pillar-stem-branch { display: flex; gap: 6px; }
.pillar-stem, .pillar-branch {
  flex: 1;
  padding: 6px 8px;
  border-radius: 4px;
  display: flex;
  flex-direction: column;
  gap: 1px;
  align-items: center;
}
.pillar-stem .char, .pillar-branch .char {
  font-size: 17px;
  font-weight: 700;
}
.pillar-stem small, .pillar-branch small {
  font-size: 12px;
  opacity: 0.85;
}
.pillar-thapthan { text-align: center; }
.tt-tag {
  display: inline-block;
  border: 1px solid;
  padding: 3px 9px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 700;
  background: var(--read-overlay-subtle);
}
.pillar-hidden {
  list-style: none;
  margin: 0;
  padding: 6px 8px;
  background: var(--read-bg-soft);
  border-radius: 3px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.pillar-hidden li {
  font-size: 12px;
  color: var(--read-text-dim);
  line-height: 1.4;
}
.pillar-hidden em { color: var(--read-heading); font-style: normal; }

/* ── Day Master card ───────────────────────────────────────────────────── */
.dm-card {
  display: grid;
  grid-template-columns: 200px 1fr;
  gap: 12px;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  border-radius: 7px;
  padding: 12px;
}
.dm-strength { display: flex; flex-direction: column; gap: 4px; }
.dm-label {
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.dm-strength strong {
  font-size: 16px;
  color: var(--read-heading);
}
.dm-strength[data-tag="strong"] strong { color: var(--read-han); }
.dm-strength[data-tag="weak"] strong { color: var(--read-jade-soft); }
.dm-strength[data-tag="balanced"] strong { color: var(--read-green); }
.dm-strength small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.dm-breakdown { display: flex; flex-direction: column; gap: 4px; }
.dm-bar {
  display: grid;
  grid-template-columns: 130px 1fr 40px;
  align-items: center;
  gap: 8px;
  font-size: 12px;
}
.dm-bar-label { color: var(--read-text-dim); }
.dm-bar-track {
  height: 6px;
  background: var(--read-overlay-subtle);
  border-radius: 3px;
  overflow: hidden;
}
.dm-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--read-green) 0%, var(--read-han) 100%);
  border-radius: 3px;
}
.dm-bar-value { text-align: right; font-family: ui-monospace, monospace; color: var(--read-text); }

/* ── Elements grid ─────────────────────────────────────────────────────── */
.elements-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 8px;
}
.element-cell {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 5px;
  padding: 8px 10px;
}
.element-name {
  font-size: 12px;
  font-weight: 700;
}
.element-cell strong {
  display: block;
  font-size: 18px;
  color: var(--read-text);
  margin: 2px 0 6px;
}
.element-bar {
  height: 4px;
  background: var(--read-overlay-hover);
  border-radius: 2px;
  overflow: hidden;
}
.element-bar > div { height: 100%; border-radius: 2px; }

/* ── Hà Lạc section ────────────────────────────────────────────────────── */
.ha-lac-intro {
  font-size: 13px;
  color: var(--read-text-soft);
  font-family: ui-monospace, monospace;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border-strong);
  padding: 8px 12px;
  border-radius: 5px;
  margin: 0;
}
.ha-lac-intro b { color: var(--read-note-accent); }

.halac-quai-pair {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 12px;
  align-items: center;
}
.halac-quai {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 7px;
  padding: 12px;
}
.halac-quai[data-which="tien"] { border-left: 3px solid var(--read-han); }
.halac-quai[data-which="hau"]  { border-left: 3px solid var(--read-note-accent); }
.halac-quai header h5 {
  margin: 0 0 2px 0;
  font-size: 13px;
  color: var(--read-text);
}
.halac-quai header small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.halac-quai-body {
  display: flex;
  gap: 14px;
  align-items: flex-start;
  cursor: pointer;
  margin-top: 8px;
  padding: 8px;
  border-radius: 4px;
  transition: background 0.15s;
}
.halac-quai-body:hover { background: var(--read-note-bg); }
.halac-quai-body > div { flex: 1; display: flex; flex-direction: column; gap: 2px; }
.halac-quai-body strong {
  font-size: 18px;
  color: var(--read-heading);
}
.halac-quai-body small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.halac-quai-body p {
  margin: 2px 0;
  font-size: 12px;
  color: var(--read-text-soft);
}
.nd-tag { color: var(--read-note-accent) !important; }
.nd-tag b { color: var(--read-han); }
.halac-arrow {
  font-size: 28px;
  color: var(--read-han);
  text-align: center;
}

/* ── Decade trajectory ─────────────────────────────────────────────────── */
.trajectory {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 6px;
}
.traj-stage {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 5px;
  padding: 8px 10px;
  display: flex;
  gap: 10px;
  align-items: center;
}
.traj-stage.is-nd {
  background: var(--read-cite-bg);
  border-color: var(--read-border-strong);
}
.traj-stage.is-hau { border-left: 3px solid var(--read-note-accent); }
.traj-stage.is-tien { border-left: 3px solid var(--read-han); }
.traj-age {
  display: flex;
  flex-direction: column;
  align-items: center;
  min-width: 50px;
}
.traj-age strong {
  font-size: 13px;
  color: var(--read-heading);
}
.traj-age small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.traj-info { display: flex; flex-direction: column; gap: 1px; }
.traj-label {
  font-size: 12px;
  color: var(--read-text);
}
.traj-meta {
  font-size: 12px;
  color: var(--read-text-dim);
}

.halac-notes-block {
  font-size: 12px;
  color: var(--read-text-dim);
  background: var(--read-vermilion-soft);
  border-left: 2px solid var(--read-vermilion-text);
  padding: 8px 12px;
  border-radius: 0 4px 4px 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin: 0;
}
.halac-notes-block b { color: var(--read-vermilion-text); }

/* ── Thâm Nhuần Hà Lạc (vòng 1-9, Xuân Cang p1-180) ───────────────────── */
.halac-tham-nhuan {
  margin: 18px 0 24px;
  padding: 14px 16px;
  background: linear-gradient(135deg, var(--read-cite-bg), var(--read-note-bg));
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
}
.tn-h {
  color: var(--read-han);
  margin-top: 0;
  font-size: 14px;
}
.tn-intro {
  font-size: 12px;
  font-style: italic;
  color: var(--read-text-soft);
  margin: 0 0 14px;
}
.tn-block {
  margin: 10px 0;
  padding: 10px 12px;
  background: var(--read-bg-soft);
  border-radius: 6px;
  border-left: 3px solid var(--read-border-strong);
}
.tn-block[open] { border-left-color: var(--read-han); }
.tn-summary {
  cursor: pointer;
  font-size: 13px;
  color: var(--read-text);
  list-style: none;
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.tn-summary::-webkit-details-marker { display: none; }
.tn-summary::before {
  content: "▸";
  color: var(--read-han);
  font-size: 12px;
  transition: transform 0.15s;
}
.tn-block[open] .tn-summary::before { transform: rotate(90deg); }
.tn-tag {
  display: inline-block;
  padding: 2px 8px;
  font-size: 12px;
  border-radius: 10px;
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  margin-left: 4px;
}
.tn-tag[data-grade="khanh_tuong"] { background: var(--read-cite-bg); color: var(--read-heading); }
.tn-tag[data-grade="phu_quy"] { background: var(--read-note-bg); color: var(--read-jade-soft); }
.tn-tag[data-grade="trung_binh"] { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.tn-tag[data-grade="khong_hop_cach"] { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.tn-list {
  list-style: none;
  padding: 0;
  margin: 10px 0 0;
}
.tn-item {
  font-size: 12px;
  line-height: 1.55;
  padding: 5px 0;
  display: flex;
  gap: 6px;
  align-items: flex-start;
  border-bottom: 1px dashed var(--read-border);
}
.tn-item:last-child { border-bottom: none; }
.tn-icon {
  flex-shrink: 0;
  width: 14px;
  font-weight: bold;
}
.tn-pos .tn-icon { color: var(--read-jade-soft); }
.tn-neg .tn-icon { color: var(--read-vermilion-text); }
.tn-neutral .tn-icon { color: var(--read-border); }
.tn-pos b { color: var(--read-jade-soft); }
.tn-neg b { color: var(--read-vermilion-text); }
.tn-guard {
  margin-top: 10px;
  font-size: 12px;
  font-style: italic;
  color: var(--read-text-soft);
  border-top: 1px dashed var(--read-border);
  padding-top: 8px;
}
.vn-bang { margin: 8px 0; }
.vn-nam-nay td { font-weight: 700; background: var(--read-overlay-hover)); }
.lc-cung { margin: 10px 0; padding: 8px 12px; border-left: 2px solid var(--read-border, var(--read-border-strong)); }
.lc-cung h6 { margin: 0 0 4px; font-size: 14px; }
.tn-narr { font-size: 13px; line-height: 1.6; color: var(--read-text-soft); margin: 6px 0; }
.tn-loi-sach { display: block; margin-top: 4px; font-style: italic; color: var(--read-text-soft); }
.tn-loi-sach small { font-style: normal; opacity: 0.8; }

.md-h5 {
  color: var(--read-heading);
  font-size: 13px;
  margin: 10px 0 6px;
}
.md-h6 {
  color: var(--read-note-accent);
  font-size: 12.5px;
  margin: 8px 0 4px;
  font-weight: 600;
}
.md-ul {
  margin: 6px 0;
  padding-left: 22px;
}
.md-ul li {
  font-size: 12px;
  line-height: 1.55;
  margin: 3px 0;
}

.halac-interpretation {
  font-size: 13px;
  font-style: italic;
  color: var(--read-text-soft);
  border-left: 2px solid var(--read-note-accent);
  padding-left: 12px;
  margin: 0;
}

/* ── Cách Cục ──────────────────────────────────────────────────────────── */
.cach-cuc-card {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  padding: 14px 16px;
}
.cach-cuc-card[data-polarity="favorable"] { border-left: 3px solid var(--read-jade); }
.cach-cuc-card[data-polarity="mixed"]     { border-left: 3px solid var(--read-rule); }
.cach-cuc-card[data-polarity="challenging"] { border-left: 3px solid var(--read-vermilion); }
.cach-cuc-card[data-polarity="neutral"]   { border-left: 3px solid var(--read-text-dim); }

.cach-cuc-card header {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-bottom: 1px dashed var(--read-border-strong);
  padding-bottom: 8px;
  margin-bottom: 10px;
}
.cach-cuc-card header h3 {
  margin: 0;
  color: var(--read-heading);
  font-size: 16px;
}
.cc-polarity {
  font-size: 12px;
  padding: 3px 9px;
  border-radius: 3px;
  background: var(--read-overlay-subtle);
  color: var(--read-text-soft);
  font-weight: 600;
}
.cc-based-on {
  margin: 0 0 8px 0;
  font-size: 12px;
  color: var(--read-text-dim);
}
.cc-based-on b { color: var(--read-heading); }
.cc-based-on em { color: var(--read-note-accent); font-style: normal; }
.cc-label {
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.4px;
  margin-right: 4px;
}
.cc-essence {
  margin: 0 0 10px 0;
  font-size: 13px;
  line-height: 1.6;
  color: var(--read-text);
  font-weight: 500;
}
.cc-prosand-cons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 10px;
}
.cc-fav, .cc-ky { padding: 10px 12px; border-radius: 5px; }
.cc-fav {
  background: var(--read-note-bg);
  border-left: 3px solid var(--read-jade);
}
.cc-ky {
  background: var(--read-vermilion-soft);
  border-left: 3px solid var(--read-vermilion);
}
.cc-fav h6, .cc-ky h6 {
  margin: 0 0 4px 0;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.cc-fav h6 { color: var(--read-green); }
.cc-ky h6  { color: var(--read-vermilion-text); }
.cc-fav p, .cc-ky p {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text-soft);
}
.cc-note {
  font-size: 12px;
  color: var(--read-text-dim);
  font-style: italic;
  margin: 0;
}

/* ── Dụng Thần ─────────────────────────────────────────────────────────── */
.dung-than-card {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  padding: 14px;
}
.dt-trio {
  display: grid;
  grid-template-columns: 1.4fr 1fr 1fr;
  gap: 10px;
  margin-bottom: 12px;
}
.dt-cell {
  border: 1px solid;
  border-radius: 6px;
  padding: 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.dt-label {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--read-text-dim);
  font-weight: 700;
}
.dt-cell strong {
  font-size: 18px;
  font-weight: 700;
}
.dt-cell small {
  font-size: 12px;
  color: var(--read-text-soft);
}
.dt-reason {
  font-size: 13px;
  line-height: 1.55;
  color: var(--read-text);
  margin: 0 0 8px 0;
}
.dt-suc-ke {
  margin: 0 0 8px 0;
  padding-left: 18px;
  font-size: 13px;
  line-height: 1.55;
}
.dt-note {
  font-size: 12px;
  color: var(--read-text-dim);
  font-style: italic;
  margin: 0;
  border-top: 1px dashed var(--read-border);
  padding-top: 8px;
}
.dt-note em { color: var(--read-text-dim); font-style: italic; }
.dv-distance { color: var(--read-note-accent); font-size: 12px; }
.dv-distance small { color: var(--read-text-dim); }

/* ── Trường Sinh ───────────────────────────────────────────────────────── */
.truongsinh-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 8px;
}
.ts-cell {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 10px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ts-cell[data-score="high"] { border-left: 3px solid var(--read-jade); }
.ts-cell[data-score="mid"]  { border-left: 3px solid var(--read-text-dim); }
.ts-cell[data-score="low"]  { border-left: 3px solid var(--read-vermilion); }
.ts-cell header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.ts-cell h6 {
  margin: 0;
  font-size: 12px;
  color: var(--read-text-dim);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.ts-cell header small {
  font-size: 14px;
  color: var(--read-text-soft);
  font-weight: 600;
}
.ts-cell strong {
  font-size: 15px;
  color: var(--read-heading);
}
.ts-score {
  font-size: 12px;
  font-weight: 700;
  font-family: ui-monospace, monospace;
  color: var(--read-vermilion-text);
}
.ts-score[data-positive="true"] { color: var(--read-green); }
.ts-total {
  margin: 6px 0 0 0;
  font-size: 12px;
  color: var(--read-text-soft);
}
.ts-total b { color: var(--read-heading); }

/* ── Thần Sát ──────────────────────────────────────────────────────────── */
.ts-empty {
  font-size: 12px;
  color: var(--read-text-dim);
  font-style: italic;
  padding: 8px 12px;
  background: var(--read-overlay-subtle);
  border-radius: 4px;
}
.than-sat-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: 8px;
}
.ts-star {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  border-radius: 5px;
  padding: 10px 12px;
}
.ts-hai-cach {
  margin: 8px 0;
  padding: 8px 10px;
  border-left: 3px solid var(--read-rule, var(--read-border, var(--read-text-dim)));
  background: var(--read-overlay-hover));
  color: var(--read-text, inherit);
  font-size: 12.5px;
  line-height: 1.6;
}
.dt-doc-hai { margin-top: 10px; }
.bt-da-ty-note {
  margin: 10px 0 12px;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.dt-doc-hai-trio { margin: 4px 0; font-size: 13px; color: var(--read-text, inherit); }
.ts-loi-dan, .ts-khong-vong {
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--read-text-soft);
  margin: 0 0 10px;
}
.ts-khong-vong { margin-top: 10px; }
.ts-ghi-them, .ts-cach-tra, .ts-nguon {
  font-size: 12px;
  line-height: 1.5;
  margin: 4px 0 0;
  color: var(--read-text-soft);
}
.ts-nguon { font-style: italic; }
.ts-sach { margin-top: 6px; }
.lg-loi-dan { font-size: 0.92em; font-style: italic; opacity: 0.85; margin: 2px 0 8px; }
.dv-buoc { margin: 6px 0 6px 18px; padding: 0; font-size: 0.92em; line-height: 1.55; color: var(--read-text-soft); }
.dv-buoc li { margin-bottom: 4px; }
.ts-sach summary {
  cursor: pointer;
  font-size: 12px;
  color: var(--read-note-accent);
}
.ts-star[data-polarity="lành"] { border-left: 3px solid var(--read-jade); }
.ts-star[data-polarity="dữ"] { border-left: 3px solid var(--read-vermilion); }
.ts-star[data-polarity="trung tính"] { border-left: 3px solid var(--read-rule); }
.ts-star-head { display: flex; gap: 6px; align-items: baseline; flex-wrap: wrap; }
.ts-star-head strong {
  font-size: 13px;
  color: var(--read-heading);
}
.ts-tag {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border-strong);
  color: var(--read-note-accent);
  padding: 1px 6px;
  border-radius: 3px;
  font-size: 12px;
  font-weight: 700;
}
.ts-polarity {
  font-size: 12px;
  padding: 1px 6px;
  border-radius: 3px;
  background: var(--read-overlay-subtle);
  color: var(--read-text-dim);
}
.ts-where {
  font-size: 12px;
  color: var(--read-text-dim);
  margin-left: auto;
}
.ts-desc {
  margin: 4px 0 0 0;
  font-size: 12px;
  line-height: 1.5;
  color: var(--read-text-soft);
}

/* ── Đại Vận ────────────────────────────────────────────────────────────── */
.dv-meta {
  font-size: 13px;
  color: var(--read-text-soft);
  margin: 0;
}
.dv-meta b { color: var(--read-heading); }
.dv-meta small { color: var(--read-text-dim); }
.dai-van-list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 6px;
}
.dv-cycle {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border-strong);
  border-radius: 5px;
  padding: 8px 10px;
  display: flex;
  align-items: center;
  gap: 8px;
  position: relative;
}
.dv-age { display: flex; flex-direction: column; align-items: center; min-width: 46px; }
.dv-age strong {
  font-size: 12px;
  color: var(--read-heading);
}
.dv-age small {
  font-size: 12px;
  color: var(--read-text-dim);
}
.dv-stembr {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0;
}
.dv-stem {
  font-size: 14px;
  color: var(--read-heading);
  font-weight: 700;
}
.dv-branch {
  font-size: 13px;
  color: var(--read-text);
}
.dv-index {
  position: absolute;
  top: 4px;
  right: 6px;
  font-size: 12px;
  color: var(--read-text-dim);
  font-weight: 700;
}
.dv-note {
  font-size: 12px;
  color: var(--read-text-dim);
  font-style: italic;
  margin: 4px 0 0 0;
}

@media (max-width: 720px) {
  .halac-quai-pair { grid-template-columns: 1fr; }
  .halac-arrow { transform: rotate(90deg); }
  .bt-form { grid-template-columns: 1fr; }
  .dm-card { grid-template-columns: 1fr; }
  .dt-trio { grid-template-columns: 1fr; }
  .cc-prosand-cons { grid-template-columns: 1fr; }
}

/* Auspicious day section — separator between Hà Lạc trajectory and date picker */
.bt-auspicious-section {
  margin-top: 2.5rem;
}
.bt-divider {
  border: 0;
  height: 1px;
  background: linear-gradient(90deg, transparent, var(--read-border), transparent);
  margin: 1.5rem 0 1rem;
}

/* Find-hour quiz button + modal */
.bt-hour-uncertain {
  margin: 0.8rem 0;
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
}
.bt-no-hour-btn {
  border-color: var(--read-border-strong);
  color: var(--read-text);
}
.bt-no-hour-modal {
  max-width: 780px;
  width: 100%;
  max-height: 88vh;
  overflow-y: auto;
  border: 1px solid var(--read-border-strong);
  border-radius: 10px;
  padding: 1.2rem;
  box-shadow: var(--read-shadow-card);
}
.nh-title { margin: 0 0 0.4rem; color: var(--read-text); }
.nh-desc { margin: 0 0 0.8rem; color: var(--read-text-dim); font-size: 0.92rem; line-height: 1.5; }
.nh-controls { display: flex; flex-wrap: wrap; align-items: flex-end; gap: 0.7rem; margin-bottom: 0.8rem; }
.nh-gender { display: flex; flex-direction: column; gap: 0.25rem; font-size: 0.86rem; color: var(--read-text-dim); }
.nh-gender select {
  padding: 0.45rem 0.65rem;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-surface);
  color: var(--read-text);
}
.nh-warn {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-rule);
  color: var(--read-text);
  padding: 0.55rem 0.75rem;
  border-radius: 4px;
  font-size: 0.9rem;
  margin: 0.5rem 0 0.8rem;
}
.nh-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 0.6rem;
  margin-bottom: 0.9rem;
}
.nh-card {
  display: flex;
  flex-direction: column;
  gap: 0.2rem;
  padding: 0.6rem 0.75rem;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  color: var(--read-text);
}
.nh-card small { color: var(--read-text-dim); font-size: 0.8rem; }
.nh-note-sm { margin: 0 0 0.6rem; color: var(--read-text-dim); font-size: 0.84rem; }
.nh-card small.nh-alert { color: var(--read-vermilion); font-weight: 600; }
.nh-table-wrap { overflow-x: auto; }
.nh-table { width: 100%; border-collapse: collapse; font-size: 0.86rem; color: var(--read-text); }
.nh-table th, .nh-table td { padding: 0.4rem 0.55rem; border-bottom: 1px solid var(--read-border); text-align: left; }
.nh-table th { color: var(--read-text-dim); font-weight: 600; }
.bt-find-hour {
  padding: 0.5rem 1rem;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  color: var(--read-link);
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.95em;
  font-weight: 500;
}
.bt-find-hour:hover {
  background: var(--read-bg-soft);
  border-color: var(--read-rule);
}
.bt-modal-backdrop {
  position: fixed;
  inset: 0;
  background: var(--read-bg-soft);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}
.bt-modal {
  background: var(--read-bg);
  color: var(--read-text);
  padding: 1.5rem 1.5rem 1rem;
  max-width: 820px;
  width: 100%;
  max-height: 92vh;
  overflow-y: auto;
  border-radius: 10px;
  position: relative;
  border: 1px solid var(--read-border);
  box-shadow: 0 10px 40px var(--read-bg-soft);
}
.bt-modal-close {
  position: absolute;
  top: 0.5rem;
  right: 0.8rem;
  background: transparent;
  border: 0;
  font-size: 1.4em;
  cursor: pointer;
  color: var(--read-text-dim);
}
.bt-modal-close:hover { color: var(--read-heading); }
.bt-pdf-box {
  padding: 0.75rem 0.95rem;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.bt-pdf-note {
  margin: 0;
  font-size: 0.84rem;
  color: var(--read-text-dim);
}
.bt-pdf-quicklinks {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 8px;
}
.bt-pdf-quicklinks a {
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong, var(--read-border));
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-size: 0.82rem;
  font-weight: 600;
  text-decoration: none;
}
.bt-pdf-quicklinks a:hover {
  background: var(--read-surface);
}
.bt-plain-card {
  margin: 0.9rem 0 1rem;
  padding: 0.95rem 1.05rem;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong, var(--read-border));
  background: var(--read-surface);
  color: var(--read-text);
}
.bt-plain-badge {
  display: inline-block;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--read-cite-bg);
  color: var(--read-heading);
}
.bt-plain-title {
  margin: 0.45rem 0 0.25rem;
  font-size: 1.05rem;
  color: var(--read-heading);
}
.bt-plain-metaphor,
.bt-plain-balance {
  margin: 0.25rem 0 0;
  font-size: 0.9rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.bt-plain-imagery {
  margin-top: 0.65rem;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  display: grid;
  gap: 0.3rem;
}
.bt-plain-imagery p {
  margin: 0;
  font-size: 0.85rem;
  line-height: 1.45;
  color: var(--read-text);
}
.bt-three-bridge {
  margin-top: 0.25rem;
  padding-top: 0.45rem;
  border-top: 1px dashed var(--read-border);
  display: grid;
  gap: 0.25rem;
}
.bt-img-guard {
  color: var(--read-text-dim);
}
.bt-cachcuc-dual {
  margin: 0.45rem 0 0.55rem;
  padding: 0.55rem 0.7rem;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  display: grid;
  gap: 0.2rem;
}
.bt-cachcuc-dual p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.45;
  color: var(--read-text);
}
.bt-ts-plain {
  display: block;
  margin-top: 0.2rem;
  font-size: 0.75rem;
  line-height: 1.3;
  color: var(--read-text-dim);
}
.bt-thansat-plain {
  margin: 0.35rem 0;
  padding: 0.45rem 0.65rem;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.bt-thansat-plain p {
  margin: 0;
  font-size: 0.82rem;
  line-height: 1.4;
  color: var(--read-text);
}
.bt-thansat-plain .bt-ts-cue {
  margin-top: 0.15rem;
  color: var(--read-text-dim);
}
.bt-combo-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  margin: 0.1rem 0 0.2rem;
}
.bt-combo-chip {
  display: inline-block;
  padding: 0.12rem 0.5rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  font-size: 0.76rem;
  line-height: 1.35;
}
.bt-plain-spectrum {
  margin-top: 0.75rem;
  display: grid;
  gap: 0.4rem;
}
.bt-axis-row {
  display: grid;
  grid-template-columns: minmax(135px, 1.2fr) minmax(90px, 2fr) 44px;
  align-items: center;
  gap: 0.55rem;
  font-size: 0.84rem;
}
.bt-axis-label { color: var(--read-text); }
.bt-axis-track {
  height: 8px;
  border-radius: 999px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  overflow: hidden;
}
.bt-axis-fill {
  height: 100%;
  background: var(--read-heading);
  border-radius: 999px;
}
.bt-axis-pct {
  text-align: right;
  font-variant-numeric: tabular-nums;
  color: var(--read-heading);
}
.bt-plain-elements {
  margin-top: 0.75rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
}
.bt-plain-el-chip {
  display: flex;
  flex-direction: column;
  padding: 0.35rem 0.65rem;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  font-size: 0.82rem;
}
.bt-plain-el-chip[data-kind="dung"] { background: var(--read-cite-bg); }
.bt-plain-el-chip[data-kind="ky"] { background: var(--read-vermilion-soft); }
.bt-el-role { color: var(--read-text-dim); font-size: 0.75rem; }
.bt-first-glossary {
  margin: 0.65rem 0 0;
  padding: 0.45rem 0.65rem;
  border: 1px solid var(--read-border);
  border-radius: 6px;
  background: var(--read-bg-soft);
  font-size: 0.81rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.bt-first-glossary b {
  color: var(--read-heading);
}
.bt-plain-note {
  margin: 0.65rem 0 0;
  font-size: 0.79rem;
  color: var(--read-text-dim);
}
.bt-plain-classical {
  margin-top: 0.6rem;
  font-size: 0.82rem;
  color: var(--read-text-soft);
}
.bt-plain-classical summary {
  cursor: pointer;
  color: var(--read-heading);
  font-weight: 600;
}
.bt-glossary-list {
  margin: 0.45rem 0 0;
  padding-left: 1.15rem;
  display: grid;
  gap: 0.25rem;
}
.bt-glossary-btn {
  border: 0;
  background: transparent;
  padding: 0;
  font: inherit;
  font-weight: 600;
  color: var(--read-heading);
  cursor: pointer;
}
.tt-plain {
  display: block;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-text);
  margin-bottom: 0.2rem;
}
.tt-tag-sub {
  font-size: 0.75rem;
  opacity: 0.85;
}
.hidden-hanviet {
  color: var(--read-text-dim);
  font-size: 0.75rem;
  font-weight: 400;
}

/* ── Cái Tôi & nước đi 2027 + 2 ngăn học thuật (ADR-0059 / ADR-0060) ── */
.bt-cai-toi {
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 16px;
  border-radius: 14px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
  min-width: 0;
}
.bt-cai-toi-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px 12px;
}
.bt-cai-toi-eyebrow {
  display: block;
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}
.bt-cai-toi-title {
  margin: 2px 0 0;
  font-family: var(--font-display);
  font-size: calc(20px * var(--reading-scale, 1));
  line-height: 1.3;
  color: var(--read-heading);
}
.bt-font-scale-note {
  margin: 0;
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: calc(12px * var(--reading-scale, 1));
  line-height: 1.35;
}
.bt-saved-focus-badge {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 4px 6px;
  margin: 0;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.4;
  min-width: 0;
}
.bt-saved-focus-mark {
  font-weight: 700;
}
.bt-saved-focus-label {
  color: var(--read-text);
  font-weight: 500;
}
.bt-saved-focus-hint {
  color: var(--read-text-dim);
  font-weight: 400;
}
.bt-khay-save-notice {
  margin: 0;
  padding: 8px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-vermilion-text);
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.4;
  min-width: 0;
}
.bt-stage-priorities {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.bt-stage-priorities li {
  padding: 5px 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.35;
}
.bt-priority-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(210px, 1fr));
  gap: 10px;
  min-width: 0;
}
.bt-priority-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  min-width: 0;
}
.bt-priority-card.is-top {
  border-color: var(--read-note-accent);
  background: var(--read-note-bg);
}
.bt-priority-card-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
}
.bt-priority-card-head strong {
  color: var(--read-heading);
  font-size: calc(14px * var(--reading-scale, 1));
}
.bt-priority-badge {
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-note-accent);
  font-size: calc(12px * var(--reading-scale, 1));
  font-weight: 700;
}
.bt-priority-text {
  margin: 0;
  font-size: calc(13px * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
  flex: 1;
}
.bt-priority-btn {
  align-self: flex-start;
  min-height: 44px;
  max-width: 100%;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-link);
  font: inherit;
  font-size: calc(13px * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
  transition: background-color 160ms var(--ease-out-quart, ease-out);
}
.bt-priority-btn:hover,
.bt-priority-btn:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}
.bt-tang7-details {
  border: 1px solid var(--read-border);
  border-radius: 12px;
  background: var(--read-bg-soft);
  overflow: hidden;
}
.bt-tang7-summary {
  display: flex;
  align-items: center;
  min-height: 48px;
  padding: 12px 16px;
  cursor: pointer;
  font-weight: 700;
  font-size: calc(14px * var(--reading-scale, 1));
  color: var(--read-heading);
  background: var(--read-surface-elevated);
  list-style: none;
  user-select: none;
  transition: background-color 160ms var(--ease-out-quart, ease-out);
}
.bt-tang7-summary::-webkit-details-marker {
  display: none;
}
.bt-tang7-summary::after {
  content: "+";
  margin-left: auto;
  font-size: 1.15rem;
  color: var(--read-accent);
}
.bt-tang7-details[open] > .bt-tang7-summary::after {
  content: "−";
}
.bt-tang7-summary:hover,
.bt-tang7-summary:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: -2px;
}
.bt-tang7-body {
  padding: 12px;
}
.bt-academic-drawer {
  border: 1px solid var(--read-border-strong);
  border-radius: 12px;
  background: var(--read-surface);
  overflow: hidden;
}
.bt-academic-summary {
  display: flex;
  align-items: center;
  min-height: 48px;
  padding: 12px 16px;
  cursor: pointer;
  font-weight: 700;
  font-size: calc(15px * var(--reading-scale, 1));
  color: var(--read-heading);
  background: var(--read-surface-elevated);
  list-style: none;
  user-select: none;
  transition: background-color 160ms var(--ease-out-quart, ease-out);
}
.bt-academic-summary::-webkit-details-marker {
  display: none;
}
.bt-academic-summary::after {
  content: "+";
  margin-left: auto;
  font-size: 1.15rem;
  color: var(--read-accent);
}
.bt-academic-drawer[open] > .bt-academic-summary::after {
  content: "−";
}
.bt-academic-summary:hover,
.bt-academic-summary:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: -2px;
}
.bt-academic-body {
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
@media (max-width: 420px) {
  .bt-cai-toi {
    padding: 12px;
  }
  .bt-tang7-body,
  .bt-academic-body {
    padding: 10px 12px;
  }
  .bt-priority-btn {
    width: 100%;
    text-align: center;
  }
}
@media (prefers-reduced-motion: reduce) {
  .bt-bao-menh-pdf-btn,
  .bt-priority-btn,
  .bt-tang7-summary,
  .bt-academic-summary {
    transition: none;
  }
}
</style>
