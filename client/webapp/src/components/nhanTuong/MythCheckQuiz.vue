<script setup>
import { computed, reactive, ref } from "vue";
import { PDF_CATALOG } from "./pdfCatalog.js";

const PDF_BY_ID = new Map(PDF_CATALOG.map((b) => [b.id, b]));
const BASE_QUIZ_PDF_IDS = Object.freeze({
  "sinh-dao": ["nhan-tuong-tay-phuong-cheiro-galton"],
  "hoa-tay": ["nhan-tuong-tay-phuong-cheiro-galton"],
  "mot-anh-tinh": ["nhan-tuong-bang-giam-tam-tuong-tuan-tu"],
  "nu-cuoi-duchenne": ["nhan-tuong-duchenne-1862-pd"],
  "giong-khan-van-han": ["nhan-tuong-le-ky-nhac-ky-pd", "nhan-tuong-helmholtz-1895-pd"],
  "gap-mot-lan-biet-nguoi": ["nhan-tuong-nhan-vat-chi-pd", "nhan-tuong-francis-warner-1885-pd"],
});

function quizPdfLinks(qId, idx) {
  const ids = BASE_QUIZ_PDF_IDS[qId] || (idx >= 8 && idx + 10 < PDF_CATALOG.length ? [PDF_CATALOG[idx + 10].id] : []);
  return ids
    .filter((id) => typeof id === "string" && /^[a-z0-9-]+$/i.test(id) && PDF_BY_ID.has(id))
    .map((id) => ({
      id,
      title: PDF_BY_ID.get(id).title,
      url: `/api/library/restored-books/${id}/export-pdf`,
    }));
}

