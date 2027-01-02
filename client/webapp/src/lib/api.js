import { MUI_CHUNG, muiCua } from "./dongHo.js";
import { loiDeHieu } from "./loiDeHieu.js";
import { sessionToken } from "../stores/authStore.js";

const AUTH_STORAGE_KEY = "yi-chronos-auth-v1";

function readStoredSessionToken() {
  const inMemory = typeof sessionToken?.value === "string" ? sessionToken.value.trim() : "";
  if (inMemory) return inMemory;
  if (typeof window === "undefined") return "";
  try {
    const raw = window.localStorage.getItem(AUTH_STORAGE_KEY);
    if (!raw) return "";
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed.token === "string" ? parsed.token.trim() : "";
  } catch {
    return "";
  }
}

function hasHeaderIgnoreCase(headers, name) {
  const target = name.toLowerCase();
  return Object.keys(headers).some((k) => k.toLowerCase() === target);
}

/**
 * VITE_API_BASE = origin backend, KHÔNG thêm /api (path request đã có /api/...).
 * Chuẩn hóa để tránh lỗi 404 do URL dạng .../api/api/luc-hao/cast khi ai đó ghi nhầm .../api.
 */
function normalizeApiBase(raw) {
  if (!raw) return "";
  let s = raw.trim().replace(/\/+$/, "");
  if (s.endsWith("/api")) {
    s = s.slice(0, -4).replace(/\/+$/, "");
  }
  return s;
}

const API_BASE = normalizeApiBase((import.meta.env.VITE_API_BASE || "").trim());

export function getApiBaseDisplay() {
  if (!import.meta.env.DEV) return "";
  return API_BASE || "(để trống VITE_API_BASE → gọi /api… qua Vite proxy)";
}

/** Hướng xử lý khi :8000 bị app khác chiếm hoặc proxy trỏ nhầm (chỉ hiện ở môi trường dev). */
export function portMismatchSetupHint() {
  if (!import.meta.env.DEV) return "";
  return [
    "• Xem process nào đang nghe cổng:  lsof -nP -iTCP:8000 -sTCP:LISTEN",
    "• Hoặc chạy YI-CHRONOS trên cổng khác (ví dụ 8010):",
    "    source .venv/bin/activate && python -m uvicorn api.main:app --host 127.0.0.1 --port 8010",
    "• Trong client/webapp tạo .env.development.local:",
    "    VITE_DEV_PROXY_TARGET=http://127.0.0.1:8010",
    "  (và nếu gọi trực tiếp API, thêm) VITE_API_BASE=http://127.0.0.1:8010",
    "• Khởi động lại npm run dev sau khi sửa .env."
  ].join("\n");
}

/**
 * GET /api/health — xác minh server đích là YI-CHRONOS (tránh app khác chiếm cổng).
 * @returns {Promise<{ ok: boolean; reason?: string; message?: string; health?: object; status?: number; snippet?: string; data?: object }>}
 */
export async function probeYiChronosBackend() {
  const url = `${API_BASE}/api/health`;
  try {
    const response = await fetch(url, { method: "GET", headers: { Accept: "application/json" } });
    const text = await response.text();
    let data = null;
    try {
      data = text ? JSON.parse(text) : null;
    } catch {
      return {
        ok: false,
        reason: "not_json",
        status: response.status,
        message:
          "Phản hồi /api/health không phải JSON — thường là process khác (không phải YI-CHRONOS) đang chiếm cổng backend.",
        snippet: text.replace(/\s+/g, " ").slice(0, 200),
      };
    }
    if (!response.ok) {
      return {
        ok: false,
        reason: "http_error",
        status: response.status,
        message: `GET /api/health trả HTTP ${response.status}. Backend đích không phục vụ đúng API YI.`,
        data,
      };
    }
    const looksYi =
      data &&
      data.status === "ok" &&
      typeof data.algorithm_version === "string" &&
      data.algorithm_version.length > 0 &&
      typeof data.ziwei_ruleset_id === "string";
    if (looksYi) {
      return { ok: true, reason: null, health: data };
    }
    return {
      ok: false,
      reason: "foreign_json",
      message: "Nhận được JSON nhưng không khớp YI-CHRONOS (thiếu trường health chuẩn).",
      data,
    };
  } catch (err) {
    const name = err?.name || "Error";
    const message = err?.message || String(err);
    return {
      ok: false,
      reason: "network",
      message: `${name}: ${message}`,
      detail: "Không kết nối được tới backend (URL hiện tại có thể sai hoặc server chưa bật).",
    };
  }
}

