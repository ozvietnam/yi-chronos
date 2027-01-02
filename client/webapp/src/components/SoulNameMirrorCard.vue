<script setup>
/**
 * SoulNameMirrorCard.vue — Gương Họ Tên & Cảnh báo Giờ Mặt Trời sát mép ±18 phút (decisions/0063).
 *
 * - 100% tất định, 0 gọi mô hình ngôn ngữ lớn, 0 khung chat, 0 tiền ảo.
 * - Hiển thị bền sau F5 dựa trên `layers.full_name` từ `useSoulmateProfile` (không tự tạo khóa phẳng localStorage).
 * - Tái sử dụng `apiSnapshot` từ `/api/than-so/cast` khi có; tự tính nhẹ Pythagoras cục bộ khi tải lại trang
 *   hoặc khi máy chủ bận (429), không bắn thêm request mạng lặp lại.
 * - Cảnh báo Giờ Mặt Trời sát mép đổi canh ±18 phút theo kinh độ tỉnh/thành + phương trình thời gian
 *   (khớp công thức `core/true_solar_time.py`).
 */
import { computed } from "vue";
import { layHinhTuongThanSo } from "../lib/thanSoHinhTuong.js";

const MASTER_NUMBERS = new Set([11, 22, 33]);
const PURE_VOWELS = new Set(["A", "E", "I", "O", "U"]);
const PYTHAGORAS_MAP = Object.freeze({
  A: 1, B: 2, C: 3, D: 4, E: 5, F: 6, G: 7, H: 8, I: 9,
  J: 1, K: 2, L: 3, M: 4, N: 5, O: 6, P: 7, Q: 8, R: 9,
  S: 1, T: 2, U: 3, V: 4, W: 5, X: 6, Y: 7, Z: 8,
});

const BRANCH_NAMES = Object.freeze([
  "Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ",
  "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi",
]);

const VN_CIVIL_MERIDIAN = 105.0;
const SOLAR_BOUNDARY_MINUTES = 18;

// Khớp 1-1 với `_PROVINCE_LON` trong `core/true_solar_time.py`.
const PROVINCE_LON = Object.freeze({
  "ha noi": 105.85, "hai phong": 106.69, "hai duong": 106.33, "hung yen": 106.05,
  "bac ninh": 106.08, "bac giang": 106.2, "thai nguyen": 105.85, "lang son": 106.76,
  "cao bang": 106.26, "ha giang": 104.98, "tuyen quang": 105.22, "lao cai": 103.97,
  "yen bai": 104.87, "phu tho": 105.22, "vinh phuc": 105.6, "bac kan": 105.83,
  "thai binh": 106.34, "nam dinh": 106.18, "ha nam": 105.92, "ninh binh": 105.97,
  "quang ninh": 107.08, "dien bien": 103.02, "lai chau": 103.46, "son la": 103.92,
  "hoa binh": 105.34, "thanh hoa": 105.78, "nghe an": 105.68, "ha tinh": 105.9,
  "quang binh": 106.62, "quang tri": 107.19, "thua thien hue": 107.58, "hue": 107.58,
  "da nang": 108.22, "quang nam": 108.02, "quang ngai": 108.8, "binh dinh": 109.22,
  "phu yen": 109.3, "khanh hoa": 109.18, "ninh thuan": 108.99, "binh thuan": 108.1,
  "kon tum": 108.0, "gia lai": 108.0, "dak lak": 108.05, "dak nong": 107.69,
  "lam dong": 108.45, "binh phuoc": 106.91, "tay ninh": 106.13, "binh duong": 106.66,
  "dong nai": 106.82, "ba ria vung tau": 107.08, "vung tau": 107.08,
  "ho chi minh": 106.7, "tphcm": 106.7, "hcm": 106.7, "sai gon": 106.7, "saigon": 106.7,
  "long an": 106.41, "tien giang": 106.34, "ben tre": 106.48, "tra vinh": 106.34,
  "vinh long": 105.97, "dong thap": 105.63, "an giang": 105.12, "kien giang": 105.08,
  "can tho": 105.78, "hau giang": 105.64, "soc trang": 105.97, "bac lieu": 105.72,
  "ca mau": 105.15,
});

