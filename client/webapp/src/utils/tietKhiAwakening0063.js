/**
 * tietKhiAwakening0063.js — Gợi ý dưỡng sinh 24 Tiết khí & Dấu ấn Khe Tỉnh Thức 1 chạm (decisions/0063).
 *
 * Nguyên tắc:
 * - 100% tất định, 0 gọi LLM, 0 gọi mạng, < 1ms.
 * - Tuyệt đối 0 lưu ảnh, âm thanh, sinh trắc hay thông tin sức khỏe nhạy cảm / chẩn đoán y khoa.
 * - Đồng bộ nguyên bản 24 tên tiết khí với data/nhan_tuong/dot7_24_tiet_khi_khi_sac.json
 *   và 3 câu Khe Tỉnh Thức với data/seeds/cau_noi_tam_tinh_0062.json.
 */
import { TIET_KHI_24, resolveTermFromDate } from "./tietKhiGreeting0062.js";

export const AWAKENING_SCHEMA = "nt-awakening-v1";
const FORBIDDEN_MEDIA_RE =
  /data:image\/|data:audio\/|base64|embedding|landmark|faceprint|voiceprint|minutiae/i;
const ISO_TS_RE = /^\d{4}-\d{2}-\d{2}(?:[T ][0-9:.+-]{5,24}Z?)?$/;
const DANGEROUS_KEYS = new Set(["__proto__", "constructor", "prototype"]);

export const AWAKENING_SOURCES = Object.freeze([
  Object.freeze({
    id: "nhan-tuong-linh-khu-ngu-sac-pd",
    title: "Hoàng Đế Nội Kinh · Linh Khu (Ngũ Sắc & Nhịp Mùa)",
    url: "/api/library/restored-books/nhan-tuong-linh-khu-ngu-sac-pd/export-pdf",
  }),
  Object.freeze({
    id: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
    title: "Băng Giám (Tâm · Thần · Khí theo mùa)",
    url: "/api/library/restored-books/nhan-tuong-bang-giam-tam-tuong-tuan-tu/export-pdf",
  }),
  Object.freeze({
    id: "nhan-tuong-tuan-tu-tu-than-pd",
    title: "Tuân Tử · Phi Tướng & Dưỡng Tâm",
    url: "/api/library/restored-books/nhan-tuong-tuan-tu-tu-than-pd/export-pdf",
  }),
]);

export const KHE_TINH_THUC_MARKS = Object.freeze([
  Object.freeze({
    id: "mung_1_binh_tam",
    short_label: "Bình tâm",
    tieu_de: "Mở tháng bình tâm — Tâm chuyển Mệnh",
    cau_nhac:
      "Đầu tháng mới không cần ép mình đổi hết mọi thứ ngay; chỉ cần bớt một phản ứng vội là đường đi đã sáng hơn một phần.",
  }),
  Object.freeze({
    id: "mung_1_giu_suc",
    short_label: "Giữ sức",
    tieu_de: "Soi lại sức bền trước việc lớn",
    cau_nhac:
      "Lá số chỉ ra khí hậu thuận nghịch từng chặng, còn người cầm lái vẫn là sự tỉnh táo và điều độ trong mỗi ngày của bạn.",
  }),
  Object.freeze({
    id: "mung_1_bu_khuyet",
    short_label: "Trung Đạo",
    tieu_de: "Một bước nhỏ giữ nhịp Trung Đạo",
    cau_nhac:
      "Thấy chỗ nào đang thừa thì biết tự tiết chế lại một nhịp, thấy chỗ nào đang thiếu thì kiên nhẫn bồi đắp từng chút.",
  }),
]);

