/**
 * Nhịp điệu tri kỷ đọc chậm tự nhiên — 100% tất định (< 30ms), không gọi mô hình ngôn ngữ lớn,
 * không dùng khung hội thoại, không hiển thị tiền ảo.
 *
 * Mọi chuỗi hiển thị dùng ngôn ngữ đời thường, ấm áp và tôn trọng người đọc;
 * chỉ gợi mở quan sát bản thân chứ không phán đoán hay khẳng định tương lai.
 */
import { computed, ref, toValue, watch } from "vue";

export const CADENCE_DEFER_KEY = "yi.soulmate-cadence.deferred.v1";
export const MAX_VISIBLE_BRIDGES = 2;
export const BRIDGE_CONFIRM_HIDE_MS = 1500;
const SAFE_SEGMENT_RE = /^[A-Za-z0-9_-]{1,64}$/;

export const CADENCE_ROLES = Object.freeze([
  Object.freeze({
    id: "chu_dn",
    label: "Chủ doanh nghiệp",
    hint: "Tự gánh quyết định, dòng tiền và nhịp đội ngũ",
  }),
  Object.freeze({
    id: "quan_ly",
    label: "Quản lý",
    hint: "Điều phối mục tiêu trên và áp lực vận hành bên dưới",
  }),
  Object.freeze({
    id: "chuyen_gia",
    label: "Chuyên gia",
    hint: "Làm sâu nghề, giữ chuẩn chất lượng và uy tín cá nhân",
  }),
  Object.freeze({
    id: "nhan_vien",
    label: "Nhân viên",
    hint: "Giữ nhịp công việc đều và tìm chỗ đứng rõ ràng hơn",
  }),
  Object.freeze({
    id: "sinh_vien",
    label: "Sinh viên",
    hint: "Thử nghiệm năng lực thật và chọn hướng bước đầu",
  }),
  Object.freeze({
    id: "tu_do",
    label: "Làm tự do",
    hint: "Tự kiếm việc, tự giữ lịch và tự cân bằng thu chi",
  }),
]);

export const CADENCE_INDUSTRIES = Object.freeze([
  Object.freeze({
    id: "thuong_mai_xnk",
    label: "Thương mại & XNK",
    element: "Thủy / Kim",
    hint: "Luân chuyển hàng hóa, tiến độ giao nhận và biên lợi nhuận",
  }),
  Object.freeze({
    id: "tai_chinh_bds",
    label: "Tài chính & BĐS",
    element: "Kim / Thổ",
    hint: "Chu kỳ vốn, độ an toàn pháp lý và niềm tin dài hạn",
  }),
  Object.freeze({
    id: "cong_nghe_sx",
    label: "Công nghệ & Sản xuất",
    element: "Hỏa / Kim",
    hint: "Quy trình chuẩn, tốc độ cải tiến và độ bền vận hành",
  }),
  Object.freeze({
    id: "y_duoc_giao_duc",
    label: "Y dược & Giáo dục",
    element: "Mộc",
    hint: "Chăm sóc con người, tích lũy bền bỉ và giữ ranh giới sức lực",
  }),
  Object.freeze({
    id: "nghe_thuat_tt",
    label: "Nghệ thuật & Truyền thông",
    element: "Hỏa / Mộc",
    hint: "Cảm hứng sáng tạo, sự chú ý của công chúng và nhịp nghỉ",
  }),
  Object.freeze({
    id: "dich_vu_doi_song",
    label: "Dịch vụ & Đời sống",
    element: "Thổ / Thủy",
    hint: "Trải nghiệm từng vị khách, sự chỉn chu mỗi ngày và nhân sự trực tiếp",
  }),
]);