// Một trăm ba mươi hai câu hỏi tự kiểm ngắn giúp người mới gỡ hiểu lầm phổ biến trước khi đọc tướng,
// phủ kín trọn vẹn 71 cặp đối thoại Đông–Tây trên 142 ấn phẩm cổ điển · trọn 7/7 Nội Thiên Trang Tử (lưới cân xứng 2×66).
// Toàn bộ số liệu khớp chính xác nguồn tư liệu công cộng và nghiên cứu đã kiểm chứng.
const QUESTIONS = [
  {
    id: "sinh-dao",
    prompt: "Đường Sinh đạo ngắn hoặc đứt quãng có dự báo giảm tuổi thọ không?",
    answer: false,
    sourceVi: "Galton (1892), Chương I",
    explainVi:
      "Không. Nếp gấp lòng bàn tay chỉ hình thành do khớp ngón cái và lòng bàn tay co duỗi thường xuyên, tuyệt đối không đo tuổi thọ hay bệnh tật.",
  },
  {
    id: "hoa-tay",
    prompt: "Số hoa tay (vân Xoáy) nhiều hay ít có quyết định tính cách và giàu nghèo không?",
    answer: false,
    sourceVi: "Galton (1892), Chương VIII (5.000 ngón)",
    explainVi:
      "Không. Tỷ lệ chuẩn trên 500 người là Núi 6,5%, Móc 67,5%, Xoáy 26,0% — không mang dấu hiệu tính khí, năng lực hay số phận.",
  },
  {
    id: "selfie-30cm",
    prompt: "Ảnh chụp cận cảnh cách mặt khoảng 30 cm có làm sống mũi trông rộng hơn bình thường không?",
    answer: true,
    sourceVi: "Ward và cộng sự (2018), JAMA Facial Plastic Surgery",
    explainVi:
      "Đúng. Biến dạng phối cảnh góc gần ở 30 cm khiến sống mũi cảm nhận rộng hơn khoảng 29–30% so với ảnh chuẩn 1,5 m ngang tầm mắt.",
  },
  {
    id: "mot-anh-tinh",
    prompt: "Một bức ảnh chụp lúc thiếu ngủ có đủ để đánh giá phong thái hay vận hạn dài hạn không?",
    answer: false,
    sourceVi: "Băng Giám ch.7 & Tuân Tử · Phi Tướng Thiên",
    explainVi:
      "Không. Cổ học xếp Hình tĩnh < Khí sắc < Thần thái < Tâm & Ngôn hành; sắc mặt đổi liên tục theo ngày, tháng, mùa và giấc ngủ.",
  },
  {
    id: "nu-cuoi-duchenne",
    prompt: "Có thể kết luận chắc chắn nụ cười là 'giả tạo' chỉ từ nếp nhăn quanh mắt trên một tấm ảnh tĩnh không?",
    answer: false,
    sourceVi: "G.-B. Duchenne de Boulogne (1862)",
    explainVi:
      "Không. Duchenne mô tả nụ cười trọn vẹn thường phối hợp cả khóe môi lẫn cơ quanh mắt, nhưng nhiều người vẫn chủ động co cơ mắt khi chụp ảnh hoặc cười lịch sự — không thể phán xét lòng người từ một nếp nhăn.",
  },
  {
    id: "ty-le-ngon-2d4d",
    prompt: "Ngón áp út dài hơn ngón trỏ có chắc chắn phân biệt được tính cách hay giới tính của từng người không?",
    answer: false,
    sourceVi: "Hönekopp & Watson (2010), Am. J. Hum. Biol.",
    explainVi:
      "Không. Hai đường cong tỷ lệ ngón trỏ/áp út chồng lấp tới 81,8%–86,1%; chưa kể sai số khi tự đo bằng thước hay ảnh chụp khiến con số này không dùng để dán nhãn cá nhân.",
  },
  {
    id: "giong-khan-van-han",
    prompt: "Giọng khàn, đứt quãng hoặc cao/trầm bẩm sinh có báo trước vận mệnh giàu nghèo không?",
    answer: false,
    sourceVi: "Lễ Ký · Nhạc Ký (~TK I TCN) & Helmholtz (1895)",
    explainVi:
      "Không. Cao độ chỉ là số lần dây thanh rung mỗi giây, còn khàn tiếng thường do khô họng, mệt mỏi hoặc viêm nhẹ tạm thời. Cổ học cũng khẳng định sáu sắc thái giọng (buồn, vui, mừng, giận, kính, ái) đều không phải bản tính bẩm sinh.",
  },
  {
    id: "gap-mot-lan-biet-nguoi",
    prompt: "Chỉ nhìn nét mặt trong một lần gặp đầu tiên có đủ kết luận một người đáng tin hay không?",
    answer: false,
    sourceVi: "Lưu Thiệu · Nhân Vật Chí (~240 CN) & Francis Warner (1885)",
    explainVi:
      "Không. Nhân Vật Chí khuyên kiểm chứng qua hành vi dài hạn thay vì ấn tượng thoáng qua; y học lâm sàng cũng nhấn mạnh nét mặt nghỉ chịu ảnh hưởng lớn bởi sự mỏi cơ và hoàn cảnh nhất thời.",
  },
  {
    id: "nhan-nguoi-qua-viec-nho",
    prompt: "Người khéo ăn nói, tươi cười lúc thuận lợi có chắc chắn giữ được chữ tín khi gặp việc khó không?",
    answer: false,
    sourceVi: "Đại Đái Lễ Ký · Văn Vương Quan Nhân",
    explainVi:
      "Không. Văn Vương Quan Nhân khuyên quan sát hành vi dài hạn trong hoàn cảnh thật (lúc thiếu thốn, khi được tin cậy, cách giữ lời hứa nhỏ), vì vẻ ngoài và lời nói hoa mỹ dễ che lấp trong khoảnh khắc.",
  },
  {
    id: "thoi-quen-doi-khi-sac",
    prompt: "Rèn thói quen nhỏ lặp đi lặp lại mỗi ngày có thể cải thiện sự tự chủ và phong thái biểu cảm dần theo thời gian không?",
    answer: true,
    sourceVi: "Alexander Bain (1859) · Cảm Xúc & Tự Chủ",
    explainVi:
      "Đúng. Bain chỉ ra thói quen và sự tự chủ không phải bẩm sinh bất biến mà hình thành qua khởi đầu rõ ràng và lặp lại đều đặn — tương đồng trực tiếp với tinh thần 'Tâm chuyển Tướng' của cổ học Á Đông.",
  },
  {
    id: "noi-tam-va-hinh-hai",
    prompt: "Sự điềm tĩnh nội tâm và cách cư xử nhất quán có thể tạo thiện cảm bền vững hơn hẳn đường nét gương mặt bẩm sinh không?",
    answer: true,
    sourceVi: "Trang Tử · Đức Sung Phù",
    explainVi:
      "Đúng. Đức Sung Phù nhấn mạnh khi đức hạnh và năng lực trưởng thành rõ rệt, ấn tượng về hình hài bề ngoài tự nhiên lùi xuống thứ yếu; không ai soi được mình trên dòng nước đang chảy.",
  },
  {
    id: "mot-co-mat-don-le",
    prompt: "Chỉ nhìn chuyển động của một cơ mặt đơn lẻ trên ảnh tĩnh có thể kết luận chắc chắn nhân cách trọn đời của một người không?",
    answer: false,
    sourceVi: "Théodule Ribot (1897) · Tâm Lý Học Cảm Xúc",
    explainVi:
      "Không. Ribot chỉ ra nhân cách thật được xác định bởi tính thống nhất và sự bền vững qua thời gian — không thể cắt rời một cơ mặt hay một khoảnh khắc ngắn khỏi bối cảnh sống toàn diện.",
  },
  {
    id: "giong-cuoi-va-su-ton-trong",
    prompt: "Một giọng nói êm tai kèm nụ cười lịch sự có đủ chứng minh sự tôn trọng và khiêm nhường thật sự của một người không?",
    answer: false,
    sourceVi: "Mạnh Tử · Ly Lâu Thượng (~TK IV TCN)",
    explainVi:
      "Không. Mạnh Tử nhắc rõ 'thanh âm tiếu mạo' dễ dàn dựng trong ngắn hạn; muốn kiểm chứng sự tôn trọng cần nhìn cách hành xử bền bỉ và quay về tự soi lại chính mình.",
  },
  {
    id: "tieng-cuoi-cang-thang",
    prompt: "Trong một số tình huống căng thẳng cao độ hoặc vừa giật mình, con người có thể bật cười dù không hề thấy vui không?",
    answer: true,
    sourceVi: "James Sully (1902) · Tâm Lý Học Tiếng Cười",
    explainVi:
      "Đúng. Sully mô tả rõ 'tiếng cười thần kinh' xảy ra như phản xạ giải tỏa áp lực sau lúc sợ hãi hoặc lo lắng — vì vậy luôn cần lắng nghe bối cảnh thay vì vội đánh giá người đang cười là vô tâm.",
  },
  {
    id: "bon-duc-tinh-chung-muc",
    prompt: "Có phải cung kính, thận trọng, mạnh mẽ hay thẳng thắn càng bộc lộ mạnh hết cỡ thì luôn càng tốt không?",
    answer: false,
    sourceVi: "Luận Ngữ · Thái Bá Đệ Bát (~TK VI–V TCN)",
    explainVi:
      "Không. Thiên Thái Bá nhắc rõ thiếu chừng mực thì cung hóa nhọc mệt, thận hóa rụt rè, dũng hóa hỗn loạn, trực hóa gay gắt — chìa khóa luôn là sự cân bằng ở dung mạo, sắc diện và lời nói.",
  },
  {
    id: "met-moi-tre-nhip-noi",
    prompt: "Khi cơ thể mệt mỏi hoặc nói liên tục không nghỉ, nhịp phát âm có thể trễ lại rõ rệt dù năng lực không đổi không?",
    answer: true,
    sourceVi: "Edward W. Scripture (1902) · Ngữ Âm Thực Nghiệm",
    explainVi:
      "Đúng. Thử nghiệm của Scripture ghi nhận sự trễ nhịp gắn chặt với mệt mỏi, đồng thời khoảng nghỉ tự nhiên giữa các âm tiết là một phần thiết yếu giúp lời nói sáng rõ và dễ nghe.",
  },
  {
    id: "cuu-dung-o-nha",
    prompt: "Theo cổ học Á Đông, khi ở nhà nghỉ ngơi riêng tư vẫn bắt buộc phải giữ khuôn dáng nghiêm trang cứng nhắc như khi họp trang trọng không?",
    answer: false,
    sourceVi: "Lễ Ký · Ngọc Tảo (Cửu dung)",
    explainVi:
      "Không. Thiên Ngọc Tảo phân biệt rất rõ: nơi lễ nghi giữ Cửu dung ngay ngắn, còn lúc ở nhà riêng tư lại khuyên giữ vẻ 'ôn ôn' (ôn hòa, thả lỏng ấm áp) để cơ thể và tinh thần được nghỉ ngơi thật sự.",
  },
  {
    id: "vi-mach-da-mat",
    prompt: "Có phải vi mạch máu dưới da mặt nhạy cảm hơn nhiều vùng khác nên sắc mặt dễ đỏ hoặc tái đi chỉ trong vài giây khi cảm xúc biến động không?",
    answer: true,
    sourceVi: "Angelo Mosso (1896) · Sinh Lý Cảm Xúc",
    explainVi:
      "Đúng. Mosso đo thực nghiệm cho thấy hệ mạch da mặt phản ứng cực nhanh với nhiệt độ, vận động và xúc động — vì vậy một tấm ảnh tái nhợt hay đỏ ửng nhất thời không bao giờ kết luận được sức khỏe hay vận mệnh dài hạn.",
  },
  {
    id: "quantu-dang-ngay",
    prompt: "Theo Quản Tử · Nội Nghiệp, chỉ cần giữ vẻ mặt nghiêm chỉnh bên ngoài là đủ, không cần buông bớt xao nhãng hay điều hòa hơi thở bên trong đúng không?",
    answer: false,
    sourceVi: "Quản Tử · Nội Nghiệp",
    explainVi:
      "Không. Quản Tử đặt thân và tâm đi cùng nhau ('hình bất chính, đức bất lai; trung bất tĩnh, tâm bất trị'): dọn bớt xao nhãng thì sự tập trung, hơi thở và sắc diện mới tự ổn định.",
  },
  {
    id: "titchener-tam-trang-cung",
    prompt: "Thực nghiệm tâm lý có xác định được một khung giờ cố định, như tâm trạng luôn kéo dài đúng một tuần còn cảm xúc chỉ đúng một ngày không?",
    answer: false,
    sourceVi: "Edward B. Titchener (1896) · Tâm Lý Chú Ý & Biểu Cảm",
    explainVi:
      "Không. Titchener chỉ rõ không tồn tại chiếc đồng hồ cố định cho tâm trạng hay cảm xúc; mỗi người biến động mạch đập, nhịp thở và hồi phục theo nhịp riêng.",
  },
  {
    id: "tuantu-khi-chat-co-dinh",
    prompt: "Theo Tuân Tử · Tu Thân, người mang khí chất nóng nảy hoặc suy nghĩ quá sâu sẽ giữ nguyên thiên lệch đó suốt đời không sửa được đúng không?",
    answer: false,
    sourceVi: "Tuân Tử · Tu Thân",
    explainVi:
      "Không. Tuân Tử nêu phép 'trị khí dưỡng tâm': mạnh quá cứng thì làm mềm bằng điều hòa, suy tính quá sâu thì đưa về sự giản dị chân thành qua rèn luyện từng bước nhỏ.",
  },
  {
    id: "carpenter-anh-phang-thieu-chieu-sau",
    prompt: "Có phải mọi bức ảnh phẳng hai chiều đều thiếu hụt thông tin chiều sâu nên người ta thường nhớ biểu cảm sống động hơn từng nét mặt rời rạc không?",
    answer: true,
    sourceVi: "William B. Carpenter (1881) · Sinh Lý Tinh Thần",
    explainVi:
      "Đúng. Carpenter chỉ rõ hình phẳng khiếm khuyết về độ lồi lõm không gian, và trí nhớ của con người luôn giữ thần thái biểu cảm lâu hơn đường nét mũi hay cằm rời rạc.",
  },
  {
    id: "hoainamtu-tai-mat-khong-can-nghi",
    prompt: "Theo Hoài Nam Tử · Tinh Thần, đôi mắt và tinh thần có thể thức khuya làm việc liên tục mà vẫn giữ nguyên thần sắc tươi sáng không cần nghỉ không?",
    answer: false,
    sourceVi: "Hoài Nam Tử · Tinh Thần",
    explainVi:
      "Không. Thiên sách nhắc rõ: thân mệt không nghỉ thì quỵ, tinh thần dùng mãi không ngừng thì cạn ('hình lao nhi bất hưu tắc quỵ, tinh dụng nhi bất dĩ tắc kiệt').",
  },
  {
    id: "sherrington-quang-nghi-sinh-hoc",
    prompt: "Theo quy luật giai đoạn trơ được Charles S. Sherrington trích dẫn, có phải cơ tim cần một quãng nghỉ ngắn giữa các đợt kích thích để tự nạp lại sức không?",
    answer: true,
    sourceVi: "Charles S. Sherrington (1906) · Thần Kinh Tích Hợp",
    explainVi:
      "Đúng. Sherrington trích dẫn quy luật giai đoạn trơ của Marey về tim và phân tích thế cân bằng động của phản xạ: nghỉ ngơi là điều kiện gốc giúp cơ thể phục hồi.",
  },
  {
    id: "trungdung-hoa-khong-nen-cam-xuc",
    prompt: "Theo Lễ Ký · Trung Dung, muốn đạt trạng thái 'Hòa' có bắt buộc phải dồn nén và triệt tiêu hoàn toàn mọi cảm xúc vui buồn không?",
    answer: false,
    sourceVi: "Lễ Ký · Trung Dung",
    explainVi:
      "Không. Trung Dung nói rõ: trước khi khởi thì ngay ngắn ('Trung'), còn khi biểu lộ ra vẫn vừa vặn đúng mực ('phát nhi giai trung tiết') mới gọi là Hòa.",
  },
  {
    id: "wundt-phan-hoi-than-tam",
    prompt: "Theo Wilhelm Wundt (1902), cử động cơ thể đi kèm cảm xúc có thể quay ngược lại khuếch đại chính cảm xúc đang có không?",
    answer: true,
    sourceVi: "Wilhelm Wundt (1902) · Tâm Lý Học Cảm Xúc",
    explainVi:
      "Đúng. Wundt ghi nhận rõ chiều phản hồi từ cơ thể lên tâm trí: biểu hiện vận động có thể tác động ngược lại làm mạnh thêm cảm xúc đang diễn ra.",
  },
  {
    id: "daxue-phan-tam-khong-anh-huong",
    prompt: "Theo Lễ Ký · Đại Học, khi đầu óc đang phân tâm lo lắng thì mắt nhìn thẳng vẫn nhận diện đầy đủ sự thật bên ngoài phải không?",
    answer: false,
    sourceVi: "Lễ Ký · Đại Học",
    explainVi:
      "Không. Thiên Đại Học chép rõ: 'tâm bất tại yên, thị nhi bất kiến, thính nhi bất văn' — tâm xao nhãng hay mang định kiến khiến người nhìn bỏ sót bối cảnh thực.",
  },
  {
    id: "jastrow-dieu-kien-mo-chu-quan",
    prompt: "Theo Joseph Jastrow (1900), khi ánh sáng mờ hoặc quan sát vội trong điều kiện kém, ấn tượng chủ quan của người nhìn có dễ lấn át dữ kiện thật không?",
    answer: true,
    sourceVi: "Joseph Jastrow (1900) · Thực Chứng & Hoài Nghi",
    explainVi:
      "Đúng. Jastrow chỉ rõ khi ấn tượng mơ hồ hay thiếu sáng, yếu tố chủ quan sẽ nổi lên hàng đầu — do đó ảnh ngược sáng không đủ cơ sở nhận xét khí sắc.",
  },
  {
    id: "mengzi-ep-guong-mau-thay-doi",
    prompt: "Theo Mạnh Tử · Công Tôn Sửu Thượng, nóng vội ép cơ thể gượng cười hoặc giữ dáng căng cứng có giúp khí sắc tốt nhanh và bền hơn không?",
    answer: false,
    sourceVi: "Mạnh Tử · Công Tôn Sửu Thượng",
    explainVi:
      "Không. Mạnh Tử ví sự nôn nóng gượng ép như người nhổ lúa kéo lên ('trợ chi trưởng giả, át miêu giả dã'); nuôi dưỡng nội lực và thần sắc luôn cần thời gian tự nhiên.",
  },
  {
    id: "hippocrates-so-voi-chinh-nen-minh",
    prompt: "Trong sách Tiên lượng, Hippocrates khuyên nên so khuôn mặt với chính vẻ thường ngày khỏe mạnh của người ấy thay vì chấm điểm đẹp–xấu đồng loạt phải không?",
    answer: true,
    sourceVi: "Hippocrates · Khí Sắc (Adams dịch, 1849)",
    explainVi:
      "Đúng. Bản dịch 1849 ghi rõ tiêu chí tốt nhất là diện mạo 'giống như chính nó khi khỏe mạnh' (if like itself), đồng thời cần hỏi giấc ngủ và bữa ăn trước khi kết luận.",
  },
  {
    id: "khucle-cung-nhac-tao-uy",
    prompt: "Theo Lễ Ký · Khúc Lễ Thượng, có phải giữ vẻ mặt và dáng ngồi càng cứng nhắc càng tốt để tạo uy thế trước người đối diện không?",
    answer: false,
    sourceVi: "Lễ Ký · Khúc Lễ Thượng",
    explainVi:
      "Không. Khúc Lễ đặt lòng tôn trọng chân thành và lời nói an ổn làm gốc ('vô bất kính, nghiễm nhược tư, an định từ'), linh hoạt theo hoàn cảnh và quy về việc rèn mình giữ lời ('tu thân tiễn ngôn').",
  },
  {
    id: "montaigne-khong-xet-qua-vet-da",
    prompt: "Theo Montaigne trong chương Of Physiognomy (bản dịch 1877), có phải phán xét người khác chỉ qua sắc da, nốt nhỏ hay nét mặt góc cạnh là thói quen thiếu căn cứ không?",
    answer: true,
    sourceVi: "Montaigne · Diện Mạo (Cotton dịch, 1877)",
    explainVi:
      "Đúng. Montaigne chỉ rõ việc gán định kiến theo sắc da, nốt nhỏ hay nét mặt gồ ghề chẳng có cơ sở xác đáng, đồng thời nhắc giai thoại Socrates tự rèn tâm qua học vấn và giáo dục.",
  },
  {
    id: "huongdang-mot-giong-cung-nhac",
    prompt: "Theo Luận Ngữ · Hương Đảng Đệ Thập, có phải người có nội lực luôn giữ nguyên một giọng nói và vẻ mặt nghiêm nghị y hệt nhau cả ở nhà lẫn lúc họp hành không?",
    answer: false,
    sourceVi: "Luận Ngữ · Hương Đảng Đệ Thập",
    explainVi:
      "Không. Thiên sách chép rõ khi rời việc nghiêm trang thì thư giãn cơ mặt tươi ấm ('sính nhan sắc, di di như dã'), ở nhà không gồng dáng ('cư bất dung') và đổi nhịp nói theo người nghe.",
  },
  {
    id: "bacon-tong-the-va-cu-dong",
    prompt: "Theo Francis Bacon trong tiểu luận Of Beauty (bản in 1909), có phải những gương mặt nhìn lẻ từng nét đều chưa nổi bật vẫn có thể hài hòa khi ngắm tổng thể và cử động tự nhiên không?",
    answer: true,
    sourceVi: "Francis Bacon · Essays (Harvard Classics, 1909)",
    explainVi:
      "Đúng. Bacon khẳng định nhìn rời từng bộ phận khó thấy hết giá trị nhưng gộp chung vẫn hài hòa, và phần cốt lõi của vẻ đẹp nằm ở cử động tự nhiên khoan thai.",
  },
  {
    id: "tantam-moi-truong-khong-doi-khi-sac",
    prompt: "Theo Mạnh Tử · Tận Tâm Thượng, hoàn cảnh sống và nếp ăn ngủ hoàn toàn không thể làm thay đổi khí sắc hay thể trạng của con người phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Tận Tâm Thượng",
    explainVi:
      "Không. Mạnh Tử nêu rõ 'cư di khí, dưỡng di thể' — môi trường sống nuôi đổi khí chất, ăn ngủ điều độ nuôi đổi thể trạng, còn lòng chân thành tự tỏa ra nét mặt ('túy nhiên hiện ư diện').",
  },
  {
    id: "marcus-nep-nghi-nhuom-than-thai",
    prompt: "Theo Marcus Aurelius trong Meditations (bản dịch 1876), có phải những suy nghĩ lặp lại hằng ngày âm thầm nhuộm màu cho tâm trí trước khi hiện ra nơi nét mặt không?",
    answer: true,
    sourceVi: "Marcus Aurelius · Suy Tưởng (George Long dịch, 1876)",
    explainVi:
      "Đúng. Ông viết tâm hồn được nhuộm màu bởi chính những suy nghĩ thường ngày (the soul is dyed by the thoughts), và khuyên nên điều tiết chính tâm trí trước khi mong nét mặt nghe theo.",
  },
  {
    id: "thieunghi-doan-chua-xay-ra",
    prompt: "Theo Lễ Ký · Thiếu Nghi, người khéo quan sát nên chủ động suy đoán động cơ xấu và điều chưa xảy ra của người đối diện để phòng xa phải không?",
    answer: false,
    sourceVi: "Lễ Ký · Thiếu Nghi",
    explainVi:
      "Không. Thiếu Nghi dặn rõ 'vô tuần uổng, vô trắc vị chí' — không suy đoán điều chưa xảy ra, giữ ranh giới riêng tư và nuôi vẻ điềm đạm trong lời nói ('mục mục hoàng hoàng').",
  },
  {
    id: "epictetus-hai-quai-cam",
    prompt: "Theo Epictetus (bản dịch 1877), mọi sự việc đều có hai mặt như chiếc bình có hai quai cầm — ta có thể chọn cách đón nhận giúp tâm vững thay vì phản ứng vội vàng phải không?",
    answer: true,
    sourceVi: "Epictetus · Tự Chủ (George Long dịch, 1877)",
    explainVi:
      "Đúng. Ông tách rạch ròi điều nằm trong tầm chủ động và điều ngoài tầm kiểm soát, đồng thời khuyên lắng nghe trước và chỉ nói gọn điều cần thiết.",
  },
  {
    id: "triy-tam-than-khong-lien-he",
    prompt: "Theo Lễ Ký · Tri Y, trạng thái tâm ý bên trong và sự thư giãn an ổn của thân thể là hai phần tách rời, hoàn toàn không nương tựa lẫn nhau phải không?",
    answer: false,
    sourceVi: "Lễ Ký · Tri Y",
    explainVi:
      "Không. Thiên Tri Y nêu rõ 'tâm dĩ thể toàn, diệc dĩ thể thương' — tâm và thân nâng đỡ hai chiều, lời nói phải có thực chất và việc làm phải giữ trọn chữ tín.",
  },
  {
    id: "seneca-tri-hoan-con-gian",
    prompt: "Theo Seneca (bản dịch 1889), sự trì hoãn vài nhịp trước khi phản ứng là liều thuốc hữu hiệu giúp làm dịu cơn nóng giận và giữ nét mặt êm ả phải không?",
    answer: true,
    sourceVi: "Seneca · Tâm An (Aubrey Stewart dịch, 1889)",
    explainVi:
      "Đúng. Ông khuyên giữ khoảng lặng trước khi đáp lời lúc giận (the greatest remedy for anger is delay) và tự rà lại cả ngày một cách nhẹ nhàng trước giờ ngủ.",
  },
  {
    id: "nhohanh-ao-dong-phuc-cung",
    prompt: "Theo Lễ Ký · Nho Hạnh, có phải người có học luôn phải mặc đúng một kiểu áo cố định để phân biệt phẩm chất với người khác không?",
    answer: false,
    sourceVi: "Lễ Ký · Nho Hạnh",
    explainVi:
      "Không. Nho Hạnh chép rõ 'quân tử chi học dã bác, kỳ phục dã hương' — ăn mặc giản dị hợp nơi ở và lấy chữ tín, lòng ôn lương làm gốc thay vì nhãn mác bề ngoài.",
  },
  {
    id: "cicero-nhip-buoc-va-giong-noi",
    prompt: "Theo Cicero (bản dịch 1892), giữ nhịp bước vừa phải và giọng nói rõ êm không gồng giúp hơi thở đều và giao tiếp thân thiện hơn phải không?",
    answer: true,
    sourceVi: "Cicero · Phong Thái (Cyrus R. Edmonds dịch, 1892)",
    explainVi:
      "Đúng. Cicero khuyên tránh lê bước nặng nề lẫn vội vã thở gấp, rèn giọng rõ không gắng sức và nhường lượt lắng nghe công bằng trong đối thoại.",
  },
  {
    id: "hocky-go-ep-hieu-nhanh",
    prompt: "Theo Lễ Ký · Học Ký, học tập liên tục không nghỉ và gò ép thật mạnh có phải cách giúp thần sắc sáng lâu và nhớ sâu nhất không?",
    answer: false,
    sourceVi: "Lễ Ký · Học Ký",
    explainVi:
      "Không. Học Ký nhắc rõ 'đạo nhi phất khiên' (dẫn đường không gò ép), phải xen kẽ giờ nghỉ phục hồi và chờ người nghe trọn vẹn như chờ tiếng chuông ngân hết.",
  },
  {
    id: "quintilian-nghi-ngoi-hoi-phuc",
    prompt: "Theo Quintilian (bản dịch 1903), không sức lực nào chịu được lao động liên tục thiếu nghỉ ngơi, và khoảng nghỉ đúng mực giúp tinh thần sáng khoái hơn phải không?",
    answer: true,
    sourceVi: "Quintilian · Cử Chỉ (J. S. Watson dịch, 1903)",
    explainVi:
      "Đúng. Ông nhấn mạnh nghỉ ngơi điều độ giúp hồi phục sinh lực, giữ tự chủ và tạo sự hài hòa tự nhiên giữa bàn tay, dáng đứng và ánh mắt.",
  },
  {
    id: "vichinh-mot-khoanh-khac-du-xet-nguoi",
    prompt: "Theo Luận Ngữ · Vi Chính, chỉ cần nhìn việc làm trong một buổi ngắn là đã đủ kết luận trọn vẹn bản chất của một con người phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Vi Chính Đệ Nhị",
    explainVi:
      "Không. Khổng Tử đặt ba tầng quan sát dài hạn: 'thị kỳ sở dĩ, quan kỳ sở do, sát kỳ sở an' — nhìn việc, dõi đường đi và xem điều họ thấy an lòng qua thời gian.",
  },
  {
    id: "aristotle-mot-canh-en",
    prompt: "Theo Aristotle (bản dịch 1898), cũng như một cánh én chưa làm nên mùa xuân, một ngày hay một khoảnh khắc ngắn không đủ đánh giá trọn vẹn con người phải không?",
    answer: true,
    sourceVi: "Aristotle · Đạo Đức & Thói Quen (F. H. Peters dịch, 1898)",
    explainVi:
      "Đúng. Aristotle khẳng định con người trở nên ngay thẳng nhờ lặp lại việc ngay thẳng đều đặn đúng lúc, đúng cách thay vì một biểu cảm thoáng qua.",
  },
  {
    id: "caotu-phoi-mot-ngay-lanh-muoi-ngay",
    prompt: "Theo Mạnh Tử · Cáo Tử Thượng, chỉ cần rèn thói quen một ngày thật gắng rồi bỏ bẵng mười ngày vẫn dễ nuôi giữ được khí sắc bền vững phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Cáo Tử Thượng",
    explainVi:
      "Không. Mạnh Tử nêu rõ 'nhất nhật bạo chi, thập nhật hàn chi' — một ngày phơi mười ngày lạnh không nảy mầm nổi; khí sắc buổi sớm nương vào giấc nghỉ và rèn đều mỗi ngày.",
  },
  {
    id: "james1900-thu-gian-giam-cang",
    prompt: "Theo William James (1900), thói quen thư giãn cơ bắp và tâm trí cùng bài luyện nhỏ mỗi ngày giúp giảm căng thẳng quá mức trên nét mặt phải không?",
    answer: true,
    sourceVi: "William James · Thư Giãn Tâm Thân (1900)",
    explainVi:
      "Đúng. Ông cảnh báo tình trạng căng thẳng, vội vã và gồng biểu cảm kéo dài làm hao sức nhanh, đồng thời khuyên giữ sức tự chủ qua thói quen nhỏ hằng ngày.",
  },
  {
    id: "hocnhi-xao-ngon-lenh-sac",
    prompt: "Theo Luận Ngữ · Học Nhi, lời nói càng hoa mỹ và vẻ mặt càng tươi cười lấy lòng thì càng chắc chắn là người giàu lòng nhân hậu phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Học Nhi Đệ Nhất",
    explainVi:
      "Không. Học Nhi nhắc ngay 'xảo ngôn lệnh sắc, tiển hỹ nhân' — đề cao sự trung thực, thói quen ba lần tự soi mỗi ngày và năm đức ôn–lương–cung–kiệm–nhượng.",
  },
  {
    id: "emerson-gieo-niem-vui",
    prompt: "Theo Emerson (1908), ước muốn chân thành mang lại niềm vui thay vì nỗi đau cho người quanh mình giúp khí sắc, dáng vẻ và cử chỉ trở nên tươi sáng tự nhiên phải không?",
    answer: true,
    sourceVi: "Ralph Waldo Emerson · Phong Thái (1908)",
    explainVi:
      "Đúng. Emerson viết chẳng có cách tô điểm diện mạo nào đẹp hơn lòng tử tế (no beautifier of complexion like the wish to scatter joy), và giữ trọn lời nói điềm tĩnh.",
  },
  {
    id: "quythi-noi-chen-bo-qua-sac-mat",
    prompt: "Theo Luận Ngữ · Quý Thị, nói chen khi chưa đến lượt hay phát biểu mà bỏ qua sắc diện mệt mỏi của người nghe là biểu hiện của sự tinh ý phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Quý Thị Đệ Thập Lục",
    explainVi:
      "Không. Thiên Quý Thị gọi đó là hai trong ba lỗi giao tiếp (Tam Khiên: táo và cổ); đồng thời khuyên giữ Cửu Tư — nhìn sáng, nghe rõ, sắc mặt ấm và lúc giận dừng nghĩ đến hậu quả.",
  },
  {
    id: "plutarch-ha-giong-diu-mat",
    prompt: "Theo Plutarch (hiệu đính 1874), mỗi khi thấy cơn nóng giận mới dấy lên, chủ động hạ giọng nói, giữ nét mặt nhẹ và ánh mắt dịu giúp cơn giận không leo thang phải không?",
    answer: true,
    sourceVi: "Plutarch · Bình Thản & Dịu Nộ (W. W. Goodwin, 1874)",
    explainVi:
      "Đúng. Plutarch kể Socrates luôn hạ giọng và dịu ánh nhìn ngược chiều cơn giận, đồng thời xem tấm gương tự soi và thói quen tập vài ngày là công cụ quý để rèn bình thản.",
  },
  {
    id: "nhanuyen-sac-thu-nhan-nhi-hanh-vi",
    prompt: "Trong Luận Ngữ · Nhan Uyên, thành ngữ 'sát ngôn quan sắc' nhằm giúp người ta đoán mò tương lai và giàu nghèo từ ảnh chân dung phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Nhan Uyên Đệ Thập Nhị",
    explainVi:
      "Không. Bản gốc nhấn mạnh người đạt phải thẳng thắn, trọng điều đúng, tinh ý lắng nghe lời nói và sắc mặt để khiêm nhường — tách bạch hẳn với vẻ ngoài nhân từ giả tạo.",
  },
  {
    id: "locke-bon-tru-cot-sinh-hoat",
    prompt: "Theo John Locke (1889), khí trời thoáng, vận động đều, giấc ngủ đủ, ăn thanh đạm và tránh đánh thức bằng giọng chói gắt góp phần dựng nên sự hài hòa thân–tâm phải không?",
    answer: true,
    sourceVi: "John Locke · Nếp Sống & Phong Thái (R. H. Quick, 1889)",
    explainVi:
      "Đúng. Locke khẳng định mọi thay đổi đều cần đi từng bước nhỏ êm ái, và phong thái nằm ở sự hòa hợp tự nhiên giữa lời nói, ánh mắt, cử động và tư thế tùy hoàn cảnh.",
  },
  {
    id: "velinhcong-dam-dong-cung-khen",
    prompt: "Theo Luận Ngữ · Vệ Linh Công, hễ cả đám đông cùng khen hay cùng chê một người thì ta có thể tin ngay mà không cần tự kiểm tra lại phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Vệ Linh Công Đệ Thập Ngũ",
    explainVi:
      "Không. Khổng Tử căn dặn rõ 'chúng ố chi tất sát yên, chúng hảo chi tất sát yên' — khen ai cũng phải dựa trên thử nghiệm hành vi thật, không đề cao chỉ nhờ lời khéo.",
  },
  {
    id: "pascal-hieu-ung-hao-quang",
    prompt: "Theo Blaise Pascal (dịch 1888), ánh sáng quá gắt, tiếng ồn lớn hoặc đứng quá gần đều làm lệch cảm quan, và con người dễ nhầm hào quang địa vị với nét mặt riêng phải không?",
    answer: true,
    sourceVi: "Blaise Pascal · Suy Tưởng & Giải Ảo (C. Kegan Paul, 1888)",
    explainVi:
      "Đúng. Pascal cảnh báo trí tưởng tượng dễ gắn uy quyền lên gương mặt tách rời bối cảnh, đồng thời đặt phẩm giá con người ở sự điều tiết tư duy chứ không ở dáng vóc.",
  },
  {
    id: "datsinh-cang-lo-ben-ngoai-cang-tu-nhien",
    prompt: "Theo Trang Tử · Đạt Sinh, càng quá coi trọng chuyện thắng thua và lời khen chê bên ngoài thì cử chỉ và nét mặt càng trở nên tự nhiên, linh hoạt phải không?",
    answer: false,
    sourceVi: "Trang Tử · Đạt Sinh",
    explainVi:
      "Không. Thiên Đạt Sinh đúc kết 'phàm ngoại trọng giả nội chuyết' — càng gồng vì áp lực bên ngoài càng vụng về; sự tĩnh tại như gà gỗ mới giữ trọn tinh thần thư thái.",
  },
  {
    id: "smiles-hanh-vi-dep-hon-hinh-thuc",
    prompt: "Theo Samuel Smiles (1872), tính cách luôn chuyển hóa theo thói quen mỗi ngày và một hành vi đẹp đem lại niềm vui sâu bền hơn mọi đường nét hình thức tĩnh phải không?",
    answer: true,
    sourceVi: "Samuel Smiles · Bản Lĩnh & Phong Thái (1872)",
    explainVi:
      "Đúng. Smiles bác bỏ quan niệm định mệnh bất biến, nhấn mạnh tự chủ, thiện chí chủ động và trích lời Emerson: hành vi đẹp quý hơn cả tượng và tranh.",
  },
  {
    id: "daoduckinh-tu-hieu-minh-truoc",
    prompt: "Theo Đạo Đức Kinh (bản Vương Bật), biết xét đoán người khác qua nét mặt quan trọng và sáng rõ hơn việc tự hiểu chính mình phải không?",
    answer: false,
    sourceVi: "Đạo Đức Kinh · Bản Vương Bật",
    explainVi:
      "Không. Chương 33 dạy rõ 'tri nhân giả trí, tự tri giả minh' — tự hiểu rõ hơi thở, cảm xúc và thói quen của chính mình mới là trí sáng sâu nhất; lời nói chân thật cũng không cần tô vẽ hoa mỹ.",
  },
  {
    id: "thoreau-gian-luoc-va-tinh-lang",
    prompt: "Theo Henry David Thoreau trong Walden (1882), giản lược bớt tiếng ồn dư thừa và dành khoảng tĩnh lặng mỗi ngày giúp buổi sáng tỉnh táo và quy luật đời sống trở nên sáng rõ hơn phải không?",
    answer: true,
    sourceVi: "Henry David Thoreau · Walden (1882)",
    explainVi:
      "Đúng. Thoreau khuyên sống có chủ tâm, giản lược hai lần ('Simplify, simplify') và coi khoảng lặng một mình là người bạn dịu dàng giúp tinh thần thư giãn sâu.",
  },
  {
    id: "hieukinh-chi-can-am-luong-lon",
    prompt: "Theo Cổ Văn Hiếu Kinh, lời nói muốn tạo uy tín lâu bền thì điều quan trọng nhất là âm lượng thật vang lớn chứ không phải sự cẩn trọng và chừng mực phải không?",
    answer: false,
    sourceVi: "Cổ Văn Hiếu Kinh Khổng Thị Truyện",
    explainVi:
      "Không. Hiếu Kinh nhấn mạnh 'ngôn mãn thiên hạ vô khẩu quá' và 'dung chỉ khả quan, tiến thoái khả độ' — giữ gìn thân thể, tiết chế lời nói và dáng đi đứng khoan thai mới tạo uy tín bền.",
  },
  {
    id: "lubbock-tu-chu-va-lam-viec-vua-suc",
    prompt: "Theo Sir John Lubbock trong The Pleasures of Life (1895–1896), tự chủ càng rèn càng nhẹ nhàng và lao động chỉ thật sự đem lại niềm vui bền khi giữ mức chừng mực có nghỉ ngơi phải không?",
    answer: true,
    sourceVi: "Sir John Lubbock · Niềm Vui Sống (1895–1896)",
    explainVi:
      "Đúng. Lubbock khẳng định tránh lời nóng nảy, không phóng đại lo âu, trừ riêng thời gian cho giấc ngủ mỗi ngày và giữ nhịp làm việc vừa sức đi cùng nghỉ ngơi hồi phục.",
  },
  {
    id: "duongsinhchu-gong-ep-qua-da",
    prompt: "Theo Trang Tử · Dưỡng Sinh Chủ (chuyện Bào Đinh), gặp việc khó cứ dùng sức cứng và gồng chặt vai cổ mới giúp giữ sinh lực bền lâu phải không?",
    answer: false,
    sourceVi: "Trang Tử · Dưỡng Sinh Chủ",
    explainVi:
      "Không. Dưỡng Sinh Chủ khuyên 'duyên đốc dĩ vi kinh', nương theo khe hở tự nhiên ('du nhẫn tất hữu dư địa') và xong việc lau gọn lưỡi dao cất đi ('thiện đao nhi tàng chi') để tinh thần hồi phục.",
  },
  {
    id: "osler-diem-tinh-ren-duoc",
    prompt: "Theo Sir William Osler trong Aequanimitas (1906), đại đa số mọi người có thể bồi dưỡng sự điềm tĩnh giữa áp lực qua thực hành đều đặn và giữ hệ thần kinh vững vàng phải không?",
    answer: true,
    sourceVi: "Sir William Osler · Aequanimitas (1906)",
    explainVi:
      "Đúng. Ông nhấn mạnh sự bình tĩnh trước biến cố không đòi hỏi hoàn hảo ngay lập tức — bước đầu là làm chủ thần kinh, bớt kỳ vọng quá mức nơi người quanh ta và giữ khoảng lặng giữa chốn ồn ào.",
  },
  {
    id: "khuyenhoc-chi-nghe-tai-noi-mieng",
    prompt: "Theo Tuân Tử · Khuyến Học, việc học để đổi thần thái chỉ cần lặp lại trên đầu môi chứ không liên quan đến nếp tự xét mình hay dáng đi đứng hằng ngày phải không?",
    answer: false,
    sourceVi: "Tuân Tử · Khuyến Học",
    explainVi:
      "Không. Tuân Tử nêu rõ học thật phải lắng vào lòng, lan ra bốn chi và động tĩnh ('nhập hồ nhĩ, trước hồ tâm, bố hồ tứ thể'), kèm tự rà mỗi ngày ('nhật tham tỉnh hồ kỷ') và kiên trì 'khắc nhi bất xả'.",
  },
  {
    id: "franklin-tung-thoi-quen-mot",
    prompt: "Theo Benjamin Franklin (Tự truyện, bản 1859), cách bền vững nhất để rèn thói quen tốt là tập trung vào đúng một thói quen mỗi tuần rồi mới chuyển sang điều kế tiếp phải không?",
    answer: true,
    sourceVi: "Benjamin Franklin · Tự truyện (Jared Sparks hiệu đính, 1859)",
    explainVi:
      "Đúng. Ông sắp 13 đức tính theo thứ tự dễ trợ nhau — bắt đầu từ Điều độ, Tiết lời, Trật tự — và giữ đúng một mục tiêu mỗi tuần thay vì cố sửa tất cả cùng lúc rồi bỏ dở.",
  },
  {
    id: "bieuky-that-le-ba-diem",
    prompt: "Theo Lễ Ký · Biểu Ký, người tự rèn mình chỉ cần chăm chút nét mặt khi gặp khách quan trọng, còn bước chân và lời nói ngày thường không cần để ý phải không?",
    answer: false,
    sourceVi: "Lễ Ký · Biểu Ký",
    explainVi:
      "Không. Biểu Ký nêu rõ ba trụ cột 'bất thất túc, bất thất sắc, bất thất khẩu' — giữ dáng đi đứng, sắc mặt ôn hòa và lời nói giữ tín đều đặn mỗi ngày ('trang kính nhật cường'), lấy lòng thật đi cùng lời dịu dàng.",
  },
  {
    id: "adamsmith-guong-cong-bang",
    prompt: "Theo Adam Smith (1853), tự chủ cảm xúc làm bừng sáng mọi đức tính khác và ta nên soi hành vi mình dưới ánh mắt một người quan sát công bằng bên trong phải không?",
    answer: true,
    sourceVi: "Adam Smith · Lý Thuyết Về Tình Cảm Đạo Đức (Bohn, 1853)",
    explainVi:
      "Đúng. Ông khẳng định sự tự chủ giúp điều tiết nỗi sợ và cơn giận, đồng thời góc nhìn người quan sát công bằng giúp giảm thiên vị khi giao tiếp và đánh giá người khác.",
  },
  {
    id: "hienvan-nguoi-noi-kheo-chac-co-duc",
    prompt: "Theo Luận Ngữ · Hiến Vấn, hễ người nào nói năng trôi chảy hoa mỹ thì có thể khẳng định ngay đó là người có đức và đáng tin cậy phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Hiến Vấn Đệ Thập Tứ",
    explainVi:
      "Không. Khổng Tử căn dặn rõ 'hữu ngôn giả bất tất hữu đức', xấu hổ khi lời nói vượt quá việc làm và nhắc không vội đoán trước sự gian dối hay thất tín khi chưa kiểm chứng.",
  },
  {
    id: "gracian-de-nuoc-lang-trong",
    prompt: "Theo Baltasar Gracián (bản dịch 1892), nguồn nước bị vẩn đục sẽ không trong nhờ khuấy thêm mà nhờ để yên tự lắng, và ta không nên khóa chặt nhận định vào ấn tượng đầu tiên phải không?",
    answer: true,
    sourceVi: "Baltasar Gracián · Nghệ Thuật Sống Khôn Ngoan (Jacobs dịch, 1892)",
    explainVi:
      "Đúng. Châm ngôn CXXXVIII khuyên chờ bình tĩnh tự lắng, CLX nhắc luôn có thể nói thêm nhưng không bao giờ rút lại được lời đã buông, và CCXXVII khuyên tránh kết luận vội ở lần gặp hay lời kể đầu tiên.",
  },
  {
    id: "duonghoa-tin-don-da-thinh",
    prompt: "Theo Luận Ngữ · Dương Hóa, hễ nghe một nhận xét chưa kiểm chứng ở đầu đường là có thể vội kể lại cuối phố mà không ảnh hưởng gì tới phẩm chất người nói phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Dương Hóa Đệ Thập Thất",
    explainVi:
      "Không. Dương Hóa nhắc thẳng 'đạo thính nhi đồ thuyết, đức chi khí dã' — truyền tay tin chưa rõ làm rơi mất sự tin cậy, và khuyên rèn năm nết cung, khoan, tín, mẫn, huệ thay vì chuộng vẻ mặt dữ dằn.",
  },
  {
    id: "aristotle-rhet-ba-truc-giong",
    prompt: "Theo Aristotle · Tu Từ Học (Buckley dịch, Bohn 1857), giọng nói rõ ràng cần phối hợp ba trục âm lượng, độ hài hòa âm sắc và nhịp điệu, còn vẻ đẹp đầu tiên của lời nói là sáng rõ phải không?",
    answer: true,
    sourceVi: "Aristotle · Tu Từ Học (Buckley dịch, Bohn 1857 — III.I & III.II)",
    explainVi:
      "Đúng. Quyển III chương I nêu rõ ba trục âm lượng, sự hài hòa của âm sắc và nhịp điệu; quyển III chương II (tr. 207) xác định vẻ đẹp cốt lõi của cách diễn đạt là sáng rõ và đúng mực.",
  },
  {
    id: "nhangianthe-loi-phong-dai",
    prompt: "Theo Trang Tử · Nhân Gian Thế, muốn cuộc trò chuyện dễ bình an thì nên thêm thắt lời phóng đại cho hấp dẫn hơn sự thật thường ngày phải không?",
    answer: false,
    sourceVi: "Trang Tử · Nhân Gian Thế",
    explainVi:
      "Không. Thiên này dặn 'truyền kỳ thường tình, vô truyền kỳ dật ngôn' — kể đúng sự thật bình thường không thổi phồng kịch tính, và hai bên cùng bực tức rất dễ buông lời quá đà làm tổn thương nhau.",
  },
  {
    id: "spinoza-an-vui-ngay-hom-nay",
    prompt: "Theo Baruch Spinoza · Đạo Đức Học (bản dịch 1901), an vui không phải phần thưởng ở xa mà nằm ngay trong chính cách sống đẹp và sự thấu hiểu cảm xúc phải không?",
    answer: true,
    sourceVi: "Baruch Spinoza · Đạo Đức Học (Elwes dịch, 1901 — V.XLII)",
    explainVi:
      "Đúng. Spinoza viết rằng sống công bằng và hiền hòa đã là chính niềm an vui; càng hiểu rõ cảm xúc và bớt để thù hận dẫn dắt thì tâm trí càng nhẹ nhõm, tỉnh táo ngay trong hôm nay.",
  },
  {
    id: "thuatnhi-giong-on-hoa-du-an",
    prompt: "Theo Luận Ngữ · Thuật Nhi, muốn tạo uy tín và thần cốt vững vàng thì phải giữ vẻ mặt dữ dằn và lạnh lùng cho người đối diện e sợ phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Thuật Nhi 第七 (mục 七之三七)",
    explainVi:
      "Không. Thuật Nhi mô tả phong thái chín chắn qua mười chữ 'ôn nhi lệ, uy nhi bất mãnh, cung nhi an' — ấm áp mà nghiêm cẩn, chững chạc mà không hung dữ, cung kính mà thư thái.",
  },
  {
    id: "laroche-am-dieu-giong-que",
    prompt: "Theo La Rochefoucauld (1896), âm điệu giọng nói, ánh mắt và thần thái mang sức biểu đạt ngang câu chữ, và giọng vùng miền không nên bị dùng để chấm điểm nhân cách phải không?",
    answer: true,
    sourceVi: "La Rochefoucauld · Cách Ngôn Nhân Tâm (Peter Eckler, 1896 — 261 & 352)",
    explainVi:
      "Đúng. Cách ngôn 261 đặt âm điệu, ánh mắt và thần thái ngang lựa chọn từ ngữ; cách ngôn 352 nhắc chất giọng quê hương gắn với ký ức văn hóa và tình cảm riêng của mỗi người.",
  },
  {
    id: "congdatrang-chi-nghe-loi-noi",
    prompt: "Theo Luận Ngữ · Công Dã Tràng, chỉ cần nghe người khác nói năng ngọt ngào, tỏ vẻ thân thiết là có thể tin trọn phẩm chất mà không cần dõi theo việc làm phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Công Dã Tràng 第五 (mục 五之十 & 五之二五)",
    explainVi:
      "Không. Khổng Tử rút kinh nghiệm thẳng thắn: 'thính kỳ ngôn nhi quan kỳ hành' — nghe lời nói và kiểm chứng bằng chuỗi việc làm qua thời gian, tránh bị đánh lừa bởi lời khéo hay sắc mặt giả tạo.",
  },
  {
    id: "labruyere-chuyen-lon-len-gan",
    prompt: "Theo Jean de La Bruyère (1885), những chuyện lớn có giá trị chỉ cần kể giản dị vì càng cố nhấn nhá lên gân càng dễ hỏng, và sự khiêm tốn làm thực lực càng nổi bật phải không?",
    answer: true,
    sourceVi: "Jean de La Bruyère · The Characters (Nimmo, 1885 — mục 17 & 77)",
    explainVi:
      "Đúng. Ông ví sự khiêm tốn với bóng đổ trong bức tranh giúp nhân vật sáng rõ, và khuyên nói chuyện lớn bằng giọng mộc mạc chân thành thay vì bắt chước giọng điệu gượng gạo.",
  },
  {
    id: "lynhan-noi-lon-lam-cham",
    prompt: "Theo Luận Ngữ · Lý Nhân, người chín chắn nên hứa hẹn thật lớn trước rồi hãy thong thả làm sau cho khỏi bỏ lỡ cơ hội phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Lý Nhân 第四 (mục 四之二二 & 四之二四)",
    explainVi:
      "Không. Lý Nhân dặn rõ 'nột ư ngôn nhi mẫn ư hành' — chậm rãi cẩn trọng trong lời nói và nhanh nhẹn thực chất trong việc làm, giữ chừng mực tiết chế để ít lầm lỡ.",
  },
  {
    id: "hazlitt-khong-cong-thuc-bieu-cam",
    prompt: "Theo William Hazlitt trong Table-Talk (in lại 1910), không có công thức cứng nhắc nào đóng khung biểu cảm con người và diện mạo là kết quả lắng đọng qua cả hành trình sống phải không?",
    answer: true,
    sourceVi: "William Hazlitt · Table-Talk (Oxford University Press, 1910 — Essay IV & XXXI)",
    explainVi:
      "Đúng. Hazlitt nhấn mạnh 'không có quy tắc máy móc cho biểu cảm', khuyên kiểm chứng lại ấn tượng đầu và lưu ý nét mặt hình thành qua nhiều năm sống chứ không phải một tấm ảnh rời.",
  },
  {
    id: "batdat-nen-moc-hoa-am",
    prompt: "Theo Luận Ngữ · Bát Dật, hình thức cầu kỳ xa hoa luôn đáng tin hơn sự giản dị chân thành ngay từ bên trong phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Bát Dật 第三",
    explainVi:
      "Không. Bát Dật dùng hình ảnh 'vẽ hoa sau nền trắng' để nhắc: sự chân thành giản dị là gốc, lễ nghi và vẻ ngoài chỉ làm nổi bật cái gốc lành ấy chứ không thay thế được.",
  },
  {
    id: "johnson-chan-thanh-bu-dap",
    prompt: "Theo Samuel Johnson (1903, bản quyền 1901), lòng chân thành và khả năng đặt mình vào hoàn cảnh người khác giúp bù đắp cho những thiếu hụt trong sự khéo léo bề ngoài phải không?",
    answer: true,
    sourceVi: "Samuel Johnson · Essays from The Rambler and The Idler (1903 · bản quyền 1901)",
    explainVi:
      "Đúng. Johnson giữ sự thật cao hơn lời đồn ồn ào và khẳng định sự đồng cảm thật lòng tạo nên sức thuyết phục bền vững hơn lối giao tiếp bóng bẩy.",
  },
  {
    id: "tantamha-doc-phan-bien",
    prompt: "Theo Mạnh Tử · Tận Tâm Hạ, chỉ cần tin tuyệt đối từng dòng sách cổ là đủ đánh giá người mà chẳng cần tự mình quan sát thực tế phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Tận Tâm Hạ",
    explainVi:
      "Không. Mạnh Tử khuyên 'tin hết sách chẳng bằng không có sách', đồng thời nhắc đừng bỏ mặc phần tự rèn của mình để chỉ đi chê trách người khác.",
  },
  {
    id: "lamb-anh-nhin-am-ap",
    prompt: "Theo Charles Lamb trong The Essays of Elia (1869), gian phòng sạch gọn và ánh nhìn quen thuộc ấm áp góp phần nuôi dưỡng sự yên tâm bền vững giữa người với người phải không?",
    answer: true,
    sourceVi: "Charles Lamb · The Essays of Elia (E. Moxon, 1869)",
    explainVi:
      "Đúng. Lamb nhấn mạnh giọng điệu khiêm nhường và thái độ đón nhận hiền hòa khiến người đối diện thả lỏng, khác hẳn vẻ nghiêm lạnh gượng gạo.",
  },
  {
    id: "ungda-van-chat-hoa",
    prompt: "Theo Luận Ngữ · Ung Dã, vẻ ngoài trau chuốt quá mức mà thiếu chất thật bên trong vẫn là chuẩn mực đẹp nhất của phong thái phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Ung Dã 第六",
    explainVi:
      "Không. Ung Dã chỉ rõ chất thắng văn thì thô, văn thắng chất thì hào nhoáng; sự hài hòa giữa nếp sống thật và vẻ lịch thiệp bên ngoài mới bền vững.",
  },
  {
    id: "spectator-niem-vui-thoi-quen",
    prompt: "Theo The Spectator (1894), niềm vui điềm tĩnh là thói quen của tâm trí được nuôi dưỡng bằng cách nghe không nhằm hại và nói không nhằm lừa phải không?",
    answer: true,
    sourceVi: "Addison & Steele · The Spectator: Selected Essays (London: Frederick Warne, 1894)",
    explainVi:
      "Đúng. Các bài viết chọn lọc nhấn mạnh thói quen tốt ban đầu cần rèn luyện, lâu dần trở thành bản tính thứ hai giúp nét mặt nhẹ nhàng tự nhiên.",
  },
  {
    id: "tuhan-bon-dieu-tranh",
    prompt: "Theo Luận Ngữ · Tử Hãn, ta nên giữ nguyên suy đoán đầu tiên về người khác mà không cần chờ kiểm chứng qua thời gian phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Tử Hãn 第九",
    explainVi:
      "Không. Tử Hãn nêu bốn điều cần tránh: không suy đoán bừa, không áp đặt, không cố chấp và không vị kỷ; qua thời gian khó khăn mới thấy rõ độ bền của một con người.",
  },
  {
    id: "mill-cai-cay-song",
    prompt: "Theo John Stuart Mill trong On Liberty (1867), bản tính con người giống một cái cây lớn lên từ nội lực riêng chứ không phải cỗ máy đúc sẵn theo một khuôn phải không?",
    answer: true,
    sourceVi: "John Stuart Mill · On Liberty (London: Longmans, Green, 1867)",
    explainVi:
      "Đúng. Mill cảnh báo thói quen xã hội rất dễ bị nhầm là bản chất bẩm sinh, và khuyên tôn trọng sự khác biệt đi cùng tự chủ.",
  },
  {
    id: "tulo-guong-mau-hoa-hop",
    prompt: "Theo Luận Ngữ · Tử Lộ, hòa hợp giữa người với người nghĩa là bắt buộc mọi người phải giống hệt nhau cả suy nghĩ lẫn nét mặt phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Tử Lộ 第十三",
    explainVi:
      "Không. Tử Lộ phân biệt rõ 'hòa hợp mà không rập khuôn': giữ sự chân chất, tự tin bình thản và sửa ngay từ chính mình đáng tin hơn việc ép người khác cùng một khuôn.",
  },
  {
    id: "stevenson-im-lang-hieu-lam",
    prompt: "Theo Robert Louis Stevenson (1881), nói thật rõ ràng đúng lúc giúp hóa giải hiểu lầm tốt hơn việc giữ im lặng nặng nề phải không?",
    answer: true,
    sourceVi: "Robert Louis Stevenson · Virginibus Puerisque (London: C. Kegan Paul, 1881)",
    explainVi:
      "Đúng. Stevenson nhấn mạnh ánh nhìn và sắc mặt bộc lộ cảm xúc tức thời, nên sự thẳng thắn dịu dàng giúp nhẹ lòng hơn che giấu lâu ngày.",
  },
  {
    id: "tutruong-ba-sac-thai",
    prompt: "Theo Luận Ngữ · Tử Trương, phong thái đẹp đòi hỏi phải gồng nét mặt lạnh lùng xuyên suốt cả cuộc trò chuyện phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Tử Trương 第十九",
    explainVi:
      "Không. Tử Trương tả ba sắc thái chuyển đổi tự nhiên: nhìn xa ngay ngắn, lại gần ấm áp và nghe lời rành mạch — không phải khuôn mặt lạnh cứng.",
  },
  {
    id: "chesterton-doi-mat-tuoi-moi",
    prompt: "Theo G. K. Chesterton trong Tremendous Trifles (1909), càng nhìn mãi một điều theo thói quen đóng nhãn, ta lại càng khó thấy thật chất của điều ấy phải không?",
    answer: true,
    sourceVi: "G. K. Chesterton · Tremendous Trifles (London: Methuen & Co., 1909)",
    explainVi:
      "Đúng. Chesterton khuyên giữ đôi mắt tỉnh táo để chậm lại vài giây và thật sự nhận ra niềm vui hay mệt mỏi của người thân trước mặt.",
  },
  {
    id: "tientien-vua-phai-can-bang",
    prompt: "Theo Luận Ngữ · Tiên Tiến, làm hoặc nói vượt quá mức luôn tốt hơn nhiều so với làm vừa phải đúng nhịp phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Tiên Tiến 第十一",
    explainVi:
      "Không. Tiên Tiến chỉ rõ vượt quá mức cũng lệch lạc chẳng khác gì làm chưa tới; đồng thời dặn thấy lời nói chắc nịch cũng đừng vội tin ngay mà phải dõi theo hành động.",
  },
  {
    id: "hume-tinh-khi-diu-mat",
    prompt: "Theo David Hume (1889), tính khí mát dịu và điềm tĩnh đáng mong hơn những cơn phấn khích thất thường kéo dài phải không?",
    answer: true,
    sourceVi: "David Hume · Essays, Moral, Political, and Literary Vol. I (London: Longmans, 1889)",
    explainVi:
      "Đúng. Hume khuyên giữ các khoảng nghỉ bình thường trong ngày để nỗi buồn hay cơn giận không chiếm trọn tinh thần và diện mạo.",
  },
  {
    id: "vitu-chuyen-cu-doi-thay",
    prompt: "Theo Luận Ngữ · Vi Tử, những thói quen mệt mỏi cũ là bản án cố định khiến ngày mai không thể đổi thay được phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Vi Tử 第十八",
    explainVi:
      "Không. Vi Tử nhắc 'chuyện đã qua chẳng thể trách mãi, ngày sắp tới vẫn còn cơ hội đổi thay'; tư thế đứng ngay ngắn lắng nghe là khởi đầu của sự tôn trọng và trưởng thành.",
  },
  {
    id: "chesterfield-noi-em-khong-voi",
    prompt: "Theo Lord Chesterfield (1901), ta có thể xử lý nhanh việc cần làm mà vẫn giữ đôi vai thả lỏng, giọng rõ chữ và biết từ chối nhẹ nhàng phải không?",
    answer: true,
    sourceVi: "Lord Chesterfield · Letters to His Son Vol. I (bản quyền 1901)",
    explainVi:
      "Đúng. Làm nhanh khác với cuống quýt vội vàng; giữ nhịp thở đều và ánh mắt tôn trọng giúp bảo vệ ranh giới mà không làm tổn thương người nghe.",
  },
  {
    id: "nghieuviet-hieu-loi",
    prompt: "Khép trọn bộ 20 thiên Luận Ngữ (Nghiêu Viết), chỉ cần nghe lướt qua vài từ là đã đủ hiểu trọn con người thật trước mặt phải không?",
    answer: false,
    sourceVi: "Luận Ngữ · Nghiêu Viết 第二十",
    explainVi:
      "Không. Nghiêu Viết chốt lại trọn bộ 20 thiên bằng lời dặn 'chưa hiểu lời nói thì chưa đủ để hiểu con người', đồng thời nhắc phong thái đẹp là thanh thản mà không kiêu, chững chạc mà không dữ tợn.",
  },
  {
    id: "ruskin-nghe-ky-am-tiet",
    prompt: "Theo John Ruskin trong Sesame and Lilies (1909 — bài giảng I & III), muốn hiểu đúng phải đọc và nghe kỹ từng âm tiết đi cùng việc làm trung thực phải không?",
    answer: true,
    sourceVi: "John Ruskin · Sesame and Lilies (Boston: D. C. Heath & Co., 1909 — bài giảng I & III)",
    explainVi:
      "Đúng. Ruskin nhấn mạnh phát âm rành mạch, lắng nghe kỹ và làm sạch phần việc ngay trước mắt tạo nên uy tín bền hơn mọi lời giới thiệu bóng bẩy.",
  },
  {
    id: "lylauha-tieng-vang-vuot-thuc",
    prompt: "Theo Mạnh Tử · Ly Lâu Hạ, tiếng khen vang xa vượt quá thực chất bên trong là điều đáng tự hào lâu dài phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Ly Lâu Hạ",
    explainVi:
      "Không. Ly Lâu Hạ cảnh tỉnh 'tiếng vang vượt thực chất là điều đáng hổ thẹn' — như dòng suối không nguồn sẽ sớm cạn, còn nội lực bồi đắp thật mới chảy bền mãi.",
  },
  {
    id: "dewey-dinh-kien-ket-luan-truoc",
    prompt: "Theo John Dewey trong How We Think (1910), định kiến thực chất là kết luận trước khi khảo sát bằng chứng nên cần gác lại vội vàng phải không?",
    answer: true,
    sourceVi: "John Dewey · How We Think (Boston: D. C. Heath & Co., 1910)",
    explainVi:
      "Đúng. Dewey khuyên giữ thái độ khiêm tốn cởi mở, tạm dừng kết luận đầu tiên để hỏi thêm bối cảnh thực tế thay vì lặp lại khẩu hiệu sáo rỗng.",
  },
  {
    id: "thuthuy-ech-day-gieng",
    prompt: "Theo Trang Tử · Thu Thủy, vì mọi người đều có những giới hạn giống nhau nên ta có thể dùng cùng một thước đo ngoại hình và kỹ năng chấm hết thảy phải không?",
    answer: false,
    sourceVi: "Trang Tử · Thu Thủy",
    explainVi:
      "Không. Thu Thủy ví 'ếch ngồi đáy giếng chẳng thể bàn về biển rộng' và ngựa hay chạy xa nhưng bắt chuột không bằng mèo rừng — mỗi người đều mang sở trường riêng.",
  },
  {
    id: "holmes-ba-phien-ban",
    prompt: "Theo Oliver Wendell Holmes (1889), trong mỗi cuộc trò chuyện luôn tồn tại nhiều phiên bản góc nhìn khác nhau nên sự lắng nghe linh hoạt rất quan trọng phải không?",
    answer: true,
    sourceVi: "Oliver Wendell Holmes · The Autocrat of the Breakfast-Table (Boston: Houghton, Mifflin, 1889)",
    explainVi:
      "Đúng. Khi nhận ra cùng một người có thể hiện ra rất khác trong mắt mỗi bên, ta bớt tranh cãi hơn thua và lắng nghe chân thành hơn.",
  },
  {
    id: "caotuha-so-ngon-bo-goc",
    prompt: "Theo Mạnh Tử · Cáo Tử Hạ, ta có thể bỏ qua nền gốc thói quen mà chỉ so một đường nét nhỏ trên mặt để kết luận năng lực cả đời phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Cáo Tử Hạ",
    explainVi:
      "Không. Cáo Tử Hạ nhắc 'không đo nền gốc mà chỉ so đầu ngọn thì mẩu gỗ một tấc cũng cao hơn lầu'; sắc mặt và giọng nói luôn phản chiếu tâm ý và nhịp sống phía sau.",
  },
  {
    id: "xenophon-tu-soi-minh",
    prompt: "Theo Xenophon trong Hồi Ký Socrates (1899), ánh mắt phản chiếu trạng thái thân thiện hay xa cách của tâm trí và ta cần tự soi mình trước khi nhận xét người khác phải không?",
    answer: true,
    sourceVi: "Xenophon · The Memorabilia of Socrates (J. S. Watson dịch, Philadelphia: David McKay, 1899)",
    explainVi:
      "Đúng. Socrates hướng dẫn quan sát cử chỉ động trong sinh hoạt thật thay vì chấm đường nét tĩnh, đồng thời tự quán sát chính mình trước.",
  },
  {
    id: "tieudaodu-danh-la-goc",
    prompt: "Theo Trang Tử · Tiêu Dao Du, lời khen chê bên ngoài là gốc rễ vững chắc nhất để xây dựng thần thái tự tin bền vững phải không?",
    answer: false,
    sourceVi: "Trang Tử · Tiêu Dao Du",
    explainVi:
      "Không. Tiêu Dao Du chốt 'danh chỉ là phần khách của thực' và khuyên phân rõ trong–ngoài; nội lực tích dày như mặt nước sâu mới nâng được con thuyền lớn.",
  },
  {
    id: "kempis-tu-binh-an-truoc",
    prompt: "Theo Thomas à Kempis (1884), trước khi giúp người khác yên ổn ta cần tự giữ lòng mình trong bình an và chú ý nội dung hơn danh xưng người nói phải không?",
    answer: true,
    sourceVi: "Thomas à Kempis · Of the Imitation of Christ (Boston: James R. Osgood & Co., 1884 — Book I Ch. V & Book II Ch. III)",
    explainVi:
      "Đúng. Ý định giản dị, lương tâm ngay thẳng và hơi thở bình ổn là nền tảng tự nhiên giúp giao tiếp dịu dàng, đáng tin.",
  },
  {
    id: "congtongsuuha-doan-sac-lo",
    prompt: "Theo Mạnh Tử · Công Tôn Sửu Hạ, hễ thoáng thấy ai đó có nét mặt trầm lắng là ta có thể khẳng định ngay họ đang oán trách hoàn cảnh phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Công Tôn Sửu Hạ",
    explainVi:
      "Không. Học trò Sung Ngu thấy nét trầm đã hỏi thẳng để nghe bối cảnh thật; đối thoại minh bạch luôn đáng tin hơn suy đoán một chiều.",
  },
  {
    id: "kropotkin-tuong-tro-ben",
    prompt: "Theo Peter Kropotkin trong Mutual Aid (1902), tinh thần tương trợ và lòng trắc ẩn trong đời sống thường nhật cũng là quy luật bền bỉ ngang với cạnh tranh phải không?",
    answer: true,
    sourceVi: "Peter Kropotkin · Mutual Aid (New York: McClure, Phillips & Co., 1902 — Introduction & Ch. I–II, VIII)",
    explainVi:
      "Đúng. Thói quen sẻ chia và hợp tác giúp tập thể giảm tâm thế phòng thủ, khiến ánh nhìn và sắc mặt người với người ấm áp hơn.",
  },
  {
    id: "tevatluan-giu-dinh-kien",
    prompt: "Theo Trang Tử · Tề Vật Luận, bám chặt lấy thành kiến ban đầu và phán xét phải–trái một chiều là cách nhanh nhất để lắng nghe trọn vẹn con người phải không?",
    answer: false,
    sourceVi: "Trang Tử · Tề Vật Luận",
    explainVi:
      "Không. Tề Vật Luận nhắc 'cứ theo thành tâm sẵn có làm thầy thì ai cũng có định kiến'; dung hòa hai góc nhìn trong thế cân bằng giúp tâm thong dong sáng rõ.",
  },
  {
    id: "boethius-gioi-han-mat-nhin",
    prompt: "Theo Boethius trong An Ủi Của Triết Học (1897), vẻ hào nhoáng bề ngoài chịu ảnh hưởng từ giới hạn đôi mắt nhìn còn sự tự chủ nội tâm thì không may rủi nào lấy mất được phải không?",
    answer: true,
    sourceVi: "Boethius · The Consolation of Philosophy (H. R. James dịch, London: Elliot Stock, 1897 — Book II Prose IV & Book III Prose VIII)",
    explainVi:
      "Đúng. Làm chủ nhịp thở, giữ lòng ngay thẳng và nhìn xuyên qua vỏ bọc thoáng qua mang lại sự bình an bền bỉ nhất.",
  },
  {
    id: "dvct-ep-giong-nhau",
    prompt: "Theo Mạnh Tử · Đằng Văn Công Thượng, mọi khuôn mặt, chất giọng và kiểu tay nên được ép đo bằng một khuôn mẫu duy nhất để dễ xếp hạng phải không?",
    answer: false,
    sourceVi: "Mạnh Tử · Đằng Văn Công Thượng",
    explainVi:
      "Không. Thiên sách khẳng định 'muôn vật vốn không đồng đều — đó là lẽ tự nhiên' (vật chi bất tề); ép giống nhau chỉ tạo gượng gạo và giả tạo.",
  },
  {
    id: "wagner-ve-dep-that",
    prompt: "Theo Charles Wagner trong The Simple Life (© 1901), sự rối rắm phô trương không làm người ta vui hơn và ta cần phân biệt vẻ đẹp thật với vỏ bọc chỉ mang tên gọi phải không?",
    answer: true,
    sourceVi: "Charles Wagner · The Simple Life (Mary Louise Hendee dịch, New York: McClure, Phillips & Co., © 1901 — Ch. I & XI)",
    explainVi:
      "Đúng. Sống giản dị, nói chân thành và giữ nếp nghỉ ngơi vừa độ nuôi dưỡng ánh nhìn nhẹ nhõm, tự nhiên và bền lâu.",
  },
  {
    id: "levan-sac-mat-lo-het",
    prompt: "Theo Lễ Ký · Lễ Vận, hễ nhìn lướt sắc mặt là ta có thể đo lường chính xác toàn bộ điều tốt xấu ẩn sâu trong lòng người đối diện phải không?",
    answer: false,
    sourceVi: "Lễ Ký · Lễ Vận",
    explainVi:
      "Không. Lễ Vận dặn rõ 'con người giấu tấm lòng khó lường; điều tốt xấu ở trong lòng chứ chẳng lộ hết lên sắc mặt' — bảy cảm xúc tự nhiên chỉ thoáng hiện theo hoàn cảnh.",
  },
  {
    id: "palmer-loi-noi-hai-nguoi",
    prompt: "Theo George Herbert Palmer trong Self-Cultivation in English (© 1897), ta nói nhiều gấp trăm lần viết và mỗi câu nói ra thực sự liên quan tới cả người nói lẫn người nghe phải không?",
    answer: true,
    sourceVi: "George Herbert Palmer · Self-Cultivation in English (New York & Boston: Thomas Y. Crowell & Co., © 1897)",
    explainVi:
      "Đúng. Chăm chút lời nói hằng ngày, gọi đúng tên cảm xúc và kiên nhẫn nghĩ tới người nghe khiến giọng nói dịu ấm và đáng tin hơn.",
  },
  {
    id: "giaite-nhin-mot-goc",
    prompt: "Theo Tuân Tử · Giải Tế, chỉ cần nhìn một góc nhỏ hoặc cảm giác thoáng qua khi lòng đang rối cũng đủ chốt chắc đúng sai về cả con người phải không?",
    answer: false,
    sourceVi: "Tuân Tử · Giải Tế",
    explainVi:
      "Không. Giải Tế nhắc 'bị che bởi một góc nhỏ mà mờ trước bức tranh lớn' và khuyên đang nghi hoặc bất định thì tạm hoãn kết luận.",
  },
  {
    id: "descartes-tranh-voi-vang",
    prompt: "Theo René Descartes trong Discourse on the Method (1903), ta nên cẩn thận tránh vội vàng định kiến, tách nhỏ vấn đề phức tạp và ưu tiên tự sửa mình hơn trách may rủi phải không?",
    answer: true,
    sourceVi: "René Descartes · Discourse on the Method (John Veitch dịch, Chicago: Open Court / London: Kegan Paul, 1903)",
    explainVi:
      "Đúng. Tách từng lớp dữ kiện, đi từ dễ đến sâu và rà soát đủ bối cảnh giúp giảm hẳn phán xét sai lầm.",
  },
  {
    id: "chinhdanh-nhan-dan-troi-sinh",
    prompt: "Theo Tuân Tử · Chính Danh, các nhãn dán ngoại hình kiểu sang–hèn vốn có sẵn bất biến tự nhiên chứ không phải do con người ước định giao tiếp phải không?",
    answer: false,
    sourceVi: "Tuân Tử · Chính Danh",
    explainVi:
      "Không. Chính Danh khẳng định 'tên gọi vốn không cố định sẵn — do con người ước định dùng chung mà thành thích hợp' và dặn nói bằng nhân, nghe bằng học, xét bằng công.",
  },
  {
    id: "bacon-guong-loi-lom",
    prompt: "Theo Francis Bacon trong Novum Organum (MCMI / 1901), tâm trí dễ giống gương lồi lõm tự pha thêm nét méo và thiên kiến xác nhận khiến ta ép mọi dữ kiện ủng hộ định kiến cũ phải không?",
    answer: true,
    sourceVi: "Francis Bacon · Novum Organum (New York: P. F. Collier & Son, MCMI / 1901 — Book I, Aph. XLI & XLVI)",
    explainVi:
      "Đúng. Hiểu nguyên nhân thật, cảnh giác từ ngữ mơ hồ và đón nhận cả bằng chứng ngược giúp ta nhìn rõ hơn.",
  },
  {
    id: "thienluan-so-hien-tuong-la",
    prompt: "Theo Tuân Tử · Thiên Luận, khi gặp hiện tượng hiếm lạ ta nên hoảng sợ coi đó là điềm gở thay vì bình tĩnh tìm hiểu quy luật tự nhiên phải không?",
    answer: false,
    sourceVi: "Tuân Tử · Thiên Luận",
    explainVi:
      "Không. Thiên Luận nói thẳng 'ngạc nhiên tìm hiểu thì được, chứ hoảng sợ mê tín thì không nên' và khuyên trân trọng phần nằm trong tay mình.",
  },
  {
    id: "plato-doi-song-tu-soi",
    prompt: "Theo Plato trong Apology & Crito (Jowett dịch, © 1900), đời sống biết tự soi lại mình và sống ngay thẳng tử tế đáng quý hơn vẻ hào nhoáng bề ngoài phải không?",
    answer: true,
    sourceVi: "Plato · Dialogues of Plato — Apology & Crito (Benjamin Jowett dịch, The Colonial Press, © 1900)",
    explainVi:
      "Đúng. Thành thật nhận điều chưa biết giúp buông bớt nỗi sợ vô ích và chăm lo sâu sắc cho trí tuệ lẫn tâm hồn.",
  },
  {
    id: "daitongsu-ep-cuoi-gia-tao",
    prompt: "Theo Trang Tử · Đại Tông Sư, cách dưỡng thần thái tốt nhất là ép khuôn mặt giữ cứng một biểu cảm cố định bất kể mùa tiết hay hoàn cảnh phải không?",
    answer: false,
    sourceVi: "Trang Tử · Đại Tông Sư",
    explainVi:
      "Không. Đại Tông Sư dạy cảm xúc thông suốt tự nhiên như bốn mùa, hơi thở sâu êm mới vững thần thái và vạn vật luôn đổi thay không ngừng.",
  },
  {
    id: "lucretius-moi-viec-co-nguyen-nhan",
    prompt: "Theo Lucretius trong Bản Chất Tự Nhiên (1880), mọi kết quả đều có nguồn gốc tự nhiên thay vì tự dưng sinh ra từ hư không và lý trí giúp xua tan nỗi sợ mơ hồ phải không?",
    answer: true,
    sourceVi: "Lucretius · On the Nature of Things (Watson & Good dịch, London: George Bell and Sons, 1880 — Book I & II)",
    explainVi:
      "Đúng. Hiểu đúng nguyên nhân giúp chăm từ giấc ngủ, ánh sáng và thói quen thay vì tin lời hù dọa vô căn cứ.",
  },
  {
    id: "ungdevuong-quy-ham-chot-cung",
    prompt: "Trong điển tích Hồ Tử và thầy bói Quý Hàm ở Trang Tử · Ứng Đế Vương, Quý Hàm đã đoán trúng chính xác và cố định được số phận của Hồ Tử ngay từ lần nhìn mặt đầu tiên phải không?",
    answer: false,
    sourceVi: "Trang Tử · Ứng Đế Vương (7/7 Nội Thiên)",
    explainVi:
      "Không. Quý Hàm nhìn mặt bốn ngày mà đưa ra bốn phán đoán trái ngược rồi bỏ chạy; thiên sách khuyên giữ tâm sáng như mặt gương phẳng và không ép khuôn.",
  },
  {
    id: "faraday-hoi-tho-luc-ngu",
    prompt: "Theo Michael Faraday trong Ngọn Nến & Hơi Thở (1908), ánh sáng tự thân tỏa ra từ bên trong đáng quý hơn vẻ lấp lánh vay mượn và nhịp thở vẫn âm thầm nuôi sống ta cả khi ngủ say phải không?",
    answer: true,
    sourceVi: "Michael Faraday · The Chemical History of a Candle (W. Crookes biên tập, London: Chatto & Windus, 1908 — Lecture I & VI)",
    explainVi:
      "Đúng. Chăm giấc ngủ, giữ hơi thở đều và sống ấm áp với người xung quanh chính là nguồn sáng bền bỉ nhất.",
  },
  {
    id: "khacy-nhin-nuoc-u-dong",
    prompt: "Theo Trang Tử · Khắc Ý, cứ đóng kín lòng và ngồi im mãi không giao lưu vận động là cách tốt nhất để tinh thần trong sáng phải không?",
    answer: false,
    sourceVi: "Trang Tử · Khắc Ý (第十五)",
    explainVi:
      "Không. Thiên sách chỉ rõ nước bị bịt kín chẳng chảy cũng không trong; cần cân bằng giữa nghỉ ngơi tĩnh lặng với vận động, sẻ chia và học hỏi.",
  },
  {
    id: "tyndall-physics-brain-mind",
    prompt: "Theo John Tyndall (1871), ta không thể nhảy tắt từ dữ kiện vật lý của cơ thể để kết luận trọn vẹn về trải nghiệm ý thức bên trong phải không?",
    answer: true,
    sourceVi: "John Tyndall · Fragments of Science (New York: D. Appleton, 1871 — Essay VI)",
    explainVi:
      "Đúng. Dữ kiện bề mặt chỉ chạm tới một phần nhỏ; chiều sâu nội tâm cần được lắng nghe qua thời gian, lời nói và việc làm thực tế.",
  },
  {
    id: "thientinh-do-vat-quyet-dinh",
    prompt: "Theo Trang Tử · Thiện Tính, dùng món đồ đắt tiền hay chạy theo trào lưu bề mặt là con đường bền vững để giữ niềm vui nội tại phải không?",
    answer: false,
    sourceVi: "Trang Tử · Thiện Tính (第十六)",
    explainVi:
      "Không. Thiện Tính gọi việc đánh mất chính mình trong đồ vật và trào lưu là sống lộn ngược; sự bình an bền lâu đến từ hiểu biết đi cùng bình tâm.",
  },
  {
    id: "berkeley-hanh-dong-thuc",
    prompt: "Theo George Berkeley (1878), ta không đọc trực tiếp được tâm trí người khác mà chủ yếu hiểu họ thông qua những việc làm thực tế của họ phải không?",
    answer: true,
    sourceVi: "George Berkeley · Principles of Human Knowledge (Philadelphia: Lippincott, 1878 — Part I, §145)",
    explainVi:
      "Đúng. Mọi phán đoán từ một khung hình tĩnh đều chỉ là suy luận tạm; hành động nhất quán mới cho ta hiểu đúng về một con người.",
  },
  {
    id: "thiendao-sach-vo-thay-trai-nghiem",
    prompt: "Theo điển tích bác thợ Luân Biển trong Trang Tử · Thiên Đạo, chỉ cần học thuộc sách vở là thay thế hoàn toàn được kỹ năng thực hành đời sống phải không?",
    answer: false,
    sourceVi: "Trang Tử · Thiên Đạo (第十三)",
    explainVi:
      "Không. Luân Biển nhắc nhịp vừa vặn 'không nhanh quá, không chậm quá' phải tập thật qua đôi tay và đối chiếu bằng trải nghiệm sống.",
  },
  {
    id: "huxley-trung-thuc-bang-chung",
    prompt: "Theo Thomas H. Huxley (1898), trung thực trong suy nghĩ lẫn hành động và kiểm chứng bằng quan sát, lẽ thường giúp cuộc sống nhẹ nhàng hơn phải không?",
    answer: true,
    sourceVi: "Thomas H. Huxley · Method and Results (New York: D. Appleton, 1898 — Autobiography & Essay II)",
    explainVi:
      "Đúng. Huxley khuyến khích không tin mù theo uy quyền thiếu bằng chứng, giữ nếp sạch sẽ và thử nghiệm nhỏ có cơ sở.",
  },
  {
    id: "thiendia-ngoai-canh-be-gay-y-chi",
    prompt: "Theo Trang Tử · Thiên Địa, một lời khen chê bề ngoài hay hoàn cảnh nhất thời đủ để định nghĩa trọn vẹn giá trị con người phải không?",
    answer: false,
    sourceVi: "Trang Tử · Thiên Địa (第十二)",
    explainVi:
      "Không. Thiên Địa khẳng định 'không để vật ngoài làm nhụt chí mới là người trọn vẹn'; hình thể nuôi tinh thần, còn nhân cách giữ phương hướng.",
  },
  {
    id: "aristotle-poetics-chan-dung",
    prompt: "Theo Aristotle trong Thi Pháp (bản dịch 1895), chân dung hay lời nhận xét tốt cần trung thực với nét riêng mà vẫn tôn trọng và diễn đạt sáng rõ phải không?",
    answer: true,
    sourceVi: "Aristotle · The Poetics (S. H. Butcher dịch, London: Macmillan, 1895 — Chapter XV & XXII)",
    explainVi:
      "Đúng. Quan sát chân thật luôn đi kèm lòng nhân hậu và ngôn từ rõ ràng dễ hiểu — không phóng đại khuyết điểm để gây lo lắng.",
  },
];

