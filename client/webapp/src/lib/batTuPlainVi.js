/**
 * Lớp diễn giải đời thường (Tầng 1 — ADR-0052) cho trang Bát Tự.
 * Thuần tính toán, 0-LLM, không xếp hạng hơn–kém, không đoán vận (ADR-0037).
 * Mọi thuật ngữ Hán–Việt và trích dẫn cổ thư công cộng được đặt ở ngăn kéo Tầng 3.
 */

export const THAP_THAN_PLAIN_VI = Object.freeze({
  "Bản thân": {
    label: "Tâm điểm bản thân",
    hint: "Điểm neo để đối chiếu các yếu tố còn lại trong lá số.",
    group: "tu_chu",
  },
  "Nhật Chủ": {
    label: "Tâm điểm bản thân",
    hint: "Điểm neo để đối chiếu các yếu tố còn lại trong lá số.",
    group: "tu_chu",
  },
  "Tỷ Kiên": {
    label: "Tự chủ, giữ nhịp riêng",
    hint: "Thích tự quyết và giữ ranh giới cá nhân rõ ràng.",
    group: "tu_chu",
  },
  "Tỉ Kiên": {
    label: "Tự chủ, giữ nhịp riêng",
    hint: "Thích tự quyết và giữ ranh giới cá nhân rõ ràng.",
    group: "tu_chu",
  },
  "Kiếp Tài": {
    label: "Chia sẻ & cạnh tranh",
    hint: "Dễ tạo động lực khi làm cùng người khác nhưng cần rõ ranh nguồn lực.",
    group: "tu_chu",
  },
  "Thực Thần": {
    label: "Biểu đạt êm, làm thành phẩm",
    hint: "Thiên về tạo ra sản phẩm đều tay, dễ chịu và bền nhịp.",
    group: "bieu_dat",
  },
  "Thương Quan": {
    label: "Sáng tạo & phản biện",
    hint: "Nhạy với điểm bất hợp lý, thích thử cách làm mới khác lối cũ.",
    group: "bieu_dat",
  },
  "Chính Tài": {
    label: "Quản lý nguồn lực bền",
    hint: "Chú trọng kế hoạch rõ ràng, tiết kiệm và giữ nền tài chính ổn định.",
    group: "nguon_luc",
  },
  "Thiên Tài": {
    label: "Nhạy với cơ hội rộng",
    hint: "Dễ nhìn ra dòng chảy bên ngoài và linh hoạt xoay chuyển nguồn lực.",
    group: "nguon_luc",
  },
  "Chính Quan": {
    label: "Kỷ luật & trách nhiệm",
    hint: "Tôn trọng khuôn khổ, cam kết rõ ràng và dễ hợp với vai trò điều phối.",
    group: "ky_luat",
  },
  "Thất Sát": {
    label: "Chịu áp lực & quyết nhanh",
    hint: "Phản ứng nhanh trước biến động, cần khoảng nghỉ để tránh căng kéo dài.",
    group: "ky_luat",
  },
  "Thiên Quan": {
    label: "Chịu áp lực & quyết nhanh",
    hint: "Phản ứng nhanh trước biến động, cần khoảng nghỉ để tránh căng kéo dài.",
    group: "ky_luat",
  },
  "Chính Ấn": {
    label: "Học hỏi & nạp lại năng lượng",
    hint: "Có xu hướng đọc kỹ, tiếp thu nền tảng vững trước khi hành động.",
    group: "hoc_hoi",
  },
  "Thiên Ấn": {
    label: "Tư duy khác lối & tự nghiên cứu",
    hint: "Thích đào sâu câu hỏi riêng lẻ và tiếp nhận tri thức theo trực giác hệ thống.",
    group: "hoc_hoi",
  },
  "Kiêu Thần": {
    label: "Tư duy khác lối & tự nghiên cứu",
    hint: "Thích đào sâu câu hỏi riêng lẻ và tiếp nhận tri thức theo trực giác hệ thống.",
    group: "hoc_hoi",
  },
});

