/**
 * nhanTuongAstEval.js — Bộ giải quy tắc AST 3 trạng thái (fail-closed) chạy 100% cục bộ
 * trên trình duyệt, khớp 1-1 ngữ nghĩa của `engine/yi_wiki/strata12.py`.
 *
 * Bảo đảm:
 * - Không gọi mạng, không lưu trữ ngoài, không dùng eval/Function động.
 * - Tách bạch boolean/số, chặn NaN/Infinity, quá độ sâu hoặc toán tử lạ đều trả `false`
 *   (kể cả bên trong `NOT`).
 */

const MISSING = Symbol("missing");
const SCALAR_OPS = new Set([
  "HAS_KEY",
  "EQ",
  "NEQ",
  "IN",
  "GTE",
  "LTE",
  "GT",
  "LT",
  "CONTAINS_ALL",
  "CONTAINS_ANY",
]);

function isPlainObject(val) {
  return val !== null && typeof val === "object" && !Array.isArray(val);
}

function isFiniteNumber(val) {
  return typeof val === "number" && Number.isFinite(val);
}

function lookupField(facts, field) {
  if (typeof field !== "string" || !field.trim()) return MISSING;
  let cur = facts;
  for (const part of field.split(".")) {
    if (isPlainObject(cur) && Object.prototype.hasOwnProperty.call(cur, part)) {
      cur = cur[part];
    } else {
      return MISSING;
    }
  }
  return cur;
}

function strictEq(actual, expected) {
  if (typeof actual === "number" && !Number.isFinite(actual)) return null;
  if (typeof expected === "number" && !Number.isFinite(expected)) return null;
  if ((typeof actual === "boolean") !== (typeof expected === "boolean")) return false;
  return actual === expected;
}

function evalAst3State(ast, facts, depth = 0, maxDepth = 16) {
  if (depth < 0 || depth > maxDepth || !isPlainObject(ast) || !isPlainObject(facts)) return null;
  const op = ast.op;
  if (typeof op !== "string") return null;

  if (op === "ALL") {
    if (!Array.isArray(ast.args) || ast.args.length === 0) return null;
    const res = ast.args.map((sub) => evalAst3State(sub, facts, depth + 1, maxDepth));
    if (res.some((r) => r === null)) return null;
    return res.every((r) => r === true);
  }
  if (op === "ANY") {
    if (!Array.isArray(ast.args) || ast.args.length === 0) return null;
    const res = ast.args.map((sub) => evalAst3State(sub, facts, depth + 1, maxDepth));
    if (res.some((r) => r === null)) return null;
    return res.some((r) => r === true);
  }
  if (op === "NOT") {
    if (!isPlainObject(ast.arg)) return null;
    const r = evalAst3State(ast.arg, facts, depth + 1, maxDepth);
    return r === null ? null : !r;
  }

  if (!SCALAR_OPS.has(op)) return null;
  const actual = lookupField(facts, ast.field);
  if (op === "HAS_KEY") return actual !== MISSING && actual !== null && actual !== undefined;
  if (actual === MISSING) return false;

  if (op === "EQ") return strictEq(actual, ast.value);
  if (op === "NEQ") {
    const eq = strictEq(actual, ast.value);
    return eq === null ? null : !eq;
  }
  if (op === "IN") {
    if (!Array.isArray(ast.values) || ast.values.length === 0) return null;
    if (typeof actual === "number" && !Number.isFinite(actual)) return null;
    if (ast.values.some((v) => typeof v === "number" && !Number.isFinite(v))) return null;
    return ast.values.some((v) => strictEq(actual, v) === true);
  }
  if (op === "GTE" || op === "LTE" || op === "GT" || op === "LT") {
    if (!isFiniteNumber(actual) || !isFiniteNumber(ast.value)) return null;
    if (op === "GTE") return actual >= ast.value;
    if (op === "LTE") return actual <= ast.value;
    if (op === "GT") return actual > ast.value;
    return actual < ast.value;
  }
  if (op === "CONTAINS_ALL" || op === "CONTAINS_ANY") {
    if (!Array.isArray(actual) || !Array.isArray(ast.values) || ast.values.length === 0) return null;
    if (actual.some((x) => typeof x === "number" && !Number.isFinite(x))) return null;
    if (ast.values.some((v) => typeof v === "number" && !Number.isFinite(v))) return null;
    const check = (v) => actual.some((item) => strictEq(item, v) === true);
    return op === "CONTAINS_ALL" ? ast.values.every(check) : ast.values.some(check);
  }
  return null;
}

