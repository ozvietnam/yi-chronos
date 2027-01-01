import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick } from "vue";
import { currentUser } from "../stores/authStore.js";
import { apiActivePersonKey } from "../stores/userDataStore.js";
import ChanDungPanel from "./ChanDungPanel.vue";

const PERSONS = [
  { person_key: "cd-a", name: "A", gender: "nam", birth_datetime_local: "1990-05-15T08:30", timezone: "Asia/Ho_Chi_Minh" },
  { person_key: "cd-b", name: "B", gender: "nữ", birth_datetime_local: "1995-08-20T09:00", timezone: "Asia/Ho_Chi_Minh" },
  { person_key: "cd-c", name: "C", gender: "nam", birth_datetime_local: "", timezone: "Asia/Ho_Chi_Minh" },
];

const cdPayload = (label) => ({
  ok: true,
  cot_cach: { nhat_chu: label, hinh_anh: "", tinh_cach: "", ngu_hanh: null },
  hanh_xu: {},
  van_menh: {},
  diem_manh: [],
  diem_can_giu: [],
  can_kiem_chinh: [],
});

const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

let app;
let host;
beforeEach(async () => {
  vi.stubGlobal("fetch", vi.fn(async () => new Response(JSON.stringify({ persons: PERSONS }), { status: 200 })));
  currentUser.value = { id: 1, role: "user" };
  await flush();
  apiActivePersonKey.value = "cd-a";
  host = document.createElement("div");
  document.body.appendChild(host);
});

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  currentUser.value = null;
  vi.unstubAllGlobals();
});

