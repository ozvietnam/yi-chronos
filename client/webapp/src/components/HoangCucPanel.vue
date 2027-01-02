<script setup>
import { ref, computed, onMounted, watch } from "vue";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import ActivePersonBar from "./ActivePersonBar.vue";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";
import { kemMui, muiCua } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import { TET_VN_DATES, namAmLichHienTai, ngayVnIso, tuoiMuHienTai } from "../lib/namAmLich.js";

function _hcError(e) {
  if (e?.status) return loiDeHieu(e.status, e.message);
  if (e instanceof SyntaxError || e instanceof TypeError || e?.name === "AbortError") {
    return loiDeHieu(0);
  }
  const msg = String(e?.message || e || "");
  if (/failed to fetch|networkerror|load failed/i.test(msg)) {
    return loiDeHieu(0);
  }
  return msg || loiDeHieu(0);
}

function _throwHttp(status, detail) {
  const err = new Error(loiDeHieu(status, detail));
  err.status = status;
  throw err;
}

async function _fetchJson(url, opts) {
  const r = await fetch(url, opts);
  const d = await r.json().catch(() => null);
  if (!r.ok) _throwHttp(r.status, d?.detail || d?.message);
  return d && typeof d === "object" ? d : {};
}

// ── Thời cuộc Nguyên-Hội-Vận-Thế ─────────────────────────────────────────
const CAN_NAM = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
const CHI_NAM = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];
function canChiNam(y) {
  if (!Number.isInteger(y)) return "";
  return `${CAN_NAM[((y - 4) % 10 + 10) % 10]} ${CHI_NAM[((y - 4) % 12 + 12) % 12]}`;
}
function dinhDangNgayVn(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ""));
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "";
}
const nowYear = namAmLichHienTai();
const currentSolarYear = Number(ngayVnIso().slice(0, 4));
const year = ref(nowYear);
const birthYear = ref(null); // tự lấy từ người đang xem (lá số); vẫn cho sửa tay
const viTri = ref(null);
const namQue = ref(null);    // năm-quẻ theo phép Hoàng Cực Kinh Thế (hệ duy nhất, mọi năm)
const atoms = ref([]);

const chuThichNamAm = (y) => {
  if (y !== nowYear || nowYear >= currentSolarYear) return "";
  const tetNext = dinhDangNgayVn(TET_VN_DATES[currentSolarYear]);
  const ccHien = canChiNam(nowYear);
  const ccSau = canChiNam(currentSolarYear);
  return tetNext
    ? `năm âm lịch ${ccHien} ${nowYear} (trước Tết ${ccSau} ${tetNext})`
    : `năm âm lịch ${ccHien} ${nowYear}`;
};
const chuThichNamHienTai = computed(() => chuThichNamAm(nowYear));
const activeQueYear = computed(() => viTri.value?.year ?? year.value);
const chuThichNamDangXem = computed(() => chuThichNamAm(activeQueYear.value));
const chuThichDoNam = computed(() => chuThichNamAm(year.value));

const namQueDualCards = computed(() => {
  const nq = namQue.value;
  if (!nq) return [];
  const upper = layHinhTuongQuai(nq.upper_trigram);
  const lower = layHinhTuongQuai(nq.lower_trigram);
  if (upper && lower && upper.ten === lower.ten) {
    return [{
      key: "same",
      kicker: `Ngoại & Nội quái đồng khí · ${upper.ten} (${upper.nhan})`,
      card: upper,
    }];
  }
  const out = [];
  if (upper) {
    out.push({
      key: "upper",
      kicker: `Ngoại quái (bối cảnh ngoài) · ${upper.ten} (${upper.nhan})`,
      card: upper,
    });
  }
  if (lower) {
    out.push({
      key: "lower",
      kicker: `Nội quái (nội lực trong) · ${lower.ten} (${lower.nhan})`,
      card: lower,
    });
  }
  return out;
});

// Người đang active = cùng lá số Tử Vi/Bát Tự → tự điền tuổi, không bắt gõ
const personName = computed(() => (activePerson.value ? personLabel(activePerson.value).replace(/^👤\s*/, "") : ""));
const personBirthYear = computed(() => {
  const p = activePerson.value;
  if (!p) return null;
  if (p.birth_year) return Number(p.birth_year);
  const m = (p.birth_datetime_local || "").match(/^(\d{4})/);
  return m ? Number(m[1]) : null;
});
const age = computed(() => (birthYear.value ? nowYear - Number(birthYear.value) : null));
function tuoiAmChoNam(targetLunarYear) {
  if (!birthYear.value) return null;
  const by = Number(birthYear.value);
  const p = activePerson.value;
  if (p?.birth_datetime_local && personBirthYear.value === by) {
    const muNow = tuoiMuHienTai(p.birth_datetime_local, undefined, p.birth_lunar_year ?? null);
    if (muNow !== null) return muNow + (Number(targetLunarYear) - nowYear);
  }
  return Number(targetLunarYear) - by + 1;
}
const ageLunarNow = computed(() => tuoiAmChoNam(nowYear));
const ageSolarForYear = computed(() => (birthYear.value ? Number(activeQueYear.value) - Number(birthYear.value) : null));
const ageLunarForYear = computed(() => tuoiAmChoNam(activeQueYear.value));

// Đồ năm — lá số lưu niên (3 lớp) cho người đang active, theo `year`
const doNamUrl = computed(() => {
  const bd = activePerson.value?.birth_datetime_local;
  if (!bd) return null;
  const g = _normalizeGender(activePerson.value?.gender);
  return `/api/hoang-cuc/do-nam.svg?birth=${encodeURIComponent(bd)}&gender=${encodeURIComponent(g)}&year=${year.value}&timezone=${encodeURIComponent(muiCua(bd))}`;
});
const loadingViTri = ref(false);
const errViTri = ref("");
const lifeMarks = ref([]);
const copyStatus = ref("");

const HOANG_CUC_NGUON_LIST = [
  {
    kind: "book",
    id: "ha-lac-hoang-cuc-kinh-the-quan-vat-pd",
    title: "Hoàng Cực Kinh Thế — Quan Vật Nội Ngoại Thiên (Thiệu Ung)",
    era: "Bắc Tống",
    license: "cổ thư phạm vi công cộng",
    quote: "Trình bày phép quan vật theo Âm Dương, Cương Nhu và sự giao thoa động tĩnh trong chu kỳ trời đất.",
  },
  {
    kind: "book",
    id: "ha-lac-dich-hoc-tuong-so-luan-hoang-tong-hy-pd",
    title: "Dịch Học Tượng Số Luận — 6 Quyển (Hoàng Tông Hy)",
    era: "Càn Long 46 (1781)",
    license: "cổ thư phạm vi công cộng",
    quote: "Toàn thư 6 quyển viết năm 1672 (bản Tứ Khố 1781), khảo biện hệ thống tượng số Hà Đồ, Lạc Thư và quẻ khí.",
  },
];

