<script setup>
/**
 * LaBanNguoiMoi — La Bàn Người Mới với 4 nhu cầu đời thường (ADR-0059).
 * Luồng đọc chuẩn: Hiểu ngay → Nguyên lý → Mở trang sách gốc.
 * Chỉ dùng biến màu hệ --read-* (Giấy dó / Sơn Mài / Đài Đêm), 0 tím AI.
 */
import { computed, ref } from "vue";
import { BookOpen, Calendar, ChevronDown, ChevronUp, Compass, HelpCircle } from "lucide-vue-next";

const STORAGE_KEY = "yi_la_ban_collapsed";

const props = defineProps({
  activeTab: { type: String, default: "trang-chu" },
  currentYear: { type: Number, default: 0 },
});

const emit = defineEmits(["select"]);

function readInitialCollapsed() {
  try {
    return window.localStorage.getItem(STORAGE_KEY) === "1";
  } catch {
    return false;
  }
}

const collapsed = ref(readInitialCollapsed());

const targetYear = computed(() => {
  const fromProp = Number(props.currentYear);
  if (Number.isFinite(fromProp) && fromProp >= 2027) return Math.trunc(fromProp);
  return Math.max(2027, new Date().getFullYear());
});

const needs = computed(() => [
  {
    id: "hieu-ban-than",
    label: "Hiểu bản thân",
    desc: "Nhìn rõ điểm mạnh và nếp sống",
    tab: "hoi-tu",
    icon: Compass,
  },
  {
    id: "xem-nam-2027",
    label: `Xem năm ${targetYear.value}`,
    desc: "Soi từng tháng và việc nên làm",
    tab: "tu-vi",
    icon: Calendar,
  },
  {
    id: "go-roi-mot-viec",
    label: "Gỡ rối một việc",
    desc: "Gieo quẻ nhanh khi đang băn khoăn",
    tab: "maihoa",
    icon: HelpCircle,
  },
  {
    id: "doi-chieu-sach-goc",
    label: "Đối chiếu sách gốc",
    desc: "Mở nguyên trang sách cổ đã dịch",
    tab: "library",
    libSubTab: "sach",
    openBookSource: true,
    icon: BookOpen,
  },
]);

function toggleCollapse() {
  collapsed.value = !collapsed.value;
  try {
    if (collapsed.value) window.localStorage.setItem(STORAGE_KEY, "1");
    else window.localStorage.removeItem(STORAGE_KEY);
  } catch {
    // Bỏ qua nếu trình duyệt chặn lưu cục bộ.
  }
}

function onChoose(item) {
  let handledByModal = false;
  if (item.openBookSource && typeof window !== "undefined") {
    const ev = new CustomEvent("yi:open-book-source", {
      cancelable: true,
      detail: {
        source: "la-ban-nguoi-moi",
        mode: "library",
        libSubTab: item.libSubTab || "sach",
      },
    });
    const notCanceled = window.dispatchEvent(ev);
    handledByModal = !notCanceled || Boolean(ev.detail?.handledByModal);
  }
  emit("select", {
    id: item.id,
    tab: item.tab,
    ...(item.libSubTab ? { libSubTab: item.libSubTab } : {}),
    ...(handledByModal ? { handledByModal: true } : {}),
  });
}
</script>

<template>
  <section
    class="lbnm"
    :class="{ 'is-collapsed': collapsed }"
    aria-labelledby="lbnm-heading"
  >
    <div class="lbnm-head">
      <div class="lbnm-title-wrap">
        <span class="lbnm-badge" aria-hidden="true">
          <Compass :size="15" />
        </span>
        <div class="lbnm-title-text">
          <h2 id="lbnm-heading" class="lbnm-title">Bạn đang cần xem gì?</h2>
          <p v-show="!collapsed" class="lbnm-flow">Hiểu ngay → Nguyên lý → Mở trang sách gốc</p>
        </div>
      </div>

      <button
        type="button"
        class="lbnm-toggle"
        :aria-expanded="String(!collapsed)"
        aria-controls="lbnm-grid"
        @click="toggleCollapse"
      >
        <span>{{ collapsed ? "Mở gợi ý" : "Thu gọn" }}</span>
        <ChevronDown v-if="collapsed" :size="16" aria-hidden="true" />
        <ChevronUp v-else :size="16" aria-hidden="true" />
      </button>
    </div>

    <div
      id="lbnm-grid"
      v-show="!collapsed"
      class="lbnm-grid"
      role="group"
      aria-label="Bốn nhu cầu xem nhanh"
    >
      <button
        v-for="item in needs"
        :key="item.id"
        type="button"
        class="lbnm-card"
        :class="{ active: activeTab === item.tab && !item.openBookSource }"
        :data-need-id="item.id"
        @click="onChoose(item)"
      >
        <span class="lbnm-card-icon" aria-hidden="true">
          <component :is="item.icon" :size="18" />
        </span>
        <span class="lbnm-card-body">
          <span class="lbnm-card-title">{{ item.label }}</span>
          <span class="lbnm-card-desc">{{ item.desc }}</span>
        </span>
      </button>
    </div>
  </section>