export const DAY_MASTER_METAPHOR_VI = Object.freeze({
  "Giáp": "Cây lớn giữa rừng — ưa thẳng thắn, muốn đứng vững và vươn dài.",
  "Ất": "Cỏ leo mềm dẻo — linh hoạt thích nghi, bền bỉ nương theo hoàn cảnh.",
  "Bính": "Nắng ban ngày — cởi mở, lan năng lượng nhanh ra xung quanh.",
  "Đinh": "Ngọn đèn đêm — tập trung, tinh tế và soi kỹ chi tiết nhỏ.",
  "Mậu": "Đất đồi vững chãi — giữ nhịp ổn định, chậm đổi nhưng chắc nền.",
  "Kỷ": "Đất ẩm vườn nhà — kín đáo, bao dung và thiên về chăm bồi từng bước.",
  "Canh": "Kim loại thô — dứt khoát, rành mạch và ưu tiên giải quyết thẳng vấn đề.",
  "Tân": "Trang sức tinh luyện — để ý chuẩn mực, thẩm mỹ và cảm nhận sắc nét.",
  "Nhâm": "Sông lớn chảy xa — thích không gian rộng, kết nối và xoay chuyển liên tục.",
  "Quý": "Mưa sương thấm chậm — nhạy cảm, quan sát sâu và nuôi dưỡng lặng lẽ.",
});

export const DUNG_THAN_PLAIN_LABELS = Object.freeze({
  dung: Object.freeze({
    title: "Hành giúp cân bằng",
    classical: "Dụng thần",
    defaultNote: "Yếu tố giúp tổng thể bớt lệch khi đọc theo quy chiếu cổ truyền.",
  }),
  hy: Object.freeze({
    title: "Hành hỗ trợ thêm",
    classical: "Hỉ thần",
    defaultNote: "Yếu tố bồi đắp nhẹ cho hướng cân bằng chính.",
  }),
  ky: Object.freeze({
    title: "Hành dễ quá tải",
    classical: "Kỵ thần",
    defaultNote: "Nhóm dễ đẩy độ lệch lên cao — nên lưu ý tiết chế, không phải phán xấu.",
  }),
});

export const FIVE_AXIS_META = Object.freeze([
  { key: "tu_chu", label: "Tự chủ & nhịp riêng", classical: "Tỷ – Kiếp" },
  { key: "bieu_dat", label: "Biểu đạt & thành phẩm", classical: "Thực – Thương" },
  { key: "nguon_luc", label: "Quản lý nguồn lực", classical: "Tài tinh" },
  { key: "ky_luat", label: "Kỷ luật & áp lực", classical: "Quan – Sát" },
  { key: "hoc_hoi", label: "Học hỏi & nạp lại", classical: "Ấn tinh" },
]);

const GROUP_FIELD_MAP = Object.freeze({
  tu_chu: "ti_kiep",
  bieu_dat: "thuc_thuong",
  nguon_luc: "tai",
  ky_luat: "quan_sat",
  hoc_hoi: "an",
});

// Ngũ hành tương sinh/khắc để suy ra 5 nhóm khi thiếu `do_theo_nhom`.
const ELEMENT_ORDER = Object.freeze(["mộc", "hỏa", "thổ", "kim", "thủy"]);

function finiteNonNeg(value) {
  if (typeof value !== "number" || !Number.isFinite(value) || value < 0) return 0;
  return value;
}

function normElement(el) {
  const s = String(el || "").trim().toLowerCase();
  return ELEMENT_ORDER.includes(s) ? s : "";
}

function groupElementsRelativeTo(dmEl) {
  const idx = ELEMENT_ORDER.indexOf(normElement(dmEl));
  if (idx < 0) return null;
  return {
    tu_chu: ELEMENT_ORDER[idx],
    bieu_dat: ELEMENT_ORDER[(idx + 1) % 5],
    nguon_luc: ELEMENT_ORDER[(idx + 2) % 5],
    ky_luat: ELEMENT_ORDER[(idx + 3) % 5],
    hoc_hoi: ELEMENT_ORDER[(idx + 4) % 5],
  };
}

function capElement(el) {
  const s = String(el || "").trim();
  if (!s) return "";
  return s.charAt(0).toUpperCase() + s.slice(1);
}

/** Chuyển tên Thập Thần Hán–Việt sang nhãn đời thường (luôn trả chuỗi sạch). */
export function plainThapThan(name) {
  const key = String(name || "").replace(/\s*\([^)]+\)\s*$/, "").trim();
  if (!key) return "Yếu tố chưa rõ";
  return THAP_THAN_PLAIN_VI[key]?.label || key;
}

