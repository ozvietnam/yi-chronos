<script setup>
import { ref, computed, watch } from "vue";
import { muiDangNhap } from "../lib/dongHo.js";
import { loiDeHieu } from "../lib/loiDeHieu.js";
import { layHinhTuongHanh } from "../lib/nguHanhHinhTuong.js";
import { layHinhTuongQuai } from "../lib/batQuaiHinhTuong.js";
import GioDongHo from "./GioDongHo.vue";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const STEMS = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"];
const BRANCHES = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

const activeTab = ref("dln");
const modeDln = ref("datetime");
const modeThaiAt = ref("nien_gia");
const now = new Date();
const hai = (n) => String(n ?? "").padStart(2, "0");
const defaultDatetime = `${now.getFullYear()}-${hai(now.getMonth() + 1)}-${hai(now.getDate())}T20:00`;
const dlnDatetime = ref(defaultDatetime);
const thaiAtDatetime = ref(defaultDatetime);
const dayStem = ref("Giáp");
const dayBranch = ref("Tý");
const hourBranch = ref("Tý");
const nguyetTuong = ref("Hợi");
const thaiAtYear = ref(now.getFullYear());

const dlnResult = ref(null);
const thaiAtResult = ref(null);
const loading = ref(false);
const error = ref("");
let reqSeq = 0;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);
const asText = (v) => (typeof v === "string" ? v.trim() : "");
const asNumText = (v) => (typeof v === "number" && Number.isFinite(v) ? String(v) : asText(v));
const asTextList = (v) => (Array.isArray(v) ? v.map(asText).filter(Boolean) : []);
const locNhanNguon = (v) => asText(v).replace(/PUBLIC[-_\s]+DOMAIN/gi, "cổ thư phạm vi công cộng");
const stripHan = (v) => {
  const s = asText(v).replace(/[\u4e00-\u9fff]+/g, "");
  const isSep = (c) => c === "·" || c === "," || c === ";" || c === "-" || /\s/.test(c);
  let out = "";
  let inParen = false;
  let buf = "";
  for (let i = 0; i < s.length; i += 1) {
    const ch = s[i];
    if (ch === "(") {
      if (inParen) out += `(${buf}`;
      inParen = true;
      buf = "";
    } else if (ch === ")" && inParen) {
      let lo = 0;
      let hi = buf.length;
      while (lo < hi && isSep(buf[lo]) && !(buf[lo] === "-" && lo + 1 < hi && /\d/.test(buf[lo + 1]))) lo += 1;
      while (hi > lo && isSep(buf[hi - 1])) hi -= 1;
      if (lo < hi) out += `(${buf.slice(lo, hi)})`;
      inParen = false;
      buf = "";
    } else if (inParen) {
      buf += ch;
    } else {
      out += ch;
    }
  }
  if (inParen) out += `(${buf}`;
  return out.replace(/\s{2,}/g, " ").trim().replace(/·+$/g, "").trim();
};
const appendText = (list, label, value) => {
  const clean = asText(value);
  if (clean) list.push(label ? `${label}: ${clean}` : clean);
};

const DLN_NGUON_LIST = [
  {
    kind: "book",
    id: "ky-mon-dai-luc-nham-chi-nam-pd",
    title: "Lục Nhâm Chỉ Nam & Đại Toàn — Cửu Tông Môn Cốt Yếu",
    era: "Minh–Thanh",
    license: "cổ thư phạm vi công cộng",
    quote: "Lấy ngày giờ làm gốc (Can là dương, Chi là âm), an Thiên Địa Bàn theo phép ký cung để lập Tứ Khóa và Tam Truyền.",
  },
  {
    kind: "book",
    id: "ky-mon-luc-nham-dai-toan-quyen-1-2-pd",
    title: "Khâm Định Lục Nhâm Đại Toàn (Quyển 1–2)",
    era: "Minh–Thanh",
    license: "cổ thư phạm vi công cộng",
    quote: "Quyển 1–2 bản Tứ Khố: trình bày thập can ký cung và quy tắc khởi truyền, mở đầu bằng phép Tặc Khắc.",
  },
];

const THAI_AT_NGUON_LIST = [
  {
    kind: "book",
    id: "ky-mon-thai-at-kim-kinh-thuc-kinh-pd",
    title: "Thái Ất Kim Kính Thức Kinh — Thiên Nhân Địa Tam Tài",
    era: "Đường",
    license: "cổ thư phạm vi công cộng",
    quote: "Vương Hi Minh trình bày phép tính chu kỳ Thượng Nguyên Giáp Tý và cách xác định vị trí Thái Ất theo lịch pháp.",
  },
  {
    kind: "book",
    id: "ky-mon-thai-at-bi-thu-vuong-ta-pd",
    title: "Thái Ất Bí Thư Toàn Tập (Tống Vương Tá)",
    era: "Tống · bản 1588",
    license: "cổ thư phạm vi công cộng",
    quote: "Khảo đính 72 cục Âm Dương, vị trí Thái Ất cùng Văn Xương, Thủy Kích và các toán số Chủ — Khách.",
  },
];