function isHttp404(err) {
  return err?.status === 404 || (err instanceof Error && /HTTP 404\b/.test(err.message));
}

function isRelativeApiPath(path) {
  return (
    typeof path === "string" &&
    path.startsWith("/") &&
    !path.startsWith("//") &&
    !path.startsWith("/\\") &&
    !/[\x00-\x1f\x7f]/.test(path)
  );
}

export async function request(path, options = {}) {
  const url = `${API_BASE}${path}`;
  const safeRelative = isRelativeApiPath(path);
  const { headers: optionHeaders, credentials, ...restOptions } = options;
  const headers = { "Content-Type": "application/json", ...(optionHeaders || {}) };
  if (safeRelative && !hasHeaderIgnoreCase(headers, "X-Session-Token")) {
    const token = readStoredSessionToken();
    if (token) headers["X-Session-Token"] = token;
  }
  let response;
  try {
    response = await fetch(url, {
      ...restOptions,
      credentials: credentials ?? (safeRelative ? "include" : "omit"),
      headers,
    });
  } catch (err) {
    if (err?.name === "AbortError") throw err;
    if (import.meta.env.DEV) {
      const name = err?.name || "NetworkError";
      const message = err?.message || String(err);
      throw new Error(
        `${name}: ${message}. URL: ${url || path}. Backend cần chạy tại http://127.0.0.1:8000 (vd: ./scripts/dev-up.sh) hoặc đặt VITE_API_BASE đúng.`,
      );
    }
    throw new Error("Không kết nối được tới máy chủ. Vui lòng thử lại sau ít phút.");
  }
  const text = await response.text();
  if (!response.ok) {
    let parsedDetail = null;
    try {
      const body = text ? JSON.parse(text) : null;
      if (body && typeof body === "object") {
        parsedDetail = typeof body.detail === "string"
          ? body.detail
          : (typeof body.message === "string" ? body.message : null);
      }
    } catch {
      /* plain text body */
    }
    const err = new Error(loiDeHieu(response.status, parsedDetail));
    err.status = response.status;
    throw err;
  }
  if (!text) return {};
  try {
    return JSON.parse(text);
  } catch {
    throw new Error("Phản hồi từ máy chủ chưa hợp lệ. Xin thử lại sau ít phút.");
  }
}

export function getUniverseNow() {
  return request("/api/universe-now");
}

// Ba vòng quay và bốn trụ của một thời điểm (thường là giờ sinh). POST để ngày sinh không nằm trên đường dẫn.
export function chupLuc({ at, timezone = muiCua(at), lat = null, lon = null }) {
  const than = { at, timezone };
  if (lat !== null && lon !== null) Object.assign(than, { lat, lon });
  return request("/api/vu-tru/luc", { method: "POST", body: JSON.stringify(than) });
}

export function getPlanetPositions() {
  return request("/api/planet-positions");
}

export function getSkyNow({ at = null, lat = null, lon = null } = {}) {
  const params = new URLSearchParams();
  if (at) params.set("at", at);
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  const qs = params.toString();
  return request(`/api/sky-now${qs ? `?${qs}` : ""}`);
}

export function getNatalUniverse({ at, lat = null, lon = null, tzHours = 7, year = null }) {
  const params = new URLSearchParams({ at });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  if (tzHours !== null && tzHours !== "") params.set("tz_hours", String(tzHours));
  if (year !== null && year !== "") params.set("year", String(year));
  if (muiCua(at) !== MUI_CHUNG) params.set("mui", muiCua(at));
  return request(`/api/natal-universe?${params.toString()}`);
}