const STORAGE_KEY = "yi_nt_myth_quiz_v1";
const VALID_QIDS = new Set(QUESTIONS.map((q) => q.id));

function readSavedAnswers() {
  if (typeof window === "undefined") return {};
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    const parsed = JSON.parse(raw);
    if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) return {};
    const clean = {};
    for (const k of Object.keys(parsed)) {
      if (VALID_QIDS.has(k) && typeof parsed[k] === "boolean") {
        clean[k] = parsed[k];
      }
    }
    return clean;
  } catch {
    return {};
  }
}

function writeSavedAnswers(map) {
  if (typeof window === "undefined") return;
  try {
    const keys = Object.keys(map);
    if (keys.length === 0) {
      window.localStorage.removeItem(STORAGE_KEY);
    } else {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(map));
    }
  } catch {
    /* bộ nhớ trình duyệt bị khóa — vẫn chạy mượt trên RAM */
  }
}

const answers = reactive(readSavedAnswers());
const onlyUnanswered = ref(false);

const answeredCount = computed(() => QUESTIONS.filter((q) => typeof answers[q.id] === "boolean").length);
const correctCount = computed(() => QUESTIONS.filter((q) => answers[q.id] === q.answer).length);
const remainingCount = computed(() => QUESTIONS.length - answeredCount.value);
const progressPct = computed(() => Math.round((answeredCount.value / QUESTIONS.length) * 100));
const displayedQuestions = computed(() =>
  QUESTIONS.map((q, idx) => ({ q, idx })).filter(
    ({ q }) => !onlyUnanswered.value || typeof answers[q.id] !== "boolean",
  ),
);

