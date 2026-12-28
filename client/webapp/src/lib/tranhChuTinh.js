/**
 * Bộ tra cứu Họa Đồ Chủ Tinh thuần tĩnh (0 gọi fetch) — dùng tiếng Việt có dấu chuẩn xác
 * để hiển thị ngay tức thì trên Hoành Phi Chủ Tinh, Bình Phong Tứ Bình và Hộp Ngắm Tranh Lớn.
 */

const WEB = "/oracle-cards/tu-vi/web_ready/";
const FULL = "/oracle-cards/tu-vi/";

function taoThe(slug, file, ten, danhHieu, khiSang, khiLech, laChinhTinh = false) {
  return {
    slug,
    ten,
    danhHieu,
    khiSang,
    khiLech,
    image: `${WEB}${file}`,
    fullImage: `${FULL}${file}`,
    laChinhTinh,
  };
}

export const VO_CHINH_DIEU = taoThe(
  "vo-chinh-dieu",
  "176-vo-chinh-dieu.webp",
  "Vô Chính Diệu",
  "Cung trống đón sáng · Linh hoạt ứng biến",
  "Khả năng soi chiếu, thích nghi nhanh và mượn đúng thế mạnh của hoàn cảnh lẫn người đồng hành.",
  "Dễ bị cuốn theo tiếng nói xung quanh khi chưa neo rõ trục giá trị và nguyên tắc của riêng mình."
);

export const DAI_VAN_KIEM_DO = taoThe(
  "dai-van-kiem-do",
  "10-dai-van-kiem-do.webp",
  "Đại Vận Kiếm Đồ",
  "Ba cổng thời vận · Thuận nhịp mười năm",
  "Biết nhìn xa qua từng chặng mười năm, dứt khoát buông việc cũ để dồn lực đúng cánh cửa đang mở.",
  "Nôn nóng đi ngược mùa vận hoặc giữ chặt cách làm cũ khiến tiêu hao sức lực không cần thiết."
);

export const KET_TAM_AN = taoThe(
  "ket-tam-an",
  "11-ket-tam-an.webp",
  "Kết Tâm An",
  "Tâm định giữa tinh bàn",
  "Biết gom mọi tinh tú quanh một trục tĩnh tại, nhờ đó nhìn rõ biến động mà không rối nhịp.",
  "Lo nghĩ tán loạn hoặc đặt nặng lời phán bên ngoài hơn sự tự quan sát bên trong."
);

