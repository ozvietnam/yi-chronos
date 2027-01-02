/**
 * nhanTuongDeepPortrait0069.js — Chân Dung Thực Chứng 6 Phần (decisions/0069).
 *
 * Kết nối trực tiếp toàn bộ dữ liệu tại máy (không gọi mạng, không gửi ảnh, không cắt 210 ký tự):
 *  - 18 chỉ số nhân trắc sọ 3D (`metrics18`)
 *  - 4 trụ Nhãn Thần theo tinh thần Băng Giám (`eyeShen`)
 *  - Nhịp Khí Tĩnh quang học phi y tế (`posRppg`, chỉ khi có chuỗi động)
 *  - Hình thái tay 3D & Tam tài 3 đốt ngón (`hand3d`)
 *  - Thanh âm & nhịp thở (`voiceMetrics` / `voiceTone` / `breathRatePerMin`)
 *  - Bối cảnh T0 hiện tại (`sleepHours`, `stressLevel`, `postureSteady`, `manualPalmShape`, `manualFpPattern`)
 *
 * Giữ vững thứ bậc cổ học thực chứng: Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%).
 * Đối chiếu trực tiếp cổ thư phạm vi công cộng (Ma Y Thần Tướng, Băng Giám, Thần Tướng Toàn Biên, Thái Thanh Thần Giám, Tuân Tử).
 * Không phán mệnh, không dán nhãn miệt thị, không chẩn đoán y tế, không chứa từ khóa kỹ thuật cấm.
 */
import bangGiamHandbook from "../data/nhanTuongNhanThanBangGiam.json";
import face3dCardsData from "../data/nhanTuongFace3dCards.json";
import khiSacHandbook from "../data/nhanTuongKhiSacHandbook.json";
import banTay3dHandbook from "../data/nhanTuongBanTay3dHandbook.json";
import { evaluateRuleAst } from "./nhanTuongAstEval.js";
import { toAstFacts3d } from "./nhanTuong3dAnthropometry.js";

const BANG_GIAM_GUIDE = bangGiamHandbook?.cam_nang_bang_giam_quan_nhan || {};
const BANG_GIAM_PAIRS = Array.isArray(BANG_GIAM_GUIDE.contrast_pairs) ? BANG_GIAM_GUIDE.contrast_pairs : [];
const FACE_3D_CARDS = Array.isArray(face3dCardsData?.cards) ? face3dCardsData.cards : [];
const KHI_SAC_CARDS = Array.isArray(khiSacHandbook?.rule_cards) ? khiSacHandbook.rule_cards : [];
const BAN_TAY_GUIDE = banTay3dHandbook?.cam_nang_ban_tay_3d_chong_doan_kien || {};
const BAN_TAY_PAIRS = Array.isArray(BAN_TAY_GUIDE.contrast_pairs) ? BAN_TAY_GUIDE.contrast_pairs : [];
const BAN_TAY_RULES = Array.isArray(banTay3dHandbook?.rule_cards) ? banTay3dHandbook.rule_cards : [];
const KNOWN_BOOK_NAMES = Object.freeze([
  "Thái Thanh Thần Giám",
  "Thần Tướng Toàn Biên",
  "Ma Y Thần Tướng",
  "Nhân Luân Đại Thống Phú",
  "Băng Giám",
  "Tuân Tử",
]);

function findBanTayPair(pillarId) {
  if (!pillarId) return null;
  const key = String(pillarId).trim().toLowerCase();
  return BAN_TAY_PAIRS.find((p) => String(p?.pillar_id || "").toLowerCase() === key) || null;
}

function findBanTayRuleByToken(token) {
  if (!token) return null;
  return BAN_TAY_RULES.find((r) => JSON.stringify(r?.when_ast || "").includes(token)) || null;
}

function hasAstField(ast, fieldName) {
  if (!ast || typeof ast !== "object") return false;
  if (ast.field === fieldName) return true;
  if (Array.isArray(ast.args) && ast.args.some((sub) => hasAstField(sub, fieldName))) return true;
  if (ast.arg && hasAstField(ast.arg, fieldName)) return true;
  return false;
}

function findMatchingFace3dCard(fieldName, astFacts3d, contextFacts = {}) {
  if (!fieldName || !astFacts3d?.face3d?.available) return null;
  const facts = { school_active: true, ...contextFacts, ...astFacts3d };
  for (const card of FACE_3D_CARDS) {
    if (!hasAstField(card?.when_ast, fieldName)) continue;
    if (evaluateRuleAst(card.when_ast, facts) && typeof card?.why_root_vi === "string" && card.why_root_vi.trim()) {
      const isReversed = card.unless_reversal_ast
        ? evaluateRuleAst(card.unless_reversal_ast, facts)
        : false;
      return { card, isReversed };
    }
  }
  return null;
}

function findMatchingKhiSacCard(pillarId, khiSacFacts) {
  if (!pillarId || !khiSacFacts?.khi_sac?.available) return null;
  for (const card of KHI_SAC_CARDS) {
    if (card?.pillar_id !== pillarId || card?.requires_dynamic_mode === true) continue;
    if (evaluateRuleAst(card.when_ast, khiSacFacts)) {
      const isReversed = card.unless_reversal_ast
        ? evaluateRuleAst(card.unless_reversal_ast, khiSacFacts)
        : false;
      return { card, isReversed };
    }
  }
  return null;
}

function extractBookCitationsFromNote(card, pillarId) {
  const note = typeof card?.why_root_vi === "string" ? card.why_root_vi : "";
  if (!note) return [];
  const found = [];
  for (const name of KNOWN_BOOK_NAMES) {
    if (note.includes(name)) {
      found.push({
        pillarId,
        bookVi: name,
        anchorZh: "",
        titleVi: "",
      });
    }
  }
  return found;
}

function normalizeBookFamily(bookVi) {
  return String(bookVi || "").split(" · ")[0].trim().toLowerCase();
}

function findBangGiamPair(pillarId) {
  if (!pillarId) return null;
  const key = String(pillarId).trim().toLowerCase();
  return (
    BANG_GIAM_PAIRS.find((pair) => String(pair?.pillar_id || "").toLowerCase() === key) ||
    BANG_GIAM_PAIRS.find((pair) => key && String(pair?.pillar_id || "").toLowerCase().includes(key)) ||
    null
  );
}

function isHand3dActive(hand3d) {
  if (!hand3d || typeof hand3d !== "object") return false;
  return (
    isNum(hand3d.ratio2d4d) ||
    Boolean(hand3d.tamTai) ||
    (isNum(hand3d.confidencePct) && hand3d.confidencePct > 0)
  );
}

