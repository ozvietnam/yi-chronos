/**
 * Tests for wikiTermsStore — danh sách thuật ngữ chỉ tải khi có nơi cần,
 * không tải lúc import (store nằm trong chunk đầu của mọi khách).
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";


const okResponse = (concepts) => ({
  json: async () => ({ status: "ok", concepts }),
});

async function freshStore() {
  vi.resetModules();
  return import("./wikiTermsStore.js");
}


describe("wikiTermsStore", () => {
  let fetchMock;

  beforeEach(() => {
    fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    vi.unstubAllGlobals();
    vi.restoreAllMocks();
  });

  it("does not fetch when the module is imported", async () => {
    const store = await freshStore();
    await Promise.resolve();
    expect(fetchMock).not.toHaveBeenCalled();
    expect(store.loaded.value).toBe(false);
    expect(store.loading.value).toBe(false);
    expect(store.sortedByLength.value).toEqual([]);
  });

  it("loadConcepts() fetches exactly once even when called twice", async () => {
    fetchMock.mockResolvedValue(okResponse([{ vi: "Lộc" }, { vi: "Hóa Lộc" }]));
    const store = await freshStore();

    // Gọi 2 lần liên tiếp (đang tải) rồi thêm 1 lần sau khi tải xong.
    const first = store.loadConcepts();
    const second = store.loadConcepts();
    await Promise.all([first, second]);
    await store.loadConcepts();

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(fetchMock).toHaveBeenCalledWith("/api/yi-publishing/wiki/all-tuvi");
    expect(store.loaded.value).toBe(true);
    expect(store.loading.value).toBe(false);
    expect(store.sortedByLength.value.map((c) => c.vi)).toEqual(["Hóa Lộc", "Lộc"]);
  });

  it("a failed fetch leaves loaded=false and loading=false", async () => {
    vi.spyOn(console, "error").mockImplementation(() => {});
    fetchMock.mockRejectedValue(new Error("network down"));
    const store = await freshStore();

    await store.loadConcepts();

    expect(fetchMock).toHaveBeenCalledTimes(1);
    expect(store.loaded.value).toBe(false);
    expect(store.loading.value).toBe(false);
    expect(store.sortedByLength.value).toEqual([]);
  });
});
