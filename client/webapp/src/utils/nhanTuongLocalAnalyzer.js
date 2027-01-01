/**
 * nhanTuongLocalAnalyzer.js — Bộ phân tích Nhân Tướng 100% cục bộ trên trình duyệt khách.
 *
 * Bảo đảm kỹ thuật (Quyết định 0057 · Thứ bậc Hình < Khí < Thần < Tâm):
 * - KHÔNG gửi ảnh, pixel hay tọa độ nào qua mạng (0 byte lên máy chủ).
 * - KHÔNG lưu ảnh base64, điểm mốc hay dấu vân tay thô.
 * - Mọi bộ đệm pixel `<canvas>` đều ghi đè `0` ngay khi hoàn tất hoặc khi người dùng bấm Xóa.
 */

export const DEFAULT_TAM_DINH_LINES = Object.freeze({
  hairline: 0.14,
  brow: 0.39,
  noseBase: 0.67,
  chin: 0.92,
});

export const DEFAULT_NGU_NHAC_POINTS = Object.freeze({
  nam: { x: 0.5, y: 0.25 },
  dong: { x: 0.3, y: 0.52 },
  trung: { x: 0.5, y: 0.56 },
  tay: { x: 0.7, y: 0.52 },
  bac: { x: 0.5, y: 0.85 },
});

export const DEFAULT_PALM_BOX = Object.freeze({
  wristY: 0.82,
  knuckleY: 0.45,
  palmLeftX: 0.28,
  palmRightX: 0.72,
  middleTipY: 0.12,
});

export const PALM_SHAPE_LABELS = Object.freeze({
  square: "Vuông vức (trật tự, đều đặn)",
  spatulate: "Loè rộng (năng động, thích thử nghiệm)",
  philosophic: "Ngón rõ khớp (quan sát kỹ, suy xét chậm)",
  conic: "Thon mềm (nhạy cảm thẩm mỹ, tinh tế)",
  psychic: "Mảnh thanh (trí tưởng tượng phong phú)",
  elementary: "Thực tiễn (chắc gọn, chuộng giản dị)",
  mixed: "Hài hòa kết hợp",
  chua_ro: "Chưa chọn dáng tay",
});

export const FP_PATTERN_LABELS = Object.freeze({
  arch: "Vân vòm (gợi nhịp ổn định, chắc từng bước)",
  loop: "Vân móc (gợi độ linh hoạt, dễ thích nghi)",
  whorl: "Vân xoáy (gợi sự tập trung sâu, tự chủ)",
  low_contrast: "Chưa đủ rõ để gợi ý — hãy đưa gần ánh sáng hơn",
  chua_ro: "Chưa đối chiếu vân tay",
});

function clamp(v, lo, hi) {
  return Math.max(lo, Math.min(hi, v));
}

function luma(r, g, b) {
  return 0.299 * r + 0.587 * g + 0.114 * b;
}

/** Ghi đè bộ đệm pixel về 0 và thu hồi hoàn toàn canvas khỏi bộ nhớ trình duyệt. */
export function zeroizeCanvasAndBuffer(canvas, ctx, imageData) {
  try {
    if (imageData && imageData.data && typeof imageData.data.fill === "function") {
      imageData.data.fill(0);
    }
  } catch {
    // Bỏ qua nếu môi trường giả lập không cho phép fill
  }
  if (canvas) {
    try {
      if (ctx && typeof ctx.clearRect === "function") {
        ctx.clearRect(0, 0, canvas.width || 0, canvas.height || 0);
      }
    } catch {
      // Bỏ qua lỗi giải phóng ngữ cảnh
    }
    try {
      canvas.width = 0;
      canvas.height = 0;
    } catch {
      // Bỏ qua nếu phần tử đã hủy
    }
  }
}

