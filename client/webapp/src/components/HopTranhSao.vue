<script setup>
/**
 * Hộp Ngắm Tranh Lớn (Lightbox) — trưng bày nguyên tấm họa đồ sao nét cao
 * kèm hai mặt Khi sáng / Khi lệch để tự soi theo Iron Rule #4.
 */
import { onBeforeUnmount, watch } from "vue";
import { X } from "lucide-vue-next";

const props = defineProps({
  tranh: { type: Object, default: null },
  comfort: { type: Boolean, default: false },
});
const emit = defineEmits(["close"]);

function nhanCung(raw) {
  const s = String(raw ?? "").normalize("NFC").trim();
  if (!s) return "Họa đồ tinh bàn";
  if (s === "Mệnh") return "Gốc bản thân";
  if (/^(nô\s+bộc|cộng\s+sự)$/i.test(s)) return "Cộng sự";
  return `Góc ${s.replace(/nô\s+bộc/gi, "Cộng sự")}`;
}

function fallbackImg(e) {
  if (!props.tranh?.image) return;
  const target = new URL(props.tranh.image, window.location.origin).href;
  if (e.target.currentSrc !== target && e.target.src !== target) {
    e.target.src = props.tranh.image;
  }
}

function onKey(e) {
  if (e.key === "Escape") emit("close");
}

watch(
  () => props.tranh,
  (val) => {
    if (val) window.addEventListener("keydown", onKey);
    else window.removeEventListener("keydown", onKey);
  },
  { immediate: true }
);

onBeforeUnmount(() => {
  window.removeEventListener("keydown", onKey);
});
</script>

<template>
  <Teleport to="body">
    <div
      v-if="tranh"
      class="hts-backdrop"
      :class="{ 'hts-comfort': comfort }"
      role="dialog"
      aria-modal="true"
      :aria-label="`Họa đồ ${tranh.ten}`"
      @click.self="emit('close')"
    >
      <div class="hts-dialog">
        <button type="button" class="hts-close" aria-label="Đóng hộp tranh" @click="emit('close')">
          <X :size="18" />
        </button>

        <div class="hts-grid">
          <figure class="hts-figure yi-art-mat">
            <img
              :src="tranh.fullImage || tranh.image"
              :alt="`Họa đồ ${tranh.ten}`"
              loading="eager"
              decoding="async"
              @error="fallbackImg"
            />
          </figure>

          <div class="hts-body">
            <p class="hts-eyebrow">
              <span class="hts-dot" aria-hidden="true"></span>
              <span>{{ nhanCung(tranh.cungTen) }}</span>
              <span v-if="tranh.muonSao" class="hts-tag">Mượn sao cung đối diện</span>
            </p>
            <h3 class="hts-title">{{ tranh.ten }}</h3>
            <p class="hts-sub">{{ tranh.danhHieu }}</p>

            <div class="hts-dual">
              <section class="hts-card hts-light">
                <h4>Mặt thuận · Điểm mạnh dễ phát huy</h4>
                <p>{{ tranh.khiSang }}</p>
              </section>

              <section class="hts-card hts-shadow">
                <h4>Mặt cần giữ · Chỗ dễ quá đà</h4>
                <p>{{ tranh.khiLech }}</p>
              </section>
            </div>

            <p v-if="tranh.dsSao?.length" class="hts-stars">
              <b>Sao đứng trong cung:</b> {{ tranh.dsSao.join(" · ") }}
            </p>

            <p class="hts-guard">
              Sách cổ luôn ghi cả mặt thuận lẫn mặt dễ vướng của mỗi ngôi sao để người xem tự soi mình, không phán số phận cố định.
            </p>
          </div>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<style scoped>
