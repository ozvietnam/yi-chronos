<script setup>
/**
 * AdminWorkspace — Trung tâm Quản trị thống nhất (CHỈ tài khoản chỉ định role === "owner").
 *
 * Gom toàn bộ 7 công cụ nội bộ + Khóa AI/Email + Thông số chẩn đoán ra khỏi thanh đọc sách
 * của người dùng thường, phân tách thành 3 nhóm rõ ràng:
 *   1. Vận hành & Người dùng (AdminPanel · Hội đồng chuyên gia)
 *   2. Hệ thống & Khóa kết nối (AI Providers · Email Resend · Chẩn đoán)
 *   3. Kho tri thức & Xuất bản (Kiểm định mệnh đề · Từ điển · Tàng thư Tổ sư · Dịch sách · Khảo cứu)
 */
import { computed, defineAsyncComponent, ref, watch } from "vue";
import {
  Activity,
  BookMarked,
  BookOpenText,
  ClipboardCheck,
  FlaskConical,
  KeyRound,
  LayoutDashboard,
  Shield,
  BookA,
  SlidersHorizontal,
} from "lucide-vue-next";
import { isOwner } from "../stores/authStore.js";

const AdminPanel = defineAsyncComponent(() => import("./AdminPanel.vue"));
const HermesAdminPanel = defineAsyncComponent(() => import("./HermesAdminPanel.vue"));
const SettingsPanel = defineAsyncComponent(() => import("./SettingsPanel.vue"));
const AtomVerifyPanel = defineAsyncComponent(() => import("./AtomVerifyPanel.vue"));
const LexiconPanel = defineAsyncComponent(() => import("./LexiconPanel.vue"));
const MasterView = defineAsyncComponent(() => import("./wiki/MasterView.vue"));
const LibraryView = defineAsyncComponent(() => import("./publishing/LibraryView.vue"));
const PublishingWorkspace = defineAsyncComponent(() => import("./publishing/PublishingWorkspace.vue"));
const ResearchPanel = defineAsyncComponent(() => import("./ResearchPanel.vue"));

const props = defineProps({
  initialSection: { type: String, default: "overview" },
  initialAdminSubTab: { type: String, default: "dashboard" },
  diagnosticsText: { type: String, default: "" },
});
const emit = defineEmits(["copy-diagnostics", "section-change"]);

const GROUPS = [
  {
    title: "Vận hành & Người dùng",
    items: [
      { id: "overview", label: "Người dùng & Tổng quan", icon: LayoutDashboard },
      { id: "hermes", label: "Điều phối Hội đồng", icon: Shield },
    ],
  },
  {
    title: "Hệ thống & Kết nối",
    items: [
      { id: "keys", label: "Khóa AI & Email", icon: KeyRound },
      { id: "diagnostics", label: "Thông số chẩn đoán", icon: SlidersHorizontal },
    ],
  },
  {
    title: "Kho tri thức & Xuất bản",
    items: [
      { id: "atoms", label: "Kiểm định mệnh đề", icon: ClipboardCheck },
      { id: "lexicon", label: "Từ điển thuật ngữ", icon: BookA },
      { id: "wiki", label: "Tàng thư Tổ sư", icon: BookOpenText },
      { id: "publishing", label: "Phục chế & Dịch sách", icon: BookMarked },
      { id: "research", label: "Khảo cứu chuyên sâu", icon: FlaskConical },
    ],
  },
];

const ALL_IDS = GROUPS.flatMap((g) => g.items.map((i) => i.id));
const activeSection = ref(ALL_IDS.includes(props.initialSection) ? props.initialSection : "overview");
const selectedBookId = ref(null);
const copiedNotice = ref("");

watch(
  () => props.initialSection,
  (val) => {
    if (val && ALL_IDS.includes(val)) activeSection.value = val;
  }
);

function selectSection(id) {
  activeSection.value = id;
  if (id !== "publishing") selectedBookId.value = null;
  emit("section-change", id);
}

function handleCopyDiag() {
  emit("copy-diagnostics");
  copiedNotice.value = "Đã gửi lệnh sao chép thông số chẩn đoán.";
  window.setTimeout(() => { copiedNotice.value = ""; }, 2600);
}