/** Chuẩn hóa 4 vạch Tam Đình (0..1) bảo đảm luôn giữ thứ tự tăng dần an toàn. */
export function normalizeTamDinhLines(raw = {}) {
  const hairline = clamp(Number(raw.hairline ?? DEFAULT_TAM_DINH_LINES.hairline), 0.04, 0.45);
  const brow = clamp(Number(raw.brow ?? DEFAULT_TAM_DINH_LINES.brow), hairline + 0.08, 0.68);
  const noseBase = clamp(Number(raw.noseBase ?? DEFAULT_TAM_DINH_LINES.noseBase), brow + 0.08, 0.86);
  const chin = clamp(Number(raw.chin ?? DEFAULT_TAM_DINH_LINES.chin), noseBase + 0.08, 0.98);
  return { hairline, brow, noseBase, chin };
}

/** Tính tỷ lệ Tam Đình thuần hình học từ 4 vạch ngang người dùng kéo trên khung mặt. */
export function computeTamDinhRatios(lines) {
  const n = normalizeTamDinhLines(lines);
  const upper = n.brow - n.hairline;
  const middle = n.noseBase - n.brow;
  const lower = n.chin - n.noseBase;
  const total = Math.max(upper + middle + lower, 1e-6);
  const r1 = upper / total;
  const r2 = middle / total;
  const r3 = lower / total;
  const spread = Math.max(r1, r2, r3) - Math.min(r1, r2, r3);
  let noteVi = "Ba phần trên – giữa – dưới tương đối cân đối trong góc chụp hiện tại.";
  if (spread >= 0.12) {
    if (r1 >= r2 && r1 >= r3) {
      noteVi = "Phần trán hơi nổi hơn trong khung hình; hãy xem cùng ánh mắt và tư thế đầu thay vì suy đoán từ nét tĩnh.";
    } else if (r2 >= r1 && r2 >= r3) {
      noteVi = "Phần giữa hơi dài hơn trong khung hình; góc máy gần có thể kéo dài vùng này khá rõ.";
    } else {
      noteVi = "Phần cằm hơi dài hơn trong khung hình; giữ tư thế cổ thẳng giúp quan sát cân xứng hơn.";
    }
  }
  return {
    thuong: Number(r1.toFixed(2)),
    trung: Number(r2.toFixed(2)),
    ha: Number(r3.toFixed(2)),
    spread: Number(spread.toFixed(2)),
    noteVi,
  };
}

/** Tính cân xứng Ngũ Nhạc từ 5 điểm chạm do người dùng tự căn trên khung mặt. */
export function computeNguNhacBalance(points = DEFAULT_NGU_NHAC_POINTS, distanceCm = 150) {
  const p = { ...DEFAULT_NGU_NHAC_POINTS, ...points };
  const centerX = p.trung.x;
  const leftDist = Math.abs(centerX - p.dong.x);
  const rightDist = Math.abs(p.tay.x - centerX);
  const maxSide = Math.max(leftDist, rightDist, 1e-6);
  const asym = Math.abs(leftDist - rightDist) / maxSide;
  const selfieDistorted = Number(distanceCm) > 0 && Number(distanceCm) < 100;
  let noteVi = "Hai bên gò má tương đối cân xứng quanh trục giữa.";
  if (selfieDistorted) {
    noteVi = "Ảnh chụp gần (< 1 m) dễ làm rộng sống mũi khoảng 29–30%, nên không dùng tỷ lệ mũi để kết luận.";
  } else if (asym > 0.22) {
    noteVi = "Hai điểm gò má hơi lệch trục; thường do nghiêng đầu nhẹ hoặc ánh sáng chiếu một bên.";
  }
  return {
    leftRightAsymmetry: Number(asym.toFixed(2)),
    selfieDistorted,
    noteVi,
  };
}

/**
 * Đo chỉ số ánh sáng & sắc ấm cục bộ trên vùng mặt (KHÔNG tạo dữ liệu nhận diện).
 * Đầu vào: ImageData { data, width, height }. Trả về duy nhất số vô hướng + nhận xét tiếng Việt.
 */
