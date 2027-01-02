/**
 * Cầu nối Truy Xuất 3 Lớp cho Tử Vi (`decisions/0059`, 0-LLM):
 * - Ánh xạ nhãn sách tiếng Việt sang `book_id` thật trong `data/restored_books/`.
 * - Tải đệm một lần bộ Định Lý Gốc 5 tầng từ `/api/tu-vi/dinh-ly-goc`.
 * - Chọn đúng 2–3 Định Lý Gốc sát ngữ cảnh (thẻ tóm tắt, cung, cặp trục, toàn cục).
 */

const BANG_SACH = [
  {
    match: /nghi[ệe]m\s*l[ýy]|thi[êe]n\s*l[ươơ]ng/i,
    bookId: "tu-vi-nghiem-ly-toan-thu-thien-luong",
    title: "Tử Vi Nghiệm Lý (Tham khảo đối chiếu)",
    isPd: false,
  },
  {
    match: /trung\s*ch[âa]u/i,
    bookId: "trung-chau-tu-vi-dau-so-2",
    title: "Trung Châu Tử Vi Đẩu Số (Tham khảo đối chiếu)",
    isPd: false,
  },
  {
    match: /h[àa]m\s*s[ốo]/i,
    bookId: "tu-vi-ham-so",
    title: "Tử Vi Hàm Số (Tham khảo đối chiếu)",
    isPd: false,
  },
  {
    match: /la\s*h[ồo]ng\s*ti[êe]n|to[àa]n\s*th[ưư].*1550/i,
    bookId: "tu-vi-dau-so-toan-thu-la-hong-tien-pd",
    title: "Tử Vi Đẩu Số Toàn Thư (La Hồng Tiên · 1550)",
    isPd: true,
  },
  {
    match: /to[àa]n\s*th[ưư]|v[ũu]\s*t[àa]i\s*l[ụu]c/i,
    bookId: "tu-vi-dau-so-toan-thu-viet",
    title: "Tử Vi Đẩu Số Toàn Thư (Bản đối chiếu Hán–Việt)",
    isPd: true,
  },
  {
    match: /chi[ếe]u\s*[đd][ởo]m|nh[ậa]p\s*c[ốo]t/i,
    bookId: "chieu-dom-nhap-cot-q4",
    title: "Chiếu Đởm Kinh & Nhập Cốt Tiên Kinh (Khảo lục Q.4)",
    isPd: true,
  },
  {
    match: /[đd][ạa]o\s*t[ạa]ng/i,
    bookId: "dao-tang-tu-vi-dau-so",
    title: "Chính Thống Đạo Tạng · Tử Vi Đẩu Số",
    isPd: true,
  },
  {
    match: /tinh\s*h[ọo]c\s*[đd][ạa]i\s*th[àa]nh/i,
    bookId: "tu-vi-tinh-hoc-dai-thanh-quyen-1-3-pd",
    title: "Khâm Định Tinh Học Đại Thành (Q.1–3)",
    isPd: true,
  },
  {
    match: /tr[ươơ]ng\s*qu[ảa]/i,
    bookId: "tu-vi-truong-qua-tinh-tong-pd",
    title: "Trương Quả Tinh Tông (Tứ Khố)",
    isPd: true,
  },
  {
    match: /di[ễe]n\s*c[ầa]m/i,
    bookId: "tu-vi-dien-cam-thong-toan-pd",
    title: "Diễn Cầm Thông Toản",
    isPd: true,
  },
  {
    match: /linh\s*[đd][àa]i/i,
    bookId: "tu-vi-linh-dai-bi-uyen-duu-quy-tai-pd",
    title: "Linh Đài Bí Uyển",
    isPd: true,
  },
  {
    match: /c[ầa]m\s*[đd][ươơ]ng|b[íi]ch\s*[áa]o/i,
    bookId: "tu-vi-co-kim-cam-duong-bich-ao-vong-dau-pd",
    title: "Ngũ Tinh Bích Áo · Cầm Đường Tinh Học",
    isPd: true,
  },
  {
    match: /th[ôo]ng\s*chi[êe]m/i,
    bookId: "tu-vi-thong-chiem-dai-tuong-lich-tinh-kinh-pd",
    title: "Thông Chiêm Đại Tượng Lịch Tinh Kinh",
    isPd: true,
  },
  {
    match: /t[âa]n\s*bi[êe]n|ph[ée]p\s*an|s[ổo]\s*tay/i,
    bookId: "so-tay-phep-an-tu-vi",
    title: "Sổ Tay Đối Chiếu Phép An Sao Tử Vi",
    isPd: true,
  },
  {
    match: /th[ựuư]c\s*ch[ứu]ng/i,
    bookId: "tu-vi-thuc-chung-tong-hop",
    title: "Tử Vi Thực Chứng Tổng Hợp",
    isPd: true,
  },
];

