// Phép tính thuần của trang "Vũ trụ hiện tại": toạ độ trên vòng, hình trăng, lời đọc số.
// Không đụng DOM, không gọi mạng, để test được từng hàm.

export const MAU = {
  matTroi: "#e8c95a",
  matTrang: "#b9cdf0",
  traiDat: "var(--read-jade)",
  dem: "#8fa8c8",
};

export const TEN_THIEN_THE = {
  sun: "Mặt trời", moon: "Mặt trăng", mercury: "Sao Thuỷ", venus: "Sao Kim", mars: "Sao Hoả",
  jupiter: "Sao Mộc", saturn: "Sao Thổ", uranus: "Sao Thiên Vương", neptune: "Sao Hải Vương", pluto: "Sao Diêm Vương",
};

export const TEN_CUNG = {
  aries: "Bạch Dương", taurus: "Kim Ngưu", gemini: "Song Tử", cancer: "Cự Giải", leo: "Sư Tử", virgo: "Xử Nữ",
  libra: "Thiên Bình", scorpio: "Bọ Cạp", sagittarius: "Nhân Mã", capricorn: "Ma Kết", aquarius: "Bảo Bình", pisces: "Song Ngư",
};

const THANG_AM = ["", "Giêng", "Hai", "Ba", "Tư", "Năm", "Sáu", "Bảy", "Tám", "Chín", "Mười", "Mười một", "Chạp"];

export function tenThangAm(so) {
  return THANG_AM[so] || String(so);
}

export function tenNgayAm(so) {
  if (so === 15) return "rằm";
  return so <= 10 ? `mồng ${so}` : `${so}`;
}

// Điểm trên vòng tròn. `goc` đo bằng độ, 0 ở đỉnh, tăng theo chiều kim đồng hồ.
export function diem(goc, r, cx = 0, cy = 0) {
  const rad = ((goc - 90) * Math.PI) / 180;
  return { x: cx + r * Math.cos(rad), y: cy + r * Math.sin(rad) };
}

// Cung tròn từ góc a tới góc b (theo chiều kim đồng hồ), dạng đường SVG.
export function cung(a, b, r, cx = 0, cy = 0) {
  const quet = ((b - a) % 360 + 360) % 360;
  const p = diem(a, r, cx, cy);
  const q = diem(a + quet, r, cx, cy);
  return `M ${p.x.toFixed(2)} ${p.y.toFixed(2)} A ${r} ${r} 0 ${quet > 180 ? 1 : 0} 1 ${q.x.toFixed(2)} ${q.y.toFixed(2)}`;
}

// Hình quạt giữa hai bán kính, dùng tô một ô của vòng.
export function oVong(a, b, rNgoai, rTrong, cx = 0, cy = 0) {
  const quet = ((b - a) % 360 + 360) % 360;
  const lon = quet > 180 ? 1 : 0;
  const p1 = diem(a, rNgoai, cx, cy);
  const p2 = diem(a + quet, rNgoai, cx, cy);
  const p3 = diem(a + quet, rTrong, cx, cy);
  const p4 = diem(a, rTrong, cx, cy);
  const f = (p) => `${p.x.toFixed(2)} ${p.y.toFixed(2)}`;
  return `M ${f(p1)} A ${rNgoai} ${rNgoai} 0 ${lon} 1 ${f(p2)} L ${f(p3)} A ${rTrong} ${rTrong} 0 ${lon} 0 ${f(p4)} Z`;
}

// Vòng năm: Hạ chí (90°) ở đỉnh, Đông chí (270°) ở đáy, đi theo chiều kim đồng hồ,
// giống cách người xưa xếp mười hai chi (Ngọ trên, Tý dưới).
export function gocVongNam(kinhDo) {
  return ((kinhDo - 90) % 360 + 360) % 360;
}

// Vòng ngày: 12 giờ trưa ở đỉnh, nửa đêm ở đáy.
export function gocVongNgay(gio) {
  return (((gio - 12) * 15) % 360 + 360) % 360;
}

// Tháng âm lịch nào cũng chứa một "trung khí"; tháng Hai chứa Xuân phân (0°), tháng Mười một chứa Đông chí (270°).
export function kinhDoCuaThangAm(thang) {
  return (((thang - 2) * 30) % 360 + 360) % 360;
}