export function analyzeFaceCanvasPixels(imageData, lines = DEFAULT_TAM_DINH_LINES, points = DEFAULT_NGU_NHAC_POINTS, distanceCm = 150) {
  const tamDinh = computeTamDinhRatios(lines);
  const nguNhac = computeNguNhacBalance(points, distanceCm);
  if (!imageData || !imageData.data || !imageData.width || !imageData.height) {
    return {
      hasPixels: false,
      tamDinh,
      nguNhac,
      lighting: null,
    };
  }
  const { data, width, height } = imageData;
  const n = normalizeTamDinhLines(lines);
  const y0 = Math.floor(n.hairline * height);
  const y1 = Math.max(y0 + 1, Math.floor(n.chin * height));
  const x0 = Math.floor(0.22 * width);
  const x1 = Math.max(x0 + 2, Math.floor(0.78 * width));
  const midX = Math.floor((x0 + x1) / 2);

  let sum = 0;
  let sumSq = 0;
  let warmSum = 0;
  let leftSum = 0;
  let leftN = 0;
  let rightSum = 0;
  let rightN = 0;
  let count = 0;

  for (let y = y0; y < y1; y += 2) {
    for (let x = x0; x < x1; x += 2) {
      const idx = (y * width + x) * 4;
      const r = data[idx];
      const g = data[idx + 1];
      const b = data[idx + 2];
      const yv = luma(r, g, b);
      sum += yv;
      sumSq += yv * yv;
      warmSum += r - b;
      if (x < midX) {
        leftSum += yv;
        leftN += 1;
      } else {
        rightSum += yv;
        rightN += 1;
      }
      count += 1;
    }
  }
  if (!count) {
    return { hasPixels: false, tamDinh, nguNhac, lighting: null };
  }
  const mean = sum / count;
  const variance = Math.max(0, sumSq / count - mean * mean);
  const contrast = Math.sqrt(variance);
  const leftMean = leftN ? leftSum / leftN : mean;
  const rightMean = rightN ? rightSum / rightN : mean;
  const shadowDelta = Math.abs(leftMean - rightMean);
  const warmth = warmSum / count;

  const isLowLight = mean < 88;
  const isOverExposed = mean > 215;
  const isUnevenLight = shadowDelta > 28;
  let lightNoteVi = "Ánh sáng khá đều và rõ để tự quan sát sắc mặt.";
  if (isLowLight) lightNoteVi = "Khung hình hơi tối — nên hướng mặt về phía ánh sáng ban ngày trước khi xem khí sắc.";
  else if (isOverExposed) lightNoteVi = "Ánh sáng hơi gắt dễ lóa màu da thật — thử lùi nhẹ khỏi đèn chiếu thẳng.";
  else if (isUnevenLight) lightNoteVi = "Ánh sáng nghiêng rõ giữa hai bên mặt — dễ tạo cảm giác lệch không có thật.";

  let toneHintVi = "Sắc ánh trung tính";
  if (warmth > 28) toneHintVi = "Ánh ấm (dễ chịu ảnh hưởng đèn vàng hoặc nắng)";
  else if (warmth < 4) toneHintVi = "Ánh mát (dễ chịu ảnh hưởng đèn trắng lạnh)";

  return {
    hasPixels: true,
    tamDinh,
    nguNhac,
    lighting: {
      brightness: Math.round(mean),
      contrast: Math.round(contrast),
      shadowDelta: Math.round(shadowDelta),
      isLowLight,
      isOverExposed,
      isUnevenLight,
      toneHintVi,
      lightNoteVi,
    },
  };
}