export const LIFE_CONCERN_CARDS = Object.freeze([
  Object.freeze({
    id: "mo_rong_lam_an",
    label: "Mở rộng làm ăn",
    hint: "Đang cân nhắc thêm quy mô, mặt hàng hoặc cộng sự",
  }),
  Object.freeze({
    id: "doi_viec",
    label: "Đổi việc",
    hint: "Muốn rời guồng cũ hoặc bước sang môi trường khác",
  }),
  Object.freeze({
    id: "giu_an_toan_tien",
    label: "Giữ an toàn tiền",
    hint: "Ưu tiên phòng thủ dòng tiền, giảm khoản rủi ro",
  }),
  Object.freeze({
    id: "go_khuc_mac_tinh_cam",
    label: "Gỡ khúc mắc tình cảm",
    hint: "Cần khoảng lặng hiểu nhau hơn trong mối quan hệ gần",
  }),
  Object.freeze({
    id: "huong_di_con_cai",
    label: "Hướng đi con cái",
    hint: "Muốn đồng hành cùng con đúng sức và đúng nhịp tuổi",
  }),
  Object.freeze({
    id: "hoi_phuc_nang_luong",
    label: "Hồi phục năng lượng",
    hint: "Đang mỏi sức, cần sắp lại lịch nghỉ và bỏ bớt gánh nặng",
  }),
]);

// Ánh xạ TRUNG THỰC 1-1 từ thẻ tâm sự sang khóa `ACTIVE_DILEMMAS` (chỉ giữ mục đồng nghĩa thật,
// tuyệt đối không ép `giu_an_toan_tien` -> `ky_hop_dong` hay `huong_di_con_cai` -> `tinh_cam`).
export const CONCERN_TO_EXACT_DILEMMA = Object.freeze({
  doi_viec: "doi_viec",
  go_khuc_mac_tinh_cam: "tinh_cam",
  hoi_phuc_nang_luong: "can_pin",
});

// Ánh xạ thẻ tâm sự sang `domain` chuẩn của `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem`.
export const CONCERN_TO_DOMAIN = Object.freeze({
  mo_rong_lam_an: "su_nghiep",
  doi_viec: "su_nghiep",
  giu_an_toan_tien: "tai_chinh",
  go_khuc_mac_tinh_cam: "tinh_cam_gia_dao",
  huong_di_con_cai: "tinh_cam_gia_dao",
  hoi_phuc_nang_luong: "suc_khoe",
});

// Giữ khớp 1-1 với danh sách tỉnh/thành dùng trong hệ thống để đồng bộ nơi sinh/nơi ở.
export const CADENCE_PROVINCES = Object.freeze(
  [
    "Điện Biên",
    "Lào Cai",
    "Sơn La",
    "Cà Mau",
    "Cần Thơ",
    "Hà Nội",
    "Thanh Hóa",
    "Nghệ An",
    "Hải Phòng",
    { label: "TP. Hồ Chí Minh", value: "Hồ Chí Minh" },
    "Bình Dương",
    "Đồng Nai",
    "Thừa Thiên Huế",
    "Lâm Đồng",
    "Đắk Lắk",
    "Đà Nẵng",
    "Quảng Ngãi",
    "Khánh Hòa",
    "Bình Định",
    "Phú Yên",
  ].map((item) =>
    typeof item === "string"
      ? Object.freeze({ label: item, value: item })
      : Object.freeze(item),
  ),
);

