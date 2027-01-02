<script setup>
/**
 * TrangHoiTuPanel — Trang Hội Tụ 12 môn × 3 trục thời gian (vị trí #1 nhóm Luận giải).
 *
 * Khớp trực tiếp hợp đồng `v2.0.0` từ `POST /api/cross-paradigm/trang-hoi-tu`
 * và `POST /api/cross-paradigm/trang-hoi-tu/ung-nghiem` (0-LLM, Zero-PII):
 *   - 5 khối giao diện chuẩn Sơn Mài Hắc Kim / Giấy Dó / Đài Đêm, 0 tím AI
 *   - Chống tràn mobile 360–390px, focus-visible rõ ràng, @media print 1 trang A4 sạch
 *   - Đồng bộ đồng hồ nơi sinh 1943–1975 qua lib/dongHo.js (ADR-0040)
 */
import { computed, nextTick, onBeforeUnmount, onMounted, ref, watch } from "vue";
import {
  BookOpen,
  CalendarCheck,
  CheckCircle2,
  ChevronDown,
  Compass,
  Download,
  Eye,
  Printer,
  Scale,
  Sparkles,
  XCircle,
} from "lucide-vue-next";
import ActivePersonBar from "./ActivePersonBar.vue";
import InlineStoryBridge from "./InlineStoryBridge.vue";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { currentUser, isAuthenticated, sessionToken } from "../stores/authStore.js";
import { useSoulmateProfile, fetchNumerologySnapshot } from "../composables/useSoulmateProfile.js";
import {
  CONCERN_TO_DOMAIN,
  CONCERN_TO_EXACT_DILEMMA,
  useSoulmateCadence,
} from "../composables/useSoulmateCadence.js";
import { resolvePersonTimezone } from "../lib/dongHo.js";
import {
  LOCAL_MIRROR_EVENT,
  buildNhanTuong6dPayload,
  clearLocalMirrorSummary,
  loadLocalMirrorSummary,
  localMirrorSummaryRef,
  requestOpenLocalMirrorTab,
} from "../utils/localMirrorBridge.js";
import { downloadHoiTuCardPng } from "../utils/hoiTuCardPng.js";
import { openBookSource, parseUrnLabel, replaceUrnsInText } from "../utils/urnLabel.js";

const emit = defineEmits(["open-page"]);

const DOMAIN_ORDER = [
  "su_nghiep",
  "tai_chinh",
  "tinh_cam_gia_dao",
  "suc_khoe",
  "thoi_diem_phuong_vi",
];

const FACET_OPTIONS = [
  { id: "all", label: "Tất cả 5 mặt" },
  { id: "su_nghiep", label: "Sự nghiệp" },
  { id: "tai_chinh", label: "Tài chính" },
  { id: "tinh_cam_gia_dao", label: "Tình cảm · Gia đạo" },
  { id: "suc_khoe", label: "Sức khỏe" },
  { id: "thoi_diem_phuong_vi", label: "Thời điểm · Phương vị" },
];

const SCHOOL_META = {
  tu_vi: { label: "Tử Vi", tab: "tu-vi", axis: "t_0" },
  bat_tu: { label: "Bát Tự", tab: "bat-tu", axis: "t_0" },
  ha_lac: { label: "Hà Lạc", tab: "bat-tu", axis: "t_0" },
  thiet_ban: { label: "Thiết Bản", tab: "thiet-ban", axis: "t_0" },
  than_so: { label: "Thần Số", tab: "pytago", axis: "t_0" },
  hoang_cuc: { label: "Hoàng Cực", tab: "hoang-cuc", axis: "t_now" },
  dong_y_van_khi: { label: "Đông Y Vận Khí", tab: "health", axis: "t_now" },
  phong_thuy: { label: "Phong Thủy & Trạch Nhật", tab: "phong-thuy", axis: "t_now" },
  nhan_tuong_hoc: { label: "Nhân Tướng Học", tab: "nhan-tuong", axis: "t_now" },
  ky_mon: { label: "Kỳ Môn", tab: "ky-mon", axis: "t_query" },
  luc_hao: { label: "Lục Hào", tab: "luc-hao", axis: "t_query" },
  mai_hoa: { label: "Mai Hoa", tab: "maihoa", axis: "t_query" },
  dai_luc_nham: { label: "Đại Lục Nhâm", tab: "tam-thuc", axis: "t_query" },
};

const OUTCOME_LABEL = {
  dung: "Đúng thực tế",
  dang_theo_doi: "Đang theo dõi",
  chua_khop: "Chưa khớp",
};

const DOMAIN_LABEL = {
  tong_quan: "Tổng quan",
  su_nghiep: "Sự nghiệp & định hướng",
  tai_chinh: "Tài chính & nguồn lực",
  tinh_cam_gia_dao: "Tình cảm & gia đạo",
  suc_khoe: "Sức khỏe & nhịp năng lượng",
  thoi_diem_phuong_vi: "Thời điểm & phương vị",
};

const TIER_LABEL = {
  TIER_A: "Bằng chứng thực đo",
  TIER_A_DERIVABLE: "Suy diễn toán học tất định",
  TIER_B: "Cổ thư đồng thuận",
  TIER_B_MEASURED_CORPUS: "Đo kiểm trên kho cổ thư",
  TIER_C: "Quy ước truyền thống",
  TIER_C_HERITAGE_CONSENSUS: "Đồng thuận cổ thư truyền thống",
  TIER_D: "Tham khảo gợi mở",
  TIER_D_AXIOM_UNPROVEN: "Tiên đề học thuật chưa kiểm chứng",
};

const ziConvention = ref("auto");
const selectedFacet = ref("all");
const queryTopic = ref("");
const facingDeg = ref("");
const facingWarning = ref("");
const loading = ref(false);
const errorMsg = ref("");
const unavailableMsg = ref("");
const report = ref(null);
const lastSnapshot = ref(null);
const PLAIN_DOMAIN_FALLBACK = {
  su_nghiep: "Tập trung hoàn thiện 1–2 đầu việc cốt lõi để tạo kết quả nhìn thấy được, tránh phân tán sức lực.",
  tai_chinh: "Giữ quỹ dự phòng rõ ràng, rà lại khoản chi định kỳ và cân nhắc kỹ trước khi cam kết dài hạn.",
  tinh_cam_gia_dao: "Nói rõ mong muốn bằng lời nhẹ nhàng, lắng nghe trọn ý và tránh suy đoán từ một vài tín hiệu lẻ.",
  suc_khoe: "Giữ giờ ngủ đều, ăn uống vừa phải và vận động nhẹ theo mùa; nếu có dấu hiệu bất thường kéo dài, hãy đi khám bác sĩ.",
  thoi_diem_phuong_vi: "Ưu tiên không gian thoáng sáng và sắp xếp việc lớn vào ngày rảnh chủ động.",
};

const openCitations = ref({});
const tier2Open = ref(false);
const printForceOpen = ref(false);
const exportingPng = ref(false);
const pngStatus = ref("");
let isUnmounted = false;
const feedbackMap = ref({});
const feedbackStatus = ref({});
const feedbackSaving = ref({});
const savedList = ref([]);

const personKey = computed(() => activePerson.value?.person_key || activePerson.value?.id || "self");
const personName = computed(() => (activePerson.value ? personLabel(activePerson.value) : "Bản thân"));
const birthDatetime = computed(() => activePerson.value?.birth_datetime_local || "");
const timezone = computed(() => resolvePersonTimezone(activePerson.value, birthDatetime.value));
const gender = computed(() => activePerson.value?.gender || "nam");
const hasBirth = computed(() => Boolean(birthDatetime.value));

const bridgeUserId = computed(() => {
  const raw = currentUser.value?.user_id ?? currentUser.value?.id;
  return raw !== null && raw !== undefined ? raw : "";
});
// Backend #2165 nhận person_id: int (> 0) cho PATCH /api/auth/my/persons/{person_id}/layer.
// Giữ personKey ("self") riêng cho POST .../ung-nghiem và useSoulmateCadence.
const numericPersonId = computed(() => {
  const raw = activePerson.value?.id;
  if (typeof raw === "number" && Number.isInteger(raw) && raw > 0) return raw;
  const s = String(raw ?? "").trim();
  return /^[1-9]\d*$/.test(s) ? Number(s) : "";
});
const hoiTuSoulmate = useSoulmateProfile({
  activePerson,
  userId: bridgeUserId,
  personId: numericPersonId,
  isLoggedIn: isAuthenticated,
});
const hoiTuCadence = useSoulmateCadence({
  userId: bridgeUserId,
  personKey,
  isAuthenticated,
  sessionLimit: 1,
});
const hoiTuDoneBeats = ref([]);
const hoiTuBridgeNote = ref("");
const hoiTuHasName = computed(() => Boolean(
  hoiTuSoulmate.layers.value.full_name?.full_birth_name
  || String(activePerson.value?.name || "").trim(),
));
const hoiTuBridgeBeatId = computed(() => {
  if (hoiTuDoneBeats.value.length >= 1) return "";
  const candidate = hoiTuHasName.value ? "beat_3_dilemma_check" : "beat_1_name";
  if (
    hoiTuCadence.deferredIds.value.includes(candidate)
    || hoiTuDoneBeats.value.includes(candidate)
  ) {
    return "";
  }
  return candidate;
});
const hoiTuBridgeInitial = computed(() => {
  if (hoiTuBridgeBeatId.value === "beat_1_name") {
    return {
      full_birth_name: hoiTuSoulmate.layers.value.full_name?.full_birth_name || activePerson.value?.name || "",
      current_name: hoiTuSoulmate.layers.value.full_name?.current_name || "",
      birth_date: birthDatetime.value.slice(0, 10),
    };
  }
  return {
    nod: hoiTuSoulmate.layers.value.calibration?.outcome === "dung"
      ? "dung"
      : (hoiTuSoulmate.layers.value.calibration?.outcome === "chua_khop" ? "khac" : ""),
    concern: "",
  };
});

async function onHoiTuBridgeSubmit({ beatId, payload }) {
  const saveOpts = {
    userId: bridgeUserId.value,
    personId: numericPersonId.value,
    isLoggedIn: isAuthenticated.value,
    sessionToken: sessionToken.value || "",
  };
  if (beatId === "beat_1_name") {
    const birthName = String(payload?.full_birth_name || "").trim();
    const currentName = String(payload?.current_name || "").trim();
    if (!birthName) {
      hoiTuBridgeNote.value = "Bạn điền họ tên khai sinh trước khi lưu nhé.";
      return;
    }
    const saveRes = await hoiTuSoulmate.saveLayer(
      "full_name",
      { full_birth_name: birthName, current_name: currentName },
      saveOpts,
    );
    if (!saveRes?.ok) {
      hoiTuBridgeNote.value = "Chưa lưu được tên gọi lúc này, bạn thử lại sau nhé.";
      return;
    }
    const numRes = await fetchNumerologySnapshot({
      fullBirthName: birthName,
      currentName,
      birthDate: birthDatetime.value.slice(0, 10),
    });
    hoiTuBridgeNote.value = numRes.ok && numRes.snapshot?.personal_year_2027
      ? `${numRes.message} Năm cá nhân 2027: số ${numRes.snapshot.personal_year_2027}.`
      : (numRes.message || "Đã lưu họ tên cho hồ sơ này.");
    hoiTuDoneBeats.value = [...new Set([...hoiTuDoneBeats.value, "beat_1_name"])];
    return;
  }
  if (beatId === "beat_3_dilemma_check") {
    const concernId = String(payload?.concern || "").trim();
    const hasNod = payload?.nod === "dung" || payload?.nod === "khac";
    if (!concernId && !hasNod) {
      hoiTuBridgeNote.value = "Bạn chọn một cảm nhận hoặc mối bận tâm trước khi ghi nhận nhé.";
      return;
    }
    let allOk = true;
    if (concernId) {
      const dilemmaPatch = { concern: concernId };
      const exactDilemma = CONCERN_TO_EXACT_DILEMMA[concernId];
      if (exactDilemma) dilemmaPatch.active_dilemma = exactDilemma;
      const dilemmaRes = await hoiTuSoulmate.saveLayer("dilemma", dilemmaPatch, saveOpts);
      if (!dilemmaRes?.ok) allOk = false;
    }
    if (hasNod) {
      const outcome = payload.nod === "dung" ? "dung" : "chua_khop";
      const calRes = await hoiTuSoulmate.saveLayer("calibration", { outcome }, saveOpts);
      if (!calRes?.ok) allOk = false;
      if (isAuthenticated.value) {
        const domain = CONCERN_TO_DOMAIN[concernId]
          || (selectedFacet.value === "all" ? "tong_quan" : selectedFacet.value);
        const fbOk = await sendFeedback(domain, outcome);
        if (!fbOk) allOk = false;
      }
    }
    if (!allOk) {
      hoiTuBridgeNote.value = "Chưa ghi nhận được đầy đủ lúc này, bạn thử lại sau nhé.";
      return;
    }
    hoiTuBridgeNote.value = "Đã ghi nhận cảm nhận cho lần đọc kế tiếp.";
    hoiTuDoneBeats.value = [...new Set([...hoiTuDoneBeats.value, "beat_3_dilemma_check"])];
  }
}

function onHoiTuBridgeDefer({ beatId }) {
  hoiTuCadence.deferBeat(beatId);
}

const isEarlyZiWindow = computed(() => {
  if (report.value?.active_convention?.is_early_zi_window != null) {
    return Boolean(report.value.active_convention.is_early_zi_window);
  }
  const m = String(birthDatetime.value).match(/[T ](\d{2}):/);
  return m ? Number(m[1]) === 23 : false;
});

const selectedZi = computed(() => {
  if (ziConvention.value === "early" || ziConvention.value === "late") return ziConvention.value;
  return report.value?.active_convention?.selected || "early";
});