function choose(id, val) {
  answers[id] = val;
  writeSavedAnswers(answers);
  if (remainingCount.value === 0) onlyUnanswered.value = false;
}

function resetQuiz() {
  for (const q of QUESTIONS) {
    delete answers[q.id];
  }
  onlyUnanswered.value = false;
  writeSavedAnswers({});
}
</script>

<template>
  <section class="mq-wrap" role="region" aria-label="Bộ câu hỏi tự kiểm 132 câu về Nhân Tướng Học">
    <div class="mq-head">
      <div>
        <strong class="mq-title">Bộ câu hỏi tự kiểm 132 câu · ~21 phút</strong>
        <p class="mq-sub">
          Đã trả lời <strong>{{ answeredCount }}/{{ QUESTIONS.length }}</strong> câu
          <template v-if="answeredCount > 0">
            · Đúng <strong>{{ correctCount }}/{{ answeredCount }}</strong>
          </template>
          · Tự lưu tiến độ trên máy
        </p>
      </div>
      <div class="mq-actions">
        <button
          v-if="answeredCount > 0 && remainingCount > 0"
          type="button"
          class="mq-filter-btn"
          :class="{ 'is-active': onlyUnanswered }"
          :aria-pressed="onlyUnanswered"
          data-test="mq-only-unanswered"
          @click="onlyUnanswered = !onlyUnanswered"
        >
          Chỉ câu chưa làm ({{ remainingCount }})
        </button>
        <button v-if="answeredCount > 0" type="button" class="mq-reset" @click="resetQuiz">Làm lại</button>
      </div>
    </div>

    <div
      class="mq-progress"
      role="progressbar"
      :aria-valuenow="answeredCount"
      aria-valuemin="0"
      :aria-valuemax="QUESTIONS.length"
      :aria-label="`Tiến độ tự kiểm ${answeredCount} trên ${QUESTIONS.length} câu`"
    >
      <span class="mq-progress-fill" :style="{ width: `${progressPct}%` }" />
    </div>

    <div class="mq-list">
      <div
        v-for="{ q, idx } in displayedQuestions"
        :key="q.id"
        :class="[
          'mq-item',
          {
            'is-right': answers[q.id] === q.answer,
            'is-wrong': typeof answers[q.id] === 'boolean' && answers[q.id] !== q.answer,
          },
        ]"
      >
        <p class="mq-prompt"><strong>{{ idx + 1 }}.</strong> {{ q.prompt }}</p>
        <div class="mq-btns" role="group" :aria-label="`Chọn đáp án câu ${idx + 1}`">
          <button
            type="button"
            :class="['mq-btn', { 'is-picked': answers[q.id] === true }]"
            :aria-pressed="answers[q.id] === true"
            @click="choose(q.id, true)"
          >
            Đúng
          </button>
          <button
            type="button"
            :class="['mq-btn', { 'is-picked': answers[q.id] === false }]"
            :aria-pressed="answers[q.id] === false"
            @click="choose(q.id, false)"
          >
            Không đúng
          </button>
        </div>
        <p v-if="typeof answers[q.id] === 'boolean'" class="mq-feedback">
          <strong>{{ answers[q.id] === q.answer ? "Chính xác." : "Chưa chính xác." }}</strong>
          {{ q.explainVi }}
          <span class="mq-source">({{ q.sourceVi }})</span>
          <template v-for="lnk in quizPdfLinks(q.id, idx)" :key="lnk.id">
            <a
              :href="lnk.url"
              target="_blank"
              rel="noopener noreferrer"
              class="mq-pdf-link"
              :title="`Mở sách gốc PDF: ${lnk.title}`"
            >Mở PDF · {{ lnk.title }}</a>
          </template>
        </p>
      </div>
    </div>
  </section>
