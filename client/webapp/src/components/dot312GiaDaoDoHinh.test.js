import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { activePersonId, persons } from "../stores/profileStore.js";
import NguHanhDoHinh from "./NguHanhDoHinh.vue";
import SachDungToiDau from "./library/SachDungToiDau.vue";
import GiaDaoPanel from "./GiaDaoPanel.vue";

let app;
let host;
afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  vi.unstubAllGlobals();
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

describe("Đợt 312 — Chặn non-JSON / mảng JSON & race ở NguHanhDoHinh, SachDungToiDau & GiaDaoPanel", () => {
  it("NguHanhDoHinh báo HTTP 502 và dữ liệu không hợp lệ sạch khi trả HTML / []", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>Bad Gateway</html>", { status: 502 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(NguHanhDoHinh) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("HTTP 502");

    app.unmount();
    vi.stubGlobal("fetch", vi.fn(async () => new Response("[]", { status: 200 })));
    host = document.createElement("div");
    app = createApp({ render: () => h(NguHanhDoHinh) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Dữ liệu đồ hình không hợp lệ.");
  });

  it("SachDungToiDau báo lỗi sạch khi API trả HTTP 200 HTML, [], hoặc tong là mảng []", async () => {
    for (const payload of ["<html>SPA</html>", "[]", JSON.stringify({ tong: [], sach: [] })]) {
      vi.stubGlobal("fetch", vi.fn(async () => new Response(payload, { status: 200 })));
      host = document.createElement("div");
      app = createApp({ render: () => h(SachDungToiDau) });
      app.mount(host);
      await flush();
      expect(host.textContent).toContain("Dữ liệu danh mục sách không hợp lệ.");
      app.unmount();
      app = null;
    }
  });

  it("GiaDaoPanel runLuanCon bắt HTTP 200 [] & HTTP 500 rõ ràng", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "gd-con", person_key: "gd-con", name: "Con mẫu", gender: "nam", birth_datetime_local: "2020-05-10T08:00", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "gd-con";
      const fetchMock = vi.fn()
        .mockResolvedValueOnce(new Response("[]", { status: 200 }))
        .mockResolvedValueOnce(new Response("<html>Err</html>", { status: 500 }))
        .mockResolvedValueOnce(new Response(JSON.stringify({ error: true }), { status: 422 }));
      vi.stubGlobal("fetch", fetchMock);
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({ render: () => h(GiaDaoPanel) });
      app.mount(host);
      await flush();
      const conBtn = [...host.querySelectorAll(".gd2-mode button")].find((b) => b.textContent?.includes("Luận lá số con"));
      expect(conBtn).toBeTruthy();
      conBtn.click();
      await flush();
      const sel = host.querySelector("select.pp-sel");
      expect(sel).toBeTruthy();
      sel.value = "gd-con";
      sel.dispatchEvent(new Event("change"));
      await flush();
      const submit = host.querySelector(".gd2-run");
      expect(submit).toBeTruthy();
      expect(submit.disabled).toBe(false);
      submit.click();
      await flush();
      expect(host.textContent).toContain("Dữ liệu luận con cái không hợp lệ.");

      submit.click();
      await flush();
      expect(host.textContent).toContain("HTTP 500");

      submit.click();
      await flush();
      expect(host.textContent).toContain("HTTP 422");
      expect(host.textContent).not.toContain("true");
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });

  it("GiaDaoPanel hiện Cặp Hình Tượng Kép (0054) ở Luận lá số con & Đặt tên con, gộp trùng hành và chặn __proto__", async () => {
    const prevPersons = persons.value;
    const prevActive = activePersonId.value;
    try {
      persons.value = [{ id: "gd-0054", person_key: "gd-0054", name: "Bé mẫu", gender: "nữ", birth_datetime_local: "2024-03-10T08:00", timezone: "Asia/Ho_Chi_Minh" }];
      activePersonId.value = "gd-0054";
      vi.stubGlobal("fetch", vi.fn(async (url) => {
        if (String(url).includes("/api/tu-vi/luan-con")) {
          return new Response(JSON.stringify({
            bat_tu: { nhat_chu: "Mộc", nhat_chu_hanh: "Mộc", than: "nhược", hanh_con_can: ["Thuỷ", "Mộc", "__proto__"], huong_nuoi: "Nhẹ nhàng." },
            cung: [],
            paradigm: "Tham khảo.",
          }), { status: 200 });
        }
        return new Response(JSON.stringify({
          nhat_chu: "Hỏa",
          nhat_chu_hanh: "Hoả",
          than: "nhược",
          hanh_thieu_nhat: "Thổ",
          hanh_nen_bo: ["Thổ", "constructor"],
          goi_y_ten: [],
          ghi_chu: "Gợi ý.",
        }), { status: 200 });
      }));
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp({ render: () => h(GiaDaoPanel) });
      app.mount(host);
      await flush();

      const conBtn = [...host.querySelectorAll(".gd2-mode button")].find((b) => b.textContent?.includes("Luận lá số con"));
      conBtn.click();
      await flush();
      const selCon = host.querySelector("select.pp-sel");
      selCon.value = "gd-0054";
      selCon.dispatchEvent(new Event("change"));
      await flush();
      host.querySelector(".gd2-run").click();
      await flush();
      const conCards = host.querySelectorAll('[data-test="gia-dao-con-dual-imagery"] .gd2-dual-card');
      expect(conCards.length).toBe(2);
      expect(conCards[0].textContent).toContain("Hành nền & Hành cần bồi đắp · Hành Mộc");
      expect(conCards[1].textContent).toContain("Hành cần bồi đắp · Hành Thủy");
      expect(host.textContent).not.toContain("[object Object]");

      const tenBtn = [...host.querySelectorAll(".gd2-mode button")].find((b) => b.textContent?.includes("Đặt tên con"));
      tenBtn.click();
      await flush();
      const selTen = host.querySelector("select.pp-sel");
      selTen.value = "gd-0054";
      selTen.dispatchEvent(new Event("change"));
      await flush();
      host.querySelector(".gd2-run").click();
      await flush();
      const tenCards = host.querySelectorAll('[data-test="gia-dao-ten-dual-imagery"] .gd2-dual-card');
      expect(tenCards.length).toBe(2);
      expect(tenCards[0].textContent).toContain("Hành nền của bé · Hành Hỏa");
      expect(tenCards[1].textContent).toContain("Hành nên bổ · Hành Thổ");
      expect(tenCards[0].textContent).toContain("Thiên nhiên:");
      expect(tenCards[0].textContent).toContain("Đời sống 2027:");
      expect(tenCards[0].textContent).toContain("Cách giữ nhịp:");
      expect(conCards[0].textContent + conCards[1].textContent + tenCards[0].textContent + tenCards[1].textContent).not.toMatch(/khung họp|sau giờ làm|khung 90 phút/i);
      expect(conCards[0].textContent).toContain("giờ đọc");
      expect(tenCards[0].textContent).toContain("giờ ngủ");

      vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
        bat_tu: { nhat_chu: "Giáp", nhat_chu_hanh: "Mộc", than: "vượng", hanh_con_can: null, huong_nuoi: "Cân đối." },
        cung: [],
        paradigm: "Tham khảo.",
      }), { status: 200 })));
      conBtn.click();
      await flush();
      const selCon2 = host.querySelector("select.pp-sel");
      selCon2.value = "gd-0054";
      selCon2.dispatchEvent(new Event("change"));
      await flush();
      host.querySelector(".gd2-run").click();
      await flush();
      expect(host.querySelectorAll('[data-test="gia-dao-con-dual-imagery"] .gd2-dual-card').length).toBe(1);
      expect(host.textContent).not.toContain("hành con cần:");

      vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({
        bat_tu: { nhat_chu: "Canh", nhat_chu_hanh: "Kim", than: "nhược", hanh_con_can: ["Kim"], huong_nuoi: "Gọn gàng." },
        cung: [],
        paradigm: "Tham khảo.",
      }), { status: 200 })));
      host.querySelector(".gd2-run").click();
      await flush();
      const kimCard = host.querySelector('[data-test="gia-dao-con-dual-imagery"] .gd2-dual-card');
      expect(kimCard?.textContent).toContain("giữ góc đồ");
      expect(kimCard?.textContent).not.toMatch(/khung họp|sau giờ làm/i);
    } finally {
      persons.value = prevPersons;
      activePersonId.value = prevActive;
    }
  });
});