/** Đánh giá biểu thức AST an toàn (fail-closed -> trả `boolean`). */
export function evaluateRuleAst(ast, facts, maxDepth = 16) {
  return evalAst3State(ast, facts, 0, maxDepth) === true;
}

/**
 * Khớp danh sách thẻ quy tắc Nhân Tướng đã đồng bộ vào trình duyệt theo trạng thái 4 trạm.
 * @param {Array<object>} cards
 * @param {Record<string, unknown>} facts
 * @param {number} [limit=6]
 */
export function matchLocalStationCards(cards, facts, limit = 6) {
  if (!Array.isArray(cards) || !isPlainObject(facts) || limit <= 0) return [];
  const matched = [];
  for (const card of cards) {
    if (!isPlainObject(card) || !evaluateRuleAst(card.when_ast, facts)) continue;
    const isReversed = card.unless_reversal_ast
      ? evaluateRuleAst(card.unless_reversal_ast, facts)
      : false;
    matched.push({
      card_id: String(card.card_id || ""),
      station: String(card.station || ""),
      is_reversed: isReversed,
      statement_vi: String(
        isReversed && card.reversed_statement_vi
          ? card.reversed_statement_vi
          : card.primary_statement_vi || "",
      ),
      why_root_vi: String(card.why_root_vi || ""),
    });
  }
  // Ưu tiên thẻ đảo chiều (cảnh báo góc chụp / thiếu ngủ / bác bỏ suy diễn) lên trước.
  matched.sort((a, b) => Number(b.is_reversed) - Number(a.is_reversed));
  return matched.slice(0, limit);
}

function toFinite(val) {
  if (val === undefined || val === null || val === "" || typeof val === "boolean") return null;
  const n = Number(val);
  return Number.isFinite(n) ? n : null;
}

/** Dựng bảng cờ trung tính từ tín hiệu cục bộ 4 trạm để khớp thẻ AST ngay tại máy.
 * Chỉ ghi các khóa đã có số đo hoặc lựa chọn thật từ người dùng để phép kiểm `HAS_KEY`
 * không phát cảnh báo giả cho những trạm chưa chạm tới.
 */