export function getLuuNguyet({ at, lat = null, lon = null, tzHours = 7, yearStart = null, yearEnd = null }) {
  const params = new URLSearchParams({ at });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  if (tzHours !== null && tzHours !== "") params.set("tz_hours", String(tzHours));
  if (muiCua(at) !== MUI_CHUNG) params.set("mui", muiCua(at));
  if (yearStart !== null) params.set("year_start", String(yearStart));
  if (yearEnd !== null) params.set("year_end", String(yearEnd));
  return request(`/api/tu-vi/luu-nguyet?${params.toString()}`);
}

export function getLuuNien12Thang({
  at,
  gender = "nam",
  year = null,
  tz = null,
  lon = null,
  province = null,
  tuHoaPhai = null,
}) {
  const params = new URLSearchParams({ at, gender: gender || "nam" });
  if (year !== null && year !== "") params.set("year", String(year));
  params.set("tz", tz || muiCua(at));
  if (lon !== null && lon !== "") params.set("lon", String(lon));
  if (province) params.set("province", String(province));
  if (tuHoaPhai) params.set("tu_hoa_phai", String(tuHoaPhai));
  return request(`/api/tu-vi/luu-nien-12-thang?${params.toString()}`);
}

export function getLifeTimeline({ birthAt, spanYears = 90 }) {
  const params = new URLSearchParams({ birth_at: birthAt, span_years: String(spanYears) });
  return request(`/api/life-timeline?${params.toString()}`);
}

export function getTransitHits({ birthAt, lat = null, lon = null, spanYears = 90 }) {
  const params = new URLSearchParams({ birth_at: birthAt, span_years: String(spanYears) });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/transit-hits?${params.toString()}`);
}

export function getSolarReturns({ birthAt, lat = null, lon = null, spanYears = 90 }) {
  const params = new URLSearchParams({ birth_at: birthAt, span_years: String(spanYears) });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/solar-returns?${params.toString()}`);
}

export function getProgressedChart({ birthAt, atAge, lat = null, lon = null }) {
  const params = new URLSearchParams({ birth_at: birthAt, at_age: String(atAge) });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/progressed-chart?${params.toString()}`);
}

export function getProgressedMoonTimeline({ birthAt, spanYears = 90 }) {
  const params = new URLSearchParams({ birth_at: birthAt, span_years: String(spanYears) });
  return request(`/api/progressed-moon-timeline?${params.toString()}`);
}

export function getLunarReturns({ birthAt, fromAt = null, count = 12, lat = null, lon = null }) {
  const params = new URLSearchParams({ birth_at: birthAt, count: String(count) });
  if (fromAt) params.set("from_at", fromAt);
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/lunar-returns?${params.toString()}`);
}