export const CADENCE_BEATS = Object.freeze([
  Object.freeze({
    id: "beat_1_name",
    order: 1,
    tierRange: "Tầng 1 → Tầng 2",
    eyebrow: "Bản sắc cốt khí",
    title: "Thêm tên gọi để mở tầng Khát Tâm và Nhân Cách",
    subtitle:
      "Họ tên khai sinh giữ nhịp gốc, tên thường gọi chạm vào cách bạn bước ra đời sống. Đối chiếu thẳng từ phép tính cố định để thấy phần bù khuyết và Năm Cá Nhân 2027.",
    submitLabel: "Lưu tên gọi",
    deferLabel: "Để lúc khác",
    targetEndpoint: "/api/than-so/cast",
    targetMethod: "POST",
    fields: Object.freeze(["full_birth_name", "current_name"]),
  }),
  Object.freeze({
    id: "beat_2_career_place",
    order: 2,
    tierRange: "Tầng 2 → Tầng 3 & Tầng 4 (6×6)",
    eyebrow: "Công việc & nơi ở 2027",
    title: "Bạn đang đứng ở vai nào trong công việc?",
    subtitle:
      "Chạm một vị thế, một mảng nghề và nơi đang sống để phần đọc gắn sát nhịp sinh hoạt thật của bạn hơn.",
    submitLabel: "Giữ góc nhìn này",
    deferLabel: "Để lúc khác",
    targetEndpoint: null,
    targetMethod: null,
    fields: Object.freeze(["role", "industry", "province"]),
  }),
  Object.freeze({
    id: "beat_3_dilemma_check",
    order: 3,
    tierRange: "Tầng 5 & Tầng 6",
    eyebrow: "Đối chiếu đời thực",
    title: "Đoạn này có gần với điều bạn đang trải qua?",
    subtitle:
      "Một cái gật đầu thật lòng giúp phần đọc bớt lan man và chạm đúng chuyện bạn đang bận tâm nhất.",
    submitLabel: "Ghi nhận cảm nhận",
    deferLabel: "Để lúc khác",
    targetEndpoint: null,
    targetMethod: null,
    fields: Object.freeze(["nod", "concern"]),
  }),
  Object.freeze({
    id: "beat_4_season_return",
    order: 4,
    tierRange: "Tầng 7, 8 & 9",
    eyebrow: "Nhịp 24 Tiết Khí",
    title: "Để dành một dòng chiêm nghiệm cho đầu tháng Âm lịch",
    subtitle:
      "Khi quay lại lần sau, bạn có thể thêm hồ sơ người thương cho góc Gia Đạo hoặc ghé Phòng Tự Soi không lưu ảnh để quan sát mình thật chậm.",
    submitLabel: "Hẹn dịp sau",
    deferLabel: "Để lúc khác",
    targetEndpoint: null,
    targetMethod: null,
    fields: Object.freeze(["season_opt_in"]),
  }),
]);

const VALID_BEAT_IDS = new Set(CADENCE_BEATS.map((item) => item.id));

function createSafeMap(entries) {
  const map = Object.create(null);
  for (const [key, value] of entries) {
    map[key] = value;
  }
  return Object.freeze(map);
}

function safeLookup(map, key) {
  if (typeof key !== "string" || !key) return "";
  return Object.hasOwn(map, key) ? map[key] : "";
}

const ROLE_LABEL = createSafeMap(CADENCE_ROLES.map((item) => [item.id, item.label]));
const INDUSTRY_LABEL = createSafeMap(CADENCE_INDUSTRIES.map((item) => [item.id, item.label]));
const CONCERN_LABEL = createSafeMap(LIFE_CONCERN_CARDS.map((item) => [item.id, item.label]));

const ROLE_ECHO = createSafeMap([
  [
    "chu_dn",
    "Ở vị thế tự cầm lái, thứ bào mòn nhất thường không nằm ở khối lượng việc mà ở những quyết định phải chốt một mình lúc thông tin chưa đủ.",
  ],
  [
    "quan_ly",
    "Đứng giữa kỳ vọng của cấp trên và nhịp sức của đội ngũ, bạn dễ gánh thay phần việc lẽ ra cần giao lại cho rõ ranh giới.",
  ],
  [
    "chuyen_gia",
    "Với người đi bằng chuyên môn sâu, giữ được tiêu chuẩn nghề mà không tự kiệt sức trước các yêu cầu gấp là bài toán quen thuộc.",
  ],
  [
    "nhan_vien",
    "Khi mỗi ngày đều chạy theo đầu việc được giao, điều bạn cần nhất thường là nhìn rõ đâu là kỹ năng đáng tích lũy cho chặng kế tiếp.",
  ],
  [
    "sinh_vien",
    "Giai đoạn mới mở cánh cửa đầu đời luôn đi kèm cảm giác sốt ruột; cứ thử từng việc nhỏ để biết mình hợp nhịp làm việc nào thật.",
  ],
  [
    "tu_do",
    "Tự do lịch trình luôn đi kèm áp lực tự giữ nguồn thu đều đặn, nên một khoảng đệm an toàn sẽ giúp tâm trí nhẹ hơn hẳn.",
  ],
]);

