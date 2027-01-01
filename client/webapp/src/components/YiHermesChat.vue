<script setup>
/**
 * YI-Hermes Chat — floating concierge chat overlay.
 *
 * Pinned to bottom-right corner, expands when clicked.
 * Context-aware: knows active tab + active person.
 */

import { computed, nextTick, onBeforeUnmount, onMounted, ref } from "vue";
import { yiHermesChat } from "../lib/api";
import { activePerson, personLabel } from "../stores/userDataStore.js";
import { resolvePersonTimezone } from "../lib/dongHo.js";

const props = defineProps({
  activeTab: { type: String, default: "" },
  inline: { type: Boolean, default: false },
});
const emit = defineEmits(["navigate"]);

const instanceId = `hermes-chat-${Math.random().toString(36).slice(2, 9)}`;
const isOpen = ref(false);
const turns = ref([]);   // {role: 'user'|'hermes', content, intent?, tokens_used?}
const inputText = ref("");
const sending = ref(false);
const errorMsg = ref("");
const messagesRef = ref(null);

function openChat() {
  window.dispatchEvent(new CustomEvent("yi:popover-open", { detail: instanceId }));
  isOpen.value = true;
}
function closeChat() {
  isOpen.value = false;
}
function onOtherPopoverOpen(e) {
  if (e?.detail !== instanceId && isOpen.value) isOpen.value = false;
}
function onEsc(e) {
  if (e.key === "Escape" && isOpen.value) isOpen.value = false;
}
function openCouncil() {
  isOpen.value = false;
  emit("navigate", "hoi-hermes");
  if (typeof window !== "undefined") {
    window.dispatchEvent(new CustomEvent("yi-nav-tab", { detail: "hoi-hermes" }));
  }
}

onMounted(() => {
  window.addEventListener("yi:popover-open", onOtherPopoverOpen);
  document.addEventListener("keydown", onEsc);
});
onBeforeUnmount(() => {
  window.removeEventListener("yi:popover-open", onOtherPopoverOpen);
  document.removeEventListener("keydown", onEsc);
});

const activePersonDisplay = computed(() => (activePerson.value ? personLabel(activePerson.value) : ""));

const personContext = computed(() => {
  const p = activePerson.value;
  return p
    ? {
        active_person_name: p.name,
        active_person_birth: p.birth_datetime_local,
        active_person_timezone: p.birth_datetime_local ? resolvePersonTimezone(p) : (p.timezone || ""),
        user_gender: p.gender || "nam",
      }
    : {};
});

const placeholderText = computed(() =>
  turns.value.length === 0
    ? "Bạn muốn hỏi về sao nào, thuật ngữ nào, hay lá số đang mở?"
    : "Hỏi tiếp..."
);

async function scrollToBottom() {
  await nextTick();
  if (messagesRef.value) {
    messagesRef.value.scrollTop = messagesRef.value.scrollHeight;
  }
}

async function sendMessage() {
  const msg = inputText.value.trim();
  if (!msg || sending.value) return;

  turns.value.push({ role: "user", content: msg });
  inputText.value = "";
  sending.value = true;
  errorMsg.value = "";
  await scrollToBottom();

  try {
    const ctx = {
      active_tab: props.activeTab,
      ...personContext.value,
    };
    const result = await yiHermesChat({
      userMessage: msg,
      context: ctx,
      history: turns.value.slice(0, -1).map((t) => ({
        role: t.role,
        content: t.content,
        intent: t.intent || "",
        tokens_used: t.tokens_used || 0,
      })),
    });
    const r = result.response;
    turns.value.push({
      role: "hermes",
      content: r.content,
      intent: r.intent,
      provider: r.provider,
      model: r.model,
      tokens_used: r.tokens_used,
      suggest_council: r.suggest_council,
    });
  } catch (err) {
    errorMsg.value = err?.message || String(err);
  } finally {
    sending.value = false;
    await scrollToBottom();
  }
}

function clearChat() {
  turns.value = [];
  errorMsg.value = "";
}

const quickPrompts = [
  { label: "Giải nghĩa Dụng Thần", text: "Dụng Thần" },
  { label: "Tóm tắt lá số đang mở", text: "Tóm tắt giúp tôi lá số đang xem" },
  { label: "Các môn xem khác nhau thế nào?", text: "Cho tôi hỏi các môn xem khác nhau gì" },
  { label: "Đặt câu hỏi cho Hội đồng đa môn", text: "Tôi muốn hỏi Hội đồng đa môn về một quyết định lớn" },
];

