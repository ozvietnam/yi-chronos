<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick } from "vue";
import SchoolIcon from "./SchoolIcon.vue";
import { ChevronDown } from "lucide-vue-next";

const props = defineProps({
  group: { type: Object, required: true }, // { label, tabs: [{id, icon, label, desc?}] }
  active: { type: String, default: "" }
});
const emit = defineEmits(["select"]);

const instanceId = `nav-dd-${Math.random().toString(36).slice(2, 9)}`;
const open = ref(false);
const root = ref(null);     // .nav-dd (chứa nút trigger, ở nguyên vị trí)
const menuRef = ref(null);  // menu đã teleport ra <body>
const isTwoCol = ref(false);
const menuStyle = ref({});

// tab đang active có nằm trong nhóm này không → hiện tên tab đó trên nút
const activeTab = computed(() => props.group.tabs.find((t) => t.id === props.active) || null);

// Đặt menu (position:fixed) ngay dưới nút — tính từ rect nút vì menu đã ở body.
function position() {
  const trg = root.value && root.value.querySelector(".nav-dd-trigger");
  if (!trg) return;
  const r = trg.getBoundingClientRect();
  const gap = 6, margin = 10;
  const isMobile = window.innerWidth <= 560;
  const twoCol = !isMobile && props.group.tabs.length >= 12;
  isTwoCol.value = twoCol;
  const menuWidth = isMobile ? Math.min(window.innerWidth - 16, 320) : twoCol ? 448 : 228;
  const spaceBelow = window.innerHeight - r.bottom - margin;
  const spaceAbove = r.top - margin;
  const left = isMobile
    ? `${Math.max(8, Math.round((window.innerWidth - menuWidth) / 2))}px`
    : `${Math.max(8, Math.min(Math.round(r.left), window.innerWidth - menuWidth - 8))}px`;
  const flipUp = spaceBelow < 220 && spaceAbove > spaceBelow;
  const space = Math.max(150, Math.round(flipUp ? spaceAbove : spaceBelow));
  const width = `${menuWidth}px`;
  menuStyle.value = flipUp
    ? { left, bottom: `${Math.round(window.innerHeight - r.top + gap)}px`, maxHeight: `${space}px`, width, transformOrigin: "bottom left" }
    : { left, top: `${Math.round(r.bottom + gap)}px`, maxHeight: `${space}px`, width, transformOrigin: "top left" };
}

async function toggle() {
  if (open.value) {
    open.value = false;
    return;
  }
  window.dispatchEvent(new CustomEvent("yi:popover-open", { detail: instanceId }));
  isTwoCol.value = props.group.tabs.length >= 12 && window.innerWidth > 560;
  open.value = true;
  await nextTick();
  position();
}
function select(id) {
  emit("select", id);
  open.value = false;
}
function close() {
  open.value = false;
}

// Đóng độc quyền: mọi menu xổ hoặc bảng tài khoản khác vừa mở → menu này tự đóng ngay
function onOtherPopoverOpen(e) {
  if (e?.detail !== instanceId && open.value) open.value = false;
}

// Bắt ở pha capture để kể cả phần tử con chặn nổi bọt thì bấm ngoài vẫn đóng sạch
function onDocPointerDown(e) {
  if (!open.value) return;
  if (root.value && root.value.contains(e.target)) return;
  if (menuRef.value && menuRef.value.contains(e.target)) return;
  open.value = false;
}
// Vuốt TRONG menu là để tìm mục ở dưới, không phải để đóng (menu dài hơn màn hình điện thoại).
function onScroll(e) {
  if (!open.value || (e.target instanceof Node && menuRef.value?.contains(e.target))) return;
  const r = root.value?.getBoundingClientRect();
  if (!r || r.bottom < 0 || r.top > window.innerHeight) close();
  else position();
}
function onEsc(e) {
  if (e.key === "Escape") open.value = false;
}

onMounted(() => {
  window.addEventListener("yi:popover-open", onOtherPopoverOpen);
  document.addEventListener("pointerdown", onDocPointerDown, true);
  document.addEventListener("keydown", onEsc);
  window.addEventListener("scroll", onScroll, true);
  window.addEventListener("resize", close);
});
onBeforeUnmount(() => {
  window.removeEventListener("yi:popover-open", onOtherPopoverOpen);
  document.removeEventListener("pointerdown", onDocPointerDown, true);
  document.removeEventListener("keydown", onEsc);
  window.removeEventListener("scroll", onScroll, true);
  window.removeEventListener("resize", close);
});
</script>

<template>
  <div class="nav-dd" ref="root">
    <button
      type="button"
      class="nav-dd-trigger"
      :class="{ active: !!activeTab, open }"
      @click="toggle"
      :aria-expanded="open"
      aria-haspopup="menu"
      :title="group.label"
    >
      <SchoolIcon v-if="activeTab" :name="activeTab.icon" :size="15" />
      <span class="nav-dd-text">{{ activeTab ? activeTab.label : group.label }}</span>
      <ChevronDown :size="14" class="nav-dd-caret" :class="{ flip: open }" />
    </button>

    <!-- Teleport ra body: thoát stacking context của .main-tabs,
         menu ăn trực tiếp biến --read-* ở :root / [data-reading] trên cả 3 cảnh đọc. -->
    <Teleport to="body">
      <div
        v-show="open"
        ref="menuRef"
        class="nav-dd-menu"
        :class="{ 'is-two-col': isTwoCol }"
        :style="menuStyle"
        role="menu"
        :aria-label="group.label"
      >
        <div class="nav-dd-grouplabel">{{ group.label }}</div>
        <button
          v-for="t in group.tabs"
          :key="t.id"
          type="button"
          class="nav-dd-item"
          :class="{ active: t.id === active, 'has-desc': !!t.desc }"
          @click="select(t.id)"
          role="menuitem"
        >
          <SchoolIcon :name="t.icon" :size="15" class="nav-dd-icon" />
          <span class="nav-dd-body">
            <span class="nav-dd-item-label">{{ t.label }}</span>
            <span v-if="t.desc" class="nav-dd-desc">{{ t.desc }}</span>
          </span>
        </button>
      </div>
    </Teleport>
  </div>
