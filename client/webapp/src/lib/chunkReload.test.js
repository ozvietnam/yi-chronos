/**
 * Tests for chunkReload — khi một chunk lazy tải hụt, CHỈ tải lại trang nếu máy chủ đang sống
 * và thật sự đã có bản build khác; không bao giờ tải lại vòng lặp; tải lại xong về đúng mục
 * người dùng vừa bấm.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import {
  ACTIVE_TAB_KEY,
  CHUNK_RELOAD_GUARD_MS,
  CHUNK_RELOAD_KEY,
  RESTORE_FLAG_KEY,
  hasNewBuild,
  installChunkReloadGuard,
  rememberActiveTab,
  takeTabToRestore,
} from "./chunkReload.js";

const RUNNING_ENTRY = "/assets/index-OLD11111.js";
const htmlFor = (entry) =>
  `<!doctype html><html><head><script type="module" crossorigin src="${entry}"></script></head><body><div id="app"></div></body></html>`;
const SAME_BUILD = { ok: true, html: htmlFor(RUNNING_ENTRY) };
const NEW_BUILD = { ok: true, html: htmlFor("/assets/index-NEW22222.js") };

function fakeWindow({ onLine = true, storage, server = NEW_BUILD, entries = [RUNNING_ENTRY] } = {}) {
  const listeners = new Map();
  const data = new Map();
  const win = {
    navigator: { onLine },
    location: { reload: vi.fn(), href: "https://kinhdich.online/" },
    document: {
      querySelectorAll: (selector) => {
        expect(selector).toBe('script[type="module"][src]');
        return entries.map((src) => ({ src: `https://kinhdich.online${src}` }));
      },
    },
    sessionStorage: storage || {
      getItem: (key) => (data.has(key) ? data.get(key) : null),
      setItem: (key, value) => data.set(key, String(value)),
      removeItem: (key) => data.delete(key),
    },
    fetch: vi.fn(async () => {
      const reply = typeof win.server === "function" ? win.server() : win.server;
      if (reply instanceof Error) throw reply;
      return { ok: reply.ok, text: async () => reply.html };
    }),
    server,
    addEventListener: (type, handler) => listeners.set(type, handler),
    removeEventListener: (type, handler) => {
      if (listeners.get(type) === handler) listeners.delete(type);
    },
    // Giả lập Vite: phát sự kiện rồi chờ guard hỏi máy chủ xong.
    async firePreloadError() {
      const event = { defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
      listeners.get("vite:preloadError")?.(event);
      await vi.advanceTimersByTimeAsync(0);
      return event;
    },
    hasListener: () => listeners.has("vite:preloadError"),
    stored: (key = CHUNK_RELOAD_KEY) => data.get(key),
  };
  return win;
}


describe("hasNewBuild — máy chủ sống VÀ index.html trỏ tới bản build khác", () => {
  it("true khi index.html không còn nhắc tới entry đang chạy", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    expect(await hasNewBuild(win)).toBe(true);
    expect(win.fetch).toHaveBeenCalledWith("/", expect.objectContaining({ cache: "no-store" }));
  });

  it("false khi vẫn là bản đang chạy (chunk hụt vì lý do khác: tiện ích chặn, lỗi lúc chạy)", async () => {
    expect(await hasNewBuild(fakeWindow({ server: SAME_BUILD }))).toBe(false);
  });

  it("false khi máy chủ đang khởi động lại (404/502) hoặc không gọi được", async () => {
    expect(await hasNewBuild(fakeWindow({ server: { ok: false, html: "404 page not found" } }))).toBe(false);
    expect(await hasNewBuild(fakeWindow({ server: new TypeError("Failed to fetch") }))).toBe(false);
    // Mã lỗi là đủ để dừng, kể cả khi thân trả về trông giống trang của bản mới.
    expect(await hasNewBuild(fakeWindow({ server: { ok: false, html: NEW_BUILD.html } }))).toBe(false);
  });

  it("false khi trả 200 nhưng không phải trang của ứng dụng (trang lỗi của proxy)", async () => {
    expect(await hasNewBuild(fakeWindow({ server: { ok: true, html: "<html><body>Bad Gateway</body></html>" } }))).toBe(false);
  });

  it("false khi không xác định được entry đang chạy", async () => {
    const win = fakeWindow({ entries: [] });
    expect(await hasNewBuild(win)).toBe(false);
    expect(win.fetch).not.toHaveBeenCalled();
  });
});


describe("installChunkReloadGuard", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-12-04T08:00:00Z"));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("reloads once when a new build is confirmed, and remembers when", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    installChunkReloadGuard(win);

    const event = await win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(1);
    expect(Number(win.stored())).toBe(Date.now());
    expect(win.stored(RESTORE_FLAG_KEY)).toBe("1");
    // Không nuốt lỗi: nếu rốt cuộc không tải lại, component async vẫn nhận lỗi và thử lại được.
    expect(event.defaultPrevented).toBe(false);
  });

  it("does NOT reload while the server is restarting — the page stays as it is", async () => {
    const win = fakeWindow({ server: { ok: false, html: "404 page not found" } });
    installChunkReloadGuard(win);

    const event = await win.firePreloadError();

    expect(win.location.reload).not.toHaveBeenCalled();
    expect(event.defaultPrevented).toBe(false);
    expect(win.stored()).toBeUndefined();
    expect(win.stored(RESTORE_FLAG_KEY)).toBeUndefined();
  });

  it("does NOT reload when the running build is still the deployed one", async () => {
    const win = fakeWindow({ server: SAME_BUILD });
    installChunkReloadGuard(win);

    await win.firePreloadError();

    expect(win.location.reload).not.toHaveBeenCalled();
    expect(win.stored()).toBeUndefined();
  });

  it("reloads on a later failure once the new build is finally up", async () => {
    const win = fakeWindow({ server: new TypeError("Failed to fetch") });
    installChunkReloadGuard(win);
    await win.firePreloadError();
    expect(win.location.reload).not.toHaveBeenCalled();

    win.server = NEW_BUILD;
    await win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(1);
  });

  it("asks the server only once for a burst of failures", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    installChunkReloadGuard(win);

    // Ba chunk cùng hụt trong một nhịp (dependency + CSS + chính import()).
    const first = win.firePreloadError();
    const second = win.firePreloadError();
    const third = win.firePreloadError();
    await Promise.all([first, second, third]);

    expect(win.fetch).toHaveBeenCalledTimes(1);
    expect(win.location.reload).toHaveBeenCalledTimes(1);
  });

  it("does not reload again within the guard window (no reload loop)", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    installChunkReloadGuard(win);
    await win.firePreloadError();

    vi.advanceTimersByTime(CHUNK_RELOAD_GUARD_MS - 1);
    await win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(1);
    expect(win.fetch).toHaveBeenCalledTimes(1);
  });

  it("reloads again once the guard window has passed", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    installChunkReloadGuard(win);
    await win.firePreloadError();

    vi.advanceTimersByTime(CHUNK_RELOAD_GUARD_MS);
    await win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(2);
  });

  it("does not reload while offline, and leaves no mark behind", async () => {
    const win = fakeWindow({ onLine: false });
    installChunkReloadGuard(win);

    await win.firePreloadError();

    expect(win.location.reload).not.toHaveBeenCalled();
    expect(win.fetch).not.toHaveBeenCalled();
    expect(win.stored()).toBeUndefined();
  });

  it("never reloads when sessionStorage is unusable (no way to stop a loop)", async () => {
    const blocked = () => { throw new Error("SecurityError"); };
    for (const storage of [
      { getItem: blocked, setItem: () => {}, removeItem: () => {} },
      { getItem: () => null, setItem: blocked, removeItem: () => {} },
    ]) {
      const win = fakeWindow({ storage });
      installChunkReloadGuard(win);

      await win.firePreloadError();

      expect(win.location.reload).not.toHaveBeenCalled();
    }
  });

  it("returns a function that removes the listener", async () => {
    const win = fakeWindow();
    const uninstall = installChunkReloadGuard(win);
    expect(win.hasListener()).toBe(true);

    uninstall();

    expect(win.hasListener()).toBe(false);
    await win.firePreloadError();
    expect(win.location.reload).not.toHaveBeenCalled();
  });
});


describe("về đúng mục sau khi tự tải lại", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-12-04T08:00:00Z"));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("trả lại mục đang mở đúng MỘT lần sau lần tự tải lại", async () => {
    const win = fakeWindow({ server: NEW_BUILD });
    installChunkReloadGuard(win);
    rememberActiveTab("tu-vi", win);

    await win.firePreloadError();   // → tải lại

    expect(takeTabToRestore(win)).toBe("tu-vi");
    expect(takeTabToRestore(win)).toBeNull();   // F5 tay lần sau: về mục mặc định như cũ
  });

  it("tải lại tay (không qua guard) thì không khôi phục gì", () => {
    const win = fakeWindow();
    rememberActiveTab("tu-vi", win);
    expect(win.stored(ACTIVE_TAB_KEY)).toBe("tu-vi");
    expect(takeTabToRestore(win)).toBeNull();
  });

  it("không ném lỗi khi sessionStorage bị chặn", () => {
    const blocked = () => { throw new Error("SecurityError"); };
    const win = fakeWindow({ storage: { getItem: blocked, setItem: blocked, removeItem: blocked } });
    expect(() => rememberActiveTab("tu-vi", win)).not.toThrow();
    expect(takeTabToRestore(win)).toBeNull();
  });
});
