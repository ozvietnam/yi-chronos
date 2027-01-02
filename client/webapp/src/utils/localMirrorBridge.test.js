import { beforeEach, describe, expect, it } from "vitest";
import {
  LOCAL_MIRROR_STORAGE_KEY,
  buildNhanTuong6dPayload,
  clearLocalMirrorSummary,
  loadLocalMirrorSummary,
  saveLocalMirrorSummary,
} from "./localMirrorBridge.js";

describe("localMirrorBridge (phi định danh trong phiên tab)", () => {
  beforeEach(() => {
    clearLocalMirrorSummary();
  });

  it("lưu và đọc lại tóm tắt 3 tầng sạch, chặn dữ liệu ảnh/sinh trắc", () => {
    const saved = saveLocalMirrorSummary({
      generatedAt: "2027-01-02T00:00:00.000Z",
      channelsUsed: ["Tướng mặt", "Chỉ tay"],
      tier1: {
        headline_vi: "Nhịp hiện tại ổn định.",
        imagery_nature_vi: "mặt hồ yên",
        imagery_modern_vi: "bàn gọn gàng",
        action_now_vi: "Ngủ sớm hơn 30 phút tối nay.",
      },
      tier2: {
        summaryVi: "data:image/jpeg;base64,ABCDEF", // phải bị chặn!
        layers: [{ detail: "Ba phần cân đối." }],
        nguNhacNoteVi: "Hai bên cân xứng.",
      },
      palmLabel: "Vuông vức",
      fpLabel: "Vân móc",
      tier3: { habits: ["Ngày 1–2: ngủ đều.", "landmark vector secret"] },
    });
    expect(saved.tier1_headline_vi).toBe("Nhịp hiện tại ổn định.");
    expect(saved.tier2_summary_vi).toBe("");
    expect(saved.tier3_habits).toEqual(["Ngày 1–2: ngủ đều."]);
    expect(saved.nhan_tuong_6d).toBeUndefined();

    const loaded = loadLocalMirrorSummary();
    expect(loaded.schema).toBe("nt-local-mirror-v1");
    expect(window.sessionStorage.getItem(LOCAL_MIRROR_STORAGE_KEY)).toBeTruthy();

    clearLocalMirrorSummary();
    expect(loadLocalMirrorSummary()).toBeNull();
  });

  it("hỗ trợ 6 chiều phi định danh (khóa trần 65% ảnh tĩnh, chặn bool/NaN/inf/base64/extra)", () => {
    const saved = saveLocalMirrorSummary({
      generatedAt: "2027-01-02T00:00:00.000Z",
      channelsUsed: ["Tướng mặt 3D", "Bàn tay 3D", "Thanh âm"],
      nhan_tuong_6d: {
        cot_cach_3d: "Tam Đình cân đối 33–34–33%, hai bên hài hòa",
        nhan_than_4d: {
          dinh_quang_pct: 88, // ảnh tĩnh -> phải khóa trần 65!
          tang_than_pct: 52.34,
          thanh_minh_pct: true, // bool -> loại bỏ!
          hoa_khi_pct: Number.NaN, // NaN -> loại bỏ!
          input_mode: "single_image_static",
          landmarks: [0.1, 0.2], // extra -> loại bỏ!
        },
        khi_sac_tiet_khi: {
          an_duong_bright_pct: 71,
          solar_term: "Tiểu Hàn",
          rppg_calm_pct: Number.POSITIVE_INFINITY, // inf -> loại bỏ!
          faceprint: "secret",
        },
        tay_am_3d: {
          hand_mode: "vuông vức",
          finger_ratio_band: "cân bằng",
          voice_tone_band: "ấm đều",
          voiceprint: "raw",
        },
        menh_tuong_anchor: "Khung nền ổn định — kiểm chứng bằng thói quen",
        duong_than_focus: "Bồi trụ Tàng Thần qua giấc ngủ sâu",
        embedding: "should-be-dropped",
      },
    });
    expect(saved).not.toBeNull();
    expect(saved.schema).toBe("nt-local-mirror-v1");
    expect(saved.nhan_tuong_6d).toEqual({
      cot_cach_3d: "Tam Đình cân đối 33–34–33%, hai bên hài hòa",
      nhan_than_4d: {
        input_mode: "single_image_static",
        dinh_quang_pct: 65,
        tang_than_pct: 52.3,
      },
      khi_sac_tiet_khi: {
        an_duong_bright_pct: 65,
        solar_term: "Tiểu Hàn",
      },
      tay_am_3d: {
        hand_mode: "vuông vức",
        finger_ratio_band: "cân bằng",
        voice_tone_band: "ấm đều",
      },
      menh_tuong_anchor: "Khung nền ổn định — kiểm chứng bằng thói quen",
      duong_than_focus: "Bồi trụ Tàng Thần qua giấc ngủ sâu",
    });

    const staticWithRppg = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        nhan_than_4d: { input_mode: "single_image_static", dinh_quang_pct: 80 },
        khi_sac_tiet_khi: { an_duong_bright_pct: 90, solar_term: "Tiểu Hàn", rppg_calm_pct: 72 },
      },
    });
    expect(staticWithRppg.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 65,
      solar_term: "Tiểu Hàn",
    });

    const hostile = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        cot_cach_3d: "Tam\x00Đình",
        menh_tuong_anchor: "ba\u200bse64 secret",
        duong_than_focus: "chẩn đoán ung thư",
        khi_sac_tiet_khi: { solar_term: "ｂａｓｅ６４" },
        tay_am_3d: {
          hand_mode: "data:application/octet-stream,AAAA",
          finger_ratio_band: "Tam\u202eĐình",
          voice_tone_band: "tiểu\u0000 nhân",
        },
      },
    });
    expect(hostile).toBeNull();

    const dynamicSaved = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        cot_cach_3d: `${"a".repeat(90)} data:image/png;base64,ZZZ`,
        nhan_than_4d: {
          input_mode: "multi_frame_dynamic",
          dinh_quang_pct: 84,
          tang_than_pct: -5,
          thanh_minh_pct: 105,
        },
        khi_sac_tiet_khi: { an_duong_bright_pct: 78, rppg_calm_pct: 68 },
      },
    });
    expect(dynamicSaved.nhan_tuong_6d.cot_cach_3d).toBeUndefined();
    expect(dynamicSaved.nhan_tuong_6d.nhan_than_4d).toEqual({
      input_mode: "multi_frame_dynamic",
      dinh_quang_pct: 84,
    });
    expect(dynamicSaved.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 78,
      rppg_calm_pct: 68,
    });
    expect(buildNhanTuong6dPayload(dynamicSaved)).toEqual(dynamicSaved.nhan_tuong_6d);
    expect(buildNhanTuong6dPayload(null)).toBeNull();
  });

  it("fail-closed khi thiếu hoặc null nhan_than_4d: kẹp trần sáng 65% và bỏ rppg_calm_pct", () => {
    const missingNt4 = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        khi_sac_tiet_khi: { an_duong_bright_pct: 90, rppg_calm_pct: 80 },
      },
    });
    expect(missingNt4.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 65,
    });

    const nullNt4 = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        nhan_than_4d: null,
        khi_sac_tiet_khi: { an_duong_bright_pct: 90, rppg_calm_pct: 80 },
      },
    });
    expect(nullNt4.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 65,
    });

    const rppgOnlyMissingNt4 = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        khi_sac_tiet_khi: { rppg_calm_pct: 80 },
      },
    });
    expect(rppgOnlyMissingNt4).toBeNull();

    const emptyDynamicNt4 = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        nhan_than_4d: { input_mode: "multi_frame_dynamic" },
        khi_sac_tiet_khi: { an_duong_bright_pct: 90, rppg_calm_pct: 80 },
      },
    });
    expect(emptyDynamicNt4.nhan_tuong_6d.nhan_than_4d).toBeUndefined();
    expect(emptyDynamicNt4.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 65,
    });

    const confirmedDynamic = saveLocalMirrorSummary({
      nhan_tuong_6d: {
        nhan_than_4d: { input_mode: "multi_frame_dynamic", dinh_quang_pct: 82 },
        khi_sac_tiet_khi: { an_duong_bright_pct: 90, rppg_calm_pct: 80 },
      },
    });
    expect(confirmedDynamic.nhan_tuong_6d.khi_sac_tiet_khi).toEqual({
      an_duong_bright_pct: 90,
      rppg_calm_pct: 80,
    });
  });
});