function pushDedupCitation(list, familyIndex, item) {
  const bookVi = String(item?.bookVi || "").trim();
  if (!bookVi) return;
  const family = normalizeBookFamily(bookVi);
  if (familyIndex.has(family)) {
    const existing = list[familyIndex.get(family)];
    if (existing && !existing.anchorZh && item.anchorZh) {
      existing.anchorZh = item.anchorZh;
      if (!existing.bookVi.includes(" · ") && bookVi.includes(" · ")) {
        existing.bookVi = bookVi;
      }
    }
    return;
  }
  familyIndex.set(family, list.length);
  list.push({
    pillarId: item.pillarId || "",
    bookVi,
    anchorZh: item.anchorZh || "",
    titleVi: item.titleVi || "",
  });
}

function collectClassicalCitations(eyeShen, hand3d, extraCitations = []) {
  const seenPillars = new Set();
  const familyIndex = new Map();
  const list = [];
  const pillars = Array.isArray(eyeShen?.pillars) ? eyeShen.pillars : [];
  const targetIds = pillars.length > 0
    ? pillars.map((p) => p?.pillarId || p?.pillar_id || p?.key || p?.id).filter(Boolean)
    : BANG_GIAM_PAIRS.map((p) => p?.pillar_id).filter(Boolean);

  for (const id of targetIds) {
    const pair = findBangGiamPair(id);
    if (!pair || seenPillars.has(pair.pillar_id)) continue;
    seenPillars.add(pair.pillar_id);
    pushDedupCitation(list, familyIndex, {
      pillarId: pair.pillar_id,
      bookVi: pair.source_book_vi || "Cổ thư Nhân Tướng",
      anchorZh: pair.classical_anchor_zh || "",
      titleVi: pair.title_vi || "",
    });
  }
  if (isHand3dActive(hand3d) && (isNum(hand3d.ratio2d4d) || hand3d.tamTai)) {
    for (const hid of ["ban_tay_bat_quai_va_long_ban_tay", "ranh_gioi_do_3d_va_ty_le_ngon"]) {
      const hpair = findBanTayPair(hid);
      if (!hpair || seenPillars.has(hpair.pillar_id)) continue;
      seenPillars.add(hpair.pillar_id);
      pushDedupCitation(list, familyIndex, {
        pillarId: hpair.pillar_id,
        bookVi: hpair.source_book_vi || "Ma Y Thần Tướng · Bát Thủ Túc",
        anchorZh: hpair.classical_anchor_zh || "",
        titleVi: hpair.title_vi || "",
      });
    }
  }
  for (const extra of extraCitations) {
    pushDedupCitation(list, familyIndex, extra);
  }
  return list;
}

export const DEEP_PORTRAIT_SECTION_IDS = Object.freeze([
  "hinh_khoi_3d",
  "nhan_than_4_tru",
  "khi_sac_sinh_luc",
  "tay_va_thanh_am",
  "nhip_song_hien_tai",
  "lo_trinh_duong_than",
]);

function isNum(v) {
  return typeof v === "number" && Number.isFinite(v);
}

function pct(v, digits = 0) {
  if (!isNum(v)) return null;
  const scaled = v >= 0 && v <= 1 ? v * 100 : v;
  return `${scaled.toFixed(digits)}%`;
}

function fixed3(v) {
  return isNum(v) ? v.toFixed(3) : null;
}

function describeRatioBand(val, lo, hi, lowText, midText, highText) {
  if (!isNum(val)) return "";
  if (val < lo) return lowText;
  if (val > hi) return highText;
  return midText;
}