const INDUSTRY_ECHO = createSafeMap([
  [
    "thuong_mai_xnk",
    "Trong mạch thương mại và giao nhận, chỉ cần lệch một nhịp tiến độ hay tỷ giá là cả chuỗi phía sau bị dồn áp lực theo.",
  ],
  [
    "tai_chinh_bds",
    "Với mảng tài chính và bất động sản, giữ cái đầu lạnh trước chu kỳ vốn quan trọng hơn việc chạy theo từng đợt sóng ngắn.",
  ],
  [
    "cong_nghe_sx",
    "Mảng công nghệ và sản xuất đòi hỏi vừa cải tiến nhanh vừa giữ nền quy trình chắc, kẻo sửa lỗi mới lại chồng lên việc cũ.",
  ],
  [
    "y_duoc_giao_duc",
    "Làm nghề chăm sóc và dạy dỗ con người cần sự bền bỉ thầm lặng; nếu không tự chừa khoảng nghỉ, rất dễ cho đi tới lúc cạn sức.",
  ],
  [
    "nghe_thuat_tt",
    "Trong nghề sáng tạo và truyền thông, năng lượng lên xuống theo cảm hứng nên việc giữ nếp làm việc ổn định còn quý hơn đợi đúng lúc thăng hoa.",
  ],
  [
    "dich_vu_doi_song",
    "Nghề dịch vụ sống bằng sự chỉn chu lặp lại mỗi ngày; chỉ cần giữ trọn trải nghiệm của từng vị khách quen là nền tảng đã vững dần.",
  ],
]);

const CONCERN_ECHO = createSafeMap([
  [
    "mo_rong_lam_an",
    "Trước khi mở thêm quy mô, bạn thử viết ra hai điều kiện tối thiểu cần giữ vững để dù nhịp chậm hơn kế hoạch vẫn còn đường xoay.",
  ],
  [
    "doi_viec",
    "Khi nghĩ tới chuyện rẽ hướng, tách rõ phần mình muốn rời bỏ và phần mình thực sự muốn bước tới sẽ giúp quyết định nhẹ hơn nhiều.",
  ],
  [
    "giu_an_toan_tien",
    "Đặt ưu tiên giữ an toàn dòng tiền lúc này là lựa chọn tỉnh táo; bạn có thể rà lại các khoản chi định kỳ trước khi nghĩ tới chuyện tăng thêm.",
  ],
  [
    "go_khuc_mac_tinh_cam",
    "Trong chuyện tình cảm gần gũi, đôi khi một câu nói chậm lại để nghe hết ý nhau lại tháo được nút thắt mà tranh luận mãi chưa xong.",
  ],
  [
    "huong_di_con_cai",
    "Đồng hành cùng con bền nhất là giữ nhịp lắng nghe và làm điểm tựa vững, thay vì cố xếp sẵn mọi bước đi thay con.",
  ],
  [
    "hoi_phuc_nang_luong",
    "Nếu thấy người mỏi kéo dài, việc bớt một đầu việc chưa gấp ngay tuần này thường hiệu quả hơn cố gồng để hoàn thành tất cả.",
  ],
]);

function cleanText(value, maxLen = 120) {
  if (typeof value !== "string") return "";
  return value.trim().slice(0, maxLen);
}

function toIdSet(input) {
  if (!input) return new Set();
  if (input instanceof Set) return new Set([...input].map((x) => cleanText(String(x))));
  if (Array.isArray(input)) return new Set(input.map((x) => cleanText(String(x))));
  return new Set();
}

function sanitizeSegment(raw) {
  const cleaned = cleanText(raw == null ? "" : String(raw), 64);
  if (!cleaned || cleaned.includes("..")) return "";
  return SAFE_SEGMENT_RE.test(cleaned) ? cleaned : "";
}