const currentMeta = computed(() => {
  for (const g of GROUPS) {
    const found = g.items.find((i) => i.id === activeSection.value);
    if (found) return { group: g.title, label: found.label };
  }
  return { group: GROUPS[0].title, label: GROUPS[0].items[0].label };
});
</script>

<template>
  <div v-if="!isOwner" class="aw-denied reading-surface" role="alert">
    <Shield :size="24" aria-hidden="true" />
    <h2>Khu vực dành riêng cho quản trị viên</h2>
    <p>Tài khoản hiện tại không nằm trong danh sách được chỉ định truy cập Trung tâm Quản trị.</p>
  </div>

  <div v-else class="aw-shell reading-surface" aria-label="Trung tâm Quản trị">
    <aside class="aw-sidebar" aria-label="Phân khu quản trị">
      <div class="aw-brand">
        <span class="aw-seal" aria-hidden="true">管</span>
        <div>
          <strong>Trung tâm Quản trị</strong>
          <small>Chỉ tài khoản chỉ định</small>
        </div>
      </div>

      <nav v-for="group in GROUPS" :key="group.title" class="aw-group" :aria-label="group.title">
        <p class="aw-group-title">{{ group.title }}</p>
        <button
          v-for="item in group.items"
          :key="item.id"
          type="button"
          class="aw-nav-btn"
          :class="{ active: activeSection === item.id }"
          :aria-current="activeSection === item.id ? 'page' : undefined"
          @click="selectSection(item.id)"
        >
          <component :is="item.icon" :size="15" aria-hidden="true" />
          <span>{{ item.label }}</span>
        </button>
      </nav>
    </aside>

    <div class="aw-main">
      <header class="aw-head">
        <div>
          <span class="aw-eyebrow">{{ currentMeta.group }}</span>
          <h2>{{ currentMeta.label }}</h2>
        </div>
        <button type="button" class="aw-diag-quick" @click="handleCopyDiag">
          <Activity :size="14" aria-hidden="true" />
          <span>Chép chẩn đoán</span>
        </button>
      </header>
      <p v-if="copiedNotice" class="aw-notice" role="status">{{ copiedNotice }}</p>

      <div class="aw-body">
        <AdminPanel
          v-if="activeSection === 'overview'"
          :initial-sub-tab="initialAdminSubTab"
        />
        <HermesAdminPanel v-else-if="activeSection === 'hermes'" />
        <SettingsPanel v-else-if="activeSection === 'keys'" mode="admin" />
        <section v-else-if="activeSection === 'diagnostics'" class="aw-diag-box">
          <h3>Thông số chẩn đoán hệ thống</h3>
          <p class="aw-muted">
            Sao chép phiên bản thuật toán, quy ước lá số và trạng thái dữ liệu thiên văn để kiểm tra kỹ thuật.
          </p>
          <pre v-if="diagnosticsText" class="aw-diag-pre">{{ diagnosticsText }}</pre>
          <button type="button" class="aw-btn-primary" @click="handleCopyDiag">
            <SlidersHorizontal :size="15" aria-hidden="true" />
            <span>Sao chép thông số chẩn đoán</span>
          </button>
        </section>
        <AtomVerifyPanel v-else-if="activeSection === 'atoms'" />
        <LexiconPanel v-else-if="activeSection === 'lexicon'" />
        <MasterView v-else-if="activeSection === 'wiki'" />
        <template v-else-if="activeSection === 'publishing'">
          <LibraryView
            v-if="!selectedBookId"
            @open-book="(id) => (selectedBookId = id)"
          />
          <PublishingWorkspace
            v-else
            :book-id="selectedBookId"
            @back="selectedBookId = null"
          />
        </template>
        <ResearchPanel v-else-if="activeSection === 'research'" />
      </div>
    </div>
  </div>
</template>

<style scoped>
.aw-denied {
  max-width: 560px;
  margin: 28px auto;
  padding: 28px 24px;
  text-align: center;
  border-radius: 12px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-text);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}
.aw-denied h2 { margin: 0; font-family: var(--font-display); color: var(--read-heading); }
.aw-denied p { margin: 0; color: var(--read-text-soft); font-size: 0.92rem; }

