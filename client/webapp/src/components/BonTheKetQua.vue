<script setup>
/**
 * 4 thẻ kết quả đời thường tức thì (decisions/0060 + 0059):
 * - Mặt tiền (0–5 giây đầu): Cái Tôi & Lợi ích năm 2027 theo 4 tuổi × 2 giới, cỡ chữ thoáng +15% cho 56+.
 * - Hậu trường (đóng mặc định): 2 ngăn kéo phía sau mỗi thẻ cho
 *   [Định Lý Trung Đạo & Nguyên lý vận hành] và [Thuật ngữ & Nguồn sách gốc].
 */
import { computed, onBeforeUnmount, reactive, ref, watch } from "vue";
import { BookOpen, ChevronDown, Compass } from "lucide-vue-next";
import { bonTranhBinhPhong } from "../lib/tranhChuTinh.js";
import { giaiMaNguonSach } from "../lib/nguonSachTuVi.js";
import DinhLyInlineDrawer from "./DinhLyInlineDrawer.vue";
import TuViBookSourceModal from "./TuViBookSourceModal.vue";

const props = defineProps({
  tomTat: { type: Object, required: true },
  ten: { type: String, default: "Bạn" },
  sinh: { type: String, default: "" },
  muoiHai: { type: Array, default: () => [] },
  initialCareer: { type: Object, default: null },
  initialCalibration: { type: Object, default: null },
  numerologyContext: { type: Object, default: null },
});
const emit = defineEmits(["xem-cung", "xem-tranh", "update-career", "update-calibration"]);

const tranhThe = computed(() => bonTranhBinhPhong(props.tomTat.bon_the, props.muoiHai));

const thauKinh = computed(() => {
  const tk = props.tomTat?.thau_kinh_0060;
  if (tk && typeof tk === "object") return tk;
  const tmRaw = props.tomTat?.dai_van?.tuoi_mu;
  const tm = tmRaw !== null && tmRaw !== undefined && tmRaw !== "" && typeof tmRaw !== "boolean" ? Number(tmRaw) : NaN;
  if (Number.isFinite(tm) && tm >= 56) {
    return { nhan_ngan: "56+ tuổi · An hòa & Dưỡng sinh", tu_dong_phong_chu: true, ba_diem_cham: [] };
  }
  return null;
});

const dongThongTin = computed(() => {
  const phan = [];
  if (props.tomTat.nam_am) phan.push(`Năm ${props.tomTat.nam_am}`);
  if (props.tomTat.cuc) phan.push(props.tomTat.cuc);
  if (props.sinh) phan.push(props.sinh);
  return phan.join(" · ");
});

const changList = computed(() => {
  const ds = Array.isArray(props.tomTat.cac_chang_dai_van) ? props.tomTat.cac_chang_dai_van : [];
  if (ds.length < 2) return [];
  const startX = 48;
  const endX = 712;
  const step = (endX - startX) / Math.max(1, ds.length - 1);
  return ds.map((c, i) => ({ ...c, x: Math.round(startX + i * step) }));
});

const activeX = computed(() => {
  const hit = changList.value.find((c) => c.dang_di);
  return hit ? hit.x : 48;
});

function hienTenCung(s) {
  return String(s ?? "").replace(/nô bộc/gi, "Cộng sự");
}

function tachDam(text) {
  const s = hienTenCung(text);
  if (!s.includes("**")) return [{ text: s, bold: false }];
  const parts = [];
  const re = /\*\*([^\n]+?)\*\*/g;
  let last = 0;
  let m;
  while ((m = re.exec(s)) !== null) {
    if (m.index > last) parts.push({ text: s.slice(last, m.index), bold: false });
    parts.push({ text: m[1], bold: true });
    last = re.lastIndex;
  }
  if (last < s.length) parts.push({ text: s.slice(last), bold: false });
  return parts.length ? parts : [{ text: s, bold: false }];
}

function tachY(text) {
  const s = hienTenCung(text);
  const m = /^([^,;:]{3,36})([,;:]\s*)(.+)$/.exec(s);
  if (!m || ((m[1].match(/\*\*/g) || []).length % 2 !== 0)) {
    return { dau: "", sau: s };
  }
  return { dau: (m[1] + m[2]).replace(/\*\*([^\n]+?)\*\*/g, "$1"), sau: m[3] };
}

const moNguyenLy = reactive({});
const moNguon = reactive({});
const ungNghiem = reactive({});
const lechLyDo = reactive({});
const daLuuUngNghiem = reactive({});
const vuaLuuUngNghiem = reactive({});
const daAnUngNghiem = reactive({});
const timersUngNghiem = new Map();
const roleChon = ref("");
const nganhChon = ref("");
const anCauNoiNghe = ref(false);
const moChonNghe = ref(false);
const daChonNgheTay = ref(false);

const ROLE_LAYER_TO_BTK = Object.freeze({
  nhan_vien: "nhan_vien_vp",
  sinh_vien: "sinh_vien_chuyen_nghe",
  tu_do: "tu_do_noi_tro",
});
const IND_LAYER_TO_BTK = Object.freeze({
  cong_nghe_sx: "cong_nghe_san_xuat",
  y_duoc_giao_duc: "y_duoc_giao_duc_tu_van",
  nghe_thuat_tt: "nghe_thuat_truyen_thong",
});
const BTK_TO_ROLE_LAYER = Object.freeze({
  nhan_vien_vp: "nhan_vien",
  sinh_vien_chuyen_nghe: "sinh_vien",
  tu_do_noi_tro: "tu_do",
});
const BTK_TO_IND_LAYER = Object.freeze({
  cong_nghe_san_xuat: "cong_nghe_sx",
  y_duoc_giao_duc_tu_van: "y_duoc_giao_duc",
  nghe_thuat_truyen_thong: "nghe_thuat_tt",
});

function chuanMaNghe(raw, aliasMap, list) {
  if (typeof raw !== "string" || !Array.isArray(list)) return "";
  const s = raw.normalize("NFC").trim().toLowerCase();
  if (!s) return "";
  const mapped = Object.hasOwn(aliasMap, s) ? aliasMap[s] : s;
  return list.some((x) => x?.id === mapped) ? mapped : "";
}