function isValidIsoDate(raw) {
  const cleaned = cleanText(raw, 20);
  if (cleaned.length !== 10 || cleaned[4] !== "-" || cleaned[7] !== "-") return false;
  const yearStr = cleaned.slice(0, 4);
  const monthStr = cleaned.slice(5, 7);
  const dayStr = cleaned.slice(8, 10);
  if (!/^\d{4}$/.test(yearStr) || !/^\d{2}$/.test(monthStr) || !/^\d{2}$/.test(dayStr)) {
    return false;
  }
  const year = Number(yearStr);
  const month = Number(monthStr);
  const day = Number(dayStr);
  if (year < 1900 || year > 2100 || month < 1 || month > 12 || day < 1 || day > 31) {
    return false;
  }
  const check = new Date(Date.UTC(year, month - 1, day));
  return (
    check.getUTCFullYear() === year &&
    check.getUTCMonth() === month - 1 &&
    check.getUTCDate() === day
  );
}

/**
 * Tạo khóa lưu cục bộ cô lập theo tài khoản/hồ sơ:
 * - Đã đăng nhập (isAuthenticated hoặc có userId) và đủ cả userId + personKey hợp lệ -> `:user:<userId>:<personKey>`
 * - Đã đăng nhập nhưng thiếu userId hoặc personKey hợp lệ -> `null` (chỉ giữ in-memory, tuyệt đối không ghi `:guest`)
 * - Khách chưa đăng nhập -> `:guest` (hoặc `:guest:<personKey>` khi có chọn hồ sơ cục bộ)
 */
export function resolveCadenceStorageKey({
  userId = "",
  personKey = "",
  isAuthenticated = false,
} = {}) {
  const rawUser = cleanText(userId == null ? "" : String(userId), 120);
  const safeUser = sanitizeSegment(rawUser);
  const rawPerson = cleanText(personKey == null ? "" : String(personKey), 120);
  const safePerson = sanitizeSegment(rawPerson);
  const signedIn = Boolean(isAuthenticated) || Boolean(rawUser);

  if (signedIn) {
    if (!safeUser || !safePerson) return null;
    return `${CADENCE_DEFER_KEY}:user:${safeUser}:${safePerson}`;
  }
  if (safePerson) {
    return `${CADENCE_DEFER_KEY}:guest:${safePerson}`;
  }
  return `${CADENCE_DEFER_KEY}:guest`;
}

/**
 * Chuẩn bị payload gửi thẳng `POST /api/than-so/cast` (không gọi LLM).
 * Chỉ trả payload khi có `full_birth_name` không rỗng và `birth_date` khớp ISO `YYYY-MM-DD`;
 * nếu thiếu hoặc không hợp lệ thì trả `null` để tránh gửi request gây HTTP 422.
 */
export function buildThanSoCastPayload(input = {}) {
  const safe = input && typeof input === "object" ? input : {};
  const fullBirthName = cleanText(safe.full_birth_name || safe.name, 120);
  const birthDate = cleanText(safe.birth_date, 20);
  if (!fullBirthName || !isValidIsoDate(birthDate)) return null;

  const currentName = cleanText(safe.current_name, 120);
  const rawYear = safe.target_year === null || safe.target_year === undefined || safe.target_year === ""
    ? 2027
    : Number(safe.target_year);
  const targetYear = Number.isFinite(rawYear)
    ? Math.max(1900, Math.min(2100, Math.trunc(rawYear)))
    : 2027;

  return {
    name: fullBirthName,
    birth_date: birthDate,
    current_name: currentName || null,
    target_year: targetYear,
    name_order: safe.name_order === "western" ? "western" : "vn",
  };
}

/**
 * Suy ra các nhịp cầu nối đã hoàn tất dựa trên hồ sơ chuẩn (từ server / localStorage)
 * để ẩn vĩnh viễn sau khi tải lại trang hoặc đăng nhập trên thiết bị khác (decisions/0064).
 */
export function computeCompletedBeatIds(layers = null, extraCompletedIds = []) {
  const safe = layers && typeof layers === "object" && !Array.isArray(layers) ? layers : {};
  const ids = new Set(filterValidBeatIds(Array.isArray(extraCompletedIds) ? extraCompletedIds : [...toIdSet(extraCompletedIds)]));

  if (cleanText(safe.full_name?.full_birth_name, 120)) {
    ids.add("beat_1_name");
  }
  if (
    cleanText(safe.career?.role, 40)
    || cleanText(safe.career?.industry, 40)
    || cleanText(safe.location?.living_city, 100)
  ) {
    ids.add("beat_2_career_place");
  }
  if (
    cleanText(safe.dilemma?.concern, 40)
    || cleanText(safe.dilemma?.active_dilemma, 40)
    || cleanText(safe.calibration?.outcome, 24)
  ) {
    ids.add("beat_3_dilemma_check");
  }
  if (safe.journal?.season_opt_in === true) {
    ids.add("beat_4_season_return");
  }

  return [...ids];
}

