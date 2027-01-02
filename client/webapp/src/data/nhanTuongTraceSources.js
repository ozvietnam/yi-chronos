/**
 * nhanTuongTraceSources.js — Dữ liệu Truy Xuất 3 Lớp (`decisions/0059`) cho 4 trạm
 * Phòng Tự Soi cục bộ: Hiểu ngay 10 giây -> Nguyên lý vận hành -> Nguồn sách cổ & bản PDF A5 thật.
 *
 * Bảo đảm:
 * - 100% URL PDF ánh xạ trực tiếp tới ấn phẩm phạm vi công cộng đang trả HTTP 200 trên máy chủ.
 * - Không dùng thuật ngữ kỹ thuật nội bộ, không trích nguồn ngoài phạm vi công cộng.
 */

export function buildBookPdfUrl(pdfId) {
  const raw = String(pdfId || "").trim();
  if (!raw || !/^[a-z0-9-]+$/i.test(raw)) return "";
  return `/api/library/restored-books/${raw}/export-pdf`;
}

export const STATION_TRACE_DATA = Object.freeze({
  face: Object.freeze({
    station: "face",
    titleVi: "Tướng Mặt (Tam Đình & Ngũ Nhạc)",
    quick10sVi:
      "Chụp thẳng ở khoảng cách ~1,5 m để tự quan sát tỷ lệ trán – mũi – cằm và ánh sáng hai bên mặt. Không dùng để chấm đẹp xấu hay đoán số phận.",
    weightLabelVi: "Hình tĩnh (10%) & Khí sắc (20%) — luôn đứng dưới Thần thái (30%) và Tâm (40%).",
    howItWorksVi:
      "Máy chỉ đo độ sáng trung bình, chênh bóng trái–phải và gợi ý 3 khoảng dọc (chân tóc → mày → đáy mũi → cằm) ngay trong bộ nhớ trình duyệt. Ảnh gần (~30 cm) hoặc đèn chiếu lệch dễ làm méo tỷ lệ mũi và sắc da.",
    caveatVi: "Một tấm ảnh tĩnh chỉ chụp khoảnh khắc; thiếu ngủ hay ánh đèn vàng dễ làm mặt trông mỏi hơn thực tế.",
    sources: Object.freeze([
      Object.freeze({
        id: "src-face-mayi",
        bookTitleVi: "Ma Y Thần Tướng · Toàn Biên · Thái Thanh",
        chapterVi: "Tướng Thuyết Thập Quan (78 trang A5)",
        quoteVi: "Xem tướng mạo trước xét khung xương và thần khí, sau mới đo ba khoảng Tam Đình dài ngắn và sự đầy vơi của khuôn mặt.",
        excerptNoteVi: "Nhắc nguyên tắc cân đối tổng thể và đặt thần khí lên trên từng nét đơn lẻ.",
        pdfId: "nhan-tuong-ma-y-toan-bien-thai-thanh",
      }),
      Object.freeze({
        id: "src-face-banggiam",
        bookTitleVi: "Băng Giám · Tâm Tướng Thiên · Tuân Tử",
        chapterVi: "Chương 1 (Thần Cốt) & Chương 7 (Khí Sắc) (34 trang A5)",
        quoteVi: "Ánh mắt định tĩnh và phong thái ngay ngắn quan trọng hơn hình dáng bên ngoài; khí sắc đổi thay theo đời, năm, tháng và từng ngày.",
        excerptNoteVi: "Cơ sở của thứ bậc Hình < Khí < Thần < Tâm trong toàn bộ Phòng Tự Soi.",
        pdfId: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
      }),
      Object.freeze({
        id: "src-face-tuantu",
        bookTitleVi: "Tuân Tử · Tu Thân & Phi Tướng",
        chapterVi: "Bản song ngữ phạm vi công cộng (8 trang A5)",
        quoteVi: "Hình tướng không thắng nổi tâm tính; tâm tính và hành động hằng ngày mới quyết định uy tín lâu dài.",
        excerptNoteVi: "Phản biện trực tiếp cách phán định mệnh cố định từ nét mặt bẩm sinh.",
        pdfId: "nhan-tuong-tuan-tu-tu-than-pd",
      }),
    ]),
  }),
  palm: Object.freeze({
    station: "palm",
    titleVi: "Chỉ Tay (Dáng tay & 3 đường chính)",
    quick10sVi:
      "Soi dáng lòng bàn tay và 3 nếp co duỗi chính (Tâm – Trí – Sinh đạo) như một ẩn dụ văn hóa về nhịp sống, hoàn toàn không đo tuổi thọ.",
    weightLabelVi: "Chỉ là nếp gấp cơ học (nhánh Hình 10%) — không thay thế năng lực và hành vi thực.",
    howItWorksVi:
      "Bộ lọc biên Sobel chạy ngay trên trình duyệt để làm nổi các rãnh đậm tối hơn vùng da lân cận trong khung lòng bàn tay. Khi ánh sáng quá gắt hoặc tay nắm cong sẽ nổi thêm nhiều vệt phụ.",
    caveatVi: "Tỷ lệ ngón 2D:4D tự đo bằng thước tay hoặc trên tay trái chỉ mang tính tham khảo khoa học, dễ sai lệch khi đặt nghiêng.",
    sources: Object.freeze([
      Object.freeze({
        id: "src-palm-cheiro",
        bookTitleVi: "Cheiro (1900) & Galton (1892)",
        chapterVi: "Ngôn ngữ bàn tay — phần dáng tay & nếp gấp (28 trang A5)",
        quoteVi: "Tách riêng việc quan sát dáng bàn tay cùng các ngón và ba đường chính để người đọc tự chiêm nghiệm thói quen sinh hoạt.",
        excerptNoteVi: "Tài liệu văn hóa phương Tây trước năm 1912 thuộc phạm vi công cộng.",
        pdfId: "nhan-tuong-tay-phuong-cheiro-galton",
      }),
      Object.freeze({
        id: "src-palm-banggiam",
        bookTitleVi: "Băng Giám · Tâm Tướng Thiên · Tuân Tử",
        chapterVi: "Tâm Tướng Thiên (34 trang A5)",
        quoteVi: "Đời sống ấm no hay vất vả đâu nằm ở nét chỉ tay; cách giữ tâm và làm việc mới là gốc rễ bền lâu.",
        excerptNoteVi: "Khẳng định nguyên tắc không lo âu khi thấy đường chỉ ngắn hoặc đứt quãng.",
        pdfId: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
      }),
      Object.freeze({
        id: "src-palm-nldt",
        bookTitleVi: "Nhân Luân Đại Thống Phú",
        chapterVi: "Phần bàn tay & đọc phản biện (34 trang A5)",
        quoteVi: "Xem nét tay luôn phải đối chiếu lại với hành vi, sự bền bỉ và thành quả thực tế thay vì dán nhãn cứng.",
        excerptNoteVi: "Nguyên tắc đối chiếu ngược trước khi rút ra bất kỳ nhận xét nào.",
        pdfId: "nhan-tuong-nhan-luan-dai-thong-phu-pd",
      }),
    ]),
  }),
  fp: Object.freeze({
    station: "fp",
    titleVi: "Vân Tay (3 họ Vòm · Móc · Xoáy)",
    quick10sVi:
      "Đặt sát 1 đầu ngón tay khô thoáng dưới ánh sáng dịu để tự đối chiếu 3 họ vân tự nhiên (Vòm ~6,5% · Móc ~67,5% · Xoáy ~26,0%), không lưu ảnh hay đoán giàu nghèo.",
    weightLabelVi: "Đặc điểm hình thái sinh học (không gắn nhãn tính cách, không đo trí tuệ hay vận hạn).",
    howItWorksVi:
      "Khi mở camera cận cảnh, hệ thống đo độ sắc nét quang học (0–100) mỗi 700 mili-giây bằng độ biến thiên biên cục bộ và xóa sạch khung ảnh tạm ngay sau mỗi lượt đo. Không trích điểm nhận dạng sinh trắc.",
    caveatVi: "So sánh trên 1 ngón dễ lệch cảm nhận; hãy đối chiếu đủ 10 ngón nếu muốn tham khảo tỷ lệ tự nhiên của Galton (1892).",
    sources: Object.freeze([
      Object.freeze({
        id: "src-fp-galton",
        bookTitleVi: "Cheiro & Galton (1892)",
        chapterVi: "Thống kê 5.000 ngón tay · 3 họ Vòm / Móc / Xoáy (28 trang A5)",
        quoteVi: "Hình thái vân đầu ngón chia thành ba nhóm chính Vòm, Móc và Xoáy; khi lấy mẫu cần bề mặt khô sạch để ranh giới đường vân tách rõ.",
        excerptNoteVi: "Nghiên cứu thống kê cổ điển thế kỷ 19 thuộc phạm vi công cộng (N = 5.000 ngón).",
        pdfId: "nhan-tuong-tay-phuong-cheiro-galton",
      }),
      Object.freeze({
        id: "src-fp-tuantu",
        bookTitleVi: "Tuân Tử · Tu Thân & Phi Tướng",
        chapterVi: "Nguyên tắc không dán nhãn bẩm sinh (8 trang A5)",
        quoteVi: "Không lấy một dấu hiệu cố định trên thân thể để bó hẹp phẩm chất hay tương lai của một con người.",
        excerptNoteVi: "Ranh giới đạo đức giúp tránh mọi lời đồn đoán tính cách qua hoa tay.",
        pdfId: "nhan-tuong-tuan-tu-tu-than-pd",
      }),
    ]),
  }),
  voice: Object.freeze({
    station: "voice",
    titleVi: "Thanh Âm & Hơi Thở (Nhịp 5 giây)",
    quick10sVi:
      "Đọc chậm một câu bất kỳ trong 5 giây để lắng nghe độ rõ và nhịp thu hơi ngay tại máy (không lưu ghi âm). Giọng nói phản ánh nhịp nghỉ hôm nay nhiều hơn bản tính cả đời.",
    weightLabelVi: "Thuộc tầng Khí (20%) và phản chiếu Thần (30%) — dễ cải thiện trực tiếp qua giấc ngủ và hơi thở.",
    howItWorksVi:
      "Micro chỉ phân tích tạm năng lượng sóng và độ ổn định âm sắc trong 5 giây ngay trên bộ nhớ trình duyệt, sau đó ghi đè 0 toàn bộ vùng đệm âm thanh trước khi đóng luồng.",
    caveatVi: "Khi đang vội, mất ngủ hoặc căng thẳng, giọng tự nhiên sẽ gấp và mỏng hơn — hãy thử lại sau 3 nhịp thở sâu 4–4–6.",
    sources: Object.freeze([
      Object.freeze({
        id: "src-voice-banggiam",
        bookTitleVi: "Băng Giám · Tâm Tướng Thiên · Tuân Tử",
        chapterVi: "Chương 6 (Thanh Âm) (34 trang A5)",
        quoteVi: "Nghe tiếng nói cần tách rõ lực phát lúc mở câu (Thanh) và dư âm thu gọn lúc dứt câu (Âm), không đồng nhất giọng to với nội lực.",
        excerptNoteVi: "Cơ sở của hai thanh điểm độ vang và độ thu gọn tại Trạm 4.",
        pdfId: "nhan-tuong-bang-giam-tam-tuong-tuan-tu",
      }),
      Object.freeze({
        id: "src-voice-quantu",
        bookTitleVi: "Quản Tử · Nội Nghiệp",
        chapterVi: "Tâm tĩnh khí lý (8 trang A5)",
        quoteVi: "Khi tâm lắng xuống thì hơi thở trở nên êm sâu và có trật tự; điều chỉnh hơi thở là cách nhanh nhất để lấy lại sự điềm tĩnh.",
        excerptNoteVi: "Nền tảng của bài tập thở chậm 4–4–6 đi kèm Trạm 4.",
        pdfId: "nhan-tuong-quan-tu-noi-nghiep-pd",
      }),
      Object.freeze({
        id: "src-voice-nhacky",
        bookTitleVi: "Lễ Ký · Nhạc Ký",
        chapterVi: "Âm sắc & trạng thái lòng (8 trang A5)",
        quoteVi: "Âm thanh phát ra khi nóng vội hay mệt mỏi luôn đổi khác lúc bình an — nên nghe trong đúng bối cảnh cuộc trò chuyện.",
        excerptNoteVi: "Nhắc người dùng không kết luận tính cách từ một đoạn giọng ngắn.",
        pdfId: "nhan-tuong-le-ky-nhac-ky-pd",
      }),
    ]),
  }),
});