function maNgheVeLayer(val, revMap) {
  if (!val) return "";
  return Object.hasOwn(revMap, val) ? revMap[val] : val;
}

function emitCareer() {
  emit("update-career", {
    role: maNgheVeLayer(roleChon.value, BTK_TO_ROLE_LAYER),
    industry: maNgheVeLayer(nganhChon.value, BTK_TO_IND_LAYER),
  });
}

function hydrateCareer() {
  const cn = cauNoiNghe.value;
  const src = props.initialCareer;
  if (!cn || !src || typeof src !== "object") {
    roleChon.value = "";
    nganhChon.value = "";
    return;
  }
  roleChon.value = chuanMaNghe(src.role, ROLE_LAYER_TO_BTK, cn.roles);
  nganhChon.value = chuanMaNghe(src.industry, IND_LAYER_TO_BTK, cn.industries);
}

function chonRole(id) {
  daChonNgheTay.value = true;
  roleChon.value = roleChon.value === id ? "" : id;
  if (roleChon.value && nganhChon.value) moChonNghe.value = false;
  emitCareer();
}

function chonNganh(id) {
  daChonNgheTay.value = true;
  nganhChon.value = nganhChon.value === id ? "" : id;
  if (roleChon.value && nganhChon.value) moChonNghe.value = false;
  emitCareer();
}

function boQuaCauNoiNghe() {
  daChonNgheTay.value = true;
  moChonNghe.value = false;
  anCauNoiNghe.value = true;
}

const daCoDuNghe = computed(() => Boolean(roleChon.value && nganhChon.value && loiDichNghe.value));

function xoaTimersUngNghiem() {
  timersUngNghiem.forEach((tid) => clearTimeout(tid));
  timersUngNghiem.clear();
}

const DANGEROUS_KEYS_0064 = new Set(["__proto__", "constructor", "prototype"]);

function hydrateCalibration() {
  const src = props.initialCalibration?.answered_cards;
  if (!src || typeof src !== "object") return;
  for (const [k, v] of Object.entries(src)) {
    if (DANGEROUS_KEYS_0064.has(k) || !/^[a-z0-9_]{1,40}$/.test(k)) continue;
    if (v !== "dung" && v !== "khac") continue;
    daLuuUngNghiem[k] = v;
    if (!vuaLuuUngNghiem[k]) {
      daAnUngNghiem[k] = true;
    }
  }
}

function henAnUngNghiem(ma) {
  const old = timersUngNghiem.get(ma);
  if (old) clearTimeout(old);
  timersUngNghiem.set(ma, setTimeout(() => {
    vuaLuuUngNghiem[ma] = false;
    daAnUngNghiem[ma] = true;
    timersUngNghiem.delete(ma);
  }, 1500));
}

function chonLyDoLech(ma, id) {
  const next = lechLyDo[ma] === id ? "" : id;
  lechLyDo[ma] = next;
  if (next) {
    vuaLuuUngNghiem[ma] = true;
    henAnUngNghiem(ma);
  } else {
    const old = timersUngNghiem.get(ma);
    if (old) clearTimeout(old);
    timersUngNghiem.delete(ma);
    vuaLuuUngNghiem[ma] = false;
  }
}

onBeforeUnmount(() => {
  xoaTimersUngNghiem();
});
const modalSach = ref({
  open: false,
  title: "",
  citation: "",
  quoteLabel: "Trích dẫn nguồn sách cổ đối chiếu",
  quoteText: "",
  bookId: "",
  pageHint: null,
  sourceNote: "",
  isPd: true,
});

const LY_DO_HOI_KHAC = Object.freeze([
  {
    id: "gio_sinh",
    label: "Chưa chắc giờ sinh",
    phan_hoi: "Chỉ lệch 1 khung giờ sinh là 12 cung đổi vị trí rõ; bạn có thể rà lại ở mục Tìm giờ sinh.",
  },
  {
    id: "tu_ren",
    label: "Mình đã khác xưa",
    phan_hoi: "Lá số chỉ là nền gốc; thói quen và lựa chọn mỗi ngày hoàn toàn có thể chuyển nhịp sống (Trung Đạo).",
  },
  {
    id: "boi_canh",
    label: "Bối cảnh sống khác",
    phan_hoi: "Hoàn cảnh nghề nghiệp và gia đình thời nay khác sách cổ; hãy chỉ giữ ý chạm đúng hiện tại.",
  },
]);

function chonUngNghiem(ma, muc) {
  if (ungNghiem[ma] === muc) {
    const old = timersUngNghiem.get(ma);
    if (old) clearTimeout(old);
    timersUngNghiem.delete(ma);
    delete ungNghiem[ma];
    delete lechLyDo[ma];
    delete daLuuUngNghiem[ma];
    vuaLuuUngNghiem[ma] = false;
    return;
  }
  ungNghiem[ma] = muc;
  if (muc !== "khac") delete lechLyDo[ma];
  daLuuUngNghiem[ma] = muc;
  vuaLuuUngNghiem[ma] = true;
  emit("update-calibration", {
    outcome: muc === "dung" ? "dung" : "chua_khop",
    answered_cards: { ...daLuuUngNghiem },
  });
  if (muc === "dung") {
    henAnUngNghiem(ma);
  } else {
    // Với "Hơi khác", chờ khách chọn 1 lý do rồi mới hẹn 1.5s ẩn hàng nút hỏi.
    const old = timersUngNghiem.get(ma);
    if (old) clearTimeout(old);
    timersUngNghiem.delete(ma);
  }
}

function phanHoiLech(ma) {
  const id = lechLyDo[ma];
  return LY_DO_HOI_KHAC.find((x) => x.id === id)?.phan_hoi || "";
}

