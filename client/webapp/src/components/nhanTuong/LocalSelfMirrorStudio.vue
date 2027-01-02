<script setup>
/**
 * LocalSelfMirrorStudio.vue — Phòng Tự Soi Tướng Mặt (Tam Đình / Ngũ Nhạc) – Chỉ Tay – Vân Tay
 * chạy 100% cục bộ trên trình duyệt khách (Quyết định 0057).
 *
 * - 0 byte ảnh gửi lên máy chủ, 0 lưu trữ máy chủ, xóa sạch bộ đệm ảnh ngay khi dùng xong.
 * - Xuất luận giải 3 tầng 2027 (Hình 10% < Khí 20% < Thần 30% < Tâm 40%) nối thẳng Trang Hội Tụ.
 */
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue";
import {
  DEFAULT_NGU_NHAC_POINTS,
  DEFAULT_PALM_BOX,
  DEFAULT_TAM_DINH_LINES,
  FP_PATTERN_LABELS,
  PALM_SHAPE_LABELS,
  analyzeFaceCanvasPixels,
  analyzeFingerprintCanvasPixels,
  analyzePalmCanvasPixels,
  buildThreeLayer2027Report,
  normalizeTamDinhLines,
  zeroizeCanvasAndBuffer,
} from "../../utils/nhanTuongLocalAnalyzer.js";
import { suggestTamDinhAndSymmetry } from "../../utils/nhanTuongFaceAuto.js";
import { renderPalmCreaseOverlay } from "../../utils/nhanTuongPalmFilter.js";
import {
  applySafeMacroConstraints,
  measureFingerprintSharpness,
  probeCameraTrackCapabilities,
} from "../../utils/nhanTuongFpSharpness.js";
import { buildLocalStationFacts, matchLocalStationCards } from "../../utils/nhanTuongAstEval.js";
import localAstPack from "../../data/nhanTuongTuSoiCards.json";
import face3dAstPack from "../../data/nhanTuongFace3dCards.json";
import khiSacHandbook from "../../data/nhanTuongKhiSacHandbook.json";
import { clearLocalMirrorSummary, saveLocalMirrorSummary } from "../../utils/localMirrorBridge.js";
import { buildSevenDayPlanIcs } from "../../utils/nhanTuongCalendar.js";
import { shareOrDownloadMirrorCardPng } from "../../utils/nhanTuongCardPng.js";
import { measureMicrophone5s } from "../../utils/nhanTuongVoiceMeter.js";
import VoiceReadingPrompts from "./VoiceReadingPrompts.vue";
import VoiceBreathGuide from "./VoiceBreathGuide.vue";
import NtTrace3LayerDrawer from "./NtTrace3LayerDrawer.vue";
import FaceIdGuidedScanner from "./FaceIdGuidedScanner.vue";
import EyeShenMirrorCard from "./EyeShenMirrorCard.vue";
import KhiSac24TietMirrorCard from "./KhiSac24TietMirrorCard.vue";
import BanTay3dMirrorCard from "./BanTay3dMirrorCard.vue";
import BeforeAfterCompareSlider from "./BeforeAfterCompareSlider.vue";
import Avatar3dGiftStudio from "./Avatar3dGiftStudio.vue";
import { analyzeEyeShen } from "../../utils/nhanTuongEyeShenAnalyzer.js";
import { analyzeKhiSac24Tiet } from "../../utils/nhanTuongKhiSacAnalyzer.js";
import { analyzeBanTay3d } from "../../utils/nhanTuongBanTay3dAnalyzer.js";
import { resolveTermFromDate } from "../../utils/tietKhiGreeting0062.js";
import { buildDeepPortrait0069 } from "../../utils/nhanTuongDeepPortrait0069.js";
import { buildNhanTuong6dFromStudio } from "../../utils/nhanTuong6dEmitter.js";
import { listEntries as listVaultEntries, wipeVault as wipeBestFrameVault } from "../../utils/nhanTuongBestFrameVault.js";
import { currentUser, isAuthenticated, sessionToken } from "../../stores/authStore.js";
import { activePerson } from "../../stores/userDataStore.js";
import { useSoulmateProfile } from "../../composables/useSoulmateProfile.js";

const props = defineProps({
  singleImageTrigger: {
    type: Number,
    default: 0,
  },
});

const emit = defineEmits(["open-hoi-tu", "report-ready", "update-layer8"]);

const faceScanAdvancedOpen = ref(false);
const eyeShenDrawerOpen = ref(false);
const khiSacDrawerOpen = ref(false);
const banTayDrawerOpen = ref(false);
const vaultDrawerOpen = ref(false);
const avatarDrawerOpen = ref(false);
const vaultConsent = ref(false);
const vaultEntries = ref([]);
const lastFace3dFacts = ref(null);
const lastFace3dRawMetrics = ref(null);
const lastFace3dEyeShen = ref(null);
const lastFace3dSummary = ref(null);
const deepPortrait = ref(null);
const clampUnit = (v) => (Number.isFinite(v) ? Math.max(0, Math.min(1, v)) : null);
const eyeShenAnalysis = computed(() => {
  const directEyeShen = lastFace3dEyeShen.value;
  if (
    directEyeShen &&
    typeof directEyeShen === "object" &&
    Array.isArray(directEyeShen.pillars) &&
    directEyeShen.pillars.length > 0
  ) {
    return directEyeShen;
  }
  const m = lastFace3dRawMetrics.value;
  if (m && typeof m === "object") {
    const leftOpen = Number.isFinite(m.khe_mat?.leftOpenRatio)
      ? clampUnit(m.khe_mat.leftOpenRatio / 0.42)
      : null;
    const rightOpen = Number.isFinite(m.khe_mat?.rightOpenRatio)
      ? clampUnit(m.khe_mat.rightOpenRatio / 0.42)
      : null;
    const khiSacAvailable = m.khi_sac_dong?.available === true;
    const bright =
      khiSacAvailable && Number.isFinite(m.khi_sac_dong.brightness)
        ? clampUnit(m.khi_sac_dong.brightness / 255)
        : null;
    const contrast =
      khiSacAvailable && Number.isFinite(m.khi_sac_dong.contrast)
        ? clampUnit(m.khi_sac_dong.contrast / 100)
        : null;
    const lidTension =
      m.co_bieu_cam_52?.available === true && Number.isFinite(m.co_bieu_cam_52.tensionScore)
        ? clampUnit(m.co_bieu_cam_52.tensionScore / 100)
        : null;
    const input = {
      // Giữ trung thực chế độ ảnh tĩnh (trần 65%) cho tới khi có chuỗi nhịp chớp & tâm nhìn động.
      mode: "single_image_static",
    };
    if (leftOpen !== null) input.leftEyeOpenness = leftOpen;
    if (rightOpen !== null) input.rightEyeOpenness = rightOpen;
    if (lidTension !== null) input.lidTension = lidTension;
    if (bright !== null) {
      input.leftEyeBrightness = bright;
      input.rightEyeBrightness = bright;
    }
    if (contrast !== null) input.scleraContrast = contrast;
    return analyzeEyeShen(input);
  }
  return analyzeEyeShen({ mode: "single_image_static" });
});

function buildKhiSacAwaitingImageAnalysis(tietKhiIndex) {
  const handbookSection = khiSacHandbook?.cam_nang_khi_sac_ngu_hanh || {};
  const pillars = (Array.isArray(khiSacHandbook?.pillars) ? khiSacHandbook.pillars : []).map((p) => ({
    key: String(p.pillar_id || ""),
    titleVi: String(p.title_vi || ""),
    subtitleVi: String(p.classic_axis_vi || ""),
    measured: false,
    score: null,
    status: "pending",
    statusLabelVi: "Chưa đủ dữ kiện",
    observationVi: String(p.honest_limit_vi || ""),
    honestLimitVi: String(p.honest_limit_vi || ""),
    careTipVi: "",
    whyRootVi: "",
    sourceBookVi: "",
    sourceQuoteZh: "",
  }));
  return {
    mode: "awaiting_image",
    dynamicQualified: false,
    tietKhiIndex,
    confidenceCapPct: 65,
    confidencePct: 0,
    overallScore: null,
    limitationNoteVi:
      "Chưa có ảnh khuôn mặt hoặc dữ liệu ánh sáng tại máy. Hệ thống giữ độ tin cậy 0% / 65% và không tự sinh điểm sắc diện.",
    summaryVi:
      "Chưa đủ dữ kiện ánh sáng để tổng hợp khí sắc vùng mặt; hãy quét khuôn mặt hoặc chọn ảnh dưới ánh sáng ban ngày tự nhiên.",
    disclaimerVi:
      "Tham khảo thư giãn phi y tế tại thiết bị; không thay thế bác sĩ, không chẩn đoán bệnh và không gắn định mệnh.",
    pillars,
    matchedCards: [],
    handbookTitleVi: String(handbookSection.title_vi || ""),
    handbookSummaryVi: String(handbookSection.summary_vi || ""),
    contrastPairs: Array.isArray(handbookSection.contrast_pairs) ? handbookSection.contrast_pairs : [],
  };
}

const khiSacAnalysis = computed(() => {
  const tietKhiIndex = resolveTermFromDate().index;
  const lighting = lastStats.face?.lighting;
  const rawKs = lastFace3dRawMetrics.value?.khi_sac_dong;
  const validManualLighting =
    lighting && lighting.available !== false && Number.isFinite(lighting.brightness)
      ? lighting
      : null;
  const rawKsPresent = Boolean(rawKs && typeof rawKs === "object");
  const rawKsHasMetric =
    rawKsPresent &&
    rawKs.available === true &&
    (Number.isFinite(rawKs.brightness) ||
      Number.isFinite(rawKs.evennessScore) ||
      Number.isFinite(rawKs.shadowDelta));
  // Đồng bộ điều kiện #2322: khi m18.khi_sac_dong báo available === false (hoặc thiếu số liệu hữu hạn) thì khóa fail-closed, không rơi về faceResult.lighting.
  const lightingSrc = rawKsPresent
    ? (rawKsHasMetric ? rawKs : null)
    : validManualLighting;
  if (!lightingSrc) {
    return buildKhiSacAwaitingImageAnalysis(tietKhiIndex);
  }
  const isManualLighting = lightingSrc === validManualLighting;
  const ksInput = {
    mode: "single_image_static",
    tietKhiIndex,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    balancedPosture: Boolean(postureSteady.value),
    // Lóa sáng không phải đèn nhấp nháy; ghi nhận riêng bên dưới nếu isOverExposed.
    lightingFlicker: false,
  };
  // rawKs.contrast từ FaceIdGuidedScanner là độ nét ảnh (sharpness), không phải độ lệch sáng.
  if (isManualLighting && Number.isFinite(lightingSrc.contrast)) {
    ksInput.clarityScore = clampUnit(lightingSrc.contrast / 72);
  }
  if (lightingSrc.isUnevenLight) {
    ksInput.lightingEvenness = 0.35;
  } else if (Number.isFinite(lightingSrc.evennessScore)) {
    ksInput.lightingEvenness = clampUnit(lightingSrc.evennessScore / 100);
  } else if (Number.isFinite(lightingSrc.shadowDelta)) {
    ksInput.lightingEvenness = clampUnit(1 - lightingSrc.shadowDelta / 80);
  }
  ksInput.naturalDaylight = !lightingSrc.isLowLight;
  const result = analyzeKhiSac24Tiet(ksInput);
  if (lightingSrc.isOverExposed) {
    return {
      ...result,
      confidencePct: Math.max(0, Math.min(result.confidenceCapPct, Math.round(result.confidencePct - 10))),
      limitationNoteVi: `${result.limitationNoteVi} Lưu ý: ánh sáng hơi gắt dễ lóa sắc da thật; hãy lùi nhẹ khỏi nguồn đèn chiếu thẳng.`,
    };
  }
  return result;
});

const banTay3dAnalysis = computed(() => {
  const parsedRatio2d4d = parseOptionalNumberInRange(ratio2d4d.value, 0.75, 1.2);
  const manualRulerUsed = parsedRatio2d4d !== null;
  const hasRealHandCapture = Boolean(hasLocalImage.palm);
  if (!hasRealHandCapture) {
    const emptyBt = analyzeBanTay3d({
      mode: "single_image_2d_flat",
      hasWorldLandmarks: false,
      manualRulerUsed,
      sleepHours: sleepHours.value,
      stressLevel: stressLevel.value,
      lightingEven: true,
    });
    const manualNote = manualRulerUsed
      ? " Giá trị tự đo bằng thước tay chỉ đạt độ tin cậy lặp lại khoảng 46% nên không được dùng để mở điểm hay suy đoán."
      : "";
    return {
      ...emptyBt,
      confidencePct: 0,
      confidenceCapPct: 65,
      matchedCards: [],
      limitationNoteVi: `Cần ảnh hoặc quét bàn tay để đo; chưa có ảnh bàn tay và chưa đủ 21 khớp nên giữ độ tin cậy 0% / 65%.${manualNote}`,
    };
  }
  const palmGeometryReady = hasRealHandCapture;
  const livePalmRatio =
    lastStats.palm?.palmRatio ??
    analyzePalmCanvasPixels(memoryBuffers.palm, palmBox, manualPalmShape.value).palmRatio;
  const clarity = lastStats.palm?.clarity;
  const btInput = {
    mode: "single_image_2d_flat",
    hasWorldLandmarks: false,
    manualRulerUsed,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    lightingEven: clarity ? clarity.level !== "thieu_sang" : true,
  };
  if (palmGeometryReady) {
    btInput.palmAspectRatio = livePalmRatio;
  }
  if (parsedRatio2d4d !== null) {
    btInput.ratio2d4d = parsedRatio2d4d;
  }
  if (clarity && Number.isFinite(clarity.score)) {
    btInput.creaseClarityScore = Math.min(20, clarity.score);
  }
  return analyzeBanTay3d(btInput);
});

