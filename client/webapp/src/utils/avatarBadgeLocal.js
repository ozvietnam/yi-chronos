/**
 * avatarBadgeLocal.js — Huy hiệu mini Avatar 3D Ngũ Hành lưu thuần cục bộ trên thiết bị.
 *
 * Quy tắc an toàn (decisions/0066 + 0067):
 * - 0 byte ảnh/âm thanh/sinh trắc gửi lên máy chủ (không gọi fetch/API).
 * - Tách riêng khóa theo tài khoản + hồ sơ: yi_avatar_badge_v1:<userId>:<personId>.
 * - Chỉ lưu object nhỏ an toàn { element, titleVi?, updatedAt? } trong localStorage.
 * - Bảng 5 chất liệu Ngũ Hành chuẩn, không dùng sắc tím AI.
 */

export const AVATAR_BADGE_PREFIX = "yi_avatar_badge_v1";
export const AVATAR_BADGE_EVENT = "yi:avatar-badge-updated";

const MAX_BADGE_JSON_BYTES = 512;
const MAX_TITLE_LEN = 60;
const MAX_UPDATED_AT_LEN = 40;
const DANGEROUS_KEYS = new Set(["__proto__", "constructor", "prototype"]);
const FORBIDDEN_MEDIA_RE =
  /data:image|data:audio|base64|embedding|landmark|faceprint|voiceprint|minutiae/i;
const ISO_TS_RE = /^\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]{5,24}Z?)?$/;

export const AVATAR_ELEMENT_PALETTE = Object.freeze({
  kim: Object.freeze({
    element: "kim",
    han: "金",
    label: "Kim",
    material: "Bạch Ngọc Ánh Bạc",
    primary: "#E2E8F0",
    accent: "#94A3B8",
    text: "#0F172A",
    border: "#CBD5E1",
  }),
  moc: Object.freeze({
    element: "moc",
    han: "木",
    label: "Mộc",
    material: "Phỉ Thúy Xanh Ngọc",
    primary: "#059669",
    accent: "#34D399",
    text: "#022C22",
    border: "#34D399",
  }),
  thuy: Object.freeze({
    element: "thuy",
    han: "水",
    label: "Thủy",
    material: "Lưu Ly Xanh Thẫm",
    primary: "#0F4C81",
    accent: "#38BDF8",
    text: "#F8FAFC",
    border: "#38BDF8",
  }),
  hoa: Object.freeze({
    element: "hoa",
    han: "火",
    label: "Hỏa",
    material: "Đồng Cổ Ánh Vàng Ấm",
    primary: "#B45309",
    accent: "#F59E0B",
    text: "#FFFBEB",
    border: "#F59E0B",
  }),
  tho: Object.freeze({
    element: "tho",
    han: "土",
    label: "Thổ",
    material: "Hoàng Ngọc Trầm Mặc",
    primary: "#A16207",
    accent: "#EAB308",
    text: "#FEFCE8",
    border: "#EAB308",
  }),
});

export function buildAvatarBadgeStorageKey(userId, personId) {
  if (userId === null || userId === undefined || personId === null || personId === undefined) {
    return null;
  }
  const uid = String(userId).trim();
  const pid = String(personId).trim();
  if (!uid || !pid) return null;
  return `${AVATAR_BADGE_PREFIX}:${encodeURIComponent(uid)}:${encodeURIComponent(pid)}`;
}

function getLocalStorageSafe() {
  try {
    if (typeof window === "undefined" || !window.localStorage) return null;
    return window.localStorage;
  } catch {
    return null;
  }
}

function utf8ByteLength(str) {
  try {
    if (typeof TextEncoder !== "undefined") return new TextEncoder().encode(str).length;
  } catch {
    // fallback dưới
  }
  return str.length;
}

