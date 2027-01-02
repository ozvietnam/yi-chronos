/**
 * nhanTuongFaceMultiAngle.js — Bộ máy quét gương mặt đa góc 100% cục bộ (decisions/0064).
 *
 * Bảo mật tuyệt đối:
 * - Chỉ đọc khung hình tạm kích thước 128×160 trên bộ nhớ RAM, xóa sạch về 0 ngay cuối mỗi khung hình (`data.fill(0)`).
 * - Không giữ ảnh gốc, không tạo chuỗi base64, không trích vector nhận dạng khuôn mặt, không gọi mạng.
 * - Chỉ xuất các chỉ số vô hướng tổng hợp (yaw/pitch tương đối, độ cân xứng sáng, độ nét) để ghép vào báo cáo
 *   3 tầng Ngũ Nhạc 3 chiều + Thần khí động Băng Giám và bản ghi Tầng 8 (`nt-layer8-v1`).
 */

export const SCAN_WIDTH = 128;
export const SCAN_HEIGHT = 160;
export const SCAN_TICK_COUNT = 32;
export const SCAN_INTERVAL_MS = 110; // ~9 khung/giây (trong dải 8–10 khung/giây)
export const SKIP_AFTER_MS = 5000;
export const YAW_LEFT_THRESHOLD = -0.14;
export const YAW_RIGHT_THRESHOLD = 0.14;
export const PITCH_UP_THRESHOLD = 0.09;
export const STABLE_FRAMES_REQUIRED = 2;

export const FACE_SCAN_ANGLES = Object.freeze([
  Object.freeze({
    id: "front",
    step: 1,
    shortLabel: "Nhìn thẳng",
    instructionVi: "1/4 · Nhìn thẳng vào vòng gương Oval",
    hintVi: "Giữ khuôn mặt ở giữa khung và ánh sáng đều trước mặt.",
    tickStart: 0,
    tickCount: 8,
  }),
  Object.freeze({
    id: "left",
    step: 2,
    shortLabel: "Quay trái",
    instructionVi: "2/4 · Quay nhẹ mặt sang trái",
    hintVi: "Giữ ánh mắt vẫn hướng về màn hình để bắt góc gò má.",
    tickStart: 8,
    tickCount: 8,
  }),
  Object.freeze({
    id: "right",
    step: 3,
    shortLabel: "Quay phải",
    instructionVi: "3/4 · Quay nhẹ mặt sang phải",
    hintVi: "Xoay nhẹ vừa đủ để thấy độ cân xứng hai bên hàm.",
    tickStart: 16,
    tickCount: 8,
  }),
  Object.freeze({
    id: "up",
    step: 4,
    shortLabel: "Ngẩng nhẹ",
    instructionVi: "4/4 · Ngẩng nhẹ cằm lên một chút",
    hintVi: "Giữ nhịp thở êm để hoàn tất góc trán và sống mũi.",
    tickStart: 24,
    tickCount: 8,
  }),
]);

function clamp(n, min, max) {
  return Math.max(min, Math.min(max, n));
}

function round2(n) {
  return Math.round(n * 100) / 100;
}

/**
 * Phân tích thô 1 khung hình RGBA `128×160` và xóa trắng toàn bộ pixel ngay trước khi trả về.
 * Trả về chỉ số vô hướng thô (`yaw`, `pitch`, `brightness`, `sharpness`, `centered`) — 0 pixel lưu lại.
 */
