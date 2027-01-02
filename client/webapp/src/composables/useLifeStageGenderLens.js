/**
 * Lăng kính Giai đoạn đời & Giới tính (ADR-0060 — P0 lõi độc lập).
 *
 * Mục tiêu:
 * - Đặt "cái tôi" và giai đoạn sống của người đọc lên trước khi sắp xếp nội dung.
 * - Khóa cứng lọc giới tính để tuyệt đối không hiển thị lời luận lệch giới tính.
 * - Tự đề xuất phóng chữ +15% (`fontScale: 1.15`, `autoLargeFont: true`) cho nhóm 56+
 *   để người gọi có thể áp vào `useReadingPrefs().scale` mà không phá cỡ chữ tay.
 * - Hoàn toàn cục bộ (0 mạng, 0 LLM, 0 PII).
 */
import { computed, unref } from "vue";

export const CONCERN_CHIPS = Object.freeze([
  Object.freeze({
    id: "su_nghiep",
    label: "Sự nghiệp",
    domain: "su_nghiep",
    hint: "Hướng đi, vai trò & công việc",
  }),
  Object.freeze({
    id: "tien_bac",
    label: "Tiền bạc",
    domain: "tai_chinh",
    hint: "Dòng tiền, tích lũy & rủi ro",
  }),
  Object.freeze({
    id: "tinh_cam",
    label: "Tình cảm",
    domain: "tinh_cam_gia_dao",
    hint: "Gắn kết, gia đạo & cộng sự",
  }),
  Object.freeze({
    id: "suc_khoe",
    label: "Sức khỏe",
    domain: "suc_khoe",
    hint: "Năng lượng, giấc ngủ & dưỡng sinh",
  }),
  Object.freeze({
    id: "quyet_dinh",
    label: "Quyết định",
    domain: "thoi_diem_phuong_vi",
    hint: "Chọn thời điểm & bước ngoặt",
  }),
]);

const VALID_BACKEND_DOMAINS = new Set([
  "tong_quan",
  "su_nghiep",
  "tai_chinh",
  "tinh_cam_gia_dao",
  "suc_khoe",
  "thoi_diem_phuong_vi",
]);

const CONCERN_DOMAIN_MAP = Object.freeze(
  Object.fromEntries(CONCERN_CHIPS.map((c) => [c.id, c.domain])),
);

export const LIFE_STAGES = Object.freeze({
  khoi_lap: Object.freeze({
    stage: "khoi_lap",
    label: "Khởi lập",
    ageRange: "18–25",
    priorities: Object.freeze([
      "Năng lực bẩm sinh",
      "Hướng nghề/học",
      "Rung động & Kết nối",
    ]),
    autoLargeFont: false,
    fontScale: 1.0,
    concernOrder: Object.freeze([
      "su_nghiep",
      "tinh_cam",
      "tien_bac",
      "quyet_dinh",
      "suc_khoe",
    ]),
  }),
  but_pha: Object.freeze({
    stage: "but_pha",
    label: "Bứt phá & Dựng nghiệp",
    ageRange: "26–39",
    priorities: Object.freeze([
      "Đòn bẩy Sự nghiệp & Tiền bạc 2027",
      "Chống cạn pin",
      "Bạn đời/Gia đình nhỏ",
    ]),
    autoLargeFont: false,
    fontScale: 1.0,
    concernOrder: Object.freeze([
      "su_nghiep",
      "tien_bac",
      "tinh_cam",
      "quyet_dinh",
      "suc_khoe",
    ]),
  }),
  giu_co_nghiep: Object.freeze({
    stage: "giu_co_nghiep",
    label: "Giữ cơ nghiệp & Chuyển giao",
    ageRange: "40–55",
    priorities: Object.freeze([
      "Giữ lộc & Quản trị cộng sự",
      "Gia đạo & Con cái",
      "Sức khỏe chuyển vận",
    ]),
    autoLargeFont: false,
    fontScale: 1.0,
    concernOrder: Object.freeze([
      "tien_bac",
      "tinh_cam",
      "suc_khoe",
      "su_nghiep",
      "quyet_dinh",
    ]),
  }),
  an_hoa: Object.freeze({
    stage: "an_hoa",
    label: "An hòa & Dưỡng sinh",
    ageRange: "56+",
    priorities: Object.freeze([
      "Sức khỏe Đông Y theo mùa",
      "Phúc đức con cháu",
      "Điểm tựa an tâm",
    ]),
    autoLargeFont: true,
    fontScale: 1.15,
    concernOrder: Object.freeze([
      "suc_khoe",
      "tinh_cam",
      "quyet_dinh",
      "tien_bac",
      "su_nghiep",
    ]),
  }),
  chung: Object.freeze({
    stage: "chung",
    label: "Góc nhìn chung",
    ageRange: "chung",
    priorities: Object.freeze([
      "Tổng quan nhịp sống",
      "Điểm mạnh tự nhiên",
      "Cân bằng sinh hoạt",
    ]),
    autoLargeFont: false,
    fontScale: 1.0,
    concernOrder: Object.freeze([
      "su_nghiep",
      "tien_bac",
      "tinh_cam",
      "suc_khoe",
      "quyet_dinh",
    ]),
  }),
});

