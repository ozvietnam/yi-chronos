/**
 * Chuyển đổi mã `urn:yi:*` sang tên sách tiếng Việt sạch và `bookSlug` PUBLIC-DOMAIN đã kiểm chứng
 * để mở `BookSourceModal` qua sự kiện `yi:open-book-source`. Không bao giờ hiển thị `urn:yi:*` thô.
 *
 * Mọi `bookSlug` khác `null` phải đồng bộ với `engine/yi_wiki/urn_labels.py` và đạt
 * `is_public_domain_manifest()` trong `data/restored_books/<slug>/manifest.json`.
 */
const URN_BOOK_MAP = {
  "36979": ["Tư liệu nhân tướng cổ điển", null],
  "bang-giam": ["Băng Giám", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "bat-tu": ["Tư liệu Bát Tự", null],
  "cau-sach": ["Cổ thư Mai Hoa", null],
  "cheiro-1897": ["Nhân tướng phương Tây — Cheiro (1897)", "nhan-tuong-tay-phuong-cheiro-galton"],
  "cheiro-1898": ["Nhân tướng phương Tây — Cheiro (1898)", "nhan-tuong-tay-phuong-cheiro-galton"],
  "cheiroslanguageo00hamo": ["Ngôn ngữ bàn tay — Cheiro", "nhan-tuong-tay-phuong-cheiro-galton"],
  "chu-dich": ["Chu Dịch", null],
  "chu-dich-64-que": ["Chu Dịch · 64 Quẻ", null],
  "chu-dich-mai-hoa": ["Chu Dịch & Mai Hoa Dịch Số", null],
  "chu-dich-phong": ["Chu Dịch (tư liệu cổ)", null],
  "ditiansui": ["Trích Thiên Tủy", "bat-tu-trich-thien-tuy-nguyen-ban-pd"],
  "ditiansui-xien-vi": ["Trích Thiên Tủy Xiển Vi", "bat-tu-trich-thien-tuy-nguyen-ban-pd"],
  "duong-trach-phong-thuy-co": ["Dương Trạch Phong Thủy", null],
  "elementsofexperi00scriuoft": ["Ngữ âm thực nghiệm — E. W. Scripture (1902)", "nhan-tuong-scripture-1902-pd"],
  "ha-lac-ly-so": ["Hà Lạc Lý Số", null],
  "ha-lac-tinh-uan": ["Hà Lạc Tinh Uẩn", null],
  "ham-long-kinh": ["Hám Long Kinh", "phong-thuy-ham-long-kinh-duong-quan-tung-pd"],
  "hiep-ky-bien-phuong-thu": ["Hiệp Kỷ Biện Phương Thư", "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd"],
  "hiep_ky_bien_phuong_thu": ["Hiệp Kỷ Biện Phương Thư", "lich-hiep-ky-bien-phuong-thu-tinh-hoa-pd"],
  "hoang-cuc-kinh-the": ["Hoàng Cực Kinh Thế", "ha-lac-hoang-cuc-kinh-the-quan-vat-pd"],
  "hoang_cuc_kinh_the": ["Hoàng Cực Kinh Thế", "ha-lac-hoang-cuc-kinh-the-quan-vat-pd"],
  "hoang-de-noi-kinh-to-van": ["Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"],
  "hoang-kim-sac-hoa-chau-lam": ["Hoàng Kim Sách · Hỏa Châu Lâm", "luc-hao-hoang-kim-sach-toan-bien-pd"],
  "kinh-truyen-thich-tu": ["Kinh Truyện Thích Từ", "kinh-dich-kinh-truyen-thich-tu-160-hu-tu"],
  "kinh_truyen_thich_tu": ["Kinh Truyện Thích Từ", "kinh-dich-kinh-truyen-thich-tu-160-hu-tu"],
  "ky-mon-don-giap-co": ["Kỳ Môn Độn Giáp", "ky-mon-don-giap-dien-nghia-pd"],
  "ky-mon-ton-giao": ["Kỳ Môn Độn Giáp (cổ bản)", "ky-mon-don-giap-thong-tong-yen-ba-pd"],
  "le-ky-nhac-ky": ["Lễ Ký · Nhạc Ký", "nhan-tuong-le-ky-nhac-ky-pd"],
  "luc-nham-chi-nam": ["Đại Lục Nhâm Chỉ Nam", "ky-mon-dai-luc-nham-chi-nam-pd"],
  "luc-nham-dai-toan": ["Đại Lục Nhâm Đại Toàn", "ky-mon-luc-nham-dai-toan-quyen-1-2-pd"],
  "ma-yi-than-tuong": ["Ma Y Thần Tướng", "nhan-tuong-ma-y-toan-bien-thai-thanh"],
  "mai-hoa-dich-so": ["Mai Hoa Dịch Số", "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd"],
  "mai_hoa_dich_so": ["Mai Hoa Dịch Số", "mai-hoa-dich-so-thieu-khang-tiet-nguyen-ban-pd"],
  "minordialoguesto00seneuoft": ["Đối thoại Triết học — Seneca", "nhan-tuong-seneca-1889-pd"],
  "nhan-luan-dai-thong-phu": ["Nhân Luân Đại Thống Phú", "nhan-tuong-nhan-luan-dai-thong-phu-pd"],
  "quan-tu-noi-nghiep": ["Quản Tử · Nội Nghiệp", "nhan-tuong-quan-tu-noi-nghiep-pd"],
  "shenxiang-quanbian": ["Thần Tướng Toàn Biên", "nhan-tuong-ma-y-toan-bien-thai-thanh"],
  "taiqing-shenjian": ["Thái Thanh Thần Giám", "thai-thanh-than-giam-tu-kho-pd"],
  "tam-menh-thong-hoi": ["Tam Mệnh Thông Hội", "bat-tu-tam-menh-thong-hoi-quyen-1-2-pd"],
  "tam-tuong-thien": ["Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tam_tuong_thien": ["Tâm Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tang-san-boc-dich": ["Tăng San Bốc Dịch", "luc-hao-tang-san-boc-dich-kinh-dien-pd"],
  "tang_san_boc_dich": ["Tăng San Bốc Dịch", "luc-hao-tang-san-boc-dich-kinh-dien-pd"],
  "tang-thu": ["Táng Thư", "phong-thuy-thanh-nang-tang-thu-pd"],
  "thai-at-kim-kinh": ["Thái Ất Kim Kính Thức Kinh", "ky-mon-thai-at-kim-kinh-thuc-kinh-pd"],
  "thai-at-kim-kinh-thuc-kinh": ["Thái Ất Kim Kính Thức Kinh", "ky-mon-thai-at-kim-kinh-thuc-kinh-pd"],
  "than-so-co-hoc": ["Thần Số Cổ Học", null],
  "thanh-nang-kinh": ["Thanh Nang Kinh", "phong-thuy-thanh-nang-tang-thu-pd"],
  "thiet-ban": ["Thiết Bản Thần Số", null],
  "thiet-ban-co-hoc": ["Thiết Bản Thần Số", null],
  "thuyet-van-giai-tu": ["Thuyết Văn Giải Tự", "kinh-dich-thuyet-van-giai-tu-15-quyen-540-bo-thu"],
  "thuyet_van_giai_tu": ["Thuyết Văn Giải Tự", "kinh-dich-thuyet-van-giai-tu-15-quyen-540-bo-thu"],
  "thuyet-van-kinh-truyen": ["Thuyết Văn & Kinh Truyện", null],
  "to_van": ["Hoàng Đế Nội Kinh · Tố Vấn", "kinh-dich-hoang-de-noi-kinh-ngu-van-luc-khi-pd"],
  "trich-thien-tuy": ["Trích Thiên Tủy", "bat-tu-trich-thien-tuy-nguyen-ban-pd"],
  "tu-thu-co-van": ["Tứ Thư Cổ Văn", null],
  "tu-vi": ["Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-la-hong-tien-pd"],
  "tuan-tu-phi-tuong-thien": ["Tuân Tử · Phi Tướng Thiên", "nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "tuan-tu-tu-than": ["Tuân Tử · Tu Thân", "nhan-tuong-tuan-tu-tu-than-pd"],
  "tuvidauso-zh": ["Tử Vi Đẩu Số Toàn Thư", "tu-vi-dau-so-toan-thu-la-hong-tien-pd"],
  "yen-ba-dieu-tau-ca": ["Yên Ba Điếu Tẩu Ca", "ky-mon-don-giap-thong-tong-yen-ba-pd"],
  "yuanhai": ["Uyên Hải Tử Bình", "bat-tu-uyen-hai-tu-binh-tuyen-tap-pd"],
  "zengshan-buyi": ["Tăng San Bốc Dịch", "luc-hao-tang-san-boc-dich-kinh-dien-pd"],
  "zhouyi-shuogua": ["Chu Dịch · Thuyết Quái", null],
  "zhouyi-xici-shang": ["Chu Dịch · Hệ Từ Thượng", null],
  "zhouyi-xugua": ["Chu Dịch · Tự Quái", null],
  "zhouyi-zagua": ["Chu Dịch · Tạp Quái", null],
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
    const trimmed = tail[0].trim();
    const m = /^([pqcg])(\d+)$/i.exec(trimmed);
    if (m) {
      const kind = m[1].toLowerCase();
      const num = Number(m[2]);
      if (kind === "q") sec = ` (quyển ${num})`;
      else if (kind === "c") sec = ` (chương ${num})`;
      else if (kind === "p") sec = ` (phần ${num})`;
    } else if (tail.length === 1 && /^\d+(?:-\d+)?$/.test(trimmed) && key === "kinh-truyen-thich-tu") {
      sec = ` (mục ${trimmed})`;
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
