<script setup>
/**
 * Gieo quẻ Mai Hoa và đọc theo thứ tự sách dặn (占卜总诀): lời Kinh, Thể và Dụng, điều nghe thấy, dáng người lúc hỏi. ADR-0044.
 * Mọi câu cổ thư do máy chủ trả về từ bảng câu sách (engine/yi_wiki/mai_hoa_sach.py); thẻ hình ảnh dễ liên tưởng hiện đại 2027 nạp tất định từ `batQuaiHinhTuong.js` (decisions/0054).
 */
import { ref, computed, watch, nextTick } from "vue";
import HexagramSvg from "./diagrams/HexagramSvg.vue";
import CauMaiHoa from "./CauMaiHoa.vue";
import TruyXuat3LopDrawer from "../TruyXuat3LopDrawer.vue";
import { saveCasting, activePerson } from "../../stores/userDataStore.js";
import { authReady, isAuthenticated, isOwner } from "../../stores/authStore.js";
import { loiDeHieu } from "../../lib/loiDeHieu.js";
import { layHinhTuongQuai } from "../../lib/batQuaiHinhTuong.js";

// Khách chọn giờ đồng hồ (dương lịch), máy chủ đổi sang âm lịch rồi gieo: sách tính năm, tháng, ngày theo âm lịch.
function gioLucNay() {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60_000).toISOString().slice(0, 16);
}
const TU_THE = [["nằm", "Đang nằm"], ["ngồi", "Đang ngồi"], ["đứng", "Đang đứng"], ["đi", "Đang đi"], ["chạy", "Đang chạy"]];
const TEN_TUONG = { nhan_vat: "Người", tinh_vat: "Đồ vật", dong_vat: "Con vật", dia_ly: "Nơi chốn", than_the: "Thân thể", thien_thoi: "Trời đất" };

const luc = ref(gioLucNay());
const cauHoi = ref("");
const viec = ref("general");
const ung = ref("");
const tuThe = ref("");
const cacViec = ref([]);
const cacUng = ref([]);
const kq = ref(null);
const loading = ref(false);
const error = ref("");
const soQue = ref(null);        // số thứ tự trong sổ quẻ của chủ trang
const ghiChu = ref("");
const daGhi = ref(false);
const bai = ref("");
const baiLoading = ref(false);
const baiLoi = ref("");
const copyStatus = ref("");
const cauChu = ref(null);
const oKetQua = ref(null);
const dayHoursOpen = ref(false);
const dayHoursLoading = ref(false);
const dayHoursError = ref("");
const dayHoursRows = ref([]);
const dayHoursLoadedKey = ref("");
let dayHoursReqId = 0;

function browserTimezone() {
  try {
    return Intl.DateTimeFormat().resolvedOptions().timeZone || "Asia/Ho_Chi_Minh";
  } catch {
    return "Asia/Ho_Chi_Minh";
  }
}

const dayHoursDate = computed(() => {
  const m = String(luc.value || "").match(/^(\d{4}-\d{2}-\d{2})/);
  return m ? m[1] : gioLucNay().slice(0, 10);
});

async function loadDayHours() {
  const date = dayHoursDate.value;
  const tz = browserTimezone();
  const key = `${date}|${tz}`;
  if (dayHoursLoadedKey.value === key && dayHoursRows.value.length) return;
  const reqId = ++dayHoursReqId;
  dayHoursLoading.value = true;
  dayHoursError.value = "";
  try {
    const qs = new URLSearchParams({ date, timezone: tz });
    const r = await fetch(`/api/mai-hoa/day-hours?${qs.toString()}`);
    const v = await r.json().catch(() => ({}));
    if (reqId !== dayHoursReqId) return;
    if (!r.ok || v.status !== "ok" || !Array.isArray(v.hours)) {
      throw new Error(loiDeHieu(r.status, v.detail));
    }
    dayHoursRows.value = v.hours;
    dayHoursLoadedKey.value = key;
  } catch (e) {
    if (reqId !== dayHoursReqId) return;
    dayHoursRows.value = [];
    dayHoursLoadedKey.value = "";
    dayHoursError.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (reqId === dayHoursReqId) dayHoursLoading.value = false;
  }
}

function onDayHoursToggle(ev) {
  dayHoursOpen.value = Boolean(ev?.target?.open);
  if (dayHoursOpen.value) loadDayHours();
}

watch(dayHoursDate, (nextDate, prevDate) => {
  if (nextDate === prevDate) return;
  dayHoursReqId += 1;
  dayHoursLoading.value = false;
  dayHoursRows.value = [];
  dayHoursLoadedKey.value = "";
  dayHoursError.value = "";
  if (dayHoursOpen.value) loadDayHours();
});

