<script setup>
/**
 * Floating reading-comfort control: text size A− / A+, reading theme,
 * line spacing, and optional focus mode (hide chrome while reading).
 */
import { onBeforeUnmount, onMounted, ref } from "vue";
import { useReadingPrefs } from "../composables/useReadingPrefs.js";

const props = defineProps({
  inline: { type: Boolean, default: false },
});

const {
  theme, setTheme, incScale, decScale, resetScale, scalePct,
  leading, setLeading, LEADINGS, leadingLabel,
  focus, toggleFocus,
} = useReadingPrefs();

const instanceId = `rc-${Math.random().toString(36).slice(2, 9)}`;
const open = ref(false);
const rootRef = ref(null);

function toggleOpen() {
  if (open.value) { open.value = false; return; }
  window.dispatchEvent(new CustomEvent("yi:popover-open", { detail: instanceId }));
  open.value = true;
}
function onOtherPopover(e) {
  if (e?.detail !== instanceId && open.value) open.value = false;
}
function onDocPointer(e) {
  if (!open.value) return;
  if (rootRef.value && rootRef.value.contains(e.target)) return;
  open.value = false;
}
function onEsc(e) {
  if (e.key === "Escape") open.value = false;
}
onMounted(() => {
  window.addEventListener("yi:popover-open", onOtherPopover);
  document.addEventListener("pointerdown", onDocPointer, true);
  document.addEventListener("keydown", onEsc);
});
onBeforeUnmount(() => {
  window.removeEventListener("yi:popover-open", onOtherPopover);
  document.removeEventListener("pointerdown", onDocPointer, true);
  document.removeEventListener("keydown", onEsc);
});

const THEME_OPTS = [
  { id: "sepia", label: "Sơn mài hắc kim", swatch: "#1c1611", dot: "#e8be5a", ink: "#f0e6d5" },
  { id: "paper", label: "Tống bản giấy dó", swatch: "#f3ead6", dot: "#a62b1a", ink: "#2c2015" },
  { id: "dark", label: "Đài quan tượng đêm", swatch: "#162026", dot: "#6da89a", ink: "#e7ebe8" },
];

const LEADING_OPTS = [
  { id: "normal", label: "Gọn", hint: "1.78" },
  { id: "relaxed", label: "Vừa", hint: "1.92" },
  { id: "loose", label: "Rộng", hint: "2.08" },
];
</script>

<template>
  <div class="rc-root" :class="{ 'rc-inline': inline }" ref="rootRef">
    <button
      class="rc-fab"
      :class="{ active: open || focus }"
      :title="'Cỡ chữ & cảnh đọc'"
      @click="toggleOpen"
      aria-label="Cỡ chữ và nền đọc"
      :aria-expanded="open"
    >
      <span class="rc-fab-a">A</span>
    </button>

    <div v-if="open" class="rc-panel">
      <div class="rc-row">
        <span class="rc-cap">Cỡ chữ</span>
        <div class="rc-size">
          <button class="rc-btn" @click="decScale()" title="Nhỏ hơn">A−</button>
          <button class="rc-val" @click="resetScale()" title="Về 100%">{{ scalePct() }}%</button>
          <button class="rc-btn rc-btn-lg" @click="incScale()" title="Lớn hơn">A+</button>
        </div>
      </div>

      <div class="rc-row">
        <span class="rc-cap">Khoảng dòng · {{ leadingLabel() }}</span>
        <div class="rc-leading">
          <button
            v-for="l in LEADING_OPTS"
            :key="l.id"
            class="rc-lead-btn"
            :class="{ active: leading === l.id }"
            @click="setLeading(l.id)"
            :title="`Giãn dòng ${l.hint}`"
          >
            {{ l.label }}
          </button>
        </div>
      </div>

      <div class="rc-row rc-themes">
        <span class="rc-cap">Nền đọc</span>
        <div class="rc-theme-list">
          <button
            v-for="t in THEME_OPTS"
            :key="t.id"
            class="rc-theme"
            :class="{ active: theme === t.id }"
            :style="{ background: t.swatch, color: t.ink }"
            @click="setTheme(t.id)"
            :title="t.label"
          >
            <span class="rc-theme-dot" :style="{ background: t.dot }"></span>
            <span class="rc-theme-lbl">{{ t.label }}</span>
          </button>
        </div>
      </div>

      <div class="rc-row rc-focus">
        <button
          type="button"
          class="rc-focus-btn"
          :class="{ on: focus }"
          @click="toggleFocus()"
        >
          <span class="rc-focus-icon">{{ focus ? "◉" : "○" }}</span>
          <span>
            <b>Đọc tập trung</b>
            <small>Ẩn công cụ phụ cho dễ đọc</small>
          </span>
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.rc-root {
  position: fixed;
  left: 18px;   /* bên phải là nút Hermes: để chung một góc thì hai nút đè nhau */
  bottom: 18px;
  z-index: 1200;
  font-family: var(--font-sans);
}
.rc-fab {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid var(--read-rule);
  background: var(--read-surface);
  color: var(--read-heading);
  cursor: pointer;
  box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35);
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform 0.12s, border-color 0.15s, background-color 0.15s;
}
.rc-fab:hover { transform: translateY(-1px); border-color: var(--read-btn-bg); }
.rc-fab.active {
  border-color: var(--read-rule);
  box-shadow: 0 0 0 2px var(--read-cite-bg);
}
.rc-fab-a { font-size: 19px; font-weight: 700; line-height: 1; }
.rc-fab-a::after { content: "+"; font-size: 11px; vertical-align: super; opacity: 0.8; }