/**
 * Chọn tối đa 1–2 cầu nối hiển thị trong một lượt đọc theo đúng thứ tự 4 nhịp.
 * Bỏ qua các nhịp đã hoàn tất hoặc người đọc đã chọn "Để lúc khác".
 */
export function pickActiveBridges({
  completedIds = [],
  deferredIds = [],
  sessionLimit = MAX_VISIBLE_BRIDGES,
} = {}) {
  const doneSet = toIdSet(completedIds);
  const deferSet = toIdSet(deferredIds);
  const parsedLimit = Number(sessionLimit);
  const cap = Number.isFinite(parsedLimit)
    ? Math.max(0, Math.min(MAX_VISIBLE_BRIDGES, Math.floor(parsedLimit)))
    : MAX_VISIBLE_BRIDGES;

  if (cap === 0) return [];

  const picked = [];
  for (const beat of CADENCE_BEATS) {
    if (doneSet.has(beat.id) || deferSet.has(beat.id)) continue;
    picked.push(beat);
    if (picked.length >= cap) break;
  }
  return picked;
}

/**
 * Sinh một câu đồng cảm ngắn, đời thường, tất định (không gọi mạng, < 5ms).
 * Tuyệt đối không phán đoán hay hứa hẹn vận mệnh tương lai.
 */
export function buildDeterministicBridgeEcho(beatId, payload = {}) {
  const safe = payload && typeof payload === "object" ? payload : {};

  if (beatId === "beat_1_name") {
    const birthName = cleanText(safe.full_birth_name || safe.name, 80);
    const currentName = cleanText(safe.current_name, 80);
    if (birthName && currentName && birthName.toLowerCase() !== currentName.toLowerCase()) {
      return `Ghi nhận tên khai sinh “${birthName}” cùng tên thường gọi “${currentName}”. Phép đối chiếu cố định đã sẵn sàng mở tầng Khát Tâm, Nhân Cách và Năm Cá Nhân 2027 cho riêng bạn.`;
    }
    if (birthName) {
      return `Ghi nhận họ tên “${birthName}”. Bạn có thể bổ sung tên thường gọi sau nếu muốn soi thêm phần bù khuyết và Năm Cá Nhân 2027.`;
    }
    if (currentName) {
      return `Ghi nhận tên thường gọi “${currentName}”. Khi thuận tay, thêm họ tên khai sinh để bảng tính cố định đối chiếu trọn vẹn hơn.`;
    }
    return "Bạn chỉ cần điền họ tên khai sinh và tên thường gọi khi sẵn sàng; phần đối chiếu chạy bằng bảng tính cố định.";
  }

  if (beatId === "beat_2_career_place") {
    const roleId = cleanText(safe.role, 40);
    const industryId = cleanText(safe.industry, 40);
    const province = cleanText(safe.province, 80);

    const roleText = safeLookup(ROLE_ECHO, roleId);
    const industryText = safeLookup(INDUSTRY_ECHO, industryId);
    const roleName = safeLookup(ROLE_LABEL, roleId);
    const industryName = safeLookup(INDUSTRY_LABEL, industryId);

    const parts = [];
    if (roleText) parts.push(roleText);
    if (industryText) parts.push(industryText);

    if (!parts.length && province) {
      return `Đã ghi nhận nhịp sinh sống tại ${province}. Bạn có thể chạm thêm vị thế hoặc mảng nghề để góc nhìn công việc sát đời sống hơn.`;
    }
    if (!parts.length) {
      return "Chỉ cần chọn một vị thế hoặc một mảng nghề đang gắn bó, phần đọc sẽ tự neo gần hơn vào ngày làm việc thật của bạn.";
    }

    const head =
      roleName && industryName
        ? `Với vai trò ${roleName} trong mảng ${industryName}: `
        : "";
    const placeTail = province
      ? ` Nhịp sống tại ${province} cũng được lưu kèm cho phần đọc nơi ở phía dưới.`
      : "";
    return `${head}${parts.join(" ")}${placeTail}`;
  }

  if (beatId === "beat_3_dilemma_check") {
    const nod = cleanText(safe.nod, 20);
    const concernId = cleanText(safe.concern, 40);
    const concernName = safeLookup(CONCERN_LABEL, concernId);
    const concernText = safeLookup(CONCERN_ECHO, concernId);

    let lead = "";
    if (nod === "dung") {
      lead = "Cảm ơn bạn đã gật đầu. Khi đọc thấy đúng nhịp mình đang sống, bạn có thể dừng lại một chút ở điều dễ giữ nhất thay vì làm thêm quá nhiều.";
    } else if (nod === "khac") {
      lead = "Rất trân trọng khi bạn nói thẳng là chuyện mình hơi khác. Trải nghiệm thật luôn quan trọng hơn khuôn mẫu trên trang giấy.";
    }

    if (concernText) {
      return lead
        ? `${lead} Với chuyện “${concernName}”: ${concernText}`
        : `Về chuyện “${concernName}”: ${concernText}`;
    }

    return (
      lead ||
      "Bạn có thể chạm nhẹ một điều đang bận tâm để phần đọc phía sau tập trung đúng chuyện bạn cần cân nhắc."
    );
  }

  if (beatId === "beat_4_season_return") {
    return "Đã giữ lại một dòng chiêm nghiệm cho đầu tháng Âm lịch tới. Khi thuận lúc, bạn có thể quay lại thêm hồ sơ người thương hoặc mở Phòng Tự Soi riêng tư trên máy của mình (không lưu ảnh).";
  }

  return "Cảm ơn bạn đã dành một nhịp dừng lại để tự quan sát. Bạn có thể tiếp tục đọc chậm theo đúng nhịp của mình.";
}

