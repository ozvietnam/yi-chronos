import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import KheTinhThucAwakeningCard from "./KheTinhThucAwakeningCard.vue";

describe("KheTinhThucAwakeningCard (decisions/0063)", () => {
  it("chạm 1 dấu ấn Khe Tỉnh Thức, lưu bền cô lập theo scope, không ghi khi anon, 0 fetch và đạt chuẩn A11y/A+", async () => {
    window.localStorage.clear();
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const emitted = [];

    const mountCard = (props) => {
      const host = document.createElement("div");
      document.body.appendChild(host);
      const app = createApp(KheTinhThucAwakeningCard, {
        ...props,
        onMarkAwakening: (p) => emitted.push(p),
      });
      app.mount(host);
      return { app, host, unmount: () => { app.unmount(); host.remove(); } };
    };

    const a1 = mountCard({ termVi: "Đông Chí", batteryStatus: "can_hoi_suc", storageScope: "u_101--5" });
    await nextTick();
    expect(a1.host.textContent).toContain("Dưỡng sinh tiết Đông Chí");
    expect(a1.host.textContent).toContain("Pin hôm nay đang thấp");
    expect(a1.host.querySelector('[data-test="khe-tinh-thuc-selected"]')).toBeNull();
    expect(a1.host.querySelector("details.ktt-trace").hasAttribute("open")).toBe(false);

    const links = [...a1.host.querySelectorAll("a.ktt-pdf-link")];
    expect(links).toHaveLength(3);
    for (const a of links) {
      expect(a.getAttribute("href")).toMatch(/^\/api\/library\/restored-books\/[a-z0-9-]+\/export-pdf$/);
    }

    const chips = [...a1.host.querySelectorAll("button.ktt-chip")];
    expect(chips).toHaveLength(3);
    chips[0].click(); // Bình tâm
    await nextTick();
    expect(a1.host.querySelector('[data-test="khe-tinh-thuc-selected"]').textContent).toContain("Tâm chuyển Mệnh");
    expect(emitted.at(-1).schema).toBe("nt-awakening-v1");
    expect(emitted.at(-1).khe_id).toBe("mung_1_binh_tam");
    // decisions/0064: hỏi xong lưu & ẩn vĩnh viễn theo scope
    const hideBtn = a1.host.querySelector('[data-test="khe-done-hide-btn"]');
    expect(hideBtn).not.toBeNull();
    hideBtn.click();
    await nextTick();
    expect(a1.host.querySelector('[data-test="khe-tinh-thuc-card"]')).toBeNull();
    a1.unmount();

    // Tải lại đúng User A -> vẫn ẩn vĩnh viễn sau 1 dòng "Xem lại"
    const a2Hidden = mountCard({ termVi: "Đông Chí", storageScope: "u_101--5" });
    await nextTick();
    expect(a2Hidden.host.querySelector('[data-test="khe-tinh-thuc-card"]')).toBeNull();
    a2Hidden.host.querySelector('[data-test="khe-reopen-pill"]').click();
    await nextTick();
    a2Hidden.unmount();

    // Tải lại đúng User A -> vẫn giữ dấu ấn Đông Chí
    const a2 = mountCard({ termVi: "Đông Chí", storageScope: "u_101--5" });
    await nextTick();
    expect(a2.host.querySelector('[data-test="khe-tinh-thuc-selected"]').textContent).toContain("bình tâm");
    // Bấm lại -> gỡ dấu ấn
    a2.host.querySelector("button.ktt-chip.is-active").click();
    await nextTick();
    expect(a2.host.querySelector('[data-test="khe-tinh-thuc-selected"]')).toBeNull();
    expect(emitted.at(-1)).toBeNull();
    a2.unmount();

    // Cô lập User B & không ghi khi anon / ""
    const aMark = mountCard({ termVi: "Đông Chí", storageScope: "u_101--5" });
    await nextTick();
    aMark.host.querySelectorAll("button.ktt-chip")[1].click();
    await nextTick();
    aMark.unmount();

    const b1 = mountCard({ termVi: "Đông Chí", storageScope: "u_202--5" });
    await nextTick();
    expect(b1.host.querySelector('[data-test="khe-tinh-thuc-selected"]')).toBeNull();
    b1.unmount();

    const keysBefore = window.localStorage.length;
    const anon = mountCard({ termVi: "Đông Chí", storageScope: "anon" });
    await nextTick();
    anon.host.querySelector("button.ktt-chip").click();
    await nextTick();
    expect(window.localStorage.length).toBe(keysBefore);
    anon.unmount();

    // P3-2 regression: prop initialMark chủ động chuyển về null sẽ xóa hiển thị activeMark cũ
    const { ref } = await import("vue");
    const markRef = ref({
      schema: "nt-awakening-v1",
      term_vi: "Đông Chí",
      khe_id: "mung_1_binh_tam",
      marked_at: "2027-01-02T07:00:00.000Z",
    });
    const hostP = document.createElement("div");
    document.body.appendChild(hostP);
    const appP = createApp({
      setup: () => ({ markRef }),
      template: `<KheTinhThucAwakeningCard term-vi="Đông Chí" :initial-mark="markRef" />`,
      components: { KheTinhThucAwakeningCard },
    });
    appP.mount(hostP);
    await nextTick();
    expect(hostP.querySelector('[data-test="khe-tinh-thuc-selected"]')).not.toBeNull();
    markRef.value = null;
    await nextTick();
    expect(hostP.querySelector('[data-test="khe-tinh-thuc-selected"]')).toBeNull();
    appP.unmount();
    hostP.remove();

    const src = readFileSync(resolve(__dirname, "KheTinhThucAwakeningCard.vue"), "utf8");
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).toMatch(/\.ktt-chip\s*\{[^}]*min-height:\s*44px/);
    expect(src).toContain(":focus-visible");
    expect(src).toContain("var(--reading-scale, 1)");
    expect(src).not.toMatch(/white-space:\s*nowrap/);
    expect(src).not.toMatch(/t_now|Iron Rule|Zero-Storage|\bPII\b|ADR-|card-nt-|Cheirognomy|FACS/);
    expect(fetchSpy).not.toHaveBeenCalled();

    window.localStorage.clear();
    fetchSpy.mockRestore();
  });
});