function useQuickPrompt(text) {
  inputText.value = text;
}

function intentBadge(intent) {
  const map = {
    greeting: { label: "Chào hỏi" },
    glossary_hit: { label: "Từ điển" },
    question: { label: "Câu hỏi" },
    question_fallback: { label: "Trả lời nhanh" },
    route_to_council: { label: "Chuyển Hội đồng" },
  };
  return map[intent] || { label: "Trả lời" };
}
</script>

<template>
  <!-- Nút mở Trợ lý (nội tuyến gọn trên đầu trang khi inline=true, không đè chữ/nút mua) -->
  <button
    v-if="!isOpen && !(inline && (activeTab === 'hoi-hermes' || activeTab === 'admin-center'))"
    class="hermes-fab"
    :class="{ 'hermes-inline': inline }"
    type="button"
    @click="openChat"
    title="Trợ lý lá số"
    aria-label="Mở Trợ lý Cổ Thư"
  >
    <span class="fab-seal" aria-hidden="true">問</span>
    <span class="fab-text">Trợ lý lá số</span>
  </button>

  <!-- Chat overlay -->
  <Teleport to="body">
    <div v-if="isOpen" class="hermes-overlay">
      <div class="hermes-panel" role="dialog" aria-label="Trợ lý Cổ Thư">
        <header class="hermes-header">
          <div class="header-title">
            <div>
              <h3>Trợ lý Cổ Thư</h3>
              <small v-if="activePersonDisplay">Đang xem: {{ activePersonDisplay }}</small>
              <small v-else>Giải nghĩa sao &amp; thuật ngữ sách cổ</small>
            </div>
          </div>
          <div class="header-actions">
            <button type="button" class="icon-btn" @click="clearChat" title="Xoá lịch sử trò chuyện" aria-label="Xoá lịch sử trò chuyện">
              Xoá
            </button>
            <button type="button" class="icon-btn close" @click="closeChat" title="Đóng" aria-label="Đóng">
              ×
            </button>
          </div>
        </header>

        <div class="hermes-messages" ref="messagesRef">
          <!-- Welcome / quick prompts when empty -->
          <div v-if="turns.length === 0" class="welcome">
            <p class="welcome-greeting">
              <b>Xin chào!</b> Bạn muốn giải nghĩa ngôi sao nào, hay cần tóm tắt nhanh lá số đang mở?
            </p>
            <p class="welcome-hint">
              Có thể giải thích thuật ngữ sách cổ, tóm tắt lá số đang xem hoặc chuyển câu hỏi quan trọng sang Hội đồng đa môn.
            </p>
            <div class="quick-prompts">
              <button
                v-for="qp in quickPrompts"
                :key="qp.label"
                type="button"
                class="quick-prompt"
                @click="useQuickPrompt(qp.text)"
              >
                {{ qp.label }}
              </button>
            </div>
          </div>

          <!-- Turn list -->
          <div v-for="(t, i) in turns" :key="i" class="turn" :data-role="t.role">
            <div class="turn-bubble">
              <header v-if="t.role === 'hermes' && t.intent" class="turn-meta">
                <span class="intent-badge">
                  {{ intentBadge(t.intent).label }}
                </span>
              </header>
              <div class="turn-content" v-html="renderMarkdown(t.content)"></div>
              <div v-if="t.suggest_council" class="council-cta">
                <button type="button" class="council-btn" @click="openCouncil">Mở Hỏi chuyên gia đa môn →</button>
              </div>
            </div>
          </div>

          <!-- Typing indicator -->
          <div v-if="sending" class="typing-indicator">
            <span></span><span></span><span></span>
          </div>
        </div>

        <p v-if="errorMsg" class="error-msg" role="alert">{{ errorMsg }}</p>

        <div class="hermes-input-row">
          <textarea
            v-model="inputText"
            class="hermes-input"
            :placeholder="placeholderText"
            rows="2"
            @keydown.enter.exact.prevent="sendMessage"
          ></textarea>
          <button
            type="button"
            class="send-btn"
            :disabled="sending || !inputText.trim()"
            @click="sendMessage"
          >
            {{ sending ? "..." : "↑" }}
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>