function filterValidBeatIds(rawIds) {
  if (!Array.isArray(rawIds)) return [];
  const unique = [];
  const seen = new Set();
  for (const item of rawIds) {
    const id = cleanText(String(item ?? ""), 64);
    if (!id || !VALID_BEAT_IDS.has(id) || seen.has(id)) continue;
    seen.add(id);
    unique.push(id);
  }
  return unique;
}

export function readDeferredIds(storageKey = resolveCadenceStorageKey()) {
  if (typeof window === "undefined" || !storageKey) return [];
  try {
    const raw = window.localStorage.getItem(storageKey);
    if (!raw) return [];
    const parsed = JSON.parse(raw);
    return filterValidBeatIds(parsed);
  } catch {
    return [];
  }
}

export function writeDeferredIds(ids, storageKey = resolveCadenceStorageKey()) {
  if (typeof window === "undefined" || !storageKey) return;
  try {
    const unique = filterValidBeatIds(ids);
    window.localStorage.setItem(storageKey, JSON.stringify(unique));
  } catch {
    /* bộ nhớ cục bộ bị khóa vẫn hoạt động bình thường trong phiên hiện tại */
  }
}

function purgePrefixedStorage(storage) {
  if (!storage) return;
  try {
    const keysToRemove = [];
    for (let i = 0; i < storage.length; i += 1) {
      const k = storage.key(i);
      if (k === CADENCE_DEFER_KEY || (typeof k === "string" && k.startsWith(`${CADENCE_DEFER_KEY}:`))) {
        keysToRemove.push(k);
      }
    }
    for (const k of keysToRemove) {
      storage.removeItem(k);
    }
  } catch {
    /* bỏ qua khi trình duyệt khóa bộ nhớ */
  }
}

/**
 * Xóa trạng thái "Để lúc khác" khi đăng xuất (`logout()`).
 * Truyền `options` để chỉ xóa một phân mảnh cụ thể, hoặc không truyền để dọn sạch mọi khóa có tiền tố `CADENCE_DEFER_KEY` ở cả localStorage và sessionStorage.
 */