export function getSolarArcHits({ birthAt, lat = null, lon = null, spanYears = 90 }) {
  const params = new URLSearchParams({ birth_at: birthAt, span_years: String(spanYears) });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/solar-arc-hits?${params.toString()}`);
}

export function getEclipses({ birthAt, lat = null, lon = null, spanYears = 90, onlyActivated = true }) {
  const params = new URLSearchParams({
    birth_at: birthAt,
    span_years: String(spanYears),
    only_activated: String(onlyActivated)
  });
  if (lat !== null && lat !== "") params.set("lat", lat);
  if (lon !== null && lon !== "") params.set("lon", lon);
  return request(`/api/eclipses?${params.toString()}`);
}

export function getYiNarrative({ datetimeLocal = null, timezone = "Asia/Ho_Chi_Minh" } = {}) {
  const params = new URLSearchParams({ timezone });
  if (datetimeLocal) params.set("datetime_local", datetimeLocal);
  return request(`/api/yi-narrative?${params.toString()}`);
}

export function getYiDiepSequence({ datetimeLocal = null, timezone = "Asia/Ho_Chi_Minh", diepCount = 5 } = {}) {
  const params = new URLSearchParams({ timezone, diep_count: String(diepCount) });
  if (datetimeLocal) params.set("datetime_local", datetimeLocal);
  return request(`/api/yi-diep-sequence?${params.toString()}`);
}

export function getPersonalQuai({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal) }) {
  const params = new URLSearchParams({ birth_datetime_local: birthDatetimeLocal, timezone });
  return request(`/api/personal-quai?${params.toString()}`);
}

export function getVanTrongVan({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), startDate = null, spanDays = 30 }) {
  const params = new URLSearchParams({
    birth_datetime_local: birthDatetimeLocal,
    timezone,
    span_days: String(spanDays),
  });
  if (startDate) params.set("start_date", startDate);
  return request(`/api/van-trong-van?${params.toString()}`);
}

// ============================================================================
// GPS Phase 3 — Prescriptive layer (EXPERIMENTAL, single-user gate)
// ============================================================================

export function getGpsDay({ birthDatetimeLocal, targetDate, timezone = muiCua(birthDatetimeLocal), minScore = 55 }) {
  const params = new URLSearchParams({
    birth_datetime_local: birthDatetimeLocal,
    target_date: targetDate,
    timezone,
    min_score: String(minScore),
  });
  return request(`/api/gps-day?${params.toString()}`);
}

export function gpsPreRegister({ birthDatetimeLocal, targetDate, timezone = muiCua(birthDatetimeLocal), minScore = 70 }) {
  return request("/api/gps-pre-register", {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      target_date: targetDate,
      timezone,
      min_score: minScore,
    }),
  });
}

export function getGpsPredictions({ profileHash, status = null, limit = 200 }) {
  const params = new URLSearchParams({ profile_hash: profileHash, limit: String(limit) });
  if (status) params.set("status", status);
  return request(`/api/gps-predictions?${params.toString()}`);
}

export function submitGpsPredictionFeedback({ predictionId, responseEnum, confidenceEnum = "unsure", actualOutcome = null }) {
  return request("/api/gps-prediction-feedback", {
    method: "POST",
    body: JSON.stringify({
      prediction_id: predictionId,
      response_enum: responseEnum,
      confidence_enum: confidenceEnum,
      actual_outcome: actualOutcome,
    }),
  });
}

export function getGpsAccuracy({ profileHash }) {
  const params = new URLSearchParams({ profile_hash: profileHash });
  return request(`/api/gps-accuracy?${params.toString()}`);
}

export function postFamilyResonance({ members, weddingDatetimeLocal = null, weddingTimezone = "Asia/Ho_Chi_Minh" }) {
  return request("/api/family-resonance", {
    method: "POST",
    body: JSON.stringify({
      members,
      wedding_datetime_local: weddingDatetimeLocal,
      wedding_timezone: weddingTimezone,
    }),
  });
}

export function postVanTrongVanWithFamily({ birthDatetimeLocal, members = [], timezone = muiCua(birthDatetimeLocal), startDate = null, spanDays = 30 }) {
  return request("/api/van-trong-van-with-family", {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      start_date: startDate,
      span_days: spanDays,
      members,
    }),
  });
}

export function postGpsDayWithFamily({ birthDatetimeLocal, targetDate, members = [], timezone = muiCua(birthDatetimeLocal), minScore = 55 }) {
  return request("/api/gps-day-with-family", {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      target_date: targetDate,
      timezone,
      min_score: minScore,
      members,
    }),
  });
}

export function postGpsPreRegisterWithFamily({ birthDatetimeLocal, targetDate, members = [], timezone = muiCua(birthDatetimeLocal), minScore = 70 }) {
  return request("/api/gps-pre-register-with-family", {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      target_date: targetDate,
      timezone,
      min_score: minScore,
      members,
    }),
  });
}

export function getActiveRuleset() {
  return request("/api/ruleset/active");
}

export function submitPersonalProfile(payload) {
  return request("/api/personal-profile", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function submitFeedback(payload) {
  return request("/api/feedback", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function convertCalendar(payload) {
  return request("/api/calendar-convert", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function compareBasic(payload) {
  return request("/api/compare-basic", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function castLienHoa({
  numberRightHand,
  numberLeftHand,
  questionText = "",
  gender = "nam",
  birthDatetimeLocal,
  timezone,
  castDatetimeLocal,
}) {
  const body = {
    number_right_hand: numberRightHand,
    number_left_hand: numberLeftHand,
    question_text: questionText,
    gender,
  };
  if (birthDatetimeLocal) {
    body.birth_datetime_local = birthDatetimeLocal;
    if (timezone) body.timezone = timezone;
    if (castDatetimeLocal) body.cast_datetime_local = castDatetimeLocal;
  }
  return request("/api/lien-hoa/cast", {
    method: "POST",
    body: JSON.stringify(body),
  });
}

/**
 * Ưu tiên POST /api/luc-hao/cast. Nếu 404 (backend cũ hoặc sai route), fallback POST /calculate
 * cùng payload — endpoint này có từ đầu và cũng embed luc_hao_state.
 */
export async function castLucHao(payload) {
  try {
    return await request("/api/luc-hao/cast", {
      method: "POST",
      body: JSON.stringify(payload)
    });
  } catch (err) {
    if (!isHttp404(err)) throw err;
    const full = await request("/calculate", {
      method: "POST",
      body: JSON.stringify({
        datetime_local: payload.datetime_local,
        timezone: payload.timezone,
        question_text: payload.question_text,
        interaction_signal: payload.interaction_signal
      })
    });
    if (!full.luc_hao_state) throw err;
    return {
      timezone: payload.timezone ?? full.timezone ?? "Asia/Ho_Chi_Minh",
      algorithm_version: full.algorithm_version,
      ziwei_school: full.ziwei_school,
      ziwei_ruleset_id: full.ziwei_ruleset_id,
      ziwei_ruleset_label: full.ziwei_ruleset_label,
      luc_hao_state: full.luc_hao_state
    };
  }
}

export function isAuthError(err) {
  const msg = err instanceof Error ? err.message : String(err || "");
  return err?.status === 401 || /\bHTTP 401\b/i.test(msg) || /Authentication required/i.test(msg);
}

/** Gợi ý tiếng Việt khi gọi Lục Hào thất bại (nhánh dev được Rollup loại sạch khỏi bản production). */
export function lucHaoFailureHint(originalError) {
  const msg = originalError instanceof Error ? originalError.message : String(originalError || "");
  if (isAuthError(originalError)) {
    return "Bạn cần đăng nhập để gieo quẻ Lục Hào và lưu hồ sơ.";
  }
  if (!import.meta.env.DEV) {
    if (/Failed to fetch|Load failed|NetworkError|ECONNREFUSED|Network request failed/i.test(msg)) {
      return "Hiện chưa kết nối được để luận quẻ Lục Hào. Vui lòng kiểm tra mạng và thử lại sau.";
    }
    return "Hiện chưa luận được quẻ Lục Hào. Vui lòng thử gieo lại sau ít phút.";
  }
  const head = "Không gọi được API Lục Hào. Kiểm tra backend rồi gieo lại.";
  const hint = portMismatchSetupHint();
  const base = getApiBaseDisplay();
  const baseLine = hint ? `\n\nĐịa chỉ API: ${base}\n\n${hint}` : "";
  if (originalError?.status === 404 || /HTTP 404\b/.test(msg)) {
    return `${head}\n${msg}\n\nGợi ý (404): Cổng backend đích không có route YI-CHRONOS — thường do process khác đã chiếm cổng (thường :8000) hoặc VITE_API_BASE / VITE_DEV_PROXY_TARGET trỏ nhầm.\nChạy đúng app từ thư mục gốc repo:\n  source .venv/bin/activate && python -m uvicorn api.main:app --host 127.0.0.1 --port 8000${baseLine}`;
  }
  if (/Phản hồi (?:không phải JSON|từ máy chủ chưa hợp lệ)/i.test(msg) || /not valid JSON/i.test(msg)) {
    return `${head}\n${msg}\n\nGợi ý: Phản hồi không phải JSON thường là HTML của app khác trên cùng cổng.${baseLine}`;
  }
  if (/Failed to fetch|Load failed|NetworkError|ECONNREFUSED|Network request failed/i.test(msg)) {
    return `${head}\n${msg}\n\nGợi ý: Không kết nối được backend — kiểm tra đã bật uvicorn và cổng trùng với proxy.${baseLine}`;
  }
  return `${head}\n${msg}${baseLine}`;
}

export function saveLucHaoCase(payload) {
  return request("/api/luc-hao/save-case", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function submitLucHaoFeedback(payload) {
  return request("/api/luc-hao/feedback", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getHexagramInterpretationV2(kingWenIndex) {
  return request(`/api/hexagram-interpretation-v2/${kingWenIndex}`);
}

export function getHexagramBySlug(slug) {
  return request(`/api/hexagram-by-slug/${encodeURIComponent(slug)}`);
}

export function getHexagramSlugs() {
  return request(`/api/hexagram-slugs`);
}

function isValidLongitude(value) {
  return typeof value === "number" && Number.isFinite(value) && value >= -180 && value <= 180;
}

function resolveBirthLocationArgs({
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
} = {}) {
  const prov = typeof birthProvince === "string" && birthProvince.trim()
    ? birthProvince
    : (typeof birth_province === "string" && birth_province.trim() ? birth_province : null);
  const lon = isValidLongitude(birthLongitude)
    ? birthLongitude
    : (isValidLongitude(birth_longitude) ? birth_longitude : null);
  return { birthProvince: prov, birthLongitude: lon };
}

function withBirthLocation(body, birthProvince, birthLongitude) {
  const prov = typeof birthProvince === "string" ? birthProvince.trim() : "";
  if (prov) body.birth_province = prov;
  if (isValidLongitude(birthLongitude)) {
    body.birth_longitude = birthLongitude;
  }
  return body;
}

export function castBatTu({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
}) {
  return request(`/api/bat-tu/cast`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        birthProvince,
        birthLongitude,
      ),
    ),
  });
}

export function batTuHolistic({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
}) {
  return request(`/api/bat-tu/holistic`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        birthProvince,
        birthLongitude,
      ),
    ),
  });
}

export function batTuLuanGiai({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  currentAge = null,
  referenceYear = undefined,
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
  signal = undefined,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  const body = withBirthLocation(
    {
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
      current_age: currentAge,
    },
    loc.birthProvince,
    loc.birthLongitude,
  );
  if (Number.isInteger(referenceYear) && referenceYear >= 1 && referenceYear <= 9999) {
    body.reference_year = referenceYear;
  }
  return request(`/api/bat-tu/luan-giai`, {
    method: "POST",
    ...(signal ? { signal } : {}),
    body: JSON.stringify(body),
  });
}

export function batTuLuuNien({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  currentAge = null,
  targetYear = null,
  includeLuuNguyet = true,
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/luu-nien`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
          current_age: currentAge,
          target_year: targetYear,
          include_luu_nguyet: includeLuuNguyet,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

export function batTuHonNhan({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/hon-nhan`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

export function batTuSuNghiep({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/su-nghiep`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

export function batTuTaiVan({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/tai-van`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

export function batTuLucThan({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/luc-than`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

export function batTuSucKhoe({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
}) {
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  return request(`/api/bat-tu/suc-khoe`, {
    method: "POST",
    body: JSON.stringify(
      withBirthLocation(
        {
          birth_datetime_local: birthDatetimeLocal,
          timezone,
          gender,
        },
        loc.birthProvince,
        loc.birthLongitude,
      ),
    ),
  });
}

const defaultHealthYear = () => Math.max(2027, new Date().getFullYear());

export function dongYMonthlyHealth({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam", year = defaultHealthYear() }) {
  return request(`/api/dong-y/monthly-health`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone, gender, year,
    }),
  });
}

// Cầu nối hai mắt: Tử Vi (CÁI GÌ — tạng/bệnh) × Bát Tự/Đông y (KHI NÀO — thời điểm)
export function dongYCauNoiSucKhoe({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam", year = defaultHealthYear() }) {
  return request(`/api/dong-y/cau-noi-suc-khoe`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone, gender, year,
    }),
  });
}

export function dongYFull({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam", chanThuong = "" }) {
  return request(`/api/dong-y/full`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone, gender,
      chan_thuong: chanThuong,
    }),
  });
}