const cleanNote = (txt) => replaceUrnsInText(String(txt || ""))
  .replace(/早\s*\/\s*晚子/g, "Tý sớm / Tý muộn")
  .replace(/早子/g, "Tý sớm")
  .replace(/晚子/g, "Tý muộn")
  .replace(/,\s*xác suất tham chiếu\s+ADR-\d{4}\b/gi, "")
  .replace(/(?<!\s)[ \t]*—[ \t]*đa thanh theo[ \t]+ADR-\d{4}\.?/gi, " (đa góc nhìn tham chiếu).")
  .replace(/(?<!\s)[ \t]*\([ \t]*ADR-\d{4}[ \t]*\)/gi, "")
  .replace(/Khi chạm biên cực vượng\s*\([^)]*\),\s*nêu song song hai nhà và\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*/gi, "Khi chạm biên cực vượng, nên đọc song song hai góc nhìn tham chiếu.")
  .replace(/;\s*giữ nguyên hành điều tiết(?: đã tính)? của máy chủ[^.;]*[.;]?\s*/gi, "; giữ nguyên cách tính nền và đối chiếu thêm.")
  .replace(/Giữ nguyên hành điều tiết(?: đã tính)? của máy chủ và đọc song song/gi, "Giữ nguyên cách tính nền và đọc song song")
  .replace(/\(\s*máy chủ giữ nguyên\s*\)/gi, "(giữ theo cách tính nền)")
  .replace(/Khi chạm biên ngoại lệ,\s*KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*/gi, "")
  .replace(/(?:trong mọi trường hợp\s*)?KHÔNG tự ý đổi dụng thần[^.;]*[.;]?\s*/gi, "")
  .replace(/bắt buộc ép chuẩn múi giờ lịch sử(?:\s*UTC\+8)?\s*và\s*(?:hiện cảnh báo|gắn nhãn)[^.;]*/gi, "cần đối chiếu múi giờ lịch sử (UTC+8 trước 1975 tại miền Nam) và thận trọng trước sai số giờ sinh")
  .replace(/Khi can năm là Mậu, Canh hoặc Nhâm,\s*bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*/gi, "")
  .replace(/bắt buộc gắn rõ tên bảng phái đang tra trong 5 bảng[^.;]*[.;]?\s*/gi, "")
  .replace(/tuyệt đối KHÔNG bịa số điều văn[^.;]*[.;]?\s*/gi, "")
  .replace(/hãy xác định cung Lưu Niên theo đúng địa chi năm mới và\s*/gi, "với mỗi năm âm lịch, ")
  .replace(/\(\s*đảo dấu trên\s*18[.,]99%\s*số lá\s*\)/gi, "")
  .replace(/đảo dấu trên\s*18[.,]99%\s*số lá/gi, "khác chiều ở một số năm sinh")
  .replace(/\b18[.,]99%\b/g, "")
  .replace(/\bmáy chủ\b/gi, "hệ thống")
  .replace(/\bADR-0042\s*:\s*/gi, "Lưu ý đối chiếu: ")
  .replace(/\bADR-\d{4}\s*:?\s*/gi, "")
  .replace(/\bTRỤC\s+T_Q\b/gi, (m) => (m === m.toUpperCase() ? "TRỤC CÂU HỎI" : "trục câu hỏi"))
  .replace(/\(\s*\)/g, "")
  .replace(/,[ \t]*\)/g, ")")
  .replace(/[ \t]+([.,;:])/g, "$1")
  .replace(/[ \t]{2,}/g, " ")
  .replace(/[\s;,—-]+$/g, "")
  .trim();

const _CAN_RX = "(?:Giáp|Ất|Bính|Đinh|Mậu|Kỷ|Canh|Tân|Nhâm|Quý)";
const _CHI_RX = "(?:Tý|Sửu|Dần|Mão|Thìn|Tỵ|Ngọ|Mùi|Thân|Dậu|Tuất|Hợi)";
const _CAN_CHI_RX = `${_CAN_RX}\\s+${_CHI_RX}`;
const _QUAI_RX = "(?:Càn|Khôn|Chấn|Tốn|Khảm|Ly|Cấn|Đoài)";

const _VB = "(?:^|(?<=[\\s.,;:(\\[—–-]))";
const _VE = "(?=[\\s.,;:)!?\\]—–·-]|$)";

function simplifyTier1Text(raw) {
  let s = cleanNote(raw);
  if (!s) return "";
  s = s
    // 1) Gỡ cụm neo cổ học trong ngoặc (Can Chi, đường đời, mạch quẻ, mệnh chi, ngày âm)
    .replace(new RegExp(`\\s*\\([^()]*?(?:${_CAN_CHI_RX}|đường\\s+\\d+|→|[–-]Quải|sang\\s+Quải|mệnh\\s+${_CHI_RX}|ngày\\s+\\d+/\\d+\\s+âm\\s+lịch)[^()]*?\\)`, "gi"), "")
    // 2) Gỡ dải "— ngày Kỷ Tỵ, giờ Mậu Thìn, mệnh Tý —" trong câu hình ảnh
    .replace(new RegExp(`\\s*[—–-]\\s*ngày\\s+${_CAN_CHI_RX}(?:,\\s*giờ\\s+${_CAN_CHI_RX})?(?:,\\s*mệnh\\s+${_CHI_RX})?\\s*(?=[—–-]|$)`, "gi"), "")
    // 3) Gỡ "mạch X–Y tại Chi" / "mạch X→Y" / "mạch hành/hành:"
    .replace(new RegExp(`(?:,\\s*)?${_VB}mạch\\s+[^\\s—–.,;:]+\\s*(?:→|[–-])\\s*[^\\s—–.,;:]+(?:\\s+tại\\s+${_CHI_RX})?`, "gi"), "")
    .replace(new RegExp(`(?:,\\s*)?${_VB}mạch\\s+(?:mộc|hỏa|thổ|kim|thủy)(?:/(?:mộc|hỏa|thổ|kim|thủy))?(?:\\s*\\([^)]*\\))?\\s*:`, "gi"), "")
    // 4) Gỡ "— góc Đoài, mệnh Tý" / "góc Đoài" / "mệnh Tý" / "tại Tý"
    .replace(new RegExp(`\\s*[—–-]\\s*góc\\s+${_QUAI_RX}(?:,\\s*mệnh\\s+${_CHI_RX})?`, "gi"), "")
    .replace(new RegExp(`(?:,\\s*)?${_VB}góc\\s+${_QUAI_RX}${_VE}`, "gi"), "")
    .replace(new RegExp(`(?:,\\s*|\\s+|^)(?:tại|mệnh)\\s+${_CHI_RX}${_VE}`, "gi"), "")
    // 5) Gỡ "Đường 8 (5/...): " / "đường 8" (KHÔNG dùng \b vì chữ Đ/đ có dấu không phải \w trong JS)
    .replace(new RegExp(`${_VB}[Đđ]ường\\s+\\d+(?:\\s*\\([^)]*\\))?\\s*:\\s*`, "g"), "")
    .replace(new RegExp(`${_VB}[Đđ]ường\\s+\\d+${_VE}`, "g"), "")
    // 6) Gỡ "Hướng Đoài/Tý (Tụng→Quải) quẻ Sư" (dừng trước dấu phẩy để giữ vế đời thường phía sau)
    .replace(new RegExp(`${_VB}(?:Hướng|Hợp\\s+hướng)\\s+${_QUAI_RX}(?:/${_CHI_RX})?(?:\\s+quẻ\\s+[^,.;]+)?`, "gi"), "")
    // 7) Gỡ tiền tố Can Chi ("Mộc·Kỷ Tỵ: ", "Giờ Mậu Thìn: ", "Kỷ Tỵ nhắc ")
    .replace(new RegExp(`${_VB}(?:Mộc|Hỏa|Thổ|Kim|Thủy)\\s*·\\s*${_CAN_CHI_RX}\\s*:\\s*`, "gi"), "")
    .replace(new RegExp(`${_VB}giờ\\s+${_CAN_CHI_RX}\\s*:\\s*`, "gi"), "")
    .replace(new RegExp(`${_VB}${_CAN_CHI_RX}\\s*:\\s*`, "gi"), "")
    .replace(new RegExp(`${_VB}${_CAN_CHI_RX}\\s+nhắc\\s+`, "gi"), "")
    .replace(new RegExp(`;\\s*${_CAN_CHI_RX}(?:\\s*·\\s*${_CAN_CHI_RX})?`, "gi"), "")
    .replace(new RegExp(`${_VB}${_CAN_CHI_RX}(?:\\s*·\\s*${_CAN_CHI_RX})?${_VE}`, "gi"), "")
    // 8) Gỡ vế còn sót sau khi lược Can Chi / quẻ
    .replace(/(?:;\s*|,\s*)nền\s+(?:mộc|hỏa|thổ|kim|thủy)\s+mượn\s+(?:mộc|hỏa|thổ|kim|thủy)/gi, "")
    .replace(/\s*,\s*[^.,;:]+→[^.,;:]+(?=[.,;]|$)/g, "")
    .replace(/\s*ngày\s*,\s*giờ\s*,/gi, "")
    .replace(/\(\s*\)/g, "")
    .replace(/,\s*([.,;:])/g, "$1")
    .replace(/([.,;:])\s*,/g, "$1")
    .replace(/·\s*·/g, "·")
    .replace(/\s*[—–-]\s*[—–-]\s*/g, " — ")
    .replace(/^\s*[.,;:·—–-]+\s*/g, "")
    .replace(/\s+([.,;:])/g, "$1")
    .replace(/([.!?]\s+)([a-zà-ỹđ])/g, (_, pre, ch) => `${pre}${ch.toUpperCase()}`)
    .replace(/\s{2,}/g, " ")
    .trim();
  if (!s) return "Ưu tiên giữ nhịp ổn định và tập trung vào việc thiết thực trước mắt.";
  return s[0].toUpperCase() + s.slice(1);
}

const tier1TechAnchors = computed(() => {
  const items = [];
  const sd = report.value?.school_details || {};
  if (sd.bat_tu?.day_pillar || sd.bat_tu?.hour_pillar) {
    items.push(`Bát Tự: ${[sd.bat_tu.day_pillar, sd.bat_tu.hour_pillar].filter(Boolean).join(" · ")}`);
  }
  if (sd.tu_vi?.menh_branch) items.push(`Tử Vi: Mệnh tại ${sd.tu_vi.menh_branch}`);
  if (sd.ha_lac?.tien_thien && sd.ha_lac?.hau_thien) {
    items.push(`Hà Lạc: ${sd.ha_lac.tien_thien} – ${sd.ha_lac.hau_thien}`);
  }
  if (sd.than_so?.life_path != null) items.push(`Thần Số: Đường đời ${sd.than_so.life_path}`);
  if (sd.phong_thuy?.cung_phi) items.push(`Bát Trạch: Cung ${sd.phong_thuy.cung_phi}`);
  if (sd.hoang_cuc?.nam_que_vi) items.push(`Hoàng Cực: Quẻ năm ${sd.hoang_cuc.nam_que_vi}`);
  return items;
});

function citationBookMeta(c) {
  const rawTitle = typeof c?.book_title_vi === "string" ? c.book_title_vi.trim() : "";
  const rawSlug = typeof c?.book_slug === "string" && c.book_slug.trim() ? c.book_slug.trim() : null;
  if (rawTitle) {
    return { title: rawTitle, bookSlug: rawSlug };
  }
  if (typeof c?.cts_urn === "string" && c.cts_urn.trim()) {
    const parsed = parseUrnLabel(c.cts_urn);
    if (parsed.title) return { title: parsed.title, bookSlug: rawSlug || parsed.bookSlug };
  }
  return { title: "", bookSlug: rawSlug };
}

function handleOpenCitationBook(c) {
  const meta = citationBookMeta(c);
  if (meta.bookSlug) openBookSource(meta.bookSlug, meta.title);
}

const plainOverview = computed(() => {
  const po = report.value?.plain_overview;
  const tempoRaw = String(report.value?.overview?.dominant_tempo_vi || "").toLowerCase();
  const rawTopDate = report.value?.auspicious_windows?.[0]?.date;
  const topDay = typeof rawTopDate === "string" && rawTopDate ? formatDateVi(rawTopDate) : "";
  const dayClause = topDay ? ` Gợi ý ngày thuận gần nhất: ${topDay}.` : "";
  const bt = report.value?.school_details?.bat_tu;
  const isExtreme = bt?.adr0042_extreme === true;
  const isWeak = bt?.adr0042_weak_zone === true;
  const isTied = report.value?.overview?.concordance_tied === true;
  const baseImagery = isExtreme
    ? {
      imagery_vi: "Giống một dòng sông lớn giữa hai vách núi — tựa trạm thủy điện cao áp chạy gần công suất tối đa: rất khỏe để tạo lực đẩy, nhưng cần mở van xả bớt việc phụ để giữ bờ vững và máy mát.",
      imagery_nature_vi: "dòng sông lớn đầy nước chảy giữa hai vách núi",
      imagery_modern_vi: "trạm thủy điện cao áp chạy gần mức tối đa",
    }
    : isWeak
      ? {
        imagery_vi: "Giống dòng suối nhỏ cần giữ nguồn nước — tựa chiếc điện thoại đang bật chế độ tiết kiệm pin: rất hợp làm sâu từng việc một, nhưng dễ hụt hơi nếu ôm dồn nhiều tác vụ nền cùng lúc.",
        imagery_nature_vi: "dòng suối nhỏ cần mưa nguồn và bờ cỏ giữ nước",
        imagery_modern_vi: "chiếc điện thoại đang bật chế độ tiết kiệm pin",
      }
      : tempoRaw.includes("tiết giảm")
        ? {
          imagery_vi: "Giống con đê cần xả bớt áp lực nước — tựa trình duyệt mở quá nhiều cửa sổ làm máy nóng: đóng bớt những việc chưa cấp thiết là đầu óc sáng và mọi việc chạy mượt ngay.",
          imagery_nature_vi: "con đê cần mở cửa xả bớt nước lũ",
          imagery_modern_vi: "trình duyệt mở quá nhiều cửa sổ chạy nền",
        }
        : tempoRaw.includes("bồi dưỡng")
          ? {
            imagery_vi: "Giống hồ tích nước đang chờ đầy dòng — tựa viên pin cần sạc đầy trước chặng dài: hãy ưu tiên nghỉ ngơi và bồi lại nền sức khỏe thay vì vội bật thêm dự án nặng.",
            imagery_nature_vi: "hồ tích nước cuối mùa khô chờ đầy dòng",
            imagery_modern_vi: "viên pin dưới ngưỡng an toàn cần cắm sạc lại",
          }
          : {
            imagery_vi: "Giống dòng sông chảy êm giữa hai bờ kè vững — tựa đài kiểm soát giữ nhịp đều từng chặng: thuận nhất khi đi ổn định, dễ vấp khi phanh gấp hoặc tăng ga theo cảm xúc.",
            imagery_nature_vi: "dòng sông chảy êm giữa hai bờ kè vững",
            imagery_modern_vi: "đài kiểm soát giữ nhịp đều các luồng di chuyển",
          };
  const defaultImagery = isTied
    ? {
      ...baseImagery,
      imagery_vi: `${baseImagery.imagery_vi} Hiện các góc nhìn đang ngang nhau như hai bản đồ song song, rất nên tự đối chiếu thực tế.`,
    }
    : baseImagery;

  if (po && po.headline_vi && po.tempo_vi && po.tension_vi && po.action_now_vi) {
    return {
      headline_vi: simplifyTier1Text(po.headline_vi),
      imagery_vi: po.imagery_vi ? simplifyTier1Text(po.imagery_vi) : defaultImagery.imagery_vi,
      imagery_nature_vi: po.imagery_nature_vi ? cleanNote(po.imagery_nature_vi) : defaultImagery.imagery_nature_vi,
      imagery_modern_vi: po.imagery_modern_vi ? cleanNote(po.imagery_modern_vi) : defaultImagery.imagery_modern_vi,
      tempo_vi: simplifyTier1Text(po.tempo_vi),
      tension_vi: simplifyTier1Text(po.tension_vi),
      action_now_vi: simplifyTier1Text(po.action_now_vi),
    };
  }
  if (tempoRaw.includes("tiết giảm")) {
    return {
      headline_vi: "Thời điểm này hợp làm gọn việc chính và giữ sức bền.",
      ...defaultImagery,
      tempo_vi: "Ưu tiên hoàn tất 1–2 việc quan trọng nhất, giảm bớt cam kết dàn trải để không bị quá tải.",
      tension_vi: "Dễ ôm dồn nhiều việc cùng lúc hoặc tự tạo áp lực phải chốt nhanh khi thông tin chưa đủ.",
      action_now_vi: `Chọn đúng một việc ưu tiên trong tuần, cắt bớt hai đầu việc chưa cấp thiết và giữ giờ nghỉ đều.${dayClause}`,
    };
  }
  if (tempoRaw.includes("bồi dưỡng")) {
    return {
      headline_vi: "Thời điểm này hợp bồi dưỡng nền tảng và giảm tải.",
      ...defaultImagery,
      tempo_vi: "Ưu tiên nghỉ ngơi đủ, củng cố sức khỏe và rèn lại các việc căn bản trước khi nhận thêm trách nhiệm mới.",
      tension_vi: "Dễ mệt mỏi âm ỉ vì cố gánh thêm việc khi năng lượng dự trữ chưa kịp hồi phục.",
      action_now_vi: `Sắp xếp lại lịch ngủ nghỉ sớm hơn, tạm hoãn một việc chưa gấp và dành thời gian hồi sức thật sự.${dayClause}`,
    };
  }
  return {
    headline_vi: "Thời điểm này hợp giữ nhịp ổn định và củng cố nền tảng.",
    ...defaultImagery,
    tempo_vi: "Không cần đổi hướng gấp; tập trung làm đều đặn những việc đã có kết quả và rà lại kẽ hở.",
    tension_vi: "Dễ phân tâm trước nhiều luồng ý kiến trái chiều hoặc chờ đợi quá lâu trước khi bắt tay làm.",
    action_now_vi: `Rà soát lại lịch tuần, chốt một mốc kiểm tra rõ ràng và giữ thói quen làm việc sâu mỗi ngày.${dayClause}`,
  };
});