// 24 gợi ý sinh hoạt dưỡng sinh nhẹ nhàng (không chẩn đoán hay thay thế tư vấn y khoa).
export const DUONG_SINH_24 = Object.freeze([
  Object.freeze({ term_vi: "Lập Xuân", breath_vi: "Mở vai vươn ngực, hít thở sâu 5 nhịp lúc sáng.", care_vi: "Ưu tiên bữa sáng ấm, bớt thức khuya.", rest_vi: "Đi ngủ sớm hơn nhịp mùa đông 20 phút." }),
  Object.freeze({ term_vi: "Vũ Thủy", breath_vi: "Thở chậm bằng mũi khi trời nồm ẩm.", care_vi: "Giữ ấm bụng và bàn chân, hạn chế đồ lạnh.", rest_vi: "Tránh làm việc xuyên đêm cuối tuần." }),
  Object.freeze({ term_vi: "Kinh Trập", breath_vi: "Thở đều khi dạo bộ nhẹ 10 phút buổi sáng.", care_vi: "Vận động nhẹ để đỡ uể oải giao mùa.", rest_vi: "Duy trì giờ tắt đèn cố định." }),
  Object.freeze({ term_vi: "Xuân Phân", breath_vi: "Cân nhịp hít vào 4 giây, thở ra 4 giây.", care_vi: "Ăn uống thanh đạm, uống đủ nước ấm.", rest_vi: "Giữ nhịp ngủ–thức đều hai buổi sáng tối." }),
  Object.freeze({ term_vi: "Thanh Minh", breath_vi: "Nhìn xa và thở nhẹ 3 phút sau mỗi giờ làm.", care_vi: "Thư giãn mắt và vai gáy ngoài trời thoáng.", rest_vi: "Đi dạo chậm trước giờ tối để dịu đầu óc." }),
  Object.freeze({ term_vi: "Cốc Vũ", breath_vi: "Thở bụng êm giúp lắng nhịp sau bữa chiều.", care_vi: "Giữ khô ráo nơi ở, ưu tiên đồ chín ấm.", rest_vi: "Tránh ăn quá no sát giờ ngủ." }),
  Object.freeze({ term_vi: "Lập Hạ", breath_vi: "Thả lỏng hàm và thở dài nhẹ vào buổi trưa.", care_vi: "Bổ sung nước lọc từng ngụm đều trong ngày.", rest_vi: "Chợp mắt trưa ngắn 15–20 phút." }),
  Object.freeze({ term_vi: "Tiểu Mãn", breath_vi: "Thở đều trong phòng thoáng mát tránh nắng gắt.", care_vi: "Bù nước thường xuyên, bớt đồ quá ngọt.", rest_vi: "Nghỉ mắt ngắn giữa hai phiên làm việc." }),
  Object.freeze({ term_vi: "Mang Chủng", breath_vi: "Hạ tốc độ nói và thở chậm khi trời oi bức.", care_vi: "Giảm món cay nóng buổi tối.", rest_vi: "Giữ phòng ngủ thoáng, tắt màn hình sớm." }),
  Object.freeze({ term_vi: "Hạ Chí", breath_vi: "Thở ra dài hơn hít vào trước khi nghỉ trưa.", care_vi: "Tránh ra nắng gắt giữa trưa, bù nước mát dịu.", rest_vi: "Ưu tiên ngủ sâu trước nửa đêm." }),
  Object.freeze({ term_vi: "Tiểu Thử", breath_vi: "Thả lỏng cổ vai và thở đều khi ngồi phòng lạnh.", care_vi: "Tránh luồng gió lạnh thổi thẳng vào mặt/cổ.", rest_vi: "Giữ nhịp nghỉ trưa nhẹ 15 phút." }),
  Object.freeze({ term_vi: "Đại Thử", breath_vi: "Hít thở chậm rãi sau khi từ ngoài trời nóng vào.", care_vi: "Ăn tối nhẹ, bổ sung nước và khoáng tự nhiên.", rest_vi: "Bớt ôm việc phụ vào buổi tối." }),
  Object.freeze({ term_vi: "Lập Thu", breath_vi: "Tập thở sâu bằng bụng 5 phút mỗi sáng.", care_vi: "Uống nước ấm từng ngụm chống khô hanh.", rest_vi: "Tập đi ngủ sớm hơn mùa hạ một chút." }),
  Object.freeze({ term_vi: "Xử Thử", breath_vi: "Kéo dài hơi thở ra khi tan làm chiều.", care_vi: "Ăn thanh dịu, hạn chế đồ chiên nhiều dầu.", rest_vi: "Tăng dần giấc ngủ đêm thêm 20–30 phút." }),
  Object.freeze({ term_vi: "Bạch Lộ", breath_vi: "Thở êm qua mũi vào sáng sớm trời se lạnh.", care_vi: "Giữ ấm cổ và uống một ly nước ấm sau dậy.", rest_vi: "Che kín bụng khi ngủ đêm giao mùa." }),
  Object.freeze({ term_vi: "Thu Phân", breath_vi: "Dừng 3 nhịp thở tĩnh trước mỗi cuộc trao đổi khó.", care_vi: "Sắp lại lịch ăn uống gọn gàng đúng giờ.", rest_vi: "Giảm ánh sáng xanh trước ngủ 30 phút." }),
  Object.freeze({ term_vi: "Hàn Lộ", breath_vi: "Thở chậm để tinh thần lắng lại thay vì vội.", care_vi: "Giữ ẩm tự nhiên cho môi và da, ăn ấm.", rest_vi: "Gác bớt việc chưa gấp sang sáng hôm sau." }),
  Object.freeze({ term_vi: "Sương Giáng", breath_vi: "Thở sâu giữ ấm lồng ngực khi ra ngoài tối.", care_vi: "Giữ ấm lưng và bàn chân khi đêm xuống lạnh.", rest_vi: "Thư giãn chân bằng nước ấm trước khi ngủ." }),
  Object.freeze({ term_vi: "Lập Đông", breath_vi: "Giữ nhịp thở trầm, ít nói vội buổi tối.", care_vi: "Ăn tối ấm và đủ chất, hạn chế đá lạnh.", rest_vi: "Ngủ sớm và dậy thong thả hơn theo ánh nắng." }),
  Object.freeze({ term_vi: "Tiểu Tuyết", breath_vi: "Đón nắng nhẹ sáng sớm kèm 5 nhịp thở sâu.", care_vi: "Giữ ấm tay chân khi ngồi làm việc lâu.", rest_vi: "Đứng dậy co duỗi nhẹ mỗi 60 phút." }),
  Object.freeze({ term_vi: "Đại Tuyết", breath_vi: "Thở bụng ấm áp 3 phút trước khi lên giường.", care_vi: "Ưu tiên món ấm dễ tiêu, bớt thức khuya.", rest_vi: "Tránh làm việc quá sức sau 21 giờ." }),
  Object.freeze({ term_vi: "Đông Chí", breath_vi: "Lặng tâm 5 nhịp thở chậm để khép ngày yên.", care_vi: "Ăn ấm giản dị, giữ vững nền nếp sinh hoạt.", rest_vi: "Dành trọn giấc ngủ sâu cho chu kỳ mới." }),
  Object.freeze({ term_vi: "Tiểu Hàn", breath_vi: "Thở sâu khi vận động nhẹ tại chỗ buổi sáng.", care_vi: "Duy trì bữa ăn ấm, tránh bỏ bữa sáng.", rest_vi: "Giữ ấm lưng cổ khi gió lạnh sáng sớm." }),
  Object.freeze({ term_vi: "Đại Hàn", breath_vi: "Thở dài thư giãn vai khi dọn việc cuối năm.", care_vi: "Dọn gọn bàn làm việc, ăn chín uống ấm.", rest_vi: "Tích lũy giấc ngủ đều để đón Tết tươi sáng." }),
]);