describe("ChanDungPanel — dọn history, kiểm ok !== true, HTTP 200 non-JSON & !hasBirth (Đợt 304)", () => {
  it("xóa sạch state khi đổi sang hồ sơ thiếu giờ sinh và bắt HTTP 200 {} thiếu ok:true", async () => {
    let mode = "ok";
    let thaHistoryA = null;
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/chan-dung")) {
        if (mode === "empty200") return new Response("{}", { status: 200 });
        if (mode === "html502") return new Response("<html>Bad Gateway</html>", { status: 502 });
        return new Response(JSON.stringify(cdPayload(u.includes("cd-b") ? "Nhật chủ B" : "Nhật chủ A")), { status: 200 });
      }
      if (u.includes("/api/auth/my/castings")) {
        if (apiActivePersonKey.value === "cd-a" && !thaHistoryA) {
          return new Promise((res) => {
            thaHistoryA = () => res(new Response(JSON.stringify({
              castings: [{ id: 1, method: "tu_vi", subject_person_key: "cd-a", question: "LICH_SU_A_TRE", created_at: "2027-01-01T00:00:00Z" }],
            }), { status: 200 }));
          });
        }
        return new Response(JSON.stringify({
          castings: [{ id: 2, method: "tu_vi", subject_person_key: "cd-a", question: "LICH_SU_A", created_at: "2027-01-01T00:00:00Z" }],
        }), { status: 200 });
      }
      return new Response(JSON.stringify({}), { status: 200 });
    }));

    app = createApp({ render: () => h(ChanDungPanel) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("Nhật chủ A");
    expect(typeof thaHistoryA).toBe("function");

    // Đổi sang B khi history của A còn treo -> sau đó thả A trễ, không được lọt dưới B
    apiActivePersonKey.value = "cd-b";
    await flush();
    expect(host.textContent).toContain("Nhật chủ B");
    expect(host.textContent).not.toContain("LICH_SU_A");
    thaHistoryA();
    await flush();
    expect(host.textContent).not.toContain("LICH_SU_A_TRE");

    // Đổi sang C (thiếu giờ sinh) -> dọn sạch chân dung cũ
    apiActivePersonKey.value = "cd-c";
    await flush();
    expect(host.textContent).not.toContain("Nhật chủ B");
    expect(host.textContent).toContain("Chọn người có giờ sinh");

    // Đổi lại A nhưng /api/chan-dung trả 200 {} thiếu ok:true -> hiện lỗi thay vì màn trắng
    mode = "empty200";
    apiActivePersonKey.value = "cd-a";
    await flush();
    expect(host.textContent).toContain("Dữ liệu chân dung không hợp lệ.");

    // HTTP 502 HTML -> hiện Lỗi 502 sạch
    mode = "html502";
    apiActivePersonKey.value = "cd-b";
    await flush();
    expect(host.textContent).toContain("Lỗi 502");
  });

  it("bỏ qua phần tử null trong castings mà vẫn hiện mục lịch sử hợp lệ (Đợt 308)", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/chan-dung")) {
        return new Response(JSON.stringify(cdPayload("Nhật chủ A")), { status: 200 });
      }
      if (u.includes("/api/auth/my/castings")) {
        return new Response(JSON.stringify({
          castings: [
            null,
            [],
            { id: 10, method: "tu_vi", subject_person_key: "cd-a", question: "LICH_SU_HOP_LE", created_at: "2027-01-01T00:00:00Z" },
          ],
        }), { status: 200 });
      }
      return new Response(JSON.stringify({}), { status: 200 });
    }));

    app = createApp({ render: () => h(ChanDungPanel) });
    app.mount(host);
    await flush();
    expect(host.textContent).toContain("LICH_SU_HOP_LE");
  });

  it("hiện Cặp Hình Tượng Kép (0054) cho Bát Tự cốt cách & Đường đời Thần Số và ẩn an toàn khi dữ liệu lạ", async () => {
    let payload = {
      ...cdPayload("Quý Thuỷ (Mưa sương)"),
      than_so: { life_path: { value: 7, archetype: "Người tìm hiểu" } },
    };
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/chan-dung")) return new Response(JSON.stringify(payload), { status: 200 });
      return new Response(JSON.stringify({ castings: [] }), { status: 200 });
    }));
    app = createApp({ render: () => h(ChanDungPanel) });
    app.mount(host);
    await flush();

    const btCard = host.querySelector('[data-test="chan-dung-battu-dual"]');
    const tsCard = host.querySelector('[data-test="chan-dung-thanso-dual"]');
    expect(btCard?.textContent).toContain("Nhật chủ · Hành Thủy");
    expect(btCard?.textContent).toContain("Thiên nhiên:");
    expect(btCard?.textContent).toContain("Đời sống 2027:");
    expect(btCard?.textContent).toContain("Cách giữ nhịp:");
    expect(tsCard?.textContent).toContain("Đường đời 7 · Người soi gốc");

    payload = {
      ...cdPayload("__proto__"),
      than_so: { life_path: { value: "__proto__", archetype: "" } },
    };
    apiActivePersonKey.value = "cd-b";
    await flush();
    expect(host.querySelector('[data-test="chan-dung-battu-dual"]')).toBeNull();
    expect(host.querySelector('[data-test="chan-dung-thanso-dual"]')).toBeNull();
    expect(host.textContent).not.toContain("[object Object]");
  });

  it("hiển thị cung no_boc là 'Cộng sự' thay vì 'Nô Bộc'", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/chan-dung")) {
        return new Response(JSON.stringify({
          ...cdPayload("Nhật chủ A"),
          menh: {
            menh_cung: "Dần",
            cuc: "Thủy nhị cục",
            menh_chu: "Lộc Tồn",
            than_chu: "Thiên Tướng",
            dai_van_hien_tai: { start_age: 32, end_age: 41, fn: "no_boc" },
          },
        }), { status: 200 });
      }
      return new Response(JSON.stringify({ castings: [] }), { status: 200 });
    }));
    app = createApp({ render: () => h(ChanDungPanel) });
    app.mount(host);
    await flush();
    expect(host.querySelector(".cd-daivan")?.textContent).toContain("vận cung Cộng sự");
    expect(host.textContent).not.toContain("Nô Bộc");
  });
});