const plainDepth = computed(() => {
  const pd = report.value?.plain_depth;
  if (pd && pd.inner_mirror_vi && pd.action_window_vi) {
    return {
      inner_mirror_vi: cleanNote(pd.inner_mirror_vi),
      action_window_vi: cleanNote(pd.action_window_vi),
    };
  }
  const rawTopDate = report.value?.auspicious_windows?.[0]?.date;
  const topDay = typeof rawTopDate === "string" && rawTopDate ? formatDateVi(rawTopDate) : "";
  const dayClause = topDay ? ` Gợi ý ngày thuận gần nhất: ${topDay}.` : "";
  const axesArr = Array.isArray(report.value?.overview?.axes_active) ? report.value.overview.axes_active : [];
  const hasQuery = axesArr.includes("t_query");
  return {
    inner_mirror_vi: "Nền nội tâm đang khá đều; chỗ dễ làm bạn xao nhãng nhất là những lo xa chưa xảy ra. Mỗi khi thấy đầu óc rối, quay về hoàn tất một việc nhỏ ngay trước mắt sẽ lấy lại nhịp rất nhanh.",
    action_window_vi: hasQuery
      ? `Câu hỏi bạn vừa đặt đã có khung đối chiếu thời điểm hiện tại — hãy thử một bước kiểm chứng nhỏ trong phạm vi kiểm soát trước khi cam kết dài.${dayClause}`
      : `Nếu đang đứng trước một quyết định cụ thể, hãy gõ câu hỏi ngắn ở ô phía trên để mở thêm góc soi thời điểm hành động.${dayClause}`,
  };
});

const localMirror6dPayload = computed(() => buildNhanTuong6dPayload(localMirrorSummaryRef.value));

const mirror6dSig = computed(() => (localMirror6dPayload.value ? JSON.stringify(localMirror6dPayload.value) : ""));

const activeNhanTuong6d = computed(() => {
  if (!localMirrorSummaryRef.value || !localMirror6dPayload.value) return null;
  const server = report.value?.overview?.nhan_tuong_6d_synthesis;
  if (server && typeof server === "object" && !Array.isArray(server) && Array.isArray(server.dimensions) && server.dimensions.length) {
    return {
      isServerCrossRef: true,
      tieu_de_vi: cleanNote(server.tieu_de_vi) || "Đối Chiếu Chân Dung 6 Chiều × Lá Số",
      dimensions_count: Number(server.dimensions_count) || 0,
      input_mode: server.input_mode || null,
      confidence_cap_pct: server.confidence_cap_pct ?? null,
      tong_hop_6d_vi: cleanNote(server.tong_hop_6d_vi),
      duong_than_7_ngay_vi: cleanNote(server.duong_than_7_ngay_vi),
      mien_tru_phi_y_te_vi: cleanNote(server.mien_tru_phi_y_te_vi),
      dimensions: server.dimensions.map((d) => ({
        id: String(d?.id || ""),
        label_vi: cleanNote(d?.label_vi),
        badge_vi: cleanNote(d?.badge_vi),
        has_signal: Boolean(d?.has_signal),
        reading_vi: cleanNote(d?.reading_vi),
        cross_ref_vi: cleanNote(d?.cross_ref_vi),
        pillars: Array.isArray(d?.pillars)
          ? d.pillars
            .filter((p) => p && typeof p.pct === "number" && Number.isFinite(p.pct))
            .map((p) => ({
              key: String(p.key || ""),
              label_vi: cleanNote(p.label_vi),
              pct: Math.max(0, Math.min(100, p.pct)),
            }))
          : [],
      })),
    };
  }

  const p6 = localMirror6dPayload.value;
  if (!p6) return null;

  const fmtPct = (v) => (Number.isInteger(v) ? `${v}%` : `${Number(v).toFixed(1)}%`);
  const nt4 = p6.nhan_than_4d || null;
  const pillarDefs = [
    ["dinh_quang_pct", "dinh_quang", "Định Quang"],
    ["tang_than_pct", "tang_than", "Tàng Thần"],
    ["thanh_minh_pct", "thanh_minh", "Thanh Minh"],
    ["hoa_khi_pct", "hoa_khi", "Hòa Khí"],
  ];
  const pillars = nt4
    ? pillarDefs
      .filter(([k]) => typeof nt4[k] === "number" && Number.isFinite(nt4[k]))
      .map(([k, shortKey, labelVi]) => ({ key: shortKey, label_vi: labelVi, pct: nt4[k] }))
    : [];
  const capPct = nt4 ? (nt4.input_mode === "single_image_static" ? 65 : 100) : null;
  const lowestPillar = pillars.length ? [...pillars].sort((a, b) => a.pct - b.pct)[0] : null;
  const ks = p6.khi_sac_tiet_khi || null;
  const isStaticMode = nt4?.input_mode !== "multi_frame_dynamic";
  const hasKsBright = ks?.an_duong_bright_pct != null;
  const modeReasonVi = nt4?.input_mode === "single_image_static"
    ? "trên ảnh tĩnh một khung"
    : "khi chưa xác nhận đa khung động";
  const ta = p6.tay_am_3d || null;
  const dims = [
    {
      id: "cot_cach_3d",
      label_vi: "Cốt Cách 3D",
      has_signal: Boolean(p6.cot_cach_3d),
      badge_vi: p6.cot_cach_3d ? "Tỷ lệ tham chiếu" : "Chưa ghi nhận",
      reading_vi: p6.cot_cach_3d || "Chưa có nhãn tỷ lệ cốt cách 3D trong phiên này.",
      cross_ref_vi: "Chờ đối chiếu cùng Tử Vi cung Mệnh khi bấm Hội tụ 12 môn.",
      pillars: [],
    },
    {
      id: "nhan_than_4d",
      label_vi: "Nhãn Thần 4 Trụ",
      has_signal: pillars.length > 0,
      badge_vi: pillars.length > 0
        ? (nt4.input_mode === "single_image_static" ? "Khóa trần 65%" : "Đa khung động")
        : "Chưa ghi nhận",
      reading_vi: pillars.length > 0
        ? pillars.map((it) => `${it.label_vi} ${fmtPct(it.pct)}`).join(" · ")
        : "Chưa có số đo 4 trụ ánh mắt.",
      cross_ref_vi: lowestPillar
        ? `Trụ đang nhẹ nhất là ${lowestPillar.label_vi} (${fmtPct(lowestPillar.pct)}) — sẽ ghép cùng Bát Tự khi hội tụ.`
        : "Chờ đối chiếu cùng Bát Tự khi bấm Hội tụ 12 môn.",
      pillars,
    },
    {
      id: "khi_sac_tiet_khi",
      label_vi: "Khí Sắc & Tiết Khí",
      has_signal: Boolean(ks),
      badge_vi: ks
        ? (isStaticMode && hasKsBright ? "Phi y tế · Khóa trần 65%" : "Phi y tế")
        : "Chưa ghi nhận",
      reading_vi: ks
        ? [
          ks.an_duong_bright_pct != null ? `độ sáng ấn đường ${fmtPct(ks.an_duong_bright_pct)}` : "",
          ks.solar_term ? `tiết khí ${ks.solar_term}` : "",
          ks.rppg_calm_pct != null ? `nhịp thư giãn ${fmtPct(ks.rppg_calm_pct)} (phi y tế)` : "",
        ].filter(Boolean).join(" · ") + (isStaticMode ? ` — đã tắt đo nhịp quang học ${modeReasonVi}.` : "")
        : (isStaticMode && nt4?.input_mode === "single_image_static"
          ? `Đã tắt đo nhịp quang học ${modeReasonVi} (chỉ khả dụng khi quay chuỗi khung động).`
          : "Chưa có ghi nhận khí sắc theo tiết khí."),
      cross_ref_vi: "Chỉ dùng làm tín hiệu nhắc nghỉ ngơi theo mùa, không thay thế khám y khoa.",
      pillars: [],
    },
    {
      id: "tay_am_3d",
      label_vi: "Tay & Thanh Âm 3D",
      has_signal: Boolean(ta),
      badge_vi: ta ? "Phi định danh" : "Chưa ghi nhận",
      reading_vi: ta
        ? [
          ta.hand_mode ? `dáng tay ${ta.hand_mode}` : "",
          ta.finger_ratio_band ? `tỷ lệ ngón ${ta.finger_ratio_band}` : "",
          ta.voice_tone_band ? `giọng nói ${ta.voice_tone_band}` : "",
        ].filter(Boolean).join(" · ")
        : "Chưa có nhãn bàn tay hoặc thanh âm 3D.",
      cross_ref_vi: "Chờ đối chiếu cùng nhịp Thần Số khi bấm Hội tụ 12 môn.",
      pillars: [],
    },
    {
      id: "menh_tuong_anchor",
      label_vi: "Neo Mệnh – Tướng",
      has_signal: Boolean(p6.menh_tuong_anchor),
      badge_vi: p6.menh_tuong_anchor ? "Liên môn" : "Tự động ghép",
      reading_vi: p6.menh_tuong_anchor || "Chưa gắn nhãn neo riêng từ Phòng Tự Soi 3D.",
      cross_ref_vi: "Sẽ ghép trực tiếp với Tử Vi × Bát Tự × Thần Số khi hội tụ.",
      pillars: [],
    },
    {
      id: "duong_than_focus",
      label_vi: "Dưỡng Thần 7 Ngày",
      has_signal: Boolean(p6.duong_than_focus || lowestPillar),
      badge_vi: p6.duong_than_focus || lowestPillar ? "Thực hành nhỏ" : "Gợi ý nền",
      reading_vi: p6.duong_than_focus || (lowestPillar ? `Bồi trụ ${lowestPillar.label_vi}` : "Chưa chọn trọng tâm riêng."),
      cross_ref_vi: "Ưu tiên ngủ đều, thở chậm và thả lỏng vai trong 7 ngày tới (phi y tế).",
      pillars: [],
    },
  ];
  const presentCount = dims.filter((d) => d.has_signal).length;
  return {
    isServerCrossRef: false,
    tieu_de_vi: "Đối Chiếu Chân Dung 6 Chiều × Lá Số",
    dimensions_count: presentCount,
    input_mode: nt4?.input_mode || null,
    confidence_cap_pct: capPct,
    tong_hop_6d_vi: `Đang hiện ${presentCount}/6 chiều phi định danh tại máy — bấm Hội tụ 12 môn để đối chiếu chéo cùng Tử Vi × Bát Tự × Thần Số.`,
    duong_than_7_ngay_vi: p6.duong_than_focus || (lowestPillar ? `Bồi trụ ${lowestPillar.label_vi}: nghỉ ngắn đều đặn và thở chậm 4–6.` : ""),
    mien_tru_phi_y_te_vi: "Chỉ phục vụ tự soi và dưỡng thần hằng ngày; không thay thế chẩn đoán y khoa hay khẳng định vận mệnh.",
    dimensions: dims,
  };
});

const nhanTuongBridge = computed(() => {
  if (activeNhanTuong6d.value) return null;
  const b = report.value?.overview?.nhan_tuong_doi_chieu_15s;
  if (!b || typeof b !== "object" || Array.isArray(b)) return null;
  const cau = typeof b.mot_cau_doi_chieu_15s === "string" ? cleanNote(b.mot_cau_doi_chieu_15s) : "";
  if (!cau) return null;
  const tieuDeRaw = typeof b.tieu_de_15s === "string" ? cleanNote(b.tieu_de_15s) : "";
  const nhanRaw = typeof b.nhan_trang_thai_vi === "string" ? cleanNote(b.nhan_trang_thai_vi) : "";
  const viecRaw = typeof b.mot_viec_hom_nay_vi === "string" ? cleanNote(b.mot_viec_hom_nay_vi) : "";
  return {
    tieu_de: tieuDeRaw || "Đối chiếu hôm nay với nền ban đầu",
    nhan: nhanRaw,
    cau,
    viec: viecRaw,
  };
});

function plainDomainSummary(dom) {
  if (dom?.plain_summary_vi) return simplifyTier1Text(dom.plain_summary_vi);
  const base = PLAIN_DOMAIN_FALLBACK[dom?.id] || "";
  const rawTopDate = report.value?.auspicious_windows?.[0]?.date;
  const topDay = typeof rawTopDate === "string" && rawTopDate ? formatDateVi(rawTopDate) : "";
  if (dom?.id === "thoi_diem_phuong_vi" && topDay) {
    return `${base} Gợi ý ngày thuận gần nhất: ${topDay}.`;
  }
  return base || "Quan sát thực tế từng bước, ưu tiên sự rõ ràng và giữ nhịp ổn định.";
}

function handleBeforePrint() {
  printForceOpen.value = true;
}

function handleAfterPrint() {
  printForceOpen.value = false;
}

function onTier2Toggle(ev) {
  if (!printForceOpen.value && ev?.target) {
    tier2Open.value = Boolean(ev.target.open);
  }
}

