/**
 * NhanTuongPanel.test.js — Kiểm thử giao diện Viện Nhân Tướng Thực Chứng:
 * - Chế độ mặc định SVG không cần ảnh (0 byte rời thiết bị)
 * - Cảnh báo méo góc selfie (Ward 2018) ở cự ly 30 cm
 * - Upload ảnh gửi FormData vào /phan-tich-anh rồi xóa tham chiếu tệp sau khi nhận kết quả
 * - Hiển thị biên nhận Zero-Storage & đối chiếu t_0 (ADR-0042)
 * - Không chứa màu tím AI bị cấm trong tệp component
 */
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";

const MOCK_REPORT = {
  hierarchy_order: "Hình < Khí < Thần < Tâm",
  channels: {
    face: {
      tam_dinh: { balance_note_vi: "Tạm không diễn giải tỷ lệ Tam Đình do cảnh báo méo góc selfie." },
      image_metrics: { lighting_issues: ["Ngược sáng (nền sáng hơn mặt đáng kể)."] },
      selfie_distortion_warning: {
        detected: true,
        action_vi: "Đang bật cảnh báo méo góc selfie: khuyến nghị đứng cách ~1,5 m.",
      },
      facs_observation: { note_vi: "FACS chỉ mô tả cơ mặt tại t_now." },
    },
    palm: {
      hand_type: { ten: "Bàn tay Triết lý (Philosophic)" },
      ratio_2d4d: {
        available: true,
        ratio: 0.972,
        band_note_vi: "Ngón trỏ ngắn hơn ngón áp út.",
        warnings: ["Tự đo 2D:4D chỉ đạt ~46% độ tin cậy."],
      },
      empirical_disclaimer_vi: "Galton (1892): nếp gấp tay chỉ là dấu co duỗi da.",
    },
    fingerprint: {
      distribution_pct: { arch: 0.0, loop: 50.0, whorl: 50.0 },
      image_classification: { label_vi: "Ảnh chưa đủ chất lượng", reason_vi: "Ảnh quá mờ để đọc vân." },
      empirical_disclaimer_vi: "Không suy diễn tính cách từ vân tay.",
    },
    demeanor: {
      thanh_am: { note_vi: "Phát âm sáng, rõ ràng." },
      tinh_thai: { note_vi: "Chu toàn mà kiện cử." },
    },
  },
  cross_ref_t0_tnow: {
    provided: true,
    bridges: ["Trục t_0 (Bát Tự): Nhật chủ hành Mộc ↔ Cương–Nhu."],
    adr0042_guard: "Lưu ý ADR-0042: phe mình 85.0% (>= 80%).",
  },
  strata12_cards_matched: [
    { card_id: "card-nt-galton-alw-01", active_statement_vi: "Galton (1892): không suy diễn vận mệnh từ vân tay." },
  ],
  zero_storage_receipt: {
    ephemeral_mode: "NO_IMAGE_SENT_CLIENT_ONLY",
    bytes_received: 0,
    bytes_zeroized: true,
    storage_persisted: false,
  },
  ethics_and_limits: ["Không chẩn đoán y khoa hay kỳ thị ngoại hình."],
  practice_suggestions_vi: ["Thực hành ngủ đủ 7–8 giờ."],
};