// Phần sáng của Mặt trăng khi nó đi trước Mặt trời `goc` độ (0 trăng non, 180 trăng tròn).
// Nhìn từ bán cầu Bắc: đầu tháng sáng bên phải, cuối tháng sáng bên trái.
export function duongTrang(goc, r, cx = 0, cy = 0) {
  const g = ((goc % 360) + 360) % 360;
  const k = Math.cos((g * Math.PI) / 180);
  const rx = Math.max(Math.abs(k) * r, 0.01).toFixed(2);
  const dauThang = g < 180;
  const vanh = dauThang ? 1 : 0;
  const ranh = (k > 0) === dauThang ? 0 : 1;
  return `M ${cx} ${cy - r} A ${r} ${r} 0 0 ${vanh} ${cx} ${cy + r} A ${rx} ${r} 0 0 ${ranh} ${cx} ${cy - r} Z`;
}

export function phanSang(goc) {
  return (1 - Math.cos((goc * Math.PI) / 180)) / 2;
}

// Ngày dài bao nhiêu giờ ở một vĩ độ khi Mặt trời đứng ở kinh độ `kinhDo` (hình học, chưa kể khúc xạ).
export function gioNgayDai(kinhDo, viDo = 21.03) {
  const rad = Math.PI / 180;
  const xich = Math.asin(Math.sin(23.44 * rad) * Math.sin(kinhDo * rad));
  const c = -Math.tan(viDo * rad) * Math.tan(xich);
  if (c <= -1) return 24;
  if (c >= 1) return 0;
  return (2 * Math.acos(c)) / rad / 15;
}

function hai(so) {
  return String(so).padStart(2, "0");
}

// Chuỗi ISO có múi giờ đi kèm, đọc thẳng giờ phút trên chuỗi để khỏi lệch theo múi giờ của máy người xem.
export function docGio(iso) {
  const m = /T(\d{2}):(\d{2})/.exec(iso || "");
  return m ? `${m[1]}:${m[2]}` : "--";
}

export function gioThapPhan(iso) {
  const m = /T(\d{2}):(\d{2})/.exec(iso || "");
  return m ? Number(m[1]) + Number(m[2]) / 60 : null;
}

export function docNgay(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || "");
  return m ? `${m[3]}/${m[2]}/${m[1]}` : "--";
}

export function docNgayNgan(iso) {
  const m = /^(\d{4})-(\d{2})-(\d{2})/.exec(iso || "");
  return m ? `${m[3]}/${m[2]}` : "--";
}

export function docDoDai(giay) {
  if (giay == null) return "--";
  const phut = Math.round(giay / 60);
  return `${Math.floor(phut / 60)} giờ ${hai(phut % 60)} phút`;
}

export function docChenh(giay) {
  if (giay == null) return "";
  if (giay === 0) return "bằng hôm qua";
  const tri = Math.abs(giay);
  const so = tri >= 60 ? `${Math.floor(tri / 60)} phút ${tri % 60} giây` : `${tri} giây`;
  return giay > 0 ? `dài hơn hôm qua ${so}` : `ngắn hơn hôm qua ${so}`;
}

export function docSo(so, le = 1) {
  if (so == null || Number.isNaN(so)) return "--";
  return Number(so).toFixed(le).replace(".", ",");
}

export function docSoNgay(so) {
  if (so == null) return "--";
  if (so < 1) return `${Math.max(1, Math.round(so * 24))} giờ`;
  return `${Math.round(so)} ngày`;
}

export function viTriThienThe(body) {
  if (!body) return "--";
  return `${TEN_CUNG[body.sign] || body.sign} ${docSo(body.sign_degree, 0)}°`;
}

// Câu mở đầu trang, nói bằng lời thường ba điều đang diễn ra trên trời.
export function cauMoDau(luc) {
  if (!luc) return [];
  const mt = luc.mat_troi;
  const tr = luc.mat_trang;
  const cau = [];
  const qua = mt.tiet_khi.da_qua_ngay;
  cau.push(
    qua < 1
      ? `Mặt trời vừa tới tiết ${mt.tiet_khi.ten} hôm nay.`
      : `Mặt trời đang ở tiết ${mt.tiet_khi.ten}, ngày thứ ${Math.floor(qua) + 1}.`,
  );
  cau.push(`${tr.ten_pha}, sáng ${docSo(tr.phan_sang * 100, 0)}%.`);
  if (luc.tu_truong) cau.push(luc.tu_truong.loi);
  return cau;
}

const CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"];

