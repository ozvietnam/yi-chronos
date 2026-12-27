/**
 * Lời sách về các cung của đại vận, của lưu niên (ADR-0046): mỗi câu phải có cung, lý do khớp và trang sách;
 * câu nói về tang nằm trong mục gập; không có câu nào thì không để lại khung trống.
 */
import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import LuatVan from "./LuatVan.vue";

const CAU = (ma, them = {}) => ({ ma, cung: "Cung Tài Bạch của đại vận", vi_tri: "Thìn", rule: `Lời ${ma}.`,
  vi_sao: "cung Tài Bạch của đại vận ở Thìn gặp Đà La", nguon: "Trung Châu, quyển 2, trang 184", nang: "", phep_xet: "", hay_gap: "", ...them });

describe("LuatVan", () => {
  let app, host;
  const dung = async (block) => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(LuatVan, { block });
    app.mount(host);
    await nextTick();
  };
  afterEach(() => { app?.unmount(); host?.remove(); });

  it("in cung, lời, lý do khớp, trang sách và độ hay gặp", async () => {
    await dung({ cung_van_rules: [CAU(1, { phep_xet: "hai sao", hay_gap: "một nửa số đại vận" })], cung_van_nang: [] });
    for (const x of ["Cung Tài Bạch của đại vận:", "Lời 1.", "gặp Đà La", "trang 184", "Cách máy xét: hai sao", "gặp ở một nửa số đại vận", "không phải cung gốc"])
      expect(host.textContent).toContain(x);
  });

  it("câu nói về tang nằm trong mục gập, đóng sẵn", async () => {
    await dung({ cung_van_rules: [], cung_van_nang: [CAU(2)] });
    const gap = host.querySelector("details");
    expect(gap.textContent).toContain("Lời 2.");
    expect(gap.open).toBe(false);
  });

  it("không có câu nào thì không hiện gì", async () => {
    await dung({ cung_van_rules: [], cung_van_nang: [] });
    expect(host.textContent).toBe("");
  });
});