function sanitizeBadgePayload(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  const keys = Object.keys(raw);
  for (const k of keys) {
    if (DANGEROUS_KEYS.has(k) || FORBIDDEN_MEDIA_RE.test(k)) return null;
    const v = raw[k];
    if (typeof v === "string") {
      if (v.includes("\x00") || FORBIDDEN_MEDIA_RE.test(v)) return null;
    }
  }
  if (
    Object.prototype.hasOwnProperty.call(raw, "__proto__") ||
    Object.prototype.hasOwnProperty.call(raw, "constructor") ||
    Object.prototype.hasOwnProperty.call(raw, "prototype")
  ) {
    return null;
  }

  if (typeof raw.element !== "string") return null;
  const element = raw.element.normalize("NFC").trim().toLowerCase();
  if (!Object.prototype.hasOwnProperty.call(AVATAR_ELEMENT_PALETTE, element)) return null;

  const clean = { element };

  if (raw.titleVi !== undefined && raw.titleVi !== null) {
    if (typeof raw.titleVi !== "string") return null;
    const titleVi = raw.titleVi.normalize("NFC").replace(/\s+/g, " ").trim();
    if (titleVi.length > MAX_TITLE_LEN) return null;
    if (titleVi) clean.titleVi = titleVi;
  }

  if (raw.updatedAt !== undefined && raw.updatedAt !== null) {
    if (typeof raw.updatedAt !== "string") return null;
    const updatedAt = raw.updatedAt.normalize("NFC").trim();
    if (updatedAt) {
      if (updatedAt.length > MAX_UPDATED_AT_LEN || !ISO_TS_RE.test(updatedAt)) return null;
      clean.updatedAt = updatedAt;
    }
  }

  if (utf8ByteLength(JSON.stringify(clean)) > MAX_BADGE_JSON_BYTES) return null;
  return clean;
}

function dispatchBadgeEvent(detail) {
  try {
    if (typeof window !== "undefined" && typeof window.dispatchEvent === "function") {
      window.dispatchEvent(new CustomEvent(AVATAR_BADGE_EVENT, { detail }));
    }
  } catch {
    // Bỏ qua nếu môi trường không có window.dispatchEvent
  }
}

export function formatAvatarBadgeLabel(badge) {
  const meta = badge && Object.prototype.hasOwnProperty.call(AVATAR_ELEMENT_PALETTE, badge.element)
    ? AVATAR_ELEMENT_PALETTE[badge.element]
    : null;
  if (!meta) return "";
  const base = `Avatar Ngũ Hành: ${meta.label} · ${meta.material}`;
  return badge.titleVi ? `${base} (${badge.titleVi})` : base;
}

export function saveLocalAvatarBadge(userId, personId, badge) {
  const key = buildAvatarBadgeStorageKey(userId, personId);
  if (!key) return null;
  const clean = sanitizeBadgePayload(badge);
  if (!clean) return null;
  if (!clean.updatedAt) {
    clean.updatedAt = new Date().toISOString();
  }
  const serialized = JSON.stringify(clean);
  if (utf8ByteLength(serialized) > MAX_BADGE_JSON_BYTES) return null;

  const storage = getLocalStorageSafe();
  if (!storage) return null;
  try {
    storage.setItem(key, serialized);
  } catch {
    return null;
  }
  dispatchBadgeEvent({ key, userId: String(userId).trim(), personId: String(personId).trim(), badge: clean });
  return clean;
}

export function loadLocalAvatarBadge(userId, personId) {
  const key = buildAvatarBadgeStorageKey(userId, personId);
  if (!key) return null;
  const storage = getLocalStorageSafe();
  if (!storage) return null;
  try {
    const rawStr = storage.getItem(key);
    if (!rawStr) return null;
    if (
      rawStr.length > MAX_BADGE_JSON_BYTES ||
      FORBIDDEN_MEDIA_RE.test(rawStr) ||
      utf8ByteLength(rawStr) > MAX_BADGE_JSON_BYTES
    ) {
      return null;
    }
    return sanitizeBadgePayload(JSON.parse(rawStr));
  } catch {
    return null;
  }
}

export function clearLocalAvatarBadge(userId, personId) {
  const key = buildAvatarBadgeStorageKey(userId, personId);
  if (!key) return false;
  const storage = getLocalStorageSafe();
  if (!storage) return false;
  try {
    storage.removeItem(key);
  } catch {
    return false;
  }
  dispatchBadgeEvent({ key, userId: String(userId).trim(), personId: String(personId).trim(), badge: null });
  return true;
}