async function refreshVaultEntries() {
  try {
    const res = await listVaultEntries();
    vaultEntries.value = Array.isArray(res) ? res : [];
  } catch {
    vaultEntries.value = [];
  }
}

async function onVaultToggle(ev) {
  vaultDrawerOpen.value = Boolean(ev?.target?.open);
  if (vaultDrawerOpen.value) {
    await refreshVaultEntries();
  }
}

async function onVaultWipe() {
  try {
    await wipeBestFrameVault();
  } catch {
    /* bỏ qua khi môi trường không hỗ trợ IndexedDB */
  }
  vaultEntries.value = [];
}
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

async function onFaceScanComplete(payload) {
  if (!payload || typeof payload !== "object") return;
  if (payload.mode === "3d_478" && payload.astFacts3d?.face3d?.available) {
    lastFace3dFacts.value = payload.astFacts3d;
    lastFace3dRawMetrics.value = payload.metrics18 || null;
    lastFace3dEyeShen.value = payload.eyeShen || null;
    lastFace3dSummary.value = {
      frameCount: Number(payload.frameCount) || 0,
      confidence: String(payload.confidence || "trung_binh"),
      symmetryScore: Number(payload.metrics18?.can_xung_3d?.score) || 0,
    };
  }
  if (payload.layer8Payload) {
    emit("update-layer8", payload.layer8Payload);
    await soulmateProfile.saveLayer("body_mirror", payload.layer8Payload, {
      sessionToken: sessionToken.value || "",
    });
  }
  if (payload.summary?.brightnessAvg >= 115) {
    sleepHours.value = Math.max(sleepHours.value, 7);
  }
  generateLocalReport();
}

const activeStation = ref("face");
const bufferClearedNotice = ref("");
const localError = ref("");
const report = ref(null);
const reportAstAllCards = ref([]);
const reportAstVisibleLimit = ref(6);
const reportAstCards = computed(() => reportAstAllCards.value.slice(0, reportAstVisibleLimit.value));
const reportStationFlags = ref({ face: false, palm: false, fp: false, voice: false });
const sentToHoiTu = ref(false);
const copyNotice = ref("");
const doneHabits = ref([]);
let copyNoticeTimer = null;
let clickSuppressTimer = null;
let dragState = null;
let suppressNextClick = false;

const faceCanvasRef = ref(null);
const palmCanvasRef = ref(null);
const palmOverlayCanvasRef = ref(null);
const fpCanvasRef = ref(null);
const fpLoupeCanvasRef = ref(null);
const videoRef = ref(null);

const cameraOpen = ref(false);
const cameraTarget = ref("face");
const cameraFacing = ref("user");
const cameraCaps = reactive({
  supportsTorch: false,
  supportsContinuousFocus: false,
  supportsZoom: false,
});
const cameraTorchOn = ref(false);
let cameraStream = null;
let cameraSession = 0;
let isUnmounted = false;

const LOCAL_AST_CARDS = [
  ...(Array.isArray(localAstPack?.cards) ? localAstPack.cards : []),
  ...(Array.isArray(face3dAstPack?.cards) ? face3dAstPack.cards : []),
];
const STATION_BADGE_LABELS = Object.freeze({
  face: "Mặt",
  face_3d: "Mặt 3D",
  palm: "Chỉ tay",
  fp: "Vân tay",
  voice: "Thanh âm",
  general: "Chung",
});
const FP_SHARPNESS_LABELS = Object.freeze({
  qua_mo: "Quá mờ",
  hoi_mo: "Hơi mờ",
  dat: "Đạt",
  rat_net: "Rất nét",
});
const faceAutoResult = ref(null);
const showPalmCreaseFilter = ref(false);
const palmCreaseResult = ref(null);
const fpSharpness = ref(null);
const liveFpSharpness = ref(null);
let fpPreviewTimer = null;

const lines = reactive({ ...DEFAULT_TAM_DINH_LINES });
const nguNhac = reactive({
  nam: { ...DEFAULT_NGU_NHAC_POINTS.nam },
  dong: { ...DEFAULT_NGU_NHAC_POINTS.dong },
  trung: { ...DEFAULT_NGU_NHAC_POINTS.trung },
  tay: { ...DEFAULT_NGU_NHAC_POINTS.tay },
  bac: { ...DEFAULT_NGU_NHAC_POINTS.bac },
});
const selectedPeak = ref("trung");
const distanceCm = ref(150);

const palmBox = reactive({ ...DEFAULT_PALM_BOX });
const manualPalmShape = ref("chua_ro");
const showPalmLines = ref(true);
const palmHand = ref("");
const palmLines = reactive({ tam: "", tri: "", sinh: "" });
const ratio2d4d = ref("");

const manualFpPattern = ref("chua_ro");
const fpFingerCount = ref(1);
const breathRatePerMin = ref("");
const sleepHours = ref(7);
const stressLevel = ref(3);
const postureSteady = ref(true);
const voiceTone = ref("chua_ro");
const voiceMeasuring = ref(false);
const voiceNotice = ref("");
const voiceError = ref("");
const voiceMetrics = ref(null);
let voiceAbortController = null;

function mapSuggestedVoiceTone(code) {
  if (code === "trong_vang" || code === "tram_am") return "am_vung";
  if (code === "nhanh_gap") return "nhanh_cang";
  if (code === "nho_nhe" || code === "khan_tam_thoi") return "khe_met";
  return "";
}

async function runLocalVoiceMeter5s() {
  if (voiceMeasuring.value) return;
  voiceMeasuring.value = true;
  voiceNotice.value = "";
  voiceError.value = "";
  voiceMetrics.value = null;
  const myController = new AbortController();
  voiceAbortController = myController;
  try {
    const res = await measureMicrophone5s({ durationMs: 5000, signal: myController.signal });
    if (isUnmounted || myController.signal.aborted || voiceAbortController !== myController) return;
    const mapped = mapSuggestedVoiceTone(res?.suggestedCode);
    if (mapped) voiceTone.value = mapped;
    if (res && (res.thanhScore > 0 || res.amScore > 0)) {
      voiceMetrics.value = {
        thanhScore: res.thanhScore,
        amScore: res.amScore,
        suggestedAmDuAm: res.suggestedAmDuAm || "chua_ro",
        classicalNoteVi: res.classicalNoteVi || "",
      };
    }
    voiceNotice.value = res?.summaryVi || "Đã đo xong nhịp giọng ngay trên máy (không lưu ghi âm).";
  } catch (err) {
    if (err?.name !== "AbortError" && !isUnmounted && !myController.signal.aborted && voiceAbortController === myController) {
      voiceError.value = "Chưa mở được micro trực tiếp (quyền bị chặn hoặc thiếu thiết bị). Bạn vẫn có thể tự chọn nhịp giọng bên dưới.";
    }
  } finally {
    if (voiceAbortController === myController) {
      voiceMeasuring.value = false;
      voiceAbortController = null;
    }
  }
}

function cancelLocalVoiceMeter() {
  if (voiceAbortController) {
    voiceAbortController.abort();
    voiceAbortController = null;
  }
  voiceMeasuring.value = false;
}

const hasLocalImage = reactive({ face: false, palm: false, fp: false });
const lastStats = reactive({ face: null, palm: null, fp: null });

const NGU_NHAC_KEYS = ["nam", "dong", "trung", "tay", "bac"];

function parseOptionalNumberInRange(raw, min, max) {
  if (raw === "" || raw === null || raw === undefined || typeof raw === "boolean") return null;
  const n = Number(raw);
  if (!Number.isFinite(n) || n < min || n > max) return null;
  return n;
}

const stationReady = computed(() => ({
  face:
    hasLocalImage.face ||
    lines.hairline !== DEFAULT_TAM_DINH_LINES.hairline ||
    lines.brow !== DEFAULT_TAM_DINH_LINES.brow ||
    lines.noseBase !== DEFAULT_TAM_DINH_LINES.noseBase ||
    lines.chin !== DEFAULT_TAM_DINH_LINES.chin ||
    NGU_NHAC_KEYS.some(
      (k) =>
        Math.abs(nguNhac[k].x - DEFAULT_NGU_NHAC_POINTS[k].x) > 1e-4 ||
        Math.abs(nguNhac[k].y - DEFAULT_NGU_NHAC_POINTS[k].y) > 1e-4,
    ) ||
    distanceCm.value !== 150,
  palm:
    hasLocalImage.palm ||
    manualPalmShape.value !== "chua_ro" ||
    palmBox.knuckleY !== DEFAULT_PALM_BOX.knuckleY ||
    palmBox.wristY !== DEFAULT_PALM_BOX.wristY ||
    palmBox.middleTipY !== DEFAULT_PALM_BOX.middleTipY ||
    palmHand.value === "left" ||
    palmHand.value === "right" ||
    Boolean(palmLines.tam || palmLines.tri || palmLines.sinh) ||
    parseOptionalNumberInRange(ratio2d4d.value, 0.75, 1.2) !== null,
  fp: hasLocalImage.fp || manualFpPattern.value !== "chua_ro" || fpFingerCount.value !== 1,
  voice:
    voiceMetrics.value !== null ||
    voiceTone.value !== "chua_ro" ||
    parseOptionalNumberInRange(breathRatePerMin.value, 8, 30) !== null,
}));

function resetFaceFrame() {
  Object.assign(lines, DEFAULT_TAM_DINH_LINES);
  nguNhac.nam = { ...DEFAULT_NGU_NHAC_POINTS.nam };
  nguNhac.dong = { ...DEFAULT_NGU_NHAC_POINTS.dong };
  nguNhac.trung = { ...DEFAULT_NGU_NHAC_POINTS.trung };
  nguNhac.tay = { ...DEFAULT_NGU_NHAC_POINTS.tay };
  nguNhac.bac = { ...DEFAULT_NGU_NHAC_POINTS.bac };
  distanceCm.value = 150;
  faceAutoResult.value = null;
  recalcStation("face");
}

function resetPalmFrame() {
  Object.assign(palmBox, DEFAULT_PALM_BOX);
  manualPalmShape.value = "chua_ro";
  recalcStation("palm");
}

function runAutoFaceGuide() {
  if (!memoryBuffers.face) return;
  const res = suggestTamDinhAndSymmetry(memoryBuffers.face);
  faceAutoResult.value = res;
  if (res?.available && res.lines) {
    Object.assign(lines, normalizeTamDinhLines(res.lines));
    recalcStation("face");
  }
}

function refreshPalmOverlay() {
  const overlay = palmOverlayCanvasRef.value;
  if (!showPalmCreaseFilter.value || !hasLocalImage.palm || !memoryBuffers.palm) {
    if (overlay) zeroizeCanvasAndBuffer(overlay, overlay.getContext?.("2d"), null);
    palmCreaseResult.value = null;
    return;
  }
  const res = renderPalmCreaseOverlay(overlay, memoryBuffers.palm, palmBox);
  palmCreaseResult.value = {
    available: Boolean(res?.available),
    clarityBand: res?.clarityBand || "mo",
    creaseDensityPct: Number(res?.creaseDensityPct || 0),
    guidanceVi: String(res?.guidanceVi || ""),
  };
}

watch(showPalmCreaseFilter, () => {
  refreshPalmOverlay();
});

// Chỉ giữ dữ liệu ảnh tạm trên RAM của tab đang mở (không gắn vào DOM URL dài hạn hay gửi mạng).
const memoryBuffers = { face: null, palm: null, fp: null };

const NGU_NHAC_LIST = [
  { id: "nam", label: "Trán", short: "T" },
  { id: "dong", label: "Gò má trái", short: "G1" },
  { id: "trung", label: "Mũi", short: "M" },
  { id: "tay", label: "Gò má phải", short: "G2" },
  { id: "bac", label: "Cằm", short: "C" },
];

const displayLines = computed(() => normalizeTamDinhLines(lines));
const tamDinhPct = computed(() => {
  const n = displayLines.value;
  const u = n.brow - n.hairline;
  const m = n.noseBase - n.brow;
  const l = n.chin - n.noseBase;
  const total = Math.max(u + m + l, 1e-6);
  return {
    thuong: Math.round((u / total) * 100),
    trung: Math.round((m / total) * 100),
    ha: Math.round((l / total) * 100),
  };
});

const LINE_KEYS = ["hairline", "brow", "noseBase", "chin"];
const LINE_LIMITS = {
  hairline: [0.05, 0.32],
  brow: [0.24, 0.52],
  noseBase: [0.52, 0.78],
  chin: [0.76, 0.97],
};
const FP_QUICK_PATTERNS = [
  { code: "arch", label: "Vòm (~6,5%)" },
  { code: "loop", label: "Móc (~67,5%)" },
  { code: "whorl", label: "Xoáy (~26,0%)" },
];
const PALM_LINE_OPTIONS = [
  { value: "", label: "Chưa chọn" },
  { value: "ro", label: "Rõ" },
  { value: "ngan", label: "Ngắn" },
  { value: "dut_quang", label: "Đứt quãng" },
];
const FP_FINGER_COUNTS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
const previewFpCode = computed(() => {
  if (manualFpPattern.value !== "chua_ro") return manualFpPattern.value;
  const autoCode = lastStats.fp?.patternHint;
  return autoCode === "arch" || autoCode === "loop" || autoCode === "whorl" ? autoCode : "loop";
});

const selfieWarning = computed(() => Number(distanceCm.value) > 0 && Number(distanceCm.value) < 100);

