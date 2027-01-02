<script setup>
import { computed, ref } from "vue";
import { foldVi } from "./foldVi.js";
import { PDF_CATALOG } from "./pdfCatalog.js";

const VALID_PDF_IDS = new Set(PDF_CATALOG.map((b) => b.id));
const BASE_PDF_PAIRS = Object.freeze({
  fold: ["nhan-tuong-bang-giam-tam-tuong-tuan-tu", "nhan-tuong-darwin-bieu-cam-1872-pd"],
  gaze: ["nhan-tuong-bang-giam-tam-tuong-tuan-tu", "nhan-tuong-darwin-bieu-cam-1872-pd"],
  voice: ["nhan-tuong-nguyet-ba-dong-trung-ky-pd", "nhan-tuong-darwin-bieu-cam-1872-pd"],
  hand: ["nhan-tuong-nhan-luan-dai-thong-phu-pd", "nhan-tuong-tay-phuong-cheiro-galton"],
  smile: ["nhan-tuong-ma-y-toan-bien-thai-thanh", "nhan-tuong-duchenne-1862-pd"],
  body: ["nhan-tuong-linh-khu-ngu-sac-pd", "nhan-tuong-william-james-1890-pd"],
  context: ["nhan-tuong-ngoc-quan-chieu-than-cuc-pd", "nhan-tuong-mantegazza-1890-pd"],
});

function safePdfUrl(id) {
  const raw = String(id || "").trim();
  if (!raw || !/^[a-z0-9-]+$/i.test(raw) || !VALID_PDF_IDS.has(raw)) return "";
  return `/api/library/restored-books/${raw}/export-pdf`;
}

// Bảng đối chiếu tương tác Đông – Tây giữa cổ thư Nhân Tướng (phạm vi công cộng)
// và các công trình khoa học biểu cảm – sinh trắc nền tảng trước năm 1912.
// Thuần đọc trong bộ nhớ: không lưu trữ, không gửi mạng, không phán định mệnh.

