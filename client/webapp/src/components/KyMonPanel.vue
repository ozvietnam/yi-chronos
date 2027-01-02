<script setup>
import { ref, computed, nextTick, onMounted, onBeforeUnmount } from "vue";
import { isOwner } from "../stores/authStore.js";
import { activePerson } from "../stores/userDataStore.js";
import { muiDangNhap } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongMon } from "../lib/kyMonHinhTuong.js";
import GioDongHo from "./GioDongHo.vue";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const now = new Date();
const form = ref({
  year: now.getFullYear(),
  month: now.getMonth() + 1,
  day: now.getDate(),
  hour: now.getHours(),
  minute: now.getMinutes(),
  method: "chabu",
  task: "Quan-sát chung",  // default
  question: ""
});

// Ngày giờ đang nhập, dạng "1970-06-15T07:30": để biết đồng hồ năm ấy có chạy sớm không (ADR-0040)
const chuoiGio = (f) => {
  const hai = (n) => String(n ?? "").padStart(2, "0");
  return `${f.year}-${hai(f.month)}-${hai(f.day)}T${hai(f.hour)}:${hai(f.minute)}`;
};
const gioNhap = computed(() => chuoiGio(form.value));

function formatTuTruVi(st) {
  if (!st) return "";
  const tt = st.tu_tru;
  const parts = ["year", "month", "day", "hour"]
    .map((k) => {
      const p = tt?.[k];
      return p?.can?.vn && p?.chi?.vn ? `${p.can.vn} ${p.chi.vn}` : "";
    })
    .filter(Boolean);
  if (parts.length) {
    return st.tu_tru_zh ? `${parts.join(" · ")} (${st.tu_tru_zh})` : parts.join(" · ");
  }
  return st.tu_tru_zh || "";
}

const state = ref(null);
const loading = ref(false);
const error = ref("");
const copyStatus = ref("");
const wiki = ref(null);
const tasks = ref([]);
const selectedCung = ref(null);
const kmModalRef = ref(null);
const kmModalCloseRef = ref(null);
let kmPrevFocusEl = null;

// Collapsible state — bàn 3x3 và wiki cards default collapsed (insight-first UX)
const showDetailBan = ref(false);
const showIntroWiki = ref(false);

// 📜 Personal reading state — ưu tiên hồ sơ activePerson (khách tự nhập ở Trang đầu), sau đó founderBirth.
const personalInsights = ref(null);
const personalLoading = ref(false);
const personalError = ref("");
const founderBirth = ref(null);
let personalSeq = 0;
let castSeq = 0;
let alive = true;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

const personalBirth = computed(() => {
  const iso = activePerson.value?.birth_datetime_local;
  if (iso && iso.length >= 16) {
    const [dPart, tPart] = iso.replace(" ", "T").split("T");
    if (!tPart) return founderBirth.value;
    const [year, month, day] = dPart.split("-").map(Number);
    const [hour, minute] = tPart.slice(0, 5).split(":").map(Number);
    if ([year, month, day, hour, minute].every((n) => Number.isFinite(n))) {
      return { year, month, day, hour, minute, timezone: activePerson.value?.timezone };
    }
  }
  return founderBirth.value;
});

onBeforeUnmount(() => {
  alive = false;
  personalSeq += 1;
  castSeq += 1;
  document.removeEventListener("keydown", onKmModalKeydown);
});
onMounted(async () => {
  document.addEventListener("keydown", onKmModalKeydown);
  try {
    const [wikiR, tasksR, founderR] = await Promise.all([
      fetch("/api/ky-mon/wiki"),
      fetch("/api/ky-mon/tasks"),
      isOwner.value ? fetch("/api/ky-mon/founder-birth-data") : { ok: false },
    ]);
    if (!alive) return;
    if (wikiR.ok) {
      let raw = null;
      try { raw = await wikiR.json(); } catch { raw = null; }
      const d = asPlainObj(raw);
      const w = asPlainObj(d?.wiki);
      if (alive && w) wiki.value = w;
    }
    if (tasksR.ok) {
      let raw = null;
      try { raw = await tasksR.json(); } catch { raw = null; }
      const d = asPlainObj(raw);
      if (alive && Array.isArray(d?.tasks)) tasks.value = d.tasks.filter(asPlainObj);
    }
    if (founderR.ok) {
      let raw = null;
      try { raw = await founderR.json(); } catch { raw = null; }
      const d = asPlainObj(raw);
      const fb = asPlainObj(d?.data);
      if (alive && fb) founderBirth.value = fb;
    }
  } catch (e) {
    // best-effort fetch
  }
});

async function readPersonalChart() {
  const seq = ++personalSeq;
  personalLoading.value = true;
  personalError.value = "";
  personalInsights.value = null;
  try {
    const birth = personalBirth.value || {
      year: form.value.year,
      month: form.value.month,
      day: form.value.day,
      hour: form.value.hour,
      minute: form.value.minute,
    };
    const r = await fetch("/api/ky-mon/personal-reading", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        year: birth.year, month: birth.month, day: birth.day,
        hour: birth.hour, minute: birth.minute,
        timezone: birth.timezone && birth.timezone !== "Asia/Ho_Chi_Minh"
          ? birth.timezone
          : muiDangNhap(chuoiGio(birth)),
        method: "chabu",
      }),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== personalSeq) return;
    const j = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof j?.detail === "string" ? j.detail : ""));
    if (!j || !asPlainObj(j.ky_mon_state) || !Array.isArray(j.personal_insights)) throw new Error(loiDeHieu(0));
    personalInsights.value = {
      state: j.ky_mon_state,
      insights: j.personal_insights.filter(asPlainObj).map((ins) => ({
        ...ins,
        elements: Array.isArray(ins.elements) ? ins.elements.filter((el) => Array.isArray(el)) : [],
      })),
      birth: birth,
    };
  } catch (e) {
    if (alive && seq === personalSeq) personalError.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === personalSeq) personalLoading.value = false;
  }
}

function cleanText(v) {
  return typeof v === "string" ? v.trim() : "";
}

function scalarText(v) {
  if (typeof v === "string") return v.trim();
  if (typeof v === "number" && Number.isFinite(v)) return String(v);
  return "";
}

function cleanTextList(v) {
  return Array.isArray(v) ? v.map(cleanText).filter(Boolean) : [];
}

function maskPublicDomain(v) {
  const s = cleanText(v);
  return s ? s.replace(/PUBLIC[-_\s]+DOMAIN/gi, "cổ thư phạm vi công cộng") : "";
}

const personalHourly3Layer = computed(() =>
  asPlainObj(personalInsights.value?.insights?.find((i) => asPlainObj(i?.hourly_3layer))?.hourly_3layer)
);

const hourlyLayer1 = computed(() => {
  const l1 = asPlainObj(personalHourly3Layer.value?.layer_1_doi_thuong);
  if (!l1) return null;
  const huong_tham_khao = Array.isArray(l1.huong_tham_khao)
    ? l1.huong_tham_khao
        .map((item) => {
          const obj = asPlainObj(item);
          if (!obj) return null;
          const huong = cleanText(obj.huong);
          const vai_tro = cleanText(obj.vai_tro);
          if (!huong && !vai_tro) return null;
          return { huong, vai_tro, co_khoang_dem: obj.co_khoang_dem === true };
        })
        .filter(Boolean)
    : [];
  const out = {
    tieu_de: cleanText(l1.tieu_de),
    tom_tat_gio: cleanText(l1.tom_tat_gio),
    nhip_nen: cleanText(l1.nhip_nen),
    hanh_dong_chinh: cleanText(l1.hanh_dong_chinh),
    phong_cach_nhin_nhan: cleanText(l1.phong_cach_nhin_nhan),
    cach_phoi_hop: cleanText(l1.cach_phoi_hop),
    quan_he_cua_cung: cleanText(l1.quan_he_cua_cung),
    huong_tham_khao,
    khoang_dem_kiem_tra: cleanText(l1.khoang_dem_kiem_tra),
    viec_nen_uu_tien: cleanTextList(l1.viec_nen_uu_tien),
    viec_nen_de_nhip_cham: cleanTextList(l1.viec_nen_de_nhip_cham),
    cau_goi_y_mot_cau: cleanText(l1.cau_goi_y_mot_cau),
    luu_y_su_dung: cleanText(l1.luu_y_su_dung),
  };
  const hasContent = Boolean(
    out.tieu_de ||
      out.tom_tat_gio ||
      out.nhip_nen ||
      out.hanh_dong_chinh ||
      out.phong_cach_nhin_nhan ||
      out.cach_phoi_hop ||
      out.quan_he_cua_cung ||
      out.khoang_dem_kiem_tra ||
      out.cau_goi_y_mot_cau ||
      out.luu_y_su_dung ||
      out.huong_tham_khao.length ||
      out.viec_nen_uu_tien.length ||
      out.viec_nen_de_nhip_cham.length
  );
  return hasContent ? out : null;
});

function normalizeHourlyLayer2(l2Raw) {
  const l2 = asPlainObj(l2Raw);
  if (!l2) return null;

  const ppObj = asPlainObj(l2.phuong_phap);
  let phuong_phap = cleanText(l2.phuong_phap);
  if (!phuong_phap && ppObj) {
    const ten = cleanText(ppObj.ten_vn) || cleanText(ppObj.ma);
    const ma = cleanText(ppObj.ma);
    const base = ten && ma && ten !== ma ? `${ten} (${ma})` : ten;
    const note = cleanText(ppObj.ghi_chu_da_thanh);
    phuong_phap = [base, note].filter(Boolean).join(" — ");
  }

  const bcObj = asPlainObj(l2.bai_cuc);
  let bai_cuc = cleanText(l2.bai_cuc);
  if (!bai_cuc && bcObj) {
    const duongAm = cleanText(bcObj.duong_am);
    const cucSo = scalarText(bcObj.cuc_so);
    const nguyen = cleanText(bcObj.nguyen);
    const cucPart = cucSo
      ? (duongAm.toLowerCase().includes("cục") ? `số ${cucSo}` : `cục ${cucSo}`)
      : "";
    const head = [duongAm, cucPart].filter(Boolean).join(" ");
    bai_cuc = [head, nguyen].filter(Boolean).join(" — ");
  }

  const tpObj = asPlainObj(l2.tri_phu_tri_su) || asPlainObj(l2.truc_dieu_hanh);
  let tri_phu_tri_su = cleanText(l2.tri_phu_tri_su) || cleanText(l2.truc_dieu_hanh);
  if (!tri_phu_tri_su && tpObj) {
    const parts = [];
    const tpCan = cleanText(tpObj.tri_phu_can_vn)
      || (Array.isArray(tpObj.tri_phu_can) ? formatTriPhuCan(tpObj.tri_phu_can.filter((x) => typeof x === "string")) : "");
    if (tpCan) parts.push(`Can Trị Phù: ${tpCan}`);
    const tpTinh = [cleanText(tpObj.tri_phu_tinh_vn), cleanText(tpObj.tri_phu_cung_hien_tai_vn)].filter(Boolean).join(" → ")
      || (Array.isArray(tpObj.tri_phu_tinh_cung) ? formatTinhCung(tpObj.tri_phu_tinh_cung.filter((x) => typeof x === "string")) : "");
    if (tpTinh) parts.push(`Trị Phù: ${tpTinh}`);
    const tsMon = [cleanText(tpObj.tri_su_mon_vn), cleanText(tpObj.tri_su_cung_vn)].filter(Boolean).join(" → ")
      || (Array.isArray(tpObj.tri_su_mon_cung) ? formatMonCung(tpObj.tri_su_mon_cung.filter((x) => typeof x === "string")) : "");
    const tsDir = cleanText(tpObj.tri_su_huong);
    const tsRel = cleanText(tpObj.tri_su_quan_he_ngu_hanh);
    const tsExtra = [tsDir ? `hướng ${tsDir}` : "", tsRel].filter(Boolean).join(", ");
    if (tsMon) parts.push(tsExtra ? `Trực Sử: ${tsMon} (${tsExtra})` : `Trực Sử: ${tsMon}`);
    tri_phu_tri_su = parts.join(" · ");
  }

  const ghi_chu_ky_thuat = cleanText(l2.ghi_chu_ky_thuat);
  if (!phuong_phap && !bai_cuc && !tri_phu_tri_su && !ghi_chu_ky_thuat) return null;
  return { phuong_phap, bai_cuc, tri_phu_tri_su, ghi_chu_ky_thuat };
}

const hourlyLayer2 = computed(() => normalizeHourlyLayer2(personalHourly3Layer.value?.layer_2_cau_truc));

const hourlyLayer3 = computed(() => {
  const l3 = asPlainObj(personalHourly3Layer.value?.layer_3_co_truyen);
  if (!l3) return null;
  const out = {
    nguon_co_truyen: maskPublicDomain(l3.nguon_co_truyen),
    he_quy_chieu: maskPublicDomain(l3.he_quy_chieu),
    thu_tu_doc_co_dien: Array.isArray(l3.thu_tu_doc_co_dien)
      ? l3.thu_tu_doc_co_dien.map(maskPublicDomain).filter(Boolean)
      : [],
    tom_tat_tu_tuong_goc: maskPublicDomain(l3.tom_tat_tu_tuong_goc),
    pham_vi_va_gioi_han: maskPublicDomain(l3.pham_vi_va_gioi_han),
  };
  const hasContent = Boolean(
    out.nguon_co_truyen ||
      out.he_quy_chieu ||
      out.thu_tu_doc_co_dien.length ||
      out.tom_tat_tu_tuong_goc ||
      out.pham_vi_va_gioi_han
  );
  return hasContent ? out : null;
});