describe("NhanTuongPanel", () => {
  let app, host, calls;
  const flush = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };
  const btn = (label) => [...host.querySelectorAll("button")].find((b) => b.textContent.includes(label));

  async function mountPanel(props = {}) {
    host = document.createElement("div");
    document.body.appendChild(host);
    const { default: NhanTuongPanel } = await import("./NhanTuongPanel.vue");
    app = createApp({ render: () => h(NhanTuongPanel, props) });
    app.mount(host);
    await flush();
  }

  beforeEach(() => {
    vi.resetModules();
    document.body.innerHTML = "";
    calls = [];
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url, opts = {}) => {
        calls.push({ url: String(url), opts });
        return { ok: true, status: 200, json: async () => MOCK_REPORT };
      }),
    );
  });

  afterEach(() => {
    app?.unmount();
    vi.unstubAllGlobals();
  });

  it("chạy trọn chế độ SVG không cần ảnh và hiển thị biên nhận Zero-Storage", async () => {
    await mountPanel({
      initialT0Profile: { source_school: "bat_tu", nhat_chu_hanh: "mộc", self_party_pct: 85 },
    });
    expect(host.textContent).toContain("Khóa Zero-Storage");
    expect(host.textContent).toContain("Hình < Khí < Thần < Tâm");

    btn("(c) Dấu vân tay").click();
    await flush();
    const r1 = host.querySelector('[aria-label="Vân tay Phải · Cái"]');
    r1.value = "whorl";
    r1.dispatchEvent(new Event("change"));
    await flush();

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();

    expect(calls).toHaveLength(1);
    expect(calls[0].url).toBe("/api/nhan-tuong/phan-tich");
    const sent = JSON.parse(calls[0].opts.body);
    expect(sent.fingerprint.fingers).toEqual({ R1: "whorl" });
    expect(sent.t0_profile.self_party_pct).toBe(85);
    expect(host.querySelector("[role=status]").textContent).toContain("bytes_zeroized=true");
    expect(host.textContent).toContain("ADR-0042");
    expect(host.textContent).toContain("card-nt-galton-alw-01");
    expect(host.textContent).toContain("Galton (1892): không suy diễn vận mệnh từ vân tay.");
    expect(host.textContent).toContain("Ngược sáng");
    expect(host.textContent).toContain("~46%");
    expect(host.textContent).toContain("Ảnh quá mờ để đọc vân.");
    expect(host.textContent).toContain("Không chẩn đoán y khoa");
  });

  it("xóa trống các ô nhập số gửi null sạch thay vì 0 hoặc chuỗi rỗng gây lỗi 422", async () => {
    await mountPanel();
    const td = host.querySelector('[aria-label="Tỷ lệ Thượng Đình"]');
    td.value = "";
    td.dispatchEvent(new Event("input"));
    const sleep = host.querySelector('[aria-label="Giờ ngủ đêm qua"]');
    sleep.value = "";
    sleep.dispatchEvent(new Event("input"));
    const stress = host.querySelector('[aria-label="Mức căng thẳng"]');
    stress.value = "";
    stress.dispatchEvent(new Event("input"));
    await flush();

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    const sent = JSON.parse(calls[0].opts.body);
    expect(sent.face.thuong_dinh_ratio).toBeNull();
    expect(sent.demeanor.gio_ngu_dem_qua).toBeNull();
    expect(sent.demeanor.muc_cang_thang_1_5).toBeNull();
  });

  it("chế độ tải ảnh bật cảnh báo selfie ở 30 cm và gửi FormData tới /phan-tich-anh", async () => {
    await mountPanel();
    btn("Tải ảnh / Camera").click();
    await flush();

    const distInput = host.querySelector('[aria-label="Cự ly máy ảnh tính bằng cm"]');
    distInput.value = "30";
    distInput.dispatchEvent(new Event("input"));
    await flush();
    expect(host.textContent).toContain("Ward et al., 2018");

    const fileInput = host.querySelector('[aria-label="Tải ảnh khuôn mặt"]');
    const fakeFile = new File([new Uint8Array([137, 80, 78, 71])], "face.png", { type: "image/png" });
    Object.defineProperty(fileInput, "files", { value: [fakeFile], configurable: true });
    fileInput.dispatchEvent(new Event("change"));
    await flush();
    expect(host.textContent).toContain("face.png");

    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();

    expect(calls[0].url).toBe("/api/nhan-tuong/phan-tich-anh");
    expect(calls[0].opts.body).toBeInstanceOf(FormData);
    // Sau khi gửi xong phải xóa tham chiếu tên tệp trên giao diện
    expect(host.textContent).not.toContain("face.png");
  });

  it("hiện thông báo lỗi thân thiện khi API trả lỗi", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => ({ ok: false, status: 400, json: async () => ({ detail: "Ảnh không hợp lệ." }) })),
    );
    await mountPanel();
    host.querySelector("form").dispatchEvent(new Event("submit", { cancelable: true }));
    await flush();
    expect(host.querySelector("[role=alert]").textContent).toContain("Ảnh không hợp lệ.");
  });

  it("mã nguồn component không chứa màu tím AI bị cấm và dùng đúng token --read-text", () => {
    const src = readFileSync(resolve(process.cwd(), "src/components/NhanTuongPanel.vue"), "utf-8").toLowerCase();
    for (const bad of ["#6366f1", "#8b5cf6", "#a855f7", "#7c3aed", "#c4b5fd"]) {
      expect(src).not.toContain(bad);
    }
    expect(src).not.toContain("--read-ink");
    expect(src).toContain("--read-text");
  });
});