export function analyzeFaceFrame128x160(imageData) {
  const fallback = {
    valid: false,
    yaw: 0,
    pitch: 0,
    brightness: 0,
    sharpness: 0,
    centered: false,
  };
  if (!imageData || !imageData.data || typeof imageData.data.fill !== "function") {
    return fallback;
  }

  const data = imageData.data;
  const w = Number(imageData.width) || SCAN_WIDTH;
  const h = Number(imageData.height) || SCAN_HEIGHT;
  if (w < 16 || h < 16 || data.length < w * h * 4) {
    data.fill(0);
    return fallback;
  }

  try {
    // Vùng trung tâm Oval (15%..85% ngang, 10%..90% dọc)
    const x0 = Math.floor(w * 0.15);
    const x1 = Math.ceil(w * 0.85);
    const y0 = Math.floor(h * 0.1);
    const y1 = Math.ceil(h * 0.9);
    const cx = w * 0.5;
    const cy = h * 0.5;

    let sumLuma = 0;
    let sumWeight = 0;
    let sumWeightX = 0;
    let sumWeightY = 0;
    let pxCount = 0;
    let leftLuma = 0;
    let rightLuma = 0;
    let upperLuma = 0;
    let lowerLuma = 0;
    let lapSum = 0;
    let lapSq = 0;
    let lapCount = 0;

    // Bản đồ xám tạm để tính Laplacian 4 hướng (được zero cuối khối finally)
    const gray = new Uint8Array(w * h);
    for (let y = y0; y < y1; y += 1) {
      const rowOffset = y * w;
      for (let x = x0; x < x1; x += 1) {
        const idx = (rowOffset + x) * 4;
        const luma = 0.299 * data[idx] + 0.587 * data[idx + 1] + 0.114 * data[idx + 2];
        gray[rowOffset + x] = luma;
        // Chỉ cộng trọng số từ vùng đủ sáng hơn ngưỡng nền tối
        const weight = Math.max(0, luma - 28);
        sumLuma += luma;
        sumWeight += weight;
        sumWeightX += weight * x;
        sumWeightY += weight * y;
        pxCount += 1;
        if (x < cx) leftLuma += luma;
        else rightLuma += luma;
        if (y < cy) upperLuma += luma;
        else lowerLuma += luma;
      }
    }

    for (let y = y0 + 1; y < y1 - 1; y += 2) {
      const rowOffset = y * w;
      for (let x = x0 + 1; x < x1 - 1; x += 2) {
        const c = gray[rowOffset + x];
        const lap =
          4 * c -
          gray[rowOffset + x - 1] -
          gray[rowOffset + x + 1] -
          gray[rowOffset - w + x] -
          gray[rowOffset + w + x];
        lapSum += lap;
        lapSq += lap * lap;
        lapCount += 1;
      }
    }

    gray.fill(0);

    const avgBrightness = pxCount > 0 ? sumLuma / pxCount : 0;
    const safeWeight = sumWeight > 1 ? sumWeight : 1;
    const centroidX = sumWeightX / safeWeight;
    const centroidY = sumWeightY / safeWeight;

    // Độ lệch ngang yaw (-1..+1): kết hợp chênh lệch độ sáng trái/phải và lệch tâm.
    const lrTotal = leftLuma + rightLuma || 1;
    const lrAsym = (rightLuma - leftLuma) / lrTotal;
    const shiftX = (centroidX - cx) / (w * 0.35);
    const yaw = clamp(round2(lrAsym * 1.45 + shiftX * 0.55), -1, 1);

    // Độ ngẩng cằm pitch (-1..+1): vùng trên sáng hơn vùng dưới khi ngẩng nhẹ.
    const udTotal = upperLuma + lowerLuma || 1;
    const udAsym = (upperLuma - lowerLuma) / udTotal;
    const shiftY = (cy - centroidY) / (h * 0.35);
    const pitch = clamp(round2(udAsym * 1.35 + shiftY * 0.45), -1, 1);

    const lapMean = lapCount > 0 ? lapSum / lapCount : 0;
    const sharpness = lapCount > 0 ? Math.max(0, round2(lapSq / lapCount - lapMean * lapMean)) : 0;
    const centered = avgBrightness >= 38 && Math.abs(shiftX) <= 0.45 && Math.abs(shiftY) <= 0.45;

    return {
      valid: avgBrightness >= 30,
      yaw,
      pitch,
      brightness: round2(avgBrightness),
      sharpness,
      centered,
    };
  } finally {
    // Xóa sạch toàn bộ dữ liệu ảnh tạm trên RAM ngay lập tức.
    data.fill(0);
  }
}

