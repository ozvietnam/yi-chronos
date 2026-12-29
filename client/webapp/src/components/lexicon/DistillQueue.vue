<script setup>
import { ref, onMounted } from "vue";
import { getDistillQueue, resolveDistillItem } from "../../composables/useLexicon.js";

const items = ref([]);
const loading = ref(false);
const error = ref("");
const filterStatus = ref("auto_accepted");
const processing = ref({});
const reviewNotes = ref({});

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await getDistillQueue(filterStatus.value || null, 50);
    items.value = data.items || [];
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    loading.value = false;
  }
}

async function resolve(item, status) {
  processing.value[item.item_id] = true;
  try {
    await resolveDistillItem(item.item_id, {
      status,
      reviewerNote: reviewNotes.value[item.item_id] || ""
    });
    await load();
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    processing.value[item.item_id] = false;
  }
}

onMounted(load);
</script>

<template>
  <div class="distill-queue">
    <header>
      <h3>Distill queue ({{ items.length }})</h3>
      <div class="controls">
        <select v-model="filterStatus" @change="load">
          <option value="auto_accepted">Auto-accepted</option>
          <option value="manual_pending">Chờ duyệt</option>
          <option value="approved">Đã duyệt</option>
          <option value="rejected">Bị từ chối</option>
        </select>
        <button @click="load" :disabled="loading">↻</button>
      </div>
    </header>

    <p class="hint">
      LLM tự đề xuất concept/mapping mới trong YOLO mode → đã auto-merge vào lexicon.
      Anh review: <em>approved</em> = mark verified · <em>rejected</em> = rollback
      (gỡ mapping/concept đã merge khỏi lexicon).
    </p>

    <div v-if="loading" class="status">Đang tải…</div>
    <div v-else-if="error" class="status error">{{ error }}</div>
    <div v-else-if="items.length === 0" class="status">Trống.</div>

    <ul v-else class="items">
      <li v-for="item in items" :key="item.item_id" class="item-card">
        <div class="item-head">
          <span class="kind-pill">{{ item.kind }}</span>
          <span class="status-pill" :class="`status-${item.status}`">{{ item.status }}</span>
          <span class="conf">conf {{ item.confidence.toFixed(2) }}</span>
        </div>
        <div class="item-body">
          <pre>{{ JSON.stringify(item.payload, null, 2).slice(0, 600) }}</pre>
        </div>
        <div class="item-meta">
          <span>📂 {{ item.source }}</span>
          <span v-if="item.reviewer_note" class="reviewer-note">📝 {{ item.reviewer_note }}</span>
        </div>
        <div v-if="filterStatus === 'auto_accepted' || filterStatus === 'manual_pending'" class="actions">
          <input v-model="reviewNotes[item.item_id]" type="text" placeholder="Lý do (optional)" />
          <button class="btn-primary" :disabled="processing[item.item_id]" @click="resolve(item, 'approved')">✓ Approve</button>
          <button class="btn-ghost" :disabled="processing[item.item_id]" @click="resolve(item, 'rejected')">✗ Reject</button>
        </div>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.distill-queue {
  padding: 1rem;
  height: 100%;
  display: flex;
  flex-direction: column;
}
header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 0.5rem;
}
header h3 { margin: 0; color: var(--read-text); }
.controls { display: flex; gap: 0.5rem; }
.controls select, .controls button {
  padding: 0.3rem 0.6rem;
  background: color-mix(in srgb, var(--read-han) 22%, transparent);
  border: 1px solid var(--read-border);
  color: var(--read-link);
  border-radius: 4px;
  cursor: pointer;
}
.hint { color: var(--read-link); font-size: 0.85rem; margin: 0 0 1rem; }
.hint em { color: var(--read-link); font-style: normal; }
.status { padding: 2rem; text-align: center; color: var(--read-link); }
.status.error { color: var(--read-vermilion-text); }

.items {
  list-style: none;
  margin: 0;
  padding: 0;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}
.item-card {
  background: color-mix(in srgb, var(--read-han) 22%, transparent);
  border-radius: 6px;
  padding: 0.75rem;
}
.item-head {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}
.kind-pill {
  padding: 0.1rem 0.5rem;
  background: var(--read-cite-bg);
  color: var(--read-link);
  border-radius: 3px;
  font-size: 0.75rem;
}
.status-pill {
  padding: 0.1rem 0.5rem;
  border-radius: 3px;
  font-size: 0.7rem;
}
.status-pill.status-auto_accepted { background: var(--read-cite-bg); color: var(--read-han); }
.status-pill.status-approved { background: var(--read-note-bg); color: var(--read-jade-soft); }
.status-pill.status-rejected { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
.conf { color: var(--read-link); font-size: 0.75rem; margin-left: auto; }

.item-body pre {
  margin: 0.5rem 0;
  background: var(--read-overlay-subtle);
  padding: 0.5rem;
  border-radius: 3px;
  font-size: 0.75rem;
  color: var(--read-link);
  overflow: auto;
  max-height: 200px;
}
.item-meta {
  font-size: 0.7rem;
  color: var(--read-link);
  display: flex;
  gap: 0.5rem;
}
.reviewer-note { color: var(--read-jade-soft); }

.actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.5rem;
}
.actions input {
  flex: 1;
  padding: 0.3rem 0.5rem;
  background: color-mix(in srgb, var(--read-han) 22%, transparent);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 4px;
}
.actions button {
  padding: 0.3rem 0.7rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.8rem;
}
.actions button:disabled { opacity: 0.4; }
.btn-primary { background: #86efac; color: var(--read-jade-soft); font-weight: 600; }
.btn-ghost { background: var(--read-vermilion-soft); color: var(--read-vermilion-text); }
</style>