export const BAN_DO_TRANH_SAO = {
  // 14 Chính Tinh
  "Tử Vi": taoThe(
    "tu-vi",
    "04-tu-vi.webp",
    "Tử Vi",
    "Đế tinh giữa tinh bàn · Chủ quyền và điều phối",
    "Có tầm nhìn bao quát, trọng phẩm vị, giữ trục cân bằng và dẫn dắt tập thể đi đúng đường.",
    "Dễ cô độc ở trên cao, ôm đồm kiểm soát hoặc ngại lắng nghe góc nhìn trái chiều.",
    true
  ),
  "Thiên Cơ": taoThe(
    "thien-co",
    "47-thien-co.webp",
    "Thiên Cơ",
    "Trục cơ biến · Trí tuệ mưu lược và xoay chuyển",
    "Nhạy bén nắm quy luật, giỏi lập phương án, sắp đặt hệ thống và ứng biến linh hoạt trước biến động.",
    "Suy tính quá nhiều ngã rẽ đến mức chần chừ, khó dừng lại để dứt điểm một lựa chọn.",
    true
  ),
  "Thái Dương": taoThe(
    "thai-duong",
    "06-thai-duong.webp",
    "Thái Dương",
    "Nhật tinh chiếu sáng · Quang minh và phụng sự",
    "Cởi mở, hào sảng, giàu trách nhiệm với cộng đồng và tạo được niềm tin nhờ sự minh bạch.",
    "Lo toan cho người khác quá sức mình, dễ hao tâm vì sĩ diện hoặc quên chăm sóc góc riêng.",
    true
  ),
  "Vũ Khúc": taoThe(
    "vu-khuc",
    "24-vu-khuc.webp",
    "Vũ Khúc",
    "Tài tinh cương nghị · Thực thi và kỷ luật",
    "Quyết đoán, làm việc có nguyên tắc, giỏi gây dựng giá trị thực và giữ vững cam kết dài hạn.",
    "Dễ khô khan khi trao đổi cảm xúc, quá đặt nặng kết quả nên khó nới lỏng với bản thân và người gần.",
    true
  ),
  "Thiên Đồng": taoThe(
    "thien-dong",
    "01-thien-dong.webp",
    "Thiên Đồng",
    "Phúc tinh hòa khí · Hồi phục và nhân hậu",
    "Ôn hòa, giàu lòng đồng cảm, có năng lực xoa dịu căng thẳng và tìm thấy niềm vui trong điều giản dị.",
    "Dễ trì hoãn khi gặp việc khó, ngại đối diện va chạm hoặc chọn vùng an toàn quá lâu.",
    true
  ),
  "Liêm Trinh": taoThe(
    "liem-trinh",
    "48-liem-trinh.webp",
    "Liêm Trinh",
    "Giữ lửa trong khuôn · Chính trực qua mê lộ",
    "Có bản lĩnh giữ kỷ cương, phân biệt rõ đúng sai, vừa giàu sức hút vừa giữ được ranh giới tự trọng.",
    "Dễ tự giam mình trong tiêu chuẩn khắt khe hoặc để cảm xúc dồn nén bộc phát đột ngột.",
    true
  ),
  "Thiên Phủ": taoThe(
    "thien-phu",
    "05-thien-phu.webp",
    "Thiên Phủ",
    "Kho tinh bảo toàn · Ổn định và tích lũy",
    "Đềm đạm, đáng tin cậy, giỏi quản trị nguồn lực, che chở tập thể và xây nền móng bền vững.",
    "Đôi khi quá thận trọng với cái mới, giữ thế thủ chặt nên bỏ lỡ cơ hội bứt phá kịp thời.",
    true
  ),
  "Thái Âm": taoThe(
    "thai-am",
    "07-thai-am.webp",
    "Thái Âm",
    "Nguyệt tinh tinh tế · Chiều sâu và nuôi dưỡng",
    "Sâu lắng, giàu trực giác thẩm mỹ, giỏi chăm chút hậu phương và tích tụ bền bỉ theo năm tháng.",
    "Dễ thu mình suy nghĩ một mình, nhạy cảm quá mức với lời nói và khó buông chuyện cũ.",
    true
  ),
  "Tham Lang": taoThe(
    "tham-lang",
    "03-tham-lang.webp",
    "Tham Lang",
    "Khát vọng sinh trưởng · Khám phá và giao tế",
    "Đa tài, linh hoạt trong giao tiếp, ham học hỏi trải nghiệm mới và biết biến đam mê thành động lực.",
    "Dễ phân tán sức lực vào quá nhiều mục tiêu cùng lúc hoặc khó kiềm chế sự háo hức nhất thời.",
    true
  ),
  "Cự Môn": taoThe(
    "cu-mon",
    "14-cu-mon.webp",
    "Cự Môn",
    "Ám tinh phân biện · Ngôn từ và truy nguyên",
    "Tư duy phản biện sắc sảo, nhìn ra kẽ hở người khác bỏ qua, diễn đạt sâu và thẳng thắn.",
    "Lời nói sắc dễ gây hiểu lầm, hay nghi ngờ động cơ xung quanh nên tự tạo khoảng cách.",
    true
  ),
  "Thiên Tướng": taoThe(
    "thien-tuong",
    "23-thien-tuong.webp",
    "Thiên Tướng",
    "Ấn tinh hộ trì · Công minh và giữ thể diện",
    "Chín chắn, trọng chữ tín, giữ thái độ trung dung, giỏi điều hòa các mối quan hệ và nâng đỡ cộng sự.",
    "Dễ quá bận tâm đến ánh nhìn bên ngoài hoặc chần chừ chọn lập trường khi các bên bất đồng.",
    true
  ),
  "Thiên Lương": taoThe(
    "thien-luong",
    "31-thien-luong.webp",
    "Thiên Lương",
    "Ấm tinh che chở · Chững chạc và nguyên tắc",
    "Điềm tĩnh, từng trải, thích làm chỗ dựa cho người khác và giải quyết việc khó bằng lý lẽ ôn tồn.",
    "Dễ mang tâm thế khuyên bảo người khác quá sớm hoặc tự gánh trách nhiệm không thuộc về mình.",
    true
  ),
  "Thất Sát": taoThe(
    "that-sat",
    "28-that-sat.webp",
    "Thất Sát",
    "Tướng tinh tiên phong · Quyết liệt và đột phá",
    "Mạnh mẽ trước thử thách, dám nhận việc mới, hành động nhanh gọn và rèn bản lĩnh qua va chạm thật.",
    "Nóng vội tự mình gánh hết, dễ mệt mỏi vì luôn ở tư thế cảnh giác cao hoặc thiếu khoảng nghỉ.",
    true
  ),
  "Phá Quân": taoThe(
    "pha-quan",
    "16-pha-quan.webp",
    "Phá Quân",
    "Tiên phong đổi mới · Phá cũ dựng mới",
    "Dám thay đổi lối mòn, giàu năng lượng sáng tạo và mở đường ở những giai đoạn chuyển mình lớn.",
    "Dễ đập bỏ khi nền mới chưa kịp dựng vững, hao tổn sức lực do thay đổi quá dồn dập.",
    true
  ),

  // Phụ tinh & bộ sao phổ biến
  "Lộc Tồn": taoThe(
    "loc-ton",
    "02-loc-ton.webp",
    "Lộc Tồn",
    "Kho lộc tự chủ · Giữ gìn và bền bỉ",
    "Có ý thức phòng xa, biết tích lũy chắc chắn và tạo cảm giác an tâm về nền tảng vật chất.",
    "Dễ khép kín trong vùng an toàn, ngại chia sẻ nguồn lực hoặc quá lo lắng khi biến động xảy ra."
  ),
  "Tả Phù": taoThe(
    "ta-phu",
    "151-ta-phu.webp",
    "Tả Phù",
    "Trợ lực bên cạnh · Đồng hành và kết nối",
    "Dễ thu hút người cùng chí hướng, làm việc nhóm nhịp nhàng và biết tận dụng sức mạnh tập thể.",
    "Đôi khi dựa quá nhiều vào sự đồng thuận bên ngoài mà chậm quyết định khi phải đi một mình."
  ),
  "Hữu Bật": taoThe(
    "huu-bat",
    "152-huu-bat.webp",
    "Hữu Bật",
    "Uyển chuyển trợ thế · Xoay xở và nâng đỡ",
    "Khéo léo điều phối, nhìn thấy chi tiết phụ giúp tổng thể trơn tru và ứng xử mềm dẻo.",
    "Dễ phân tâm vì nhiều việc song song hoặc nhận thêm phần việc của người khác."
  ),
  "Văn Xương": taoThe(
    "van-xuong",
    "153-van-xuong.webp",
    "Văn Xương",
    "Văn tinh khuôn phép · Học thuật và mạch lạc",
    "Sắc nét trong chữ nghĩa, trật tự tư duy rõ ràng, giỏi đúc kết tri thức thành cấu trúc bền vững.",
    "Dễ cầu toàn về câu chữ, đặt nặng quy chuẩn lý thuyết hơn nhịp linh hoạt của đời sống."
  ),
  "Văn Khúc": taoThe(
    "van-khuc",
    "154-van-khuc.webp",
    "Văn Khúc",
    "Tài hoa mềm dẻo · Biểu đạt và cảm thụ",
    "Giàu nhạy cảm nghệ thuật, giao tiếp duyên dáng và dễ chạm tới lòng người bằng sự tinh tế.",
    "Cảm xúc lên xuống theo môi trường, dễ bị cuốn theo sự tán thưởng hoặc phiền lòng vì tiểu tiết."
  ),
  "Thiên Khôi": taoThe(
    "thien-khoi",
    "32-thien-khoi.webp",
    "Thiên Khôi",
    "Quý nhân dương · Điểm tựa sáng rõ",
    "Dễ gặp người đi trước mở lời đúng lúc khi bản thân giữ thái độ thẳng thắn và cầu thị.",
    "Tránh ỷ lại vào sự ưu ái sẵn có mà quên rèn năng lực tự thân vững chắc."
  ),
  "Thiên Việt": taoThe(
    "thien-viet",
    "22-thien-viet.webp",
    "Thiên Việt",
    "Quý nhân âm · Cơ duyên thầm lặng",
    "Hay nhận được sự hỗ trợ âm thầm ở bước ngoặt quan trọng nhờ đối đãi tử tế và kín kẽ.",
    "Đừng chờ người khác đoán ý thay mình; hãy nói rõ điều bạn cần."
  ),
  "Thiên Mã": taoThe(
    "thien-ma",
    "50-thien-ma.webp",
    "Thiên Mã",
    "Dịch mã chuyển động · Mở biên và xê dịch",
    "Mở mang tốt qua di chuyển, đổi môi trường, kết nối xa và nắm bắt nhịp cơ hội mới.",
    "Dễ vội vã đổi hướng trước khi kịp gặt quả ở nơi hiện tại."
  ),
  "Đào Hoa": taoThe(
    "dao-hoa",
    "42-dao-hoa.webp",
    "Đào Hoa",
    "Duyên sắc và thiện cảm · Sức hút tự nhiên",
    "Tạo được ấn tượng ấm áp, dễ kết nối nhân duyên và làm đẹp không gian sống lẫn công việc.",
    "Cần giữ ranh giới tỉnh táo trước các mối quan hệ chỉ hào nhoáng bề ngoài."
  ),
  "Hồng Loan": taoThe(
    "hong-loan-thien-hi",
    "18-hong-loan-thien-hi.webp",
    "Hồng Loan",
    "Tin vui và gắn kết · Nhịp ấm gia đạo",
    "Khơi gợi sự trân trọng cái đẹp, tình cảm ấm áp và những dịp sum vầy đáng nhớ.",
    "Tránh kỳ vọng tuyệt đối vào người khác khiến những va chạm nhỏ trở nên nặng nề."
  ),
  "Kình Dương": taoThe(
    "kinh-duong",
    "149-kinh-duong.webp",
    "Kình Dương",
    "Mũi nhọn quyết đoán · Dũng khí và sức bật",
    "Dứt khoát hành động khi người khác còn do dự, có sức bật mạnh trước hoàn cảnh cạnh tranh.",
    "Dễ nóng nảy cắt đứt quá nhanh, cần học nhịp dừng trước khi phản ứng."
  ),
  "Đà La": taoThe(
    "da-la",
    "150-da-la.webp",
    "Đà La",
    "Chậm rãi xoay vòng · Độ lì và chiều sâu",
    "Bền bỉ nghiền ngẫm, chịu được áp lực dai dẳng và đi sâu đến tận gốc rễ vấn đề.",
    "Dễ vướng vòng lặp suy nghĩ hoặc dây dưa khó kết thúc một việc đã đến lúc khép."
  ),
  "Linh Tinh": taoThe(
    "linh-tinh",
    "25-linh-tinh.webp",
    "Linh Tinh",
    "Ngọn lửa thầm · Nhạy bén và bừng sáng",
    "Phản xạ tinh nhạy, giữ được nội lực tập trung khi theo đuổi mục tiêu dài hạn.",
    "Dễ bồn chồn bên trong nhưng ít nói ra, nên có khoảng xả căng thẳng đều đặn."
  ),
  "Địa Không": taoThe(
    "dia-khong",
    "29-dia-khong.webp",
    "Địa Không",
    "Khoảng trống sáng tạo · Phá vỡ lối cũ",
    "Tư duy thoáng rộng, dễ nhìn thấy giải pháp phi truyền thống ngoài khuôn mẫu sẵn có.",
    "Dễ hụt nhịp với những ràng buộc thực tế như thời gian, ngân sách và tiến độ chi tiết."
  ),
  "Địa Kiếp": taoThe(
    "dia-kiep",
    "30-dia-kiep.webp",
    "Địa Kiếp",
    "Va đập thức tỉnh · Bản lĩnh qua đổi thay",
    "Khi đi qua biến động, biết bỏ bớt phần thừa và trưởng thành sâu sắc hơn nhiều người.",
    "Dễ quyết định mạnh tay trong lúc cảm xúc cao, nên kiểm lại phương án dự phòng."
  ),
};