.rc-panel {
  position: absolute;
  left: 0;
  bottom: 54px;
  width: 260px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 10px;
  padding: 12px;
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.42);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.rc-row { display: flex; flex-direction: column; gap: 7px; }
.rc-cap {
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-text-dim);
}
.rc-size { display: flex; align-items: center; gap: 6px; }
.rc-leading { display: flex; gap: 5px; }
.rc-lead-btn {
  flex: 1;
  min-height: 44px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
}
.rc-lead-btn.active {
  border-color: var(--read-rule);
  color: var(--read-heading);
  background: var(--read-cite-bg);
}
.rc-btn {
  flex: 1;
  min-width: 44px;
  min-height: 44px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  cursor: pointer;
  font-size: 14px;
}
.rc-btn-lg { font-size: 17px; }
.rc-btn:hover { border-color: var(--read-rule); }
.rc-val {
  min-width: 54px;
  min-height: 44px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text-dim);
  cursor: pointer;
  font-size: 12.5px;
}
.rc-theme-list { display: flex; flex-direction: column; gap: 6px; }
.rc-theme {
  display: flex;
  align-items: center;
  gap: 9px;
  min-height: 44px;
  padding: 8px 10px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  cursor: pointer;
  transition: border-color 150ms var(--ease-out-quart);
}
.rc-theme:hover { border-color: var(--read-border-strong); }
.rc-theme.active { border-color: var(--read-han); border-width: 1.5px; }
.rc-theme-dot { width: 12px; height: 12px; border-radius: 50%; flex: none; box-shadow: 0 0 0 1px rgba(120, 85, 40, 0.35); }
.rc-theme-lbl { font-size: 0.875rem; font-weight: 600; color: inherit; }

.rc-focus-btn {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  width: 100%;
  padding: 10px 11px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  cursor: pointer;
  text-align: left;
}
.rc-focus-btn.on {
  border-color: var(--read-rule);
  background: var(--read-cite-bg);
  color: var(--read-heading);
}
.rc-focus-icon { font-size: 16px; line-height: 1.2; color: var(--read-rule); }
.rc-focus-btn b { display: block; font-size: 0.875rem; margin-bottom: 2px; color: var(--read-heading); }
.rc-focus-btn small { display: block; font-size: 0.78rem; color: var(--read-text-dim); line-height: 1.35; }

@media (max-width: 560px) {
  .rc-root {
    left: calc(14px + env(safe-area-inset-left, 0px));
    right: auto;
    bottom: calc(14px + env(safe-area-inset-bottom, 0px));
  }
  .rc-fab {
    width: 48px;
    height: 48px;
  }
  .rc-panel {
    left: 0;
    right: auto;
    width: min(280px, calc(100vw - 28px));
    bottom: 56px;
    max-height: min(70vh, calc(100vh - 90px));
    overflow-y: auto;
    -webkit-overflow-scrolling: touch;
  }
}

/* Điện thoại: nút nổi che mất chữ và nút bấm, nên đặt ở góc trên của đầu trang. */
@media (max-width: 720px) {
  .rc-root:not(.rc-inline) { position: absolute; left: auto; right: 26px; top: 24px; bottom: auto; }
  .rc-root:not(.rc-inline) .rc-panel { left: auto; right: 0; top: 54px; bottom: auto; }
}

/* Chế độ nội tuyến trên thanh đầu trang — không che khuất chữ hay nút bấm. */
.rc-root.rc-inline {
  position: relative;
  left: auto;
  right: auto;
  top: auto;
  bottom: auto;
  z-index: 900;
  display: inline-flex;
  align-items: center;
}
.rc-root.rc-inline .rc-fab {
  width: 44px;
  height: 44px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  box-shadow: none;
}
.rc-root.rc-inline .rc-fab-a { font-size: 15px; }
.rc-root.rc-inline .rc-fab-a::after { font-size: 9px; }
.rc-root.rc-inline .rc-panel {
  left: auto;
  right: 0;
  top: calc(100% + 8px);
  bottom: auto;
  width: min(268px, calc(100vw - 24px));
  max-height: calc(100vh - 78px);
  overflow-y: auto;
  -webkit-overflow-scrolling: touch;
  z-index: 1400;
}
@media (max-width: 640px) {
  .rc-root.rc-inline .rc-panel {
    position: fixed;
    top: 62px;
    left: auto;
    right: 12px;
    bottom: auto;
    width: min(268px, calc(100vw - 24px));
  }
}
</style>