// Diễn phép Mai Hoa thành ba dòng tính, để người xem tự cộng lại được.
// Tên chi đọc thẳng từ con số máy chủ đã dùng (Tý là 1 … Hợi là 12), để dòng chữ không lệch với phép tính.
export function buocMaiHoa(phep) {
  if (!phep) return [];
  const ba = phep.year_branch_idx + phep.lunar_month + phep.lunar_day;
  const bon = ba + phep.hour_branch_idx;
  const du = (tong, chia) => (tong % chia === 0 ? chia : tong % chia);
  return [
    {
      nhan: "Quẻ trên",
      tinh: `năm ${CHI[phep.year_branch_idx - 1]} ${phep.year_branch_idx} + tháng ${phep.lunar_month} + ngày ${phep.lunar_day} = ${ba}`,
      ket: `chia 8 dư ${du(ba, 8)}`,
      ra: phep.upper_trigram,
    },
    {
      nhan: "Quẻ dưới",
      tinh: `${ba} + giờ ${CHI[phep.hour_branch_idx - 1]} ${phep.hour_branch_idx} = ${bon}`,
      ket: `chia 8 dư ${du(bon, 8)}`,
      ra: phep.lower_trigram,
    },
    {
      nhan: "Hào động",
      tinh: `${bon}`,
      ket: `chia 6 dư ${du(bon, 6)}`,
      ra: `hào ${du(bon, 6)}`,
    },
  ];
}

export function chiCua(canChi) {
  const tu = (canChi || "").trim().split(/\s+/);
  return tu[tu.length - 1] || "";
}

function lechCoDau(a, b) {
  return ((a - b + 540) % 360) - 180;
}

const CHU_KY_NAM = { jupiter: 11.862, saturn: 29.457 };

// Đặt bức ảnh lúc sinh cạnh bức ảnh lúc này. Chỉ nêu điều đo được, không luận.
export function soVoiLucSinh(sinh, nay, skySinh, skyNay) {
  if (!sinh || !nay) return null;
  const tuoiNam = (Date.parse(nay.luc.utc) - Date.parse(sinh.luc.utc)) / (365.2422 * 86400000);
  if (!(tuoiNam >= 0)) return null;

  // Mặt trời đi chừng 0,9856° mỗi ngày; còn bao nhiêu độ nữa thì về đúng chỗ lúc sinh.
  const conDo = ((sinh.mat_troi.kinh_do - nay.mat_troi.kinh_do) % 360 + 360) % 360;
  const conNgay = conDo / 0.9856;

  const tim = (sky, ten) => (sky?.bodies || []).find((b) => b.name === ten);
  const hanhTinh = ["jupiter", "saturn"].map((ten) => {
    const luc0 = tim(skySinh, ten);
    const luc1 = tim(skyNay, ten);
    if (!luc0 || !luc1) return null;
    const phanVong = (((luc1.ecliptic_longitude - luc0.ecliptic_longitude) % 360 + 360) % 360) / 360;
    const soVong = Math.max(0, Math.round(tuoiNam / CHU_KY_NAM[ten] - phanVong));
    return {
      ten,
      tenVi: TEN_THIEN_THE[ten],
      chuKy: CHU_KY_NAM[ten],
      lucSinh: viTriThienThe(luc0),
      lucNay: viTriThienThe(luc1),
      soVong,
      phanVong,
      cachChoCu: Math.abs(lechCoDau(luc1.ecliptic_longitude, luc0.ecliptic_longitude)),
    };
  }).filter(Boolean);

  const tru = (anh, ten) => anh.bon_tru.find((b) => b.tru === ten)?.can_chi || "";
  const trung = [];
  // Năm tuổi tính theo năm âm lịch (đổi ở Tết), không theo trụ năm đổi ở Lập xuân.
  const chiNamAm = (anh) => chiCua(anh.mat_trang.nam_am_can_chi);
  if (tuoiNam > 1 && chiNamAm(sinh) === chiNamAm(nay)) trung.push(`Năm nay cùng chi ${chiNamAm(nay)} với năm sinh của bạn, dân gian gọi là năm tuổi.`);
  if (sinh.mat_troi.tiet_khi.ten === nay.mat_troi.tiet_khi.ten) trung.push(`Mặt trời đang ở đúng tiết ${nay.mat_troi.tiet_khi.ten} như lúc bạn sinh.`);
  if (sinh.mat_trang.ngay_am === nay.mat_trang.ngay_am) trung.push(`Trăng hôm nay cùng ngày âm (${tenNgayAm(nay.mat_trang.ngay_am)}) với ngày bạn sinh.`);
  if (tru(sinh, "ngay") === tru(nay, "ngay")) trung.push(`Hôm nay trùng ngày ${tru(nay, "ngay")} với ngày bạn sinh; sáu mươi ngày mới có một lần.`);

  return {
    tuoiNam,
    tuoiMu: nay.mat_trang.nam_am - sinh.mat_trang.nam_am + 1,
    conNgaySinhNhat: conNgay,
    hanhTinh,
    trung,
  };
}
