<script setup>
/**
 * OcrJobModal — config + submit MinerU OCR job cho 1 sách.
 *
 * Props:
 *   book — { book_id, title_vi, page_count }
 *
 * Emits:
 *   close()
 *   submitted(job)
 */
import { ref, computed } from "vue";

const props = defineProps({
  book: { type: Object, required: true },
});
const emit = defineEmits(["close", "submitted"]);

const form = ref({
  start_page: 1,
  end_page: props.book.page_count || 1,
  backend: "pipeline",
  language: "ch",
  workers: 3,  // Mac M4 36GB sweet spot
});

const submitting = ref(false);
const error = ref("");
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

const MAX_WORKERS = 4;

const pagesCount = computed(() => {
  return Math.max(0, form.value.end_page - form.value.start_page + 1);
});

const pagesPerWorker = computed(() => {
  const w = Math.max(1, form.value.workers);
  return Math.ceil(pagesCount.value / w);
});

// Parallel speedup ~85% efficiency (overhead from spawn + I/O)
const speedupFactor = computed(() => {
  const w = Math.max(1, form.value.workers);
  return w === 1 ? 1.0 : w * 0.85;
});

const estimateMinutes = computed(() => {
  return Math.round((pagesCount.value * 1.5) / speedupFactor.value);
});

function fmtDuration(m) {
  if (m < 60) return `~${m} phút`;
  const h = Math.floor(m / 60);
  const min = m % 60;
  return min > 0 ? `~${h}h${min}p` : `~${h}h`;
}

const estimateText = computed(() => fmtDuration(estimateMinutes.value));
const sequentialEstimateText = computed(() =>
  fmtDuration(Math.round(pagesCount.value * 1.5))
);

const speedupText = computed(() => {
  const w = form.value.workers;
  if (w === 1) return "tuần tự";
  return `${speedupFactor.value.toFixed(1)}× nhanh hơn chạy đơn`;
});

async function submit() {
  submitting.value = true;
  error.value = "";
  try {
    const r = await fetch(
      `/api/yi-publishing/books/${encodeURIComponent(props.book.book_id)}/jobs/ocr`,
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(form.value),
      }
    );
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    const d = asPlainObj(raw);
    if (!r.ok || !d || !asPlainObj(d.job)) {
      error.value = (typeof d?.detail === "string" && d.detail) || "Gửi yêu cầu thất bại";
      return;
    }
    emit("submitted", d.job);
  } catch {
    error.value = "Mạng bị gián đoạn. Xin thử lại.";
  } finally {
    submitting.value = false;
  }
}

function close() {
  if (submitting.value) return;
  emit("close");
}
</script>

<template>
  <div class="modal-backdrop" @click.self="close">
    <div class="modal" role="dialog" aria-modal="true">
      <header class="modal-header">
        <h2>🔍 Đặt quét OCR</h2>
        <button type="button" class="close-btn" aria-label="Đóng" @click="close">×</button>
      </header>

      <div class="modal-body">
        <p class="book-name">
          <strong>{{ book.title_vi }}</strong>
          <span v-if="book.page_count" class="page-count">· {{ book.page_count }} trang</span>
        </p>

        <div class="form-row form-row-2">
          <label>
            Trang bắt đầu
            <input v-model.number="form.start_page" type="number" min="1" />
          </label>
          <label>
            Trang kết thúc
            <input v-model.number="form.end_page" type="number" min="1" :max="book.page_count || 9999" />
          </label>
        </div>

        <div class="form-row form-row-2">
          <label>
            Bộ máy nhận dạng
            <select v-model="form.backend">
              <option value="pipeline">Chuẩn nhanh (mặc định)</option>
              <option value="vlm">Thị giác sâu (qwen-vl)</option>
            </select>
          </label>
          <label>
            Ngôn ngữ
            <select v-model="form.language">
              <option value="ch">中文 (Trung)</option>
              <option value="en">English</option>
            </select>
          </label>
        </div>

        <div class="form-row">
          <label>
            Số luồng chạy song song
            <span class="workers-help">
              ({{ form.workers }} luồng · {{ speedupText }})
            </span>
            <div class="workers-pills">
              <button
                v-for="n in MAX_WORKERS"
                :key="n"
                type="button"
                :class="['worker-pill', { active: form.workers === n }]"
                @click="form.workers = n"
              >
                {{ n }}{{ n === 1 ? '' : '×' }}
              </button>
            </div>
          </label>
        </div>

        <div class="estimate-box">
          📊 <strong>{{ pagesCount }}</strong> trang
          ÷ {{ form.workers }} luồng = ~<strong>{{ pagesPerWorker }}</strong> trang/luồng
          <div class="estimate-time">
            ⏱ Ước tính: <strong>{{ estimateText }}</strong>
            <span v-if="form.workers > 1" class="estimate-savings">
              (so với {{ sequentialEstimateText }} nếu chạy tuần tự)
            </span>
          </div>
          <div class="estimate-note">Chạy nền, anh có thể đóng thẻ này</div>
        </div>

        <p class="hint">
          💡 <strong>Bắt khối ảnh trước khi đọc chữ:</strong> MinerU nhận diện bố cục đoạn văn,
          hình minh họa, bảng và chú thích trên từng trang.
          <br/>
          <strong>Chế độ song song:</strong> chia khoảng trang thành nhiều lô nhỏ, chạy
          đồng thời rồi gộp kết quả sau khi hoàn tất. Tối đa {{ MAX_WORKERS }} luồng
          (giới hạn bộ nhớ máy trạm ~36 GB).
        </p>

        <p v-if="error" class="error-msg" role="alert">⚠ {{ error }}</p>
      </div>

      <footer class="modal-footer">
        <button type="button" class="btn-secondary" @click="close" :disabled="submitting">
          Hủy
        </button>
        <button type="button" class="btn-primary" @click="submit" :disabled="submitting || pagesCount < 1">
          {{ submitting ? "Đang gửi..." : "🚀 Bắt đầu quét OCR" }}
        </button>
      </footer>
    </div>
  </div>
