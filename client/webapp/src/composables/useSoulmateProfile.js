/**
 * Hồ sơ Bạn Tri Kỷ Sống 9 Tầng (ADR-0061).
 *
 * Mục tiêu:
 * - Gợi mở từng tầng còn khuyết (mỗi lần đúng 1 câu hỏi nhỏ kèm lợi lạc cụ thể).
 * - Whitelist + chuẩn hóa NFC + chặn `__proto__` / key lạ / media sinh trắc ở Tầng 8.
 * - Khi đã đăng nhập & có `personId`, gửi `PATCH /api/auth/my/persons/{id}/layer`.
 *   Nếu máy chủ trả `404`/`405` (route chưa gộp) hoặc khách vãng lai, tự lưu an toàn
 *   vào `localStorage` để trải nghiệm không đứt quãng.
 * - Tự lấy tóm tắt Thần Số Học từ `POST /api/than-so/cast` khi lưu họ tên khai sinh,
 *   xử lý êm lỗi `429` và mất mạng.
 */
import { computed, reactive, toValue, watch } from "vue";
import { sanitizeAwakeningMark } from "../utils/tietKhiAwakening0063.js";

export const STORAGE_PREFIX = "yi_soulmate_layers_v1:";
export const POSTPONED_PREFIX = "yi_soulmate_postponed_v1:";
export const LAYER8_SCHEMA = "nt-layer8-v1";

const SAFE_ID_RE = /^[A-Za-z0-9_-]{1,80}$/;
const ISO_DATE_RE = /^\d{4}-\d{2}-\d{2}$/;
const ISO_TS_RE = /^\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]{5,24}Z?)?$/;
const UNICODE_LETTER_RE = /\p{L}/u;
const FORBIDDEN_MEDIA_RE =
  /data:image|data:audio|base64|embedding|landmark|faceprint|voiceprint|minutiae/i;
const DANGEROUS_KEYS = new Set(["__proto__", "constructor", "prototype"]);
const MAX_LAYER_JSON_BYTES = 4096;

export const CAREER_ROLES = Object.freeze([
  Object.freeze({ id: "chu_dn", label: "Chủ DN / Tự kinh doanh" }),
  Object.freeze({ id: "quan_ly", label: "Quản lý / Điều hành" }),
  Object.freeze({ id: "chuyen_gia", label: "Chuyên gia / Kỹ thuật" }),
  Object.freeze({ id: "nhan_vien", label: "Nhân viên văn phòng" }),
  Object.freeze({ id: "sinh_vien", label: "Sinh viên / Chuyển nghề" }),
  Object.freeze({ id: "tu_do", label: "Tự do / Nội trợ" }),
]);

export const CAREER_INDUSTRIES = Object.freeze([
  Object.freeze({
    id: "thuong_mai_xnk",
    label: "Thương mại – XNK",
    elementHint: "Mộc · Thủy (lưu thông, kết nối)",
  }),
  Object.freeze({
    id: "tai_chinh_bds",
    label: "Tài chính – BĐS",
    elementHint: "Kim · Thổ (tích lũy, giữ nền)",
  }),
  Object.freeze({
    id: "cong_nghe_sx",
    label: "Công nghệ – Sản xuất",
    elementHint: "Hỏa · Kim (tạo tác, vận hành)",
  }),
  Object.freeze({
    id: "y_duoc_giao_duc",
    label: "Y dược – Giáo dục",
    elementHint: "Mộc · Thủy (nuôi dưỡng, soi đường)",
  }),
  Object.freeze({
    id: "nghe_thuat_tt",
    label: "Nghệ thuật – Truyền thông",
    elementHint: "Hỏa · Mộc (cảm hứng, lan tỏa)",
  }),
  Object.freeze({
    id: "dich_vu_doi_song",
    label: "Dịch vụ – Đời sống",
    elementHint: "Thổ · Thủy (chăm sóc, đồng hành)",
  }),
]);

export const ACTIVE_DILEMMAS = Object.freeze([
  Object.freeze({ id: "ky_hop_dong", label: "Ký hợp đồng" }),
  Object.freeze({ id: "hun_von", label: "Hùn vốn / Cộng tác" }),
  Object.freeze({ id: "doi_viec", label: "Đổi việc / Rẽ hướng" }),
  Object.freeze({ id: "mua_nha", label: "Mua nhà / Chuyển chỗ" }),
  Object.freeze({ id: "tinh_cam", label: "Chuyện tình cảm" }),
  Object.freeze({ id: "can_pin", label: "Đang cạn pin / Cần nghỉ" }),
]);

