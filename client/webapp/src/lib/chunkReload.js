/**
 * Tự tải lại trang MỘT lần khi một chunk tải-khi-cần (lazy) tải hụt VÌ ĐÃ CÓ BẢN BUILD MỚI.
 *
 * Sau mỗi lần deploy, tên file chunk đổi → tab mở từ trước bấm sang panel lazy sẽ tải hụt
 * và trắng mãi. Vite phát sự kiện `vite:preloadError` cho tình huống đó — nhưng cũng phát cho
 * MỌI lần import() hỏng (máy chủ đang khởi động lại, tiện ích trình duyệt chặn, chunk ném lỗi
 * lúc chạy). Vì vậy trước khi tải lại phải hỏi máy chủ: trang chủ còn trả về bình thường và
 * đã trỏ sang tệp entry khác tệp đang chạy chưa. Chưa chắc thì KHÔNG tải lại.
 *
 * Các chốt an toàn (thà để trắng một panel còn hơn làm hỏng cả trang):
 *  - Đang mất mạng → không tải lại (chỉ đưa người dùng tới trang lỗi của trình duyệt).
 *  - Máy chủ không trả trang chủ bình thường (đang khởi động lại: 404/502) → không tải lại.
 *  - Vẫn là bản build đang chạy → không tải lại (tải lại cũng không sửa được gì).
 *  - Đã tải lại trong 60 s gần đây → không tải lại nữa. Chốt cố ý không xoá khi app mount:
 *    bản deploy hỏng thật thì không được tải lại vòng lặp.
 *  - Không dùng được sessionStorage (chế độ riêng tư) → không có chốt chống lặp nên không tải lại.
 *
 * Không gọi `event.preventDefault()`: lỗi vẫn tới component async, nên khi rốt cuộc không tải
 * lại thì component hiện được trạng thái lỗi và lần mở sau tự thử lại (xem lib/lazyPanel.js).
 *
 * Tải lại xong, App.vue đưa người dùng về đúng mục họ vừa bấm (rememberActiveTab /
 * takeTabToRestore) thay vì mục mặc định. Thứ chỉ nằm trong bộ nhớ của trang (ô đang gõ,
 * kết quả vừa hiện) thì mất — như mọi lần tải lại trang.
 */
export const CHUNK_RELOAD_KEY = "yi-chunk-reload-at";
export const CHUNK_RELOAD_GUARD_MS = 60000;
export const ACTIVE_TAB_KEY = "yi-active-tab";
export const RESTORE_FLAG_KEY = "yi-chunk-reload-restore";

/** Đường dẫn các tệp entry đang chạy, ví dụ ["/assets/index-AbC123.js"]. */
function runningEntries(win) {
  const scripts = win.document?.querySelectorAll?.('script[type="module"][src]') || [];
  const paths = [];
  for (const script of scripts) {
    try {
      paths.push(new URL(script.src, win.location?.href).pathname);
    } catch {
      /* bỏ qua src không đọc được */
    }
  }
  return paths.filter((path) => path && path !== "/");
}

/** true CHỈ KHI máy chủ đang sống và trang chủ đã trỏ sang bản build khác bản đang chạy. */
export async function hasNewBuild(win = window) {
  const entries = runningEntries(win);
  if (!entries.length) return false;
  try {
    const res = await win.fetch("/", { cache: "no-store", headers: { Accept: "text/html" } });
    if (!res.ok) return false;
    const html = await res.text();
    // Phải đúng là trang của ứng dụng (có thẻ script module), không phải trang lỗi của proxy.
    if (!/<script\b[^>]*\btype=["']?module\b/i.test(html)) return false;
    return !entries.some((path) => html.includes(path));
  } catch {
    return false;
  }
}

export function installChunkReloadGuard(win = window) {
  let checking = false;

  const reloadedRecently = () => {
    const last = Number(win.sessionStorage.getItem(CHUNK_RELOAD_KEY) || 0);
    return Date.now() - last < CHUNK_RELOAD_GUARD_MS;
  };

  const onPreloadError = () => {
    if (checking) return;
    if (win.navigator?.onLine === false) return;
    try {
      if (reloadedRecently()) return;
    } catch {
      return;
    }
    checking = true;
    hasNewBuild(win)
      .then((isNew) => {
        if (!isNew) return;
        try {
          if (reloadedRecently()) return;
          win.sessionStorage.setItem(CHUNK_RELOAD_KEY, String(Date.now()));
          win.sessionStorage.setItem(RESTORE_FLAG_KEY, "1");
        } catch {
          return;
        }
        win.location.reload();
      })
      .finally(() => {
        checking = false;
      });
  };

  win.addEventListener("vite:preloadError", onPreloadError);
  return () => win.removeEventListener("vite:preloadError", onPreloadError);
}

/** App.vue gọi mỗi khi đổi mục, để lần tự tải lại biết người dùng đang ở đâu. */
export function rememberActiveTab(tab, win = window) {
  try {
    win.sessionStorage.setItem(ACTIVE_TAB_KEY, String(tab));
  } catch {
    /* chế độ riêng tư: bỏ qua */
  }
}

/** Ngay sau một lần TỰ tải lại: trả mục cần quay về (đúng một lần). Tải lại tay → null. */
export function takeTabToRestore(win = window) {
  try {
    if (win.sessionStorage.getItem(RESTORE_FLAG_KEY) !== "1") return null;
    win.sessionStorage.removeItem(RESTORE_FLAG_KEY);
    return win.sessionStorage.getItem(ACTIVE_TAB_KEY) || null;
  } catch {
    return null;
  }
}