export function matchesAngleStep(stepId, metrics) {
  if (!metrics || !metrics.valid) return false;
  switch (stepId) {
    case "front":
      return metrics.centered && Math.abs(metrics.yaw) < 0.1 && Math.abs(metrics.pitch) < 0.12;
    case "left":
      return metrics.yaw <= YAW_LEFT_THRESHOLD;
    case "right":
      return metrics.yaw >= YAW_RIGHT_THRESHOLD;
    case "up":
      return metrics.pitch >= PITCH_UP_THRESHOLD;
    default:
      return false;
  }
}

/**
 * Tạo máy trạng thái 4 góc xoay + 32 vạch sáng quanh vòng gương Oval.
 */
export function createScanStateMachine({ skipAfterMs = SKIP_AFTER_MS } = {}) {
  let stepIndex = 0;
  let stepStartedAt = null;
  let stableCount = 0;
  const captured = {};
  const skipped = [];
  const tickStates = new Array(SCAN_TICK_COUNT).fill("idle");

  function currentStep() {
    return stepIndex < FACE_SCAN_ANGLES.length ? FACE_SCAN_ANGLES[stepIndex] : null;
  }

  function refreshTicks() {
    for (let i = 0; i < FACE_SCAN_ANGLES.length; i += 1) {
      const def = FACE_SCAN_ANGLES[i];
      let st = "idle";
      if (captured[def.id]) st = "done";
      else if (skipped.includes(def.id)) st = "skipped";
      else if (i === stepIndex) st = "active";
      for (let t = def.tickStart; t < def.tickStart + def.tickCount; t += 1) {
        if (st === "active" && t - def.tickStart < stableCount * 4) {
          tickStates[t] = "locking";
        } else {
          tickStates[t] = st;
        }
      }
    }
  }

  function snapshot(nowMs = 0) {
    const step = currentStep();
    const elapsedMs = stepStartedAt !== null && step ? Math.max(0, nowMs - stepStartedAt) : 0;
    const doneCount = FACE_SCAN_ANGLES.filter((a) => Boolean(captured[a.id]) || skipped.includes(a.id)).length;
    refreshTicks();
    return {
      stepIndex,
      currentStep: step,
      done: step === null,
      doneCount,
      capturedCount: Object.keys(captured).length,
      capturedIds: Object.keys(captured),
      skippedIds: [...skipped],
      tickStates: [...tickStates],
      elapsedMs,
      canSkipCurrent: Boolean(step && elapsedMs >= skipAfterMs),
      summary: step === null ? buildSummary() : null,
    };
  }

  function buildSummary() {
    const entries = Object.values(captured);
    const avgSharp =
      entries.length > 0
        ? round2(entries.reduce((acc, e) => acc + (e.sharpness || 0), 0) / entries.length)
        : 0;
    const avgBright =
      entries.length > 0
        ? round2(entries.reduce((acc, e) => acc + (e.brightness || 0), 0) / entries.length)
        : 0;
    const yawL = captured.left?.yaw ?? 0;
    const yawR = captured.right?.yaw ?? 0;
    const pitchU = captured.up?.pitch ?? 0;
    const asym = Math.abs(Math.abs(yawL) - Math.abs(yawR));
    const symmetryScore = clamp(Math.round((1 - asym) * 100), 60, 100);
    return {
      anglesCompleted: Object.keys(captured).length,
      skippedAngles: [...skipped],
      yawLeft: yawL,
      yawRight: yawR,
      pitchUp: pitchU,
      symmetryScore,
      sharpnessAvg: avgSharp,
      brightnessAvg: avgBright,
      zeroBytesRetained: true,
    };
  }

  function advance() {
    stableCount = 0;
    stepIndex += 1;
    stepStartedAt = null;
  }

  function start(nowMs = 0) {
    stepIndex = 0;
    stepStartedAt = nowMs;
    stableCount = 0;
    for (const k of Object.keys(captured)) delete captured[k];
    skipped.length = 0;
    return snapshot(nowMs);
  }

  function ingestFrame(metrics, nowMs = 0) {
    const step = currentStep();
    if (!step) return snapshot(nowMs);
    if (stepStartedAt === null) stepStartedAt = nowMs;

    if (matchesAngleStep(step.id, metrics)) {
      stableCount += 1;
      if (stableCount >= STABLE_FRAMES_REQUIRED) {
        captured[step.id] = {
          yaw: metrics.yaw,
          pitch: metrics.pitch,
          brightness: metrics.brightness,
          sharpness: metrics.sharpness,
        };
        advance();
        if (currentStep()) stepStartedAt = nowMs;
      }
    } else {
      stableCount = Math.max(0, stableCount - 1);
    }
    return snapshot(nowMs);
  }

  function skipCurrentAngle(nowMs = 0) {
    const step = currentStep();
    if (!step) return snapshot(nowMs);
    skipped.push(step.id);
    advance();
    if (currentStep()) stepStartedAt = nowMs;
    return snapshot(nowMs);
  }

  return {
    start,
    ingestFrame,
    skipCurrentAngle,
    getSnapshot: snapshot,
  };
}

