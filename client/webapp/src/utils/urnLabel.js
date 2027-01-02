/**
 * Chuyển đổi mã `urn:yi:*` sang tên sách tiếng Việt sạch và `bookSlug` để mở `BookSourceModal`
 * qua sự kiện `yi:open-book-source`. Không bao giờ hiển thị `urn:yi:*` thô ra giao diện người đọc.
 */
const URN_BOOK_MAP = {
  "36979": ["Tư liệu nhân tướng cổ điển", null],
  "bang-giam": ["Băng Giám", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "bat-tu": ["Tư liệu Bát Tự", null],
  "cau-sach": ["Cổ thư Mai Hoa", null],
  "cheiro-1897": ["Nhân tướng phương Tây — Cheiro (1897)", "nhan-tuong-tay-phuong-cheiro-galton"],
  "cheiro-1898": ["Nhân tướng phương Tây — Cheiro (1898)", "nhan-tuong-tay-phuong-cheiro-galton"],
  "cheiroslanguageo00hamo": ["Ngôn ngữ bàn tay — Cheiro", "nhan-tuong-tay-phuong-cheiro-galton"],
  "chu-dich": ["Chu Dịch", "kinh-dich-tron-bo-ngo-tat-to"],
  "chu-dich-64-que": ["Chu Dịch · 64 Quẻ", "kinh-dich-tron-bo-ngo-tat-to"],
  "chu-dich-mai-hoa": ["Chu Dịch & Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"],
  "chu-dich-phong": ["Chu Dịch (tư liệu cổ)", "kinh-dich-tron-bo-ngo-tat-to"],
  "ditiansui": ["Trích Thiên Tủy", "trich-thien-tuy-binh-chu-nham-thiet-tieu"],
  "ditiansui-xien-vi": ["Trích Thiên Tủy Xiển Vi", "trich-thien-tuy-binh-chu-nham-thiet-tieu"],
  "duong-trach-phong-thuy-co": ["Dương Trạch Phong Thủy", "phong-thuy-tam-quai-trach"],
  "elementsofexperi00scriuoft": ["Ngữ âm thực nghiệm — E. W. Scripture (1902)", "nhan-tuong-scripture-1902-pd"],
  "ha-lac-ly-so": ["Hà Lạc Lý Số", "bat-tu-ha-lac-va-quy-dao-doi-nguoi"],
  "ha-lac-tinh-uan": ["Hà Lạc Tinh Uẩn", "bat-tu-ha-lac-va-quy-dao-doi-nguoi"],
  "ham-long-kinh": ["Hám Long Kinh", "lac-thu-cuu-tinh-phong-thuy-nha-o"],
  "hiep-ky-bien-phuong-thu": ["Hiệp Kỷ Biện Phương Thư", "chon-viec-theo-lich-am"],
  "hiep_ky_bien_phuong_thu": ["Hiệp Kỷ Biện Phương Thư", "chon-viec-theo-lich-am"],
  "hoang-cuc-kinh-the": ["Hoàng Cực Kinh Thế", "hoang-cuc-kinh-the-thuong"],
  "hoang_cuc_kinh_the": ["Hoàng Cực Kinh Thế", "hoang-cuc-kinh-the-thuong"],
  "hoang-de-noi-kinh-to-van": ["Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"],
  "hoang-kim-sac-hoa-chau-lam": ["Hoàng Kim Sách · Hỏa Châu Lâm", "boc-phe-chinh-tong"],
  "kinh-truyen-thich-tu": ["Kinh Truyện Thích Từ", null],
  "kinh_truyen_thich_tu": ["Kinh Truyện Thích Từ", null],
  "ky-mon-don-giap-co": ["Kỳ Môn Độn Giáp", "ki-mon-don-giap"],
  "ky-mon-ton-giao": ["Kỳ Môn Độn Giáp (cổ bản)", "ki-mon-don-giap"],
  "le-ky-nhac-ky": ["Lễ Ký · Nhạc Ký", "nhan-tuong-le-ky-nhac-ky-pd"],
  "luc-nham-chi-nam": ["Đại Lục Nhâm Chỉ Nam", "don-toan-than-dieu"],
  "luc-nham-dai-toan": ["Đại Lục Nhâm Đại Toàn", "don-toan-than-dieu"],
  "ma-yi-than-tuong": ["Ma Y Thần Tướng", "nhan-tuong-ma-y-toan-bien-thai-thanh"],
  "mai-hoa-dich-so": ["Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"],
  "mai_hoa_dich_so": ["Mai Hoa Dịch Số", "dich-hoc-tinh-hoa-nguyen-duy-can"],
  "minordialoguesto00seneuoft": ["Đối thoại Triết học — Seneca", null],
  "nhan-luan-dai-thong-phu": ["Nhân Luân Đại Thống Phú", "nhan-tuong-nhan-luan-dai-thong-phu-pd"],
  "quan-tu-noi-nghiep": ["Quản Tử · Nội Nghiệp", "nhan-tuong-quan-tu-noi-nghiep-pd"],
  "shenxiang-quanbian": ["Thần Tướng Toàn Biên", "nhan-tuong-ma-y-toan-bien-thai-thanh"],
  "taiqing-shenjian": ["Thái Thanh Thần Giám", "nhan-tuong-ma-y-toan-bien-thai-thanh"],
  "tam-menh-thong-hoi": ["Tam Mệnh Thông Hội", "du-bao-theo-tu-binh"],
  "tam-tuong-thien": ["Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tam_tuong_thien": ["Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tang-san-boc-dich": ["Tăng San Bốc Dịch", "tang-san-boc-dich"],
  "tang_san_boc_dich": ["Tăng San Bốc Dịch", "tang-san-boc-dich"],
  "tang-thu": ["Táng Thư", "lac-thu-cuu-tinh-phong-thuy-nha-o"],
  "thai-at-kim-kinh": ["Thái Ất Kim Kính Thức Kinh", null],
  "thai-at-kim-kinh-thuc-kinh": ["Thái Ất Kim Kính Thức Kinh", null],
  "than-so-co-hoc": ["Thần Số Cổ Học", "cheiro-book-of-numbers"],
  "thanh-nang-kinh": ["Thanh Nang Kinh", "lac-thu-cuu-tinh-phong-thuy-nha-o"],
  "thiet-ban": ["Thiết Bản Thần Số", "thiet-ban-than-so"],
  "thiet-ban-co-hoc": ["Thiết Bản Thần Số", "thiet-ban-than-so"],
  "thuyet-van-giai-tu": ["Thuyết Văn Giải Tự", null],
  "thuyet_van_giai_tu": ["Thuyết Văn Giải Tự", null],
  "thuyet-van-kinh-truyen": ["Thuyết Văn & Kinh Truyện", null],
  "to_van": ["Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"],
  "trich-thien-tuy": ["Trích Thiên Tủy", "trich-thien-tuy-binh-chu-nham-thiet-tieu"],
  "tu-thu-co-van": ["Tứ Thư Cổ Văn", "tu-thu-binh-giai"],
  "tu-vi": ["Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-viet"],
  "tuan-tu-phi-tuong-thien": ["Tuân Tử · Phi Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tuan-tu-tu-than": ["Tuân Tử · Tu Thân", "nhan-tuong-tuan-tu-tu-than-pd"],
  "tuvidauso-zh": ["Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-viet"],
  "yen-ba-dieu-tau-ca": ["Yên Ba Điếu Tẩu Ca", null],
  "yuanhai": ["Uyên Hải Tử Bình", "du-bao-theo-tu-binh"],
  "zengshan-buyi": ["Tăng San Bốc Dịch", "tang-san-boc-dich"],
  "zhouyi-shuogua": ["Chu Dịch · Thuyết Quái", "kinh-dich-tron-bo-ngo-tat-to"],
  "zhouyi-xici-shang": ["Chu Dịch · Hệ Từ Thượng", "kinh-dich-tron-bo-ngo-tat-to"],
  "zhouyi-xugua": ["Chu Dịch · Tự Quái", "kinh-dich-tron-bo-ngo-tat-to"],
  "zhouyi-zagua": ["Chu Dịch · Tạp Quái", "kinh-dich-tron-bo-ngo-tat-to"],
};

const INTERNAL_URN_RE = /^urn:yi:(?:repo|doc_gg):/i;
const ANY_URN_RE = /urn:yi:[a-zA-Z0-9_/\-.:]+/gi;

function titleFromSlug(slug) {
  const cleaned = String(slug || "").replace(/[_-]+/g, " ").trim();
  if (!cleaned || /^\d+$/.test(cleaned) || cleaned.length > 64) return "Tư liệu cổ học";
  return cleaned.split(/\s+/).map((w) => (w ? w[0].toUpperCase() + w.slice(1) : "")).join(" ");
}

export function parseUrnLabel(rawUrn) {
  const raw = String(rawUrn || "").trim();
  if (!raw || INTERNAL_URN_RE.test(raw) || /\.(?:md|py|jsonl?)\b/i.test(raw)) {
    return { title: "", bookSlug: null };
  }
  if (!/^urn:yi:/i.test(raw)) {
    return { title: raw, bookSlug: null };
  }
  const parts = raw.split(":");
  let key = "";
  let tail = [];
  if (parts.length >= 4) {
    const p2 = parts[2].toLowerCase();
    const p3 = parts[3].toLowerCase();
    if (["wikisource", "gutenberg", "archive", "ctext", "test", "repo", "doc_gg"].includes(p2)) {
      key = p3;
      tail = parts.slice(4);
    } else if (Object.prototype.hasOwnProperty.call(URN_BOOK_MAP, p2)) {
      key = p2;
      tail = parts.slice(3);
    } else {
      key = p3;
      tail = parts.slice(4);
    }
  } else if (parts.length === 3) {
    key = parts[2].toLowerCase();
  } else {
    return { title: "Tư liệu cổ học", bookSlug: null };
  }

  const mapped = URN_BOOK_MAP[key];
  const baseTitle = mapped ? mapped[0] : titleFromSlug(key);
  const bookSlug = mapped ? mapped[1] : null;
  let sec = "";
  if (tail.length) {
    const m = /^([pqcg])(\d+)$/i.exec(tail[0].trim());
    if (m) {
      const kind = m[1].toLowerCase();
      const num = Number(m[2]);
      if (kind === "q") sec = ` (quyển ${num})`;
      else if (kind === "c") sec = ` (chương ${num})`;
      else if (kind === "p") sec = ` (phần ${num})`;
    }
  }
  return { title: `${baseTitle}${sec}`, bookSlug };
}

export function replaceUrnsInText(text) {
  const s = String(text || "");
  if (!/urn:yi:/i.test(s)) return s;
  return s.replace(ANY_URN_RE, (tok) => {
    const { title } = parseUrnLabel(tok);
    return title;
  });
}

export function openBookSource(bookSlug, title = "") {
  if (!bookSlug || typeof window === "undefined") return;
  window.dispatchEvent(
    new CustomEvent("yi:open-book-source", {
      detail: { bookSlug, title },
    }),
  );
}
