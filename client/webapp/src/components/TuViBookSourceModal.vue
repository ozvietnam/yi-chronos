<script setup>
/**
 * Cửa sổ đọc nguồn sách & trích dẫn gốc TẠI CHỖ (0 giật cuộn mất trang — `decisions/0059`).
 * Chỉ gọi `/api/library/restored-books/{book_id}/content` khi người dùng bấm mở.
 * Tuyệt đối không dùng `v-html`; chặn phản hồi về trễ bằng `reqSeq`.
 */
import { computed, nextTick, onBeforeUnmount, ref, watch } from "vue";
import { BookOpen, ChevronLeft, ChevronRight, X } from "lucide-vue-next";

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, default: "Nguồn sách & trích dẫn gốc" },
  citation: { type: String, default: "" },
  quoteLabel: { type: String, default: "Trích dẫn gốc" },
  quoteText: { type: String, default: "" },
  bookId: { type: String, default: "" },
  pageHint: { type: Number, default: null },
  sourceNote: { type: String, default: "" },
  isPd: { type: Boolean, default: true },
  comfort: { type: Boolean, default: false },
});
const emit = defineEmits(["close"]);

const closeBtnRef = ref(null);
const dangTai = ref(false);
const loi = ref("");
const thongBaoQuyen = ref("");
const trangData = ref(null);
const trangHienTai = ref(null);
const hetTrang = ref(false);
const ghiChuFallback = ref("");
let reqSeq = 0;
let alive = true;
let prevFocus = null;

const laCongCong = computed(() =>
  trangData.value ? Boolean(trangData.value.public_domain) : props.isPd,
);

const tieuDeSach = computed(() => trangData.value?.title || props.title || "Nguồn sách & trích dẫn gốc");

const noiDungRutGon = computed(() => {
  const md = typeof trangData.value?.content_md === "string" ? trangData.value.content_md : "";
  if (!md) return "";
  return md.length > 6000 ? md.slice(0, 6000) : md;
});

const biCatNgan = computed(() => {
  const md = typeof trangData.value?.content_md === "string" ? trangData.value.content_md : "";
  return md.length > 6000;
});

function dong() {
  emit("close");
}

function xuLyPhim(e) {
  if (props.open && e.key === "Escape") {
    e.preventDefault();
    dong();
  }
}

async function taiTrang(page = null, { allowFullFallback = false, fromPager = false } = {}) {
  if (!props.bookId) return;
  const seq = ++reqSeq;
  dangTai.value = true;
  loi.value = "";
  thongBaoQuyen.value = "";
  ghiChuFallback.value = "";
  hetTrang.value = false;
  try {
    const baseUrl = `/api/library/restored-books/${encodeURIComponent(props.bookId)}/content`;
    const qs = page && page >= 1 ? `?page=${encodeURIComponent(String(page))}` : "";
    let res = await fetch(`${baseUrl}${qs}`);
    if (!alive || seq !== reqSeq) return;
    if (res.status === 403) {
      trangData.value = null;
      trangHienTai.value = null;
      thongBaoQuyen.value = "Sách này thuộc tài liệu tham khảo đối chiếu nên khách xem phần trích dẫn ngắn ở trên; các cổ thư phạm vi công cộng mở toàn văn.";
      return;
    }
    if (!res.ok) {
      trangData.value = null;
      if (!fromPager) trangHienTai.value = null;
      loi.value = "Chưa mở được trang sách lúc này — bạn vẫn xem đầy đủ trích dẫn gốc ở trên.";
      return;
    }
    let data = await res.json().catch(() => null);
    if (!alive || seq !== reqSeq) return;
    const missingPage = !data || typeof data !== "object" || data.status === "not_found" || !data.content_md;
    if (missingPage && page && allowFullFallback) {
      res = await fetch(baseUrl);
      if (!alive || seq !== reqSeq) return;
      if (res.ok) {
        data = await res.json().catch(() => null);
        if (!alive || seq !== reqSeq) return;
        if (data && typeof data === "object" && data.status !== "not_found" && data.content_md) {
          trangData.value = data;
          trangHienTai.value = null;
          ghiChuFallback.value = `Kho sách chưa tách riêng trang ${page} nên hiển thị đoạn mở đầu của bản số hóa đầy đủ.`;
          return;
        }
      }
    }
    if (!data || typeof data !== "object" || data.status === "not_found" || !data.content_md) {
      if (fromPager) {
        hetTrang.value = true;
        loi.value = `Không còn trang ${page} trong bản số hóa.`;
      } else {
        trangData.value = null;
        trangHienTai.value = null;
        loi.value = "Kho sách chưa có bản số hóa cho trang này — bạn xem phần trích dẫn ngắn ở trên nhé.";
      }
      return;
    }
    trangData.value = data;
    trangHienTai.value = typeof data.page === "number" ? data.page : page;
  } catch {
    if (alive && seq === reqSeq) {
      trangData.value = null;
      loi.value = "Chưa kết nối được kho sách lúc này. Bạn thử lại sau ít phút nhé.";
    }
  } finally {
    if (alive && seq === reqSeq) dangTai.value = false;
  }
}