export function batTuSucKhoeSau({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam", chanThuong = "", currentAge = null }) {
  return request(`/api/bat-tu/suc-khoe-sau`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
      chan_thuong: chanThuong,
      current_age: currentAge,
    }),
  });
}

export function haLacLuanGiai({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  currentAge = null,
}) {
  return request(`/api/ha-lac/luan-giai`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
      current_age: currentAge,
    }),
  });
}

export function castHaLac({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam" }) {
  return request(`/api/ha-lac/cast`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
    }),
  });
}

export function castTuViLaSo({ birthDatetimeLocal, timezone = muiCua(birthDatetimeLocal), gender = "nam" }) {
  return request(`/api/tu-vi/cast`, {
    method: "POST",
    body: JSON.stringify({
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
    }),
  });
}

// ─── YI-Hermes API ─────────────────────────────────────────────────────────

/**
 * Lập lá số Thần Số Học Pythagoras (Decoz) từ TÊN + NGÀY SINH.
 * @param {{ name: string, birthDate: string, system?: string, includeChaldean?: boolean, targetYear?: number|null, targetMonth?: number|null, targetDay?: number|null, currentName?: string|null, nameOrder?: string }} p
 */
export function castThanSo({
  name,
  birthDate,
  system = "pythagorean",
  includeChaldean = true,
  targetYear = null,
  targetMonth = null,
  targetDay = null,
  currentName = null,
  nameOrder = "vn",
}) {
  return request("/api/than-so/cast", {
    method: "POST",
    body: JSON.stringify({
      name,
      birth_date: birthDate,
      system,
      include_chaldean: includeChaldean,
      target_year: targetYear,
      target_month: targetMonth,
      target_day: targetDay,
      current_name: currentName,
      name_order: nameOrder,
    }),
  });
}