export const CHINH_TINH_LIST = Object.values(BAN_DO_TRANH_SAO).filter((x) => x.laChinhTinh);

function tenSaoSach(raw) {
  return String(raw || "").trim();
}

function timCung(muoiHai, maCung) {
  if (!Array.isArray(muoiHai) || !maCung) return null;
  return muoiHai.find((c) => c.cung === maCung) || null;
}

function layChinhTinhTrongCung(cung, boQua = new Set()) {
  const ds = Array.isArray(cung?.sao) ? cung.sao.map(tenSaoSach) : [];
  const chinh = ds.find((t) => BAN_DO_TRANH_SAO[t]?.laChinhTinh && !boQua.has(BAN_DO_TRANH_SAO[t].slug));
  if (chinh) return { the: BAN_DO_TRANH_SAO[chinh], dsSao: ds };
  const batKy = ds.find((t) => BAN_DO_TRANH_SAO[t] && !boQua.has(BAN_DO_TRANH_SAO[t].slug));
  if (batKy) return { the: BAN_DO_TRANH_SAO[batKy], dsSao: ds };
  return { the: null, dsSao: ds };
}

/**
 * Lấy bức họa Chủ Tinh cung Mệnh để trưng trên Hoành Phi Đôi đầu màn kết quả.
 */