</template>

<style scoped>
.lbnm {
  box-sizing: border-box;
  width: 100%;
  margin: 0 0 12px;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-surface);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
}

.lbnm.is-collapsed {
  padding: 6px 12px;
}

.lbnm-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.lbnm-title-wrap {
  display: flex;
  align-items: center;
  gap: 9px;
  min-width: 0;
}

.lbnm-badge {
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  width: 28px;
  height: 28px;
  border-radius: 6px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-han);
}

.lbnm-title-text {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  column-gap: 10px;
  row-gap: 2px;
  min-width: 0;
}

.lbnm-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 0.96rem;
  font-weight: 700;
  line-height: 1.3;
  color: var(--read-heading);
}

.lbnm-flow {
  margin: 0;
  font-size: 0.78rem;
  line-height: 1.3;
  color: var(--read-text-dim);
}

.lbnm-toggle {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  min-height: 44px;
  min-width: 44px;
  padding: 0 10px;
  border-radius: 6px;
  border: 1px solid var(--read-border);
  background: transparent;
  color: var(--read-text-soft);
  font-size: 0.82rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background-color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart), color 150ms var(--ease-out-quart);
}

.lbnm-toggle:hover {
  background: var(--read-overlay-hover);
  border-color: var(--read-border-strong);
  color: var(--read-heading);
}

.lbnm-toggle:focus-visible,
.lbnm-card:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}

.lbnm-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
  margin-top: 8px;
}

.lbnm-card {
  box-sizing: border-box;
  display: flex;
  align-items: flex-start;
  gap: 9px;
  width: 100%;
  min-width: 0;
  min-height: 56px;
  padding: 9px 10px;
  text-align: left;
  border-radius: 7px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text);
  cursor: pointer;
  transition: background-color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart);
}

.lbnm-card:hover {
  background: var(--read-surface-elevated);
  border-color: var(--read-border-strong);
}

.lbnm-card.active {
  background: var(--read-cite-bg);
  border-color: var(--read-border-strong);
  box-shadow: inset 3px 0 0 var(--read-han);
}

.lbnm-card-icon {
  display: grid;
  place-items: center;
  flex: 0 0 auto;
  width: 30px;
  height: 30px;
  border-radius: 6px;
  background: var(--read-cite-bg);
  color: var(--read-han);
}

.lbnm-card-body {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
  overflow-wrap: break-word;
}

.lbnm-card-title {
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1.28;
  color: var(--read-heading);
}

.lbnm-card-desc {
  font-size: 0.76rem;
  font-weight: 400;
  line-height: 1.32;
  color: var(--read-text-dim);
}

@media (max-width: 959px) {
  .lbnm-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .lbnm {
    padding: 8px 10px;
  }
  .lbnm-head {
    gap: 6px;
  }
  .lbnm-title {
    font-size: 0.9rem;
  }
  .lbnm-flow {
    font-size: 0.74rem;
  }
  .lbnm-toggle {
    padding: 0 8px;
    font-size: 0.78rem;
  }
  .lbnm-grid {
    gap: 7px;
  }
  .lbnm-card {
    flex-direction: column;
    gap: 5px;
    padding: 8px 9px;
    min-height: 68px;
  }
  .lbnm-card-icon {
    width: 26px;
    height: 26px;
  }
  .lbnm-card-title {
    font-size: 0.84rem;
  }
  .lbnm-card-desc {
    font-size: 0.74rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .lbnm-toggle,
  .lbnm-card {
    transition: none;
  }
}
</style>
