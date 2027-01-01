import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import { createApp, h, nextTick } from "vue";
import EverydayBridge15sCard from "./EverydayBridge15sCard.vue";

describe("EverydayBridge15sCard", () => {
  it("hiển thị đầy đủ câu đối chiếu 15 giây, 3 dấu hiệu và việc nhẹ hôm nay", async () => {
    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp({
      render: () =>
        h(EverydayBridge15sCard, {
          bridge: {
            tieu_de_15s: "Hôm nay bạn đang làm trong hay làm đục hạt giống lúc sinh?",
            trang_thai_lam_trong_hay_duc: "can_nghi_hoi_suc",
            nhan_trang_thai_vi: "Nên nghỉ để sáng lại",
            hat_giong_luc_sinh_vi: "Lúc mới sinh, bạn thiên về nhịp linh hoạt, ấm áp.",
            hom_nay_3_dau_hieu: {
              khi_sac: "Hơi mờ do thiếu ngủ ngắn hạn.",
              than_thai: "Ánh nhìn cần nghỉ mắt.",
              giong_noi: "Nhịp nói đều ấm.",
            },
            mot_cau_doi_chieu_15s: "Hôm nay cơ thể đang mỏi; nghỉ đủ sẽ sáng lại.",
            mot_viec_hom_nay_vi: "Ngủ bù sớm hơn tối nay 30–60 phút.",
          },
        }),
    });
    app.mount(host);
    await nextTick();

    const card = host.querySelector(".eb15-card");
    expect(card?.classList.contains("is-rest")).toBe(true);
    expect(card?.textContent).toContain("Nên nghỉ để sáng lại");
    expect(card?.textContent).toContain("Hơi mờ do thiếu ngủ ngắn hạn.");
    expect(card?.textContent).toContain("Ngủ bù sớm hơn tối nay 30–60 phút.");
    expect(host.querySelectorAll(".eb15-sign").length).toBe(3);

    app.unmount();
    host.remove();
  });

  it("không chứa màu tím AI, gọi mạng, lưu trữ ngoài hay thuật ngữ máy", () => {
    const src = readFileSync(resolve(__dirname, "EverydayBridge15sCard.vue"), "utf-8");
    for (const bad of [
      "#6366f1",
      "#8b5cf6",
      "#a855f7",
      "#7c3aed",
      "#c4b5fd",
      "localStorage",
      "sessionStorage",
      "fetch(",
      "t_now",
      "t_0",
      "Iron Rule",
      "Zero-Storage",
      "PII",
      "ADR-",
    ]) {
      expect(src).not.toContain(bad);
    }
    expect(src).toContain("#f27e68");
    expect(src).toContain("#bfa98b");
    expect(src).not.toContain("--read-gold");
    expect(src).toContain("var(--read-han, #e8be5a)");
  });
});
