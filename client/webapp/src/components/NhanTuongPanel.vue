<script setup>
/**
 * NhanTuongPanel.vue — Giao diện Viện Nhân Tướng Thực Chứng (4 kênh, Zero-Storage).
 *
 * Nguyên tắc:
 * - Bảng màu Giấy Dó / Sơn Mài Hắc Kim (theo `main.css`), tuyệt đối không dùng tím AI.
 * - Hỗ trợ 2 chế độ: (1) Chọn dấu hiệu SVG không cần ảnh (mặc định, 0 byte ảnh rời máy),
 *   (2) Tải ảnh / Camera kèm khung căn cự ly (~1,5 m) & cảnh báo méo góc selfie (Ward 2018).
 * - Khi xử lý cục bộ/RAM: giải phóng canvas & buffer ngay, không lưu ảnh vào localStorage/DB.
 * - Giữ nghiêm thứ bậc Hình < Khí < Thần < Tâm, không kỳ thị ngoại hình, không chẩn đoán y khoa.
 */
import { computed, nextTick, onBeforeUnmount, reactive, ref, watch } from "vue";

const props = defineProps({
  apiBase: { type: String, default: "/api/nhan-tuong" },
  initialT0Profile: { type: Object, default: null },
});

const FINGER_KEYS = ["L1", "L2", "L3", "L4", "L5", "R1", "R2", "R3", "R4", "R5"];
const FINGER_LABELS = {
  L1: "Trái · Cái", L2: "Trái · Trỏ", L3: "Trái · Giữa", L4: "Trái · Áp út", L5: "Trái · Út",
  R1: "Phải · Cái", R2: "Phải · Trỏ", R3: "Phải · Giữa", R4: "Phải · Áp út", R5: "Phải · Út",
};
const FACS_OPTIONS = [
  { code: "AU1", label: "AU1 — Nâng đầu mày" },
  { code: "AU4", label: "AU4 — Cau mày" },
  { code: "AU6", label: "AU6 — Cười quanh mắt" },
  { code: "AU12", label: "AU12 — Kéo khóe miệng" },
  { code: "AU15", label: "AU15 — Hạ khóe miệng" },
  { code: "AU20", label: "AU20 — Căng ngang môi" },
];
const HAND_TYPE_OPTIONS = [
  { value: "chua_ro", label: "Chưa chọn" },
  { value: "elementary", label: "Thực tiễn (Elementary)" },
  { value: "square", label: "Vuông (Square)" },
  { value: "spatulate", label: "Mái chèo (Spatulate)" },
  { value: "philosophic", label: "Triết lý (Philosophic)" },
  { value: "conic", label: "Thon (Conic)" },
  { value: "psychic", label: "Mảnh (Psychic)" },
  { value: "mixed", label: "Hỗn hợp (Mixed)" },
];
const LINE_OPTIONS = [
  { value: "chua_ro", label: "Chưa chọn" },
  { value: "dai_ro", label: "Dài, rõ nét" },
  { value: "trung_binh", label: "Trung bình" },
  { value: "ngan", label: "Ngắn" },
  { value: "dut_quang", label: "Ngắt quãng" },
  { value: "phan_nhanh", label: "Phân nhánh" },
];

const inputMode = ref("svg"); // "svg" | "photo"
const activeChannel = ref("face"); // "face" | "palm" | "fingerprint" | "demeanor"
const loading = ref(false);
const errorMsg = ref("");
const report = ref(null);

const MAX_RAW_FILE_BYTES = 25 * 1024 * 1024;
const MAX_UPLOAD_BYTES_FALLBACK = 5 * 1024 * 1024;
const RESIZE_TRIGGER_BYTES = 900 * 1024;
const MAX_IMAGE_SIDE_PX = 1024;
const JPEG_QUALITY = 0.88;

const cameraOpen = ref(false);
const cameraError = ref("");
const cameraTarget = ref("face"); // "face" | "palm" | "fingerprint"
const cameraFacing = ref("user"); // "user" | "environment"
const countdownSec = ref(0);
const videoEl = ref(null);
let activeStream = null;
let cameraSession = 0;
let countdownTimer = null;

const fileInputRefs = reactive({
  face: null,
  palm: null,
  fingerprint: null,
});