const hoangCucDrawer = computed(() => {
  const vt = viTri.value;
  if (!vt) return null;
  const nq = namQue.value;
  const y = vt.year ?? activeQueYear.value;
  const parts = [];
  const axis = [vt.hoi?.label, vt.van?.label, vt.the?.label].filter(Boolean).join(" · ");
  parts.push(
    `Năm ${y ?? "—"}${vt.can_chi ? ` (${vt.can_chi})` : ""}${axis ? ` nằm ở ${axis}` : ""}${vt.the?.nam_trong_the != null ? ` (năm ${vt.the.nam_trong_the}/30 của thế)` : ""}.`,
  );
  if (nq?.viet) {
    parts.push(`Năm-quẻ hiện hành là ${nq.viet}${nq.the_que ? ` (thế quẻ ${nq.the_que})` : ""}.`);
  } else {
    parts.push("Năm này chưa có dữ liệu năm-quẻ trong bảng nguồn hiện hành (không suy diễn thêm).");
  }

  const chiTietNguyenLy = [];
  if (vt.nguyen?.label) {
    const span = vt.nguyen.start != null && vt.nguyen.end != null ? ` (${vt.nguyen.start} → ${vt.nguyen.end})` : "";
    chiTietNguyenLy.push(`Nguyên: ${vt.nguyen.label}${span}.`);
  }
  if (vt.van?.label) {
    const span = vt.van.start != null && vt.van.end != null ? ` (${vt.van.start} → ${vt.van.end})` : "";
    chiTietNguyenLy.push(`Vận: ${vt.van.label}${span}.`);
  }
  if (nq?.upper_trigram && nq?.lower_trigram) {
    chiTietNguyenLy.push(`Cấu tạo năm-quẻ: ngoại quái ${nq.upper_trigram}, nội quái ${nq.lower_trigram}.`);
  }
  if (tbLap.value?.ban_menh) {
    const bm = tbLap.value.ban_menh;
    chiTietNguyenLy.push(
      `Số bản mệnh đã lập: Tiên Thiên ${bm.tien_thien_menh_so ?? "—"}, số bản mệnh ${bm.ban_menh_so ?? "—"}, quẻ tịch ${bm.thap_nhi_tich_quai || "—"}.`,
    );
  }
  if (tbMulti.value?.tien_hau) {
    const th = tbMulti.value.tien_hau;
    chiTietNguyenLy.push(`Quẻ Tiên Thiên / Hậu Thiên: ${th.tien_thien_que || "—"} → ${th.hau_thien_que || "—"}.`);
  }
  if (Array.isArray(tbVanNien.value?.dai_van?.dai_van) && tbVanNien.value.dai_van.dai_van.length) {
    chiTietNguyenLy.push(
      `Đã tính ${tbVanNien.value.dai_van.dai_van.length} chặng Đại Vận (số gốc ${tbVanNien.value.dai_van.basic_so ?? "—"}).`,
    );
  }
  chiTietNguyenLy.push("Cách đọc đồng dạng coi đây là bản đồ chu kỳ thời đoạn, không phải lời đoán định cố định.");

  return {
    tieuDe: y != null ? `Hoàng Cực & Hà Lạc trong 10 giây — Năm ${y}` : "Hoàng Cực & Hà Lạc trong 10 giây",
    tomTat10s: parts.join(" "),
    goiYHanhDong: namQueDualCards.value[0]?.card?.cam_lai
      ? namQueDualCards.value[0].card.cam_lai
      : "Quan sát trục Thế 30 năm bên dưới để nhận diện bối cảnh trước khi lập số chi tiết theo giờ sinh.",
    nguyenLy: "Hệ Hoàng Cực Kinh Thế lồng chu kỳ Nguyên (129.600 năm) — Hội — Vận — Thế (30 năm) để định vị thời đoạn; khi phối hợp Hà Lạc và Thiết Bản sẽ đối chiếu thêm quẻ Tiên Thiên, Hậu Thiên và đại vận.",
    chiTietNguyenLy,
    nguonList: HOANG_CUC_NGUON_LIST,
  };
});

function buildHoangCucShareText(vt, nq) {
  if (!vt?.year) return "";
  const span = (o) => (o?.start != null && o?.end != null ? ` (${o.start} → ${o.end})` : "");
  const lines = [
    `Vị trí Hoàng Cực Kinh Thế · Năm ${vt.year}${vt.can_chi ? ` (${vt.can_chi})` : ""}`,
    vt.nguyen?.label ? `Nguyên: ${vt.nguyen.label}${span(vt.nguyen)}` : "",
    vt.hoi?.label ? `Hội: ${vt.hoi.label}` : "",
    vt.van?.label ? `Vận: ${vt.van.label}${span(vt.van)}` : "",
    vt.the?.label ? `Thế: ${vt.the.label}${span(vt.the)}${vt.the.nam_trong_the != null ? ` — năm thứ ${vt.the.nam_trong_the}/30` : ""}` : "",
    nq?.viet ? `Năm-quẻ: ${nq.viet}${nq.the_que ? ` (thế quẻ ${nq.the_que})` : ""}` : "",
    "Tra cứu tại kinhdich.online — tham khảo cổ thư Hoàng Cực Kinh Thế, không kèm năm sinh hay tuổi cá nhân.",
  ].filter(Boolean);
  return lines.join("\n");
}

async function copyHoangCuc() {
  const text = buildHoangCucShareText(viTri.value, namQue.value);
  if (!text) return;
  try {
    if (!navigator.clipboard?.writeText) throw new Error("no clipboard");
    await navigator.clipboard.writeText(text);
    copyStatus.value = "Đã sao chép vị trí Hoàng Cực (không kèm năm sinh/tuổi).";
  } catch {
    copyStatus.value = "Trình duyệt chưa cho phép sao chép tự động.";
  }
}

async function locate() {
  loadingViTri.value = true;
  errViTri.value = "";
  lifeMarks.value = [];
  copyStatus.value = "";
  try {
    const d = await _fetchJson(`/api/hoang-cuc/the-cuc?year=${year.value}&atoms=true`);
    if (d.status !== "ok") _throwHttp(200, d.detail || "Lỗi định vị");
    viTri.value = d.vi_tri;
    namQue.value = d.nam_que || null;
    atoms.value = d.atoms_lien_quan || [];
    // overlay đời: các thế từ năm sinh → năm sinh + 90
    if (birthYear.value) {
      try {
        const td = await _fetchJson(`/api/hoang-cuc/timeline?start=${birthYear.value}&end=${Number(birthYear.value) + 90}`);
        if (td.status === "ok") lifeMarks.value = td.marks || [];
      } catch { /* timeline là lớp phụ — lỗi không xóa kết quả định vị chính */ }
    }
  } catch (e) {
    errViTri.value = _hcError(e);
    viTri.value = null;
  } finally {
    loadingViTri.value = false;
  }
}

// ── Tra Thiết Bản Thần Số ────────────────────────────────────────────────
const tbStats = ref(null);
const tbSeq = ref(null);
const tbVerse = ref(null);
const tbQuery = ref("");
const tbResults = ref([]);
const tbMode = ref("");
const tbErr = ref("");
const loadingTb = ref(false);

async function traSo() {
  if (!tbSeq.value) return;
  loadingTb.value = true;
  tbErr.value = "";
  tbResults.value = [];
  try {
    const d = await _fetchJson(`/api/thiet-ban/verse/${tbSeq.value}`);
    tbVerse.value = d.verse;
  } catch (e) {
    tbErr.value = _hcError(e);
    tbVerse.value = null;
  } finally {
    loadingTb.value = false;
  }
}

async function timKiem() {
  if (!tbQuery.value.trim()) return;
  loadingTb.value = true;
  tbErr.value = "";
  tbVerse.value = null;
  try {
    const d = await _fetchJson(`/api/thiet-ban/search?q=${encodeURIComponent(tbQuery.value)}`);
    tbResults.value = d.results || [];
    tbMode.value = d.mode;
  } catch (e) {
    tbErr.value = _hcError(e);
  } finally {
    loadingTb.value = false;
  }
}