const d = computed(() => kq.value?.bai_doc);
const theImagery = computed(() => layHinhTuongQuai(d.value?.the_dung?.the));
const dungImagery = computed(() => layHinhTuongQuai(d.value?.the_dung?.dung));
const amLich = computed(() => kq.value?.cast.inputs);
const nhomUng = computed(() => cacUng.value.reduce((m, u) => ((m[u.nhom] ||= []).push(u), m), {}));
const baQue = computed(() => d.value && [
  { vai: "Quẻ chính", luc: "lúc này", ten: d.value.loi_kinh.que.ten, q: kq.value.cast.chinh_quai, hao: kq.value.cast.moving_line },
  { vai: "Quẻ hỗ", luc: "đoạn giữa", ten: d.value.loi_kinh.ho.ten, q: kq.value.cast.ho_quai, hao: -1 },
  { vai: "Quẻ biến", luc: "về cuối", ten: d.value.loi_kinh.bien.ten, q: kq.value.cast.bien_quai, hao: -1 },
]);
const nhe = (cau) => cau.filter((c) => !c.nang);
const nang = computed(() => (d.value ? [...d.value.viec.cau, ...d.value.vi_du].filter((c) => c.nang) : []));
const hoa = (s) => s.charAt(0).toUpperCase() + s.slice(1);

const MAI_HOA_NGUON_LIST = [
  {
    kind: "book",
    id: "mai-hoa-dich-so-quyen-3-doan-chiem-tong-quyet-pd",
    title: "Mai Hoa Dịch Số — Quyển 3 (Đoán Chiêm Tổng Quyết & Thập Ứng)",
    era: "Bắc Tống",
    license: "cổ thư phạm vi công cộng",
    quote: "Đoán Chiêm Tổng Quyết Thiên (mục 1–4): xét Thể Dụng làm cốt lõi, phối hợp ngoại ứng và dáng người lúc hỏi.",
  },
  {
    kind: "book",
    id: "mai-hoa-boc-phap-tuong-khao-ho-hu-pd",
    title: "Bốc Pháp Tường Khảo — 8 Quyển (Hồ Hú)",
    era: "Càn Long 46 (1781)",
    license: "cổ thư phạm vi công cộng",
    quote: "Tứ Khố Toàn Thư (tập 808): hệ thống hóa sử liệu và phép quy bốc cổ đại qua các triều Đường, Tống tới Thanh.",
  },
];

const maiHoaDrawer = computed(() => {
  const baiDoc = d.value;
  if (!baiDoc) return null;
  const lk = baiDoc.loi_kinh || {};
  const td = baiDoc.the_dung || {};
  const am = kq.value?.cast?.inputs || {};
  const queTen = lk.que?.ten || "";
  const haoTen = lk.hao?.ten_hao || "";
  const hoTen = lk.ho?.ten || "";
  const bienTen = lk.bien?.ten || "";
  const movingLine = kq.value?.cast?.moving_line;
  const tieuDe = queTen
    ? `Mai Hoa trong 10 giây — Quẻ ${queTen}${haoTen ? `, ${haoTen} động` : ""}`
    : "Mai Hoa trong 10 giây";

  const summaryParts = [];
  if (queTen && hoTen && bienTen) {
    summaryParts.push(`Mạch quẻ đi từ ${queTen} (hiện tại), qua ${hoTen} (chặng giữa) sang ${bienTen} (về cuối).`);
  } else if (queTen) {
    summaryParts.push(`Quẻ chính hiện hành là ${queTen}.`);
  }
  if (td.the && td.dung) {
    const theTxt = `${td.the}${td.the_hanh ? ` · ${td.the_hanh}` : ""}`;
    const dungTxt = `${td.dung}${td.dung_hanh ? ` · ${td.dung_hanh}` : ""}`;
    const qhTxt = td.quan_he_ten ? ` (${td.quan_he_ten.toLowerCase()})` : "";
    summaryParts.push(`Thể (bên bạn): ${theTxt}; Dụng (phía việc): ${dungTxt}${qhTxt}.`);
  }
  const tomTat10s = summaryParts.join(" ") || "Quẻ phản chiếu bối cảnh khoảnh khắc gieo để bạn tự soi lại việc đang xét.";

  const goiYHanhDong = theImagery.value?.cam_lai
    ? `${theImagery.value.cam_lai} Đọc thêm phần hào động bên dưới để đối chiếu.`
    : "Giữ nhịp điềm tĩnh, đối chiếu thêm phần hào động bên dưới và không gieo lặp cho cùng một việc.";

  const chiTietNguyenLy = [];
  const amParts = [
    am.hour_chi ? `giờ ${am.hour_chi}` : "",
    am.day && am.month ? `ngày ${am.day} tháng ${am.month}${am.thang_nhuan ? " nhuận" : ""}` : "",
    am.nam_am_lich || am.year_chi ? `năm ${am.nam_am_lich || am.year_chi}` : "",
  ].filter(Boolean);
  if (amParts.length) {
    chiTietNguyenLy.push(`Mốc âm lịch quy chiếu: ${amParts.join(", ")}.`);
  }
  if (movingLine != null) {
    chiTietNguyenLy.push(`Tổng số lấy dư chia 8 lập Thượng/Hạ quái và chia 6 xác định hào ${movingLine} động.`);
  }
  if (td.mua || td.the_suc) {
    chiTietNguyenLy.push(`Sức mùa khí: mùa ${td.mua || "hiện tại"}, lực quẻ Thể ở mức ${td.the_suc || "thường"}.`);
  }
  if (baiDoc.viec?.ten) {
    chiTietNguyenLy.push(`Trọng tâm tra cứu: ${baiDoc.viec.ten.toLowerCase()}; có thể thêm ngoại ứng hoặc dáng người mà vẫn giữ nguyên quẻ gốc.`);
  }
  chiTietNguyenLy.push("Quẻ được đọc theo ba chặng thời gian: chính (lúc này), hỗ (đoạn giữa) và biến (xu hướng khép việc).");

  return {
    tieuDe,
    tomTat10s,
    goiYHanhDong,
    nguyenLy: "Mai Hoa lập quẻ từ năm, tháng, ngày, giờ âm lịch, lấy nửa đứng yên làm Thể (bên mình) và nửa có hào động làm Dụng (sự việc đang hỏi).",
    chiTietNguyenLy,
    nguonList: MAI_HOA_NGUON_LIST,
  };
});