const dlnDualCard = computed(() => {
  const first = dlnResult.value?.tam_truyen?.[0];
  return first ? layHinhTuongHanh(first.ngu_hanh) : null;
});
const thaiAtDualCard = computed(() => {
  const rawTen = typeof thaiAtResult.value?.thai_at?.ten === "string"
    ? thaiAtResult.value.thai_at.ten.trim()
    : "";
  const token = rawTen ? rawTen.split(/\s|\(/)[0] : "";
  if (!token || /^[1-8]$/.test(token)) return null;
  return layHinhTuongQuai(token);
});

const dlnReading = computed(() => asPlainObj(dlnResult.value?.reading_3_layers));

const dlnDrawer = computed(() => {
  const res = dlnResult.value;
  if (!res) return null;
  const tongMon = asText(res.tong_mon);
  const inp = asPlainObj(res.inputs);
  const dayGz = asText(inp?.day_ganzhi);
  const ntName = stripHan(inp?.nguyet_tuong_name);
  const tkList = asTextList(res.tuan_khong);
  const ttArr = Array.isArray(res.tam_truyen) ? res.tam_truyen.filter(asPlainObj) : [];
  const tkArr = Array.isArray(res.tu_khoa) ? res.tu_khoa.filter(asPlainObj) : [];
  const so = ttArr[0] || null;
  const ttChain = ttArr
    .map((t) => [asText(t.bac), asText(t.chi)].filter(Boolean).join(" "))
    .filter(Boolean)
    .join(" → ");
  const l1 = dlnL1.value;
  const l2 = dlnL2.value;
  const l3 = dlnL3.value;

  const summaryParts = [];
  if (dayGz || so) {
    summaryParts.push(
      `Bàn ngày ${dayGz || "đang xem"}${asText(so?.chi) ? `, Sơ Truyền tại ${asText(so.chi)}` : ""}${asText(so?.ngu_hanh) ? ` (hành ${asText(so.ngu_hanh)})` : ""}${asText(so?.thien_tuong) ? `, gặp ${asText(so.thien_tuong)}` : ""}.`,
    );
  }
  if (ttChain) summaryParts.push(`Mạch Tam Truyền: ${ttChain}.`);

  const l1Title = stripHan(l1?.title);
  const l1Mood = stripHan(l1?.openingMood);
  const l1Summary = stripHan(l1?.summary);
  const l1NhipChinh = stripHan(l1?.nhipChinh2027);
  const l1FirstStepTip = stripHan(l1?.steps?.[0]?.goiY);
  const tomTatParts = [];
  if (l1Mood) tomTatParts.push(l1Mood);
  if (l1Summary) tomTatParts.push(l1Summary);
  if (!l1Summary && summaryParts.length) tomTatParts.push(...summaryParts);

  const actionFromNhip = Boolean(l1NhipChinh);
  const actionFromFirstTip = !actionFromNhip && Boolean(l1FirstStepTip);
  const goiYHanhDong = l1NhipChinh
    || l1FirstStepTip
    || (dlnDualCard.value?.cam_lai
      ? dlnDualCard.value.cam_lai
      : "Đi theo thứ tự mở đầu, chuyển tiếp và thu hoạch tương ứng ba bước Tam Truyền.");

  const chiTietNguyenLy = [];
  if (tongMon && !l2?.tongMonSummary.includes(tongMon)) {
    chiTietNguyenLy.push(`Phép khởi truyền áp dụng: ${tongMon}.`);
  }
  if (ntName && !l2?.thienDiaSummary.includes(ntName)) {
    chiTietNguyenLy.push(`Nguyệt Tướng đang đặt trên bàn: ${ntName}.`);
  }
  if (tkArr.length && !l2?.tuKhoaList.length) {
    chiTietNguyenLy.push(`Tứ Khóa lập đủ ${tkArr.length} khóa đối chiếu tương tác trên dưới.`);
  }
  if (tkList.length && !l2?.tuanKhongSummary) {
    chiTietNguyenLy.push(`Tuần Không của ngày: ${tkList.join(", ")}.`);
  }
  if (l1) {
    if (l1.steps.length) {
      for (const step of l1.steps) {
        const stepHeadline = [step.title, step.detail].filter(Boolean).join(" — ");
        const stepTip = step.goiY && !(actionFromFirstTip && step.key === l1.steps[0]?.key)
          ? `(Gợi ý: ${step.goiY})`
          : "";
        const stepLine = [stepHeadline, stepTip].filter(Boolean).join(" ");
        if (stepLine) chiTietNguyenLy.push(`${step.buoc}: ${stepLine}`);
      }
    }
    appendText(chiTietNguyenLy, "Mạch vận hành", l1.machVanHanh);
    appendText(chiTietNguyenLy, "Điểm dừng kiểm tra", l1.diemDung);
    if (l1.nhipChinh2027 && !actionFromNhip) {
      appendText(chiTietNguyenLy, "Nhịp chính 2027", l1.nhipChinh2027);
    }
    appendText(chiTietNguyenLy, "Giới hạn diễn giải", l1.ranhGioi);
  }
  if (l2) {
    appendText(chiTietNguyenLy, "", l2.title);
    appendText(chiTietNguyenLy, "Tông Môn", l2.tongMonSummary);
    appendText(chiTietNguyenLy, "Thiên – Địa bàn", l2.thienDiaSummary);
    appendText(chiTietNguyenLy, "Tương tác ngũ hành", l2.nguHanhSummary);
    appendText(chiTietNguyenLy, "Tuần Không", l2.tuanKhongSummary);
    appendText(chiTietNguyenLy, "Thần Tướng chủ đạo", l2.thanTuongSummary);
    for (const t of l2.tamTruyenList) {
      const core = [t.chi, t.nguHanh, t.lucThan, t.thienTuong].filter(Boolean).join(" · ");
      const flags = [
        t.isTuanKhong ? "chạm Tuần Không" : "",
        t.chuyenTiep ? `chuyển tiếp: ${t.chuyenTiep}` : "",
      ].filter(Boolean).join(" · ");
      chiTietNguyenLy.push(`Tam Truyền — ${t.bac}: ${core}${flags ? ` (${flags})` : ""}`);
    }
    for (const k of l2.tuKhoaList) {
      const pair = [k.duoi, k.tren].filter(Boolean).join(" / ");
      const hanhPair = k.hanhDuoi || k.hanhTren
        ? ` (${[k.hanhDuoi, k.hanhTren].filter(Boolean).join(" → ")})`
        : "";
      const extras = [k.quanHe, k.tuongTac, k.thienTuong].filter(Boolean).join(" · ");
      chiTietNguyenLy.push(`Tứ Khóa — ${k.nhan}: ${pair}${hanhPair}${extras ? ` · ${extras}` : ""}`);
    }
  }
  if (!l1?.ranhGioi) {
    chiTietNguyenLy.push("Phép xoay vòng dư trên 720 khóa phục vụ khảo cứu cấu trúc lịch pháp, không phán định cứng việc lành dữ.");
  }

  const nguonList = [...DLN_NGUON_LIST];
  if (l3) {
    const quoteParts = [];
    if (l3.sourceName && l3.title) quoteParts.push(`Nguồn gốc: ${l3.sourceName}.`);
    if (l3.dongTruyenThong) quoteParts.push(`Dòng truyền thống: ${l3.dongTruyenThong}.`);
    if (l3.nguyenTac) quoteParts.push(`Nguyên tắc tham chiếu: ${l3.nguyenTac}`);
    if (l3.coCheList.length) quoteParts.push(`Cơ chế cài đặt: ${l3.coCheList.join(" ")}`);
    if (l3.luuY) quoteParts.push(`Giới hạn diễn giải: ${l3.luuY}`);
    if (l3.ghiChu) quoteParts.push(l3.ghiChu);
    nguonList.push({
      title: l3.title || l3.sourceName || "Thông tin nguồn cổ truyền của khóa đang xem",
      license: l3.licenseLabel,
      quote: quoteParts.join(" "),
    });
  }

  return {
    tieuDe: l1Title || (tongMon ? `Đại Lục Nhâm trong 10 giây — ${tongMon}` : "Đại Lục Nhâm trong 10 giây"),
    tomTat10s: tomTatParts.join(" ") || "Quan sát ba chặng Tam Truyền và bốn khóa đối chiếu trên bàn Đại Lục Nhâm.",
    goiYHanhDong,
    nguyenLy: "Đại Lục Nhâm đặt Thiên Bàn (theo Nguyệt Tướng) chồng lên Địa Bàn (theo giờ chiêm) để dựng Tứ Khóa và lọc ra Tam Truyền theo 9 phép Tông Môn.",
    chiTietNguyenLy,
    nguonList,
  };
});
const dlnL1 = computed(() => {
  const o = asPlainObj(dlnReading.value?.layer_1_doi_thuong);
  if (!o) return null;
  const rawSteps = asPlainObj(o.nhip_3_buoc);
  const steps = rawSteps
    ? [
        ["mo_dau", "Mở đầu"],
        ["chuyen_tiep", "Chuyển tiếp"],
        ["thu_hoach", "Thu hoạch"],
      ]
        .map(([key, fallbackLabel]) => {
          const item = asPlainObj(rawSteps[key]);
          if (!item) return null;
          const buoc = asText(item.buoc) || fallbackLabel;
          const title = asText(item.title_vi);
          const detail = asText(item.detail_vi);
          const goiY = asText(item.goi_y_thuc_hanh_vi);
          if (!title && !detail && !goiY) return null;
          return { key, buoc, title, detail, goiY };
        })
        .filter(Boolean)
    : [];
  const data = {
    title: asText(o.title_vi),
    openingMood: asText(o.opening_mood_vi),
    summary: asText(o.summary_vi),
    steps,
    machVanHanh: asText(o.mach_van_hanh_vi),
    nhipChinh2027: asText(o.nhip_chinh_2027_vi),
    diemDung: asText(o.diem_dung_kiem_tra_vi),
    ranhGioi: asText(o.ranh_gioi_vi),
  };
  const hasAny =
    data.title ||
    data.openingMood ||
    data.summary ||
    data.steps.length > 0 ||
    data.machVanHanh ||
    data.nhipChinh2027 ||
    data.diemDung ||
    data.ranhGioi;
  return hasAny ? data : null;
});

const dlnL2 = computed(() => {
  const o = asPlainObj(dlnReading.value?.layer_2_cau_truc);
  if (!o) return null;
  const tm = asPlainObj(o.tong_mon);
  const tdb = asPlainObj(o.thien_dia_ban);
  const ttNh = asPlainObj(o.tuong_tac_ngu_hanh);
  const tk = asPlainObj(o.tuan_khong);
  const thanTuong = asPlainObj(o.than_tuong_chu_dao);
  const rawPhanBo = asPlainObj(ttNh?.phan_bo_hanh_tam_truyen);
  const phanBo = rawPhanBo
    ? Object.entries(rawPhanBo)
        .map(([k, v]) => {
          const val = asNumText(v);
          return k.trim() && val ? `${k.trim()}: ${val}` : "";
        })
        .filter(Boolean)
        .join(" · ")
    : "";
  const tuKhoaList = Array.isArray(o.tu_khoa_phan_tich)
    ? o.tu_khoa_phan_tich
        .map((raw, idx) => {
          const item = asPlainObj(raw);
          if (!item) return null;
          const duoi = asText(item.duoi);
          const tren = asText(item.tren);
          const hanhDuoi = asText(item.hanh_duoi);
          const hanhTren = asText(item.hanh_tren);
          const quanHe = asText(item.quan_he_khoa);
          const tuongTac = asText(item.tuong_tac_ngu_hanh);
          const thienTuong = asText(item.thien_tuong);
          if (!duoi && !tren && !quanHe && !tuongTac && !thienTuong) return null;
          return {
            key: asNumText(item.khoa) || String(idx + 1),
            nhan: asText(item.nhan) || `Khóa ${asNumText(item.khoa) || idx + 1}`,
            duoi,
            tren,
            hanhDuoi,
            hanhTren,
            quanHe,
            tuongTac,
            thienTuong,
          };
        })
        .filter(Boolean)
    : [];
  const tamTruyenList = Array.isArray(o.tam_truyen_phan_tich)
    ? o.tam_truyen_phan_tich
        .map((raw, idx) => {
          const item = asPlainObj(raw);
          if (!item) return null;
          const bac = asText(item.bac);
          const chi = asText(item.chi);
          const nguHanh = asText(item.ngu_hanh);
          const lucThan = asText(item.luc_than);
          const thienTuong = asText(item.thien_tuong);
          if (!bac && !chi && !nguHanh && !lucThan && !thienTuong) return null;
          return {
            key: bac || String(idx + 1),
            bac: bac || `Bước ${idx + 1}`,
            chi,
            nguHanh,
            lucThan,
            thienTuong,
            isTuanKhong: item.is_tuan_khong === true,
            chuyenTiep: asText(item.chuyen_tiep_sang_buoc_sau),
          };
        })
        .filter(Boolean)
    : [];
  const tongMonSummary = tm
    ? [
        asText(tm.ten),
        asText(tm.co_che_chon_vi),
        asText(tm.ly_do_khoi_truyen),
        asNumText(tm.so_khoa_phan_biet) ? `${asNumText(tm.so_khoa_phan_biet)} khóa phân biệt` : "",
        asNumText(tm.so_khoa_co_khac) ? `${asNumText(tm.so_khoa_co_khac)} khóa có khắc` : "",
      ].filter(Boolean).join(" · ")
    : "";
  const thienDiaSummary = tdb
    ? [
        asText(tdb.dang_xoay),
        asNumText(tdb.offset_mod12) ? `độ lệch ${asNumText(tdb.offset_mod12)} (mod 12)` : "",
        asText(tdb.nguyet_tuong_ten) || asText(tdb.nguyet_tuong),
        asText(tdb.ky_thoi_gian),
        asText(tdb.can_ky_cung) ? `can ký cung ${asText(tdb.can_ky_cung)}` : "",
        asText(tdb.quy_nhan_thien) || asText(tdb.quy_nhan_dia)
          ? `Quý Nhân: ${[asText(tdb.quy_nhan_thien), asText(tdb.quy_nhan_dia)].filter(Boolean).join(" / ")}`
          : "",
        asText(tdb.chieu_an_tuong) ? `chiều ${asText(tdb.chieu_an_tuong)}` : "",
      ].filter(Boolean).join(" · ")
    : "";
  const nguHanhSummary = ttNh
    ? [
        asText(ttNh.so_sang_trung) ? `Sơ → Trung: ${asText(ttNh.so_sang_trung)}` : "",
        asText(ttNh.trung_sang_mat) ? `Trung → Mạt: ${asText(ttNh.trung_sang_mat)}` : "",
        asText(ttNh.so_so_voi_can_ngay) ? `Sơ so Can ngày: ${asText(ttNh.so_so_voi_can_ngay)}` : "",
        asText(ttNh.mat_so_voi_can_ngay) ? `Mạt so Can ngày: ${asText(ttNh.mat_so_voi_can_ngay)}` : "",
        phanBo ? `Phân bố hành: ${phanBo}` : "",
      ].filter(Boolean).join(" · ")
    : "";
  const tuanKhongSummary = tk
    ? [
        asTextList(tk.cap_chi_khong).length ? `Cặp không: ${asTextList(tk.cap_chi_khong).join(", ")}` : "",
        asTextList(tk.bac_tam_truyen_cham_khong).length ? `Chạm không: ${asTextList(tk.bac_tam_truyen_cham_khong).join(", ")}` : "",
        asNumText(tk.so_o_ban_12_cham_khong) ? `${asNumText(tk.so_o_ban_12_cham_khong)} ô bàn 12 chạm không` : "",
      ].filter(Boolean).join(" · ")
    : "";
  const thanTuongSummary = thanTuong
    ? [
        asText(thanTuong.so_truyen) ? `Sơ: ${asText(thanTuong.so_truyen)}` : "",
        asText(thanTuong.trung_truyen) ? `Trung: ${asText(thanTuong.trung_truyen)}` : "",
        asText(thanTuong.mat_truyen) ? `Mạt: ${asText(thanTuong.mat_truyen)}` : "",
        asTextList(thanTuong.tu_khoa_tuong).length ? `Tứ Khóa: ${asTextList(thanTuong.tu_khoa_tuong).join(", ")}` : "",
      ].filter(Boolean).join(" · ")
    : "";
  const data = {
    title: asText(o.title_vi),
    tongMonSummary,
    thienDiaSummary,
    nguHanhSummary,
    tuanKhongSummary,
    thanTuongSummary,
    tuKhoaList,
    tamTruyenList,
  };
  const hasAny =
    data.title ||
    data.tongMonSummary ||
    data.thienDiaSummary ||
    data.nguHanhSummary ||
    data.tuanKhongSummary ||
    data.thanTuongSummary ||
    data.tuKhoaList.length > 0 ||
    data.tamTruyenList.length > 0;
  return hasAny ? data : null;
});

const dlnL3 = computed(() => {
  const o = asPlainObj(dlnReading.value?.layer_3_co_truyen);
  if (!o) return null;
  const data = {
    title: locNhanNguon(o.title_vi),
    sourceName: locNhanNguon(o.source_name),
    licenseLabel: locNhanNguon(o.license_spdx),
    dongTruyenThong: locNhanNguon(o.dong_truyen_thong),
    nguyenTac: locNhanNguon(o.nguyen_tac_tham_chieu_vi),
    coCheList: Array.isArray(o.co_che_duoc_cai_dat)
      ? o.co_che_duoc_cai_dat.map(locNhanNguon).filter(Boolean)
      : [],
    luuY: locNhanNguon(o.luu_y_gioi_han_vi),
    ghiChu: locNhanNguon(o.ghi_chu_nhan_thuc),
  };
  const hasAny =
    data.title ||
    data.sourceName ||
    data.licenseLabel ||
    data.dongTruyenThong ||
    data.nguyenTac ||
    data.coCheList.length > 0 ||
    data.luuY ||
    data.ghiChu;
  return hasAny ? data : null;
});

const thaiAtIsThoiGia = computed(() => thaiAtResult.value?.mode === "thoi_gia");
const thaiAtVisible = computed(() => {
  if (!thaiAtResult.value) return false;
  return modeThaiAt.value === "thoi_gia"
    ? thaiAtIsThoiGia.value
    : !thaiAtIsThoiGia.value;
});
const thaiAtInputs = computed(() => {
  const o = asPlainObj(thaiAtResult.value?.inputs);
  if (!o) return null;
  return {
    effectiveDateVn: asText(o.effective_date_vn),
    dayGanzhi: asText(o.day_ganzhi),
    hourGanzhi: asText(o.hour_ganzhi),
    solarTermVi: asText(o.solar_term_vi),
  };
});
const thaiAtDonShort = computed(() => {
  const mode = asText(thaiAtResult.value?.don_mode);
  if (mode === "duong") return "Dương Độn";
  if (mode === "am") return "Âm Độn";
  const loai = asText(thaiAtResult.value?.don_loai);
  if (loai.startsWith("Dương Độn")) return "Dương Độn";
  if (loai.startsWith("Âm Độn")) return "Âm Độn";
  return "";
});
const thaiAtDonDetail = computed(() => locNhanNguon(thaiAtResult.value?.don_loai));
const thaiAtCuc72 = computed(() => asNumText(thaiAtResult.value?.cuc_72));
const thaiAtInfo = computed(() => {
  const o = asPlainObj(thaiAtResult.value?.thai_at);
  if (!o) return null;
  return {
    cung: asNumText(o.cung),
    ten: asText(o.ten),
    buoc: asNumText(o.nam_trong_cung),
  };
});
const thaiAtToanSo = computed(() => {
  const o = asPlainObj(thaiAtResult.value?.toan_so);
  if (!o) return null;
  return {
    chuToan: asNumText(o.chu_toan),
    khachToan: asNumText(o.khach_toan),
    dinhToan: asNumText(o.dinh_toan),
    tuongQuan: asText(o.tuong_quan),
  };
});

const thaiAtReading = computed(() => asPlainObj(thaiAtResult.value?.reading_3_layers));

const thaiAtDrawer = computed(() => {
  if (!thaiAtVisible.value || !thaiAtResult.value) return null;
  const res = thaiAtResult.value;
  const cuc = thaiAtCuc72.value;
  const info = thaiAtInfo.value;
  const ts = thaiAtToanSo.value;
  const l1 = thaiAtL1.value;
  const l2 = thaiAtL2.value;
  const l3 = thaiAtL3.value;
  const cungClean = info ? [info.cung, stripHan(info.ten)].filter(Boolean).join(" — ") : "";
  const l1GoiY = stripHan(l1?.goiY2027);
  const l1Nhip = stripHan(l1?.nhipHanhDong);
  const actionFromGoiY = Boolean(l1GoiY);
  const actionFromNhip = !actionFromGoiY && Boolean(l1Nhip);
  const goiYHanhDong = l1GoiY
    || l1Nhip
    || (thaiAtDualCard.value?.cam_lai
      ? thaiAtDualCard.value.cam_lai
      : "Cân nhắc giữa phần chủ động (Chủ) và biến động bên ngoài (Khách) khi sắp xếp ưu tiên.");

  const appendThaiAtLayers = (chiTietNguyenLy, hasDefaultCaveat) => {
    if (l1) {
      if (l1.nhipHanhDong && !actionFromNhip) appendText(chiTietNguyenLy, "Nhịp hành động", l1.nhipHanhDong);
      appendText(chiTietNguyenLy, "Việc nên làm", l1.viecNenLam);
      appendText(chiTietNguyenLy, "Điều nên giảm", l1.dieuNenGiam);
      if (l1.goiY2027 && !actionFromGoiY) appendText(chiTietNguyenLy, "Gợi ý 2027", l1.goiY2027);
      appendText(chiTietNguyenLy, "Tổng kết nhịp", l1.tongKet);
    }
    if (l2) {
      appendText(chiTietNguyenLy, "Chế độ", l2.cheDo);
      if (l2.cuc72 && l2.cuc72 !== cuc) appendText(chiTietNguyenLy, "Cục 72", l2.cuc72);
      if (l2.donLoai && l2.donLoai !== thaiAtDonDetail.value) appendText(chiTietNguyenLy, "Độn", l2.donLoai);
      appendText(chiTietNguyenLy, "Tóm tắt hành khí", l2.hanhKhiTomTat);
      appendText(chiTietNguyenLy, "Ghi chú phép tính", l2.ghiChuPhap);
    }
    if (!l2?.ghiChuPhap?.toLowerCase().includes("chỉ số đại số rút gọn")) {
      chiTietNguyenLy.push(hasDefaultCaveat);
    }
  };

  const nguonList = [...THAI_AT_NGUON_LIST];
  if (l3) {
    const quoteParts = [];
    if (l3.nguyenTacChuKy) quoteParts.push(`Nguyên tắc chu kỳ: ${l3.nguyenTacChuKy}`);
    if (l3.ghiChuDoPhu) quoteParts.push(`Độ phủ mô hình: ${l3.ghiChuDoPhu}`);
    if (l3.ranhGioiNhanThuc) quoteParts.push(l3.ranhGioiNhanThuc);
    nguonList.push({
      title: l3.nguonCoTruyen || "Thông tin nguồn cổ truyền của cục đang xem",
      license: l3.licenseLabel,
      quote: quoteParts.join(" "),
    });
  }

  const l1Moc = stripHan(l1?.mocThoiGian);
  const l1NhanDien = stripHan(l1?.nhanDienNhanh);

  if (thaiAtIsThoiGia.value) {
    const inp = thaiAtInputs.value;
    const donShort = thaiAtDonShort.value;
    const summaryParts = [];
    if (l1Moc) summaryParts.push(`${l1Moc}.`);
    summaryParts.push(
      `${donShort ? `${donShort}, ` : ""}cục ${cuc || "—"}/72${inp?.solarTermVi ? ` (tiết ${inp.solarTermVi})` : ""}${cungClean ? `, Thái Ất cư cung ${cungClean}` : ""}.`,
    );
    if (ts && (ts.chuToan || ts.khachToan)) {
      summaryParts.push(`Chủ Toán ${ts.chuToan || "—"} / Khách Toán ${ts.khachToan || "—"}${ts.dinhToan ? ` (Định Toán ${ts.dinhToan})` : ""}${ts.tuongQuan ? `: ${ts.tuongQuan}` : ""}.`);
    }
    if (l1NhanDien) summaryParts.push(l1NhanDien);
    const chiTietNguyenLy = [];
    const moc = [
      inp?.effectiveDateVn,
      inp?.dayGanzhi,
      inp?.hourGanzhi ? `giờ ${inp.hourGanzhi}` : "",
    ].filter(Boolean).join(" · ");
    if (moc) chiTietNguyenLy.push(`Mốc giờ quy chiếu: ${moc}.`);
    if (thaiAtDonDetail.value) chiTietNguyenLy.push(`Chế độ độn: ${thaiAtDonDetail.value}.`);
    if (info?.buoc) chiTietNguyenLy.push(`Bước dịch chuyển trong cung hiện tại: ${info.buoc}/3.`);
    appendThaiAtLayers(
      chiTietNguyenLy,
      "Chỉ số Chủ/Khách/Định là phép tính đại số rút gọn, chưa bao gồm trọng số cổ điển (Vô Thiên, Vô Địa, Vô Nhân).",
    );

    return {
      tieuDe: cuc ? `Thái Ất Thời Gia trong 10 giây — Cục ${cuc}/72` : "Thái Ất Thời Gia trong 10 giây",
      tomTat10s: summaryParts.join(" "),
      goiYHanhDong,
      nguyenLy: "Thái Ất Thời Gia xoay 72 cục theo từng khung 2 giờ và tiết khí: từ Đông Chí tới trước Hạ Chí chạy Dương Độn (thuận), từ Hạ Chí tới trước Đông Chí chạy Âm Độn (nghịch).",
      chiTietNguyenLy,
      nguonList,
    };
  }

  const yearCe = asNumText(res.year_ce);
  const canChiNam = asText(res.can_chi_nam);
  const nguyen5 = asText(res.nguyen_5);
  const tichNien = asNumText(res.tich_nien);
  const summaryParts = [
    `Năm ${yearCe || "—"}${canChiNam ? ` (${canChiNam})` : ""} thuộc cục ${cuc || "—"}/72${nguyen5 ? ` (${nguyen5})` : ""}${cungClean ? `, Thái Ất cư cung ${cungClean}` : ""}.`,
  ];
  if (l1Moc && !(yearCe && l1Moc.includes(yearCe))) summaryParts.push(`${l1Moc}.`);
  if (ts && (ts.chuToan || ts.khachToan)) {
    summaryParts.push(`Chủ Toán ${ts.chuToan || "—"} / Khách Toán ${ts.khachToan || "—"}${ts.tuongQuan ? ` (${ts.tuongQuan})` : ""}.`);
  }
  if (l1NhanDien) summaryParts.push(l1NhanDien);
  const chiTietNguyenLy = [];
  if (tichNien) chiTietNguyenLy.push(`Thượng Nguyên Tích Niên: ${tichNien}.`);
  if (thaiAtDonDetail.value) chiTietNguyenLy.push(`Chế độ độn: ${thaiAtDonDetail.value}.`);
  if (info?.buoc) chiTietNguyenLy.push(`Năm thứ ${info.buoc}/3 trong cung Thái Ất hiện tại.`);
  chiTietNguyenLy.push("Chu kỳ 360 năm lặp đều 5 vòng 72 cục (mỗi cung 45 năm).");
  appendThaiAtLayers(
    chiTietNguyenLy,
    "Chỉ số Chủ/Khách hiện là dạng đại số rút gọn dùng khảo cứu cấu trúc, không dùng để đoán vận mệnh.",
  );

  return {
    tieuDe: yearCe ? `Thái Ất Niên Gia trong 10 giây — Năm ${yearCe}` : "Thái Ất Niên Gia trong 10 giây",
    tomTat10s: summaryParts.join(" "),
    goiYHanhDong,
    nguyenLy: "Thái Ất Niên Gia đặt mỗi năm vào chu kỳ 360 năm gồm 5 vòng 72 cục, đối chiếu cung Thái Ất và cặp chỉ số Chủ Toán — Khách Toán.",
    chiTietNguyenLy,
    nguonList,
  };
});
const thaiAtL1 = computed(() => {
  const o = asPlainObj(thaiAtReading.value?.layer_1_doi_thuong);
  if (!o) return null;
  const data = {
    mocThoiGian: asText(o.moc_thoi_gian_vi),
    nhanDienNhanh: asText(o.nhan_dien_nhanh),
    nhipHanhDong: asText(o.nhip_hanh_dong),
    viecNenLam: asText(o.viec_nen_lam),
    dieuNenGiam: asText(o.dieu_nen_giam),
    goiY2027: asText(o.goi_y_2027),
    tongKet: asText(o.tong_ket),
  };
  const hasAny =
    data.mocThoiGian ||
    data.nhanDienNhanh ||
    data.nhipHanhDong ||
    data.viecNenLam ||
    data.dieuNenGiam ||
    data.goiY2027 ||
    data.tongKet;
  return hasAny ? data : null;
});

const thaiAtL2 = computed(() => {
  const o = asPlainObj(thaiAtReading.value?.layer_2_cau_truc);
  if (!o) return null;
  const rawGhiChu = asText(o.ghi_chu_phap);
  const data = {
    cheDo: asText(o.che_do),
    cuc72: asNumText(o.cuc_72),
    donLoai: locNhanNguon(o.don_loai),
    hanhKhiTomTat: asText(o.hanh_khi_tom_tat),
    ghiChuPhap: rawGhiChu ? formatGhiChuThaiAt(rawGhiChu) : "",
  };
  const hasAny =
    data.cheDo ||
    data.cuc72 ||
    data.donLoai ||
    data.hanhKhiTomTat ||
    data.ghiChuPhap;
  return hasAny ? data : null;
});

const thaiAtL3 = computed(() => {
  const o = asPlainObj(thaiAtReading.value?.layer_3_co_truyen);
  if (!o) return null;
  const data = {
    nguonCoTruyen: locNhanNguon(o.nguon_co_truyen),
    licenseLabel: locNhanNguon(o.license_spdx),
    nguyenTacChuKy: locNhanNguon(o.nguyen_tac_chu_ky),
    ghiChuDoPhu: locNhanNguon(o.ghi_chu_do_phu_mo_hinh),
    ranhGioiNhanThuc: locNhanNguon(o.ranh_gioi_nhan_thuc),
  };
  const hasAny =
    data.nguonCoTruyen ||
    data.licenseLabel ||
    data.nguyenTacChuKy ||
    data.ghiChuDoPhu ||
    data.ranhGioiNhanThuc;
  return hasAny ? data : null;
});

async function runDaiLucNham() {
  const seq = ++reqSeq;
  loading.value = true;
  error.value = "";
  dlnResult.value = null;
  try {
    const body = modeDln.value === "datetime"
      ? { datetime_local: dlnDatetime.value, timezone: muiDangNhap(dlnDatetime.value) }
      : { day_stem: dayStem.value, day_branch: dayBranch.value, hour_branch: hourBranch.value, nguyet_tuong: nguyetTuong.value };
    const r = await fetch("/api/tam-thuc-thiet-ban/dai-luc-nham/lap", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (
      !d ||
      !asPlainObj(d.inputs) ||
      !Array.isArray(d.tam_truyen) ||
      !d.tam_truyen.every(asPlainObj) ||
      !Array.isArray(d.tu_khoa) ||
      !d.tu_khoa.every(asPlainObj)
    ) throw new Error(loiDeHieu(0));
    dlnResult.value = d;
  } catch (e) {
    if (seq === reqSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}

function formatGhiChuThaiAt(raw) {
  const text = typeof raw === "string" && raw
    ? raw
    : "chỉ số đại số rút gọn (chưa phải trọng số cổ điển 無天/無地/無人)";
  return text.includes("Vô Thiên")
    ? text
    : text.replace("無天/無地/無人", "Vô Thiên / Vô Địa / Vô Nhân — 無天/無地/無人");
}

watch(modeThaiAt, () => {
  reqSeq += 1;
  loading.value = false;
  error.value = "";
  thaiAtResult.value = null;
});

async function runThaiAt() {
  const seq = ++reqSeq;
  loading.value = true;
  error.value = "";
  thaiAtResult.value = null;
  const isThoiGia = modeThaiAt.value === "thoi_gia";
  try {
    const url = isThoiGia
      ? "/api/tam-thuc-thiet-ban/thai-at/thoi-gia"
      : "/api/tam-thuc-thiet-ban/thai-at/tinh";
    const body = isThoiGia
      ? { datetime_local: thaiAtDatetime.value, timezone: muiDangNhap(thaiAtDatetime.value) }
      : { year_ce: Number(thaiAtYear.value) };
    const r = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (seq !== reqSeq) return;
    const d = asPlainObj(raw);
    if (!r.ok) throw new Error(loiDeHieu(r.status, typeof d?.detail === "string" ? d.detail : ""));
    if (
      !d ||
      !asPlainObj(d.thai_at) ||
      !asPlainObj(d.toan_so) ||
      (isThoiGia && (d.mode !== "thoi_gia" || !asPlainObj(d.inputs)))
    ) throw new Error(loiDeHieu(0));
    thaiAtResult.value = d;
  } catch (e) {
    if (seq === reqSeq) error.value = e instanceof TypeError ? loiDeHieu(0) : e.message;
  } finally {
    if (seq === reqSeq) loading.value = false;
  }
}
</script>

<template>
  <section class="tt-panel" aria-label="Tam Thức">
    <header class="tt-header">
      <div>
        <h2 class="tt-title">Tam Thức</h2>
        <p class="tt-subtitle">
          Giải phẫu đại số <strong>720</strong> khóa Đại Lục Nhâm (9 Tông Môn, 12 Thiên Tướng) &
          chu kỳ <strong>72</strong> cục / <strong>360</strong> năm Thái Ất Niên Gia &amp; Thời Gia (kết nối Kỳ Môn).
        </p>
      </div>
      <div class="tt-badge">Tứ Khố Toàn Thư · cổ thư phạm vi công cộng</div>
    </header>

    <div class="tt-note">
      Phép đếm vòng quay lịch pháp cổ điển (chia vòng dư 12 / 60 / 72 / 360) phục vụ nghiên cứu cấu trúc;
      tuyệt đối không phán đoán vận mệnh quốc gia hay cá nhân.
    </div>

    <nav class="tt-tabs" role="tablist">
      <button type="button" role="tab" :aria-selected="activeTab === 'dln'" :class="{ active: activeTab === 'dln' }" @click="activeTab = 'dln'">Đại Lục Nhâm (720 khóa)</button>
      <button type="button" role="tab" :aria-selected="activeTab === 'ta'" :class="{ active: activeTab === 'ta' }" @click="activeTab = 'ta'">Thái Ất Thần Số (72 cục)</button>
    </nav>

    <div v-if="activeTab === 'dln'" class="tt-card">
      <div class="tt-mode-row">
        <label><input type="radio" value="datetime" v-model="modeDln" /> Theo giờ dương lịch</label>
        <label><input type="radio" value="manual" v-model="modeDln" /> Chọn trực tiếp Can/Chi/Nguyệt Tướng</label>
      </div>

      <details class="tt-base-rate-drawer" data-tier="3" data-test="tam-thuc-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (720 khóa)</summary>
        <p class="tt-base-rate" data-test="tam-thuc-base-rate-note">
          <b>Lưu ý tỷ lệ nền (720 khóa):</b> hệ chỉ có <code>623</code> cặp <em>(Tứ Khóa, Tam Truyền)</em> riêng biệt
          (<code>97</code> cặp trùng = <code>194/720</code> tức <code>26,94%</code> khóa). <em>Sơ Truyền</em> giữ nguyên
          trên cả <code>12/12</code> Nguyệt Tướng; phân bố không đều ở <em>Sơ Truyền</em> (Tỵ <code>84</code> vs Mùi
          <code>46</code>, <code>1,83×</code>), <em>Trung Truyền</em> (Hợi <code>102</code> vs Thìn <code>30</code>,
          <code>3,40×</code>) và <em>Mạt Truyền</em> (Dần <code>95</code> vs Dậu <code>38</code>, <code>2,50×</code>).
        </p>
      </details>

      <div v-if="modeDln === 'datetime'" class="tt-grid">
        <label class="tt-field">
          <span>Thời điểm chiêm</span>
          <input v-model="dlnDatetime" type="datetime-local" class="tt-dln-dt" />
        </label>
        <GioDongHo :sinh="dlnDatetime" chi-nho />
      </div>
      <div v-else class="tt-grid">
        <label class="tt-field">
          <span>Can ngày</span>
          <select v-model="dayStem"><option v-for="s in STEMS" :key="s" :value="s">{{ s }}</option></select>
        </label>
        <label class="tt-field">
          <span>Chi ngày</span>
          <select v-model="dayBranch"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
        <label class="tt-field">
          <span>Giờ chiêm</span>
          <select v-model="hourBranch"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
        <label class="tt-field">
          <span>Nguyệt Tướng</span>
          <select v-model="nguyetTuong"><option v-for="b in BRANCHES" :key="b" :value="b">{{ b }}</option></select>
        </label>
      </div>

      <button type="button" class="btn-primary tt-dln-run" :disabled="loading" @click="runDaiLucNham">
        {{ loading ? "Đang dựng bàn..." : "Lập bàn Đại Lục Nhâm" }}
      </button>

      <div v-if="dlnResult" class="tt-result">
        <p class="tt-meta">
          <strong>Tông Môn:</strong> {{ dlnResult.tong_mon }} ·
          <strong>Ngày:</strong> {{ dlnResult.inputs.day_ganzhi }} ·
          <strong>Nguyệt Tướng:</strong> {{ dlnResult.inputs.nguyet_tuong_name }} ·
          <strong>Tuần Không:</strong> {{ (Array.isArray(dlnResult.tuan_khong) ? dlnResult.tuan_khong : []).join(", ") }}
        </p>
        <h4>Tam Truyền</h4>
        <div class="tt-chip-row">
          <div v-for="t in dlnResult.tam_truyen" :key="t.bac" class="tt-chip">
            <strong>{{ t.bac }}:</strong> {{ t.chi }} ({{ t.ngu_hanh }} · {{ t.luc_than }}) — {{ t.thien_tuong }}
          </div>
        </div>
        <div v-if="dlnDualCard" class="tt-dual-card" data-test="dln-dual-imagery">
          <p class="tt-dual-kicker">Sơ Truyền · Hành {{ dlnDualCard.ten }} ({{ dlnDualCard.tang }})</p>
          <div class="tt-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ dlnDualCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ dlnDualCard.doi_song_2027 }}</p>
          </div>
          <p class="tt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ dlnDualCard.cam_lai }}</p>
        </div>
        <TruyXuat3LopDrawer
          v-if="dlnDrawer"
          class="tt-tx3l"
          data-test="dln-tx3l-drawer"
          :tieu-de="dlnDrawer.tieuDe"
          :tom-tat10s="dlnDrawer.tomTat10s"
          :goi-y-hanh-dong="dlnDrawer.goiYHanhDong"
          :nguyen-ly="dlnDrawer.nguyenLy"
          :chi-tiet-nguyen-ly="dlnDrawer.chiTietNguyenLy"
          :nguon-list="dlnDrawer.nguonList"
        />
        <h4>Tứ Khóa</h4>
        <div class="tt-chip-row">
          <div v-for="k in dlnResult.tu_khoa" :key="k.khoa" class="tt-chip">
            <strong>Khóa {{ k.khoa }}:</strong> {{ k.tren }} / {{ k.duoi }} ({{ k.thien_tuong }})
          </div>
        </div>
      </div>
    </div>

    <div v-else class="tt-card">
      <div class="tt-mode-row">
        <label><input type="radio" value="nien_gia" v-model="modeThaiAt" data-test="thai-at-mode-nien-gia" /> Theo năm Công lịch (Niên Gia)</label>
        <label><input type="radio" value="thoi_gia" v-model="modeThaiAt" data-test="thai-at-mode-thoi-gia" /> Theo giờ dương lịch (72 cục Dương/Âm Độn)</label>
      </div>
      <div v-if="modeThaiAt === 'nien_gia'" class="tt-grid">
        <label class="tt-field">
          <span>Năm Công lịch</span>
          <input v-model="thaiAtYear" type="number" min="-5000" max="5000" class="tt-ta-year" />
        </label>
      </div>
      <div v-else class="tt-grid">
        <label class="tt-field">
          <span>Thời điểm chiêm</span>
          <input v-model="thaiAtDatetime" type="datetime-local" class="tt-ta-dt" />
        </label>
        <GioDongHo :sinh="thaiAtDatetime" chi-nho />
      </div>
      <details v-if="modeThaiAt === 'nien_gia'" class="tt-base-rate-drawer" data-tier="3" data-test="thai-at-base-rate-drawer">
        <summary>📊 Xem lưu ý tỷ lệ nền (360 năm)</summary>
        <p class="tt-base-rate" data-test="thai-at-base-rate-note">
          <b>Lưu ý tỷ lệ nền (360 năm, 1864–2223):</b> chu kỳ lặp đúng <code>5 × 72</code> cục (<code>45</code> năm mỗi
          cung Thái Ất); chỉ số rút gọn cho <em>Chủ &gt; Khách</em> <code>180/360</code> (<code>50,00%</code>),
          <em>Khách &gt; Chủ</em> <code>155/360</code> (<code>43,06%</code>), hòa <code>25/360</code> (<code>6,94%</code>).
          Riêng năm <code>2027</code> (Đinh Mùi) là cục <code>56/72</code>, cung <code>3</code> (Cấn), toán số
          <code>13 / 9 / 22</code>.
        </p>
      </details>
      <button type="button" class="btn-primary tt-ta-run" :disabled="loading" @click="runThaiAt">
        {{ loading ? "Đang tính..." : (modeThaiAt === "thoi_gia" ? "Tính Thái Ất Thời Gia" : "Tính Thái Ất Niên Gia") }}
      </button>

      <div v-if="thaiAtVisible" class="tt-result">
        <template v-if="thaiAtIsThoiGia">
          <p data-test="thai-at-thoi-gia-meta">
            <strong>Thái Ất Thời Gia</strong> · <code>mode: thoi_gia</code><template v-if="thaiAtInputs?.effectiveDateVn"> · Ngày <strong>{{ thaiAtInputs.effectiveDateVn }}</strong></template><template v-if="thaiAtInputs?.dayGanzhi"> · <strong>{{ thaiAtInputs.dayGanzhi }}</strong></template><template v-if="thaiAtInputs?.hourGanzhi"> · Giờ <strong>{{ thaiAtInputs.hourGanzhi }}</strong></template><template v-if="thaiAtInputs?.solarTermVi"> · Tiết khí: <strong>{{ thaiAtInputs.solarTermVi }}</strong></template>
          </p>
          <p v-if="thaiAtDonDetail" class="tt-meta" data-test="thai-at-don-loai">
            <strong>Chế độ độn:</strong> {{ thaiAtDonDetail }}
          </p>
          <div class="tt-chip-row">
            <div v-if="thaiAtCuc72 || thaiAtDonShort" class="tt-chip">
              <strong>Cục 72:</strong> {{ thaiAtCuc72 ? `${thaiAtCuc72} / 72` : "—" }}<template v-if="thaiAtDonShort"> ({{ thaiAtDonShort }})</template>
            </div>
            <div v-if="thaiAtInfo" class="tt-chip">
              <strong>Cung Thái Ất:</strong> {{ [thaiAtInfo.cung, thaiAtInfo.ten].filter(Boolean).join(" — ") }}<template v-if="thaiAtInfo.buoc"> (bước {{ thaiAtInfo.buoc }}/3)</template>
            </div>
            <div v-if="thaiAtToanSo" class="tt-chip">
              <strong>Chủ Toán / Khách Toán:</strong> {{ thaiAtToanSo.chuToan || "—" }} / {{ thaiAtToanSo.khachToan || "—" }}<template v-if="thaiAtToanSo.tuongQuan"> ({{ thaiAtToanSo.tuongQuan }})</template><template v-if="thaiAtToanSo.dinhToan"> · Định Toán: {{ thaiAtToanSo.dinhToan }}</template>
            </div>
          </div>
        </template>
        <template v-else>
          <p>
            <strong>Năm {{ thaiAtResult.year_ce }} ({{ thaiAtResult.can_chi_nam }})</strong> ·
            Thượng Nguyên Tích Niên: <strong>{{ thaiAtResult.tich_nien }}</strong>
          </p>
          <div class="tt-chip-row">
            <div class="tt-chip"><strong>Cục 72:</strong> {{ thaiAtResult.cuc_72 }} / 72 ({{ thaiAtResult.nguyen_5 }})</div>
            <div class="tt-chip"><strong>Cung Thái Ất:</strong> {{ thaiAtResult.thai_at.cung }} — {{ thaiAtResult.thai_at.ten }} (năm {{ thaiAtResult.thai_at.nam_trong_cung }}/3)</div>
            <div class="tt-chip"><strong>Chủ Toán / Khách Toán:</strong> {{ thaiAtResult.toan_so.chu_toan }} / {{ thaiAtResult.toan_so.khach_toan }} ({{ thaiAtResult.toan_so.tuong_quan }})</div>
          </div>
        </template>
        <div v-if="thaiAtDualCard" class="tt-dual-card" data-test="thai-at-dual-imagery">
          <p class="tt-dual-kicker">Cung Thái Ất · Quẻ {{ thaiAtDualCard.ten }} ({{ thaiAtDualCard.nhan }})</p>
          <div class="tt-dual-grid">
            <p><strong>Thiên nhiên:</strong> {{ thaiAtDualCard.thien_nhien }}</p>
            <p><strong>Đời sống 2027:</strong> {{ thaiAtDualCard.doi_song_2027 }}</p>
          </div>
          <p class="tt-dual-lai"><strong>Cách giữ nhịp:</strong> {{ thaiAtDualCard.cam_lai }}</p>
        </div>
        <TruyXuat3LopDrawer
          v-if="thaiAtDrawer"
          class="tt-tx3l"
          data-test="thai-at-tx3l-drawer"
          :tieu-de="thaiAtDrawer.tieuDe"
          :tom-tat10s="thaiAtDrawer.tomTat10s"
          :goi-y-hanh-dong="thaiAtDrawer.goiYHanhDong"
          :nguyen-ly="thaiAtDrawer.nguyenLy"
          :chi-tiet-nguyen-ly="thaiAtDrawer.chiTietNguyenLy"
          :nguon-list="thaiAtDrawer.nguonList"
        />
        <p class="tt-muted">
          Ghi chú phép tính: {{ formatGhiChuThaiAt(thaiAtResult.toan_so.ghi_chu_phap) }}.
        </p>
      </div>
    </div>

    <p v-if="error" class="tt-error" role="alert">{{ error }}</p>

    <div class="tt-pdf-box" aria-label="Ấn phẩm PDF thực chứng Tam Thức">
      <span class="tt-muted">Ấn phẩm nghiên cứu mở (2 chuyên khảo · 4 trang A4):</span>
      <a
        class="tt-pdf-link"
        href="/api/library/restored-books/tam-thuc-thuc-chung-tong-hop/export-pdf"
        target="_blank"
        rel="noopener noreferrer"
      >PDF: Tổng tập Tam Thức Thực Chứng v1.0</a>
    </div>
  </section>
</template>

<style scoped>
.tt-panel {
  background: var(--read-surface);
  color: var(--read-text);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 18px;
}
.tt-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-start;
  gap: 12px;
  margin-bottom: 12px;
}
.tt-title { margin: 0 0 4px; font-size: 1.25rem; color: var(--read-heading); }
.tt-subtitle { margin: 0; font-size: 0.9rem; color: var(--read-text-soft); }
.tt-badge {
  background: var(--read-note-bg);
  color: var(--read-green);
  border: 1px solid var(--read-border);
  padding: 4px 10px;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 600;
  max-width: 100%;
  white-space: normal;
  overflow-wrap: anywhere;
  line-height: 1.3;
}
.tt-note {
  background: var(--read-cite-bg);
  border-left: 3px solid var(--read-cite-accent);
  color: var(--read-text-soft);
  padding: 8px 12px;
  font-size: 0.85rem;
  margin-bottom: 12px;
}
.tt-tabs { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 12px; }
.tt-tabs button {
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 6px 12px;
  cursor: pointer;
}
.tt-tabs button:hover {
  background: var(--read-overlay-hover);
  color: var(--read-heading);
}
.tt-tabs button.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: var(--read-border-strong);
  font-weight: 600;
}
.tt-card {
  background: var(--read-surface-elevated);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  padding: 14px;
}
.tt-mode-row { display: flex; flex-wrap: wrap; gap: 14px; margin-bottom: 10px; font-size: 0.86rem; color: var(--read-text-soft); }
.tt-mode-row label { display: inline-flex; align-items: center; gap: 7px; cursor: pointer; }
.tt-mode-row input[type="radio"] {
  appearance: none;
  -webkit-appearance: none;
  box-sizing: border-box;
  width: 16px;
  height: 16px;
  min-width: 16px;
  min-height: 0;
  padding: 0;
  flex-shrink: 0;
  margin: 0;
  border: 1px solid var(--read-border-strong);
  border-radius: 50%;
  background: var(--read-bg-soft);
  display: inline-grid;
  place-content: center;
  cursor: pointer;
}
.tt-mode-row input[type="radio"]:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}
.tt-mode-row input[type="radio"]:checked { border-color: var(--read-han); }
.tt-mode-row input[type="radio"]:checked::after {
  content: "";
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--read-han);
}
.tt-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px; margin-bottom: 10px; }
.tt-field { display: flex; flex-direction: column; gap: 4px; font-size: 0.84rem; color: var(--read-text-soft); }
.tt-field input, .tt-field select {
  padding: 6px 8px;
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  background: var(--read-bg-soft);
  color: var(--read-text);
}
.btn-primary {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border: 1px solid var(--read-border-strong);
  border-radius: 6px;
  padding: 7px 14px;
  font-weight: 600;
  cursor: pointer;
}
.btn-primary:disabled { opacity: 0.6; cursor: not-allowed; }
.tt-result { margin-top: 12px; border-top: 1px dashed var(--read-border-strong); padding-top: 10px; }
.tt-result h4 { margin: 8px 0 6px; color: var(--read-heading); }
.tt-meta { font-size: 0.9rem; margin: 0 0 8px; color: var(--read-text-soft); }
.tt-chip-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 8px; margin-bottom: 8px; }
.tt-chip {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-radius: 6px;
  padding: 8px 10px;
  font-size: 0.84rem;
  color: var(--read-text);
}
.tt-muted { color: var(--read-text-dim); font-size: 0.82rem; margin: 4px 0 0; }
.tt-base-rate {
  background: var(--read-note-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  color: var(--read-text-soft);
  padding: 8px 10px;
  font-size: 0.82rem;
  line-height: 1.48;
  margin: 6px 0 10px;
}
.tt-base-rate code { font-family: inherit; font-weight: 600; color: var(--read-text); }
.tt-error {
  color: var(--read-vermilion-text);
  background: var(--read-vermilion-soft);
  border: 1px solid var(--read-border);
  padding: 8px 10px;
  border-radius: 6px;
  font-size: 0.86rem;
}
.tt-pdf-box {
  margin-top: 12px;
  padding: 10px 12px;
  border: 1px solid var(--read-border);
  border-radius: 8px;
  background: var(--read-surface-elevated);
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
}
.tt-pdf-link {
  color: var(--read-han);
  font-size: 0.84rem;
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.tt-dual-card {
  margin-top: 10px;
  padding: 11px 14px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-rule);
  background: var(--read-bg-soft);
}
.tt-dual-card .tt-dual-kicker {
  margin: 0 0 6px;
  font-size: 11.5px;
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-heading);
}
.tt-dual-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(220px, 100%), 1fr));
  gap: 6px 14px;
}
.tt-dual-card p {
  margin: 0;
  font-size: 13px;
  line-height: 1.5;
  color: var(--read-text-soft);
}
.tt-dual-card .tt-dual-lai {
  margin-top: 6px;
  color: var(--read-text);
}
.tt-base-rate-drawer { margin: 10px 0; }
.tt-base-rate-drawer > summary {
  cursor: pointer; font-size: 0.88em; font-weight: 600;
  color: var(--read-text-dim); padding: 4px 0;
}
.tt-base-rate-drawer > summary:focus-visible { outline: 2px solid var(--read-link); outline-offset: 2px; border-radius: 3px; }
.tt-tx3l { margin-top: 10px; }
</style>