/** Ước lượng độ rõ nếp chỉ tay & gợi ý nhóm dáng tay từ 4 mốc người dùng căn cục bộ. */
export function analyzePalmCanvasPixels(imageData, box = DEFAULT_PALM_BOX, manualShape = "chua_ro") {
  const palmW = Math.max(0.08, Number(box.palmRightX ?? 0.72) - Number(box.palmLeftX ?? 0.28));
  const palmH = Math.max(0.1, Number(box.wristY ?? 0.82) - Number(box.knuckleY ?? 0.45));
  const fingerH = Math.max(0.08, Number(box.knuckleY ?? 0.45) - Number(box.middleTipY ?? 0.12));
  const palmRatio = palmH / palmW;
  const fingerToPalm = fingerH / palmH;

  let estimatedShape = "mixed";
  if (palmRatio < 0.92 && fingerToPalm < 0.78) estimatedShape = "elementary";
  else if (palmRatio <= 1.12 && fingerToPalm < 0.85) estimatedShape = "square";
  else if (palmRatio <= 1.1 && fingerToPalm >= 0.95) estimatedShape = "philosophic";
  else if (palmRatio > 1.12 && fingerToPalm >= 0.9) estimatedShape = "conic";
  else if (palmRatio > 1.2) estimatedShape = "psychic";
  else if (palmRatio < 1.0 && fingerToPalm >= 0.82) estimatedShape = "spatulate";

  const activeShape = manualShape && manualShape !== "chua_ro" ? manualShape : estimatedShape;

  let clarity = null;
  if (imageData && imageData.data && imageData.width > 4 && imageData.height > 4) {
    const { data, width, height } = imageData;
    const x0 = Math.floor(clamp(box.palmLeftX ?? 0.28, 0.05, 0.85) * (width - 1));
    const x1 = Math.min(width - 1, Math.max(x0 + 1, Math.floor(clamp(box.palmRightX ?? 0.72, 0.15, 0.95) * (width - 1))));
    const y0 = Math.floor(clamp(box.knuckleY ?? 0.45, 0.1, 0.85) * (height - 1));
    const y1 = Math.min(height - 1, Math.max(y0 + 1, Math.floor(clamp(box.wristY ?? 0.82, 0.2, 0.98) * (height - 1))));
    let gradSum = 0;
    let brightSum = 0;
    let count = 0;
    for (let y = y0 + 1; y < y1 - 1; y += 1) {
      for (let x = x0 + 1; x < x1 - 1; x += 1) {
        const i = (y * width + x) * 4;
        const c = luma(data[i], data[i + 1], data[i + 2]);
        const r = luma(data[i + 4], data[i + 5], data[i + 6]);
        const d = luma(data[i + width * 4], data[i + width * 4 + 1], data[i + width * 4 + 2]);
        gradSum += Math.abs(r - c) + Math.abs(d - c);
        brightSum += c;
        count += 1;
      }
    }
    if (count) {
      const avgGrad = gradSum / count;
      const avgBright = brightSum / count;
      const level = avgBright < 75 ? "thieu_sang" : avgGrad >= 18 ? "ro" : avgGrad >= 9 ? "trung_binh" : "mo";
      const noteVi =
        level === "thieu_sang"
          ? "Lòng tay hơi thiếu sáng — thử nghiêng tay gần cửa sổ để nhìn rõ 3 đường chính."
          : level === "ro"
            ? "Độ tương phản nếp tay tốt — dễ tự đối chiếu Tâm, Trí và Sinh đạo."
            : level === "trung_binh"
              ? "Nếp tay ở mức vừa — bạn vẫn có thể tự xác nhận 3 đường bằng mắt thường."
              : "Ảnh hơi mờ nhẹ — giữ tay phẳng yên khoảng 1 giây khi chụp.";
      clarity = { level, noteVi, score: Math.round(avgGrad) };
    }
  }

  return {
    palmRatio: Number(palmRatio.toFixed(2)),
    fingerToPalm: Number(fingerToPalm.toFixed(2)),
    estimatedShape,
    activeShape,
    shapeLabel: PALM_SHAPE_LABELS[activeShape] || PALM_SHAPE_LABELS.mixed,
    clarity,
  };
}

/**
 * Ước lượng khuynh hướng vân tay cục bộ bằng độ đồng hướng gradient vùng trung tâm.
 * Chỉ trả về gợi ý nhóm (Vòm / Móc / Xoáy) để khách tự nhìn kính lúp đối chiếu; KHÔNG trích xuất điểm đặc trưng.
 */
