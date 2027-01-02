<script setup>
import { computed, ref } from "vue";
import { PDF_CATALOG } from "./pdfCatalog.js";

const VALID_PDF_IDS = new Set(PDF_CATALOG.map((b) => b.id));
const PROMPT_PDF_IDS = Object.freeze({
  classic: "nhan-tuong-nguyet-ba-dong-trung-ky-pd",
  "nhac-ky": "nhan-tuong-le-ky-nhac-ky-pd",
  "duc-sung-phu": "nhan-tuong-trang-tu-duc-sung-phu-pd",
  "trung-dung": "nhan-tuong-le-ky-trung-dung-pd",
  "quan-tu": "nhan-tuong-quan-tu-noi-nghiep-pd",
  "khuc-le": "nhan-tuong-le-ky-khuc-le-pd",
  "huong-dang": "nhan-tuong-luan-ngu-huong-dang-pd",
  "tri-y": "nhan-tuong-le-ky-tri-y-pd",
  seneca: "nhan-tuong-seneca-1889-pd",
  "hoc-ky": "nhan-tuong-le-ky-hoc-ky-pd",
  cicero: "nhan-tuong-cicero-1892-pd",
  quintilian: "nhan-tuong-quintilian-1903-pd",
  plutarch: "nhan-tuong-plutarch-1874-pd",
  locke: "nhan-tuong-john-locke-1889-pd",
  pascal: "nhan-tuong-blaise-pascal-1888-pd",
  daoduckinh: "nhan-tuong-dao-duc-kinh-pd",
  thoreau: "nhan-tuong-thoreau-walden-1882-pd",
  lubbock: "nhan-tuong-lubbock-pleasures-1896-pd",
  osler: "nhan-tuong-osler-aequanimitas-1906-pd",
  franklin: "nhan-tuong-franklin-tu-truyen-1859-pd",
  adamsmith: "nhan-tuong-adam-smith-1853-pd",
  gracian: "nhan-tuong-gracian-1892-pd",
  "aristotle-rhet": "nhan-tuong-aristotle-rhetoric-1857-pd",
  spinoza: "nhan-tuong-spinoza-ethics-1901-pd",
  laroche: "nhan-tuong-la-rochefoucauld-1896-pd",
  labruyere: "nhan-tuong-la-bruyere-1885-pd",
  hazlitt: "nhan-tuong-hazlitt-1910-pd",
  johnson: "nhan-tuong-samuel-johnson-1903-pd",
  lamb: "nhan-tuong-charles-lamb-1869-pd",
  spectator: "nhan-tuong-spectator-1894-pd",
  mill: "nhan-tuong-john-stuart-mill-1867-pd",
  stevenson: "nhan-tuong-stevenson-1881-pd",
  chesterton: "nhan-tuong-chesterton-1909-pd",
  hume: "nhan-tuong-david-hume-1889-pd",
  chesterfield: "nhan-tuong-chesterfield-1901-pd",
  ruskin: "nhan-tuong-john-ruskin-1909-pd",
  dewey: "nhan-tuong-john-dewey-1910-pd",
  holmes: "nhan-tuong-holmes-1889-pd",
  xenophon: "nhan-tuong-xenophon-1899-pd",
  kempis: "nhan-tuong-kempis-1884-pd",
  kropotkin: "nhan-tuong-kropotkin-1902-pd",
  boethius: "nhan-tuong-boethius-1897-pd",
  wagner: "nhan-tuong-wagner-1901-pd",
  palmer: "nhan-tuong-palmer-1897-pd",
  giaite: "nhan-tuong-tuan-tu-giai-te-pd",
  descartes: "nhan-tuong-descartes-1903-pd",
  chinhdanh: "nhan-tuong-tuan-tu-chinh-danh-pd",
  baconno: "nhan-tuong-bacon-novum-organum-1901-pd",
  thienluan: "nhan-tuong-tuan-tu-thien-luan-pd",
  plato: "nhan-tuong-plato-1900-pd",
  daitongsu: "nhan-tuong-trang-tu-dai-tong-su-pd",
  lucretius: "nhan-tuong-lucretius-1880-pd",
  ungdevuong: "nhan-tuong-trang-tu-ung-de-vuong-pd",
  faraday: "nhan-tuong-faraday-1908-pd",
  khacy: "nhan-tuong-trang-tu-khac-y-pd",
  tyndall: "nhan-tuong-tyndall-1871-pd",
  thiendao: "nhan-tuong-trang-tu-thien-dao-pd",
  poetics: "nhan-tuong-aristotle-poetics-1895-pd",
});

function resolvePromptPdfUrl(promptId) {
  const bookId = PROMPT_PDF_IDS[promptId];
  if (!bookId || !/^[a-z0-9-]+$/i.test(bookId) || !VALID_PDF_IDS.has(bookId)) return "";
  return `/api/library/restored-books/${bookId}/export-pdf`;
}