function drawCanvasFromBuffer(kind) {
  const canvas =
    kind === "face" ? faceCanvasRef.value : kind === "palm" ? palmCanvasRef.value : fpCanvasRef.value;
  if (!canvas || typeof canvas.getContext !== "function") return;
  const buf = memoryBuffers[kind];
  if (!buf) return;
  canvas.width = buf.width;
  canvas.height = buf.height;
  const ctx = canvas.getContext("2d");
  if (!ctx || typeof ctx.putImageData !== "function") return;
  ctx.putImageData(buf, 0, 0);

  if (kind === "fp" && fpLoupeCanvasRef.value && typeof fpLoupeCanvasRef.value.getContext === "function") {
    const loupe = fpLoupeCanvasRef.value;
    loupe.width = 160;
    loupe.height = 160;
    const lctx = loupe.getContext("2d");
    if (lctx && typeof lctx.drawImage === "function") {
      const side = Math.min(buf.width, buf.height) * 0.48;
      const sx = (buf.width - side) / 2;
      const sy = (buf.height - side) / 2;
      lctx.clearRect(0, 0, 160, 160);
      lctx.drawImage(canvas, sx, sy, side, side, 0, 0, 160, 160);
    }
  }
}

function recalcStation(kind) {
  if (kind === "face") {
    lastStats.face = analyzeFaceCanvasPixels(memoryBuffers.face, lines, nguNhac, distanceCm.value);
  } else if (kind === "palm") {
    lastStats.palm = analyzePalmCanvasPixels(memoryBuffers.palm, palmBox, manualPalmShape.value);
    refreshPalmOverlay();
  } else if (kind === "fp") {
    lastStats.fp = analyzeFingerprintCanvasPixels(memoryBuffers.fp);
    fpSharpness.value = memoryBuffers.fp ? measureFingerprintSharpness(memoryBuffers.fp) : null;
  }
}

function getSvgRelativePoint(svg, event) {
  if (!svg || typeof svg.getBoundingClientRect !== "function") return null;
  const rect = svg.getBoundingClientRect();
  if (!rect.width || !rect.height) return null;
  return {
    x: Math.max(0.08, Math.min(0.92, (event.clientX - rect.left) / rect.width)),
    y: Math.max(0.05, Math.min(0.97, (event.clientY - rect.top) / rect.height)),
  };
}

function applyDragPosition(pt) {
  if (!dragState || !pt) return;
  if (dragState.kind === "peak") {
    nguNhac[dragState.key] = { x: pt.x, y: Math.max(0.08, Math.min(0.94, pt.y)) };
    recalcStation("face");
  } else if (dragState.kind === "line") {
    const [lo, hi] = LINE_LIMITS[dragState.key];
    lines[dragState.key] = Math.round(Math.max(lo, Math.min(hi, pt.y)) * 100) / 100;
    recalcStation("face");
  }
}

function onOverlayPointerDown(event) {
  const svg = event.currentTarget;
  const pt = getSvgRelativePoint(svg, event);
  if (!pt) return;
  let bestPeak = null;
  let bestPeakDist = 0.08;
  for (const peak of NGU_NHAC_LIST) {
    const p = nguNhac[peak.id];
    const d = Math.hypot(pt.x - p.x, pt.y - p.y);
    if (d < bestPeakDist) {
      bestPeakDist = d;
      bestPeak = peak.id;
    }
  }
  if (bestPeak) {
    selectedPeak.value = bestPeak;
    dragState = { kind: "peak", key: bestPeak, moved: false };
    suppressNextClick = true;
    svg.setPointerCapture?.(event.pointerId);
    applyDragPosition(pt);
    return;
  }
  let bestLine = null;
  let bestLineDist = 0.05;
  const cur = displayLines.value;
  for (const key of LINE_KEYS) {
    const d = Math.abs(pt.y - cur[key]);
    if (d < bestLineDist) {
      bestLineDist = d;
      bestLine = key;
    }
  }
  if (bestLine) {
    dragState = { kind: "line", key: bestLine, moved: false };
    suppressNextClick = true;
    svg.setPointerCapture?.(event.pointerId);
    applyDragPosition(pt);
  }
}

function onOverlayPointerMove(event) {
  if (!dragState) return;
  const pt = getSvgRelativePoint(event.currentTarget, event);
  if (!pt) return;
  dragState.moved = true;
  applyDragPosition(pt);
}

function onOverlayPointerUp(event) {
  if (!dragState) return;
  event.currentTarget?.releasePointerCapture?.(event.pointerId);
  dragState = null;
  if (event.type === "pointercancel") {
    suppressNextClick = false;
    if (clickSuppressTimer) {
      clearTimeout(clickSuppressTimer);
      clickSuppressTimer = null;
    }
    return;
  }
  if (clickSuppressTimer) clearTimeout(clickSuppressTimer);
  clickSuppressTimer = setTimeout(() => {
    suppressNextClick = false;
    clickSuppressTimer = null;
  }, 0);
}

function handleSvgClick(event) {
  if (suppressNextClick) {
    suppressNextClick = false;
    if (clickSuppressTimer) {
      clearTimeout(clickSuppressTimer);
      clickSuppressTimer = null;
    }
    return;
  }
  if (dragState) return;
  const pt = getSvgRelativePoint(event.currentTarget, event);
  if (!pt) return;
  nguNhac[selectedPeak.value] = { x: pt.x, y: Math.max(0.08, Math.min(0.94, pt.y)) };
  recalcStation("face");
}

function decodeBlobToLocalBuffer(kind, file) {
  return new Promise((resolve, reject) => {
    if (!file || typeof URL === "undefined" || typeof Image === "undefined") {
      reject(new Error("Trình duyệt chưa hỗ trợ đọc ảnh cục bộ."));
      return;
    }
    const objUrl = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      try {
        const maxSide = 480;
        const scale = Math.min(1, maxSide / Math.max(img.naturalWidth || 1, img.naturalHeight || 1));
        const w = Math.max(16, Math.round((img.naturalWidth || 320) * scale));
        const h = Math.max(16, Math.round((img.naturalHeight || 320) * scale));
        const scratch = document.createElement("canvas");
        scratch.width = w;
        scratch.height = h;
        const sctx = scratch.getContext("2d");
        if (!sctx) throw new Error("Không khởi tạo được bộ đệm hình cục bộ.");
        sctx.drawImage(img, 0, 0, w, h);
        const imgData = sctx.getImageData(0, 0, w, h);
        // Giải phóng ngay canvas trung gian; chỉ giữ 1 bản thu nhỏ trong RAM tab
        zeroizeCanvasAndBuffer(scratch, sctx, null);
        if (memoryBuffers[kind]?.data?.fill) memoryBuffers[kind].data.fill(0);
        if (kind === "face") faceAutoResult.value = null;
        memoryBuffers[kind] = imgData;
        hasLocalImage[kind] = true;
        activeStation.value = kind;
        drawCanvasFromBuffer(kind);
        recalcStation(kind);
        bufferClearedNotice.value = "";
        localError.value = "";
        resolve();
      } catch (err) {
        reject(err);
      } finally {
        URL.revokeObjectURL(objUrl);
      }
    };
    img.onerror = () => {
      URL.revokeObjectURL(objUrl);
      reject(new Error("Chưa đọc được định dạng ảnh này. Bạn hãy thử ảnh JPG/PNG hoặc chế độ tự chỉnh."));
    };
    img.src = objUrl;
  });
}

async function onPickLocalFile(kind, event) {
  const file = event?.target?.files?.[0];
  if (event?.target) event.target.value = "";
  if (!file) return;
  try {
    await decodeBlobToLocalBuffer(kind, file);
  } catch (err) {
    localError.value = err?.message || "Chưa đọc được ảnh trên máy.";
  }
}

function stopLiveFpMeter() {
  if (fpPreviewTimer) {
    clearInterval(fpPreviewTimer);
    fpPreviewTimer = null;
  }
  liveFpSharpness.value = null;
}

function sampleLiveFpSharpness() {
  if (isUnmounted || !cameraOpen.value || cameraTarget.value !== "fp") return;
  const video = videoRef.value;
  if (!video || !video.videoWidth || !video.videoHeight) return;
  const w = 160;
  const h = Math.max(60, Math.min(160, Math.round((video.videoHeight / video.videoWidth) * w)));
  const scratch = document.createElement("canvas");
  scratch.width = w;
  scratch.height = h;
  const sctx = scratch.getContext("2d");
  if (!sctx) return;
  let sample = null;
  try {
    sctx.drawImage(video, 0, 0, w, h);
    sample = sctx.getImageData(0, 0, w, h);
    const res = measureFingerprintSharpness(sample, { zeroizeInput: true });
    liveFpSharpness.value = {
      score: res.score,
      level: res.level,
      isReadyForLoupe: res.isReadyForLoupe,
      exposureIssue: res.exposureIssue,
      guidanceVi: res.guidanceVi,
    };
  } catch {
    // Bỏ qua khung hình chưa sẵn sàng
  } finally {
    zeroizeCanvasAndBuffer(scratch, sctx, sample);
  }
}

function stopLocalCamera() {
  cameraSession += 1;
  stopLiveFpMeter();
  if (cameraStream && typeof cameraStream.getTracks === "function") {
    for (const tr of cameraStream.getTracks()) tr.stop();
  }
  cameraStream = null;
  cameraOpen.value = false;
  cameraTorchOn.value = false;
  cameraCaps.supportsTorch = false;
  cameraCaps.supportsContinuousFocus = false;
  cameraCaps.supportsZoom = false;
  if (videoRef.value) videoRef.value.srcObject = null;
}

async function toggleCameraTorch() {
  const track = cameraStream?.getVideoTracks?.()?.[0];
  if (!track || !cameraCaps.supportsTorch) return;
  const next = !cameraTorchOn.value;
  const ok = await applySafeMacroConstraints(track, { torch: next });
  if (ok) cameraTorchOn.value = next;
}

async function openLocalCamera(kind) {
  localError.value = "";
  cameraTarget.value = kind;
  cameraFacing.value = kind === "face" ? "user" : "environment";
  if (!navigator?.mediaDevices?.getUserMedia) {
    localError.value = "Trình duyệt nhúng hiện chưa mở được camera trực tiếp. Hãy bấm nút Camera gốc điện thoại ở bên dưới.";
    return;
  }
  stopLocalCamera();
  const mySession = ++cameraSession;
  let stream = null;
  try {
    stream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: { ideal: cameraFacing.value } },
      audio: false,
    });
    if (isUnmounted || mySession !== cameraSession) {
      if (typeof stream?.getTracks === "function") {
        for (const tr of stream.getTracks()) tr.stop();
      }
      return;
    }
    cameraStream = stream;
    cameraOpen.value = true;
    const videoTrack = typeof stream.getVideoTracks === "function" ? stream.getVideoTracks()[0] : null;
    if (videoTrack) {
      const probed = probeCameraTrackCapabilities(videoTrack);
      cameraCaps.supportsTorch = probed.supportsTorch;
      cameraCaps.supportsContinuousFocus = probed.supportsContinuousFocus;
      cameraCaps.supportsZoom = probed.supportsZoom;
      if (kind === "fp" || kind === "palm") {
        void applySafeMacroConstraints(videoTrack);
      }
    }
    await nextTick();
    if (isUnmounted || mySession !== cameraSession) {
      stopLocalCamera();
      return;
    }
    if (videoRef.value) {
      videoRef.value.srcObject = stream;
      await videoRef.value.play?.();
    }
    if (kind === "fp" && !isUnmounted && mySession === cameraSession) {
      stopLiveFpMeter();
      sampleLiveFpSharpness();
      fpPreviewTimer = setInterval(sampleLiveFpSharpness, 700);
    }
  } catch {
    if (typeof stream?.getTracks === "function") {
      for (const tr of stream.getTracks()) tr.stop();
    }
    if (mySession === cameraSession && !isUnmounted) {
      cameraStream = null;
      cameraOpen.value = false;
      localError.value = "Không mở được quyền camera trực tiếp. Bạn vẫn có thể chụp bằng Camera gốc điện thoại ngay bên dưới.";
    }
  }
}

function captureLocalFrame() {
  const video = videoRef.value;
  if (!video || !cameraOpen.value) return;
  const vw = video.videoWidth || 320;
  const vh = video.videoHeight || 320;
  const scale = Math.min(1, 480 / Math.max(vw, vh));
  const w = Math.max(16, Math.round(vw * scale));
  const h = Math.max(16, Math.round(vh * scale));
  const scratch = document.createElement("canvas");
  scratch.width = w;
  scratch.height = h;
  const sctx = scratch.getContext("2d");
  if (!sctx) return;
  try {
    sctx.drawImage(video, 0, 0, w, h);
    const kind = cameraTarget.value;
    if (memoryBuffers[kind]?.data?.fill) memoryBuffers[kind].data.fill(0);
    if (kind === "face") faceAutoResult.value = null;
    memoryBuffers[kind] = sctx.getImageData(0, 0, w, h);
    hasLocalImage[kind] = true;
    activeStation.value = kind;
    drawCanvasFromBuffer(kind);
    recalcStation(kind);
    bufferClearedNotice.value = "";
  } finally {
    zeroizeCanvasAndBuffer(scratch, sctx, null);
    stopLocalCamera();
  }
}

function clearStationBuffer(kind) {
  const canvas =
    kind === "face" ? faceCanvasRef.value : kind === "palm" ? palmCanvasRef.value : fpCanvasRef.value;
  zeroizeCanvasAndBuffer(canvas, canvas?.getContext?.("2d"), memoryBuffers[kind]);
  if (kind === "palm" && palmOverlayCanvasRef.value) {
    zeroizeCanvasAndBuffer(palmOverlayCanvasRef.value, palmOverlayCanvasRef.value.getContext?.("2d"), null);
    palmCreaseResult.value = null;
  }
  if (kind === "face") faceAutoResult.value = null;
  if (kind === "fp") {
    if (fpLoupeCanvasRef.value) {
      zeroizeCanvasAndBuffer(fpLoupeCanvasRef.value, fpLoupeCanvasRef.value.getContext?.("2d"), null);
    }
    fpSharpness.value = null;
  }
  memoryBuffers[kind] = null;
  hasLocalImage[kind] = false;
  lastStats[kind] = null;
}