export const SOULMATE_RINGS = Object.freeze([
  Object.freeze({
    id: "identity_birth",
    order: 1,
    shortTitle: "Ngày giờ sinh",
    title: "Hạt nhân tiên thiên",
    prompt: "Bổ sung giới tính và ngày giờ sinh để lập nền lá số",
    benefit: "dựng đúng khung Tử Vi, Bát Tự và nhịp tuổi phù hợp với bạn.",
    fieldType: "identity_birth",
  }),
  Object.freeze({
    id: "full_name",
    order: 2,
    shortTitle: "Họ tên",
    title: "Họ tên đầy đủ & Tên thường gọi",
    prompt: "Bạn muốn thêm họ tên khai sinh (và tên thường gọi nếu có) không?",
    benefit: "tính ngay chỉ số tên và xem độ hòa hợp với nhịp năm 2027.",
    fieldType: "full_name",
  }),
  Object.freeze({
    id: "location",
    order: 3,
    shortTitle: "Nơi sinh sống",
    title: "Nơi sinh & nơi đang sinh sống",
    prompt: "Bạn sinh ra và hiện đang sống ở tỉnh/thành nào?",
    benefit: "chỉnh sát giờ Mặt Trời thật và gợi mở hướng sinh hoạt phù hợp.",
    fieldType: "location",
  }),
  Object.freeze({
    id: "career",
    order: 4,
    shortTitle: "Công việc",
    title: "Vị thế & nhóm ngành nghề",
    prompt: "Công việc hiện tại của bạn gần với vai trò và ngành nào nhất?",
    benefit: "đổi lời đọc sang ngôn ngữ đời thường sát đúng hoàn cảnh làm việc của bạn.",
    fieldType: "career",
  }),
  Object.freeze({
    id: "dilemma",
    order: 5,
    shortTitle: "Điều trăn trở",
    title: "Quyết định hoặc nỗi bận tâm hiện tại",
    prompt: "Lúc này điều gì khiến bạn suy nghĩ nhiều nhất?",
    benefit: "lọc ngay góc nhìn sát sườn để bạn bình tĩnh cân nhắc trước bước ngoặt.",
    fieldType: "dilemma",
  }),
  Object.freeze({
    id: "calibration",
    order: 6,
    shortTitle: "Kiểm chứng",
    title: "Dấu mốc ứng nghiệm",
    prompt: "Phần đọc vừa rồi giống với trải nghiệm của bạn tới đâu?",
    benefit: "giúp hệ thống nhớ mạch ứng thật và giữ cách diễn đạt ngày càng vừa vặn.",
    fieldType: "calibration",
  }),
  Object.freeze({
    id: "circle",
    order: 7,
    shortTitle: "Người thương",
    title: "Mạng lưới người thương & cộng sự",
    prompt: "Bạn có muốn ghi chú một người thân hay cộng sự thường đồng hành không?",
    benefit: "mở góc đối chiếu nhẹ nhàng cách phối hợp giữa hai nhịp tính cách.",
    fieldType: "circle",
  }),
  Object.freeze({
    id: "body_mirror",
    order: 8,
    shortTitle: "Nhịp năng lượng",
    title: "Sắc diện, giấc ngủ & năng lượng hôm nay",
    prompt: "Đêm qua bạn ngủ ra sao và sức bền hôm nay thế nào?",
    benefit: "ghép nhịp sinh học hôm nay với lá số để nhắc hồi sức khi đang hao pin (không lưu ảnh).",
    fieldType: "body_mirror",
  }),
  Object.freeze({
    id: "journal",
    order: 9,
    shortTitle: "Nhật ký",
    title: "Không gian sống & Nhật ký tỉnh thức",
    prompt: "Ghi lại một dòng ngắn để lần sau quay lại mạch chuyện còn nối tiếp",
    benefit: "lưu giữ những điều bạn nhận ra khi đứng giữa các lựa chọn quan trọng.",
    fieldType: "journal",
  }),
]);

const RING_MAP = new Map(SOULMATE_RINGS.map((r) => [r.id, r]));
const ROLE_ID_SET = new Set(CAREER_ROLES.map((r) => r.id));
const INDUSTRY_ID_SET = new Set(CAREER_INDUSTRIES.map((i) => i.id));
const DILEMMA_ID_SET = new Set(ACTIVE_DILEMMAS.map((d) => d.id));
const CONCERN_ID_SET = new Set([
  "mo_rong_lam_an",
  "doi_viec",
  "giu_an_toan_tien",
  "go_khuc_mac_tinh_cam",
  "huong_di_con_cai",
  "hoi_phuc_nang_luong",
  // 5 chip Mối bận tâm số 1 từ KhayMotCham / useLifeStageGenderLens (decisions/0064)
  "su_nghiep",
  "tien_bac",
  "tinh_cam",
  "suc_khoe",
  "quyet_dinh",
]);
const RELATION_ID_SET = new Set(["nguoi_thuong", "gia_dinh", "cong_su", "ban_be"]);
const CALIBRATION_OUTCOMES = new Set(["dung", "chua_khop"]);
const LAYER8_SLEEP_SET = new Set(["", "lt6", "h6_7", "gte7"]);
const LAYER8_ENERGY_SET = new Set(["", "low", "mid", "high"]);
const LAYER8_STATUS_SET = new Set([
  "chua_ghi",
  "hao_pin_lech_nhip",
  "can_hoi_suc",
  "can_nhac",
  "nap_day",
]);

export const LAYER8_MAX_HISTORY = 12;
const LAYER8_MAX_SOLAR_TERM_LEN = 40;
export const LAYER8_HISTORY_PCT_KEYS = Object.freeze([
  "an_duong_bright_pct",
  "gaze_calm_pct",
  "muscle_relax_pct",
  "smile_warmth_pct",
  "battery_pct",
  "eye_shen_dinh_quang_pct",
  "eye_shen_thanh_minh_pct",
]);
const LAYER8_HISTORY_PCT_SET = new Set(LAYER8_HISTORY_PCT_KEYS);
export const LAYER8_HISTORY_ALLOWED_KEYS = Object.freeze([
  "date",
  "solar_term",
  "avatar_element",
  "input_mode",
  ...LAYER8_HISTORY_PCT_KEYS,
]);
const LAYER8_HISTORY_ALLOWED_SET = new Set(LAYER8_HISTORY_ALLOWED_KEYS);
const LAYER8_AVATAR_ELEMENT_SET = new Set(["", "kim", "moc", "thuy", "hoa", "tho"]);
const LAYER8_INPUT_MODE_SET = new Set(["", "single_image_static", "multi_frame_dynamic"]);

const LAYER8_ALLOWED_KEYS = Object.freeze([
  "schema",
  "sleep_band",
  "energy_level",
  "mirror_present",
  "battery_status",
  "battery_pct",
  "updated_at",
  "history",
]);

const LAYER_WHITELIST = Object.freeze({
  identity_birth: new Set(["gender", "birth_date", "birth_hour", "birth_datetime_local"]),
  full_name: new Set(["full_birth_name", "current_name"]),
  location: new Set(["birth_place", "living_city"]),
  career: new Set(["role", "industry"]),
  dilemma: new Set(["active_dilemma", "concern", "deadline_hint"]),
  calibration: new Set(["outcome", "note", "answered_cards"]),
  circle: new Set(["label", "relation", "count"]),
  body_mirror: new Set(LAYER8_ALLOWED_KEYS),
  journal: new Set(["note", "living_space_note", "awakening", "season_opt_in", "updated_at"]),
});

// Bộ nhớ reactive dùng chung theo phạm vi hồ sơ (personId hoặc "guest")
const layersByScope = reactive({});
const serverConfirmedByScope = reactive({});
const postponedByScope = reactive({});

function isPlainObject(val) {
  return Boolean(val) && typeof val === "object" && !Array.isArray(val);
}