// Sáu mươi câu đọc gợi ý dài khoảng 5 giây để người dùng thoải mái khi bấm đo nhịp giọng.
// Thuần giao diện tạm trong bộ nhớ: không ghi âm, không lưu trữ, không gửi máy chủ.
const PROMPTS = [
  {
    id: "intro",
    label: "Giới thiệu ngắn",
    text: "Hôm nay tâm tôi bình tĩnh, hơi thở đều và giọng nói rõ ràng.",
    tip: "Đọc tự nhiên như đang trò chuyện ở khoảng cách 20–30 cm.",
    pace: "Hít nhẹ 1 giây · Đọc chậm đều · Thu hơi êm cuối câu",
    wave: [0.32, 0.62, 0.68, 0.64, 0.62, 0.58, 0.34],
  },
  {
    id: "wish",
    label: "Lời chúc đầu năm",
    text: "Chúc một năm thân khỏe, trí sáng, gia đạo thuận hòa và công việc vững vàng.",
    tip: "Giữ nhịp đều từ đầu đến cuối câu, không cần cố lên giọng.",
    pace: "Mở vai thả lỏng · Nối nhịp khoan thai · Dứt chữ gọn",
    wave: [0.3, 0.58, 0.72, 0.66, 0.74, 0.62, 0.32],
  },
  {
    id: "classic",
    label: "Nguyệt Ba tĩnh tâm",
    text: "Bảy tấc gương mặt không bằng một tấc tấm lòng; giữ tâm an thì phong thái sáng.",
    tip: "Gợi ý theo lời kết trong Nguyệt Ba Đỗng Trung Ký.",
    pace: "Ngắt nhẹ sau dấu chấm phẩy · Giữ giọng trầm ấm",
    wave: [0.28, 0.6, 0.62, 0.24, 0.64, 0.58, 0.28],
  },
  {
    id: "nhac-ky",
    label: "Nhạc Ký hòa thanh",
    text: "Lòng kính trọng thì tiếng ngay ngắn rõ ràng; lòng yêu thương thì lời êm ái dịu dàng.",
    tip: "Gợi ý theo Lễ Ký · Nhạc Ký — sáu sắc thái giọng đều biến đổi theo cảm xúc nhất thời.",
    pace: "Thở sâu trước khi đọc · Tránh ép cao độ cổ họng",
    wave: [0.3, 0.66, 0.62, 0.26, 0.56, 0.64, 0.3],
  },
  {
    id: "duc-sung-phu",
    label: "Trang Tử nước tĩnh",
    text: "Không ai soi mình trên dòng nước chảy; giữ lòng phẳng lặng thì nét mặt tự nhiên sáng rõ.",
    tip: "Gợi ý theo Trang Tử · Đức Sung Phù (hình hài lùi sau sự điềm tĩnh nội tâm).",
    pace: "Hạ nhịp 1 nhịp trước chữ cuối · Cảm nhận hơi thở đều",
    wave: [0.26, 0.56, 0.6, 0.28, 0.58, 0.5, 0.24],
  },
  {
    id: "trung-dung",
    label: "Trung Dung ôn hòa",
    text: "Chưa khởi thì ngay ngắn ở trong; biểu lộ ra thì vừa vặn đúng mực và dễ chịu.",
    tip: "Gợi ý theo Lễ Ký · Trung Dung (cân bằng cảm xúc tự nhiên, không gồng nén).",
    pace: "Giữ âm lượng vừa phải · Ngắt gọn giữa hai vế · Hạ êm",
    wave: [0.28, 0.58, 0.56, 0.22, 0.58, 0.54, 0.26],
  },
  {
    id: "quan-tu",
    label: "Quản Tử tĩnh ngôn",
    text: "Ngồi đứng ngay ngắn thì lòng lắng dịu; hơi thở đều đặn thì lời nói rõ và ấm.",
    tip: "Gợi ý theo Quản Tử · Nội Nghiệp (dáng ngay, định tâm và hơi thở làm nền giọng nói).",
    pace: "Thả lỏng vai trước khi nói · Nối tròn hơi · Dừng nhẹ",
    wave: [0.3, 0.62, 0.66, 0.3, 0.62, 0.56, 0.28],
  },
  {
    id: "khuc-le",
    label: "Khúc Lễ an định",
    text: "Tâm tĩnh và kính trọng làm gốc; nét mặt an định và lời nói rõ ràng ấm áp.",
    tip: "Gợi ý theo Lễ Ký · Khúc Lễ Thượng (từ dáng ngồi vững tới lời đáp chắc chắn).",
    pace: "Hít nhẹ trước khi mở lời · Đọc đều hai vế · Thu gọn cuối câu",
    wave: [0.28, 0.6, 0.64, 0.24, 0.6, 0.58, 0.28],
  },
  {
    id: "huong-dang",
    label: "Hương Đảng ôn hòa",
    text: "Khi thân quen thì giọng dịu dàng gần gũi; khi bàn việc lớn thì rõ ràng chừng mực.",
    tip: "Gợi ý theo Luận Ngữ · Hương Đảng Đệ Thập (điều tiết nhịp nói linh hoạt theo người nghe).",
    pace: "Nối tròn hơi giữa hai vế · Giữ âm lượng vừa đủ · Hạ nhẹ",
    wave: [0.3, 0.58, 0.62, 0.22, 0.64, 0.54, 0.26],
  },
  {
    id: "tri-y",
    label: "Tri Y tín ngôn",
    text: "Tâm yên lòng thuận thì thân tự an; lời nói có thực chất thì việc làm bền vững.",
    tip: "Gợi ý theo Lễ Ký · Tri Y (tâm–thân nương tựa hai chiều, chỉ hứa điều làm được).",
    pace: "Đọc chắc nhịp ở từng vế · Ngắt êm giữa câu · Thu gọn cuối hơi",
    wave: [0.28, 0.56, 0.62, 0.24, 0.62, 0.6, 0.28],
  },
  {
    id: "seneca",
    label: "Seneca chậm nhịp",
    text: "Chậm lại hai nhịp trước khi đáp lời; giữ nét mặt êm thì lòng sẽ bình an hơn.",
    tip: "Gợi ý theo Seneca · Tâm An (1889 — trì hoãn phản ứng lúc nóng giận).",
    pace: "Hít sâu chậm 1 nhịp · Phát âm dịu đều · Thả lỏng vai cuối câu",
    wave: [0.26, 0.52, 0.58, 0.22, 0.56, 0.52, 0.24],
  },
  {
    id: "hoc-ky",
    label: "Học Ký hỏi rõ",
    text: "Chậm rãi nghe hết ý người nói rồi mới hỏi lại cho rõ và êm dịu.",
    tip: "Gợi ý theo Lễ Ký · Học Ký (lắng nghe đủ trước khi đặt câu hỏi).",
    pace: "Nghe trọn câu trước khi đáp · Giữ âm lượng đều · Thu hơi êm",
    wave: [0.28, 0.58, 0.62, 0.26, 0.6, 0.54, 0.26],
  },
  {
    id: "cicero",
    label: "Cicero giọng ấm",
    text: "Giọng nói rõ mà không gấp gáp; biết lắng nghe người đối diện nói trọn câu.",
    tip: "Gợi ý theo Cicero · Phong Thái (1892 — giọng trò chuyện sáng rõ, không chen lời).",
    pace: "Giữ giọng trầm vừa · Ngắt gọn sau dấu chấm phẩy · Đáp thong thả",
    wave: [0.3, 0.62, 0.6, 0.24, 0.64, 0.56, 0.28],
  },
  {
    id: "quintilian",
    label: "Quintilian nghỉ nhịp",
    text: "Dừng nhẹ giữa hai vế câu để hơi thở thư thả và từng chữ tròn sáng.",
    tip: "Gợi ý theo Quintilian · Cử Chỉ (1903 — nghỉ ngơi điều độ giúp hồi phục sức và giữ giọng tự nhiên).",
    pace: "Thả lỏng cổ họng · Nghỉ đúng 1 nhịp giữa câu · Kết tròn chữ",
    wave: [0.28, 0.6, 0.66, 0.2, 0.62, 0.6, 0.28],
  },
  {
    id: "plutarch",
    label: "Plutarch dịu giọng",
    text: "Khi lòng sắp nóng, hãy hạ nhẹ giọng nói và giữ ánh nhìn thật dịu dàng.",
    tip: "Gợi ý theo Plutarch · Bình Thản & Dịu Nộ (1874 — hạ tông giọng ngược chiều cơn giận).",
    pace: "Hít chậm 1 giây · Giảm âm lượng nửa nhịp · Dứt chữ mềm",
    wave: [0.26, 0.56, 0.54, 0.22, 0.52, 0.48, 0.24],
  },
  {
    id: "locke",
    label: "John Locke nhẹ sáng",
    text: "Mở đầu buổi sáng bằng hơi thở thong thả và giọng nói êm ái không vội vã.",
    tip: "Gợi ý theo John Locke · Nếp Sống & Phong Thái (1889 — tránh giọng chói gắt lúc vừa thức dậy).",
    pace: "Mở vai đón ánh sáng · Đọc đều nhẹ · Thả lỏng cơ hàm",
    wave: [0.28, 0.54, 0.6, 0.26, 0.58, 0.54, 0.26],
  },
  {
    id: "pascal",
    label: "Pascal lời mộc",
    text: "Lời nói thật lòng thì giản dị sáng rõ, chẳng cần phô trương hay ồn ào.",
    tip: "Gợi ý theo Blaise Pascal · Suy Tưởng & Giải Ảo (1888 — hùng biện chân thật không khoe mẽ).",
    pace: "Đọc tự nhiên như trò chuyện · Không gồng nhấn · Thu hơi gọn",
    wave: [0.3, 0.6, 0.62, 0.24, 0.58, 0.52, 0.26],
  },
  {
    id: "daoduckinh",
    label: "Đạo Đức Kinh hơi mềm",
    text: "Gom hơi thở dịu nhẹ và chọn lời mộc mạc; yên tĩnh thì mọi điều sáng rõ.",
    tip: "Gợi ý theo Đạo Đức Kinh · Bản Vương Bật (chương 10, 23 & 81 — thở mềm, ít lời tự nhiên).",
    pace: "Thả lỏng vai cổ · Nhả hơi chậm rãi · Ngắt nhẹ giữa hai vế",
    wave: [0.24, 0.5, 0.54, 0.2, 0.52, 0.46, 0.22],
  },
  {
    id: "thoreau",
    label: "Thoreau buổi sáng",
    text: "Bắt đầu ngày mới thong thả, bớt ồn ào và sống thật với điều giản dị.",
    tip: "Gợi ý theo Henry David Thoreau · Walden (1882 — tỉnh táo buổi sáng và khoảng lặng hồi phục).",
    pace: "Hít đều 1 nhịp · Giữ giọng thoáng sáng · Thu hơi êm cuối câu",
    wave: [0.26, 0.56, 0.62, 0.24, 0.58, 0.52, 0.26],
  },
  {
    id: "lubbock",
    label: "Lubbock nhịp vừa",
    text: "Giữ lời hòa nhã, bớt phóng đại lo âu và chừa thời gian cho giấc ngủ đủ.",
    tip: "Gợi ý theo Sir John Lubbock · Niềm Vui Sống (1895–1896 — làm việc vừa sức và tránh lời nóng nảy).",
    pace: "Đọc đều khoan thai · Không ép âm lượng · Thư giãn hàm cuối câu",
    wave: [0.28, 0.58, 0.6, 0.22, 0.6, 0.54, 0.26],
  },
  {
    id: "osler",
    label: "Osler bình tĩnh",
    text: "Giữa lúc bận rộn nhất, giữ nhịp thở đều và đầu óc sáng rõ.",
    tip: "Gợi ý theo Sir William Osler · Aequanimitas (1906 — làm chủ thần kinh và yên tĩnh giữa chốn ồn).",
    pace: "Hít chậm 1 nhịp · Phát âm chắc êm · Dừng nhẹ cuối câu",
    wave: [0.28, 0.58, 0.64, 0.24, 0.58, 0.54, 0.26],
  },
  {
    id: "franklin",
    label: "Franklin tiết lời",
    text: "Chỉ nói điều có ích và bình thản bước qua những chuyện vặt thường ngày.",
    tip: "Gợi ý theo Benjamin Franklin · Tự truyện (1859 — tiết lời và rèn từng thói quen mỗi tuần).",
    pace: "Đọc gọn rõ chữ · Không nói vội · Thả lỏng vai cuối hơi",
    wave: [0.26, 0.56, 0.6, 0.22, 0.62, 0.54, 0.24],
  },
  {
    id: "adamsmith",
    label: "Adam Smith công bằng",
    text: "Nhìn lại lời mình bằng tấm gương công bằng để câu nói thêm dịu dàng.",
    tip: "Gợi ý theo Adam Smith · Lý Thuyết Về Tình Cảm Đạo Đức (1853 — tự chủ cảm xúc và cảm thông).",
    pace: "Giữ âm sắc ấm · Ngắt nhẹ giữa hai vế · Thu hơi êm",
    wave: [0.28, 0.6, 0.62, 0.24, 0.6, 0.56, 0.26],
  },
  {
    id: "gracian",
    label: "Gracián lắng yên",
    text: "Nước đục để yên sẽ tự trong; chậm một hơi trước khi trao lời nhận xét.",
    tip: "Gợi ý theo Baltasar Gracián · Nghệ Thuật Sống Khôn Ngoan (1892 — châm ngôn CXXXVIII & CLX).",
    pace: "Hạ nhịp thật chậm · Nghỉ rõ giữa câu · Kết tròn chữ cuối",
    wave: [0.24, 0.52, 0.56, 0.2, 0.54, 0.5, 0.22],
  },
  {
    id: "aristotle-rhet",
    label: "Aristotle sáng rõ",
    text: "Lời nói đẹp nhất là lời nói sáng rõ, vừa vặn và không khoa trương quá mức.",
    tip: "Gợi ý theo Aristotle · Tu Từ Học (Buckley dịch, Bohn 1857 — quyển III chương II, tr. 207).",
    pace: "Âm lượng vừa đủ · Rõ phụ âm đầu · Ngắt nhịp thoải mái",
    wave: [0.26, 0.58, 0.64, 0.22, 0.6, 0.54, 0.24],
  },
  {
    id: "spinoza",
    label: "Spinoza an vui",
    text: "An vui không phải phần thưởng ở xa mà nằm ngay trong cách sống công bằng hôm nay.",
    tip: "Gợi ý theo Baruch Spinoza · Đạo Đức Học (Elwes dịch, 1901 — phần V định đề XLII).",
    pace: "Hơi đều thả lỏng · Không vội cuối câu · Giữ sắc ấm tự nhiên",
    wave: [0.24, 0.54, 0.6, 0.22, 0.58, 0.52, 0.22],
  },
  {
    id: "laroche",
    label: "La Rochefoucauld gọn",
    text: "Nói vừa đủ điều cần nói và dừng đúng lúc để ánh mắt tự truyền phần còn lại.",
    tip: "Gợi ý theo La Rochefoucauld · Cách Ngôn Nhân Tâm (1896 — cách ngôn 261 & 262).",
    pace: "Đọc gọn chắc nhịp · Nghỉ nhẹ giữa vế · Thu hơi êm cuối câu",
    wave: [0.24, 0.56, 0.6, 0.2, 0.58, 0.52, 0.22],
  },
  {
    id: "labruyere",
    label: "La Bruyère giản dị",
    text: "Chuyện lớn chỉ cần kể giản dị; giữ chất giọng tự nhiên của riêng mình là đủ đẹp.",
    tip: "Gợi ý theo Jean de La Bruyère · The Characters (1885 — mục 64 & 77).",
    pace: "Không lên gân · Phát âm mộc rõ · Giữ nhịp đều thoải mái",
    wave: [0.26, 0.54, 0.58, 0.22, 0.56, 0.5, 0.24],
  },
  {
    id: "hazlitt",
    label: "Hazlitt chậm rãi",
    text: "Đừng vội đoán từ một tấm ảnh rời; nét mặt là câu chuyện lắng đọng qua nhiều năm.",
    tip: "Gợi ý theo William Hazlitt · Table-Talk (Oxford University Press, 1910 — Essay IV & XXXI).",
    pace: "Hạ nhịp thong thả · Chú ý khoảng lặng · Kết tròn ấm chữ cuối",
    wave: [0.22, 0.52, 0.58, 0.2, 0.56, 0.52, 0.22],
  },
  {
    id: "johnson",
    label: "Johnson chân thành",
    text: "Điều còn thiếu ở sự khéo léo luôn được bù đắp bằng lòng chân thành và đồng cảm.",
    tip: "Gợi ý theo Samuel Johnson · The Rambler (Doubleday, Page & Co., 1903 · bản quyền 1901 — No. 1 & 60).",
    pace: "Nhịp vừa đĩnh đạc · Nhấn nhẹ chữ chân thành · Thu hơi êm",
    wave: [0.26, 0.58, 0.62, 0.24, 0.64, 0.56, 0.24],
  },
  {
    id: "lamb",
    label: "Lamb dịu ấm",
    text: "Căn phòng gọn gàng và ánh nhìn quen thuộc ấm áp khiến lòng người dịu yên hẳn.",
    tip: "Gợi ý theo Charles Lamb · The Essays of Elia (London: E. Moxon, 1869).",
    pace: "Giọng ấm nhẹ · Kéo đều hơi giữa câu · Kết mềm tự nhiên",
    wave: [0.22, 0.5, 0.56, 0.22, 0.54, 0.48, 0.2],
  },
  {
    id: "spectator",
    label: "Spectator vui bền",
    text: "Niềm vui điềm tĩnh là thói quen của tâm trí; nghe không hại và nói không dối.",
    tip: "Gợi ý theo Addison & Steele · The Spectator (London: Frederick Warne, 1894 — No. 381 & 557).",
    pace: "Sáng rõ chữ đầu · Ngắt nhịp giữa nhẹ · Kết cân bằng",
    wave: [0.28, 0.58, 0.6, 0.22, 0.56, 0.54, 0.24],
  },
  {
    id: "mill",
    label: "Mill tự chủ",
    text: "Con người là cái cây sống lớn lên từ nội lực, chẳng phải cỗ máy đúc cùng khuôn.",
    tip: "Gợi ý theo John Stuart Mill · On Liberty (London: Longmans, Green, 1867 — Ch. III).",
    pace: "Rõ chữ vững vàng · Đổi nhịp tự nhiên · Giữ hơi cuối dài êm",
    wave: [0.26, 0.6, 0.64, 0.24, 0.62, 0.54, 0.26],
  },
  {
    id: "stevenson",
    label: "Stevenson lên đường",
    text: "Lên đường với niềm hy vọng đẹp hơn chạm đích; nói rõ ràng hóa giải hiểu lầm.",
    tip: "Gợi ý theo Robert Louis Stevenson · Virginibus Puerisque (London: C. Kegan Paul, 1881).",
    pace: "Tươi tắn thong dong · Nghỉ 1 nhịp giữa câu · Thu gọn nhẹ nhàng",
    wave: [0.26, 0.56, 0.62, 0.22, 0.58, 0.56, 0.22],
  },
  {
    id: "chesterton",
    label: "Chesterton mắt mới",
    text: "Chậm lại một nhịp nhìn kỹ người bên cạnh, ta mới thấy rõ điều vẫn lướt qua mỗi ngày.",
    tip: "Gợi ý theo G. K. Chesterton · Tremendous Trifles (London: Methuen & Co., 1909).",
    pace: "Thư thả ấm áp · Chậm rõ giữa câu · Kết lắng nhẹ",
    wave: [0.26, 0.54, 0.6, 0.24, 0.56, 0.52, 0.24],
  },
  {
    id: "hume",
    label: "Hume điềm tĩnh",
    text: "Tính khí dịu mát và điềm tĩnh bền lâu hơn mọi cơn phấn khích thất thường.",
    tip: "Gợi ý theo David Hume · Essays, Moral, Political, and Literary Vol. I (London: Longmans, 1889).",
    pace: "Đều giọng trầm ấm · Ngắt nhẹ sau 'điềm tĩnh' · Thu hơi êm",
    wave: [0.28, 0.58, 0.58, 0.22, 0.54, 0.5, 0.24],
  },
  {
    id: "chesterfield",
    label: "Chesterfield nói êm",
    text: "Giọng nói rõ chữ, vai thả lỏng tự nhiên; làm nhanh mà chớ cuống quýt vội vàng.",
    tip: "Gợi ý theo Lord Chesterfield · Letters to His Son Vol. I (bản quyền 1901).",
    pace: "Tròn chữ rõ ràng · Nghỉ 1 nhịp ngắn · Hạ giọng nhẹ cuối câu",
    wave: [0.26, 0.6, 0.62, 0.24, 0.58, 0.52, 0.22],
  },
  {
    id: "ruskin",
    label: "Ruskin nghe kỹ",
    text: "Muốn hiểu đúng phải nghe kỹ từng lời; nói ít mà rõ ràng tự khắc có trọng lượng.",
    tip: "Gợi ý theo John Ruskin · Sesame and Lilies (Boston: D. C. Heath & Co., 1909 — bài giảng I & III).",
    pace: "Chậm chắc từng chữ · Ngắt đều giữa câu · Giữ dư âm gọn",
    wave: [0.28, 0.56, 0.62, 0.24, 0.6, 0.56, 0.24],
  },
  {
    id: "dewey",
    label: "Dewey xét chứng",
    text: "Tạm dừng một nhịp trước khi kết luận; cởi mở hỏi thêm giúp ta nhìn đúng sự thật.",
    tip: "Gợi ý theo John Dewey · How We Think (Boston: D. C. Heath & Co., 1910).",
    pace: "Rõ từng vế câu · Nghỉ nhẹ giữa dấu chấm phẩy · Hạ hơi êm",
    wave: [0.26, 0.58, 0.6, 0.22, 0.56, 0.54, 0.22],
  },
  {
    id: "holmes",
    label: "Holmes lắng nghe",
    text: "Mỗi cuộc gặp đều mở thêm một góc nhìn mới; lắng nghe chân thành làm lời nói ấm áp.",
    tip: "Gợi ý theo Oliver Wendell Holmes · The Autocrat of the Breakfast-Table (Boston: Houghton, Mifflin, 1889).",
    pace: "Thong thả dễ chịu · Nhấn dịu chữ 'chân thành' · Kết mềm",
    wave: [0.24, 0.52, 0.58, 0.22, 0.6, 0.54, 0.24],
  },
  {
    id: "xenophon",
    label: "Xenophon tự soi",
    text: "Ánh mắt yên ổn phản chiếu tâm trí ngay thẳng; tự soi mình trước khi vội nhận xét người.",
    tip: "Gợi ý theo Xenophon · The Memorabilia of Socrates (J. S. Watson dịch, Philadelphia: David McKay, 1899).",
    pace: "Đều giọng trầm tĩnh · Chậm rõ giữa câu · Kết chắc gọn",
    wave: [0.28, 0.58, 0.62, 0.24, 0.58, 0.52, 0.24],
  },
  {
    id: "kempis",
    label: "Kempis bình an",
    text: "Trước tiên giữ lòng mình thật bình an, rồi lời nói tự khắc dịu êm và gắn kết.",
    tip: "Gợi ý theo Thomas à Kempis · Of the Imitation of Christ (Boston: James R. Osgood & Co., 1884 — Book II, Ch. III).",
    pace: "Nhẹ nhàng chậm rãi · Hít đều giữa câu · Thả lỏng vai",
    wave: [0.22, 0.5, 0.56, 0.22, 0.54, 0.48, 0.2],
  },
  {
    id: "kropotkin",
    label: "Kropotkin tương trợ",
    text: "Sẻ chia từ những việc nhỏ hằng ngày giữ cho hơi thở thoải mái và ánh nhìn gần gũi.",
    tip: "Gợi ý theo Peter Kropotkin · Mutual Aid (New York: McClure, Phillips & Co., 1902 — Ch. VIII).",
    pace: "Ấm áp mở rộng · Ngắt nhịp thoải mái · Dư âm tròn rõ",
    wave: [0.26, 0.56, 0.6, 0.22, 0.58, 0.54, 0.24],
  },
  {
    id: "boethius",
    label: "Boethius tự chủ",
    text: "Khi làm chủ nhịp thở và lòng mình, không lời khen chê vội vàng nào làm lay động được.",
    tip: "Gợi ý theo Boethius · The Consolation of Philosophy (H. R. James dịch, London: Elliot Stock, 1897 — Book II, Prose IV).",
    pace: "Điềm tĩnh vững vàng · Giữ hơi đều cuối câu · Thu âm gọn",
    wave: [0.28, 0.6, 0.64, 0.24, 0.6, 0.56, 0.26],
  },
  {
    id: "wagner",
    label: "Wagner giản dị",
    text: "Giảm bớt việc rối rắm không cần thiết giúp lời nói chân thành và ánh nhìn nhẹ hẳn.",
    tip: "Gợi ý theo Charles Wagner · The Simple Life (Mary Louise Hendee dịch, New York: McClure, Phillips & Co., © 1901 — Ch. I & IV).",
    pace: "Nhẹ nhàng thong thả · Nghỉ 1 nhịp ngắn · Thu hơi êm",
    wave: [0.24, 0.52, 0.58, 0.22, 0.56, 0.5, 0.22],
  },
  {
    id: "palmer",
    label: "Palmer nghĩ người nghe",
    text: "Mỗi câu nói ra đều chạm tới hai người; gọi đúng tên cảm xúc giúp lời nghe ấm rõ.",
    tip: "Gợi ý theo George Herbert Palmer · Self-Cultivation in English (New York & Boston: Thomas Y. Crowell & Co., © 1897).",
    pace: "Rõ chữ tròn tiếng · Ngắt đều giữa dấu chấm phẩy · Dư âm gọn",
    wave: [0.26, 0.58, 0.62, 0.24, 0.58, 0.54, 0.24],
  },
  {
    id: "giaite",
    label: "Tuân Tử giữ tâm sáng",
    text: "Khi lòng còn nghi hoặc bất định, ta tạm chậm lại chứ chưa vội phán đúng sai.",
    tip: "Gợi ý theo Tuân Tử · Giải Tế (bản cổ điển công cộng).",
    pace: "Chậm rãi tĩnh tại · Ngắt nhẹ sau dấu phẩy · Kết câu chắc ấm",
    wave: [0.24, 0.54, 0.6, 0.22, 0.58, 0.52, 0.24],
  },
  {
    id: "descartes",
    label: "Descartes từng bước",
    text: "Tách nhỏ từng điều để nhìn rõ, tránh vội vàng định kiến và ưu tiên tự sửa mình.",
    tip: "Gợi ý theo René Descartes · Discourse on the Method (John Veitch dịch, Open Court, 1903).",
    pace: "Rành mạch từng cụm · Nhịp thở ổn định · Dư âm gọn",
    wave: [0.26, 0.56, 0.64, 0.24, 0.6, 0.56, 0.22],
  },
  {
    id: "chinhdanh",
    label: "Tuân Tử lời nhân hậu",
    text: "Cất lời bằng lòng nhân hậu, lắng nghe bằng tâm học hỏi và xét bằng lòng công bằng.",
    tip: "Gợi ý theo Tuân Tử · Chính Danh (bản cổ điển công cộng).",
    pace: "Ấm áp mở lòng · Ngắt đều ba vế · Thu hơi êm",
    wave: [0.26, 0.54, 0.62, 0.26, 0.58, 0.54, 0.24],
  },
  {
    id: "baconno",
    label: "Bacon soi gương thật",
    text: "Hiểu đúng nguyên nhân trước khi đổi kết quả; đừng để nhãn dán mơ hồ che khuất mắt nhìn.",
    tip: "Gợi ý theo Francis Bacon · Novum Organum (P. F. Collier & Son, MCMI / 1901).",
    pace: "Vững vàng điềm đạm · Nghỉ ngắn giữa dấu chấm phẩy · Rõ tiếng",
    wave: [0.28, 0.58, 0.62, 0.24, 0.56, 0.52, 0.24],
  },
  {
    id: "thienluan",
    label: "Tuân Tử tự chủ",
    text: "Trân trọng phần nằm trong tay mình hôm nay, ăn ngủ điều độ và chẳng sợ lời đồn lạ.",
    tip: "Gợi ý theo Tuân Tử · Thiên Luận (bản cổ điển công cộng).",
    pace: "Đều nhịp tự tin · Buông nhẹ vai · Dứt câu ấm",
    wave: [0.24, 0.56, 0.64, 0.22, 0.6, 0.54, 0.26],
  },
  {
    id: "plato",
    label: "Plato tự soi",
    text: "Thành thật nhận điều chưa rõ để lòng nhẹ hơn; chọn sống ngay thẳng và tử tế mỗi ngày.",
    tip: "Gợi ý theo Plato · Apology & Crito (Benjamin Jowett dịch, The Colonial Press, © 1900).",
    pace: "Khoan thai sáng rõ · Nghỉ 1 nhịp giữa câu · Thu hơi nhẹ",
    wave: [0.26, 0.54, 0.6, 0.24, 0.58, 0.54, 0.22],
  },
  {
    id: "daitongsu",
    label: "Trang Tử thở sâu",
    text: "Thở sâu êm xuống bụng, buông nhẹ hai vai và để cảm xúc trôi tự nhiên như bốn mùa.",
    tip: "Gợi ý theo Trang Tử · Đại Tông Sư (bản cổ điển công cộng).",
    pace: "Sâu chậm đều đặn · Nghỉ nhẹ giữa câu · Thu hơi êm",
    wave: [0.22, 0.52, 0.62, 0.2, 0.58, 0.52, 0.22],
  },
  {
    id: "lucretius",
    label: "Lucretius bình tâm",
    text: "Giữ tâm tĩnh lặng giữa ngày ồn ào, hiểu đúng nguyên nhân để lòng nhẹ như sương sớm.",
    tip: "Gợi ý theo Lucretius · On the Nature of Things (Watson & Good dịch, George Bell, 1880).",
    pace: "Thong thả sáng rõ · Ngắt đều dấu phẩy · Dư âm gọn",
    wave: [0.24, 0.56, 0.6, 0.24, 0.56, 0.5, 0.22],
  },
  {
    id: "ungdevuong",
    label: "Trang Tử gương trong",
    text: "Giữ lòng phẳng như mặt gương trong, đáp lại trung thực mà chẳng giữ thêm định kiến cũ.",
    tip: "Gợi ý theo Trang Tử · Ứng Đế Vương — 7/7 Nội Thiên (bản cổ điển công cộng).",
    pace: "Điềm đạm mở lòng · Nghỉ 1 nhịp sau dấu phẩy · Kết câu ấm",
    wave: [0.26, 0.54, 0.6, 0.22, 0.58, 0.54, 0.24],
  },
  {
    id: "faraday",
    label: "Faraday ngọn nến",
    text: "Ánh sáng tự thân ấm hơn vẻ bóng bẩy ngoài; hơi thở đều đặn lặng lẽ nuôi ta mỗi đêm.",
    tip: "Gợi ý theo Michael Faraday · The Chemical History of a Candle (London: Chatto & Windus, 1908).",
    pace: "Ấm áp dịu dàng · Ngắt nhẹ dấu chấm phẩy · Hơi ra êm",
    wave: [0.24, 0.54, 0.62, 0.24, 0.56, 0.52, 0.22],
  },
  {
    id: "khacy",
    label: "Trang Tử nước trong",
    text: "Lòng không pha tạp thì trong, không xao động thì phẳng; nghỉ ngơi đúng lúc giúp tinh thần bền.",
    tip: "Gợi ý theo Trang Tử · Khắc Ý (bản cổ điển công cộng).",
    pace: "Êm phẳng vừa phải · Ngắt rõ dấu chấm phẩy · Hơi ra nhẹ",
    wave: [0.24, 0.52, 0.58, 0.22, 0.56, 0.52, 0.22],
  },
  {
    id: "tyndall",
    label: "Tyndall điềm tĩnh",
    text: "Tâm trí có quãng nghe hữu hạn; tự kiềm nét nóng nảy giúp giọng nói trở nên bình thản hơn.",
    tip: "Gợi ý theo John Tyndall · Fragments of Science (New York: D. Appleton, 1871).",
    pace: "Khoan thai sáng rõ · Nghỉ 1 nhịp sau dấu chấm phẩy · Kết êm",
    wave: [0.26, 0.54, 0.6, 0.24, 0.56, 0.52, 0.22],
  },
  {
    id: "thiendao",
    label: "Trang Tử nhịp vừa",
    text: "Nước đứng yên soi rõ mọi nét thật; chậm quá thì lỏng, gấp quá thì căng, vừa nhịp mới bền.",
    tip: "Gợi ý theo Trang Tử · Thiên Đạo — điển tích Luân Biển (bản cổ điển công cộng).",
    pace: "Vừa vặn không vội · Ngắt nhẹ dấu phẩy · Dư âm tròn",
    wave: [0.24, 0.54, 0.6, 0.22, 0.58, 0.54, 0.22],
  },
  {
    id: "poetics",
    label: "Aristotle Thi Pháp",
    text: "Lời hay trước hết phải sáng rõ dễ hiểu; nhận xét chân thật luôn đi kèm lòng tôn trọng.",
    tip: "Gợi ý theo Aristotle · The Poetics (S. H. Butcher dịch, London: Macmillan, 1895).",
    pace: "Tròn chữ rõ ràng · Ngắt đều nhịp giữa câu · Giọng ấm",
    wave: [0.26, 0.56, 0.6, 0.24, 0.58, 0.52, 0.24],
  },
];