export function buildLocalStationFacts(input = {}) {
  const sleepHours = toFinite(input.sleepHours);
  const stressLevel = toFinite(input.stressLevel) ?? 3;
  const distanceCm = toFinite(input.distanceCm);
  const ratio2d4d = toFinite(input.ratio2d4d);
  const fpFingerCount = toFinite(input.fpFingerCount);
  const breathRatePerMin = toFinite(input.breathRatePerMin);
  const isLowSleep = sleepHours !== null && sleepHours > 0 && sleepHours < 6;
  const isHighStress = stressLevel >= 4;
  const tired = isLowSleep || isHighStress;
  const face = input.faceResult || null;
  const palm = input.palmResult || null;
  const fpSharp = input.fpSharpness || null;
  const hasFace = Boolean(face) || Boolean(input.hasFaceManual) || Boolean(input.hasFaceImage);
  const hasPalm =
    Boolean(palm) ||
    Boolean(input.hasPalmImage) ||
    Boolean(input.manualPalmShape && input.manualPalmShape !== "chua_ro");
  const hasFp =
    Boolean(input.manualFpPattern && input.manualFpPattern !== "chua_ro") ||
    Boolean(input.hasFpImage) ||
    Boolean(fpSharp);
  const hasVoice =
    Boolean(input.voiceTone && input.voiceTone !== "chua_ro") ||
    Boolean(input.voiceMetrics) ||
    breathRatePerMin !== null;

  const facts = {
    school_active: true,
    uu_tien_hanh_vi_thuc: true,
    chi_nhin_mot_tam_anh: Boolean(input.hasFaceImage || input.hasPalmImage || input.hasFpImage),
    mat_ngu_hoac_cang_thang: tired,
    thieu_ngu: isLowSleep,
    cang_thang_tam_thoi: isHighStress,
  };

  if (hasFace) {
    facts.tu_soi_khuon_mat = true;
    facts.tu_the_dau_vai = input.postureSteady === false ? "khom_met" : "vung";
    facts.trang_thai_than_mat = isLowSleep ? "thieu_ngu" : isHighStress ? "met_moi_tam" : "sang_tinh";
  }
  if (distanceCm !== null) {
    facts.khoang_cach_may_cm = distanceCm;
  }
  if (isFiniteNumber(face?.tamDinh?.spread)) {
    facts.tam_dinh_spread = face.tamDinh.spread;
    facts.tam_dinh_lech_nhieu = face.tamDinh.spread >= 0.12;
  }
  if (face?.nguNhac) {
    facts.kiem_tra_ngu_nhac = true;
    if (isFiniteNumber(face.nguNhac.leftRightAsymmetry)) {
      facts.ngu_nhac_asym = face.nguNhac.leftRightAsymmetry;
    }
  }
  if (isFiniteNumber(face?.lighting?.brightness)) {
    facts.do_sang_mat = face.lighting.brightness;
  }
  if (isFiniteNumber(face?.lighting?.shadowDelta)) {
    facts.chenh_bong_hai_ben = face.lighting.shadowDelta;
  }

  if (hasPalm) {
    const activeShape =
      input.manualPalmShape && input.manualPalmShape !== "chua_ro"
        ? input.manualPalmShape
        : palm?.activeShape;
    if (activeShape && activeShape !== "chua_ro") {
      facts.dang_tay_cheiro = activeShape;
    }
    if (isFiniteNumber(palm?.clarity?.score)) {
      facts.do_ro_nep_tay = palm.clarity.score;
    }
    if (input.palmHand === "left" || input.palmHand === "right") {
      facts.ban_tay_do = input.palmHand;
    }
    if (input.palmLines?.tam) facts.duong_tam_dao = String(input.palmLines.tam);
    if (input.palmLines?.tri) facts.duong_tri_dao = String(input.palmLines.tri);
    if (input.palmLines?.sinh) facts.duong_sinh_dao = String(input.palmLines.sinh);
    if (ratio2d4d !== null) {
      facts.ty_le_2d4d = ratio2d4d;
      facts.tu_do_bang_thuoc_tay = Boolean(input.ratio2d4dManual);
    }
  }

  if (hasFp) {
    facts.kenh_van_tay = true;
    facts.chua_ro_ho_van = !input.manualFpPattern || input.manualFpPattern === "chua_ro";
    facts.so_ngon_da_chon = fpFingerCount !== null ? fpFingerCount : 1;
    if (fpSharp) {
      facts.anh_van_mo = fpSharp.level === "qua_mo";
      facts.choi_sang_dau_ngon = fpSharp.exposureIssue === "chay_sang";
    }
  }

  if (hasVoice) {
    facts.kenh_thanh_am = true;
    facts.noi_nhieu_luc_voi = input.voiceTone === "nhanh_cang";
    facts.dang_cang_gay_gat = input.voiceTone === "nhanh_cang" && isHighStress;
    if (breathRatePerMin !== null) {
      facts.nhip_tho_moi_phut = breathRatePerMin;
    }
  }

  const face3dNode = isPlainObject(input.face3dFacts?.face3d)
    ? input.face3dFacts.face3d
    : isPlainObject(input.face3d)
      ? input.face3d
      : null;
  if (face3dNode && face3dNode.available === true) {
    facts.face3d = { ...face3dNode };
    facts.tu_soi_khuon_mat = true;
  }

  return facts;
}
