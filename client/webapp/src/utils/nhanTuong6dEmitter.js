/**
 * nhanTuong6dEmitter.js — Tạo bản tóm tắt `nhan_tuong_6d` phi định danh (decisions/0069)
 * từ trạng thái Phòng Tự Soi (`LocalSelfMirrorStudio.vue`) để nối qua `localMirrorBridge.js`.
 *
 * Bảo đảm an toàn:
 * - Thuần tất định, 0-LLM, 0 ảnh/base64/landmark/tọa độ/PII.
 * - Mọi chỉ số đều kiểm `Number.isFinite(...)`; thiếu dữ kiện thật thì bỏ khóa (không bịa số).
 * - Mặc định `single_image_static`: khóa trần 65% và tuyệt đối không phát `rppg_calm_pct`.
 * - Chỉ phát `multi_frame_dynamic` khi đầu vào xác nhận rõ `input_mode === "multi_frame_dynamic"`
 *   và kèm dữ kiện `posRppg` hợp lệ.
 */

const CONTROL_CHAR_RE = /[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\u200b-\u200f\u202a-\u202e\ufeff]/;
const FORBIDDEN_SNIPPET_RE =
  /data:[a-z0-9.+-]+\/|;base64,|base64|embedding|landmark|faceprint|voiceprint|minutiae|blob:/i;
const FORBIDDEN_TONE_RE =
  /tiểu nhân|hèn hạ|tướng xấu|yểu mệnh|đoán vận|phán bệnh|chẩn đoán(?:\s+bệnh|\s+y\s+khoa|\s+ung\s+thư)?|ung thư|bệnh lý|bệnh nặng|y khoa|tử vong|khám thay bác sĩ|tiên đoán/i;

const SINGLE_IMAGE_CAP = 65;
const MAX_6D_STR = 80;
const MAX_6D_TAG = 48;

const PILLAR_KEY_TO_6D = Object.freeze({
  dinh_quang: "dinh_quang_pct",
  tang_than: "tang_than_pct",
  thanh_minh: "thanh_minh_pct",
  hoa_khi: "hoa_khi_pct",
});

const PILLAR_FOCUS_LABELS = Object.freeze({
  dinh_quang: "Bồi trụ Định Quang qua nhịp nghỉ mắt đều",
  tang_than: "Bồi trụ Tàng Thần qua giấc ngủ sâu",
  thanh_minh: "Bồi trụ Thanh Minh qua ánh sáng dịu buổi sáng",
  hoa_khi: "Bồi trụ Hòa Khí qua thở chậm và thả lỏng vai",
});

const HAND_MODE_BANDS = Object.freeze({
  square: "vuông vức",
  spatulate: "loè rộng",
  philosophic: "ngón rõ khớp",
  conic: "thon mềm",
  psychic: "mảnh thanh",
  elementary: "thực tiễn",
  mixed: "hài hòa kết hợp",
});

const VOICE_TONE_BANDS = Object.freeze({
  am_vung: "ấm vững",
  nhanh_cang: "nhanh căng",
  khe_met: "khẽ mỏi hơi",
});

function isFiniteNum(val) {
  return typeof val === "number" && Number.isFinite(val);
}

function cleanPct(val, maxCap = 100) {
  if (!isFiniteNum(val) || val < 0 || val > 100) return null;
  return Math.round(Math.min(val, maxCap) * 10) / 10;
}

function cleanTextStrict(val, maxLen) {
  if (typeof val !== "string" || CONTROL_CHAR_RE.test(val)) return "";
  const nfkc = val.normalize("NFKC").replace(/\s+/g, " ").trim();
  if (!nfkc || FORBIDDEN_SNIPPET_RE.test(nfkc) || FORBIDDEN_TONE_RE.test(nfkc)) return "";
  const cleaned = val.normalize("NFC").replace(/\s+/g, " ").trim();
  if (cleaned.length > maxLen) return "";
  return cleaned;
}