export const MAC_DINH_SACH_GOC = {
  bookId: "tu-vi-dau-so-toan-thu-viet",
  title: "Tử Vi Đẩu Số Toàn Thư (Bản đối chiếu Hán–Việt)",
  isPd: true,
  pageHint: null,
};

export function giaiMaNguonSach(label) {
  const s = String(label || "").trim();
  if (!s) return { ...MAC_DINH_SACH_GOC };
  const pm = /(?:trang|tr\.?)\s*(\d{1,4})/i.exec(s);
  const pageHint = pm ? Number(pm[1]) : null;
  for (const row of BANG_SACH) {
    if (row.match.test(s)) {
      return {
        bookId: row.bookId,
        title: row.title,
        isPd: row.isPd,
        pageHint: pageHint && pageHint >= 1 ? pageHint : null,
      };
    }
  }
  return {
    bookId: MAC_DINH_SACH_GOC.bookId,
    title: s,
    isPd: MAC_DINH_SACH_GOC.isPd,
    pageHint: pageHint && pageHint >= 1 ? pageHint : null,
  };
}

let _cacheList = null;
let _inflight = null;

export function resetCacheDinhLy() {
  _cacheList = null;
  _inflight = null;
}

export async function taiDinhLyGoc() {
  if (_cacheList && _cacheList.length) return _cacheList;
  if (_inflight) return _inflight;
  _inflight = fetch("/api/tu-vi/dinh-ly-goc")
    .then(async (res) => {
      if (!res.ok) throw new Error("Khong tai duoc dinh ly goc");
      const data = await res.json().catch(() => null);
      const list = Array.isArray(data?.dinh_ly) ? data.dinh_ly : [];
      if (!list.length) throw new Error("Danh sach dinh ly goc rong");
      _cacheList = list;
      return list;
    })
    .finally(() => {
      _inflight = null;
    });
  return _inflight;
}

const ANH_XA_NGU_CANH = {
  cot_cach: ["am_duong", "tam_hop", "vo_chinh_dieu"],
  viec_tien: ["loc_kinh_da", "tu_phu_sat_pha", "ta_huu"],
  tinh_cam: ["dao_hong_duyen_canh", "cu_nhat_ngon_tu", "giai_than_thao_nut"],
  nam_nay: ["dai_van_10_nam", "luu_nien_tieu_han", "thien_ma"],
  menh: ["am_duong", "vo_chinh_dieu", "tam_hop"],
  phu_mau: ["phu_mau_dien_trach", "khoi_viet_ky", "xuong_khuc"],
  phuc_duc: ["phuc_duc_quan_loc", "dong_am_tu_thien", "tuan_triet"],
  dien_trach: ["phu_mau_dien_trach", "tu_phu_sat_pha", "giai_than_thao_nut"],
  quan_loc: ["phuc_duc_quan_loc", "ta_huu", "thien_ma"],
  no_boc: ["ta_huu", "xuong_khuc", "cu_nhat_ngon_tu"],
  thien_di: ["thien_ma", "am_duong", "dai_van_10_nam"],
  tat_ach: ["thuy_hoa_ky_te", "dong_am_tu_thien", "hoa_linh"],
  tai_bach: ["loc_kinh_da", "tu_hoa_tong_khong", "khong_kiep"],
  tu_tuc: ["co_nguyet_dong_luong", "xuong_khuc", "dao_hong_duyen_canh"],
  phu_the: ["dao_hong_duyen_canh", "tham_liem_kiem_soat", "cu_nhat_ngon_tu"],
  huynh_de: ["ta_huu", "loc_kinh_da", "giai_than_thao_nut"],
  menh_than: ["am_duong", "dai_van_10_nam", "vo_chinh_dieu"],
  tai_phuc: ["loc_kinh_da", "phuc_duc_quan_loc", "tu_hoa_tong_khong"],
  menh_no: ["ta_huu", "cu_nhat_ngon_tu", "khoi_viet_ky"],
  quan_phu: ["phuc_duc_quan_loc", "dao_hong_duyen_canh", "tham_liem_kiem_soat"],
  toan_cuc: ["tu_hoa_tong_khong", "tuan_triet", "tam_hop"],
};

export function timDinhLyChoNguCanh(key, danhSach, toiDa = 3) {
  if (!Array.isArray(danhSach) || !danhSach.length) return [];
  const uuTien = ANH_XA_NGU_CANH[String(key || "").trim()] || ANH_XA_NGU_CANH.toan_cuc;
  const byId = new Map(
    danhSach
      .filter((item) => item && typeof item === "object" && item.id)
      .map((item) => [item.id, item]),
  );
  const chon = [];
  for (const id of uuTien) {
    if (byId.has(id)) chon.push(byId.get(id));
    if (chon.length >= toiDa) return chon;
  }
  for (const item of danhSach) {
    if (!item || typeof item !== "object" || !item.id) continue;
    if (!chon.some((x) => x.id === item.id)) chon.push(item);
    if (chon.length >= toiDa) break;
  }
  return chon;
}