.aw-shell {
  display: grid;
  grid-template-columns: 236px minmax(0, 1fr);
  gap: 18px;
  max-width: 1280px;
  margin: 0 auto;
  width: 100%;
  box-sizing: border-box;
  align-items: start;
}
.aw-sidebar {
  position: sticky;
  top: 72px;
  background: var(--read-surface);
  border: 1px solid var(--read-border-strong);
  border-top: 2px solid var(--read-vermilion);
  border-radius: 12px;
  padding: 14px 12px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  box-shadow: var(--read-shadow-card);
}
.aw-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--read-border);
}
.aw-seal {
  display: inline-grid;
  place-items: center;
  width: 30px;
  height: 30px;
  border-radius: 6px;
  border: 1px solid var(--read-vermilion);
  background: var(--read-vermilion-soft);
  color: var(--read-vermilion-text);
  font-family: var(--font-display);
  font-weight: 700;
  flex: 0 0 30px;
}
.aw-brand strong { display: block; color: var(--read-heading); font-size: 0.92rem; }
.aw-brand small { display: block; color: var(--read-text-dim); font-size: 0.74rem; }
.aw-group { display: flex; flex-direction: column; gap: 3px; }
.aw-group-title {
  margin: 0 0 3px;
  padding: 0 8px;
  font-size: 0.71rem;
  font-weight: 700;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  color: var(--read-han);
}
.aw-nav-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  width: 100%;
  text-align: left;
  padding: 8px 10px;
  border-radius: 7px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--read-text-soft);
  font-size: 0.85rem;
  font-weight: 500;
  cursor: pointer;
  transition: background-color 140ms var(--ease-out-quart), color 140ms var(--ease-out-quart), border-color 140ms var(--ease-out-quart);
}
.aw-nav-btn:hover { background: var(--read-overlay-hover); color: var(--read-heading); }
.aw-nav-btn.active {
  background: var(--read-cite-bg);
  color: var(--read-heading);
  border-color: var(--read-border-strong);
  box-shadow: inset 3px 0 0 var(--read-vermilion);
  font-weight: 700;
}
.aw-nav-btn:focus-visible,
.aw-diag-quick:focus-visible,
.aw-btn-primary:focus-visible {
  outline: 2px solid var(--read-han);
  outline-offset: 2px;
}

.aw-main { min-width: 0; display: flex; flex-direction: column; gap: 12px; }
.aw-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
  padding: 12px 16px;
  border-radius: 12px;
  background: var(--read-surface);
  border: 1px solid var(--read-border);
}
.aw-eyebrow { font-size: 0.72rem; color: var(--read-han); font-weight: 600; letter-spacing: 0.05em; }
.aw-head h2 { margin: 2px 0 0; font-family: var(--font-display); font-size: 1.25rem; color: var(--read-heading); }
.aw-diag-quick {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  font-size: 0.82rem;
  cursor: pointer;
}
.aw-diag-quick:hover { color: var(--read-heading); background: var(--read-overlay-hover); }
.aw-notice {
  margin: 0;
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid var(--read-jade);
  background: var(--read-note-bg);
  color: var(--read-jade-soft);
  font-size: 0.84rem;
}
.aw-body { min-width: 0; }
.aw-diag-box {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  align-items: flex-start;
}
.aw-diag-box h3 { margin: 0; font-family: var(--font-display); color: var(--read-heading); }
.aw-muted { margin: 0; color: var(--read-text-dim); font-size: 0.9rem; line-height: 1.5; }
.aw-diag-pre {
  width: 100%;
  box-sizing: border-box;
  margin: 0;
  padding: 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border);
  background: var(--read-bg-soft);
  color: var(--read-text-soft);
  font-size: 0.8rem;
  overflow-x: auto;
}
.aw-btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 8px 16px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  font-weight: 700;
  cursor: pointer;
}

@media (max-width: 860px) {
  .aw-shell { grid-template-columns: 1fr; }
  .aw-sidebar {
    position: static;
    gap: 10px;
  }
  .aw-group {
    flex-direction: row;
    flex-wrap: nowrap;
    overflow-x: auto;
    padding-bottom: 2px;
  }
  .aw-group-title { display: none; }
  .aw-nav-btn {
    width: auto;
    white-space: nowrap;
    min-height: 44px;
    flex: 0 0 auto;
  }
}
</style>