watch(
  () => [props.open, props.bookId, props.pageHint],
  ([mo], oldVal) => {
    const wasOpen = Array.isArray(oldVal) ? oldVal[0] : false;
    if (mo) {
      if (!wasOpen && typeof document !== "undefined") {
        prevFocus = document.activeElement;
      }
      trangData.value = null;
      loi.value = "";
      thongBaoQuyen.value = "";
      ghiChuFallback.value = "";
      hetTrang.value = false;
      trangHienTai.value = props.pageHint && props.pageHint >= 1 ? props.pageHint : null;
      if (typeof window !== "undefined") window.addEventListener("keydown", xuLyPhim);
      void nextTick(() => closeBtnRef.value?.focus?.());
      if (props.bookId) void taiTrang(trangHienTai.value, { allowFullFallback: true });
    } else {
      reqSeq += 1;
      if (typeof window !== "undefined") window.removeEventListener("keydown", xuLyPhim);
      if (wasOpen && prevFocus && typeof prevFocus.focus === "function") {
        prevFocus.focus();
        prevFocus = null;
      }
    }
  },
  { immediate: true },
);

onBeforeUnmount(() => {
  alive = false;
  reqSeq += 1;
  if (typeof window !== "undefined") window.removeEventListener("keydown", xuLyPhim);
});
</script>

<template>
  <Teleport to="body">
    <div v-if="open" class="bsm-backdrop" @click.self="dong">
      <div
        class="bsm-dialog"
        :class="{ 'bsm-comfort': comfort }"
        role="dialog"
        aria-modal="true"
        aria-labelledby="bsm-title"
      >
        <header class="bsm-head">
          <div class="bsm-head-main">
            <BookOpen :size="18" class="bsm-icon" aria-hidden="true" />
            <div>
              <h4 id="bsm-title" class="bsm-title">{{ tieuDeSach }}</h4>
              <p v-if="citation" class="bsm-cite">{{ citation }}</p>
            </div>
          </div>
          <button ref="closeBtnRef" type="button" class="bsm-close" aria-label="Đóng cửa sổ nguồn sách" @click="dong">
            <X :size="20" aria-hidden="true" />
          </button>
        </header>

        <div class="bsm-body">
          <p class="bsm-badges">
            <span class="bsm-badge" :class="{ 'bsm-badge-pd': laCongCong }">
              {{ laCongCong ? "Phạm vi công cộng" : "Tham khảo đối chiếu" }}
            </span>
            <span v-if="trangHienTai" class="bsm-badge">Trang {{ trangHienTai }}</span>
          </p>

          <div v-if="quoteText" class="bsm-quote-wrap">
            <span class="bsm-quote-lbl">{{ quoteLabel }}</span>
            <blockquote class="bsm-quote">
              {{ quoteText }}
            </blockquote>
          </div>

          <p v-if="sourceNote" class="bsm-note">{{ sourceNote }}</p>

          <section v-if="bookId" class="bsm-reader" aria-label="Nội dung trang sách gốc">
            <div class="bsm-reader-bar">
              <span class="bsm-reader-lbl">Trích trang sách từ thư viện</span>
              <div v-if="trangHienTai" class="bsm-pager">
                <button
                  type="button"
                  class="bsm-page-btn"
                  :disabled="dangTai || trangHienTai <= 1"
                  aria-label="Trang trước"
                  @click="taiTrang(trangHienTai - 1, { fromPager: true })"
                >
                  <ChevronLeft :size="16" aria-hidden="true" />
                  Trước
                </button>
                <button
                  type="button"
                  class="bsm-page-btn"
                  :disabled="dangTai || hetTrang"
                  aria-label="Trang sau"
                  @click="taiTrang(trangHienTai + 1, { fromPager: true })"
                >
                  Sau
                  <ChevronRight :size="16" aria-hidden="true" />
                </button>
              </div>
            </div>

            <p v-if="dangTai" class="bsm-state">Đang mở trang sách gốc…</p>
            <p v-else-if="thongBaoQuyen" class="bsm-info" role="status">{{ thongBaoQuyen }}</p>
            <p v-if="ghiChuFallback" class="bsm-trunc">{{ ghiChuFallback }}</p>
            <p v-if="loi" class="bsm-info" role="alert">{{ loi }}</p>
            <div v-if="!dangTai && !thongBaoQuyen && noiDungRutGon" class="bsm-content">
              <pre class="bsm-pre">{{ noiDungRutGon }}</pre>
              <p v-if="biCatNgan" class="bsm-trunc">
                Hiển thị đoạn đầu của tài liệu để bạn đọc nhanh tại chỗ không mất vị trí đang xem.
              </p>
            </div>
          </section>
        </div>

        <footer class="bsm-foot">
          <button type="button" class="bsm-done" @click="dong">Quay lại chỗ đang đọc</button>
        </footer>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
