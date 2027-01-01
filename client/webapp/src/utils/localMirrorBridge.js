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

const FORBIDDEN_SNIPPET_RE = /data:image\/|data:audio\/|base64|embedding|landmark|faceprint|voiceprint|minutiae/i;
const MAX_STR = 220;

function cleanText(val) {
  if (typeof val !== "string") return "";
  const trimmed = val.replace(/\s+/g, " ").trim().slice(0, MAX_STR);
  if (FORBIDDEN_SNIPPET_RE.test(trimmed)) return "";
  return trimmed;
}

function sanitizeSummary(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const headline = cleanText(raw.tier1_headline_vi);
  const action = cleanText(raw.tier1_action_vi);
  if (!headline && !action) return null;
  const channels = Array.isArray(raw.channels_used)
    ? raw.channels_used.map(cleanText).filter(Boolean).slice(0, 4)
    : [];
  const habits = Array.isArray(raw.tier3_habits)
    ? raw.tier3_habits.map(cleanText).filter(Boolean).slice(0, 3)
    : [];
  return {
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
const pendingOpenLocalMirrorRef = ref(false);

export function requestOpenLocalMirrorTab() {
  pendingOpenLocalMirrorRef.value = true;
}

export function consumeOpenLocalMirrorTab() {
  if (!pendingOpenLocalMirrorRef.value) return false;
  pendingOpenLocalMirrorRef.value = false;
  return true;
}