const laTreEm = computed(() => thauKinh.value?.khoang_tuoi === "Dưới 18 tuổi");
const cauNoiNghe = computed(() => {
  if (laTreEm.value) return null;
  const cn = props.tomTat?.cau_noi_nghe_6x6;
  if (!cn || typeof cn !== "object" || !cn.theo_cap) return null;
  return cn;
});
const loiDichNghe = computed(() => {
  if (!cauNoiNghe.value || !roleChon.value || !nganhChon.value) return null;
  return cauNoiNghe.value.theo_cap[`${roleChon.value}__${nganhChon.value}`] || null;
});

const SO_HOP_LE_0063 = new Set([1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33]);
const RUT_GON_MASTER_0063 = Object.freeze({ 11: 2, 22: 4, 33: 6 });
const KHAT_TAM_VI_0063 = Object.freeze({
  1: "muốn tự chủ hướng đi và để lại dấu ấn riêng",
  2: "khát một nhịp đồng hành êm, hiểu nhau không cần ồn ào",
  3: "muốn diễn đạt ý tưởng sống động và mang lại niềm vui thật",
  4: "cần nền nếp rõ ràng, cảm giác an toàn và kết quả chắc tay",
  5: "khao khát khoảng thở tự do, trải nghiệm mới và không bị đóng khung",
  6: "mong chăm lo chu toàn cho người thân và giữ hòa khí quanh mình",
  7: "cần khoảng lặng riêng để đào sâu bản chất và hiểu mọi chuyện tận gốc",
  8: "muốn xây dựng thực lực vững, làm chủ nguồn lực và tạo thành quả lớn",
  9: "mong đóng góp điều có ích rộng hơn phạm vi lợi ích cá nhân",
  11: "nhạy cảm trực giác, luôn tìm ý nghĩa tinh thần sâu sau từng biến động",
  22: "ấp ủ dựng một công trình hoặc hệ thống dài hơi có sức lan rộng",
  33: "mang nhu cầu nâng đỡ, lắng nghe và chữa lành rất mạnh từ bên trong",
});
const NHAN_CACH_VI_0063 = Object.freeze({
  1: "chủ động, thẳng thắn và tự tin đứng đầu",
  2: "dịu dàng, biết lắng nghe và dễ tạo cảm giác an tâm",
  3: "hoạt bát, có duyên kể chuyện và dễ khuấy sáng không khí",
  4: "chắc chắn, đáng tin và làm việc theo trình tự",
  5: "nhanh nhạy, hiện đại và thích nghi rất lẹ với thay đổi",
  6: "ấm áp, chu đáo và khiến người khác muốn gửi gắm niềm tin",
  7: "kín đáo, điềm tĩnh và có nét khó đoán khiến người đối diện nể",
  8: "bản lĩnh, quyết đoán và mang dáng dấp người cầm lái",
  9: "khoáng đạt, nhân hậu và dễ nhìn ra bức tranh rộng",
  11: "tinh tế, giàu cảm xúc và dễ khơi cảm hứng cho người gặp lần đầu",
  22: "đĩnh đạc, có tầm vóc và khiến người khác kỳ vọng năng lực tổ chức",
  33: "bao dung, nhẹ nhàng và tạo cảm giác được thấu hiểu ngay khi trò chuyện",
});
const HANH_DONG_TRUC_0063 = Object.freeze({
  dan_dat: "viết ra 1 mục tiêu vừa sức trước khi nhận thêm trách nhiệm mới",
  giu_nen: "nói rõ 1 nhu cầu thật của bản thân thay vì nén lại chờ người khác đoán",
  chieu_sau: "chốt 1 bước hành động nhỏ ngay trong 24 giờ sau khi suy nghĩ đủ sâu",
});

function chuanSo0063(raw) {
  return typeof raw === "number" && Number.isInteger(raw) && SO_HOP_LE_0063.has(raw) ? raw : null;
}

const giaoThoaMenhTen = computed(() => {
  const star = props.tomTat?.chu_tinh_menh_0063;
  const nc = props.numerologyContext;
  if (!star || typeof star !== "object" || !star.label || !nc || typeof nc !== "object") return null;
  const su = chuanSo0063(nc.soul_urge ?? nc.khat_tam);
  const pe = chuanSo0063(nc.personality ?? nc.nhan_cach);
  if (su === null && pe === null) return null;

  let nhan = "Điểm tựa Khát Tâm";
  let than = "";
  if (su !== null && pe !== null) {
    const rSu = Object.hasOwn(RUT_GON_MASTER_0063, su) ? RUT_GON_MASTER_0063[su] : su;
    const rPe = Object.hasOwn(RUT_GON_MASTER_0063, pe) ? RUT_GON_MASTER_0063[pe] : pe;
    const gap = Math.abs(rSu - rPe);
    let giai = "điều bạn thật sự mong và ấn tượng người ngoài nhận ra đi khá sát nhau.";
    nhan = "Trong ngoài một nhịp";
    if (gap >= 6) {
      nhan = "Hai cực đối trọng";
      giai = "bên trong và bên ngoài kéo về hai nhịp khá khác nhau, dễ mỏi nếu cố giữ vai lâu.";
    } else if (gap >= 3) {
      nhan = "Vênh rõ trong–ngoài";
      giai = "người ngoài dễ hiểu nhầm động lực thật nếu bạn chỉ để vỏ ngoài tự lên tiếng.";
    } else if (gap >= 1) {
      nhan = "Lệch nhẹ tự nhiên";
      giai = "có khoảng chuyển mềm giữa lòng riêng và cách xuất hiện; giữ ranh giới nghỉ ngơi là cân.";
    }
    than = `Với cung Mệnh ${star.label} (${star.nhip || ""}), bên trong (Khát Tâm ${su}) bạn ${KHAT_TAM_VI_0063[su]}, còn bên ngoài (Nhân Cách ${pe}) toát vẻ ${NHAN_CACH_VI_0063[pe]}. ${nhan}: ${giai}`;
  } else if (su !== null) {
    than = `Với cung Mệnh ${star.label} (${star.nhip || ""}), bên trong (Khát Tâm ${su}) bạn ${KHAT_TAM_VI_0063[su]}.`;
  } else {
    nhan = "Ấn tượng Nhân Cách";
    than = `Với cung Mệnh ${star.label} (${star.nhip || ""}), vỏ ngoài (Nhân Cách ${pe}) dễ tạo ấn tượng ${NHAN_CACH_VI_0063[pe]}.`;
  }

  let ngheThem = "";
  if (loiDichNghe.value && !laTreEm.value && star.diem_cang) {
    ngheThem = ` Khi đang ở vai ${loiDichNghe.value.wealth_role_label}, lưu ý điểm căng: ${star.diem_cang}.`;
  }
  const hanhDong = Object.hasOwn(HANH_DONG_TRUC_0063, star.axis) ? HANH_DONG_TRUC_0063[star.axis] : HANH_DONG_TRUC_0063.chieu_sau;
  return {
    nhan,
    than: hienTenCung(than + ngheThem),
    buoc: `Giữ 1 khoảnh khắc nói thẳng ý thật với người đáng tin và ${hanhDong}.`,
  };
});

