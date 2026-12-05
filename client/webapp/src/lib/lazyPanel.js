/**
 * lazyPanel — component tải-khi-cần CÓ trạng thái chờ và trạng thái lỗi.
 *
 * `defineAsyncComponent(() => import(...))` trần không vẽ gì trong lúc chờ: mạng chậm thì người
 * dùng bấm mà không thấy phản hồi; tải hỏng thì khung trống nằm lại, lỗi chỉ ra console.
 * Hàm này thêm:
 *  - "Đang tải…" nếu chờ quá LAZY_DELAY_MS (tải nhanh thì không nháy gì);
 *  - thông báo lỗi kèm nút "Tải lại trang" khi tải hỏng hoặc quá LAZY_TIMEOUT_MS;
 *  - đóng rồi mở lại thì Vue gọi lại loader (không nhớ lỗi cũ) — và trước đó xin lại các
 *    stylesheet đã tải hụt (xem watchFailedStylesheets).
 *
 * Hai trạng thái vẽ bằng lớp `.lazy-state` (styles/main.css) — một thẻ nổi ở đáy màn hình. Thẻ
 * được đưa thẳng ra <body> (Teleport): `.lazy-state` là `position: fixed`, mà một tổ tiên có
 * `backdrop-filter` (vd. `.panel`) sẽ thành khung tham chiếu của nó → thẻ neo vào khung đó thay
 * vì đáy màn hình.
 */
import { defineAsyncComponent, h, ref, Teleport } from "vue";

import { RESTORE_FLAG_KEY } from "./chunkReload.js";

export const LAZY_DELAY_MS = 200;
export const LAZY_TIMEOUT_MS = 20000;

// ── Stylesheet tải hụt ───────────────────────────────────────────────────────
// Hàm tải-trước của Vite đánh dấu mỗi tệp phụ thuộc là "đã thấy" TRƯỚC khi tải xong. Stylesheet
// của một chunk mà tải hụt thì lần mở lại Vite bỏ qua nó, chỉ import() tệp JS → component hiện
// ra KHÔNG có CSS (modal mất lớp phủ, trông như bấm không ăn); thẻ <link> hỏng nằm nguyên vì
// trình duyệt không tự xin lại. Nên: ghi lại mọi thẻ <link rel=stylesheet> báo lỗi, và trước mỗi
// lượt tải của lazyPanel thì xin lại chúng — xong mới dựng component.
const failedStylesheets = new Set();

function isStylesheetLink(node) {
  return node?.tagName === "LINK" && String(node.rel).toLowerCase().split(/\s+/).includes("stylesheet");
}

/** Gọi MỘT lần lúc khởi động (main.js). Trả hàm gỡ theo dõi. */
export function watchFailedStylesheets(doc = document) {
  const onError = (event) => {
    if (isStylesheetLink(event.target)) failedStylesheets.add(event.target);
  };
  // Lỗi tải tài nguyên không nổi bọt → chỉ bắt được ở pha capture.
  doc.addEventListener("error", onError, true);
  return () => {
    doc.removeEventListener("error", onError, true);
    failedStylesheets.clear();
  };
}

function reloadStylesheet(broken) {
  return new Promise((resolve, reject) => {
    const fresh = broken.cloneNode(false);
    fresh.addEventListener(
      "load",
      () => {
        broken.remove();
        resolve();
      },
      { once: true },
    );
    fresh.addEventListener(
      "error",
      () => {
        fresh.remove();
        failedStylesheets.delete(fresh);   // listener ở pha capture vừa ghi thẻ mới vào — bỏ ra
        failedStylesheets.add(broken);     // giữ thẻ gốc để lượt mở sau thử lại
        reject(new Error(`Không tải lại được stylesheet ${broken.getAttribute("href")}`));
      },
      { once: true },
    );
    broken.after(fresh);                   // đúng vị trí cũ → thứ tự ưu tiên của CSS không đổi
  });
}

/** Các thẻ stylesheet hỏng còn nằm trên trang (lấy ra là xoá khỏi sổ). */
function takeBrokenStylesheets() {
  const broken = [...failedStylesheets].filter((link) => link.isConnected);
  failedStylesheets.clear();
  return broken;
}

// ── Hai thẻ trạng thái ───────────────────────────────────────────────────────
// `inheritAttrs: false`: thuộc tính cha truyền cho component thật (gender, timezone, …) không
// được rơi xuống thành thuộc tính DOM của thẻ.
const LazyLoading = {
  name: "LazyLoading",
  inheritAttrs: false,
  render: () =>
    h(Teleport, { to: "body" }, [
      h("div", { class: "lazy-state", role: "status", "aria-live": "polite" }, "Đang tải…"),
    ]),
};

function reloadPage() {
  try {
    // App.vue đọc cờ này lúc khởi động để đưa người dùng về đúng mục đang đứng (lib/chunkReload.js).
    window.sessionStorage.setItem(RESTORE_FLAG_KEY, "1");
  } catch {
    /* chế độ riêng tư: vẫn tải lại, chỉ là về mục mặc định */
  }
  window.location.reload();
}

// Vue chuyển các listener của cha (vd. @close) xuống component lỗi. Khai báo `emits: ["close"]`
// để nút Đóng báo được cho cha: với component tự là modal (Ví xu, Tổng quan cuộc đời) cha chỉ
// tắt v-if khi nhận `close` — không thì thông báo nằm mãi và bấm mở lại không có tác dụng. Cha
// không nghe `close` thì thông báo vẫn tự ẩn.
const LazyFailed = {
  name: "LazyFailed",
  inheritAttrs: false,
  emits: ["close"],
  setup(_, { emit }) {
    const dismissed = ref(false);
    const dismiss = () => {
      dismissed.value = true;
      emit("close");
    };
    return () =>
      dismissed.value
        ? null
        : h(Teleport, { to: "body" }, [
            h("div", { class: "lazy-state lazy-state--error", role: "alert" }, [
              h("span", "Không tải được phần này. Kiểm tra mạng, đóng rồi mở lại — hoặc tải lại trang."),
              h("button", { type: "button", class: "lazy-state-btn", onClick: reloadPage }, "Tải lại trang"),
              h(
                "button",
                { type: "button", class: "lazy-state-close", "aria-label": "Đóng thông báo", onClick: dismiss },
                "✕",
              ),
            ]),
          ]);
  },
};

export function lazyPanel(loader) {
  return defineAsyncComponent({
    loader: () => {
      const broken = takeBrokenStylesheets();
      // Bình thường (không stylesheet nào hỏng) gọi loader ngay, không thêm nhịp chờ nào.
      // Xin lại xong (được hay hụt) thì VẪN gọi loader: stylesheet hỏng có thể là của một phần khác
      // trên trang, và chỉ import() mới bật được cơ chế tự tải lại khi máy chủ đã có bản mới. Thẻ
      // xin lại hụt vẫn nằm trong sổ → lần mở sau thử lại.
      return broken.length ? Promise.allSettled(broken.map(reloadStylesheet)).then(loader) : loader();
    },
    loadingComponent: LazyLoading,
    delay: LAZY_DELAY_MS,
    errorComponent: LazyFailed,
    timeout: LAZY_TIMEOUT_MS,
  });
}
