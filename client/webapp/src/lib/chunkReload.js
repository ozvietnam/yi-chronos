/**
 * Tự tải lại trang MỘT lần khi một chunk tải-khi-cần (lazy) tải hụt.
 *
 * Sau mỗi lần deploy, tên file chunk đổi → tab mở từ trước bấm sang panel lazy sẽ tải hụt
 * và trắng mãi. Vite phát sự kiện `vite:preloadError` cho đúng tình huống đó.
 *
 * Ba chốt an toàn (thà để trắng một panel còn hơn làm hỏng cả trang):
 *  - Đang mất mạng → KHÔNG tải lại (tải lại chỉ đưa người dùng tới trang lỗi của trình duyệt).
 *  - Đã tải lại trong 60 s gần đây → KHÔNG tải lại nữa. Chốt cố ý không xoá khi app mount:
 *    bản deploy hỏng thật thì không được tải lại vòng lặp.
 *  - Không dùng được sessionStorage (chế độ riêng tư) → không có chốt chống lặp nên KHÔNG tải lại.
 */
export const CHUNK_RELOAD_KEY = "yi-chunk-reload-at";
export const CHUNK_RELOAD_GUARD_MS = 60000;

export function installChunkReloadGuard(win = window) {
  const onPreloadError = (event) => {
    if (win.navigator?.onLine === false) return;
    try {
      const last = Number(win.sessionStorage.getItem(CHUNK_RELOAD_KEY) || 0);
      if (Date.now() - last < CHUNK_RELOAD_GUARD_MS) return;
      win.sessionStorage.setItem(CHUNK_RELOAD_KEY, String(Date.now()));
    } catch {
      return;
    }
    event.preventDefault();
    win.location.reload();
  };
  win.addEventListener("vite:preloadError", onPreloadError);
  return () => win.removeEventListener("vite:preloadError", onPreloadError);
}