</template>

<style scoped>
.nav-dd { position: relative; display: inline-flex; }
.nav-dd-text {
  max-width: 148px;
  overflow: hidden;
  text-overflow: ellipsis;
}

.nav-dd-trigger {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  border: 1px solid transparent;
  border-radius: 6px 6px 0 0;
  padding: 9px 12px 11px;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-dim);
  background: transparent;
  cursor: pointer;
  transition: background-color 150ms var(--ease-out-quart), color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart);
  white-space: nowrap;
}
.nav-dd-trigger:hover { background: var(--read-cite-bg); color: var(--read-heading); }
.nav-dd-trigger.active {
  background: linear-gradient(180deg, transparent 0%, var(--read-cite-bg) 100%);
  color: var(--read-heading);
  font-weight: 700;
  box-shadow: inset 0 -2.5px 0 var(--read-han);
}
.nav-dd-trigger.open {
  background: var(--read-cite-bg);
  color: var(--read-heading);
}
.nav-dd-caret { opacity: 0.7; transition: transform 160ms var(--ease-out-quart); flex: 0 0 auto; }
.nav-dd-caret.flip { transform: rotate(180deg); }

/* Thẻ Mộc Giản / Điển Tịch: nền đặc rõ nét, không blur nhòe, viền kép nhẹ, chỉ đầu quyển */
.nav-dd-menu {
  position: fixed;
  z-index: 950;
  min-width: 210px;
  max-height: min(72vh, 540px);
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 8px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  border-top: 2px solid var(--read-rule);
  background: var(--read-surface-elevated);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
  animation: navDdIn 150ms var(--ease-out-quart);
}
@keyframes navDdIn {
  from { opacity: 0; transform: translateY(-4px) scale(0.98); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}
.nav-dd-menu.is-two-col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  column-gap: 4px;
  row-gap: 2px;
}
.nav-dd-menu.is-two-col .nav-dd-grouplabel {
  grid-column: 1 / -1;
}
.nav-dd-menu.is-two-col .nav-dd-item {
  min-width: 0;
  white-space: normal;
  line-height: 1.3;
}
.nav-dd-grouplabel {
  font-family: var(--font-display);
  font-size: 0.8125rem;
  font-weight: 700;
  color: var(--read-han);
  padding: 4px 10px 7px;
  margin-bottom: 3px;
  border-bottom: 1px solid var(--read-border);
  user-select: none;
}
.nav-dd-item {
  display: flex;
  align-items: center;
  gap: 10px;
  width: 100%;
  text-align: left;
  border: 1px solid transparent;
  border-radius: 5px;
  padding: 8px 10px;
  font-size: 0.875rem;
  font-weight: 500;
  color: var(--read-text-soft);
  background: transparent;
  cursor: pointer;
  transition: background-color 140ms var(--ease-out-quart), color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart);
  white-space: nowrap;
}
.nav-dd-item:hover {
  background: var(--read-overlay-hover);
  color: var(--read-heading);
}
.nav-dd-item:hover .nav-dd-desc,
.nav-dd-item.active .nav-dd-desc {
  color: var(--read-text-soft);
}
.nav-dd-item.has-desc {
  align-items: flex-start;
  white-space: normal;
}
.nav-dd-icon {
  flex: 0 0 auto;
}
.nav-dd-item.has-desc .nav-dd-icon {
  margin-top: 2px;
}
.nav-dd-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
  overflow-wrap: break-word;
}
.nav-dd-item-label {
  line-height: 1.25;
}
.nav-dd-desc {
  font-size: 0.72rem;
  font-weight: 400;
  line-height: 1.3;
  color: var(--read-text-dim);
  white-space: normal;
}
.nav-dd-item.active {
  background: var(--read-cite-bg);
  color: var(--read-heading);
  font-weight: 700;
  border-color: var(--read-border-strong);
  box-shadow: inset 3px 0 0 var(--read-vermilion);
}

@media (max-width: 560px) {
  .nav-dd-trigger {
    min-height: 44px;
    padding: 8px 12px;
    font-size: 0.84rem;
  }
  .nav-dd-text {
    max-width: 9.5rem;
    overflow: hidden;
    text-overflow: ellipsis;
  }
  .nav-dd-menu {
    min-width: 0;
    border-radius: 10px;
    -webkit-overflow-scrolling: touch;
  }
  .nav-dd-menu.is-two-col {
    display: flex;
    flex-direction: column;
  }
  .nav-dd-item {
    min-height: 44px;
    padding: 10px 12px;
    white-space: normal;
    line-height: 1.35;
  }
}

@media (prefers-reduced-motion: reduce) {
  .nav-dd-menu { animation: none; }
  .nav-dd-trigger, .nav-dd-caret, .nav-dd-item { transition: none; }
}
</style>