function buildSection1HinhKhoi(m18, faceResult, selfieDistorted, astFacts3d, contextFacts, extraCitations) {
  const paragraphs = [];
  const cues = [];

  if (m18 && typeof m18 === "object") {
    const td = m18.tam_dinh_3d;
    if (td && isNum(td.thuong) && isNum(td.trung) && isNum(td.ha)) {
      const u = Math.round(td.thuong * 100);
      const mid = Math.round(td.trung * 100);
      const l = Math.round(td.ha * 100);
      const balanceNote =
        td.spread <= 0.06
          ? "Ba cung trên – giữa – dưới tương đối quân bình, tạo cảm giác nhịp sống đều đặn và dễ giữ thế cân bằng khi đối diện thay đổi."
          : td.thuong >= td.trung && td.thuong >= td.ha
            ? "Thượng đình nhỉnh hơn nhẹ, thường gợi thói quen suy xét kỹ trước khi hành động; điểm cân bằng là chốt sớm bước nhỏ để không chậm nhịp."
            : td.trung >= td.ha
              ? "Trung đình nổi rõ hơn hai cung còn lại, phù hợp lối làm việc thực tiễn, giải quyết việc đang trước mắt rõ ràng."
              : "Hạ đình đầy đặn hơn hai cung trên, gợi thiên hướng bền bỉ đường dài; nên giữ thói quen khởi động rõ mục tiêu ngay từ đầu.";
      paragraphs.push(`Theo trục sọ chuẩn 3D, tỷ lệ Tam Đình của bạn là ${u}% (trán) · ${mid}% (mũi – gò má) · ${l}% (nhân trung – cằm). ${balanceNote}`);
      cues.push(`Tam Đình 3D: ${u} / ${mid} / ${l}%`);
    }

    const sym = m18.can_xung_3d;
    if (sym && isNum(sym.score)) {
      const symScore = Math.round(sym.score);
      paragraphs.push(
        symScore >= 82
          ? `Độ cân xứng 3D trái – phải đạt ${symScore}/100 trên ${sym.pairCount || "nhiều"} cặp mốc đối xứng. Hai bên gương mặt ổn định giúp ánh nhìn và nét cười ít bị lệch khi quay nghiêng.`
          : `Độ cân xứng 3D trái – phải đạt ${symScore}/100. Độ chênh nhỏ này rất tự nhiên ở hầu hết mọi người và thường nhạy với thói quen nhai một bên, tư thế cổ hoặc ánh sáng hắt lệch.`,
      );
      cues.push(`Cân xứng 3D: ${symScore}/100`);
    }

    const noseBits = [];
    if (m18.son_can && isNum(m18.son_can.depthRatio)) {
      noseBits.push(
        describeRatioBand(
          m18.son_can.depthRatio,
          0.025,
          0.055,
          `Sơn Căn (độ sâu ${fixed3(m18.son_can.depthRatio)}) thoáng thấp, hợp cách giao tiếp mềm dẻo và lắng nghe trước khi quyết.`,
          `Sơn Căn (độ sâu ${fixed3(m18.son_can.depthRatio)}) cân vừa, nối sống mũi hài hòa với hốc mắt.`,
          `Sơn Căn (độ sâu ${fixed3(m18.son_can.depthRatio)}) rõ khối, giúp sống mũi và vùng giữa mặt trông dứt khoát.`,
        ),
      );
    }
    if (m18.chuan_dau && isNum(m18.chuan_dau.protrusionRatio)) {
      noseBits.push(
        `Chuẩn Đầu có độ nhô tương đối ${fixed3(m18.chuan_dau.protrusionRatio)}${m18.canh_mui && isNum(m18.canh_mui.widthRatio) ? ` và cánh mũi tỷ lệ ${fixed3(m18.canh_mui.widthRatio)} bề rộng mặt` : ""}.`,
      );
    }
    if (m18.go_ma_z && isNum(m18.go_ma_z.prominenceRatio)) {
      noseBits.push(
        describeRatioBand(
          m18.go_ma_z.prominenceRatio,
          0.05,
          0.11,
          `Gò má 3D dịu nhẹ (${fixed3(m18.go_ma_z.prominenceRatio)}), đường nét mềm mại và dễ gần.`,
          `Gò má 3D nổi vừa phải (${fixed3(m18.go_ma_z.prominenceRatio)}), tạo điểm tựa cân đối cho vùng trung đình.`,
          `Gò má 3D rõ khối (${fixed3(m18.go_ma_z.prominenceRatio)}), thể hiện nét quyết đoán và sức chịu đựng tốt khi cần bảo vệ chính kiến.`,
        ),
      );
    }
    if (noseBits.length > 0) paragraphs.push(noseBits.join(" "));

    const upperLowerBits = [];
    if (m18.thien_dinh && isNum(m18.thien_dinh.widthRatio)) {
      upperLowerBits.push(`Thiên Đình bề rộng ${fixed3(m18.thien_dinh.widthRatio)} mặt${isNum(m18.thien_dinh.curvatureRatio) ? `, độ cong vòm ${fixed3(m18.thien_dinh.curvatureRatio)}` : ""}.`);
    }
    if (m18.an_duong && isNum(m18.an_duong.widthRatio)) {
      upperLowerBits.push(`Ấn Đường rộng ${fixed3(m18.an_duong.widthRatio)} mặt, giữ được nét thoáng khi không nhíu mày lâu.`);
    }
    if (m18.dien_trach && isNum(m18.dien_trach.meanRatio)) {
      upperLowerBits.push(`Khoảng Điền Trạch trung bình ${fixed3(m18.dien_trach.meanRatio)} chiều cao mặt.`);
    }
    if (m18.long_may && isNum(m18.long_may.lengthRatio)) {
      upperLowerBits.push(`Cung lông mày dài ${fixed3(m18.long_may.lengthRatio)} ngang mặt, độ vồng ${fixed3(m18.long_may.archHeightRatio) || "ổn định"}.`);
    }
    if (m18.khe_mat && isNum(m18.khe_mat.meanOpenRatio)) {
      upperLowerBits.push(`Khe mắt mở tỷ lệ ${fixed3(m18.khe_mat.meanOpenRatio)} (độ lệch trái–phải ${fixed3(m18.khe_mat.asymRatio) || "0.000"}).`);
    }
    if (m18.nhan_trung && isNum(m18.nhan_trung.lengthRatio)) {
      upperLowerBits.push(`Nhân trung chiếm ${fixed3(m18.nhan_trung.lengthRatio)} hạ đình.`);
    }
    if (m18.moi && isNum(m18.moi.fullnessRatio)) {
      upperLowerBits.push(`Khuôn môi có tỷ lệ mở trong ${fixed3(m18.moi.fullnessRatio)} và bề rộng ${fixed3(m18.moi.widthRatio) || "—"} ngang mặt.`);
    }
    if (m18.cam_dia_cac && isNum(m18.cam_dia_cac.lengthRatio)) {
      upperLowerBits.push(`Cằm Địa Các dài ${fixed3(m18.cam_dia_cac.lengthRatio)} mặt, kết hợp quai hàm tỷ lệ ${fixed3(m18.quai_ham?.widthRatio) || "—"}${isNum(m18.quai_ham?.jawAngleDeg) ? ` (góc hàm ~${Math.round(m18.quai_ham.jawAngleDeg)}°)` : ""}.`);
    }
    if (upperLowerBits.length > 0) paragraphs.push(upperLowerBits.join(" "));

    const classicNotes = [];
    let anyLandmarkReversed = false;
    const fieldChecks = [];
    if (m18.son_can && isNum(m18.son_can.depthRatio)) fieldChecks.push("face3d.son_can_depth_ratio");
    if (m18.go_ma_z && isNum(m18.go_ma_z.prominenceRatio)) fieldChecks.push("face3d.go_ma_z_prominence_ratio");
    if (m18.an_duong && isNum(m18.an_duong.widthRatio)) fieldChecks.push("face3d.an_duong_width_ratio");
    if (m18.thien_dinh && isNum(m18.thien_dinh.widthRatio)) fieldChecks.push("face3d.thien_dinh_width_ratio");
    for (const fieldName of fieldChecks) {
      const hit = findMatchingFace3dCard(fieldName, astFacts3d, contextFacts);
      const note = hit?.card?.why_root_vi?.trim() || "";
      if (note && !classicNotes.includes(note)) {
        classicNotes.push(note);
        if (hit.isReversed) anyLandmarkReversed = true;
        extraCitations.push(...extractBookCitationsFromNote(hit.card, "hinh_khoi_3d"));
      }
    }
    if (classicNotes.length > 0) {
      const cautionTail = anyLandmarkReversed
        ? " Lưu ý thận trọng: đang có dấu hiệu căng cơ, thiếu ngủ, áp lực hoặc ánh sáng chưa đều nên chỉ đọc như gợi ý bối cảnh tạm thời."
        : "";
      paragraphs.push(`Đối chiếu cổ học thực chứng: ${classicNotes.join(" ")}${cautionTail}`);
      cues.push(`Dẫn nguồn cổ thư (${classicNotes.length})`);
    }
  } else if (faceResult?.tamDinh) {
    paragraphs.push(faceResult.tamDinh.noteVi || "Chưa có lưới 3D 478 điểm — hiện dùng ước lượng tỷ lệ khung 2D để tham khảo.");
    cues.push("Chế độ tham khảo 2D");
  } else {
    paragraphs.push("Chưa có dữ liệu khuôn mặt 3D trong lượt này. Bạn có thể bấm Mở Gương 3D quét 3 nhịp (~3 giây) hoặc Chọn 1 Ảnh Dựng Đầu 3D ngay trên màn hình để hệ thống đọc đủ 18 chỉ số.");
  }

  if (selfieDistorted) {
    paragraphs.push("Lưu ý quang học: khi đặt máy quá gần (~30 cm), thấu kính góc rộng thường làm phần mũi và gò má trông nổi hơn thực tế — hệ thống ưu tiên đối chiếu tỷ lệ tổng thể và thần khí hơn là số đo mũi đơn lẻ.");
    cues.push("Lưu ý khoảng cách ống kính");
  }

  return {
    id: "hinh_khoi_3d",
    titleVi: "1. Hình khối & Cân đối sọ 3D",
    weightLabel: "Hình · 10%",
    leadVi: "Đọc đủ 18 mốc tỷ lệ tương đối trên hệ trục sọ chuẩn (bất biến góc quay đầu).",
    paragraphs,
    cues,
  };
}