const FORBIDDEN_PHRASES_BY_GENDER = Object.freeze({
  nam: Object.freeze([
    "nữ mệnh",
    "phái nữ",
    "khắc chồng",
    "tái giá",
    "đàn bà",
  ]),
  "nữ": Object.freeze([
    "nam mệnh",
    "phái nam",
    "khắc vợ",
    "đàn ông",
  ]),
});

function _escapeRegex(str) {
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function _buildPhraseRegex(phrases) {
  const joined = phrases.map((p) => _escapeRegex(p.normalize("NFC"))).join("|");
  return new RegExp(`(?:^|[^\\p{L}\\p{N}])(?:${joined})(?:$|[^\\p{L}\\p{N}])`, "iu");
}

const FORBIDDEN_REGEX_BY_GENDER = Object.freeze({
  nam: _buildPhraseRegex(FORBIDDEN_PHRASES_BY_GENDER.nam),
  "nữ": _buildPhraseRegex(FORBIDDEN_PHRASES_BY_GENDER["nữ"]),
});

/**
 * Chuẩn hóa giới tính (chịu cả NFD/NFC, hoa/thường, alias tiếng Anh ngắn).
 * Trả `"nam" | "nữ" | null`.
 */
export function normalizeGender(raw) {
  if (typeof raw !== "string") return null;
  const cleaned = raw.normalize("NFC").replace(/\s+/g, " ").trim().toLowerCase();
  if (!cleaned) return null;
  if (cleaned === "nam" || cleaned === "male" || cleaned === "m") return "nam";
  if (cleaned === "nữ" || cleaned === "nu" || cleaned === "female" || cleaned === "f") return "nữ";
  return null;
}

/**
 * Kiểm tra một đoạn văn bản có hợp lăng kính giới tính của hồ sơ hay không.
 * - Hồ sơ `"nam"`: chặn `"nữ mệnh"`, `"phái nữ"`, `"khắc chồng"`, `"tái giá"`, `"đàn bà"`.
 * - Hồ sơ `"nữ"`: chặn `"nam mệnh"`, `"phái nam"`, `"khắc vợ"`, `"đàn ông"`.
 * - Giới tính chưa rõ (`null`) hoặc văn bản rỗng: giữ nguyên (`true`).
 */
export function matchesGenderLens(text, gender) {
  const normGender = normalizeGender(gender);
  if (!normGender) return true;
  if (typeof text !== "string" || !text.trim()) return true;
  const normText = text.normalize("NFC").replace(/\s+/g, " ").trim();
  const re = FORBIDDEN_REGEX_BY_GENDER[normGender];
  return re ? !re.test(normText) : true;
}

/**
 * Chuyển mã chip mối bận tâm (`su_nghiep`, `tien_bac`, `tinh_cam`, `suc_khoe`, `quyet_dinh`)
 * sang `domain` hợp lệ của `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem`.
 */
export function concernToDomain(concernId, fallbackDomain = "tong_quan") {
  const key = typeof concernId === "string" ? concernId.trim() : "";
  if (CONCERN_DOMAIN_MAP[key]) return CONCERN_DOMAIN_MAP[key];
  if (VALID_BACKEND_DOMAINS.has(key)) return key;
  const fb = typeof fallbackDomain === "string" ? fallbackDomain.trim() : "";
  return VALID_BACKEND_DOMAINS.has(fb) ? fb : "tong_quan";
}

function _parseBirthYear(birthDatetimeLocal) {
  if (typeof birthDatetimeLocal !== "string") return null;
  const match = birthDatetimeLocal.trim().match(/^(\d{4})(?:$|[-/T\s])/);
  if (!match) return null;
  const year = Number.parseInt(match[1], 10);
  if (!Number.isFinite(year) || year < 1900) return null;
  return year;
}

function _resolveReferenceYear(referenceYear) {
  if (referenceYear === null || referenceYear === undefined || referenceYear === "") {
    return new Date().getFullYear();
  }
  const n = Number(referenceYear);
  if (Number.isInteger(n) && n >= 1900 && n <= 2200) return n;
  return new Date().getFullYear();
}

/**
 * Xác định giai đoạn đời theo tuổi (4 nhóm chuẩn ADR-0060 + fallback an toàn `chung`).
 */
export function resolveLifeStage(input = {}) {
  const opts = input && typeof input === "object" ? input : {};
  const birthYear = _parseBirthYear(opts.birthDatetimeLocal);
  const refYear = _resolveReferenceYear(opts.referenceYear);

  if (birthYear === null || birthYear > refYear) {
    return {
      age: null,
      ...LIFE_STAGES.chung,
      priorities: [...LIFE_STAGES.chung.priorities],
      concernOrder: [...LIFE_STAGES.chung.concernOrder],
    };
  }

  const age = refYear - birthYear;
  if (!Number.isFinite(age) || age > 130) {
    return {
      age: null,
      ...LIFE_STAGES.chung,
      priorities: [...LIFE_STAGES.chung.priorities],
      concernOrder: [...LIFE_STAGES.chung.concernOrder],
    };
  }

  let profile = LIFE_STAGES.chung;
  if (age >= 18 && age <= 25) profile = LIFE_STAGES.khoi_lap;
  else if (age >= 26 && age <= 39) profile = LIFE_STAGES.but_pha;
  else if (age >= 40 && age <= 55) profile = LIFE_STAGES.giu_co_nghiep;
  else if (age >= 56) profile = LIFE_STAGES.an_hoa;

  return {
    age,
    ...profile,
    priorities: [...profile.priorities],
    concernOrder: [...profile.concernOrder],
  };
}

/**
 * Composable phản ứng theo hồ sơ đang xem (`activePersonRef`).
 * Chấp nhận `Ref`, `ComputedRef`, getter function hoặc object thuần.
 */
export function useLifeStageGenderLens(activePersonRef, options = {}) {
  const person = computed(() => {
    const raw = typeof activePersonRef === "function" ? activePersonRef() : unref(activePersonRef);
    return raw && typeof raw === "object" && !Array.isArray(raw) ? raw : null;
  });

  const lens = computed(() => {
    const refYearRaw =
      typeof options.referenceYear === "function"
        ? options.referenceYear()
        : unref(options.referenceYear);
    return resolveLifeStage({
      birthDatetimeLocal: person.value?.birth_datetime_local || "",
      referenceYear: refYearRaw,
    });
  });

  const age = computed(() => lens.value.age);
  const stage = computed(() => lens.value.stage);
  const gender = computed(() => normalizeGender(person.value?.gender));
  const autoLargeFont = computed(() => lens.value.autoLargeFont);
  const fontScale = computed(() => lens.value.fontScale);
  const concernOrder = computed(() => lens.value.concernOrder);

  return {
    age,
    stage,
    gender,
    lens,
    autoLargeFont,
    fontScale,
    concernOrder,
  };
}