const props = defineProps({
  fullBirthName: { type: String, default: "" },
  currentName: { type: String, default: "" },
  birthDate: { type: String, default: "" },
  birthDatetimeLocal: { type: String, default: "" },
  timezone: { type: String, default: "" },
  birthProvince: { type: String, default: "" },
  birthLongitude: { type: [Number, String], default: null },
  apiSnapshot: { type: Object, default: null },
});

const emit = defineEmits(["open-tim-gio-sinh"]);

function stripViToLatin(raw) {
  return String(raw ?? "")
    .replace(/Đ/g, "D")
    .replace(/đ/g, "d")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toUpperCase()
    .replace(/[^A-Z\s]/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function normalizeProvince(raw) {
  return String(raw ?? "")
    .replace(/Đ/g, "D")
    .replace(/đ/g, "d")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[-.,/]+/g, " ")
    .replace(/\s+/g, " ")
    .trim()
    .replace(/^(?:thanh pho|tp|tinh)\s+/, "");
}

function digitSum(n) {
  return String(Math.abs(Math.trunc(n)))
    .split("")
    .reduce((acc, ch) => acc + Number(ch), 0);
}

function reduceNum(n, keepMaster = true) {
  let cur = Math.abs(Math.trunc(Number(n) || 0));
  while (cur > 9 && !(keepMaster && MASTER_NUMBERS.has(cur))) {
    cur = digitSum(cur);
  }
  return cur;
}

function isVowelAt(letters, idx) {
  const ch = letters[idx];
  if (PURE_VOWELS.has(ch)) return true;
  if (ch !== "Y") return false;
  const prevVowel = idx > 0 && PURE_VOWELS.has(letters[idx - 1]);
  const nextVowel = idx + 1 < letters.length && PURE_VOWELS.has(letters[idx + 1]);
  return !(prevVowel || nextVowel);
}

function computeNameNumber(name, mode) {
  const norm = stripViToLatin(name);
  if (!norm) return null;
  const parts = norm.split(" ").filter(Boolean);
  const partValues = [];
  for (const part of parts) {
    let hasMatch = false;
    let sum = 0;
    for (let i = 0; i < part.length; i += 1) {
      const ch = part[i];
      const vowel = isVowelAt(part, i);
      const take = mode === "all" || (mode === "vowels" && vowel) || (mode === "consonants" && !vowel);
      if (take) {
        hasMatch = true;
        sum += PYTHAGORAS_MAP[ch] || 0;
      }
    }
    if (!hasMatch) continue;
    partValues.push(reduceNum(sum, true));
  }
  if (!partValues.length) {
    const letters = parts.join("");
    let raw = 0;
    for (let i = 0; i < letters.length; i += 1) {
      const ch = letters[i];
      const vowel = isVowelAt(letters, i);
      const take = mode === "all" || (mode === "vowels" && vowel) || (mode === "consonants" && !vowel);
      if (take) raw += PYTHAGORAS_MAP[ch] || 0;
    }
    return reduceNum(raw, true);
  }
  return reduceNum(partValues.reduce((a, b) => a + b, 0), true);
}

function parseIsoDate(raw) {
  const s = String(raw ?? "").trim().slice(0, 10);
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(s);
  if (!m) return null;
  const year = Number(m[1]);
  const month = Number(m[2]);
  const day = Number(m[3]);
  if (year < 1900 || year > 2100 || month < 1 || month > 12 || day < 1 || day > 31) return null;
  const dt = new Date(Date.UTC(year, month - 1, day));
  if (dt.getUTCFullYear() !== year || dt.getUTCMonth() !== month - 1 || dt.getUTCDate() !== day) {
    return null;
  }
  return { year, month, day };
}

function parseLocalDatetime(raw) {
  const s = String(raw ?? "").trim().replace(" ", "T");
  const m = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/.exec(s);
  if (!m) return null;
  const year = Number(m[1]);
  const month = Number(m[2]);
  const day = Number(m[3]);
  const hour = Number(m[4]);
  const minute = Number(m[5]);
  if (hour > 23 || minute > 59) return null;
  const dateOk = parseIsoDate(`${m[1]}-${m[2]}-${m[3]}`);
  if (!dateOk) return null;
  return { year, month, day, hour, minute };
}

function dayOfYear(year, month, day) {
  const start = Date.UTC(year, 0, 0);
  const cur = Date.UTC(year, month - 1, day);
  return Math.round((cur - start) / 86400000);
}

function equationOfTimeMinutes(year, month, day) {
  const n = dayOfYear(year, month, day);
  const b = (2.0 * Math.PI * (n - 81)) / 364.0;
  return 9.87 * Math.sin(2 * b) - 7.53 * Math.cos(b) - 1.5 * Math.sin(b);
}

function branchIndexForMinute(totalMinutes) {
  const norm = ((Math.trunc(totalMinutes) % 1440) + 1440) % 1440;
  return Math.floor(((norm + 60) % 1440) / 120);
}

function formatHHMM(totalMinutes) {
  const norm = ((Math.trunc(totalMinutes) % 1440) + 1440) % 1440;
  const h = Math.floor(norm / 60);
  const m = norm % 60;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}`;
}

function resolveTzOffsetHours(tz, dt) {
  if (typeof Intl === "undefined" || typeof Intl.DateTimeFormat !== "function") return null;
  try {
    const dtf = new Intl.DateTimeFormat("en-US", {
      timeZone: tz,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      second: "2-digit",
      hourCycle: "h23",
    });
    const toOffsetMs = (refMs) => {
      const parts = Object.fromEntries(dtf.formatToParts(new Date(refMs)).map((p) => [p.type, p.value]));
      const h = Number(parts.hour) === 24 ? 0 : Number(parts.hour);
      const asUtc = Date.UTC(
        Number(parts.year),
        Number(parts.month) - 1,
        Number(parts.day),
        h,
        Number(parts.minute),
        Number(parts.second),
      );
      return asUtc - refMs;
    };
    const guessUtcMs = dt
      ? Date.UTC(dt.year, dt.month - 1, dt.day, dt.hour, dt.minute)
      : Date.now();
    const firstOff = toOffsetMs(guessUtcMs);
    const refinedOff = toOffsetMs(guessUtcMs - firstOff);
    const hours = refinedOff / 3600000;
    return Number.isFinite(hours) && Math.abs(hours) <= 14 ? hours : null;
  } catch {
    return null;
  }
}

function resolveStdMeridian(tzRaw, dt = null) {
  const tz = String(tzRaw ?? "").trim();
  const low = tz.toLowerCase();
  if (!low || low === "asia/ho_chi_minh" || low === "asia/saigon" || low === "etc/gmt-7") {
    return VN_CIVIL_MERIDIAN;
  }
  if (low === "etc/gmt-8") return 120.0;
  if (low === "utc") return 0.0;
  if (low === "asia/hong_kong" || low === "asia/singapore" || low === "asia/shanghai") return 120.0;
  if (low === "asia/tokyo" || low === "asia/seoul") return 135.0;
  const offsetHours = resolveTzOffsetHours(tz, dt);
  return offsetHours === null ? null : offsetHours * 15.0;
}

function resolveLongitude() {
  const raw = props.birthLongitude;
  if (raw !== null && raw !== undefined && raw !== "" && typeof raw !== "boolean") {
    const lon = Number(raw);
    if (Number.isFinite(lon) && lon >= -180 && lon <= 180) {
      return { lon, label: `${lon.toFixed(2)}°E` };
    }
  }
  const provKey = normalizeProvince(props.birthProvince);
  if (provKey && Object.hasOwn(PROVINCE_LON, provKey)) {
    return { lon: PROVINCE_LON[provKey], label: String(props.birthProvince).trim() };
  }
  return null;
}

const cleanBirthName = computed(() => String(props.fullBirthName || "").normalize("NFC").replace(/\s+/g, " ").trim());
const cleanCurrentName = computed(() => String(props.currentName || "").normalize("NFC").replace(/\s+/g, " ").trim());
const hasName = computed(() => cleanBirthName.value.length >= 2 && /[A-Za-zÀ-ỹ]/.test(cleanBirthName.value));
const hasDifferentCurrentName = computed(
  () => Boolean(cleanCurrentName.value) && cleanCurrentName.value.toLowerCase() !== cleanBirthName.value.toLowerCase(),
);

const parsedBirthDate = computed(() => {
  return parseIsoDate(props.birthDate) || parseIsoDate(String(props.birthDatetimeLocal || "").slice(0, 10));
});

const localSnapshot = computed(() => {
  if (!hasName.value) return null;
  const birthExpr = computeNameNumber(cleanBirthName.value, "all");
  const birthSoul = computeNameNumber(cleanBirthName.value, "vowels");
  const birthPers = computeNameNumber(cleanBirthName.value, "consonants");
  const curExpr = hasDifferentCurrentName.value ? computeNameNumber(cleanCurrentName.value, "all") : null;
  const bd = parsedBirthDate.value;
  const lifePath = bd ? reduceNum(reduceNum(bd.month) + reduceNum(bd.day) + reduceNum(bd.year), true) : null;
  const py2027 = bd ? reduceNum(reduceNum(bd.month) + reduceNum(bd.day) + reduceNum(2027), false) : null;
  return {
    expression: birthExpr,
    soul_urge: birthSoul,
    personality: birthPers,
    current_expression: curExpr,
    life_path: lifePath,
    personal_year_2027: py2027,
  };
});

const effectiveSnapshot = computed(() => {
  if (!hasName.value) return null;
  const api = props.apiSnapshot && typeof props.apiSnapshot === "object" ? props.apiSnapshot : {};
  const loc = localSnapshot.value || {};
  return {
    life_path: api.life_path ?? loc.life_path ?? null,
    soul_urge: api.soul_urge ?? loc.soul_urge ?? null,
    personality: api.personality ?? loc.personality ?? null,
    expression: api.expression ?? loc.expression ?? null,
    personal_year_2027: api.personal_year_2027 ?? loc.personal_year_2027 ?? null,
    current_expression: loc.current_expression ?? null,
    fromServer: Boolean(api.expression || api.soul_urge || api.personality),
  };
});

const archetype = computed(() => {
  const num = effectiveSnapshot.value?.life_path ?? effectiveSnapshot.value?.expression;
  return num ? layHinhTuongThanSo(num) : null;
});

const metricTiles = computed(() => {
  const s = effectiveSnapshot.value;
  if (!s) return [];
  const list = [];
  if (s.life_path !== null) list.push({ id: "life_path", label: "Đường đời", value: s.life_path });
  if (s.expression !== null) list.push({ id: "expression", label: "Nét tên gốc", value: s.expression });
  if (s.soul_urge !== null) list.push({ id: "soul_urge", label: "Khát tâm", value: s.soul_urge });
  if (s.personality !== null) list.push({ id: "personality", label: "Nhân cách", value: s.personality });
  if (s.personal_year_2027 !== null) list.push({ id: "py2027", label: "Năm 2027", value: s.personal_year_2027 });
  return list;
});

const nameShiftHint = computed(() => {
  const s = effectiveSnapshot.value;
  if (!hasDifferentCurrentName.value || !s?.current_expression || !s?.expression) return "";
  if (s.current_expression === s.expression) {
    return `Tên thường gọi “${cleanCurrentName.value}” đồng nhịp với họ tên khai sinh (cùng số ${s.expression}).`;
  }
  return `Tên thường gọi “${cleanCurrentName.value}” mang sắc thái số ${s.current_expression}, bổ sung góc nhìn bên cạnh nét gốc số ${s.expression}.`;
});

const solarAlert = computed(() => {
  const dt = parseLocalDatetime(props.birthDatetimeLocal);
  if (!dt) return null;
  const civilMinutes = dt.hour * 60 + dt.minute;
  const civilBranch = BRANCH_NAMES[branchIndexForMinute(civilMinutes)];
  const lonInfo = resolveLongitude();
  const tzRaw = String(props.timezone ?? "").trim();
  const isLegacyGmt8 = tzRaw.toLowerCase() === "etc/gmt-8";

  if (!lonInfo) {
    const adjustedMinutes = isLegacyGmt8 ? civilMinutes - 60 : civilMinutes;
    const adjustedBranch = BRANCH_NAMES[branchIndexForMinute(adjustedMinutes)];
    const adjustedDist = Math.abs((((adjustedMinutes % 120) + 120) % 120) - 60);
    if (adjustedDist > SOLAR_BOUNDARY_MINUTES) return null;
    if (isLegacyGmt8) {
      return {
        crossed: false,
        title: "Giờ sinh sát mép đổi canh (±18 phút)",
        detail: `Giờ ghi trên giấy ${formatHHMM(civilMinutes)} (đồng hồ lịch sử lùi 1 giờ thành ${formatHHMM(adjustedMinutes)}, canh ${adjustedBranch}) chỉ cách mốc đổi canh ${adjustedDist} phút. Bạn nên đối chiếu lại giờ sinh.`,
      };
    }
    return {
      crossed: false,
      title: "Giờ sinh sát mép đổi canh (±18 phút)",
      detail: `Giờ sinh ${formatHHMM(civilMinutes)} (canh ${civilBranch}) cách mốc đổi canh khoảng ${adjustedDist} phút. Chưa có tỉnh/thành nơi sinh để bù kinh độ Mặt Trời.`,
    };
  }

  const meridian = resolveStdMeridian(tzRaw, dt);
  if (meridian === null) return null;
  const deltaDeg = ((((lonInfo.lon - meridian + 180.0) % 360.0) + 360.0) % 360.0) - 180.0;
  const offsetMin = Math.round(deltaDeg * 4.0 + equationOfTimeMinutes(dt.year, dt.month, dt.day));
  const solarMinutes = civilMinutes + offsetMin;
  const solarBranch = BRANCH_NAMES[branchIndexForMinute(solarMinutes)];
  const solarDist = Math.abs((((solarMinutes % 120) + 120) % 120) - 60);
  const crossed = solarBranch !== civilBranch;

  if (!crossed && solarDist > SOLAR_BOUNDARY_MINUTES) return null;

  const sign = offsetMin >= 0 ? "+" : "";
  if (crossed) {
    return {
      crossed: true,
      title: "Giờ Mặt Trời vượt qua ranh đổi canh",
      detail: `Tại ${lonInfo.label} (lệch ${sign}${offsetMin} phút), giờ ${formatHHMM(civilMinutes)} (${civilBranch}) đổi sang khoảng ${formatHHMM(solarMinutes)} (${solarBranch}). Bạn nên soát lại giờ sinh cho chắc chắn.`,
    };
  }
  return {
    crossed: false,
    title: "Giờ Mặt Trời sát mép đổi canh (±18 phút)",
    detail: `Tại ${lonInfo.label} (lệch ${sign}${offsetMin} phút), giờ Mặt Trời khoảng ${formatHHMM(solarMinutes)} (${solarBranch}), chỉ cách mốc đổi canh ${solarDist} phút.`,
  };
});

const shouldRender = computed(() => hasName.value || Boolean(solarAlert.value));
</script>

<template>
  <section
    v-if="shouldRender"
    class="smm-card"
    :class="{ 'smm-solar-only': !hasName && solarAlert }"
    data-test="soul-name-mirror-card"
    aria-label="Gương Họ Tên và lưu ý Giờ Mặt Trời"
  >
    <div v-if="hasName" class="smm-main">
      <header class="smm-head">
        <div class="smm-head-copy">
          <span class="smm-eyebrow">Gương Họ Tên</span>
          <h3 class="smm-title" data-test="smm-birth-name">{{ cleanBirthName }}</h3>
          <p v-if="hasDifferentCurrentName" class="smm-sub" data-test="smm-current-name">
            Tên thường gọi: <strong>{{ cleanCurrentName }}</strong>
          </p>
        </div>
        <span class="smm-source-badge">
          {{ effectiveSnapshot?.fromServer ? "Đã đồng bộ bảng tính" : "Tính cố định tại máy" }}
        </span>
      </header>

      <div v-if="metricTiles.length" class="smm-metrics" data-test="smm-metrics">
        <div v-for="tile in metricTiles" :key="tile.id" class="smm-tile" :data-test="`smm-tile-${tile.id}`">
          <span class="smm-tile-val">{{ tile.value }}</span>
          <span class="smm-tile-label">{{ tile.label }}</span>
        </div>
      </div>

      <p v-if="nameShiftHint" class="smm-note" data-test="smm-name-shift">{{ nameShiftHint }}</p>
      <p v-if="archetype" class="smm-archetype" data-test="smm-archetype">
        <strong>{{ archetype.nhan }}:</strong> {{ archetype.thien_nhien }}
      </p>
      <p class="smm-footnote">
        Đối chiếu từ bảng chữ cái cố định, giữ nguyên khi tải lại trang để bạn tự ngẫm nhịp riêng.
      </p>
    </div>

    <div
      v-if="solarAlert"
      class="smm-solar"
      :class="{ 'is-crossed': solarAlert.crossed }"
      role="status"
      data-test="smm-solar-warning"
    >
      <div class="smm-solar-copy">
        <strong class="smm-solar-title">{{ solarAlert.title }}</strong>
        <p class="smm-solar-detail">{{ solarAlert.detail }}</p>
      </div>
      <button
        type="button"
        class="smm-solar-btn"
        data-test="smm-open-tim-gio"
        @click="emit('open-tim-gio-sinh')"
      >
        Soát lại giờ sinh
      </button>
    </div>
  </section>
</template>

<style scoped>
.smm-card {
  box-sizing: border-box;
  width: 100%;
  max-width: 100%;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px 18px;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-jade);
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  font-family: var(--font-sans);
  overflow-wrap: break-word;
}

.smm-card.smm-solar-only {
  padding: 12px 14px;
  border-left-color: var(--read-vermilion);
  background: var(--read-bg-soft);
}

.smm-main {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
}

.smm-head {
  display: flex;
  flex-wrap: wrap;
  align-items: flex-start;
  justify-content: space-between;
  gap: 8px 12px;
}

.smm-head-copy {
  flex: 1 1 200px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.smm-eyebrow {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}

.smm-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(1.18rem * var(--reading-scale, 1));
  font-weight: 800;
  line-height: 1.3;
  color: var(--read-heading);
}

.smm-sub {
  margin: 0;
  font-size: calc(0.86rem * var(--reading-scale, 1));
  color: var(--read-text-soft);
}

.smm-source-badge {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-note-bg);
  color: var(--read-note-accent);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  white-space: nowrap;
}

.smm-metrics {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(92px, 1fr));
  gap: 8px;
}

.smm-tile {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  padding: 10px 8px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  text-align: center;
  min-width: 0;
}

.smm-tile-val {
  font-family: var(--font-display);
  font-size: calc(1.3rem * var(--reading-scale, 1));
  font-weight: 800;
  line-height: 1.15;
  color: var(--read-heading);
}

.smm-tile-label {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.25;
  color: var(--read-text-dim);
}

.smm-note,
.smm-archetype,
.smm-footnote {
  margin: 0;
  font-size: calc(0.88rem * var(--reading-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
}

.smm-archetype strong {
  color: var(--read-heading);
}

.smm-footnote {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  color: var(--read-text-dim);
}

.smm-solar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
}

.smm-solar.is-crossed {
  border-color: var(--read-vermilion);
  background: var(--read-vermilion-soft);
}

.smm-solar-copy {
  flex: 1 1 220px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.smm-solar-title {
  font-size: calc(0.86rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-vermilion-text);
}

.smm-solar-detail {
  margin: 0;
  font-size: calc(0.84rem * var(--reading-scale, 1));
  line-height: 1.48;
  color: var(--read-text);
}

.smm-solar-btn {
  box-sizing: border-box;
  min-height: 44px;
  min-width: 44px;
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-surface-elevated);
  color: var(--read-vermilion-text);
  font-family: var(--font-sans);
  font-size: calc(0.84rem * var(--reading-scale, 1));
  font-weight: 600;
  line-height: 1.25;
  cursor: pointer;
}

.smm-solar-btn:hover {
  border-color: var(--read-han);
  color: var(--read-heading);
}

.smm-solar-btn:focus-visible {
  outline: 2px solid var(--read-accent);
  outline-offset: 2px;
}

@media (max-width: 420px) {
  .smm-card {
    padding: 14px 12px;
  }

  .smm-metrics {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .smm-solar-btn {
    width: 100%;
    text-align: center;
  }
}

@media (prefers-reduced-motion: reduce) {
  .smm-solar-btn {
    transition: none;
  }
}
</style>