const BRIDGES = [
  {
    id: "fold",
    short: "Rãnh mũi–má",
    eastSource: "Tâm Tướng Thiên · Thần Tướng Toàn Biên",
    eastQuote: "“Lòng người kín đáo khó đo qua vẻ mặt tĩnh.”",
    eastView: "Cổ thư đã sớm cảnh báo một nét mặt trầm lặng hay một nếp da cố định vẫn có thể che hai động cơ hoàn toàn ngược nhau.",
    westSource: "Charles Darwin (1872 · Ch.VI)",
    westQuote: "“Rãnh mũi–má hiện rõ cả khi trẻ khóc lẫn khi người cười.”",
    westView: "Quan sát giải phẫu xác nhận cùng một đường rãnh trên má sinh ra từ co cơ khi khóc và khi cười — không thể gán nhãn vận mệnh duy nhất.",
    action: "Đọc biểu cảm trong bối cảnh câu chuyện và cả khuôn mặt, không bao giờ soi riêng một nếp nhăn tĩnh.",
  },
  {
    id: "gaze",
    short: "Ánh mắt & Cau mày",
    eastSource: "Băng Giám (ch.1) · Nguyệt Ba Đỗng Trung Ký",
    eastQuote: "“Bảy tấc gương mặt không bằng một tấc tấm lòng.”",
    eastView: "Đặt sự sáng rõ của ánh mắt và bản lĩnh hành vi lên trên đường nét tĩnh; người chăm rèn nội tâm vượt ngoài khuôn đoán cũ.",
    westSource: "Charles Darwin (1872 · Ch.IX)",
    westQuote: "“Con người ở mọi nền văn hóa đều nhíu mày khi đang suy tư.”",
    westView: "Cau mày thường là phản ứng tập trung gỡ việc khó chứ không phải tức giận; Darwin còn tự nhận câu hỏi khảo sát của mình chưa thật chuẩn.",
    action: "Trước khi tự nhận xét ánh mắt mệt hay căng, hãy kiểm tra giấc ngủ đêm qua và cho mắt nghỉ 2 phút.",
  },
  {
    id: "voice",
    short: "Thanh âm & Hơi thở",
    eastSource: "Băng Giám (ch.6) · Nguyệt Ba Đỗng Trung Ký",
    eastQuote: "“Lời nói là tiếng của tâm; tâm tĩnh thì lời cô đọng.”",
    eastView: "Nghe đồng thời lực phát (Thanh), độ thu gọn (Âm) và nhịp hơi liền mạch thay vì phán xét giọng cao hay trầm bẩm sinh.",
    westSource: "Charles Darwin (1872 · Ch.VIII & X)",
    westQuote: "“Tiếng cười bắt đầu bằng một nhịp hít sâu qua cơ hoành.”",
    westView: "Cả niềm vui lẫn cơn nóng giận đều biến đổi trực tiếp nhịp thở và độ phập phồng lồng ngực — chứng tỏ hơi thở là chìa khóa điều tiết cảm xúc.",
    action: "Giữ lưng thẳng, thở ra chậm 2 nhịp trước khi cất lời để giọng nói tròn chữ và bình tĩnh hơn.",
  },
  {
    id: "hand",
    short: "Chỉ tay & Hoa tay",
    eastSource: "Tuân Tử · Phi Tướng Thiên · Nhân Luân Phú",
    eastQuote: "“Hình tướng không thắng được tâm; hành vi mới là gốc.”",
    eastView: "Khẳng định mọi dấu hiệu khớp tay hay hình dáng bẩm sinh chỉ đứng sau trí tuệ, kỷ luật và cách đối nhân xử thế thực tế.",
    westSource: "Francis Galton (1892 · N = 5.000 ngón)",
    westQuote: "“Không tìm thấy dấu hiệu tính khí hay năng lực trong hoa tay.”",
    westView: "Thống kê ba họ vân Núi (6,5%), Móc (67,5%), Xoáy (26,0%) chỉ mô tả hình thái da ngón tay — bác bỏ mọi suy diễn tính cách hay số phận.",
    action: "Ghi nhận 3 hành vi nhất quán của chính mình tuần này thay vì lo lắng về đường chỉ tay hay số lượng hoa tay.",
  },
  {
    id: "smile",
    short: "Nụ cười & Cơ mắt",
    eastSource: "Ma Y · Thần Tướng Toàn Biên",
    eastQuote: "“Rãnh mũi–má (Pháp lệnh) không tách rời thần thái tổng thể.”",
    eastView: "Thay vì soi riêng độ sâu của một đường nhăn trên má để đoán quyền uy hay tuổi thọ, cổ pháp nhấn mạnh sự hài hòa khi giao tiếp.",
    westSource: "G.-B. Duchenne de Boulogne (1862)",
    westQuote: "“Khi cơ gò má kéo khóe môi lên, rãnh mũi–má tự hằn sâu và tỏa nếp quanh mắt.”",
    westView: "Giải phẫu học làm rõ rãnh má và vết chân chim là phản xạ cơ học tự nhiên của nụ cười và tuổi tác — không đo chân giả hay thọ mệnh.",
    action: "Đọc nụ cười trong mạch trò chuyện thực tế; tránh đánh giá lòng người từ một tấm ảnh tĩnh.",
  },
  {
    id: "body",
    short: "Thân tâm & Hơi thở",
    eastSource: "Hoàng Đế Nội Kinh · Linh Khu",
    eastQuote: "“Ngũ quan thuận hòa, khí huyết quân bình thì thần tự lắng.”",
    eastView: "Xem sắc diện như tín hiệu thay đổi theo nghỉ ngơi, mùa vụ và sự điều độ thân tâm — không bao giờ gắn nhãn định mệnh cố định.",
    westSource: "William James (1890) & Charles Bell (1844)",
    westQuote: "“Thả lỏng cơ mặt, vai và nhịp thở giúp tâm trí dịu trở lại.”",
    westView: "Hai công trình thế kỷ XIX nối giải phẫu cơ biểu cảm với phản hồi cảm xúc (đồng thời lưu ý y học hiện đại xem đây là tác động hai chiều, không thay thế chẩn đoán).",
    action: "Khi căng thẳng, chủ động buông vai, thả lỏng chân mày và thở chậm ba nhịp trước khi đáp lời.",
  },
  {
    id: "context",
    short: "Lọc nhiễu & Ngữ cảnh",
    eastSource: "Ngọc Quản Chiếu Thần Cục · Thiết Quan Đao",
    eastQuote: "“Đọc tướng phải tổng hợp nhiều tầng, chớ vội tin một dấu hiệu lẻ.”",
    eastView: "Cảnh báo người mới không tách riêng dáng mặt, nếp trán hay một khoảnh khắc vội vàng ra khỏi cả quá trình hành xử.",
    westSource: "Paolo Mantegazza (1890) & Pocket Lavater (1817)",
    westQuote: "“Biểu cảm luôn bị chi phối bởi ánh sáng, mỏi mệt và hoàn cảnh.”",
    westView: "Tác phẩm 1890 hệ thống hóa các yếu tố làm nhiễu và phê bình lối suy diễn cực đoan; bản trích 1817 giữ lại giá trị lịch sử kèm giới hạn rõ ràng.",
    action: "Kiểm tra ánh sáng, giấc ngủ và bối cảnh công việc trước khi rút ra bất kỳ nhận xét nào.",
  },
  {
    id: "zones",
    short: "Ba tầng & Phép thử",
    eastSource: "Lưu Thiệu · Nhân Vật Chí (~240 CN)",
    eastQuote: "“Khi ở yên, thành đạt, dư dả, cùng khó, thiếu thốn — đó là phép thử đã sống thật, không phải xem tướng lúc mới gặp.”",
    eastView: "Khẳng định hành vi bền bỉ qua thời gian và sự khớp nhau giữa lời nói–ánh mắt đáng tin hơn mọi ấn tượng thoáng qua hay lời đồn.",
    westSource: "Francis Warner, M.D. (London, 1885)",
    westQuote: "“Chia gương mặt thành ba tầng ngang và tách nhãn cầu khỏi mí mắt, cung mày giúp quan sát mệt mỏi rõ ràng.”",
    westView: "Một bác sĩ lâm sàng thế kỷ XIX dùng đúng phép chia ba tầng ngang (tương đồng Tam Đình) để rà dấu hiệu mỏi cơ và tư thế nghỉ — không phán định mệnh.",
    action: "Thay vì kết luận từ lần gặp đầu, hãy quan sát sự nhất quán qua nhiều buổi và biết nghỉ ngơi khi cơ thể mỏi.",
  },
  {
    id: "resonance",
    short: "Thanh âm & Hòa điệu",
    eastSource: "Lễ Ký · Nhạc Ký (~TK I TCN)",
    eastQuote: "“Sáu sắc thái giọng buồn, vui, mừng, giận, kính, ái đều không phải bản tính bẩm sinh, mà do hoàn cảnh lay động.”",
    eastView: "Nối thẳng độ êm của giọng nói với sự tĩnh tại nội tâm; khẳng định khí huyết không đóng khung vĩnh viễn và có thể tự dưỡng bằng nhịp thở – tác phong.",
    westSource: "Hermann von Helmholtz (1895 · Dịch: Ellis)",
    westQuote: "“Hòa thanh là dòng âm liên tục, êm dịu; nghịch thanh là các xung âm cắt nhau thành nhịp gắt. Khàn giọng do niêm mạc thanh quản, không phải số phận.”",
    westView: "Vật lý âm học chứng minh độ vang, âm sắc và độ khàn bắt nguồn từ dao động dây thanh, cộng hưởng khoang miệng và sức khỏe sinh lý tạm thời.",
    action: "Khi cần trò chuyện căng thẳng, dừng 2 giây, thả lỏng hàm và thở đều — giọng tự ấm hơn mà không cần gồng cổ.",
  },
  {
    id: "habits",
    short: "Thói quen & Tự chủ",
    eastSource: "Đại Đái Lễ Ký · Văn Vương Quan Nhân",
    eastQuote: "“Lời nói nhỏ bé vẫn giữ trọn về lâu dài, việc làm lúc vắng người vẫn ngay ngắn như lúc đông người.”",
    eastView: "Sáu phép quan sát (Lục Trưng) ưu tiên sự chân thành trong hoàn cảnh khó khăn, sắc diện cảm xúc nhất thời và chữ tín bền bỉ hơn mọi vẻ ngoài tĩnh.",
    westSource: "Alexander Bain (London, 1859)",
    westQuote: "“Thói quen bền vững cần cả khởi đầu rõ ràng lẫn sự lặp lại đều đặn; nhân cách lớn dần qua từng lần tự chủ nhỏ.”",
    westView: "Tâm lý học hành vi thế kỷ XIX xác nhận cảm xúc có thể không lộ hết trên gương mặt tĩnh, và khí chất đổi rõ rệt khi rèn thói quen mỗi ngày.",
    action: "Chọn một lời hứa rất nhỏ sáng nay và giữ trọn đến tối — đó là nền tảng thật nhất của Tâm chuyển Tướng.",
  },
  {
    id: "inner-unity",
    short: "Nội tâm & Đồng cảm",
    eastSource: "Trang Tử · Đức Sung Phù (~TK IV TCN)",
    eastQuote: "“Khi đức hạnh lớn mạnh, hình hài bên ngoài tự nhiên lùi lại; không ai soi mình trên dòng nước chảy.”",
    eastView: "Vượt qua định kiến ngoại hình bằng sự điềm tĩnh nội tâm, coi phẩm chất sống và lòng tôn trọng con người là giá trị cao quý hơn hình thể bẩm sinh.",
    westSource: "Théodule Ribot (1897)",
    westQuote: "“Nhân cách thật có hai dấu hiệu: tính thống nhất và sự bền vững qua thời gian — không nằm ở một cơ mặt đơn lẻ.”",
    westView: "Khâu nối Lavater, Bell, Duchenne, Darwin và Bain: nhấn mạnh cái nhìn tổng thể gắn con người thật cùng năng lực đồng cảm giữa hai người.",
    action: "Trước khi phản xét ai qua vẻ ngoài, dừng ba nhịp thở để lắng nghe điều họ thực sự làm và giữ lời theo thời gian.",
  },
  {
    id: "smile-sincerity",
    short: "Ánh mắt & Tiếng cười",
    eastSource: "Mạnh Tử · Ly Lâu Thượng (~TK IV TCN)",
    eastQuote: "“Sự tôn trọng và khiêm nhường chân thật đâu thể làm giả chỉ bằng giọng nói êm tai hay nụ cười xã giao.”",
    eastView: "Nhìn ánh mắt kết hợp lắng nghe lời nói, ưu tiên tự soi lại chính mình và giữ sự linh hoạt nhân văn theo hoàn cảnh.",
    westSource: "James Sully (London, 1902)",
    westQuote: "“Không phải tiếng cười nào cũng là niềm vui — căng thẳng cao độ cũng bật ra tiếng cười thần kinh để giải tỏa.”",
    westView: "Giải thích cơ chế ánh mắt sáng khi cười qua cơ quanh mắt và tuần hoàn, vai trò phổi–cơ hoành và bản chất xã hội của nụ cười.",
    action: "Tối nay ngủ sớm hơn 20 phút và sáng mai lắng nghe cảm xúc thật sau mỗi nụ cười — bắt đầu từ sự chân thành với chính mình.",
  },
  {
    id: "demeanor-voice",
    short: "Dung mạo & Thanh khí",
    eastSource: "Luận Ngữ · Thái Bá Đệ Bát (~TK VI–V TCN)",
    eastQuote: "“Giữ dáng điệu ngay ngắn để xa thô mạn, giữ sắc diện chân chính để gần chữ tín, giữ thanh khí êm hòa để xa lời thô thiển.”",
    eastView: "Cân bằng bốn nét cung–thận–dũng–trực bằng chừng mực và rèn hơi thở qua thơ, lễ, nhạc.",
    westSource: "Edward W. Scripture (Yale, 1902)",
    westQuote: "“Lời nói điềm tĩnh giữ giai điệu trầm đều; khoảng nghỉ tự nhiên và hơi thở bụng quyết định sự sáng rõ.”",
    westView: "Đo thực nghiệm hai kiểu thở bụng–ngực, âm sắc đa tầng và ảnh hưởng của mệt mỏi tới nhịp phát âm.",
    action: "Trước cuộc trò chuyện quan trọng, dừng một nhịp thở bụng chậm và chừa khoảng lặng ngắn giữa các ý để lời nói sáng rõ.",
  },
  {
    id: "nine-demeanors-physiology",
    short: "Cửu dung & Sinh lý cảm xúc",
    eastSource: "Lễ Ký · Ngọc Tảo (Cửu dung)",
    eastQuote: "“Chân vững, tay cung kính, mắt đoan chính, miệng nghỉ êm, giọng tĩnh, đầu ngay, hơi nghiêm, đứng đĩnh, sắc trang — ở nhà ôn hòa.”",
    eastView: "Rèn tác phong theo lựa chọn tự thân và giữ sắc diện dịu trong như ngọc nhờ giấc ngủ và hơi thở đầy đặn.",
    westSource: "Angelo Mosso (Turin / London, 1896)",
    westQuote: "“Vi mạch da mặt nhạy hơn bất kỳ vùng nào khác; cảm xúc phản chiếu rõ nhất trên cả cơ mặt lẫn nhịp thở.”",
    westView: "Giải thích co mạch khi giật mình, mối liên hệ gần gũi giữa mắt và thần kinh, cùng ảnh hưởng của giấc ngủ tới hơi thở.",
    action: "Mỗi sáng thả lỏng vai 30 giây, nhìn ngang dịu nhẹ và thở chậm 3 nhịp để sắc mặt và ánh mắt phục hồi tự nhiên.",
  },
  {
    id: "attention-poise",
    short: "Định tâm & Chú ý",
    eastSource: "Quản Tử · Nội Nghiệp",
    eastQuote: "“Dáng không ngay thì đức chẳng tụ; lòng chẳng tĩnh thì tâm khó an. Nội lực vững như suối nguồn thì diện mạo tự an hòa.”",
    eastView: "Dọn bớt xao nhãng, ngồi đứng ngay ngắn để hơi thở điều hòa và giác quan cùng nét mặt dịu lại tự nhiên.",
    westSource: "Edward B. Titchener (Cornell, 1896)",
    westQuote: "“Mỗi cảm xúc đều đi kèm thay đổi đồng thời về mạch đập, nhịp thở, lưu lượng và trương lực cơ; không có khung giờ cố định cho tâm trạng.”",
    westView: "Chỉ ra ánh mắt tự hướng theo sự chú ý và mỗi người phục hồi cảm xúc với nhịp riêng, tránh gồng căng hay dán nhãn cứng.",
    action: "Khi xao nhãng, buông tay khỏi bàn phím 20 giây, giữ lưng thẳng thoải mái và đặt mắt ở một điểm tĩnh để tâm trí lắng lại.",
  },
  {
    id: "habit-temperament",
    short: "Trị khí & Thói quen",
    eastSource: "Tuân Tử · Tu Thân",
    eastQuote: "“Thói quen tích lũy bền bỉ làm nên phẩm chất; phép trị khí và dưỡng tâm giúp giữ vững vẻ điềm đạm trước biến động.”",
    eastView: "Không đánh giá con người qua một khoảnh khắc cứng nhắc; nhấn mạnh sự rèn giũa lời nói, dáng điệu và nhịp sống từng ngày.",
    westSource: "William B. Carpenter (London, 1881)",
    westQuote: "“Hình ảnh phẳng hai chiều luôn thiếu thông tin chiều sâu; trí nhớ con người giữ biểu cảm sống động hơn từng đường nét rời rạc.”",
    westView: "Phân tích rõ giới hạn của ảnh tĩnh và vai trò của thói quen lặp lại trong việc định hình biểu cảm thường nhật.",
    action: "Chọn một thói quen nhỏ (nhịp đi chậm hơn hoặc thả lỏng vai khi lắng nghe) và giữ đều trong bảy ngày liền.",
  },
  {
    id: "rest-integration",
    short: "Tâm–Thần & Quãng nghỉ",
    eastSource: "Hoài Nam Tử · Tinh Thần",
    eastQuote: "“Thân mệt không nghỉ thì quỵ, tinh thần dùng mãi không ngừng thì cạn; tâm an thì thần sắc mới sáng.”",
    eastView: "Nhắc nhở đặt giới hạn cho công việc thức khuya và sự quá tải mắt–tai để gìn giữ nguồn sinh lực cốt lõi.",
    westSource: "Charles S. Sherrington (Yale, 1906)",
    westQuote: "“Cảm xúc gắn chặt cử động cơ bắp; cả cơ tim lẫn phản xạ tư thế đều vận hành trên thế cân bằng động và cần quãng nghỉ.”",
    westView: "Giải thích quy luật giai đoạn trơ của tim (Marey) và vì sao phản xạ giữ dáng dịu nhẹ rất dễ bị ngắt khi thiếu nghỉ.",
    action: "Cứ sau 50 phút tập trung, rời mắt khỏi màn hình nhìn xa 60 giây và vươn vai thở chậm hai nhịp.",
  },
  {
    id: "harmony-feedback",
    short: "Trung–Hòa & Cảm xúc",
    eastSource: "Lễ Ký · Trung Dung",
    eastQuote: "“Trước khi khởi gọi là Trung; phát ra mà vẫn vừa vặn đúng mực mới gọi là Hòa — chưa nói vẫn toát nét đáng tin.”",
    eastView: "Không dồn nén cảm xúc cứng nhắc mà giữ chừng mực tự nhiên, nhất quán từ nơi ở một mình tới lúc giao tiếp.",
    westSource: "Wilhelm Wundt (Leipzig, 1902)",
    westQuote: "“Biểu hiện vận động đi kèm cảm xúc có thể phản hồi ngược lại làm mạnh thêm chính cảm xúc đang diễn ra.”",
    westView: "Đưa ra khung quan sát đa chiều của cảm xúc và cho thấy trạng thái cơ thể tương tác hai chiều với tâm trí.",
    action: "Trước khi phản hồi trong lúc nóng vội, dừng hai nhịp thở êm để giọng nói và cơ mặt dịu về mức hài hòa.",
  },
  {
    id: "bias-check",
    short: "Tĩnh tâm & Kiểm chứng",
    eastSource: "Lễ Ký · Đại Học",
    eastQuote: "“Biết dừng thì định, định rồi mới yên; còn tâm phân tán thì nhìn thẳng cũng chẳng thấy, nghe cũng bỏ sót.”",
    eastView: "Nhắc người quan sát giữ tâm sáng trước khi nhận xét, lấy sự nhất quán từ bên trong và đổi mới mỗi ngày làm gốc.",
    westSource: "Joseph Jastrow (Wisconsin, 1900)",
    westQuote: "“Ngộ nhận nảy sinh từ cả quan sát thiếu rõ lẫn lập luận lỗi; ánh sáng mờ làm nét chủ quan của người nhìn dễ nổi lên.”",
    westView: "Giải thích cách thói quen diễn giải sẵn có tạo ảo giác và giúp kiểm chứng các câu chuyện truyền miệng thiếu căn cứ.",
    action: "Trước khi tin bất kỳ lời nhận xét nào về ảnh chụp, dừng 10 giây kiểm tra ánh sáng, góc máy và định kiến cá nhân.",
  },
  {
    id: "vitality-baseline",
    short: "Dưỡng khí & Đường nền",
    eastSource: "Mạnh Tử · Dưỡng Khí",
    eastQuote: "“Ý chí dẫn đường cho khí, khí làm đầy cơ thể; giữ chí ngay và đừng nóng vội gượng ép như nhổ lúa kéo lên.”",
    eastView: "Xây dựng sự điềm tĩnh nội lực và bốn mầm thiện trong hành vi bền bỉ theo thời gian thay cho mẹo gồng vẻ ngoài.",
    westSource: "Hippocrates (Adams dịch, 1849)",
    westQuote: "“Tiêu chí tốt nhất là diện mạo giống chính vẻ khỏe mạnh thường ngày của người đó; xét mùa và giấc ngủ trước khi nhận xét.”",
    westView: "Gắn quan sát với bối cảnh thời tiết, nhịp thở êm ái, dáng nghỉ tự nhiên và đường nền riêng của từng cá nhân.",
    action: "Mỗi tối dành 5 phút đối chiếu hơi thở, giấc ngủ và cảm giác thư giãn vai gáy của chính mình so với hôm qua.",
  },
  {
    id: "courtesy-bias",
    short: "Lễ độ & Phản biện",
    eastSource: "Lễ Ký · Khúc Lễ Thượng",
    eastQuote: "“Giữ lòng tôn trọng làm gốc, nét mặt tĩnh như suy ngẫm, lời nói an ổn; tu thân và giữ trọn lời hứa là thiện hạnh.”",
    eastView: "Chú trọng tư thế vững vàng dễ thở, giọng đáp rõ ấm và sự nhất quán giữa lời nói với việc làm hơn dáng vẻ gượng gạo.",
    westSource: "Montaigne (Cotton dịch, 1877)",
    westQuote: "“Đừng gán định kiến qua sắc da, nốt nhỏ hay nét mặt góc cạnh; chính học vấn và tự rèn mới chuyển hóa nhân cách.”",
    westView: "Cảnh giác mọi nhận xét mượn từ lời đồn, tách biệt vẻ bề ngoài với chuỗi hành động thật và tôn trọng nét giản dị.",
    action: "Hôm nay bỏ qua một lời phán xét ngoại hình thoáng qua và ghi nhận một việc tử tế cụ thể của người quanh mình.",
  },
  {
    id: "harmony-motion",
    short: "Động thái & Tổng thể",
    eastSource: "Luận Ngữ · Hương Đảng",
    eastQuote: "“Ở gần thân quen thì dịu dàng ít phô trương; rời việc nghiêm trang thì thả lỏng mặt vui ấm, ở nhà không gồng cứng.”",
    eastView: "Biết điều tiết nhịp nói theo người nghe, ngồi ngay ngắn trước khi làm việc và buông lỏng khi nghỉ ngơi để dưỡng khí.",
    westSource: "Francis Bacon (Harvard Classics, 1909)",
    westQuote: "“Có những gương mặt xét lẻ từng nét đều chưa nổi bật nhưng nhìn tổng thể lại hài hòa; vẻ đẹp cốt ở cử động tự nhiên.”",
    westView: "Không soi rời mũi–mắt–cằm hay tin vẻ làm bộ nghiêm nghị; chỉ thói quen lặp lại đều đặn mới nuôi đổi tính nết.",
    action: "Sau khi kết thúc một buổi họp căng thẳng, đứng vươn vai thả lỏng cơ hàm 30 giây trước khi bước sang việc kế.",
  },
  {
    id: "inner-dye",
    short: "Dưỡng tâm & Nếp nghĩ",
    eastSource: "Mạnh Tử · Tận Tâm",
    eastQuote: "“Phẩm chất lắng sâu tự hiện nét mặt trong sáng, lưng vai vững; môi trường sống đổi khí chất, ăn ngủ đổi thể trạng.”",
    eastView: "Quan sát người qua cả quá trình vận động dài ngày chứ không nhìn một khung hình tĩnh, đồng thời chủ động giữ nơi ở sáng gọn.",
    westSource: "Marcus Aurelius (Long dịch, 1876)",
    westQuote: "“Tâm hồn được nhuộm màu bởi chính những suy nghĩ lặp lại hằng ngày; hãy điều tiết tâm trí trước khi mong nét mặt nghe theo.”",
    westView: "Trở về khoảng lặng nội tâm qua hai nhịp thở êm, giữ vững trước sóng ồn và xét giá trị thật xuyên qua lớp vỏ.",
    action: "Mỗi sáng mở cửa đón ánh sáng tự nhiên 5 phút và chọn một suy nghĩ xây dựng để nuôi suốt buổi đầu ngày.",
  },
  {
    id: "restraint-speech",
    short: "Điềm đạm & Tự chủ",
    eastSource: "Lễ Ký · Thiếu Nghi",
    eastQuote: "“Không suy đoán điều chưa xảy ra; vẻ đẹp của lời nói nằm ở sự điềm đạm, ngay ngắn và tôn trọng ranh giới.”",
    eastView: "Đừng tự gieo nghi kỵ bằng thái độ phòng thủ, cũng tránh soi chuyện riêng tư hay bới lại lỗi cũ khi giao tiếp.",
    westSource: "Epictetus (Long dịch, 1877)",
    westQuote: "“Có những việc nằm trong tầm chủ động của ta và có những việc không; hãy giữ im lặng lắng nghe và chỉ nói gọn điều cần thiết.”",
    westView: "Nhận diện lỗi nhỏ để lòng nhẹ nhõm, rèn thói quen qua việc đều đặn mỗi ngày và cầm sự việc bằng quai chịu được.",
    action: "Khi gặp chuyện bất ý, tách riêng một việc nằm trong tay mình rồi dành hai nhịp lắng nghe trước khi trả lời ngắn gọn.",
  },
  {
    id: "calm-delay",
    short: "Tâm thân & Khoảng lặng",
    eastSource: "Lễ Ký · Tri Y",
    eastQuote: "“Lòng thuận tâm yên thì thân tự an; tâm và thân nương tựa hai chiều, lời nói phải có thực chất và cân nhắc điểm cuối.”",
    eastView: "Giữ trọn lời hứa và phong thái đĩnh đạc là cách nuôi dưỡng song song cả nội tâm lẫn sức bền cơ thể.",
    westSource: "Seneca (Stewart dịch, 1889)",
    westQuote: "“Liều thuốc lớn nhất cho cơn giận là sự trì hoãn; hãy giữ nét mặt êm ả trước ồn ào và tự rà lại cả ngày trước giờ ngủ.”",
    westView: "Luân phiên giữa tĩnh lặng và giao tiếp lành mạnh để tìm lại sự yên ổn bên trong thay vì chạy theo biến động ngoài.",
    action: "Mỗi tối trước khi ngủ, dành hai phút rà lại một câu nói cần giữ mềm hơn và thả lỏng vai trước khi khép mắt.",
  },
  {
    id: "plain-decorum",
    short: "Giản dị & Nhịp bước",
    eastSource: "Lễ Ký · Nho Hạnh",
    eastQuote: "“Người học rộng ăn mặc giản dị hợp nơi ở; áo mũ ngay ngắn, cử động cẩn trọng, quý chữ tín hơn vàng ngọc.”",
    eastView: "Lấy lòng ôn lương làm gốc và không lặp lại lời lỡ hay truy theo tin đồn thất thiệt.",
    westSource: "Cicero (Edmonds dịch, 1892)",
    westQuote: "“Nét tự nhiên giản dị luôn tạo thiện cảm; sắc diện tươi nhờ vận động, giọng rõ không gồng và biết nhường lượt lắng nghe.”",
    westView: "Tránh lê bước nặng nề lẫn vội vã thở gấp; gọn gàng vừa đủ và chia sẻ thời lượng đối thoại công bằng.",
    action: "Hôm nay đi bộ chậm hơn một nhịp khi bước vào phòng họp và nhường trọn lượt nói cho người bên cạnh.",
  },
  {
    id: "rest-harmony",
    short: "Học nghỉ & Cử chỉ",
    eastSource: "Lễ Ký · Học Ký",
    eastQuote: "“Dẫn đường không gò ép, lắng nghe như chờ tiếng chuông ngân hết; học và rèn luôn phải đi cùng khoảng nghỉ phục hồi.”",
    eastView: "Nuôi điểm sáng, nhẹ nhàng đỡ chỗ thiếu và tôn trọng nhịp tiến bộ riêng của từng người.",
    westSource: "Quintilian (Watson dịch, 1903)",
    westQuote: "“Không điều gì chịu nổi lao động thiếu nghỉ ngơi; cử động bàn tay, dáng đứng và ánh mắt phải hài hòa tự nhiên.”",
    westView: "Giữ giới hạn cân bằng cho giờ nghỉ, tránh hấp tấp và chỉ khích lệ sự tự nguyện thay vì ép buộc.",
    action: "Sau mỗi 60 phút tập trung, đứng lên thả lỏng tay vai 2 phút và thở đều trước khi quay lại công việc.",
  },
  {
    id: "long-habit",
    short: "Dài hạn & Trung dung",
    eastSource: "Luận Ngữ · Vi Chính",
    eastQuote: "“Nhìn việc đang làm, dõi đường đã đi, xem điều họ thấy an lòng; giữ sắc mặt ôn hòa là việc khó nhất.”",
    eastView: "Làm trước nói sau, biết nói biết — chưa biết nhận chưa biết, và giữ chữ tín như chốt càng xe.",
    westSource: "Aristotle (Peters dịch, 1898)",
    westQuote: "“Một cánh én chưa làm nên mùa xuân; con người trở nên ngay thẳng nhờ lặp lại việc ngay thẳng đúng lúc, đúng cách.”",
    westView: "Chọn điểm trung dung vững vàng giữa hai cực và giữ tâm lắng dịu trước khi bắt tay hành động.",
    action: "Ghi nhớ một lần quan sát tích cực của cùng một người qua ít nhất ba buổi khác nhau thay vì đánh giá vội.",
  },
  {
    id: "morning-relax",
    short: "Khí sớm & Thư giãn",
    eastSource: "Mạnh Tử · Cáo Tử",
    eastQuote: "“Khí sắc buổi sớm nương vào giấc nghỉ đêm; một ngày phơi nắng mười ngày lạnh buốt thì khó bén rễ.”",
    eastView: "Đặt sự suy ngẫm tỉnh táo lên trước kích thích bên ngoài và thu lại tâm trí đang tán loạn.",
    westSource: "William James (1900)",
    westQuote: "“Thói quen thư giãn tâm trí và cơ bắp giúp tan căng quá mức; hãy giữ sức bền ý chí bằng bài luyện nhỏ mỗi ngày.”",
    westView: "Ngồi mở nhẹ, nhìn quanh cởi mở và bắt đầu sự thiện cảm từ một cử chỉ tử tế cụ thể.",
    action: "Buổi sáng vừa thức dậy, mở vai thả lỏng cơ hàm và uống một ly nước ấm trước khi chạm vào điện thoại.",
  },
  {
    id: "scatter-joy",
    short: "Tự soi & Gieo vui",
    eastSource: "Luận Ngữ · Học Nhi",
    eastQuote: "“Lời khéo vẻ mặt làm bộ hiếm lòng chân thành; mỗi ngày ba lần tự soi và giữ năm đức ôn–lương–cung–kiệm–nhượng.”",
    eastView: "Không nóng lòng đòi người hiểu mình ngay; chỉ lo mình nhìn vội và thiếu kiên nhẫn với người quanh mình.",
    westSource: "Emerson (1908)",
    westQuote: "“Không gì làm sáng khí sắc, dáng vẻ và cử chỉ bằng ước muốn chân thành gieo niềm vui thay vì nỗi đau quanh mình.”",
    westView: "Làm chủ trọn lời nói, giữ nét điềm tĩnh như sức mạnh đang nghỉ và nuôi dưỡng gương mặt sáng từ học hỏi.",
    action: "Trước khi đi ngủ hôm nay, chọn một câu động viên chân thành để dành cho người thân hoặc đồng nghiệp vào sáng mai.",
  },
  {
    id: "pause-anger-mirror",
    short: "Cửu Tư & Dịu nộ",
    eastSource: "Luận Ngữ · Quý Thị",
    eastQuote: "“Sắc mặt hướng ấm, dáng hướng cung, chưa rõ thì hỏi, lúc giận nghĩ đến hậu quả.”",
    eastView: "Quan sát ba điều tránh sai khi nói chuyện: không nói chen, không giấu ý cần nói và luôn để tâm sắc mặt người nghe.",
    westSource: "Plutarch (1874)",
    westQuote: "“Khi thấy cơn nóng dâng lên, hạ thấp giọng nói, làm dịu ánh mắt và đừng từ chối người cầm gương chỉ giúp mình.”",
    westView: "Rèn từng bước nhỏ nhiều ngày liền để lời nói hòa nhã và tránh thổi phồng nỗi lo vô căn cứ.",
    action: "Khi gặp chuyện dễ cáu hôm nay, hạ tông giọng xuống một nhịp và thở chậm 3 giây trước khi đáp lại.",
  },
  {
    id: "habit-composure",
    short: "Sát ngôn & Nếp sống",
    eastSource: "Luận Ngữ · Nhan Uyên",
    eastQuote: "“Người thực sự đạt luôn thẳng thắn, trọng điều đúng, tinh ý nghe lời và nhìn sắc mặt để khiêm nhường.”",
    eastView: "Giữ bốn cửa ngõ nhìn–nghe–nói–làm và gốc yêu người, hiểu người qua thời gian dài thay vì vẻ ngoài nhất thời.",
    westSource: "John Locke (1889)",
    westQuote: "“Phong thái nằm ở sự hài hòa tự nhiên của lời nói, ánh mắt, cử động và tư thế tùy đúng người, đúng hoàn cảnh.”",
    westView: "Khí trời thoáng, vận động đều, giấc ngủ sâu và giọng nói dịu lúc thức dậy là bốn nền dựng nên sắc diện sáng.",
    action: "Sáng mai mở cửa đón ánh sáng tự nhiên 5 phút và giữ giọng nói nhẹ nhàng khi trò chuyện câu đầu tiên.",
  },
  {
    id: "halo-verify",
    short: "Kiểm chứng & Giải ảo",
    eastSource: "Luận Ngữ · Vệ Linh Công",
    eastQuote: "“Đám đông cùng chê cũng phải tự xét lại; đám đông cùng khen cũng phải tự xét lại — khen ai phải có thử nghiệm thật.”",
    eastView: "Không đề cao ai chỉ nhờ lời khéo, không gạt bỏ lẽ phải vì địa vị người nói và tự soi mình trước tiên.",
    westSource: "Blaise Pascal (1888)",
    westQuote: "“Ánh sáng gắt, tiếng ồn hay góc quá gần đều làm lệch cảm quan; trí tưởng tượng dễ gắn hào quang địa vị lên nét mặt.”",
    westView: "Phẩm giá con người nằm ở tư duy điều tiết, lời nói thật không khoe mẽ và lòng nhân hậu vượt quy tắc khô cứng.",
    action: "Trước khi tin một nhận xét lan truyền về ai, tự hỏi mình đã có đủ hai lần quan sát thực tế chưa.",
  },
  {
    id: "still-behavior",
    short: "Thần toàn & Bản lĩnh",
    eastSource: "Trang Tử · Đạt Sinh",
    eastQuote: "“Càng quá coi trọng được mất bên ngoài thì bên trong càng vụng; tĩnh tại như gà gỗ thì tinh thần vẹn toàn.”",
    eastView: "Gom trọn sự chú tâm vào việc đang làm, buông bớt nỗi lo khen chê để cơ thể và giọng nói thả lỏng tự nhiên.",
    westSource: "Samuel Smiles (1872)",
    westQuote: "“Hành vi đẹp quý hơn mọi đường nét hình thức tĩnh; nó đem lại niềm vui sâu hơn cả tượng và tranh.”",
    westView: "Tính cách chuyển hóa mỗi ngày nhờ tự chủ, thiện chí chủ động và thói quen hoãn cơn nóng lại tới hôm sau.",
    action: "Thả lỏng vai và cơ hàm trước một việc quan trọng hôm nay — giảm bận tâm người khác nhìn mình ra sao.",
  },
  {
    id: "calm-simple",
    short: "Hơi mềm & Giản dị",
    eastSource: "Đạo Đức Kinh · Vương Bật",
    eastQuote: "“Gom hơi thở mềm mại như trẻ sơ sinh; tự hiểu mình sáng rõ hơn người mải xét người khác.”",
    eastView: "Giữ khoảng tĩnh sâu, nói gọn thuận tự nhiên và chọn lời trung thực mộc mạc thay cho phô diễn bóng bẩy.",
    westSource: "Henry David Thoreau (1882)",
    westQuote: "“Buổi sáng thật sự bắt đầu khi tâm trí thức tỉnh; càng giản lược đời sống, mọi quy luật càng sáng rõ.”",
    westView: "Chọn giản dị, chủ tâm và dành khoảng lặng một mình như người bạn hiền giúp cơ mặt thư giãn sâu.",
    action: "Tắt bớt màn hình 10 phút tối nay, ngồi yên thả lỏng vai cổ và thở đều 6 nhịp chậm trước khi đi ngủ.",
  },
  {
    id: "decorum-joy",
    short: "Dung chỉ & Chừng mực",
    eastSource: "Cổ Văn Hiếu Kinh",
    eastQuote: "“Dáng đi đứng khoan thai, tiến lui chừng mực; lời nói chọn lọc đi khắp nơi không để lại lỗi miệng.”",
    eastView: "Trân quý thân thể sinh khí, giữ cảm xúc chân thật đúng lúc đúng cảnh và rèn mình bền bỉ từ bên trong.",
    westSource: "Sir John Lubbock (1895–1896)",
    westQuote: "“Tự chủ lúc đầu khó nhưng càng rèn càng nhẹ nhàng; lao động chỉ thật sự đem niềm vui khi giữ chừng mực.”",
    westView: "Tránh lời nóng nảy làm u ám cả ngày, không phóng đại lo âu và chừa thời gian cho giấc ngủ hồi phục.",
    action: "Sáng mai mở lời dịu dàng hơn một nhịp và đặt giờ nghỉ ngắn 5 phút sau mỗi quãng tập trung dài.",
  },
  {
    id: "vitality-calm",
    short: "Giữ sức & Bình tĩnh",
    eastSource: "Trang Tử · Dưỡng Sinh Chủ",
    eastQuote: "“Nương theo mạch tự nhiên không gồng ép; xong việc lau gọn lưỡi dao cất đi để tinh thần còn khoảng thở.”",
    eastView: "Lấy điều độ làm trục giữ sinh khí, gặp việc khó giữ tỉnh táo nhẹ tay và an nhiên theo thời thế.",
    westSource: "Sir William Osler (1906)",
    westQuote: "“Điềm tĩnh nghĩa là đầu óc sáng rõ giữa cơn bão; bước đầu tiên là giữ hệ thần kinh trong tay mình.”",
    westView: "Sự điềm nhiên rèn được qua thực hành, bớt đòi hỏi hoàn hảo quá mức nơi người quanh ta và giữ yên giữa chốn ồn.",
    action: "Cuối buổi chiều hôm nay, khép màn hình 5 phút và thở chậm đều để cất gọn mối bận tâm sau giờ làm.",
  },
  {
    id: "habit-daily",
    short: "Tự rà & Từng bước",
    eastSource: "Tuân Tử · Khuyến Học",
    eastQuote: "“Học thật thấm vào lòng, hiện ra ở dáng đứng và động tĩnh; khắc đều không bỏ thì đá cứng cũng thành hình.”",
    eastView: "Mỗi ngày tự xét mình một chút, dùng tâm chuyên nhất và giảm phân tán khi nhìn nghe người đối diện.",
    westSource: "Benjamin Franklin (1859)",
    westQuote: "“Đừng ôm tất cả cùng lúc: tập trung sửa đúng một thói quen mỗi tuần cho tới khi thành nếp nhẹ nhàng.”",
    westView: "Điều độ giữ đầu óc mát sáng, tiết lời tránh chuyện phiếm, gọn gàng thân – phục và bình thản trước chuyện vặt.",
    action: "Chọn duy nhất một thói quen nhỏ (ngủ sớm 15 phút hoặc bớt chen lời) để theo dõi đều suốt 7 ngày tới.",
  },
  {
    id: "three-guards",
    short: "Ba giữ & Cảm thông",
    eastSource: "Lễ Ký · Biểu Ký",
    eastQuote: "“Không thất lễ bước chân, không thất sắc gương mặt, không thất ngôn lời nói; lòng thật đi cùng lời dịu dàng.”",
    eastView: "Giữ nhịp trang kính để sức bền tăng dần, quý chữ tín và cân bằng giữa sự chân thành với cách diễn đạt khéo.",
    westSource: "Adam Smith (1853)",
    westQuote: "“Tự chủ không chỉ là đức tính lớn mà còn làm bừng sáng mọi phẩm chất khác; hãy soi mình bằng gương công bằng.”",
    westView: "Điều tiết cảm xúc ở mức hài hòa dễ đồng cảm, làm chủ nỗi sợ – cơn giận và quan tâm người khác bớt thiên vị.",
    action: "Trước khi phản hồi lời trái ý hôm nay, thử nhìn lại tình huống như một người đứng ngoài công bằng.",
  },
  {
    id: "anti-first-impression",
    short: "Vượt ấn tượng đầu",
    eastSource: "Luận Ngữ · Hiến Vấn",
    eastQuote: "“Người nói khéo chưa chắc có đức; không đoán trước gian dối hay phỏng đoán sự thất tín khi chưa kiểm chứng.”",
    eastView: "Giữ lời đi đôi việc làm, rèn vì sự an ổn của mình và đừng lo người chưa hiểu mình hơn việc tự bồi lực.",
    westSource: "Baltasar Gracián (1892)",
    westQuote: "“Suối vẩn đục không trong nhờ khuấy thêm mà nhờ để yên lắng xuống; đừng khóa chặt tâm trí vào ấn tượng đầu.”",
    westView: "Luôn có dịp nói thêm nhưng không bao giờ rút lại được lời đã buông; giữ trung dung và buông chuyện thừa.",
    action: "Mỗi khi nảy ra phán đoán nhanh về một ai đó từ ảnh tĩnh, dừng lại nhắc mình cần quan sát thêm thời gian.",
  },
  {
    id: "clear-voice-no-rumor",
    short: "Lời sáng rõ & Ngừng tin đồn",
    eastSource: "Luận Ngữ · Dương Hóa",
    eastQuote: "“Tập quán lâu ngày tạo nên khác biệt hơn bẩm sinh; nghe đầu đường rồi vội kể cuối phố là đánh rơi phẩm chất.”",
    eastView: "Không tin vẻ mặt dữ dằn tạo ra cho người khác sợ, đề cao năm nết cung–khoan–tín–mẫn–huệ và giữ lời sạch sáng.",
    westSource: "Aristotle · Tu Từ & Thanh Âm (1857)",
    westQuote: "“Vẻ đẹp đầu tiên của lời nói là sáng rõ, đúng mực mà không khoa trương; tin cậy mọc từ nhân cách thật.”",
    westView: "Quan sát giọng nói qua ba trục âm lượng, độ hài hòa âm sắc và nhịp điệu; giữ lòng phẳng trước cảm xúc nhất thời.",
    action: "Khi nghe một nhận xét chưa kiểm chứng, giữ chậm một nhịp thay vì vội kể lại và nói ý chính ngắn gọn dễ hiểu.",
  },
  {
    id: "listening-inner-joy",
    short: "Lắng nghe & An vui",
    eastSource: "Trang Tử · Nhân Gian Thế",
    eastQuote: "“Đừng nghe bằng tai suông mà nghe bằng tâm lặng yên; truyền đúng sự thật thường ngày, chớ truyền lời phóng đại.”",
    eastView: "Dọn bớt tiếng ồn trong lòng để thấy sáng rõ hơn; hai bên cùng bực tức càng dễ buông lời làm tổn thương nhau.",
    westSource: "Baruch Spinoza · Ethics (1901)",
    westQuote: "“An vui không phải phần thưởng ở xa mà nằm ngay trong cách sống đẹp; hiểu rõ cảm xúc sẽ làm dịu dần sức ép.”",
    westView: "Hóa giải thù hận bằng sự công bằng dịu dàng, không nuôi nỗi sợ mơ hồ và chọn sống tỉnh táo ngay trong hôm nay.",
    action: "Trong cuộc trò chuyện kế tiếp, nghe hết trọn câu của người kia rồi mới trả lời đúng mức, không thêm bớt kịch tính.",
  },
  {
    id: "gentle-firm-voice",
    short: "Ôn hòa & Âm điệu",
    eastSource: "Luận Ngữ · Thuật Nhi",
    eastQuote: "“Ôn hòa mà nghiêm cẩn, chững chạc mà không dữ, cung kính mà thư thái; nghe ai hát hay mời hát lại rồi mới hòa giọng.”",
    eastView: "Giữ dáng vẻ ngay ngắn dịu nhẹ lúc nghỉ ngơi, đi cùng ba người ắt có thầy và tôn trọng nhịp người khác trước khi đáp.",
    westSource: "La Rochefoucauld (1896)",
    westQuote: "“Âm điệu, ánh mắt và thần thái mang sức biểu đạt ngang câu chữ; hùng biện thật là nói đủ điều cần nói và dừng đúng lúc.”",
    westView: "Vẻ khoan thai nối liền sự tỉnh táo bên trong; giữ tôn trọng giọng quê hương và không dùng ngữ âm để chấm điểm nhân cách.",
    action: "Trong một cuộc gọi hôm nay, nghe trọn câu rồi nghỉ 1 nhịp êm trước khi trả lời ngắn gọn rõ ràng.",
  },
  {
    id: "hear-watch-modesty",
    short: "Nghe lời xem việc",
    eastSource: "Luận Ngữ · Công Dã Tràng",
    eastQuote: "“Trước kia nghe lời thì tin việc làm; nay nghe lời và dõi theo việc làm qua thời gian; tránh khéo miệng sắc mặt giả vờ.”",
    eastView: "Không ôm oán cũ để lòng nhẹ nhõm, vui vẻ nhận rõ giới hạn hiểu biết và khiêm tốn hỏi han khi chưa tường tận.",
    westSource: "La Bruyère (1885)",
    westQuote: "“Khiêm tốn với thực lực như bóng đổ làm nổi bức tranh; chuyện lớn chỉ cần kể giản dị, càng lên gân càng hỏng.”",
    westView: "Đừng tin danh tiếng nhìn từ xa hay giả giọng người khác; hỏi thăm tâm trạng–sức khỏe chân thành trước khi đánh giá.",
    action: "Khi nghe ai hứa hẹn điều lớn, giữ thiện chí nhưng bình tĩnh ghi nhận bằng kết quả cụ thể qua từng tuần.",
  },
  {
    id: "slow-word-years",
    short: "Trung thứ & Năm tháng",
    eastSource: "Luận Ngữ · Lý Nhân",
    eastQuote: "“Chậm rãi cẩn trọng trong lời nói, nhanh nhẹn thực chất trong việc làm; giữ chừng mực tiết chế hiếm khi lầm lỡ.”",
    eastView: "Đặt lòng thành và sự đặt mình vào vị trí người khác làm gốc; thấy hay học theo, thấy chưa hay lặng lẽ tự soi mình.",
    westSource: "William Hazlitt (1910)",
    westQuote: "“Không có công thức cứng nhắc nào cho biểu cảm; diện mạo là dấu tích lắng đọng qua cả hành trình sống.”",
    westView: "Khi còn nghi ngại hãy kiểm lại ấn tượng đầu và đừng vội đọc sai sự im lặng khi chưa hiểu hết bối cảnh phía sau.",
    action: "Trước khi đi ngủ hôm nay, chọn một câu nói cẩn trọng hơn và một việc nhỏ làm ngay trong sáng mai.",
  },
  {
    id: "plain-sincerity-harmony",
    short: "Nền mộc & Chân thành",
    eastSource: "Luận Ngữ · Bát Dật",
    eastQuote: "“Vẽ hoa sau nền trắng; vui không buông thả, buồn không gục ngã; khởi âm tụ lại, thuần hòa, sáng rõ rồi nối liền.”",
    eastView: "Giản dị chân thành thắng vẻ xa hoa; vào việc mới chịu hỏi kỹ, việc đã qua biết buông cho nhẹ lòng.",
    westSource: "Samuel Johnson (1903 · bản quyền 1901)",
    westQuote: "“Điều gì còn thiếu ở sự khéo léo sẽ được bù đắp bằng lòng chân thành; đặt mình vào hoàn cảnh người khác sinh đồng cảm.”",
    westView: "Giữ bình tĩnh trước khen chê ồn ào và đặt sự thật, tri thức đáng tin cao hơn lời đồn.",
    action: "Hôm nay khép lại một chuyện cũ đã xong và trò chuyện với người bên cạnh bằng lời mộc mạc thật lòng.",
  },
  {
    id: "read-critical-warmth",
    short: "Phản biện & Ấm áp",
    eastSource: "Mạnh Tử · Tận Tâm Hạ",
    eastQuote: "“Tin hết sách cổ chẳng bằng tự quan sát; lời gần gũi mà ý sâu xa; chớ bỏ mặc ruộng mình đi chê ruộng người.”",
    eastView: "Đầy đặn bên trong là đẹp, giản lược ham muốn thừa giúp tâm nhẹ và nét mặt dịu sáng.",
    westSource: "Charles Lamb (1869)",
    westQuote: "“Ngọn lửa sáng, gian phòng sạch gọn và ánh nhìn quen thuộc ấm áp đem lại sự yên tâm trong tình bạn.”",
    westView: "Giọng điệu khiêm nhường và thái độ đón nhận hiền hòa làm người đối diện tự nhiên thấy thoải mái.",
    action: "Dọn gọn góc ngồi 10 phút tối nay rồi tắt bớt nguồn tin ồn ào trước giờ đi ngủ.",
  },
  {
    id: "harmony-steady-joy",
    short: "Văn chất & Niềm vui",
    eastSource: "Luận Ngữ · Ung Dã",
    eastQuote: "“Chất thắng văn thì thô, văn thắng chất thì hào nhoáng; văn chất bân bân hài hòa, không trút giận sang người khác.”",
    eastView: "Giữ lòng hiền bền qua nhiều tháng, linh hoạt như dòng nước và điềm tĩnh vững vàng như ngọn núi.",
    westSource: "The Spectator (1894)",
    westQuote: "“Niềm vui điềm tĩnh là thói quen của tâm trí; nghe không nhằm hại và nói không nhằm lừa.”",
    westView: "Thói quen tốt ban đầu là bài rèn nhưng lâu dần hóa bản tính thứ hai và trở thành niềm vui tự nhiên.",
    action: "Mỗi khi thấy bực nhẹ hôm nay, dừng 3 hơi thở để cơn nóng không chuyển sang người kế tiếp.",
  },
  {
    id: "no-prejudice-living-tree",
    short: "Bớt định kiến & Cây sống",
    eastSource: "Luận Ngữ · Tử Hãn",
    eastQuote: "“Bốn điều cần tránh: không suy đoán, không áp đặt, không cố chấp, không vị kỷ; qua mùa lạnh mới biết cây bền.”",
    eastView: "Bồi đắp từng giỏ đất nhỏ, sáng suốt bớt hoang mang và biết uyển chuyển hợp hoàn cảnh thực tế.",
    westSource: "John Stuart Mill (1867)",
    westQuote: "“Bản tính con người không phải cỗ máy đúc khuôn mà là cái cây lớn lên tự nhiên từ nội lực riêng.”",
    westView: "Thói quen xã hội dễ bị nhầm là bản chất bẩm sinh; năng lượng mạnh đi cùng tự chủ sinh nhiều điều lành.",
    action: "Gỡ một nhận xét vội về ngoại hình ai đó hôm nay và thay bằng một câu hỏi tìm hiểu hoàn cảnh thật.",
  },
  {
    id: "humble-truth-journey",
    short: "Chân chất & Hành trình",
    eastSource: "Luận Ngữ · Tử Lộ",
    eastQuote: "“Bản thân ngay thẳng thì chẳng cần ra lệnh; hòa hợp không rập khuôn; vững chãi mộc mạc gần với lòng nhân.”",
    eastView: "Không nóng vội muốn nhanh, giữ gọn gàng từ lúc ở một mình và tự tin bình thản không kiêu ngạo.",
    westSource: "Robert Louis Stevenson (1881)",
    westQuote: "“Lên đường với hy vọng đẹp hơn chạm đích; những che giấu nặng nề đôi khi nằm ngay trong sự im lặng.”",
    westView: "Ánh nhìn, cử chỉ và sắc mặt phản ánh cảm xúc tức thời — nói thật rõ ràng đúng lúc giúp hóa giải hiểu lầm.",
    action: "Chọn một điều nhỏ còn để ngỏ và trao đổi thật lòng, chậm rãi rõ chữ trong ngày hôm nay.",
  },
  {
    id: "tu-truong-chesterton",
    short: "Ba sắc thái & Mắt mới",
    eastSource: "Luận Ngữ · Tử Trương",
    eastQuote: "“Nhìn xa trang nghiêm, lại gần ấm áp, nghe lời rành mạch; mỗi ngày hiểu thêm, mỗi tháng giữ vững điều đã học.”",
    eastView: "Nét đẹp nằm ở ba sắc thái hòa hợp và thái độ cầu tiến bền bỉ, không nằm ở việc gồng mặt lạnh suốt buổi.",
    westSource: "G. K. Chesterton (1909)",
    westQuote: "“Càng nhìn mãi một điều theo thói quen, ta lại càng khó nhìn thấy thật chất của nó.”",
    westView: "Hãy tập cho đôi mắt tỉnh táo để nhìn ra điều rõ ràng mà ai cũng lướt qua, tránh đóng nhãn sẵn lên người đối diện.",
    action: "Sáng nay hãy chậm lại mười giây quan sát thật kỹ nét mệt hay vui của một người thân trước khi hỏi han.",
  },
  {
    id: "tien-tien-hume",
    short: "Vừa phải & Điềm tĩnh",
    eastSource: "Luận Ngữ · Tiên Tiến",
    eastQuote: "“Vượt quá mức cũng lệch lạc chẳng khác gì làm chưa tới; nghe lời chắc nịch đừng vội tin ngay.”",
    eastView: "Mỗi người sáng ở đúng sở trường riêng; nói quá gấp hay quá rụt rè đều lệch nhịp, cần dõi hành động nhất quán.",
    westSource: "David Hume (1889)",
    westQuote: "“Tính khí mát dịu và điềm tĩnh vẫn đáng mong hơn cơn phấn khích thất thường kéo dài.”",
    westView: "Giữ vài khoảng nghỉ bình thường trong ngày để nỗi buồn hay cơn giận không chiếm trọn sắc mặt và ánh nhìn.",
    action: "Nhận ra một phản ứng đang quá vội hôm nay và lùi lại một nhịp thở chậm trước khi trả lời.",
  },
  {
    id: "vi-tu-chesterfield",
    short: "Đứng nghe & Nói êm",
    eastSource: "Luận Ngữ · Vi Tử",
    eastQuote: "“Chuyện đã qua chẳng thể trách mãi, ngày sắp tới vẫn còn cơ hội đổi thay; chắp tay đứng ngay ngắn lắng nghe.”",
    eastView: "Không thu mình cay đắng khi bị hiểu lầm; tư thế đứng vững, không chen ngang nói thay trăm lời chào hoa mỹ.",
    westSource: "Lord Chesterfield (1901)",
    westQuote: "“Giọng nói hài hòa, nét mặt cởi mở tự nhiên; làm nhanh việc cần làm nhưng chớ cuống quýt làm hỏng.”",
    westView: "Kiên nhẫn lắng nghe và biết từ chối nhẹ nhàng bằng ánh mắt tôn trọng giúp giữ trọn ranh giới mà vẫn ấm áp.",
    action: "Trong cuộc trao đổi kế tiếp, hãy giữ vai thả lỏng, không ngắt lời và thu gọn giọng êm ở cuối mỗi câu.",
  },
  {
    id: "nghieu-viet-ruskin",
    short: "Hiểu lời & Nghe kỹ",
    eastSource: "Luận Ngữ · Nghiêu Viết (20/20)",
    eastQuote: "“Thanh thản mà không kiêu căng, chững chạc mà không dữ tợn; chưa hiểu lời nói thì chưa đủ để hiểu con người.”",
    eastView: "Khép trọn 20 thiên Luận Ngữ ở chữ công bằng, giữ tín và thế cân bằng giữa ấm áp với bản lĩnh vững vàng.",
    westSource: "John Ruskin (1909)",
    westQuote: "“Muốn hiểu đúng phải đọc và nghe kỹ từng âm tiết; mọi việc làm trung thực đều là tác phẩm thật sự.”",
    westView: "Không cần từ ngữ cầu kỳ — phát âm rành mạch, lắng nghe kỹ và làm sạch phần việc trước mắt tạo nên uy tín bền.",
    action: "Trước khi kết luận ý người đối diện hôm nay, hãy nhắc lại một câu để chắc mình đã nghe đúng.",
  },
  {
    id: "ly-lau-ha-dewey",
    short: "Gốc vững & Xét chứng",
    eastSource: "Mạnh Tử · Ly Lâu Hạ",
    eastQuote: "“Suối có nguồn chảy mãi không cạn; tiếng vang vượt thực chất là điều đáng hổ thẹn; gặp điều trái ý hãy quay lại tự soi mình.”",
    eastView: "Giữ lòng nhân và sự tôn trọng ngay trong tâm trí, bồi đắp điều dài hạn thay vì bực dọc chuyện vặt buổi sáng.",
    westSource: "John Dewey (1910)",
    westQuote: "“Định kiến thực chất là kết luận trước khi khảo sát bằng chứng; khiêm tốn cởi mở quý hơn lặp lại khẩu hiệu sáo rỗng.”",
    westView: "Rèn thói quen gác lại kết luận đầu tiên để tìm hiểu thêm bối cảnh và giữ óc tò mò thiện chí khi nhìn người.",
    action: "Khi vừa thoáng nảy ra một nhận xét vội về ai đó hôm nay, tạm dừng một nhịp để tự hỏi thêm một bằng chứng thực tế.",
  },
  {
    id: "thu-thuy-holmes",
    short: "Góc nhìn & Lắng nghe",
    eastSource: "Trang Tử · Thu Thủy",
    eastQuote: "“Ếch ngồi đáy giếng chẳng thể bàn về biển rộng; ngựa hay chạy xa nhưng bắt chuột chẳng bằng mèo rừng — mỗi người một sở trường.”",
    eastView: "Hiểu điều mình biết luôn ít hơn điều chưa biết; đừng gồng ép làm mất nét tự nhiên mà hãy giữ sự thung dung.",
    westSource: "Oliver Wendell Holmes (1889)",
    westQuote: "“Trong mắt mỗi người luôn có ba phiên bản của cùng một con người; sự tử tế và lịch thiệp làm cuộc sống đẹp đẽ.”",
    westView: "Tránh tranh luận dài dòng khi khác gốc quan điểm; giá trị cuộc gặp đến từ người lắng nghe linh hoạt và chân thành.",
    action: "Ghi nhớ một nét riêng tốt đẹp của người khác biệt với mình hôm nay thay vì đem so cùng một thước đo.",
  },
  {
    id: "cao-tu-ha-xenophon",
    short: "Gốc rễ & Ánh mắt",
    eastSource: "Mạnh Tử · Cáo Tử Hạ",
    eastQuote: "“Không đo nền gốc mà chỉ so đầu ngọn thì mẩu gỗ một tấc cũng cao hơn lầu; điều nghĩ sâu trong lòng hiện dần ra sắc mặt và tiếng nói.”",
    eastView: "Giữ bước đi chậm rãi tôn trọng, nhiều con đường khác nhau cùng hướng thiện và giữ sự tỉnh táo lúc bình yên.",
    westSource: "Xenophon (1899)",
    westQuote: "“Ánh mắt phản chiếu nét thân thiện hay xa cách của tâm trí; hãy tự quán sát mình trước khi vội nhận xét người khác.”",
    westView: "Cử chỉ động khi đứng hay bước đi nói nhiều hơn nét tĩnh; lối sống giản dị giữ ánh nhìn nhẹ nhàng, tự chủ.",
    action: "Trước khi nhận xét một biểu hiện bề ngoài hôm nay, tự hỏi nền gốc giấc ngủ và bối cảnh đang diễn ra.",
  },
  {
    id: "tieu-dao-du-kempis",
    short: "Nội lực & Bình an",
    eastSource: "Trang Tử · Tiêu Dao Du",
    eastQuote: "“Nước tích không sâu chẳng chở nổi thuyền lớn; danh chỉ là phần khách của thực; tinh thần lắng tụ thì không dễ lay động.”",
    eastView: "Phân rõ nội lực bên trong với khen chê bên ngoài; đổi cách đặt chỗ phù hợp giúp mỗi nét riêng đều tỏa giá trị.",
    westSource: "Thomas à Kempis (1884)",
    westQuote: "“Đừng bận tâm ai nói câu ấy, hãy chú ý điều được nói có thật đúng không; tự giữ mình trong bình an trước khi giúp người.”",
    westView: "Khiêm nhường hiểu mình, giữ ý định giản dị và lương tâm ngay thẳng là nền bền nhất của khí sắc yên ổn.",
    action: "Dành 3 phút yên lặng ổn định nhịp thở của chính mình trước khi bước vào một cuộc trò chuyện quan trọng.",
  },
  {
    id: "cong-ton-suu-ha-kropotkin",
    short: "Nhân hòa & Tương trợ",
    eastSource: "Mạnh Tử · Công Tôn Sửu Hạ",
    eastQuote: "“Thiên thời không bằng địa lợi, địa lợi không bằng nhân hòa; sai sót của người ngay thẳng rõ như nhật thực, lúc sửa ai cũng ngước nhìn.”",
    eastView: "Giữ cân bằng ba thước đo vai trò–tuổi tác–đức hạnh; thấy nét mặt thoáng trầm thì hỏi rõ bối cảnh chứ đừng đoán.",
    westSource: "Peter Kropotkin (1902)",
    westQuote: "“Tương trợ cũng là quy luật bền bỉ ngang với cạnh tranh; sự sẻ chia hiện sáng từ từng ổ bánh nhỏ gửi cho hàng xóm.”",
    westView: "Mạng lưới hợp tác và lòng trắc ẩn tự nhiên giúp cộng đồng giảm phòng thủ, khiến nét mặt người với người ấm áp hơn.",
    action: "Khi thấy ai đó có vẻ mệt hay căng mặt hôm nay, hỏi một câu nhẹ nhàng xem có thể san sẻ việc nhỏ nào không.",
  },
  {
    id: "te-vat-luan-boethius",
    short: "Thành kiến & Mắt nhìn",
    eastSource: "Trang Tử · Tề Vật Luận",
    eastQuote: "“Cứ lấy định kiến sẵn có làm thầy thì ai chẳng có một định kiến; trí lớn khoan thai, trí nhỏ hay soi mói chuyện vụn.”",
    eastView: "Dung hòa hai góc nhìn khác nhau trong thế cân bằng tự nhiên, chấp nhận con người đổi thay qua từng chặng đường.",
    westSource: "Boethius (1897)",
    westQuote: "“Điều khiến một vẻ ngoài có vẻ lộng lẫy lắm khi nằm ở giới hạn của đôi mắt nhìn; làm chủ mình là thứ may rủi chẳng lấy đi được.”",
    westView: "Lau sạch lớp sương lo âu để ánh mắt sáng lại; việc ngay thẳng tự mang sẵn phần thưởng bình an bền bỉ.",
    action: "Hôm nay thử đặt lại một góc nhìn cố định thành hai chiều mở, nhớ rằng mọi người đều đang lớn dần theo thời gian.",
  },
  {
    id: "dang-van-cong-thuong-wagner",
    short: "Chân thực & Giản dị",
    eastSource: "Mạnh Tử · Đằng Văn Công Thượng",
    eastQuote: "“Muôn vật vốn không đồng đều — đó là lẽ tự nhiên; vệt mồ hôi ấy chẳng làm ra để cho người xem, tự lòng chiếu thẳng lên nét mặt.”",
    eastView: "Người chịu bắt tay làm đều tiến bộ; nền sinh hoạt ổn định giữ lòng bình tĩnh mà chẳng cần gồng diễn.",
    westSource: "Charles Wagner (1901)",
    westQuote: "“Thế giới ngày càng rối rắm nhưng chẳng làm người ta vui hơn; đừng lẫn vẻ đẹp thật với thứ chỉ mượn cái tên hào nhoáng.”",
    westView: "Bớt phức tạp thừa, giữ lời nói chân thành và sống đúng nhịp tự nhiên giúp ánh nhìn nhẹ nhõm, đáng tin.",
    action: "Hôm nay bỏ bớt một áp lực hình thức không cần thiết để giữ trọn sự nghỉ ngơi và nét chân thành.",
  },
  {
    id: "le-van-palmer",
    short: "Thất tình & Ngôn từ",
    eastSource: "Lễ Ký · Lễ Vận",
    eastQuote: "“Vui, giận, buồn, sợ, yêu, ghét, muốn — bảy cảm xúc chẳng cần học ai cũng có; điều tốt xấu ở trong lòng chứ chẳng lộ hết lên sắc mặt.”",
    eastView: "Rèn nếp sống bền như men ủ chín; không võ đoán lòng người từ một ánh nhìn thoáng qua.",
    westSource: "George H. Palmer (1897)",
    westQuote: "“Ta nói gấp trăm lần ta viết; mỗi câu nói ra đều thực sự liên quan tới hai con người — người nói và người nghe.”",
    westView: "Chăm chút lời nói hằng ngày, gọi đúng tên cảm xúc và kiên nhẫn gom thêm vốn từ giúp giao tiếp sáng ấm.",
    action: "Hôm nay gọi đúng tên một cảm xúc tạm thời thay vì nói chung chung, rồi để một giây lắng trước khi đáp.",
  },
  {
    id: "giai-te-descartes",
    short: "Gỡ điểm mù & Phương pháp",
    eastSource: "Tuân Tử · Giải Tế",
    eastQuote: "“Bị che mắt bởi một góc nhỏ mà mờ trước bức tranh lớn; đang ngờ hoặc rối lòng thì chưa vội chốt đúng hay sai.”",
    eastView: "Giữ lòng rộng mở, tập trung và bình tĩnh; sống sáng rõ ngay lúc này thay vì vướng chuyện cũ hay lo xa.",
    westSource: "René Descartes (1903)",
    westQuote: "“Cẩn thận tránh vội vàng và định kiến; ưu tiên làm chủ chính mình thay vì đòi hỏi may rủi bên ngoài.”",
    westView: "Tách nhỏ vấn đề phức tạp ra từng lớp, đi từ dễ đến sâu và rà soát đủ yếu tố trước khi kết luận.",
    action: "Trước khi đánh giá bản thân hay ai hôm nay, kiểm đủ 3 điều: ánh sáng/giấc ngủ, ngữ cảnh nói chuyện và hành vi lặp lại.",
  },
  {
    id: "chinh-danh-novum-organum",
    short: "Chính danh & Bốn ảo ảnh",
    eastSource: "Tuân Tử · Chính Danh",
    eastQuote: "“Tên gọi vốn do con người ước định dùng chung; lời nói vô căn cứ, việc chưa tận mắt thấy — người tỉnh táo phải hết sức thận trọng.”",
    eastView: "Nói bằng lòng nhân, nghe bằng tâm học, xét bằng lòng công; giữ lòng bình an nuôi sáng đôi mắt và giọng nói.",
    westSource: "Francis Bacon (1901)",
    westQuote: "“Tâm trí dễ giống tấm gương lồi lõm tự in nét méo; hễ tin sẵn một kết luận, ta ép mọi chuyện khác ủng hộ định kiến ấy.”",
    westView: "Cảnh giác trải nghiệm riêng, từ ngữ mơ hồ, lý luận kiểu sân khấu và thiên kiến xác nhận; hiểu nguyên nhân mới đổi được kết quả.",
    action: "Đổi một nhãn dán cố định thành mô tả hành vi cụ thể kèm nguyên nhân (ví dụ: 'lúc thiếu ngủ mình dễ nói nhanh').",
  },
  {
    id: "thien-luan-plato",
    short: "Quy luật & Tự vấn",
    eastSource: "Tuân Tử · Thiên Luận",
    eastQuote: "“Trời vận hành theo quy luật thường hằng; gặp điều hiếm lạ, tìm hiểu thì được chứ hoảng sợ mê tín thì không nên.”",
    eastView: "Trân trọng phần nằm ở chính mình (ăn ngủ, rèn kỹ năng, ứng xử) thay vì đổ lỗi hay ngóng chờ may rủi.",
    westSource: "Plato (1900)",
    westQuote: "“Đời sống không bao giờ tự soi lại chính mình khó mà trọn vẹn; điều đáng quý nhất là sống ngay thẳng và tử tế.”",
    westView: "Thành thật nhận phần chưa biết để bớt sợ hãi vô ích; đặt trí tuệ và tâm hồn lên trước vẻ ngoài phù phiếm.",
    action: "Tối nay dành 2 phút ghi lại 1 điều bạn làm chủ được trong ngày và 1 thói quen nhỏ muốn chỉnh nhẹ ngày mai.",
  },
  {
    id: "dai-tong-su-lucretius",
    short: "Hơi thở & Đổi thay",
    eastSource: "Trang Tử · Đại Tông Sư",
    eastQuote: "“Người sống chân thật thở sâu xuống gót chân, lúc rối lo chỉ thở nông nơi họng; cảm xúc trôi tự nhiên như bốn mùa.”",
    eastView: "Không cố đóng băng một tấm ảnh hôm nay làm bản án; mỗi chặng đời đều mang nét chín chắn và vẻ đẹp riêng.",
    westSource: "Lucretius (1880)",
    westQuote: "“Xua bóng tối nỗi sợ bằng lý trí và ngắm nhìn tự nhiên; vạn vật luôn chuyển hóa tiếp nối sự sống.”",
    westView: "Hiểu mọi kết quả đều có nguyên nhân thật; trân trọng khoảng nghỉ giản dị bên cỏ mềm, dòng nước và ánh sáng sớm.",
    action: "Hôm nay ra ngoài đón sáng tự nhiên 10 phút và thở chậm sâu xuống bụng 5 nhịp khi thấy vai hơi căng.",
  },
  {
    id: "ung-de-vuong-faraday",
    short: "Gương trong & Ngọn nến",
    eastSource: "Trang Tử · Ứng Đế Vương (7/7)",
    eastQuote: "“Lòng người sáng suốt như mặt gương trong: không tiễn không đón, đáp lại trung thực mà chẳng ôm giữ vướng mắc.”",
    eastView: "Điển tích Hồ Tử – Quý Hàm nhắc khuôn mặt đang sống chẳng bao giờ bị đóng đinh; bỏ tô vẽ về nét mộc mạc chân thành.",
    westSource: "Michael Faraday (1908)",
    westQuote: "“Ánh sáng từ ngọn nến tự tỏa trong bóng tối; ngay cả khi ta ngủ say, nhịp thở vẫn lặng lẽ giữ ngọn lửa sống.”",
    westView: "Chăm giấc ngủ và hơi thở là dưỡng thần thái tự nhiên nhất; đẹp bền lâu là tỏa sáng ấm áp cho người quanh mình.",
    action: "Hôm nay tự soi mình dịu dàng như soi gương phẳng: ghi nhận điều hiện tại mà không gán nhãn hay trách móc.",
  },
  {
    id: "khac-y-tyndall",
    short: "Mặt nước & Nhạc cụ",
    eastSource: "Trang Tử · Khắc Ý",
    eastQuote: "“Thân mỏi không nghỉ sẽ rã; bản tính nước không pha tạp thì trong, nhưng bị bịt kín chẳng chảy cũng không trong.”",
    eastView: "Buông thói gồng ép cực đoan, giữ lòng êm phẳng nhưng luôn lưu thông qua vận động, sẻ chia và học hỏi.",
    westSource: "John Tyndall (1871)",
    westQuote: "“Khoảng cách từ cấu trúc vật lý của bộ não tới trải nghiệm ý thức bên trong vẫn không thể hình dung nổi.”",
    westView: "Tâm trí có quãng đo hữu hạn; tự kiềm nét nóng nảy giúp sống bình thản và tránh để định kiến bóp méo quan sát.",
    action: "Hôm nay nghỉ giải lao 5 phút rời màn hình, vươn vai thả lỏng và hít thở chậm mỗi khi thấy vai căng hay đầu rối.",
  },
  {
    id: "thien-tinh-berkeley",
    short: "Bức màn & Bản sắc",
    eastSource: "Trang Tử · Thiện Tính",
    eastQuote: "“Vẻ tô vẽ quá mức làm mờ chất thật; đánh mất chính mình trong đồ vật và trào lưu là sống lộn ngược.”",
    eastView: "Lấy bình tâm nuôi hiểu biết, bám rễ sâu ở sức khỏe và kỹ năng thật thay vì chạy theo nhãn mác bên ngoài.",
    westSource: "George Berkeley (1878)",
    westQuote: "“Ta chỉ cần kéo bỏ bức màn từ ngữ để thấy tri thức thiết thực; chỉ hiểu người khác qua việc làm thực tế của họ.”",
    westView: "Chủ thể tỉnh táo khác hẳn ấn tượng thoáng qua; thức ăn nuôi dưỡng, giấc ngủ hồi sức và gieo trồng đúng mùa.",
    action: "Hôm nay ưu tiên 1 việc giản dị: ăn đúng bữa, ngủ sớm hơn 30 phút và nói một câu chân thành thay vì lời hoa mỹ.",
  },
  {
    id: "thien-dao-huxley",
    short: "Nước tĩnh & Bằng chứng",
    eastSource: "Trang Tử · Thiên Đạo",
    eastQuote: "“Nước đứng yên thì soi rõ cả từng sợi râu mày; không nhanh quá, không chậm quá, vừa vặn nơi tay ứng với lòng.”",
    eastView: "Vận hành không dồn ứ, mộc mạc chân thành; sách vở là gợi ý để tự trải nghiệm chứ không đóng khung con người.",
    westSource: "Thomas H. Huxley (1898)",
    westQuote: "“Không gì giảm nhẹ nỗi khổ cho con người bằng sự trung thực trong suy nghĩ và trong việc làm.”",
    westView: "Không tin mù theo uy quyền thiếu bằng chứng; kết hợp quan sát, thử nghiệm nhỏ, sạch sẽ và lẽ thường.",
    action: "Hôm nay chọn 1 điều mình đang lo lắng, ghi ra bằng chứng thật rồi thử đúng 1 thói quen nhỏ trong 7 ngày.",
  },
  {
    id: "thien-dia-poetics",
    short: "Nhà & Chân dung",
    eastSource: "Trang Tử · Thiên Địa",
    eastQuote: "“Hình thể che chở tinh thần, mỗi phần đều có quy luật riêng; cất vàng trong núi, giấu ngọc dưới vực.”",
    eastView: "Không để ngoại cảnh bẻ gãy ý chí; dùng công cụ hỗ trợ tự quan sát chứ không chạy đường tắt phán vội.",
    westSource: "Aristotle · Thi Pháp (1895)",
    westQuote: "“Tái hiện đúng nét riêng trung thực mà vẫn tôn lên vẻ đẹp sáng hơn; lời hay trước hết phải sáng rõ.”",
    westView: "Tính cách hiện qua lựa chọn lúc khó khăn và việc làm thực tế; ví von đúng giúp nhớ lâu và hiểu nhẹ.",
    action: "Hôm nay gửi một lời nhận xét chân thành, sáng rõ và nâng đỡ tinh thần cho chính mình hoặc người thân.",
  },
  {
    id: "tri-bac-du-newman",
    short: "Lặng lẽ & Ân cần",
    eastSource: "Trang Tử · Tri Bắc Du",
    eastQuote: "“Trời đất có vẻ đẹp lớn mà không khoe lời; chỉnh ngay dáng hình, gom ánh nhìn vững một hướng thì hài hòa tự đến.”",
    eastView: "Càng nhìn vào thói quen nhỏ hằng ngày càng thấy rõ sự thật; mọi trạng thái luôn đổi thay chứ không đóng khung cố định.",
    westSource: "John Henry Newman (1873)",
    westQuote: "“Người lịch thiệp là người không bao giờ làm tổn thương ai và luôn thận trọng trước khi suy diễn động cơ người khác.”",
    westView: "Rèn thói quen tư duy tổng thể, điềm tĩnh và công bằng; tránh tin đồn thổi để giữ tâm sáng nhẹ.",
    action: "Hôm nay ngồi ngay ngắn, thả lỏng vai khi nói chuyện và chọn cách hiểu thiện lành nhất cho một người đang ít cười.",
  },
  {
    id: "thien-van-goethe",
    short: "Hiện tại & Lắng nghe",
    eastSource: "Trang Tử · Thiên Vận",
    eastQuote: "“Bắt chước một nét nhăn mặt bên ngoài chẳng làm đẹp thêm; ánh nhìn bình tĩnh lan tỏa sự êm dịu, và thời gian chẳng dừng lại.”",
    eastView: "Hãy cho bản thân không gian sống thoáng như cá giữa sông hồ, biết đủ trước tiếng khen và sống tỉnh táo với nhịp đổi thay.",
    westSource: "Goethe & Eckermann (1883)",
    westQuote: "“Hãy giữ chặt hiện tại: mỗi khoảnh khắc đều mang giá trị vô hạn; biết giới hạn điều có thể hiểu và lắng nghe trong điềm tĩnh.”",
    westView: "Kiên trì rèn giũa lặng lẽ, gắn bó với thiên nhiên sáng lành và giữ khả năng tự chủ trước cảm xúc nhất thời.",
    action: "Hôm nay thả lỏng nét mặt tự nhiên, nghe trọn một câu chuyện không ngắt lời và làm một việc nhỏ thật trọn vẹn ở hiện tại.",
  },
  {
    id: "son-moc-bergson",
    short: "Linh hoạt & Mộc mạc",
    eastSource: "Trang Tử · Sơn Mộc",
    eastQuote: "“Chiếc thuyền trống chạm vào thuyền mình thì chẳng giận; rèn giũa xong lại trở về vẻ mộc mạc, và áo sờn chẳng phải tinh thần suy sụp.”",
    eastView: "Làm chủ hoàn cảnh thay vì bị vật ngoài kéo đi; giữ tình bạn nhẹ bền như nước trong và dáng vẻ chân thành không gượng ép.",
    westSource: "Henri Bergson (1911)",
    westQuote: "“Sự cứng nhắc máy móc xuất hiện đúng chỗ ta mong đợi vẻ mềm mại sống động; sức căng và độ đàn hồi luôn bổ sung cho nhau.”",
    westView: "Đừng để biểu cảm soạn sẵn hay nhãn dán bề mặt che khuất nét riêng độc đáo của mỗi người; hãy chú ý liên tục tới đời sống.",
    action: "Hôm nay thả lỏng trán và quai hàm vài giây trước khi nói chuyện, và bớt vội suy diễn ác ý khi gặp một va chạm nhỏ.",
  },
  {
    id: "dien-tu-phuong-pater",
    short: "Tinh tế & Sống động",
    eastSource: "Trang Tử · Điền Tử Phương",
    eastQuote: "“Vừa chạm ánh nhìn đã nhận ra sự thật chẳng cần lời ồn ào; nỗi buồn lớn nhất là tâm trí khô nguội, và hơi thở nhẹ khi buông lo được–mất.”",
    eastView: "Không đánh giá thực lực qua bộ áo bên ngoài; buông căng thẳng để làm việc tự nhiên và giữ thần khí vững vàng giữa đổi thay.",
    westSource: "Walter Pater (1888)",
    westQuote: "“Chỉ đôi mắt thô ráp mới khiến hai con người trông giống hệt nhau; luôn giữ ngọn lửa sống động sáng rõ trong hiện tại.”",
    westView: "Nhìn đúng như chính nó, kết hợp lòng tò mò với cảm nhận thẩm mỹ để hình thức và bên trong hòa nhịp thanh thản.",
    action: "Hôm nay quan sát một người thân bằng sự trân trọng nét riêng của họ, và nuôi một niềm tò mò nhỏ làm sáng ánh mắt mình.",
  },
  {
    id: "ngoai-vat-arnold",
    short: "Khoảng mở & Giản dị",
    eastSource: "Trang Tử · Ngoại Vật",
    eastQuote: "“Trong lòng có khoảng trời thoáng thì các giác quan hòa nhịp êm; hiểu ý sâu rồi thì buông bớt câu chữ rập khuôn.”",
    eastView: "Giữ hơi thở thông suốt, chừa khoảng nghỉ trong lịch trình, tìm đến cây xanh và yên tĩnh phục hồi khi mệt mỏi.",
    westSource: "Matthew Arnold (1875)",
    westQuote: "“Nhìn sự vật đúng như chính nó; để tâm trí thong dong khám phá, cởi mở linh hoạt và giữ nếp sống giản dị thanh thản.”",
    westView: "Chọn lọc tri thức sáng rõ nhất từ nhiều nguồn, giữ lời nói dịu dàng và không chạy theo sự phô trương bên ngoài.",
    action: "Hôm nay chừa 10 phút im lặng không nhìn màn hình, thở sâu ba nhịp và ra ngoài đón ánh sáng tự nhiên.",
  },
  {
    id: "trong-ni-mach",
    short: "Kiểm chứng & Cảm giác",
    eastSource: "Liệt Tử · Trọng Ni Thiên",
    eastQuote: "“Thân hòa cùng tâm, tâm hòa cùng khí, khí hòa cùng thần; khi tâm lắng đọng thì thân thể thả lỏng nhẹ nhõm.”",
    eastView: "Kiểm chứng lời đồn trước khi tin; phối hợp mắt nghe cùng bối cảnh và quay về tự soi nếp sống bên trong thay vì đòi hỏi ngoại vật.",
    westSource: "Ernst Mach (1897)",
    westQuote: "“Sắc diện luôn biến đổi dưới ánh sáng hoặc cảm xúc; những thói quen nhỏ lặp đều lâu ngày tạo nên nền tảng cá tính.”",
    westView: "Cẩn trọng trước nhãn tên gọn bỏ sót chi tiết thành phần; nhịp điệu giọng nói quan trọng hơn cao độ và góc nhìn ảnh hưởng cảm nhận đối xứng.",
    action: "Hôm nay soi ánh sáng tự nhiên trước khi tự nhận xét, và chọn một thói quen nhỏ giữ đều cả tuần.",
  },
  {
    id: "thang-van-coleridge",
    short: "Tri âm & Tươi mới",
    eastSource: "Liệt Tử · Thang Vấn Thiên",
    eastQuote: "“Bá Nha khéo gảy đàn, Chung Tử Kỳ khéo lắng nghe; trong lòng chưa vững thì chưa vội động tay, và rèn ánh nhìn tĩnh tại trước.”",
    eastView: "Kiên trì bền bỉ từng bước nhỏ; giọng chân thành để lại dư âm ấm áp và quan sát tinh tế chi tiết nhỏ mà không vội phán.",
    westSource: "S. T. Coleridge (1817 / 1907)",
    westQuote: "“Ưu tiên phong cách tự nhiên giản dị; cảm giác tươi mới luôn đi cùng sự hồi phục cả tinh thần lẫn thể chất.”",
    westView: "Giữ bình tĩnh tự chủ trước chỉ trích, khiêm tốn lắng nghe trước khi phê phán và nuôi tri giác sống động chủ động.",
    action: "Hôm nay dừng một nhịp thở trước khi trả lời, lắng nghe hết câu của người đối diện và giữ một nét tò mò vui vẻ.",
  },
  {
    id: "thuyet-phu-kant",
    short: "Bỏ định kiến & Đúng ranh giới",
    eastSource: "Liệt Tử · Thuyết Phụ Thiên",
    eastQuote: "“Cửu Phương Cao nắm phần tinh cốt lõi mà quên màu lông vỏ ngoài; mất rìu nghi hàng xóm thì thấy mọi cử chỉ đều giống kẻ gian.”",
    eastView: "Xét nguyên nhân gốc sau hiện tượng; giữ trung tín, khiêm tốn và bắt đầu sửa từ chính nếp sống của mình.",
    westSource: "Immanuel Kant (1890)",
    westQuote: "“Tư duy thiếu dữ kiện thì trống rỗng, cảm nhận thiếu phân tích thì mù quáng; biết ranh giới kinh nghiệm để khiêm tốn dừng đúng chỗ.”",
    westView: "Đối tượng ta thấy luôn đi qua khuôn nhận thức sẵn có; phân biệt rõ điều tạm thiếu thông tin với điều vượt tầm kết luận.",
    action: "Hôm nay trước khi nghĩ xấu về vẻ mặt hay lời nói của ai, tự hỏi mình có đang mang sẵn định kiến như chuyện mất rìu không.",
  },
  {
    id: "hoang-de-santayana",
    short: "Thuần khí & Chân thành",
    eastSource: "Liệt Tử · Hoàng Đế Thiên",
    eastQuote: "“Giữ hơi thở và tâm khí thuần khiết; dung mạo hình sắc chỉ là vật bên ngoài, và lòng vô tư hiền hòa tự gọi chim hải âu bay đến.”",
    eastView: "Tập trung trọn vẹn một việc, bớt lo nghĩ ngầm và nói ngắn gọn rõ ràng thay vì ồn ào phô diễn.",
    westSource: "George Santayana (1896)",
    westQuote: "“Chân thành quan trọng hơn mới lạ; giá trị đạo đức luôn đo bằng việc làm thực tế, và ý thức chẳng phải tấm gương đóng khung tuyệt đối.”",
    westView: "Hài hòa với môi trường sống, nhớ rằng tâm thế người nhìn tô màu ấn tượng và vẻ đẹp tĩnh tại tỏa từ sự bình an bên trong.",
    action: "Hôm nay đối thoại bằng thiện ý không toan tính, và dành một khoảnh khắc yên tĩnh thả lỏng trước khi khép lại ngày.",
  },
  {
    id: "thien-thuy-white",
    short: "Quan sát bền bỉ & Mùa khí hậu",
    eastSource: "Liệt Tử · Thiên Thụy Thiên",
    eastQuote: "“Vạn vật luôn chuyển hóa không ngừng; mỗi người đều có sở trường lẫn giới hạn riêng, và một hơi khí chẳng thể đổi vọt trong chốc lát.”",
    eastView: "Giữ lòng tĩnh lặng, cởi mở khi quan sát và trung thực nói chưa biết trước những nỗi lo chưa có bằng chứng.",
    westSource: "Gilbert White (1890)",
    westQuote: "“Người quan sát thực địa ghi nhận trực tiếp từ chính sự vật trước mắt, lắng nghe giọng nói khi bình tĩnh và đối chiếu xuyên suốt nhiều năm.”",
    westView: "Mùa khí hậu, ánh sáng và môi trường định hình nhịp sống; ánh nhìn chăm chú và nhật ký dài hạn đáng tin hơn một lần gặp lẻ.",
    action: "Hôm nay ghi lại ngắn 1 dòng về giấc ngủ, hơi thở và bầu không khí quanh mình để theo dõi thay đổi qua nhiều tuần.",
  },
  {
    id: "chu-muc-vuong-reid",
    short: "Tỉnh mộng & Ba kênh tự nhiên",
    eastSource: "Liệt Tử · Chu Mục Vương Thiên",
    eastQuote: "“Nới nhẹ nhịp việc và giảm lo nghĩ giúp thân–tâm dịu lại; việc đời không do bói toán đoán định, còn niềm tin trong lòng lập tức hiện lên nét mặt.”",
    eastView: "Tỉnh táo phân biệt thật–ảo và phản biện định kiến đám đông thay vì chạy theo lời truyền miệng.",
    westSource: "Thomas Reid (1823)",
    westQuote: "“Suy nghĩ và tâm thế hiện qua ba kênh tự nhiên là nét mặt, âm điệu giọng nói và tư thế cơ thể; nhưng lòng tin bền chỉ đặt vào sự chính trực đã kiểm chứng.”",
    westView: "Nhờ thận trọng và khiêm tốn tránh ảo tưởng; nụ cười dịu và lời ấm áp làm dịu người đối diện ngay tức thì.",
    action: "Hôm nay khi lắng nghe ai đó, chú ý đồng thời giọng điệu và sự thả lỏng của vai trước khi phán đoán từ vẻ mặt tĩnh.",
  },
  {
    id: "luc-menh-royce",
    short: "Thấu hiểu & Tự chủ bền bỉ",
    eastSource: "Liệt Tử · Lực Mệnh Thiên",
    eastQuote: "“Người hiểu ta biết tách năng lực khỏi thời vận chưa thuận; người có đức khiêm tốn giữ được lòng người và bớt so đo hơn–thua bề ngoài.”",
    eastView: "Giữ điều độ nóng–lạnh, làm–nghỉ hằng ngày và rộng lượng với những lỗi nhỏ xung quanh.",
    westSource: "Josiah Royce (1908)",
    westQuote: "“Không có tự chủ thì chẳng thể gắn bó bền vững; chẳng quyền uy bên ngoài nào thay ta chọn kế hoạch sống cho chính mình.”",
    westView: "Phẩm giá cá nhân tỏa sáng từ sự tận tâm tự nguyện, thiết thực và hành động đều đặn mỗi ngày.",
    action: "Hôm nay chọn một cam kết nhỏ tử tế và giữ trọn nó thay vì bận lòng vì lời so sánh từ bên ngoài.",
  },
  {
    id: "duong-chu-schiller",
    short: "La bàn nội tâm & Duyên chuyển động",
    eastSource: "Liệt Tử · Dương Chu Thiên (8/8)",
    eastQuote: "“Khéo nuôi an ổn bên trong thì tâm tính tự thư thái; sống thuận tự nhiên nghĩa là giữ la bàn hướng đi ngay từ bên trong chính mình.”",
    eastView: "Chọn thực chất hơn hư danh, cân bằng làm–nghỉ và thương người bằng việc làm ấm áp cụ thể.",
    westSource: "Friedrich Schiller (1884)",
    westQuote: "“Nét duyên dáng là vẻ đẹp chuyển động không gắn chết vào đường nét tĩnh; duyên là nét tỏa của tâm hồn đẹp, phẩm giá là nét tỏa của tinh thần vững vàng.”",
    westView: "Mềm mại khi lắng nghe, ngay thẳng khi giữ nguyên tắc để thân và tâm hòa thành một chỉnh thể thống nhất.",
    action: "Hôm nay buông một áp lực gồng giữ vẻ ngoài và làm một cử chỉ nhỏ dịu dàng, thật lòng với người bên cạnh.",
  },
  {
    id: "luong-hue-vuong-1-burke",
    short: "Cân đo tâm mình & Nếp ứng xử",
    eastSource: "Mạnh Tử · Lương Huệ Vương Thượng",
    eastQuote: "“Cân rồi mới biết nặng nhẹ, đo rồi mới rõ dài ngắn; mọi vật đều thế, huống chi chính tấm lòng mình — hãy quay về vun gốc nhân ái và sẻ chia.”",
    eastView: "Đặt lòng không nỡ làm đau người khác lên trước tính toán vụ lợi thay vì gồng tìm lời giải bên ngoài.",
    westSource: "Edmund Burke (1823)",
    westQuote: "“Cách ứng xử hằng ngày để lại dấu ấn rõ nét trên gương mặt; đôi mắt giữ phần lớn sức biểu cảm, còn âm thanh đẹp là giọng trong đều êm ái.”",
    westView: "Tình bạn ấm áp và sự rèn luyện từng bước giúp óc phán đoán chín chắn hơn hẳn lời phán vội.",
    action: "Hôm nay trước khi nhận xét ai, tự kiểm lại tâm trạng mình và điều chỉnh giọng nói trong rõ, đều nhịp hơn.",
  },
  {
    id: "luong-hue-vuong-2-lessing",
    short: "Kiểm chứng tin đồn & Chuỗi thời gian",
    eastSource: "Mạnh Tử · Lương Huệ Vương Hạ",
    eastQuote: "“Nhiều người cùng khen hay cùng chê vẫn chưa vội tin ngay; phải tự quan sát kiểm chứng rồi mới quyết định — và chớ chuộng cái dũng nóng nảy bề ngoài.”",
    eastView: "Tôn trọng chuyên môn đúng lĩnh vực, ưu tiên đỡ đần người yếu thế và chú ý cử chỉ né tránh trong ngữ cảnh thật.",
    westSource: "G. E. Lessing (1887)",
    westQuote: "“Hình ảnh phẳng chỉ giữ được một khoảnh khắc đơn lẻ; gán cho cảm xúc thoáng qua độ bền vĩnh viễn là đi ngược tự nhiên — hiểu người phải đi qua chuỗi thời gian.”",
    westView: "Mọi ảnh tĩnh đều ngang nhau trên mặt giấy, không phân tách được điều hữu hình với động cơ vô hình bên trong.",
    action: "Hôm nay tạm gác một ấn tượng từ bức ảnh chụp vội và đợi thêm vài lần trò chuyện thật trước khi kết luận.",
  },
  {
    id: "dang-van-cong-2-spencer",
    short: "Tránh cười gượng & Ngủ đủ 8 giờ",
    eastSource: "Mạnh Tử · Đằng Văn Công Hạ",
    eastQuote: "“Rụt vai cố nặn nụ cười gượng còn mệt mỏi hơn làm lụng giữa trưa hè; đã biết thói quen chưa tốt thì sửa ngay hôm nay, cần gì đợi năm sau.”",
    eastView: "Giữ phẩm giá vững vàng bất kể hoàn cảnh và chọn môi trường giao tiếp lành mạnh nâng đỡ giọng nói.",
    westSource: "Herbert Spencer (1898)",
    westQuote: "“Sinh học và tâm lý học giúp hiểu đúng con người; ngữ điệu giọng nói mang theo cảm xúc hiện tại, còn 8 giờ ngủ mỗi đêm là nền phục hồi cơ bản.”",
    westView: "Làm gương bình tĩnh trước khi nhắc người khác tự chủ và dùng lòng kiên nhẫn đồng cảm thay vì vội dán nhãn.",
    action: "Hôm nay thả lỏng hai vai thay vì cười gượng và thu xếp đi ngủ sớm hơn 30 phút để chăm thần sắc thật.",
  },
  {
    id: "van-chuong-2-walton",
    short: "Bao dung & Lòng yên giãn trán",
    eastSource: "Mạnh Tử · Vạn Chương Hạ",
    eastQuote: "“Kết bạn chẳng cậy tuổi hay địa vị mà quý ở đức hạnh; giao tiếp lấy lòng kính trọng làm gốc, mở đầu sáng rõ và thu âm tròn vẹn.”",
    eastView: "Giữ nhịp linh hoạt đúng thời, bao dung làm dịu tập thể và chẳng oán giận hay ủ dột lúc chưa thuận.",
    westSource: "Izaak Walton (1897)",
    westQuote: "“Sự tĩnh lặng như mặt nước nằm trong lòng sẽ hiện thành nét phẳng êm trên vầng trán — hãy học giữ sự yên tĩnh làm nếp rèn mỗi ngày.”",
    westView: "Chọn niềm vui giản dị, biết đủ không vay thước đo người khác và nuôi lòng biết ơn mỗi tối.",
    action: "Hôm nay dành 5 phút ngồi yên không màn hình và nhớ lại 2 điều nhỏ khiến lòng mình thấy nhẹ nhõm.",
  },
  {
    id: "van-chuong-1-helps",
    short: "Buông giận & Quen mặt chưa hiểu lòng",
    eastSource: "Mạnh Tử · Vạn Chương Thượng (14/14)",
    eastQuote: "“Không giữ cơn giận hay ủ oán cũ; đọc lời dùng lòng đồng cảm đón nhận tâm ý bên trong, và kiểm chứng sự thật qua hành động thực tế.”",
    eastView: "Giữ chính trực ở từng việc nhỏ và thẳng thắn bác bỏ những lời đồn thêu dệt thiếu căn cứ.",
    westSource: "Arthur Helps (1888)",
    westQuote: "“Đừng tưởng quen thuộc gương mặt quanh mình là đã hiểu hết cảm xúc của họ; hãy thật dịu dàng trước mọi nỗ lực sửa đổi tốt lên.”",
    westView: "Kỷ luật tự thân bắt đầu từ tự hiểu mình; vội vàng phán xét làm tổn thương cả mình lẫn người khác.",
    action: "Hôm nay hỏi han một người thân quen bằng sự lắng nghe thật lòng thay vì đoán cảm xúc qua nét mặt.",
  },
  {
    id: "tu-vo-quy-morley",
    short: "Bớt điều hại & Trung thực bao dung",
    eastSource: "Trang Tử · Từ Vô Quỷ",
    eastQuote: "“Tinh thần ưa hòa dịu hơn xáo trộn; bớt đi điều gây hại thay vì chồng thêm ép buộc, và chớ để vẻ kiêu ngạo in lên nét mặt mình.”",
    eastView: "Tin cậy sâu giúp đứng yên không mất sắc mặt; tiếng nói chân thành giản dị luôn sưởi ấm lòng người.",
    westSource: "John Morley (1901)",
    westQuote: "“Dung hòa sự trung thực vững vàng với lòng quan tâm dịu dàng tới cảm xúc người cần được bao dung — và giữ sức bền để đi cùng sự thật.”",
    westView: "Dùng lý trí đặt ranh giới rõ cho sự thỏa hiệp hời hợt; phần lớn phẩm chất đẹp vốn có gốc tự nhiên trong ta.",
    action: "Hôm nay bỏ bớt một thói quen làm mình căng mệt và góp ý điều thật bằng lời lẽ nhẹ nhàng, tôn trọng.",
  },
  {
    id: "canh-tang-so-maeterlinck",
    short: "Tính cả năm & Tự chủ định mệnh",
    eastSource: "Trang Tử · Canh Tang Sở",
    eastQuote: "“Đếm từng ngày thấy chưa đủ, kiên nhẫn nhìn cả năm lại dư dả; thoáng thấy nét lo giữa mày và mi vẫn phải đợi nghe bạn cất lời mới chắc.”",
    eastView: "Giữ trọn thân thể khỏi lo nghĩ quẩn quanh và nhớ rằng gọi tên rõ chỗ mệt là bước đầu phục hồi.",
    westSource: "Maurice Maeterlinck (1898)",
    westQuote: "“Định mệnh ta hay than trách chỉ cầm đúng thứ vũ khí ta tự trao cho nó; hãy đặt ánh nhìn lên sự chân thành, giản dị và sự thật.”",
    westView: "Mỗi trải nghiệm đều mang hình bóng của nếp nghĩ hằng ngày; trí tuệ thật nuôi niềm vui sống ấm áp chứ chẳng lạnh lùng.",
    action: "Hôm nay ngưng so đo kết quả sau một ngày ngắn, chọn một thói quen ngủ nghỉ êm và giữ đều cả tháng.",
  },
  {
    id: "chi-lac-hoffding",
    short: "Tôn trọng nét riêng & Chuỗi quan sát",
    eastSource: "Trang Tử · Chí Lạc",
    eastQuote: "“Đừng lấy khuôn của mình ép cách nuôi người khác; tên gọi dừng đúng ở thực chất và lẽ phải đặt đúng chỗ thích nghi.”",
    eastView: "Giữ niềm vui bền lâu từ việc vừa sức, nhìn sự đổi thay như bốn mùa và tránh vắt kiệt thân tâm vì phô trương.",
    westSource: "Harald Höffding (1904)",
    westQuote: "“Một biểu hiện như tiếng cười có thể do nguyên nhân vật lý thuần túy; chuỗi sự kiện liên kết đáng tin hơn hẳn nhận xét đơn lẻ.”",
    westView: "Mở thả tư thế tay giúp xoay chuyển tâm trạng, đồng cảm bắt nguồn từ tự giữ mình và tự chủ gom đủ dữ kiện liên quan.",
    action: "Hôm nay dừng vội phán xét qua một khoảnh khắc đơn lẻ; thử thả lỏng bàn tay, hít sâu và hỏi thăm hoàn cảnh thật.",
  },
  {
    id: "tac-duong-bosanquet",
    short: "Nhìn trọn tổng thể & Nền thói quen",
    eastSource: "Trang Tử · Tắc Dương",
    eastQuote: "“Chỉ từng mảnh rời không thấy con ngựa, hợp cả tổng thể mới rõ; sáu mươi năm đời người là sáu mươi lần tự sửa mình đổi mới.”",
    eastView: "Chăm sóc đều đặn từng việc nhỏ, lan tỏa sự ôn hòa khi chưa cất lời và giữ lập trường không cố chấp.",
    westSource: "Bernard Bosanquet (1897)",
    westQuote: "“Điều ta thường xuyên suy nghĩ sẽ uốn nắn nên chính cá tính; hành vi bề mặt chưa bao giờ là phép đo chắc chắn về đạo đức.”",
    westView: "Môi trường quen thuộc, sự hài hòa không xung đột và luyện tập bàn tay kiên nhẫn tạo nên thần thái bền vững.",
    action: "Hôm nay dọn gọn góc làm việc cho thoáng sáng, đọc lại một thói quen cần sửa và tập một bước nhỏ thật đều.",
  },
  {
    id: "ngu-ngon-clifford",
    short: "Bớt thiên kiến & Sai số 2 giây",
    eastSource: "Trang Tử · Ngụ Ngôn",
    eastQuote: "“Giống ý mình thì khen đúng, khác ý mình thì chê sai; ánh nhìn kiêu ngạo đẩy người xa, đức dày luôn giản dị khiêm nhường.”",
    eastView: "Nhận diện thiên kiến cá nhân, hiểu mỗi người có chỗ hợp riêng và bồi dưỡng sự tiến bộ vững vàng từng năm.",
    westSource: "W. K. Clifford (1901)",
    westQuote: "“Tính cách đại diện cho xu hướng dài hạn sẽ không khớp chính xác trong hai giây ngắn ngủi; ý tưởng chỉ đáng giữ lâu khi dẫn tới hành động.”",
    westView: "Nhìn sự trưởng thành theo hoàn cảnh, biến tri thức thành sức rèn thực tế và kiểm chứng quy luật lặp lại.",
    action: "Hôm nay lắng nghe trọn ý một người khác phong cách trước khi đáp lời, và đổi một ý hay thành một hành động nhỏ.",
  },
  {
    id: "ngu-phu-green",
    short: "Thần thái chân thật & Tách phản xạ",
    eastSource: "Trang Tử · Ngư Phủ",
    eastQuote: "“Gượng cười tuy tươi nhưng chẳng ấm; lòng thân thật chưa cười đã hòa — điều thật ở bên trong tự tỏa thần thái ra ngoài.”",
    eastView: "Biết dừng nghỉ nơi bóng râm cho tâm lắng xuống, chăm chút bản thân trước và tránh thói kiêu căng đóng cửa.",
    westSource: "Thomas Hill Green (1883)",
    westQuote: "“Phản xạ vô ý như cái hắt hơi hay co cơ không đại diện cho nhân cách; hành động biểu lộ nhân cách mang tính lựa chọn tự do.”",
    westView: "Lấy tự phản tư làm gốc để hiểu động cơ thật, và luôn đọc hoàn cảnh song hành cùng lựa chọn trách nhiệm.",
    action: "Hôm nay bỏ bớt một phút gồng diễn, nghỉ mắt và thở sâu để thần thái thư giãn tự nhiên từ bên trong.",
  },
  {
    id: "liet-ngu-khau-sidgwick",
    short: "Cửu Trưng & Giữ kỳ vọng công bằng",
    eastSource: "Trang Tử · Liệt Ngự Khấu",
    eastQuote: "“Vẻ ngoài dày khó đoán lòng sâu; chín phép quan sát thực tế lấy hành vi giữ hẹn làm gốc, dùng lòng lệch mà cân thì cân chẳng phẳng.”",
    eastView: "Nhắc mình khiêm tốn hơn khi trọng trách tăng, không dựa vào ưu thế ngoại hình mà quên rèn luyện bản lĩnh.",
    westSource: "Henry Sidgwick (1907)",
    westQuote: "“Công bằng rút từ so sánh nhiều hành vi cụ thể và giữ đúng kỳ vọng bình thường; đừng tự dối lòng về điểm yếu của mình.”",
    westView: "Bảo vệ quyền lựa chọn cân nhắc trước thuyết định mệnh, đối xử bình đẳng và điều tiết ham muốn vừa phải.",
    action: "Hôm nay giữ trọn một lời hẹn đúng giờ, và ghi lại trung thực một điểm yếu nhỏ kèm một bước sửa trong tuần.",
  },
  {
    id: "thien-ha-stout",
    short: "Đa góc nhìn & Hơi thở bên trong",
    eastSource: "Trang Tử · Thiên Hạ",
    eastQuote: "“Tai mắt mũi miệng mỗi thứ đều rõ một mặt nhưng chẳng thay thế nhau; giữ tâm phẳng như gương và rộng lượng không cắt xén ai.”",
    eastView: "Nhịp bước khoan thai ít hao sức, cứng quá dễ gãy nên luôn lấy sự mềm dẻo bao dung làm gốc.",
    westSource: "G. F. Stout (1899)",
    westQuote: "“Điều cốt yếu nằm ở thay đổi nhịp thở và tuần hoàn bên trong chứ chẳng chỉ nét mặt ngoài; mỗi yếu tố nhận nghĩa mới từ toàn thể.”",
    westView: "Thói quen tốt rèn dần từ chú tâm lặp lại, biểu cảm chỉ là mầm hành động động và quan sát để kịp thời nâng đỡ.",
    action: "Hôm nay để ý xem người thân có mệt qua giọng nói và hơi thở để hỏi thăm nhẹ nhàng thay vì nhận xét bề ngoài.",
  },
  {
    id: "tai-huu-butler",
    short: "Giữ thần tĩnh & Hơi thở tự nhiên",
    eastSource: "Trang Tử · Tại Hựu",
    eastQuote: "“Giữ thần trong tĩnh lặng thì dáng hình tự ngay ngắn; mừng quá hay giận quá đều làm lệch nhịp và tổn hại thân thể.”",
    eastView: "Chừa khoảng thở tự tại cho người quanh mình, lắng sâu như vực nước và tuyệt đối tránh lời nói khuấy rối lo âu.",
    westSource: "Samuel Butler (1910)",
    westQuote: "“Ta có thể ép thở nhanh hay nín thở chốc lát nhưng không giữ mãi được; dáng đi và chữ viết đều là tổng hòa của thói quen.”",
    westView: "Mỗi người thuần thục ở một nhịp khác nhau; luyện quen mỗi ngày biến việc khó thành phong thái tự nhiên không gồng.",
    action: "Tối nay bớt kiểm soát quá mức, dành năm phút thở chậm tự nhiên và đi bộ thong thả cho vai buông lỏng.",
  },
  {
    id: "nhuong-vuong-bagehot",
    short: "Nhịp sống tự tại & Tiết độ linh hoạt",
    eastSource: "Trang Tử · Nhượng Vương",
    eastQuote: "“Mặt trời mọc thì làm, lặn thì nghỉ, lòng tự thảnh thơi; biết đủ thì chẳng bị lợi lộc trói mình và mất cũng chẳng hoảng.”",
    eastView: "Không lấy phương tiện nuôi sống hại chính thân tâm; nghèo vật chất chẳng phải bệnh, biết hay mà không làm mới đáng lo.",
    westSource: "Walter Bagehot (1873)",
    westQuote: "“Phẩm chất ấy tôi gọi là tiết độ linh hoạt — sinh động đầy sức sống mà tỉnh táo, không bao giờ quá đà hay phóng đại.”",
    westView: "Môi trường giao tiếp định hình âm giọng âm thầm, còn sự bình thản thật được rèn qua đối thoại kiên nhẫn nhiều vòng.",
    action: "Hôm nay giữ giờ nghỉ tối đúng hẹn, bớt nói vội khi bất đồng và chọn một môi trường trò chuyện ôn hòa.",
  },
  {
    id: "bat-cau-morgan",
    short: "Chữ thành & Nguyên tắc thận trọng",
    eastSource: "Tuân Tử · Bất Cẩu Thiên",
    eastQuote: "“Nuôi tâm không gì hơn chữ thành: chân thành giữ lòng nhân thì tự hiện ra dáng vẻ và thần thái; công tâm thì sáng suốt.”",
    eastView: "Giữ lấy thì được, buông thì mất; kiên trì rèn thói quen chín chắn sẽ nhẹ nhàng và bền bỉ tới đích.",
    westSource: "C. Lloyd Morgan (1903)",
    westQuote: "“Không bao giờ giải thích một hành vi bằng năng lực cao hơn nếu lời giải thích giản dị hơn đã đủ.”",
    westView: "Mọi thói quen rèn qua tự chủ đều mang theo đúng mục tiêu ban đầu ta đặt ra; một lần hụt giọng chỉ là sóng thoáng qua.",
    action: "Khi nhận xét bất kỳ ai hôm nay, kiểm tra yếu tố nghỉ ngơi–bối cảnh trước tiên rồi giữ một thói quen tử tế nhỏ mỗi ngày.",
  },
  {
    id: "vinh-nhuc-cooley",
    short: "Lời lành & Chiếc gương xã hội",
    eastSource: "Tuân Tử · Vinh Nhục Thiên",
    eastQuote: "“Lời lành trao nhau ấm hơn tấm vải, lời làm đau sâu hơn lưỡi giáo; nét thanh nhã do thói quen tạo nên chẳng do trời định.”",
    eastView: "Giữ khiêm cung, đặt lẽ phải trước lợi nhỏ và bớt nóng giận thì tâm an và nét mặt tự thư thái.",
    westSource: "Charles Horton Cooley (1902)",
    westQuote: "“Bản ngã giao tiếp ấy có thể gọi là chiếc gương xã hội — ta hiểu nụ cười và biểu cảm qua trải nghiệm sống cùng nhau.”",
    westView: "Lòng thấu cảm chỉ bền vững khi đi kèm sự kiên định và tự chủ; một nét nhíu mày chỉ là chuyển động thoáng qua.",
    action: "Hôm nay góp ý một việc khó bằng giọng ấm áp và bớt tự đoán người khác đang phán xét ngoại hình mình.",
  },
  {
    id: "le-luan-tarde",
    short: "Chừng mực & Từ trong ra ngoài",
    eastSource: "Tuân Tử · Lễ Luận Thiên",
    eastQuote: "“Dựa trên tình cảm thật mà lập phép lịch sự; kính trọng từ đầu, giữ trọn đến cuối mới là sự nhất quán.”",
    eastView: "Ăn uống điều độ, ánh sáng dịu và âm thanh êm là cách nuôi dưỡng cả năm giác quan lẫn khí sắc từ gốc.",
    westSource: "Gabriel Tarde (1903)",
    westQuote: "“Trái với vẻ ngoài thoạt thấy, sự bắt chước luôn đi từ bên trong ra bên ngoài; thói quen là trí nhớ cơ bắp và thần kinh.”",
    westView: "Một cử chỉ rất khẽ cũng lan tỏa tâm trạng quanh mình; nề nếp bền vững luôn đi xa hơn làn sóng mốt nhất thời.",
    action: "Hôm nay giữ vai thả lỏng khi chào hỏi từ đầu đến cuối cuộc gặp và chăm sóc bữa ăn, ánh sáng phòng làm việc.",
  },
  {
    id: "nhac-luan-baldwin",
    short: "Thanh âm & Cái tôi thói quen",
    eastSource: "Tuân Tử · Nhạc Luận Thiên",
    eastQuote: "“Niềm vui phát ra thành âm giọng và hiện lên trong cử động; hòa hợp bền vững đi cùng trật tự rõ ràng.”",
    eastView: "Giữ tiết tấu vừa vặn khiến tâm trong, mắt tai sáng và khí huyết êm hòa suốt ngày dài.",
    westSource: "James Mark Baldwin (1906)",
    westQuote: "“Mọi kết quả luôn đến từ cả hai yếu tố — khí chất tự nhiên và môi trường xã hội — cộng thêm sự tự chủ.”",
    westView: "Cúi đầu hay cử động lúng túng chỉ là nét ngại ngùng thoáng qua; lòng đồng cảm trưởng thành mở rộng góc nhìn.",
    action: "Hôm nay nghe vài phút nhạc chậm thư giãn giữa giờ làm và giữ một thói quen nói chậm, rõ nhịp.",
  },
  {
    id: "nho-hieu-mcdougall",
    short: "Thực hành & Động lực lặp lại",
    eastSource: "Tuân Tử · Nho Hiệu Thiên",
    eastQuote: "“Nghe không bằng thấy, thấy không bằng hiểu, hiểu không bằng làm; bẩm sinh không chọn được nhưng chuyển hóa được.”",
    eastView: "Lời nói và việc làm khớp nhau không lệch; chuyên tâm bền bỉ giúp thói quen tốt thành hình vững chắc.",
    westSource: "William McDougall (1912)",
    westQuote: "“Hoạt động lặp đi lặp lại càng đều thì thói quen càng trở thành nguồn động lực tự nhiên mạnh mẽ.”",
    westView: "Hiểu biết về khí chất còn nhiều giới hạn; đừng nhầm cảm xúc dịu dàng bên ngoài với đồng cảm thật.",
    action: "Chọn một thói quen nhỏ như nói chậm rõ chữ hôm nay và giữ liền suốt bảy ngày để tự kiểm chứng bằng trải nghiệm.",
  },
  {
    id: "vuong-che-lotze",
    short: "Công bằng & Thống nhất thân–tâm",
    eastSource: "Tuân Tử · Vương Chế Thiên",
    eastQuote: "“Công bằng là cán cân của việc làm; trung hòa là sợi dây mực của lắng nghe.”",
    eastView: "Con người quý ở lẽ công bằng và khả năng hợp tác tôn trọng ranh giới thuận theo nhịp bốn mùa.",
    westSource: "Hermann Lotze (1885)",
    westQuote: "“Vẻ đẹp và sinh khí sống động dựa vào sự thống nhất giữa thân thể và tinh thần.”",
    westView: "Hơi thở phản chiếu lên âm giọng từng dao động nhỏ; chỉ so sánh xu hướng khi cùng điều kiện ánh sáng và nghỉ ngơi.",
    action: "Trong buổi trao đổi tới, giữ một nhịp thở sâu để nghe trọn ý người đối diện trước khi đưa ra đánh giá.",
  },
  {
    id: "dai-luoc-lewes",
    short: "Khí sắc trong ngoài & Hai mặt",
    eastSource: "Tuân Tử · Đại Lược Thiên",
    eastQuote: "“Dáng vẻ và tình cảm thật nương tựa nhau như mặt trong với mặt ngoài; tích việc nhỏ thành sắc mặt nhuần dịu.”",
    eastView: "Sự học chín chắn đổi mới bước đi, dáng đứng, nét mặt và hơi giọng; trời chưa lạnh chưa rõ tùng bách.",
    westSource: "George Henry Lewes (1879)",
    westQuote: "“Nhìn nhận tâm trí là biểu hiện của cả điều kiện sinh học lẫn xã hội là bước mở đầu của khoa học tâm lý.”",
    westView: "Mọi quan sát bên ngoài đều cần song hành với trải nghiệm bên trong và kiểm chứng bằng dữ kiện lặp lại.",
    action: "Khi trò chuyện hôm nay, đặt điện thoại xuống, giữ ánh nhìn dịu và chăm sóc song song giấc ngủ lẫn thiện ý.",
  },
  {
    id: "zheng-lun-amiel",
    short: "Nội lực nhân cách & Thói quen",
    eastSource: "Tuân Tử · Chính Luận Thiên",
    eastQuote: "“Chí hướng rèn giũa, đức hạnh dày và trí tuệ sáng là vinh dự từ bên trong; hoàn cảnh ngoài không định giá được nhân cách.”",
    eastView: "Mọi nhận xét lành mạnh đều cần lập chuẩn rõ ràng, chân thành và tách bạch giá trị sống khỏi hoàn cảnh nhất thời.",
    westSource: "Henri-Frédéric Amiel (1885)",
    westQuote: "“Trong cách sống thực tế, thói quen có sức nặng hơn châm ngôn vì thói quen là nguyên tắc sống đã thấm vào thân thể.”",
    westView: "Khí chất thuộc cảm giác bẩm sinh, còn nhân cách thuộc rèn luyện đạo đức; kiên nhẫn chính là đá thử vàng của đức tính.",
    action: "Chọn một thói quen nhỏ tử tế lặp đều 7 ngày thay vì đặt thêm lời hứa chung chung, và giữ bình tĩnh khi gặp trở ngại.",
  },
  {
    id: "thuyet-kiem-james-1899",
    short: "An tọa định khí & Thả lỏng",
    eastSource: "Trang Tử · Thuyết Kiếm Thiên",
    eastQuote: "“Ngồi yên và điều hòa hơi thở; tránh ánh mắt trợn căng và lời nói nghẹn gấp khi nóng nảy.”",
    eastView: "Giữ bước đi khoan thai, lấy trí tuệ và liêm chính làm gốc thay cho hung hăng hiếu thắng.",
    westSource: "William James (1899)",
    westQuote: "“Âu lo khó xâm nhập khi vầng trán thư giãn, hơi thở êm sâu và mọi cơ bắp đều thả lỏng.”",
    westView: "Biến thói quen tốt thành đồng minh bằng chuỗi đều đặn và điều chỉnh cảm xúc qua tư thế, ánh nhìn, giọng nói.",
    action: "Khi thấy vai gồng hoặc giọng sắp cao lên, hạ nhẹ chân mày, ngồi thẳng lưng và thở chậm đều 60 giây trước khi nói tiếp.",
  },
  {
    id: "huu-toa-carlyle-1906",
    short: "Khiêm cung & Cần mẫn lặng lẽ",
    eastSource: "Tuân Tử · Hựu Tọa Thiên",
    eastQuote: "“Rỗng thì nghiêng, vừa đủ thì ngay thẳng, đầy quá thì đổ; hoa lan rừng sâu không vì thiếu người xem mà hết thơm.”",
    eastView: "Giữ trí tuệ, đóng góp và thuận lợi bằng thái độ nhường nhịn, công bằng như nước và chí bền qua ngàn khúc quanh.",
    westSource: "Thomas Carlyle (1906)",
    westQuote: "“Sự chân thành sâu sắc là phẩm chất đầu tiên của con người vững vàng; không ai bị định sẵn phải sống thiếu chân thành.”",
    westView: "Hiểu sâu một người cần có đồng cảm; sau mọi tri thức vẫn cần khiêm cung lắng đọng và sự cần mẫn lặng lẽ.",
    action: "Hôm nay làm trọn một việc nhỏ hữu ích mà không cần khoe, và lắng nghe trọn ý người đối diện trước khi góp lời.",
  },
  {
    id: "phap-hanh-herbart-1908",
    short: "Ngọc ấm & Nhân cách bền bỉ",
    eastSource: "Tuân Tử · Pháp Hành Thiên",
    eastQuote: "“Ngọc ấm nhuần là nhân, săn chắc có lý là trí; tiếng vang trong rồi ngắt gọn là lời rõ, tự soi lại mình trước khi trách người.”",
    eastView: "Giữ lòng ngay thẳng và bao dung như cửa thầy thuốc; trẻ học, lớn truyền dạy và khi dư dả thì sẻ chia.",
    westSource: "Johann Friedrich Herbart (1908)",
    westQuote: "“Đích đến của rèn luyện là sức mạnh đạo đức của nhân cách, tức sự bền bỉ tiến về điều tốt lành.”",
    westView: "Mọi liên kết vững đều khởi từ từng chi tiết sáng rõ, kết hợp tri thức mạch lạc với lòng đồng cảm ấm áp.",
    action: "Trong cuộc trao đổi hôm nay, tách rõ điều mình tự điều chỉnh được, giữ lời gọn rõ và ghép tri thức với thiện ý.",
  },
  {
    id: "tu-dao-comenius-1907",
    short: "Tự hiểu mình & Gương sáng",
    eastSource: "Tuân Tử · Tử Đạo Thiên",
    eastQuote: "“Biết thì nói biết, chưa biết nhận chưa biết; người sáng suốt tự hiểu mình, người nhân hậu biết trân trọng mình.”",
    eastView: "Tôn trọng hiện rõ ở cả ba mặt: tư thế, lời nói và sắc mặt dịu dàng; vui ngay trong quá trình rèn giũa.",
    westSource: "John Amos Comenius (1907)",
    westQuote: "“Gương bám bụi cần được lau sạch trước khi soi rõ; mọi điều thiếu sự điều độ đều gây hại cho nhịp tự nhiên.”",
    westView: "Hiểu tận gốc rễ thay vì học vẹt lặp lại và nuôi dần khả năng nhận biết rõ trạng thái cơ thể lẫn nội tâm.",
    action: "Hôm nay dừng 3 lần kiểm tra nhanh: mắt có căng không, lời có dịu chưa và chỗ nào chưa rõ thì thẳng thắn nhận.",
  },
  {
    id: "ai-cong-pestalozzi-1894",
    short: "Sắc không khoe & Nâng đỡ dịu dàng",
    eastSource: "Tuân Tử · Ai Công Thiên",
    eastQuote: "“Lòng nhân nghĩa ở bên trong mà sắc mặt không khoe, suy nghĩ sáng rõ mà lời nói không tranh giành.”",
    eastView: "Kiểm kỹ điều mình biết, nói và làm thay vì ham nhiều; tôn trọng nét riêng từng người và linh hoạt theo hoàn cảnh.",
    westSource: "Johann Heinrich Pestalozzi (1894)",
    westQuote: "“Rất nhiều năng lực tưởng như bị lãng quên vẫn có thể nảy nở nhờ sự nâng đỡ và khích lệ dịu dàng.”",
    westView: "Hòa điệu với quy luật tự nhiên, gắn tình thương với sự tin cậy và kiên nhẫn tiến bộ từng bước nhỏ vững vàng.",
    action: "Hôm nay gửi một lời khích lệ cụ thể thay vì góp ý gay gắt, và giữ đúng một việc nhỏ cốt lõi trong tầm tay.",
  },
  {
    id: "nghieu-van-poincare-1905",
    short: "Kiểm thực chất & Giả thuyết",
    eastSource: "Tuân Tử · Nghiêu Vấn Thiên",
    eastQuote: "“Gặp gỡ đủ rộng mới thấy sự việc thực tế để rõ đúng–sai; đừng vội tin tiếng đồn mà bỏ qua kiểm tra thực chất.”",
    eastView: "Giữ chân thành từ bên trong, không hơn thua vặt và vững tâm bất kể nắng gió nhọc nhằn bên ngoài.",
    westSource: "Henri Poincaré (1905)",
    westQuote: "“Nghi tất cả hay tin tất cả đều quá tiện vì miễn cho ta việc suy nghĩ; mọi khái quát hóa đều là một giả thuyết.”",
    westView: "Sắp xếp dữ kiện có phương pháp như xây nhà từ đá, thừa nhận thiên kiến sẵn có và luôn kiểm chứng lại bằng thực nghiệm.",
    action: "Mỗi khi gặp một lời nhận xét về ai đó hay về chính mình, coi nó là giả thuyết tạm và kiểm lại qua hành động thực tế 7 ngày.",
  },
  {
    id: "tu-vu-ellen-key-1909",
    short: "Thấm dần & Tự chủ ý chí",
    eastSource: "Hoài Nam Tử · Tu Vụ Huấn",
    eastQuote: "“Cây xanh lớn lên không thấy nhích từng ngày nhưng theo năm tháng tự vươn cao; sự thuần thục đều nhờ thấm dần qua luyện tập.”",
    eastView: "Không đổ hết cho bẩm sinh; việc học giống như đánh bóng chiếc gương sáng giúp nhìn rõ mình và không chạy theo nhãn mác xa lạ.",
    westSource: "Ellen Key (1909)",
    westQuote: "“Qua thích nghi chậm rãi với điều kiện môi trường, các nét chưa lành có thể dần chuyển hóa; tự chủ ý chí lớn lên nhờ động cơ tốt.”",
    westView: "Từ bỏ ảo tưởng ép sửa đột ngột, giữ không gian đẹp trong ngoài và dùng sự tử tế chân thành để nuôi dưỡng mầm thiện bên trong.",
    action: "Chọn 1 thói quen nhỏ gắn với lý do tích cực, đổi nhẹ môi trường xung quanh và kiên trì 30 ngày không tự trách nóng vội.",
  },
  {
    id: "tam-thuat-john-muir-1909",
    short: "Tĩnh lặng & Phục hồi",
    eastSource: "Quản Tử · Tâm Thuật Thượng",
    eastQuote: "“Khi bồn chồn chất đầy thì mắt không thấy rõ, tai không nghe thấu; tĩnh mới tinh rõ, việc qua rồi thì buông nhẹ.”",
    eastView: "Tự soi lại trạng thái của mình trước khi nhìn người, tách khỏi yêu–ghét thiên lệch và giữ nhịp thở bình tĩnh trước khi đáp lời.",
    westSource: "John Muir (1909)",
    westQuote: "“Sự bình an của thiên nhiên sẽ thấm vào bạn như ánh nắng thấm vào cây xanh; nỗi bận tâm rơi xuống nhẹ nhàng như lá mùa thu.”",
    westView: "Mệt mỏi giữa đô thị như chiếc đồng hồ phủ bụi; bước ra khoảng xanh thở sâu giúp thân và thần khí bật thẳng trở lại như cành cây sau tuyết tan.",
    action: "Cuối ngày đi bộ 15 phút ngoài trời không nhìn màn hình, thở chậm 5 nhịp để đặt xuống lo âu hôm cũ.",
  },
  {
    id: "tam-thuat-ha-rousseau-1892",
    short: "Nội đức & Quan sát kiên nhẫn",
    eastSource: "Quản Tử · Tâm Thuật Hạ",
    eastQuote: "“Không lấy ngoại vật làm rối giác quan, không lấy giác quan làm rối tâm; đón người bằng khí hiền hòa thì gần gũi như anh em.”",
    eastView: "Giữ dáng ngay ngắn, giải trừ mê tín bằng sự tập trung sâu và để nguồn sinh lực bên trong thông suốt tự nhiên.",
    westSource: "Rousseau (1892/1918)",
    westQuote: "“Người sống nhiều nhất là người cảm nhận sâu sắc nhất cuộc sống; hãy kiên nhẫn quan sát thật lâu trước khi lên tiếng.”",
    westView: "Che chở tâm trí khỏi sai lầm trước khi nhồi lý thuyết, nêu rõ lý lẽ để người đọc tự cân nhắc và tôn trọng đúng nhịp lớn.",
    action: "Bật chế độ yên lặng 45 phút mỗi sáng để giữ giác quan thông thoáng, rồi trò chuyện bằng giọng chậm ấm suốt cả ngày.",
  },
  {
    id: "nguyen-dao-montessori-1912",
    short: "Gương nước & Quan sát tôn trọng",
    eastSource: "Hoài Nam Tử · Nguyên Đạo Huấn",
    eastQuote: "“Nước đục lắng yên sẽ tự trong; mặt gương nước không đặt sẵn mưu tính nên phản chiếu trung thực mọi hình dáng.”",
    eastView: "Thuận theo quy luật tự nhiên, linh hoạt bên ngoài mà chân thật bên trong và tránh tranh hơn thua làm xáo động thần thái.",
    westSource: "Maria Montessori (1912)",
    westQuote: "“Kỷ luật bền vững phải nảy nở từ tự do tự giác; quan sát mỗi người bằng sự tôn trọng, lòng thương và tò mò trân trọng.”",
    westView: "Yên lặng đẹp nhất không đến từ áp đặt; tránh làm đối phương sợ sai để giữ trọn trạng thái tự nhiên và rèn cử chỉ thăng bằng tự chủ.",
    action: "Trong hôm nay, đi chậm hơn một chút, lắng nghe hết câu trước khi góp ý và lùi lại 10 phút im lặng khi tâm trí rối.",
  },
  {
    id: "kinh-giai-froebel-1887",
    short: "Sáu nét khí chất & Hài hòa",
    eastSource: "Lễ Ký · Kinh Giải",
    eastQuote: "“Dịu dàng nhân hậu mà không mù quáng; cân và dây mực đặt ngay ngắn thì không thể gian lận nặng nhẹ hay cong thẳng.”",
    eastView: "Việc học và nghệ thuật nuôi dưỡng sáu nét khí chất cân bằng; cẩn trọng từ bước đầu nhỏ giúp tránh lệch lạc lớn.",
    westSource: "Friedrich Froebel (1887/1903)",
    westQuote: "“Sống thống nhất là hài hòa trong cảm xúc, tư duy, ý chí và hành động; học hỏi chân chính luôn diễn ra hai chiều.”",
    westView: "Môi trường lành mạnh phản chiếu hành vi như tấm gương để tự nhìn rõ hệ quả, nuôi dưỡng sự chủ động và khai mở tiềm năng bên trong.",
    action: "Cuối ngày tự rà lại 4 mặt cảm–nghĩ–ý–làm xem có đồng điệu không, và mở đầu sáng mai bằng một bước nhỏ thật rõ ràng.",
  },
  {
    id: "thuyen-ngon-washington-1904",
    short: "Bốn trụ dưỡng thân & Tay–Trí–Tâm",
    eastSource: "Hoài Nam Tử · Thuyên Ngôn Huấn",
    eastQuote: "“Dưỡng thân nằm ở điều độ ngủ nghỉ, ăn uống vừa vặn, điều hòa vui–giận và cân bằng động–tĩnh; tô vẽ vẻ ngoài chỉ làm hại bên trong.”",
    eastView: "Giữ tinh thần yên tĩnh thì tư thế tự ngay ngắn; phong thái nhất quán bắt nguồn từ sự chuyên nhất bền bỉ.",
    westSource: "Booker T. Washington (1904)",
    westQuote: "“Đôi tay, trí óc và trái tim cần gắn kết cùng nhau; hoàn thành việc thật mang lại lòng tự trọng và sự tự tin bền vững.”",
    westView: "Trân trọng phẩm giá của lao động chân chính, giữ gọn gàng sạch sẽ và tin vào một ví dụ cụ thể hơn hàng giờ lý thuyết suông.",
    action: "Xếp gọn bàn làm việc cuối ngày, ngủ đúng giờ và hoàn tất trọn vẹn một việc cụ thể bằng tay trong ngày mai.",
  },
  {
    id: "thai-toc-dewey-1909",
    short: "Tích lũy năm tháng & Nhân cách cởi mở",
    eastSource: "Hoài Nam Tử · Thái Tộc Huấn",
    eastQuote: "“Tính từng ngày tưởng không nhiều nhưng cộng suốt cả năm lại dư dả; kén tằm không qua bàn tay rút sợi vẫn chẳng thể thành lụa.”",
    eastView: "Giữ tinh lực bên trong, để tâm đúng chỗ cho toàn thân thuận thông và luôn nuôi dưỡng tiềm năng bằng rèn luyện bền bỉ.",
    westSource: "John Dewey (1909)",
    westQuote: "“Cơ thể khỏe, mắt tinh, tay khéo gắn liền với sự kiên trì; một tính cách đáng quý luôn biết cảm thông, linh hoạt và cởi mở.”",
    westView: "Biết điều đúng chưa bảo đảm sẽ làm đúng; trí thông minh xã hội và hợp tác cùng nhau đưa mọi học hỏi về đích nuôi dưỡng nhân cách.",
    action: "Chọn 1 thói quen nhỏ dễ làm nhất hôm nay và giữ đều 30 ngày với tinh thần cởi mở, kiên nhẫn và đồng cảm.",
  },
];

