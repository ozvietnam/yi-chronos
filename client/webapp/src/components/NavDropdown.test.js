/**
 * Khóa chặt sửa lỗi chồng 5 menu điều hướng (29/12/2026):
 * Tại mọi thời điểm chỉ tối đa 1 menu (NavDropdown hoặc UserBadge) được phép mở.
 */
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { createApp, h, nextTick } from "vue";
import NavDropdown from "./NavDropdown.vue";

const GROUPS = [
  { label: "Dữ liệu", tabs: [{ id: "profiles", icon: "profiles", label: "Hồ sơ" }] },
  { label: "Luận giải", tabs: [{ id: "chan-dung", icon: "chan-dung", label: "Chân dung" }] },
  { label: "Trường phái", tabs: [{ id: "tu-vi", icon: "tu-vi", label: "Tử Vi" }] },
  { label: "Tổng hợp", tabs: [{ id: "library", icon: "library", label: "Thư viện" }] },
  { label: "Điển tịch · Quản trị", tabs: [{ id: "lexicon", icon: "lexicon", label: "Từ điển thuật ngữ" }] },
];

describe("NavDropdown — độc quyền 1 menu mở", () => {
  let app;
  let host;

  const visibleMenus = () =>
    [...document.body.querySelectorAll(".nav-dd-menu")].filter(
      (el) => el.style.display !== "none"
    );

  beforeEach(() => {
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () =>
        h(
          "nav",
          GROUPS.map((g) => h(NavDropdown, { key: g.label, group: g, active: "trang-chu" }))
        ),
    });
    app.mount(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    document.body.innerHTML = "";
  });

  it("bấm lần lượt 5 nút menu: tại mỗi bước chỉ đúng 1 menu mở, không chồng đè", async () => {
    const triggers = [...host.querySelectorAll(".nav-dd-trigger")];
    expect(triggers).toHaveLength(5);

    for (let i = 0; i < triggers.length; i += 1) {
      triggers[i].click();
      await nextTick();
      const open = visibleMenus();
      expect(open).toHaveLength(1);
      expect(open[0].getAttribute("aria-label")).toBe(GROUPS[i].label);
      expect(triggers.filter((t) => t.getAttribute("aria-expanded") === "true")).toHaveLength(1);
    }
  });

  it("có sự kiện yi:popover-open từ thành phần khác (như UserBadge) → menu đang mở tự đóng", async () => {
    const triggers = [...host.querySelectorAll(".nav-dd-trigger")];
    triggers[0].click();
    await nextTick();
    expect(visibleMenus()).toHaveLength(1);

    window.dispatchEvent(new CustomEvent("yi:popover-open", { detail: "user-badge-test" }));
    await nextTick();
    expect(visibleMenus()).toHaveLength(0);
  });

  it("bấm ra ngoài hoặc nhấn Escape → đóng sạch mọi menu", async () => {
    const triggers = [...host.querySelectorAll(".nav-dd-trigger")];
    triggers[2].click();
    await nextTick();
    expect(visibleMenus()).toHaveLength(1);

    document.body.dispatchEvent(new Event("pointerdown", { bubbles: true }));
    await nextTick();
    expect(visibleMenus()).toHaveLength(0);

    triggers[4].click();
    await nextTick();
    expect(visibleMenus()).toHaveLength(1);

    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await nextTick();
    expect(visibleMenus()).toHaveLength(0);
  });
});

describe("NavDropdown — lưới 2 cột cho menu dài trên máy tính bàn", () => {
  let app;
  let host;
  const origInnerWidth = window.innerWidth;

  const makeGroup = (label, count) => ({
    label,
    tabs: Array.from({ length: count }, (_, i) => ({
      id: `tab-${i}`,
      icon: "tu-vi",
      label: `Mục ${i + 1}`,
    })),
  });

  const mountTwo = (width) => {
    Object.defineProperty(window, "innerWidth", { configurable: true, writable: true, value: width });
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp({
      render: () =>
        h("nav", [
          h(NavDropdown, { key: "long", group: makeGroup("Khám phá thêm", 14), active: "" }),
          h(NavDropdown, { key: "short", group: makeGroup("Tài khoản", 5), active: "" }),
        ]),
    });
    app.mount(host);
  };

  afterEach(() => {
    app?.unmount();
    host?.remove();
    document.body.innerHTML = "";
    Object.defineProperty(window, "innerWidth", { configurable: true, writable: true, value: origInnerWidth });
  });

  it(">= 12 mục trên desktop → is-two-col, rộng 448px; <= 5 mục → 1 cột 228px; khi đóng display === 'none'", async () => {
    mountTwo(1440);
    const triggers = [...host.querySelectorAll(".nav-dd-trigger")];
    const menus = [...document.body.querySelectorAll(".nav-dd-menu")];
    expect(menus[0].style.display).toBe("none");
    expect(menus[1].style.display).toBe("none");

    triggers[0].getBoundingClientRect = () => ({ left: 1300, right: 1420, top: 20, bottom: 56, width: 120, height: 36 });
    triggers[0].click();
    await nextTick();
    await nextTick();
    expect(menus[0].style.display).not.toBe("none");
    expect(menus[0].classList.contains("is-two-col")).toBe(true);
    expect(menus[0].style.width).toBe("448px");
    expect(menus[0].style.left).toBe("984px");

    triggers[1].click();
    await nextTick();
    await nextTick();
    expect(menus[0].style.display).toBe("none");
    expect(menus[1].classList.contains("is-two-col")).toBe(false);
    expect(menus[1].style.width).toBe("228px");
  });

  it(">= 12 mục trên mobile <= 560px → vẫn 1 cột không bật is-two-col", async () => {
    mountTwo(390);
    const triggers = [...host.querySelectorAll(".nav-dd-trigger")];
    const menus = [...document.body.querySelectorAll(".nav-dd-menu")];
    triggers[0].click();
    await nextTick();
    await nextTick();
    expect(menus[0].classList.contains("is-two-col")).toBe(false);
    expect(menus[0].style.width).toBe("320px");
  });
});