function categoryBadge(category) {
  const map = {
    "đại cát": { label: "Đại cát", color: "var(--read-green)", bg: "var(--read-note-bg)" },
    "cát": { label: "Cát", color: "var(--read-jade-soft)", bg: "var(--read-note-bg)" },
    "trung bình": { label: "Trung bình", color: "var(--read-text-soft)", bg: "var(--read-overlay-hover)" },
    "paradox": { label: "Hai mặt", color: "var(--read-han)", bg: "var(--read-cite-bg)" },
    "hung": { label: "Hung", color: "var(--read-vermilion-text)", bg: "var(--read-vermilion-soft)" },
    "đại hung": { label: "Đại hung", color: "var(--read-red)", bg: "var(--read-vermilion-soft)" },
    "structural": { label: "Cấu trúc bàn", color: "var(--read-text-soft)", bg: "var(--read-overlay-hover)" },
  };
  return map[category] || map.structural;
}

function cachCucUsagePrefix(cc) {
  const loai = String(cc?.loai || "").toLowerCase();
  if (loai.includes("hung")) return "Lưu ý:";
  if (loai === "đại cát" || loai === "cát") return "Nên:";
  return "";
}

function formatCachCucDetail(raw) {
  if (!raw) return "";
  return String(raw)
    .replace(/Cung\s+([坎艮震巽離坤兌乾中])/g, (_, ch) => `Cung ${CUNG_HAN_VIET[ch] || ch}`)
    .replace(/Thiên=([甲乙丙丁戊己庚辛壬癸])/g, (_, ch) => `Thiên bàn ${CAN_HAN_VIET[ch] || ch}`)
    .replace(/Địa=([甲乙丙丁戊己庚辛壬癸])/g, (_, ch) => `Địa bàn ${CAN_HAN_VIET[ch] || ch}`)
    .replace(/\s+[甲乙丙丁戊己庚辛壬癸](?=[,)\s]|$)/g, "");
}

const FOCUSABLE_SEL = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

function onKmModalKeydown(e) {
  if (!selectedCung.value) return;
  if (e.key === "Escape") {
    e.preventDefault();
    closeCungParadigm();
    return;
  }
  if (e.key === "Tab" && kmModalRef.value) {
    const items = [...kmModalRef.value.querySelectorAll(FOCUSABLE_SEL)];
    if (!items.length) return;
    const first = items[0];
    const last = items[items.length - 1];
    if (e.shiftKey && (document.activeElement === first || !kmModalRef.value.contains(document.activeElement))) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && (document.activeElement === last || !kmModalRef.value.contains(document.activeElement))) {
      e.preventDefault();
      first.focus();
    }
  }
}

function openCungParadigm(cungVn) {
  if (!wiki.value?.cung?.[cungVn]) return;
  kmPrevFocusEl = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  selectedCung.value = { name: cungVn, ...wiki.value.cung[cungVn] };
  nextTick(() => {
    kmModalCloseRef.value?.focus();
  });
}

function closeCungParadigm() {
  selectedCung.value = null;
  const prev = kmPrevFocusEl;
  kmPrevFocusEl = null;
  if (prev && typeof prev.focus === "function" && prev.isConnected) {
    nextTick(() => prev.focus());
  }
}

// Lo Thu 9 cung layout (3x3 grid):
//   4 巽 Tốn  | 9 離 Ly   | 2 坤 Khôn
//   3 震 Chấn | 5 中 Trung | 7 兌 Đoài
//   8 艮 Cấn  | 1 坎 Khảm | 6 乾 Càn
const LO_THU_ORDER = ["Tốn", "Ly", "Khôn", "Chấn", "Trung", "Đoài", "Cấn", "Khảm", "Càn"];
const LO_THU_NUMBERS = { "Tốn": 4, "Ly": 9, "Khôn": 2, "Chấn": 3, "Trung": 5, "Đoài": 7, "Cấn": 8, "Khảm": 1, "Càn": 6 };
const KY_MON_ART_BASE = "/oracle-cards/ky-mon/dot01";
const KY_MON_BOARD_IMAGE = `${KY_MON_ART_BASE}/web_ready/ky-mon-01-nine-palace-command-board.webp`;
const MON_ICON = {
  "Khai": "01-khai",
  "Hưu": "02-huu",
  "Sinh": "03-sinh",
  "Thương": "04-thuong",
  "Đỗ": "05-do",
  "Cảnh": "06-canh",
  "Tử": "07-tu",
  "Kinh": "08-kinh",
};
const TINH_ICON = {
  "Thiên Bồng": "01-thien-bong",
  "Thiên Nhậm": "02-thien-nham",
  "Thiên Xung": "03-thien-xung",
  "Thiên Phụ": "04-thien-phu",
  "Thiên Cầm": "05-thien-cam",
  "Thiên Tâm": "06-thien-tam",
  "Thiên Trụ": "07-thien-tru",
  "Thiên Anh": "08-thien-anh",
  "Thiên Nhuế": "09-thien-nhue",
};
const THAN_ICON = {
  "Trị Phù": "01-tri-phu",
  "Đằng Xà": "02-dang-xa",
  "Thái Âm": "03-thai-am",
  "Lục Hợp": "04-luc-hop",
  "Câu Trần": "05-cau-tran",
  "Bạch Hổ": "05-cau-tran",
  "Chu Tước": "06-chu-tuoc",
  "Huyền Vũ": "06-chu-tuoc",
  "Cửu Địa": "07-cuu-dia",
  "Cửu Thiên": "08-cuu-thien",
};

function kmIcon(kind, name) {
  if (!name) return "";
  const groups = {
    mon: ["ky-mon-02-eight-gates-icon-set", MON_ICON],
    tinh: ["ky-mon-03-nine-stars-glyph-set", TINH_ICON],
    than: ["ky-mon-04-eight-deities-banner-set", THAN_ICON],
  };
  const group = groups[kind];
  const file = group?.[1]?.[name];
  return file ? `${KY_MON_ART_BASE}/icons/${group[0]}/${file}.webp` : "";
}

const cungGrid = computed(() => {
  if (!state.value) return [];
  const lookup = (arr) => Object.fromEntries((Array.isArray(arr) ? arr.filter(asPlainObj) : []).map(c => [c.cung_vn, c]));
  const thien = lookup(state.value.thien_ban);
  const dia = lookup(state.value.dia_ban);
  const mon = lookup(state.value.mon);
  const tinh = lookup(state.value.tinh);
  const than = lookup(state.value.than);

  return LO_THU_ORDER.map(cungVn => ({
    cung_vn: cungVn,
    cung_zh: thien[cungVn]?.cung_zh || dia[cungVn]?.cung_zh || "",
    direction: thien[cungVn]?.direction || "",
    cung_ngu_hanh: thien[cungVn]?.cung_ngu_hanh || "",
    lo_thu_num: LO_THU_NUMBERS[cungVn],
    thien_ban: thien[cungVn],
    dia_ban: dia[cungVn],
    mon: mon[cungVn],
    tinh: tinh[cungVn],
    than: than[cungVn],
    is_trung: cungVn === "Trung"
  }));
});

async function cast() {
  const seq = ++castSeq;
  loading.value = true;
  error.value = "";
  state.value = null;
  copyStatus.value = "";
  try {
    const r = await fetch("/api/ky-mon/cast", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        year: parseInt(form.value.year),
        month: parseInt(form.value.month),
        day: parseInt(form.value.day),
        hour: parseInt(form.value.hour),
        minute: parseInt(form.value.minute),
        timezone: muiDangNhap(gioNhap.value),
        method: form.value.method,
        question_text: form.value.question || null,
        task: form.value.task !== "Quan-sát chung" ? form.value.task : null,
      })
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== castSeq) return;
    const j = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof j?.detail === "string" ? j.detail : ""));
    if (!j || !asPlainObj(j.ky_mon_state)) throw new Error(loiDeHieu(0));
    const st = j.ky_mon_state;
    const normTask = asPlainObj(st.task_analysis) ? {
      ...st.task_analysis,
      huong_tot: Array.isArray(st.task_analysis.huong_tot) ? st.task_analysis.huong_tot.filter(asPlainObj) : [],
      huong_tranh: Array.isArray(st.task_analysis.huong_tranh) ? st.task_analysis.huong_tranh.filter(asPlainObj) : [],
      cach_cuc_relevant: Array.isArray(st.task_analysis.cach_cuc_relevant) ? st.task_analysis.cach_cuc_relevant.filter(asPlainObj) : [],
    } : null;
    state.value = {
      ...st,
      task_analysis: normTask,
      cach_cuc_detected: Array.isArray(st.cach_cuc_detected)
        ? st.cach_cuc_detected.filter(asPlainObj).map((cc) => ({
            ...cc,
            loai: typeof cc.loai === "string" ? cc.loai : "structural",
          }))
        : [],
    };
    showDetailBan.value = false; // reset collapsed mỗi lần cast mới
  } catch (e) {
    if (alive && seq === castSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (alive && seq === castSeq) loading.value = false;
  }
}

function buildKyMonShareText(st) {
  if (!st) return "";
  const cucParts = [
    st.bai_cuc?.duong_am && st.bai_cuc?.cuc_so != null ? `${st.bai_cuc.duong_am} ${st.bai_cuc.cuc_so}` : "",
    st.bai_cuc?.nguyen || "",
  ].filter(Boolean);
  const tuTru = formatTuTruVi(st);
  const lines = [
    "Tóm tắt bàn Kỳ Môn Độn Giáp (không kèm câu hỏi/thời điểm cá nhân)",
    [st.tiet_khi_vn ? `Tiết khí: ${st.tiet_khi_vn}` : "", cucParts.length ? cucParts.join(" — ") : ""].filter(Boolean).join(" · "),
    tuTru ? `Tứ trụ bàn: ${tuTru}` : "",
  ].filter(Boolean);
  const ta = st.task_analysis;
  const formatHuongList = (list) => (Array.isArray(list) ? list : [])
    .map((h) => (h?.cung && h?.direction ? `${h.cung} (${h.direction})` : (h?.cung || h?.direction || "")))
    .filter(Boolean)
    .join(", ");
  const huongTot = formatHuongList(ta?.huong_tot);
  if (huongTot) lines.push(`Hướng thuận tham khảo: ${huongTot}`);
  const huongTranh = formatHuongList(ta?.huong_tranh);
  if (huongTranh) lines.push(`Hướng nên cân nhắc tránh: ${huongTranh}`);
  if (lines.length <= 1) return "";
  lines.push("Tra cứu tại kinhdich.online — tham khảo cổ thư Kỳ Môn Độn Giáp, không đoán vận.");
  return lines.join("\n");
}

