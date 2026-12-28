/**
 * Bộ tra cứu tranh sao thuần tĩnh (không gọi mạng) — lời Việt tự nhiên, dễ hiểu,
 * dùng ngay trên khung đầu màn kết quả, bốn tấm bình phong và hộp xem tranh lớn.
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
  "Cung không có sao chính · Mềm dẻo theo hoàn cảnh",
  "Khéo thích nghi, nhìn thấy được thế hay của người xung quanh và dễ hòa nhập ở môi trường mới.",
  "Dễ nghiêng theo lời người khác khi chưa tự đứng vững trên nguyên tắc của riêng mình."
);

export const DAI_VAN_KIEM_DO = taoThe(
  "dai-van-kiem-do",
  "10-dai-van-kiem-do.webp",
  "Đại Vận Kiếm Đồ",
  "Ba chặng thời vận · Nhịp bước mười năm",
  "Biết nhìn xa theo từng chặng mười năm, dứt khoát khép việc cũ để dồn sức vào cơ hội trước mắt.",
  "Nôn nóng đi trước thời điểm hoặc cố giữ nếp cũ khiến dễ hao sức mà chưa ra kết quả."
);

export const KET_TAM_AN = taoThe(
  "ket-tam-an",
  "11-ket-tam-an.webp",
  "Kết Tâm An",
  "Giữ lòng vững giữa vòng sao",
  "Biết giữ tâm bình tĩnh giữa lúc mọi chuyện xoay vần, nhờ vậy nhìn rõ tình thế mà không vội rối.",
  "Hay lo nghĩ lan man hoặc để ý lời bàn tán bên ngoài hơn sự tỉnh táo của chính mình."
);

export const BAN_DO_TRANH_SAO = {
  // 14 Chính Tinh
  "Tử Vi": taoThe(
    "tu-vi",
    "04-tu-vi.webp",
    "Tử Vi",
    "Sao đứng đầu · Bao quát và điều phối",
    "Có tầm nhìn rộng, giữ thể diện, biết cân bằng các bên và đứng mũi chịu sào cho tập thể.",
    "Dễ thấy cô đơn ở vị trí cao, thích tự mình quyết hết hoặc ngại nghe lời trái tai.",
    true
  ),
  "Thiên Cơ": taoThe(
    "thien-co",
    "47-thien-co.webp",
    "Thiên Cơ",
    "Đầu óc linh hoạt · Khéo tính và xoay xở",
    "Nhạy với thời cuộc, giỏi sắp xếp đường đi nước bước và xử lý nhanh khi tình hình thay đổi.",
    "Tính toán quá nhiều ngã rẽ nên dễ do dự, khó chốt hẳn một hướng để làm tới cùng.",
    true
  ),
  "Thái Dương": taoThe(
    "thai-duong",
    "06-thai-duong.webp",
    "Thái Dương",
    "Ánh mặt trời · Quang minh và gánh vác",
    "Sống thoáng, ngay thẳng, hay lo cho người khác và dễ tạo lòng tin nhờ sự rõ ràng.",
    "Ôm nhiều việc chung quá sức, dễ mệt vì sĩ diện hoặc quên chăm lo cho riêng mình.",
    true
  ),
  "Vũ Khúc": taoThe(
    "vu-khuc",
    "24-vu-khuc.webp",
    "Vũ Khúc",
    "Sao tiền bạc · Cứng cỏi và giữ chữ tín",
    "Làm việc dứt khoát, coi trọng kết quả thực chất, giỏi gây dựng của ăn của để và rất bền chí.",
    "Lời ăn tiếng nói dễ thẳng thừng quá mức, nặng chuyện được mất nên khó thả lỏng với người thân.",
    true
  ),
  "Thiên Đồng": taoThe(
    "thien-dong",
    "01-thien-dong.webp",
    "Thiên Đồng",
    "Sao phúc lộc · Dễ gần và nhân hậu",
    "Ôn hòa, hay thương người, giỏi làm dịu chỗ căng thẳng và biết vui với những điều bình dị.",
    "Dễ lần lữa khi gặp việc khó, ngại va chạm hoặc quen sống yên ổn mà ngại bước ra thử sức.",
    true
  ),
  "Liêm Trinh": taoThe(
    "liem-trinh",
    "48-liem-trinh.webp",
    "Liêm Trinh",
    "Giữ lửa trong khuôn · Thẳng thắn mà tự trọng",
    "Rạch ròi đúng sai, giữ nề nếp tốt, vừa có duyên thu hút vừa biết giữ ranh giới với người quanh.",
    "Dễ tự gò mình quá chặt trong những đòi hỏi khắt khe; lúc dồn nén lâu ngày dễ nóng nảy đột ngột.",
    true
  ),
  "Thiên Phủ": taoThe(
    "thien-phu",
    "05-thien-phu.webp",
    "Thiên Phủ",
    "Kho tàng vững chắc · Chín chắn và giữ của",
    "Điềm đạm, đáng tin, khéo thu vén tiền nong, lo cho gia đình và gây dựng nền móng bền vững.",
    "Đôi khi quá dè chừng với cái mới, giữ thế phòng thân chặt quá nên lỡ nhịp cơ hội.",
    true
  ),
  "Thái Âm": taoThe(
    "thai-am",
    "07-thai-am.webp",
    "Thái Âm",
    "Ánh trăng sâu lắng · Tinh tế và biết vun vén",
    "Sống có chiều sâu, có mắt thẩm mỹ, khéo lo hậu phương và bền bỉ gom góp từng chút một.",
    "Hay giữ kín tâm sự, dễ chạnh lòng vì câu nói vô tình và khó quên chuyện cũ.",
    true
  ),
  "Tham Lang": taoThe(
    "tham-lang",
    "03-tham-lang.webp",
    "Tham Lang",
    "Ưa trải nghiệm · Nhanh nhạy và giàu sức hút",
    "Tháo vát nhiều việc, khéo chuyện trò, thích học hỏi điều mới và giàu sinh khí.",
    "Dễ ham nhiều thứ cùng lúc khiến sức bị phân tán, khó giữ mình khi quá hào hứng.",
    true
  ),
  "Cự Môn": taoThe(
    "cu-mon",
    "14-cu-mon.webp",
    "Cự Môn",
    "Sắc về lời nói · Thích tìm tới ngọn ngành",
    "Nhìn ra chỗ chưa ổn mà người khác bỏ sót, ăn nói rõ ràng, giỏi phân tích sâu từng chuyện.",
    "Lời nói sắc dễ làm mất lòng, hay nghi ngại ý tốt của người quanh nên tự tạo khoảng cách.",
    true
  ),
  "Thiên Tướng": taoThe(
    "thien-tuong",
    "23-thien-tuong.webp",
    "Thiên Tướng",
    "Ấn tín hộ trì · Đàng hoàng và trọng chữ tín",
    "Chín chắn, giữ lời, cư xử công bằng, giỏi dung hòa đôi bên và nâng đỡ người làm cùng.",
    "Dễ quá để ý người ngoài nghĩ gì hoặc chần chừ chọn bên khi đôi đường bất đồng.",
    true
  ),
  "Thiên Lương": taoThe(
    "thien-luong",
    "31-thien-luong.webp",
    "Thiên Lương",
    "Bóng che chở · Điềm tĩnh và từng trải",
    "Chững chạc, thích làm chỗ dựa cho người khác và giải quyết việc rối bằng lời lẽ ôn tồn.",
    "Dễ nói giọng dạy bảo khi người ta chưa cần, hoặc hay ôm phần lo lắng không thuộc về mình.",
    true
  ),
  "Thất Sát": taoThe(
    "that-sat",
    "28-that-sat.webp",
    "Thất Sát",
    "Khí phách tiên phong · Quyết liệt và mạnh mẽ",
    "Vững vàng trước thử thách, dám nhận việc mới, làm nhanh gọn và càng qua va chạm càng cứng cáp.",
    "Nóng vội tự mình gánh hết, luôn căng thẳng đề phòng nên dễ kiệt sức vì thiếu lúc nghỉ.",
    true
  ),
  "Phá Quân": taoThe(
    "pha-quan",
    "16-pha-quan.webp",
    "Phá Quân",
    "Dám phá lối cũ · Mở đường đổi mới",
    "Không ngại thay đổi, giàu ý tưởng táo bạo và làm tốt khi cần dựng lại từ đầu.",
    "Dễ bỏ cái cũ lúc nền mới chưa vững, đổi hướng dồn dập quá nên tốn công tốn của.",
    true
  ),

  // Phụ tinh & bộ sao phổ biến
  "Lộc Tồn": taoThe(
    "loc-ton",
    "02-loc-ton.webp",
    "Lộc Tồn",
    "Của để dành · Chắc chắn và phòng xa",
    "Biết lo xa, chịu khó chắt chiu và tạo cảm giác vững chãi về chuyện cơm áo gạo tiền.",
    "Dễ khép mình quá kỹ, ngại chia sẻ hoặc quá lo âu mỗi khi tiền bạc xê dịch."
  ),
  "Tả Phù": taoThe(
    "ta-phu",
    "151-ta-phu.webp",
    "Tả Phù",
    "Người trợ lực · Có bạn đồng hành",
    "Dễ gặp người cùng chí hướng, làm chung với tập thể ăn ý và biết san sẻ công việc.",
    "Đôi lúc trông chờ quá nhiều vào sự tán đồng của người khác mà chậm tự quyết."
  ),
  "Hữu Bật": taoThe(
    "huu-bat",
    "152-huu-bat.webp",
    "Hữu Bật",
    "Khéo xoay xở · Nâng đỡ âm thầm",
    "Nhìn ra chỗ còn thiếu để bù đắp, thu xếp công việc trôi chảy và ứng xử mềm mỏng.",
    "Dễ phân tâm vì ôm nhiều việc nhỏ hoặc làm thay luôn phần người khác."
  ),
  "Văn Xương": taoThe(
    "van-xuong",
    "153-van-xuong.webp",
    "Văn Xương",
    "Sáng về chữ nghĩa · Ngăn nắp và mạch lạc",
    "Sắc sảo chuyện học hành giấy tờ, đầu óc rành mạch, giỏi đúc kết kinh nghiệm thành bài bản.",
    "Dễ cầu toàn từng câu chữ, quá cứng nhắc theo sách vở mà thiếu độ mềm với đời thực."
  ),
  "Văn Khúc": taoThe(
    "van-khuc",
    "154-van-khuc.webp",
    "Văn Khúc",
    "Khéo ăn nói · Nhạy cảm nghệ thuật",
    "Ăn nói có duyên, giàu cảm xúc, dễ gây thiện cảm và cảm nhận cái đẹp rất tinh.",
    "Tâm trạng dễ đổi theo xung quanh, hay bận lòng vì lời khen chê hay chuyện nhỏ."
  ),
  "Thiên Khôi": taoThe(
    "thien-khoi",
    "32-thien-khoi.webp",
    "Thiên Khôi",
    "Người nâng đỡ · Chỗ dựa sáng rõ",
    "Dễ gặp người đi trước chỉ đường đúng lúc khi bản thân sống thẳng và chịu học hỏi.",
    "Tránh ỷ vào sự giúp đỡ sẵn có mà lơ là việc tự rèn tay nghề cho vững."
  ),
  "Thiên Việt": taoThe(
    "thien-viet",
    "22-thien-viet.webp",
    "Thiên Việt",
    "Cơ duyên thầm lặng · Có người đỡ đúng lúc",
    "Vào bước ngoặt thường có người lặng lẽ gỡ giúp nhờ cách ăn ở tử tế, kín đáo.",
    "Đừng ngồi chờ người khác tự hiểu ý mình; lúc cần giúp hãy mở lời rõ ràng."
  ),
  "Thiên Mã": taoThe(
    "thien-ma",
    "50-thien-ma.webp",
    "Thiên Mã",
    "Ưa xê dịch · Mở đường đi xa",
    "Gặp nhiều thuận lợi khi đổi chỗ làm, đi công tác xa, giao lưu rộng và đón cơ hội mới.",
    "Dễ vội chuyển sang việc khác trước khi kịp thu thành quả ở chỗ đang làm."
  ),
  "Đào Hoa": taoThe(
    "dao-hoa",
    "42-dao-hoa.webp",
    "Đào Hoa",
    "Có duyên ngầm · Dễ tạo thiện cảm",
    "Dễ được người khác quý mến ngay lần đầu gặp, khéo chăm chút nhà cửa và công việc cho đẹp mắt.",
    "Cần tỉnh táo giữ ranh giới trước những mối quan hệ chỉ hào nhoáng bề ngoài."
  ),
  "Hồng Loan": taoThe(
    "hong-loan-thien-hi",
    "18-hong-loan-thien-hi.webp",
    "Hồng Loan",
    "Tin vui gia đạo · Gắn kết lứa đôi",
    "Yêu thích sự ấm áp, coi trọng tình cảm và dễ gặp những dịp sum họp vui vẻ trong nhà.",
    "Tránh đặt kỳ vọng quá tròn đầy vào người kia kẻo chuyện nhỏ cũng thành nặng nề."
  ),
  "Kình Dương": taoThe(
    "kinh-duong",
    "149-kinh-duong.webp",
    "Kình Dương",
    "Thẳng như mũi giáo · Dám làm dám chịu",
    "Dứt khoát hành động khi người khác còn ngại ngần, có sức bật mạnh trước cảnh cạnh tranh.",
    "Dễ nóng nảy nói lời cắt đứt quá nhanh, nên chậm lại một nhịp trước khi phản ứng."
  ),
  "Đà La": taoThe(
    "da-la",
    "150-da-la.webp",
    "Đà La",
    "Chậm mà chắc · Có độ lì và chiều sâu",
    "Chịu khó nghiền ngẫm kỹ lưỡng, giữ được sức bền khi việc khó và thích làm tới nơi tới chốn.",
    "Dễ nghĩ quẩn quanh không dứt ra được, hoặc chần chừ khép lại chuyện đã qua."
  ),
  "Linh Tinh": taoThe(
    "linh-tinh",
    "25-linh-tinh.webp",
    "Linh Tinh",
    "Ngọn lửa âm ỉ · Nhạy bén và bền tâm",
    "Nhìn nhanh, phản ứng sắc, giữ được sự tập trung sâu khi theo đuổi mục tiêu dài ngày.",
    "Hay bồn chồn trong lòng nhưng ít nói ra, nên tìm cách nghỉ ngơi cho đầu óc được nhẹ."
  ),
  "Địa Không": taoThe(
    "dia-khong",
    "29-dia-khong.webp",
    "Địa Không",
    "Nghĩ khác số đông · Thoát khỏi lối mòn",
    "Đầu óc khoáng đạt, dễ tìm ra cách làm mới mẻ mà người theo nếp cũ không nghĩ tới.",
    "Dễ hụt hơi với những việc đòi hỏi bám sát giờ giấc, tiền nong và giấy tờ lặt vặt."
  ),
  "Địa Kiếp": taoThe(
    "dia-kiep",
    "30-dia-kiep.webp",
    "Địa Kiếp",
    "Tôi luyện qua va vấp · Chững lại mà sâu hơn",
    "Đi qua biến động giúp biết buông thứ không cần thiết và chín chắn hơn hẳn.",
    "Lúc cảm xúc dâng cao dễ quyết quá mạnh tay; nên chừa lại đường lùi an toàn."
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
 * Lấy tranh sao chính cung Mệnh để trưng ngay đầu màn kết quả.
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
 * Chọn 4 bức tranh không trùng nhau cho bốn tấm bình phong kết quả.
 * Tấm thứ tư ưu tiên Đại Vận Kiếm Đồ khi trùng cung hoặc thiếu dữ liệu cung.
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