function resolveSafePersonId(raw) {
  const s = String(raw ?? "").trim();
  if (!s || s.includes("..") || !SAFE_ID_RE.test(s)) return "";
  return s;
}

function resolveScopeInfo({ isLoggedIn = false, userId = "", personId = "" } = {}) {
  if (isLoggedIn) {
    const safeUserId = resolveSafePersonId(userId);
    const safePersonId = resolveSafePersonId(personId);
    if (safeUserId && safePersonId) {
      return { scope: `user:${safeUserId}:${safePersonId}`, persistLocal: true };
    }
    return {
      scope: `mem:${safeUserId || "anon"}:${safePersonId || "none"}`,
      persistLocal: false,
    };
  }
  return { scope: "guest", persistLocal: true };
}

function utf8ByteLength(str) {
  if (typeof TextEncoder !== "undefined") {
    return new TextEncoder().encode(str).length;
  }
  return str.length;
}

function sanitizeText(raw, maxLen, { multiline = false } = {}) {
  if (typeof raw !== "string") return "";
  const nfc = raw.normalize("NFC");
  if (multiline) {
    return nfc
      .replace(/\r\n?/g, "\n")
      .replace(/\n{3,}/g, "\n\n")
      .trim()
      .slice(0, maxLen);
  }
  return nfc.replace(/\s+/g, " ").trim().slice(0, maxLen);
}

function isValidIsoDate(raw) {
  const s = String(raw ?? "").trim();
  if (!ISO_DATE_RE.test(s)) return false;
  const [y, m, d] = s.split("-").map(Number);
  if (y < 1900 || y > 2100 || m < 1 || m > 12 || d < 1 || d > 31) return false;
  const check = new Date(Date.UTC(y, m - 1, d));
  return (
    check.getUTCFullYear() === y &&
    check.getUTCMonth() === m - 1 &&
    check.getUTCDate() === d
  );
}

function sanitizeTimestamp(raw) {
  if (typeof raw !== "string") return "";
  const trimmed = raw.trim();
  if (!trimmed || trimmed.length > 40) return "";
  if (!ISO_TS_RE.test(trimmed)) return "";
  return Number.isFinite(Date.parse(trimmed)) ? trimmed : "";
}

function normalizeGenderInput(raw) {
  const s = sanitizeText(raw, 20).toLowerCase();
  if (s === "nam" || s === "male" || s === "m") return "nam";
  if (s === "nữ" || s === "nu" || s === "female" || s === "f") return "nữ";
  return "";
}

function hasForbiddenMediaValue(val, seen = new WeakSet()) {
  if (typeof val === "string") return FORBIDDEN_MEDIA_RE.test(val);
  if (!val || typeof val !== "object") return false;
  if (seen.has(val)) return false;
  seen.add(val);
  if (Array.isArray(val)) return val.some((item) => hasForbiddenMediaValue(item, seen));
  return Object.keys(val).some((k) => {
    if (DANGEROUS_KEYS.has(k)) return false;
    if (FORBIDDEN_MEDIA_RE.test(k)) return true;
    return hasForbiddenMediaValue(val[k], seen);
  });
}

function isStrictHistoryDate(raw) {
  if (typeof raw !== "string") return false;
  const valNorm = raw.normalize("NFC");
  if (valNorm.length !== 10 || !ISO_DATE_RE.test(valNorm)) return false;
  const [y, m, d] = valNorm.split("-").map(Number);
  if (y < 1 || y > 9999 || m < 1 || m > 12 || d < 1 || d > 31) return false;
  const check = new Date(0);
  check.setUTCFullYear(y, m - 1, d);
  check.setUTCHours(0, 0, 0, 0);
  return (
    check.getUTCFullYear() === y &&
    check.getUTCMonth() === m - 1 &&
    check.getUTCDate() === d
  );
}