function clearAllLocalBuffers() {
  clearStationBuffer("face");
  clearStationBuffer("palm");
  clearStationBuffer("fp");
  stopLocalCamera();
}

function generateLocalReport() {
  const faceResult = analyzeFaceCanvasPixels(memoryBuffers.face, lines, nguNhac, distanceCm.value);
  const palmResult = analyzePalmCanvasPixels(memoryBuffers.palm, palmBox, manualPalmShape.value);
  const fpResult = memoryBuffers.fp ? analyzeFingerprintCanvasPixels(memoryBuffers.fp) : lastStats.fp;
  const activeFpSharpness = memoryBuffers.fp ? measureFingerprintSharpness(memoryBuffers.fp) : fpSharpness.value;
  const localFactsInput = {
    faceResult,
    palmResult,
    fpSharpness: activeFpSharpness,
    hasFaceManual: true,
    hasFaceImage: hasLocalImage.face,
    hasPalmImage: hasLocalImage.palm,
    hasFpImage: hasLocalImage.fp,
    manualPalmShape: manualPalmShape.value,
    manualFpPattern: manualFpPattern.value,
    distanceCm: distanceCm.value,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    postureSteady: postureSteady.value,
    voiceTone: voiceTone.value,
    voiceMetrics: voiceMetrics.value,
  };
  if (palmHand.value === "left" || palmHand.value === "right") {
    localFactsInput.palmHand = palmHand.value;
  }
  const cleanedPalmLines = {};
  if (palmLines.tam) cleanedPalmLines.tam = palmLines.tam;
  if (palmLines.tri) cleanedPalmLines.tri = palmLines.tri;
  if (palmLines.sinh) cleanedPalmLines.sinh = palmLines.sinh;
  if (Object.keys(cleanedPalmLines).length > 0) {
    localFactsInput.palmLines = cleanedPalmLines;
  }
  const parsedRatio2d4d = parseOptionalNumberInRange(ratio2d4d.value, 0.75, 1.2);
  if (parsedRatio2d4d !== null) {
    localFactsInput.ratio2d4d = parsedRatio2d4d;
    localFactsInput.ratio2d4dManual = true;
  }
  const parsedFpFingerCount = parseOptionalNumberInRange(fpFingerCount.value, 1, 10);
  if (parsedFpFingerCount !== null) {
    localFactsInput.fpFingerCount = Math.round(parsedFpFingerCount);
  }
  const parsedBreathRate = parseOptionalNumberInRange(breathRatePerMin.value, 8, 30);
  if (parsedBreathRate !== null) {
    localFactsInput.breathRatePerMin = parsedBreathRate;
  }
  if (lastFace3dFacts.value?.face3d?.available) {
    localFactsInput.face3dFacts = lastFace3dFacts.value;
  }
  const localFacts = buildLocalStationFacts(localFactsInput);
  const allMatchedAstCards = matchLocalStationCards(LOCAL_AST_CARDS, localFacts, LOCAL_AST_CARDS.length);
  reportAstAllCards.value = allMatchedAstCards;
  reportAstVisibleLimit.value = lastFace3dFacts.value?.face3d?.available ? 16 : 6;

  const built = buildThreeLayer2027Report({
    faceResult,
    palmResult,
    fpResult,
    hasFaceManual: true,
    manualPalmShape: manualPalmShape.value,
    manualFpPattern: manualFpPattern.value,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    postureSteady: postureSteady.value,
    voiceTone: voiceTone.value,
    voiceMetrics: voiceMetrics.value,
  });
  built.palmLabel = palmResult.shapeLabel;
  built.fpLabel =
    manualFpPattern.value !== "chua_ro"
      ? FP_PATTERN_LABELS[manualFpPattern.value]
      : (fpResult?.patternLabel || FP_PATTERN_LABELS.chua_ro);

  reportStationFlags.value = { ...stationReady.value };
  report.value = built;
  deepPortrait.value = buildDeepPortrait0069({
    metrics18: lastFace3dRawMetrics.value,
    eyeShen: eyeShenAnalysis.value,
    posRppg: null,
    hand3d: banTay3dAnalysis.value.confidencePct > 0 ? banTay3dAnalysis.value : null,
    faceResult,
    palmResult,
    voiceMetrics: voiceMetrics.value,
    voiceTone: voiceTone.value,
    breathRatePerMin: parsedBreathRate,
    sleepHours: sleepHours.value,
    stressLevel: stressLevel.value,
    postureSteady: postureSteady.value,
    manualFpPattern: manualFpPattern.value,
    manualPalmShape: manualPalmShape.value,
  });
  doneHabits.value = [];
  sentToHoiTu.value = false;
  clearAllLocalBuffers();
  bufferClearedNotice.value = "Đã xuất kết quả ngay trên máy và xóa sạch toàn bộ ảnh tạm khỏi bộ nhớ trình duyệt.";
  emit("report-ready", built);
}

function sendSummaryToHoiTu() {
  if (!report.value) return;
  const parsedRatio2d4d = parseOptionalNumberInRange(ratio2d4d.value, 0.75, 1.2);
  const nhanTuong6d = buildNhanTuong6dFromStudio({
    report: report.value,
    eyeShenAnalysis: eyeShenAnalysis.value,
    metrics18: lastFace3dRawMetrics.value,
    deepPortrait: deepPortrait.value,
    manualPalmShape: manualPalmShape.value,
    ratio2d4d: parsedRatio2d4d,
    voiceTone: voiceTone.value,
    input_mode: "single_image_static",
    posRppg: null,
  });
  const summaryInput = nhanTuong6d
    ? { ...report.value, nhan_tuong_6d: nhanTuong6d }
    : report.value;
  saveLocalMirrorSummary(summaryInput);
  sentToHoiTu.value = true;
  emit("open-hoi-tu");
}

function flashCopyNotice(msg) {
  copyNotice.value = msg;
  if (copyNoticeTimer) clearTimeout(copyNoticeTimer);
  copyNoticeTimer = setTimeout(() => {
    copyNotice.value = "";
  }, 2800);
}

function buildLocalShareText() {
  if (!report.value) return "";
  const t1 = report.value.tier1 || {};
  const habits = Array.isArray(report.value.tier3?.habits) ? report.value.tier3.habits : [];
  return [
    `Phòng Tự Soi Nhân Tướng 2027 (chạy tại máy, không gửi ảnh đi):`,
    t1.headline_vi || "",
    t1.imagery_nature_vi && t1.imagery_modern_vi ? `Ví von: ${t1.imagery_nature_vi} — ${t1.imagery_modern_vi}.` : "",
    t1.action_now_vi ? `Gợi ý hôm nay: ${t1.action_now_vi}` : "",
    habits.length ? `Lịch 7 ngày:\n- ${habits.join("\n- ")}` : "",
  ].filter(Boolean).join("\n");
}

async function copyLocalSummary() {
  const text = buildLocalShareText();
  if (!text) return;
  try {
    if (navigator?.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
      flashCopyNotice("Đã sao chép bản tóm tắt (không kèm ảnh).");
      return;
    }
    flashCopyNotice("Trình duyệt chưa hỗ trợ sao chép tự động.");
  } catch {
    flashCopyNotice("Chưa sao chép được — bạn có thể bôi đen đoạn văn để chép.");
  }
}

