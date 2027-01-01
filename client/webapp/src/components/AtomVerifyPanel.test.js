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

  it("sửa tên dịch giả Vũ Tài Lục, aria-pressed trên bộ lọc, chống double-click và không cộng nhầm bộ đếm khi đổi mục giữa lúc bulkVerify", async () => {
    let resolveBulk;
    let bulkCalls = 0;
    const sec1 = { id: "s1", title: "Mục 1", n_atoms: 1, n_verified: 0, n_disputed: 0, status: "done" };
    const sec2 = { id: "s2", title: "Mục 2", n_atoms: 1, n_verified: 0, n_disputed: 0, status: "done" };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/stats")) return { ok: true, json: async () => ({ n_atomic_questions: 2, founder_verified_count: 0, founder_rejected_count: 0 }) };
      if (u.endsWith("/books")) {
        return { ok: true, json: async () => [{ book: "tu-vi-dau-so-toan-thu-vu-tai-luc", license_scope: "NOI-BO", n_atoms: 2, n_sections: 2, n_disputed: 0 }] };
      }
      if (u.includes("/sections") && !u.includes("/atoms")) return { ok: true, json: async () => [sec1, sec2] };
      if (u.includes("/verify-bulk")) {
        bulkCalls += 1;
        return new Promise((r) => { resolveBulk = () => r({ ok: true, json: async () => ({ ok: true }) }); });
      }
      if (u.includes("/s2/atoms")) return { ok: true, json: async () => [{ atom_id: 20, question_text: "Atom Mục 2", founder_verified: 0 }] };
      return { ok: true, json: async () => [{ atom_id: 10, question_text: "Atom Mục 1", founder_verified: 0 }] };
    }));

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(AtomVerifyPanel);
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Vũ Tài Lục");
    expect(host.textContent).not.toContain("Vũ Tài Lộc");
    const group = host.querySelector('.av-license-filter[role="group"]');
    expect(group).not.toBeNull();
    expect(group.querySelectorAll('button[aria-pressed="true"]')).toHaveLength(1);

    host.querySelector(".av-book").click();
    await flush();
    const secBtns = host.querySelectorAll(".av-sec");
    secBtns[0].click();
    await flush();
    host.querySelector(".av-atom-sel").click();
    await flush();

    const bulkOk = host.querySelector(".av-bulk .av-ok");
    bulkOk.click();
    bulkOk.click();
    await flush();
    expect(bulkCalls).toBe(1);

    // Chuyển sang Mục 2 trong lúc bulk Mục 1 đang bay -> bộ đếm phải cộng cho Mục 1, không cộng nhầm Mục 2
    secBtns[1].click();
    await flush();
    resolveBulk();
    await flush();
    expect(host.querySelectorAll(".av-sec")[0].textContent).toContain("1✓/1");
    expect(host.querySelectorAll(".av-sec")[1].textContent).toContain("0✓/1");
    app.unmount();
  });

  it("khóa double-click từng dòng khi verify() đang bay và bỏ qua /stats cũ về trễ", async () => {
    let statsCalls = 0;
    let resolveFirstStats;
    let verifyCalls = 0;
    let resolveVerify;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/stats")) {
        statsCalls += 1;
        if (statsCalls === 1) {
          return new Promise((r) => {
            resolveFirstStats = () => r({ ok: true, json: async () => ({ n_atomic_questions: 10, founder_verified_count: 1, founder_rejected_count: 0 }) });
          });
        }
        return { ok: true, json: async () => ({ n_atomic_questions: 10, founder_verified_count: 6, founder_rejected_count: 0 }) };
      }
      if (u.endsWith("/books")) {
        return { ok: true, json: async () => [{ book: "sach-a", title_vi: "Sách A", license_scope: "PUBLIC-DOMAIN", n_atoms: 1, n_sections: 1, n_disputed: 0 }] };
      }
      if (u.includes("/sections") && !u.includes("/atoms")) {
        return { ok: true, json: async () => [{ id: "s1", title: "Mục 1", n_atoms: 1, n_verified: 0, n_rejected: 0, n_disputed: 0, status: "done" }] };
      }
      if (u.includes("/verify/10?")) {
        verifyCalls += 1;
        return new Promise((r) => {
          resolveVerify = () => r({ ok: true, json: async () => ({ ok: true }) });
        });
      }
      return { ok: true, json: async () => [{ atom_id: 10, question_text: "Atom 10", founder_verified: 0 }] };
    }));

    const host = document.createElement("div");
    document.body.appendChild(host);
    const app = createApp(AtomVerifyPanel);
    app.mount(host);
    await flush();

    host.querySelector(".av-book").click();
    await flush();
    host.querySelector(".av-sec").click();
    await flush();

    // Tắt "chỉ hiện chưa duyệt" để nút vẫn giữ trên DOM trong khi kiểm tra khóa disabled
    const checkboxes = host.querySelectorAll('.av-toggles input[type="checkbox"]');
    checkboxes[1].click();
    await nextTick();

    const okBtn = host.querySelector(".av-atom-acts .av-ok");
    okBtn.click();
    okBtn.click();
    await nextTick();
    expect(verifyCalls).toBe(1);
    expect(okBtn.disabled).toBe(true);

    resolveVerify();
    await flush();
    expect(statsCalls).toBe(2);
    expect(host.querySelector(".av-stats")?.textContent).toContain("6 đúng");

    // /stats lần 1 (cũ) về trễ không được ghi đè số mới (6 đúng -> 1 đúng)
    resolveFirstStats();
    await flush();
    expect(host.querySelector(".av-stats")?.textContent).toContain("6 đúng");
    app.unmount();
  });
});