function buildSection2NhanThan(eyeShen, m18, astFacts3d, contextFacts, extraCitations) {
  const paragraphs = [];
  const cues = [];

  if (eyeShen && Array.isArray(eyeShen.pillars) && eyeShen.pillars.length > 0) {
    const isDyn = eyeShen.mode === "multi_frame_dynamic";
    const cap = isNum(eyeShen.confidenceCapPct) ? eyeShen.confidenceCapPct : isDyn ? 100 : 65;
    cues.push(isDyn ? `Đa khung động · trần ${cap}%` : `Ảnh tĩnh · trần ${cap}%`);
    if (isNum(eyeShen.overallScore)) cues.push(`Tổng hợp: ${Math.round(eyeShen.overallScore)}/100`);

    paragraphs.push(
      isDyn
        ? `Chế độ đa khung động cho phép theo dõi ổn định tâm nhìn và nhịp chớp tự nhiên theo thời gian (trần tin cậy ${cap}%). Đây là lớp quan trọng gấp ba lần hình dáng khuôn mặt vì phản ánh trực tiếp trạng thái nghỉ ngơi và tập trung hiện tại.`
        : `Chế độ ảnh tĩnh luôn khóa trung thực ở trần ${cap}% vì một khoảnh khắc đơn lẻ không đo được nhịp chớp hay độ yên tĩnh của ánh mắt theo thời gian. Bạn vẫn xem được rõ độ cân đối mí, độ trong sáng vùng mắt và sự thư giãn cơ quanh mắt.`,
    );

    for (const p of eyeShen.pillars) {
      const scoreText = p.measured && isNum(p.score) ? `${Math.round(p.score)}/100` : p.statusLabelVi || "Chưa đủ dữ kiện";
      const pillarKey = p.pillarId || p.pillar_id || p.key || p.id || "";
      const pair = findBangGiamPair(pillarKey);
      const classicTail = pair
        ? ` — Cổ thư đối chiếu (${pair.source_book_vi}): “${pair.classical_anchor_zh}”.${
          Array.isArray(pair.confounders_vi) && pair.confounders_vi.length > 0
            ? ` Yếu tố dễ gây nhiễu cần loại trừ: ${pair.confounders_vi.slice(0, 3).join(", ")}.`
            : ""
        }`
        : "";
      paragraphs.push(`• ${p.titleVi} (${scoreText}): ${p.observationVi} Gợi ý nhẹ: ${p.careTipVi}${classicTail}`);
    }
    if (BANG_GIAM_GUIDE.anti_stigmatization_pledge_vi) {
      paragraphs.push(BANG_GIAM_GUIDE.anti_stigmatization_pledge_vi);
    }
  } else if (m18?.con_nguoi_10) {
    const iris = m18.con_nguoi_10;
    const pair = findBangGiamPair("tang_than");
    const anchor = pair ? ` (${pair.source_book_vi}: “${pair.classical_anchor_zh}”).` : ".";
    paragraphs.push(`Từ 10 điểm mống mắt 3D, độ cân xứng hai vòng mống mắt đạt ${Math.round(iris.symmetryScore || 0)}% và độ quy tâm hướng nhìn đạt ${Math.round(iris.gazeCenterScore || 0)}%. Chưa có đầy đủ chuỗi nhịp chớp động nên gợi ý soi lại dưới ánh sáng mềm phía trước để đọc sâu hơn 4 trụ Nhãn Thần${anchor}`);
    cues.push(`Mống mắt 3D: ${Math.round(iris.symmetryScore || 0)}%`);
  } else {
    paragraphs.push("Chưa có dữ liệu Nhãn Thần trong lượt này. Chỉ cần 1 ảnh rõ hai mắt hoặc 3 nhịp quét ngắn dưới ánh sáng tự nhiên, hệ thống sẽ đối chiếu đủ 4 trụ theo tinh thần Băng Giám mà không giữ lại ảnh.");
  }

  if (isNum(m18?.con_nguoi_10?.gazeCenterScore)) {
    const gazeHit = findMatchingFace3dCard("face3d.con_nguoi_gaze_score", astFacts3d, contextFacts);
    const gazeNote = gazeHit?.card?.why_root_vi?.trim() || "";
    if (gazeNote) {
      const cautionTail = gazeHit.isReversed
        ? " (Lưu ý bối cảnh tạm thời: đang có nhiễu từ ánh sáng, căng cơ hoặc thiếu nghỉ nên không suy diễn thành nét cố định.)"
        : "";
      paragraphs.push(`Đối chiếu cổ học về ánh nhìn 3D: ${gazeNote}${cautionTail}`);
      extraCitations.push(...extractBookCitationsFromNote(gazeHit.card, "nhan_than_4_tru"));
    }
  }

  return {
    id: "nhan_than_4_tru",
    titleVi: "2. Nhãn Thần 4 Chiều (Tinh thần Băng Giám)",
    weightLabel: "Thần · 30%",
    leadVi: "Đánh giá độ yên tĩnh, cân đối mí, độ trong sáng và sự hòa khí của ánh mắt.",
    paragraphs,
    cues,
  };
}

