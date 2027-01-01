import { beforeEach, describe, expect, it } from "vitest";
import {
  LOCAL_MIRROR_STORAGE_KEY,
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

    const loaded = loadLocalMirrorSummary();
    expect(loaded.schema).toBe("nt-local-mirror-v1");
    expect(window.sessionStorage.getItem(LOCAL_MIRROR_STORAGE_KEY)).toBeTruthy();

    clearLocalMirrorSummary();
    expect(loadLocalMirrorSummary()).toBeNull();
  });
});