<script>
/* Inline markdown renderer (light) — bold, italic, code, paragraph, lists. */
function renderMarkdown(text) {
  if (!text) return "";
  let html = text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  // Bold + italic
  html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
  html = html.replace(/\*(.+?)\*/g, "<em>$1</em>");
  // Inline code
  html = html.replace(/`(.+?)`/g, "<code>$1</code>");
  // Line breaks → <br>; double break → paragraph
  html = html.split("\n\n").map((para) => {
    if (/^[-•*] /m.test(para)) {
      const items = para.split(/\n/).map((line) => line.replace(/^[-•*]\s+/, "")).filter(Boolean);
      return "<ul>" + items.map((i) => `<li>${i}</li>`).join("") + "</ul>";
    }
    return `<p>${para.replace(/\n/g, "<br>")}</p>`;
  }).join("");
  return html;
}

export default { methods: { renderMarkdown } };
</script>

<style scoped>
.hermes-fab {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 950;
  display: flex;
  align-items: center;
  gap: 8px;
  background: var(--read-surface);
  color: var(--read-heading);
  border: 1px solid var(--read-rule);
  border-radius: 999px;
  padding: 11px 18px;
  font-family: var(--font-display);
  font-size: 0.9rem;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
  transition: background-color 0.16s ease, border-color 0.16s ease;
}
.hermes-fab:hover {
  background: var(--read-cite-bg);
  border-color: var(--read-rule);
}
.fab-seal {
  font-family: var(--font-display);
  font-weight: 800;
  color: var(--read-han);
  font-size: 1rem;
  line-height: 1;
}

.hermes-overlay {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 1000;
  width: min(420px, calc(100vw - 32px));
  max-height: calc(100vh - 48px);
  display: flex;
  flex-direction: column;
  pointer-events: none;
}
.hermes-overlay > * { pointer-events: auto; }

.hermes-panel {
  background: var(--read-surface);
  border: 1px solid var(--read-border);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  max-height: 70vh;
  color: var(--read-text);
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.5);
  overflow: hidden;
}

.hermes-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 16px;
  border-bottom: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.header-title { display: flex; align-items: center; gap: 10px; }
.header-title h3 { margin: 0; font-family: var(--font-display); font-size: 1rem; color: var(--read-heading); }
.header-title small { display: block; font-size: 0.78rem; color: var(--read-text-dim); }
.header-actions { display: flex; gap: 4px; }
.icon-btn {
  background: transparent;
  border: none;
  color: var(--read-text-dim);
  font-size: 16px;
  cursor: pointer;
  padding: 4px 8px;
  border-radius: 4px;
}
.icon-btn:hover { background: var(--read-cite-bg); color: var(--read-heading); }
.icon-btn.close { font-size: 22px; }

.hermes-messages {
  flex: 1;
  overflow-y: auto;
  padding: 12px 16px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.welcome { display: flex; flex-direction: column; gap: 8px; }
.welcome-greeting {
  margin: 0;
  font-size: 13px;
  color: var(--read-text);
  line-height: 1.5;
}
.welcome-greeting b { color: var(--read-heading); }
.welcome-hint {
  margin: 0;
  font-size: 12px;
  color: var(--read-text-dim);
  line-height: 1.5;
}
.quick-prompts { display: flex; flex-direction: column; gap: 4px; margin-top: 6px; }
.quick-prompt {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-heading);
  padding: 8px 11px;
  border-radius: 6px;
  font-size: 0.84rem;
  cursor: pointer;
  text-align: left;
}
.quick-prompt:hover { background: var(--read-cite-bg); border-color: var(--read-rule); }

.turn { display: flex; }
.turn[data-role="user"] { justify-content: flex-end; }
.turn[data-role="hermes"] { justify-content: flex-start; }

.turn-bubble {
  max-width: 86%;
  padding: 9px 12px;
  border-radius: 10px;
  font-size: 13px;
  line-height: 1.55;
}
.turn[data-role="user"] .turn-bubble {
  background: var(--read-cite-bg);
  border: 1px solid var(--read-rule);
  color: var(--read-text);
  border-top-right-radius: 3px;
}
.turn[data-role="hermes"] .turn-bubble {
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-top-left-radius: 3px;
}