function buildSection3KhiSac(m18, faceResult, posRppg, astFacts3d, eyeShen, contextFacts, hierarchyAcknowledged, extraCitations) {
  const paragraphs = [];
  const cues = [];

  const light = m18?.khi_sac_dong || faceResult?.lighting;
  if (light && light.available !== false) {
    const brightness = isNum(light.brightness) ? Math.round(light.brightness) : null;
    const evenness = isNum(light.evennessScore) ? Math.round(light.evennessScore) : null;
    const stability = isNum(light.stabilityScore) ? Math.round(light.stabilityScore) : null;
    if (evenness !== null) cues.push(`Độ đều sáng: ${evenness}%`);
    if (stability !== null) cues.push(`Ổn định sắc: ${stability}%`);
    const summary = light.summaryVi || light.lightNoteVi || "Sắc độ thay đổi rất nhanh theo ánh sáng phòng, nhiệt độ, giấc ngủ và lượng nước uống trong ngày.";
    paragraphs.push(`Về ánh sáng và khí sắc bề mặt${brightness !== null ? ` (độ sáng trung bình ${brightness}/255)` : ""}: ${summary}`);
  } else {
    paragraphs.push("Khí sắc phản ánh trạng thái năng lượng hiện thời hơn là nét cố định lâu dài — một giấc ngủ đủ hoặc 10 phút đứng cạnh cửa sổ nắng nhẹ buổi sáng thường làm gương mặt tươi tỉnh hơn hẳn.");
  }

  if (m18?.co_bieu_cam_52?.available) {
    const c52 = m18.co_bieu_cam_52;
    const tension = Math.round(c52.tensionScore || 0);
    const balance = Math.round(c52.balanceScore || 0);
    cues.push(`Căng cơ: ${tension}%`);
    cues.push(`Cân bằng cơ: ${balance}%`);
    paragraphs.push(
      `Hệ thống ghi nhận độ cân bằng hai bên cơ biểu cảm đạt ${balance}/100 và mức căng cơ tạm thời là ${tension}/100. ${
        tension >= 45
          ? "Vùng trán – mày – hàm đang hơi gồng nhẹ; thử thả lỏng hàm dưới và thở chậm ra bằng miệng 3 lần."
          : "Cơ mặt đang ở trạng thái khá thư giãn và dễ chịu, thuận lợi cho các cuộc trò chuyện cần sự tin cậy."
      }`,
    );
  }

  if (posRppg && posRppg.ok && isNum(posRppg.bpmEstimate)) {
    const bpm = Math.round(posRppg.bpmEstimate);
    cues.push(`Nhịp tham khảo: ~${bpm}/phút`);
    paragraphs.push(`Chuỗi khung động ghi nhận nhịp thư giãn ước lượng khoảng ${bpm} nhịp/phút (${posRppg.rhythmBandVi || "nhịp tham khảo"}). ${posRppg.disclaimerVi || "Đây chỉ là chỉ số tham khảo thư giãn phi y tế tại máy, không dùng để chẩn đoán sức khỏe."}`);
  } else if (posRppg && posRppg.reason === "can_da_khung_dong") {
    paragraphs.push("Nhịp Khí Tĩnh quang học luôn được khóa ở chế độ ảnh tĩnh hoặc chuỗi ngắn để bảo đảm trung thực — chỉ kích hoạt khi có chuỗi đa khung động đủ độ dài (hoàn toàn phi y tế).");
  }

  if (m18?.khi_sac_dong?.available === true && isNum(m18.khi_sac_dong.evennessScore)) {
    const khiSacHit3d = findMatchingFace3dCard("face3d.khi_sac_evenness_score", astFacts3d, contextFacts);
    const khiSacFacts = {
      ...contextFacts,
      khi_sac: {
        available: true,
        capture_mode: eyeShen?.mode === "multi_frame_dynamic" ? "multi_frame_dynamic" : "single_image_static",
        ...(hierarchyAcknowledged === true ? { hierarchy_acknowledged: true } : {}),
        lighting_evenness: Math.max(0, Math.min(1, m18.khi_sac_dong.evennessScore / 100)),
      },
    };
    const handbookHit =
      findMatchingKhiSacCard("than_khi_duong_nhau_khisac", khiSacFacts) ||
      findMatchingKhiSacCard("nhip_khi_quang_hoc_va_ranh_gioi", khiSacFacts);
    const handbookCard = handbookHit?.card || null;
    const handbookReversed = Boolean(handbookHit?.isReversed);
    if (handbookCard) {
      extraCitations.push({
        pillarId: handbookCard.pillar_id || "khi_sac_sinh_luc",
        bookVi: handbookCard.source_book_vi || "Thái Thanh Thần Giám",
        anchorZh: handbookReversed ? "" : (handbookCard.source_quote_zh || ""),
        titleVi: "",
      });
    }
    const note3d = khiSacHit3d?.card?.why_root_vi?.trim() || "";
    if (note3d) {
      extraCitations.push(...extractBookCitationsFromNote(khiSacHit3d.card, "khi_sac_sinh_luc"));
    }
    const caution3dTail = khiSacHit3d?.isReversed
      ? " (Lưu ý bối cảnh: ánh sáng, độ cân xứng hoặc giấc ngủ/áp lực hiện tại có thể ảnh hưởng sắc diện tạm thời.)"
      : "";
    if (note3d && handbookCard?.source_book_vi) {
      if (!handbookReversed && handbookCard.source_quote_zh) {
        paragraphs.push(`Đối chiếu cổ học thực chứng (${handbookCard.source_book_vi}: “${handbookCard.source_quote_zh}”): ${note3d}${caution3dTail}`);
      } else {
        const reversedNote = handbookCard.reversed_statement_vi ? ` ${handbookCard.reversed_statement_vi}` : "";
        paragraphs.push(`Đối chiếu thận trọng (${handbookCard.source_book_vi}): ${note3d}${caution3dTail}${reversedNote}`);
      }
      cues.push("Dẫn nguồn cổ thư (1)");
    } else if (note3d) {
      paragraphs.push(`Đối chiếu cổ học thực chứng: ${note3d}${caution3dTail}`);
      cues.push("Dẫn nguồn cổ thư (1)");
    } else if (handbookCard?.source_book_vi) {
      if (!handbookReversed && handbookCard.source_quote_zh) {
        paragraphs.push(`Đối chiếu cổ học thực chứng (${handbookCard.source_book_vi}: “${handbookCard.source_quote_zh}”): ${handbookCard.why_root_vi || ""}`.trim());
      } else {
        paragraphs.push(`Đối chiếu thận trọng (${handbookCard.source_book_vi}): ${handbookCard.reversed_statement_vi || handbookCard.why_root_vi || ""}`.trim());
      }
      cues.push("Dẫn nguồn cổ thư (1)");
    }
  } else if ((!m18?.khi_sac_dong || m18.khi_sac_dong.available !== false) && faceResult?.lighting && faceResult.lighting.available !== false && isNum(faceResult.lighting.brightness)) {
    const handbookHit = findMatchingKhiSacCard("nhip_khi_quang_hoc_va_ranh_gioi", {
      ...contextFacts,
      khi_sac: {
        available: true,
        capture_mode: "single_image_static",
      },
    });
    const handbookCard = handbookHit?.card || null;
    if (handbookCard?.source_book_vi) {
      const handbookReversed = Boolean(handbookHit?.isReversed);
      extraCitations.push({
        pillarId: handbookCard.pillar_id || "khi_sac_sinh_luc",
        bookVi: handbookCard.source_book_vi,
        anchorZh: handbookReversed ? "" : (handbookCard.source_quote_zh || ""),
        titleVi: "",
      });
      if (!handbookReversed && handbookCard.source_quote_zh) {
        paragraphs.push(`Đối chiếu cổ học thực chứng (${handbookCard.source_book_vi}: “${handbookCard.source_quote_zh}”): ${handbookCard.why_root_vi || ""}`.trim());
      } else {
        paragraphs.push(`Đối chiếu thận trọng (${handbookCard.source_book_vi}): ${handbookCard.reversed_statement_vi || handbookCard.why_root_vi || ""}`.trim());
      }
      cues.push("Dẫn nguồn cổ thư (1)");
    }
  }

  return {
    id: "khi_sac_sinh_luc",
    titleVi: "3. Khí Sắc, Cơ Biểu Cảm & Nhịp Khí Tĩnh",
    weightLabel: "Khí · 20%",
    leadVi: "Phân tách ánh sáng môi trường, độ căng cơ tạm thời và nhịp thư giãn phi y tế.",
    paragraphs,
    cues,
  };
}