export function analyzeFingerprintCanvasPixels(imageData) {
  if (!imageData || !imageData.data || imageData.width < 12 || imageData.height < 12) {
    return {
      patternHint: "low_contrast",
      patternLabel: FP_PATTERN_LABELS.low_contrast,
      sharpness: 0,
      coherence: 0,
    };
  }
  const { data, width, height } = imageData;
  const cx = width / 2;
  const cy = height / 2;
  const radius = Math.min(width, height) * 0.36;
  const r2 = radius * radius;

  let jxx = 0;
  let jyy = 0;
  let jxy = 0;
  let gradMagSum = 0;
  let radialAlignSum = 0;
  let count = 0;

  for (let y = 2; y < height - 2; y += 2) {
    for (let x = 2; x < width - 2; x += 2) {
      const dx = x - cx;
      const dy = y - cy;
      if (dx * dx + dy * dy > r2) continue;
      const idx = (y * width + x) * 4;
      const gx =
        luma(data[idx + 4], data[idx + 5], data[idx + 6]) -
        luma(data[idx - 4], data[idx - 3], data[idx - 2]);
      const gy =
        luma(data[idx + width * 4], data[idx + width * 4 + 1], data[idx + width * 4 + 2]) -
        luma(data[idx - width * 4], data[idx - width * 4 + 1], data[idx - width * 4 + 2]);
      const mag = Math.hypot(gx, gy);
      if (mag < 2) continue;
      jxx += gx * gx;
      jyy += gy * gy;
      jxy += gx * gy;
      gradMagSum += mag;
      const dist = Math.hypot(dx, dy);
      if (dist > 3) {
        // Vân xoáy có gradient gần trùng phương bán kính (cos^2 ≈ 1)
        const cosA = (gx * dx + gy * dy) / (mag * dist);
        radialAlignSum += cosA * cosA;
      }
      count += 1;
    }
  }

  if (count < 20) {
    return {
      patternHint: "low_contrast",
      patternLabel: FP_PATTERN_LABELS.low_contrast,
      sharpness: 0,
      coherence: 0,
    };
  }
  const sharpness = gradMagSum / count;
  const trace = jxx + jyy + 1e-6;
  const diff = Math.hypot(jxx - jyy, 2 * jxy);
  const coherence = diff / trace;
  const radialAlign = radialAlignSum / count;

  let patternHint = "loop";
  if (sharpness < 14) patternHint = "low_contrast";
  else if (coherence > 0.52) patternHint = "arch";
  else if (radialAlign > 0.58 && coherence < 0.34) patternHint = "whorl";
  else patternHint = "loop";

  return {
    patternHint,
    patternLabel: FP_PATTERN_LABELS[patternHint],
    sharpness: Math.round(sharpness),
    coherence: Number(coherence.toFixed(2)),
  };
}

/**
 * Xuất bản đọc 3 tầng 2027 tuân thủ thứ bậc Hình (10%) < Khí (20%) < Thần (30%) < Tâm (40%),
 * cặp hình tượng kép (Thiên nhiên + Đời sống hiện đại 2027) và tuyệt đối phi định mệnh.
 */