function sanitizeLayer8HistoryItem(item) {
  if (!isPlainObject(item)) {
    return { ok: false, error: "invalid_history_item", data: null };
  }
  const normalized = {};
  for (const k of Object.keys(item)) {
    if (!k || k.includes("\x00") || k !== k.trim()) {
      return { ok: false, error: "invalid_history_key", data: null };
    }
    const kNorm = k.normalize("NFC");
    if (kNorm !== kNorm.trim() || DANGEROUS_KEYS.has(k) || DANGEROUS_KEYS.has(kNorm)) {
      return { ok: false, error: "invalid_history_key", data: null };
    }
    if (FORBIDDEN_MEDIA_RE.test(kNorm)) {
      return { ok: false, error: "forbidden_media", data: null };
    }
    if (!LAYER8_HISTORY_ALLOWED_SET.has(kNorm)) {
      return { ok: false, error: "invalid_history_key", data: null };
    }
    const v = item[k];
    if (typeof v === "string") {
      if (v.includes("\x00")) {
        return { ok: false, error: "invalid_history_value", data: null };
      }
      if (FORBIDDEN_MEDIA_RE.test(v)) {
        return { ok: false, error: "forbidden_media", data: null };
      }
    }
    normalized[kNorm] = v;
  }

  const cleanItem = {};
  if (Object.prototype.hasOwnProperty.call(normalized, "date")) {
    const val = normalized.date;
    if (!isStrictHistoryDate(val)) {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    cleanItem.date = val.normalize("NFC");
  }

  if (Object.prototype.hasOwnProperty.call(normalized, "solar_term")) {
    const val = normalized.solar_term;
    if (typeof val !== "string") {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    const valNorm = val.normalize("NFC").trim();
    if (valNorm.length > LAYER8_MAX_SOLAR_TERM_LEN) {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    cleanItem.solar_term = valNorm;
  }

  for (const pctKey of LAYER8_HISTORY_PCT_SET) {
    if (!Object.prototype.hasOwnProperty.call(normalized, pctKey)) continue;
    const val = normalized[pctKey];
    if (val === null) {
      cleanItem[pctKey] = null;
    } else if (
      typeof val !== "number" ||
      !Number.isFinite(val) ||
      val < 0 ||
      val > 100
    ) {
      return { ok: false, error: "invalid_history_value", data: null };
    } else {
      cleanItem[pctKey] = Math.round(val);
    }
  }

  if (Object.prototype.hasOwnProperty.call(normalized, "avatar_element")) {
    const val = normalized.avatar_element;
    if (typeof val !== "string") {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    const valNorm = val.normalize("NFC").trim().toLowerCase();
    if (!LAYER8_AVATAR_ELEMENT_SET.has(valNorm)) {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    cleanItem.avatar_element = valNorm;
  }

  if (Object.prototype.hasOwnProperty.call(normalized, "input_mode")) {
    const val = normalized.input_mode;
    if (typeof val !== "string") {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    const valNorm = val.normalize("NFC").trim().toLowerCase();
    if (!LAYER8_INPUT_MODE_SET.has(valNorm)) {
      return { ok: false, error: "invalid_history_value", data: null };
    }
    cleanItem.input_mode = valNorm;
  }

  const hasContent = Object.values(cleanItem).some((v) => v !== null && v !== "");
  if (!hasContent) {
    return { ok: false, error: "invalid_history_item", data: null };
  }
  return { ok: true, error: "", data: cleanItem };
}

function sanitizeLayer8History(rawHistory) {
  if (!Array.isArray(rawHistory)) {
    return { ok: false, error: "invalid_history", data: null };
  }
  if (rawHistory.length > LAYER8_MAX_HISTORY) {
    return { ok: false, error: "history_too_long", data: null };
  }
  try {
    if (utf8ByteLength(JSON.stringify(rawHistory)) > MAX_LAYER_JSON_BYTES) {
      return { ok: false, error: "payload_too_large", data: null };
    }
  } catch {
    return { ok: false, error: "invalid_history", data: null };
  }
  const cleanList = [];
  for (const item of rawHistory) {
    const res = sanitizeLayer8HistoryItem(item);
    if (!res.ok) return res;
    cleanList.push(res.data);
  }
  return { ok: true, error: "", data: cleanList };
}

function hasEnoughContent(ringId, clean) {
  if (!isPlainObject(clean)) return false;
  switch (ringId) {
    case "identity_birth":
      return Boolean(clean.birth_date || clean.birth_datetime_local);
    case "full_name":
      return Boolean(clean.full_birth_name);
    case "location":
      return Boolean(clean.birth_place || clean.living_city);
    case "career":
      return Boolean(clean.role || clean.industry);
    case "dilemma":
      return Boolean(clean.active_dilemma || clean.concern);
    case "calibration":
      return Boolean(
        clean.outcome ||
        (isPlainObject(clean.answered_cards) && Object.keys(clean.answered_cards).length > 0),
      );
    case "circle":
      return Boolean(clean.label || clean.relation || (typeof clean.count === "number" && clean.count > 0));
    case "body_mirror":
      return (
        clean.schema === LAYER8_SCHEMA &&
        Boolean(
          clean.sleep_band ||
          clean.energy_level ||
          clean.mirror_present ||
          (Array.isArray(clean.history) && clean.history.length > 0),
        )
      );
    case "journal":
      return Boolean(clean.note || clean.living_space_note || clean.awakening);
    default:
      return false;
  }
}

export function sanitizeLayerPayload(ringId, rawPayload) {
  if (!RING_MAP.has(ringId)) {
    return { ok: false, error: "unknown_layer", data: null };
  }
  if (!isPlainObject(rawPayload)) {
    return { ok: false, error: "invalid_payload", data: null };
  }

  const allowed = LAYER_WHITELIST[ringId];
  const ownKeys = Object.keys(rawPayload);

  if (ringId === "body_mirror") {
    for (const k of ownKeys) {
      if (DANGEROUS_KEYS.has(k)) continue;
      if (FORBIDDEN_MEDIA_RE.test(k) || hasForbiddenMediaValue(rawPayload[k])) {
        return { ok: false, error: "forbidden_media", data: null };
      }
    }
    if (rawPayload.schema !== undefined && rawPayload.schema !== LAYER8_SCHEMA) {
      return { ok: false, error: "invalid_layer8_schema", data: null };
    }
    const sleep = sanitizeText(String(rawPayload.sleep_band ?? ""), 16);
    const energy = sanitizeText(String(rawPayload.energy_level ?? ""), 16);
    const status = sanitizeText(String(rawPayload.battery_status ?? "chua_ghi"), 32) || "chua_ghi";
    const pctRaw = rawPayload.battery_pct;
    let pct = null;
    if (pctRaw !== null && pctRaw !== undefined && pctRaw !== "") {
      const n = Number(pctRaw);
      if (Number.isFinite(n)) pct = Math.max(0, Math.min(100, Math.round(n)));
    }
    const updatedAt = sanitizeTimestamp(rawPayload.updated_at) || new Date().toISOString();
    const clean = {
      schema: LAYER8_SCHEMA,
      sleep_band: LAYER8_SLEEP_SET.has(sleep) ? sleep : "",
      energy_level: LAYER8_ENERGY_SET.has(energy) ? energy : "",
      mirror_present: Boolean(rawPayload.mirror_present),
      battery_status: LAYER8_STATUS_SET.has(status) ? status : "chua_ghi",
      battery_pct: pct,
      updated_at: updatedAt,
    };
    const hasHistory =
      Object.prototype.hasOwnProperty.call(rawPayload, "history") &&
      rawPayload.history !== undefined;
    if (hasHistory) {
      const histRes = sanitizeLayer8History(rawPayload.history);
      if (!histRes.ok) {
        return { ok: false, error: histRes.error, data: null };
      }
      clean.history = histRes.data;
    }
    let layer8Bytes = 0;
    try {
      layer8Bytes = utf8ByteLength(JSON.stringify(clean));
    } catch {
      return { ok: false, error: "invalid_payload", data: null };
    }
    if (layer8Bytes > MAX_LAYER_JSON_BYTES) {
      return { ok: false, error: "payload_too_large", data: null };
    }
    if (!hasEnoughContent("body_mirror", clean)) {
      return { ok: false, error: "empty_payload", data: null };
    }
    return { ok: true, error: "", data: clean };
  }

  const clean = {};
  for (const key of ownKeys) {
    if (DANGEROUS_KEYS.has(key) || !allowed.has(key)) continue;
    const val = rawPayload[key];

    if (ringId === "identity_birth") {
      if (key === "gender") {
        const g = normalizeGenderInput(val);
        if (g) clean.gender = g;
      } else if (key === "birth_date" && isValidIsoDate(val)) {
        clean.birth_date = String(val).trim();
      } else if (key === "birth_hour") {
        const h = sanitizeText(String(val ?? ""), 12);
        if (h) clean.birth_hour = h;
      } else if (key === "birth_datetime_local") {
        const dt = sanitizeText(String(val ?? ""), 25);
        if (dt && isValidIsoDate(dt.slice(0, 10))) clean.birth_datetime_local = dt;
      }
    } else if (ringId === "full_name") {
      if (key === "full_birth_name") {
        const name = sanitizeText(val, 120);
        if (name.length >= 2 && UNICODE_LETTER_RE.test(name)) {
          clean.full_birth_name = name;
        }
      } else if (key === "current_name") {
        const cur = sanitizeText(val, 120);
        if (cur) clean.current_name = cur;
      }
    } else if (ringId === "location") {
      if (key === "birth_place" || key === "living_city") {
        const place = sanitizeText(val, 100);
        if (place) clean[key] = place;
      }
    } else if (ringId === "career") {
      if (key === "role") {
        const r = sanitizeText(String(val ?? ""), 40);
        if (ROLE_ID_SET.has(r)) clean.role = r;
      } else if (key === "industry") {
        const ind = sanitizeText(String(val ?? ""), 40);
        if (INDUSTRY_ID_SET.has(ind)) clean.industry = ind;
      }
    } else if (ringId === "dilemma") {
      if (key === "active_dilemma") {
        const d = sanitizeText(String(val ?? ""), 40);
        if (DILEMMA_ID_SET.has(d)) clean.active_dilemma = d;
      } else if (key === "concern") {
        const c = sanitizeText(String(val ?? ""), 40);
        if (CONCERN_ID_SET.has(c)) clean.concern = c;
      } else if (key === "deadline_hint") {
        const hint = sanitizeText(val, 60);
        if (hint) clean.deadline_hint = hint;
      }
    } else if (ringId === "calibration") {
      if (key === "outcome") {
        const out = sanitizeText(String(val ?? ""), 24);
        if (CALIBRATION_OUTCOMES.has(out)) clean.outcome = out;
      } else if (key === "note") {
        const note = sanitizeText(val, 240);
        if (note) clean.note = note;
      } else if (key === "answered_cards" && isPlainObject(val)) {
        const cards = {};
        for (const [ck, cv] of Object.entries(val)) {
          if (Object.keys(cards).length >= 16) break;
          if (DANGEROUS_KEYS.has(ck) || !/^[a-z0-9_]{1,40}$/.test(ck)) continue;
          if (cv === "dung" || cv === "khac") cards[ck] = cv;
        }
        if (Object.keys(cards).length > 0) clean.answered_cards = cards;
      }
    } else if (ringId === "circle") {
      if (key === "label") {
        const lbl = sanitizeText(val, 80);
        if (lbl) clean.label = lbl;
      } else if (key === "relation") {
        const rel = sanitizeText(String(val ?? ""), 32);
        if (RELATION_ID_SET.has(rel)) clean.relation = rel;
      } else if (key === "count") {
        const n = Number(val);
        if (Number.isInteger(n) && n >= 0 && n <= 50) clean.count = n;
      }
    } else if (ringId === "journal") {
      if (key === "note") {
        const note = sanitizeText(val, 500, { multiline: true });
        if (note) clean.note = note;
      } else if (key === "living_space_note") {
        const space = sanitizeText(val, 200);
        if (space) clean.living_space_note = space;
      } else if (key === "awakening") {
        const mark = sanitizeAwakeningMark(val);
        if (mark) clean.awakening = mark;
      } else if (key === "season_opt_in") {
        if (typeof val === "boolean") clean.season_opt_in = val;
      } else if (key === "updated_at") {
        const ts = sanitizeTimestamp(val);
        if (ts) clean.updated_at = ts;
      }
    }
  }

  if (ringId === "journal" && Object.keys(clean).length > 0 && !clean.updated_at) {
    clean.updated_at = new Date().toISOString();
  }

  let serializedLen = 0;
  try {
    serializedLen = utf8ByteLength(JSON.stringify(clean));
  } catch {
    return { ok: false, error: "invalid_payload", data: null };
  }
  if (serializedLen > MAX_LAYER_JSON_BYTES) {
    return { ok: false, error: "payload_too_large", data: null };
  }
  const allowsJournalOptInOnly = ringId === "journal" && clean.season_opt_in === true;
  if (!allowsJournalOptInOnly && !hasEnoughContent(ringId, clean)) {
    return { ok: false, error: "empty_payload", data: null };
  }
  return { ok: true, error: "", data: clean };
}

function readLocalLayers(scope) {
  if (typeof window === "undefined") return {};
  try {
    const raw = window.localStorage.getItem(`${STORAGE_PREFIX}${scope}`);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    if (!isPlainObject(parsed)) return {};
    const out = {};
    for (const key of Object.keys(parsed)) {
      if (DANGEROUS_KEYS.has(key) || !RING_MAP.has(key)) continue;
      const res = sanitizeLayerPayload(key, parsed[key]);
      if (res.ok) out[key] = res.data;
    }
    return out;
  } catch {
    return {};
  }
}

function writeLocalLayers(scope, dataMap) {
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(`${STORAGE_PREFIX}${scope}`, JSON.stringify(dataMap));
  } catch {
    /* localStorage bị khóa hoặc đầy — giữ trạng thái trên bộ nhớ */
  }
}

function readPostponed(scope) {
  if (typeof window === "undefined") return [];
  try {
    const raw = window.sessionStorage.getItem(`${POSTPONED_PREFIX}${scope}`);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    return parsed.filter((id) => typeof id === "string" && RING_MAP.has(id));
  } catch {
    return [];
  }
}

function writePostponed(scope, ids) {
  if (typeof window === "undefined") return;
  try {
    window.sessionStorage.setItem(`${POSTPONED_PREFIX}${scope}`, JSON.stringify(ids));
  } catch {
    /* sessionStorage bị khóa — vẫn chạy mượt trong bộ nhớ */
  }
}

function hydrateScope({ scope, persistLocal }) {
  if (!layersByScope[scope]) {
    layersByScope[scope] = persistLocal ? readLocalLayers(scope) : {};
  }
  if (!postponedByScope[scope]) {
    postponedByScope[scope] = persistLocal ? readPostponed(scope) : [];
  }
}

function mergeServerAndCacheLayers(serverLayers, cacheLayers) {
  const merged = { ...serverLayers };
  if (!isPlainObject(cacheLayers)) return merged;
  for (const key of Object.keys(cacheLayers)) {
    if (DANGEROUS_KEYS.has(key) || !RING_MAP.has(key)) continue;
    const cached = cacheLayers[key];
    if (!Object.prototype.hasOwnProperty.call(serverLayers, key)) {
      merged[key] = cached;
      continue;
    }
    const server = serverLayers[key];
    const cacheTs = Date.parse(String(cached?.updated_at ?? ""));
    const serverTs = Date.parse(String(server?.updated_at ?? ""));
    if (Number.isFinite(cacheTs) && Number.isFinite(serverTs) && cacheTs > serverTs) {
      merged[key] = cached;
    }
  }
  return merged;
}

function extractLayersFromPerson(person) {
  if (!isPlainObject(person)) return {};
  const seeded = {};
  const rawJson = isPlainObject(person.layers) ? person.layers : person.layers_json;
  let parsed = null;
  if (typeof rawJson === "string" && rawJson.trim()) {
    try {
      const tmp = JSON.parse(rawJson);
      if (isPlainObject(tmp)) parsed = tmp;
    } catch {
      parsed = null;
    }
  } else if (isPlainObject(rawJson)) {
    parsed = rawJson;
  }
  if (parsed) {
    for (const key of Object.keys(parsed)) {
      if (DANGEROUS_KEYS.has(key) || !RING_MAP.has(key)) continue;
      const res = sanitizeLayerPayload(key, parsed[key]);
      if (res.ok) seeded[key] = res.data;
    }
  }
  if (!seeded.identity_birth) {
    const birthDate = String(person.birth_date || person.birth_datetime_local || "").slice(0, 10);
    if (isValidIsoDate(birthDate)) {
      const res = sanitizeLayerPayload("identity_birth", {
        gender: person.gender,
        birth_date: birthDate,
        birth_datetime_local: person.birth_datetime_local,
      });
      if (res.ok) seeded.identity_birth = res.data;
    }
  }
  const personBirthPlace = person.birth_province || person.birth_place;
  if (personBirthPlace && !seeded.location?.birth_place) {
    const mergedLoc = { ...(seeded.location || {}), birth_place: personBirthPlace };
    const res = sanitizeLayerPayload("location", mergedLoc);
    if (res.ok) seeded.location = res.data;
  }
  if (!seeded.full_name && person.full_birth_name) {
    const res = sanitizeLayerPayload("full_name", {
      full_birth_name: person.full_birth_name,
      current_name: person.current_name,
    });
    if (res.ok) seeded.full_name = res.data;
  }
  return seeded;
}

export function extractPersonalYear2027(apiData) {
  const py = apiData?.cycles?.personal_year;
  if (py && Number(py.target_year) === 2027 && Number.isFinite(Number(py.value))) {
    return Number(py.value);
  }
  const cal = apiData?.cycles?.personal_year_calendar;
  if (Array.isArray(cal)) {
    const hit = cal.find((row) => Number(row?.year) === 2027);
    if (hit && Number.isFinite(Number(hit.personal_year))) {
      return Number(hit.personal_year);
    }
  }
  return null;
}

export async function fetchNumerologySnapshot({
  fullBirthName = "",
  currentName = "",
  birthDate = "",
  targetYear = 2027,
  timeoutMs = 8000,
  fetchFn = globalThis.fetch,
} = {}) {
  const cleanName = sanitizeText(fullBirthName, 120);
  const cleanCurrent = sanitizeText(currentName, 120);
  const cleanDate = String(birthDate ?? "").trim().slice(0, 10);

  if (cleanName.length < 2 || !UNICODE_LETTER_RE.test(cleanName)) {
    return {
      ok: false,
      invalidInput: true,
      message: "Hãy nhập họ tên đầy đủ trước khi tính Thần Số Học.",
    };
  }
  if (!isValidIsoDate(cleanDate)) {
    return {
      ok: false,
      invalidInput: true,
      message: "Tên đã được lưu. Hãy bổ sung ngày sinh (ví dụ: 20/06/1994) để xem chỉ số Thần Số Học.",
    };
  }
  if (typeof fetchFn !== "function") {
    return {
      ok: false,
      networkError: true,
      message: "Chưa kết nối được dịch vụ Thần Số Học lúc này.",
    };
  }

  const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  const timer =
    controller && Number.isFinite(timeoutMs) && timeoutMs > 0
      ? setTimeout(() => controller.abort(), timeoutMs)
      : null;

  try {
    const fetchOpts = {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        name: cleanName,
        birth_date: cleanDate,
        current_name: cleanCurrent || null,
        target_year: Number.isInteger(targetYear) ? targetYear : 2027,
      }),
    };
    if (controller) fetchOpts.signal = controller.signal;
    const res = await fetchFn("/api/than-so/cast", fetchOpts);
    if (res?.status === 429) {
      return {
        ok: false,
        rateLimited: true,
        status: 429,
        message:
          "Hệ thống đang bận một nhịp. Tên của bạn đã được lưu, hãy thử xem chỉ số lại sau ít phút.",
      };
    }
    if (!res?.ok) {
      return {
        ok: false,
        status: res?.status ?? 0,
        message: "Chưa tính được Thần Số Học lúc này. Tên của bạn vẫn được lưu an toàn.",
      };
    }
    let data = null;
    try {
      data = await res.json();
    } catch {
      return {
        ok: false,
        status: res.status,
        message: "Dữ liệu Thần Số Học tạm gián đoạn. Tên của bạn vẫn được lưu an toàn.",
      };
    }
    const core = isPlainObject(data?.core) ? data.core : {};
    return {
      ok: true,
      snapshot: {
        life_path: core.life_path?.value ?? null,
        soul_urge: core.soul_urge?.value ?? null,
        personality: core.personality?.value ?? null,
        expression: core.expression?.value ?? null,
        personal_year_2027: extractPersonalYear2027(data),
      },
      message: "Đã cập nhật tóm tắt Thần Số Học từ họ tên khai sinh.",
    };
  } catch {
    return {
      ok: false,
      networkError: true,
      message: "Chưa kết nối được máy chủ Thần Số Học. Tên của bạn vẫn được lưu an toàn.",
    };
  } finally {
    if (timer !== null) clearTimeout(timer);
  }
}

function removeStorageByPrefix(storage, prefix) {
  try {
    const keys = [];
    for (let i = 0; i < storage.length; i += 1) {
      const k = storage.key(i);
      if (k && k.startsWith(prefix)) keys.push(k);
    }
    for (const k of keys) storage.removeItem(k);
  } catch {
    /* bỏ qua khi môi trường không mở bộ nhớ trình duyệt */
  }
}

export function clearSoulmateSessionState() {
  for (const key of Object.keys(layersByScope)) {
    if (key.startsWith("user:") || key.startsWith("mem:")) {
      delete layersByScope[key];
    }
  }
  for (const key of Object.keys(serverConfirmedByScope)) {
    if (key.startsWith("user:") || key.startsWith("mem:")) {
      delete serverConfirmedByScope[key];
    }
  }
  for (const key of Object.keys(postponedByScope)) {
    if (key.startsWith("user:") || key.startsWith("mem:")) {
      delete postponedByScope[key];
    }
  }
  if (typeof window !== "undefined") {
    removeStorageByPrefix(window.localStorage, `${STORAGE_PREFIX}user:`);
    removeStorageByPrefix(window.sessionStorage, `${POSTPONED_PREFIX}user:`);
  }
}

export function resetSoulmateStateForTest() {
  for (const key of Object.keys(layersByScope)) {
    delete layersByScope[key];
  }
  for (const key of Object.keys(serverConfirmedByScope)) {
    delete serverConfirmedByScope[key];
  }
  for (const key of Object.keys(postponedByScope)) {
    delete postponedByScope[key];
  }
  if (typeof window !== "undefined") {
    removeStorageByPrefix(window.localStorage, STORAGE_PREFIX);
    removeStorageByPrefix(window.sessionStorage, POSTPONED_PREFIX);
  }
}

export function useSoulmateProfile(options = {}) {
  const userIdRef = computed(() => toValue(options.userId) ?? "");
  const personIdRef = computed(
    () =>
      toValue(options.personId) ??
      toValue(options.activePerson)?.id ??
      toValue(options.activePerson)?.person_key ??
      "",
  );
  const isLoggedInRef = computed(() => Boolean(toValue(options.isLoggedIn)));
  const scopeInfoRef = computed(() =>
    resolveScopeInfo({
      isLoggedIn: isLoggedInRef.value,
      userId: userIdRef.value,
      personId: personIdRef.value,
    }),
  );

  // Chỉ nạp cache ở watcher, giữ các computed() thuần đọc (không ghi reactive trong getter)
  watch(scopeInfoRef, (info) => hydrateScope(info), { immediate: true });

  const layers = computed(() => {
    const { scope } = scopeInfoRef.value;
    const fromPerson = extractLayersFromPerson(toValue(options.activePerson));
    const confirmed = serverConfirmedByScope[scope];
    if (confirmed && isPlainObject(confirmed)) {
      const overlaid = { ...fromPerson };
      for (const key of Object.keys(confirmed)) {
        const entry = confirmed[key];
        const snap = JSON.stringify(fromPerson[key] ?? null);
        if (entry && entry.personSnap === snap) {
          overlaid[key] = entry.data;
        }
      }
      return mergeServerAndCacheLayers(overlaid, layersByScope[scope] || {});
    }
    return mergeServerAndCacheLayers(fromPerson, layersByScope[scope] || {});
  });

  const postponedIds = computed(() => {
    const { scope } = scopeInfoRef.value;
    return postponedByScope[scope] || [];
  });

  const completedRingIds = computed(() =>
    SOULMATE_RINGS.filter((r) => hasEnoughContent(r.id, layers.value[r.id])).map((r) => r.id),
  );

  const completedCount = computed(() => completedRingIds.value.length);

  const completenessPct = computed(() =>
    Math.round((completedCount.value / SOULMATE_RINGS.length) * 100),
  );

  const nextMissingRing = computed(() => {
    const doneSet = new Set(completedRingIds.value);
    const skippedSet = new Set(postponedIds.value);
    return SOULMATE_RINGS.find((r) => !doneSet.has(r.id) && !skippedSet.has(r.id)) || null;
  });

  const effectiveBirthDate = computed(() => {
    const l1 = layers.value.identity_birth;
    const raw =
      l1?.birth_date ||
      l1?.birth_datetime_local ||
      toValue(options.activePerson)?.birth_date ||
      toValue(options.activePerson)?.birth_datetime_local ||
      "";
    const candidate = String(raw).trim().slice(0, 10);
    return isValidIsoDate(candidate) ? candidate : "";
  });

  function postponeRing(ringId) {
    if (!RING_MAP.has(ringId)) return false;
    const info = scopeInfoRef.value;
    hydrateScope(info);
    const current = postponedByScope[info.scope];
    if (!current.includes(ringId)) {
      const next = [...current, ringId];
      postponedByScope[info.scope] = next;
      if (info.persistLocal) writePostponed(info.scope, next);
    }
    return true;
  }

  function unpostponeRing(ringId) {
    if (!RING_MAP.has(ringId)) return false;
    const info = scopeInfoRef.value;
    hydrateScope(info);
    const current = postponedByScope[info.scope];
    if (current.includes(ringId)) {
      const next = current.filter((id) => id !== ringId);
      postponedByScope[info.scope] = next;
      if (info.persistLocal) writePostponed(info.scope, next);
    }
    return true;
  }

  function clearPostponed() {
    const info = scopeInfoRef.value;
    hydrateScope(info);
    postponedByScope[info.scope] = [];
    if (info.persistLocal) writePostponed(info.scope, []);
  }

  function commitLocal(info, ringId, cleanPayload) {
    hydrateScope(info);
    const nextMap = { ...(layersByScope[info.scope] || {}), [ringId]: cleanPayload };
    layersByScope[info.scope] = nextMap;
    if (info.persistLocal) writeLocalLayers(info.scope, nextMap);
    if (postponedByScope[info.scope].includes(ringId)) {
      const nextPostponed = postponedByScope[info.scope].filter((id) => id !== ringId);
      postponedByScope[info.scope] = nextPostponed;
      if (info.persistLocal) writePostponed(info.scope, nextPostponed);
    }
  }

  function commitServerConfirmed(info, ringId, persistedData) {
    const fromPerson = extractLayersFromPerson(toValue(options.activePerson));
    const personSnap = JSON.stringify(fromPerson[ringId] ?? null);
    serverConfirmedByScope[info.scope] = {
      ...(serverConfirmedByScope[info.scope] || {}),
      [ringId]: { personSnap, data: persistedData },
    };
    commitLocal(info, ringId, persistedData);
  }

  async function saveLayer(ringId, payload, callOptions = {}) {
    const sanitized = sanitizeLayerPayload(ringId, payload);
    if (!sanitized.ok) {
      return { ok: false, persisted: "none", error: sanitized.error, layer: ringId };
    }
    const cleanPayload = sanitized.data;
    const useLoggedIn =
      callOptions.isLoggedIn !== undefined ? Boolean(callOptions.isLoggedIn) : isLoggedInRef.value;
    const rawUserId = callOptions.userId !== undefined ? callOptions.userId : userIdRef.value;
    const rawPersonId = callOptions.personId !== undefined ? callOptions.personId : personIdRef.value;
    const safePersonId = resolveSafePersonId(rawPersonId);
    const info = resolveScopeInfo({
      isLoggedIn: useLoggedIn,
      userId: rawUserId,
      personId: safePersonId,
    });
    const fn = callOptions.fetchFn ?? globalThis.fetch;
    const requireServer = Boolean(callOptions.requireServer);

    if (useLoggedIn && safePersonId && typeof fn === "function") {
      try {
        const headers = { "Content-Type": "application/json" };
        if (callOptions.sessionToken) {
          headers["X-Session-Token"] = String(callOptions.sessionToken);
        }
        const res = await fn(`/api/auth/my/persons/${encodeURIComponent(safePersonId)}/layer`, {
          method: "PATCH",
          credentials: "include",
          headers,
          body: JSON.stringify({ layer: ringId, data: cleanPayload }),
        });
        if (res?.ok) {
          let persistedData = cleanPayload;
          if (typeof res.json === "function") {
            try {
              const body = await res.json();
              const serverLayer = isPlainObject(body?.layers) ? body.layers[ringId] : undefined;
              if (serverLayer !== undefined) {
                const checked = sanitizeLayerPayload(ringId, serverLayer);
                if (checked.ok) persistedData = checked.data;
              }
            } catch {
              /* phản hồi 200 rỗng hoặc không phải JSON — giữ bản đã sanitize tại client */
            }
          }
          commitServerConfirmed(info, ringId, persistedData);
          return { ok: true, persisted: "server", layer: ringId, data: persistedData };
        }
        if (res?.status === 404 || res?.status === 405) {
          if (requireServer) {
            return {
              ok: false,
              persisted: "none",
              status: res.status,
              error: "server_error",
              layer: ringId,
            };
          }
          commitLocal(info, ringId, cleanPayload);
          return {
            ok: true,
            persisted: info.persistLocal ? "local" : "memory",
            fallbackStatus: res.status,
            layer: ringId,
            data: cleanPayload,
          };
        }
        return {
          ok: false,
          persisted: "none",
          status: res?.status ?? 0,
          error: "server_error",
          layer: ringId,
        };
      } catch {
        if (requireServer) {
          return {
            ok: false,
            persisted: "none",
            status: 0,
            offline: true,
            error: "network_error",
            layer: ringId,
          };
        }
        commitLocal(info, ringId, cleanPayload);
        return {
          ok: true,
          persisted: info.persistLocal ? "local" : "memory",
          offline: true,
          layer: ringId,
          data: cleanPayload,
        };
      }
    }

    if (useLoggedIn && safePersonId && requireServer) {
      return {
        ok: false,
        persisted: "none",
        status: 0,
        offline: true,
        error: "network_error",
        layer: ringId,
      };
    }

    commitLocal(info, ringId, cleanPayload);
    return {
      ok: true,
      persisted: info.persistLocal ? "local" : "memory",
      layer: ringId,
      data: cleanPayload,
    };
  }

  function clearLayer(ringId) {
    if (!RING_MAP.has(ringId)) return false;
    const info = scopeInfoRef.value;
    hydrateScope(info);
    let changed = false;
    if (
      serverConfirmedByScope[info.scope]
      && Object.prototype.hasOwnProperty.call(serverConfirmedByScope[info.scope], ringId)
    ) {
      const nextConfirmed = { ...serverConfirmedByScope[info.scope] };
      delete nextConfirmed[ringId];
      serverConfirmedByScope[info.scope] = nextConfirmed;
      changed = true;
    }
    if (!layersByScope[info.scope] || !Object.prototype.hasOwnProperty.call(layersByScope[info.scope], ringId)) {
      return changed;
    }
    const nextMap = { ...layersByScope[info.scope] };
    delete nextMap[ringId];
    layersByScope[info.scope] = nextMap;
    if (info.persistLocal) writeLocalLayers(info.scope, nextMap);
    return true;
  }

  return {
    rings: SOULMATE_RINGS,
    careerRoles: CAREER_ROLES,
    careerIndustries: CAREER_INDUSTRIES,
    activeDilemmas: ACTIVE_DILEMMAS,
    layers,
    postponedIds,
    completedRingIds,
    completedCount,
    completenessPct,
    nextMissingRing,
    effectiveBirthDate,
    saveLayer,
    clearLayer,
    postponeRing,
    unpostponeRing,
    clearPostponed,
    fetchNumerologySnapshot,
    sanitizeLayerPayload,
  };
}