watch(() => props.tomTat, () => {
  xoaTimersUngNghiem();
  Object.keys(moNguyenLy).forEach((k) => delete moNguyenLy[k]);
  Object.keys(moNguon).forEach((k) => delete moNguon[k]);
  Object.keys(ungNghiem).forEach((k) => delete ungNghiem[k]);
  Object.keys(lechLyDo).forEach((k) => delete lechLyDo[k]);
  Object.keys(daLuuUngNghiem).forEach((k) => delete daLuuUngNghiem[k]);
  Object.keys(vuaLuuUngNghiem).forEach((k) => delete vuaLuuUngNghiem[k]);
  Object.keys(daAnUngNghiem).forEach((k) => delete daAnUngNghiem[k]);
  daChonNgheTay.value = false;
  anCauNoiNghe.value = false;
  moChonNghe.value = false;
  modalSach.value.open = false;
  hydrateCareer();
  hydrateCalibration();
}, { immediate: true });

watch(
  () => [props.initialCareer?.role || "", props.initialCareer?.industry || ""],
  () => {
    if (!daChonNgheTay.value) hydrateCareer();
  },
);

watch(
  () => props.initialCalibration?.answered_cards,
  () => {
    hydrateCalibration();
  },
  { deep: true },
);

function khiBatTatNguyenLy(ma, ev) {
  moNguyenLy[ma] = Boolean(ev?.target?.open);
}

function khiBatTatNguon(ma, ev) {
  moNguon[ma] = Boolean(ev?.target?.open);
}

function moNguonThe(the) {
  const nguonArr = Array.isArray(the?.nguon) ? the.nguon.filter(Boolean) : [];
  const tdg = the?.luan_sau_0069?.trich_dan_goc;
  const trichThat = typeof tdg?.trich === "string" ? tdg.trich.trim() : "";
  const nguonTrich = typeof tdg?.nguon === "string" ? tdg.nguon.trim() : "";
  const dau = nguonTrich || nguonArr[0] || "Tử Vi Đẩu Số Toàn Thư";
  const info = giaiMaNguonSach(dau);
  const allNguon = nguonTrich && !nguonArr.includes(nguonTrich)
    ? [nguonTrich, ...nguonArr]
    : nguonArr;
  const quoteText = trichThat
    ? hienTenCung(trichThat).replace(/\*\*([^\n]+?)\*\*/g, "$1")
    : (Array.isArray(the?.tom_tat) ? the.tom_tat.map((y) => hienTenCung(y).replace(/\*\*([^\n]+?)\*\*/g, "$1")).join(" ") : "");
  const quoteLabel = trichThat
    ? (tdg.la_nguyen_van === true
        ? "Trích dẫn nguồn sách cổ đối chiếu"
        : (tdg.nguon_loai === "ban_do_14_sao"
            ? "Căn cứ từ bản đồ 14 sao gốc (Toàn Thư)"
            : "Nội dung tổng hợp đối chiếu (không phải nguyên văn cổ thư)"))
    : "Tóm tắt đang xem (không phải nguyên văn cổ thư)";
  modalSach.value = {
    open: true,
    title: info.title,
    citation: allNguon.map(hienTenCung).join(" · ") || "Đối chiếu từ khung lá số và sách gốc",
    quoteLabel,
    quoteText,
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: `Mảng đang xem: ${hienTenCung(the?.tieu_de || "")}.`,
    isPd: info.isPd,
  };
}
</script>

