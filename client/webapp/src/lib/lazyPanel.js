/**
 * lazyPanel — component tải-khi-cần CÓ trạng thái chờ và trạng thái lỗi.
 *
 * `defineAsyncComponent(() => import(...))` trần không vẽ gì trong lúc chờ: mạng chậm thì người
 * dùng bấm mà không thấy phản hồi; tải hỏng thì khung trống nằm lại, lỗi chỉ ra console.
 * Hàm này thêm:
 *  - "Đang tải…" nếu chờ quá LAZY_DELAY_MS (tải nhanh thì không nháy gì);
 *  - thông báo lỗi kèm nút "Tải lại trang" khi tải hỏng hoặc quá LAZY_TIMEOUT_MS;
 *  - đóng rồi mở lại thì Vue gọi lại loader (không nhớ lỗi cũ).
 *
 * Hai trạng thái vẽ bằng lớp `.lazy-state` (styles/main.css) — một thẻ nổi ở đáy màn hình, nên
 * dùng được cả khi component nằm trong khung modal lẫn khi chính nó là modal.
 */
import { defineAsyncComponent, h, ref } from "vue";

export const LAZY_DELAY_MS = 200;
export const LAZY_TIMEOUT_MS = 20000;

const LazyLoading = {
  name: "LazyLoading",
  render: () => h("div", { class: "lazy-state", role: "status", "aria-live": "polite" }, "Đang tải…"),
};

// Vue chuyển các listener của cha (vd. @close) xuống component lỗi theo cơ chế fallthrough.
// Khai báo `emits: ["close"]` để nút Đóng báo được cho cha: với component tự là modal (Ví xu,
// Tổng quan cuộc đời) cha chỉ tắt v-if khi nhận `close` — không thì thông báo nằm mãi và bấm mở
// lại không có tác dụng. Cha không nghe `close` thì thông báo vẫn tự ẩn.
const LazyFailed = {
  name: "LazyFailed",
  emits: ["close"],
  setup(_, { emit }) {
    const dismissed = ref(false);
    const dismiss = () => {
      dismissed.value = true;
      emit("close");
    };
    return () =>
      dismissed.value
        ? h("div", { style: "display: none" })
        : h("div", { class: "lazy-state lazy-state--error", role: "alert" }, [
            h("span", "Không tải được phần này. Kiểm tra mạng, đóng rồi mở lại — hoặc tải lại trang."),
            h(
              "button",
              { type: "button", class: "lazy-state-btn", onClick: () => window.location.reload() },
              "Tải lại trang",
            ),
            h(
              "button",
              { type: "button", class: "lazy-state-close", "aria-label": "Đóng thông báo", onClick: dismiss },
              "✕",
            ),
          ]);
  },
};

export function lazyPanel(loader) {
  return defineAsyncComponent({
    loader,
    loadingComponent: LazyLoading,
    delay: LAZY_DELAY_MS,
    errorComponent: LazyFailed,
    timeout: LAZY_TIMEOUT_MS,
  });
}