const nativeCaptureRefs = reactive({
  face: null,
  palm: null,
  fingerprint: null,
});

const pendingFiles = reactive({
  face: null,
  palm: null,
  fingerprint: null,
});
const pendingNames = reactive({
  face: "",
  palm: "",
  fingerprint: "",
});

const tamDinhMarks = reactive({
  hairline: 12,
  brow: 38,
  nose: 69,
  chin: 96,
});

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

const selfiePreviewWarning = computed(() => {
  const dist = Number(form.face.camera_distance_cm);
  return Number.isFinite(dist) && dist > 0 && dist <= 50;
});

const hasAnyPendingFile = computed(() => Boolean(pendingFiles.face || pendingFiles.palm || pendingFiles.fingerprint));

function toggleFacs(code) {
  const idx = form.face.facs_aus.indexOf(code);
  if (idx >= 0) form.face.facs_aus.splice(idx, 1);
  else form.face.facs_aus.push(code);
}

function clampRatio(val) {
  return Math.max(0.1, Math.min(0.7, Math.round(val * 100) / 100));
}

function updateTamDinhFromMarks() {
  const sorted = [
    Number(tamDinhMarks.hairline),
    Number(tamDinhMarks.brow),
    Number(tamDinhMarks.nose),
    Number(tamDinhMarks.chin),
  ]
    .map((n) => (Number.isFinite(n) ? Math.max(0, Math.min(100, n)) : 0))
    .sort((a, b) => a - b);
  const span = Math.max(1, sorted[3] - sorted[0]);
  form.face.thuong_dinh_ratio = clampRatio((sorted[1] - sorted[0]) / span);
  form.face.trung_dinh_ratio = clampRatio((sorted[2] - sorted[1]) / span);
  form.face.ha_dinh_ratio = clampRatio((sorted[3] - sorted[2]) / span);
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
    if (file.size > MAX_UPLOAD_BYTES_FALLBACK || isHeic) {
      throw err;
    }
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
      errorMsg.value = "Ảnh sau khi nén vẫn lớn hơn 5 MB. Hãy chụp lại qua Camera gốc điện thoại hoặc dùng chế độ SVG.";
      if (event?.target) event.target.value = "";
      return;
    }
    pendingFiles[channel] = normalized;
    const tag = normalized !== file ? "đã thu gọn JPEG" : "RAM tạm";
    pendingNames[channel] = `${normalized.name} (${Math.max(1, Math.round(normalized.size / 1024))} KB — ${tag})`;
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
    if (!cameraOpen.value) {
      cameraFacing.value = ch === "face" ? "user" : "environment";
    }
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
    pendingNames[target] = `${file.name} (${Math.max(1, Math.round(file.size / 1024))} KB — vừa chụp, RAM tạm)`;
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

function buildPayload() {
  const fingersSelected = {};
  for (const k of FINGER_KEYS) {
    const val = form.fingerprint.fingers[k];
    if (val && val !== "unknown") fingersSelected[k] = val;
  }
  const d2 = toOptionalNumber(form.palm.digit_2d_length, { min: 0.01, max: 300 });
  const d4 = toOptionalNumber(form.palm.digit_4d_length, { min: 0.01, max: 300 });
  const dist = toOptionalNumber(form.face.camera_distance_cm, { min: 5, max: 500 });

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
      thuong_dinh_ratio: toOptionalNumber(form.face.thuong_dinh_ratio, { min: 0.1, max: 0.7 }),
      trung_dinh_ratio: toOptionalNumber(form.face.trung_dinh_ratio, { min: 0.1, max: 0.7 }),
      ha_dinh_ratio: toOptionalNumber(form.face.ha_dinh_ratio, { min: 0.1, max: 0.7 }),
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
    if (value.length > 40) throw new Error("Chặn mảng tọa độ lớn (không gửi landmark thô lên máy chủ).");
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
      errorMsg.value = data?.detail || "Không thể hoàn tất phân tích Nhân Tướng lúc này.";
      return;
    }
    report.value = data;
    // Hủy tham chiếu tệp ảnh phía trình duyệt ngay sau khi gửi RAM tạm
    clearAllFiles();
  } catch {
    errorMsg.value = "Lỗi kết nối máy chủ. Chưa có dữ liệu nào được lưu lại.";
  } finally {
    loading.value = false;
  }
}