.turn-meta {
  display: flex;
  gap: 5px;
  margin-bottom: 5px;
  font-size: 10px;
  flex-wrap: wrap;
}
.intent-badge {
  background: var(--read-cite-bg);
  color: var(--read-heading);
  border: 1px solid var(--read-border);
  padding: 1px 6px;
  border-radius: 3px;
  font-weight: 700;
}
.provider-tag, .token-tag {
  background: var(--read-bg-soft);
  color: var(--read-text-dim);
  padding: 1px 5px;
  border-radius: 2px;
  font-family: ui-monospace, monospace;
}

.turn-content :deep(p) { margin: 4px 0; }
.turn-content :deep(p:first-child) { margin-top: 0; }
.turn-content :deep(p:last-child) { margin-bottom: 0; }
.turn-content :deep(strong) { color: var(--read-heading); }
.turn-content :deep(em) { color: var(--read-han); font-style: normal; }
.turn-content :deep(code) {
  background: var(--read-bg-soft);
  padding: 1px 5px;
  border-radius: 3px;
  font-size: 12px;
  color: var(--read-heading);
}
.turn-content :deep(ul) {
  margin: 5px 0;
  padding-left: 20px;
}
.turn-content :deep(li) {
  margin: 2px 0;
  font-size: 12.5px;
}

.council-cta { margin-top: 8px; }
.council-btn {
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  border: none;
  padding: 6px 12px;
  border-radius: 5px;
  font-size: 11.5px;
  font-weight: 700;
  cursor: pointer;
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 12px;
}
.typing-indicator span {
  width: 6px;
  height: 6px;
  background: var(--read-rule);
  border-radius: 50%;
  animation: typing-bounce 1.2s infinite;
}
.typing-indicator span:nth-child(2) { animation-delay: 0.15s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.3s; }
@keyframes typing-bounce {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.4; }
  30% { transform: translateY(-6px); opacity: 1; }
}

.error-msg {
  margin: 0 16px 8px 16px;
  padding: 6px 10px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-red);
  color: var(--read-red);
  border-radius: 0 4px 4px 0;
  font-size: 12px;
}

.hermes-input-row {
  display: flex;
  gap: 6px;
  padding: 10px 12px;
  border-top: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}
.hermes-input {
  flex: 1;
  background: var(--read-bg);
  border: 1px solid var(--read-border);
  border-radius: 8px;
  color: var(--read-text);
  padding: 8px 10px;
  font-size: 0.875rem;
  resize: none;
  font-family: inherit;
}
.hermes-input:focus {
  outline: none;
  border-color: var(--read-rule);
}
.send-btn {
  background: var(--read-btn-bg);
  color: var(--read-btn-fg);
  border: none;
  width: 40px;
  border-radius: 8px;
  font-size: 18px;
  font-weight: 700;
  cursor: pointer;
}
.send-btn:disabled { opacity: 0.4; cursor: not-allowed; }
.send-btn:not(:disabled):hover { opacity: 0.9; }

@media (max-width: 480px) {
  .hermes-overlay {
    width: calc(100vw - 16px);
    bottom: calc(14px + env(safe-area-inset-bottom, 0px));
    right: calc(8px + env(safe-area-inset-right, 0px));
    max-height: calc(100vh - 24px - env(safe-area-inset-bottom, 0px));
  }
  .hermes-panel {
    max-height: min(78vh, calc(100vh - 80px - env(safe-area-inset-bottom, 0px)));
  }
  .hermes-fab {
    bottom: calc(14px + env(safe-area-inset-bottom, 0px));
    right: calc(14px + env(safe-area-inset-right, 0px));
    padding: 12px 14px;
    min-width: 48px;
    min-height: 48px;
  }
  .fab-text { display: none; }
  .hermes-input-row {
    padding-bottom: calc(10px + env(safe-area-inset-bottom, 0px));
  }
}

.hermes-fab.hermes-inline {
  position: static;
  bottom: auto;
  right: auto;
  z-index: auto;
  height: 38px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  box-shadow: none;
  font-size: 0.84rem;
  white-space: nowrap;
}
@media (max-width: 640px) {
  .hermes-fab.hermes-inline {
    width: 38px;
    min-width: 38px;
    min-height: 38px;
    padding: 0;
    justify-content: center;
  }
  .hermes-fab.hermes-inline .fab-text { display: none; }
}
</style>