const selectedId = ref("intro");
const quickPrompts = PROMPTS.slice(0, 3);
const extraPrompts = PROMPTS.slice(3);
const isExtraSelected = computed(() =>
  extraPrompts.some((item) => item.id === selectedId.value),
);
const activePrompt = computed(
  () => PROMPTS.find((item) => item.id === selectedId.value) || PROMPTS[0],
);
const activePdfUrl = computed(() => resolvePromptPdfUrl(activePrompt.value.id));
const waveBars = computed(() =>
  activePrompt.value.wave.map((amp, i) => {
    const h = Math.round(amp * 24);
    const x = 18 + i * 38;
    return { x, y: 27 - h, h, isRest: amp <= 0.3 };
  }),
);
</script>

<template>
  <div class="vrp-box" role="region" aria-label="Gợi ý câu đọc 5 giây khi đo giọng">
    <div class="vrp-head">
      <span class="vrp-title">Chưa biết đọc gì trong 5 giây?</span>
      <div class="vrp-chips" role="group" aria-label="Chọn câu đọc mẫu">
        <button
          v-for="item in quickPrompts"
          :key="item.id"
          type="button"
          class="vrp-chip"
          :class="{ 'is-active': selectedId === item.id }"
          :aria-pressed="selectedId === item.id"
          @click="selectedId = item.id"
        >
          {{ item.label }}
        </button>
      </div>
    </div>
    <details class="vrp-more">
      <summary class="vrp-more-summary">
        <template v-if="isExtraSelected">
          Đang chọn: {{ activePrompt.label }} · Đổi câu cổ học ({{ extraPrompts.length }})
        </template>
        <template v-else>
          Chọn thêm {{ extraPrompts.length }} câu cổ học
        </template>
      </summary>
      <div class="vrp-chips vrp-chips-scroll" role="group" aria-label="Kho câu đọc cổ học">
        <button
          v-for="item in extraPrompts"
          :key="item.id"
          type="button"
          class="vrp-chip"
          :class="{ 'is-active': selectedId === item.id }"
          :aria-pressed="selectedId === item.id"
          @click="selectedId = item.id"
        >
          {{ item.label }}
        </button>
      </div>
    </details>
    <p class="vrp-quote">“{{ activePrompt.text }}”</p>
    <div class="vrp-cadence" aria-hidden="true">
      <svg class="vrp-svg" viewBox="0 0 280 34" width="280" height="34">
        <line x1="10" y1="27" x2="270" y2="27" class="vrp-axis" />
        <rect
          v-for="(bar, idx) in waveBars"
          :key="idx"
          :x="bar.x"
          :y="bar.y"
          width="18"
          :height="bar.h"
          rx="4"
          class="vrp-bar"
          :class="{ 'is-rest': bar.isRest }"
        />
      </svg>
      <div class="vrp-cadence-lbls">
        <span>0s · Hít nhẹ</span>
        <span>1–4s · Đọc đều</span>
        <span>5s · Thu hơi</span>
      </div>
    </div>
    <p class="vrp-pace">
      <span class="vrp-pace-dot" aria-hidden="true" />
      {{ activePrompt.pace }}
    </p>
    <p class="vrp-tip">
      {{ activePrompt.tip }}
      <a
        v-if="activePdfUrl"
        :href="activePdfUrl"
        target="_blank"
        rel="noopener noreferrer"
        class="vrp-pdf-link"
      >Mở sách gốc PDF</a>
    </p>
  </div>