async function copyKyMonSummary() {
  const text = buildKyMonShareText(state.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép tóm tắt bàn Kỳ Môn (không kèm câu hỏi).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

const hasKyMonCopyText = computed(() => Boolean(buildKyMonShareText(state.value)));

function setNow() {
  const d = new Date();
  form.value.year = d.getFullYear();
  form.value.month = d.getMonth() + 1;
  form.value.day = d.getDate();
  form.value.hour = d.getHours();
  form.value.minute = d.getMinutes();
}

const CAN_HAN_VIET = {
  "甲": "Giáp", "乙": "Ất", "丙": "Bính", "丁": "Đinh", "戊": "Mậu",
  "己": "Kỷ", "庚": "Canh", "辛": "Tân", "壬": "Nhâm", "癸": "Quý",
};
const CHI_HAN_VIET = {
  "子": "Tý", "丑": "Sửu", "寅": "Dần", "卯": "Mão", "辰": "Thìn", "巳": "Tỵ",
  "午": "Ngọ", "未": "Mùi", "申": "Thân", "酉": "Dậu", "戌": "Tuất", "亥": "Hợi",
};
const CUNG_HAN_VIET = {
  "坎": "Khảm", "艮": "Cấn", "震": "Chấn", "巽": "Tốn",
  "離": "Ly", "坤": "Khôn", "兌": "Đoài", "乾": "Càn", "中": "Trung",
};
const TINH_HAN_VIET = {
  "蓬": "Thiên Bồng", "任": "Thiên Nhậm", "沖": "Thiên Xung", "衝": "Thiên Xung", "冲": "Thiên Xung",
  "輔": "Thiên Phụ", "禽": "Thiên Cầm", "心": "Thiên Tâm",
  "柱": "Thiên Trụ", "英": "Thiên Anh", "芮": "Thiên Nhuế",
};
const MON_HAN_VIET = {
  "休": "Hưu", "生": "Sinh", "傷": "Thương", "杜": "Đỗ",
  "景": "Cảnh", "死": "Tử", "驚": "Kinh", "開": "Khai",
};

function glossCanChi(token) {
  const s = String(token || "");
  if (s.length === 2 && CAN_HAN_VIET[s[0]] && CHI_HAN_VIET[s[1]]) {
    return `${CAN_HAN_VIET[s[0]]} ${CHI_HAN_VIET[s[1]]} (${s})`;
  }
  if (s.length === 1 && CAN_HAN_VIET[s]) return `${CAN_HAN_VIET[s]} (${s})`;
  if (s.length === 1 && CHI_HAN_VIET[s]) return `${CHI_HAN_VIET[s]} (${s})`;
  return s;
}

function formatTriPhuCan(list) {
  return (Array.isArray(list) ? list : []).map(glossCanChi).join(", ");
}

function formatTinhCung(pair) {
  const [tinh, cung] = Array.isArray(pair) ? pair : [];
  const parts = [];
  if (tinh) parts.push(TINH_HAN_VIET[tinh] ? `${TINH_HAN_VIET[tinh]} (${tinh})` : tinh);
  if (cung) parts.push(CUNG_HAN_VIET[cung] ? `${CUNG_HAN_VIET[cung]} (${cung})` : cung);
  return parts.join(" → ");
}

const KY_MON_METHOD_LABELS = {
  chabu: "Phép Sách Bổ (bàn giờ phổ thông)",
  zhirun: "Phép Trí Nhuận (bàn giờ lịch nhuận)",
  minute: "Khắc gia (mười phút một bàn, tham khảo)",
  gpan: "Kim Hàm Ngọc Kính (bàn ngày tham chiếu)",
};

const NGU_HANH_SINH = {
  "Thủy": "Mộc",
  "Mộc": "Hỏa",
  "Hỏa": "Thổ",
  "Thổ": "Kim",
  "Kim": "Thủy",
};

const NGU_HANH_KHAC = {
  "Thủy": "Hỏa",
  "Hỏa": "Kim",
  "Kim": "Mộc",
  "Mộc": "Thổ",
  "Thổ": "Thủy",
};

const KY_MON_PD_SOURCES = [
  {
    kind: "book",
    id: "ky-mon-don-giap-thong-tong-yen-ba-pd",
    title: "Kỳ Môn Độn Giáp Thống Tông & Yên Ba Điếu Tẩu Ca",
    era: "Đời Tống – Minh – Thanh",
    license: "cổ thư phạm vi công cộng",
    quote: "Trực Phù là ngôi sao nằm trên Tuần Thủ Lục Giáp gia lên Can Giờ; Trực Sử là cửa nằm trên Tuần Thủ dời thuận hay nghịch theo Chi Giờ. Cung khắc Môn không Bách, Môn khắc Cung mới thành Môn Bách hung.",
  },
  {
    kind: "book",
    id: "ky-mon-don-giap-dien-nghia-pd",
    title: "Độn Giáp Diễn Nghĩa Toàn Tập (Trình Đạo Sinh)",
    era: "Đời Minh · Khâm Định Tứ Khố Toàn Thư",
    license: "cổ thư phạm vi công cộng",
    quote: "Việc khẩn cấp không kịp đợi Cửa Tốt thì theo hướng Thiên Ất Trực Phù; việc từ tốn rộng ngày thì chọn Khai – Hưu – Sinh hợp Tam Kỳ.",
  },
  {
    kind: "book",
    id: "ky-mon-yen-ba-dieu-tau-ca-cu-giai-q703-704-pd",
    title: "Kỳ Môn Độn Giáp · Yên Ba Điếu Tẩu Ca Cú Giải Thượng Hạ",
    era: "Đời Minh – Thanh (Ung Chính 4 · 1726)",
    license: "cổ thư phạm vi công cộng",
    quote: "Đông Chí nhất dương cư Khảm 1, Hạ Chí nhất âm cư Ly 9. Mỗi tuần 10 giờ lấy sao và cửa cung Tuần Thủ làm Trực Phù – Trực Sử.",
  },
];

function stripHanChars(text) {
  return cleanText(text)
    .replace(/\s*\([\u4e00-\u9fff]+\)/g, "")
    .replace(/[\u4e00-\u9fff]+/g, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

function formatTuTruNoHan(st) {
  const tt = asPlainObj(st?.tu_tru);
  if (!tt) return "";
  return ["year", "month", "day", "hour"]
    .map((k) => {
      const p = asPlainObj(tt[k]);
      const can = cleanText(p?.can?.vn);
      const chi = cleanText(p?.chi?.vn);
      return can && chi ? `${can} ${chi}` : "";
    })
    .filter(Boolean)
    .join(" · ");
}

function formatCucLabel(st) {
  const bc = asPlainObj(st?.bai_cuc);
  if (!bc) return "";
  const duongAm = cleanText(bc.duong_am);
  const cucSo = scalarText(bc.cuc_so);
  const nguyen = cleanText(bc.nguyen);
  const cucPart = cucSo
    ? (duongAm.toLowerCase().includes("cục") ? `số ${cucSo}` : `cục ${cucSo}`)
    : "";
  const head = [duongAm, cucPart].filter(Boolean).join(" ");
  return [head, nguyen].filter(Boolean).join(" — ");
}

function glossCanChiNoHan(token) {
  const s = cleanText(token);
  if (!s) return "";
  if (s.length === 2 && CAN_HAN_VIET[s[0]] && CHI_HAN_VIET[s[1]]) {
    return `${CAN_HAN_VIET[s[0]]} ${CHI_HAN_VIET[s[1]]}`;
  }
  if (s.length === 1 && CAN_HAN_VIET[s]) return CAN_HAN_VIET[s];
  if (s.length === 1 && CHI_HAN_VIET[s]) return CHI_HAN_VIET[s];
  return stripHanChars(s);
}

function formatTriPhuSummaryNoHan(st) {
  const tp = asPlainObj(st?.tri_phu_tri_su);
  if (!tp) return "";
  const parts = [];
  const cans = Array.isArray(tp.tri_phu_can) ? tp.tri_phu_can.map(glossCanChiNoHan).filter(Boolean) : [];
  if (cans.length) parts.push(`Can Trị Phù: ${cans.join(", ")}`);
  const [tinhRaw, tpCungRaw] = Array.isArray(tp.tri_phu_tinh_cung) ? tp.tri_phu_tinh_cung : [];
  const tinh = TINH_HAN_VIET[tinhRaw] || stripHanChars(tinhRaw);
  const tpCung = CUNG_HAN_VIET[tpCungRaw] || stripHanChars(tpCungRaw);
  if (tinh || tpCung) parts.push(`Trị Phù: ${[tinh, tpCung].filter(Boolean).join(" → ")}`);
  const [monRaw, tsCungRaw] = Array.isArray(tp.tri_su_mon_cung) ? tp.tri_su_mon_cung : [];
  const mon = MON_HAN_VIET[monRaw] || stripHanChars(monRaw);
  const tsCung = CUNG_HAN_VIET[tsCungRaw] || stripHanChars(tsCungRaw);
  if (mon || tsCung) parts.push(`Trực Sử: ${[mon, tsCung].filter(Boolean).join(" → ")}`);
  return parts.join(" · ");
}

function deriveQuanHeCuaCung(st, explicitText = "") {
  const fromApi = stripHanChars(maskPublicDomain(explicitText));
  if (fromApi) return fromApi;
  const tp = asPlainObj(st?.tri_phu_tri_su);
  const [monRaw, cungRaw] = Array.isArray(tp?.tri_su_mon_cung) ? tp.tri_su_mon_cung : [];
  if (!cungRaw || !Array.isArray(st?.mon)) return "";
  const cungVn = CUNG_HAN_VIET[cungRaw] || cleanText(cungRaw);
  const monEntry = st.mon.map(asPlainObj).find(
    (m) => m && (m.cung_zh === cungRaw || m.cung_vn === cungVn),
  );
  if (!monEntry) return "";
  const monNh = cleanText(monEntry.ngu_hanh);
  const cungNh = cleanText(monEntry.cung_ngu_hanh);
  if (!monNh || !cungNh) return "";
  const monLabel = cleanText(monEntry.mon_vn) || MON_HAN_VIET[monRaw] || "";
  const prefix = monLabel ? `Cửa ${monLabel} (${monNh}) tại cung ${cungVn} (${cungNh}): ` : "";
  if (monNh === cungNh) return `${prefix}cửa và cung đồng hành (tỷ hòa), nhịp hành động khớp tự nhiên với bối cảnh.`;
  if (NGU_HANH_SINH[monNh] === cungNh) return `${prefix}cửa sinh cung (tương sinh), sức hành động nuôi dưỡng bối cảnh.`;
  if (NGU_HANH_SINH[cungNh] === monNh) return `${prefix}cung sinh cửa (được trợ lực), bối cảnh nâng đỡ nhịp hành động.`;
  if (NGU_HANH_KHAC[monNh] === cungNh) return `${prefix}cửa khắc cung (môn bách), nên đi chậm và kiểm lại điều kiện trước khi quyết.`;
  if (NGU_HANH_KHAC[cungNh] === monNh) return `${prefix}cung khắc cửa (chịu lực hoàn cảnh), giữ nhịp vừa sức và tránh dàn trải.`;
  return "";
}

function extractInline3Layer(obj) {
  const h3 = asPlainObj(obj?.hourly_3layer);
  if (!h3) return { l1: null, l2: null, l3: null };
  return {
    l1: asPlainObj(h3.layer_1_doi_thuong),
    l2: normalizeHourlyLayer2(h3.layer_2_cau_truc),
    l3: asPlainObj(h3.layer_3_co_truyen),
  };
}

function buildKyMonDrawerPayload(st, opts = {}) {
  const { isPersonal = false, layer1 = null, layer2 = null, layer3 = null } = opts;
  const tietKhi = cleanText(st?.tiet_khi_vn);
  const cuc = formatCucLabel(st) || cleanText(layer2?.bai_cuc);
  const tuTru = formatTuTruNoHan(st);
  const methodKey = cleanText(st?.method);
  const methodLabel = cleanText(layer2?.phuong_phap) || KY_MON_METHOD_LABELS[methodKey] || (methodKey ? stripHanChars(methodKey) : "");
  const triPhu = cleanText(layer2?.tri_phu_tri_su) || formatTriPhuSummaryNoHan(st);
  const quanHe = deriveQuanHeCuaCung(st, layer1?.quan_he_cua_cung || st?.quan_he_cua_cung);
  const cachCucNames = Array.isArray(st?.cach_cuc_detected)
    ? st.cach_cuc_detected.map((cc) => stripHanChars(asPlainObj(cc)?.name)).filter(Boolean)
    : [];

  if (isPersonal) {
    const scopeParts = [tietKhi ? `tiết ${tietKhi}` : "", cuc].filter(Boolean);
    const chiTiet = [];
    if (tuTru) chiTiet.push(`Tứ trụ bàn sinh: ${tuTru}.`);
    if (cuc) chiTiet.push(`Bài cục: ${cuc}.`);
    if (triPhu) chiTiet.push(`Trục điều hành: ${stripHanChars(triPhu)}.`);
    if (quanHe) chiTiet.push(`Độ khớp cửa và cung: ${quanHe}`);
    if (layer2?.ghi_chu_ky_thuat) chiTiet.push(stripHanChars(maskPublicDomain(layer2.ghi_chu_ky_thuat)));
    if (layer3?.he_quy_chieu) chiTiet.push(`Hệ quy chiếu: ${stripHanChars(maskPublicDomain(layer3.he_quy_chieu))}.`);
    if (layer3?.tom_tat_tu_tuong_goc) chiTiet.push(stripHanChars(maskPublicDomain(layer3.tom_tat_tu_tuong_goc)));
    if (!chiTiet.length) {
      chiTiet.push("Dữ liệu bàn sinh hiện thiếu một số tầng chi tiết; dùng phần cổ thư để tự đối chiếu khung Kỳ Môn.");
    }
    return {
      tieuDe: "Đối chiếu cổ thư & nguyên lý bàn sinh",
      tomTat10s: scopeParts.length
        ? `Bàn sinh theo ${scopeParts.join(" · ")} — mở hai ngăn dưới để xem cấu trúc và mở đọc 3 cổ thư phạm vi công cộng tại chỗ.`
        : "Mở hai ngăn dưới để kiểm chứng cấu trúc bàn sinh và đọc 3 cổ thư Kỳ Môn phạm vi công cộng tại chỗ.",
      goiYHanhDong: "",
      nguyenLy: "Kỳ Môn Độn Giáp quy chiếu thời–không qua Cửu Cung, Bát Môn, Cửu Tinh và Bát Thần để soi bối cảnh chứ không ấn định vận mệnh.",
      chiTietNguyenLy: chiTiet,
      nguonList: KY_MON_PD_SOURCES,
    };
  }

  const l1Title = stripHanChars(maskPublicDomain(layer1?.tieu_de));
  const l1Summary = stripHanChars(maskPublicDomain(layer1?.tom_tat_gio));
  const l1Hint = stripHanChars(maskPublicDomain(layer1?.cau_goi_y_mot_cau));
  const headMeta = [tietKhi ? `Tiết ${tietKhi}` : "", cuc].filter(Boolean).join(" · ");
  const tieuDe = l1Title || (headMeta ? `Đọc nhanh bàn ${headMeta}` : "Đối chiếu cổ thư bàn Kỳ Môn");

  const summaryBits = [];
  if (l1Summary) {
    summaryBits.push(l1Summary);
  } else {
    if (quanHe) {
      summaryBits.push(quanHe);
    } else if (methodKey === "gpan") {
      summaryBits.push("Bàn ngày tham chiếu cho góc nhìn đại hướng trong ngày, không đi sâu từng khung hai giờ.");
    } else {
      summaryBits.push("Bàn giờ phản chiếu tương quan giữa thời điểm đang xét và cách bố trí bước hành động thực tế.");
    }
    if (cachCucNames.length) {
      summaryBits.push(`Ghi nhận ${cachCucNames.length} tổ hợp Thiên – Địa bàn đáng lưu ý khi cân nhắc nhịp tiến lui.`);
    }
  }

  const taskLabel = stripHanChars(st?.task_analysis?.task_label);
  const goiYHanhDong =
    l1Hint ||
    (taskLabel
      ? `Đối chiếu việc "${taskLabel}" với điều kiện thực tế trước khi chốt; ghi rõ phái lập bàn nếu so sánh nhiều nguồn.`
      : "Ghi rõ phái lập bàn khi đối chiếu, quan sát nhịp hiện tại rồi kiểm lại hoàn cảnh thực tế trước khi quyết.");

  const chiTiet = [];
  if (methodLabel) chiTiet.push(`Phương pháp: ${methodLabel}.`);
  if (tuTru) chiTiet.push(`Tứ trụ bàn: ${tuTru}.`);
  if (cuc) chiTiet.push(`Bài cục: ${cuc}.`);
  if (triPhu) chiTiet.push(`Trục điều hành: ${stripHanChars(triPhu)}.`);
  if (quanHe) chiTiet.push(`Độ khớp cửa và cung: ${quanHe}`);
  if (cachCucNames.length) chiTiet.push(`Cách cục phát hiện: ${cachCucNames.join(", ")}.`);
  if (layer2?.ghi_chu_ky_thuat) chiTiet.push(stripHanChars(maskPublicDomain(layer2.ghi_chu_ky_thuat)));
  if (Array.isArray(layer3?.thu_tu_doc_co_dien) && layer3.thu_tu_doc_co_dien.length) {
    chiTiet.push(`Thứ tự đọc cổ điển: ${layer3.thu_tu_doc_co_dien.map(stripHanChars).filter(Boolean).join(" → ")}.`);
  }
  if (layer3?.tom_tat_tu_tuong_goc) {
    chiTiet.push(stripHanChars(maskPublicDomain(layer3.tom_tat_tu_tuong_goc)));
  }
  if (!chiTiet.length) {
    chiTiet.push("Dữ liệu bàn đang thiếu một số tầng chi tiết (tứ trụ hoặc trục điều hành); đọc theo khung cổ truyền để tham khảo.");
  }

  const l3Ref = stripHanChars(maskPublicDomain(layer3?.he_quy_chieu));
  const nguyenLy = l3Ref
    ? `Hệ quy chiếu: ${l3Ref}. Đọc theo trục Khí của bàn → Tính của hoàn cảnh → Đối ứng thực tế, không đoán vận tuyệt đối.`
    : "Đọc theo trục Cửu Cung Lạc Thư, Tam Kỳ Lục Nghi, Bát Môn, Cửu Tinh và Bát Thần; giữ rõ phép lập bàn (Sách Bổ hay Trí Nhuận có thể khác cục).";

  return {
    tieuDe,
    tomTat10s: summaryBits.join(" "),
    goiYHanhDong,
    nguyenLy,
    chiTietNguyenLy: chiTiet,
    nguonList: KY_MON_PD_SOURCES,
  };
}

const personal3LayerDrawer = computed(() => {
  if (!personalInsights.value) return null;
  return buildKyMonDrawerPayload(personalInsights.value.state, {
    isPersonal: true,
    layer1: hourlyLayer1.value,
    layer2: hourlyLayer2.value,
    layer3: hourlyLayer3.value,
  });
});

const cast3LayerDrawer = computed(() => {
  if (!state.value) return null;
  const inline = extractInline3Layer(state.value);
  return buildKyMonDrawerPayload(state.value, {
    isPersonal: false,
    layer1: inline.l1,
    layer2: inline.l2,
    layer3: inline.l3,
  });
});

const triSuHinhTuong = computed(() => {
  const pair = state.value?.tri_phu_tri_su?.tri_su_mon_cung;
  return Array.isArray(pair) && pair.length ? layHinhTuongMon(pair[0]) : null;
});

const heroMetaParts = computed(() => {
  const st = state.value;
  if (!st) return [];
  const tietKhi = cleanText(st.tiet_khi_vn);
  const bc = asPlainObj(st.bai_cuc);
  const duongAm = cleanText(bc?.duong_am);
  const cucSo = scalarText(bc?.cuc_so);
  const nguyen = cleanText(bc?.nguyen);
  const methodLabel = KY_MON_METHOD_LABELS[cleanText(st.method)] || "";
  const items = [];
  if (tietKhi) items.push({ kind: "tietKhi", text: tietKhi });
  if (cucSo) {
    const cucBase = [duongAm, cucSo].filter(Boolean).join(" ");
    items.push({ kind: "cuc", text: nguyen ? `${cucBase} — ${nguyen}` : cucBase });
  } else if (duongAm || nguyen) {
    items.push({ kind: "cuc", text: [duongAm, nguyen].filter(Boolean).join(" — ") });
    if (methodLabel && !nguyen) items.push({ kind: "method", text: methodLabel });
  } else {
    const fallback = methodLabel || cleanText(bc?.raw_zh);
    if (fallback) items.push({ kind: "cuc", text: fallback });
  }
  const tuTru = formatTuTruVi(st);
  if (tuTru) items.push({ kind: "tuTru", text: tuTru });
  return items;
});

function formatMonCung(pair) {
  const [mon, cung] = Array.isArray(pair) ? pair : [];
  const parts = [];
  if (mon) parts.push(MON_HAN_VIET[mon] ? `${MON_HAN_VIET[mon]} (${mon})` : mon);
  if (cung) parts.push(CUNG_HAN_VIET[cung] ? `${CUNG_HAN_VIET[cung]} (${cung})` : cung);
  return parts.join(" → ");
}

const catHungClass = (label) => {
  if (label === "đại cát") return "ch-dai-cat";
  if (label === "cát") return "ch-cat";
  if (label === "trung bình") return "ch-trung";
  if (label === "hung") return "ch-hung";
  if (label === "đại hung") return "ch-dai-hung";
  return "";
};
</script>

<template>
  <div class="ky-mon-panel">
    <header class="km-header">
      <h2>⊞ Kỳ Môn Độn Giáp</h2>
      <p class="km-subtitle">
        <em>"KMDG là sự kết hợp dung hoà sâu sắc giữa đa tư duy, cái lập thể và sự vận động,
        giữa thời gian, không gian và những con số."</em>
        <span class="km-attrib">— Tổng hợp cổ thư Kỳ Môn Độn Giáp</span>
      </p>
      <p class="km-paradigm">
        <em>Phương vị KMDG là <strong>tương đối, không tuyệt đối</strong> (tùy trung tâm).
        Bàn 9 cung × 8 môn × 9 tinh × 8 thần = bản đồ năng lượng thời-không phản chiếu khoảnh khắc.
        <strong>Đọc thế bàn để soi hoàn cảnh, không đoán trước tương lai</strong>.</em>
      </p>
    </header>

    <section class="km-art-hero" aria-label="Mỹ thuật Kỳ Môn Độn Giáp">
      <img :src="KY_MON_BOARD_IMAGE" alt="Bàn lệnh cửu cung Kỳ Môn Độn Giáp" loading="lazy" decoding="async" />
      <div class="km-art-copy">
        <span class="km-art-kicker">Cửu cung · Bát môn · thời-không</span>
        <h3>Bàn lệnh Kỳ Môn</h3>
        <p>Cửu cung mở trận, Môn dẫn hành động, Tinh định khí, Thần giữ thế. Một khoảnh khắc được đặt vào bàn để quan sát hướng vận động của thời-không.</p>
      </div>
    </section>

    <!-- 📜 Lưu ý nguyên tắc đọc bàn — luôn hiển thị -->
    <div class="km-paradigm-banner">
      <strong>Lưu ý:</strong>
      Kỳ Môn Độn Giáp giúp <strong>quan sát sự tương ứng</strong> giữa thời điểm đang xem và hoàn cảnh thực tế —
      <em>không đoán trước tốt xấu cố định</em>. Phương vị tương đối (tùy trung tâm).
      Một việc chỉ xem một lần; nếu không có điều băn khoăn thì không cần lập bàn.
    </div>

    <!-- 📜 Luận lá số sinh theo cổ thư Kỳ Môn -->
    <section class="km-personal">
      <div class="km-personal-header">
        <h3>Luận lá số sinh theo cổ thư</h3>
        <p class="km-personal-sub">
          Đối chiếu quy thức cổ truyền Kỳ Môn Độn Giáp
          <template v-if="personalBirth">
            với bàn sinh của bạn (<span class="mono">{{ personalBirth.year }}-{{ String(personalBirth.month).padStart(2,'0') }}-{{ String(personalBirth.day).padStart(2,'0') }} {{ String(personalBirth.hour).padStart(2,'0') }}:{{ String(personalBirth.minute).padStart(2,'0') }}</span>).
          </template>
          <template v-else>
            với ngày giờ đang nhập phía trên (chưa có hồ sơ sinh).
          </template>
          Bấm nút để xem các mối liên hệ trong bàn ứng với lá số của bạn.
        </p>
        <button type="button" @click="readPersonalChart" :disabled="personalLoading"
                class="btn-primary km-personal-btn">
          {{ personalLoading ? "Đang luận…" : "Đọc lá số theo cổ thư" }}
        </button>
        <p v-if="personalError" class="km-error" role="alert">⚠️ {{ personalError }}</p>
      </div>

      <div v-if="personalInsights" class="km-personal-result">
        <div class="km-personal-meta">
          <div><span class="lbl">Tứ trụ:</span> <span class="mono">{{ formatTuTruVi(personalInsights.state) }}</span></div>
          <div><span class="lbl">Tiết khí:</span> {{ personalInsights.state.tiet_khi_vn }}</div>
          <div><span class="lbl">Bài cục:</span>
            {{ personalInsights.state.bai_cuc?.duong_am }} {{ personalInsights.state.bai_cuc?.cuc_so }}
            — {{ personalInsights.state.bai_cuc?.nguyen }}
          </div>
        </div>

        <div v-if="hourlyLayer1" class="km-3layer-wrap" data-test="km-3layer">
          <section class="km-3layer-t1" data-tier="1" data-test="km-3layer-t1">
            <header class="km-3layer-header">
              <span class="km-3layer-kicker">Tầng 1 · Đời thường</span>
              <h4 v-if="hourlyLayer1.tieu_de" class="km-3layer-title">{{ hourlyLayer1.tieu_de }}</h4>
            </header>
            <p v-if="hourlyLayer1.tom_tat_gio" class="km-3layer-summary">{{ hourlyLayer1.tom_tat_gio }}</p>
            <dl class="km-3layer-dl">
              <div v-if="hourlyLayer1.nhip_nen" class="km-3layer-row">
                <dt>Nhịp nền</dt>
                <dd>{{ hourlyLayer1.nhip_nen }}</dd>
              </div>
              <div v-if="hourlyLayer1.hanh_dong_chinh" class="km-3layer-row">
                <dt>Hành động chính</dt>
                <dd>{{ hourlyLayer1.hanh_dong_chinh }}</dd>
              </div>
              <div v-if="hourlyLayer1.phong_cach_nhin_nhan" class="km-3layer-row">
                <dt>Góc nhìn</dt>
                <dd>{{ hourlyLayer1.phong_cach_nhin_nhan }}</dd>
              </div>
              <div v-if="hourlyLayer1.cach_phoi_hop" class="km-3layer-row">
                <dt>Cách phối hợp</dt>
                <dd>{{ hourlyLayer1.cach_phoi_hop }}</dd>
              </div>
              <div v-if="hourlyLayer1.quan_he_cua_cung" class="km-3layer-row">
                <dt>Độ khớp cửa và cung</dt>
                <dd>{{ hourlyLayer1.quan_he_cua_cung }}</dd>
              </div>
            </dl>
            <div v-if="hourlyLayer1.huong_tham_khao.length" class="km-3layer-block">
              <h5>Hướng tham khảo</h5>
              <ul class="km-3layer-list">
                <li v-for="(item, idx) in hourlyLayer1.huong_tham_khao" :key="`${item.huong}-${idx}`">
                  <strong v-if="item.huong">{{ item.huong }}</strong><span v-if="item.huong && item.vai_tro">: </span><span v-if="item.vai_tro">{{ item.vai_tro }}</span>
                  <span v-if="item.co_khoang_dem" class="km-3layer-flag">có khoảng đệm — nên rà lại</span>
                </li>
              </ul>
            </div>
            <p v-if="hourlyLayer1.khoang_dem_kiem_tra" class="km-3layer-buffer">
              <strong>Khoảng đệm kiểm tra:</strong> {{ hourlyLayer1.khoang_dem_kiem_tra }}
            </p>
            <div v-if="hourlyLayer1.viec_nen_uu_tien.length || hourlyLayer1.viec_nen_de_nhip_cham.length" class="km-3layer-cols">
              <div v-if="hourlyLayer1.viec_nen_uu_tien.length" class="km-3layer-col km-3layer-col-do">
                <h5>Việc nên ưu tiên</h5>
                <ul class="km-3layer-list">
                  <li v-for="(v, idx) in hourlyLayer1.viec_nen_uu_tien" :key="idx">{{ v }}</li>
                </ul>
              </div>
              <div v-if="hourlyLayer1.viec_nen_de_nhip_cham.length" class="km-3layer-col km-3layer-col-slow">
                <h5>Việc nên để nhịp chậm</h5>
                <ul class="km-3layer-list">
                  <li v-for="(v, idx) in hourlyLayer1.viec_nen_de_nhip_cham" :key="idx">{{ v }}</li>
                </ul>
              </div>
            </div>
            <p v-if="hourlyLayer1.cau_goi_y_mot_cau" class="km-3layer-oneliner">
              <strong>Gợi ý một câu:</strong> {{ hourlyLayer1.cau_goi_y_mot_cau }}
            </p>
            <p v-if="hourlyLayer1.luu_y_su_dung" class="km-3layer-note">{{ hourlyLayer1.luu_y_su_dung }}</p>
          </section>

          <details v-if="hourlyLayer2" class="km-3layer-details" data-tier="2" data-test="km-3layer-t2">
            <summary>Tầng 2 · Phân tích cấu trúc</summary>
            <dl class="km-3layer-dl km-3layer-details-body">
              <div v-if="hourlyLayer2.phuong_phap" class="km-3layer-row">
                <dt>Phương pháp</dt>
                <dd>{{ hourlyLayer2.phuong_phap }}</dd>
              </div>
              <div v-if="hourlyLayer2.bai_cuc" class="km-3layer-row">
                <dt>Bài cục</dt>
                <dd>{{ hourlyLayer2.bai_cuc }}</dd>
              </div>
              <div v-if="hourlyLayer2.tri_phu_tri_su" class="km-3layer-row">
                <dt>Trục điều hành</dt>
                <dd>{{ hourlyLayer2.tri_phu_tri_su }}</dd>
              </div>
              <div v-if="hourlyLayer2.ghi_chu_ky_thuat" class="km-3layer-row">
                <dt>Ghi chú kỹ thuật</dt>
                <dd>{{ hourlyLayer2.ghi_chu_ky_thuat }}</dd>
              </div>
            </dl>
          </details>

          <details v-if="hourlyLayer3" class="km-3layer-details" data-tier="3" data-test="km-3layer-t3">
            <summary>Tầng 3 · Nguồn cổ truyền tham chiếu</summary>
            <div class="km-3layer-details-body">
              <p v-if="hourlyLayer3.nguon_co_truyen"><strong>Nguồn cổ truyền:</strong> {{ hourlyLayer3.nguon_co_truyen }}</p>
              <p v-if="hourlyLayer3.he_quy_chieu"><strong>Hệ quy chiếu:</strong> {{ hourlyLayer3.he_quy_chieu }}</p>
              <div v-if="hourlyLayer3.thu_tu_doc_co_dien.length" class="km-3layer-block">
                <h5>Thứ tự đọc cổ điển</h5>
                <ol class="km-3layer-list">
                  <li v-for="(step, idx) in hourlyLayer3.thu_tu_doc_co_dien" :key="idx">{{ step }}</li>
                </ol>
              </div>
              <p v-if="hourlyLayer3.tom_tat_tu_tuong_goc"><strong>Tóm tắt tư tưởng gốc:</strong> {{ hourlyLayer3.tom_tat_tu_tuong_goc }}</p>
              <p v-if="hourlyLayer3.pham_vi_va_gioi_han" class="km-3layer-note">{{ hourlyLayer3.pham_vi_va_gioi_han }}</p>
            </div>
          </details>
        </div>

        <p class="km-personal-count">
          <strong>{{ personalInsights.insights.length }} mối liên hệ trong bàn</strong>
          được rút ra từ bàn sinh của bạn:
        </p>

        <article v-for="(ins, idx) in personalInsights.insights" :key="ins.id"
                 class="km-insight"
                 :style="{ borderLeftColor: categoryBadge(ins.category).color }">
          <header class="km-insight-header">
            <span class="km-insight-num">{{ idx + 1 }}</span>
            <h4 class="km-insight-title">{{ ins.title }}</h4>
            <span class="km-insight-badge"
                  :style="{ background: categoryBadge(ins.category).bg, color: categoryBadge(ins.category).color }">
              {{ categoryBadge(ins.category).label }}
            </span>
          </header>

          <div class="km-insight-cung">📍 Cung: <strong>{{ ins.cung }}</strong></div>

          <div class="km-insight-elements">
            <div v-for="el in ins.elements" :key="el[0]" class="km-insight-el">
              <span class="lbl">{{ el[0] }}:</span> <span>{{ el[1] }}</span>
            </div>
          </div>

          <blockquote class="km-insight-quote">
            <strong>📜 Cổ thư Kỳ Môn:</strong>
            <p>{{ ins.trich_dan_co_thu }}</p>
          </blockquote>

          <div v-if="ins.goc_nhin || ins.paradigm" class="km-insight-paradigm">
            <strong>🔍 Đọc đồng dạng:</strong>
            <p>{{ ins.goc_nhin || ins.paradigm }}</p>
          </div>

          <div class="km-insight-life">
            <strong>🌱 Áp dụng đời thực:</strong>
            <p>{{ ins.life_application }}</p>
          </div>
        </article>

        <p class="km-personal-footer">
          <em>Đây là cách <strong>quan sát hoàn cảnh hiện tại</strong> — không đoán trước tương lai
          cát hung. Phần này dùng quy thức cổ truyền làm nguồn chính; các trường phái khác có thể luận khác.</em>
        </p>

        <div v-if="personal3LayerDrawer" class="km-personal-3layer" data-test="km-personal-3layer-drawer">
          <TruyXuat3LopDrawer
            :tieu-de="personal3LayerDrawer.tieuDe"
            :tom-tat10s="personal3LayerDrawer.tomTat10s"
            :goi-y-hanh-dong="personal3LayerDrawer.goiYHanhDong"
            :nguyen-ly="personal3LayerDrawer.nguyenLy"
            :chi-tiet-nguyen-ly="personal3LayerDrawer.chiTietNguyenLy"
            :nguon-list="personal3LayerDrawer.nguonList"
          />
        </div>
      </div>
    </section>

    <section class="km-form">
      <h3>An cục</h3>

      <label class="km-task-label">
        <span class="km-task-prompt">⭐ Việc muốn quan sát:</span>
        <select v-model="form.task" class="km-task-select">
          <option v-for="t in tasks" :key="t.key" :value="t.key">{{ t.label }}</option>
        </select>
      </label>

      <div class="km-form-grid">
        <label>Năm <input type="number" v-model.number="form.year" min="1900" max="2100" /></label>
        <label>Tháng <input type="number" v-model.number="form.month" min="1" max="12" /></label>
        <label>Ngày <input type="number" v-model.number="form.day" min="1" max="31" /></label>
        <label>Giờ <input type="number" v-model.number="form.hour" min="0" max="23" /></label>
        <label>Phút <input type="number" v-model.number="form.minute" min="0" max="59" /></label>
        <label>Phương pháp
          <select v-model="form.method">
            <option value="chabu">Phép Sách Bổ (giờ, phổ thông)</option>
            <option value="zhirun">Phép Trí Nhuận (giờ, lịch nhuận)</option>
            <option value="minute">Khắc gia (mười phút một bàn)</option>
            <option value="gpan">Kim Hàm Ngọc Kính (ngày)</option>
          </select>
        </label>
      </div>
      <GioDongHo :sinh="gioNhap" chi-nho />
      <p v-if="form.method === 'minute'" class="km-method-note">
        Cách theo khắc chưa có sách nào trong thư viện để đối chiếu. Bàn lập theo mã nguồn mở kinqimen, bạn xem để tham khảo.
      </p>
      <p class="km-base-rate" data-test="ky-mon-base-rate-note">
        <b>Lưu ý thực chứng (10.000 mốc giờ · 240 tiết khí 1900–2049):</b> sai số tiết khí so với dữ liệu thiên văn
        JPL DE440s trung bình <code>18,72 giây</code> (lớn nhất <code>57,11 giây</code>, <code>100%</code> dưới 1 phút).
        Phép Sách Bổ và Trí Nhuận khác cục ở <code>3.935/10.000</code> (<code>39,35%</code>) mốc giờ
        (<code>649/1.666 = 38,96%</code> quanh Đông/Hạ chí). Tần suất xuất hiện cách cục
        <em>Phi Điểu Trật Huyệt</em> (Thiên Bàn Bính trên Địa Bàn Mậu) là <code>894/10.000</code> (<code>8,94%</code>).
      </p>
      <label class="km-question">Câu hỏi (tuỳ chọn)
        <input type="text" v-model="form.question" placeholder="VD: Khoảnh khắc này phản chiếu điều gì?" />
      </label>
      <div class="km-actions">
        <button type="button" @click="setNow" class="btn-secondary">⏱ Bây giờ</button>
        <button type="button" @click="cast" :disabled="loading" class="btn-primary">
          {{ loading ? "Đang an cục..." : "An cục KMDG" }}
        </button>
      </div>
      <p v-if="error" class="km-error" role="alert">⚠️ {{ error }}</p>
    </section>

    <section v-if="state" class="km-result">
      <div v-if="hasKyMonCopyText" class="km-copy-row">
        <button type="button" class="km-copy-btn" data-test="km-copy-btn" @click="copyKyMonSummary">
          Sao chép tóm tắt bàn Kỳ Môn
        </button>
        <span v-if="copyStatus" class="km-copy-status" role="status" aria-live="polite" data-test="km-copy-status">{{ copyStatus }}</span>
      </div>
      <div v-if="triSuHinhTuong" class="km-dual-imagery" data-test="ky-mon-dual-imagery">
        <div class="km-dual-kicker">Hình ảnh dễ liên tưởng · {{ triSuHinhTuong.nhan }}</div>
        <div class="km-dual-grid">
          <p><strong>Thiên nhiên:</strong> {{ triSuHinhTuong.thien_nhien }}</p>
          <p><strong>Đời sống 2027:</strong> {{ triSuHinhTuong.doi_song_2027 }}</p>
        </div>
        <p class="km-dual-lai"><strong>Cách giữ nhịp:</strong> {{ triSuHinhTuong.cam_lai }}</p>
      </div>
      <!-- 🎯 HERO INSIGHT CARD — Task-oriented analysis -->
      <div v-if="state.task_analysis" class="km-hero">
        <h3 class="km-hero-title">
          🎯 Bàn này nói gì cho việc <span class="km-hero-task">"{{ state.task_analysis.task_label }}"</span>?
        </h3>
        <p v-if="heroMetaParts.length" class="km-hero-meta">
          🕐
          <template v-for="(part, idx) in heroMetaParts" :key="part.kind">
            <template v-if="idx > 0"> · </template>
            <strong v-if="part.kind === 'tietKhi'">{{ part.text }}</strong>
            <template v-else-if="part.kind === 'tuTru'">Tứ trụ <span class="mono">{{ part.text }}</span></template>
            <template v-else>{{ part.text }}</template>
          </template>
        </p>

        <div v-if="state.task_analysis.huong_tot.length" class="km-hero-section km-hero-tot">
          <h4>🟢 3 hướng tốt nhất cho việc này</h4>
          <ol class="km-hero-list">
            <li v-for="(h, i) in state.task_analysis.huong_tot" :key="h.cung">
              <strong>{{ h.cung }} ({{ h.direction }})</strong>
              <span class="km-hero-score">+{{ h.score }}</span>
              <ul class="km-hero-reasons">
                <li v-for="r in h.reasons" :key="r">{{ r }}</li>
              </ul>
            </li>
          </ol>
        </div>

        <div v-if="state.task_analysis.huong_tranh.length" class="km-hero-section km-hero-tranh">
          <h4>🔴 Hướng tránh</h4>
          <ol class="km-hero-list">
            <li v-for="h in state.task_analysis.huong_tranh" :key="h.cung">
              <strong>{{ h.cung }} ({{ h.direction }})</strong>
              <span class="km-hero-score km-hero-score-neg">{{ h.score }}</span>
              <ul class="km-hero-reasons">
                <li v-for="r in h.reasons" :key="r">{{ r }}</li>
              </ul>
            </li>
          </ol>
        </div>

        <div v-if="state.task_analysis.cach_cuc_relevant.length" class="km-hero-section">
          <h4>⚡ Cách cục liên quan việc đang xem</h4>
          <ul class="km-hero-cc-list">
            <li v-for="cc in state.task_analysis.cach_cuc_relevant" :key="cc.name"
                :class="`km-hero-cc-${cc.task_match}`">
              <strong>{{ cc.name }}</strong> ({{ categoryBadge(cc.loai).label.toLowerCase() }})
              — {{ cc.task_match === 'favored' ? '✅ phù hợp' : '⚠️ ngại' }} cho việc
              <em>"{{ state.task_analysis.task_label }}"</em>
            </li>
          </ul>
        </div>

        <p v-if="!state.task_analysis.huong_tot.length && !state.task_analysis.huong_tranh.length"
           class="km-hero-empty">
          ⚊ Khoảnh khắc này không có hướng cát/hung nổi bật cho việc này. Có thể đợi thời, hoặc xem bàn chi tiết để tự luận.
        </p>

        <p class="km-hero-note">
          📜 {{ state.task_analysis.note }}
        </p>
      </div>

      <!-- 🌌 Quan sát chung — chỉ hiển thị khi chưa chọn việc cụ thể -->
      <div v-else class="km-hero km-hero-quan-sat">
        <h3 class="km-hero-title">🌌 Bàn này — Quan sát chung</h3>
        <p v-if="heroMetaParts.length" class="km-hero-meta">
          🕐
          <template v-for="(part, idx) in heroMetaParts" :key="part.kind">
            <template v-if="idx > 0"> · </template>
            <strong v-if="part.kind === 'tietKhi'">{{ part.text }}</strong>
            <template v-else-if="part.kind === 'tuTru'">Tứ trụ <span class="mono">{{ part.text }}</span></template>
            <template v-else>{{ part.text }}</template>
          </template>
        </p>
        <p class="km-hero-empty">
          <em>Chọn "Việc muốn quan sát" ở biểu mẫu phía trên và lập lại quẻ để xem 3 hướng tốt nhất / hướng tránh cho việc cụ thể.</em>
        </p>
      </div>

      <div v-if="state.cach_cuc_detected && state.cach_cuc_detected.length" class="km-cach-cuc">
        <h4>🎯 Cách cục phát hiện ({{ state.cach_cuc_detected.length }})</h4>
        <div v-for="cc in state.cach_cuc_detected" :key="cc.name" class="km-cc-item" :class="`km-cc-${cc.loai.replace(' ', '-')}`">
          <div class="km-cc-header">
            <strong>{{ cc.name }}</strong>
            <span class="km-cc-badge" :class="`km-cc-badge-${cc.loai.replace(' ', '-')}`">{{ categoryBadge(cc.loai).label }}</span>
          </div>
          <p class="km-cc-tom">{{ cc.tom }}</p>
          <p v-if="cc.chi_tiet" class="km-cc-chitiet"><em>{{ formatCachCucDetail(cc.chi_tiet) }}</em></p>
          <p v-if="cc.usage" class="km-cc-usage"><template v-if="cachCucUsagePrefix(cc)"><strong>{{ cachCucUsagePrefix(cc) }}</strong>{{ " " }}</template>{{ cc.usage }}</p>
        </div>
        <p class="km-cc-note">
          <em>Cách cục là các tổ hợp đặc trưng giữa Thiên bàn và Địa bàn theo cổ thư Kỳ Môn.
          Hệ thống hiện tự nhận diện các tổ hợp Thiên – Địa bàn cơ bản để bạn tham khảo.</em>
        </p>
      </div>

      <div class="km-tri-phu" v-if="state.tri_phu_tri_su">
        <h4>Trị Phù – Trị Sử (trục bàn)</h4>
        <div class="km-tri-phu-grid">
          <div><span class="lbl">Trị Phù thiên can:</span> <span class="mono">{{ formatTriPhuCan(state.tri_phu_tri_su.tri_phu_can) }}</span></div>
          <div><span class="lbl">Trị Phù tinh-cung:</span> <span class="mono">{{ formatTinhCung(state.tri_phu_tri_su.tri_phu_tinh_cung) }}</span></div>
          <div><span class="lbl">Trị Sử môn-cung:</span> <span class="mono">{{ formatMonCung(state.tri_phu_tri_su.tri_su_mon_cung) }}</span></div>
        </div>
      </div>

      <div v-if="cast3LayerDrawer" class="km-cast-3layer" data-test="km-cast-3layer-drawer">
        <TruyXuat3LopDrawer
          :tieu-de="cast3LayerDrawer.tieuDe"
          :tom-tat10s="cast3LayerDrawer.tomTat10s"
          :goi-y-hanh-dong="cast3LayerDrawer.goiYHanhDong"
          :nguyen-ly="cast3LayerDrawer.nguyenLy"
          :chi-tiet-nguyen-ly="cast3LayerDrawer.chiTietNguyenLy"
          :nguon-list="cast3LayerDrawer.nguonList"
        />
      </div>

      <details class="km-grid-details" :open="showDetailBan">
        <summary @click.prevent="showDetailBan = !showDetailBan">
          🔍 {{ showDetailBan ? 'Thu gọn' : 'Xem' }} bàn Kỳ Môn 3×3 chi tiết (9 cung + 4 tầng)
        </summary>
        <h3 class="km-grid-title">Bàn Kỳ Môn (Lạc Thư cửu cung)</h3>
        <div class="km-grid">
        <div v-for="cell in cungGrid" :key="cell.cung_vn" class="km-cell" :class="{ 'km-trung': cell.is_trung }">
          <div class="km-cell-header km-cell-clickable"
               :role="wiki?.cung?.[cell.cung_vn] ? 'button' : undefined"
               :tabindex="wiki?.cung?.[cell.cung_vn] ? 0 : undefined"
               @click="openCungParadigm(cell.cung_vn)"
               @keydown.enter.prevent="openCungParadigm(cell.cung_vn)"
               @keydown.space.prevent="openCungParadigm(cell.cung_vn)"
               :title="`Bấm để xem quẻ Kinh Dịch ứng với cung ${cell.cung_vn}`">
            <span class="km-cell-num">{{ cell.lo_thu_num }}</span>
            <span class="km-cell-cung">{{ cell.cung_vn }} {{ cell.cung_zh }}</span>
            <span class="km-cell-dir">{{ cell.direction }}</span>
            <span class="km-cell-info" v-if="wiki?.cung?.[cell.cung_vn]">📖</span>
          </div>
          <div class="km-cell-body">
            <div v-if="cell.than" class="km-row" :class="catHungClass(cell.than.cat_hung)">
              <img v-if="kmIcon('than', cell.than.than_vn)" class="km-row-icon" :src="kmIcon('than', cell.than.than_vn)" :alt="cell.than.than_vn" loading="lazy" decoding="async" />
              <span class="km-row-lbl">Thần</span>
              <span class="km-row-val">{{ cell.than.than_vn }}</span>
              <span class="km-row-cat">{{ cell.than.cat_hung }}</span>
            </div>
            <div v-if="cell.tinh" class="km-row" :class="catHungClass(cell.tinh.cat_hung)">
              <img v-if="kmIcon('tinh', cell.tinh.tinh_vn)" class="km-row-icon" :src="kmIcon('tinh', cell.tinh.tinh_vn)" :alt="cell.tinh.tinh_vn" loading="lazy" decoding="async" />
              <span class="km-row-lbl">Tinh</span>
              <span class="km-row-val">{{ cell.tinh.tinh_vn }}</span>
              <span class="km-row-cat">{{ cell.tinh.cat_hung }}</span>
            </div>
            <div v-if="cell.mon" class="km-row" :class="catHungClass(cell.mon.cat_hung)">
              <img v-if="kmIcon('mon', cell.mon.mon_vn)" class="km-row-icon" :src="kmIcon('mon', cell.mon.mon_vn)" :alt="cell.mon.mon_vn" loading="lazy" decoding="async" />
              <span class="km-row-lbl">Môn</span>
              <span class="km-row-val">{{ cell.mon.mon_vn }}</span>
              <span class="km-row-cat">{{ cell.mon.cat_hung }}</span>
            </div>
            <div v-if="cell.thien_ban?.can_vn" class="km-row km-row-can">
              <span class="km-row-lbl">Thiên</span>
              <span class="km-row-val mono">{{ cell.thien_ban.can_vn }} {{ cell.thien_ban.can_zh }}</span>
              <span class="km-row-tag" v-if="cell.thien_ban.is_tam_ky">tam kỳ</span>
              <span class="km-row-tag" v-else-if="cell.thien_ban.is_luc_nghi">lục nghi</span>
            </div>
            <div v-if="cell.dia_ban?.can_vn" class="km-row km-row-can">
              <span class="km-row-lbl">Địa</span>
              <span class="km-row-val mono">{{ cell.dia_ban.can_vn }} {{ cell.dia_ban.can_zh }}</span>
              <span class="km-row-tag" v-if="cell.dia_ban.is_tam_ky">tam kỳ</span>
              <span class="km-row-tag" v-else-if="cell.dia_ban.is_luc_nghi">lục nghi</span>
            </div>
          </div>
        </div>
      </div>

      </details>

      <p class="km-paradigm-note">
        <strong>Lời nhắc:</strong> {{ state.paradigm_note }}
      </p>
    </section>

    <!-- Cung paradigm modal — show on click cung header -->
    <div v-if="selectedCung" class="km-modal-overlay" @click="closeCungParadigm">
      <div
        ref="kmModalRef"
        class="km-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="km-cung-modal-title"
        @click.stop
      >
        <button ref="kmModalCloseRef" type="button" class="km-modal-close" @click="closeCungParadigm" aria-label="Đóng">✕</button>
        <header class="km-modal-header">
          <h3 id="km-cung-modal-title">Cung {{ selectedCung.name }} <span class="km-modal-zh">{{ selectedCung.zh }}</span></h3>
          <div class="km-modal-meta">
            <span>{{ selectedCung.direction }}</span>
            <span class="km-dot">·</span>
            <span>{{ selectedCung.ngu_hanh }}</span>
            <span v-if="selectedCung.que_id" class="km-dot">·</span>
            <span v-if="selectedCung.que_id" class="km-que-link">
              Quẻ {{ selectedCung.que_id }} — {{ selectedCung.que_name }}
            </span>
          </div>
        </header>

        <section v-if="selectedCung.loi_kinh" class="km-modal-section">
          <h4>Lời Kinh</h4>
          <p class="km-modal-zh-text">{{ selectedCung.loi_kinh }}</p>
          <p class="km-modal-vn">{{ selectedCung.loi_kinh_vn }}</p>
        </section>

        <section v-if="selectedCung.tam_phap_cot" class="km-modal-section">
          <h4>Tâm pháp cốt</h4>
          <p>{{ selectedCung.tam_phap_cot }}</p>
        </section>

        <section v-if="selectedCung.insight_for_kmdg" class="km-modal-section km-modal-insight">
          <h4>⊞ Áp dụng vào bàn Kỳ Môn</h4>
          <p>{{ selectedCung.insight_for_kmdg }}</p>
        </section>

        <section class="km-modal-section km-modal-desc">
          <h4>Tính cơ bản</h4>
          <p>{{ selectedCung.desc }}</p>
        </section>

        <footer class="km-modal-footer">
          <em>Đối chiếu quẻ Kinh Dịch: {{ selectedCung.kinh_dich_que }}</em>
        </footer>
      </div>
    </div>

    <section v-else class="km-intro">
      <h3>Giới thiệu trường phái</h3>
      <p>
        <strong>Kỳ Môn Độn Giáp</strong> là môn cổ thuật phức tạp nhất Đông phương,
        cùng với <em>Thái Ất</em> và <em>Lục Nhâm</em> tạo thành <strong>tam đại cổ bốc</strong> Trung Hoa.
      </p>
      <p>
        Bàn Kỳ Môn = bản đồ năng lượng thời-không tại 1 thời điểm cụ thể, gồm:
      </p>
      <ul>
        <li><strong>9 cung Lạc Thư</strong> — vị trí không gian (Bắc/Đông/...) — <em>bấm vào từng cung trong bàn để xem quẻ Kinh Dịch tương ứng</em></li>
        <li><strong>8 môn</strong> (Hưu/Sinh/Thương/Đỗ/Cảnh/Tử/Kinh/Khai) — cánh cửa hành động</li>
        <li><strong>9 tinh</strong> (Thiên Bồng/Nhậm/Xung/Phụ/Cầm/Tâm/Trụ/Anh/Nhuế) — loại khí</li>
        <li><strong>8 thần</strong> (Trị Phù/Đằng Xà/Thái Âm/Lục Hợp/Câu Trần/Chu Tước/Cửu Địa/Cửu Thiên) — thái độ vũ trụ</li>
        <li><strong>Thiên bàn + Địa bàn</strong> — 10 thiên can (3 kỳ + 6 nghi + Giáp ẩn)</li>
      </ul>

      <div v-if="wiki?.source_book" class="km-source-card">
        <h4>📚 Tài liệu đối chiếu</h4>
        <p>
          <strong>{{ wiki.source_book.title }}</strong> — {{ wiki.source_book.author }}<template v-if="wiki.source_book.publisher">, {{ wiki.source_book.publisher }}</template><template v-if="wiki.source_book.pages">. {{ wiki.source_book.pages }} trang</template>.
          <span class="km-source-note">{{ wiki.source_book.restoration_status }}</span>
        </p>
        <p class="km-source-paradigm">
          <em>{{ wiki.source_book.goc_nhin_dong_dieu }}</em>
        </p>
      </div>

      <div v-if="wiki?.he_kmdg" class="km-he-card">
        <h4>🌀 Hai hệ KMDG</h4>
        <div class="km-he-grid">
          <div v-for="(info, name) in wiki.he_kmdg" :key="name" class="km-he-item">
            <h5>{{ name }}</h5>
            <p>{{ info.desc }}</p>
            <p class="km-he-note"><em>{{ info.popularity }}</em></p>
          </div>
        </div>
      </div>

      <div v-if="wiki?.tam_ky_luc_nghi" class="km-tklm-card">
        <h4>🔑 Tam Kỳ + Lục Nghi (9 thiên can KMDG, ẩn Giáp)</h4>
        <p class="km-tklm-overview">{{ wiki.tam_ky_luc_nghi.overview }}</p>
        <div class="km-tklm-grid">
          <div class="km-tklm-block">
            <h5>3 Kỳ — 3 thiên thể sáng</h5>
            <ul>
              <li v-for="(info, name) in wiki.tam_ky_luc_nghi.tam_ky" :key="name">
                <strong>{{ name }}</strong> = {{ info.can }} ({{ info.thien_the }}, {{ info.ngu_hanh }})
              </li>
            </ul>
          </div>
          <div class="km-tklm-block">
            <h5>6 Nghi — ẩn 6 Giáp</h5>
            <ul>
              <li v-for="(detail, name) in wiki.tam_ky_luc_nghi.luc_nghi" :key="name">
                <strong>{{ name }}</strong> — {{ detail }}
              </li>
            </ul>
          </div>
        </div>
        <p class="km-tklm-insight"><em>💡 {{ wiki.tam_ky_luc_nghi.insight }}</em></p>
      </div>

      <details v-if="wiki?.cuu_tinh_two_naming" class="km-cuutinh-details">
        <summary>⭐ Cửu tinh — 2 hệ tên gọi (Số+Màu / Tên cổ)</summary>
        <p class="km-overview">{{ wiki.cuu_tinh_two_naming.overview }}</p>
        <ul class="km-cuutinh-list">
          <li v-for="(name, key) in wiki.cuu_tinh_two_naming.mapping" :key="key">
            <strong>{{ key }}</strong> ↔ {{ name }}
          </li>
        </ul>
        <p class="km-overview"><em>{{ wiki.cuu_tinh_two_naming.cross_school }}</em></p>
      </details>

      <p class="km-intro-cta">
        Nhập thời gian phía trên + bấm <em>An cục KMDG</em> để xem bàn đầu tiên.
      </p>
    </section>

    <div class="km-pdf-box" aria-label="Ấn phẩm PDF thực chứng Thiết Bản và Kỳ Môn">
      <span class="km-pdf-note">Ấn phẩm nghiên cứu mở (4 chuyên khảo · 10 trang A4):</span>
      <a
        class="km-pdf-link"
        href="/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Thiết Bản &amp; Kỳ Môn Thực Chứng v1.0</a>
    </div>
  </div>
</template>

<style scoped>
.ky-mon-panel { width: 100%; min-width: 0; box-sizing: border-box; max-width: 1200px; margin: 0 auto; padding: 16px; color: var(--read-text); overflow-wrap: break-word; }
.km-header h2 { margin: 0; font-size: 1.6rem; font-family: var(--font-display); color: var(--read-heading); }
.km-subtitle { margin: 8px 0 4px; color: var(--read-text-soft); line-height: 1.5; }
.km-attrib { display: block; margin-top: 4px; font-size: 0.8rem; color: var(--read-text-dim); font-style: normal; }
.km-paradigm { margin: 4px 0 16px; font-size: 0.9rem; color: var(--read-text-dim); line-height: 1.5; }

.km-art-hero {
  display: grid;
  grid-template-columns: minmax(180px, 280px) 1fr;
  gap: 18px;
  align-items: center;
  margin: 14px 0 16px;
  padding: 14px;
  background: var(--read-surface);
  border: 1px solid var(--read-border-strong);
  border-radius: 10px;
  box-shadow: var(--read-shadow-card);
  overflow: hidden;
}
.km-art-hero img {
  width: 100%;
  aspect-ratio: 1;
  object-fit: cover;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  box-shadow: var(--read-shadow-card);
}
.km-art-copy { max-width: 680px; }
.km-art-kicker {
  display: block;
  margin-bottom: 6px;
  color: var(--read-text-dim);
  font-size: 0.78rem;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.km-art-copy h3 { margin: 0 0 6px; color: var(--read-han); font-family: var(--font-display); font-size: 1.25rem; }
.km-art-copy p { margin: 0; color: var(--read-text-soft); line-height: 1.55; font-size: 0.92rem; }

/* Source book + he KMDG cards in intro */
.km-source-card, .km-he-card {
  margin-top: 18px; padding: 14px 16px;
  background: var(--read-cite-bg); border-radius: 8px;
  border-left: 3px solid var(--read-rule);
}
.km-source-card h4, .km-he-card h4 {
  margin: 0 0 8px; color: var(--read-han); font-size: 1rem;
}
.km-source-note {
  display: inline-block; margin-left: 6px; padding: 2px 8px;
  background: var(--read-overlay-hover); border-radius: 10px;
  font-size: 0.75rem; color: var(--read-text-soft);
}
.km-source-paradigm { margin-top: 8px; font-size: 0.85rem; color: var(--read-text-soft); }
.km-he-grid {
  display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
  margin-top: 8px;
}
.km-he-item { padding: 10px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 6px; }
.km-he-item h5 { margin: 0 0 4px; color: var(--read-han); font-size: 0.9rem; }
.km-he-item p { margin: 4px 0; font-size: 0.82rem; line-height: 1.5; color: var(--read-text-soft); }
.km-he-note { color: var(--read-text-dim); }
.km-intro-cta { margin-top: 16px; font-size: 0.95rem; color: var(--read-han); }

/* Tam Kỳ Lục Nghi card */
.km-tklm-card {
  margin-top: 18px; padding: 14px 16px;
  background: var(--read-cite-bg); border-radius: 8px;
  border-left: 3px solid var(--read-rule);
}
.km-tklm-card h4 { margin: 0 0 8px; color: var(--read-han); font-size: 1rem; }
.km-tklm-overview { margin: 0 0 12px; font-size: 0.88rem; color: var(--read-text-soft); }
.km-tklm-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.km-tklm-block { padding: 10px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 6px; }
.km-tklm-block h5 { margin: 0 0 6px; color: var(--read-han); font-size: 0.88rem; }
.km-tklm-block ul { margin: 0; padding-left: 18px; font-size: 0.82rem; color: var(--read-text-soft); line-height: 1.6; }
.km-tklm-insight {
  margin-top: 10px; padding: 8px 12px;
  background: var(--read-overlay-subtle); border-left: 2px solid var(--read-rule); border-radius: 4px;
  font-size: 0.85rem; color: var(--read-han);
}

/* Cửu tinh collapsible */
.km-cuutinh-details {
  margin-top: 14px; padding: 10px 14px;
  background: var(--read-bg-soft); border-radius: 6px;
  border: 1px solid var(--read-border);
}
.km-cuutinh-details summary {
  cursor: pointer; color: var(--read-han); font-weight: 600;
  font-size: 0.95rem; padding: 4px 0;
}
.km-cuutinh-details[open] summary { margin-bottom: 8px; }
.km-cuutinh-list { margin: 8px 0 0; padding-left: 18px; font-size: 0.82rem; color: var(--read-text-soft); line-height: 1.7; }
.km-overview { font-size: 0.85rem; color: var(--read-text-dim); margin: 6px 0; }

@media (max-width: 768px) {
  .km-art-hero { grid-template-columns: 96px 1fr; gap: 12px; padding: 12px; }
  .km-art-copy h3 { font-size: 1.05rem; }
  .km-art-copy p { font-size: 0.82rem; }
  .km-he-grid, .km-tklm-grid { grid-template-columns: 1fr; }
}

/* Paradigm banner (top, always visible) */
.km-paradigm-banner {
  margin: 12px 0 16px; padding: 12px 16px;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border); border-left: 4px solid var(--read-vermilion);
  border-radius: 6px; font-size: 0.88rem; color: var(--read-text-soft); line-height: 1.5;
}
.km-paradigm-banner strong { color: var(--read-heading); }
.km-paradigm-banner em { color: var(--read-han); font-style: italic; }

/* Personal Reading section — Luận lá số sinh theo cổ thư */
.km-personal {
  background: var(--read-surface);
  border: 1px solid var(--read-border-strong); border-radius: 10px;
  padding: 20px; margin-bottom: 16px; box-shadow: var(--read-shadow-card);
}
.km-personal-header h3 { margin: 0 0 6px; color: var(--read-han); font-family: var(--font-display); font-size: 1.25rem; }
.km-personal-sub { margin: 0 0 12px; font-size: 0.9rem; color: var(--read-text-soft); line-height: 1.5; }
.km-personal-btn { background: var(--read-btn-bg) !important; color: var(--read-btn-fg) !important; font-size: 1rem !important; }
.km-personal-result { margin-top: 16px; padding-top: 16px; border-top: 1px dashed var(--read-border-strong); }
.km-personal-meta {
  display: flex; flex-wrap: wrap; gap: 16px;
  padding: 10px 12px; background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 6px;
  margin-bottom: 16px; font-size: 0.88rem; color: var(--read-text);
}
.km-personal-meta .lbl { color: var(--read-text-dim); margin-right: 4px; }
.km-personal-count { font-size: 1.05rem; color: var(--read-text); margin: 0 0 14px; }
.km-personal-count strong { color: var(--read-han); }
.km-insight {
  background: var(--read-bg-soft); border: 1px solid var(--read-border); border-left: 4px solid var(--read-rule);
  border-radius: 8px; padding: 16px; margin-bottom: 14px;
}
.km-insight-header { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 8px; }
.km-insight-num {
  width: 24px; height: 24px; border-radius: 50%;
  background: var(--read-vermilion); color: #fff;
  display: grid; place-items: center; font-weight: 700; font-size: 0.85rem;
  flex-shrink: 0;
}
.km-insight-title { margin: 0; color: var(--read-heading); font-size: 1.02rem; flex: 1; }
.km-insight-badge {
  font-size: 0.72rem; padding: 3px 9px; border-radius: 10px;
  font-weight: 600; letter-spacing: 0.01em;
}
.km-insight-cung {
  font-size: 0.85rem; color: var(--read-text-dim); margin: 4px 0 10px;
  padding: 4px 10px; background: var(--read-cite-bg); border-radius: 4px;
  display: inline-block;
}
.km-insight-elements {
  display: flex; flex-wrap: wrap; gap: 6px 14px;
  padding: 8px 10px; background: var(--read-overlay-subtle); border-radius: 4px;
  margin: 8px 0;
}
.km-insight-el { font-size: 0.82rem; color: var(--read-text-soft); }
.km-insight-el .lbl { color: var(--read-text-faint); }
.km-insight-quote {
  margin: 12px 0; padding: 10px 14px;
  background: var(--read-cite-bg); border-left: 3px solid var(--read-rule);
  border-radius: 4px; font-size: 0.88rem; color: var(--read-text-soft);
}
.km-insight-quote strong { color: var(--read-han); display: block; margin-bottom: 4px; }
.km-insight-quote p { margin: 0; font-style: italic; line-height: 1.6; }
.km-insight-paradigm, .km-insight-life {
  margin: 10px 0; padding: 10px 14px; border-radius: 4px;
  background: var(--read-surface); border: 1px solid var(--read-border); font-size: 0.9rem; line-height: 1.6;
}
.km-insight-paradigm strong { color: var(--read-jade-soft); display: block; margin-bottom: 4px; }
.km-insight-life { background: var(--read-note-bg); border-color: var(--read-border); }
.km-insight-life strong { color: var(--read-green); display: block; margin-bottom: 4px; }
.km-insight-paradigm p, .km-insight-life p { margin: 0; color: var(--read-text-soft); }
.km-personal-footer { margin-top: 18px; padding: 10px; background: var(--read-cite-bg); border-radius: 4px; font-size: 0.82rem; color: var(--read-text-dim); text-align: center; }

/* Task dropdown — prominent */
.km-task-label { display: flex; flex-direction: column; margin-bottom: 14px; }
.km-task-prompt { font-size: 0.95rem; color: var(--read-han); font-weight: 600; margin-bottom: 4px; }
.km-task-select {
  padding: 10px 12px; background: var(--read-bg-soft); color: var(--read-text);
  border: 2px solid var(--read-rule); border-radius: 6px; font-size: 1rem;
  cursor: pointer;
}
.km-task-select:focus { outline: none; border-color: var(--read-han); }

.km-form { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 8px; padding: 16px; margin-bottom: 16px; box-shadow: var(--read-shadow-card); }
.km-form h3 { margin: 0 0 12px; color: var(--read-han); font-family: var(--font-display); font-size: 1.1rem; }
.km-form-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(120px, 1fr)); gap: 12px; }
.km-method-note { margin: 10px 0 0; color: var(--read-text-dim); font-size: 0.95rem; line-height: 1.6; }
.km-base-rate {
  margin: 10px 0 0;
  padding: 8px 10px;
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  color: var(--read-text-soft);
  font-size: 0.82rem;
  line-height: 1.48;
}
.km-base-rate code { font-family: inherit; font-weight: 600; color: var(--read-text); }
.km-form-grid label { min-width: 0; display: flex; flex-direction: column; font-size: 0.85rem; color: var(--read-text-dim); }
.km-form-grid input, .km-form-grid select { width: 100%; min-width: 0; box-sizing: border-box; margin-top: 4px; padding: 6px 8px; background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-text); border-radius: 4px; }
.km-question { display: flex; flex-direction: column; margin-top: 12px; font-size: 0.85rem; color: var(--read-text-dim); }
.km-question input { margin-top: 4px; padding: 6px 8px; background: var(--read-bg-soft); border: 1px solid var(--read-border); color: var(--read-text); border-radius: 4px; }
.km-actions { display: flex; gap: 8px; margin-top: 16px; }
.btn-primary { background: var(--read-btn-bg); color: var(--read-btn-fg); border: none; padding: 8px 16px; border-radius: 4px; font-weight: 600; cursor: pointer; }
.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }
.btn-secondary { background: transparent; color: var(--read-text-dim); border: 1px solid var(--read-border-strong); padding: 8px 16px; border-radius: 4px; cursor: pointer; }
.btn-secondary:hover { background: var(--read-overlay-hover); color: var(--read-text); }
.km-error { color: var(--read-vermilion-text); margin-top: 12px; }