.bsm-backdrop {
  position: fixed;
  inset: 0;
  z-index: 1200;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
  background: rgba(34, 28, 20, 0.56);
}
.bsm-dialog {
  --btk-scale: 1;
  display: flex;
  flex-direction: column;
  width: min(680px, 100%);
  max-height: 86vh;
  border-radius: 12px;
  border: 1px solid var(--read-border-strong, rgba(154, 116, 56, 0.45));
  background: var(--read-surface-elevated, #fffdf7);
  color: var(--read-text, #2f281d);
  box-shadow: 0 20px 56px rgba(28, 22, 14, 0.28);
  overflow: hidden;
}
.bsm-dialog.bsm-comfort {
  --btk-scale: 1.15;
}
.bsm-head {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  padding: 14px 18px;
  border-bottom: 1px solid var(--read-border, rgba(180, 150, 95, 0.3));
  background: var(--read-bg-soft, #f7f1e5);
}
.bsm-head-main {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  min-width: 0;
}
.bsm-icon {
  flex: none;
  margin-top: 2px;
  color: var(--read-han, #7b5d2b);
}
.bsm-title {
  margin: 0;
  font-family: var(--font-display, Georgia, serif);
  font-size: calc(1.06rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-heading, #3c2f1c);
  line-height: 1.35;
}
.bsm-cite {
  margin: 2px 0 0;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  color: var(--read-text-dim, #6e5c42);
}
.bsm-close {
  flex: none;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 44px;
  min-height: 44px;
  margin: -6px -8px -6px 0;
  border: 0;
  border-radius: 8px;
  background: transparent;
  color: var(--read-heading, #3c2f1c);
  cursor: pointer;
}
.bsm-close:hover,
.bsm-close:focus-visible {
  background: rgba(154, 116, 56, 0.14);
  outline: 2px solid var(--read-rule, #9a7438);
  outline-offset: -2px;
}
.bsm-body {
  flex: 1 1 auto;
  overflow-y: auto;
  padding: 14px 18px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.bsm-badges {
  margin: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.bsm-badge {
  font-size: calc(0.78rem * var(--btk-scale, 1));
  font-weight: 600;
  padding: 3px 9px;
  border-radius: 999px;
  border: 1px solid rgba(154, 116, 56, 0.35);
  background: #f6efe2;
  color: #5b4628;
}
.bsm-badge-pd {
  border-color: rgba(62, 107, 84, 0.4);
  background: #e9f2ec;
  color: #2c523e;
}
.bsm-quote-wrap {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.bsm-quote-lbl {
  font-size: calc(0.78rem * var(--btk-scale, 1));
  font-weight: 700;
  color: #6b5026;
}
.bsm-quote {
  margin: 0;
  padding: 11px 14px;
  border-left: 3px solid var(--read-rule, #9a7438);
  border-radius: 0 6px 6px 0;
  background: var(--read-cite-bg, #f4ece0);
  font-family: var(--font-display, Georgia, serif);
  font-size: calc(0.96rem * var(--btk-scale, 1));
  line-height: 1.62;
  color: var(--read-heading, #3c2f1c);
  overflow-wrap: anywhere;
}
.bsm-note {
  margin: 0;
  font-size: calc(0.87rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text-soft, #4b3e2a);
}
.bsm-reader {
  border: 1px solid var(--read-border, rgba(180, 150, 95, 0.34));
  border-radius: 8px;
  background: #fffdf9;
  padding: 10px 12px;
}
.bsm-reader-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding-bottom: 8px;
  border-bottom: 1px dashed rgba(180, 150, 95, 0.35);
}
.bsm-reader-lbl {
  font-size: calc(0.82rem * var(--btk-scale, 1));
  font-weight: 700;
  color: #6b5026;
}
.bsm-pager {
  display: flex;
  gap: 6px;
}
.bsm-page-btn {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  min-height: 44px;
  padding: 6px 12px;
  border: 1px solid rgba(154, 116, 56, 0.38);
  border-radius: 6px;
  background: #fffdf7;
  color: #4f3c20;
  font-size: calc(0.82rem * var(--btk-scale, 1));
  cursor: pointer;
}
.bsm-page-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}
.bsm-state,
.bsm-info {
  margin: 10px 0 2px;
  font-size: calc(0.9rem * var(--btk-scale, 1));
  line-height: 1.52;
  color: #544a3a;
}
.bsm-content {
  margin-top: 8px;
}
.bsm-pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: var(--font-sans, system-ui, sans-serif);
  font-size: calc(0.88rem * var(--btk-scale, 1));
  line-height: 1.62;
  color: #2f281d;
}
.bsm-trunc {
  margin: 8px 0 0;
  font-size: calc(0.8rem * var(--btk-scale, 1));
  font-style: italic;
  color: #6e5c42;
}
.bsm-foot {
  display: flex;
  justify-content: flex-end;
  padding: 12px 18px;
  border-top: 1px solid var(--read-border, rgba(180, 150, 95, 0.3));
  background: var(--read-bg-soft, #f7f1e5);
}
.bsm-done {
  min-height: 44px;
  padding: 0 18px;
  border: 1px solid #6b5026;
  border-radius: 8px;
  background: #6b5026;
  color: #fffaf0;
  font-size: calc(0.9rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.bsm-done:hover,
.bsm-done:focus-visible {
  background: #533d1b;
  outline: 2px solid var(--read-rule, #9a7438);
  outline-offset: 2px;
}
</style>