/** Giải thích ngắn 1 câu đời thường cho một nhãn Thập Thần. */
export function plainThapThanHint(name) {
  const key = String(name || "").replace(/\s*\([^)]+\)\s*$/, "").trim();
  return THAP_THAN_PLAIN_VI[key]?.hint || "";
}

/** Làm tròn tổng 5 trục về đúng 100% theo phương pháp phần dư lớn nhất. */
function roundTo100(rawEntries) {
  const total = rawEntries.reduce((s, e) => s + e.raw, 0);
  if (!(total > 0) || !Number.isFinite(total)) return null;
  const exact = rawEntries.map((e, idx) => {
    const pct = (e.raw / total) * 100;
    const floor = Math.floor(pct);
    return { ...e, idx, pct, floor, rem: pct - floor };
  });
  let remainder = 100 - exact.reduce((s, e) => s + e.floor, 0);
  const byRem = [...exact].sort((a, b) => (b.rem - a.rem) || (a.idx - b.idx));
  for (let i = 0; i < byRem.length && remainder > 0; i += 1) {
    byRem[i].floor += 1;
    remainder -= 1;
  }
  return exact.map((e) => ({
    key: e.key,
    label: e.label,
    classical: e.classical,
    percent: e.floor,
  }));
}

/** Tách phổ 5 trục khí chất đời thường, tổng luôn đúng 100%. */
export function computeFiveAxisPlainSpectrum(batTuData) {
  const dma = batTuData?.ngu_hanh?.day_master_assessment;
  const doTheoNhom = dma?.do_theo_nhom;
  const counts = batTuData?.ngu_hanh?.counts;
  const dmEl = batTuData?.tu_tru?.day_master?.element || dma?.day_master_element;

  let rawEntries = null;
  if (doTheoNhom && typeof doTheoNhom === "object") {
    const candidate = FIVE_AXIS_META.map((m) => ({
      ...m,
      raw: finiteNonNeg(doTheoNhom[GROUP_FIELD_MAP[m.key]]),
    }));
    if (candidate.reduce((s, e) => s + e.raw, 0) > 0) rawEntries = candidate;
  }
  if (!rawEntries && counts && typeof counts === "object") {
    const rel = groupElementsRelativeTo(dmEl);
    if (rel) {
      const candidate = FIVE_AXIS_META.map((m) => ({
        ...m,
        raw: finiteNonNeg(counts[rel[m.key]]),
      }));
      if (candidate.reduce((s, e) => s + e.raw, 0) > 0) rawEntries = candidate;
    }
  }
  if (!rawEntries) return [];
  return roundTo100(rawEntries) || [];
}

/** Mô tả cán cân lực tổng thể bằng lời phổ thông, tránh gọi "mạnh tốt / yếu xấu". */
export function plainBalanceLine(dma) {
  if (!dma || typeof dma !== "object") return "";
  const pct = typeof dma.ty_le_phe_minh === "number" && Number.isFinite(dma.ty_le_phe_minh)
    ? `khoảng ${Math.min(100, Math.max(0, Math.round(dma.ty_le_phe_minh)))}%`
    : "";
  if (dma.khoang_giua) {
    return `Nền năng lượng đang ở vùng giữa (${pct || "sát ngưỡng"}), nên có thể đọc song song hai hướng cân bằng mà không chốt cứng một phía.`;
  }
  if (dma.strength_tag === "strong") {
    return `Nhóm cùng phe đang chiếm phần nhỉnh hơn (${pct || "trên mốc tham chiếu"}), thiên về chủ động và dễ hợp với việc có đầu ra rõ ràng.`;
  }
  if (dma.strength_tag === "weak") {
    return `Nhóm cùng phe đang nhẹ hơn (${pct || "dưới mốc tham chiếu"}), dễ hợp với môi trường có điểm tựa, đội ngũ và nhịp nghỉ đều đặn.`;
  }
  return pct ? `Tỷ trọng nhóm cùng phe đang ở mức ${pct}, không phải phán tốt hay xấu.` : "";
}