function buildMaiHoaShareText(baiDoc) {
  const lk = baiDoc?.loi_kinh;
  if (!lk?.que?.ten) return "";
  const lines = [
    `Quẻ Mai Hoa: ${lk.que.ten}${lk.hao?.ten_hao ? `, ${lk.hao.ten_hao} động` : ""}`,
    [lk.ho?.ten ? `Quẻ hỗ: ${lk.ho.ten}` : "", lk.bien?.ten ? `Quẻ biến: ${lk.bien.ten}` : ""].filter(Boolean).join(" · "),
  ];
  const td = baiDoc?.the_dung;
  if (td?.the && td?.dung) {
    const thePart = td.the_hanh ? `${td.the} (${td.the_hanh})` : td.the;
    const dungPart = td.dung_hanh ? `${td.dung} (${td.dung_hanh})` : td.dung;
    lines.push(`Thể: ${thePart} · Dụng: ${dungPart}`);
  }
  lines.push("Tra cứu tại kinhdich.online — quẻ là tấm gương soi lại việc, không kèm câu hỏi hay giờ gieo cá nhân.");
  return lines.filter(Boolean).join("\n");
}

async function copyQueSummary() {
  const text = buildMaiHoaShareText(d.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép tóm tắt quẻ (không kèm câu hỏi/giờ gieo).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

const goi = () => ({ luc: luc.value || null, intent: viec.value, ung: ung.value, posture: tuThe.value || null });
async function gui(url, body, method = "POST") {
  const r = await fetch(url, { method, headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  const v = await r.json().catch(() => ({}));
  if (!r.ok || v.status !== "ok") throw new Error(loiDeHieu(r.status, v.detail));
  return v;
}

async function gieo(ghiSo = false) {
  loading.value = true;
  error.value = bai.value = baiLoi.value = "";
  copyStatus.value = "";
  soQue.value = null;
  daGhi.value = false;
  try {
    kq.value = await gui("/api/yi-wiki/interpret", goi());
    nextTick(() => oKetQua.value?.scrollIntoView?.({ behavior: "smooth", block: "start" }));       // trên điện thoại kết quả nằm dưới màn hình
    if (ghiSo) soQue.value = (await gui("/api/yi-wiki/cast/niennguyetnhatthoi", { luc: luc.value || null, user_intent: cauHoi.value, save_prediction: true })).prediction_id;
    if (isAuthenticated.value) {
      const { que, hao } = kq.value.bai_doc.loi_kinh;
      saveCasting({ method: "mai_hoa", subject_person_key: activePerson.value?.person_key || null, question: cauHoi.value || null,
        input_json: goi(), result_json: kq.value, verdict: `Quẻ ${que.ten}, ${hao.ten_hao} động` });
    }
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    loading.value = false;
  }
}

// Đổi loại việc, điều nghe thấy hay dáng người sau khi gieo: quẻ giữ nguyên, chỉ đọc lại.
watch([viec, ung, tuThe], async () => {
  if (!kq.value || loading.value) return;
  copyStatus.value = "";
  try {
    const moi = await gui("/api/yi-wiki/interpret", { ...goi(), luc: kq.value.cast.inputs.luc || luc.value });
    kq.value = moi;
    bai.value = "";
  } catch (e) {
    error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  }
});

function lamSachLuanSau(text) {
  return String(text || "")
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/\*\*/g, "")
    .trim();
}

async function docLienMach() {
  baiLoi.value = bai.value = "";
  if (authReady.value && !isAuthenticated.value) {
    baiLoi.value = loiDeHieu(401);
    return;
  }
  baiLoading.value = true;
  try {
    const raw = (await gui("/api/yi-wiki/maihoa/luan-sau-kinhdich", { ...goi(), luc: kq.value.cast.inputs.luc || luc.value, user_question: cauHoi.value || null })).narrative;
    bai.value = lamSachLuanSau(raw);
  } catch (e) {
    baiLoi.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    baiLoading.value = false;
  }
}

async function ghiTam() {
  if (!ghiChu.value.trim()) return;
  try {
    await gui(`/api/yi-wiki/predictions/${soQue.value}`, { tam_note: ghiChu.value }, "PATCH");
    daGhi.value = true;
  } catch (e) {
    error.value = e.message;
  }
}

const lay = (url, dat) => fetch(url).then((r) => r.json()).then((v) => v.status === "ok" && dat(v)).catch(() => {});
lay("/api/yi-wiki/intents", (v) => { cacViec.value = v.intents; cacUng.value = v.ung; });
lay("/api/yi-wiki/cau-chu", (v) => { cauChu.value = v; });
</script>

<template>
  <div class="mh reading-surface">
    <h3>Gieo một quẻ Mai Hoa</h3>
    <p class="phu">Quẻ lấy từ năm, tháng, ngày, giờ lúc bạn nghĩ tới việc. Người xưa coi khoảnh khắc ấy với việc trong lòng là một, nên đem quẻ
      ra soi việc. Kinh Dịch, quẻ Mông, dặn: hỏi lần đầu thì đáp, hỏi đi hỏi lại thì không đáp nữa. Một việc, bạn chỉ nên gieo một lần.</p>

    <form class="mh-form" @submit.prevent="gieo(false)">
      <label class="rong">Bạn đang nghĩ tới việc gì?
        <input v-model="cauHoi" type="text" maxlength="500" placeholder="Ví dụ: có nên nhận việc mới không" />
      </label>
      <label>Loại việc
        <select v-model="viec"><option v-for="v in cacViec" :key="v.key" :value="v.key">{{ v.label }}</option></select>
      </label>
      <label>Lúc nghĩ tới việc này
        <input v-model="luc" type="datetime-local" />
      </label>
      <label>Lúc ấy bạn thấy hay nghe gì lạ?
        <select v-model="ung">
          <option value="">Không có gì, hoặc không để ý</option>
          <optgroup v-for="(ds, nhom) in nhomUng" :key="nhom" :label="nhom">
            <option v-for="u in ds" :key="u.key" :value="u.key">{{ u.label }}</option>
          </optgroup>
        </select>
      </label>
      <label>Lúc ấy bạn đang
        <select v-model="tuThe"><option value="">Không nhớ</option><option v-for="[v, t] in TU_THE" :key="v" :value="v">{{ t }}</option></select>
      </label>
      <div class="mh-nut rong">
        <button type="submit" class="chinh" :disabled="loading">{{ loading ? "Đang gieo…" : "Gieo quẻ" }}</button>
        <button type="button" @click="luc = gioLucNay()">Lấy giờ lúc này</button>
        <button v-if="isOwner" type="button" :disabled="loading" @click="gieo(true)">Gieo và ghi vào sổ quẻ</button>
      </div>
    </form>
    <p v-if="error" class="loi" role="alert">{{ error }}</p>

    <article v-if="d" ref="oKetQua" class="mh-kq">
      <h3>Quẻ {{ d.loi_kinh.que.ten }}, {{ d.loi_kinh.hao.ten_hao }} động</h3>
      <p class="phu">Gieo theo giờ {{ amLich.hour_chi }}, ngày {{ amLich.day }} tháng {{ amLich.month }}{{ amLich.thang_nhuan ? " nhuận" : "" }}
        năm {{ amLich.nam_am_lich || amLich.year_chi }} âm lịch.</p>
      <div class="mh-ba">
        <figure v-for="b in baQue" :key="b.vai">
          <HexagramSvg :upper="b.q.upper" :lower="b.q.lower" :moving-line="b.hao" :size="84" :show-label="false" color="var(--read-text)" moving-color="var(--read-vermilion-text)" bg-color="var(--read-bg-soft)" />
          <figcaption><b>{{ b.ten }}</b><br>{{ b.vai }}, {{ b.luc }}</figcaption>
        </figure>
      </div>
      <div class="mh-nut mh-copy-row">
        <button type="button" data-test="mh-copy-btn" @click="copyQueSummary">Sao chép tóm tắt quẻ</button>
        <span v-if="copyStatus" class="phu" role="status" aria-live="polite" data-test="mh-copy-status">{{ copyStatus }}</span>
      </div>

      <TruyXuat3LopDrawer
        v-if="maiHoaDrawer"
        class="mh-tx3l"
        data-test="mai-hoa-tx3l-drawer"
        :tieu-de="maiHoaDrawer.tieuDe"
        :tom-tat10s="maiHoaDrawer.tomTat10s"
        :goi-y-hanh-dong="maiHoaDrawer.goiYHanhDong"
        :nguyen-ly="maiHoaDrawer.nguyenLy"
        :chi-tiet-nguyen-ly="maiHoaDrawer.chiTietNguyenLy"
        :nguon-list="maiHoaDrawer.nguonList"
      />

      <section>
        <h4>1. Lời Kinh Dịch</h4>
        <p class="phu">Sách dặn đây là phần chính, các bước sau chỉ để xét thêm.</p>
        <blockquote class="chinh">
          {{ d.loi_kinh.hao.nay }}
          <cite>Lời {{ d.loi_kinh.hao.ten_hao }}, quẻ {{ d.loi_kinh.hao.ten }}: hào đang động, nói sát việc của bạn nhất</cite>
        </blockquote>
        <blockquote>{{ d.loi_kinh.que.nay }}<cite>Lời chung của quẻ {{ d.loi_kinh.que.ten }}</cite></blockquote>
        <blockquote>{{ d.loi_kinh.tuong.nay }}<cite>Hình ảnh của quẻ {{ d.loi_kinh.que.ten }}</cite></blockquote>
        <blockquote>{{ d.loi_kinh.bien.nay }}<cite>Lời quẻ {{ d.loi_kinh.bien.ten }}, quẻ mà việc này đổi sang</cite></blockquote>
        <details>
          <summary>Chữ Hán và tư liệu đối chiếu</summary>
          <p v-for="[ten, m] in [['Hào động', d.loi_kinh.hao], ['Quẻ ' + d.loi_kinh.que.ten, d.loi_kinh.que], ['Quẻ ' + d.loi_kinh.bien.ten, d.loi_kinh.bien]]" :key="ten">
            <b>{{ ten }}:</b> <span class="han">{{ m.han }}</span><br>{{ m.doi_chieu }} <small>(nguyên bản Chu Dịch phạm vi công cộng)</small></p>
        </details>
      </section>

      <section>
        <h4>2. Bên bạn và bên việc</h4>
        <p>Nửa quẻ đứng yên là <b>Thể</b>, chỉ {{ d.viec.the || "bên bạn" }}: quẻ {{ d.the_dung.the }}, hành {{ d.the_dung.the_hanh }}<template v-if="d.the_dung.the_suc !== 'thường'">,
          mùa này đang {{ d.the_dung.the_suc }}</template>. Nửa quẻ có hào động là <b>Dụng</b>, chỉ {{ d.viec.dung || "việc đang hỏi" }}: quẻ {{ d.the_dung.dung }}, hành {{ d.the_dung.dung_hanh }}.</p>
        <div v-if="theImagery || dungImagery" class="mh-dual-row" data-test="mai-hoa-dual-imagery">
          <div v-if="theImagery && dungImagery && theImagery.ten === dungImagery.ten" class="mh-dual-card">
            <p class="mh-dual-kicker">Thể &amp; Dụng cùng quẻ · {{ theImagery.ten }} ({{ theImagery.nhan }})</p>
            <p><b>Thiên nhiên:</b> {{ theImagery.thien_nhien }}</p>
            <p><b>Đời sống 2027:</b> {{ theImagery.doi_song_2027 }}</p>
            <p class="mh-dual-lai"><b>Cách giữ nhịp:</b> {{ theImagery.cam_lai }}</p>
          </div>
          <template v-else>
            <div v-if="theImagery" class="mh-dual-card">
              <p class="mh-dual-kicker">Thể · {{ theImagery.ten }} ({{ theImagery.nhan }})</p>
              <p><b>Thiên nhiên:</b> {{ theImagery.thien_nhien }}</p>
              <p><b>Đời sống 2027:</b> {{ theImagery.doi_song_2027 }}</p>
              <p class="mh-dual-lai"><b>Cách giữ nhịp:</b> {{ theImagery.cam_lai }}</p>
            </div>
            <div v-if="dungImagery" class="mh-dual-card">
              <p class="mh-dual-kicker">Dụng · {{ dungImagery.ten }} ({{ dungImagery.nhan }})</p>
              <p><b>Thiên nhiên:</b> {{ dungImagery.thien_nhien }}</p>
              <p><b>Đời sống 2027:</b> {{ dungImagery.doi_song_2027 }}</p>
              <p class="mh-dual-lai"><b>Cách giữ nhịp:</b> {{ dungImagery.cam_lai }}</p>
            </div>
          </template>
        </div>
        <CauMaiHoa :cau="nhe(d.the_dung.chung)" />
        <table>
          <thead><tr><th>Ứng vào lúc</th><th>Quẻ</th><th>Với Thể, bên bạn</th></tr></thead>
          <tbody><tr v-for="v in d.the_dung.vai" :key="v.vai"><td>{{ hoa(v.luc) }}</td><td>{{ v.que }} ({{ v.hanh }})</td><td>{{ hoa(v.noi) }}: {{ v.y }}</td></tr></tbody>
        </table>
        <CauMaiHoa :cau="nhe([...d.the_dung.suc, ...d.the_dung.dien_tien])" />
        <details v-if="d.the_dung.sinh.length + d.the_dung.khac.length + d.the_dung.ung_ky.length">
          <summary>Sách kể thêm: chuyện gì, vào lúc nào</summary>
          <CauMaiHoa :cau="nhe([...d.the_dung.sinh, ...d.the_dung.khac, ...d.the_dung.ung_ky])" />
        </details>
      </section>

      <section v-if="d.viec.ma !== 'general' || d.vi_du.length">
        <h4>Sách nói riêng về {{ d.viec.ma === "general" ? "quẻ này" : `việc «${d.viec.ten.toLowerCase()}»` }}</h4>
        <CauMaiHoa :cau="nhe([...d.viec.cau, ...d.vi_du])" />
        <p v-if="!d.viec.cau.length && !d.vi_du.length" class="phu">Quẻ này không gặp điều kiện nào sách kê cho việc ấy.</p>
        <details v-if="nang.length">
          <summary>Có {{ nang.length }} câu người xưa nói nặng lời</summary>
          <p class="phu">Đây là lời sách cũ, giữ lại cho đủ, không phải lời phán về bạn hay về người bạn đang nghĩ tới.</p>
          <CauMaiHoa :cau="nang" />
        </details>
      </section>

      <section>
        <h4>3. Điều nghe thấy lúc hỏi</h4>
        <p v-if="d.khac_ung.dieu">{{ d.khac_ung.dieu.ten }}<template v-if="d.khac_ung.dieu.voi_the"> thuộc {{ d.khac_ung.dieu.que ? `quẻ ${d.khac_ung.dieu.que}, ` : "" }}hành {{ d.khac_ung.dieu.hanh }}: {{ d.khac_ung.dieu.noi }}, {{ d.khac_ung.dieu.y }}.</template>
          <template v-else>: {{ d.khac_ung.dieu.noi.toLowerCase() }}</template></p>
        <p v-else class="phu">Bạn chưa chọn điều gì. Nếu lúc ấy có thấy hay nghe gì lạ, chọn ở ô phía trên, bài sẽ đọc lại mà không đổi quẻ.</p>
        <CauMaiHoa :cau="d.khac_ung.cau" />
      </section>

      <section>
        <h4>4. Dáng người lúc hỏi</h4>
        <CauMaiHoa v-if="d.dong_tinh.length" :cau="d.dong_tinh" />
        <p v-else class="phu">Bạn chưa chọn. Sách xét người hỏi đang nằm, ngồi, đứng, đi hay chạy để biết việc đến chậm hay nhanh.</p>
      </section>

      <section class="mh-dan">
        <h4>Sách dặn khi đọc</h4>
        <CauMaiHoa :cau="d.loi_dan" />
        <p class="phu">Quẻ là tấm gương để soi lại việc và soi lại mình, không phải lời đoán trước. Những câu tốt xấu ở trên là lời sách cũ, việc quyết vẫn ở bạn.</p>
      </section>

      <section class="mh-lien">
        <button type="button" class="chinh" :disabled="baiLoading" @click="docLienMach">{{ baiLoading ? "Đang viết, chừng nửa phút…" : "Đọc liền thành một bài" }}</button>
        <p class="phu">Máy nối các câu trên thành một bài theo câu bạn hỏi. Phần này cần đăng nhập.</p>
        <p v-if="baiLoi" class="loi" role="alert">{{ baiLoi }}</p>
        <div v-if="bai" class="mh-bai">{{ lamSachLuanSau(bai) }}</div>
      </section>

      <details>
        <summary>Mỗi quẻ chỉ người nào, vật gì</summary>
        <div v-for="(t, que) in kq.tuong_loai_van_vat.que" :key="que" class="mh-tuong">
          <b>{{ que }}</b>
          <span v-for="(ten, k) in TEN_TUONG" :key="k"><i>{{ ten }}:</i> {{ t[k] }}. </span>
        </div>
        <p class="phu">{{ kq.tuong_loai_van_vat.source }}</p>
      </details>
      <details>
        <summary>Cách tính quẻ</summary>
        <ul><li v-for="t in kq.cast.formula_trace" :key="t">{{ t }}</li></ul>
        <p class="phu">Nguồn câu sách: {{ d.nguon }}.</p>
      </details>

      <section v-if="soQue">
        <h4>Ghi lại lúc gieo</h4>
        <textarea v-model="ghiChu" rows="3" placeholder="Lúc ấy lòng mình thế nào, đang ở đâu, vì sao hỏi"></textarea>
        <button type="button" @click="ghiTam">Lưu vào quẻ số {{ soQue }}</button>
        <p v-if="daGhi" class="phu">Đã lưu.</p>
      </section>
    </article>

    <details class="mh-goc" data-test="mai-hoa-day-hours" @toggle="onDayHoursToggle">
      <summary>Bảng 12 canh giờ Mai Hoa trong ngày {{ dayHoursDate }} (Tý → Hợi)</summary>
      <p class="phu">Đối chiếu nhanh Chánh / Hổ / Biến và quan hệ Thể–Dụng qua 12 canh giờ của ngày đang chọn.</p>
      <p v-if="dayHoursLoading" class="phu">Đang tính 12 canh giờ…</p>
      <p v-else-if="dayHoursError" class="loi" role="alert">{{ dayHoursError }}</p>
      <template v-else-if="dayHoursRows.length">
        <div class="mh-hours-scroll">
          <table>
            <thead>
              <tr>
                <th>Giờ</th>
                <th>Quẻ chính</th>
                <th>Hổ / Biến</th>
                <th>Thể · Dụng</th>
                <th>Nhận định</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in dayHoursRows" :key="row.hour_branch">
                <td>
                  <b>{{ row.hour_branch }}</b>
                  <template v-if="row.khong_vong?.hour_in_void"><br><small>Không Vong</small></template>
                  <template v-if="row.day_pillar_shift_note"><br><small>Ranh ngày</small></template>
                </td>
                <td>
                  {{ row.chanh?.name_vi }}<br>
                  <small>hào {{ row.moving_line }} động<template v-if="row.primary_xiu?.name_vi"> · Tú {{ row.primary_xiu.name_vi }}</template></small>
                </td>
                <td>{{ row.ho?.name_vi }}<br><small>→ {{ row.bien?.name_vi }}</small></td>
                <td>Thể {{ row.the?.trigram }} ({{ row.the?.element }})<br><small>Dụng {{ row.dung?.trigram }} ({{ row.dung?.element }})</small></td>
                <td>{{ row.the_dung_relation?.rationale_vi || row.the_dung_relation?.summary_vi }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <p v-if="dayHoursRows[0]?.khong_vong?.void_branches?.length" class="phu">
          Không Vong trong ngày: {{ dayHoursRows[0].khong_vong.void_branches.join(", ") }}.
        </p>
        <p v-if="dayHoursRows.find((r) => r.day_pillar_shift_note)?.day_pillar_shift_note" class="phu">
          {{ dayHoursRows.find((r) => r.day_pillar_shift_note).day_pillar_shift_note }}
        </p>
        <p v-if="dayHoursRows[0]?.framing_note_vi" class="phu">{{ dayHoursRows[0].framing_note_vi }}</p>
      </template>
    </details>

    <details class="mh-goc">
      <summary>Vì sao người xưa tin một khoảnh khắc soi được một việc</summary>
      <blockquote>Một vật vốn có một thân, một thân lại có một trời đất. Biết rằng muôn việc đều sẵn nơi ta, mới dám đặt nền móng cho Tam Tài.
        <cite>Thiệu Khang Tiết, «Mai Hoa Dịch Số»</cite></blockquote>
      <template v-if="cauChu">
        <p v-for="c in cauChu.cau_chu" :key="c.id"><b>{{ c.trigger }}:</b> «{{ c.text }}» <small>{{ c.source }}</small></p>
        <p v-for="k in cauChu.keys" :key="k.id"><b>{{ k.name }}</b>, {{ k.when.charAt(0).toLowerCase() + k.when.slice(1) }}: {{ k.action }}</p>
      </template>
    </details>

    <div class="mh-pdf-box" data-test="mai-hoa-pdf-box" aria-label="Ấn phẩm PDF thực chứng Lục Hào, Mai Hoa và Liên Hoa">
      <span class="mh-pdf-label">Ấn phẩm nghiên cứu mở (4 chuyên khảo · 7 trang A4):</span>
      <a
        class="mh-pdf-link"
        data-test="mai-hoa-pdf-link"
        href="/api/library/restored-books/luc-hao-mai-hoa-lien-hoa-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Lục Hào · Mai Hoa · Liên Hoa Thực Chứng v1.0</a>
    </div>
  </div>
</template>

<style scoped>
.mh { padding: 14px clamp(12px, 3vw, 22px) 18px; border: 1px solid var(--read-border); border-radius: 10px; }
.mh h3 { margin: 0 0 8px; }
.mh h4 { margin: 0 0 6px; font-size: calc(17px * var(--reading-scale)); }
.mh .phu, .mh small, .mh figcaption, .mh cite { font-size: calc(14px * var(--reading-scale)); line-height: 1.6; color: var(--read-text-dim); }
.mh .loi { color: var(--read-vermilion-text); }
.mh-form { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; margin: 14px 0; }
.mh-form label { display: flex; flex-direction: column; gap: 4px; min-width: 0; font-size: calc(14.5px * var(--reading-scale)); line-height: 1.5; color: var(--read-text-dim); }
.mh-form .rong { grid-column: 1 / -1; }
.mh input, .mh select, .mh textarea { width: 100%; min-height: 46px; margin: 0; padding: 8px 10px; box-sizing: border-box; font: inherit; font-size: 16px;
  color: var(--read-text); background: var(--read-bg-soft); border: 1px solid var(--read-border); border-radius: 8px; }
.mh-nut { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; }
.mh-copy-row { margin: 8px 0 12px; }
.mh-tx3l { margin: 14px 0 18px; }
.mh button { min-height: 46px; padding: 10px 18px; font: inherit; line-height: 1.3; color: var(--read-text); background: transparent; border: 1px solid var(--read-border);
  border-radius: 8px; cursor: pointer; }
.mh button.chinh { color: var(--read-btn-fg); background: var(--read-btn-bg); border-color: var(--read-btn-bg); font-weight: 700; }
.mh button:disabled { opacity: 0.55; cursor: default; }
.mh-kq { scroll-margin-top: 72px; margin-top: 20px; padding-top: 16px; border-top: 1px solid var(--read-border); }
.mh-kq section { margin: 22px 0; }
.mh-ba { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin: 12px 0; }
.mh-ba figure { margin: 0; text-align: center; }
.mh-ba svg { display: block; max-width: 100%; height: auto; margin: 0 auto; overflow: visible; }
.mh-ba b { color: var(--read-heading); font-size: calc(16px * var(--reading-scale)); }
.mh blockquote { margin: 10px 0; padding: 8px 14px; border-left: 3px solid var(--read-border); background: var(--read-bg-soft); font-style: normal; }
.mh blockquote.chinh { border-left-color: var(--read-rule); background: var(--read-cite-bg); font-size: calc(19px * var(--reading-scale)); line-height: 1.6; color: var(--read-heading); }
.mh cite { display: block; margin-top: 4px; font-style: normal; }
.mh table { width: 100%; margin: 10px 0; border-collapse: collapse; font-size: calc(15px * var(--reading-scale)); line-height: 1.5; }
.mh th, .mh td { padding: 8px 6px; text-align: left; border-bottom: 1px solid var(--read-border); color: var(--read-text); background: transparent; }
.mh th { font-weight: 600; color: var(--read-text-dim); }
.mh details > summary { min-height: 32px; cursor: pointer; color: var(--read-link); }
.mh-dan { padding: 10px 14px; border-left: 3px solid var(--read-note-accent); background: var(--read-note-bg); }
.mh-bai { margin-top: 10px; white-space: pre-line; }
.mh-tuong { margin: 10px 0; font-size: calc(15px * var(--reading-scale)); line-height: 1.6; }
.mh-tuong b { display: block; color: var(--read-heading); }
.mh-tuong i { font-style: normal; color: var(--read-text-dim); }
.mh-dual-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 10px;
  margin: 10px 0 12px;
}
.mh-dual-card {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.mh-dual-card p {
  margin: 3px 0 0;
  font-size: calc(13.5px * var(--reading-scale));
  line-height: 1.5;
  color: var(--read-text-soft);
}
.mh-dual-card .mh-dual-kicker {
  margin: 0 0 4px;
  font-size: calc(12px * var(--reading-scale));
  font-weight: 700;
  color: var(--read-heading);
}
.mh-dual-card .mh-dual-lai {
  color: var(--read-text);
}
.mh-goc { margin-top: 18px; }
.mh-hours-scroll { overflow-x: auto; -webkit-overflow-scrolling: touch; }
.mh-pdf-box {
  margin-top: 14px; padding: 10px 12px; border-radius: 8px;
  background: var(--read-bg-soft); border: 1px solid var(--read-border);
  display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center;
  font-size: calc(14px * var(--reading-scale)); color: var(--read-text-dim);
}
.mh-pdf-label { font-weight: 600; color: var(--read-text-dim); }
.mh-pdf-link { color: var(--read-link); text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 560px) { .mh-form { grid-template-columns: minmax(0, 1fr); } .mh-nut .chinh, .mh-lien .chinh { width: 100%; } }
</style>
