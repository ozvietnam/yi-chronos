/**
 * Tests for chunkReload — tải lại trang một lần khi chunk lazy tải hụt sau deploy,
 * và tuyệt đối không tải lại vòng lặp.
 */

import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { CHUNK_RELOAD_GUARD_MS, CHUNK_RELOAD_KEY, installChunkReloadGuard } from "./chunkReload.js";


function fakeWindow({ onLine = true, storage } = {}) {
  const listeners = new Map();
  const data = new Map();
  return {
    navigator: { onLine },
    location: { reload: vi.fn() },
    sessionStorage: storage || {
      getItem: (key) => (data.has(key) ? data.get(key) : null),
      setItem: (key, value) => data.set(key, String(value)),
    },
    addEventListener: (type, handler) => listeners.set(type, handler),
    removeEventListener: (type, handler) => {
      if (listeners.get(type) === handler) listeners.delete(type);
    },
    // Giả lập Vite: phát sự kiện, trả về event để test xem có preventDefault không.
    firePreloadError() {
      const event = { defaultPrevented: false, preventDefault() { this.defaultPrevented = true; } };
      listeners.get("vite:preloadError")?.(event);
      return event;
    },
    hasListener: () => listeners.has("vite:preloadError"),
    stored: () => data.get(CHUNK_RELOAD_KEY),
  };
}


describe("installChunkReloadGuard", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-12-04T08:00:00Z"));
  });

  afterEach(() => {
    vi.useRealTimers();
  });

  it("reloads once on the first failed chunk and remembers when", () => {
    const win = fakeWindow();
    installChunkReloadGuard(win);

    const event = win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(1);
    expect(event.defaultPrevented).toBe(true);
    expect(Number(win.stored())).toBe(Date.now());
  });

  it("does not reload again within the guard window (no reload loop)", () => {
    const win = fakeWindow();
    installChunkReloadGuard(win);
    win.firePreloadError();

    vi.advanceTimersByTime(CHUNK_RELOAD_GUARD_MS - 1);
    const event = win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(1);
    // Không chặn mặc định → Vite ném lỗi như cũ, panel đó trắng chứ trang không tải lại.
    expect(event.defaultPrevented).toBe(false);
  });

  it("reloads again once the guard window has passed", () => {
    const win = fakeWindow();
    installChunkReloadGuard(win);
    win.firePreloadError();

    vi.advanceTimersByTime(CHUNK_RELOAD_GUARD_MS);
    win.firePreloadError();

    expect(win.location.reload).toHaveBeenCalledTimes(2);
  });

  it("does not reload while offline, and leaves no mark behind", () => {
    const win = fakeWindow({ onLine: false });
    installChunkReloadGuard(win);

    const event = win.firePreloadError();

    expect(win.location.reload).not.toHaveBeenCalled();
    expect(event.defaultPrevented).toBe(false);
    expect(win.stored()).toBeUndefined();
  });

  it("never reloads when sessionStorage is unusable (no way to stop a loop)", () => {
    const blocked = () => { throw new Error("SecurityError"); };
    for (const storage of [
      { getItem: blocked, setItem: () => {} },
      { getItem: () => null, setItem: blocked },
    ]) {
      const win = fakeWindow({ storage });
      installChunkReloadGuard(win);

      const event = win.firePreloadError();

      expect(win.location.reload).not.toHaveBeenCalled();
      expect(event.defaultPrevented).toBe(false);
    }
  });

  it("returns a function that removes the listener", () => {
    const win = fakeWindow();
    const uninstall = installChunkReloadGuard(win);
    expect(win.hasListener()).toBe(true);

    uninstall();

    expect(win.hasListener()).toBe(false);
    win.firePreloadError();
    expect(win.location.reload).not.toHaveBeenCalled();
  });
});
