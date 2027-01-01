import { createApp, nextTick } from "vue";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

const mockGetConceptByName = vi.fn();
vi.mock("./useWiki.js", () => ({
  getConceptByName: (...args) => mockGetConceptByName(...args),
}));

import { _resetBatTuConceptCacheForTest, openConceptPopup } from "./useBatTuConceptPopup.js";
import { hidePopup, popupConcept } from "../stores/wikiTermsStore.js";
import WikiPopup from "../components/WikiPopup.vue";

async function flush() {
  await Promise.resolve();
  await nextTick();
  await Promise.resolve();
  await nextTick();
}

describe("useBatTuConceptPopup + WikiPopup plain_dual", () => {
  let app = null;
  let host = null;

  beforeEach(() => {
    _resetBatTuConceptCacheForTest();
    hidePopup();
    mockGetConceptByName.mockReset();
  });

  afterEach(() => {
    if (app) { app.unmount(); app = null; }
    if (host) { host.remove(); host = null; }
    vi.unstubAllGlobals();
  });

  it("bổ sung plain_dual từ /api/bat-tu/glossary vào popup wiki và hiển thị đủ 4 dòng", async () => {
    mockGetConceptByName.mockResolvedValue({
      concept_id: 42,
      canonical_vi: "Chính Ấn",
      canonical_zh: "正印",
      short_note: "Khí nâng đỡ bền bỉ.",
      aliases: null,
    });
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      json: async () => ({
        concepts: [{
          key: "chính_ấn",
          ten_han_viet: "Chính Ấn",
          chu_han: "正印",
          nghia_co_ban: "Nhóm khí sinh trợ Nhật chủ.",
          plain_dual: {
            plain_label: "Nền nâng đỡ chuẩn mực",
            tuong_thien_nhien: "Mưa xuân thấm đất.",
            tuong_doi_song_hien_dai: "Tài liệu chuẩn và người cố vấn.",
            dieu_tiet: "Tránh quá dựa dẫm vào sách vở.",
          },
        }],
      }),
    })));

    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(WikiPopup);
    app.mount(host);

    await openConceptPopup("Chính Ấn");
    await flush();

    expect(popupConcept.value?.id).toBe(42);
    expect(host.querySelector(".wp-id")?.textContent).toContain("Wiki #42");
    const box = host.querySelector('[data-test="wp-plain-dual-box"]');
    expect(box).not.toBeNull();
    expect(box.textContent).toContain("Nền nâng đỡ chuẩn mực");
    expect(box.textContent).toContain("Mưa xuân thấm đất.");
    expect(box.textContent).toContain("Tài liệu chuẩn và người cố vấn.");
    expect(box.textContent).toContain("Tránh quá dựa dẫm vào sách vở.");
  });

  it("rơi êm về mục glossary sạch khi wiki chưa có, không in Wiki #null", async () => {
    mockGetConceptByName.mockResolvedValue(null);
    vi.stubGlobal("fetch", vi.fn(async () => ({
      ok: true,
      json: async () => ({
        concepts: [{
          key: "hư_phù",
          ten_han_viet: "Hư Phù",
          chu_han: "虚浮",
          nghia_co_ban: "Khí chưa bám rễ, dễ mỏi khi áp lực dồn mạnh.",
          plain_dual: null,
        }],
      }),
    })));

    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(WikiPopup);
    app.mount(host);

    await openConceptPopup("Hư Phù");
    await flush();

    expect(host.querySelector(".wp-vi")?.textContent).toBe("Hư Phù");
    expect(host.querySelector(".wp-id")).toBeNull();
    expect(host.querySelector(".wp-note")?.textContent).toContain("Khí chưa bám rễ");
    expect(host.querySelector('[data-test="wp-plain-dual-box"]')).toBeNull();
  });

  it("tự rơi về stub an toàn khi cả wiki và glossary đều lỗi mạng", async () => {
    mockGetConceptByName.mockRejectedValue(new Error("offline"));
    vi.stubGlobal("fetch", vi.fn(async () => { throw new Error("offline"); }));

    await openConceptPopup("Thuật ngữ lạ");
    expect(popupConcept.value?.note).toContain("Chưa có giải nghĩa");
    expect(popupConcept.value?.plainDual).toBeNull();
  });

  it("tự xóa promise lỗi khi gặp sự cố mạng hoặc HTTP 503 để lần bấm sau tải lại thành công", async () => {
    mockGetConceptByName.mockResolvedValue(null);
    const fetchMock = vi.fn()
      .mockRejectedValueOnce(new Error("transient"))
      .mockResolvedValueOnce({ ok: false, status: 503 })
      .mockResolvedValueOnce({
        ok: true,
        json: async () => ({
          concepts: [{
            key: "chính_ấn",
            ten_han_viet: "Chính Ấn",
            chu_han: "正印",
            nghia_co_ban: "Nhóm khí sinh trợ Nhật chủ.",
            plain_dual: null,
          }],
        }),
      });
    vi.stubGlobal("fetch", fetchMock);

    await openConceptPopup("Chính Ấn");
    expect(popupConcept.value?.note).toContain("Chưa có giải nghĩa");

    await openConceptPopup("Chính Ấn");
    expect(popupConcept.value?.note).toContain("Chưa có giải nghĩa");

    await openConceptPopup("Chính Ấn");
    expect(fetchMock).toHaveBeenCalledTimes(3);
    expect(popupConcept.value?.vi).toBe("Chính Ấn");
    expect(popupConcept.value?.note).toContain("Nhóm khí sinh trợ Nhật chủ.");
  });
});
