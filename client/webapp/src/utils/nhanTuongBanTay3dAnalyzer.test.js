import { describe, expect, it } from "vitest";
import { HAND_IDX, HAND_LANDMARK_COUNT } from "./hand3dAdapter.js";
import {
  HAND_3D_CAPTURE_MODES,
  analyzeBanTay3d,
  projectHandWireframeSvg,
} from "./nhanTuongBanTay3dAnalyzer.js";

function makeCanonicalHand21() {
  const arr = new Array(HAND_LANDMARK_COUNT);
  arr[HAND_IDX.WRIST] = { x: 0, y: 0.9, z: 0 };
  arr[HAND_IDX.THUMB_CMC] = { x: -0.25, y: 0.72, z: 0.02 };
  arr[HAND_IDX.THUMB_MCP] = { x: -0.4, y: 0.56, z: 0.03 };
  arr[HAND_IDX.THUMB_IP] = { x: -0.5, y: 0.42, z: 0.04 };
  arr[HAND_IDX.THUMB_TIP] = { x: -0.58, y: 0.3, z: 0.05 };
  arr[HAND_IDX.INDEX_MCP] = { x: -0.22, y: 0.36, z: 0 };
  arr[HAND_IDX.INDEX_PIP] = { x: -0.24, y: 0.2, z: 0 };
  arr[HAND_IDX.INDEX_DIP] = { x: -0.25, y: 0.09, z: 0 };
  arr[HAND_IDX.INDEX_TIP] = { x: -0.26, y: -0.02, z: 0 };
  arr[HAND_IDX.MIDDLE_MCP] = { x: 0, y: 0.33, z: 0 };
  arr[HAND_IDX.MIDDLE_PIP] = { x: 0, y: 0.14, z: 0 };
  arr[HAND_IDX.MIDDLE_DIP] = { x: 0, y: 0.01, z: 0 };
  arr[HAND_IDX.MIDDLE_TIP] = { x: 0, y: -0.1, z: 0 };
  arr[HAND_IDX.RING_MCP] = { x: 0.2, y: 0.35, z: 0 };
  arr[HAND_IDX.RING_PIP] = { x: 0.21, y: 0.18, z: 0 };
  arr[HAND_IDX.RING_DIP] = { x: 0.22, y: 0.07, z: 0 };
  arr[HAND_IDX.RING_TIP] = { x: 0.23, y: -0.04, z: 0 };
  arr[HAND_IDX.PINKY_MCP] = { x: 0.38, y: 0.41, z: 0 };
  arr[HAND_IDX.PINKY_PIP] = { x: 0.41, y: 0.27, z: 0 };
  arr[HAND_IDX.PINKY_DIP] = { x: 0.43, y: 0.18, z: 0 };
  arr[HAND_IDX.PINKY_TIP] = { x: 0.45, y: 0.09, z: 0 };
  return arr;
}