export function clearSoulmateCadenceState(options = {}) {
  if (typeof window === "undefined") return;
  const hasScope =
    options &&
    (Object.hasOwn(options, "storageKey") ||
      Object.hasOwn(options, "userId") ||
      Object.hasOwn(options, "personKey") ||
      Object.hasOwn(options, "isAuthenticated"));

  if (hasScope) {
    const targetKey =
      options.storageKey !== undefined
        ? cleanText(String(options.storageKey || ""), 220)
        : resolveCadenceStorageKey(options);
    if (!targetKey) return;
    try {
      window.localStorage?.removeItem(targetKey);
    } catch {
      /* bỏ qua */
    }
    try {
      window.sessionStorage?.removeItem(targetKey);
    } catch {
      /* bỏ qua */
    }
    return;
  }

  purgePrefixedStorage(window.localStorage);
  purgePrefixedStorage(window.sessionStorage);
}

export function useSoulmateCadence(options = {}) {
  const hasExplicitKey = Object.hasOwn(options, "storageKey");
  const resolvedStorageKey = computed(() => {
    if (hasExplicitKey) {
      const explicit = toValue(options.storageKey);
      return explicit ? cleanText(String(explicit), 220) : null;
    }
    return resolveCadenceStorageKey({
      userId: toValue(options.userId),
      personKey: toValue(options.personKey),
      isAuthenticated: toValue(options.isAuthenticated),
    });
  });

  const completedIds = ref(filterValidBeatIds(options.completedIds));
  const deferredIds = ref(
    Array.isArray(options.deferredIds)
      ? filterValidBeatIds(options.deferredIds)
      : readDeferredIds(resolvedStorageKey.value),
  );

  watch(resolvedStorageKey, (nextKey) => {
    if (!Array.isArray(options.deferredIds)) {
      deferredIds.value = readDeferredIds(nextKey);
    }
  });

  const sessionLimit = computed(() => {
    const val = Number(toValue(options.sessionLimit) ?? MAX_VISIBLE_BRIDGES);
    return Number.isFinite(val)
      ? Math.max(0, Math.min(MAX_VISIBLE_BRIDGES, Math.floor(val)))
      : MAX_VISIBLE_BRIDGES;
  });

  const effectiveCompletedIds = computed(() => {
    const rawLayers = toValue(options.layers);
    if (rawLayers && typeof rawLayers === "object") {
      return computeCompletedBeatIds(rawLayers, completedIds.value);
    }
    return completedIds.value;
  });

  const activeBridges = computed(() =>
    pickActiveBridges({
      completedIds: effectiveCompletedIds.value,
      deferredIds: deferredIds.value,
      sessionLimit: sessionLimit.value,
    }),
  );

  function markCompleted(beatId) {
    const id = cleanText(beatId, 64);
    if (!id || !VALID_BEAT_IDS.has(id) || completedIds.value.includes(id)) return;
    completedIds.value = [...completedIds.value, id];
  }

  function deferBeat(beatId) {
    const id = cleanText(beatId, 64);
    if (!id || !VALID_BEAT_IDS.has(id) || deferredIds.value.includes(id)) return;
    const next = [...deferredIds.value, id];
    deferredIds.value = next;
    writeDeferredIds(next, resolvedStorageKey.value);
  }

  function resetDeferred() {
    deferredIds.value = [];
    writeDeferredIds([], resolvedStorageKey.value);
  }

  return {
    beats: CADENCE_BEATS,
    roles: CADENCE_ROLES,
    industries: CADENCE_INDUSTRIES,
    concernCards: LIFE_CONCERN_CARDS,
    provinces: CADENCE_PROVINCES,
    storageKey: resolvedStorageKey,
    completedIds,
    deferredIds,
    activeBridges,
    markCompleted,
    deferBeat,
    resetDeferred,
    clearState: () => {
      deferredIds.value = [];
      clearSoulmateCadenceState({ storageKey: resolvedStorageKey.value || "" });
    },
    buildEcho: buildDeterministicBridgeEcho,
    buildThanSoCastPayload,
  };
}