function appendBanTayConfounder(paragraphs, pairId, isReversed = false) {
  const handPair = findBanTayPair(pairId);
  if (!handPair) return;
  const signalText =
    isReversed && handPair.caution_signal_vi
      ? handPair.caution_signal_vi
      : handPair.positive_signal_vi;
  const confTail = Array.isArray(handPair.confounders_vi) && handPair.confounders_vi.length > 0
    ? ` Yếu tố dễ gây nhiễu cần loại trừ: ${handPair.confounders_vi.slice(0, 3).join(", ")}.`
    : "";
  paragraphs.push(`• ${handPair.title_vi} (${handPair.source_book_vi}): ${signalText}${confTail}`);
}

function buildSection4TayVaThanhAm(hand3d, palmResult, voiceMetrics, voiceTone, breathRatePerMin, extraCitations = []) {
  const paragraphs = [];
  const cues = [];

  if (hand3d && (isNum(hand3d.ratio2d4d) || hand3d.tamTai)) {
    const bits = [];
    if (isNum(hand3d.ratio2d4d)) {
      bits.push(`Tỷ lệ ngón trỏ / ngón áp út đo trong không gian 3D là ${hand3d.ratio2d4d.toFixed(3)} (bất biến dưới góc nghiêng bàn tay).`);
      cues.push(`2D:4D 3D: ${hand3d.ratio2d4d.toFixed(3)}`);
    }
    if (hand3d.tamTai?.mean) {
      const m = hand3d.tamTai.mean;
      const tierMap = { thien: "đốt đầu ngón (Thiên)", nhan: "đốt giữa (Nhân)", dia: "đốt gần gốc (Địa)" };
      bits.push(
        `Tỷ lệ Tam tài 3 đốt ngón trung bình: Thiên ${pct(m.thienRatio)} · Nhân ${pct(m.nhanRatio)} · Địa ${pct(m.diaRatio)}, nổi trội nhẹ ở ${tierMap[hand3d.tamTai.dominantTier] || "sự cân bằng"}.`,
      );
      cues.push(`Tam tài: ${Math.round(m.thienRatio * 100)}/${Math.round(m.nhanRatio * 100)}/${Math.round(m.diaRatio * 100)}`);
    }
    paragraphs.push(bits.join(" "));
    const handRule = isNum(hand3d.ratio2d4d)
      ? findBanTayRuleByToken("ratio_2d_4d")
      : findBanTayRuleByToken("combine_whole_reading");
    if (handRule?.why_root_vi) {
      paragraphs.push(
        `Đối chiếu cổ thư Bàn Tay 21 Khớp (${handRule.source_book_vi}: “${handRule.source_quote_zh}”): ${handRule.why_root_vi}`,
      );
    }
    appendBanTayConfounder(
      paragraphs,
      isNum(hand3d.ratio2d4d) ? "ranh_gioi_do_3d_va_ty_le_ngon" : "ban_tay_bat_quai_va_long_ban_tay",
      false,
    );
  } else if (
    hand3d &&
    isNum(hand3d.confidencePct) &&
    hand3d.confidencePct > 0 &&
    (Array.isArray(hand3d.matchedCards) || Array.isArray(hand3d.pillars))
  ) {
    if (palmResult?.shapeLabel) {
      paragraphs.push(`Dáng bàn tay đang chọn tham khảo: ${palmResult.shapeLabel}.`);
      cues.push(`Bàn tay: ${palmResult.shapeLabel}`);
    }
    const capPct = isNum(hand3d.confidenceCapPct) && hand3d.confidenceCapPct > 0 ? hand3d.confidenceCapPct : 65;
    const pctRounded = Math.round(hand3d.confidencePct);
    cues.push(hand3d.calibrated3d ? "Tay 3D đạt chuẩn" : `Tay 2D · trần ${pctRounded}%/${Math.round(capPct)}%`);
    if (hand3d.limitationNoteVi) {
      paragraphs.push(String(hand3d.limitationNoteVi));
    }
    const topCard = Array.isArray(hand3d.matchedCards) ? hand3d.matchedCards[0] || null : null;
    if (topCard) {
      const bookVi = String(topCard.sourceBookVi || "Cổ thư Bàn Tay").trim();
      let emittedCardParagraph = false;
      if (!topCard.isReversed && topCard.sourceQuoteZh) {
        paragraphs.push(
          `Đối chiếu cổ học thực chứng (${bookVi}: “${topCard.sourceQuoteZh}”): ${topCard.whyRootVi || topCard.statementVi || ""}`.trim(),
        );
        emittedCardParagraph = true;
      } else if (topCard.statementVi || topCard.whyRootVi) {
        paragraphs.push(
          `Đối chiếu thận trọng (${bookVi}): ${topCard.statementVi || topCard.whyRootVi}`,
        );
        emittedCardParagraph = true;
      }
      if (emittedCardParagraph) {
        cues.push("Dẫn nguồn cổ thư tay (1)");
      }
      extraCitations.push({
        pillarId: topCard.pillarId || "ban_tay_bat_quai_va_long_ban_tay",
        bookVi,
        anchorZh: topCard.isReversed ? "" : String(topCard.sourceQuoteZh || ""),
        titleVi: "",
      });
    }
    const fallbackPillarId =
      (Array.isArray(hand3d.pillars)
        ? hand3d.pillars.find((p) => p?.measured)?.key || hand3d.pillars[0]?.key
        : "") || "ban_tay_bat_quai_va_long_ban_tay";
    const resolvedPairId = topCard?.pillarId || fallbackPillarId;
    if (!topCard) {
      const fallbackPair = findBanTayPair(resolvedPairId);
      if (fallbackPair?.source_book_vi) {
        extraCitations.push({
          pillarId: fallbackPair.pillar_id || resolvedPairId,
          bookVi: fallbackPair.source_book_vi,
          anchorZh: fallbackPair.classical_anchor_zh || "",
          titleVi: fallbackPair.title_vi || "",
        });
      }
    }
    appendBanTayConfounder(paragraphs, resolvedPairId, Boolean(topCard?.isReversed));
  } else if (palmResult?.shapeLabel) {
    paragraphs.push(`Dáng bàn tay đang chọn tham khảo: ${palmResult.shapeLabel}. Bạn có thể đối chiếu thêm chiều dài 3 đốt ngón tay khi quét Trạm Chỉ Tay để có bức tranh đầy đủ hơn.`);
    cues.push(`Bàn tay: ${palmResult.shapeLabel}`);
  }

  if (voiceMetrics && (voiceMetrics.thanhScore > 0 || voiceMetrics.amScore > 0)) {
    cues.push(`Thanh ${voiceMetrics.thanhScore} · Âm ${voiceMetrics.amScore}`);
    paragraphs.push(`Đo mẫu giọng 5 giây tại máy ghi nhận độ sáng rõ (Thanh) ${voiceMetrics.thanhScore}/100 và độ trầm vững (Âm) ${voiceMetrics.amScore}/100. Hơi thở sâu, nói chậm nhịp cuối câu giúp người nghe cảm nhận rõ sự điềm tĩnh.`);
  } else if (voiceTone && voiceTone !== "chua_ro") {
    const toneDesc =
      voiceTone === "nhanh_cang"
        ? "Nhịp nói đang hơi nhanh và căng — thử dừng một nhịp thở ngắn trước khi trả lời câu hỏi quan trọng."
        : voiceTone === "khe_met"
          ? "Giọng hơi nhỏ hoặc mỏi hơi — uống nước ấm từng ngụm và nghỉ nói ngắn sẽ nhanh chóng hồi lại độ vang."
          : "Giọng ấm, rõ và đều nhịp là điểm cộng lớn giúp củng cố sự tin cậy trong giao tiếp.";
    paragraphs.push(`Về sắc thái giọng nói: ${toneDesc}`);
  }

  if (isNum(breathRatePerMin)) {
    cues.push(`Nhịp thở: ${Math.round(breathRatePerMin)} lần/phút`);
    paragraphs.push(
      breathRatePerMin > 18
        ? `Nhịp thở tự đo đang khoảng ${Math.round(breathRatePerMin)} lần/phút (hơi gấp). Ba vòng hít 4 giây – thở chậm 6 giây sẽ giúp hạ nhịp rõ rệt.`
        : `Nhịp thở tự đo khoảng ${Math.round(breathRatePerMin)} lần/phút — nằm trong vùng thư thái, rất thuận lợi để giữ tâm sáng.`,
    );
  }

  if (paragraphs.length === 0) {
    paragraphs.push("Chưa có số liệu tay 3D hoặc thanh âm trong lượt này. Hai kênh này bổ sung góc nhìn về thói quen hành động và hơi thở thực tế khi bạn muốn đối chiếu sâu hơn ở các trạm bên cạnh.");
  }

  return {
    id: "tay_va_thanh_am",
    titleVi: "4. Dáng Tay 3D & Thanh Âm",
    weightLabel: "Bổ trợ Khí – Hạnh",
    leadVi: "Kết nối tỷ lệ ngón tay bất biến góc xoay với độ vang và nhịp thở hiện tại.",
    paragraphs,
    cues,
  };
}