</template>

<style scoped>
.modal-backdrop {
  position: fixed; inset: 0;
  background: var(--read-surface);
  display: flex; align-items: center; justify-content: center;
  z-index: 100; padding: 1rem; backdrop-filter: blur(4px);
}

.modal {
  background: var(--read-surface, #221b14);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.3));
  border-radius: 12px;
  max-width: 540px; width: 100%;
  display: flex; flex-direction: column;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.6);
}

.modal-header {
  display: flex; align-items: center;
  padding: 1rem 1.5rem;
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.2));
}

.modal-header h2 { margin: 0; flex: 1; font-size: 1.1rem; color: var(--read-heading, #f3e6c8); }

.close-btn {
  background: transparent; border: none;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.6)); font-size: 1.8rem;
  cursor: pointer; width: 30px; line-height: 1; padding: 0;
}

.close-btn:hover { color: var(--read-heading, #f3e6c8); }

.modal-body { padding: 1.2rem 1.5rem; }

.book-name {
  font-size: 0.95rem;
  margin: 0 0 1rem;
  color: var(--read-heading, #f3e6c8);
  padding-bottom: 0.6rem;
  border-bottom: 1px solid var(--read-border, rgba(201, 161, 74, 0.16));
}

.page-count {
  color: var(--read-text-dim, rgba(233, 220, 198, 0.65));
  font-weight: normal;
  margin-left: 0.4rem;
}

.form-row { margin-bottom: 0.85rem; }
.form-row-2 {
  display: grid; grid-template-columns: 1fr 1fr; gap: 0.75rem;
}

.form-row label {
  display: flex; flex-direction: column;
  font-size: 0.82rem; color: var(--read-han, #d9b977);
  font-weight: 500; gap: 0.3rem;
}

.form-row input, .form-row select {
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.24));
  border-radius: 6px;
  color: var(--read-text, #e9dcc6);
  padding: 0.5rem 0.7rem;
  font-size: 0.9rem;
}

.estimate-box {
  background: var(--read-cite-bg, rgba(201, 161, 74, 0.1));
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.3));
  border-radius: 8px;
  padding: 0.7rem 1rem;
  margin: 1rem 0 0.6rem;
  color: var(--read-text, #e9dcc6);
  font-size: 0.88rem;
}

.estimate-time {
  margin-top: 0.4rem;
  padding-top: 0.4rem;
  border-top: 1px solid var(--read-border, rgba(201, 161, 74, 0.18));
  font-size: 0.92rem;
}

.estimate-time strong {
  color: var(--accent-gold, #e8c95a);
  font-size: 1.04rem;
}

.estimate-savings {
  color: var(--read-text-dim, rgba(233, 220, 198, 0.65));
  font-size: 0.82rem;
  margin-left: 0.3rem;
}

.estimate-note {
  font-size: 0.76rem;
  color: var(--read-text-faint, rgba(233, 220, 198, 0.5));
  margin-top: 0.25rem;
  font-style: italic;
}

.workers-help {
  font-weight: normal;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.65));
  font-size: 0.78rem;
  margin-left: 0.4rem;
}

.workers-pills {
  display: flex;
  gap: 0.4rem;
  margin-top: 0.3rem;
}

.worker-pill {
  flex: 1;
  padding: 0.55rem 0;
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.22));
  color: var(--read-text, #e9dcc6);
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.95rem;
  cursor: pointer;
  transition: background-color 0.15s ease, border-color 0.15s ease, color 0.15s ease, box-shadow 0.15s ease;
}

.worker-pill:hover {
  background: var(--read-cite-bg);
}

.worker-pill.active {
  background: var(--read-btn-grad);
  color: var(--read-btn-fg);
  border-color: transparent;
  box-shadow: 0 2px 8px rgba(201, 161, 74, 0.35);
}

.hint {
  font-size: 0.78rem;
  color: var(--read-text-dim, rgba(233, 220, 198, 0.65));
  margin: 0;
  line-height: 1.55;
}

.hint strong {
  color: var(--read-han, #d9b977);
  font-weight: 600;
}

.error-msg {
  color: var(--read-vermilion-text);
  background: var(--read-vermilion-soft);
  border-radius: 6px;
  padding: 0.6rem 0.9rem;
  margin-top: 1rem;
  font-size: 0.88rem;
}

.modal-footer {
  display: flex; gap: 0.6rem;
  padding: 1rem 1.5rem;
  border-top: 1px solid var(--read-border, rgba(201, 161, 74, 0.2));
  background: var(--read-overlay-subtle);
  justify-content: flex-end;
}

.btn-primary {
  padding: 0.55rem 1.2rem;
  background: var(--read-btn-grad);
  color: var(--read-btn-fg); border: none;
  border-radius: 8px; font-weight: 700; font-size: 0.88rem;
  cursor: pointer;
}

.btn-primary:disabled { opacity: 0.5; cursor: not-allowed; }

.btn-secondary {
  padding: 0.55rem 1rem;
  background: var(--read-overlay-subtle);
  color: var(--read-text, #e9dcc6);
  border: 1px solid var(--read-border, rgba(201, 161, 74, 0.28));
  border-radius: 8px; font-size: 0.86rem;
  cursor: pointer;
}

.btn-secondary:hover:not(:disabled) {
  background: var(--read-overlay-hover);
}
</style>