const selectedId = ref("fold");
const query = ref("");

const filteredBridges = computed(() => {
  const q = foldVi(query.value.trim());
  if (!q) return BRIDGES;
  return BRIDGES.filter((b) =>
    foldVi(
      `${b.short} ${b.eastSource} ${b.westSource} ${b.eastQuote} ${b.westQuote} ${b.eastView} ${b.westView} ${b.action}`,
    ).includes(q),
  );
});

const activeIndex = computed(() => {
  const list = filteredBridges.value;
  if (!list.length) return -1;
  const idx = list.findIndex((b) => b.id === selectedId.value);
  return idx >= 0 ? idx : 0;
});

const BRIDGE_INDEX_MAP = new Map(BRIDGES.map((b, i) => [b.id, i]));

const active = computed(() =>
  activeIndex.value >= 0 ? filteredBridges.value[activeIndex.value] : null,
);

const activeLinks = computed(() => {
  const cur = active.value;
  if (!cur) return { eastUrl: "", westUrl: "" };
  const basePair = BASE_PDF_PAIRS[cur.id];
  if (basePair) {
    return { eastUrl: safePdfUrl(basePair[0]), westUrl: safePdfUrl(basePair[1]) };
  }
  const origIdx = BRIDGE_INDEX_MAP.get(cur.id);
  if (typeof origIdx === "number" && origIdx >= 7 && origIdx * 2 + 1 < PDF_CATALOG.length) {
    return {
      eastUrl: safePdfUrl(PDF_CATALOG[origIdx * 2]?.id),
      westUrl: safePdfUrl(PDF_CATALOG[origIdx * 2 + 1]?.id),
    };
  }
  return { eastUrl: "", westUrl: "" };
});