.km-result { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 8px; padding: 16px; box-shadow: var(--read-shadow-card); }

/* Hero insight card — task-oriented */
.km-hero {
  background: var(--read-bg-soft);
  border: 2px solid var(--read-rule); border-radius: 10px;
  padding: 20px; margin-bottom: 18px;
  box-shadow: var(--read-shadow-card);
}
.km-hero-title { margin: 0 0 8px; color: var(--read-han); font-family: var(--font-display); font-size: 1.3rem; }
.km-hero-task { color: var(--read-heading); font-style: italic; }
.km-hero-meta { margin: 0 0 16px; font-size: 0.88rem; color: var(--read-text-dim); }
.km-hero-meta strong { color: var(--read-han); }
.km-hero-section { margin-top: 16px; padding: 12px 14px; background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 8px; }
.km-hero-section h4 { margin: 0 0 10px; font-size: 0.95rem; }
.km-hero-tot { border-left: 4px solid var(--read-jade); }
.km-hero-tot h4 { color: var(--read-green); }
.km-hero-tranh { border-left: 4px solid var(--read-vermilion); }
.km-hero-tranh h4 { color: var(--read-vermilion-text); }
.km-hero-list { margin: 0; padding-left: 22px; }
.km-hero-list > li { margin-bottom: 10px; }
.km-hero-list > li strong { color: var(--read-heading); font-size: 1rem; }
.km-hero-score {
  display: inline-block; margin-left: 8px;
  font-size: 0.75rem; padding: 2px 8px; border-radius: 10px;
  background: var(--read-note-bg); color: var(--read-green);
}
.km-hero-score-neg { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.km-hero-reasons { margin: 4px 0 0; padding-left: 18px; font-size: 0.82rem; color: var(--read-text-soft); line-height: 1.5; }
.km-hero-cc-list { list-style: none; padding: 0; margin: 0; }
.km-hero-cc-list li { padding: 6px 10px; margin-bottom: 4px; border-radius: 4px; font-size: 0.88rem; }
.km-hero-cc-favored { background: var(--read-note-bg); color: var(--read-text-soft); }
.km-hero-cc-avoid { background: var(--read-vermilion-soft); color: var(--read-text-soft); }
.km-hero-empty { font-style: italic; color: var(--read-text-dim); font-size: 0.88rem; }
.km-copy-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-bottom: 10px; }
.km-copy-btn {
  min-height: 36px;
  padding: 0.35rem 0.85rem;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  font: inherit;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.km-copy-btn:hover { background: var(--read-cite-bg); border-color: var(--read-border-strong, var(--read-border)); }
.km-copy-status { font-size: 0.82rem; color: var(--read-text-dim); }
.km-dual-imagery {
  margin: 0 0 14px;
  padding: 12px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.km-dual-kicker {
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
  margin-bottom: 6px;
}
.km-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 8px 16px;
}
.km-dual-imagery p {
  margin: 0;
  font-size: 0.88rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.km-dual-imagery .km-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.km-hero-note {
  margin-top: 14px; padding: 10px 12px;
  background: var(--read-cite-bg); border-radius: 6px;
  font-size: 0.85rem; color: var(--read-text-soft); font-style: italic;
}
.km-hero-quan-sat { border-color: var(--read-border-strong); }
.km-hero-quan-sat .km-hero-title { color: var(--read-text-soft); }

/* Bàn 3x3 Lạc Thư Cửu Cung grid wrapped in details (collapsed default) */
.km-grid-details {
  margin: 16px 0 0;
  background: var(--read-bg-soft); border: 1px solid var(--read-border-strong); border-radius: 8px;
}
.km-grid-details summary {
  cursor: pointer; padding: 14px 18px;
  color: var(--read-han); font-weight: 600; font-size: 0.95rem;
  user-select: none;
}
.km-grid-details summary:hover { background: var(--read-overlay-hover); }
.km-grid-details[open] summary { border-bottom: 1px solid var(--read-border); }
.km-grid-details > h3, .km-grid-details > .km-grid { padding: 0 18px; }
.km-grid-details > h3 { margin-top: 12px; }
.km-grid-details > .km-grid { padding-bottom: 18px; }
.km-info-bar { display: flex; flex-wrap: wrap; gap: 16px; padding: 12px; background: var(--read-bg-soft); border-radius: 6px; margin-bottom: 16px; }
.km-info-item { display: flex; flex-direction: column; gap: 2px; }
.km-info-label { font-size: 0.75rem; color: var(--read-text-faint); text-transform: uppercase; letter-spacing: 0.05em; }
.km-info-value { font-size: 0.95rem; color: var(--read-text); }
.mono { font-family: "JetBrains Mono", "SF Mono", monospace; }

.km-cach-cuc { background: var(--read-bg-soft); padding: 14px 16px; border-radius: 8px; margin-bottom: 16px; border-left: 4px solid var(--read-rule); }
.km-cach-cuc h4 { margin: 0 0 10px; color: var(--read-han); font-size: 1rem; }
.km-cc-item { padding: 10px 12px; background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 6px; margin-bottom: 8px; }
.km-cc-item.km-cc-đại-cát { border-left: 3px solid var(--read-green); }
.km-cc-item.km-cc-cát { border-left: 3px solid var(--read-jade); }
.km-cc-item.km-cc-hung { border-left: 3px solid var(--read-vermilion-text); }
.km-cc-item.km-cc-đại-hung { border-left: 3px solid var(--read-red); }
.km-cc-header { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 6px; }
.km-cc-header strong { color: var(--read-heading); font-size: 0.95rem; }
.km-cc-badge { font-size: 0.7rem; padding: 2px 8px; border-radius: 10px; }
.km-cc-badge-đại-cát { background: var(--read-note-bg); color: var(--read-green); }
.km-cc-badge-cát { background: var(--read-note-bg); color: var(--read-jade-soft); }
.km-cc-badge-hung { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.km-cc-badge-đại-hung { background: var(--read-vermilion-soft); color: var(--read-red); }
.km-cc-tom { margin: 4px 0; font-size: 0.88rem; color: var(--read-text-soft); }
.km-cc-chitiet { margin: 4px 0; font-size: 0.78rem; color: var(--read-text-dim); }
.km-cc-usage { margin: 4px 0; font-size: 0.82rem; color: var(--read-text-soft); }
.km-cc-usage strong { color: var(--read-han); }
.km-cc-note { margin-top: 10px; font-size: 0.75rem; color: var(--read-text-faint); }

.km-tri-phu { background: var(--read-bg-soft); padding: 12px; border-radius: 6px; margin-bottom: 16px; border-left: 3px solid var(--read-rule); }
.km-tri-phu h4 { margin: 0 0 8px; color: var(--read-han); font-size: 0.95rem; }
.km-tri-phu-grid { display: flex; flex-direction: column; gap: 4px; font-size: 0.85rem; color: var(--read-text); }
.km-tri-phu-grid .lbl { color: var(--read-text-dim); margin-right: 8px; }

.km-grid-title { color: var(--read-han); font-family: var(--font-display); margin: 16px 0 8px; }
.km-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; }
.km-cell { background: var(--read-surface); border: 1px solid var(--read-border-strong); border-radius: 6px; padding: 8px; min-height: 180px; display: flex; flex-direction: column; box-shadow: var(--read-shadow-card); }
.km-cell.km-trung { background: var(--read-surface-elevated); border-color: var(--read-rule); border-style: dashed; }
.km-cell-header { display: flex; justify-content: space-between; align-items: center; font-size: 0.8rem; padding-bottom: 6px; border-bottom: 1px solid var(--read-border); margin-bottom: 6px; }
.km-cell-num { background: var(--read-vermilion); color: #fff; width: 20px; height: 20px; border-radius: 50%; display: grid; place-items: center; font-weight: 700; font-size: 0.75rem; font-variant-numeric: tabular-nums; }
.km-cell-cung { font-weight: 600; color: var(--read-heading); }
.km-cell-dir { color: var(--read-text-faint); font-size: 0.7rem; }
.km-cell-body { display: flex; flex-direction: column; gap: 3px; font-size: 0.8rem; flex: 1; }
.km-row { display: grid; grid-template-columns: 28px 38px 1fr auto; gap: 5px; align-items: center; padding: 3px 5px; border-radius: 4px; min-height: 34px; }
.km-row-icon {
  width: 26px;
  height: 26px;
  object-fit: cover;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-art-mat);
}
.km-row-lbl { color: var(--read-text-soft); font-size: 0.7rem; }
.km-row-val { color: var(--read-text); }
.km-row-cat { font-size: 0.65rem; color: var(--read-text-dim); }
.km-row-tag { font-size: 0.6rem; padding: 1px 4px; border-radius: 2px; background: var(--read-btn-bg); color: var(--read-btn-fg); }
.km-row-can { grid-template-columns: auto minmax(0, 1fr) auto; background: var(--read-cite-bg); }

.ch-dai-cat { background: var(--read-note-bg); }
.ch-cat { background: var(--read-overlay-subtle); }
.ch-trung { background: var(--read-bg-soft); }
.ch-hung { background: var(--read-vermilion-soft); }
.ch-dai-hung { background: var(--read-vermilion-soft); border: 1px solid var(--read-border); }

.km-paradigm-note { margin-top: 16px; padding: 12px; background: var(--read-cite-bg); border-left: 3px solid var(--read-rule); border-radius: 4px; font-size: 0.85rem; color: var(--read-text-soft); font-style: italic; }

.km-intro { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 8px; padding: 16px; color: var(--read-text-soft); box-shadow: var(--read-shadow-card); }
.km-intro h3 { color: var(--read-han); font-family: var(--font-display); margin: 0 0 12px; }
.km-intro p { margin: 8px 0; }
.km-intro ul { margin: 8px 0; padding-left: 20px; }
.km-intro li { margin: 4px 0; }

@media (max-width: 768px) {
  .km-grid { grid-template-columns: 1fr; }
  .km-cell { min-height: auto; }
}

/* Cung header clickable affordance */
.km-cell-clickable { cursor: pointer; transition: background-color 0.15s var(--ease-out-quart); }
.km-cell-clickable:hover { background: var(--read-overlay-hover); border-radius: 4px; }
.km-cell-info { font-size: 0.7rem; opacity: 0.7; margin-left: 4px; }

/* Cung paradigm modal */
.km-modal-overlay {
  position: fixed; inset: 0; background: rgba(14, 11, 9, 0.72); z-index: 1000;
  display: grid; place-items: center; padding: 16px; backdrop-filter: blur(4px);
}
.km-modal {
  background: var(--read-surface-elevated); border: 1px solid var(--read-rule); border-radius: 12px;
  max-width: 640px; width: 100%; max-height: 85vh; overflow-y: auto;
  padding: 24px; position: relative; color: var(--read-text);
  box-shadow: var(--read-shadow-card);
}
.km-modal-close {
  position: absolute; top: 12px; right: 12px;
  background: transparent; border: 1px solid var(--read-border-strong); color: var(--read-text-soft);
  width: 30px; height: 30px; border-radius: 50%; cursor: pointer;
  font-size: 0.9rem; display: grid; place-items: center;
}
.km-modal-close:hover { background: var(--read-overlay-hover); color: var(--read-heading); }
.km-modal-header h3 { margin: 0; color: var(--read-han); font-family: var(--font-display); font-size: 1.4rem; }
.km-modal-zh { font-size: 1.1rem; color: var(--read-han); opacity: 0.85; margin-left: 8px; }
.km-modal-meta {
  margin-top: 4px; display: flex; flex-wrap: wrap; gap: 4px;
  font-size: 0.85rem; color: var(--read-text-dim);
}
.km-dot { opacity: 0.5; }
.km-que-link { color: var(--read-han); font-weight: 500; }
.km-modal-section { margin-top: 18px; }
.km-modal-section h4 {
  margin: 0 0 6px; color: var(--read-han); font-size: 0.95rem;
  text-transform: uppercase; letter-spacing: 0.05em;
}
.km-modal-section p { margin: 0; line-height: 1.6; color: var(--read-text-soft); }
.km-modal-zh-text {
  font-family: "Noto Serif TC", "STSong", serif;
  font-size: 1.05rem; color: var(--read-han); font-style: italic;
  background: var(--read-bg-soft); padding: 10px 14px; border-radius: 6px;
  border-left: 3px solid var(--read-rule);
}
.km-modal-vn { margin-top: 8px; font-size: 0.9rem; color: var(--read-text-soft); }
.km-modal-insight {
  background: var(--read-cite-bg); padding: 12px 14px;
  border-radius: 6px; border-left: 3px solid var(--read-rule);
}
.km-modal-desc { color: var(--read-text-dim); font-size: 0.85rem; }
.km-modal-footer {
  margin-top: 20px; padding-top: 12px; border-top: 1px solid var(--read-border);
  font-size: 0.75rem; color: var(--read-text-faint);
}

@media (max-width: 768px) {
  .km-modal { padding: 16px; max-height: 92vh; }
  .km-modal-header h3 { font-size: 1.2rem; }
}
.km-3layer-wrap {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 16px;
}
.km-3layer-t1 {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border-strong);
  border-left: 4px solid var(--read-rule);
  border-radius: 8px;
  padding: 14px 16px;
}
.km-3layer-header { margin-bottom: 8px; }
.km-3layer-kicker {
  display: inline-block;
  margin-bottom: 4px;
  font-size: 0.72rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-text-dim);
}
.km-3layer-title { margin: 0; font-size: 1.05rem; color: var(--read-han); }
.km-3layer-summary { margin: 0 0 10px; font-size: 0.92rem; line-height: 1.55; color: var(--read-text); }
.km-3layer-dl { display: flex; flex-direction: column; gap: 6px; margin: 0; }
.km-3layer-row { display: grid; grid-template-columns: minmax(120px, 165px) 1fr; gap: 4px 12px; font-size: 0.88rem; line-height: 1.5; }
.km-3layer-row dt { font-weight: 600; color: var(--read-text-dim); }
.km-3layer-row dd { margin: 0; color: var(--read-text-soft); }
.km-3layer-block { margin-top: 10px; }
.km-3layer-block h5, .km-3layer-col h5 { margin: 0 0 6px; font-size: 0.85rem; color: var(--read-heading); }
.km-3layer-list { margin: 0; padding-left: 18px; font-size: 0.86rem; line-height: 1.5; color: var(--read-text-soft); }
.km-3layer-list li { margin-bottom: 4px; }
.km-3layer-flag {
  display: inline-block;
  margin-left: 6px;
  padding: 1px 7px;
  border-radius: 10px;
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-size: 0.72rem;
  font-weight: 600;
}
.km-3layer-buffer {
  margin: 10px 0 0;
  padding: 8px 12px;
  border-radius: 6px;
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-rule);
  font-size: 0.86rem;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.km-3layer-cols {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 10px;
  margin-top: 10px;
}
.km-3layer-col {
  padding: 10px 12px;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
}
.km-3layer-col-do { border-left: 3px solid var(--read-jade); }
.km-3layer-col-slow { border-left: 3px solid var(--read-rule); }
.km-3layer-oneliner {
  margin: 10px 0 0;
  padding: 8px 12px;
  border-radius: 6px;
  background: var(--read-note-bg);
  font-size: 0.88rem;
  line-height: 1.5;
  color: var(--read-text);
}
.km-3layer-note { margin: 8px 0 0; font-size: 0.8rem; line-height: 1.5; color: var(--read-text-dim); font-style: italic; }
.km-3layer-details {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
}
.km-3layer-details summary {
  cursor: pointer;
  padding: 10px 14px;
  font-size: 0.9rem;
  font-weight: 600;
  color: var(--read-han);
}
.km-3layer-details summary:hover { background: var(--read-overlay-hover); }
.km-3layer-details[open] summary { border-bottom: 1px solid var(--read-border); }
.km-3layer-details-body { padding: 10px 14px; font-size: 0.86rem; line-height: 1.5; color: var(--read-text-soft); }
.km-3layer-details-body p { margin: 0 0 6px; }
@media (max-width: 640px) {
  .km-3layer-row { grid-template-columns: 1fr; gap: 2px; }
}
.km-pdf-box {
  margin-top: 14px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.km-pdf-note { color: var(--read-text-dim); font-size: 0.82rem; }
.km-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.km-cast-3layer,
.km-personal-3layer {
  margin-top: 14px;
}
</style>