function buildSection5NhipSong({ sleepHours, stressLevel, postureSteady, manualFpPattern, manualPalmShape }) {
  const paragraphs = [];
  const cues = [];
  const sleep = isNum(sleepHours) ? sleepHours : null;
  const stress = isNum(stressLevel) ? stressLevel : 3;

  if (sleep !== null) cues.push(`Ngủ: ${sleep}h`);
  cues.push(`Căng thẳng: ${stress}/5`);
  cues.push(postureSteady === false ? "Vai cổ hơi gồng" : "Tư thế vững");

  const sleepText =
    sleep !== null && sleep < 6
      ? `Thời lượng ngủ hiện tại (${sleep} giờ) đang dưới ngưỡng hồi phục nên nét mỏi quanh mắt và sắc da dễ lộ rõ hơn thực tế — không nên vội diễn giải thành xu hướng dài hạn.`
      : sleep !== null && sleep >= 7
        ? `Bạn đã ngủ khoảng ${sleep} giờ, nền hồi phục thể chất khá tốt giúp thần khí thể hiện trung thực hơn.`
        : "Hãy đặt lại mức ngủ hôm nay để hệ thống tách rõ mệt tạm thời khỏi nét nền.";

  const stressText =
    stress >= 4
      ? "Mức căng thẳng tạm thời đang cao (≥4/5), dễ làm cơ mày cau nhẹ và giọng nhanh hơn bình thường."
      : stress <= 2
        ? "Tâm trạng đang ở vùng nhẹ nhàng, ít nhiễu nên thích hợp để tự soi và ghi nhận thói quen tốt."
        : "Mức căng thẳng ở ngưỡng trung bình — duy trì khoảng nghỉ ngắn mỗi giờ là đủ giữ nhịp.";

  const postureText =
    postureSteady === false
      ? "Tư thế vai cổ còn gồng hoặc cúi gần màn hình dễ kéo bóng đổ xuống hốc mắt."
      : "Tư thế ngồi thoải mái giúp ánh mắt có điểm tựa ổn định và hơi thở thông suốt.";

  paragraphs.push(`${sleepText} ${stressText} ${postureText}`);

  let tamLine = BANG_GIAM_GUIDE.hierarchy_rule_vi
    ? `${BANG_GIAM_GUIDE.hierarchy_rule_vi} Trong truyền thống Đông phương lẫn tâm lý học hành vi, giữ trọn lời hứa, lắng nghe hết câu và cư xử ngay thẳng luôn vượt xa mọi đường nét bề ngoài.`
    : "Trong truyền thống Đông phương lẫn tâm lý học hành vi, Tâm và Ngôn hành luôn chiếm trọng số lớn nhất (40%): giữ trọn lời hứa, lắng nghe hết câu và cư xử ngay thẳng luôn vượt xa mọi đường nét bề ngoài.";
  if (manualFpPattern === "whorl") {
    tamLine += " Với nét vân xoáy (ẩn dụ tự soi), điểm mạnh là chiều sâu tập trung nhưng đừng ôm đồm mọi việc một mình.";
  } else if (manualFpPattern === "arch") {
    tamLine += " Với nét vân vòm (ẩn dụ tự soi), sự bền bỉ từng bước là vốn quý — chỉ cần chủ động thử một cách làm mới mỗi tuần.";
  } else if (manualFpPattern === "loop") {
    tamLine += " Với nét vân móc (ẩn dụ tự soi), bạn linh hoạt hòa nhịp tốt nên nhớ giữ rõ một ranh giới ưu tiên cá nhân.";
  } else if (manualPalmShape === "philosophic" || manualPalmShape === "square") {
    tamLine += " Với dáng tay thiên về cân nhắc (gợi ý tự soi), song song suy xét hãy chốt sớm một bước thử nhỏ trong ngày.";
  }
  paragraphs.push(tamLine);

  return {
    id: "nhip_song_hien_tai",
    titleVi: "5. Đối Chiếu Nhịp Sống & Tâm · Ngôn Hành",
    weightLabel: "Tâm · 40%",
    leadVi: "Đặt mọi chỉ số hình khối trở về đúng bối cảnh ngủ nghỉ, áp lực và cách ứng xử hôm nay.",
    paragraphs,
    cues,
  };
}