function formatApiError(errBody, status) {
  const detail = errBody?.detail;
  if (typeof detail === "string" && detail.trim()) return cleanNote(detail);
  if (Array.isArray(detail) && detail.length) {
    const msgs = detail.map((item) => {
      if (typeof item === "string") return item;
      const loc = Array.isArray(item?.loc) ? item.loc.filter((x) => x !== "body").join(".") : "";
      return loc ? `${loc}: ${item?.msg || "giá trị không hợp lệ"}` : (item?.msg || "giá trị không hợp lệ");
    });
    return `Dữ liệu gửi lên chưa hợp lệ (${msgs.join("; ")}).`;
  }
  if (typeof errBody?.reason === "string" && errBody.reason.trim()) return cleanNote(errBody.reason);
  return `Chưa dựng được Trang Hội Tụ (mã ${status}).`;
}

const includedSchools = computed(() => report.value?.overview?.schools_included || []);

const axesList = computed(() => {
  const included = new Set(includedSchools.value);
  const t0Schools = ["bat_tu", "tu_vi", "ha_lac", "thiet_ban", "than_so"];
  const tqSchools = ["ky_mon", "luc_hao", "mai_hoa", "dai_luc_nham"];
  const tnBase = ["hoang_cuc", "dong_y_van_khi", "phong_thuy"];
  const tnSchools = included.has("nhan_tuong_hoc") ? [...tnBase, "nhan_tuong_hoc"] : tnBase;

  const t0Loaded = t0Schools.filter((s) => included.has(s));
  const tqLoaded = tqSchools.filter((s) => included.has(s));
  const tnLoaded = tnSchools.filter((s) => included.has(s));
  const tqActive = Array.isArray(report.value?.overview?.axes_active)
    && report.value.overview.axes_active.includes("t_query");

  return [
    {
      key: "t_0",
      code: "Gốc",
      title: "Bản mệnh gốc",
      subtitle: "Tử Vi · Bát Tự · Hà Lạc · Thiết Bản · Thần Số",
      countLabel: `${t0Loaded.length}/${t0Schools.length} môn`,
      pct: Math.round((t0Loaded.length / t0Schools.length) * 100),
      summary: report.value?.active_convention?.la_a_summary && report.value?.active_convention?.la_b_summary
        ? "Đang giữ song song cả hai lá giờ Dạ Tý để đối chiếu."
        : (report.value?.school_details?.bat_tu?.summary_vi || report.value?.school_details?.tu_vi?.summary_vi || ""),
    },
    {
      key: "t_query",
      code: "Hỏi",
      title: "Thời điểm hỏi",
      subtitle: "Kỳ Môn · Lục Hào · Mai Hoa · Đại Lục Nhâm",
      countLabel: tqActive ? `${tqLoaded.length}/${tqSchools.length} môn` : "Chưa bật",
      pct: tqActive ? Math.round((tqLoaded.length / tqSchools.length) * 100) : 0,
      summary: tqActive
        ? (report.value?.school_details?.ky_mon?.summary_vi || report.value?.school_details?.luc_hao?.summary_vi || "Đang đối chiếu câu hỏi hiện tại.")
        : "Nhập câu hỏi quyết định phía trên để mở 4 môn chiêm sự.",
    },
    {
      key: "t_now",
      code: "Nay",
      title: "Không gian & Lịch",
      subtitle: "Hoàng Cực · Đông Y Vận Khí · Phong Thủy · Trạch Nhật",
      countLabel: `${tnLoaded.length}/${tnSchools.length} môn`,
      pct: Math.round((tnLoaded.length / tnSchools.length) * 100),
      summary: report.value?.school_details?.hoang_cuc?.summary_vi
        || report.value?.school_details?.phong_thuy?.summary_vi
        || "",
    },
  ];
});

const visibleDomains = computed(() => {
  const raw = report.value?.domains || {};
  const list = DOMAIN_ORDER
    .filter((id) => raw[id])
    .map((id) => ({ id, ...raw[id] }));
  if (selectedFacet.value === "all") return list;
  return list.filter((d) => d.id === selectedFacet.value);
});

const concordancePct = computed(() => {
  const v = report.value?.overview?.concordance_pct;
  return typeof v === "number" && Number.isFinite(v) ? Math.round(v) : null;
});

function gaugeDash(pct) {
  const circumference = 2 * Math.PI * 30;
  const clamped = Math.max(0, Math.min(100, Number(pct) || 0));
  const filled = (clamped / 100) * circumference;
  return `${filled.toFixed(1)} ${circumference.toFixed(1)}`;
}

function schoolLabel(id) {
  return SCHOOL_META[id]?.label || id;
}

function schoolTab(id) {
  return SCHOOL_META[id]?.tab || null;
}

function schoolAxis(id) {
  return SCHOOL_META[id]?.axis || "t_0";
}

function tierText(tier) {
  if (!tier) return "";
  if (TIER_LABEL[tier]) return TIER_LABEL[tier];
  const prefix = String(tier).split("_").slice(0, 2).join("_");
  return TIER_LABEL[prefix] || "";
}

function toggleCitations(domainId) {
  openCitations.value = {
    ...openCitations.value,
    [domainId]: !openCitations.value[domainId],
  };
}

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

function jumpToTab(tabId) {
  if (tabId) emit("open-page", tabId);
}

async function printOnePage() {
  if (typeof window !== "undefined" && typeof window.print === "function") {
    printForceOpen.value = true;
    await nextTick();
    if (isUnmounted) return;
    try {
      window.print();
    } catch {
      printForceOpen.value = false;
    }
  }
}

async function exportHoiTuPng() {
  if (!report.value || exportingPng.value) return;
  exportingPng.value = true;
  pngStatus.value = "";
  const birthIso = String(birthDatetime.value || "");
  const birthDateIso = birthIso.slice(0, 10);
  const birthYear = /^\d{4}$/.test(birthDateIso.slice(0, 4)) ? birthDateIso.slice(0, 4) : "";
  const birthTime = birthIso.match(/[T ](\d{2}:\d{2})/)?.[1] || "";
  const blockedTerms = [
    birthIso,
    birthDateIso,
    birthDateIso ? formatDateVi(birthDateIso) : "",
    birthYear && birthYear !== "2027" ? birthYear : "",
    birthTime,
    activePerson.value?.birth_province || "",
    activePerson.value?.email || "",
    personName.value !== "Bản thân" ? personName.value : "",
  ].filter(Boolean);
  try {
    const res = await downloadHoiTuCardPng(plainOverview.value, { blockedTerms });
    if (isUnmounted) return;
    if (res?.ok && res.method === "download") {
      pngStatus.value = "Đã tải thẻ ảnh PNG (1080×1350) tại máy.";
    } else if (res?.ok && res.method === "share") {
      pngStatus.value = "Đã mở chia sẻ thẻ ảnh.";
    } else if (res?.ok && res.method === "share-cancelled") {
      pngStatus.value = "";
    } else {
      pngStatus.value = "Trình duyệt chưa hỗ trợ xuất ảnh PNG.";
    }
  } finally {
    if (!isUnmounted) exportingPng.value = false;
  }
}

let reqSeq = 0;
let feedbackRunSeq = 0;
let feedbackEpoch = 0;
const feedbackSeq = {};

async function loadConvergence() {
  const seq = ++reqSeq;
  if (!hasBirth.value) {
    report.value = null;
    lastSnapshot.value = null;
    errorMsg.value = "";
    unavailableMsg.value = "";
    facingWarning.value = "";
    savedList.value = [];
    pngStatus.value = "";
    return;
  }
  loading.value = true;
  errorMsg.value = "";
  unavailableMsg.value = "";
  facingWarning.value = "";
  const rawDeg = String(facingDeg.value ?? "").trim();
  const parsedDeg = rawDeg === "" ? null : Number(rawDeg);
  let validDeg = null;
  if (rawDeg !== "") {
    if (parsedDeg != null && Number.isFinite(parsedDeg) && parsedDeg >= 0 && parsedDeg < 360) {
      validDeg = parsedDeg;
    } else {
      facingWarning.value = "Hướng cửa hợp lệ từ 0 đến 359°; tạm bỏ qua giá trị vừa nhập.";
    }
  }

  const reqTopic = queryTopic.value.trim() || null;
  const reqZi = ziConvention.value;
  const reqPersonKey = personKey.value;
  const payload = {
    person_key: reqPersonKey,
    birth_datetime_local: birthDatetime.value,
    gender: gender.value,
    timezone: timezone.value,
    // Chỉ dùng tính Thần Số trong bộ nhớ RAM (Zero-PII, máy chủ không ghi tên thật).
    display_name: personName.value,
    zi_convention: reqZi,
    query_topic: reqTopic,
    facing_deg: validDeg,
  };
  if (activePerson.value?.birth_province) payload.birth_province = activePerson.value.birth_province;
  if (activePerson.value?.birth_mien) payload.birth_mien = activePerson.value.birth_mien;
  if (activePerson.value?.birth_longitude != null) payload.birth_longitude = Number(activePerson.value.birth_longitude);
  const mirror6d = localMirror6dPayload.value;
  lastLoadedMirror6dSig = mirror6d ? JSON.stringify(mirror6d) : "";
  if (mirror6d) payload.nhan_tuong_6d = mirror6d;

  try {
    const r = await fetch("/api/cross-paradigm/trang-hoi-tu", {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify(payload),
    });
    if (seq !== reqSeq) return;
    if (r.status === 503) {
      const errBody = await r.json().catch(() => ({}));
      report.value = null;
      lastSnapshot.value = null;
      unavailableMsg.value = cleanNote(
        errBody?.detail
          || "Trang Hội Tụ 12 môn đang hoàn tất đợt kiểm định phản biện trước khi mở chính thức. Bạn vẫn có thể xem từng môn ở menu Trường phái."
      );
      return;
    }
    if (!r.ok) {
      const errBody = await r.json().catch(() => ({}));
      report.value = null;
      lastSnapshot.value = null;
      errorMsg.value = formatApiError(errBody, r.status);
      return;
    }
    const d = await r.json();
    if (seq !== reqSeq) return;
    report.value = d;
    lastSnapshot.value = {
      person_key: reqPersonKey,
      zi_convention: reqZi,
      query_topic: reqTopic || "",
      concordance_pct: d?.overview?.concordance_pct ?? null,
      snapshot_digest: d?.snapshot_digest || "",
    };
    savedList.value = Array.isArray(d.ung_nghiem_saved) ? d.ung_nghiem_saved : [];
    openCitations.value = {};
  } catch (e) {
    if (seq !== reqSeq) return;
    report.value = null;
    lastSnapshot.value = null;
    errorMsg.value = e?.message || "Không kết nối được máy chủ.";
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}

async function sendFeedback(domainId, outcome) {
  if (feedbackSaving.value[domainId]) return false;
  if (!isAuthenticated.value) {
    feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "login" };
    return false;
  }
  const snap = lastSnapshot.value || {
    person_key: personKey.value,
    zi_convention: ziConvention.value,
    query_topic: "",
    concordance_pct: report.value?.overview?.concordance_pct ?? null,
    snapshot_digest: report.value?.snapshot_digest || "",
  };
  const snapPerson = snap.person_key;
  const epoch = feedbackEpoch;
  const runId = ++feedbackRunSeq;
  feedbackSeq[domainId] = runId;
  const prevOutcome = feedbackMap.value[domainId];
  feedbackMap.value = { ...feedbackMap.value, [domainId]: outcome };
  feedbackSaving.value = { ...feedbackSaving.value, [domainId]: true };
  feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "saving" };

  try {
    const r = await fetch("/api/cross-paradigm/trang-hoi-tu/ung-nghiem", {
      method: "POST",
      headers: authHeaders(),
      credentials: "include",
      body: JSON.stringify({
        outcome,
        domain: domainId,
        person_key: snapPerson,
        zi_convention: snap.zi_convention,
        query_topic: String(snap.query_topic || "").slice(0, 300),
        concordance_pct: snap.concordance_pct,
        snapshot_digest: snap.snapshot_digest,
        note: "",
      }),
    });
    if (epoch !== feedbackEpoch || feedbackSeq[domainId] !== runId || personKey.value !== snapPerson) return false;
    if (r.ok) {
      const d = await r.json().catch(() => ({}));
      if (d?.saved) savedList.value = [d.saved, ...savedList.value].slice(0, 12);
      feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "saved" };
      return true;
    } else if (r.status === 401 || r.status === 403) {
      const nextMap = { ...feedbackMap.value };
      if (prevOutcome) nextMap[domainId] = prevOutcome;
      else delete nextMap[domainId];
      feedbackMap.value = nextMap;
      feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "login" };
      return false;
    } else {
      const nextMap = { ...feedbackMap.value };
      if (prevOutcome) nextMap[domainId] = prevOutcome;
      else delete nextMap[domainId];
      feedbackMap.value = nextMap;
      feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "error" };
      return false;
    }
  } catch {
    if (epoch !== feedbackEpoch || feedbackSeq[domainId] !== runId || personKey.value !== snapPerson) return false;
    const nextMap = { ...feedbackMap.value };
    if (prevOutcome) nextMap[domainId] = prevOutcome;
    else delete nextMap[domainId];
    feedbackMap.value = nextMap;
    feedbackStatus.value = { ...feedbackStatus.value, [domainId]: "error" };
    return false;
  } finally {
    if (epoch === feedbackEpoch && feedbackSeq[domainId] === runId) {
      feedbackSaving.value = { ...feedbackSaving.value, [domainId]: false };
    }
  }
}

function feedbackLabel(state) {
  if (state === "saving") return "Đang lưu…";
  if (state === "saved") return "Đã lưu dấu ấn ứng nghiệm";
  if (state === "login") return "Đăng nhập để lưu dài hạn";
  if (state === "error") return "Chưa lưu được, thử lại sau";
  return "";
}

function formatDateVi(iso) {
  if (typeof iso !== "string") return "";
  const m = iso.match(/^(\d{4})-(\d{2})-(\d{2})/);
  return m ? `${m[3]}/${m[2]}/${m[1]}` : iso;
}

function formatTimestampVi(iso) {
  if (typeof iso !== "string") return "";
  const d = formatDateVi(iso);
  return d || iso.slice(0, 10);
}

let lastPersonSig = "";
let lastPersonKey = "";
let lastLoadedMirror6dSig = "";

function stripReport6dSynthesis() {
  if (report.value?.overview && report.value.overview.nhan_tuong_6d_synthesis != null) {
    report.value = {
      ...report.value,
      overview: {
        ...report.value.overview,
        nhan_tuong_6d_synthesis: null,
      },
    };
  }
}

