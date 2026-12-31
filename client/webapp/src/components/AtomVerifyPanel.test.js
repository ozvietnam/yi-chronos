import { describe, it, expect, vi, afterEach } from "vitest";
import { createApp, nextTick } from "vue";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import AtomVerifyPanel from "./AtomVerifyPanel.vue";

afterEach(() => {
  vi.unstubAllGlobals();
  document.body.innerHTML = "";
});

async function flush() {
  for (let i = 0; i < 6; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
}

describe("AtomVerifyPanel — vách bản quyền, huy hiệu ghim, lọc tranh biện & sạch tím AI", () => {
  it("không chứa mã màu tím AI (#7c3aed / #534AB7)", () => {
    const src = readFileSync(resolve("src/components/AtomVerifyPanel.vue"), "utf-8");
    expect(src.toLowerCase()).not.toContain("#7c3aed");
    expect(src.toLowerCase()).not.toContain("#534ab7");
    expect(src).not.toContain("124,58,237");
  });

  it("hiện huy hiệu Công cộng/Nội bộ, atom_ghim và gọi disputed_only khi bật lọc tranh biện", async () => {
    const calls = [];
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      calls.push(String(url));
      if (String(url).includes("/stats")) {
        return { ok: true, json: async () => ({ n_atomic_questions: 10, founder_verified_count: 5, founder_rejected_count: 1 }) };
      }
      if (String(url).endsWith("/books")) {
        return {
          ok: true,
          json: async () => [
            { book: "sach-pd", title_vi: "Sách Cổ PD", license_scope: "PUBLIC-DOMAIN", n_atoms: 4, n_sections: 1, n_disputed: 0 },
            { book: "nguon-tiktok", title_vi: "Nguồn Nội Bộ", license_scope: "NOI-BO", n_atoms: 6, n_sections: 1, n_disputed: 1 },
          ],
        };
      }
      if (String(url).includes("/sections") && !String(url).includes("/atoms")) {
        return {
          ok: true,
          json: async () => [{ id: "__pages_1_20", title: "Trang 1–20", n_atoms: 2, n_verified: 0, n_disputed: 1, status: "done" }],
        };
      }
      return {
        ok: true,
        json: async () => [
          { atom_id: 1, question_text: "Mệnh đề kiểm chứng?", founder_verified: 0, atom_ghim_loai: "khong_thay" },
          { atom_id: 2, question_text: "Mệnh đề đã bị bác?", founder_verified: -1, atom_ghim_loai: "mat_neo" },
        ],
      };
    }));

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(AtomVerifyPanel);
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Công cộng");
    expect(host.textContent).toContain("Nội bộ");
    host.querySelector(".av-book").click();
    await flush();
    host.querySelector(".av-sec").click();
    await flush();
    expect(host.textContent).toContain("Không thấy");

    const toggle = [...host.querySelectorAll("label.av-toggle input")].find((el) =>
      el.parentElement?.textContent?.includes("Chỉ xem ca tranh biện")
    );
    toggle.checked = true;
    toggle.dispatchEvent(new Event("change"));
    await flush();
    expect(calls.some((u) => u.includes("disputed_only=true&limit=99"))).toBe(true);
    // Phải hiện cả ca tranh biện đã bị đánh dấu Sai (founder_verified = -1)
    expect(host.textContent).toContain("Mệnh đề đã bị bác?");
    expect(host.textContent).toContain("Mất neo");

    // Chuyển bộ lọc bản quyền sang Nội bộ -> ẩn sách Công cộng đang chọn
    const noiBoBtn = [...host.querySelectorAll(".av-pill")].find((el) => el.textContent.includes("Nội bộ"));
    noiBoBtn.click();
    await flush();
    expect(host.querySelector(".av-atoms")).toBeNull();
    app.unmount();
  });
});