describe("nhanTuongBanTay3dAnalyzer (21 khớp 3D · Khóa sai số ~46%)", () => {
  it("dựng đủ 21 điểm khớp & 23 xương nối SVG và mở khóa trần 100% khi đủ worldLandmarks chuẩn góc", () => {
    const lm = makeCanonicalHand21();
    const res = analyzeBanTay3d({
      worldLandmarks: lm,
      landmarks: lm,
      fingerTiltDeg: 8,
      sleepHours: 7.5,
      stressLevel: 2,
    });

    expect(res.captureMode).toBe(HAND_3D_CAPTURE_MODES.WORLD_3D);
    expect(res.calibrated3d).toBe(true);
    expect(res.confidenceCapPct).toBe(100);
    expect(res.wireframe.nodes).toHaveLength(21);
    expect(res.wireframe.bones).toHaveLength(23);
    expect(res.metricsSummary).toHaveLength(4);
    expect(res.metricsSummary[3].valueText).not.toBe("Đã khóa sai số");
    expect(res.contrastPairs).toHaveLength(4);
    expect(res.matchedCards.length).toBeGreaterThan(0);
    expect(res.matchedCards[0].whyRootVi.length).toBeGreaterThanOrEqual(180);
    for (const p of res.pillars) {
      expect(p.whyRootVi.length).toBeGreaterThanOrEqual(180);
      expect(p.breathTip60sVi.length).toBeGreaterThan(20);
      expect(p.sourceBookVi.length).toBeGreaterThan(0);
    }
  });

  it("khóa cứng tỉ lệ ngón trỏ/áp út và hạ trần 65% khi nghiêng > 25° hoặc tự đo thước (~46%)", () => {
    const lm = makeCanonicalHand21();
    const tilted = analyzeBanTay3d({
      worldLandmarks: lm,
      landmarks: lm,
      fingerTiltDeg: 25.1,
    });
    expect(tilted.calibrated3d).toBe(false);
    expect(tilted.confidenceCapPct).toBe(65);
    expect(tilted.confidencePct).toBeLessThanOrEqual(65);
    expect(tilted.metricsSummary[3].valueText).toBe("Đã khóa sai số");

    const manual = analyzeBanTay3d({
      worldLandmarks: lm,
      manualRulerUsed: true,
    });
    expect(manual.calibrated3d).toBe(false);
    expect(manual.limitationNoteVi).toContain("46%");
    expect(manual.metricsSummary[3].valueText).toBe("Đã khóa sai số");
  });

  it("xử lý Float32Array đầu vào an toàn và xóa trắng 0 khi bật zeroizeInput", () => {
    const lm = makeCanonicalHand21();
    const flat = new Float32Array(HAND_LANDMARK_COUNT * 3);
    lm.forEach((p, idx) => {
      flat[idx * 3] = p.x;
      flat[idx * 3 + 1] = p.y;
      flat[idx * 3 + 2] = p.z;
    });

    const wf = projectHandWireframeSvg(flat);
    expect(wf.nodes).toHaveLength(21);

    analyzeBanTay3d({
      worldLandmarks: flat,
      landmarks: flat,
      zeroizeInput: true,
    });
    expect(flat.every((v) => v === 0)).toBe(true);

    // Xóa trắng cả mảng JS Object { x, y, z } khi bật zeroizeInput
    const arrWorld = makeCanonicalHand21();
    const arrImg = makeCanonicalHand21();
    analyzeBanTay3d({
      worldLandmarks: arrWorld,
      landmarks: arrImg,
      zeroizeInput: true,
    });
    expect(arrWorld.every((p) => p.x === 0 && p.y === 0 && p.z === 0)).toBe(true);
    expect(arrImg.every((p) => p.x === 0 && p.y === 0 && p.z === 0)).toBe(true);

    // Góc nghiêng âm > 25° (VD -30°) vẫn phải khóa 65%; ép ảnh phẳng 2D phải khóa Trụ 1 & Trụ 4
    const negTilted = analyzeBanTay3d({
      worldLandmarks: lm,
      fingerTiltDeg: -30,
    });
    expect(negTilted.calibrated3d).toBe(false);
    expect(negTilted.tiltDeg).toBe(30);
    expect(negTilted.confidenceCapPct).toBe(65);

    const forcedFlat = analyzeBanTay3d({
      worldLandmarks: lm,
      mode: HAND_3D_CAPTURE_MODES.FLAT_2D,
    });
    expect(forcedFlat.calibrated3d).toBe(false);
    expect(forcedFlat.pillars[0].statusLabelVi).toBe("Ảnh phẳng");
    expect(forcedFlat.pillars[3].measured).toBe(false);
    expect(forcedFlat.pillars[3].status).toBe("rest");

    // Phòng null gốc, thiếu tọa độ 21 điểm, chuỗi trắng, tọa độ null/chuỗi rỗng, và ưu tiên thẻ đảo chiều
    const nullRes = analyzeBanTay3d(null);
    expect(nullRes.calibrated3d).toBe(false);
    expect(nullRes.confidenceCapPct).toBe(65);
    expect(nullRes.confidencePct).toBe(0);
    expect(nullRes.metricsSummary[0].valueText).toBe("—");
    expect(nullRes.pillars[1].statusLabelVi).toBe("Chưa đủ 21 khớp");

    const badPt = makeCanonicalHand21();
    badPt[5] = { x: null, y: "   ", z: 0 };
    expect(projectHandWireframeSvg(badPt).nodes).toHaveLength(0);

    const withHb = analyzeBanTay3d({
      worldLandmarks: lm,
      sleepHours: "   ",
      fingerTiltDeg: 5,
      handbook: {
        pillars: [
          {
            pillar_id: "ngon_tay_va_khop_21_diem_3d",
            title_vi: "Hai Mươi Mốt Khớp",
            classic_axis_vi: "Ma Y",
            honest_limit_vi: "Giới hạn",
          },
        ],
        rule_cards: [
          {
            pillar_id: "ngon_tay_va_khop_21_diem_3d",
            source_book_vi: "Ma Y",
            when_ast: { op: "EQ", field: "ban_tay_3d.available", value: true },
            primary_statement_vi: "Bình thường",
          },
          {
            pillar_id: "ngon_tay_va_khop_21_diem_3d",
            source_book_vi: "Ma Y",
            when_ast: { op: "EQ", field: "ban_tay_3d.available", value: true },
            unless_reversal_ast: { op: "EQ", field: "ban_tay_3d.lighting_even", value: true },
            primary_statement_vi: "Chưa đảo",
            reversed_statement_vi: "Ưu tiên cảnh báo đảo chiều",
          },
        ],
      },
    });
    expect(withHb.matchedCards[0].isReversed).toBe(true);
    expect(withHb.pillars[0].observationVi).toBe("Ưu tiên cảnh báo đảo chiều");
  });
});