export function thanSoGlossary() {
  return request("/api/than-so/glossary");
}

/**
 * Tải PDF lá số Thần Số Pythagoras.
 * @returns {Promise<string>} object URL để download
 */
async function _pdfErrorFromResponse(r) {
  const text = await r.text().catch(() => "");
  let parsedDetail = null;
  try {
    const body = text ? JSON.parse(text) : null;
    if (body && typeof body === "object") {
      parsedDetail = typeof body.detail === "string"
        ? body.detail
        : (typeof body.message === "string" ? body.message : null);
    }
  } catch {
    /* plain text or HTML body */
  }
  const err = new Error(loiDeHieu(r.status, parsedDetail));
  err.status = r.status;
  return err;
}

export function thanSoReportPdf({
  name,
  birthDate,
  currentName = null,
  nameOrder = "vn",
  targetYear = null,
}) {
  return fetch(`/api/than-so/report-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name,
      birth_date: birthDate,
      current_name: currentName,
      name_order: nameOrder,
      target_year: targetYear,
    }),
  }).then(async (r) => {
    if (!r.ok) {
      throw await _pdfErrorFromResponse(r);
    }
    const blob = await r.blob();
    return URL.createObjectURL(blob);
  });
}

/**
 * Tải Báo Mệnh Bát Tự dạng PDF (POST /api/bat-tu/bao-menh-pdf).
 * Chỉ đính X-Session-Token và credentials: "include" cho đường dẫn API nội bộ.
 * @returns {Promise<Blob>}
 */
export async function downloadBatTuBaoMenhPdf({
  birthDatetimeLocal,
  timezone = muiCua(birthDatetimeLocal),
  gender = "nam",
  currentAge = null,
  birthProvince = null,
  birthLongitude = null,
  birth_province = null,
  birth_longitude = null,
  signal = undefined,
}) {
  const path = "/api/bat-tu/bao-menh-pdf";
  const url = `${API_BASE}${path}`;
  const safeRelative = isRelativeApiPath(path);
  const headers = { "Content-Type": "application/json", Accept: "application/pdf" };
  if (safeRelative && !hasHeaderIgnoreCase(headers, "X-Session-Token")) {
    const token = readStoredSessionToken();
    if (token) headers["X-Session-Token"] = token;
  }
  const loc = resolveBirthLocationArgs({ birthProvince, birthLongitude, birth_province, birth_longitude });
  const payload = withBirthLocation(
    {
      birth_datetime_local: birthDatetimeLocal,
      timezone,
      gender,
    },
    loc.birthProvince,
    loc.birthLongitude,
  );
  if (typeof currentAge === "number" && Number.isInteger(currentAge) && currentAge >= 0 && currentAge <= 150) {
    payload.current_age = currentAge;
  }
  let response;
  try {
    response = await fetch(url, {
      method: "POST",
      credentials: safeRelative ? "include" : "omit",
      headers,
      body: JSON.stringify(payload),
      ...(signal ? { signal } : {}),
    });
  } catch (err) {
    if (err?.name === "AbortError") throw err;
    if (import.meta.env.DEV) {
      const name = err?.name || "NetworkError";
      const message = err?.message || String(err);
      throw new Error(
        `${name}: ${message}. URL: ${url || path}. Backend cần chạy tại http://127.0.0.1:8000 (vd: ./scripts/dev-up.sh) hoặc đặt VITE_API_BASE đúng.`,
      );
    }
    throw new Error("Không kết nối được tới máy chủ. Vui lòng thử lại sau ít phút.");
  }
  if (!response.ok) {
    throw await _pdfErrorFromResponse(response);
  }
  const contentType = String(response.headers?.get?.("content-type") || "").toLowerCase();
  if (!contentType.includes("application/pdf")) {
    if (contentType.includes("json")) {
      throw await _pdfErrorFromResponse(response);
    }
    throw new Error("Phản hồi từ máy chủ không phải tệp PDF hợp lệ. Xin thử lại sau ít phút.");
  }
  const blob = await response.blob();
  if (!blob || (typeof blob.size === "number" && blob.size === 0)) {
    throw new Error("Tệp PDF trả về rỗng. Xin thử lại sau ít phút.");
  }
  return blob;
}