/** Dựng gói đọc nhanh Tầng 1 đời thường kèm danh mục thuật ngữ Tầng 3. */
export function buildPlainBatTuSummary(batTuData) {
  if (!batTuData || typeof batTuData !== "object") return null;
  const dm = batTuData?.tu_tru?.day_master || {};
  const dma = batTuData?.ngu_hanh?.day_master_assessment || {};
  const dt = batTuData?.dung_than || {};
  const metaphor = DAY_MASTER_METAPHOR_VI[dm.stem] || "";
  const spectrum = computeFiveAxisPlainSpectrum(batTuData);

  const elementSummary = [];
  if (dt.dung_than_element) {
    elementSummary.push({
      kind: "dung",
      title: DUNG_THAN_PLAIN_LABELS.dung.title,
      classical: DUNG_THAN_PLAIN_LABELS.dung.classical,
      element: capElement(dt.dung_than_element),
      note: DUNG_THAN_PLAIN_LABELS.dung.defaultNote,
    });
  }
  if (dt.hy_than_element) {
    elementSummary.push({
      kind: "hy",
      title: DUNG_THAN_PLAIN_LABELS.hy.title,
      classical: DUNG_THAN_PLAIN_LABELS.hy.classical,
      element: capElement(dt.hy_than_element),
      note: DUNG_THAN_PLAIN_LABELS.hy.defaultNote,
    });
  }
  if (dt.ky_than_element) {
    elementSummary.push({
      kind: "ky",
      title: DUNG_THAN_PLAIN_LABELS.ky.title,
      classical: DUNG_THAN_PLAIN_LABELS.ky.classical,
      element: capElement(dt.ky_than_element),
      note: DUNG_THAN_PLAIN_LABELS.ky.defaultNote,
    });
  }

  // Gom các thuật ngữ Hán–Việt thực sự xuất hiện trên lá để xếp vào ngăn kéo Tầng 3.
  const seen = new Set();
  const classicalGlossary = [];
  const pushTerm = (term) => {
    const clean = String(term || "").replace(/\s*\([^)]+\)\s*$/, "").trim();
    if (!clean || seen.has(clean) || !THAP_THAN_PLAIN_VI[clean]) return;
    seen.add(clean);
    classicalGlossary.push({
      term: clean,
      plain: THAP_THAN_PLAIN_VI[clean].label,
      hint: THAP_THAN_PLAIN_VI[clean].hint,
    });
  };
  const pillars = batTuData?.tu_tru?.pillars || {};
  for (const pos of ["year", "month", "day", "hour"]) {
    const p = pillars[pos];
    if (!p) continue;
    pushTerm(p.stem_thap_than);
    for (const h of p.hidden_stems_with_thap_than || []) pushTerm(h?.thap_than);
  }

  const dmAttr = [capElement(dm.element), dm.polarity].filter(Boolean).join(" ");
  return {
    headline: dm.stem
      ? `Nền khí chất chính: ${dm.stem}${dmAttr ? ` (${dmAttr})` : ""}`
      : "Tóm tắt lá số bằng lời đời thường",
    metaphor,
    balanceLine: plainBalanceLine(dma),
    spectrum,
    elementSummary,
    classicalGlossary,
    framingNote:
      "Đọc đồng dạng để hiểu xu hướng năng lượng và giữ cân bằng — không xếp hạng hơn–kém hay đoán trước số phận. Mọi thuật ngữ cổ thư được giữ ở mục mở rộng bên dưới.",
  };
}

const NHAN_METAPHOR = Object.freeze({
  plainTitle: "Nội lực mạnh cần bộ điều tiết",
  nature: "Dòng lũ mùa mưa cần đê dẫn hướng",
  modern: "Động cơ công suất cao cần bộ phanh chuẩn",
  cue: "Đặt mục tiêu cụ thể và lịch nghỉ rõ ràng để giữ thế cân bằng.",
});

/**
 * Cặp hình tượng kép (Thiên nhiên + Đời sống hiện đại 2027) cho Cách cục (ADR-0054).
 * Không dùng ẩn dụ phong kiến, không xếp hạng sang–hèn, không đoán vận (ADR-0037).
 * Bao phủ đủ 10 nhãn phổ thông của engine/bat_tu/cach_cuc.py (kể cả Kình Dương cách) và 2 tên gọi biến thể.
 */