watch([personKey, birthDatetime, gender, timezone, ziConvention], ([pk, bd, gd]) => {
  const pSig = `${pk}|${bd}|${gd}`;
  const personSwitched = Boolean(lastPersonKey && pk !== lastPersonKey);
  lastPersonKey = pk;
  if (personSwitched) {
    clearLocalMirror();
    lastLoadedMirror6dSig = "";
  }
  if (lastPersonSig && pSig !== lastPersonSig) {
    lastPersonSig = pSig;
    savedList.value = [];
    pngStatus.value = "";
    hoiTuDoneBeats.value = [];
    hoiTuBridgeNote.value = "";
    feedbackMap.value = {};
    feedbackStatus.value = {};
    feedbackSaving.value = {};
    feedbackEpoch += 1;
    feedbackRunSeq += 1;
    if (ziConvention.value !== "auto") {
      ziConvention.value = "auto";
      return;
    }
  } else {
    lastPersonSig = pSig;
    feedbackMap.value = {};
    feedbackStatus.value = {};
    feedbackSaving.value = {};
    feedbackEpoch += 1;
    feedbackRunSeq += 1;
  }
  if (hasBirth.value) loadConvergence();
  else {
    report.value = null;
    lastSnapshot.value = null;
    savedList.value = [];
    unavailableMsg.value = "";
    errorMsg.value = "";
  }
});

watch(mirror6dSig, (next) => {
  if (next !== lastLoadedMirror6dSig && hasBirth.value) {
    loadConvergence();
  }
});

function syncLocalMirror() {
  loadLocalMirrorSummary();
  if (!localMirror6dPayload.value) {
    stripReport6dSynthesis();
  }
}

function clearLocalMirror() {
  stripReport6dSynthesis();
  clearLocalMirrorSummary();
}

function reopenLocalMirrorStudio() {
  requestOpenLocalMirrorTab();
  emit("open-page", "nhan-tuong");
}

onMounted(() => {
  lastPersonSig = `${personKey.value}|${birthDatetime.value}|${gender.value}`;
  lastPersonKey = personKey.value;
  syncLocalMirror();
  if (typeof window !== "undefined") {
    window.addEventListener("beforeprint", handleBeforePrint);
    window.addEventListener("afterprint", handleAfterPrint);
    window.addEventListener(LOCAL_MIRROR_EVENT, syncLocalMirror);
  }
  if (hasBirth.value) loadConvergence();
});

onBeforeUnmount(() => {
  isUnmounted = true;
  reqSeq += 1;
  feedbackEpoch += 1;
  feedbackRunSeq += 1;
  if (typeof window !== "undefined") {
    window.removeEventListener("beforeprint", handleBeforePrint);
    window.removeEventListener("afterprint", handleAfterPrint);
    window.removeEventListener(LOCAL_MIRROR_EVENT, syncLocalMirror);
  }
});
</script>