/**
 * Tương hợp Pythagoras (multi-aspect).
 */
export function thanSoCompatibility({
  nameA,
  birthDateA,
  nameB,
  birthDateB,
  nameOrderA = "vn",
  nameOrderB = "vn",
  relationshipType = "partner",
  targetYear = null,
}) {
  return request("/api/than-so/compatibility", {
    method: "POST",
    body: JSON.stringify({
      name_a: nameA,
      birth_date_a: birthDateA,
      name_b: nameB,
      birth_date_b: birthDateB,
      name_order_a: nameOrderA,
      name_order_b: nameOrderB,
      relationship_type: relationshipType,
      target_year: targetYear,
    }),
  });
}

export function thanSoCompatibilityPdf({
  nameA,
  birthDateA,
  nameB,
  birthDateB,
  nameOrderA = "vn",
  nameOrderB = "vn",
  relationshipType = "partner",
  targetYear = null,
}) {
  return fetch(`/api/than-so/compatibility-pdf`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      name_a: nameA,
      birth_date_a: birthDateA,
      name_b: nameB,
      birth_date_b: birthDateB,
      name_order_a: nameOrderA,
      name_order_b: nameOrderB,
      relationship_type: relationshipType,
      target_year: targetYear,
    }),
  }).then(async (r) => {
    if (!r.ok) {
      throw await _pdfErrorFromResponse(r);
    }
    const blob = await r.blob();
    return URL.createObjectURL(blob);
  });
}

export function yiHermesChat({ userMessage, context = {}, history = [] }) {
  return request(`/api/yi-hermes/chat`, {
    method: "POST",
    body: JSON.stringify({
      user_message: userMessage,
      context,
      history,
    }),
  });
}