function buildSection6LoTrinh({ sleepHours, stressLevel, postureSteady, eyeShen, m18 }) {
  const actions = [];
  const tired = (isNum(sleepHours) && sleepHours > 0 && sleepHours < 6) || (isNum(stressLevel) && stressLevel >= 4);

  actions.push(
    tired
      ? "Ngày 1–2 · Hồi phục nền: ngủ sớm hơn 45 phút trong hai tối liền và tắt màn hình gắt trước khi nghỉ 30 phút."
      : "Ngày 1–2 · Giữ nhịp sáng: đón 10 phút ánh sáng tự nhiên cạnh cửa sổ buổi sáng để duy trì thần sắc tươi tỉnh.",
  );

  actions.push(
    postureSteady === false
      ? "Ngày 3–4 · Thả lỏng vai cổ: nâng màn hình ngang tầm mắt và cứ 60 phút thả rơi vai, thở ra chậm 6 nhịp ba lần."
      : "Ngày 3–4 · Bảo vệ đôi mắt: cứ mỗi 20 phút nhìn gần, nhìn xa khoảng 6 mét trong 20 giây để cơ mí được nghỉ.",
  );

  const tensionHigh = m18?.co_bieu_cam_52?.available && m18.co_bieu_cam_52.tensionScore >= 45;
  actions.push(
    tensionHigh || (eyeShen && eyeShen.overallScore !== null && eyeShen.overallScore < 60)
      ? "Ngày 5 · Xả căng cơ mặt: đặt nhẹ lòng bàn tay ấm lên hai gò má và quanh mắt 2 phút trước khi ngủ tối."
      : "Ngày 5 · Chậm lại một nhịp: trong một cuộc trao đổi chính trong ngày, dừng nhẹ 1 nhịp thở trước khi đáp lời.",
  );

  actions.push(
    "Ngày 6–7 · Tự soi lại trong cùng ánh sáng: lặp lại Gương 3D ở cùng khung giờ sáng để tự nhận ra sự khác biệt giữa lúc ngủ đủ và lúc mệt — 100% ảnh ở lại trên máy bạn.",
  );

  return {
    id: "lo_trinh_duong_than",
    titleVi: "6. Lộ Trình Dưỡng Thân & Tự Soi Lại 7 Ngày",
    weightLabel: "Hành động thực tế",
    leadVi: "Bốn bước nhỏ dễ làm ngay tuần này để nuôi Khí và Thần từ gốc.",
    paragraphs: actions,
    cues: ["Theo dõi 7 ngày", "Không phán mệnh", "Xử lý tại máy"],
  };
}

/**
 * Dựng báo cáo **Chân Dung Thực Chứng 6 Phần** đầy đủ, không cắt 210 ký tự.
 * @param {object} [input]
 */
export function buildDeepPortrait0069(input = {}) {
  const safe = input && typeof input === "object" ? input : {};
  const m18 = safe.metrics18 || null;
  const eyeShen = safe.eyeShen || null;
  const posRppg = safe.posRppg || null;
  const hand3d = safe.hand3d || null;
  const faceResult = safe.faceResult || null;
  const palmResult = safe.palmResult || null;
  const selfieDistorted = Boolean(faceResult?.nguNhac?.selfieDistorted);

  const astFacts3d = m18 && typeof m18 === "object" ? toAstFacts3d(m18) : null;
  const contextFacts = {
    ...(isNum(safe.sleepHours) ? { sleepHours: safe.sleepHours } : {}),
    ...(isNum(safe.stressLevel) ? { stressLevel: safe.stressLevel } : {}),
  };
  const extraCitations = [];

  const sections = [
    buildSection1HinhKhoi(m18, faceResult, selfieDistorted, astFacts3d, contextFacts, extraCitations),
    buildSection2NhanThan(eyeShen, m18, astFacts3d, contextFacts, extraCitations),
    buildSection3KhiSac(m18, faceResult, posRppg, astFacts3d, eyeShen, contextFacts, safe.hierarchyAcknowledged === true, extraCitations),
    buildSection4TayVaThanhAm(hand3d, palmResult, safe.voiceMetrics || null, safe.voiceTone || "", safe.breathRatePerMin ?? null, extraCitations),
    buildSection5NhipSong({
      sleepHours: safe.sleepHours ?? null,
      stressLevel: safe.stressLevel ?? 3,
      postureSteady: safe.postureSteady,
      manualFpPattern: safe.manualFpPattern || "",
      manualPalmShape: safe.manualPalmShape || "",
    }),
    buildSection6LoTrinh({
      sleepHours: safe.sleepHours ?? null,
      stressLevel: safe.stressLevel ?? 3,
      postureSteady: safe.postureSteady,
      eyeShen,
      m18,
    }),
  ];

  const has3d = Boolean(m18 && typeof m18 === "object");
  const modeLabelVi = has3d
    ? eyeShen?.mode === "multi_frame_dynamic"
      ? "Chân dung 3D đa khung động"
      : "Chân dung 3D từ ảnh tĩnh (trần Nhãn Thần 65%)"
    : "Tự soi tổng hợp cục bộ";

  const plainTextSummary = sections
    .map((s) => `## ${s.titleVi} (${s.weightLabel})\n${s.paragraphs.join("\n")}`)
    .join("\n\n");

  const classicalCitations = collectClassicalCitations(eyeShen, hand3d, extraCitations);

  return {
    schema: "nt-deep-portrait-0069",
    generatedAt: new Date().toISOString(),
    modeLabelVi,
    has3dMetrics: has3d,
    sectionCount: sections.length,
    classicalCitations,
    sections,
    plainTextSummary,
  };
}