// ── Lập số Thiết Bản từ NGÀY SINH (本命 + 流年) ───────────────────────────
const tbBirth = ref("");
const tbGender = ref("nam");
const tbMaxAge = ref(60);
const tbLap = ref(null);
const tbLapLoading = ref(false);
const tbLapErr = ref("");

function _normalizeGender(raw) {
  const s = String(raw || "").normalize("NFC").trim().toLowerCase();
  if (s === "nữ" || s === "nu" || s === "f" || s === "female") return "nữ";
  return "nam";
}

function syncTbBirthFromPerson() {
  // MỘT NGUỒN: đổi profile → GHI ĐÈ ngày sinh (trước fill-if-empty nên bị kẹt người cũ).
  const bd = activePerson.value?.birth_datetime_local;
  if (bd) tbBirth.value = String(bd).slice(0, 16);
  if (activePerson.value?.gender) tbGender.value = _normalizeGender(activePerson.value.gender);
}

async function lapSo() {
  if (!tbBirth.value) { tbLapErr.value = "Cần ngày + giờ sinh."; return; }
  tbLapLoading.value = true; tbLapErr.value = ""; tbLap.value = null;
  try {
    const d = await _fetchJson("/api/thiet-ban/lap-so", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({ birth_datetime_local: tbBirth.value, gender: tbGender.value, max_age: tbMaxAge.value })),
    });
    if (d.status !== "ok") _throwHttp(200, d.detail || "Lỗi lập số");
    tbLap.value = d;
  } catch (e) {
    tbLapErr.value = _hcError(e);
  } finally {
    tbLapLoading.value = false;
  }
}

// ── Đa phép Thiết Bản (卦中取数 / 元会运世) + 考刻 lục thân ──────────────────
const tbMulti = ref(null);          // { quai_trung, nguyen_hoi }
const tbMultiLoading = ref(false);
const tbChaChi = ref("");           // địa chi năm sinh CHA (考刻)
const tbMeChi = ref("");            // địa chi năm sinh MẸ
const tbKaoKhac = ref(null);
const CHI12 = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

async function daPhep() {
  if (!tbBirth.value) { tbLapErr.value = "Cần ngày + giờ sinh."; return; }
  tbMultiLoading.value = true; tbLapErr.value = ""; tbMulti.value = null;
  try {
    const hdr = { "Content-Type": "application/json" };
    const opt = { method: "POST", headers: hdr, body: JSON.stringify(kemMui({ birth_datetime_local: tbBirth.value })) };
    const optG = { method: "POST", headers: hdr, body: JSON.stringify(kemMui({ birth_datetime_local: tbBirth.value, gender: tbGender.value })) };
    const [qt, nh, gt, ts, tht, nc, tn, tts, lh] = await Promise.all([
      _fetchJson("/api/thiet-ban/quai-trung", opt),
      _fetchJson("/api/thiet-ban/nguyen-hoi-van-the", opt),
      _fetchJson("/api/thiet-ban/bat-quai-gia-tac", opt),
      _fetchJson("/api/thiet-ban/truoc-sau-que", opt),
      _fetchJson("/api/thiet-ban/tien-hau-thien", optG),
      _fetchJson("/api/thiet-ban/nhat-chu-hoa-que", opt),
      _fetchJson("/api/thiet-ban/thap-nhi-tich", opt),
      _fetchJson("/api/thiet-ban/tien-hau-thien-thu-so", optG),
      _fetchJson("/api/thiet-ban/luc-hao-can-chi", optG),
    ]);
    tbMulti.value = { quai_trung: qt, nguyen_hoi: nh, gia_tac: gt, truoc_sau: ts, tien_hau: tht, nhat_chu: nc, thap_nhi: tn, tien_hau_so: tts, luc_hao: lh };
  } catch (e) { tbLapErr.value = _hcError(e); }
  finally { tbMultiLoading.value = false; }
}

async function kaoKhac() {
  if (!tbBirth.value) { tbLapErr.value = "Cần ngày + giờ sinh."; return; }
  tbMultiLoading.value = true; tbLapErr.value = ""; tbKaoKhac.value = null;
  try {
    const d = await _fetchJson("/api/thiet-ban/kao-khac", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(kemMui({
        birth_datetime_local: tbBirth.value,
        cha_chi: tbChaChi.value || null, me_chi: tbMeChi.value || null,
      })),
    });
    if (d.status !== "ok") _throwHttp(200, d.detail || "Lỗi khảo khắc");
    tbKaoKhac.value = d;
  } catch (e) { tbLapErr.value = _hcError(e); }
  finally { tbMultiLoading.value = false; }
}

// ── 大运 / 流年 取数 ──────────────────────────────────────────────────────
const tbVanNien = ref(null);
const tbDich = ref({});            // {so: {dich, binh}} — bản dịch + lời bình cổ văn Thiết Bản
const tbDichLoading = ref(false);
const tbDichErr = ref("");
const tbLuuNienAge = ref(30);
async function vanNien() {
  if (!tbBirth.value) { tbLapErr.value = "Cần ngày + giờ sinh."; return; }
  tbMultiLoading.value = true; tbLapErr.value = ""; tbVanNien.value = null;
  try {
    const hdr = { "Content-Type": "application/json" };
    const [dv, ln] = await Promise.all([
      _fetchJson("/api/thiet-ban/dai-van-so", { method: "POST", headers: hdr,
        body: JSON.stringify(kemMui({ birth_datetime_local: tbBirth.value, gender: tbGender.value })) }),
      _fetchJson("/api/thiet-ban/luu-nien-so", { method: "POST", headers: hdr,
        body: JSON.stringify(kemMui({ birth_datetime_local: tbBirth.value, from_age: tbLuuNienAge.value, to_age: tbLuuNienAge.value + 9 })) }),
    ]);
    tbVanNien.value = { dai_van: dv, luu_nien: ln };
  } catch (e) { tbLapErr.value = _hcError(e); }
  finally { tbMultiLoading.value = false; }
}

// Gom mọi điều văn {so, zh} từ kết quả (đệ quy, dedup theo so) → sage dịch + lời bình.
function _collectVerses(obj, acc, seen) {
  if (Array.isArray(obj)) { for (const x of obj) _collectVerses(x, acc, seen); return acc; }
  if (obj && typeof obj === "object") {
    const zh = obj.dieu_van;
    if (obj.so != null && typeof zh === "string" && zh && zh !== "—" && !seen.has(obj.so)) {
      seen.add(obj.so); acc.push({ so: obj.so, zh });
    }
    for (const v of Object.values(obj)) _collectVerses(v, acc, seen);
  }
  return acc;
}
async function dichDieuVan() {
  const items = _collectVerses(tbVanNien.value, [], new Set());
  if (!items.length) { tbDichErr.value = "Chưa có điều văn để dịch (bấm Vận niên trước)."; return; }
  tbDichLoading.value = true; tbDichErr.value = "";
  try {
    const d = await _fetchJson("/api/thiet-ban/luan-dieu-van", {
      method: "POST", headers: { "Content-Type": "application/json" },
      credentials: "include", body: JSON.stringify({ items }),
    });
    tbDich.value = { ...tbDich.value, ...(d.luan || {}) };
    if (d.error) tbDichErr.value = d.error;          // provider lỗi → báo rõ, không im lặng
  } catch (e) { tbDichErr.value = _hcError(e); }
  finally { tbDichLoading.value = false; }
}

function syncBirthFromPerson() {
  if (personBirthYear.value) birthYear.value = personBirthYear.value;
}

onMounted(async () => {
  try {
    const r = await fetch("/api/thiet-ban/stats");
    if (r.ok) tbStats.value = await r.json();
  } catch { /* stats là trang trí — lỗi không chặn panel */ }
  syncBirthFromPerson();
  syncTbBirthFromPerson();
  locate();
});