function isValidPosRppg(posRppg) {
  return Boolean(
    posRppg &&
    typeof posRppg === "object" &&
    !Array.isArray(posRppg) &&
    posRppg.ok === true &&
    isFiniteNum(posRppg.bpmEstimate) &&
    posRppg.bpmEstimate >= 35 &&
    posRppg.bpmEstimate <= 190,
  );
}

function buildCotCach3d(metrics18) {
  if (!metrics18 || typeof metrics18 !== "object" || Array.isArray(metrics18)) return "";
  const parts = [];
  const td = metrics18.tam_dinh_3d;
  if (
    td &&
    isFiniteNum(td.thuong) &&
    isFiniteNum(td.trung) &&
    isFiniteNum(td.ha) &&
    td.thuong >= 0 &&
    td.thuong <= 1 &&
    td.trung >= 0 &&
    td.trung <= 1 &&
    td.ha >= 0 &&
    td.ha <= 1 &&
    td.thuong + td.trung + td.ha > 0
  ) {
    const u = Math.round(td.thuong * 100);
    const m = Math.round(td.trung * 100);
    const l = Math.round(td.ha * 100);
    const spread = isFiniteNum(td.spread)
      ? td.spread
      : Math.max(td.thuong, td.trung, td.ha) - Math.min(td.thuong, td.trung, td.ha);
    parts.push(
      spread <= 0.06
        ? `Tam Đình 3D cân đối ${u}–${m}–${l}%`
        : `Tam Đình 3D ${u}–${m}–${l}%`,
    );
  }
  const symScore = metrics18.can_xung_3d?.score;
  if (isFiniteNum(symScore) && symScore >= 0 && symScore <= 100) {
    parts.push(
      parts.length > 0
        ? `cân xứng ${Math.round(symScore)}/100`
        : `Cân xứng 3D ${Math.round(symScore)}/100`,
    );
  }
  if (parts.length === 0) return "";
  return cleanTextStrict(parts.join(" · "), MAX_6D_STR);
}

function buildFingerRatioBand(ratio2d4d) {
  if (!isFiniteNum(ratio2d4d) || ratio2d4d < 0.75 || ratio2d4d > 1.2) return "";
  if (ratio2d4d < 0.94) return "trỏ ngắn hơn áp út";
  if (ratio2d4d <= 1.02) return "cân bằng";
  return "trỏ dài hơn áp út";
}

/**
 * Dựng gói `nhan_tuong_6d` phi định danh từ các kết quả hiện có trong Phòng Tự Soi.
 * Trả về `null` nếu không có bất kỳ tín hiệu 6 chiều thực tế nào.
 *
 * @param {object} [input]
 * @returns {object | null}
 */
