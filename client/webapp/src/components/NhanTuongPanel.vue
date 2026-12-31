<script setup>
/**
 * NhanTuongPanel.vue — Viện Nhân Tướng Thực Chứng (Bản sản phẩm thương mại).
 *
 * Thiết kế & nguyên tắc:
 * - Bảng màu Giấy Dó / Sơn Mài Hắc Kim (token `--read-*`), tuyệt đối không dùng tím AI.
 * - 5 sơ đồ SVG tương tác thật ngay trong màn hình (mặt Tam Đình 4 vạch kéo sống,
 *   lòng bàn tay 3 đường chỉ chính, 3 mẫu vân tay Núi / Móc / Xoáy kèm chọn nhanh 1 chạm).
 * - Khi tải ảnh mặt mà chưa kéo thước tay -> gửi `null` cho 3 tỷ lệ để máy chủ tự định vị vùng da mặt.
 * - Camera kép iOS/Zalo (WebRTC chuẩn iOS + nút Camera gốc hệ điều hành + nén HEIC <= 25 MB trong RAM).
 * - Kết quả mở đầu bằng Bản đọc chân dung 4 tầng (`Tâm → Thần → Khí → Hình`), điển tịch dịch nghĩa
 *   và lịch thực hành 7 ngày; toàn bộ thông số kỹ thuật / mã thẻ thu gọn trong `<details class="nt-tech-audit">`.
 */
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { measureMicrophone5s } from "../utils/nhanTuongVoiceMeter.js";
import { formatShareableReading } from "../utils/nhanTuongShare.js";
import { buildSevenDayPlanIcs } from "../utils/nhanTuongCalendar.js";
import TietKhiCompass from "./nhanTuong/TietKhiCompass.vue";
import FourCycleKhiSac from "./nhanTuong/FourCycleKhiSac.vue";
import MythCheckQuiz from "./nhanTuong/MythCheckQuiz.vue";
import FourLayerBalanceSvg from "./nhanTuong/FourLayerBalanceSvg.vue";
import GaltonFingerChart from "./nhanTuong/GaltonFingerChart.vue";
import CheiroPalmGuide from "./nhanTuong/CheiroPalmGuide.vue";
import ClassicalMonographShelf from "./nhanTuong/ClassicalMonographShelf.vue";
import VoiceBreathGuide from "./nhanTuong/VoiceBreathGuide.vue";
import VoiceReadingPrompts from "./nhanTuong/VoiceReadingPrompts.vue";
import NguNhacTuDocGuide from "./nhanTuong/NguNhacTuDocGuide.vue";
import EastWestBridgeCard from "./nhanTuong/EastWestBridgeCard.vue";
import SelfieDistanceLens from "./nhanTuong/SelfieDistanceLens.vue";
import FingerRatioExplorer from "./nhanTuong/FingerRatioExplorer.vue";
import WhorlOddsExplorer from "./nhanTuong/WhorlOddsExplorer.vue";
import ThanhAmQuadrant from "./nhanTuong/ThanhAmQuadrant.vue";

const props = defineProps({
  apiBase: { type: String, default: "/api/nhan-tuong" },
  initialT0Profile: { type: Object, default: null },
});

const tietKhiTerms = ref([]);
const tietKhiLoading = ref(false);
const tietKhiError = ref("");
const monographsList = ref([]);
const monographsLoading = ref(false);
const monographsError = ref("");
const copyStatus = ref("");
let copyResetTimer = null;