function stepBridge(delta) {
  const list = filteredBridges.value;
  if (list.length < 2) return;
  const next = (activeIndex.value + delta + list.length) % list.length;
  selectedId.value = list[next].id;
}

function clearQuery() {
  query.value = "";
}
</script>

<template>
  <section class="ewb-card" role="region" aria-label="Đối chiếu Đông Tây giữa cổ thư và khoa học biểu cảm">
    <div class="ewb-header">
      <div class="ewb-title-row">
        <svg class="ewb-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
          <circle cx="8" cy="12" r="5" fill="none" stroke="currentColor" stroke-width="1.6" />
          <circle cx="16" cy="12" r="5" fill="none" stroke="currentColor" stroke-width="1.6" />
        </svg>
        <h4 class="ewb-title">Đối chiếu Đông – Tây: Cổ thư gặp Khoa học</h4>
      </div>
      <div class="ewb-toolbar">
        <input
          v-model="query"
          type="search"
          class="ewb-search"
          placeholder="Tìm tác giả hoặc chủ đề (vd: dai hoc, Hippocrates)…"
          aria-label="Tìm cặp đối chiếu Đông Tây"
        />
        <button
          v-if="query.trim()"
          type="button"
          class="ewb-nav-btn"
          aria-label="Xóa từ khóa tìm kiếm"
          @click="clearQuery"
        >
          Xóa
        </button>
        <div class="ewb-pager" role="group" aria-label="Chuyển cặp trước hoặc sau">
          <button
            type="button"
            class="ewb-nav-btn"
            :disabled="filteredBridges.length < 2"
            aria-label="Cặp trước"
            @click="stepBridge(-1)"
          >
            ‹
          </button>
          <span class="ewb-counter" aria-live="polite">
            {{ active ? `${activeIndex + 1}/${filteredBridges.length}` : "0/0" }}
          </span>
          <button
            type="button"
            class="ewb-nav-btn"
            :disabled="filteredBridges.length < 2"
            aria-label="Cặp sau"
            @click="stepBridge(1)"
          >
            ›
          </button>
        </div>
      </div>
      <div class="ewb-tabs" role="group" aria-label="Chọn cặp đối chiếu">
        <button
          v-for="item in filteredBridges"
          :key="item.id"
          type="button"
          class="ewb-tab"
          :class="{ 'is-active': active && active.id === item.id }"
          :aria-pressed="Boolean(active && active.id === item.id)"
          @click="selectedId = item.id"
        >
          {{ item.short }}
        </button>
      </div>
    </div>

    <template v-if="active">
      <div class="ewb-grid">
        <article class="ewb-col ewb-east">
          <span class="ewb-badge">Á Đông · {{ active.eastSource }}</span>
          <p class="ewb-quote">{{ active.eastQuote }}</p>
          <p class="ewb-body">{{ active.eastView }}</p>
          <a
            v-if="activeLinks.eastUrl"
            :href="activeLinks.eastUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="ewb-pdf-link"
          >Mở sách gốc PDF (Á Đông)</a>
        </article>
        <article class="ewb-col ewb-west">
          <span class="ewb-badge ewb-badge-west">Thực chứng · {{ active.westSource }}</span>
          <p class="ewb-quote">{{ active.westQuote }}</p>
          <p class="ewb-body">{{ active.westView }}</p>
          <a
            v-if="activeLinks.westUrl"
            :href="activeLinks.westUrl"
            target="_blank"
            rel="noopener noreferrer"
            class="ewb-pdf-link ewb-pdf-link-west"
          >Mở sách gốc PDF (Thực chứng)</a>
        </article>
      </div>

      <p class="ewb-action">
        <strong>Tự quán sát hôm nay:</strong> {{ active.action }}
      </p>
    </template>
    <p v-else class="ewb-empty">Không tìm thấy cặp đối chiếu phù hợp với “{{ query.trim() }}”.</p>
  </section>