<template>
  <article class="ht-shell reading-surface" aria-label="Trang Hội Tụ 12 môn">
    <!-- ── 1. Thanh đầu: Hồ sơ, Song Lá Dạ Tý, lọc 5 mặt, câu hỏi t_query, In PDF ── -->
    <header class="ht-head">
      <div class="ht-title-block">
        <div class="ht-eyebrow">
          <span class="ht-seal" aria-hidden="true">會</span>
          <span>ĐỐI CHIẾU ĐA PHÁI · 3 TRỤC THỜI GIAN</span>
        </div>
        <h2 class="ht-title">Trang Hội Tụ 12 Môn</h2>
        <p class="ht-sub">
          Hồ sơ đang xem: <strong>{{ personName }}</strong>
          <span v-if="birthDatetime"> · {{ birthDatetime.replace("T", " ").slice(0, 16) }}</span>
        </p>
      </div>
      <div class="ht-head-actions no-print">
        <button
          type="button"
          class="ht-btn-ghost ht-print-btn"
          :disabled="!report"
          @click="printOnePage"
        >
          <Printer :size="15" aria-hidden="true" />
          <span>In / Lưu PDF</span>
        </button>
      </div>
    </header>

    <section
      v-if="localMirrorSummaryRef"
      class="ht-bridge-card"
      data-test="ht-local-mirror-bridge"
      aria-label="Đối chiếu Nhân Tướng vừa tự soi tại máy"
    >
      <div style="display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px;">
        <span class="ht-tier1-kicker">
          Nhân Tướng vừa tự soi tại máy (0 ảnh gửi máy chủ · chỉ lưu tạm trong tab này)
        </span>
        <div class="no-print" style="display: flex; flex-wrap: wrap; gap: 8px;">
          <button type="button" class="ht-btn-ghost" @click="reopenLocalMirrorStudio">Mở lại Phòng Tự Soi</button>
          <button type="button" class="ht-btn-ghost" @click="clearLocalMirror">Xóa khỏi phiên</button>
        </div>
      </div>
      <div v-if="localMirrorSummaryRef.channels_used?.length" class="ht-bridge-chips" aria-label="Các kênh đã tự soi tại máy">
        <span v-for="ch in localMirrorSummaryRef.channels_used" :key="ch" class="ht-bridge-chip">{{ ch }}</span>
      </div>
      <div v-if="activeNhanTuong6d" class="ht-nt6d-card" data-test="ht-nt-6d-card">
        <div class="ht-nt6d-head">
          <div class="ht-nt6d-title-wrap">
            <h4 class="ht-nt6d-title">{{ activeNhanTuong6d.tieu_de_vi }}</h4>
            <span class="ht-nt6d-meta">
              {{ activeNhanTuong6d.dimensions_count }}/6 chiều phi định danh ·
              {{ activeNhanTuong6d.isServerCrossRef ? "Đã đối chiếu Tử Vi × Bát Tự × Thần Số" : "Bản cục bộ tại máy" }}
            </span>
          </div>
          <div class="ht-nt6d-badges">
            <span v-if="activeNhanTuong6d.confidence_cap_pct != null" class="ht-nt6d-badge">
              {{ activeNhanTuong6d.input_mode === "single_image_static" ? "Khóa trần 65% (ảnh tĩnh)" : "Đa khung động" }}
            </span>
            <span class="ht-nt6d-badge ht-nt6d-badge-safe">Phi y tế</span>
          </div>
        </div>
        <p v-if="activeNhanTuong6d.tong_hop_6d_vi" class="ht-nt6d-summary">
          {{ activeNhanTuong6d.tong_hop_6d_vi }}
        </p>
        <div class="ht-nt6d-grid">
          <article
            v-for="dim in activeNhanTuong6d.dimensions"
            :key="dim.id"
            class="ht-nt6d-dim"
            :class="{ 'is-empty': !dim.has_signal }"
            :data-test="`ht-nt-6d-dim-${dim.id}`"
          >
            <div class="ht-nt6d-dim-top">
              <strong>{{ dim.label_vi }}</strong>
              <span v-if="dim.badge_vi" class="ht-nt6d-dim-badge">{{ dim.badge_vi }}</span>
            </div>
            <p class="ht-nt6d-dim-reading">{{ dim.reading_vi }}</p>
            <div v-if="dim.pillars && dim.pillars.length" class="ht-nt6d-pillars" aria-label="Bốn trụ Nhãn Thần">
              <div v-for="p in dim.pillars" :key="p.key" class="ht-nt6d-pillar-row">
                <span>{{ p.label_vi }}</span>
                <span class="ht-nt6d-bar" aria-hidden="true">
                  <span class="ht-nt6d-bar-fill" :style="{ width: `${p.pct}%` }" />
                </span>
                <strong>{{ Number.isInteger(p.pct) ? `${p.pct}%` : `${p.pct.toFixed(1)}%` }}</strong>
              </div>
            </div>
            <p v-if="dim.cross_ref_vi" class="ht-nt6d-dim-cross">{{ dim.cross_ref_vi }}</p>
          </article>
        </div>
        <p v-if="activeNhanTuong6d.duong_than_7_ngay_vi" class="ht-nt6d-focus">
          <strong>Gợi ý dưỡng thần 7 ngày:</strong> {{ activeNhanTuong6d.duong_than_7_ngay_vi }}
        </p>
        <p v-if="activeNhanTuong6d.mien_tru_phi_y_te_vi" class="ht-nt6d-note">
          {{ activeNhanTuong6d.mien_tru_phi_y_te_vi }}
        </p>
      </div>
      <template v-else>
        <p v-if="localMirrorSummaryRef.tier1_headline_vi"><strong>{{ localMirrorSummaryRef.tier1_headline_vi }}</strong></p>
        <p
          v-if="localMirrorSummaryRef.tier1_imagery_nature_vi && localMirrorSummaryRef.tier1_imagery_modern_vi"
          class="ht-bridge-act"
        >
          Ví von gần gũi: giống <em>{{ localMirrorSummaryRef.tier1_imagery_nature_vi }}</em> — tựa <em>{{ localMirrorSummaryRef.tier1_imagery_modern_vi }}</em>.
        </p>
        <p v-if="localMirrorSummaryRef.tier2_summary_vi" class="ht-bridge-act">
          {{ localMirrorSummaryRef.tier2_summary_vi }}
        </p>
        <p v-if="localMirrorSummaryRef.tier1_action_vi" class="ht-bridge-act">
          <strong>Gợi ý nhỏ:</strong> {{ localMirrorSummaryRef.tier1_action_vi }}
        </p>
      </template>
      <details v-if="localMirrorSummaryRef.tier3_habits?.length" class="ht-bridge-habits">
        <summary>Xem lịch tự rèn 7 ngày ({{ localMirrorSummaryRef.tier3_habits.length }} bước)</summary>
        <ul>
          <li v-for="(h, i) in localMirrorSummaryRef.tier3_habits" :key="i">{{ h }}</li>
        </ul>
      </details>
    </section>

    <section
      v-else
      class="no-print ht-bridge-card ht-bridge-invite"
      data-test="ht-local-mirror-invite"
      aria-label="Mời ghép sắc diện và thần khí hôm nay vào lá số gốc"
    >
      <div class="ht-bridge-invite-row">
        <div class="ht-bridge-invite-copy">
          <span class="ht-tier1-kicker">Bồi đắp hồ sơ hôm nay · Không gửi ảnh lên máy chủ</span>
          <p><strong>Ghép sắc diện &amp; thần khí hôm nay vào lá số gốc</strong></p>
          <p class="ht-bridge-act">
            Soi nhanh 30 giây ngay trên thiết bị (khuôn mặt, bàn tay, hoa tay hoặc giọng nói) để xem nhịp hôm nay đang hòa hợp hay lệch nhịp với nết gốc — không tải ảnh lên mạng, đóng tab là tự xóa.
          </p>
        </div>
        <button
          type="button"
          class="ht-bridge-invite-btn"
          data-test="ht-local-mirror-invite-btn"
          @click="reopenLocalMirrorStudio"
        >
          Mở Phòng Tự Soi
        </button>
      </div>
      <details class="ht-bridge-habits ht-bridge-trace">
        <summary>Nguyên lý vận hành &amp; nguồn sách gốc</summary>
        <ul>
          <li>
            <strong>Nguyên lý:</strong> Lá số ngày sinh gợi mở nết gốc; sắc diện, hơi thở và giọng nói cho thấy trạng thái hiện tại. Luôn giữ thứ bậc <em>Dáng vẻ 10% &lt; Sắc mặt &amp; hơi thở 20% &lt; Ánh mắt &amp; giọng nói 30% &lt; Thói quen &amp; lòng thành 40%</em>.
          </li>
          <li>
            <strong>Sách gốc đối chiếu (mở ở tab mới):</strong>
            <a
              href="/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf"
              target="_blank"
              rel="noopener noreferrer"
              class="ht-bridge-pdf-link"
            >Băng Giám &amp; Tuân Tử</a> ·
            <a
              href="/api/library/restored-books/nhan-tuong-tay-phuong-cheiro-galton/export-pdf"
              target="_blank"
              rel="noopener noreferrer"
              class="ht-bridge-pdf-link"
            >Cheiro &amp; Galton (1892)</a> ·
            <a
              href="/api/library/restored-books/nhan-tuong-helmholtz-1895-pd/export-pdf"
              target="_blank"
              rel="noopener noreferrer"
              class="ht-bridge-pdf-link"
            >Helmholtz (1895)</a>.
          </li>
        </ul>
      </details>
    </section>

    <div class="no-print ht-controls-panel">
      <ActivePersonBar />

      <div class="ht-control-grid">
        <label class="ht-field ht-field-wide">
          <span>Câu hỏi quyết định (bật 4 môn chiêm sự trục câu hỏi)</span>
          <input
            v-model="queryTopic"
            type="text"
            class="ht-input-question"
            maxlength="300"
            placeholder="Ví dụ: Quý tới có nên mở rộng chi nhánh mới không?"
            @keydown.enter.prevent="loadConvergence"
          />
        </label>

        <label class="ht-field">
          <span>Hướng cửa (0–359°)</span>
          <input
            v-model="facingDeg"
            type="number"
            min="0"
            max="359"
            step="1"
            class="ht-input-deg"
            placeholder="vd: 180"
          />
        </label>

        <div class="ht-field ht-field-action">
          <button
            type="button"
            class="ht-btn-primary ht-run-btn"
            :disabled="loading || !hasBirth"
            @click="loadConvergence"
          >
            <Sparkles :size="15" aria-hidden="true" />
            <span>{{ loading ? "Đang hội tụ…" : "Hội tụ 12 môn" }}</span>
          </button>
        </div>
      </div>

      <div class="ht-filter-row">
        <div
          v-if="isEarlyZiWindow || ziConvention !== 'auto'"
          class="ht-zi-toggle"
          role="group"
          aria-label="Quy ước Song Lá Giờ Dạ Tý 23:00–00:00"
        >
          <span class="ht-zi-label">Song Lá Dạ Tý:</span>
          <button
            type="button"
            class="ht-zi-btn"
            :class="{ active: selectedZi === 'early' }"
            :aria-pressed="selectedZi === 'early'"
            @click="ziConvention = 'early'"
          >
            Lá A · Sang ngày mới
          </button>
          <button
            type="button"
            class="ht-zi-btn"
            :class="{ active: selectedZi === 'late' }"
            :aria-pressed="selectedZi === 'late'"
            @click="ziConvention = 'late'"
          >
            Lá B · Giữ ngày gốc
          </button>
        </div>

        <div class="ht-facet-chips" role="group" aria-label="Lọc theo 5 mặt đời sống">
          <button
            v-for="opt in FACET_OPTIONS"
            :key="opt.id"
            type="button"
            class="ht-facet-chip"
            :class="{ active: selectedFacet === opt.id }"
            :aria-pressed="selectedFacet === opt.id"
            @click="selectedFacet = opt.id"
          >
            {{ opt.label }}
          </button>
        </div>
      </div>
      <p v-if="facingWarning" class="ht-facing-warn" role="status">{{ facingWarning }}</p>
    </div>

    <p v-if="!hasBirth" class="ht-empty">
      Chưa có ngày giờ sinh — hãy chọn hoặc thêm hồ sơ ở mục <strong>Hồ sơ</strong> để dựng Trang Hội Tụ 12 môn.
    </p>
    <p v-else-if="unavailableMsg" class="ht-pending-gate" role="status">{{ unavailableMsg }}</p>
    <p v-else-if="errorMsg" class="ht-error" role="alert">{{ errorMsg }}</p>
    <p v-else-if="loading && !report" class="ht-loading" role="status">
      Đang đối chiếu liên môn và trích cổ tịch Tháp 12 Tầng…
    </p>

    <template v-if="report">
      <!-- ── TẦNG 1: Đọc đời thường (mở sẵn, <= 30 giây hiểu ngay, 0 Hán Việt nghề, 0 câu nhắc máy chủ) ── -->
      <section class="ht-section ht-tier1-hero" data-tier="1" aria-label="Tóm tắt đời thường">
        <div class="ht-section-head">
          <h3>{{ plainOverview.headline_vi }}</h3>
          <span class="ht-tier1-tag">Tóm tắt đời thường</span>
        </div>
        <figure class="ht-imagery-card" data-test="ht-imagery-card" aria-label="Hình ảnh dễ liên tưởng">
          <figcaption class="ht-imagery-kicker">Hình ảnh dễ liên tưởng</figcaption>
          <p class="ht-imagery-text">{{ plainOverview.imagery_vi }}</p>
          <div class="ht-imagery-pair">
            <span><strong>Thiên nhiên:</strong> {{ plainOverview.imagery_nature_vi }}</span>
            <span><strong>Đời sống nay:</strong> {{ plainOverview.imagery_modern_vi }}</span>
          </div>
        </figure>
        <div class="ht-tier1-grid">
          <div class="ht-tier1-card">
            <span class="ht-tier1-kicker">1 · Nhịp thực tế lúc này</span>
            <p>{{ plainOverview.tempo_vi }}</p>
          </div>
          <div class="ht-tier1-card">
            <span class="ht-tier1-kicker">2 · Chỗ dễ căng hoặc vấp</span>
            <p>{{ plainOverview.tension_vi }}</p>
          </div>
          <div class="ht-tier1-card ht-tier1-card-action">
            <span class="ht-tier1-kicker">3 · Một việc làm ngay</span>
            <p>{{ plainOverview.action_now_vi }}</p>
          </div>
        </div>
        <div class="ht-depth-grid" data-test="ht-depth-grid">
          <div class="ht-depth-card">
            <span class="ht-tier1-kicker">Nội tâm sâu · Tự soi phản ứng</span>
            <p>{{ plainDepth.inner_mirror_vi }}</p>
          </div>
          <div class="ht-depth-card">
            <span class="ht-tier1-kicker">Cửa sáng hành động · Thời điểm mở bước</span>
            <p>{{ plainDepth.action_window_vi }}</p>
          </div>
        </div>
        <div v-if="nhanTuongBridge" class="ht-bridge-card" data-test="ht-nt-bridge">
          <span class="ht-tier1-kicker">{{ nhanTuongBridge.tieu_de }}<template v-if="nhanTuongBridge.nhan"> · {{ nhanTuongBridge.nhan }}</template></span>
          <p>{{ nhanTuongBridge.cau }}</p>
          <p v-if="nhanTuongBridge.viec" class="ht-bridge-act"><strong>Gợi ý nhỏ:</strong> {{ nhanTuongBridge.viec }}</p>
        </div>

        <div v-if="hoiTuBridgeBeatId || hoiTuBridgeNote" class="no-print" data-test="ht-story-bridge-wrap">
          <InlineStoryBridge
            v-if="hoiTuBridgeBeatId"
            :beat-id="hoiTuBridgeBeatId"
            :initial-data="hoiTuBridgeInitial"
            @bridge-submit="onHoiTuBridgeSubmit"
            @bridge-defer="onHoiTuBridgeDefer"
            @bridge-open-mirror="reopenLocalMirrorStudio"
            @bridge-open-family="jumpToTab('family')"
            @bridge-open-tim-gio-sinh="jumpToTab('trang-chu')"
          />
          <p v-if="hoiTuBridgeNote" class="ht-bridge-act" role="status" aria-live="polite">
            {{ hoiTuBridgeNote }}
          </p>
        </div>
      </section>

      <details v-if="tier1TechAnchors.length" class="ht-tier1-tech" data-tier="2">
        <summary class="ht-tier1-tech-sum">Ký hiệu cổ học tham chiếu (tùy chọn)</summary>
        <p class="ht-tier1-tech-line">{{ tier1TechAnchors.join(" · ") }}</p>
      </details>

      <div class="ht-share-row no-print">
        <button
          type="button"
          class="ht-share-png-btn"
          data-test="ht-export-png-btn"
          :disabled="exportingPng"
          @click="exportHoiTuPng"
        >
          <Download :size="16" aria-hidden="true" />
          <span>{{ exportingPng ? "Đang vẽ thẻ PNG…" : "Xuất thẻ ảnh Hội Tụ (PNG)" }}</span>
        </button>
        <span class="ht-share-note">Vẽ 100% tại máy · Không kèm ngày sinh</span>
        <span v-if="pngStatus" class="ht-share-status" role="status">{{ pngStatus }}</span>
      </div>

      <!-- ── 5 Mặt Đời Sống (Tầng 1 lời thường mở sẵn + Tầng 3 nguyên văn sách cổ mặc định ĐÓNG) ── -->
      <section class="ht-section" data-tier="1" aria-label="Năm mặt đời sống">
        <div class="ht-section-head">
          <h3>5 Mặt Đời Sống</h3>
          <span class="ht-count-meta">{{ visibleDomains.length }} / {{ DOMAIN_ORDER.length }} mặt</span>
        </div>

        <div class="ht-facets-grid">
          <article
            v-for="dom in visibleDomains"
            :key="dom.id"
            class="ht-facet-card"
          >
            <div class="ht-facet-top">
              <div>
                <h4>{{ dom.title_vi }}</h4>
                <span class="ht-facet-axis">
                  Đối chiếu: {{ (dom.agreeing_schools || []).map(schoolLabel).join(" · ") || "Tổng hợp nền" }}
                </span>
              </div>
              <button
                v-if="dom.target_tab"
                type="button"
                class="ht-inline-jump no-print"
                @click="jumpToTab(dom.target_tab)"
              >
                Xem sâu →
              </button>
            </div>

            <p class="ht-facet-summary">{{ plainDomainSummary(dom) }}</p>

            <!-- Tầng 3: Ngăn kéo học thuật mặc định ĐÓNG -->
            <div v-if="(dom.citations || []).length" class="ht-cite-wrap" data-tier="3">
              <button
                type="button"
                class="ht-cite-toggle no-print"
                :aria-expanded="Boolean(openCitations[dom.id] || printForceOpen)"
                @click="toggleCitations(dom.id)"
              >
                <BookOpen :size="14" aria-hidden="true" />
                <span>{{ openCitations[dom.id] ? "Ẩn nguyên văn sách cổ" : `Xem nguyên văn sách cổ (${dom.citations.length})` }}</span>
              </button>

              <div v-show="openCitations[dom.id] || printForceOpen" class="ht-cite-box">
                <p v-if="dom.summary_vi" class="ht-cite-tech-note">
                  <strong>Ghi chú đối chiếu:</strong> {{ cleanNote(dom.summary_vi) }}
                </p>
                <blockquote
                  v-for="(c, ci) in dom.citations"
                  :key="`${dom.id}-c-${c.card_id || ci}`"
                  class="ht-cite-item"
                >
                  <p v-if="c.statement_vi" class="ht-cite-vi">{{ cleanNote(c.statement_vi) }}</p>
                  <footer class="ht-cite-src">
                    <span>{{ schoolLabel(c.school) }}</span>
                    <span v-if="tierText(c.epistemic_tier)"> · {{ tierText(c.epistemic_tier) }}</span>
                    <span v-if="c.is_reversed"> · góc đảo chiều</span>
                    <template v-if="citationBookMeta(c).title">
                      <span> · </span>
                      <button
                        v-if="citationBookMeta(c).bookSlug"
                        type="button"
                        class="ht-cite-book-btn"
                        @click="handleOpenCitationBook(c)"
                      >
                        {{ citationBookMeta(c).title }}
                      </button>
                      <span v-else>{{ citationBookMeta(c).title }}</span>
                    </template>
                  </footer>
                </blockquote>
              </div>
            </div>

            <!-- Dấu Ấn Ứng Nghiệm 1 chạm -->
            <div class="ht-feedback-bar no-print" role="group" :aria-label="`Dấu ấn ứng nghiệm cho ${dom.title_vi}`">
              <span class="ht-fb-label">Ứng nghiệm:</span>
              <button
                type="button"
                class="ht-fb-btn"
                :disabled="Boolean(feedbackSaving[dom.id])"
                :class="{ active: feedbackMap[dom.id] === 'dung' }"
                :aria-pressed="feedbackMap[dom.id] === 'dung'"
                @click="sendFeedback(dom.id, 'dung')"
              >
                <CheckCircle2 :size="13" aria-hidden="true" />
                <span>Đúng thực tế</span>
              </button>
              <button
                type="button"
                class="ht-fb-btn"
                :disabled="Boolean(feedbackSaving[dom.id])"
                :class="{ active: feedbackMap[dom.id] === 'dang_theo_doi' }"
                :aria-pressed="feedbackMap[dom.id] === 'dang_theo_doi'"
                @click="sendFeedback(dom.id, 'dang_theo_doi')"
              >
                <Eye :size="13" aria-hidden="true" />
                <span>Đang theo dõi</span>
              </button>
              <button
                type="button"
                class="ht-fb-btn"
                :disabled="Boolean(feedbackSaving[dom.id])"
                :class="{ active: feedbackMap[dom.id] === 'chua_khop' }"
                :aria-pressed="feedbackMap[dom.id] === 'chua_khop'"
                @click="sendFeedback(dom.id, 'chua_khop')"
              >
                <XCircle :size="13" aria-hidden="true" />
                <span>Chưa khớp</span>
              </button>
              <span v-if="feedbackStatus[dom.id]" class="ht-fb-status">
                {{ feedbackLabel(feedbackStatus[dom.id]) }}
              </span>
            </div>
          </article>
        </div>
        <p v-if="!visibleDomains.length" class="ht-muted">
          Chưa có dữ liệu cho mặt đời sống đang chọn.
        </p>
      </section>

      <!-- ── TẦNG 2: Vì sao lại nhận định vậy? (mặc định ĐÓNG, mở khi cần đối chiếu 12 môn & 3 trục) ── -->
      <details
        class="ht-tier2-details"
        data-tier="2"
        :open="tier2Open || printForceOpen"
        @toggle="onTier2Toggle"
      >
        <summary class="ht-tier2-summary">
          <span class="ht-tier2-title-wrap">
            <strong>Vì sao lại nhận định vậy?</strong>
            <span class="ht-tier2-sub">Xem đối chiếu 12 môn, 3 trục thời gian, chỗ khác biệt, 3 việc gợi ý &amp; 3 ngày thuận</span>
          </span>
          <ChevronDown :size="18" class="ht-tier2-chevron" aria-hidden="true" />
        </summary>

        <div class="ht-tier2-body">
          <p v-if="report.adr0042_note" class="ht-adr-note">{{ cleanNote(report.adr0042_note) }}</p>
          <p v-else-if="isEarlyZiWindow && report.active_convention?.note_vi" class="ht-zi-note">
            {{ cleanNote(report.active_convention.note_vi) }}
          </p>

          <!-- Thước đo Hội Tụ 3 Trục (SVG nhẹ) + Huy hiệu các môn tham gia -->
          <section class="ht-section ht-axes-section" aria-label="Thước đo Hội Tụ 3 Trục">
            <div class="ht-section-head">
              <h3>Thước đo Hội Tụ 3 Trục</h3>
              <div class="ht-meta-pills">
                <span v-if="concordancePct != null" class="ht-overall-badge">
                  Đồng thuận: <strong>{{ concordancePct }}%</strong>
                </span>
                <span class="ht-overall-badge">
                  <strong>{{ report.overview?.schools_count || 0 }}</strong> môn tham gia
                </span>
                <span
                  v-for="el in (report.overview?.resonant_elements || [])"
                  :key="el"
                  class="ht-el-pill"
                >
                  Hành cộng hưởng: {{ el }}
                </span>
              </div>
            </div>

            <p v-if="report.overview?.dominant_tempo_vi" class="ht-tempo-line">
              {{ cleanNote(report.overview.dominant_tempo_vi) }}
            </p>

            <div class="ht-axes-grid">
              <div v-for="ax in axesList" :key="ax.key" class="ht-axis-card">
                <div class="ht-gauge-wrap">
                  <svg class="ht-gauge" viewBox="0 0 76 76" aria-hidden="true">
                    <circle class="ht-gauge-track" cx="38" cy="38" r="30" />
                    <circle
                      class="ht-gauge-fill"
                      :class="`ht-gauge-${ax.key}`"
                      cx="38"
                      cy="38"
                      r="30"
                      :stroke-dasharray="gaugeDash(ax.pct)"
                    />
                  </svg>
                  <div class="ht-gauge-num">
                    <span class="ht-num">{{ ax.pct }}%</span>
                    <span class="ht-code">{{ ax.code }}</span>
                  </div>
                </div>
                <div class="ht-axis-body">
                  <div class="ht-axis-title">{{ ax.title }} <small>{{ ax.countLabel }}</small></div>
                  <p class="ht-axis-sub">{{ ax.subtitle }}</p>
                  <p v-if="ax.summary" class="ht-axis-summary">{{ cleanNote(ax.summary) }}</p>
                </div>
              </div>
            </div>

            <div v-if="includedSchools.length" class="ht-schools-bar" aria-label="Các môn tham gia">
              <button
                v-for="scId in includedSchools"
                :key="scId"
                type="button"
                class="ht-school-badge"
                :disabled="!schoolTab(scId)"
                @click="jumpToTab(schoolTab(scId))"
              >
                <span class="ht-school-dot" :class="`dot-${schoolAxis(scId)}`" aria-hidden="true"></span>
                <span>{{ schoolLabel(scId) }}</span>
              </button>
            </div>
          </section>

          <section
            v-if="Array.isArray(report.dinh_ly_van_hanh) && report.dinh_ly_van_hanh.length"
            class="ht-section ht-theorems-section"
            data-test="hoi-tu-dinh-ly-van-hanh"
            aria-label="Định lý gốc đang vận hành trên lá số này"
          >
            <div class="ht-section-head">
              <h3>Định lý gốc đang vận hành trên lá số này</h3>
              <span class="ht-overall-badge">{{ report.dinh_ly_van_hanh.length }} quy luật gần nhất</span>
            </div>
            <div class="ht-theorems-grid">
              <article
                v-for="dl in report.dinh_ly_van_hanh"
                :key="dl.id"
                class="ht-theorem-card"
              >
                <div class="ht-theorem-kicker">{{ dl.mon || 'Tử Vi' }}</div>
                <h4 class="ht-theorem-title">{{ dl.ten }}</h4>
                <p class="ht-theorem-reason">{{ dl.ly_do_khop }}</p>
                <p v-if="dl.tom_tat_doi_thuong" class="ht-theorem-summary">{{ dl.tom_tat_doi_thuong }}</p>
                <details class="ht-theorem-more">
                  <summary>Xem hình ảnh &amp; câu tự soi</summary>
                  <p v-if="dl.tuong_thien_nhien"><strong>Thiên nhiên:</strong> {{ dl.tuong_thien_nhien }}</p>
                  <p v-if="dl.tuong_hien_dai_thuan"><strong>Đời sống thuận:</strong> {{ dl.tuong_hien_dai_thuan }}</p>
                  <p v-if="dl.tuong_hien_dai_qua_tai"><strong>Khi quá tải:</strong> {{ dl.tuong_hien_dai_qua_tai }}</p>
                  <p v-if="dl.khe_tinh_thuc"><strong>Tự soi:</strong> {{ dl.khe_tinh_thuc }}</p>
                </details>
              </article>
            </div>
          </section>

          <section v-if="visibleDomains.length" class="ht-section" aria-label="Chi tiết đối chiếu theo 5 mặt">
            <div class="ht-section-head">
              <h3>Chi tiết đối chiếu chuyên môn</h3>
            </div>
            <div class="ht-tech-grid">
              <div v-for="dom in visibleDomains" :key="`${dom.id}-tech`" class="ht-tech-row">
                <strong>{{ dom.title_vi }}</strong>
                <p>{{ cleanNote(dom.summary_vi) }}</p>
              </div>
            </div>
          </section>

          <!-- Bàn Phân Xử Chỗ Khác Biệt + 3 Đòn Bẩy Hành Động + 3 Ngày Trạch Nhật -->
          <div class="ht-bottom-grid">
            <section class="ht-section ht-arb-card" aria-label="Bàn Phân Xử Chỗ Khác Biệt">
              <div class="ht-section-head">
                <h3><Scale :size="16" aria-hidden="true" /> Bàn Phân Xử Chỗ Khác Biệt</h3>
              </div>
              <ul v-if="(report.divergences || []).length" class="ht-arb-list">
                <li v-for="(it, idx) in report.divergences" :key="`arb-${idx}`" class="ht-arb-item">
                  <div class="ht-arb-topic">
                    <strong>{{ cleanNote(it.chu_de) }}</strong>
                  </div>
                  <div class="ht-arb-pair">
                    <span>{{ cleanNote(it.goc_nhin_a) }}</span>
                    <span>{{ cleanNote(it.goc_nhin_b) }}</span>
                  </div>
                  <p v-if="it.ly_do" class="ht-arb-desc">{{ cleanNote(it.ly_do) }}</p>
                  <p v-if="it.cach_dung" class="ht-arb-res"><strong>Cách dùng:</strong> {{ cleanNote(it.cach_dung) }}</p>
                </li>
              </ul>
              <p v-else class="ht-muted">Các môn đang xét không có chỗ lệch đáng kể cần phân xử.</p>
            </section>

            <section class="ht-section ht-lever-card" aria-label="Ba Đòn Bẩy Hành Động">
              <div class="ht-section-head">
                <h3><Compass :size="16" aria-hidden="true" /> 3 Đòn Bẩy Hành Động</h3>
              </div>
              <ol v-if="(report.actions || []).length" class="ht-lever-list">
                <li v-for="lv in report.actions" :key="`lv-${lv.so}`" class="ht-lever-item">
                  <div class="ht-lever-head">
                    <span class="ht-lever-rank">{{ lv.so }}</span>
                    <strong>{{ lv.can_cu_phai }}</strong>
                  </div>
                  <p class="ht-do"><span>Nên làm:</span> {{ lv.viec_nen_lam }}</p>
                  <p class="ht-avoid"><span>Nên tránh:</span> {{ lv.viec_nen_tranh }}</p>
                </li>
              </ol>
              <p v-else class="ht-muted">Chưa có gợi ý hành động cụ thể.</p>
            </section>
          </div>

          <section class="ht-section ht-days-section" aria-label="3 Ngày Trạch Nhật Thuận trong 14 ngày tới">
            <div class="ht-section-head">
              <h3><CalendarCheck :size="16" aria-hidden="true" /> 3 Ngày Trạch Nhật Thuận (14 ngày tới)</h3>
            </div>
            <div v-if="(report.auspicious_windows || []).length" class="ht-days-grid">
              <article v-for="day in report.auspicious_windows" :key="day.date" class="ht-day-card">
                <div class="ht-day-top">
                  <strong>{{ formatDateVi(day.date) }}</strong>
                  <span v-if="day.score != null" class="ht-day-score">{{ day.score }}/100</span>
                </div>
                <div class="ht-day-cc">
                  {{ day.can_chi_day }}
                  <span v-if="day.lunar_label"> · {{ day.lunar_label }}</span>
                </div>
                <p class="ht-day-note">
                  <span v-if="day.truc">Trực {{ day.truc }}</span>
                  <span v-if="day.hoang_hac"> · {{ day.hoang_hac }}</span>
                </p>
                <p v-if="day.owner_note" class="ht-day-note">{{ day.owner_note }}</p>
                <p v-if="(day.flags_ky || []).length" class="ht-day-caveat">
                  Lưu ý: {{ day.flags_ky.join(" · ") }}
                </p>
              </article>
            </div>
            <p v-else class="ht-muted">Chưa có dữ liệu lịch Trạch Nhật 14 ngày tới.</p>
          </section>
        </div>
      </details>

      <section v-if="savedList.length" class="ht-section ht-history-section no-print" aria-label="Dấu ấn ứng nghiệm đã lưu">
        <div class="ht-section-head">
          <h3>Dấu Ấn Ứng Nghiệm đã lưu ({{ savedList.length }})</h3>
        </div>
        <ul class="ht-history-list">
          <li v-for="row in savedList.slice(0, 6)" :key="row.id" class="ht-history-row">
            <strong>{{ DOMAIN_LABEL[row.domain] || row.domain }}</strong>
            <span class="ht-history-outcome">{{ OUTCOME_LABEL[row.outcome] || row.outcome }}</span>
            <small>{{ formatTimestampVi(row.created_at_utc) }}</small>
          </li>
        </ul>
      </section>

      <footer class="ht-guard">
        {{ report.paradigm_guard || "Đọc đồng dạng 12 môn để đối chiếu cấu trúc — không phán định định mệnh." }}
      </footer>
    </template>
  </article>