<template>
  <section
    class="btk"
    :class="{ 'btk-comfort': Boolean(thauKinh?.tu_dong_phong_chu) }"
    aria-label="Bức tranh lá số bằng lời thường"
  >
    <div class="btk-head">
      <div v-if="thauKinh" class="btk-lens">
        <div class="btk-lens-top">
          <span v-if="thauKinh.nhan_ngan" class="btk-stage-pill">{{ hienTenCung(thauKinh.nhan_ngan) }}</span>
          <span v-if="thauKinh.tu_dong_phong_chu" class="btk-comfort-note">Cỡ chữ thoáng (+15%)</span>
        </div>
        <ul v-if="thauKinh.ba_diem_cham?.length" class="btk-lens-points">
          <li v-for="(d, idx) in thauKinh.ba_diem_cham" :key="idx">{{ hienTenCung(d) }}</li>
        </ul>
        <p v-if="thauKinh.loi_ich_2027" class="btk-lens-year">
          <strong>Năm {{ thauKinh.nam_am_xem || "Đinh Mùi" }} {{ thauKinh.nam_xem || 2027 }}:</strong>
          {{ hienTenCung(thauKinh.loi_ich_2027) }}
        </p>
        <p v-if="thauKinh.nuoc_di_tuan_nay" class="btk-lens-move">
          <strong>Một việc tuần này:</strong> {{ hienTenCung(thauKinh.nuoc_di_tuan_nay) }}
        </p>
      </div>

      <p v-if="dongThongTin" class="btk-meta">{{ dongThongTin }}</p>
      <p v-if="tomTat.dai_van" class="btk-van">
        <strong>Chặng {{ tomTat.dai_van.khoang_tuoi }}</strong>
        <span v-if="tomTat.dai_van.tuoi_mu"> ({{ tomTat.dai_van.tuoi_mu }} tuổi âm)</span>:
        trọng tâm xoay quanh <b>{{ hienTenCung(tomTat.dai_van.chu_de_doi_song) }}</b>.
      </p>

      <div v-if="changList.length >= 2" class="btk-timeline-wrap">
        <svg
          class="btk-timeline"
          viewBox="0 0 760 92"
          role="img"
          aria-label="Trục các chặng đại vận mười năm"
        >
          <defs>
            <linearGradient id="btkGoldAxis" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" style="stop-color: var(--read-rule)" />
              <stop offset="65%" style="stop-color: var(--read-han)" />
              <stop offset="100%" style="stop-color: var(--read-vermilion)" />
            </linearGradient>
          </defs>
          <line x1="48" y1="46" x2="712" y2="46" class="btk-axis" />
          <line x1="48" y1="46" :x2="activeX" y2="46" class="btk-axis-done" />
          <g v-for="ch in changList" :key="`${ch.bat_dau}-${ch.cung}`" :class="{ active: ch.dang_di, past: ch.x < activeX }">
            <text :x="ch.x" y="23" text-anchor="middle" class="btk-svg-age">{{ ch.khoang_tuoi }}</text>
            <circle v-if="ch.dang_di" :cx="ch.x" cy="46" r="13" class="btk-svg-halo" />
            <circle :cx="ch.x" cy="46" :r="ch.dang_di ? 6.5 : 4" class="btk-svg-dot" />
            <text :x="ch.x" y="75" text-anchor="middle" class="btk-svg-label">{{ hienTenCung(ch.nhan_ngan || ch.cung_ten) }}</text>
          </g>
        </svg>
      </div>
    </div>

    <div class="btk-grid">
      <article v-for="(the, i) in tomTat.bon_the" :key="the.ma" class="btk-card yi-corners" :style="{ '--stagger': `${i * 55}ms` }">
        <header class="btk-card-head">
          <button
            v-if="tranhThe[i]"
            type="button"
            class="btk-cameo yi-art-mat"
            :aria-label="`Ngắm họa đồ ${tranhThe[i].ten}`"
            @click="emit('xem-tranh', tranhThe[i])"
          >
            <img :src="tranhThe[i].image" :alt="`Họa đồ ${tranhThe[i].ten}`" loading="lazy" decoding="async" />
          </button>
          <div class="btk-head-text">
            <h3>{{ hienTenCung(the.tieu_de) }}</h3>
            <p v-if="the.luan_sau_0069?.nen_tang_la_so" class="btk-0069-meta" data-0069-meta>
              {{ hienTenCung(the.luan_sau_0069.nen_tang_la_so) }}
            </p>
          </div>
        </header>

        <div v-if="the.luan_sau_0069?.hinh_tuong_doi_song" class="btk-0069-imagery" data-0069-imagery>
          <p class="btk-0069-kicker">Hình tượng đời sống</p>
          <p v-if="the.luan_sau_0069.hinh_tuong_doi_song.thien_nhien" class="btk-0069-im-line"><b>Thiên nhiên:</b> {{ hienTenCung(the.luan_sau_0069.hinh_tuong_doi_song.thien_nhien) }}.</p>
          <p v-if="the.luan_sau_0069.hinh_tuong_doi_song.hien_dai_thuan" class="btk-0069-im-line"><b>Đời thường khi thuận:</b> {{ hienTenCung(the.luan_sau_0069.hinh_tuong_doi_song.hien_dai_thuan) }}.</p>
        </div>

        <ul class="btk-list">
          <li v-for="(y, idx) in the.tom_tat" :key="idx">
            <strong v-if="tachY(y).dau" class="btk-lead">{{ tachY(y).dau }}</strong><span><template v-for="(seg, si) in tachDam(tachY(y).sau)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></span>
          </li>
        </ul>

        <ol v-if="the.luan_sau_0069?.mach_nhan_qua" class="btk-0069-chain" data-0069-chain aria-label="Mạch nhân quả 3 mắt xích">
          <li v-if="the.luan_sau_0069.mach_nhan_qua.goc_khi"><strong>Gốc khí:</strong> {{ hienTenCung(the.luan_sau_0069.mach_nhan_qua.goc_khi) }}</li>
          <li v-if="the.luan_sau_0069.mach_nhan_qua.phan_xa"><strong>Phản xạ:</strong> {{ hienTenCung(the.luan_sau_0069.mach_nhan_qua.phan_xa) }}</li>
          <li v-if="the.luan_sau_0069.mach_nhan_qua.diem_vap_va_chuyen_hoa"><strong>Chuyển hóa:</strong> {{ hienTenCung(the.luan_sau_0069.mach_nhan_qua.diem_vap_va_chuyen_hoa) }}</li>
        </ol>

        <p v-if="the.luan_sau_0069?.diem_roi_2027" class="btk-0069-2027" data-0069-2027>
          <strong>Điểm rơi năm nay:</strong> {{ hienTenCung(the.luan_sau_0069.diem_roi_2027) }}
        </p>

        <p class="btk-soi"><b>Tự soi:</b> <template v-for="(seg, si) in tachDam(the.tu_soi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></p>

        <div
          v-if="the.ma === 'cot_cach' && giaoThoaMenhTen"
          class="btk-cb-out btk-mn-out"
          data-menh-numerology
          role="status"
          aria-live="polite"
        >
          <p class="btk-cb-badge"><strong>{{ giaoThoaMenhTen.nhan }}</strong> · Giao thoa Mệnh × Tên</p>
          <p class="btk-cb-text">{{ giaoThoaMenhTen.than }}</p>
          <p class="btk-cb-move"><b>Điểm cân bằng:</b> {{ giaoThoaMenhTen.buoc }}</p>
        </div>

        <div
          v-if="the.ma === 'viec_tien' && cauNoiNghe"
          class="btk-career-bridge"
          data-career-bridge
        >
          <template v-if="daCoDuNghe && !moChonNghe">
            <div class="btk-cb-out" data-career-saved role="status" aria-live="polite">
              <div class="btk-cb-head">
                <p class="btk-cb-badge">
                  <strong>{{ loiDichNghe.wealth_role_label }}</strong>
                  <span v-if="loiDichNghe.element_pair"> · {{ loiDichNghe.element_pair }}</span>
                </p>
                <button
                  type="button"
                  class="btk-cb-skip btk-cb-change"
                  data-career-change
                  @click="moChonNghe = true"
                >Đổi nghề</button>
              </div>
              <p class="btk-cb-text">{{ hienTenCung(loiDichNghe.loi_dich_lop_1) }}</p>
              <p class="btk-cb-warn"><b>Dấu hiệu quá tải:</b> {{ hienTenCung(loiDichNghe.tin_hieu_qua_tai) }}</p>
              <p class="btk-cb-move"><b>Việc nghề tuần này:</b> {{ hienTenCung(loiDichNghe.nuoc_di_nghe_tuan_nay) }}</p>
            </div>
          </template>
          <template v-else-if="!anCauNoiNghe">
            <div class="btk-cb-head">
              <span class="btk-cb-title">Đổi giọng theo đúng việc đang làm</span>
              <button type="button" class="btk-cb-skip" @click="boQuaCauNoiNghe">Để lúc khác</button>
            </div>
            <div class="btk-cb-chips" role="group" aria-label="Chọn vị thế công việc">
              <button
                v-for="r in cauNoiNghe.roles"
                :key="r.id"
                type="button"
                class="btk-cb-chip"
                :class="{ active: roleChon === r.id }"
                :aria-pressed="roleChon === r.id"
                @click="chonRole(r.id)"
              >{{ r.label }}</button>
            </div>
            <div class="btk-cb-chips" role="group" aria-label="Chọn nhóm ngành">
              <button
                v-for="ind in cauNoiNghe.industries"
                :key="ind.id"
                type="button"
                class="btk-cb-chip"
                :class="{ active: nganhChon === ind.id }"
                :aria-pressed="nganhChon === ind.id"
                @click="chonNganh(ind.id)"
              >{{ ind.label }}</button>
            </div>
            <p v-if="roleChon || nganhChon" class="btk-cb-hint">
              Chọn thêm {{ roleChon ? "nhóm ngành" : "vị thế" }} để đổi giọng ngay tại chỗ.
            </p>
          </template>
          <button v-else type="button" class="btk-cb-skip" @click="anCauNoiNghe = false">
            Chỉnh theo nghề đang làm
          </button>
        </div>

        <template v-if="!daAnUngNghiem[the.ma]">
          <div class="btk-un" :data-ung-nghiem="the.ma" role="group" aria-label="Phản hồi độ khớp tại chỗ">
            <button
              type="button"
              class="btk-un-btn"
              :class="{ active: ungNghiem[the.ma] === 'dung' }"
              :aria-pressed="ungNghiem[the.ma] === 'dung'"
              @click="chonUngNghiem(the.ma, 'dung')"
            >Đúng với mình</button>
            <button
              type="button"
              class="btk-un-btn"
              :class="{ active: ungNghiem[the.ma] === 'khac' }"
              :aria-pressed="ungNghiem[the.ma] === 'khac'"
              @click="chonUngNghiem(the.ma, 'khac')"
            >Hơi khác</button>
          </div>
          <p v-if="vuaLuuUngNghiem[the.ma]" class="btk-un-saved" data-ung-nghiem-saved role="status" aria-live="polite">
            ✓ Đã lưu vào hồ sơ
          </p>
          <p v-if="ungNghiem[the.ma] === 'dung'" class="btk-un-msg" role="status" aria-live="polite">
            Ghi nhận điểm chạm này — bạn có thể mở 2 ngăn kéo bên dưới để xem nguyên lý và trang sách gốc.
          </p>
          <div v-else-if="ungNghiem[the.ma] === 'khac'" class="btk-un-khac">
            <div class="btk-cb-chips" role="group" aria-label="Lý do thấy hơi khác">
              <button
                v-for="ld in LY_DO_HOI_KHAC"
                :key="ld.id"
                type="button"
                class="btk-cb-chip"
                :class="{ active: lechLyDo[the.ma] === ld.id }"
                :aria-pressed="lechLyDo[the.ma] === ld.id"
                @click="chonLyDoLech(the.ma, ld.id)"
              >{{ ld.label }}</button>
            </div>
            <p v-if="phanHoiLech(the.ma)" class="btk-un-msg" role="status" aria-live="polite">
              {{ phanHoiLech(the.ma) }}
            </p>
          </div>
        </template>

        <div class="btk-drawers" role="group" aria-label="Khám phá học thuật và nguồn sách">
          <details
            class="btk-drawer btk-drawer-dlg"
            :open="Boolean(moNguyenLy[the.ma])"
            @toggle="khiBatTatNguyenLy(the.ma, $event)"
          >
            <summary class="btk-drawer-sum">
              <Compass :size="15" aria-hidden="true" />
              <span>Định Lý Trung Đạo &amp; Nguyên lý vận hành</span>
            </summary>
            <div class="btk-drawer-body">
              <DinhLyInlineDrawer :open="Boolean(moNguyenLy[the.ma])" :context-key="the.ma" :toi-da="2" />
            </div>
          </details>

          <details
            class="btk-drawer btk-drawer-src"
            :open="Boolean(moNguon[the.ma])"
            @toggle="khiBatTatNguon(the.ma, $event)"
          >
            <summary class="btk-drawer-sum">
              <BookOpen :size="15" aria-hidden="true" />
              <span>Thuật ngữ &amp; Nguồn sách gốc</span>
              <span class="btk-src-badge">{{ the.nguon?.length ? `${the.nguon.length} căn cứ` : "Khung lá số" }}</span>
            </summary>
            <div class="btk-drawer-body btk-drawer-actions">
              <button
                type="button"
                class="btk-pill btk-pill-src"
                @click="moNguonThe(the)"
              >
                <BookOpen :size="15" aria-hidden="true" />
                Mở nguồn sách &amp; trích dẫn gốc
              </button>
              <button type="button" class="btk-link" @click="emit('xem-cung', the.cung_goc)">
                Xem căn cứ cung này
                <ChevronDown :size="16" class="btk-link-ic" />
              </button>
            </div>
          </details>
        </div>
      </article>
    </div>

    <p v-if="tomTat.loi_nhac" class="btk-note">{{ hienTenCung(tomTat.loi_nhac) }}</p>

    <TuViBookSourceModal
      :open="modalSach.open"
      :title="modalSach.title"
      :citation="modalSach.citation"
      :quote-label="modalSach.quoteLabel"
      :quote-text="modalSach.quoteText"
      :book-id="modalSach.bookId"
      :page-hint="modalSach.pageHint"
      :source-note="modalSach.sourceNote"
      :is-pd="modalSach.isPd"
      :comfort="Boolean(thauKinh?.tu_dong_phong_chu)"
      @close="modalSach.open = false"
    />
  </section>
