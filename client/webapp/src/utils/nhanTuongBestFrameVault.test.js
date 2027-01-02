import { afterEach, describe, expect, it, vi } from "vitest";
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import {
  MAX_VAULT_ENTRIES,
  createBestFrameVault,
  deleteSnapshot,
  isAllowedLocalImageSrc,
  listEntries,
  loadSnapshot,
  pickSharpestFrontalFrame,
  saveSnapshot,
  wipeVault,
} from "./nhanTuongBestFrameVault.js";

const SAMPLE_PNG_DATA_URL =
  "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==";

function createMockIndexedDB() {
  const stores = new Map();

  function ensureStore(name) {
    if (!stores.has(name)) stores.set(name, new Map());
    return stores.get(name);
  }

  const fakeDb = {
    objectStoreNames: {
      contains: (name) => stores.has(name),
    },
    createObjectStore: (name) => {
      ensureStore(name);
      return {};
    },
    transaction: () => {
      const tx = { oncomplete: null, onerror: null, onabort: null, error: null };
      let pending = 0;
      let finished = false;
      function scheduleComplete() {
        queueMicrotask(() => {
          if (!finished && pending === 0) {
            finished = true;
            tx.oncomplete?.({ target: tx });
          }
        });
      }
      function wrap(executor) {
        pending += 1;
        const req = { result: undefined, error: null, onsuccess: null, onerror: null };
        queueMicrotask(() => {
          try {
            req.result = executor();
            req.onsuccess?.({ target: req });
          } catch (err) {
            req.error = err;
            req.onerror?.({ target: req });
            tx.error = err;
            tx.onerror?.({ target: tx });
          } finally {
            pending -= 1;
            scheduleComplete();
          }
        });
        return req;
      }
      tx.objectStore = (name) => {
        const map = ensureStore(name);
        return {
          get: (key) => wrap(() => map.get(key)),
          getAll: () => wrap(() => Array.from(map.values())),
          put: (value) =>
            wrap(() => {
              map.set(value.id, value);
              return value.id;
            }),
          delete: (key) =>
            wrap(() => {
              map.delete(key);
              return undefined;
            }),
          count: () => wrap(() => map.size),
          clear: () =>
            wrap(() => {
              map.clear();
              return undefined;
            }),
        };
      };
      scheduleComplete();
      return tx;
    },
    close: () => {},
  };

  return {
    stores,
    idb: {
      open: () => {
        const req = {
          result: fakeDb,
          error: null,
          onupgradeneeded: null,
          onsuccess: null,
          onerror: null,
          onblocked: null,
        };
        queueMicrotask(() => {
          req.onupgradeneeded?.({ target: req });
          req.onsuccess?.({ target: req });
        });
        return req;
      },
    },
  };
}

describe("nhanTuongBestFrameVault (pickSharpestFrontalFrame)", () => {
  it("chọn khung nhìn thẳng nét nhất, phạt nặng góc lệch và giữ nguyên mảng đầu vào", () => {
    const candidates = Object.freeze([
      Object.freeze({
        id: "nghieng-nhieu",
        sharpness: 98,
        yawDeg: 16,
        pitchDeg: 6,
        brightness: 0.54,
        evenness: 0.9,
      }),
      Object.freeze({
        id: "chinh-dien-mo",
        sharpness: 42,
        yawDeg: 1,
        pitchDeg: 0,
        brightness: 0.54,
        evenness: 0.85,
      }),
      Object.freeze({
        id: "chinh-dien-net",
        sharpness: 88,
        yawDeg: 1,
        pitchDeg: 1,
        brightness: 0.53,
        evenness: 0.92,
      }),
      Object.freeze({
        id: "lech-qua-muc",
        sharpness: 99,
        yawDeg: 32,
        pitchDeg: 0,
        brightness: 0.54,
        evenness: 0.95,
      }),
      Object.freeze({
        id: "chay-sang-lech",
        sharpness: 88,
        yawDeg: 1,
        pitchDeg: 1,
        brightness: 0.91,
        evenness: 0.35,
      }),
    ]);
    const snapshotBefore = JSON.stringify(candidates);

    const res = pickSharpestFrontalFrame(candidates);

    expect(res.best?.id).toBe("chinh-dien-net");
    expect(res.rejectedCount).toBe(1);
    expect(res.score).toBeGreaterThan(75);
    expect(JSON.stringify(candidates)).toBe(snapshotBefore);
  });

  it("hỗ trợ thang 0..1 và thang độ sáng 0..255, xử lý mảng rỗng và khung lỗi", () => {
    expect(pickSharpestFrontalFrame([])).toEqual({ best: null, score: 0, rejectedCount: 0 });
    expect(pickSharpestFrontalFrame(null)).toEqual({ best: null, score: 0, rejectedCount: 0 });

    const res = pickSharpestFrontalFrame([
      { id: "bad-nan", sharpness: Number.NaN, yawDeg: 0, pitchDeg: 0 },
      { id: "bad-pitch", sharpness: 0.95, yawDeg: 0, pitchDeg: 28, brightness: 135, evenness: 0.9 },
      { id: "bad-dark", sharpness: 0.9, yawDeg: 0, pitchDeg: 0, brightness: 5, evenness: 0.8 },
      { id: "good-norm", sharpness: 0.86, yawDeg: 2, pitchDeg: -1, brightness: 138, evenness: 0.88 },
    ]);

    expect(res.best?.id).toBe("good-norm");
    expect(res.rejectedCount).toBe(3);
  });
});