onBeforeUnmount(stopCamera);
</script>

<template>
  <section class="nt-shell" aria-label="Viện Nhân Tướng Thực Chứng">
    <header class="nt-header">
      <div>
        <h2 class="nt-title">Viện Nhân Tướng Thực Chứng</h2>
        <p class="nt-subtitle">
          Thứ bậc đọc: <strong>Hình &lt; Khí &lt; Thần &lt; Tâm</strong> · Đọc đồng dạng, không đoán vận, không chẩn đoán y khoa.
        </p>
      </div>
      <div class="nt-lock-badge" role="note" aria-label="Cam kết bảo mật không lưu trữ">
        Khóa Zero-Storage · 0 lưu ảnh / 0 PII
      </div>
    </header>

    <div class="nt-mode-bar" role="tablist" aria-label="Chọn chế độ nhập liệu">
      <button
        type="button"
        role="tab"
        :aria-selected="inputMode === 'svg'"
        :class="['nt-tab', { 'is-active': inputMode === 'svg' }]"
        @click="inputMode = 'svg'; stopCamera(); clearAllFiles()"
      >
        Chọn dấu hiệu SVG (không cần ảnh)
      </button>
      <button
        type="button"
        role="tab"
        :aria-selected="inputMode === 'photo'"
        :class="['nt-tab', { 'is-active': inputMode === 'photo' }]"
        @click="inputMode = 'photo'"
      >
        Tải ảnh / Camera (RAM tạm, hủy ngay)
      </button>
    </div>

    <div v-if="inputMode === 'photo'" class="nt-photo-guide">
      <div class="nt-frame-box" aria-label="Khung căn cự ly chuẩn 1,5 mét">
        <div class="nt-frame-oval">
          <span v-if="!cameraOpen">Khung căn chuẩn ~1,5 m<br />ngang tầm mắt · đủ sáng đều</span>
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
            Kênh chụp
            <select v-model="cameraTarget" aria-label="Chọn kênh đích chụp ảnh">
              <option value="face">Khuôn mặt</option>
              <option value="palm">Bàn tay</option>
              <option value="fingerprint">Vân tay</option>
            </select>
          </label>
          <label class="nt-dist-label">
            Cự ly máy (cm)
            <input v-model.number="form.face.camera_distance_cm" type="number" min="5" max="500" aria-label="Cự ly máy ảnh tính bằng cm" />
          </label>
        </div>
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
          <small v-else>Tự thu nhỏ ảnh lớn (≤ 25 MB, HEIC) về JPEG ≤ 1024px trong RAM</small>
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
          <small v-else>Ưu tiên camera sau, mở phẳng đủ sáng · chỉ đo mật độ nếp gấp cơ học</small>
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
          <small v-else>Ưu tiên camera sau lấy nét gần · phân loại A/L/W bằng Poincaré</small>
        </div>
      </div>
    </div>

    <form class="nt-form" @submit.prevent="submitAnalysis">
      <nav class="nt-channel-tabs" aria-label="4 kênh quan sát">
        <button type="button" :class="{ 'is-active': activeChannel === 'face' }" @click="activeChannel = 'face'">(a) Khuôn mặt &amp; Khí sắc</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'palm' }" @click="activeChannel = 'palm'">(b) Bàn tay &amp; Chỉ tay</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'fingerprint' }" @click="activeChannel = 'fingerprint'">(c) Dấu vân tay</button>
        <button type="button" :class="{ 'is-active': activeChannel === 'demeanor' }" @click="activeChannel = 'demeanor'">(d) Thanh âm &amp; Thần khí</button>
      </nav>

      <!-- Kênh (a) -->
      <div v-show="activeChannel === 'face'" class="nt-panel">
        <div class="nt-grid-3">
          <label>Thượng Đình <input v-model.number="form.face.thuong_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Thượng Đình" /></label>
          <label>Trung Đình <input v-model.number="form.face.trung_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Trung Đình" /></label>
          <label>Hạ Đình <input v-model.number="form.face.ha_dinh_ratio" type="number" step="0.01" min="0.1" max="0.7" aria-label="Tỷ lệ Hạ Đình" /></label>
        </div>
        <div class="nt-ruler-box" aria-label="Thước căn 4 vạch Tam Đình cảm ứng">
          <span class="nt-field-label">Thước căn nhanh 4 mốc Tam Đình trên điện thoại (kéo 4 thanh, tự tính tỷ lệ):</span>
          <div class="nt-ruler-grid">
            <label>Chân tóc ({{ tamDinhMarks.hairline }}%) <input v-model.number="tamDinhMarks.hairline" type="range" min="0" max="100" step="1" aria-label="Vạch chân tóc" @input="updateTamDinhFromMarks" /></label>
            <label>Ấn đường ({{ tamDinhMarks.brow }}%) <input v-model.number="tamDinhMarks.brow" type="range" min="0" max="100" step="1" aria-label="Vạch ấn đường" @input="updateTamDinhFromMarks" /></label>
            <label>Chân mũi ({{ tamDinhMarks.nose }}%) <input v-model.number="tamDinhMarks.nose" type="range" min="0" max="100" step="1" aria-label="Vạch chân mũi" @input="updateTamDinhFromMarks" /></label>
            <label>Đỉnh cằm ({{ tamDinhMarks.chin }}%) <input v-model.number="tamDinhMarks.chin" type="range" min="0" max="100" step="1" aria-label="Vạch đỉnh cằm" @input="updateTamDinhFromMarks" /></label>
          </div>
        </div>
        <div class="nt-chip-group">
          <span class="nt-field-label">Biểu cảm FACS tại t_now (mô tả cơ mặt, không đoán đạo đức):</span>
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
      </div>

      <!-- Kênh (b) -->
      <div v-show="activeChannel === 'palm'" class="nt-panel">
        <div class="nt-grid-3">
          <label>
            Bên tay
            <select v-model="form.palm.hand_side" aria-label="Chọn bên tay">
              <option value="right">Tay phải (chuẩn 2D:4D)</option>
              <option value="left">Tay trái</option>
              <option value="both">Cả hai tay</option>
            </select>
          </label>
          <label>
            Dáng bàn tay (Cheiro)
            <select v-model="form.palm.hand_type" aria-label="Dáng bàn tay Cheiro">
              <option v-for="ht in HAND_TYPE_OPTIONS" :key="ht.value" :value="ht.value">{{ ht.label }}</option>
            </select>
          </label>
          <label>Ngón trỏ 2D (mm) <input v-model="form.palm.digit_2d_length" type="number" step="0.1" placeholder="tuỳ chọn" aria-label="Chiều dài ngón trỏ 2D" /></label>
          <label>Ngón áp út 4D (mm) <input v-model="form.palm.digit_4d_length" type="number" step="0.1" placeholder="tuỳ chọn" aria-label="Chiều dài ngón áp út 4D" /></label>
          <label>Tâm đạo <select v-model="form.palm.tam_dao" aria-label="Tâm đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
          <label>Trí đạo <select v-model="form.palm.tri_dao" aria-label="Trí đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
          <label>Sinh đạo <select v-model="form.palm.sinh_dao" aria-label="Sinh đạo"><option v-for="o in LINE_OPTIONS" :key="o.value" :value="o.value">{{ o.label }}</option></select></label>
        </div>
        <div class="nt-check-row">
          <label><input v-model="form.palm.self_measured_2d4d" type="checkbox" /> Tự đo 2D:4D tại nhà (lưu ý sai số ~46%)</label>
          <label><input v-model="form.palm.lo_au_chi_tay" type="checkbox" /> Tôi đang lo về đường chỉ tay ngắn/đứt</label>
        </div>
      </div>

      <!-- Kênh (c) -->
      <div v-show="activeChannel === 'fingerprint'" class="nt-panel">
        <p class="nt-hint">Bảng chọn 10 ngón theo Galton (1892): Arch (Vân cung 6,5%) · Loop (Vân móc 67,5%) · Whorl (Vân xoáy 26,0%).</p>
        <div class="nt-finger-grid">
          <label v-for="k in FINGER_KEYS" :key="k" class="nt-finger-cell">
            <span>{{ FINGER_LABELS[k] }}</span>
            <select v-model="form.fingerprint.fingers[k]" :aria-label="`Vân tay ${FINGER_LABELS[k]}`">
              <option value="unknown">—</option>
              <option value="arch">Arch (Cung)</option>
              <option value="loop">Loop (Móc)</option>
              <option value="whorl">Whorl (Xoáy)</option>
            </select>
          </label>
        </div>
        <label class="nt-inline-check">
          <input v-model="form.fingerprint.doi_suy_dien_van_menh" type="checkbox" />
          Kiểm chứng tuyên bố "hoa tay đoán tính cách / vận mệnh"
        </label>
      </div>

      <!-- Kênh (d) -->
      <div v-show="activeChannel === 'demeanor'" class="nt-panel">
        <div class="nt-grid-3">
          <label>
            Thanh âm (Băng Giám ch.6)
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
            Tình thái (Băng Giám ch.4)
            <select v-model="form.demeanor.tinh_thai" aria-label="Tình thái">
              <option value="chua_ro">Chưa chọn</option>
              <option value="nhuoc_chan_thanh">Nhược mà chân thành</option>
              <option value="cuong_boc_truc">Cuồng mà không ồn ào</option>
              <option value="so_lan_tu_nhien">Sơ lãn mà tự nhiên</option>
              <option value="chu_toan_vung">Chu toàn mà kiện cử</option>
              <option value="thoi_thai_cang">Thời thái căng thẳng ngắn hạn</option>
            </select>
          </label>
          <label>
            Thần mắt (Băng Giám ch.1)
            <select v-model="form.demeanor.than_mat" aria-label="Thần mắt">
              <option value="binh_thuong">Bình thường</option>
              <option value="dinh_tinh_sang">Định tĩnh, sáng</option>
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
          <label><input v-model="form.demeanor.co_ky_luat_chu_mat" type="checkbox" /> Có kỷ luật chu mật</label>
          <label><input v-model="form.demeanor.hanh_vi_nhat_quan" type="checkbox" /> Hành vi nhất quán trước sau</label>
          <label><input v-model="form.demeanor.chi_la_thoi_thai" type="checkbox" /> Biểu hiện chỉ là nhất thời</label>
        </div>
      </div>

      <!-- Đối chiếu t_0 (tùy chọn) -->
      <div class="nt-t0-box">
        <label class="nt-inline-check">
          <input v-model="form.enableT0" type="checkbox" />
          Đính kèm tóm tắt hồ sơ Tử Vi / Bát Tự (t_0) để đối chiếu với hiện trường t_now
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
          <label>Chính tinh Mệnh (Tử Vi) <input v-model="form.t0.menh_chinh_tinh_text" type="text" placeholder="vd: Tử Vi, Thiên Phủ" aria-label="Chính tinh cung Mệnh" /></label>
          <label>% phe mình (ADR-0042) <input v-model="form.t0.self_party_pct" type="number" min="0" max="100" placeholder="tuỳ chọn" aria-label="Phần trăm phe mình Bát Tự" /></label>
        </div>
      </div>

      <p v-if="errorMsg" class="nt-alert-vermilion" role="alert">{{ errorMsg }}</p>

      <div class="nt-submit-row">
        <button type="submit" class="nt-btn-primary" :disabled="loading">
          {{ loading ? "Đang đối chiếu 4 kênh…" : "Phân tích theo Hình < Khí < Thần < Tâm" }}
        </button>
      </div>
    </form>

    <!-- Kết quả -->
    <article v-if="report" class="nt-result" role="status" aria-live="polite">
      <div class="nt-receipt">
        <strong>Biên nhận Zero-Storage:</strong>
        {{ report.zero_storage_receipt.ephemeral_mode }} ·
        bytes_received={{ report.zero_storage_receipt.bytes_received }} ·
        bytes_zeroized={{ report.zero_storage_receipt.bytes_zeroized }} ·
        storage_persisted={{ report.zero_storage_receipt.storage_persisted }}
      </div>

      <p v-if="report.channels.face.selfie_distortion_warning.detected" class="nt-alert-vermilion">
        {{ report.channels.face.selfie_distortion_warning.action_vi }}
      </p>

      <div class="nt-result-grid">
        <section class="nt-card">
          <h3>(a) Khuôn mặt &amp; Khí sắc</h3>
          <p v-if="report.channels.face.tam_dinh?.balance_note_vi">{{ report.channels.face.tam_dinh.balance_note_vi }}</p>
          <ul v-if="report.channels.face.image_metrics?.lighting_issues?.length" class="nt-warn-list">
            <li v-for="(li, i) in report.channels.face.image_metrics.lighting_issues" :key="i">{{ li }}</li>
          </ul>
          <p>{{ report.channels.face.facs_observation.note_vi }}</p>
        </section>
        <section class="nt-card">
          <h3>(b) Bàn tay &amp; Chỉ tay</h3>
          <p>{{ report.channels.palm.hand_type.ten }}</p>
          <p v-if="report.channels.palm.ratio_2d4d?.available">
            2D:4D = <strong>{{ report.channels.palm.ratio_2d4d.ratio }}</strong> — {{ report.channels.palm.ratio_2d4d.band_note_vi }}
          </p>
          <ul v-if="report.channels.palm.ratio_2d4d?.warnings?.length" class="nt-warn-list">
            <li v-for="(w, i) in report.channels.palm.ratio_2d4d.warnings" :key="i">{{ w }}</li>
          </ul>
          <p class="nt-muted">{{ report.channels.palm.empirical_disclaimer_vi }}</p>
        </section>
        <section class="nt-card">
          <h3>(c) Dấu vân tay (Galton 1892)</h3>
          <p>
            Arch: {{ report.channels.fingerprint.distribution_pct.arch }}% (chuẩn 6,5%) ·
            Loop: {{ report.channels.fingerprint.distribution_pct.loop }}% (chuẩn 67,5%) ·
            Whorl: {{ report.channels.fingerprint.distribution_pct.whorl }}% (chuẩn 26,0%)
          </p>
          <p v-if="report.channels.fingerprint.image_classification" class="nt-muted">
            Ảnh cận cảnh: <strong>{{ report.channels.fingerprint.image_classification.label_vi }}</strong>
            <span v-if="report.channels.fingerprint.image_classification.reason_vi"> — {{ report.channels.fingerprint.image_classification.reason_vi }}</span>
          </p>
          <p class="nt-muted">{{ report.channels.fingerprint.empirical_disclaimer_vi }}</p>
        </section>
        <section class="nt-card">
          <h3>(d) Thanh âm · Tình thái · Thần khí</h3>
          <p>{{ report.channels.demeanor.thanh_am.note_vi }}</p>
          <p>{{ report.channels.demeanor.tinh_thai.note_vi }}</p>
        </section>
      </div>

      <section v-if="report.cross_ref_t0_tnow.provided" class="nt-card nt-card-accent">
        <h3>Đối chiếu t_0 ↔ t_now</h3>
        <ul>
          <li v-for="(b, idx) in report.cross_ref_t0_tnow.bridges" :key="idx">{{ b }}</li>
        </ul>
        <p v-if="report.cross_ref_t0_tnow.adr0042_guard" class="nt-alert-vermilion">{{ report.cross_ref_t0_tnow.adr0042_guard }}</p>
      </section>

      <section class="nt-card">
        <h3>Gợi ý thực hành tại t_now (Mệnh là động từ)</h3>
        <ul>
          <li v-for="(tip, idx) in report.practice_suggestions_vi" :key="idx">{{ tip }}</li>
        </ul>
      </section>

      <section class="nt-card">
        <h3>Căn cứ 12 tầng áp dụng ({{ report.strata12_cards_matched.length }} thẻ)</h3>
        <ul class="nt-card-list">
          <li v-for="c in report.strata12_cards_matched" :key="c.card_id">
            <strong>{{ c.card_id }}</strong> — {{ c.active_statement_vi }}
          </li>
        </ul>
      </section>

      <section v-if="report.ethics_and_limits?.length" class="nt-card">
        <h3>Ranh giới đạo đức &amp; khoa học</h3>
        <ul class="nt-card-list nt-muted">
          <li v-for="(el, i) in report.ethics_and_limits" :key="i">{{ el }}</li>
        </ul>
      </section>
    </article>
  </section>
