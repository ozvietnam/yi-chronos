import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";

vi.mock("../stores/userDataStore.js", async (orig) => {
  const actual = await orig();
  const { ref } = await import("vue");
  return {
    ...actual,
    activePerson: ref({
      person_key: "self",
      name: "Người A",
      gender: "nam",
      birth_datetime_local: "1990-03-15T08:00",
    }),
    persons: ref([]),
  };
});

let app, host;
const flush = async () => {
  for (let i = 0; i < 8; i += 1) {
    await new Promise((r) => setTimeout(r, 0));
    await nextTick();
  }
};

beforeEach(() => {
  document.body.innerHTML = "";
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url).includes("/api/bat-tu/compatibility")) {
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({
          compatibility: {
            overall: {
              label: "thuận",
              narrative: "Cấu hình thuận.",
              base_rate_note: "Ngữ cảnh tỷ lệ nền: 20.000 cặp nam–nữ (26,2% rất thuận · 29,5% thuận).",
            },
            nap_am: {
              a: { name: "Lộ Bàng Thổ" },
              b: { name: "Đại Lâm Mộc" },
              relation: { narrative: "Mộc khắc Thổ." },
            },
            day_master_compat: {
              narrative: "Tương tác Nhật chủ.",
            },
            da_ty_dual_convention: {
              note_vi: "Lưu ý giờ Dạ Tý (người A sinh 23:00–23:59): nên đọc song song cả hai cách.",
            },
            closing: "Đọc tham khảo.",
            paradigm_guard: "Không phán định cứng.",
          },
        }),
      };
    }
    return { ok: true, status: 200, json: async () => ({}) };
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

it("hiện ghi chú tỷ lệ nền 20.000 cặp nam–nữ trực tiếp trên DOM khi bấm Xem hợp tuổi", async () => {
  const { default: QuickTasksPanel } = await import("./QuickTasksPanel.vue");
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(QuickTasksPanel);
  app.mount(host);
  await flush();

  host.querySelector(".qt-card.marriage").click();
  await flush();

  host.querySelector(".qt-modal .btn-primary").click();
  await flush();

  expect(globalThis.fetch).toHaveBeenCalledWith(
    "/api/bat-tu/compatibility",
    expect.objectContaining({ method: "POST" }),
  );
  expect(host.querySelector(".m-base-rate")?.textContent).toContain("20.000 cặp nam–nữ");
  expect(host.querySelector(".m-base-rate")?.textContent).toContain("26,2% rất thuận");
  expect(host.querySelector(".m-da-ty-note")?.textContent).toContain("23:00–23:59");
  // Tự ẩn êm cả 6 thẻ đời thường khi API chưa trả khóa mới (đóng P3 #1664).
  for (const key of [
    "compat-napam-plain-a",
    "compat-napam-plain-b",
    "compat-napam-rel-plain",
    "compat-dm-plain-a",
    "compat-dm-plain-b",
    "compat-dm-rel-plain",
  ]) {
    expect(host.querySelector(`[data-test="${key}"]`)).toBeNull();
  }
});

it("đóng .qt-modal khi bấm phím Escape và gắn role=dialog aria-modal", async () => {
  const { default: QuickTasksPanel } = await import("./QuickTasksPanel.vue");
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(QuickTasksPanel);
  app.mount(host);
  await flush();

  host.querySelector(".qt-card.quiz").click();
  await flush();
  const modal = host.querySelector(".qt-modal");
  expect(modal).not.toBeNull();
  expect(modal?.getAttribute("role")).toBe("dialog");
  expect(modal?.getAttribute("aria-modal")).toBe("true");

  window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
  await flush();
  expect(host.querySelector(".qt-modal")).toBeNull();
});

it("hiện Cặp Hình Tượng Kép & quan hệ ngũ hành đời thường trên hộp Hợp tuổi khi API trả đủ khóa", async () => {
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url).includes("/api/bat-tu/compatibility")) {
      return {
        ok: true,
        status: 200,
        headers: new Headers({ "content-type": "application/json" }),
        json: async () => ({
          compatibility: {
            overall: { label: "thuận", narrative: "Cấu hình thuận." },
            nap_am: {
              a: {
                name: "Lộ Bàng Thổ",
                plain_dual: {
                  plain_label: "Đất ven đường bền bỉ",
                  tuong_doi_song_hien_dai: "Nền hạ tầng linh hoạt.",
                },
              },
              b: {
                name: "Đại Lâm Mộc",
                plain_dual: {
                  plain_label: "Cánh rừng lớn",
                  tuong_doi_song_hien_dai: "Hệ sinh thái ý tưởng mở.",
                },
              },
              relation: { narrative: "Mộc khắc Thổ." },
              relation_plain: {
                plain_label: "Rễ cây giữ đất khỏi nén cứng",
                modern_analogy: "Sáng kiến mới giúp bộ máy khỏi ì trệ.",
              },
            },
            day_master_compat: {
              narrative: "Tương tác Nhật chủ.",
              a_plain: {
                plain_label: "Cầu nối linh hoạt",
                tuong_doi_song_hien_dai: "Nhịp phản hồi nhanh.",
              },
              b_plain: {
                plain_label: "Điểm tựa vững",
                tuong_doi_song_hien_dai: "Chuẩn vận hành rõ ràng.",
              },
              relation_plain: {
                plain_label: "Tưới mát mầm mới",
                modern_analogy: "Phản hồi giúp sáng kiến lớn lên.",
              },
            },
          },
        }),
      };
    }
    return { ok: true, status: 200, json: async () => ({}) };
  }));
  const { default: QuickTasksPanel } = await import("./QuickTasksPanel.vue");
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(QuickTasksPanel);
  app.mount(host);
  await flush();

  host.querySelector(".qt-card.marriage").click();
  await flush();
  host.querySelector(".qt-modal .btn-primary").click();
  await flush();

  expect(host.querySelector('[data-test="compat-napam-plain-a"]')?.textContent).toContain("Đất ven đường bền bỉ");
  expect(host.querySelector('[data-test="compat-napam-plain-b"]')?.textContent).toContain("Cánh rừng lớn");
  expect(host.querySelector('[data-test="compat-napam-rel-plain"]')?.textContent).toContain("Rễ cây giữ đất khỏi nén cứng");
  expect(host.querySelector('[data-test="compat-dm-plain-a"]')?.textContent).toContain("Cầu nối linh hoạt");
  expect(host.querySelector('[data-test="compat-dm-plain-b"]')?.textContent).toContain("Điểm tựa vững");
  expect(host.querySelector('[data-test="compat-dm-rel-plain"]')?.textContent).toContain("Tưới mát mầm mới");
  expect(host.querySelector(".m-layers")?.textContent).not.toContain("..");
});
