/**
 * localMirrorBridge.js — Cầu nối tạm trong 1 tab giữa Phòng Tự Soi Nhân Tướng và Trang Hội Tụ.
 *
 * Quy tắc an toàn:
 * - Chỉ lưu các chuỗi tóm tắt phi định danh ngắn trong `sessionStorage` của tab hiện tại.
 * - Tuyệt đối chặn ảnh, base64, mảng tọa độ, số liệu điểm mốc hay thông tin ngày sinh.
 * - Đóng tab hoặc bấm "Xóa khỏi phiên" là biến mất ngay lập tức (0 gửi máy chủ).
 */

import { ref } from "vue";

export const LOCAL_MIRROR_STORAGE_KEY = "yi_nt_local_mirror_summary_v1";
export const LOCAL_MIRROR_EVENT = "yi-nt-local-mirror-updated";

const CONTROL_CHAR_RE = /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\ufeff]/;
const FORBIDDEN_SNIPPET_RE =
  /data:[a-z0-9.+-]+\/|;base64,|base64|embedding|landmark|faceprint|voiceprint|minutiae|blob:/i;
const FORBIDDEN_TONE_RE =
  /tiểu nhân|hèn hạ|tướng xấu|yểu mệnh|đoán vận|phán bệnh|chẩn đoán(?:\s+bệnh|\s+y\s+khoa|\s+ung\s+thư)?|ung thư|bệnh lý|bệnh nặng|y khoa|tử vong|khám thay bác sĩ|tiên đoán/i;
const MAX_STR = 220;
const MAX_6D_STR = 80;
const MAX_6D_TAG = 48;
const SINGLE_IMAGE_CAP = 65;

function cleanText(val, maxLen = MAX_STR, { checkTone = false } = {}) {
  if (typeof val !== "string") return "";
  if (CONTROL_CHAR_RE.test(val)) return "";
  const nfkc = val.normalize("NFKC").replace(/\s+/g, " ").trim();
  if (!nfkc || FORBIDDEN_SNIPPET_RE.test(nfkc)) return "";
  if (checkTone && FORBIDDEN_TONE_RE.test(nfkc)) return "";
  return val.normalize("NFC").replace(/\s+/g, " ").trim().slice(0, maxLen);
}

function cleanPct(val, maxCap = 100) {
  if (typeof val !== "number" || !Number.isFinite(val)) return null;
  if (val < 0 || val > 100) return null;
  return Math.round(Math.min(val, maxCap) * 10) / 10;
}

function sanitizeNhanTuong6d(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;

  const out = {};
  const cotCach = cleanText(raw.cot_cach_3d, MAX_6D_STR, { checkTone: true });
  if (cotCach) out.cot_cach_3d = cotCach;

  const rawNt4 = raw.nhan_than_4d;
  if (rawNt4 && typeof rawNt4 === "object" && !Array.isArray(rawNt4)) {
    const inputMode = rawNt4.input_mode === "multi_frame_dynamic"
      ? "multi_frame_dynamic"
      : "single_image_static";
    const cap = inputMode === "single_image_static" ? SINGLE_IMAGE_CAP : 100;
    const nt4 = { input_mode: inputMode };
    let hasPillar = false;
    for (const key of ["dinh_quang_pct", "tang_than_pct", "thanh_minh_pct", "hoa_khi_pct"]) {
      const pct = cleanPct(rawNt4[key], cap);
      if (pct !== null) {
        nt4[key] = pct;
        hasPillar = true;
      }
    }
    if (hasPillar) out.nhan_than_4d = nt4;
  }

  // Fail-closed: chỉ mở thang 100% và giữ rPPG khi có xác nhận rõ đa khung động.
  const isStaticMode = out.nhan_than_4d?.input_mode !== "multi_frame_dynamic";
  const rawKs = raw.khi_sac_tiet_khi;
  if (rawKs && typeof rawKs === "object" && !Array.isArray(rawKs)) {
    const ks = {};
    const bright = cleanPct(rawKs.an_duong_bright_pct, isStaticMode ? SINGLE_IMAGE_CAP : 100);
    if (bright !== null) ks.an_duong_bright_pct = bright;
    const term = cleanText(rawKs.solar_term, MAX_6D_TAG, { checkTone: true });
    if (term) ks.solar_term = term;
    if (!isStaticMode) {
      const calm = cleanPct(rawKs.rppg_calm_pct, 100);
      if (calm !== null) ks.rppg_calm_pct = calm;
    }
    if (Object.keys(ks).length > 0) out.khi_sac_tiet_khi = ks;
  }

  const rawTa = raw.tay_am_3d;
  if (rawTa && typeof rawTa === "object" && !Array.isArray(rawTa)) {
    const ta = {};
    const handMode = cleanText(rawTa.hand_mode, MAX_6D_TAG, { checkTone: true });
    if (handMode) ta.hand_mode = handMode;
    const fingerBand = cleanText(rawTa.finger_ratio_band, MAX_6D_TAG, { checkTone: true });
    if (fingerBand) ta.finger_ratio_band = fingerBand;
    const voiceBand = cleanText(rawTa.voice_tone_band, MAX_6D_TAG, { checkTone: true });
    if (voiceBand) ta.voice_tone_band = voiceBand;
    if (Object.keys(ta).length > 0) out.tay_am_3d = ta;
  }

  const anchor = cleanText(raw.menh_tuong_anchor, MAX_6D_STR, { checkTone: true });
  if (anchor) out.menh_tuong_anchor = anchor;

  const focus = cleanText(raw.duong_than_focus, MAX_6D_STR, { checkTone: true });
  if (focus) out.duong_than_focus = focus;

  return Object.keys(out).length > 0 ? out : null;
}