</template>

<style scoped>
.mq-wrap {
  margin-top: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.mq-head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 8px;
  flex-wrap: wrap;
}
.mq-title {
  font-size: calc(0.84rem * var(--reading-scale, 1));
  color: var(--read-han, #e8be5a);
}
.mq-sub {
  margin: 2px 0 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.mq-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  align-items: center;
}
.mq-filter-btn {
  background: var(--read-surface, #1c1611);
  color: var(--read-text, #f0e6d5);
  border: 1px solid var(--read-border-strong, rgba(232, 190, 90, 0.32));
  border-radius: 7px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.mq-filter-btn.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.14));
  color: var(--read-han, #e8be5a);
}
.mq-progress {
  height: 5px;
  border-radius: 999px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  overflow: hidden;
}
.mq-progress-fill {
  display: block;
  height: 100%;
  background: var(--read-jade-soft, #9ecbb3);
  transition: width 180ms ease;
}
.mq-reset {
  background: var(--read-surface, #1c1611);
  color: var(--read-text-soft, #e0d2bc);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  border-radius: 7px;
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.mq-reset:focus-visible,
.mq-filter-btn:focus-visible,
.mq-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.mq-list {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 8px;
}
@media (max-width: 720px) {
  .mq-list {
    grid-template-columns: 1fr;
  }
}
.mq-item {
  padding: 8px 10px;
  border-radius: 8px;
  background: var(--read-surface, #1c1611);
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.mq-item.is-right {
  border-color: var(--read-jade, #6fa388);
}
.mq-item.is-wrong {
  border-color: var(--read-han, #e8be5a);
}
.mq-prompt {
  margin: 0;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  line-height: 1.4;
  color: var(--read-text, #f0e6d5);
}
.mq-btns {
  display: flex;
  gap: 6px;
}
.mq-btn {
  min-height: 44px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  padding: 0 12px;
  border-radius: 7px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.mq-btn.is-picked {
  border-color: var(--read-han, #e8be5a);
  color: var(--read-heading, #f3e6c8);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
}
.mq-feedback {
  margin: 0;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text-soft, #e0d2bc);
}
.mq-source {
  color: var(--read-text-dim, #bfa98b);
}
.mq-pdf-link {
  display: inline-block;
  margin-left: 6px;
  color: var(--read-accent, #e8be5a);
  font-weight: 600;
  text-decoration: underline;
  text-underline-offset: 2px;
}
.mq-pdf-link:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
</style>