export const CACH_CUC_DUAL_METAPHOR_VI = Object.freeze({
  "Chính Quan": Object.freeze({
    plainTitle: "Điều phối theo khuôn khổ rõ",
    nature: "Dòng kênh dẫn nước thẳng tắp qua cánh đồng",
    modern: "Hệ điều phối giao thông đúng nhịp",
    cue: "Giữ cam kết minh bạch và chừa khoảng linh hoạt khi hoàn cảnh đổi.",
  }),
  "Thất Sát": Object.freeze({
    plainTitle: "Phản ứng nhanh dưới áp lực cao",
    nature: "Con sóng dốc vượt qua ghềnh đá",
    modern: "Đội phản ứng nhanh xử lý sự cố",
    cue: "Cần quy trình rõ và khoảng nghỉ đều sau mỗi đợt căng kéo dài.",
  }),
  "Thực Thần": Object.freeze({
    plainTitle: "Tạo thành phẩm đều và bền",
    nature: "Mạch suối nhỏ nuôi ruộng xanh quanh mùa",
    modern: "Xưởng thủ công giữ chất lượng ổn định",
    cue: "Ưu tiên nhịp tay đều đặn thay vì chạy nóng rồi hụt hơi.",
  }),
  "Thương Quan": Object.freeze({
    plainTitle: "Sáng tạo và mở lối mới",
    nature: "Dòng thác rẽ lối mở khe suối lạ",
    modern: "Phòng thí nghiệm thiết kế mẫu thử",
    cue: "Gắn ý tưởng mới với tiêu chí kiểm chứng để dễ đi vào thực tế.",
  }),
  "Chính Tài": Object.freeze({
    plainTitle: "Quản lý nguồn lực bền chắc",
    nature: "Kho thóc gọn gàng sau vụ mùa chắc",
    modern: "Hệ quản lý ngân sách theo kế hoạch",
    cue: "Tôn trọng kỷ luật tích lũy và rà soát chi tiêu định kỳ.",
  }),
  "Thiên Tài": Object.freeze({
    plainTitle: "Nhạy với cơ hội rộng mở",
    nature: "Cơn gió rộng đưa buồm vượt vịnh lớn",
    modern: "Mạng kết nối cơ hội và dòng chảy mới",
    cue: "Chọn trọng tâm rõ để tránh dàn trải nguồn lực ra nhiều phía.",
  }),
  "Chính Ấn": Object.freeze({
    plainTitle: "Học sâu và bồi đắp nền tảng",
    nature: "Rừng già giữ nước nuôi mạch nguồn",
    modern: "Thư viện nền tảng và trạm sạc bền",
    cue: "Chuyển hóa kiến thức đã đọc thành sản phẩm nhỏ đều tay.",
  }),
  "Thiên Ấn": Object.freeze({
    plainTitle: "Tự nghiên cứu theo góc riêng",
    nature: "Mạch nước ngầm chảy riêng dưới tầng đá",
    modern: "Nhóm nghiên cứu độc lập chuyên sâu",
    cue: "Chia sẻ sớm bản nháp để nhận phản hồi thực tế trước khi khép kín.",
  }),
  "Kiến Lộc": Object.freeze({
    plainTitle: "Tự chủ bằng tay nghề riêng",
    nature: "Thân cây vững đứng giữa đồi thoáng",
    modern: "Chuyên gia tự vận hành nhịp làm việc",
    cue: "Rèn thêm kỹ năng phối hợp để đi xa cùng đội nhóm.",
  }),
  "Kình Dương": NHAN_METAPHOR,
  "Nguyệt Nhẫn": NHAN_METAPHOR,
  "Dương Nhẫn": NHAN_METAPHOR,
});

/** Tra cặp hình tượng kép (Thiên nhiên + Hiện đại 2027) từ tên Cách cục của máy. */
export function cachCucDualMetaphor(cachName) {
  const clean = String(cachName || "").replace(/\s*\([^)]+\)\s*$/, "").trim();
  if (!clean) return null;
  for (const [key, entry] of Object.entries(CACH_CUC_DUAL_METAPHOR_VI)) {
    if (clean.includes(key)) {
      return { key, ...entry };
    }
  }
  return null;
}