/**
 * Tạo luận giải 3 tầng Ngũ Nhạc 3 chiều + Thần khí động Băng Giám (0 từ cấm UI).
 */
export function buildMultiAngleInsight(summary) {
  const s = summary || {};
  const angles = Number(s.anglesCompleted) || 0;
  const sym = Number(s.symmetryScore) || 85;
  const bright = Number(s.brightnessAvg) || 0;

  const nguNhacNote =
    angles >= 3
      ? `Đã đối chiếu đủ ${angles}/4 góc xoay quanh trục mũi — độ cân xứng ánh sáng hai bên gò má ước khoảng ${sym}%.`
      : `Đã thu gọn ${angles}/4 góc cơ bản; bạn có thể giữ thẳng hoặc bổ sung thêm góc khi ánh sáng thuận hơn.`;

  const thanKhiNote =
    bright >= 115
      ? "Sắc diện qua nhiều góc khá sáng rõ, phù hợp nhịp tập trung làm xong 1 việc chính trong ngày."
      : bright >= 65
        ? "Ánh sáng vừa dịu, thần thái ổn định — giữ nhịp thở chậm và uống đủ nước ấm sẽ giúp khí sắc đều hơn."
        : "Khung cảnh còn hơi thiếu sáng nên chỉ ghi nhận xu hướng nhẹ; hãy thử lại cạnh cửa sổ ban ngày để quan sát rõ hơn.";

  const tamAction =
    sym >= 85
      ? "Giữ vững nếp ngủ đủ và thả lỏng hai vai 30 giây trước mỗi cuộc trao đổi quan trọng."
      : "Tối nay đi ngủ sớm hơn 30 phút và giảm bớt 1 đầu việc phụ để cân bằng lại sức bền hai bên.";

  return {
    headline_vi: "Luận giải đa góc · Ngũ Nhạc 3 chiều & Thần khí động Băng Giám",
    tiers: [
      { label: "Hình tĩnh & Ngũ Nhạc 3 chiều (10% · 20%)", text: nguNhacNote },
      { label: "Thần khí động theo Băng Giám (30%)", text: thanKhiNote },
      { label: "Tâm & nếp sống chuyển hóa (40%)", text: tamAction },
    ],
    layer8Payload: {
      schema: "nt-layer8-v1",
      mirror_present: true,
      battery_pct: bright >= 115 && sym >= 80 ? 74 : bright >= 70 ? 60 : 45,
      battery_status: bright >= 115 && sym >= 80 ? "nap_day" : bright >= 70 ? "can_nhac" : "can_hoi_suc",
      updated_at: new Date().toISOString(),
    },
  };
}