export function buildNhanTuong6dFromStudio(input = {}) {
  const safe = input && typeof input === "object" && !Array.isArray(input) ? input : {};
  const metrics18 = safe.metrics18 || safe.lastFace3dRawMetrics || null;
  const eyeShen = safe.eyeShenAnalysis || safe.eyeShen || null;
  const report = safe.report || null;
  const deepPortrait = safe.deepPortrait || null;
  const posRppg = safe.posRppg || null;

  const explicitDynamic =
    safe.input_mode === "multi_frame_dynamic" || safe.inputMode === "multi_frame_dynamic";
  const validRppg = isValidPosRppg(posRppg);
  const isDynamic = explicitDynamic && validRppg;
  const inputMode = isDynamic ? "multi_frame_dynamic" : "single_image_static";
  const pctCap = isDynamic ? 100 : SINGLE_IMAGE_CAP;

  const out = {};

  // 1. Cốt Cách 3D (chỉ khi có số đo 3D thật)
  const cotCach = buildCotCach3d(metrics18);
  if (cotCach) out.cot_cach_3d = cotCach;

  // 2. Nhãn Thần 4 Trụ (chỉ lấy trụ measured === true và score hữu hạn)
  const nt4 = { input_mode: inputMode };
  const measuredPillars = [];
  if (eyeShen && Array.isArray(eyeShen.pillars)) {
    for (const pillar of eyeShen.pillars) {
      if (!pillar || pillar.measured !== true) continue;
      const targetKey = PILLAR_KEY_TO_6D[pillar.key];
      if (!targetKey) continue;
      const pct = cleanPct(pillar.score, pctCap);
      if (pct !== null) {
        nt4[targetKey] = pct;
        measuredPillars.push({ key: pillar.key, pct });
      }
    }
  }
  if (measuredPillars.length > 0) {
    out.nhan_than_4d = nt4;
  }

  // 3. Khí Sắc & Tiết Khí (khi_sac_dong.available === true mới điền độ sáng; tắt rPPG khi ảnh tĩnh)
  const ks = {};
  const khiSac = metrics18?.khi_sac_dong;
  if (
    khiSac &&
    typeof khiSac === "object" &&
    khiSac.available === true &&
    isFiniteNum(khiSac.brightness) &&
    khiSac.brightness >= 0 &&
    khiSac.brightness <= 255
  ) {
    const brightPct = cleanPct((khiSac.brightness / 255) * 100, pctCap);
    if (brightPct !== null) ks.an_duong_bright_pct = brightPct;
  }
  const solarTerm = cleanTextStrict(safe.solarTerm ?? safe.solar_term, MAX_6D_TAG);
  if (solarTerm) ks.solar_term = solarTerm;
  if (isDynamic) {
    const rawCalm = posRppg.calmPct ?? posRppg.rppg_calm_pct;
    const calmPct = cleanPct(rawCalm, 100);
    if (calmPct !== null) ks.rppg_calm_pct = calmPct;
  }
  if (Object.keys(ks).length > 0) {
    out.khi_sac_tiet_khi = ks;
  }

  // 4. Tay & Thanh Âm 3D (chỉ nhãn ngắn phi định danh khi người dùng chọn/đo)
  const ta = {};
  const handMode =
    typeof safe.manualPalmShape === "string" && HAND_MODE_BANDS[safe.manualPalmShape]
      ? cleanTextStrict(HAND_MODE_BANDS[safe.manualPalmShape], MAX_6D_TAG)
      : "";
  if (handMode) ta.hand_mode = handMode;

  const fingerBand = buildFingerRatioBand(safe.ratio2d4d);
  if (fingerBand) ta.finger_ratio_band = fingerBand;

  const voiceBand =
    typeof safe.voiceTone === "string" && VOICE_TONE_BANDS[safe.voiceTone]
      ? cleanTextStrict(VOICE_TONE_BANDS[safe.voiceTone], MAX_6D_TAG)
      : "";
  if (voiceBand) ta.voice_tone_band = voiceBand;

  if (Object.keys(ta).length > 0) {
    out.tay_am_3d = ta;
  }

  // 5. Neo Mệnh – Tướng (chỉ phát khi đã có dữ kiện 3D hoặc mắt thật)
  const hasFaceOrEyeSignal =
    Boolean(cotCach) || measuredPillars.length > 0 || deepPortrait?.has3dMetrics === true;
  if (hasFaceOrEyeSignal) {
    const anchor = cleanTextStrict(report?.tier1?.headline_vi, MAX_6D_STR);
    if (anchor) out.menh_tuong_anchor = anchor;
  }

  // 6. Trọng Tâm Dưỡng Thần 7 Ngày (từ trụ thấp nhất thực đo)
  if (measuredPillars.length > 0) {
    measuredPillars.sort((a, b) => a.pct - b.pct || a.key.localeCompare(b.key));
    const focus = cleanTextStrict(PILLAR_FOCUS_LABELS[measuredPillars[0].key], MAX_6D_STR);
    if (focus) out.duong_than_focus = focus;
  }

  return Object.keys(out).length > 0 ? out : null;
}