export function buildThreeLayer2027Report(input = {}) {
  const sleepHours = Number(input.sleepHours);
  const stressLevel = Number(input.stressLevel || 3);
  const postureSteady = input.postureSteady !== false;
  const voiceTone = input.voiceTone || "chua_ro";
  const voiceMetrics = input.voiceMetrics || null;
  const faceResult = input.faceResult || null;
  const palmResult = input.palmResult || null;
  const fpResult = input.fpResult || null;
  const manualFp = input.manualFpPattern && input.manualFpPattern !== "chua_ro"
    ? input.manualFpPattern
    : null;
  const activeFp = manualFp || (fpResult?.patternHint !== "low_contrast" ? fpResult?.patternHint : null) || "chua_ro";

  const channelsUsed = [];
  if (faceResult || input.hasFaceManual) channelsUsed.push("Tướng mặt");
  if (palmResult || (input.manualPalmShape && input.manualPalmShape !== "chua_ro")) channelsUsed.push("Chỉ tay");
  if (activeFp !== "chua_ro") channelsUsed.push("Vân tay");
  if (voiceTone !== "chua_ro" || voiceMetrics) channelsUsed.push("Thanh âm");
  if (!channelsUsed.length) channelsUsed.push("Tự soi cơ bản");

  const tired = (Number.isFinite(sleepHours) && sleepHours > 0 && sleepHours < 6) || stressLevel >= 4;
  const fresh = Number.isFinite(sleepHours) && sleepHours >= 7 && stressLevel <= 2 && postureSteady;

  const tier1 = tired
    ? {
      headline_vi: "Cơ thể đang báo hiệu cần giảm tải để sắc diện và ánh mắt dịu lại.",
      imagery_nature_vi: "mặt hồ có gió lăn tăn cần một buổi lặng để lắng trong trở lại",
      imagery_modern_vi: "chiếc điện thoại đang chạy nhiều ứng dụng nền làm nóng máy",
      tempo_vi: "Nét căng hôm nay phản ánh giấc ngủ và áp lực ngắn hạn, không phải nét cố định của bạn.",
      tension_vi: "Dễ nói nhanh, cau nhẹ vùng trán hoặc cảm thấy nặng vai khi cố chốt nhiều việc liền lúc.",
      action_now_vi: "Ngủ sớm hơn 45 phút tối nay, uống đủ nước và thả lỏng vai hàm 3 nhịp trước cuộc trò chuyện quan trọng.",
    }
    : fresh
      ? {
        headline_vi: "Nền năng lượng đang sáng rõ và cân bằng — rất hợp giữ nhịp đều.",
        imagery_nature_vi: "suối đầu nguồn trong veo chảy êm giữa hai bờ đá vững",
        imagery_modern_vi: "màn hình vừa đủ sáng ở chế độ dễ chịu, chạy mượt suốt buổi",
        tempo_vi: "Thần thái thoải mái giúp giọng nói rõ chữ và dễ tạo thiện cảm tự nhiên khi giao tiếp.",
        tension_vi: "Dễ nhận thêm quá nhiều việc phụ vì thấy đang khỏe — giữ khoảng nghỉ đều mới bền lâu.",
        action_now_vi: "Dùng sự tỉnh táo sáng mai hoàn tất 1 việc quan trọng nhất và giữ lịch nghỉ giữa buổi.",
      }
      : {
        headline_vi: "Nhịp hiện tại khá ổn định — chăm nếp sống đều sẽ nâng rõ thần thái.",
        imagery_nature_vi: "dải mây sáng buổi sớm trên sườn đồi thoáng gió",
        imagery_modern_vi: "bàn làm việc gọn gàng mở sẵn đúng một cửa sổ ưu tiên",
        tempo_vi: "Hình dáng tĩnh chỉ là khung nền; cách thở, tư thế và lời nói hằng ngày mới tạo dấu ấn bền nhất.",
        tension_vi: "Chưa cần chạy theo chỉnh sửa bề ngoài — thiếu đều giờ ngủ và ít vận động mới làm khí sắc trầm xuống.",
        action_now_vi: "Giữ 1 thói quen nhỏ (ngủ đúng giờ hoặc đi bộ 15 phút ngoài trời) liên tục 7 ngày để tự cảm nhận.",
      };

  const voiceToneNote =
    voiceTone === "nhanh_cang"
      ? "Nhịp nói hơi nhanh hoặc căng — hạ tốc độ cuối câu giúp khí lắng hơn."
      : voiceTone === "khe_met"
        ? "Giọng hơi nhỏ hoặc mỏi — uống nước ấm và nghỉ nói ngắn giúp hồi hơi."
        : voiceTone === "am_vung"
          ? "Giọng ấm và đều nhịp là điểm cộng rõ rệt cho khí sắc hôm nay."
          : "";

  const selfieNote = faceResult?.nguNhac?.selfieDistorted
    ? "Lưu ý: góc máy gần dễ làm rộng sống mũi, nên bỏ qua tỷ lệ mũi tĩnh."
    : "";

  const hinhDetail = [
    faceResult?.tamDinh?.noteVi || "Tỷ lệ khuôn mặt chỉ là nền tham khảo khi chụp đủ sáng ở khoảng cách thoải mái.",
    selfieNote,
  ].filter(Boolean).join(" ").slice(0, 210);

  const khiDetail = [
    faceResult?.lighting?.lightNoteVi || "Khí sắc thay đổi theo giấc ngủ, ánh sáng phòng, thời tiết và vận động hằng ngày.",
    voiceMetrics && (voiceMetrics.thanhScore > 0 || voiceMetrics.amScore > 0)
      ? `Nhịp giọng tại máy: Thanh ${voiceMetrics.thanhScore} · Âm ${voiceMetrics.amScore}.`
      : voiceToneNote,
  ].filter(Boolean).join(" ").slice(0, 210);

  const thanDetail = !postureSteady
    ? "Khi vai gồng hoặc cúi gần màn hình lâu, nét mệt dễ hiện quanh mắt hơn thực tế — thả lỏng vai sẽ đổi ngay thần thái."
    : voiceTone === "nhanh_cang"
      ? "Tư thế đang vững, chỉ cần chậm lại 1 nhịp trước khi đáp lời để ánh mắt và giọng nói cùng thư thả."
      : "Tư thế vững và nhịp thở êm giúp ánh mắt có điểm tựa và giọng nói dễ nghe hơn.";

  const activePalmShape = input.manualPalmShape && input.manualPalmShape !== "chua_ro"
    ? input.manualPalmShape
    : "";

  let tamReflect = "";
  if (activeFp === "whorl") {
    tamReflect = "Với nét vân xoáy (chỉ là ẩn dụ tự soi), dễ tập trung sâu nhưng đôi khi ôm đồm một mình.";
  } else if (activeFp === "arch") {
    tamReflect = "Với nét vân vòm (chỉ là ẩn dụ tự soi), hợp nhịp chắc bước nhưng nên mở thử 1 điều mới mỗi tuần.";
  } else if (activeFp === "loop") {
    tamReflect = "Với nét vân móc (chỉ là ẩn dụ tự soi), linh hoạt theo bối cảnh nên nhớ giữ 1 ranh giới ưu tiên rõ.";
  } else if (activePalmShape === "philosophic" || activePalmShape === "square") {
    tamReflect = "Với dáng tay cân nhắc (chỉ là gợi ý tự soi), nhớ chốt sớm 1 bước nhỏ song song suy xét.";
  } else if (activePalmShape === "conic" || activePalmShape === "psychic") {
    tamReflect = "Với nét nhạy cảm (chỉ là gợi ý tự soi), nên neo vào lịch ngủ nghỉ và 1 việc rõ mỗi sáng.";
  }

  const tamDetail = [
    "Luôn chiếm trọng số lớn nhất: giữ lời hứa và lắng nghe trọn câu vượt xa mọi nét mặt hay đường tay.",
    tamReflect,
  ].filter(Boolean).join(" ").slice(0, 210);

  const layerNotes = [
    { key: "hinh", label: "Hình (10%)", detail: hinhDetail },
    { key: "khi", label: "Khí (20%)", detail: khiDetail },
    { key: "than", label: "Thần (30%)", detail: thanDetail },
    { key: "tam", label: "Tâm & Ngôn hành (40%)", detail: tamDetail },
  ];

  const habit1 = tired
    ? "Ngày 1–2 (Giấc ngủ & Ánh sáng): ngủ sớm hơn 45 phút hai tối liền và tạm rời màn hình trước khi ngủ 30 phút."
    : faceResult?.lighting?.isLowLight
      ? "Ngày 1–2 (Ánh sáng tự nhiên): đón 10 phút nắng nhẹ cạnh cửa sổ mỗi sáng để khí sắc tươi tỉnh tự nhiên."
      : fresh
        ? "Ngày 1–2 (Giữ nhịp sáng): giữ nguyên giờ ngủ đều và dành 30 phút đầu sáng cho việc quan trọng nhất."
        : "Ngày 1–2 (Giấc ngủ & Ánh sáng): đón 10 phút nắng nhẹ buổi sáng và tắt màn hình gắt trước khi ngủ 30 phút.";

  const breathLow = voiceTone === "nhanh_cang" || voiceMetrics?.suggestedAmDuAm === "hut_hoi";
  const habit2 = breathLow
    ? "Ngày 3–5 (Nhịp thở & Giọng): trước cuộc trao đổi quan trọng, hít 4 nhịp — thở chậm 6 nhịp ba lần và nói chậm cuối câu."
    : voiceTone === "khe_met"
      ? "Ngày 3–5 (Dưỡng giọng & Hơi): uống nước ấm từng ngụm, xen 15 phút nghỉ nói giữa buổi để hồi lại độ vang."
      : !postureSteady
        ? "Ngày 3–5 (Tư thế & Vai cổ): nâng màn hình ngang tầm mắt và cứ 60 phút thả lỏng vai 3 nhịp thở chậm."
        : "Ngày 3–5 (Hơi thở & Tư thế): cứ 60 phút đứng vươn vai nhẹ, hít chậm 4 nhịp — thở ra 6 nhịp.";

  const habit3 = stressLevel >= 4
    ? "Ngày 6–7 (Giảm tải & Kết nối): hoãn hoặc nhờ chia sẻ 1 việc chưa gấp, rồi trò chuyện nhẹ với người đáng tin."
    : activeFp === "whorl" || activePalmShape === "philosophic"
      ? "Ngày 6–7 (Mở góc nhìn): chia sẻ bản nháp công việc sớm cho 1 người tin cậy thay vì tự chỉnh mãi một mình."
      : activeFp === "loop" || activePalmShape === "conic"
        ? "Ngày 6–7 (Giữ ranh giới): từ chối khéo 1 việc gây xao nhãng để dồn trọn tâm trí cho lời hứa chính."
        : "Ngày 6–7 (Tâm & Giao tiếp): lắng nghe trọn câu trước khi đáp lại và gửi 1 lời ghi nhận cụ thể cho người thân.";

  const habits = [habit1, habit2, habit3];

  const tamDinhNote = faceResult?.tamDinh
    ? `Tam Đình ${Math.round(faceResult.tamDinh.thuong * 100)}–${Math.round(faceResult.tamDinh.trung * 100)}–${Math.round(faceResult.tamDinh.ha * 100)}%`
    : "Chưa căn Tam Đình";

  const palmLabel = palmResult?.shapeLabel
    || PALM_SHAPE_LABELS[input.manualPalmShape]
    || PALM_SHAPE_LABELS.chua_ro;

  const fpLabel = FP_PATTERN_LABELS[activeFp] || FP_PATTERN_LABELS.chua_ro;

  return {
    generatedAt: new Date().toISOString(),
    channelsUsed,
    zeroUploadConfirmed: true,
    palmLabel,
    fpLabel,
    tier1,
    tier2: {
      principleVi: "Hình (10%) < Khí (20%) < Thần (30%) < Tâm & Ngôn hành (40%)",
      summaryVi: `${tamDinhNote} · ${palmLabel} · ${fpLabel}`,
      layers: layerNotes,
      nguNhacNoteVi: faceResult?.nguNhac?.noteVi || "",
      palmClarityNoteVi: palmResult?.clarity?.noteVi || "",
    },
    tier3: {
      titleVi: "Thực hành 7 ngày tự chuyển hóa",
      habits,
    },
  };
}