export function tranhChuTinhMenh(muoiHai) {
  const menh = timCung(muoiHai, "menh");
  if (!menh) return { ...KET_TAM_AN, cungTen: "Mệnh", dsSao: [], muonSao: false, phuTinh: "" };

  const dsSao = Array.isArray(menh.sao) ? menh.sao.map(tenSaoSach).filter(Boolean) : [];
  if (menh.muon_sao || !dsSao.length) {
    return {
      ...VO_CHINH_DIEU,
      cungTen: menh.ten || "Mệnh",
      dsSao,
      muonSao: true,
      phuTinh: "Mệnh Vô Chính Diệu",
    };
  }

  const dsChinh = dsSao.filter((t) => BAN_DO_TRANH_SAO[t]?.laChinhTinh);
  const { the } = layChinhTinhTrongCung(menh);
  const chon = the || KET_TAM_AN;
  const phuTinh = dsChinh.length >= 2 ? `${dsChinh.slice(0, 2).join(" · ")} đồng cung` : chon.ten;

  return {
    ...chon,
    cungTen: menh.ten || "Mệnh",
    dsSao,
    muonSao: false,
    phuTinh,
  };
}

/**
 * Chọn 4 bức tranh không trùng lặp cho 4 tấm Bình Phong Tứ Bình.
 * Tấm thứ IV (nam_nay / giai đoạn hiện tại) ưu tiên Đại Vận Kiếm Đồ khi trùng cung hoặc không có dữ liệu cung.
 */