</template>

<style scoped>
.ht-shell {
  display: flex;
  flex-direction: column;
  gap: 16px;
  color: var(--read-text);
  max-width: 1120px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
}
.ht-shell :is(button, input):focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.ht-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  flex-wrap: wrap;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--read-border);
}
.ht-eyebrow {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 0.75rem;
  letter-spacing: 0.08em;
  color: var(--read-han);
  font-weight: 600;
}
.ht-seal {
  display: inline-grid;
  place-items: center;
  width: 22px;
  height: 22px;
  border-radius: 4px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-family: var(--font-display);
  font-size: 0.85rem;
}
.ht-title {
  margin: 4px 0 2px;
  font-family: var(--font-display);
  font-size: clamp(1.35rem, 2.5vw, 1.8rem);
  color: var(--read-heading);
  letter-spacing: 0.01em;
}
.ht-sub { margin: 0; font-size: 0.88rem; color: var(--read-text-soft); }
.ht-controls-panel {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  box-shadow: var(--read-shadow-card);
}
.ht-control-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 150px auto;
  gap: 10px;
  align-items: end;
}
@media (max-width: 720px) {
  .ht-control-grid { grid-template-columns: 1fr; }
}
.ht-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 0.8rem;
  color: var(--read-text-dim);
  min-width: 0;
}
.ht-field input {
  width: 100%;
  box-sizing: border-box;
  min-height: 38px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-family: var(--font-sans);
  font-size: 0.9rem;
}
.ht-btn-primary {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 38px;
  padding: 8px 16px;
  border: 1px solid var(--read-border-strong);
  border-radius: 8px;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.ht-btn-primary:disabled { opacity: 0.55; cursor: not-allowed; }
.ht-btn-ghost {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font-size: 0.84rem;
  cursor: pointer;
}
.ht-btn-ghost:disabled { opacity: 0.5; cursor: not-allowed; }
.ht-filter-row {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  align-items: center;
  justify-content: space-between;
}
.ht-zi-toggle {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.ht-zi-label { font-size: 0.78rem; color: var(--read-han); font-weight: 600; }
.ht-zi-btn,
.ht-facet-chip {
  padding: 5px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  font-size: 0.79rem;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart);
}
.ht-zi-btn.active,
.ht-facet-chip.active {
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  border-color: var(--read-border-strong);
  font-weight: 600;
}
.ht-facet-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.ht-empty,
.ht-loading,
.ht-muted { color: var(--read-text-dim); font-size: 0.9rem; margin: 0; }
.ht-facing-warn {
  margin: 0;
  font-size: 0.8rem;
  color: var(--read-han);
}
.ht-pending-gate {
  margin: 0;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-text);
  font-size: 0.9rem;
  line-height: 1.55;
}
.ht-error {
  color: var(--read-vermilion-text);
  background: var(--read-vermilion-soft);
  border: 1px solid var(--read-vermilion);
  border-radius: 8px;
  padding: 10px 12px;
  margin: 0;
  font-size: 0.88rem;
}
.ht-tier1-hero {
  border-color: var(--read-border-strong);
  background: var(--read-surface-elevated);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ht-imagery-card {
  margin: 0;
  padding: 12px 15px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  border-left: 3px solid var(--read-han);
  background: var(--read-cite-bg);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.ht-imagery-kicker {
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}
.ht-imagery-text {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.02rem;
  line-height: 1.5;
  color: var(--read-heading);
}
.ht-imagery-pair {
  display: flex;
  flex-wrap: wrap;
  gap: 6px 14px;
  font-size: 0.79rem;
  color: var(--read-text-soft);
}
.ht-depth-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 720px) {
  .ht-depth-grid { grid-template-columns: 1fr; }
}
.ht-depth-card {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px dashed var(--read-border-strong);
  background: var(--read-bg-soft);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ht-depth-card p {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.ht-theorems-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 10px;
}
.ht-theorem-card {
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.ht-theorem-card .ht-theorem-kicker {
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}
.ht-theorem-title {
  margin: 0;
  font-size: 0.94rem;
  line-height: 1.35;
  color: var(--read-heading);
}
.ht-theorem-card p {
  margin: 0;
  font-size: 0.84rem;
  line-height: 1.5;
  color: var(--read-text);
}
.ht-theorem-card .ht-theorem-summary {
  color: var(--read-text-soft);
}
.ht-theorem-more {
  margin-top: 2px;
  padding-top: 6px;
  border-top: 1px dashed var(--read-rule);
}
.ht-theorem-more summary {
  cursor: pointer;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--read-text-dim);
}
.ht-theorem-more p {
  margin-top: 4px;
  font-size: 0.82rem;
  color: var(--read-text-soft);
}
.ht-bridge-card {
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-jade);
  background: var(--read-note-bg);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.ht-bridge-card p {
  margin: 0;
  font-size: 0.89rem;
  line-height: 1.5;
  color: var(--read-text);
}
.ht-bridge-act { color: var(--read-text-soft); font-size: 0.85rem; }
.ht-share-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px 14px;
  padding: 10px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  box-sizing: border-box;
  max-width: 100%;
}
.ht-share-png-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  min-height: 44px;
  padding: 10px 16px;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  max-width: 100%;
  box-sizing: border-box;
  transition: background-color 160ms var(--ease-out-quart), border-color 160ms var(--ease-out-quart), transform 120ms var(--ease-out-quart);
}
.ht-share-png-btn:hover:not(:disabled) {
  border-color: var(--read-han);
  background: var(--read-cite-bg);
}
.ht-share-png-btn:active:not(:disabled) { transform: translateY(1px); }
.ht-share-png-btn:disabled { opacity: 0.6; cursor: wait; }
.ht-share-note {
  font-size: 0.8rem;
  color: var(--read-text-dim);
  overflow-wrap: anywhere;
}
.ht-share-status {
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--read-jade-soft);
}
@media (max-width: 560px) {
  .ht-share-png-btn { width: 100%; }
}
.ht-bridge-chips { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 2px; }
.ht-bridge-chip {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
}
.ht-bridge-habits {
  margin-top: 4px;
  padding-top: 6px;
  border-top: 1px dashed var(--read-rule);
}
.ht-bridge-habits summary { cursor: pointer; font-size: 0.82rem; font-weight: 600; color: var(--read-text-soft); }
.ht-bridge-habits ul { margin: 6px 0 0; padding-left: 18px; font-size: 0.84rem; line-height: 1.48; color: var(--read-text); }
.ht-tier1-tech {
  border: 1px dashed var(--read-border-strong);
  border-radius: 8px;
  padding: 6px 12px;
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  font-size: 0.82rem;
}
.ht-tier1-tech-sum {
  cursor: pointer;
  font-weight: 600;
  color: var(--read-text-soft);
}
.ht-tier1-tech-line {
  margin: 6px 0 2px;
  line-height: 1.5;
  color: var(--read-text);
}
.ht-cite-book-btn {
  padding: 0;
  border: 0;
  background: transparent;
  color: var(--read-han);
  font: inherit;
  text-decoration: underline;
  text-underline-offset: 2px;
  cursor: pointer;
}
.ht-cite-book-btn:hover { color: var(--read-heading); }
.ht-bridge-invite {
  background: var(--read-bg-soft);
  border-color: var(--read-border-strong);
  gap: 8px;
}
.ht-bridge-invite-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px 14px;
}
.ht-bridge-invite-copy {
  flex: 1 1 260px;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.ht-bridge-invite-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 10px 16px;
  border-radius: 8px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.86rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
}
.ht-bridge-invite-btn:hover { border-color: var(--read-han); background: var(--read-cite-bg); }
.ht-bridge-invite-btn:focus-visible { outline: 2px solid var(--read-accent); outline-offset: 2px; }
.ht-bridge-pdf-link { color: var(--read-accent); text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 560px) {
  .ht-bridge-invite-btn { width: 100%; }
}
.ht-tier1-tag {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 2px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-jade);
  background: var(--read-note-bg);
  color: var(--read-jade-soft);
}
.ht-tier1-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 820px) {
  .ht-tier1-grid { grid-template-columns: 1fr; }
}
.ht-tier1-card {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.ht-tier1-card-action {
  border-color: var(--read-jade);
  background: var(--read-note-bg);
}
.ht-tier1-kicker {
  font-size: 0.76rem;
  font-weight: 700;
  color: var(--read-han);
  letter-spacing: 0.02em;
}
.ht-tier1-card-action .ht-tier1-kicker { color: var(--read-jade-soft); }
.ht-tier1-card p {
  margin: 0;
  font-size: 0.92rem;
  line-height: 1.52;
  color: var(--read-text);
}
.ht-tier2-details {
  border: 1px solid var(--read-border-strong);
  border-radius: 12px;
  background: var(--read-surface);
  box-shadow: var(--read-shadow-card);
  overflow: hidden;
}
.ht-tier2-summary {
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 13px 16px;
  cursor: pointer;
  color: var(--read-heading);
  background: var(--read-surface-elevated);
}
.ht-tier2-summary::-webkit-details-marker { display: none; }
.ht-tier2-summary:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: -2px;
}
.ht-tier2-title-wrap {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.ht-tier2-title-wrap strong {
  font-family: var(--font-display);
  font-size: 1rem;
  color: var(--read-heading);
}
.ht-tier2-sub {
  font-size: 0.8rem;
  color: var(--read-text-dim);
}
.ht-tier2-chevron {
  flex: 0 0 auto;
  color: var(--read-han);
  transition: transform 160ms var(--ease-out-quart);
}
.ht-tier2-details[open] .ht-tier2-chevron { transform: rotate(180deg); }
.ht-tier2-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 14px 16px 16px;
  border-top: 1px solid var(--read-border);
}
.ht-tech-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 10px;
}
.ht-tech-row {
  padding: 9px 11px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  font-size: 0.83rem;
}
.ht-tech-row strong { display: block; color: var(--read-heading); margin-bottom: 3px; }
.ht-tech-row p { margin: 0; color: var(--read-text-soft); line-height: 1.45; }
.ht-cite-tech-note {
  margin: 0;
  padding: 7px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  font-size: 0.8rem;
  color: var(--read-text-soft);
  line-height: 1.45;
}
.ht-adr-note,
.ht-zi-note {
  margin: 0;
  padding: 9px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-han);
  font-size: 0.85rem;
  line-height: 1.5;
}
.ht-section {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: var(--read-shadow-card);
  min-width: 0;
}
.ht-section-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.ht-section-head h3 {
  margin: 0;
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-family: var(--font-display);
  font-size: 1.05rem;
  color: var(--read-heading);
}
.ht-meta-pills { display: flex; flex-wrap: wrap; gap: 6px; align-items: center; }
.ht-overall-badge,
.ht-el-pill {
  font-size: 0.8rem;
  padding: 3px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-variant-numeric: tabular-nums;
}
.ht-overall-badge strong { color: var(--read-han); }
.ht-el-pill { border-color: var(--read-jade); color: var(--read-jade-soft); background: var(--read-note-bg); }
.ht-tempo-line { margin: 0 0 12px; font-size: 0.88rem; color: var(--read-text-soft); line-height: 1.5; }
.ht-count-meta { font-size: 0.8rem; color: var(--read-text-dim); font-variant-numeric: tabular-nums; }
.ht-axes-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}
@media (max-width: 820px) {
  .ht-axes-grid { grid-template-columns: 1fr; }
}
.ht-axis-card {
  display: flex;
  gap: 12px;
  align-items: center;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 10px 12px;
  min-width: 0;
}
.ht-gauge-wrap { position: relative; width: 72px; height: 72px; flex: 0 0 72px; }
.ht-gauge { width: 72px; height: 72px; transform: rotate(-90deg); }
.ht-gauge-track { fill: none; stroke: var(--read-border); stroke-width: 6; }
.ht-gauge-fill { fill: none; stroke-width: 6; stroke-linecap: round; }
.ht-gauge-t_0 { stroke: var(--read-han); }
.ht-gauge-t_query { stroke: var(--read-jade); }
.ht-gauge-t_now { stroke: var(--read-vermilion-text); }
.ht-gauge-num {
  position: absolute;
  inset: 0;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  font-variant-numeric: tabular-nums;
  line-height: 1.05;
}
.ht-num { font-size: 0.92rem; font-weight: 700; color: var(--read-heading); }
.ht-code { font-size: 0.75rem; color: var(--read-text-dim); }
.ht-axis-body { min-width: 0; }
.ht-axis-title { font-weight: 700; color: var(--read-heading); font-size: 0.94rem; }
.ht-axis-title small { font-weight: 500; color: var(--read-han); font-size: 0.76rem; margin-left: 4px; }
.ht-axis-sub { margin: 2px 0 0; font-size: 0.75rem; color: var(--read-text-dim); }
.ht-axis-summary { margin: 4px 0 0; font-size: 0.8rem; color: var(--read-text-soft); line-height: 1.4; }
.ht-schools-bar { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 12px; }
.ht-school-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
  color: var(--read-text-soft);
  font-size: 0.78rem;
  cursor: pointer;
}
.ht-school-badge:hover:not(:disabled) { border-color: var(--read-han); color: var(--read-heading); }
.ht-school-badge:disabled { cursor: default; opacity: 0.8; }
.ht-school-dot { width: 7px; height: 7px; border-radius: 50%; flex: 0 0 7px; }
.dot-t_0 { background: var(--read-han); }
.dot-t_query { background: var(--read-jade); }
.dot-t_now { background: var(--read-vermilion-text); }
.ht-facets-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(290px, 1fr));
  gap: 12px;
}
@media (max-width: 420px) {
  .ht-facets-grid { grid-template-columns: 1fr; }
}
.ht-facet-card {
  display: flex;
  flex-direction: column;
  gap: 8px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 10px;
  padding: 12px 14px;
  min-width: 0;
  overflow-wrap: anywhere;
}
.ht-facet-top { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: flex-start; gap: 8px; }
.ht-facet-top h4 { margin: 0; font-size: 0.98rem; color: var(--read-heading); }
.ht-facet-axis { font-size: 0.75rem; color: var(--read-text-dim); }
.ht-facet-summary { margin: 0; font-size: 0.86rem; color: var(--read-text); line-height: 1.5; }
.ht-inline-jump {
  background: none;
  border: none;
  padding: 0;
  color: var(--read-link);
  font-weight: 600;
  font-size: 0.8rem;
  cursor: pointer;
  white-space: nowrap;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.ht-cite-toggle {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
  color: var(--read-han);
  font-size: 0.78rem;
  cursor: pointer;
}
.ht-cite-box { margin-top: 6px; display: flex; flex-direction: column; gap: 6px; }
.ht-cite-item {
  margin: 0;
  padding: 7px 10px;
  border-left: 2px solid var(--read-cite-accent);
  background: var(--read-cite-bg);
  border-radius: 0 6px 6px 0;
}
.ht-cite-vi { margin: 0; font-size: 0.84rem; color: var(--read-text); line-height: 1.45; }
.ht-cite-src { margin-top: 3px; font-size: 0.75rem; color: var(--read-text-dim); }
.ht-feedback-bar {
  margin-top: auto;
  padding-top: 8px;
  border-top: 1px dashed var(--read-border);
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}
.ht-fb-label { font-size: 0.75rem; color: var(--read-text-dim); }
.ht-fb-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-surface-elevated);
  color: var(--read-text-soft);
  font-size: 0.75rem;
  cursor: pointer;
}
.ht-fb-btn.active {
  background: var(--read-note-bg);
  border-color: var(--read-jade);
  color: var(--read-jade-soft);
  font-weight: 600;
}
.ht-fb-btn:disabled { opacity: 0.6; cursor: wait; }
.ht-fb-status { font-size: 0.75rem; color: var(--read-jade-soft); }
@media (max-width: 560px) {
  .ht-zi-btn,
  .ht-facet-chip,
  .ht-fb-btn,
  .ht-school-badge,
  .ht-btn-ghost,
  .ht-btn-primary,
  .ht-cite-toggle,
  .ht-inline-jump {
    min-height: 44px;
    padding: 8px 12px;
  }
  .ht-inline-jump {
    display: inline-flex;
    align-items: center;
    padding-inline: 4px;
  }
}
.ht-bottom-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}
@media (max-width: 820px) {
  .ht-bottom-grid { grid-template-columns: 1fr; }
}
.ht-arb-list,
.ht-lever-list { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 8px; }
.ht-arb-item,
.ht-lever-item {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px 12px;
  font-size: 0.85rem;
}
.ht-arb-topic { display: flex; justify-content: space-between; gap: 8px; color: var(--read-heading); }
.ht-arb-desc { margin: 4px 0; color: var(--read-text-dim); font-size: 0.81rem; }
.ht-arb-pair { display: flex; flex-direction: column; gap: 2px; font-size: 0.82rem; color: var(--read-text-soft); margin: 4px 0; }
.ht-arb-res { margin: 4px 0 0; color: var(--read-jade-soft); font-size: 0.82rem; }
.ht-lever-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; color: var(--read-heading); }
.ht-lever-rank {
  display: inline-grid;
  place-items: center;
  width: 20px;
  height: 20px;
  border-radius: 50%;
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-size: 0.75rem;
  font-weight: 700;
  font-variant-numeric: tabular-nums;
}
.ht-do,
.ht-avoid { margin: 4px 0 0; font-size: 0.83rem; color: var(--read-text-soft); }
.ht-do span { color: var(--read-jade-soft); font-weight: 600; }
.ht-avoid span { color: var(--read-vermilion-text); font-weight: 600; }
.ht-days-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 10px;
}
@media (max-width: 720px) {
  .ht-days-grid { grid-template-columns: 1fr; }
}
.ht-day-card {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 10px 12px;
  font-variant-numeric: tabular-nums;
}
.ht-day-top { display: flex; justify-content: space-between; gap: 8px; color: var(--read-heading); font-size: 0.94rem; }
.ht-day-score { color: var(--read-jade-soft); font-weight: 700; font-size: 0.84rem; }
.ht-day-cc { font-size: 0.83rem; color: var(--read-han); margin-top: 2px; }
.ht-day-note { margin: 4px 0 0; font-size: 0.8rem; color: var(--read-text-soft); }
.ht-day-caveat { margin: 4px 0 0; font-size: 0.76rem; color: var(--read-vermilion-text); }
.ht-history-list { margin: 0; padding: 0; list-style: none; display: flex; flex-direction: column; gap: 6px; }
.ht-history-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 8px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  font-size: 0.82rem;
}
.ht-history-outcome { color: var(--read-jade-soft); font-weight: 600; }
.ht-history-row small { font-size: 0.75rem; color: var(--read-text-dim); font-variant-numeric: tabular-nums; }
.ht-guard {
  text-align: center;
  font-size: 0.8rem;
  font-style: italic;
  color: var(--read-text-dim);
  padding: 6px 8px;
  border-top: 1px dashed var(--read-border);
}