</template>

<style scoped>
.nt-shell {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 12px;
  padding: 20px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.nt-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }
.nt-title { margin: 0; font-size: 1.25rem; color: var(--read-han, #e8be5a); }
.nt-subtitle { margin: 4px 0 0; font-size: 0.9rem; color: var(--read-text-soft, #e0d2bc); }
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
.nt-tab, .nt-channel-tabs button, .nt-chip, .nt-btn-secondary {
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 8px;
  padding: 8px 12px;
  cursor: pointer;
  font-size: 0.88rem;
}
.nt-tab.is-active, .nt-channel-tabs button.is-active, .nt-chip.is-selected {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border-color: var(--read-btn-bg, #e5b74c);
  font-weight: 600;
}
.nt-photo-guide { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 720px) { .nt-photo-guide { grid-template-columns: 1fr; } }
.nt-frame-box, .nt-upload-card, .nt-panel, .nt-card, .nt-t0-box {
  background: var(--read-surface-elevated, #251d16);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 10px;
  padding: 12px;
}
.nt-frame-oval {
  position: relative;
  min-height: 140px;
  border: 2px dashed var(--read-han, #e8be5a);
  border-radius: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  font-size: 0.85rem;
  color: var(--read-text-soft, #e0d2bc);
  margin-bottom: 10px;
  overflow: hidden;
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
.nt-frame-controls { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; }
.nt-dist-label { display: inline-flex; align-items: center; gap: 4px; font-size: 0.82rem; color: var(--read-text-soft, #e0d2bc); }
.nt-dist-label input { width: 68px; }
.nt-upload-grid { display: flex; flex-direction: column; gap: 8px; }
.nt-upload-card { display: flex; flex-direction: column; gap: 6px; font-size: 0.85rem; }
.nt-upload-title { font-weight: 600; color: var(--read-text, #f0e6d5); }
.nt-upload-actions { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
.nt-btn-native, .nt-file-pick {
  position: relative;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 10px;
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
.nt-ruler-box {
  margin-top: 10px;
  padding: 10px;
  border-radius: 8px;
  border: 1px dashed var(--read-border-strong, rgba(232, 190, 90, 0.44));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.nt-ruler-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 8px; }
.nt-ruler-grid label { display: flex; flex-direction: column; gap: 2px; font-size: 0.82rem; color: var(--read-text-soft, #e0d2bc); }
.nt-ruler-grid input[type="range"] { width: 100%; accent-color: var(--read-han, #e8be5a); }
.nt-grid-3 { display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 10px; }
.nt-grid-3 label, .nt-finger-cell { display: flex; flex-direction: column; gap: 4px; font-size: 0.85rem; }
.nt-finger-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(130px, 1fr)); gap: 8px; margin: 8px 0; }
.nt-chip-group { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; margin-top: 10px; }
.nt-field-label, .nt-hint, .nt-muted { font-size: 0.82rem; color: var(--read-text-dim, #bfa98b); }
.nt-check-row { display: flex; flex-wrap: wrap; gap: 14px; margin-top: 10px; font-size: 0.85rem; }
.nt-inline-check { display: inline-flex; gap: 8px; align-items: center; font-size: 0.88rem; }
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
.nt-btn-primary {
  background: var(--read-btn-bg, #e5b74c);
  color: var(--read-btn-fg, #140f0a);
  border: none;
  border-radius: 8px;
  padding: 10px 18px;
  font-weight: 600;
  cursor: pointer;
}
.nt-btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.nt-result { display: flex; flex-direction: column; gap: 12px; }
.nt-receipt {
  background: rgba(111, 163, 136, 0.12);
  border: 1px solid var(--read-jade, #6fa388);
  color: var(--read-text, #f0e6d5);
  border-radius: 8px;
  padding: 8px 12px;
  font-size: 0.82rem;
}
.nt-result-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 10px; }
.nt-card h3 { margin: 0 0 6px; font-size: 0.96rem; color: var(--read-jade-soft, #9ecbb3); }
.nt-card-accent { border-color: var(--read-han, #e8be5a); }
.nt-card-list { margin: 0; padding-left: 18px; font-size: 0.86rem; }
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