export function bonTranhBinhPhong(bonThe, muoiHai) {
  const theList = Array.isArray(bonThe) ? bonThe : [];
  const daDung = new Set();
  const cungTruoc = new Set();
  const duPhong = [
    DAI_VAN_KIEM_DO,
    VO_CHINH_DIEU,
    KET_TAM_AN,
    BAN_DO_TRANH_SAO["Tử Vi"],
    BAN_DO_TRANH_SAO["Thiên Phủ"],
  ];

  return theList.map((the, idx) => {
    const laTheCuoi = the.ma === "nam_nay" || idx === 3;
    const cung = timCung(muoiHai, the.cung_goc);
    const trungCung = !!(the.cung_goc && cungTruoc.has(the.cung_goc));
    if (the.cung_goc) cungTruoc.add(the.cung_goc);

    let chon = null;
    if (laTheCuoi && (trungCung || !cung) && !daDung.has(DAI_VAN_KIEM_DO.slug)) {
      chon = DAI_VAN_KIEM_DO;
    } else if (cung) {
      if (cung.muon_sao || !cung.sao?.length) {
        chon = !daDung.has(VO_CHINH_DIEU.slug) ? VO_CHINH_DIEU : KET_TAM_AN;
      } else {
        chon = layChinhTinhTrongCung(cung, daDung).the;
      }
    }

    if (!chon || daDung.has(chon.slug)) {
      chon = duPhong.find((item) => item && !daDung.has(item.slug)) || KET_TAM_AN;
    }
    daDung.add(chon.slug);

    return {
      ...chon,
      cungTen: cung?.ten || the.tieu_de || "Lá số",
      dsSao: Array.isArray(cung?.sao) ? cung.sao.map(tenSaoSach).filter(Boolean) : [],
      muonSao: Boolean(cung?.muon_sao),
    };
  });
}