</template>

<style scoped>
.ewb-card {
  padding: 12px 13px;
  border-radius: 12px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-surface, #1c1611);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.ewb-header {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ewb-title-row {
  display: flex;
  align-items: center;
  gap: 7px;
}
.ewb-icon {
  color: var(--read-han, #e8be5a);
  flex-shrink: 0;
}
.ewb-title {
  margin: 0;
  font-size: calc(0.9rem * var(--reading-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #f3e6c8);
}
.ewb-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.ewb-search {
  flex: 1 1 200px;
  min-height: 44px;
  padding: 0 12px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text, #f0e6d5);
  font-size: calc(0.8rem * var(--reading-scale, 1));
}
.ewb-search::placeholder {
  color: var(--read-text-dim, #bfa98b);
}
.ewb-search:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.ewb-pager {
  display: inline-flex;
  align-items: center;
  gap: 5px;
}
.ewb-nav-btn {
  min-height: 44px;
  min-width: 44px;
  padding: 0 10px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.25));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-heading, #f3e6c8);
  font-size: calc(0.82rem * var(--reading-scale, 1));
  cursor: pointer;
}
.ewb-nav-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.ewb-nav-btn:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.ewb-counter {
  min-width: 44px;
  text-align: center;
  font-size: calc(0.78rem * var(--reading-scale, 1));
  font-variant-numeric: tabular-nums;
  color: var(--read-text-dim, #bfa98b);
}
.ewb-empty {
  margin: 0;
  padding: 12px;
  border-radius: 9px;
  border: 1px dashed var(--read-border, rgba(232, 190, 90, 0.25));
  font-size: calc(0.8rem * var(--reading-scale, 1));
  color: var(--read-text-dim, #bfa98b);
}
.ewb-tabs {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  max-height: 152px;
  overflow-y: auto;
  scrollbar-width: thin;
  padding: 3px 4px;
}
@media (max-width: 640px) {
  .ewb-tabs {
    flex-wrap: nowrap;
    max-height: none;
    overflow-x: auto;
    overflow-y: visible;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
    padding: 3px 2px 6px;
  }
  .ewb-tab {
    flex-shrink: 0;
    white-space: nowrap;
  }
}
.ewb-tab {
  min-height: 44px;
  padding: 0 12px;
  display: inline-flex;
  align-items: center;
  border-radius: 999px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  color: var(--read-text-soft, #e0d2bc);
  font-size: calc(0.75rem * var(--reading-scale, 1));
  cursor: pointer;
}
.ewb-tab:focus-visible {
  outline: 2px solid var(--read-han, #e8be5a);
  outline-offset: 2px;
}
.ewb-tab.is-active {
  border-color: var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.12));
  color: var(--read-heading, #f3e6c8);
  font-weight: 600;
}
.ewb-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 9px;
}
@media (max-width: 640px) {
  .ewb-grid {
    grid-template-columns: 1fr;
  }
}
.ewb-col {
  padding: 9px 10px;
  border-radius: 9px;
  border: 1px solid var(--read-border, rgba(232, 190, 90, 0.21));
  background: var(--read-bg-soft, #16110d);
  display: flex;
  flex-direction: column;
  gap: 5px;
}
.ewb-badge {
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-han, #e8be5a);
}
.ewb-badge-west {
  color: var(--read-jade, #6fa388);
}
.ewb-quote {
  margin: 0;
  font-size: calc(0.81rem * var(--reading-scale, 1));
  line-height: 1.42;
  font-style: italic;
  color: var(--read-heading, #f3e6c8);
}
.ewb-body {
  margin: 0;
  font-size: calc(0.77rem * var(--reading-scale, 1));
  line-height: 1.46;
  color: var(--read-text-soft, #e0d2bc);
}
.ewb-action {
  margin: 0;
  padding: 7px 10px;
  border-radius: 8px;
  border-left: 3px solid var(--read-han, #e8be5a);
  background: var(--read-cite-bg, rgba(232, 190, 90, 0.1));
  font-size: calc(0.77rem * var(--reading-scale, 1));
  line-height: 1.42;
  color: var(--read-text, #f0e6d5);
}
.ewb-action strong {
  color: var(--read-heading, #f3e6c8);
}
.ewb-pdf-link {
  margin-top: auto;
  padding-top: 4px;
  font-size: calc(0.75rem * var(--reading-scale, 1));
  font-weight: 600;
  color: var(--read-accent, #e8be5a);
  text-decoration: underline;
  text-underline-offset: 2px;
}
.ewb-pdf-link-west {
  color: var(--read-jade-soft, #9ecbb3);
}
</style>