const TERM_SET = new Set(TIET_KHI_24.map((t) => t.term_vi));
const TERM_BY_LOWER = new Map(TIET_KHI_24.map((t) => [t.term_vi.toLowerCase(), t]));
const DUONG_SINH_BY_TERM = new Map(DUONG_SINH_24.map((d) => [d.term_vi, d]));
const KHE_MAP = new Map(KHE_TINH_THUC_MARKS.map((m) => [m.id, m]));

function hasForbiddenMedia(val, seen = new WeakSet()) {
  if (typeof val === "string") return FORBIDDEN_MEDIA_RE.test(val);
  if (!val || typeof val !== "object") return false;
  if (seen.has(val)) return false;
  seen.add(val);
  for (const k of Object.keys(val)) {
    if (DANGEROUS_KEYS.has(k)) continue;
    if (FORBIDDEN_MEDIA_RE.test(k) || hasForbiddenMedia(val[k], seen)) return true;
  }
  return false;
}

function isValidIso(raw) {
  if (typeof raw !== "string") return false;
  const s = raw.trim();
  if (!s || s.length > 40 || !ISO_TS_RE.test(s)) return false;
  return Number.isFinite(Date.parse(s));
}

export function resolveDuongSinhCard({
  termVi = "",
  date = new Date(),
  batteryStatus = "chua_ghi",
} = {}) {
  const key = String(termVi || "").normalize("NFC").trim().toLowerCase();
  const baseTerm = TERM_BY_LOWER.get(key) || resolveTermFromDate(date);
  const wellness = DUONG_SINH_BY_TERM.get(baseTerm.term_vi) || DUONG_SINH_24[21];
  const lowEnergy = batteryStatus === "hao_pin_lech_nhip" || batteryStatus === "can_hoi_suc";
  return {
    term: baseTerm,
    wellness,
    priority_tip_vi: lowEnergy
      ? `Pin hôm nay đang thấp: ưu tiên "${wellness.rest_vi}" trước các đầu việc phụ.`
      : wellness.care_vi,
    disclaimer_vi: "Gợi ý nếp sống tham khảo theo mùa, không thay thế tư vấn hay chẩn đoán y khoa.",
    tier3_sources: AWAKENING_SOURCES,
  };
}