function downloadLocalIcs() {
  const habits = report.value?.tier3?.habits;
  if (!Array.isArray(habits) || habits.length === 0) return;
  const slots = ["Sáng", "Trong ngày", "Tối"];
  const plan = habits.slice(0, 3).map((text, idx) => {
    const cleaned = String(text || "").replace(/^Ngày\s+[^:]+:\s*/, "").trim();
    const actionVi = cleaned ? cleaned.charAt(0).toUpperCase() + cleaned.slice(1) : "";
    return { slot: slots[idx] || "Trong ngày", action_vi: actionVi };
  });
  const ics = buildSevenDayPlanIcs(plan);
  if (!ics || typeof URL === "undefined" || typeof URL.createObjectURL !== "function") return;
  const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = "yi-tu-soi-7-ngay.ics";
  document.body.appendChild(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  flashCopyNotice("Đã tải lịch tự rèn 7 ngày (.ics).");
}

function toggleDoneHabit(idx) {
  if (doneHabits.value.includes(idx)) {
    doneHabits.value = doneHabits.value.filter((i) => i !== idx);
  } else {
    doneHabits.value = [...doneHabits.value, idx];
  }
}

const doneHabitCount = computed(() => {
  const total = report.value?.tier3?.habits?.length || 0;
  return doneHabits.value.filter((i) => i >= 0 && i < total).length;
});

const STATION_ORDER = ["face", "palm", "fp", "voice"];
const QUICK_DEMOS = [
  {
    id: "fresh",
    label: "Ngủ đủ, tinh thần sáng",
    sleepHours: 7.5,
    stressLevel: 2,
    postureSteady: true,
    voiceTone: "am_vung",
    manualPalmShape: "square",
    manualFpPattern: "arch",
  },
  {
    id: "tired",
    label: "Thiếu ngủ & căng nhẹ",
    sleepHours: 5.5,
    stressLevel: 4,
    postureSteady: false,
    voiceTone: "khe_met",
    manualPalmShape: "conic",
    manualFpPattern: "loop",
  },
  {
    id: "rushed",
    label: "Giọng nhanh, vai gồng",
    sleepHours: 6.5,
    stressLevel: 3,
    postureSteady: false,
    voiceTone: "nhanh_cang",
    manualPalmShape: "philosophic",
    manualFpPattern: "whorl",
  },
];
const activeQuickDemo = ref("");
const tabListRef = ref(null);

function applyQuickDemo(demo) {
  cancelLocalVoiceMeter();
  localError.value = "";
  voiceMetrics.value = null;
  voiceNotice.value = "";
  voiceError.value = "";
  resetFaceFrame();
  Object.assign(palmBox, DEFAULT_PALM_BOX);
  palmHand.value = "";
  palmLines.tam = "";
  palmLines.tri = "";
  palmLines.sinh = "";
  ratio2d4d.value = "";
  fpFingerCount.value = 1;
  breathRatePerMin.value = "";
  sleepHours.value = demo.sleepHours;
  stressLevel.value = demo.stressLevel;
  postureSteady.value = demo.postureSteady;
  voiceTone.value = demo.voiceTone;
  manualPalmShape.value = demo.manualPalmShape;
  manualFpPattern.value = demo.manualFpPattern;
  activeQuickDemo.value = demo.id;
  generateLocalReport();
}

function onTabListKeydown(event) {
  const curIdx = STATION_ORDER.indexOf(activeStation.value);
  if (curIdx < 0) return;
  let nextIdx = -1;
  if (event.key === "ArrowRight") nextIdx = (curIdx + 1) % STATION_ORDER.length;
  else if (event.key === "ArrowLeft") nextIdx = (curIdx - 1 + STATION_ORDER.length) % STATION_ORDER.length;
  else if (event.key === "Home") nextIdx = 0;
  else if (event.key === "End") nextIdx = STATION_ORDER.length - 1;
  else return;
  event.preventDefault();
  activeStation.value = STATION_ORDER[nextIdx];
  nextTick(() => {
    const btns = tabListRef.value?.querySelectorAll('button[role="tab"]');
    btns?.[nextIdx]?.focus?.();
  });
}

const printedDateLabel = computed(() => {
  const raw = report.value?.generatedAt;
  const d = raw ? new Date(raw) : new Date();
  if (Number.isNaN(d.getTime())) return "";
  return d.toLocaleDateString("vi-VN");
});

function printLocalCard() {
  if (typeof window !== "undefined" && typeof window.print === "function") {
    window.print();
  }
}

async function saveLocalCardPng() {
  if (!report.value) return;
  const res = await shareOrDownloadMirrorCardPng(report.value, "yi-the-tu-soi-2027.png", {
    stationFlags: reportStationFlags.value,
  });
  if (res?.mode === "shared") {
    flashCopyNotice("Đã mở bảng chia sẻ ảnh thẻ 2027.");
  } else if (res?.mode === "downloaded") {
    flashCopyNotice("Đã tải ảnh thẻ 2027 (PNG) ngay trên máy.");
  } else if (res?.mode === "cancelled") {
    flashCopyNotice("Đã hủy chia sẻ ảnh thẻ 2027.");
  } else {
    flashCopyNotice("Trình duyệt chưa hỗ trợ xuất ảnh PNG trực tiếp — hãy dùng nút In / Lưu PDF.");
  }
}

function expandAllAstCards() {
  reportAstVisibleLimit.value = reportAstAllCards.value.length;
}

function resetEverything() {
  cancelLocalVoiceMeter();
  clearAllLocalBuffers();
  clearLocalMirrorSummary();
  lastFace3dFacts.value = null;
  lastFace3dRawMetrics.value = null;
  lastFace3dEyeShen.value = null;
  lastFace3dSummary.value = null;
  deepPortrait.value = null;
  resetFaceFrame();
  resetPalmFrame();
  palmHand.value = "";
  palmLines.tam = "";
  palmLines.tri = "";
  palmLines.sinh = "";
  ratio2d4d.value = "";
  manualFpPattern.value = "chua_ro";
  fpFingerCount.value = 1;
  breathRatePerMin.value = "";
  sleepHours.value = 7;
  stressLevel.value = 3;
  postureSteady.value = true;
  activeQuickDemo.value = "";
  voiceMetrics.value = null;
  voiceNotice.value = "";
  voiceError.value = "";
  voiceTone.value = "chua_ro";
  showPalmCreaseFilter.value = false;
  report.value = null;
  reportAstAllCards.value = [];
  reportAstVisibleLimit.value = 6;
  reportStationFlags.value = { face: false, palm: false, fp: false, voice: false };
  doneHabits.value = [];
  sentToHoiTu.value = false;
  copyNotice.value = "";
  localError.value = "";
  bufferClearedNotice.value = "Đã xóa sạch ảnh tạm và tóm tắt khỏi phiên làm việc hiện tại.";
}

onBeforeUnmount(() => {
  isUnmounted = true;
  cancelLocalVoiceMeter();
  if (copyNoticeTimer) clearTimeout(copyNoticeTimer);
  if (clickSuppressTimer) clearTimeout(clickSuppressTimer);
  clearAllLocalBuffers();
});
</script>

<template>
  <section class="lsm-shell" aria-label="Phòng Tự Soi Nhân Tướng 100% cục bộ">
    <header class="lsm-head">
      <div>
        <h3 class="lsm-title">Phòng Tự Soi Trực Tiếp Trên Máy (0 ảnh gửi lên máy chủ)</h3>
        <p class="lsm-sub">
          Tất cả bước căn <strong>Tam Đình · Ngũ Nhạc · Chỉ Tay · Vân Tay</strong> diễn ra ngay trong trình duyệt của bạn.
          Đóng trang hoặc bấm xuất kết quả là xóa sạch ảnh tạm ngay.
        </p>
      </div>
      <span class="lsm-badge">Chạy 100% tại máy</span>
    </header>

    <div class="lsm-quick-row lsm-no-print" role="group" aria-label="Thử nhanh không cần ảnh">
      <span class="lsm-mini-note">Chưa có ảnh? Thử nhanh 1 chạm:</span>
      <button
        v-for="demo in QUICK_DEMOS"
        :key="demo.id"
        type="button"
        :class="['lsm-chip', 'lsm-quick-btn', { 'is-selected': activeQuickDemo === demo.id }]"
        @click="applyQuickDemo(demo)"
      >{{ demo.label }}</button>
    </div>

    <div ref="tabListRef" class="lsm-tabs" role="tablist" aria-label="Chọn khu vực tự soi" @keydown="onTabListKeydown">
      <button type="button" role="tab" :tabindex="activeStation === 'face' ? 0 : -1" :aria-selected="activeStation === 'face'" :aria-label="stationReady.face ? '1. Tướng Mặt (đã thiết lập)' : '1. Tướng Mặt'" :class="['lsm-tab', { 'is-active': activeStation === 'face' }]" @click="activeStation = 'face'">
        1. Tướng Mặt<span v-if="stationReady.face" class="lsm-tab-dot" aria-hidden="true"></span>
      </button>
      <button type="button" role="tab" :tabindex="activeStation === 'palm' ? 0 : -1" :aria-selected="activeStation === 'palm'" :aria-label="stationReady.palm ? '2. Chỉ Tay (đã thiết lập)' : '2. Chỉ Tay'" :class="['lsm-tab', { 'is-active': activeStation === 'palm' }]" @click="activeStation = 'palm'">
        2. Chỉ Tay<span v-if="stationReady.palm" class="lsm-tab-dot" aria-hidden="true"></span>
      </button>
      <button type="button" role="tab" :tabindex="activeStation === 'fp' ? 0 : -1" :aria-selected="activeStation === 'fp'" :aria-label="stationReady.fp ? '3. Vân Tay (đã thiết lập)' : '3. Vân Tay'" :class="['lsm-tab', { 'is-active': activeStation === 'fp' }]" @click="activeStation = 'fp'">
        3. Vân Tay<span v-if="stationReady.fp" class="lsm-tab-dot" aria-hidden="true"></span>
      </button>
      <button type="button" role="tab" :tabindex="activeStation === 'voice' ? 0 : -1" :aria-selected="activeStation === 'voice'" :aria-label="stationReady.voice ? '4. Thanh Âm (đã thiết lập)' : '4. Thanh Âm'" :class="['lsm-tab', { 'is-active': activeStation === 'voice' }]" @click="activeStation = 'voice'">
        4. Thanh Âm<span v-if="stationReady.voice" class="lsm-tab-dot" aria-hidden="true"></span>
      </button>
    </div>

    <div v-if="cameraOpen" class="lsm-camera-box">
      <video ref="videoRef" playsinline muted autoplay class="lsm-video"></video>
      <div v-if="cameraTarget === 'fp' && liveFpSharpness" class="lsm-sharpness-box lsm-live-sharp">
        <div class="lsm-sharp-head">
          <span class="lsm-mini-note">
            Độ nét xem trước: <strong>{{ liveFpSharpness.score }}/100</strong> ({{ FP_SHARPNESS_LABELS[liveFpSharpness.level] || liveFpSharpness.level }})
          </span>
          <span v-if="liveFpSharpness.isReadyForLoupe" class="lsm-ok lsm-sharp-ok">Đủ nét — bấm Chụp!</span>
        </div>
        <div
          class="lsm-vm-track"
          role="progressbar"
          aria-label="Độ nét xem trước vân tay"
          aria-valuemin="0"
          aria-valuemax="100"
          :aria-valuenow="liveFpSharpness.score"
        >
          <div
            :class="['lsm-vm-fill', liveFpSharpness.isReadyForLoupe ? 'is-am' : 'is-warn']"
            :style="{ width: `${liveFpSharpness.score}%` }"
          />
        </div>
        <small class="lsm-mini-note">{{ liveFpSharpness.guidanceVi }}</small>
      </div>
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-primary" @click="captureLocalFrame">Chụp vào khung tại máy</button>
        <button
          v-if="cameraCaps.supportsTorch"
          type="button"
          class="lsm-btn-ghost lsm-torch-btn"
          @click="toggleCameraTorch"
        >{{ cameraTorchOn ? "Tắt đèn trợ sáng" : "Bật đèn trợ sáng" }}</button>
        <button type="button" class="lsm-btn-ghost" @click="stopLocalCamera">Tắt camera</button>
      </div>
    </div>

    <p v-if="localError" class="lsm-warn" role="status">{{ localError }}</p>
    <p v-if="bufferClearedNotice" class="lsm-ok" role="status">{{ bufferClearedNotice }}</p>

    <!-- Trạm 1: Khuôn mặt (Face-ID Oval 32 vạch sáng · chỉnh tay cất gọn trong ngăn nâng cao) -->
    <div v-show="activeStation === 'face'" class="lsm-station">
      <FaceIdGuidedScanner
        :single-image-trigger="props.singleImageTrigger"
        @scan-complete="onFaceScanComplete"
        @fallback-manual="faceScanAdvancedOpen = true"
      />
      <details class="lsm-advanced-drawer" :open="faceScanAdvancedOpen" @toggle="faceScanAdvancedOpen = $event.target.open">
        <summary>Chỉnh thủ công (vạch kéo tay, khoảng cách ~30 cm &amp; tải ảnh cục bộ)</summary>
        <div class="lsm-advanced-body">
          <NtTrace3LayerDrawer station="face" />
          <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('face')">Mở camera trước</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="user" aria-label="Chụp khuôn mặt cục bộ" @change="onPickLocalFile('face', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh khuôn mặt cục bộ" @change="onPickLocalFile('face', $event)" />
        </label>
        <button v-if="hasLocalImage.face" type="button" class="lsm-link-btn" @click="clearStationBuffer('face')">Xóa ảnh mặt</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-stage-box">
          <canvas v-show="hasLocalImage.face" ref="faceCanvasRef" class="lsm-canvas"></canvas>
          <svg
            viewBox="0 0 100 100"
            preserveAspectRatio="none"
            class="lsm-overlay"
            @pointerdown="onOverlayPointerDown"
            @pointermove="onOverlayPointerMove"
            @pointerup="onOverlayPointerUp"
            @pointercancel="onOverlayPointerUp"
            @click="handleSvgClick"
          >
            <rect v-if="!hasLocalImage.face" x="18" y="8" width="64" height="84" rx="32" class="lsm-face-oval" />
            <line
              v-if="faceAutoResult?.available"
              :x1="faceAutoResult.midlineX * 100"
              :x2="faceAutoResult.midlineX * 100"
              y1="8"
              y2="92"
              class="lsm-midline"
            />
            <line x1="8" x2="92" :y1="displayLines.hairline * 100" :y2="displayLines.hairline * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="displayLines.brow * 100" :y2="displayLines.brow * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="displayLines.noseBase * 100" :y2="displayLines.noseBase * 100" class="lsm-line" />
            <line x1="8" x2="92" :y1="displayLines.chin * 100" :y2="displayLines.chin * 100" class="lsm-line" />
            <g v-for="peak in NGU_NHAC_LIST" :key="peak.id">
              <circle
                :cx="nguNhac[peak.id].x * 100"
                :cy="nguNhac[peak.id].y * 100"
                :r="selectedPeak === peak.id ? 3.8 : 2.8"
                :class="['lsm-peak-dot', { 'is-active': selectedPeak === peak.id }]"
              />
            </g>
          </svg>
          <div class="lsm-face-labels" aria-hidden="true">
            <span
              class="lsm-zone-pill"
              :style="{ top: `${((displayLines.hairline + displayLines.brow) / 2) * 100}%` }"
            >Thượng đình <small>Trán</small></span>
            <span
              class="lsm-zone-pill"
              :style="{ top: `${((displayLines.brow + displayLines.noseBase) / 2) * 100}%` }"
            >Trung đình <small>Mũi</small></span>
            <span
              class="lsm-zone-pill"
              :style="{ top: `${((displayLines.noseBase + displayLines.chin) / 2) * 100}%` }"
            >Hạ đình <small>Cằm</small></span>
            <span
              v-for="peak in NGU_NHAC_LIST"
              :key="`lbl-${peak.id}`"
              class="lsm-peak-tag"
              :class="{ 'is-active': selectedPeak === peak.id }"
              :style="{
                left: `${Math.min(91, Math.max(9, nguNhac[peak.id].x * 100))}%`,
                top: `${Math.min(93, Math.max(8, nguNhac[peak.id].y * 100 - 4.2))}%`,
              }"
            >{{ peak.short }}</span>
          </div>
        </div>

        <div class="lsm-controls">
          <p class="lsm-mini-note">
            3 khoảng mặt (trán · mũi · cằm): <strong>{{ tamDinhPct.thuong }}% · {{ tamDinhPct.trung }}% · {{ tamDinhPct.ha }}%</strong>
          </p>
          <label class="lsm-slider">Chân tóc <input v-model.number="lines.hairline" type="range" min="0.05" max="0.32" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Ngang chân mày <input v-model.number="lines.brow" type="range" min="0.24" max="0.52" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Đáy mũi <input v-model.number="lines.noseBase" type="range" min="0.52" max="0.78" step="0.01" @input="recalcStation('face')" /></label>
          <label class="lsm-slider">Cằm <input v-model.number="lines.chin" type="range" min="0.76" max="0.97" step="0.01" @input="recalcStation('face')" /></label>

          <div class="lsm-peak-row">
            <span class="lsm-mini-note">Chạm khung để dời điểm Ngũ Nhạc:</span>
            <button
              v-for="peak in NGU_NHAC_LIST"
              :key="peak.id"
              type="button"
              :class="['lsm-chip', { 'is-selected': selectedPeak === peak.id }]"
              @click="selectedPeak = peak.id"
            >{{ peak.short }} · {{ peak.label }}</button>
          </div>

          <div class="lsm-peak-row">
            <button
              v-if="hasLocalImage.face"
              type="button"
              class="lsm-btn-ghost lsm-face-auto-btn"
              @click="runAutoFaceGuide"
            >Tự gợi ý Tam Đình & trục giữa</button>
            <button type="button" :class="['lsm-chip', { 'is-selected': distanceCm >= 100 }]" @click="distanceCm = 150; recalcStation('face')">Chụp xa ~1,5 m</button>
            <button type="button" :class="['lsm-chip', { 'is-selected': distanceCm < 100 }]" @click="distanceCm = 30; recalcStation('face')">Tự chụp gần ~30 cm</button>
            <button type="button" class="lsm-link-btn lsm-reset-face-btn" @click="resetFaceFrame">Đặt lại khung chuẩn</button>
          </div>
          <p v-if="faceAutoResult" class="lsm-mini-note lsm-face-auto-note">
            <template v-if="faceAutoResult.available">
              Độ đối xứng hai bên: <strong>{{ faceAutoResult.symmetryScore }}/100</strong> — {{ faceAutoResult.symmetryNoteVi }}
            </template>
            {{ faceAutoResult.confidenceNoteVi }}
          </p>
          <p v-if="selfieWarning" class="lsm-warn">
            Ở khoảng cách gần (~30 cm), ống kính dễ làm mũi trông rộng hơn ~29–30%. Bản đọc sẽ không xét tỷ lệ mũi tĩnh.
          </p>
          <p v-if="lastStats.face?.lighting" class="lsm-mini-note">
            Ánh sáng đo tại máy: <strong>{{ lastStats.face.lighting.lightNoteVi }}</strong> ({{ lastStats.face.lighting.toneHintVi }})
          </p>
        </div>
      </div>
        </div>
      </details>

      <details class="lsm-advanced-drawer" :open="eyeShenDrawerOpen" data-test="lsm-eyeshen-drawer" @toggle="eyeShenDrawerOpen = $event.target.open">
        <summary>Nhãn Thần 4 chiều (tham khảo Băng Giám · tách rõ ảnh tĩnh &amp; đa khung)</summary>
        <div v-if="eyeShenDrawerOpen" class="lsm-advanced-body">
          <EyeShenMirrorCard :analysis="eyeShenAnalysis" />
        </div>
      </details>

      <details class="lsm-advanced-drawer" :open="khiSacDrawerOpen" data-test="lsm-khisac-drawer" @toggle="khiSacDrawerOpen = $event.target.open">
        <summary>Khí Sắc &amp; 24 Tiết Khí (chiếu ánh sáng tại máy · trần 65% với ảnh tĩnh)</summary>
        <div v-if="khiSacDrawerOpen" class="lsm-advanced-body">
          <KhiSac24TietMirrorCard :analysis="khiSacAnalysis" />
        </div>
      </details>

      <details class="lsm-advanced-drawer" :open="vaultDrawerOpen" data-test="lsm-vault-drawer" @toggle="onVaultToggle">
        <summary>So sánh Trước / Sau theo tiết khí (két mã hóa tại máy · mặc định tắt)</summary>
        <div v-if="vaultDrawerOpen" class="lsm-advanced-body">
          <BeforeAfterCompareSlider
            :entries="vaultEntries"
            :vault-count="vaultEntries.length"
            :initial-consent="vaultConsent"
            @update:consent="vaultConsent = Boolean($event)"
            @wipe-vault="onVaultWipe"
          />
        </div>
      </details>

      <details class="lsm-advanced-drawer" :open="avatarDrawerOpen" data-test="lsm-avatar-drawer" @toggle="avatarDrawerOpen = $event.target.open">
        <summary>Quà tặng Avatar 3D Ngũ Hành (xuất thẻ PNG 1080×1350 tại máy)</summary>
        <div v-if="avatarDrawerOpen" class="lsm-advanced-body">
          <Avatar3dGiftStudio
            :source-mode="lastFace3dSummary ? 'multi_angle_5' : 'single_image_static'"
            :symmetry-score="lastFace3dSummary?.symmetryScore ?? null"
            @close="avatarDrawerOpen = false"
          />
        </div>
      </details>
    </div>

    <!-- Trạm 2: Chỉ tay -->
    <div v-show="activeStation === 'palm'" class="lsm-station">
      <NtTrace3LayerDrawer station="palm" />
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('palm')">Mở camera sau</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="environment" aria-label="Chụp bàn tay cục bộ" @change="onPickLocalFile('palm', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh bàn tay cục bộ" @change="onPickLocalFile('palm', $event)" />
        </label>
        <button v-if="hasLocalImage.palm" type="button" class="lsm-link-btn" @click="clearStationBuffer('palm')">Xóa ảnh tay</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-stage-box">
          <canvas v-show="hasLocalImage.palm" ref="palmCanvasRef" class="lsm-canvas"></canvas>
          <canvas v-show="hasLocalImage.palm && showPalmCreaseFilter" ref="palmOverlayCanvasRef" class="lsm-canvas-overlay"></canvas>
          <svg viewBox="0 0 100 100" preserveAspectRatio="none" class="lsm-overlay">
            <path
              v-if="!hasLocalImage.palm"
              d="M 28 84 L 26 52 L 15 44 C 13 40 16 37 20 39 L 27 46 L 28 24 C 28 19 35 19 35 24 L 36 42 L 42 14 C 42 9 49 9 49 14 L 49 41 L 56 16 C 57 11 63 12 63 17 L 60 44 L 68 26 C 69 22 75 24 74 29 L 69 55 L 67 84 Z"
              class="lsm-palm-silhouette"
            />
            <rect
              :x="palmBox.palmLeftX * 100"
              :y="palmBox.knuckleY * 100"
              :width="Math.max(8, (palmBox.palmRightX - palmBox.palmLeftX) * 100)"
              :height="Math.max(10, (palmBox.wristY - palmBox.knuckleY) * 100)"
              class="lsm-palm-rect"
            />
            <template v-if="showPalmLines">
              <path d="M 32 54 Q 50 50 68 53" class="lsm-palm-line" />
              <path d="M 33 61 Q 50 64 66 69" class="lsm-palm-line is-tri" />
              <path d="M 40 58 Q 48 70 43 80" class="lsm-palm-line is-sinh" />
            </template>
          </svg>
        </div>

        <div class="lsm-controls">
          <label class="lsm-slider">Ngang đốt gốc ngón <input v-model.number="palmBox.knuckleY" type="range" min="0.28" max="0.62" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-slider">Cổ tay <input v-model.number="palmBox.wristY" type="range" min="0.64" max="0.95" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-slider">Đầu ngón giữa <input v-model.number="palmBox.middleTipY" type="range" min="0.04" max="0.30" step="0.01" @input="recalcStation('palm')" /></label>
          <label class="lsm-check">
            <input v-model="showPalmLines" type="checkbox" />
            Hiện đường dẫn Tâm – Trí – Sinh đạo (ẩn dụ văn hóa, không đo tuổi thọ)
          </label>
          <label class="lsm-check">
            <input v-model="showPalmCreaseFilter" type="checkbox" class="lsm-palm-filter-toggle" :disabled="!hasLocalImage.palm" />
            Tô nổi 3 dải chỉ tay chính (lọc biên tại máy)
          </label>
          <p v-if="palmCreaseResult?.guidanceVi" class="lsm-mini-note lsm-palm-filter-note">
            {{ palmCreaseResult.guidanceVi }}
          </p>
          <label class="lsm-select">
            Dáng bàn tay tự xác nhận
            <select v-model="manualPalmShape" aria-label="Chọn dáng bàn tay">
              <option v-for="(lbl, key) in PALM_SHAPE_LABELS" :key="key" :value="key">{{ lbl }}</option>
            </select>
          </label>
          <details class="lsm-opt-details">
            <summary>Tùy chọn chi tiết (tay đo, 3 đường chính, 2D:4D)</summary>
            <div class="lsm-opt-body">
              <div class="lsm-opt-grid">
                <label class="lsm-select">
                  Bàn tay đo
                  <select v-model="palmHand" aria-label="Chọn bàn tay đo">
                    <option value="">Chưa chọn</option>
                    <option value="left">Tay trái</option>
                    <option value="right">Tay phải</option>
                  </select>
                </label>
                <label class="lsm-select">
                  Đường Tâm đạo
                  <select v-model="palmLines.tam" aria-label="Chọn đường Tâm đạo">
                    <option v-for="opt in PALM_LINE_OPTIONS" :key="`tam-${opt.value}`" :value="opt.value">{{ opt.label }}</option>
                  </select>
                </label>
                <label class="lsm-select">
                  Đường Trí đạo
                  <select v-model="palmLines.tri" aria-label="Chọn đường Trí đạo">
                    <option v-for="opt in PALM_LINE_OPTIONS" :key="`tri-${opt.value}`" :value="opt.value">{{ opt.label }}</option>
                  </select>
                </label>
                <label class="lsm-select">
                  Đường Sinh đạo
                  <select v-model="palmLines.sinh" aria-label="Chọn đường Sinh đạo">
                    <option v-for="opt in PALM_LINE_OPTIONS" :key="`sinh-${opt.value}`" :value="opt.value">{{ opt.label }}</option>
                  </select>
                </label>
              </div>
              <label class="lsm-field">
                Tỷ lệ 2D:4D (tùy chọn)
                <input
                  v-model.number="ratio2d4d"
                  type="number"
                  min="0.75"
                  max="1.20"
                  step="0.01"
                  placeholder="0.75–1.20"
                  aria-label="Tỷ lệ 2D:4D (tùy chọn)"
                />
              </label>
              <small class="lsm-mini-note">Chỉ tham khảo khoa học, đo tay trái hoặc tự đo dễ sai lệch.</small>
            </div>
          </details>
          <div class="lsm-peak-row">
            <button type="button" class="lsm-link-btn lsm-reset-palm-btn" @click="resetPalmFrame">Đặt lại khung chuẩn</button>
          </div>
          <p v-if="lastStats.palm?.clarity" class="lsm-mini-note">{{ lastStats.palm.clarity.noteVi }}</p>
        </div>
      </div>

      <details class="lsm-advanced-drawer" :open="banTayDrawerOpen" data-test="lsm-bantay3d-drawer" @toggle="banTayDrawerOpen = $event.target.open">
        <summary>Bàn Tay 21 Khớp 3D &amp; Bát Quái (khóa phối cảnh 65% · cảnh báo tự đo ~46%)</summary>
        <div v-if="banTayDrawerOpen" class="lsm-advanced-body">
          <BanTay3dMirrorCard :analysis="banTay3dAnalysis" />
        </div>
      </details>
    </div>

    <!-- Trạm 3: Vân tay -->
    <div v-show="activeStation === 'fp'" class="lsm-station">
      <NtTrace3LayerDrawer station="fp" />
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-ghost" @click="openLocalCamera('fp')">Mở camera cận cảnh</button>
        <label class="lsm-file-btn">
          Camera gốc điện thoại
          <input type="file" accept="image/*" capture="environment" aria-label="Chụp vân tay cục bộ" @change="onPickLocalFile('fp', $event)" />
        </label>
        <label class="lsm-file-btn">
          Chọn ảnh từ máy
          <input type="file" accept="image/*" aria-label="Chọn ảnh vân tay cục bộ" @change="onPickLocalFile('fp', $event)" />
        </label>
        <button v-if="hasLocalImage.fp" type="button" class="lsm-link-btn" @click="clearStationBuffer('fp')">Xóa ảnh vân tay</button>
      </div>

      <div class="lsm-stage-grid">
        <div class="lsm-fp-pair">
          <div class="lsm-stage-box lsm-fp-box">
            <canvas v-show="hasLocalImage.fp" ref="fpCanvasRef" class="lsm-canvas"></canvas>
            <div v-if="!hasLocalImage.fp" class="lsm-fp-preview">
              <svg viewBox="0 0 100 100" class="lsm-fp-svg" aria-hidden="true">
                <template v-if="previewFpCode === 'arch'">
                  <path d="M 18 76 Q 50 42 82 76" class="lsm-ridge" />
                  <path d="M 22 64 Q 50 30 78 64" class="lsm-ridge" />
                  <path d="M 28 52 Q 50 22 72 52" class="lsm-ridge" />
                  <path d="M 34 40 Q 50 18 66 40" class="lsm-ridge" />
                </template>
                <template v-else-if="previewFpCode === 'whorl'">
                  <circle cx="50" cy="50" r="8" class="lsm-ridge" />
                  <circle cx="50" cy="50" r="16" class="lsm-ridge" />
                  <circle cx="50" cy="50" r="24" class="lsm-ridge" />
                  <ellipse cx="50" cy="50" rx="31" ry="35" class="lsm-ridge" />
                </template>
                <template v-else>
                  <path d="M 28 80 C 24 38 42 18 54 18 C 68 18 76 34 72 56 C 68 74 52 78 46 66 C 42 56 48 42 56 42 C 62 42 64 52 60 62" class="lsm-ridge" />
                  <path d="M 36 80 C 32 46 44 28 54 28 C 64 28 68 42 64 58" class="lsm-ridge" />
                </template>
              </svg>
              <small class="lsm-mini-note">Chụp sát 1 đầu ngón tay hoặc chọn mẫu để đối chiếu</small>
            </div>
          </div>
          <div v-show="hasLocalImage.fp" class="lsm-loupe-box">
            <canvas ref="fpLoupeCanvasRef" class="lsm-loupe" width="160" height="160"></canvas>
            <small class="lsm-mini-note">Kính lúp phóng đại tại máy</small>
            <div v-if="fpSharpness" class="lsm-sharpness-box">
              <div class="lsm-sharp-head">
                <span class="lsm-mini-note">Độ nét ảnh đầu ngón: <strong>{{ fpSharpness.score }}/100</strong> ({{ FP_SHARPNESS_LABELS[fpSharpness.level] || fpSharpness.level }})</span>
                <span v-if="fpSharpness.isReadyForLoupe" class="lsm-ok lsm-sharp-ok">Đủ nét soi lúp</span>
              </div>
              <div
                class="lsm-vm-track"
                role="progressbar"
                aria-label="Độ nét ảnh vân tay"
                aria-valuemin="0"
                aria-valuemax="100"
                :aria-valuenow="fpSharpness.score"
              >
                <div
                  :class="['lsm-vm-fill', fpSharpness.isReadyForLoupe ? 'is-am' : 'is-warn']"
                  :style="{ width: `${fpSharpness.score}%` }"
                />
              </div>
              <small class="lsm-mini-note">{{ fpSharpness.guidanceVi }}</small>
            </div>
          </div>
        </div>
        <div class="lsm-controls">
          <div class="lsm-peak-row">
            <span class="lsm-mini-note">Xem nhanh 3 dạng vân:</span>
            <button
              v-for="pat in FP_QUICK_PATTERNS"
              :key="pat.code"
              type="button"
              :class="['lsm-chip', { 'is-selected': manualFpPattern === pat.code }]"
              @click="manualFpPattern = pat.code"
            >{{ pat.label }}</button>
          </div>
          <p v-if="lastStats.fp" class="lsm-mini-note">
            Gợi ý tự động từ độ cong nếp vân: <strong>{{ lastStats.fp.patternLabel }}</strong>
          </p>
          <p class="lsm-mini-note">Tham khảo thống kê tự nhiên (Galton, 1892): Vòm ~6,5% · Móc ~67,5% · Xoáy ~26,0%.</p>
          <label class="lsm-select">
            Xác nhận nhóm vân bạn nhìn thấy
            <select v-model="manualFpPattern" aria-label="Chọn nhóm vân tay">
              <option value="chua_ro">Để hệ thống tự gợi ý</option>
              <option value="arch">{{ FP_PATTERN_LABELS.arch }}</option>
              <option value="loop">{{ FP_PATTERN_LABELS.loop }}</option>
              <option value="whorl">{{ FP_PATTERN_LABELS.whorl }}</option>
            </select>
          </label>
          <details class="lsm-opt-details">
            <summary>Tùy chọn số ngón đã tự đối chiếu</summary>
            <div class="lsm-opt-body">
              <label class="lsm-select">
                Số ngón đã tự đối chiếu
                <select v-model.number="fpFingerCount" aria-label="Số ngón tay đã tự đối chiếu">
                  <option v-for="cnt in FP_FINGER_COUNTS" :key="cnt" :value="cnt">{{ cnt }} ngón</option>
                </select>
              </label>
              <small class="lsm-mini-note">Đủ 10 ngón mới nên đối chiếu tỷ lệ tham khảo tự nhiên.</small>
            </div>
          </details>
        </div>
      </div>
    </div>

    <!-- Trạm 4: Thanh Âm & Hơi thở (Web Audio API cục bộ — 0 lưu ghi âm) -->
    <div v-show="activeStation === 'voice'" class="lsm-station lsm-voice-station">
      <NtTrace3LayerDrawer station="voice" />
      <div class="lsm-btn-row">
        <button type="button" class="lsm-btn-primary lsm-voice-btn" :disabled="voiceMeasuring" @click="runLocalVoiceMeter5s">
          {{ voiceMeasuring ? "Đang đo nhịp giọng 5 giây…" : "Đo nhịp giọng 5 giây (không lưu ghi âm)" }}
        </button>
        <button v-if="voiceMeasuring" type="button" class="lsm-btn-ghost" @click="cancelLocalVoiceMeter">
          Dừng đo
        </button>
      </div>
      <p v-if="voiceNotice" class="lsm-ok" role="status">{{ voiceNotice }}</p>
      <p v-if="voiceError" class="lsm-warn" role="status">{{ voiceError }}</p>
      <div v-if="voiceMetrics" class="lsm-voice-metrics" aria-label="Chỉ số Thanh và Âm đo tại máy">
        <div class="lsm-vm-row">
          <span class="lsm-vm-label">Thanh (lực phát)</span>
          <div class="lsm-vm-track"><div class="lsm-vm-fill" :style="{ width: `${voiceMetrics.thanhScore}%` }" /></div>
          <span class="lsm-vm-val">{{ voiceMetrics.thanhScore }}</span>
        </div>
        <div class="lsm-vm-row">
          <span class="lsm-vm-label">Âm (độ lắng)</span>
          <div class="lsm-vm-track"><div class="lsm-vm-fill is-am" :style="{ width: `${voiceMetrics.amScore}%` }" /></div>
          <span class="lsm-vm-val">{{ voiceMetrics.amScore }}</span>
        </div>
        <p v-if="voiceMetrics.classicalNoteVi" class="lsm-mini-note">{{ voiceMetrics.classicalNoteVi }}</p>
      </div>
      <VoiceReadingPrompts />
      <VoiceBreathGuide :suggested="voiceMetrics?.suggestedAmDuAm === 'hut_hoi'" />
      <details class="lsm-opt-details">
        <summary>Tùy chọn nhịp thở mỗi phút</summary>
        <div class="lsm-opt-body">
          <label class="lsm-field">
            Nhịp thở mỗi phút (8–30)
            <input
              v-model.number="breathRatePerMin"
              type="number"
              min="8"
              max="30"
              step="1"
              placeholder="Ví dụ: 14"
              aria-label="Nhịp thở mỗi phút"
            />
          </label>
          <small class="lsm-mini-note">Đếm lúc nghỉ tự nhiên; nếu khó thở kéo dài cần thăm khám bác sĩ.</small>
        </div>
      </details>
    </div>

    <!-- Nhịp sinh hoạt hôm nay (ưu tiên cao hơn hình tĩnh) -->
    <div class="lsm-context-row">
      <label class="lsm-field">Giờ ngủ đêm qua <input v-model.number="sleepHours" type="number" min="0" max="24" step="0.5" /></label>
      <label class="lsm-field">Độ căng thẳng (1–5) <input v-model.number="stressLevel" type="number" min="1" max="5" step="1" /></label>
      <label class="lsm-field">
        Giọng nói hiện tại
        <select v-model="voiceTone" aria-label="Chọn nhịp giọng nói">
          <option value="chua_ro">Chưa chọn</option>
          <option value="am_vung">Ấm, đều nhịp</option>
          <option value="nhanh_cang">Hơi nhanh / căng</option>
          <option value="khe_met">Nhỏ / mỏi</option>
        </select>
      </label>
      <label class="lsm-check">
        <input v-model="postureSteady" type="checkbox" />
        Dáng ngồi thoải mái, vai không gồng
      </label>
    </div>

    <div class="lsm-btn-row lsm-action-bar">
      <button type="button" class="lsm-btn-primary" @click="generateLocalReport">
        Xuất luận giải 3 tầng 2027 (chạy tại máy)
      </button>
      <button type="button" class="lsm-btn-ghost" @click="resetEverything">
        Xóa sạch phiên
      </button>
    </div>

    <!-- Kết quả 3 tầng 2027 -->
    <article v-if="report" class="lsm-report" aria-live="polite">
      <div class="lsm-tier-card">
        <span class="lsm-tier-tag">Tầng 1 · Góc nhìn đời thường 2027</span>
        <h4>{{ report.tier1.headline_vi }}</h4>
        <p class="lsm-imagery">
          Ví von gần gũi: giống <em>{{ report.tier1.imagery_nature_vi }}</em> — tựa <em>{{ report.tier1.imagery_modern_vi }}</em>.
        </p>
        <p>{{ report.tier1.tempo_vi }}</p>
        <p><strong>Điểm dễ căng:</strong> {{ report.tier1.tension_vi }}</p>
        <p class="lsm-action"><strong>Gợi ý ngay hôm nay:</strong> {{ report.tier1.action_now_vi }}</p>
      </div>

      <div class="lsm-tier-card">
        <span class="lsm-tier-tag">Tầng 2 · Thứ bậc {{ report.tier2.principleVi }}</span>
        <p class="lsm-mini-note">{{ report.tier2.summaryVi }}</p>
        <ul class="lsm-list">
          <li v-for="layer in report.tier2.layers" :key="layer.key">
            <strong>{{ layer.label }}:</strong> {{ layer.detail }}
          </li>
        </ul>
      </div>

      <div class="lsm-tier-card">
        <div class="lsm-tier3-head">
          <span class="lsm-tier-tag">Tầng 3 · {{ report.tier3.titleVi }}</span>
          <span v-if="report.tier3.habits?.length" class="lsm-mini-note lsm-habit-progress">
            Đã đánh dấu {{ doneHabitCount }}/{{ report.tier3.habits.length }} bước (chỉ giữ trong tab)
          </span>
        </div>
        <div v-if="report.tier3.habits?.length" class="lsm-habit-track" aria-hidden="true">
          <div
            class="lsm-habit-fill"
            :style="{ width: `${Math.round((doneHabitCount / report.tier3.habits.length) * 100)}%` }"
          />
        </div>
        <div class="lsm-habit-list">
          <label
            v-for="(h, i) in report.tier3.habits"
            :key="i"
            :class="['lsm-check', 'lsm-habit-item', { 'is-done': doneHabits.includes(i) }]"
          >
            <input
              type="checkbox"
              :checked="doneHabits.includes(i)"
              :aria-label="`Đánh dấu bước ${i + 1}`"
              @change="toggleDoneHabit(i)"
            />
            <span>{{ h }}</span>
          </label>
        </div>
      </div>

      <div v-if="deepPortrait?.sections?.length" class="lsm-deep-portrait" data-test="deep-portrait-0069">
        <div class="lsm-dp-head">
          <strong>Chân Dung Thực Chứng 6 Phần</strong>
          <span class="lsm-dp-badge">{{ deepPortrait.modeLabelVi }}</span>
        </div>
        <div class="lsm-dp-grid">
          <section v-for="sec in deepPortrait.sections" :key="sec.id" class="lsm-dp-card">
            <div class="lsm-dp-title-row">
              <h4>{{ sec.titleVi }}</h4>
              <span class="lsm-dp-weight">{{ sec.weightLabel }}</span>
            </div>
            <p class="lsm-dp-lead">{{ sec.leadVi }}</p>
            <p v-for="(para, pi) in sec.paragraphs" :key="pi" class="lsm-dp-para">{{ para }}</p>
            <div v-if="sec.cues?.length" class="lsm-dp-cues">
              <span v-for="cue in sec.cues" :key="cue" class="lsm-dp-cue">{{ cue }}</span>
            </div>
          </section>
        </div>
        <p v-if="deepPortrait.classicalCitations?.length" class="lsm-dp-sources" data-test="deep-portrait-sources">
          <strong>Cổ thư đối chiếu:</strong> {{ deepPortrait.classicalCitations.map((c) => c.bookVi).join(" · ") }}
        </p>
      </div>

      <details v-if="reportAstCards.length" class="lsm-ast-details lsm-no-print">
        <summary class="lsm-ast-summary">
          Gợi ý đối chiếu cổ học & khoa học theo trạm ({{
            reportAstAllCards.length > reportAstCards.length
              ? `Hiển thị ${reportAstCards.length}/${reportAstAllCards.length} thẻ khớp`
              : `${reportAstCards.length} mục`
          }})
        </summary>
        <ul class="lsm-ast-list">
          <li v-for="item in reportAstCards" :key="item.card_id" class="lsm-ast-item">
            <div class="lsm-ast-meta">
              <span class="lsm-ast-badge">{{ STATION_BADGE_LABELS[item.station] || "Chung" }}</span>
              <span v-if="item.is_reversed" class="lsm-ast-rev">Lưu ý bối cảnh / góc chụp</span>
            </div>
            <p class="lsm-ast-stmt">{{ item.statement_vi }}</p>
            <p v-if="item.why_root_vi" class="lsm-mini-note">{{ item.why_root_vi }}</p>
          </li>
        </ul>
        <div v-if="reportAstAllCards.length > reportAstCards.length" class="lsm-ast-more-row">
          <span class="lsm-mini-note" data-test="lsm-ast-count-note">
            Hiển thị {{ reportAstCards.length }}/{{ reportAstAllCards.length }} thẻ khớp
          </span>
          <button type="button" class="lsm-link-btn lsm-ast-more-btn" @click="expandAllAstCards">
            Xem thêm {{ reportAstAllCards.length - reportAstCards.length }} thẻ
          </button>
        </div>
      </details>

      <div class="lsm-btn-row lsm-no-print">
        <button type="button" class="lsm-btn-primary" @click="sendSummaryToHoiTu">
          Mở đối chiếu trên Trang Hội Tụ
        </button>
        <button type="button" class="lsm-btn-ghost lsm-copy-btn" @click="copyLocalSummary">
          Sao chép tóm tắt 2027
        </button>
        <button type="button" class="lsm-btn-ghost lsm-ics-btn" @click="downloadLocalIcs">
          Lưu lịch 7 ngày (.ics)
        </button>
        <button type="button" class="lsm-btn-ghost lsm-print-btn" @click="printLocalCard">
          In / Lưu thẻ 2027 (PDF)
        </button>
        <button type="button" class="lsm-btn-ghost lsm-png-btn" @click="saveLocalCardPng">
          Chia sẻ / Tải ảnh thẻ 2027 (PNG)
        </button>
        <span v-if="copyNotice" class="lsm-ok" role="status">{{ copyNotice }}</span>
        <span v-if="sentToHoiTu" class="lsm-ok">Đã chuyển bản tóm tắt phi định danh sang Trang Hội Tụ (chỉ trong tab này).</span>
      </div>
      <p class="lsm-print-only">
        Bản tự soi cá nhân (không gửi ảnh lên máy chủ)<template v-if="printedDateLabel"> · Ngày xuất: {{ printedDateLabel }}</template>.
      </p>
    </article>
  </section>
</template>

<style scoped>
.lsm-deep-portrait {
  margin: 12px 0;
  padding: 12px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.3));
  background: var(--read-bg-soft, #16110d);
}
.lsm-dp-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 10px;
  font-size: calc(0.96rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.lsm-dp-badge {
  padding: 3px 9px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  border: 1px solid var(--read-jade-soft, #9ecbb3);
  color: var(--read-jade-soft, #9ecbb3);
}
.lsm-dp-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 10px;
}
.lsm-dp-card {
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.22));
  background: var(--read-surface, #1c1611);
}
.lsm-dp-title-row {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 4px;
}
.lsm-dp-title-row h4 {
  margin: 0;
  font-size: calc(0.88rem * var(--reading-scale, 1));
  color: var(--read-text, #f0e6d5);
}
.lsm-dp-weight {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
  font-weight: 600;
}
.lsm-dp-lead {
  margin: 4px 0 6px;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-soft, #e0d2bc);
  font-style: italic;
}
.lsm-dp-para {
  margin: 0 0 6px;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text, #f0e6d5);
}
.lsm-dp-cues {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 6px;
}
.lsm-dp-cue {
  padding: 2px 8px;
  border-radius: 999px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.22));
  color: var(--read-text-soft, #e0d2bc);
}
.lsm-dp-sources {
  margin: 10px 0 0;
  padding-top: 8px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.2));
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text-soft, #e0d2bc);
}
.lsm-shell {
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.14));
  border-radius: 14px;
  padding: 16px;
  margin-bottom: 18px;
}
.lsm-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 10px;
  align-items: flex-start;
  margin-bottom: 12px;
}
.lsm-title { margin: 0 0 4px; font-size: calc(1.05rem * var(--reading-scale, 1)); color: var(--read-text, #1f1b16); }
.lsm-sub { margin: 0; font-size: calc(0.88rem * var(--reading-scale, 1)); color: var(--read-text-soft, #5c5347); line-height: 1.45; }
.lsm-badge {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--read-bg-soft, #f4efe6);
  border: 1px solid var(--read-jade, var(--read-border, rgba(31, 27, 22, 0.16)));
  color: var(--read-accent, #8a5a2b);
  max-width: 100%;
  overflow-wrap: anywhere;
  white-space: normal;
}
.lsm-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.lsm-tab {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.18));
  background: var(--read-bg-soft, #f6f1e8);
  color: var(--read-text, #1f1b16);
  cursor: pointer;
  font-size: calc(0.88rem * var(--reading-scale, 1));
}
.lsm-tab-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: currentColor;
  flex-shrink: 0;
}
.lsm-tab.is-active {
  background: var(--read-btn-bg, #e5b74c);
  border-color: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  font-weight: 600;
}
.lsm-btn-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }
.lsm-btn-primary, .lsm-btn-ghost, .lsm-file-btn {
  min-height: 44px;
  padding: 8px 12px;
  border-radius: 8px;
  font-size: calc(0.85rem * var(--reading-scale, 1));
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.lsm-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: 1px solid var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.lsm-btn-ghost, .lsm-file-btn {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.lsm-file-btn input[type="file"] { display: none; }
.lsm-link-btn { background: none; border: none; color: var(--read-accent, #e8be5a); text-decoration: underline; cursor: pointer; font-size: calc(0.84rem * var(--reading-scale, 1)); }
.lsm-stage-grid { display: grid; grid-template-columns: minmax(0, 260px) minmax(0, 1fr); gap: 14px; align-items: start; }
.lsm-stage-box {
  position: relative;
  width: 100%;
  aspect-ratio: 3 / 4;
  border-radius: 10px;
  overflow: hidden;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
}
.lsm-canvas { width: 100%; height: 100%; object-fit: cover; display: block; }
.lsm-canvas-overlay { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover; pointer-events: none; }
.lsm-face-labels { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
.lsm-zone-pill {
  position: absolute;
  left: 4px;
  transform: translateY(-50%);
  display: flex;
  flex-direction: column;
  padding: 2px 5px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.35));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  font-size: 0.64rem;
  font-weight: 600;
  line-height: 1.15;
  white-space: nowrap;
}
.lsm-zone-pill small {
  font-size: 0.62rem;
  font-weight: 500;
  color: var(--read-text-soft, #bfa98b);
}
.lsm-peak-tag {
  position: absolute;
  transform: translate(-50%, -100%);
  padding: 1px 4px;
  border-radius: 4px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  color: var(--read-text, #f0e6d5);
  font-size: 0.64rem;
  font-weight: 700;
  line-height: 1.15;
}
.lsm-peak-tag.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-accent, #e8be5a);
}
.lsm-overlay { position: absolute; inset: 0; width: 100%; height: 100%; cursor: grab; touch-action: none; }
.lsm-overlay:active { cursor: grabbing; }
.lsm-face-oval { fill: none; stroke: var(--read-text-soft, #6f6558); stroke-width: 0.8; stroke-dasharray: 2 2; }
.lsm-midline { stroke: var(--read-jade-soft, #6fa388); stroke-width: 0.9; stroke-dasharray: 2.5 2; opacity: 0.9; }
.lsm-palm-silhouette { fill: none; stroke: var(--read-text-soft, #6f6558); stroke-width: 1; opacity: 0.8; }
.lsm-line { stroke: var(--read-accent, #9a6026); stroke-width: 1.1; stroke-dasharray: 3 2; }
.lsm-peak-dot { fill: var(--read-note-bg, #fffdf9); stroke: var(--read-accent, #8a5a2b); stroke-width: 1; }
.lsm-peak-dot.is-active { fill: var(--read-accent, #8a5a2b); }
.lsm-palm-rect { fill: rgba(138, 90, 43, 0.08); stroke: var(--read-accent, #8a5a2b); stroke-width: 1; stroke-dasharray: 2 2; }
.lsm-palm-line { fill: none; stroke: var(--read-han, #e8be5a); stroke-width: 1.4; stroke-linecap: round; }
.lsm-palm-line.is-tri { stroke: var(--read-jade-soft, #6fa388); }
.lsm-palm-line.is-sinh { stroke: var(--read-vermilion-text, #f27e68); }
.lsm-fp-pair { display: flex; flex-direction: column; gap: 10px; }
.lsm-fp-box { aspect-ratio: 1 / 1; }
.lsm-fp-preview {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  height: 100%;
  padding: 12px;
  text-align: center;
}
.lsm-fp-svg { width: 112px; height: 112px; }
.lsm-ridge { fill: none; stroke: var(--read-accent, #8a5a2b); stroke-width: 2.2; stroke-linecap: round; opacity: 0.85; }
.lsm-loupe-box { display: flex; flex-direction: column; align-items: center; gap: 4px; }
.lsm-loupe { width: 140px; height: 140px; border-radius: 50%; border: 2px solid var(--read-accent, #8a5a2b); background: var(--read-bg-soft, #f4efe6); }
.lsm-controls { display: flex; flex-direction: column; gap: 8px; }
.lsm-slider, .lsm-select, .lsm-field { display: flex; flex-direction: column; gap: 3px; font-size: calc(0.84rem * var(--reading-scale, 1)); color: var(--read-text, #1f1b16); }
.lsm-slider input[type="range"] { width: 100%; accent-color: var(--read-btn-bg, #e5b74c); }
.lsm-select select, .lsm-field input {
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.22));
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
}
.lsm-peak-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.lsm-chip {
  min-height: 44px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.2));
  background: var(--read-note-bg, #fffdf9);
  color: var(--read-text, #1f1b16);
  font-size: calc(0.8rem * var(--reading-scale, 1));
  cursor: pointer;
}
.lsm-chip.is-selected {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.lsm-check { display: flex; align-items: center; gap: 8px; font-size: calc(0.84rem * var(--reading-scale, 1)); color: var(--read-text, #f0e6d5); cursor: pointer; }
.lsm-check input[type="checkbox"] {
  width: 16px;
  height: 16px;
  min-width: 16px;
  min-height: 0;
  flex-shrink: 0;
  margin: 0;
  accent-color: var(--read-btn-bg, #e5b74c);
}
.lsm-context-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.lsm-action-bar { margin-top: 12px; }
.lsm-camera-box { margin-bottom: 12px; }
.lsm-video { width: 100%; max-width: 320px; border-radius: 10px; border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21)); margin-bottom: 8px; }
.lsm-voice-station { display: flex; flex-direction: column; gap: 10px; }
.lsm-voice-metrics {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
}
.lsm-vm-row { display: grid; grid-template-columns: 118px minmax(0, 1fr) 32px; gap: 8px; align-items: center; font-size: calc(0.84rem * var(--reading-scale, 1)); }
.lsm-vm-label { color: var(--read-text, #f0e6d5); font-weight: 600; }
.lsm-vm-track { height: 8px; border-radius: 999px; background: var(--read-note-bg, #221b14); border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21)); overflow: hidden; }
.lsm-vm-fill { height: 100%; background: var(--read-han, #e8be5a); border-radius: 999px; }
.lsm-vm-fill.is-am { background: var(--read-jade-soft, #9ecbb3); }
.lsm-vm-fill.is-warn { background: var(--read-vermilion-text, #f27e68); }
.lsm-sharpness-box { width: 100%; display: flex; flex-direction: column; gap: 4px; margin-top: 4px; }
.lsm-live-sharp { max-width: 320px; margin-bottom: 8px; }
.lsm-sharp-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 6px; }
.lsm-sharp-ok { margin: 0; font-size: calc(0.78rem * var(--reading-scale, 1)); font-weight: 600; }
.lsm-ast-details {
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  background: var(--read-bg-soft, #16110d);
  padding: 8px 12px;
}
.lsm-ast-summary {
  display: list-item;
  cursor: pointer;
  padding: 4px 0;
  font-size: calc(0.86rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-accent, #e8be5a);
}
.lsm-opt-details {
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  background: var(--read-bg-soft, #16110d);
  padding: 6px 10px;
}
.lsm-opt-details summary {
  display: list-item;
  cursor: pointer;
  padding: 4px 0;
  font-size: calc(0.83rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-accent, #e8be5a);
}
.lsm-opt-body {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-top: 6px;
}
.lsm-opt-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(128px, 1fr));
  gap: 8px;
}
.lsm-ast-list { list-style: none; margin: 10px 0 0; padding: 0; display: grid; gap: 8px; }
.lsm-ast-item {
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.14));
  padding-top: 8px;
}
.lsm-ast-meta { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 3px; }
.lsm-ast-badge {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  padding: 2px 7px;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.28));
  color: var(--read-text, #f0e6d5);
}
.lsm-ast-rev { font-size: calc(0.75rem * var(--reading-scale, 1)); color: var(--read-vermilion-text, #f27e68); font-weight: 600; }
.lsm-ast-stmt { margin: 0 0 2px; font-size: calc(0.85rem * var(--reading-scale, 1)); line-height: 1.45; color: var(--read-text, #f0e6d5); }
.lsm-ast-more-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px solid var(--read-border, rgba(232, 190, 90, 0.14));
}
.lsm-ast-more-btn {
  min-height: 44px;
  padding: 6px 10px;
}
.lsm-vm-val { text-align: right; font-variant-numeric: tabular-nums; color: var(--read-text-soft, #e0d2bc); }
.lsm-mini-note { margin: 0; font-size: calc(0.83rem * var(--reading-scale, 1)); color: var(--read-text-soft, #e0d2bc); line-height: 1.4; }
.lsm-warn { margin: 6px 0; font-size: calc(0.84rem * var(--reading-scale, 1)); color: var(--read-vermilion-text, var(--read-red, #f27e68)); }
.lsm-ok { margin: 6px 0; font-size: calc(0.84rem * var(--reading-scale, 1)); color: var(--read-green, #9ecbb3); }
.lsm-report { display: grid; gap: 10px; margin-top: 12px; }
.lsm-tier-card {
  background: var(--read-bg-soft, #f6f1e8);
  border: 1px solid var(--read-border, rgba(31, 27, 22, 0.14));
  border-radius: 10px;
  padding: 12px;
}
.lsm-tier-card h4 { margin: 4px 0 6px; font-size: calc(1rem * var(--reading-scale, 1)); color: var(--read-text, #1f1b16); }
.lsm-tier-card p { margin: 4px 0; font-size: calc(0.88rem * var(--reading-scale, 1)); line-height: 1.45; }
.lsm-tier-tag { font-size: calc(0.76rem * var(--reading-scale, 1)); font-weight: 700; color: var(--read-accent, #8a5a2b); text-transform: uppercase; letter-spacing: 0.03em; }
.lsm-imagery { color: var(--read-text-soft, #5c5347); }
.lsm-action { padding: 6px 8px; border-radius: 6px; background: var(--read-note-bg, #fffdf9); border: 1px solid var(--read-border, rgba(31, 27, 22, 0.12)); }
.lsm-list { margin: 6px 0 0; padding-left: 18px; font-size: calc(0.86rem * var(--reading-scale, 1)); line-height: 1.48; }
.lsm-tier3-head { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: baseline; gap: 6px; }
.lsm-habit-track { height: 5px; border-radius: 999px; background: var(--read-note-bg, #221b14); border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21)); overflow: hidden; margin: 6px 0 8px; }
.lsm-habit-fill { height: 100%; background: var(--read-jade-soft, #9ecbb3); transition: width 180ms ease; }
.lsm-habit-list { display: flex; flex-direction: column; gap: 6px; }
.lsm-habit-item { align-items: flex-start; line-height: 1.45; font-size: calc(0.86rem * var(--reading-scale, 1)); }
.lsm-habit-item input[type="checkbox"] { margin-top: 2px; }
.lsm-habit-item.is-done span { color: var(--read-text-soft, #bfa98b); text-decoration: line-through; }
.lsm-quick-row { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-bottom: 10px; }
.lsm-advanced-drawer {
  margin-top: 8px;
  border-radius: 10px;
  border: 1px dashed var(--read-border-strong, rgba(232, 190, 90, 0.28));
  background: var(--read-bg-soft, #16110d);
  padding: 6px 10px;
}
.lsm-advanced-drawer summary {
  min-height: 44px;
  display: list-item;
  padding: 10px 4px;
  cursor: pointer;
  font-size: calc(0.82rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-text-soft, #e0d2bc);
}
.lsm-advanced-body {
  padding-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.lsm-print-only { display: none; }
.lsm-shell :is(button, summary, input, select, a):focus-visible {
  outline: 2px solid var(--read-accent, #e8be5a);
  outline-offset: 2px;
}
@media (max-width: 680px) {
  .lsm-stage-grid { grid-template-columns: 1fr; }
  .lsm-stage-box { max-width: 300px; margin: 0 auto; }
}
@media print {
  .lsm-quick-row,
  .lsm-tabs,
  .lsm-station,
  .lsm-camera-box,
  .lsm-context-row,
  .lsm-action-bar,
  .lsm-no-print,
  .lsm-badge,
  .lsm-warn,
  .lsm-ok {
    display: none !important;
  }
  .lsm-deep-portrait,
  .lsm-dp-card {
    background: #fff !important;
    color: #1f1b16 !important;
    border: 1px solid #d1c7b7 !important;
    break-inside: avoid;
  }
  .lsm-dp-head,
  .lsm-dp-title-row h4,
  .lsm-dp-weight,
  .lsm-dp-lead,
  .lsm-dp-para,
  .lsm-dp-badge,
  .lsm-dp-cue,
  .lsm-dp-sources {
    color: #1f1b16 !important;
    background: transparent !important;
    border-color: #d1c7b7 !important;
  }
  .lsm-shell {
    border: none !important;
    background: #fff !important;
    color: #1f1b16 !important;
    padding: 0 !important;
    margin: 0 !important;
  }
  .lsm-tier-card {
    background: #fff !important;
    color: #1f1b16 !important;
    border: 1px solid #d1c7b7 !important;
    break-inside: avoid;
  }
  .lsm-tier-card h4,
  .lsm-tier-tag,
  .lsm-imagery,
  .lsm-mini-note,
  .lsm-habit-item,
  .lsm-habit-item span,
  .lsm-action {
    color: #1f1b16 !important;
    background: #fff !important;
  }
  .lsm-habit-item.is-done span {
    color: #5c5347 !important;
  }
  .lsm-print-only {
    display: block !important;
    margin: 4px 0 0 !important;
    font-size: 0.78rem !important;
    color: #5c5347 !important;
  }
}
</style>