.ht-nt6d-card {
  margin-top: 6px;
  padding: 12px 14px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ht-nt6d-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
}
.ht-nt6d-title-wrap {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}
.ht-nt6d-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1rem;
  line-height: 1.35;
  color: var(--read-heading);
}
.ht-nt6d-meta {
  font-size: 0.78rem;
  color: var(--read-text-dim);
}
.ht-nt6d-badges {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.ht-nt6d-badge {
  font-size: 0.75rem;
  font-weight: 600;
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-han);
}
.ht-nt6d-badge-safe {
  border-color: var(--read-jade);
  background: var(--read-note-bg);
  color: var(--read-jade-soft);
}
.ht-nt6d-summary {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.5;
  color: var(--read-text);
}
.ht-nt6d-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 8px;
}
@media (max-width: 820px) {
  .ht-nt6d-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 560px) {
  .ht-nt6d-grid { grid-template-columns: 1fr; }
}
.ht-nt6d-dim {
  display: flex;
  flex-direction: column;
  gap: 5px;
  padding: 9px 11px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  min-width: 0;
  overflow-wrap: anywhere;
}
.ht-nt6d-dim.is-empty {
  border-style: dashed;
}
.ht-nt6d-dim-top {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 4px 6px;
  color: var(--read-heading);
  font-size: 0.85rem;
}
.ht-nt6d-dim-badge {
  font-size: 0.75rem;
  color: var(--read-han);
  font-weight: 600;
}
.ht-nt6d-dim-reading {
  margin: 0;
  font-size: 0.82rem;
  line-height: 1.45;
  color: var(--read-text);
}
.ht-nt6d-dim-cross {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.45;
  color: var(--read-text-soft);
}
.ht-nt6d-pillars {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-top: 2px;
}
.ht-nt6d-pillar-row {
  display: grid;
  grid-template-columns: 78px minmax(0, 1fr) 42px;
  align-items: center;
  gap: 6px;
  font-size: 0.76rem;
  color: var(--read-text-soft);
  font-variant-numeric: tabular-nums;
}
.ht-nt6d-bar {
  height: 6px;
  border-radius: 999px;
  background: var(--read-border);
  overflow: hidden;
}
.ht-nt6d-bar-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--read-jade);
}
.ht-nt6d-focus {
  margin: 0;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-jade);
  background: var(--read-note-bg);
  font-size: 0.84rem;
  line-height: 1.48;
  color: var(--read-text);
}
.ht-nt6d-note {
  margin: 0;
  font-size: 0.76rem;
  font-style: italic;
  color: var(--read-text-dim);
}

/* ── Bản in PDF 1 trang A4 sạch ── */
@media print {
  .no-print { display: none !important; }
  .ht-shell {
    max-width: 100%;
    gap: 8px;
    color: #1c1611 !important;
    background: #ffffff !important;
    font-size: 12px;
  }
  .ht-shell,
  .ht-title,
  .ht-section-head h3,
  .ht-facet-top h4,
  .ht-axis-title,
  .ht-num,
  .ht-cite-vi,
  .ht-day-top,
  .ht-day-score,
  .ht-day-cc,
  .ht-arb-topic,
  .ht-arb-res,
  .ht-lever-head,
  .ht-do span,
  .ht-avoid span {
    color: #1c1611 !important;
  }
  .ht-section,
  .ht-axis-card,
  .ht-facet-card,
  .ht-arb-item,
  .ht-lever-item,
  .ht-day-card,
  .ht-cite-item {
    background: #ffffff !important;
    color: #1c1611 !important;
    border-color: #c7bba8 !important;
    box-shadow: none !important;
    break-inside: avoid;
    padding: 6px 8px !important;
  }
  .ht-overall-badge,
  .ht-el-pill,
  .ht-lever-rank {
    background: #ffffff !important;
    color: #1c1611 !important;
    border-color: #c7bba8 !important;
    box-shadow: none !important;
  }
  .ht-cite-box { display: block !important; }
  .ht-cite-item { margin-bottom: 4px !important; }
  .ht-tier2-details { border: none !important; box-shadow: none !important; }
  .ht-tier2-summary { display: none !important; }
  .ht-tier2-body { padding: 0 !important; border-top: none !important; }
  .ht-tier1-grid { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
  .ht-gauge-track { stroke: #d8cfc0 !important; }
  .ht-gauge-t_0 { stroke: #6e4f12 !important; }
  .ht-gauge-t_query { stroke: #1f5946 !important; }
  .ht-gauge-t_now { stroke: #8f2516 !important; }
  .ht-axes-grid,
  .ht-days-grid { grid-template-columns: repeat(3, minmax(0, 1fr)) !important; }
  .ht-facets-grid { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
  .ht-bottom-grid { grid-template-columns: repeat(2, minmax(0, 1fr)) !important; }
}
</style>