</template>

<style scoped>
@keyframes yiCardIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}
@keyframes yiPulseHalo {
  0%, 100% { opacity: 0.42; transform: scale(1); }
  50% { opacity: 0.85; transform: scale(1.18); }
}

.btk {
  --btk-scale: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.btk-comfort {
  --btk-scale: 1.15;
}
.btk-head {
  display: flex;
  flex-direction: column;
  gap: 10px;
  padding: 20px 24px 18px;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  border-top: 2px solid var(--read-rule);
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
}
.btk-lens {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--read-border);
}
.btk-lens-top {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
}
.btk-stage-pill {
  display: inline-flex;
  align-items: center;
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid var(--read-rule);
  background: var(--read-cite-bg);
  color: var(--read-han);
  font-size: calc(0.84rem * var(--btk-scale, 1));
  font-weight: 700;
}
.btk-comfort-note {
  font-size: calc(0.8rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
}
.btk-lens-points {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: calc(0.96rem * var(--btk-scale, 1));
  color: var(--read-heading);
  line-height: 1.48;
}
.btk-lens-points li::marker {
  color: var(--read-vermilion);
}
.btk-lens-year,
.btk-lens-move {
  margin: 0;
  font-size: calc(0.94rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
  max-width: 68ch;
}
.btk-lens-move {
  padding: 8px 12px;
  border-left: 3px solid var(--read-vermilion);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  color: var(--read-heading);
}
.btk-meta {
  margin: 0;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  font-weight: 600;
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-van {
  margin: 0;
  font-size: calc(1.05rem * var(--btk-scale, 1));
  color: var(--read-text-soft);
  line-height: 1.55;
  max-width: 65ch;
}
.btk-van strong {
  color: var(--read-han);
  font-weight: 700;
}
.btk-van b {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-timeline-wrap {
  margin-top: 8px;
  padding-top: 14px;
  border-top: 1px solid var(--read-border);
  width: 100%;
  overflow-x: auto;
}
.btk-timeline {
  display: block;
  width: 100%;
  min-width: 560px;
  height: auto;
  overflow: visible;
}
.btk-axis {
  stroke: var(--read-border-strong);
  stroke-width: 1.5;
}
.btk-axis-done {
  stroke: url(#btkGoldAxis);
  stroke-width: 2.2;
  stroke-linecap: round;
}
.btk-svg-age {
  font-family: var(--font-sans);
  font-size: calc(13px * var(--btk-scale, 1));
  fill: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-svg-label {
  font-family: var(--font-display);
  font-size: calc(13px * var(--btk-scale, 1));
  fill: var(--read-text-soft);
}
.btk-svg-dot {
  fill: var(--read-surface-elevated);
  stroke: var(--read-rule);
  stroke-width: 1.6;
}
g.past .btk-svg-dot {
  fill: var(--read-han);
  stroke: var(--read-surface);
  stroke-width: 1.4;
}
.btk-svg-halo {
  fill: var(--read-vermilion-soft);
  stroke: var(--read-vermilion);
  stroke-width: 1.4;
  transform-box: fill-box;
  transform-origin: center;
  animation: yiPulseHalo 2.6s ease-in-out infinite;
}
g.active .btk-svg-age {
  fill: var(--read-vermilion-text);
  font-weight: 700;
}
g.active .btk-svg-dot {
  fill: var(--read-vermilion);
  stroke: var(--read-surface-elevated);
  stroke-width: 2;
}
g.active .btk-svg-label {
  fill: var(--read-heading);
  font-weight: 700;
}

.btk-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 16px;
}
@media (min-width: 720px) {
  .btk-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
.btk-card {
  position: relative;
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding: 20px 22px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  box-shadow: var(--read-shadow-card);
  color: var(--read-text);
  animation: yiCardIn 280ms var(--ease-out-quart) both;
  animation-delay: var(--stagger, 0ms);
  transition: transform 200ms var(--ease-out-quart),
              border-color 200ms var(--ease-out-quart),
              box-shadow 200ms var(--ease-out-quart);
}
.btk-card:hover {
  transform: translateY(-2px);
  border-color: var(--read-rule);
}
.btk-card-head {
  display: flex;
  align-items: center;
  gap: 14px;
  padding-bottom: 13px;
  border-bottom: 1px solid var(--read-border);
}
.btk-cameo {
  width: 50px;
  height: 75px;
  flex: none;
  padding: 3px;
  border-radius: 4px;
  cursor: pointer;
  overflow: hidden;
  transition: transform 180ms var(--ease-out-quart), border-color 180ms var(--ease-out-quart);
}
.btk-cameo:hover,
.btk-cameo:focus-visible {
  transform: scale(1.04);
  border-color: var(--read-han);
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
}
.btk-cameo img {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 2px;
}
.btk-head-text {
  display: flex;
  flex-direction: column;
  justify-content: center;
  min-width: 0;
}
.btk-card-head h3 {
  margin: 0;
  font-family: var(--font-display);
  font-size: calc(1.22rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-heading);
  line-height: 1.28;
}
.btk-list {
  margin: 0;
  padding-left: 18px;
  display: flex;
  flex-direction: column;
  gap: 9px;
  font-size: calc(0.98rem * var(--btk-scale, 1));
  line-height: 1.58;
  color: var(--read-text-soft);
}
.btk-list li::marker {
  color: var(--read-han);
}
.btk-lead {
  color: var(--read-heading);
  font-weight: 700;
}
.btk-soi {
  margin: auto 0 0;
  padding: 10px 14px;
  border-left: 3px solid var(--read-rule);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  color: var(--read-text-soft);
  line-height: 1.55;
}
.btk-soi b {
  color: var(--read-han);
}
.btk-career-bridge {
  display: flex;
  flex-direction: column;
  gap: 8px;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
}
.btk-cb-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.btk-cb-title {
  font-size: calc(0.84rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-heading);
}
.btk-cb-skip {
  min-height: 44px;
  padding: 4px 10px;
  border: 0;
  background: transparent;
  color: var(--read-text-dim);
  font: inherit;
  font-size: calc(0.8rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
  text-decoration: underline;
  text-underline-offset: 3px;
}
.btk-cb-skip:focus-visible {
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
  border-radius: 4px;
}
.btk-cb-change {
  font-size: calc(0.78rem * var(--btk-scale, 1));
  padding: 6px 10px;
  min-height: 44px;
}
.btk-un-saved {
  margin: 0;
  font-size: calc(0.82rem * var(--btk-scale, 1));
  font-weight: 600;
  color: var(--read-jade-soft);
}
.btk-cb-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.btk-cb-chip {
  min-height: 44px;
  padding: 6px 10px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-text-soft);
  font: inherit;
  font-size: calc(0.78rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.btk-cb-chip.active {
  border-color: var(--read-vermilion);
  background: var(--read-cite-bg);
  color: var(--read-heading);
}
.btk-cb-chip:focus-visible {
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
}
.btk-cb-out {
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding: 10px 12px;
  border-left: 3px solid var(--read-vermilion);
  background: var(--read-cite-bg);
  border-radius: 0 8px 8px 0;
}
.btk-cb-badge,
.btk-cb-text,
.btk-cb-warn,
.btk-cb-move,
.btk-cb-hint {
  margin: 0;
  font-size: calc(0.86rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
}
.btk-cb-badge,
.btk-cb-move {
  color: var(--read-heading);
}
.btk-cb-hint {
  color: var(--read-text-dim);
}
.btk-un {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.btk-un-btn {
  min-height: 44px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-text-soft);
  font: inherit;
  font-size: calc(0.82rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.btk-un-btn.active {
  border-color: var(--read-rule);
  background: var(--read-cite-bg);
  color: var(--read-han);
}
.btk-un-btn:focus-visible {
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
}
.btk-un-khac {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.btk-un-msg {
  margin: 0;
  padding: 8px 10px;
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
  border-radius: 0 8px 8px 0;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft);
}
.btk-drawers {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.btk-drawer {
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-bg-soft);
}
.btk-drawer-src {
  background: var(--read-cite-bg);
}
.btk-drawer-sum {
  display: flex;
  align-items: center;
  gap: 8px;
  min-height: 44px;
  padding: 8px 12px;
  cursor: pointer;
  list-style: none;
  font-size: calc(0.86rem * var(--btk-scale, 1));
  font-weight: 600;
  color: var(--read-heading);
}
.btk-drawer-sum::-webkit-details-marker {
  display: none;
}
.btk-drawer-sum:focus-visible {
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
  border-radius: 8px;
}
.btk-src-badge {
  margin-left: auto;
  font-size: calc(0.78rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
  font-variant-numeric: tabular-nums;
}
.btk-drawer-body {
  padding: 0 12px 12px;
}
.btk-drawer-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.btk-pill {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 6px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  color: var(--read-han);
  font: inherit;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.btk-pill:hover,
.btk-pill:focus-visible {
  border-color: var(--read-rule);
  outline: 2px solid var(--read-rule);
  outline-offset: 1px;
}
.btk-link {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  min-height: 44px;
  padding: 4px 0;
  border: 0;
  background: transparent;
  color: var(--read-han);
  font: inherit;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  font-weight: 700;
  cursor: pointer;
  transition: color 160ms var(--ease-out-quart);
}
.btk-link-ic {
  transition: transform 180ms var(--ease-out-quart);
}
.btk-link:hover,
.btk-link:focus-visible {
  color: var(--read-heading);
  text-decoration: underline;
  text-underline-offset: 4px;
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
  border-radius: 4px;
}
.btk-card:hover .btk-link-ic {
  transform: translateY(2px);
}
.btk-note {
  margin: 0;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
}
.btk-0069-meta {
  margin: 4px 0 0;
  font-size: calc(0.8rem * var(--btk-scale, 1));
  line-height: 1.4;
  color: var(--read-text-dim);
}
.btk-0069-imagery {
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.btk-0069-kicker {
  margin: 0;
  font-size: calc(0.75rem * var(--btk-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  color: var(--read-han);
}
.btk-0069-im-line {
  margin: 0;
  font-size: calc(0.86rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: var(--read-text-soft);
}
.btk-0069-im-line b {
  color: var(--read-heading);
}
.btk-0069-chain {
  margin: 0;
  padding: 10px 12px 10px 28px;
  border-radius: 8px;
  border-left: 3px solid var(--read-jade-soft);
  background: var(--read-bg-soft);
  display: flex;
  flex-direction: column;
  gap: 6px;
  font-size: calc(0.875rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft);
}
.btk-0069-chain strong {
  color: var(--read-heading);
}
.btk-0069-2027 {
  margin: 0;
  padding: 9px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface-elevated);
  font-size: calc(0.86rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: var(--read-text);
}
.btk-0069-2027 strong {
  color: var(--read-han);
}
@media (max-width: 560px) {
  .btk-head { padding: 16px 18px; }
  .btk-card { padding: 18px; }
}
@media (prefers-reduced-motion: reduce) {
  .btk-card,
  .btk-svg-halo {
    animation: none;
  }
  .btk-card,
  .btk-cameo,
  .btk-link,
  .btk-link-ic {
    transition: none;
  }
  .btk-card:hover,
  .btk-cameo:hover,
  .btk-cameo:focus-visible,
  .btk-card:hover .btk-link-ic {
    transform: none;
  }
}
</style>