describe("nhanTuongBestFrameVault (két ảnh cục bộ mã hóa opt-in)", () => {
  afterEach(async () => {
    await wipeVault({ indexedDBImpl: null });
    vi.restoreAllMocks();
  });

  it("kiểm soát chặt đường dẫn ảnh cục bộ (chặn liên kết ngoài và SVG)", () => {
    expect(isAllowedLocalImageSrc(SAMPLE_PNG_DATA_URL)).toBe(true);
    expect(isAllowedLocalImageSrc("blob:local-preview/1234-5678")).toBe(true);
    expect(isAllowedLocalImageSrc("http://example.com/a.png")).toBe(false);
    expect(isAllowedLocalImageSrc("https://example.com/a.png")).toBe(false);
    expect(isAllowedLocalImageSrc("//example.com/a.png")).toBe(false);
    expect(isAllowedLocalImageSrc("javascript:alert(1)")).toBe(false);
    expect(isAllowedLocalImageSrc("data:image/svg+xml;base64,PHN2Zz4=")).toBe(false);
  });

  it("mặc định TẮT khi thiếu consentGiven và chặn ghi ảnh ngoài, 0 gọi fetch", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const vault = createBestFrameVault({ indexedDBImpl: null });

    const denied1 = await vault.saveSnapshot({
      id: "m1",
      solarTerm: "Lập Xuân",
      blobOrDataUrl: SAMPLE_PNG_DATA_URL,
    });
    expect(denied1).toEqual({ ok: false, reason: "chua_dong_y", prunedIds: [] });

    const denied2 = await vault.saveSnapshot(
      {
        id: "m2",
        solarTerm: "Vũ Thủy",
        blobOrDataUrl: SAMPLE_PNG_DATA_URL,
      },
      { consentGiven: false },
    );
    expect(denied2).toEqual({ ok: false, reason: "chua_dong_y", prunedIds: [] });

    const badUrl = await vault.saveSnapshot(
      {
        id: "m3",
        solarTerm: "Kinh Trập",
        blobOrDataUrl: "https://external.example/photo.jpg",
      },
      { consentGiven: true },
    );
    expect(badUrl).toEqual({ ok: false, reason: "anh_khong_cuc_bo", prunedIds: [] });

    expect(await vault.listEntries()).toHaveLength(0);
    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("mã hóa AES-GCM 256-bit bằng IV 12 byte ngẫu nhiên riêng, hỗ trợ khóa tiêm và Blob", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");
    const injectedKey = await globalThis.crypto.subtle.generateKey(
      { name: "AES-GCM", length: 256 },
      false,
      ["encrypt", "decrypt"],
    );
    const otherKey = await globalThis.crypto.subtle.generateKey(
      { name: "AES-GCM", length: 256 },
      false,
      ["encrypt", "decrypt"],
    );
    expect(injectedKey.extractable).toBe(false);

    const vault = createBestFrameVault({ indexedDBImpl: null, key: injectedKey });
    const entryA = {
      id: "moc-1",
      solarTerm: "Lập Xuân",
      capturedAt: "2027-02-04T08:00:00.000Z",
      sharpness: 88,
      yawDeg: 1,
      pitchDeg: 0,
      brightness: 0.52,
      evenness: 0.9,
      score: 86.4,
      blobOrDataUrl: SAMPLE_PNG_DATA_URL,
      note: "ghi chú bí mật cục bộ",
    };

    const r1 = await vault.saveSnapshot(entryA, { consentGiven: true });
    const r2 = await vault.saveSnapshot({ ...entryA, id: "moc-2" }, { consentGiven: true });
    expect(r1.ok).toBe(true);
    expect(r2.ok).toBe(true);

    const raw1 = vault._debugInspectMemoryRecord("moc-1");
    const raw2 = vault._debugInspectMemoryRecord("moc-2");
    expect(raw1.iv).toHaveLength(12);
    expect(raw2.iv).toHaveLength(12);
    expect(Buffer.from(raw1.iv).equals(Buffer.from(raw2.iv))).toBe(false);

    const cipherTextStr = new TextDecoder().decode(raw1.ciphertext);
    expect(cipherTextStr).not.toContain("data:image/png");
    expect(cipherTextStr).not.toContain("ghi chú bí mật cục bộ");

    const listed = await vault.listEntries();
    expect(listed).toHaveLength(2);
    expect(listed[0]).not.toHaveProperty("blobOrDataUrl");
    expect(listed[0]).not.toHaveProperty("ciphertext");
    expect(listed[0]).not.toHaveProperty("iv");

    const loaded = await vault.loadSnapshot("moc-1");
    expect(loaded?.blobOrDataUrl).toBe(SAMPLE_PNG_DATA_URL);
    expect(loaded?.solarTerm).toBe("Lập Xuân");
    expect(loaded?.note).toBe("ghi chú bí mật cục bộ");

    // Sai khóa không giải mã được
    const wrongKeyLoaded = await vault.loadSnapshot("moc-1", { key: otherKey });
    expect(wrongKeyLoaded).toBeNull();

    // Hỗ trợ lưu đối tượng Blob ảnh cục bộ
    const blob = new Blob([new Uint8Array([82, 73, 70, 70])], { type: "image/webp" });
    const blobSaved = await vault.saveSnapshot(
      { id: "moc-blob", solarTerm: "Xuân Phân", blobOrDataUrl: blob },
      { consentGiven: true },
    );
    expect(blobSaved.ok).toBe(true);
    const blobLoaded = await vault.loadSnapshot("moc-blob");
    expect(blobLoaded?.blobOrDataUrl).toMatch(/^data:image\/webp;base64,/);

    expect(fetchSpy).not.toHaveBeenCalled();
  });

  it("giữ trần MAX_VAULT_ENTRIES = 12, cắt mốc cũ nhất và ghi đè 0 bộ đệm khi xóa/xóa sạch", async () => {
    const vault = createBestFrameVault({ indexedDBImpl: null });
    expect(MAX_VAULT_ENTRIES).toBe(12);

    const allPruned = [];
    for (let i = 1; i <= 14; i += 1) {
      const saved = await vault.saveSnapshot(
        {
          id: `tiet-${String(i).padStart(2, "0")}`,
          solarTerm: `Mốc ${i}`,
          capturedAt: `2027-01-${String(i).padStart(2, "0")}T07:30:00.000Z`,
          blobOrDataUrl: SAMPLE_PNG_DATA_URL,
        },
        { consentGiven: true },
      );
      expect(saved.ok).toBe(true);
      allPruned.push(...saved.prunedIds);
    }

    expect(allPruned).toEqual(["tiet-01", "tiet-02"]);
    const remaining = await vault.listEntries();
    expect(remaining).toHaveLength(12);
    expect(remaining[0].id).toBe("tiet-03");
    expect(remaining[11].id).toBe("tiet-14");

    // Kiểm chứng ghi đè 0 bộ đệm khi deleteSnapshot
    const recBeforeDelete = vault._debugInspectMemoryRecord("tiet-03");
    const cipherRef = recBeforeDelete.ciphertext;
    const ivRef = recBeforeDelete.iv;
    expect(cipherRef.some((b) => b !== 0)).toBe(true);

    const del = await vault.deleteSnapshot("tiet-03");
    expect(del.ok).toBe(true);
    expect(del.deleted).toBe(true);
    expect(del.count).toBe(11);
    expect(cipherRef.every((b) => b === 0)).toBe(true);
    expect(ivRef.every((b) => b === 0)).toBe(true);

    // Kiểm chứng ghi đè 0 bộ đệm khi wipeVault
    const rec04 = vault._debugInspectMemoryRecord("tiet-04");
    const cipher04 = rec04.ciphertext;
    const iv04 = rec04.iv;
    const wiped = await vault.wipeVault();
    expect(wiped.ok).toBe(true);
    expect(wiped.clearedCount).toBe(11);
    expect(cipher04.every((b) => b === 0)).toBe(true);
    expect(iv04.every((b) => b === 0)).toBe(true);
    expect(await vault.listEntries()).toHaveLength(0);
  });

  it("hoạt động đầy đủ qua IndexedDB giả lập và hàm xuất mặc định", async () => {
    const { idb, stores } = createMockIndexedDB();
    const opts = { consentGiven: true, indexedDBImpl: idb };

    const saved = await saveSnapshot(
      {
        id: "idb-1",
        solarTerm: "Thanh Minh",
        capturedAt: "2027-04-05T07:00:00.000Z",
        blobOrDataUrl: SAMPLE_PNG_DATA_URL,
      },
      opts,
    );
    expect(saved.ok).toBe(true);
    expect(saved.backend).toBe("indexeddb");

    const listed = await listEntries({ indexedDBImpl: idb });
    expect(listed).toHaveLength(1);
    expect(listed[0].id).toBe("idb-1");

    const loaded = await loadSnapshot("idb-1", { indexedDBImpl: idb });
    expect(loaded?.blobOrDataUrl).toBe(SAMPLE_PNG_DATA_URL);

    const keyRec = stores.get("keys")?.get("local-vault-aes-256");
    expect(keyRec?.cryptoKey?.extractable).toBe(false);

    const deleted = await deleteSnapshot("idb-1", { indexedDBImpl: idb });
    expect(deleted.deleted).toBe(true);

    const wiped = await wipeVault({ indexedDBImpl: idb });
    expect(wiped.ok).toBe(true);
    expect(stores.get("keys")?.size || 0).toBe(0);
  });

  it("mã nguồn sạch từ cấm, không màu tím và không gọi fetch", () => {
    const src = readFileSync(resolve(__dirname, "nhanTuongBestFrameVault.js"), "utf8");
    expect(src).not.toMatch(/t_now|t_0|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-/);
    expect(src.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
    expect(src).not.toMatch(/\bfetch\s*\(/);
  });
});