export function buildNhanTuong6dPayload(summary) {
  if (!summary || typeof summary !== "object" || Array.isArray(summary)) return null;
  return sanitizeNhanTuong6d(summary.nhan_tuong_6d || summary);
}

function sanitizeSummary(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const headline = cleanText(raw.tier1_headline_vi);
  const action = cleanText(raw.tier1_action_vi);
  const nhanTuong6d = sanitizeNhanTuong6d(raw.nhan_tuong_6d);
  if (!headline && !action && !nhanTuong6d) return null;
  const channels = Array.isArray(raw.channels_used)
    ? raw.channels_used.map((v) => cleanText(v)).filter(Boolean).slice(0, 4)
    : [];
  const habits = Array.isArray(raw.tier3_habits)
    ? raw.tier3_habits.map((v) => cleanText(v)).filter(Boolean).slice(0, 3)
    : [];
  const result = {
    schema: "nt-local-mirror-v1",
    updated_at: cleanText(raw.updated_at) || new Date().toISOString(),
    channels_used: channels,
    tier1_headline_vi: headline,
    tier1_imagery_nature_vi: cleanText(raw.tier1_imagery_nature_vi),
    tier1_imagery_modern_vi: cleanText(raw.tier1_imagery_modern_vi),
    tier1_action_vi: action,
    tier2_summary_vi: cleanText(raw.tier2_summary_vi),
    tam_dinh_note_vi: cleanText(raw.tam_dinh_note_vi),
    ngu_nhac_note_vi: cleanText(raw.ngu_nhac_note_vi),
    palm_shape_label: cleanText(raw.palm_shape_label),
    fingerprint_tendency_label: cleanText(raw.fingerprint_tendency_label),
    tier3_habits: habits,
  };
  if (nhanTuong6d) result.nhan_tuong_6d = nhanTuong6d;
  return result;
}

function readStorage() {
  try {
    if (typeof window === "undefined" || !window.sessionStorage) return null;
    const raw = window.sessionStorage.getItem(LOCAL_MIRROR_STORAGE_KEY);
    if (!raw) return null;
    return sanitizeSummary(JSON.parse(raw));
  } catch {
    return null;
  }
}

export const localMirrorSummaryRef = ref(readStorage());

export function saveLocalMirrorSummary(report) {
  const hasTopLevel6d = Boolean(
    report &&
    typeof report === "object" &&
    (report.cot_cach_3d !== undefined ||
      report.nhan_than_4d !== undefined ||
      report.khi_sac_tiet_khi !== undefined ||
      report.tay_am_3d !== undefined ||
      report.menh_tuong_anchor !== undefined ||
      report.duong_than_focus !== undefined),
  );
  const raw6d = report?.nhan_tuong_6d || report?.nhanTuong6d || (hasTopLevel6d
    ? {
      cot_cach_3d: report.cot_cach_3d,
      nhan_than_4d: report.nhan_than_4d,
      khi_sac_tiet_khi: report.khi_sac_tiet_khi,
      tay_am_3d: report.tay_am_3d,
      menh_tuong_anchor: report.menh_tuong_anchor,
      duong_than_focus: report.duong_than_focus,
    }
    : null);

  const safe = sanitizeSummary({
    updated_at: report?.generatedAt,
    channels_used: report?.channelsUsed,
    tier1_headline_vi: report?.tier1?.headline_vi,
    tier1_imagery_nature_vi: report?.tier1?.imagery_nature_vi,
    tier1_imagery_modern_vi: report?.tier1?.imagery_modern_vi,
    tier1_action_vi: report?.tier1?.action_now_vi,
    tier2_summary_vi: report?.tier2?.summaryVi,
    tam_dinh_note_vi: report?.tier2?.layers?.[0]?.detail,
    ngu_nhac_note_vi: report?.tier2?.nguNhacNoteVi,
    palm_shape_label: report?.palmLabel,
    fingerprint_tendency_label: report?.fpLabel,
    tier3_habits: report?.tier3?.habits,
    nhan_tuong_6d: raw6d,
  });
  if (!safe) return null;
  localMirrorSummaryRef.value = safe;
  try {
    if (typeof window !== "undefined" && window.sessionStorage) {
      window.sessionStorage.setItem(LOCAL_MIRROR_STORAGE_KEY, JSON.stringify(safe));
      window.dispatchEvent(new CustomEvent(LOCAL_MIRROR_EVENT, { detail: safe }));
    }
  } catch {
    // Không chặn nếu trình duyệt khóa sessionStorage
  }
  return safe;
}

export function loadLocalMirrorSummary() {
  const latest = readStorage();
  localMirrorSummaryRef.value = latest;
  return latest;
}

export function clearLocalMirrorSummary() {
  localMirrorSummaryRef.value = null;
  try {
    if (typeof window !== "undefined" && window.sessionStorage) {
      window.sessionStorage.removeItem(LOCAL_MIRROR_STORAGE_KEY);
      window.dispatchEvent(new CustomEvent(LOCAL_MIRROR_EVENT, { detail: null }));
    }
  } catch {
    // Bỏ qua lỗi bộ nhớ phiên
  }
}

// Cờ mở thẳng tab "Phòng Tự Soi cục bộ" khi người dùng quay lại từ Trang Hội Tụ (chỉ giữ trong RAM tab).
let pendingOpenLocalMirror = false;

export function requestOpenLocalMirrorTab() {
  pendingOpenLocalMirror = true;
}

export function consumeOpenLocalMirrorTab() {
  if (!pendingOpenLocalMirror) return false;
  pendingOpenLocalMirror = false;
  return true;
}