async function loadMonographs(ev) {
  if (!ev?.target?.open || monographsList.value.length > 0 || monographsLoading.value) return;
  monographsLoading.value = true;
  monographsError.value = "";
  try {
    const res = await fetch(`${props.apiBase}/sach-12-tang?scope=all&limit=36`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (Array.isArray(data?.monographs)) {
      monographsList.value = data.monographs;
    }
  } catch {
    monographsError.value = "Chưa tải được danh mục 36 chuyên khảo cổ tịch lúc này.";
  } finally {
    monographsLoading.value = false;
  }
}

async function copyPortraitSummary() {
  if (!report.value) return;
  const text = formatShareableReading(report.value, voiceMetrics.value);
  try {
    if (navigator?.clipboard?.writeText) {
      await navigator.clipboard.writeText(text);
    } else {
      throw new Error("clipboard_unavailable");
    }
    copyStatus.value = "Đã sao chép bản đọc sạch";
  } catch {
    copyStatus.value = "Trình duyệt chặn tự sao chép — vui lòng bôi đen bản đọc";
  }
  if (copyResetTimer) clearTimeout(copyResetTimer);
  copyResetTimer = setTimeout(() => {
    copyStatus.value = "";
  }, 3500);
}

function downloadSevenDayCalendar() {
  const plan = report.value?.portrait_synthesis?.seven_day_plan;
  const ics = buildSevenDayPlanIcs(plan);
  if (!ics) return;
  try {
    const blob = new Blob([ics], { type: "text/calendar;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "yi-nhan-tuong-7-ngay.ics";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    copyStatus.value = "Đã tải lịch tự rèn 7 ngày (.ics)";
  } catch {
    copyStatus.value = "Trình duyệt chưa hỗ trợ tải tệp lịch tự động";
  }
  if (copyResetTimer) clearTimeout(copyResetTimer);
  copyResetTimer = setTimeout(() => {
    copyStatus.value = "";
  }, 3500);
}

async function loadTietKhiMeta(ev) {
  if (!ev?.target?.open || tietKhiTerms.value.length === 24 || tietKhiLoading.value) return;
  tietKhiLoading.value = true;
  tietKhiError.value = "";
  try {
    const res = await fetch(`${props.apiBase}/meta`);
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    if (Array.isArray(data?.tiet_khi_24) && data.tiet_khi_24.length === 24) {
      tietKhiTerms.value = data.tiet_khi_24;
    }
  } catch {
    tietKhiError.value = "Chưa tải được dữ liệu 24 tiết khí lúc này.";
  } finally {
    tietKhiLoading.value = false;
  }
}

const FINGER_KEYS = ["L1", "L2", "L3", "L4", "L5", "R1", "R2", "R3", "R4", "R5"];
const LEFT_FINGERS = ["L1", "L2", "L3", "L4", "L5"];
const RIGHT_FINGERS = ["R1", "R2", "R3", "R4", "R5"];
const FINGER_LABELS = {
  L1: "Trái · Cái", L2: "Trái · Trỏ", L3: "Trái · Giữa", L4: "Trái · Áp út", L5: "Trái · Út",
  R1: "Phải · Cái", R2: "Phải · Trỏ", R3: "Phải · Giữa", R4: "Phải · Áp út", R5: "Phải · Út",
};
const SHORT_FINGER_LABELS = {
  L1: "Cái", L2: "Trỏ", L3: "Giữa", L4: "Áp út", L5: "Út",
  R1: "Cái", R2: "Trỏ", R3: "Giữa", R4: "Áp út", R5: "Út",
};
const FACS_OPTIONS = [
  { code: "AU1", label: "Nhướng đầu mày" },
  { code: "AU4", label: "Cau mày suy tư" },
  { code: "AU6", label: "Cười dịu quanh mắt" },
  { code: "AU12", label: "Mỉm cười nhẹ" },
  { code: "AU15", label: "Khóe môi chùng xuống" },
  { code: "AU20", label: "Môi căng ngang" },
];
const HAND_TYPE_OPTIONS = [
  { value: "chua_ro", label: "Chưa chọn" },
  { value: "elementary", label: "Thực tiễn (lòng rộng, ngón chắc)" },
  { value: "square", label: "Vuông vức (trật tự, kiên nhẫn)" },
  { value: "spatulate", label: "Mái chèo (năng động, khám phá)" },
  { value: "philosophic", label: "Triết lý (ngón dài rõ khớp)" },
  { value: "conic", label: "Thon mềm (tinh tế, cảm xúc)" },
  { value: "psychic", label: "Mảnh thanh (nhạy cảm nghệ thuật)" },
  { value: "mixed", label: "Hỗn hợp (đa năng, linh hoạt)" },
];
const LINE_OPTIONS = [
  { value: "chua_ro", label: "Chưa chọn" },
  { value: "dai_ro", label: "Dài, rõ nét" },
  { value: "trung_binh", label: "Trung bình" },
  { value: "ngan", label: "Ngắn" },
  { value: "dut_quang", label: "Ngắt quãng" },
  { value: "phan_nhanh", label: "Phân nhánh" },
];

const MAX_RAW_FILE_BYTES = 25 * 1024 * 1024;
const MAX_UPLOAD_BYTES_FALLBACK = 5 * 1024 * 1024;
const RESIZE_TRIGGER_BYTES = 900 * 1024;
const MAX_IMAGE_SIDE_PX = 1024;
const JPEG_QUALITY = 0.88;

const inputMode = ref("svg"); // "svg" | "photo"
const activeChannel = ref("face"); // "face" | "palm" | "fingerprint" | "demeanor"
const showNguNhac = ref(true);
const activeDemoId = ref("");
const loading = ref(false);

const DEMO_PERSONAS = [
  {
    id: "xuan-than-vung",
    label: "Sáng xuân · Thần khí vững",
    desc: "Ánh sáng đều, ngủ đủ, giọng trong vang",
    patch: {
      face: { camera_distance_cm: 150, thuong_dinh_ratio: 0.33, trung_dinh_ratio: 0.34, ha_dinh_ratio: 0.33, anh_sang_kem: false, thieu_ngu: false, tu_the_vung: true, facs_aus: [] },
      palm: { hand_type: "square", tam_dao: "dai_ro", tri_dao: "dai_ro", sinh_dao: "dai_ro", lo_au_chi_tay: false },
      fingerprint: { pattern: "loop" },
      demeanor: { thanh_am: "trong_vang", am_du_am: "thu_gon_deu", tinh_thai: "chu_toan_vung", than_mat: "dinh_tinh_sang", tu_the: "ngay_ngan_tu_nhien", gio_ngu_dem_qua: 8, muc_cang_thang_1_5: 1, van_dong_tuan_nay: "deu", co_ky_luat_chu_mat: true, hanh_vi_nhat_quan: true },
      marks: { hairline: 12, brow: 38, nose: 69, chin: 96 },
    },
  },
  {
    id: "cuoi-nam-thieu-ngu",
    label: "Thiếu ngủ · Selfie 30 cm",
    desc: "Thử cảnh báo méo góc & sắc tạm",
    patch: {
      face: { camera_distance_cm: 30, thuong_dinh_ratio: 0.31, trung_dinh_ratio: 0.39, ha_dinh_ratio: 0.30, anh_sang_kem: true, thieu_ngu: true, tu_the_vung: false, facs_aus: ["AU4"] },
      palm: { hand_type: "mixed", tam_dao: "trung_binh", tri_dao: "trung_binh", sinh_dao: "trung_binh", lo_au_chi_tay: false },
      fingerprint: { pattern: "unknown" },
      demeanor: { thanh_am: "khan_tam_thoi", am_du_am: "hut_hoi", tinh_thai: "thoi_thai_cang", than_mat: "met_moi_tam", tu_the: "khom_met", gio_ngu_dem_qua: 4, muc_cang_thang_1_5: 4, van_dong_tuan_nay: "it", co_ky_luat_chu_mat: false, hanh_vi_nhat_quan: false },
      marks: { hairline: 12, brow: 36, nose: 71, chin: 96 },
    },
  },
  {
    id: "chi-tay-ngan",
    label: "Băn khoăn chỉ tay ngắn",
    desc: "Thử rào bác bỏ đoán tuổi thọ",
    patch: {
      face: { camera_distance_cm: 150, thuong_dinh_ratio: 0.34, trung_dinh_ratio: 0.33, ha_dinh_ratio: 0.33, anh_sang_kem: false, thieu_ngu: false, tu_the_vung: true, facs_aus: [] },
      palm: { hand_type: "conic", tam_dao: "trung_binh", tri_dao: "dai_ro", sinh_dao: "ngan", lo_au_chi_tay: true },
      fingerprint: { pattern: "arch" },
      demeanor: { thanh_am: "nho_nhe", am_du_am: "thu_gon_deu", tinh_thai: "nhuoc_chan_thanh", than_mat: "binh_thuong", tu_the: "ngay_ngan_tu_nhien", gio_ngu_dem_qua: 6, muc_cang_thang_1_5: 3, van_dong_tuan_nay: "deu", co_ky_luat_chu_mat: false, hanh_vi_nhat_quan: true },
      marks: { hairline: 11, brow: 39, nose: 68, chin: 96 },
    },
  },
  {
    id: "tay-phan-tich-giong-tram",
    label: "Tay phân tích · Giọng trầm",
    desc: "Dáng tay dài, vân xoáy, trầm ấm",
    patch: {
      face: { camera_distance_cm: 150, thuong_dinh_ratio: 0.36, trung_dinh_ratio: 0.33, ha_dinh_ratio: 0.31, anh_sang_kem: false, thieu_ngu: false, tu_the_vung: true, facs_aus: [] },
      palm: { hand_type: "philosophic", tam_dao: "dai_ro", tri_dao: "dai_ro", sinh_dao: "trung_binh", lo_au_chi_tay: false },
      fingerprint: { pattern: "whorl" },
      demeanor: { thanh_am: "tram_am", am_du_am: "thu_gon_deu", tinh_thai: "cuong_boc_truc", than_mat: "dinh_tinh_sang", tu_the: "ngay_ngan_tu_nhien", gio_ngu_dem_qua: 7, muc_cang_thang_1_5: 2, van_dong_tuan_nay: "deu", co_ky_luat_chu_mat: true, hanh_vi_nhat_quan: true },
      marks: { hairline: 10, brow: 41, nose: 69, chin: 96 },
    },
  },
];

async function applyDemoPersona(persona) {
  activeDemoId.value = persona.id;
  inputMode.value = "svg";
  stopCamera();
  clearAllFiles();
  Object.assign(form.face, persona.patch.face);
  Object.assign(form.palm, { digit_2d_length: "", digit_4d_length: "", self_measured_2d4d: true }, persona.patch.palm);
  Object.assign(form.demeanor, { chi_la_thoi_thai: false }, persona.patch.demeanor);
  form.fingerprint.doi_suy_dien_van_menh = false;
  Object.assign(tamDinhMarks, persona.patch.marks);
  tamDinhTouched.value = true;
  resetFingerprints();
  if (persona.patch.fingerprint.pattern !== "unknown") {
    for (const k of ["L1", "L2", "R1", "R2"]) {
      form.fingerprint.fingers[k] = persona.patch.fingerprint.pattern;
    }
  }
  await submitAnalysis();
}
const errorMsg = ref("");
const report = ref(null);
const completedHabits = ref([]);
watch(report, () => {
  completedHabits.value = [];
});
function isHabitDone(slot) {
  return completedHabits.value.includes(slot);
}
function toggleHabit(slot) {
  if (completedHabits.value.includes(slot)) {
    completedHabits.value = completedHabits.value.filter((s) => s !== slot);
  } else {
    completedHabits.value = [...completedHabits.value, slot];
  }
}
const habitTotal = computed(() => report.value?.portrait_synthesis?.seven_day_plan?.length || 0);
const habitDoneCount = computed(() => {
  const plan = report.value?.portrait_synthesis?.seven_day_plan;
  if (!Array.isArray(plan)) return 0;
  return plan.filter((s) => completedHabits.value.includes(s.slot)).length;
});
const habitProgressPct = computed(() =>
  habitTotal.value > 0 ? Math.round((habitDoneCount.value / habitTotal.value) * 100) : 0,
);
const tamDinhTouched = ref(false);

const cameraOpen = ref(false);
const cameraError = ref("");
const cameraTarget = ref("face");
const cameraFacing = ref("user");
const countdownSec = ref(0);
const videoEl = ref(null);
let activeStream = null;
let cameraSession = 0;
let countdownTimer = null;

const fileInputRefs = reactive({ face: null, palm: null, fingerprint: null });
const nativeCaptureRefs = reactive({ face: null, palm: null, fingerprint: null });
const pendingFiles = reactive({ face: null, palm: null, fingerprint: null });
const pendingNames = reactive({ face: "", palm: "", fingerprint: "" });
const tamDinhMarks = reactive({ hairline: 12, brow: 38, nose: 69, chin: 96 });

const form = reactive({
  face: {
    camera_distance_cm: 150,
    thuong_dinh_ratio: 0.33,
    trung_dinh_ratio: 0.34,
    ha_dinh_ratio: 0.33,
    facs_aus: [],
    anh_sang_kem: false,
    thieu_ngu: false,
    tu_the_vung: true,
  },
  palm: {
    hand_side: "right",
    hand_type: "chua_ro",
    digit_2d_length: "",
    digit_4d_length: "",
    self_measured_2d4d: true,
    tam_dao: "chua_ro",
    tri_dao: "chua_ro",
    sinh_dao: "chua_ro",
    lo_au_chi_tay: false,
  },
  fingerprint: {
    fingers: Object.fromEntries(FINGER_KEYS.map((k) => [k, "unknown"])),
    doi_suy_dien_van_menh: false,
  },
  demeanor: {
    thanh_am: "chua_ro",
    am_du_am: "chua_ro",
    tinh_thai: "chua_ro",
    than_mat: "binh_thuong",
    tu_the: "ngay_ngan_tu_nhien",
    gio_ngu_dem_qua: 7,
    muc_cang_thang_1_5: 2,
    van_dong_tuan_nay: "chua_ro",
    chi_la_thoi_thai: false,
    co_ky_luat_chu_mat: false,
    hanh_vi_nhat_quan: false,
    xet_hanh_vi_thuc: true,
    xet_nang_luc_thuc: true,
  },
  enableT0: Boolean(props.initialT0Profile),
  t0: {
    source_school: props.initialT0Profile?.source_school || "bat_tu",
    nhat_chu_hanh: props.initialT0Profile?.nhat_chu_hanh || "",
    vuong_nhuoc: props.initialT0Profile?.vuong_nhuoc || "",
    menh_chinh_tinh_text: (props.initialT0Profile?.menh_chinh_tinh || []).join(", "),
    van_hien_tai_ghi_chu: props.initialT0Profile?.van_hien_tai_ghi_chu || "",
    self_party_pct: props.initialT0Profile?.self_party_pct ?? "",
  },
});

const currentProfileName = computed(() => {
  try {
    return activePerson?.value ? personLabel(activePerson.value) : "";
  } catch {
    return "";
  }
});

const selfiePreviewWarning = computed(() => {
  const dist = Number(form.face.camera_distance_cm);
  return Number.isFinite(dist) && dist > 0 && dist <= 50;
});

const hasAnyPendingFile = computed(() => Boolean(pendingFiles.face || pendingFiles.palm || pendingFiles.fingerprint));

const sortedMarks = computed(() =>
  [
    Number(tamDinhMarks.hairline),
    Number(tamDinhMarks.brow),
    Number(tamDinhMarks.nose),
    Number(tamDinhMarks.chin),
  ]
    .map((n) => (Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : 0))
    .sort((a, b) => a - b),
);

const svgLineY = computed(() => {
  // Ánh xạ 0..100 vào tọa độ dọc 26..254 của khung SVG khuôn mặt (height 280)
  const mapY = (v) => Math.round(26 + (v / 100) * 228);
  return {
    hairline: mapY(sortedMarks.value[0]),
    brow: mapY(sortedMarks.value[1]),
    nose: mapY(sortedMarks.value[2]),
    chin: mapY(sortedMarks.value[3]),
  };
});

const tamDinhPct = computed(() => {
  const r1 = Number(form.face.thuong_dinh_ratio);
  const r2 = Number(form.face.trung_dinh_ratio);
  const r3 = Number(form.face.ha_dinh_ratio);
  const sum = (Number.isFinite(r1) ? r1 : 0) + (Number.isFinite(r2) ? r2 : 0) + (Number.isFinite(r3) ? r3 : 0);
  if (sum <= 0) return { thuong: 33, trung: 34, ha: 33 };
  return {
    thuong: Math.round((r1 / sum) * 100),
    trung: Math.round((r2 / sum) * 100),
    ha: Math.round((r3 / sum) * 100),
  };
});

const fingerprintSummary = computed(() => {
  let arch = 0; let loop = 0; let whorl = 0;
  for (const k of FINGER_KEYS) {
    const v = form.fingerprint.fingers[k];
    if (v === "arch") arch += 1;
    else if (v === "loop") loop += 1;
    else if (v === "whorl") whorl += 1;
  }
  return { arch, loop, whorl, total: arch + loop + whorl };
});

function lineStrokeStyle(quality) {
  if (quality === "dai_ro") return { width: "4", dash: "none", opacity: "1" };
  if (quality === "dut_quang") return { width: "3", dash: "7 5", opacity: "0.95" };
  if (quality === "ngan") return { width: "2.6", dash: "none", opacity: "0.75" };
  if (quality === "phan_nhanh") return { width: "3.4", dash: "none", opacity: "1" };
  if (quality === "trung_binh") return { width: "3", dash: "none", opacity: "0.9" };
  return { width: "2.2", dash: "3 4", opacity: "0.45" };
}

function toggleFacs(code) {
  const idx = form.face.facs_aus.indexOf(code);
  if (idx >= 0) form.face.facs_aus.splice(idx, 1);
  else form.face.facs_aus.push(code);
}

function applyPatternToUnset(pattern) {
  const unsetKeys = FINGER_KEYS.filter((k) => !form.fingerprint.fingers[k] || form.fingerprint.fingers[k] === "unknown");
  const targets = unsetKeys.length > 0 ? unsetKeys : FINGER_KEYS;
  for (const k of targets) form.fingerprint.fingers[k] = pattern;
}

function resetFingerprints() {
  for (const k of FINGER_KEYS) form.fingerprint.fingers[k] = "unknown";
}

function clampRatio(val) {
  return Math.max(0.1, Math.min(0.7, Math.round(val * 100) / 100));
}

function updateTamDinhFromMarks() {
  tamDinhTouched.value = true;
  const s = sortedMarks.value;
  const span = Math.max(1, s[3] - s[0]);
  form.face.thuong_dinh_ratio = clampRatio((s[1] - s[0]) / span);
  form.face.trung_dinh_ratio = clampRatio((s[2] - s[1]) / span);
  form.face.ha_dinh_ratio = clampRatio((s[3] - s[2]) / span);
}

function markTamDinhManual() {
  tamDinhTouched.value = true;
}

function zeroizeCanvas(canvas, ctx) {
  if (!canvas) return;
  try {
    if (ctx && typeof ctx.clearRect === "function") {
      ctx.clearRect(0, 0, canvas.width || 0, canvas.height || 0);
    }
  } finally {
    canvas.width = 0;
    canvas.height = 0;
  }
}

function canvasToJpegBlob(canvas, quality = JPEG_QUALITY) {
  return new Promise((resolve, reject) => {
    if (typeof canvas?.toBlob !== "function") {
      reject(new Error("Canvas không hỗ trợ toBlob."));
      return;
    }
    canvas.toBlob(
      (blob) => {
        if (blob) resolve(blob);
        else reject(new Error("Không xuất được ảnh JPEG từ canvas."));
      },
      "image/jpeg",
      quality,
    );
  });
}

function toJpgFileName(origName, fallbackPrefix = "image") {
  const base = String(origName || fallbackPrefix).replace(/\.[^.]+$/, "").trim() || fallbackPrefix;
  return `${base}.jpg`;
}

async function normalizeImageFileInRam(file, channel) {
  const isHeic = /heic|heif/i.test(String(file.type || "")) || /\.(heic|heif)$/i.test(String(file.name || ""));
  const shouldResize = file.size > RESIZE_TRIGGER_BYTES || isHeic;
  if (!shouldResize || typeof createImageBitmap !== "function") {
    if (isHeic) {
      throw new Error("Trình duyệt không hỗ trợ giải mã HEIC.");
    }
    return file;
  }
  let bitmap = null;
  let canvas = null;
  let ctx = null;
  try {
    bitmap = await createImageBitmap(file);
    const rawW = Number(bitmap?.width) || 0;
    const rawH = Number(bitmap?.height) || 0;
    if (rawW <= 0 || rawH <= 0) {
      if (isHeic || file.size > MAX_UPLOAD_BYTES_FALLBACK) {
        throw new Error("Kích thước ảnh không hợp lệ.");
      }
      return file;
    }
    const scale = Math.min(1, MAX_IMAGE_SIDE_PX / Math.max(rawW, rawH));
    const targetW = Math.max(1, Math.round(rawW * scale));
    const targetH = Math.max(1, Math.round(rawH * scale));
    canvas = document.createElement("canvas");
    canvas.width = targetW;
    canvas.height = targetH;
    ctx = canvas.getContext("2d");
    if (!ctx) {
      if (isHeic || file.size > MAX_UPLOAD_BYTES_FALLBACK) {
        throw new Error("Không khởi tạo được canvas để chuyển đổi ảnh.");
      }
      return file;
    }
    ctx.drawImage(bitmap, 0, 0, targetW, targetH);
    const blob = await canvasToJpegBlob(canvas, JPEG_QUALITY);
    return new File([blob], toJpgFileName(file.name, `upload-${channel}`), { type: "image/jpeg" });
  } catch (err) {
    if (file.size > MAX_UPLOAD_BYTES_FALLBACK || isHeic) throw err;
    return file;
  } finally {
    if (bitmap && typeof bitmap.close === "function") {
      try { bitmap.close(); } catch { /* noop */ }
    }
    zeroizeCanvas(canvas, ctx);
  }
}

async function onSelectFile(channel, event) {
  const file = event?.target?.files?.[0] || null;
  if (!file) return;
  if (file.size > MAX_RAW_FILE_BYTES) {
    errorMsg.value = "Ảnh vượt quá giới hạn 25 MB. Hãy chọn ảnh gọn hơn hoặc dùng nút Camera gốc điện thoại.";
    if (event?.target) event.target.value = "";
    return;
  }
  errorMsg.value = "";
  try {
    const normalized = await normalizeImageFileInRam(file, channel);
    if (normalized.size > MAX_UPLOAD_BYTES_FALLBACK) {
      errorMsg.value = "Ảnh sau khi nén vẫn lớn hơn 5 MB. Hãy chụp lại qua Camera gốc điện thoại hoặc dùng sơ đồ trực quan.";
      if (event?.target) event.target.value = "";
      return;
    }
    pendingFiles[channel] = normalized;
    if (channel === "face") tamDinhTouched.value = false;
    const tag = normalized !== file ? "đã thu gọn JPEG" : "xử lý tạm";
    pendingNames[channel] = `${normalized.name} (${Math.max(1, Math.round(normalized.size / 1024))} KB · ${tag})`;
  } catch {
    errorMsg.value = "Trình duyệt chưa giải mã được định dạng ảnh này (ví dụ HEIC lớn). Hãy bấm Camera gốc điện thoại để chụp ảnh JPEG gọn nhẹ.";
    if (event?.target) event.target.value = "";
  }
}

function toOptionalNumber(raw, { min = null, max = null } = {}) {
  if (raw === "" || raw === null || raw === undefined) return null;
  const n = Number(raw);
  if (!Number.isFinite(n)) return null;
  if (min !== null && n < min) return null;
  if (max !== null && n > max) return null;
  return n;
}

watch(
  () => props.initialT0Profile,
  (prof) => {
    if (!prof) return;
    form.enableT0 = true;
    form.t0.source_school = prof.source_school || "bat_tu";
    form.t0.nhat_chu_hanh = prof.nhat_chu_hanh || "";
    form.t0.vuong_nhuoc = prof.vuong_nhuoc || "";
    form.t0.menh_chinh_tinh_text = (prof.menh_chinh_tinh || []).join(", ");
    form.t0.van_hien_tai_ghi_chu = prof.van_hien_tai_ghi_chu || "";
    form.t0.self_party_pct = prof.self_party_pct ?? "";
  },
);

watch(activeChannel, (ch) => {
  if (ch === "face" || ch === "palm" || ch === "fingerprint") {
    cameraTarget.value = ch;
    if (!cameraOpen.value) cameraFacing.value = ch === "face" ? "user" : "environment";
  }
});

function clearFile(channel) {
  pendingFiles[channel] = null;
  pendingNames[channel] = "";
  if (fileInputRefs[channel]) fileInputRefs[channel].value = "";
  if (nativeCaptureRefs[channel]) nativeCaptureRefs[channel].value = "";
}

function clearAllFiles() {
  clearFile("face");
  clearFile("palm");
  clearFile("fingerprint");
}

function clearCountdown() {
  if (countdownTimer !== null) {
    clearInterval(countdownTimer);
    countdownTimer = null;
  }
  countdownSec.value = 0;
}

function releaseActiveTracks() {
  if (activeStream) {
    for (const track of activeStream.getTracks()) track.stop();
    activeStream = null;
  }
}

function stopCamera() {
  clearCountdown();
  cameraSession += 1;
  releaseActiveTracks();
  if (videoEl.value) videoEl.value.srcObject = null;
  cameraOpen.value = false;
}

async function openCamera(facingOverride) {
  cameraError.value = "";
  clearCountdown();
  if (typeof facingOverride === "string" && (facingOverride === "user" || facingOverride === "environment")) {
    cameraFacing.value = facingOverride;
  }
  if (!navigator?.mediaDevices?.getUserMedia) {
    cameraError.value = "Trình duyệt hiện tại không mở được camera trực tiếp (ví dụ trong ứng dụng chat). Hãy bấm nút Camera gốc điện thoại ở thẻ bên dưới để chụp ngay.";
    return;
  }
  const mySession = ++cameraSession;
  releaseActiveTracks();
  try {
    let stream;
    try {
      stream = await navigator.mediaDevices.getUserMedia({
        video: {
          facingMode: { ideal: cameraFacing.value },
          width: { ideal: 1280 },
          height: { ideal: 960 },
        },
        audio: false,
      });
    } catch (firstErr) {
      const errName = firstErr?.name || "";
      if (errName === "OverconstrainedError" || errName === "ConstraintNotSatisfiedError") {
        stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      } else {
        throw firstErr;
      }
    }
    if (mySession !== cameraSession || inputMode.value !== "photo") {
      for (const track of stream.getTracks()) track.stop();
      return;
    }
    activeStream = stream;
    cameraOpen.value = true;
    await nextTick();
    if (mySession !== cameraSession) {
      releaseActiveTracks();
      return;
    }
    if (videoEl.value) {
      videoEl.value.muted = true;
      videoEl.value.playsInline = true;
      videoEl.value.setAttribute("playsinline", "");
      videoEl.value.setAttribute("webkit-playsinline", "true");
      videoEl.value.srcObject = stream;
      if (typeof videoEl.value.play === "function") {
        await videoEl.value.play().catch(() => {});
      }
    }
  } catch {
    if (mySession === cameraSession) {
      if (videoEl.value) videoEl.value.srcObject = null;
      cameraOpen.value = false;
      cameraError.value = "Không mở được camera trực tiếp (quyền bị chặn bởi iOS/Zalo hoặc thiếu thiết bị). Hãy bấm nút Camera gốc điện thoại ở thẻ bên dưới để chụp ngay.";
    }
  }
}

async function flipCamera() {
  const nextFacing = cameraFacing.value === "user" ? "environment" : "user";
  await openCamera(nextFacing);
}

async function captureFromVideo() {
  clearCountdown();
  const video = videoEl.value;
  if (!video || !cameraOpen.value) return;
  const rawW = Number(video.videoWidth) || 0;
  const rawH = Number(video.videoHeight) || 0;
  if (rawW <= 0 || rawH <= 0) {
    cameraError.value = "Camera chưa sẵn sàng khung hình đầu tiên, hãy thử bấm Chụp lại sau 1 giây.";
    return;
  }
  const target = cameraTarget.value;
  const scale = Math.min(1, MAX_IMAGE_SIDE_PX / Math.max(rawW, rawH));
  const targetW = Math.max(1, Math.round(rawW * scale));
  const targetH = Math.max(1, Math.round(rawH * scale));
  const canvas = document.createElement("canvas");
  canvas.width = targetW;
  canvas.height = targetH;
  const ctx = canvas.getContext("2d");
  try {
    if (!ctx) {
      cameraError.value = "Không khởi tạo được bộ đệm chụp hình. Hãy dùng Camera gốc điện thoại.";
      return;
    }
    ctx.drawImage(video, 0, 0, targetW, targetH);
    const blob = await canvasToJpegBlob(canvas, JPEG_QUALITY);
    const file = new File([blob], `camera-${target}.jpg`, { type: "image/jpeg" });
    pendingFiles[target] = file;
    pendingNames[target] = `${file.name} (${Math.max(1, Math.round(file.size / 1024))} KB · vừa chụp)`;
    errorMsg.value = "";
    cameraError.value = "";
  } catch {
    cameraError.value = "Chưa chụp được khung hình trực tiếp. Hãy bấm Camera gốc điện thoại bên dưới.";
  } finally {
    zeroizeCanvas(canvas, ctx);
    stopCamera();
  }
}

function startCountdownCapture() {
  if (!cameraOpen.value) return;
  clearCountdown();
  countdownSec.value = 3;
  countdownTimer = setInterval(() => {
    countdownSec.value -= 1;
    if (countdownSec.value <= 0) {
      clearCountdown();
      void captureFromVideo();
    }
  }, 1000);
}

const voiceMeasuring = ref(false);
const voiceMeterNote = ref("");
const voiceMeterError = ref("");
const voiceMetrics = ref(null);
let voiceAbortController = null;

async function runVoiceMeter5s() {
  if (voiceMeasuring.value) return;
  voiceMeasuring.value = true;
  voiceMeterNote.value = "";
  voiceMeterError.value = "";
  voiceMetrics.value = null;
  voiceAbortController = new AbortController();
  try {
    const res = await measureMicrophone5s({ durationMs: 5000, signal: voiceAbortController.signal });
    if (res?.suggestedCode && res.suggestedCode !== "chua_ro") {
      form.demeanor.thanh_am = res.suggestedCode;
    }
    if (res?.suggestedAmDuAm && res.suggestedAmDuAm !== "chua_ro") {
      form.demeanor.am_du_am = res.suggestedAmDuAm;
    }
    if (res && (res.thanhScore > 0 || res.amScore > 0)) {
      voiceMetrics.value = {
        thanhScore: res.thanhScore,
        amScore: res.amScore,
        classicalNoteVi: res.classicalNoteVi || "",
      };
    }
    voiceMeterNote.value = res?.summaryVi || "Đã đo xong nhịp giọng (không lưu ghi âm).";
  } catch (err) {
    if (err?.name === "AbortError") return;
    voiceMeterError.value = err?.name === "NotAllowedError"
      ? "Chưa cấp quyền micro — bạn có thể tự chọn giọng nói ở danh sách bên cạnh."
      : (err?.message || "Chưa đo được micro trên thiết bị này — hãy tự chọn ở danh sách bên cạnh.");
  } finally {
    voiceAbortController = null;
    voiceMeasuring.value = false;
  }
}

function buildPayload() {
  const fingersSelected = {};
  for (const k of FINGER_KEYS) {
    const val = form.fingerprint.fingers[k];
    if (val && val !== "unknown") fingersSelected[k] = val;
  }
  const d2 = toOptionalNumber(form.palm.digit_2d_length, { min: 0.01, max: 300 });
  const d4 = toOptionalNumber(form.palm.digit_4d_length, { min: 0.01, max: 300 });
  const dist = toOptionalNumber(form.face.camera_distance_cm, { min: 5, max: 500 });

  // Khi gửi ảnh mặt mà người dùng CHƯA kéo thước tay -> gửi null để máy chủ tự định vị vùng da mặt
  const sendManualRatios = !pendingFiles.face || tamDinhTouched.value;

  let t0Profile = null;
  if (form.enableT0) {
    const stars = form.t0.menh_chinh_tinh_text
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean)
      .slice(0, 4);
    t0Profile = {
      source_school: form.t0.source_school,
      nhat_chu_hanh: form.t0.nhat_chu_hanh || null,
      vuong_nhuoc: form.t0.vuong_nhuoc || null,
      menh_chinh_tinh: stars,
      van_hien_tai_ghi_chu: form.t0.van_hien_tai_ghi_chu || null,
      self_party_pct: toOptionalNumber(form.t0.self_party_pct, { min: 0, max: 100 }),
    };
  }

  return {
    face: {
      mode: pendingFiles.face ? "image_ram" : inputMode.value === "photo" ? "client_geometry" : "svg",
      camera_distance_cm: dist,
      thuong_dinh_ratio: sendManualRatios ? toOptionalNumber(form.face.thuong_dinh_ratio, { min: 0.1, max: 0.7 }) : null,
      trung_dinh_ratio: sendManualRatios ? toOptionalNumber(form.face.trung_dinh_ratio, { min: 0.1, max: 0.7 }) : null,
      ha_dinh_ratio: sendManualRatios ? toOptionalNumber(form.face.ha_dinh_ratio, { min: 0.1, max: 0.7 }) : null,
      facs_aus: [...form.face.facs_aus],
      anh_sang_kem: form.face.anh_sang_kem,
      thieu_ngu: form.face.thieu_ngu,
      tu_the_vung: form.face.tu_the_vung,
    },
    palm: {
      mode: pendingFiles.palm ? "image_ram" : "svg",
      hand_side: form.palm.hand_side,
      hand_type: form.palm.hand_type,
      digit_2d_length: d2,
      digit_4d_length: d4,
      self_measured_2d4d: form.palm.self_measured_2d4d,
      tam_dao: form.palm.tam_dao,
      tri_dao: form.palm.tri_dao,
      sinh_dao: form.palm.sinh_dao,
      lo_au_chi_tay: form.palm.lo_au_chi_tay,
    },
    fingerprint: {
      mode: pendingFiles.fingerprint ? "image_ram" : "svg",
      fingers: fingersSelected,
      doi_suy_dien_van_menh: form.fingerprint.doi_suy_dien_van_menh,
    },
    demeanor: {
      ...form.demeanor,
      gio_ngu_dem_qua: toOptionalNumber(form.demeanor.gio_ngu_dem_qua, { min: 0, max: 24 }),
      muc_cang_thang_1_5: toOptionalNumber(form.demeanor.muc_cang_thang_1_5, { min: 1, max: 5 }),
    },
    t0_profile: t0Profile,
  };
}

const FORBIDDEN_BIOMETRIC_KEYS = new Set([
  "image", "image_base64", "image_data", "data_uri", "raw_image", "photo",
  "landmarks", "face_landmarks", "hand_landmarks", "mesh", "points_478", "points_21",
  "embedding", "face_embedding", "descriptor", "faceprint", "voiceprint", "biometric_vector",
]);

function auditEphemeralBiometricPayload(value, depth = 0) {
  if (depth > 8) throw new Error("Cấu trúc dữ liệu vượt độ sâu an toàn.");
  if (Array.isArray(value)) {
    if (value.length > 40) throw new Error("Chặn mảng tọa độ lớn.");
    for (const item of value) auditEphemeralBiometricPayload(item, depth + 1);
    return;
  }
  if (value && typeof value === "object") {
    for (const [k, v] of Object.entries(value)) {
      if (FORBIDDEN_BIOMETRIC_KEYS.has(k.toLowerCase())) {
        throw new Error(`Chặn trường sinh trắc/ảnh thô: ${k}`);
      }
      auditEphemeralBiometricPayload(v, depth + 1);
    }
    return;
  }
  if (typeof value === "string") {
    const low = value.trimStart().toLowerCase();
    if (low.startsWith("data:image/") || low.startsWith("data:audio/") || value.length > 2000) {
      throw new Error("Chặn ảnh/âm thanh base64 trong payload JSON.");
    }
  }
}

async function submitAnalysis() {
  loading.value = true;
  errorMsg.value = "";
  try {
    const payload = buildPayload();
    auditEphemeralBiometricPayload(payload);
    let res;
    if (inputMode.value === "photo" && hasAnyPendingFile.value) {
      const fd = new FormData();
      fd.append("payload_json", JSON.stringify(payload));
      if (pendingFiles.face) fd.append("face_image", pendingFiles.face);
      if (pendingFiles.palm) fd.append("palm_image", pendingFiles.palm);
      if (pendingFiles.fingerprint) fd.append("fingerprint_image", pendingFiles.fingerprint);
      res = await fetch(`${props.apiBase}/phan-tich-anh`, { method: "POST", body: fd });
    } else {
      res = await fetch(`${props.apiBase}/phan-tich`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    }
    const data = await res.json();
    if (!res.ok) {
      errorMsg.value = data?.detail || "Không thể hoàn tất luận giải lúc này.";
      return;
    }
    report.value = data;
    clearAllFiles();
  } catch {
    errorMsg.value = "Lỗi kết nối máy chủ. Chưa có dữ liệu hay ảnh nào được lưu lại.";
  } finally {
    loading.value = false;
  }
}

const unenteredChannelsNote = computed(() => {
  if (!report.value) return "";
  const missing = [];
  if (report.value.channels?.palm?.hand_type?.code === "chua_ro" && !report.value.channels?.palm?.image_metrics) {
    missing.push("Bàn tay");
  }
  if ((report.value.channels?.fingerprint?.total_classified || 0) === 0) {
    missing.push("Vân tay");
  }
  if (report.value.channels?.demeanor?.thanh_am?.code === "chua_ro") {
    missing.push("Thanh âm");
  }
  return missing.length
    ? `Chưa nhập thêm: ${missing.join(", ")} — bạn có thể bổ sung bất cứ lúc nào để bản đọc dày hơn.`
    : "";
});

onBeforeUnmount(() => {
  if (copyResetTimer) clearTimeout(copyResetTimer);
  voiceAbortController?.abort();
  stopCamera();
});
</script>

<template>
  <section class="nt-shell" aria-label="Viện Nhân Tướng Thực Chứng">
    <header class="nt-header">
      <div>
        <h2 class="nt-title">Viện Nhân Tướng Thực Chứng</h2>
        <p class="nt-subtitle">
          Soi từ gốc tới ngọn: <strong>Hình &lt; Khí &lt; Thần &lt; Tâm</strong> · Đọc để hiểu mình và điều chỉnh nếp sống, không phán số mệnh.
          <span v-if="currentProfileName" class="nt-profile-pill">Hồ sơ đang mở: {{ currentProfileName }}</span>
        </p>
      </div>
      <div class="nt-lock-badge" role="note" aria-label="Cam kết bảo mật không lưu ảnh">
        Không lưu ảnh cá nhân
      </div>
    </header>

    <div class="nt-demo-bar" role="region" aria-label="Hồ sơ mẫu 1 chạm đón Tết">
      <div class="nt-demo-head">
        <strong>Thử ngay 1 chạm</strong>
        <span>Không cần tải ảnh thật — chọn 1 tình huống mẫu để xem ngay bản đọc 4 tầng.</span>
      </div>
      <div class="nt-demo-grid">
        <button
          v-for="p in DEMO_PERSONAS"
          :key="p.id"
          type="button"
          :class="['nt-demo-chip', { 'is-active': activeDemoId === p.id }]"
          :disabled="loading"
          @click="applyDemoPersona(p)"
        >
          <span class="nt-demo-label">{{ p.label }}</span>
          <span class="nt-demo-desc">{{ p.desc }}</span>
        </button>
      </div>
    </div>

    <div class="nt-mode-bar" role="tablist" aria-label="Chọn cách bắt đầu">
      <button
        type="button"
        role="tab"
        :aria-selected="inputMode === 'svg'"
        :class="['nt-tab', { 'is-active': inputMode === 'svg' }]"
        @click="inputMode = 'svg'; stopCamera(); clearAllFiles()"
      >
        Chọn trực quan trên sơ đồ minh họa
      </button>
      <button
        type="button"
        role="tab"
        :aria-selected="inputMode === 'photo'"
        :class="['nt-tab', { 'is-active': inputMode === 'photo' }]"
        @click="inputMode = 'photo'"
      >
        Tải ảnh / Camera (xóa ngay sau khi đọc)
      </button>
    </div>

    <!-- Khung Camera kép iOS/Zalo & Tải ảnh -->
    <div v-if="inputMode === 'photo'" class="nt-photo-guide">
      <div class="nt-frame-box" aria-label="Khung căn cự ly chuẩn 1,5 mét">
        <div class="nt-frame-oval">
          <span v-if="!cameraOpen">Đặt máy ngang tầm mắt, cách ~1,5 m<br />Ánh sáng đều hai bên mặt</span>
          <video v-show="cameraOpen" ref="videoEl" autoplay playsinline webkit-playsinline="true" muted class="nt-video" />
          <span v-if="countdownSec > 0" class="nt-countdown" aria-live="assertive">{{ countdownSec }}</span>
        </div>
        <div class="nt-frame-controls">
          <button v-if="!cameraOpen" type="button" class="nt-btn-secondary" @click="openCamera()">Mở camera căn khung</button>
          <template v-else>
            <button type="button" class="nt-btn-primary nt-btn-sm" @click="captureFromVideo">Chụp khung hình</button>
            <button type="button" class="nt-btn-secondary" @click="startCountdownCapture">Hẹn 3s chụp</button>
            <button type="button" class="nt-btn-secondary" @click="flipCamera">Đảo camera</button>
            <button type="button" class="nt-btn-secondary" @click="stopCamera">Tắt camera</button>
          </template>
          <label class="nt-dist-label">
            Chụp cho
            <select v-model="cameraTarget" aria-label="Chọn kênh đích chụp ảnh">
              <option value="face">Khuôn mặt</option>
              <option value="palm">Bàn tay</option>
              <option value="fingerprint">Vân tay</option>
            </select>
          </label>
        </div>
        <div class="nt-preset-row">
          <button type="button" :class="['nt-chip', { 'is-selected': form.face.camera_distance_cm >= 100 }]" @click="form.face.camera_distance_cm = 150">Nhờ người chụp / ~1,5 m (chuẩn)</button>
          <button type="button" :class="['nt-chip', { 'is-selected': form.face.camera_distance_cm <= 50 }]" @click="form.face.camera_distance_cm = 30">Tự cầm máy gần (~30 cm)</button>
        </div>
        <details class="nt-mini-details">
          <summary>Tùy chỉnh khoảng cách chính xác (cm)</summary>
          <label class="nt-dist-label">
            Cự ly máy (cm)
            <input v-model.number="form.face.camera_distance_cm" type="number" min="5" max="500" aria-label="Cự ly máy ảnh tính bằng cm" />
          </label>
        </details>
        <p v-if="cameraError" class="nt-warn-text" role="status">{{ cameraError }}</p>
        <p v-if="selfiePreviewWarning" class="nt-alert-vermilion" role="alert">
          Cảnh báo méo góc selfie (Ward et al., 2018): chụp ở ~30 cm làm mũi cảm nhận rộng hơn ~29–30%. Hệ thống sẽ không dùng tỷ lệ mũi tĩnh.
        </p>
      </div>

      <div class="nt-upload-grid">
        <div class="nt-upload-card">
          <span class="nt-upload-title">(a) Ảnh khuôn mặt (tùy chọn)</span>
          <div class="nt-upload-actions">
            <label class="nt-btn-native">
              Camera gốc điện thoại
              <input :ref="(el) => (nativeCaptureRefs.face = el)" type="file" accept="image/*" capture="user" aria-label="Chụp khuôn mặt bằng Camera gốc" @change="onSelectFile('face', $event)" />
            </label>
            <label class="nt-file-pick">
              Chọn từ thư viện
              <input :ref="(el) => (fileInputRefs.face = el)" type="file" accept="image/jpeg,image/png,image/webp,image/heic,image/heif,image/*" aria-label="Tải ảnh khuôn mặt" @change="onSelectFile('face', $event)" />
            </label>
          </div>
          <div v-if="pendingNames.face" class="nt-file-row">
            <small>{{ pendingNames.face }}</small>
            <button type="button" class="nt-btn-link" @click="clearFile('face')">Bỏ chọn</button>
          </div>
          <small v-else class="nt-muted">Tự thu gọn ảnh iPhone (HEIC ≤ 25 MB), đọc xong xóa ngay.</small>
        </div>

        <div class="nt-upload-card">
          <span class="nt-upload-title">(b) Ảnh lòng bàn tay (tùy chọn)</span>
          <div class="nt-upload-actions">
            <label class="nt-btn-native">
              Camera gốc điện thoại
              <input :ref="(el) => (nativeCaptureRefs.palm = el)" type="file" accept="image/*" capture="environment" aria-label="Chụp bàn tay bằng Camera gốc" @change="onSelectFile('palm', $event)" />
            </label>
            <label class="nt-file-pick">
              Chọn từ thư viện
              <input :ref="(el) => (fileInputRefs.palm = el)" type="file" accept="image/jpeg,image/png,image/webp,image/heic,image/heif,image/*" aria-label="Tải ảnh bàn tay" @change="onSelectFile('palm', $event)" />
            </label>
          </div>
          <div v-if="pendingNames.palm" class="nt-file-row">
            <small>{{ pendingNames.palm }}</small>
            <button type="button" class="nt-btn-link" @click="clearFile('palm')">Bỏ chọn</button>
          </div>
          <small v-else class="nt-muted">Mở phẳng bàn tay nơi đủ sáng; ưu tiên camera sau.</small>
        </div>

        <div class="nt-upload-card">
          <span class="nt-upload-title">(c) Ảnh cận cảnh 1 đầu vân tay (tùy chọn)</span>
          <div class="nt-upload-actions">
            <label class="nt-btn-native">
              Camera gốc điện thoại
              <input :ref="(el) => (nativeCaptureRefs.fingerprint = el)" type="file" accept="image/*" capture="environment" aria-label="Chụp vân tay bằng Camera gốc" @change="onSelectFile('fingerprint', $event)" />
            </label>
            <label class="nt-file-pick">
              Chọn từ thư viện
              <input :ref="(el) => (fileInputRefs.fingerprint = el)" type="file" accept="image/jpeg,image/png,image/webp,image/heic,image/heif,image/*" aria-label="Tải ảnh vân tay" @change="onSelectFile('fingerprint', $event)" />
            </label>
          </div>
          <div v-if="pendingNames.fingerprint" class="nt-file-row">
            <small>{{ pendingNames.fingerprint }}</small>
            <button type="button" class="nt-btn-link" @click="clearFile('fingerprint')">Bỏ chọn</button>
          </div>
          <small v-else class="nt-muted">Phân loại Núi / Móc / Xoáy ngay trong bộ nhớ tạm.</small>
        </div>
      </div>
    </div>

    <form class="nt-form" @submit.prevent="submitAnalysis">
      <template v-if="inputMode === 'svg'">
      <nav class="nt-channel-tabs" aria-label="4 phần quan sát">
        <button type="button" :class="{ 'is-active': activeChannel === 'face' }" @click="activeChannel = 'face'">(a) Khuôn mặt &amp; Khí sắc</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'palm' }" @click="activeChannel = 'palm'">(b) Bàn tay &amp; Chỉ tay</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'fingerprint' }" @click="activeChannel = 'fingerprint'">(c) Dấu vân tay</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'demeanor' }" @click="activeChannel = 'demeanor'">(d) Thanh âm &amp; Thần khí</button>
      </nav>

      <!-- Kênh (a): Sơ đồ SVG Tam Đình tương tác sống -->
      <div v-show="activeChannel === 'face'" class="nt-panel">
        <div class="nt-split-guide">
          <figure class="nt-svg-card">
            <svg class="nt-guide-svg" viewBox="-8 0 252 280" role="img" aria-label="Sơ đồ khuôn mặt chia 3 phần Tam Đình và 5 điểm Ngũ Nhạc">
              <rect x="-4" y="4" width="244" height="272" rx="14" class="svg-paper" />
              <!-- Dáng mặt & Ngũ quan -->
              <ellipse cx="120" cy="140" rx="68" ry="96" class="svg-face" />
              <ellipse cx="48" cy="138" rx="8" ry="22" class="svg-face" />
              <ellipse cx="192" cy="138" rx="8" ry="22" class="svg-face" />
              <path d="M 80 112 Q 96 102 110 110" class="svg-ink" />
              <path d="M 130 110 Q 144 102 160 112" class="svg-ink" />
              <ellipse cx="95" cy="126" rx="10" ry="5" class="svg-eye" />
              <circle cx="95" cy="126" r="3" class="svg-pupil" />
              <ellipse cx="145" cy="126" rx="10" ry="5" class="svg-eye" />
              <circle cx="145" cy="126" r="3" class="svg-pupil" />
              <path d="M 120 124 L 116 168 Q 120 176 124 168 L 120 124" class="svg-ink-thin" />
              <path d="M 98 200 Q 120 192 142 200 Q 120 212 98 200 Z" class="svg-mouth" />
              <!-- 4 đường vạch Tam Đình di chuyển theo thanh kéo -->
              <line x1="20" :y1="svgLineY.hairline" x2="220" :y2="svgLineY.hairline" class="svg-measure" />
              <line x1="20" :y1="svgLineY.brow" x2="220" :y2="svgLineY.brow" class="svg-measure" />
              <line x1="20" :y1="svgLineY.nose" x2="220" :y2="svgLineY.nose" class="svg-measure" />
              <line x1="20" :y1="svgLineY.chin" x2="220" :y2="svgLineY.chin" class="svg-measure" />
              <text x="2" :y="(svgLineY.hairline + svgLineY.brow) / 2 + 4" paint-order="stroke" stroke="var(--read-bg-soft, #16110d)" stroke-width="3" stroke-linejoin="round" class="svg-lbl">Thượng {{ tamDinhPct.thuong }}%</text>
              <text x="2" :y="(svgLineY.brow + svgLineY.nose) / 2 + 4" paint-order="stroke" stroke="var(--read-bg-soft, #16110d)" stroke-width="3" stroke-linejoin="round" class="svg-lbl">Trung {{ tamDinhPct.trung }}%</text>
              <text x="2" :y="(svgLineY.nose + svgLineY.chin) / 2 + 4" paint-order="stroke" stroke="var(--read-bg-soft, #16110d)" stroke-width="3" stroke-linejoin="round" class="svg-lbl">Hạ {{ tamDinhPct.ha }}%</text>
              <!-- 5 điểm Ngũ Nhạc (cân đối 5 hướng khuôn mặt) -->
              <g v-if="showNguNhac" class="svg-ngu-nhac" aria-label="5 đỉnh Ngũ Nhạc">
                <circle cx="120" cy="76" r="4" class="svg-nhac-dot" />
                <text x="120" y="66" text-anchor="middle" class="svg-nhac-lbl">Nam Nhạc</text>
                <circle cx="120" cy="158" r="4.5" class="svg-nhac-dot" />
                <text x="120" y="146" text-anchor="middle" paint-order="stroke" stroke="var(--read-surface, #fbf6ec)" stroke-width="3" class="svg-nhac-lbl">Trung</text>
                <circle cx="76" cy="154" r="3.5" class="svg-nhac-dot" />
                <text x="76" y="172" text-anchor="middle" class="svg-nhac-lbl">Đông</text>
                <circle cx="164" cy="154" r="3.5" class="svg-nhac-dot" />
                <text x="164" y="172" text-anchor="middle" class="svg-nhac-lbl">Tây</text>
                <circle cx="120" cy="224" r="4" class="svg-nhac-dot" />
                <text x="120" y="261" text-anchor="middle" class="svg-nhac-lbl">Bắc Nhạc</text>
              </g>
            </svg>
            <figcaption class="nt-hint">
              Kéo 4 thanh bên cạnh để xem ba phần khuôn mặt cân bằng ra sao.
              <label class="nt-inline-toggle">
                <input v-model="showNguNhac" type="checkbox" aria-label="Hiện 5 điểm Ngũ Nhạc" />
                Hiện 5 điểm Ngũ Nhạc
              </label>
            </figcaption>
          </figure>

          <div class="nt-guide-controls">
            <div class="nt-ruler-box" aria-label="Thước căn 4 vạch Tam Đình cảm ứng">
              <span class="nt-field-title">Căn nhanh 4 mốc khuôn mặt</span>
              <label>Chân tóc ({{ tamDinhMarks.hairline }}%) <input v-model.number="tamDinhMarks.hairline" type="range" min="0" max="100" step="1" aria-label="Vạch chân tóc" @input="updateTamDinhFromMarks" /></label>
              <label>Ấn đường / giữa hai mày ({{ tamDinhMarks.brow }}%) <input v-model.number="tamDinhMarks.brow" type="range" min="0" max="100" step="1" aria-label="Vạch ấn đường" @input="updateTamDinhFromMarks" /></label>
              <label>Chân mũi ({{ tamDinhMarks.nose }}%) <input v-model.number="tamDinhMarks.nose" type="range" min="0" max="100" step="1" aria-label="Vạch chân mũi" @input="updateTamDinhFromMarks" /></label>
              <label>Đỉnh cằm ({{ tamDinhMarks.chin }}%) <input v-model.number="tamDinhMarks.chin" type="range" min="0" max="100" step="1" aria-label="Vạch đỉnh cằm" @input="updateTamDinhFromMarks" /></label>
            </div>

            <details class="nt-mini-details">
              <summary>Nhập thông số tỷ lệ chi tiết</summary>
              <div class="nt-grid-3">
                <label>Thượng Đình <input v-model.number="form.face.thuong_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Thượng Đình" @input="markTamDinhManual" /></label>
                <label>Trung Đình <input v-model.number="form.face.trung_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Trung Đình" @input="markTamDinhManual" /></label>
                <label>Hạ Đình <input v-model.number="form.face.ha_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Hạ Đình" @input="markTamDinhManual" /></label>
              </div>
            </details>

            <div class="nt-chip-group">
              <span class="nt-field-label">Nét biểu cảm trên mặt lúc này:</span>
              <button
                v-for="opt in FACS_OPTIONS"
                :key="opt.code"
                type="button"
                :class="['nt-chip', { 'is-selected': form.face.facs_aus.includes(opt.code) }]"
                @click="toggleFacs(opt.code)"
              >{{ opt.label }}</button>
            </div>
            <div class="nt-check-row">
              <label><input v-model="form.face.anh_sang_kem" type="checkbox" /> Ánh sáng yếu / ngược sáng</label>
              <label><input v-model="form.face.thieu_ngu" type="checkbox" /> Đang thiếu ngủ / mệt</label>
              <label><input v-model="form.face.tu_the_vung" type="checkbox" /> Tư thế ngay ngắn</label>
            </div>

            <details class="nt-mini-details nt-science-proof">
              <summary>Vì sao máy khóa góc chụp gần (~30 cm)?</summary>
              <ul class="nt-card-list nt-muted" style="margin-top: 6px;">
                <li><strong>Biến dạng phối cảnh:</strong> Theo nghiên cứu Ward và cộng sự (2018), chụp cận ở khoảng cách 30 cm khiến sống mũi trông rộng hơn khoảng <strong>+29,7%</strong> so với chuẩn chân dung 1,5 m.</li>
                <li><strong>Phạm vi cổng lọc tự động:</strong> Trên 20 tình huống mô phỏng ánh sáng và cự ly, <strong>khi có thông tin cự ly hoặc góc máy đi kèm</strong> cổng khóa góc gần bắt trúng <strong>10/10</strong> trường hợp ≤ 50 cm (0/10 báo nhầm ở ≥ 100 cm); cổng ánh sáng kém bắt trúng <strong>16/16</strong> (0/4 báo nhầm dưới sáng tự nhiên đều). Với ảnh thuần không kèm thông tin máy, hệ thống vẫn ưu tiên nhắc người dùng tự kiểm khoảng cách.</li>
                <li><strong>Cách chụp chuẩn:</strong> Đặt máy cách mặt khoảng <strong>1,5 m</strong> ngang tầm mắt, ánh sáng ban ngày đều hai bên.</li>
              </ul>
            </details>
            <details class="nt-mini-details nt-selfie-drawer">
              <summary>Thử thanh trượt: Vì sao ảnh chụp gần làm lệch tỷ lệ mũi?</summary>
              <SelfieDistanceLens />
            </details>
            <details class="nt-mini-details nt-ngunhac-drawer">
              <summary>Bản đồ tương tác: Ngũ Nhạc · Tứ Độc · Ngũ Thanh (Nhân Luân)</summary>
              <NguNhacTuDocGuide />
            </details>
            <details class="nt-mini-details nt-ngunhac-drawer">
              <summary>Đối chiếu Đông – Tây: Cổ thư gặp Khoa học biểu cảm (Darwin · Galton)</summary>
              <EastWestBridgeCard />
            </details>
          </div>
        </div>
      </div>

      <!-- Kênh (b): Sơ đồ SVG Lòng bàn tay tương tác -->
      <div v-show="activeChannel === 'palm'" class="nt-panel">
        <div class="nt-split-guide">
          <figure class="nt-svg-card">
            <svg class="nt-guide-svg" viewBox="0 0 240 280" role="img" aria-label="Sơ đồ lòng bàn tay với 3 đường chỉ chính">
              <rect x="4" y="4" width="232" height="272" rx="14" class="svg-paper" />
              <path d="M 74 252 L 66 164 C 52 158 34 140 30 118 C 28 104 42 98 50 110 L 66 138 L 72 56 C 72 44 88 44 88 56 L 92 114 L 102 36 C 102 22 120 22 120 36 L 122 110 L 136 44 C 136 30 154 30 154 44 L 152 116 L 166 76 C 170 64 186 68 182 82 L 170 162 L 162 252 Z" class="svg-face" />
              <!-- Tâm đạo -->
              <path d="M 168 150 Q 130 142 92 130" class="svg-line-heart" :stroke-width="lineStrokeStyle(form.palm.tam_dao).width" :stroke-dasharray="lineStrokeStyle(form.palm.tam_dao).dash" :opacity="lineStrokeStyle(form.palm.tam_dao).opacity" />
              <text x="174" y="152" class="svg-lbl-heart">Tâm</text>
              <!-- Trí đạo -->
              <path d="M 72 152 Q 118 160 158 182" class="svg-line-head" :stroke-width="lineStrokeStyle(form.palm.tri_dao).width" :stroke-dasharray="lineStrokeStyle(form.palm.tri_dao).dash" :opacity="lineStrokeStyle(form.palm.tri_dao).opacity" />
              <text x="164" y="186" class="svg-lbl-head">Trí</text>
              <!-- Sinh đạo -->
              <path d="M 72 154 Q 112 184 106 244" class="svg-line-life" :stroke-width="lineStrokeStyle(form.palm.sinh_dao).width" :stroke-dasharray="lineStrokeStyle(form.palm.sinh_dao).dash" :opacity="lineStrokeStyle(form.palm.sinh_dao).opacity" />
              <text x="114" y="242" class="svg-lbl-life">Sinh</text>
            </svg>
            <figcaption class="nt-hint">Ba đường chỉ đổi nét ngay khi bạn chọn. Galton (1892): không đo tuổi thọ.</figcaption>
          </figure>

          <div class="nt-guide-controls">
            <div class="nt-grid-3">
              <label>
                Bên tay
                <select v-model="form.palm.hand_side" aria-label="Chọn bên tay">
                  <option value="right">Tay phải (chuẩn)</option>
                  <option value="left">Tay trái</option>
                  <option value="both">Cả hai tay</option>
                </select>
              </label>
              <label>
                Dáng bàn tay
                <select v-model="form.palm.hand_type" aria-label="Dáng bàn tay Cheiro">
                  <option v-for="ht in HAND_TYPE_OPTIONS" :key="ht.value" :value="ht.value">{{ ht.label }}</option>
                </select>
              </label>
              <label>Tâm đạo (Tình cảm) <select v-model="form.palm.tam_dao" aria-label="Tâm đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
              <label>Trí đạo (Suy nghĩ) <select v-model="form.palm.tri_dao" aria-label="Trí đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
              <label>Sinh đạo (Sinh lực) <select v-model="form.palm.sinh_dao" aria-label="Sinh đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
            </div>
            <details class="nt-mini-details">
              <summary>Đã đo chiều dài ngón tay bằng thước (mm)</summary>
              <div class="nt-grid-3">
                <label>Ngón trỏ 2D (mm) <input v-model="form.palm.digit_2d_length" type="number" step="0.1" placeholder="tuỳ chọn" aria-label="Chiều dài ngón trỏ 2D" /></label>
                <label>Ngón áp út 4D (mm) <input v-model="form.palm.digit_4d_length" type="number" step="0.1" placeholder="tuỳ chọn" aria-label="Chiều dài ngón áp út 4D" /></label>
              </div>
              <label class="nt-inline-check"><input v-model="form.palm.self_measured_2d4d" type="checkbox" /> Tự đo tại nhà (lưu ý sai số ~46%)</label>
            </details>
            <label class="nt-inline-check">
              <input v-model="form.palm.lo_au_chi_tay" type="checkbox" /> Tôi đang lo về đường chỉ tay ngắn hoặc đứt quãng
            </label>
            <details class="nt-mini-details nt-cheiro-drawer">
              <summary>Đối chiếu 7 dáng bàn tay Cheiro &amp; phản biện Galton (1892)</summary>
              <CheiroPalmGuide
                v-model="form.palm.hand_type"
                :tam-dao="form.palm.tam_dao"
                :tri-dao="form.palm.tri_dao"
                :sinh-dao="form.palm.sinh_dao"
              />
            </details>
            <details class="nt-mini-details nt-finger-ratio-drawer">
              <summary>Minh họa khoa học: Vì sao tỷ lệ ngón trỏ – áp út không đoán được tính cách?</summary>
              <FingerRatioExplorer />
            </details>
          </div>
        </div>
      </div>

      <!-- Kênh (c): 3 sơ đồ SVG mẫu vân tay + chọn nhanh 1 chạm -->
      <div v-show="activeChannel === 'fingerprint'" class="nt-panel">
        <div class="nt-fp-samples">
          <div class="nt-fp-sample-card">
            <svg class="nt-guide-svg nt-fp-svg" viewBox="0 0 120 120" role="img" aria-label="Mẫu vân tay Vân Núi (Arch)">
              <rect x="2" y="2" width="116" height="116" rx="12" class="svg-paper" />
              <path d="M 18 86 Q 60 72 102 86" class="svg-ink" />
              <path d="M 18 72 Q 60 44 102 72" class="svg-ink" />
              <path d="M 22 58 Q 60 22 98 58" class="svg-ink" />
              <path d="M 32 44 Q 60 18 88 44" class="svg-ink-thin" />
            </svg>
            <strong>Vân Núi / Cung (6,5%)</strong>
            <small>Đường cong vòm, không tâm xoáy.</small>
            <button type="button" class="nt-chip" @click="applyPatternToUnset('arch')">Áp Vân Núi</button>
          </div>
          <div class="nt-fp-sample-card">
            <svg class="nt-guide-svg nt-fp-svg" viewBox="0 0 120 120" role="img" aria-label="Mẫu vân tay Vân Móc (Loop)">
              <rect x="2" y="2" width="116" height="116" rx="12" class="svg-paper" />
              <path d="M 20 84 Q 58 24 88 58 Q 96 72 78 82 Q 58 88 30 90" class="svg-ink" />
              <path d="M 32 76 Q 58 38 76 62 Q 80 70 68 76 Q 56 80 40 82" class="svg-ink" />
              <path d="M 44 68 Q 58 50 66 64 Q 66 70 56 72" class="svg-ink-thin" />
              <path d="M 18 96 Q 60 88 102 96" class="svg-ink-thin" />
            </svg>
            <strong>Vân Móc / Đẩu (67,5%)</strong>
            <small>Uốn quay lại một bên (phổ biến nhất).</small>
            <button type="button" class="nt-chip" @click="applyPatternToUnset('loop')">Áp Vân Móc</button>
          </div>
          <div class="nt-fp-sample-card">
            <svg class="nt-guide-svg nt-fp-svg" viewBox="0 0 120 120" role="img" aria-label="Mẫu vân tay Vân Xoáy (Whorl)">
              <rect x="2" y="2" width="116" height="116" rx="12" class="svg-paper" />
              <ellipse cx="60" cy="60" rx="40" ry="32" class="svg-ink" />
              <ellipse cx="60" cy="60" rx="28" ry="22" class="svg-ink" />
              <ellipse cx="60" cy="60" rx="17" ry="13" class="svg-ink" />
              <ellipse cx="60" cy="60" rx="7" ry="5" class="svg-ink-thin" />
            </svg>
            <strong>Vân Xoáy / Hoa tay (26,0%)</strong>
            <small>Vòng tròn đồng tâm khép kín.</small>
            <button type="button" class="nt-chip" @click="applyPatternToUnset('whorl')">Áp Vân Xoáy</button>
          </div>
        </div>

        <div class="nt-fp-hands">
          <div class="nt-hand-col">
            <span class="nt-field-title">Bàn tay Trái</span>
            <div class="nt-finger-grid">
              <label v-for="k in LEFT_FINGERS" :key="k" class="nt-finger-cell">
                <span>{{ SHORT_FINGER_LABELS[k] }}</span>
                <select v-model="form.fingerprint.fingers[k]" :aria-label="`Vân tay ${FINGER_LABELS[k]}`">
                  <option value="unknown">—</option>
                  <option value="arch">Núi (Cung)</option>
                  <option value="loop">Móc (Đẩu)</option>
                  <option value="whorl">Xoáy (Hoa tay)</option>
                </select>
              </label>
            </div>
          </div>
          <div class="nt-hand-col">
            <span class="nt-field-title">Bàn tay Phải</span>
            <div class="nt-finger-grid">
              <label v-for="k in RIGHT_FINGERS" :key="k" class="nt-finger-cell">
                <span>{{ SHORT_FINGER_LABELS[k] }}</span>
                <select v-model="form.fingerprint.fingers[k]" :aria-label="`Vân tay ${FINGER_LABELS[k]}`">
                  <option value="unknown">—</option>
                  <option value="arch">Núi (Cung)</option>
                  <option value="loop">Móc (Đẩu)</option>
                  <option value="whorl">Xoáy (Hoa tay)</option>
                </select>
              </label>
            </div>
          </div>
        </div>

        <div class="nt-fp-footer">
          <small class="nt-muted">
            Đã chọn {{ fingerprintSummary.total }}/10 ngón (Núi: {{ fingerprintSummary.arch }} · Móc: {{ fingerprintSummary.loop }} · Xoáy: {{ fingerprintSummary.whorl }}).
          </small>
          <button v-if="fingerprintSummary.total > 0" type="button" class="nt-btn-link" @click="resetFingerprints">Đặt lại 10 ngón</button>
        </div>
        <label class="nt-inline-check">
          <input v-model="form.fingerprint.doi_suy_dien_van_menh" type="checkbox" />
          Kiểm chứng lời đồn "hoa tay đoán tính cách / giàu nghèo"
        </label>
        <details class="nt-mini-details nt-galton-drawer">
          <summary>So sánh theo phân bố chuẩn Galton 1892 (5.000 ngón tay)</summary>
          <GaltonFingerChart :fingers="form.fingerprint.fingers" />
        </details>
        <details class="nt-mini-details nt-whorl-odds-drawer">
          <summary>Có mấy hoa tay là hiếm? Giải mã lời đồn bằng Galton (1892)</summary>
          <WhorlOddsExplorer />
        </details>
      </div>

      <!-- Kênh (d): Thanh âm, Thần thái & Nếp sống -->
      <div v-show="activeChannel === 'demeanor'" class="nt-panel">
        <VoiceReadingPrompts />
        <div class="nt-voice-bar">
          <button type="button" class="nt-btn-secondary" :disabled="voiceMeasuring" @click="runVoiceMeter5s">
            {{ voiceMeasuring ? "Đang đo nhịp giọng (5 giây)…" : "Đo nhịp giọng 5 giây (không lưu ghi âm)" }}
          </button>
          <span v-if="voiceMeterNote" class="nt-muted">{{ voiceMeterNote }}</span>
          <span v-if="voiceMeterError" class="nt-alert-vermilion">{{ voiceMeterError }}</span>
        </div>
        <div v-if="voiceMetrics" class="nt-voice-metrics" aria-label="Chỉ số Thanh và Âm theo Băng Giám chương 6">
          <div class="nt-vm-row">
            <span class="nt-vm-label">Thanh (lực phát)</span>
            <div class="nt-vm-track"><div class="nt-vm-fill nt-vm-thanh" :style="{ width: `${voiceMetrics.thanhScore}%` }" /></div>
            <span class="nt-vm-val">{{ voiceMetrics.thanhScore }}</span>
          </div>
          <div class="nt-vm-row">
            <span class="nt-vm-label">Âm (độ lắng)</span>
            <div class="nt-vm-track"><div class="nt-vm-fill nt-vm-am" :style="{ width: `${voiceMetrics.amScore}%` }" /></div>
            <span class="nt-vm-val">{{ voiceMetrics.amScore }}</span>
          </div>
          <p v-if="voiceMetrics.classicalNoteVi" class="nt-vm-note">{{ voiceMetrics.classicalNoteVi }}</p>
          <VoiceBreathGuide :suggested="form.demeanor.am_du_am === 'hut_hoi'" />
        </div>
        <details class="nt-mini-details nt-thanh-am-drawer">
          <summary>Bản đồ Thanh × Âm: luyện lực phát &amp; độ lắng cuối câu (Băng Giám, ch. 6)</summary>
          <ThanhAmQuadrant
            :thanh-score="voiceMetrics?.thanhScore ?? null"
            :am-score="voiceMetrics?.amScore ?? null"
            :has-live-measure="Boolean(voiceMetrics)"
          />
        </details>
        <div class="nt-grid-3">
          <label>
            Giọng nói hiện tại
            <select v-model="form.demeanor.thanh_am" aria-label="Thanh âm">
              <option value="chua_ro">Chưa chọn</option>
              <option value="trong_vang">Trong vang, rõ chữ</option>
              <option value="tram_am">Trầm ấm, chậm rãi</option>
              <option value="nhanh_gap">Nhanh, gấp</option>
              <option value="nho_nhe">Nhỏ, nhẹ</option>
              <option value="khan_tam_thoi">Đang khan tiếng tạm thời</option>
            </select>
          </label>
          <label>
            Phong thái giao tiếp
            <select v-model="form.demeanor.tinh_thai" aria-label="Tình thái">
              <option value="chua_ro">Chưa chọn</option>
              <option value="nhuoc_chan_thanh">Mềm mỏng mà chân thành</option>
              <option value="cuong_boc_truc">Thẳng thắn mà điềm tĩnh</option>
              <option value="so_lan_tu_nhien">Thư thả, tự nhiên</option>
              <option value="chu_toan_vung">Chu toàn, chủ động</option>
              <option value="thoi_thai_cang">Đang căng thẳng ngắn hạn</option>
            </select>
          </label>
          <label>
            Ánh mắt &amp; sự tập trung
            <select v-model="form.demeanor.than_mat" aria-label="Thần mắt">
              <option value="binh_thuong">Bình thường</option>
              <option value="dinh_tinh_sang">Định tĩnh, sáng rõ</option>
              <option value="met_moi_tam">Mệt mỏi tạm thời</option>
            </select>
          </label>
          <label>Giờ ngủ đêm qua <input v-model.number="form.demeanor.gio_ngu_dem_qua" type="number" step="0.5" min="0" max="24" aria-label="Giờ ngủ đêm qua" /></label>
          <label>Mức căng thẳng (1–5) <input v-model.number="form.demeanor.muc_cang_thang_1_5" type="number" min="1" max="5" aria-label="Mức căng thẳng" /></label>
          <label>
            Vận động tuần này
            <select v-model="form.demeanor.van_dong_tuan_nay" aria-label="Vận động tuần này">
              <option value="chua_ro">Chưa chọn</option>
              <option value="deu">Đều đặn</option>
              <option value="it">Ít vận động</option>
            </select>
          </label>
        </div>
        <div class="nt-check-row">
          <label><input v-model="form.demeanor.co_ky_luat_chu_mat" type="checkbox" /> Giữ nếp kỷ luật đều đặn</label>
          <label><input v-model="form.demeanor.hanh_vi_nhat_quan" type="checkbox" /> Hành vi nhất quán trước sau</label>
          <label><input v-model="form.demeanor.chi_la_thoi_thai" type="checkbox" /> Biểu hiện chỉ là nhất thời</label>
        </div>
      </div>

      <!-- Đối chiếu cùng lá số ngày sinh (tùy chọn) -->
      <div class="nt-t0-box">
        <label class="nt-inline-check">
          <input v-model="form.enableT0" type="checkbox" />
          <span class="nt-inline-check-text">
            Đối chiếu thêm với hồ sơ Tử Vi / Bát Tự ngày sinh
            <span v-if="currentProfileName" class="nt-muted nt-profile-tag">({{ currentProfileName }})</span>
          </span>
        </label>
        <div v-if="form.enableT0" class="nt-grid-3 nt-t0-fields">
          <label>
            Hành Nhật Chủ (Bát Tự)
            <select v-model="form.t0.nhat_chu_hanh" aria-label="Hành Nhật Chủ">
              <option value="">Không nhập</option>
              <option value="mộc">Mộc</option>
              <option value="hỏa">Hỏa</option>
              <option value="thổ">Thổ</option>
              <option value="kim">Kim</option>
              <option value="thủy">Thủy</option>
            </select>
          </label>
          <label>Chính tinh cung Mệnh <input v-model="form.t0.menh_chinh_tinh_text" type="text" placeholder="vd: Tử Vi, Thiên Phủ" aria-label="Chính tinh cung Mệnh" /></label>
          <label>Tỷ lệ phe mình (%) <input v-model="form.t0.self_party_pct" type="number" min="0" max="100" placeholder="tuỳ chọn" aria-label="Phần trăm phe mình Bát Tự" /></label>
        </div>
      </div>
      </template>

      <p v-if="errorMsg" class="nt-alert-vermilion" role="alert">{{ errorMsg }}</p>

      <!-- Chế độ ảnh: giấu phần chỉnh tay vào <details> để trang gọn gấp đôi -->
      <details v-if="inputMode === 'photo'" class="nt-optional-manual">
        <summary>Bổ sung giọng nói, giấc ngủ hoặc đối chiếu ngày sinh (tùy chọn)</summary>
        <div class="nt-optional-body">
          <div class="nt-t0-box">
            <label class="nt-inline-check">
              <input v-model="form.enableT0" type="checkbox" />
              <span class="nt-inline-check-text">
                Đối chiếu thêm với hồ sơ Tử Vi / Bát Tự ngày sinh
                <span v-if="currentProfileName" class="nt-muted nt-profile-tag">({{ currentProfileName }})</span>
              </span>
            </label>
            <div v-if="form.enableT0" class="nt-grid-3 nt-t0-fields">
              <label>
                Hành Nhật Chủ (Bát Tự)
                <select v-model="form.t0.nhat_chu_hanh" aria-label="Hành Nhật Chủ (chế độ ảnh)">
                  <option value="">Không nhập</option>
                  <option value="mộc">Mộc</option>
                  <option value="hỏa">Hỏa</option>
                  <option value="thổ">Thổ</option>
                  <option value="kim">Kim</option>
                  <option value="thủy">Thủy</option>
                </select>
              </label>
              <label>Chính tinh cung Mệnh <input v-model="form.t0.menh_chinh_tinh_text" type="text" placeholder="vd: Tử Vi, Thiên Phủ" aria-label="Chính tinh cung Mệnh (chế độ ảnh)" /></label>
              <label>Tỷ lệ phe mình (%) <input v-model="form.t0.self_party_pct" type="number" min="0" max="100" placeholder="tuỳ chọn" aria-label="Phần trăm phe mình Bát Tự (chế độ ảnh)" /></label>
            </div>
          </div>
          <VoiceReadingPrompts />
          <div class="nt-voice-bar">
            <button type="button" class="nt-btn-secondary" :disabled="voiceMeasuring" @click="runVoiceMeter5s">
              {{ voiceMeasuring ? "Đang đo nhịp giọng (5 giây)…" : "Đo nhịp giọng 5 giây (không lưu ghi âm)" }}
            </button>
            <span v-if="voiceMeterNote" class="nt-muted">{{ voiceMeterNote }}</span>
            <span v-if="voiceMeterError" class="nt-alert-vermilion">{{ voiceMeterError }}</span>
          </div>
          <div v-if="voiceMetrics" class="nt-voice-metrics" aria-label="Chỉ số Thanh và Âm theo Băng Giám chương 6">
            <div class="nt-vm-row">
              <span class="nt-vm-label">Thanh (lực phát)</span>
              <div class="nt-vm-track"><div class="nt-vm-fill nt-vm-thanh" :style="{ width: `${voiceMetrics.thanhScore}%` }" /></div>
              <span class="nt-vm-val">{{ voiceMetrics.thanhScore }}</span>
            </div>
            <div class="nt-vm-row">
              <span class="nt-vm-label">Âm (độ lắng)</span>
              <div class="nt-vm-track"><div class="nt-vm-fill nt-vm-am" :style="{ width: `${voiceMetrics.amScore}%` }" /></div>
              <span class="nt-vm-val">{{ voiceMetrics.amScore }}</span>
            </div>
            <p v-if="voiceMetrics.classicalNoteVi" class="nt-vm-note">{{ voiceMetrics.classicalNoteVi }}</p>
            <VoiceBreathGuide :suggested="form.demeanor.am_du_am === 'hut_hoi'" />
          </div>
          <div class="nt-grid-3">
            <label>
              Giọng nói hiện tại
              <select v-model="form.demeanor.thanh_am" aria-label="Thanh âm (chế độ ảnh)">
                <option value="chua_ro">Chưa chọn</option>
                <option value="trong_vang">Trong vang, rõ chữ</option>
                <option value="tram_am">Trầm ấm, chậm rãi</option>
                <option value="nhanh_gap">Nhanh, gấp</option>
                <option value="nho_nhe">Nhỏ, nhẹ</option>
                <option value="khan_tam_thoi">Đang khan tiếng tạm thời</option>
              </select>
            </label>
            <label>Giờ ngủ đêm qua <input v-model.number="form.demeanor.gio_ngu_dem_qua" type="number" step="0.5" min="0" max="24" aria-label="Giờ ngủ đêm qua (chế độ ảnh)" /></label>
            <label>Mức căng thẳng (1–5) <input v-model.number="form.demeanor.muc_cang_thang_1_5" type="number" min="1" max="5" aria-label="Mức căng thẳng (chế độ ảnh)" /></label>
          </div>
          <div class="nt-check-row">
            <label><input v-model="form.face.anh_sang_kem" type="checkbox" /> Ánh sáng yếu / ngược sáng</label>
            <label><input v-model="form.face.thieu_ngu" type="checkbox" /> Đang thiếu ngủ / mệt</label>
            <label><input v-model="form.demeanor.co_ky_luat_chu_mat" type="checkbox" /> Giữ nếp kỷ luật đều đặn</label>
          </div>
        </div>
      </details>

      <div class="nt-submit-row">
        <button type="submit" class="nt-btn-primary" :disabled="loading">
          {{ loading ? "Đang tổng hợp 4 tầng…" : "Phân tích: Hình < Khí < Thần < Tâm" }}
        </button>
      </div>
    </form>

    <!-- Kết quả chuẩn sản phẩm -->
    <article v-if="report" class="nt-result" role="status" aria-live="polite">
      <div v-if="report.portrait_synthesis?.headline_vi" class="nt-hero-card">
        <span class="nt-hero-eyebrow">Bản đọc tổng hợp hiện tại</span>
        <h3 class="nt-hero-headline">{{ report.portrait_synthesis.headline_vi }}</h3>
        <p v-if="unenteredChannelsNote" class="nt-muted">{{ unenteredChannelsNote }}</p>
        <div class="nt-hero-actions" style="margin-top: 10px; display: flex; flex-wrap: wrap; gap: 10px; align-items: center;">
          <button type="button" class="nt-btn-secondary nt-copy-reading-btn" @click="copyPortraitSummary">
            Sao chép bản đọc
          </button>
          <button
            v-if="report.portrait_synthesis?.seven_day_plan?.length"
            type="button"
            class="nt-btn-secondary nt-download-ics-btn"
            @click="downloadSevenDayCalendar"
          >
            Lưu lịch 7 ngày (.ics)
          </button>
          <span v-if="copyStatus" class="nt-muted" aria-live="polite">{{ copyStatus }}</span>
        </div>
      </div>

      <p v-if="report.channels.face.selfie_distortion_warning.detected" class="nt-alert-vermilion">
        {{ report.channels.face.selfie_distortion_warning.action_vi }}
      </p>

      <!-- Tháp 4 tầng: Tâm -> Thần -> Khí -> Hình -->
      <FourLayerBalanceSvg
        v-if="report.portrait_synthesis?.four_layers?.length"
        :selfie-blocked="Boolean(report.channels?.face?.selfie_distortion_warning?.detected)"
        :low-light="Boolean(report.channels?.face?.anh_sang_kem)"
        :sleep-deprived="Boolean(report.channels?.demeanor?.derived_flags?.thieu_ngu || report.channels?.face?.thieu_ngu)"
        :calm-steady="Boolean(report.channels?.demeanor?.derived_flags?.than_khi_on_dinh)"
      />
      <div v-if="report.portrait_synthesis?.four_layers?.length" class="nt-layers-grid">
        <section v-for="(item, idx) in report.portrait_synthesis.four_layers" :key="item.layer" class="nt-layer-card">
          <div class="nt-layer-head">
            <span class="nt-layer-rank">{{ idx + 1 }}</span>
            <div>
              <strong>{{ item.layer }}</strong>
              <small>{{ item.subtitle_vi }}</small>
            </div>
          </div>
          <p>{{ item.summary_vi }}</p>
        </section>
      </div>

      <!-- Thông số chi tiết từng kênh gom gọn mặc định -->
      <details class="nt-channel-details">
        <summary>Xem thông số chi tiết từng kênh &amp; gợi ý bổ sung</summary>
        <div class="nt-result-grid nt-details-grid">
          <section class="nt-card">
            <h3>(a) Khuôn mặt &amp; Sắc mặt</h3>
            <p v-if="report.channels.face.tam_dinh?.balance_note_vi">{{ report.channels.face.tam_dinh.balance_note_vi }}</p>
            <ul v-if="report.channels.face.image_metrics?.lighting_issues?.length" class="nt-warn-list">
              <li v-for="(li, i) in report.channels.face.image_metrics.lighting_issues" :key="i">{{ li }}</li>
            </ul>
            <p class="nt-muted">{{ report.channels.face.facs_observation.note_vi }}</p>
          </section>
          <section class="nt-card">
            <h3>(b) Bàn tay &amp; Chỉ tay</h3>
            <p>{{ report.channels.palm.hand_type.ten }}</p>
            <p v-if="report.channels.palm.image_metrics?.crease_summary_vi">{{ report.channels.palm.image_metrics.crease_summary_vi }}</p>
            <p v-if="report.channels.palm.ratio_2d4d?.available">
              Tỷ lệ ngón trỏ / áp út = <strong>{{ report.channels.palm.ratio_2d4d.ratio }}</strong> — {{ report.channels.palm.ratio_2d4d.band_note_vi }}
            </p>
            <ul v-if="report.channels.palm.ratio_2d4d?.warnings?.length" class="nt-warn-list">
              <li v-for="(w, i) in report.channels.palm.ratio_2d4d.warnings" :key="i">{{ w }}</li>
            </ul>
            <p class="nt-muted">{{ report.channels.palm.empirical_disclaimer_vi }}</p>
          </section>
          <section class="nt-card">
            <h3>(c) Dấu vân tay (Galton 1892)</h3>
            <p>
              Núi: {{ report.channels.fingerprint.distribution_pct.arch }}% (chuẩn 6,5%) ·
              Móc: {{ report.channels.fingerprint.distribution_pct.loop }}% (chuẩn 67,5%) ·
              Xoáy: {{ report.channels.fingerprint.distribution_pct.whorl }}% (chuẩn 26,0%)
            </p>
            <p v-if="report.channels.fingerprint.image_classification" class="nt-muted">
              Ảnh cận cảnh: <strong>{{ report.channels.fingerprint.image_classification.label_vi }}</strong>
              <span v-if="report.channels.fingerprint.image_classification.reason_vi"> — {{ report.channels.fingerprint.image_classification.reason_vi }}</span>
            </p>
            <p class="nt-muted">{{ report.channels.fingerprint.empirical_disclaimer_vi }}</p>
          </section>
          <section class="nt-card">
            <h3>(d) Thanh âm &amp; Thần thái</h3>
            <p>{{ report.channels.demeanor.thanh_am.note_vi }}</p>
            <p>{{ report.channels.demeanor.tinh_thai.note_vi }}</p>
          </section>
        </div>
        <ul v-if="report.practice_suggestions_vi?.length" class="nt-card-list nt-plan-extra">
          <li v-for="(tip, idx) in report.practice_suggestions_vi" :key="idx">{{ tip }}</li>
        </ul>
      </details>

      <section v-if="report.cross_ref_t0_tnow.provided" class="nt-card nt-card-accent">
        <h3>Đối chiếu cùng lá số ngày sinh</h3>
        <ul class="nt-card-list">
          <li v-for="(b, idx) in report.cross_ref_t0_tnow.bridges" :key="idx">{{ b }}</li>
        </ul>
        <p v-if="report.cross_ref_t0_tnow.adr0042_guard" class="nt-alert-vermilion">{{ report.cross_ref_t0_tnow.adr0042_guard }}</p>
      </section>

      <!-- Điển tịch chọn lọc dễ đọc -->
      <section v-if="report.portrait_synthesis?.featured_classics?.length" class="nt-card">
        <h3>Điển tịch cổ học soi chiếu</h3>
        <div class="nt-classics-grid">
          <div v-for="(fc, i) in report.portrait_synthesis.featured_classics" :key="i" class="nt-classic-item">
            <strong>{{ fc.title_vi }}</strong>
            <p>{{ fc.insight_vi }}</p>
          </div>
        </div>
      </section>

      <!-- Lịch tự rèn 7 ngày -->
      <section class="nt-card nt-card-accent">
        <h3>Lộ trình tự rèn 7 ngày (Tâm chuyển Tướng)</h3>
        <p v-if="report.portrait_synthesis?.new_year_focus_vi" class="nt-muted">
          {{ report.portrait_synthesis.new_year_focus_vi }}
        </p>
        <p v-if="report.portrait_synthesis?.active_tiet_khi_khi_sac?.summary_vi" class="nt-muted nt-tiet-khi-line">
          <strong>Nhịp tiết khí hiện hành:</strong> {{ report.portrait_synthesis.active_tiet_khi_khi_sac.summary_vi }}
        </p>
        <details class="nt-mini-details nt-tiet-khi-drawer" @toggle="loadTietKhiMeta">
          <summary>Mở La bàn 24 tiết khí &amp; Khí sắc theo mùa</summary>
          <p v-if="tietKhiLoading" class="nt-muted" style="margin: 6px 0 0;">Đang tải dữ liệu 24 tiết khí…</p>
          <p v-else-if="tietKhiError" class="nt-muted" style="margin: 6px 0 0;">{{ tietKhiError }}</p>
          <TietKhiCompass
            v-else-if="tietKhiTerms.length === 24"
            :terms="tietKhiTerms"
            :active-term-vi="report.portrait_synthesis?.active_tiet_khi_khi_sac?.term_vi || ''"
          />
          <FourCycleKhiSac />
        </details>
        <div v-if="report.portrait_synthesis?.seven_day_plan?.length" class="nt-plan-wrap">
          <div class="nt-plan-progress-row" role="status" aria-live="polite">
            <span class="nt-plan-progress-txt">
              <template v-if="habitDoneCount === habitTotal">
                Hoàn tất {{ habitDoneCount }}/{{ habitTotal }} nhịp hôm nay — duy trì đều 7 ngày!
              </template>
              <template v-else>
                Tự rèn hôm nay: <strong>{{ habitDoneCount }}/{{ habitTotal }}</strong> nhịp (chạm từng thẻ để đánh dấu)
              </template>
            </span>
            <span class="nt-plan-bar" aria-hidden="true">
              <span class="nt-plan-bar-fill" :style="{ width: habitProgressPct + '%' }" />
            </span>
          </div>
          <div class="nt-plan-grid">
            <button
              v-for="step in report.portrait_synthesis.seven_day_plan"
              :key="step.slot"
              type="button"
              :aria-pressed="isHabitDone(step.slot)"
              :class="['nt-plan-step', { 'is-done': isHabitDone(step.slot) }]"
              @click="toggleHabit(step.slot)"
            >
              <span class="nt-plan-step-head">
                <span class="nt-plan-slot">{{ step.slot }}</span>
                <span class="nt-plan-check">{{ isHabitDone(step.slot) ? "Đã thử ✓" : "Chưa đánh dấu" }}</span>
              </span>
              <p>{{ step.action_vi }}</p>
            </button>
          </div>
        </div>
        <details class="nt-mini-details nt-quiz-drawer">
          <summary>Tự kiểm nhanh: 26 câu về Nhân Tướng Học (3 phút)</summary>
          <MythCheckQuiz />
        </details>
      </section>

      <!-- Nguyên tắc, bảo mật & nguồn sách đối chiếu thu gọn mặc định -->
      <details class="nt-tech-audit">
        <summary>Nguyên tắc đọc tướng, cam kết bảo mật &amp; nguồn sách đối chiếu</summary>
        <div class="nt-tech-body">
          <div class="nt-receipt">
            <strong>Cam kết bảo mật:</strong>
            <span v-if="report.zero_storage_receipt?.bytes_zeroized && !report.zero_storage_receipt?.storage_persisted">
              Đã xóa sạch dữ liệu ảnh tạm ngay sau khi đọc — không lưu ảnh hay dữ liệu nhận diện cá nhân.
            </span>
            <span v-else>
              Chế độ xử lý tạm thời trên bộ nhớ, không lưu trữ dữ liệu cá nhân.
            </span>
          </div>
          <ul class="nt-card-list">
            <li v-for="c in report.strata12_cards_matched" :key="c.card_id">
              <strong>{{ c.title_vi || "Nguồn cổ tịch đối chiếu" }}</strong> — {{ c.active_statement_vi }}
            </li>
          </ul>
          <ul v-if="report.ethics_and_limits?.length" class="nt-card-list nt-muted">
            <li v-for="(el, i) in report.ethics_and_limits" :key="i">{{ el }}</li>
          </ul>
          <p class="nt-muted" style="margin: 8px 0 0;">
            Đọc sách cổ gốc (tư liệu công cộng có tải PDF): vào mục <strong>Thư viện → Sách phục chế → Nhân Tướng Học</strong>
            (Linh Khu · Ma Y Thần Tướng · Thần Tướng Toàn Biên · Thái Thanh Thần Giám · Thủy Kính Tập · Băng Giám · Tâm Tướng · Tuân Tử · Nhân Luân · Ngọc Quản · Nguyệt Ba · Thiết Quan Đao · Hứa Phụ · Nhân Vật Chí · Lễ Ký Nhạc Ký · Văn Vương Quan Nhân · Trang Tử Đức Sung Phù · Mạnh Tử Ly Lâu Thượng · Luận Ngữ Thái Bá · Lễ Ký Ngọc Tảo · Quản Tử Nội Nghiệp · Tuân Tử Tu Thân · Hoài Nam Tử Tinh Thần · Lễ Ký Trung Dung · Cheiro &amp; Galton · Charles Darwin 1872 · Charles Bell 1844 · G.-B. Duchenne 1862 · The Pocket Lavater 1817 · Paolo Mantegazza 1890 · William James 1890 · Francis Warner 1885 · Hermann von Helmholtz 1895 · Alexander Bain 1859 · Théodule Ribot 1897 · James Sully 1902 · Edward Scripture 1902 · Angelo Mosso 1896 · Edward Titchener 1896 · William B. Carpenter 1881 · Charles S. Sherrington 1906 · Wilhelm Wundt 1902).
            Xem đủ 36 chuyên khảo phân tích 12 tầng tại <strong>Thư viện → Tháp 12 Tầng → Nhân Tướng Học</strong>.
          </p>
          <div class="nt-pdf-quicklinks" aria-label="Tải nhanh 36 ấn phẩm PDF cổ điển">
            <a href="/api/library/restored-books/nhan-tuong-linh-khu-ngu-sac-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Linh Khu · Ngũ Quan &amp; Khí Sắc</span>
              <span class="nt-pdf-sub">9 tr A5 · Gốc y lý Minh Đường, Ngũ Quan &amp; Quân bình</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Băng Giám · Tâm Tướng · Tuân Tử</span>
              <span class="nt-pdf-sub">34 tr A5 · Song ngữ Hán–Việt &amp; 11 mục phản biện</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-ma-y-toan-bien-thai-thanh/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Ma Y · Toàn Biên · Thái Thanh</span>
              <span class="nt-pdf-sub">78 tr A5 · Song ngữ 6 chương kèm Thủy Kính Tập</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-ngoc-quan-chieu-than-cuc-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Ngọc Quản Chiếu Thần Cục</span>
              <span class="nt-pdf-sub">27 tr A5 · Song ngữ 12 chương Tứ Khố Toàn Thư</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-nguyet-ba-dong-trung-ky-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Nguyệt Ba Đỗng Trung Ký</span>
              <span class="nt-pdf-sub">13 tr A5 · Cửu Thành, Thanh Âm &amp; Bảy tấc mặt</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-nhan-luan-dai-thong-phu-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Nhân Luân Đại Thống Phú</span>
              <span class="nt-pdf-sub">34 tr A5 · 10 phần &amp; 3 lưu ý đọc phản biện</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-than-tuong-thiet-quan-dao-hua-phu/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Thiết Quan Đao &amp; Hứa Phụ</span>
              <span class="nt-pdf-sub">28 tr A5 · Tuyển tập đạo đức &amp; 20 mục từ điển</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Cheiro &amp; Galton (1892)</span>
              <span class="nt-pdf-sub">28 tr A5 · 13 chương vân tay &amp; 3 kiểm định hiện đại</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-darwin-bieu-cam-1872-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Charles Darwin (1872)</span>
              <span class="nt-pdf-sub">13 tr A5 · Song ngữ Anh–Việt đối chiếu Đông–Tây</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-charles-bell-giai-phau-1844-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Charles Bell (1844)</span>
              <span class="nt-pdf-sub">11 tr A5 · Giải phẫu cơ mặt, hô hấp &amp; mỹ học</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-lavater-pocket-1817-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Pocket Lavater (1817)</span>
              <span class="nt-pdf-sub">9 tr A5 · Đọc phản biện ẩn dụ châu Âu cổ</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-mantegazza-1890-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Paolo Mantegazza (1890)</span>
              <span class="nt-pdf-sub">11 tr A5 · Bảng chữ cái biểu cảm &amp; yếu tố làm nhiễu</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-william-james-1890-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">William James (1890)</span>
              <span class="nt-pdf-sub">9 tr A5 · Phản hồi cơ thể – tư thế – giọng nói &amp; cảm xúc</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-duchenne-1862-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Duchenne de Boulogne (1862)</span>
              <span class="nt-pdf-sub">9 tr A5 · Song ngữ Pháp–Việt · Nụ cười bằng mắt &amp; 4 cơ biểu cảm</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-nhan-vat-chi-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Nhân Vật Chí (~240 CN)</span>
              <span class="nt-pdf-sub">9 tr A5 · Chín dấu hiệu, bảy sai lầm &amp; năm phép thử hành vi</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-francis-warner-1885-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Francis Warner (1885)</span>
              <span class="nt-pdf-sub">9 tr A5 · Tư thế nghỉ, ba tầng mặt ngang &amp; ánh nhìn</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-le-ky-nhac-ky-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Lễ Ký · Nhạc Ký (~TK I TCN)</span>
              <span class="nt-pdf-sub">8 tr A5 · Sáu sắc thái giọng, hơi thở &amp; dưỡng tâm</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-helmholtz-1895-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Helmholtz (1895)</span>
              <span class="nt-pdf-sub">8 tr A5 · Cộng hưởng khoang miệng, khàn giọng &amp; hòa thanh</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-van-vuong-quan-nhan-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Văn Vương Quan Nhân (Đại Đái)</span>
              <span class="nt-pdf-sub">8 tr A5 · Lục Trưng, hoàn cảnh thật &amp; giữ lời hứa nhỏ</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-alexander-bain-1859-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Alexander Bain (1859)</span>
              <span class="nt-pdf-sub">8 tr A5 · Biểu cảm cơ thể, tự chủ &amp; hình thành thói quen</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-trang-tu-duc-sung-phu-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Trang Tử · Đức Sung Phù</span>
              <span class="nt-pdf-sub">8 tr A5 · Nước tĩnh, đức bất hình &amp; vượt qua định kiến ngoại hình</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-ribot-1897-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Théodule Ribot (1897)</span>
              <span class="nt-pdf-sub">8 tr A5 · Đồng cảm, tổng hợp biểu cảm &amp; nhân cách bền vững</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-manh-tu-ly-lau-thuong-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Mạnh Tử · Ly Lâu Thượng</span>
              <span class="nt-pdf-sub">8 tr A5 · Ánh mắt, nụ cười, chí thành &amp; tự soi lại mình</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-james-sully-1902-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">James Sully (1902)</span>
              <span class="nt-pdf-sub">8 tr A5 · Ánh mắt sáng, cơ hoành &amp; tiếng cười căng thẳng</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-luan-ngu-thai-ba-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Luận Ngữ · Thái Bá</span>
              <span class="nt-pdf-sub">8 tr A5 · Dung mạo, sắc diện, thanh khí &amp; chữ tín</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-scripture-1902-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Edward Scripture (1902)</span>
              <span class="nt-pdf-sub">8 tr A5 · Hơi thở bụng–ngực, âm sắc, nhịp nghỉ &amp; mệt mỏi</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-le-ky-ngoc-tao-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Lễ Ký · Ngọc Tảo</span>
              <span class="nt-pdf-sub">8 tr A5 · Cửu dung, ở nhà ôn hòa &amp; ngọc sắc</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-mosso-1896-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Angelo Mosso (1896)</span>
              <span class="nt-pdf-sub">8 tr A5 · Vi mạch da mặt, hơi thở, ánh mắt &amp; giấc ngủ</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-quan-tu-noi-nghiep-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Quản Tử · Nội Nghiệp</span>
              <span class="nt-pdf-sub">8 tr A5 · Dáng ngay, định tâm, hơi thở &amp; sắc diện an hòa</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-titchener-1896-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Edward Titchener (1896)</span>
              <span class="nt-pdf-sub">8 tr A5 · Ánh mắt theo chú ý, mạch–thở &amp; nhịp cảm xúc</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-tuan-tu-tu-than-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Tuân Tử · Tu Thân</span>
              <span class="nt-pdf-sub">8 tr A5 · Trị khí, dưỡng tâm &amp; tích lũy thói quen</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-carpenter-1881-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">William B. Carpenter (1881)</span>
              <span class="nt-pdf-sub">8 tr A5 · Giới hạn ảnh phẳng &amp; trí nhớ biểu cảm</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-hoai-nam-tu-tinh-than-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Hoài Nam Tử · Tinh Thần</span>
              <span class="nt-pdf-sub">8 tr A5 · Tâm làm chủ, dưỡng thần &amp; biết nghỉ đúng lúc</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-sherrington-1906-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Charles S. Sherrington (1906)</span>
              <span class="nt-pdf-sub">8 tr A5 · Cân bằng động, phản xạ cơ &amp; quãng nghỉ hồi phục</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-le-ky-trung-dung-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Lễ Ký · Trung Dung</span>
              <span class="nt-pdf-sub">8 tr A5 · Thận độc, Trung–Hòa &amp; phong thái chân thành</span>
            </a>
            <a href="/api/library/restored-books/nhan-tuong-wundt-1902-pd/export-pdf" target="_blank" rel="noopener noreferrer">
              <span class="nt-pdf-title">Wilhelm Wundt (1902)</span>
              <span class="nt-pdf-sub">8 tr A5 · Ba trục cảm xúc, ngưỡng biểu cảm &amp; phản hồi cơ</span>
            </a>
          </div>
          <details class="nt-mini-details nt-monograph-drawer" @toggle="loadMonographs">
            <summary>Tra cứu nhanh 36 chuyên khảo cổ tịch (trích dẫn &amp; nguồn gốc)</summary>
            <p v-if="monographsLoading" class="nt-muted" style="margin: 6px 0 0;">Đang tải 36 chuyên khảo cổ tịch…</p>
            <p v-else-if="monographsError" class="nt-muted" style="margin: 6px 0 0;">{{ monographsError }}</p>
            <ClassicalMonographShelf v-else-if="monographsList.length" :monographs="monographsList" />
          </details>
        </div>
      </details>
    </article>
  </section>
</template>

<style scoped>
.nt-shell {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 14px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.nt-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
.nt-title { margin: 0; font-size: 1.3rem; color: var(--read-han, #e8be5a); }
.nt-subtitle { margin: 4px 0 0; font-size: 0.9rem; color: var(--read-text-soft, #e0d2bc); display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.nt-profile-pill {
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  color: var(--read-han, #e8be5a);
  border-radius: 999px;
  padding: 1px 8px;
  font-size: 0.78rem;
}
.nt-lock-badge {
  background: rgba(111, 163, 136, 0.14);
  color: var(--read-jade-soft, #9ecbb3);
  border: 1px solid var(--read-jade, #6fa388);
  padding: 6px 10px;
  border-radius: 8px;
  font-size: 0.8rem;
  font-weight: 600;
}
.nt-mode-bar, .nt-channel-tabs { display: flex; gap: 8px; flex-wrap: wrap; }
.nt-voice-bar { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; }
.nt-voice-metrics {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 8px 10px;
  margin-bottom: 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
}
.nt-vm-row { display: grid; grid-template-columns: 112px 1fr 28px; align-items: center; gap: 8px; }
.nt-vm-label { font-size: 0.78rem; color: var(--read-text-soft, #e0d2bc); }
.nt-vm-track { height: 7px; border-radius: 99px; background: var(--read-border, rgba(232, 190, 90, 0.21)); overflow: hidden; }
.nt-vm-fill { height: 100%; border-radius: 99px; transition: width 220ms ease; }
.nt-vm-thanh { background: var(--read-han, #e8be5a); }
.nt-vm-am { background: var(--read-jade, #6fa388); }
.nt-vm-val { font-size: 0.76rem; font-weight: 700; text-align: right; color: var(--read-heading, #f3e6c8); font-variant-numeric: tabular-nums; }
.nt-vm-note { margin: 2px 0 0; font-size: 0.76rem; line-height: 1.4; color: var(--read-text-dim, #bfa98b); }
.nt-tab, .nt-channel-tabs button, .nt-chip, .nt-btn-secondary {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 8px;
  padding: 8px 12px;
  cursor: pointer;
  font-size: 0.86rem;
}
.nt-tab.is-active, .nt-channel-tabs button.is-active, .nt-chip.is-selected {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.nt-photo-guide { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 720px) { .nt-photo-guide { grid-template-columns: 1fr; } }
.nt-frame-box, .nt-upload-card, .nt-panel, .nt-card, .nt-t0-box, .nt-layer-card, .nt-hero-card {
  background: var(--read-surface-elevated, #251d16);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 14px;
}
.nt-frame-oval {
  position: relative;
  min-height: 150px;
  border: 2px dashed var(--read-han, #e8be5a);
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 0.86rem;
  color: var(--read-text-soft, #e0d2bc);
  margin-bottom: 10px;
  overflow: hidden;
  padding: 8px;
}
.nt-countdown {
  position: absolute;
  inset: auto auto 10px 50%;
  transform: translateX(-50%);
  background: var(--read-bg-soft, #16110d);
  color: var(--read-han, #e8be5a);
  border: 1px solid var(--read-han, #e8be5a);
  border-radius: 999px;
  padding: 2px 14px;
  font-size: 1.2rem;
  font-weight: 700;
}
.nt-video { width: 100%; max-height: 220px; object-fit: cover; }
.nt-frame-controls, .nt-preset-row { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin-top: 6px; }
.nt-demo-bar {
  background: var(--read-surface-elevated, #221b14);
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.36));
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.nt-demo-head { display: flex; flex-wrap: wrap; gap: 6px 10px; align-items: baseline; font-size: 0.85rem; color: var(--read-text-soft, #e0d2bc); }
.nt-demo-head strong { color: var(--read-han, #e8be5a); }
.nt-demo-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 8px; }
.nt-demo-chip {
  text-align: left;
  padding: 8px 10px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.nt-demo-chip:hover { border-color: var(--read-han, #e8be5a); }
.nt-demo-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.14));
}
.nt-demo-label { font-size: 0.84rem; font-weight: 600; color: var(--read-heading, #f3e6c8); }
.nt-demo-desc { font-size: 0.76rem; color: var(--read-text-dim, #bfa98b); }
.nt-inline-toggle { display: inline-flex; align-items: center; gap: 5px; margin-left: 6px; font-size: 0.78rem; color: var(--read-text-soft, #e0d2bc); cursor: pointer; }
.svg-nhac-dot { fill: var(--read-vermilion-text, #f27e68); stroke: var(--read-surface, #1c1611); stroke-width: 1; }
.svg-nhac-lbl { font-size: 8.5px; font-weight: 600; fill: var(--read-han, #e8be5a); }
.nt-pdf-quicklinks { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 8px; margin-top: 8px; }
.nt-pdf-quicklinks a {
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.45));
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  text-decoration: none;
  transition: border-color 150ms ease, background 150ms ease;
}
.nt-pdf-quicklinks a:hover,
.nt-pdf-quicklinks a:focus-visible {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-surface, #1c1611);
  outline: none;
}
.nt-pdf-title { font-size: 0.8rem; font-weight: 700; color: var(--read-heading, #f3e6c8); }
.nt-pdf-sub { font-size: 0.72rem; font-weight: 400; color: var(--read-text-dim, #bfa98b); }
.nt-dist-label { display: inline-flex; align-items: center; gap: 6px; font-size: 0.82rem; color: var(--read-text-soft, #e0d2bc); }
.nt-dist-label input { width: 68px; }
.nt-upload-grid { display: flex; flex-direction: column; gap: 8px; }
.nt-upload-card { display: flex; flex-direction: column; gap: 6px; font-size: 0.85rem; }
.nt-upload-title { font-weight: 600; color: var(--read-text, #f0e6d5); }
.nt-upload-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.nt-btn-native, .nt-file-pick {
  position: relative;
  display: inline-flex;
  align-items: center;
  padding: 7px 11px;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.82rem;
  font-weight: 600;
  overflow: hidden;
}
.nt-btn-native {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: 1px solid var(--read-btn-bg, #e5b74c);
}
.nt-file-pick {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
}
.nt-btn-native input[type="file"], .nt-file-pick input[type="file"] {
  position: absolute;
  inset: 0;
  opacity: 0;
  cursor: pointer;
  width: 100%;
  height: 100%;
}
.nt-btn-sm { padding: 8px 12px; font-size: 0.85rem; }
.nt-split-guide { display: grid; grid-template-columns: minmax(210px, 260px) 1fr; gap: 14px; align-items: start; }
@media (max-width: 720px) { .nt-split-guide { grid-template-columns: 1fr; } }
.nt-svg-card { margin: 0; display: flex; flex-direction: column; gap: 6px; align-items: center; text-align: center; }
.nt-guide-svg { width: 100%; max-width: 240px; height: auto; display: block; border-radius: 12px; border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25)); }
.svg-paper { fill: var(--read-bg-soft, #16110d); }
.svg-face { fill: var(--read-surface, #1c1611); stroke: var(--read-text-soft, #e0d2bc); stroke-width: 1.6; }
.svg-ink { fill: none; stroke: var(--read-text, #f0e6d5); stroke-width: 2.2; stroke-linecap: round; }
.svg-ink-thin { fill: none; stroke: var(--read-text-soft, #e0d2bc); stroke-width: 1.4; stroke-linecap: round; }
.svg-eye { fill: none; stroke: var(--read-jade-soft, #9ecbb3); stroke-width: 1.6; }
.svg-pupil { fill: var(--read-han, #e8be5a); }
.svg-mouth { fill: none; stroke: var(--read-vermilion-text, #f27e68); stroke-width: 1.6; }
.svg-measure { stroke: var(--read-han, #e8be5a); stroke-width: 1.2; stroke-dasharray: 4 3; }
.svg-lbl { fill: var(--read-han, #e8be5a); font-size: 9px; font-weight: 600; font-family: sans-serif; }
.svg-line-heart { fill: none; stroke: var(--read-vermilion-text, #f27e68); stroke-linecap: round; }
.svg-line-head { fill: none; stroke: var(--read-jade-soft, #9ecbb3); stroke-linecap: round; }
.svg-line-life { fill: none; stroke: var(--read-han, #e8be5a); stroke-linecap: round; }
.svg-lbl-heart { fill: var(--read-vermilion-text, #f27e68); font-size: 11px; font-weight: 700; font-family: sans-serif; }
.svg-lbl-head { fill: var(--read-jade-soft, #9ecbb3); font-size: 11px; font-weight: 700; font-family: sans-serif; }
.svg-lbl-life { fill: var(--read-han, #e8be5a); font-size: 11px; font-weight: 700; font-family: sans-serif; }

.nt-guide-controls { display: flex; flex-direction: column; gap: 10px; min-width: 0; }
.nt-field-title { font-size: 0.86rem; font-weight: 600; color: var(--read-han, #e8be5a); }
.nt-ruler-box {
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.nt-ruler-box label { display: flex; flex-direction: column; gap: 2px; font-size: 0.82rem; color: var(--read-text-soft, #e0d2bc); }
.nt-ruler-box input[type="range"] { width: 100%; accent-color: var(--read-han, #e8be5a); }
.nt-mini-details { font-size: 0.82rem; color: var(--read-text-dim, #bfa98b); border-top: 1px dashed var(--read-border, rgba(232, 190, 90, 0.2)); padding-top: 8px; }
.nt-mini-details summary { cursor: pointer; color: var(--read-text-soft, #e0d2bc); margin-bottom: 6px; }

.nt-fp-samples { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; margin-bottom: 12px; }
@media (max-width: 600px) { .nt-fp-samples { grid-template-columns: 1fr; } }
.nt-fp-sample-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 4px;
  padding: 10px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  font-size: 0.82rem;
}
.nt-fp-svg { max-width: 104px; }
.nt-fp-hands { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 720px) { .nt-fp-hands { grid-template-columns: 1fr; } }
.nt-hand-col { display: flex; flex-direction: column; gap: 6px; }
.nt-fp-footer { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin: 8px 0; flex-wrap: wrap; }

.nt-grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }
.nt-grid-3 label, .nt-finger-cell { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; }
.nt-finger-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 6px; }
@media (max-width: 520px) { .nt-finger-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); } }
.nt-chip-group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.nt-field-label, .nt-hint, .nt-muted { font-size: 0.82rem; color: var(--read-text-dim, #bfa98b); margin: 0; }
.nt-check-row { display: flex; flex-wrap: wrap; gap: 14px; font-size: 0.84rem; }
.nt-inline-check { display: inline-flex; gap: 8px; align-items: flex-start; font-size: 0.86rem; line-height: 1.4; }
.nt-inline-check input[type="checkbox"] { flex-shrink: 0; margin-top: 3px; }
.nt-inline-check-text { display: inline; }
.nt-profile-tag { display: inline-block; max-width: 100%; overflow-wrap: anywhere; }
.nt-t0-fields { margin-top: 10px; }
.nt-alert-vermilion {
  background: var(--read-vermilion-soft, rgba(184, 50, 31, 0.16));
  border: 1px solid var(--read-vermilion, #b8321f);
  color: var(--read-vermilion-text, #f27e68);
  border-radius: 8px;
  padding: 8px 10px;
  font-size: 0.85rem;
}
.nt-warn-text { color: var(--read-han, #e8be5a); font-size: 0.84rem; margin: 6px 0 0; }
.nt-submit-row { margin-top: 12px; display: flex; justify-content: flex-end; }
@media (max-width: 640px) { .nt-submit-row { justify-content: stretch; } .nt-submit-row .nt-btn-primary { width: 100%; } }
@media (max-width: 440px) { .nt-submit-row .nt-btn-primary { font-size: clamp(0.76rem, 3.6vw, 0.88rem); padding: 11px 10px; white-space: nowrap; } }
.nt-optional-manual, .nt-channel-details {
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  background: var(--read-bg-soft, #16110d);
  font-size: 0.85rem;
}
.nt-optional-manual > summary, .nt-channel-details > summary {
  cursor: pointer;
  color: var(--read-text-soft, #e0d2bc);
  font-weight: 600;
  user-select: none;
}
.nt-optional-body { display: flex; flex-direction: column; gap: 10px; margin-top: 10px; }
.nt-details-grid { margin-top: 10px; }
.nt-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: none;
  border-radius: 10px;
  padding: 11px 20px;
  font-weight: 700;
  cursor: pointer;
}
.nt-btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }

/* Kết quả chuẩn sản phẩm */
.nt-result { display: flex; flex-direction: column; gap: 12px; }
.nt-hero-card { border-color: var(--read-han, #e8be5a); background: var(--read-bg-soft, #16110d); }
.nt-hero-eyebrow { font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--read-jade-soft, #9ecbb3); font-weight: 600; }
.nt-hero-headline { margin: 4px 0 6px; font-size: 1.15rem; color: var(--read-han, #e8be5a); line-height: 1.35; }
.nt-layers-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 640px) { .nt-layers-grid { grid-template-columns: 1fr; } }
.nt-layer-card p { margin: 6px 0 0; font-size: 0.88rem; line-height: 1.45; }
.nt-layer-head { display: flex; align-items: center; gap: 10px; }
.nt-layer-rank {
  width: 24px; height: 24px; border-radius: 999px;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--read-han, #e8be5a); color: var(--read-btn-fg, #140f0a);
  font-size: 0.8rem; font-weight: 700; flex-shrink: 0;
}
.nt-layer-head div { display: flex; flex-direction: column; line-height: 1.2; }
.nt-layer-head small { font-size: 0.76rem; color: var(--read-text-dim, #bfa98b); }
.nt-result-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 640px) { .nt-result-grid { grid-template-columns: 1fr; } }
.nt-card h3 { margin: 0 0 6px; font-size: 0.96rem; color: var(--read-jade-soft, #9ecbb3); }
.nt-card-accent { border-color: var(--read-han, #e8be5a); }
.nt-card-list { margin: 0; padding-left: 18px; font-size: 0.86rem; line-height: 1.45; }
.nt-classics-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
@media (max-width: 640px) { .nt-classics-grid { grid-template-columns: 1fr; } }
.nt-classic-item { padding: 10px; border-radius: 8px; background: var(--read-bg-soft, #16110d); border: 1px solid var(--read-border, rgba(232, 190, 90, 0.16)); }
.nt-classic-item strong { font-size: 0.85rem; color: var(--read-han, #e8be5a); }
.nt-classic-item p { margin: 4px 0 0; font-size: 0.84rem; color: var(--read-text-soft, #e0d2bc); line-height: 1.4; }
.nt-plan-wrap { display: flex; flex-direction: column; gap: 8px; margin-bottom: 10px; }
.nt-plan-progress-row { display: flex; flex-direction: column; gap: 4px; font-size: 0.78rem; color: var(--read-text-soft, #e0d2bc); }
.nt-plan-bar { height: 4px; border-radius: 999px; background: var(--read-bg-soft, #16110d); border: 1px solid var(--read-border, rgba(232, 190, 90, 0.2)); overflow: hidden; }
.nt-plan-bar-fill { display: block; height: 100%; background: var(--read-jade-soft, #9ecbb3); transition: width 0.2s ease; }
.nt-plan-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; }
@media (max-width: 640px) { .nt-plan-grid { grid-template-columns: 1fr; } }
.nt-plan-step {
  padding: 10px;
  border-radius: 8px;
  background: var(--read-bg-soft, #16110d);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.2));
  color: inherit;
  text-align: left;
  font: inherit;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.nt-plan-step:focus-visible { outline: 2px solid var(--read-han, #e8be5a); outline-offset: 2px; }
.nt-plan-step.is-done {
  border-color: var(--read-jade-soft, #9ecbb3);
  background: var(--read-surface, #1c1611);
}
.nt-plan-step-head { display: flex; justify-content: space-between; align-items: center; gap: 6px; width: 100%; }
.nt-plan-slot { font-size: 0.78rem; font-weight: 700; color: var(--read-jade-soft, #9ecbb3); text-transform: uppercase; }
.nt-plan-check { font-size: 0.72rem; color: var(--read-text-dim, #bfa98b); white-space: nowrap; }
.nt-plan-step.is-done .nt-plan-check { color: var(--read-han, #e8be5a); font-weight: 600; }
.nt-plan-step p { margin: 0; font-size: 0.84rem; line-height: 1.4; }
.nt-plan-extra { margin-top: 6px; color: var(--read-text-soft, #e0d2bc); }
.nt-tech-audit {
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 10px 12px;
  background: var(--read-bg-soft, #16110d);
  font-size: 0.82rem;
}
.nt-tech-audit summary { cursor: pointer; color: var(--read-text-dim, #bfa98b); font-weight: 600; }
.nt-tech-body { display: flex; flex-direction: column; gap: 10px; margin-top: 10px; }
.nt-receipt {
  background: rgba(111, 163, 136, 0.12);
  border: 1px solid var(--read-jade, #6fa388);
  color: var(--read-text, #f0e6d5);
  border-radius: 8px;
  padding: 8px 10px;
  font-size: 0.8rem;
  word-break: break-word;
}
.nt-file-row { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.nt-btn-link { background: transparent; border: none; color: var(--read-vermilion-text, #f27e68); cursor: pointer; font-size: 0.8rem; padding: 0; text-decoration: underline; }
.nt-warn-list { margin: 4px 0 6px; padding-left: 18px; font-size: 0.83rem; color: var(--read-vermilion-text, #f27e68); }
.nt-shell input[type="checkbox"] {
  appearance: none;
  -webkit-appearance: none;
  box-sizing: border-box;
  width: 16px;
  height: 16px;
  min-width: 16px;
  min-height: 0;
  padding: 0;
  flex-shrink: 0;
  margin: 0 6px 0 0;
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.44));
  border-radius: 4px;
  background: var(--read-bg-soft, #16110d);
  vertical-align: -3px;
  display: inline-grid;
  place-content: center;
  cursor: pointer;
}
.nt-shell input[type="checkbox"]:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.nt-shell input[type="checkbox"]:checked {
  background: var(--read-han, #e8be5a);
  border-color: var(--read-han, #e8be5a);
}
.nt-shell input[type="checkbox"]:checked::after {
  content: "";
  width: 8px;
  height: 4px;
  border-left: 2px solid var(--read-btn-fg, #140f0a);
  border-bottom: 2px solid var(--read-btn-fg, #140f0a);
  transform: rotate(-45deg) translate(1px, -1px);
}
</style>