@keyframes htsFadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
@keyframes htsPopIn {
  from { opacity: 0; transform: translateY(10px) scale(0.985); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.hts-backdrop {
  --btk-scale: 1;
  position: fixed;
  inset: 0;
  z-index: 2200;
  display: grid;
  place-items: center;
  padding: clamp(14px, 3vw, 28px);
  background: rgba(8, 6, 4, 0.82);
  overflow-y: auto;
  animation: htsFadeIn 180ms var(--ease-out-quart);
}
.hts-backdrop.hts-comfort {
  --btk-scale: 1.15;
}
.hts-dialog {
  position: relative;
  width: min(860px, 100%);
  max-height: 92vh;
  overflow-y: auto;
  padding: clamp(20px, 3.2vw, 32px);
  border-radius: 16px;
  border: 1px solid var(--read-border-strong);
  background:
    var(--read-chiaroscuro),
    linear-gradient(180deg, var(--read-surface-elevated) 0%, var(--read-surface) 100%);
  color: var(--read-text);
  box-shadow: 0 32px 80px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 246, 220, 0.12);
  animation: htsPopIn 220ms var(--ease-out-quart);
}
.hts-close {
  position: absolute;
  top: 14px;
  right: 14px;
  z-index: 2;
  width: 38px;
  height: 38px;
  display: grid;
  place-items: center;
  border-radius: 10px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-heading);
  cursor: pointer;
  transition: border-color 160ms var(--ease-out-quart), color 160ms var(--ease-out-quart);
}
.hts-close:hover {
  border-color: var(--read-han);
  color: var(--read-han);
}
.hts-grid {
  display: grid;
  grid-template-columns: minmax(230px, 300px) 1fr;
  gap: clamp(20px, 3vw, 32px);
  align-items: start;
}
.hts-figure {
  margin: 0;
  padding: 10px;
  border-radius: 12px;
  background: var(--read-art-mat);
  box-shadow: var(--read-art-frame-shadow);
}
.hts-figure img {
  display: block;
  width: 100%;
  aspect-ratio: 2 / 3;
  object-fit: cover;
  border-radius: 6px;
}
.hts-body {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding-right: 28px;
}
.hts-eyebrow {
  margin: 0;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  font-size: calc(0.82rem * var(--btk-scale, 1));
  font-weight: 700;
  letter-spacing: 0.04em;
  color: var(--read-han);
}
.hts-dot {
  width: 7px;
  height: 7px;
  border-radius: 1px;
  background: var(--read-vermilion);
}
.hts-tag {
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: calc(0.72rem * var(--btk-scale, 1));
  letter-spacing: 0.04em;
}
.hts-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.9rem, 3.2vw, 2.5rem);
  font-weight: 800;
  line-height: 1.08;
  color: var(--read-heading);
}
.hts-sub {
  margin: -4px 0 2px;
  font-size: calc(1rem * var(--btk-scale, 1));
  color: var(--read-text-soft);
  line-height: 1.5;
}
.hts-dual {
  display: grid;
  grid-template-columns: 1fr;
  gap: 12px;
  margin-top: 4px;
}
.hts-card {
  padding: 14px 16px;
  border-radius: 10px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.hts-light {
  border-left: 3px solid var(--read-han);
  background: var(--read-cite-bg);
}
.hts-shadow {
  border-left: 3px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
}
.hts-card h4 {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: calc(0.96rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-heading);
}
.hts-card p {
  margin: 0;
  font-size: calc(0.94rem * var(--btk-scale, 1));
  line-height: 1.58;
  color: var(--read-text-soft);
}
.hts-stars {
  margin: 2px 0 0;
  font-size: calc(0.88rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
  line-height: 1.5;
}
.hts-stars b {
  color: var(--read-heading);
}
.hts-guard {
  margin: 4px 0 0;
  padding-top: 12px;
  border-top: 1px solid var(--read-border);
  font-size: calc(0.85rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
  line-height: 1.5;
}
@media (max-width: 720px) {
  .hts-grid {
    grid-template-columns: 1fr;
  }
  .hts-figure {
    max-width: 220px;
    margin-inline: auto;
  }
  .hts-body {
    padding-right: 0;
  }
}
@media (prefers-reduced-motion: reduce) {
  .hts-backdrop,
  .hts-dialog {
    animation: none;
  }
}
</style>