</template>

<style scoped>
.vrp-box {
  margin-bottom: 10px;
  padding: 9px 11px;
  border-radius: 9px;
  border: 1px dashed var(--read-border, rgba(232, 190, 90, 0.28));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.vrp-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  flex-wrap: wrap;
}
.vrp-title {
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-heading, #f3e6c8);
}
.vrp-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.vrp-more {
  margin-top: 2px;
}
.vrp-more-summary {
  cursor: pointer;
  padding: 8px 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-accent, #e8be5a);
}
.vrp-more-summary:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.vrp-chips-scroll {
  margin-top: 6px;
  max-height: 220px;
  overflow-y: auto;
  padding: 3px 4px;
}
.vrp-chip {
  min-height: 44px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.vrp-chip:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.vrp-chip.is-active {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  font-weight: 600;
}
.vrp-quote {
  margin: 0;
  font-size: calc(0.85rem * var(--reading-scale, 1));
  line-height: 1.45;
  color: var(--read-text, #f0e6d5);
  font-style: italic;
}
.vrp-pace {
  margin: 0;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-jade, #6fa388);
}
.vrp-pace-dot {
  width: 6px;
  height: 6px;
  border-radius: 999px;
  background: var(--read-jade, #6fa388);
  flex-shrink: 0;
}
.vrp-tip {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.38;
  color: var(--read-text-dim, #bfa98b);
}
.vrp-pdf-link {
  margin-left: 6px;
  color: var(--read-accent, #e8be5a);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
  overflow-wrap: anywhere;
  white-space: normal;
}
.vrp-pdf-link:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.vrp-cadence {
  margin-top: 2px;
  display: flex;
  flex-direction: column;
  gap: 2px;
  max-width: 280px;
}
.vrp-svg {
  width: 100%;
  height: auto;
  display: block;
}
.vrp-axis {
  stroke: var(--read-border, rgba(232, 190, 90, 0.25));
  stroke-width: 1;
}
.vrp-bar {
  fill: var(--read-jade, #6fa388);
  transition: y 180ms ease, height 180ms ease;
}
.vrp-bar.is-rest {
  fill: var(--read-han, #e8be5a);
  fill-opacity: 0.85;
}
.vrp-cadence-lbls {
  display: flex;
  justify-content: space-between;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
@media (prefers-reduced-motion: reduce) {
  .vrp-bar {
    transition: none;
  }
}
</style>