// Đổi người đang xem → tự cập nhật tuổi + định vị lại
watch(activePerson, () => { syncBirthFromPerson(); syncTbBirthFromPerson(); locate(); });
</script>

<template>
  <div class="hoang-cuc-panel">
    <!-- A. Thời cuộc -->
    <div class="hc-card">
      <h3>🌌 Thời cuộc — Nguyên · Hội · Vận · Thế</h3>
      <p class="hc-hint">
        Đặt một năm vào chu kỳ 129.600 năm của Thiệu Khang Tiết. Mốc quy chiếu (phép lồng tầng
        Kinh Thế): Giáp Tý 304 CN = hội Ngọ 7 · vận 188 · thế 2245 · năm-quẻ Cách.
      </p>
      <div class="hc-form">
        <label>Năm <input type="number" v-model.number="year" min="-64815" max="64784" /></label>
        <label>Năm sinh (tự lấy từ lá số — sửa được)
          <input type="number" v-model.number="birthYear" placeholder="vd 1988" /></label>
        <button @click="locate" :disabled="loadingViTri">{{ loadingViTri ? "Đang định vị…" : "Định vị" }}</button>
      </div>
      <p v-if="errViTri" class="hc-err" role="alert">{{ errViTri }}</p>

      <div v-if="age !== null" class="hc-me">
        👤 <strong>{{ personName || "Bạn" }}</strong> · sinh {{ birthYear }} · <strong>{{ age }} tuổi dương · {{ ageLunarNow }} tuổi âm lịch</strong> ({{ chuThichNamHienTai || `năm ${nowYear}` }})
        <span class="hc-me-note">— lá số nói <b>LÀ AI</b>; Hoàng Cực nói đang ở <b>MÙA NÀO</b></span>
      </div>

      <div v-if="doNamUrl" class="hc-donam">
        <div class="hc-donam-title">🗺️ Đồ năm {{ year }}<template v-if="chuThichDoNam"> · {{ chuThichDoNam }}</template> — lá số lưu niên (3 lớp: năm-quẻ · Đại Vận · tứ hóa năm)</div>
        <img :src="doNamUrl" :alt="`Đồ năm ${year}`" loading="lazy" />
      </div>

      <div v-if="viTri" class="hc-result">
        <div class="hc-pos">
          <div class="hc-pos-line"><strong>{{ viTri.year }} ({{ viTri.can_chi }})</strong><span v-if="chuThichNamDangXem" class="hc-year-note"> · {{ chuThichNamDangXem }}</span></div>
          <div class="hc-pos-line">{{ viTri.nguyen.label }} · {{ viTri.nguyen.start }} → {{ viTri.nguyen.end }}</div>
          <div class="hc-pos-line">☀ {{ viTri.hoi.label }} <em v-if="viTri.hoi.note">— {{ viTri.hoi.note }}</em></div>
          <div class="hc-pos-line">⟳ {{ viTri.van.label }} ({{ viTri.van.start }} → {{ viTri.van.end }})</div>
          <div class="hc-pos-line">◈ {{ viTri.the.label }} ({{ viTri.the.start }} → {{ viTri.the.end }}) — năm thứ {{ viTri.the.nam_trong_the }}/30</div>
          <div class="hc-pos-line hc-namque" v-if="namQue">🎴 Năm-quẻ {{ activeQueYear }}<span v-if="chuThichNamDangXem"> · {{ chuThichNamDangXem }}</span><span v-if="birthYear"> · Bạn ({{ ageSolarForYear }} tuổi dương · {{ ageLunarForYear }} tuổi âm lịch)</span>:
            <strong>{{ namQue.viet || namQue.han }}</strong>
            <em>(phép Kinh Thế · thế quẻ {{ namQue.the_que }})</em></div>
          <div class="hc-pos-line hc-pending" v-else>Năm-quẻ: chưa có trong nguồn (ngoài 304–313 &amp; 2020–2103) — không suy diễn</div>
          <div v-if="namQueDualCards.length" class="hc-dual-imagery" data-test="hoang-cuc-dual-imagery">
            <p v-if="activeQueYear !== currentSolarYear && currentSolarYear === 2027" class="hc-dual-scope">
              <template v-if="chuThichNamDangXem">
                Quẻ trên đang tính theo <strong>{{ chuThichNamDangXem }}</strong>; mục “Đời sống 2027” là ví dụ minh họa bối cảnh năm dương 2027.
              </template>
              <template v-else>
                Quẻ trên đang xem năm <strong>{{ activeQueYear }}</strong>; mục “Đời sống 2027” là ví dụ minh họa hiện đại.
              </template>
            </p>
            <article v-for="item in namQueDualCards" :key="item.key" class="hc-dual-card">
              <p class="hc-dual-kicker">{{ item.kicker }}</p>
              <div class="hc-dual-grid">
                <p><strong>Thiên nhiên:</strong> {{ item.card.thien_nhien }}</p>
                <p><strong>Đời sống 2027:</strong> {{ item.card.doi_song_2027 }}</p>
              </div>
              <p class="hc-dual-lai"><strong>Cách giữ nhịp:</strong> {{ item.card.cam_lai }}</p>
            </article>
          </div>
          <div class="hc-copy-row">
            <button type="button" class="hc-copy-btn" data-test="hc-copy-btn" @click="copyHoangCuc">
              Sao chép vị trí Hoàng Cực
            </button>
            <span v-if="copyStatus" class="hc-copy-status" role="status" aria-live="polite" data-test="hc-copy-status">{{ copyStatus }}</span>
          </div>
        </div>

        <TruyXuat3LopDrawer
          v-if="hoangCucDrawer"
          class="hc-tx3l"
          data-test="hoang-cuc-tx3l-drawer"
          :tieu-de="hoangCucDrawer.tieuDe"
          :tom-tat10s="hoangCucDrawer.tomTat10s"
          :goi-y-hanh-dong="hoangCucDrawer.goiYHanhDong"
          :nguyen-ly="hoangCucDrawer.nguyenLy"
          :chi-tiet-nguyen-ly="hoangCucDrawer.chiTietNguyenLy"
          :nguon-list="hoangCucDrawer.nguonList"
        />

        <div v-if="lifeMarks.length" class="hc-life">
          <h4>Đời mình trong dòng thế (từ {{ birthYear }})</h4>
          <div class="hc-life-track">
            <div v-for="m in lifeMarks" :key="m.the_so" class="hc-life-the"
                 :class="{ current: m.the_so === viTri.the.so_toan_nguyen }">
              <span class="hc-life-label">Thế {{ m.the_so }}</span>
              <span class="hc-life-years">{{ m.the_start }} → {{ m.the_end }}</span>
            </div>
          </div>
        </div>

        <div v-if="birthYear" class="hc-strip">
          <h4>🎴 Năm-quẻ đời mình (tô màu từng năm)</h4>
          <img class="hc-strip-img" :src="`/api/hoang-cuc/nam-que-strip.svg?birth=${birthYear}&now=${nowYear}`"
               alt="Dải năm-quẻ đời mình" loading="lazy" />
        </div>

        <div v-if="atoms.length" class="hc-atoms">
          <h4>📖 Tư liệu sách trích <small class="hc-pending">(Hoàng Cực Kinh Thế Kim Thuyết)</small></h4>
          <div v-for="a in atoms" :key="a.atom_id" class="hc-atom">
            <div class="hc-atom-q">{{ a.question }}</div>
            <blockquote v-if="a.quote">{{ a.quote }} <cite>— tr.{{ a.page }}</cite></blockquote>
          </div>
        </div>

        <p class="hc-paradigm">☯ Đọc đồng dạng: vị trí phản chiếu CẤU TRÚC thời đoạn — không phải lời đoán cát hung.</p>
      </div>
    </div>

    <!-- B0. Lập số Thiết Bản từ ngày sinh -->
    <div class="hc-card">
      <h3>🎴 Lập số Thiết Bản từ ngày sinh</h3>
      <p class="hc-tb-goal">
        <b>Bản mệnh + lưu niên từng tuổi</b> — tính TẤT ĐỊNH theo <b>giờ SINH</b> (không giờ hỏi).
        <span class="hc-tb-dao">Đọc cái ĐÃ ĐỊNH (THỂ) để hiểu cái nền — mệnh là dịch, người là cái biến.</span>
      </p>
      <ActivePersonBar />
      <div class="hc-form">
        <label>Xem tới tuổi <input type="number" v-model.number="tbMaxAge" min="1" max="108" /></label>
        <button @click="lapSo" :disabled="tbLapLoading">{{ tbLapLoading ? "Đang lập…" : "Lập số" }}</button>
      </div>
      <p v-if="tbLapErr" class="hc-err">{{ tbLapErr }}</p>

      <div v-if="tbLap" class="hc-lapso">
        <div class="hc-bm-head">
          Bát tự: <b>{{ tbLap.ban_menh.bat_tu_sinh }}</b> · {{ tbLap.ban_menh.am_lich }} ·
          Tiên thiên <b>{{ tbLap.ban_menh.tien_thien_menh_so }}</b> · Ngũ âm {{ tbLap.ban_menh.ngu_am }} ·
          Số bản mệnh <b>{{ tbLap.ban_menh.ban_menh_so }}</b> · Quẻ tịch <b>{{ tbLap.ban_menh.thap_nhi_tich_quai || "—" }}</b> · {{ tbLap.ban_menh.khao_khac }}
        </div>

        <div v-if="tbLap.ban_menh.ban_menh_dieu_van" class="hc-dv-block">
          <h4>📜 Bản mệnh (cái đã định)</h4>
          <template v-for="(m,i) in tbLap.ban_menh.ban_menh_dieu_van.muc" :key="i">
            <div v-if="m.vi || m.dieu_van" class="hc-dv-row">
              <span class="hc-dv-muc">{{ m.muc }}</span>
              <span class="hc-dv-zh">
                <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
                <span v-if="m.dieu_van" :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van }}</span>
              </span>
              <span class="hc-conf">#{{ m.so }}</span>
            </div>
          </template>
        </div>
        <p v-else class="hc-pending">Bản mệnh điều văn: bí số cho quẻ Tịch này (秘数 · 辟卦) chưa khôi phục đủ — không tự thêm số.</p>

        <div v-if="tbLap.luu_nien && tbLap.luu_nien.luu_nien" class="hc-dv-block">
          <h4>🗓️ Lưu niên từng tuổi <span class="hc-pending">(tất định theo giờ sinh)</span></h4>
          <template v-for="x in tbLap.luu_nien.luu_nien" :key="x.tuoi">
            <div v-if="x.vi || x.dieu_van" class="hc-dv-row">
              <span class="hc-dv-muc">{{ x.tuoi }} tuổi</span>
              <span class="hc-dv-zh">
                <span v-if="x.vi" class="hc-dv-vi">{{ x.vi }}</span>
                <span v-if="x.dieu_van" :class="x.vi ? 'hc-dv-orig' : ''">{{ x.dieu_van }}</span>
              </span>
              <span class="hc-conf">#{{ x.so }}</span>
            </div>
          </template>
        </div>
        <p class="hc-tb-dao">{{ tbLap.ban_menh.nguyen_tac || tbLap.ban_menh.paradigm }}</p>
      </div>
    </div>

    <!-- B0b. Đa phép Thiết Bản (卦中取数 / 元会运世) -->
    <div class="hc-card" v-if="tbBirth || tbMulti">
      <h3>🧮 Đa phép Thiết Bản (cùng giờ sinh)</h3>
      <p class="hc-hint">Mỗi phép soi một góc phần đã định — Quái Trung Thủ Số (năm/tháng · ngày/giờ) và Nguyên Hội Vận Thế (khung Thiệu Ung).</p>
      <button @click="daPhep" :disabled="tbMultiLoading">{{ tbMultiLoading ? "Đang tính…" : "Chạy đa phép" }}</button>
      <div v-if="tbMulti" class="hc-lapso">
        <div v-if="tbMulti.quai_trung && tbMulti.quai_trung.dieu_van" class="hc-dv-block">
          <h4>📜 Quái Trung Thủ Số <small class="hc-pending">(4 điều)</small></h4>
          <div v-for="(m,i) in tbMulti.quai_trung.dieu_van" :key="'qt'+i" class="hc-dv-row">
            <span class="hc-dv-muc">{{ m.que }} · {{ m.nhan }}</span>
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.gia_tac && tbMulti.gia_tac.quai" class="hc-dv-block">
          <h4>➕ Bát Quái Gia Tắc <small class="hc-pending">(4 quẻ năm/tháng/ngày/giờ)</small></h4>
          <div v-for="(m,i) in tbMulti.gia_tac.quai" :key="'gt'+i" class="hc-dv-row">
            <span class="hc-dv-muc">{{ m.tru }} · {{ m.que }}</span>
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.nguyen_hoi" class="hc-dv-block">
          <h4>🌌 Nguyên Hội Vận Thế <small class="hc-pending">(Nguyên {{ tbMulti.nguyen_hoi.nguyen_so }} · Hội {{ tbMulti.nguyen_hoi.hoi_so }} · Vận {{ tbMulti.nguyen_hoi.van_so }} · Thế {{ tbMulti.nguyen_hoi.the_so }})</small></h4>
          <div v-for="(m,i) in [...tbMulti.nguyen_hoi.dieu_van_nguyen_hoi, ...tbMulti.nguyen_hoi.dieu_van_van_the]" :key="'nh'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.truoc_sau && tbMulti.truoc_sau.dieu_van_truoc" class="hc-dv-block">
          <h4>🀄 Tiền Hậu Quái Thủ Số <small class="hc-pending">(Trước {{ tbMulti.truoc_sau.truoc_que }} · Sau {{ tbMulti.truoc_sau.sau_que }})</small></h4>
          <div v-for="(m,i) in [...tbMulti.truoc_sau.dieu_van_truoc, ...tbMulti.truoc_sau.dieu_van_sau]" :key="'ts'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.tien_hau && tbMulti.tien_hau.dieu_van_tien_thien" class="hc-dv-block">
          <h4>☯ Tiên Hậu Thiên Gia Tắc <small class="hc-pending">(Tiên thiên {{ tbMulti.tien_hau.tien_thien_que }} · Hậu thiên {{ tbMulti.tien_hau.hau_thien_que }})</small></h4>
          <div v-for="(m,i) in [...tbMulti.tien_hau.dieu_van_tien_thien, ...tbMulti.tien_hau.dieu_van_hau_thien]" :key="'tht'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.nhat_chu && tbMulti.nhat_chu.dieu_van" class="hc-dv-block">
          <h4>🌅 Nhật Chủ Hóa Quái <small class="hc-pending">({{ tbMulti.nhat_chu.que }})</small></h4>
          <div v-for="(m,i) in tbMulti.nhat_chu.dieu_van" :key="'nc'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.thap_nhi && tbMulti.thap_nhi.so" class="hc-dv-block">
          <h4>🌙 Thập Nhị Tích Quái <small class="hc-pending">(Tháng {{ tbMulti.thap_nhi.nguyet_chi }} → {{ tbMulti.thap_nhi.tich_que }})</small></h4>
          <div class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="tbMulti.thap_nhi.vi" class="hc-dv-vi">{{ tbMulti.thap_nhi.vi }}</span>
              <span :class="tbMulti.thap_nhi.vi ? 'hc-dv-orig' : ''">{{ tbMulti.thap_nhi.dieu_van || (tbMulti.thap_nhi.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ tbMulti.thap_nhi.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.tien_hau_so && tbMulti.tien_hau_so.dieu_van_tien_thien" class="hc-dv-block">
          <h4>🔯 Tiên Hậu Thiên Thủ Số · Quẻ Hỗ <small class="hc-pending">(Tiên {{ tbMulti.tien_hau_so.tien_thien_que }} · Hậu {{ tbMulti.tien_hau_so.hau_thien_que }})</small></h4>
          <div v-for="(m,i) in [...tbMulti.tien_hau_so.dieu_van_tien_thien, ...tbMulti.tien_hau_so.dieu_van_hau_thien]" :key="'ths'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
        <div v-if="tbMulti.luc_hao && tbMulti.luc_hao.dieu_van" class="hc-dv-block">
          <h4>⚊ Lục Hào Can Chi Hòa Số <small class="hc-pending">(Tiên thiên {{ tbMulti.luc_hao.tien_thien_que }} · gốc {{ tbMulti.luc_hao.base }})</small></h4>
          <div v-for="(m,i) in tbMulti.luc_hao.dieu_van" :key="'lh'+i" class="hc-dv-row">
            <span class="hc-dv-zh">
              <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
              <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
            </span>
            <span class="hc-conf">#{{ m.so }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- B0c. Khảo khắc lục thân -->
    <div class="hc-card" v-if="tbBirth || tbKaoKhac">
      <h3>🔍 Khảo khắc — đối chiếu giờ sinh bằng lục thân</h3>
      <p class="hc-tb-dao">Phép Càn Khôn Lưu Độ: từ trụ năm → hào Phụ Mẫu → suy con giáp cha/mẹ. Nhập tuổi cha/mẹ để kiểm tra độ khớp với khắc sinh.</p>
      <div class="hc-form">
        <label>Cha tuổi <select v-model="tbChaChi" class="hc-sel"><option value="">—</option><option v-for="c in CHI12" :key="c" :value="c">{{ c }}</option></select></label>
        <label>Mẹ tuổi <select v-model="tbMeChi" class="hc-sel"><option value="">—</option><option v-for="c in CHI12" :key="c" :value="c">{{ c }}</option></select></label>
        <button @click="kaoKhac" :disabled="tbMultiLoading">Khảo khắc</button>
      </div>
      <div v-if="tbKaoKhac" class="hc-lapso">
        <div class="hc-bm-head">Trụ năm <b>{{ tbKaoKhac.nam_tru }}</b> → quẻ <b>{{ tbKaoKhac.que }}</b> · Hào Phụ Mẫu <b>{{ tbKaoKhac.phu_mau_chi }}</b> → dự kiến tuổi cha/mẹ <b>{{ tbKaoKhac.sinh_tieu_du_doan }}</b></div>
        <div class="hc-dv-row">
          <span class="hc-dv-muc">CHA (Càn cung)</span>
          <span class="hc-dv-zh">
            <span v-if="tbKaoKhac.cha && tbKaoKhac.cha.vi" class="hc-dv-vi">{{ tbKaoKhac.cha.vi }}</span>
            <span v-if="tbKaoKhac.cha && tbKaoKhac.cha.dieu_van_chuan" :class="tbKaoKhac.cha.vi ? 'hc-dv-orig' : ''">{{ tbKaoKhac.cha.dieu_van_chuan }}</span>
          </span>
          <span class="hc-conf">#{{ tbKaoKhac.cha && tbKaoKhac.cha.mat_so }}</span>
        </div>
        <div class="hc-dv-row">
          <span class="hc-dv-muc">MẸ (Khôn cung)</span>
          <span class="hc-dv-zh">
            <span v-if="tbKaoKhac.me && tbKaoKhac.me.vi" class="hc-dv-vi">{{ tbKaoKhac.me.vi }}</span>
            <span v-if="tbKaoKhac.me && tbKaoKhac.me.dieu_van_chuan" :class="tbKaoKhac.me.vi ? 'hc-dv-orig' : ''">{{ tbKaoKhac.me.dieu_van_chuan }}</span>
          </span>
          <span class="hc-conf">#{{ tbKaoKhac.me && tbKaoKhac.me.mat_so }}</span>
        </div>
        <div v-if="tbKaoKhac.phu_mau_hoa_que" class="hc-dv-row">
          <span class="hc-dv-muc">Tuổi cha/mẹ hóa quẻ</span>
          <span class="hc-dv-zh">
            <span v-if="tbKaoKhac.phu_mau_hoa_que.vi" class="hc-dv-vi">{{ tbKaoKhac.phu_mau_hoa_que.vi }}</span>
            <span :class="tbKaoKhac.phu_mau_hoa_que.vi ? 'hc-dv-orig' : ''">{{ tbKaoKhac.phu_mau_hoa_que.dieu_van || (tbKaoKhac.phu_mau_hoa_que.vi ? "" : "Chưa có trong bản gốc") }}</span>
          </span>
          <span class="hc-conf">#{{ tbKaoKhac.phu_mau_hoa_que.so }}</span>
        </div>
        <p :class="tbKaoKhac.ket_qua==='khớp' ? 'hc-tb-dao' : 'hc-pending'">{{ tbKaoKhac.ket_qua==='khớp' ? ('✓ ' + (tbKaoKhac.khop||[]).join('; ')) : (tbKaoKhac.ghi_chu || tbKaoKhac.ket_qua) }}</p>
      </div>
    </div>

    <!-- B0d. Đại vận / Lưu niên -->
    <div class="hc-card" v-if="tbBirth || tbVanNien">
      <h3>📅 Đại vận &amp; Lưu niên</h3>
      <p class="hc-hint">Khung VẬN (đại vận 10 năm) + NIÊN (lưu niên từng năm) — đọc cấu trúc theo thời, không phán đoán.</p>
      <div class="hc-form">
        <label>Lưu niên từ tuổi <input type="number" v-model.number="tbLuuNienAge" min="1" max="110" /></label>
        <button @click="vanNien" :disabled="tbMultiLoading">{{ tbMultiLoading ? "Đang tính…" : "Tính vận/niên" }}</button>
      </div>
      <div v-if="tbVanNien" class="hc-lapso">
        <div class="hc-dich-bar">
          <button class="hc-dich-btn" :disabled="tbDichLoading" @click="dichDieuVan">
            {{ tbDichLoading ? "Đang dịch…" : "Dịch & lời bình cổ văn" }}
          </button>
          <span class="hc-pending">Dịch điều văn cổ văn → tiếng Việt + lời bình (đọc đồng dạng, không tiên tri). Dịch 1 lần lưu lại.</span>
          <span v-if="tbDichErr" class="hc-dich-err">⚠ {{ tbDichErr }}</span>
        </div>
        <div v-if="tbVanNien.dai_van && tbVanNien.dai_van.dai_van" class="hc-dv-block">
          <h4>🔟 Đại vận (8 chặng) <small class="hc-pending">Số gốc {{ tbVanNien.dai_van.basic_so }}</small></h4>
          <template v-for="(v,i) in tbVanNien.dai_van.dai_van" :key="'dv'+i">
            <div v-for="(m,j) in v.dieu_van" :key="'dv'+i+'_'+j" class="hc-dv-row">
              <span class="hc-dv-muc">{{ v.van }} · {{ v.tuoi }}t</span>
              <span class="hc-dv-zh">
                <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
                <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
              </span>
              <span class="hc-conf">#{{ m.so }}</span>
              <div v-if="tbDich[m.so]" class="hc-dv-luan">
                <div class="hc-dv-vi">{{ tbDich[m.so].dich }}</div>
                <div v-if="tbDich[m.so].binh" class="hc-dv-binh">{{ tbDich[m.so].binh }}</div>
              </div>
            </div>
          </template>
        </div>
        <div v-if="tbVanNien.luu_nien && tbVanNien.luu_nien.luu_nien" class="hc-dv-block">
          <h4>📆 Lưu niên (10 năm)</h4>
          <template v-for="(x,i) in tbVanNien.luu_nien.luu_nien" :key="'ln'+i">
            <div v-for="(m,j) in x.dieu_van" :key="'ln'+i+'_'+j" class="hc-dv-row">
              <span class="hc-dv-muc">{{ x.tuoi }}t · {{ x.nam }} {{ x.can_chi }}</span>
              <span class="hc-dv-zh">
                <span v-if="m.vi" class="hc-dv-vi">{{ m.vi }}</span>
                <span :class="m.vi ? 'hc-dv-orig' : ''">{{ m.dieu_van || (m.vi ? "" : "Chưa có trong bản gốc") }}</span>
              </span>
              <span class="hc-conf">#{{ m.so }}</span>
              <div v-if="tbDich[m.so]" class="hc-dv-luan">
                <div class="hc-dv-vi">{{ tbDich[m.so].dich }}</div>
                <div v-if="tbDich[m.so].binh" class="hc-dv-binh">{{ tbDich[m.so].binh }}</div>
              </div>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- B. Tra Thiết Bản -->
    <div class="hc-card">
      <h3>🔢 Tra điều văn Thiết Bản Thần Số</h3>
      <p class="hc-tb-goal">
        <b>Mục đích:</b> soi những điều <b>đã định</b> của một đời theo <b>từng tuổi</b> — để HIỂU cái nền mình được trao, không phải để sợ.
        <span class="hc-tb-dao">Đọc đúng đạo: đây là <b>bàn tay được chia</b> (cái nền), không phải bản án — mệnh là dịch, người là cái biến.</span>
      </p>
      <p class="hc-hint" v-if="tbStats">
        Bảng tra {{ tbStats.total?.toLocaleString() }} điều (số {{ tbStats.seq_range?.[0] }}–{{ tbStats.seq_range?.[1] }}),
        {{ tbStats.with_vi?.toLocaleString() }} điều có bản dịch. Phép TÍNH số từ ngày sinh: đã bật (ô "🎴 Lập số" phía trên).
      </p>
      <div class="hc-form">
        <label>Số điều <input type="number" v-model.number="tbSeq" placeholder="vd 1002" min="991" max="12990"
               @keyup.enter="traSo" /></label>
        <button @click="traSo" :disabled="loadingTb">Tra số</button>
        <label class="hc-grow">Hoặc tìm theo nội dung (Việt / Hán)
          <input type="text" v-model="tbQuery" placeholder="vd: huynh đệ / 兄弟" @keyup.enter="timKiem" /></label>
        <button @click="timKiem" :disabled="loadingTb">Tìm</button>
      </div>
      <p v-if="tbErr" class="hc-err">{{ tbErr }}</p>

      <div v-if="tbVerse" class="hc-verse">
        <div class="hc-verse-no">Điều {{ tbVerse.seq_no }} <span v-if="tbVerse.volume">· {{ tbVerse.volume }}</span>
          {{ ' ' }}<span class="hc-conf" :data-conf="tbVerse.confidence">{{ tbVerse.do_tin || tbVerse.confidence }}</span></div>
        <div class="hc-verse-zh">{{ tbVerse.zh || "（空）" }}</div>
        <div class="hc-verse-vi" v-if="tbVerse.vi">{{ tbVerse.vi }}</div>
        <div class="hc-verse-vi hc-pending" v-else-if="tbVerse.zh">(chưa có bản dịch — sẽ bổ sung)</div>
        <div class="hc-verse-meta" v-if="tbVerse.age_marks">Tuổi ứng (cột nhỏ nguyên bản): {{ tbVerse.age_marks }}</div>
      </div>

      <div v-if="tbResults.length" class="hc-search-results">
        <div class="hc-hint">{{ tbResults.length }} kết quả ({{ tbMode }})</div>
        <div v-for="r in tbResults" :key="r.seq_no" class="hc-verse hc-verse-row"
             @click="tbSeq = r.seq_no; traSo()">
          <span class="hc-verse-no">#{{ r.seq_no }}</span>
          <span class="hc-verse-zh">{{ r.zh }}</span>
          <span class="hc-verse-vi" v-if="r.vi">{{ r.vi }}</span>
        </div>
      </div>
    </div>

    <div class="hc-pdf-box" data-test="hoang-cuc-pdf-links" aria-label="Ấn phẩm PDF thực chứng Hoàng Cực và Thiết Bản">
      <span class="hc-pdf-label">Ấn phẩm nghiên cứu mở:</span>
      <a
        class="hc-pdf-link"
        data-test="hoang-cuc-pdf-link"
        href="/api/library/restored-books/dong-y-hoang-cuc-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Đông Y · Sức Khỏe · Hoàng Cực Thực Chứng v1.0 (4 trang A4)</a>
      <a
        class="hc-pdf-link"
        data-test="hoang-cuc-thiet-ban-pdf-link"
        href="/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Thiết Bản Thần Số &amp; Kỳ Môn Thực Chứng v1.0 (10 trang A4)</a>
    </div>
  </div>
</template>

<style scoped>
.hoang-cuc-panel { display: flex; flex-direction: column; gap: 16px; color: var(--read-text); }
.hc-card { background: var(--read-surface); border: 1px solid var(--read-border); border-radius: 12px; padding: 16px; }
.hc-card h3 { margin: 0 0 6px; color: var(--read-heading); }
.hc-hint { font-size: .85rem; color: var(--read-text-dim); margin: 4px 0 10px; }
.hc-form { display: flex; flex-wrap: wrap; gap: 10px; align-items: flex-end; }
.hc-form label { display: flex; flex-direction: column; font-size: .8rem; gap: 4px; color: var(--read-text-soft); }
.hc-form input { padding: 6px 10px; border-radius: 8px; border: 1px solid var(--read-border); background: var(--read-bg-soft); color: var(--read-text); min-width: 124px; box-sizing: border-box; }
.hc-grow { flex: 1; min-width: 200px; }
.hc-grow input { width: 100%; }
.hc-form button { padding: 8px 16px; border-radius: 8px; border: none; background: var(--read-btn-grad); color: var(--read-btn-fg); font-weight: 600; cursor: pointer; }
.hc-form button:disabled { opacity: .5; }
.hc-err { color: var(--read-vermilion-text); font-size: .85rem; }
.hc-pos { margin-top: 12px; display: flex; flex-direction: column; gap: 4px; }
.hc-pos-line { font-size: .95rem; }
.hc-copy-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 6px; }
.hc-copy-btn {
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
.hc-copy-btn:hover { background: var(--read-cite-bg); border-color: var(--read-border-strong, var(--read-border)); }
.hc-copy-status { font-size: 0.82rem; color: var(--read-text-dim); }
.hc-tx3l { margin-top: 12px; }
.hc-pending { color: var(--read-text-dim); font-style: italic; font-size: .82rem; }
.hc-life { margin-top: 14px; }
.hc-life-track { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px; }
.hc-life-the { border: 1px solid var(--read-border); border-radius: 8px; padding: 6px 10px; font-size: .78rem; display: flex; flex-direction: column; background: var(--read-bg-soft); }
.hc-life-the.current { border-color: var(--read-han); background: var(--read-cite-bg); }
.hc-life-years { color: var(--read-text-dim); }
.hc-atoms { margin-top: 14px; display: flex; flex-direction: column; gap: 10px; }
.hc-atom-q { font-weight: 600; font-size: .9rem; color: var(--read-heading); }
.hc-atom blockquote { margin: 4px 0 0; padding-left: 10px; border-left: 3px solid var(--read-han); font-size: .85rem; color: var(--read-text-soft); }
.hc-me { margin-top: 12px; padding: 8px 12px; border-radius: 10px; background: var(--read-cite-bg); border: 1px solid var(--read-border-strong); font-size: .92rem; }
.hc-me-note { display: block; font-size: .78rem; color: var(--read-text-dim); margin-top: 2px; font-style: italic; }
.hc-sel { min-width: 120px; padding: 6px 10px; border-radius: 8px; border: 1px solid var(--read-border); background: var(--read-bg-soft); color: var(--read-text); box-sizing: border-box; }
.hc-sel option { background: var(--read-surface); color: var(--read-text); }
.hc-lapso { margin-top: 14px; display: flex; flex-direction: column; gap: 10px; }
.hc-bm-head { font-size: .9rem; padding: 8px 12px; border-radius: 10px; background: var(--read-cite-bg); border: 1px solid var(--read-border-strong); line-height: 1.7; }
.hc-dv-block h4 { margin: 4px 0 6px; font-size: .92rem; color: var(--read-heading); }
.hc-dv-row { display: flex; flex-wrap: wrap; gap: 8px; align-items: baseline; padding: 5px 0; border-bottom: 1px dashed var(--read-border); font-size: .9rem; }
/* Dịch + lời bình cổ văn Thiết Bản (xuống dòng riêng dưới điều văn zh) */
.hc-dich-bar { display: flex; flex-wrap: wrap; gap: 10px; align-items: center; margin: 4px 0 12px; }
.hc-dich-btn { padding: 7px 14px; border: none; border-radius: 8px; cursor: pointer; font-weight: 600;
  background: var(--read-btn-grad); color: var(--read-btn-fg); box-shadow: var(--read-btn-shadow); }
.hc-dich-btn:disabled { opacity: .6; cursor: wait; }
.hc-dich-err { color: var(--read-vermilion-text); font-size: .85rem; }
.hc-dv-luan { flex-basis: 100%; margin: 4px 0 2px 0; padding: 6px 10px; border-left: 2px solid var(--read-cite-accent);
  background: var(--read-cite-bg); border-radius: 0 6px 6px 0; }
.hc-dv-vi { font-size: .92rem; line-height: 1.55; }
.hc-dv-binh { font-size: .85rem; color: var(--read-text-soft); margin-top: 4px; font-style: italic; line-height: 1.5; }
.hc-dv-muc { flex: 0 0 92px; color: var(--read-text-dim); font-size: .8rem; }
.hc-dv-zh { flex: 1; display: flex; flex-direction: column; gap: 2px; }
.hc-dv-orig { font-size: 0.78em; color: var(--read-text-dim); opacity: 0.85; }
.hc-namque { color: var(--read-han); }
.hc-namque em { color: var(--read-text-dim); font-size: .82rem; }
.hc-year-note { color: var(--read-text-dim); font-size: .85rem; }
.hc-dual-imagery { display: grid; gap: 10px; margin-top: 10px; }
.hc-dual-scope { margin: 0; font-size: .82rem; color: var(--read-text-dim); font-style: italic; }
.hc-dual-card { padding: 10px 12px; border: 1px solid var(--read-border); border-radius: 8px; background: var(--read-bg-soft); }
.hc-dual-card .hc-dual-kicker { margin: 0 0 6px; font-size: .78rem; font-weight: 700; color: var(--read-heading); }
.hc-dual-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(200px, 100%), 1fr)); gap: 8px 12px; }
.hc-dual-card p { margin: 0; font-size: .86rem; line-height: 1.5; color: var(--read-text); }
.hc-dual-card .hc-dual-lai { margin-top: 6px; padding-top: 6px; border-top: 1px dashed var(--read-rule); font-size: .82rem; color: var(--read-text-soft); }
.hc-namque-flat { font-size: .8rem; color: var(--read-text-dim); margin: 2px 0 0 18px; }
.hc-donam { margin-top: 14px; }
.hc-donam-title { font-size: .9rem; font-weight: 600; color: var(--read-han); margin-bottom: 6px; }
.hc-donam img { width: 100%; max-width: 980px; border: 1px solid var(--read-border-strong); border-radius: 10px; background: #fbf6eb; }
.hc-tb-goal { font-size: .88rem; line-height: 1.5; margin: 4px 0 8px; padding: 8px 10px; border-radius: 8px; background: var(--read-cite-bg); border-left: 3px solid var(--read-han); }
.hc-tb-dao { display: block; font-size: .8rem; color: var(--read-text-dim); font-style: italic; margin-top: 3px; }
.hc-strip { margin-top: 14px; }
.hc-strip-img { width: 100%; max-width: 100%; border: 1px solid var(--read-border); border-radius: 10px; background: #fbf6eb; padding: 4px; box-sizing: border-box; }
.hc-paradigm { margin-top: 14px; font-size: .82rem; color: var(--read-text-dim); font-style: italic; }
.hc-verse { margin-top: 12px; padding: 10px 12px; border: 1px solid var(--read-border); border-radius: 10px; background: var(--read-bg-soft); }
.hc-verse-no { font-weight: 700; color: var(--read-heading); }
.hc-conf { font-size: .7rem; color: var(--read-text-dim); margin-left: 8px; border: 1px solid var(--read-border); border-radius: 6px; padding: 1px 6px; }
.hc-verse-zh { font-size: 1.05rem; margin-top: 4px; color: var(--read-han); }
.hc-verse-vi { margin-top: 4px; font-size: .92rem; color: var(--read-text); }
.hc-verse-meta { margin-top: 4px; font-size: .78rem; color: var(--read-text-dim); }
.hc-verse-row { cursor: pointer; display: flex; gap: 10px; align-items: baseline; flex-wrap: wrap; }
.hc-verse-row:hover { border-color: var(--read-han); background: var(--read-overlay-hover); }
.hc-search-results { margin-top: 10px; }
.hc-pdf-box {
  margin-top: 14px; padding: 10px 12px; border-radius: 10px;
  background: var(--read-bg-soft); border: 1px solid var(--read-border);
  display: flex; flex-wrap: wrap; gap: 8px 14px; align-items: center;
  font-size: .85rem; color: var(--read-text-dim);
}
.hc-pdf-label { font-weight: 600; color: var(--read-text-dim); }
.hc-pdf-link { color: var(--read-link); text-decoration: underline; text-underline-offset: 2px; }
@media (max-width: 640px) {
  .hc-form { flex-direction: column; align-items: stretch; }
  .hc-form label, .hc-grow { width: 100%; min-width: 0; }
  .hc-form input, .hc-sel { width: 100%; min-width: 0; min-height: 44px; box-sizing: border-box; }
  .hc-form button { width: 100%; min-height: 44px; }
}
</style>