export function buildAwakeningMark({
  termVi = "",
  kheId = "",
  nowIso = "",
} = {}) {
  const cleanTerm = String(termVi || "").normalize("NFC").trim();
  const cleanKhe = String(kheId || "").normalize("NFC").trim();
  if (!TERM_SET.has(cleanTerm)) return { ok: false, error: "invalid_term", data: null };
  if (!KHE_MAP.has(cleanKhe)) return { ok: false, error: "invalid_khe_id", data: null };
  const ts = nowIso ? String(nowIso).trim() : new Date().toISOString();
  if (!isValidIso(ts)) return { ok: false, error: "invalid_timestamp", data: null };
  return {
    ok: true,
    error: "",
    data: {
      schema: AWAKENING_SCHEMA,
      term_vi: cleanTerm,
      khe_id: cleanKhe,
      marked_at: ts,
    },
  };
}

export function sanitizeAwakeningMark(raw) {
  if (!raw || typeof raw !== "object" || Array.isArray(raw)) return null;
  if (hasForbiddenMedia(raw)) return null;
  const schema = typeof raw.schema === "string" ? raw.schema.normalize("NFC").trim() : "";
  if (schema !== AWAKENING_SCHEMA) return null;
  const term = typeof raw.term_vi === "string" ? raw.term_vi.normalize("NFC").trim() : "";
  const khe = typeof raw.khe_id === "string" ? raw.khe_id.normalize("NFC").trim() : "";
  const ts = typeof raw.marked_at === "string" ? raw.marked_at.trim() : "";
  if (!TERM_SET.has(term) || !KHE_MAP.has(khe) || !isValidIso(ts)) return null;
  return {
    schema: AWAKENING_SCHEMA,
    term_vi: term,
    khe_id: khe,
    marked_at: ts,
  };
}

export function buildJournalWithAwakening({ existingJournal = null, mark = null } = {}) {
  const cleanMark = sanitizeAwakeningMark(mark);
  if (!cleanMark) return { ok: false, error: "invalid_awakening", data: null };
  const base =
    existingJournal && typeof existingJournal === "object" && !Array.isArray(existingJournal)
      ? existingJournal
      : {};
  const existingNote =
    typeof base.note === "string" ? base.note.normalize("NFC").trim().slice(0, 500) : "";
  const existingSpace =
    typeof base.living_space_note === "string"
      ? base.living_space_note.normalize("NFC").trim().slice(0, 240)
      : "";
  const next = {
    awakening: cleanMark,
    updated_at: cleanMark.marked_at,
  };
  if (existingNote) next.note = existingNote;
  if (existingSpace) next.living_space_note = existingSpace;
  return { ok: true, error: "", data: next };
}
