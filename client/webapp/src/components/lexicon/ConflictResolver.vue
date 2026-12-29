<script setup>
import { ref, onMounted } from "vue";
import { listConflicts, resolveConflict, TIER_LABEL, DIM_TYPE_LABEL, SCHOOL_LABEL } from "../../composables/useLexicon.js";

const conflicts = ref([]);
const loading = ref(false);
const error = ref("");

const filterStatus = ref("open");
const selectedPrimary = ref({});   // {conflict_group_id: mapping_id}
const anhNotes = ref({});          // {conflict_group_id: text}
const processing = ref({});

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const data = await listConflicts(filterStatus.value, 100);
    conflicts.value = data.conflicts || [];
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    loading.value = false;
  }
}

async function resolve(cg, status) {
  const cid = cg.conflict_group_id;
  processing.value[cid] = true;
  try {
    await resolveConflict(cid, {
      primaryMappingId: status === "resolved" ? (selectedPrimary.value[cid] || null) : null,
      status,
      anhNote: anhNotes.value[cid] || ""
    });
    await load();
  } catch (e) {
    error.value = String(e.message || e);
  } finally {
    processing.value[cid] = false;
  }
}

function tierColor(tier) {
  return TIER_LABEL[tier]?.color || "var(--read-text-dim)";
}

onMounted(load);
</script>

<template>
  <div class="conflict-resolver">
    <header>
      <h3>Duyệt mâu thuẫn ({{ conflicts.length }})</h3>
      <div class="controls">
        <select v-model="filterStatus" @change="load">
          <option value="open">Đang chờ duyệt</option>
          <option value="resolved">Đã duyệt</option>
          <option value="kept_all">Multi-school giữ tất cả</option>
          <option value="dismissed">Đã bỏ qua</option>
        </select>
        <button @click="load" :disabled="loading">↻ Refresh</button>
      </div>
    </header>

    <div v-if="loading" class="status">Đang tải…</div>
    <div v-else-if="error" class="status error">{{ error }}</div>
    <div v-else-if="conflicts.length === 0" class="status empty">
      <p v-if="filterStatus === 'open'">🎉 Không có conflict nào chờ duyệt.</p>
      <p v-else>Không có item nào ở trạng thái "{{ filterStatus }}".</p>
    </div>

    <ul v-else class="conflict-list">
      <li v-for="cg in conflicts" :key="cg.conflict_group_id" class="conflict-card">
        <div class="conflict-header">
          <span class="concept-name">{{ cg.concept_vi }}</span>
          <span class="arrow">→</span>
          <span class="dim-type">{{ DIM_TYPE_LABEL[cg.dim_type] || cg.dim_type }}</span>
          <span class="status-pill" :class="`status-${cg.status}`">{{ cg.status }}</span>
        </div>

        <div class="mappings">
          <label v-for="m in cg.mappings" :key="m.mapping_id" class="mapping-option">
            <input
              v-if="cg.status === 'open'"
              type="radio"
              :name="`cg-${cg.conflict_group_id}`"
              :value="m.mapping_id"
              v-model="selectedPrimary[cg.conflict_group_id]"
            />
            <div class="mapping-content">
              <div class="mapping-head">
                <span class="tier-badge" :style="{ background: tierColor(m.source_tier) }">
                  {{ m.source_tier }}
                </span>
                <span class="dim-value">{{ m.dim_value }}</span>
                <span class="school" v-if="m.school !== 'common'">{{ SCHOOL_LABEL[m.school] || m.school }}</span>
                <span v-if="m.verified_by_anh" class="verified">✓</span>
              </div>
              <p v-if="m.reasoning_vi" class="reasoning">{{ m.reasoning_vi }}</p>
              <p v-if="m.source_quote" class="source-quote">
                "{{ m.source_quote }}"
              </p>
              <div class="provenance">
                <span v-if="m.source_book">📖 {{ m.source_book }}</span>
                <span v-if="m.source_page">tr.{{ m.source_page }}</span>
                <span v-else class="auto">{{ m.source }}</span>
              </div>
            </div>
          </label>
        </div>

        <div v-if="cg.status === 'open'" class="actions">
          <input
            v-model="anhNotes[cg.conflict_group_id]"
            type="text"
            placeholder="Ghi chú của anh (optional)..."
            class="note-input"
          />
          <button
            class="btn-primary"
            :disabled="!selectedPrimary[cg.conflict_group_id] || processing[cg.conflict_group_id]"
            @click="resolve(cg, 'resolved')"
          >
            Chọn primary
          </button>
          <button class="btn-secondary" :disabled="processing[cg.conflict_group_id]" @click="resolve(cg, 'kept_all')">
            Giữ tất cả (multi-school)
          </button>
          <button class="btn-ghost" :disabled="processing[cg.conflict_group_id]" @click="resolve(cg, 'dismissed')">
            Bỏ qua
          </button>
        </div>
        <div v-else class="resolved-note">
          <span v-if="cg.anh_note"><strong>Ghi chú:</strong> {{ cg.anh_note }}</span>
        </div>
      </li>
    </ul>
  </div>
</template>

<style scoped>
.conflict-resolver {
  padding: 1rem;
  height: 100%;
  display: flex;
  flex-direction: column;
}
header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1rem;
}
header h3 {
  margin: 0;
  color: var(--read-text);
}
.controls {
  display: flex;
  gap: 0.5rem;
}
.controls select, .controls button {
  padding: 0.35rem 0.7rem;
  background: var(--read-overlay-subtle);
  border: 1px solid rgba(255, 255, 255, 0.18);
  color: var(--read-text-soft);
  border-radius: 4px;
  cursor: pointer;
}
.status {
  padding: 2rem;
  text-align: center;
  color: var(--read-text-dim);
}
.status.error { color: var(--read-red); }
.status.empty p { color: var(--read-green); font-size: 1.1rem; }

.conflict-list {
  list-style: none;
  margin: 0;
  padding: 0;
  overflow-y: auto;
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.conflict-card {
  background: var(--read-overlay-subtle);
  border: 1px solid rgba(251, 191, 36, 0.2);
  border-radius: 6px;
  padding: 0.75rem;
}

.conflict-header {
  display: flex;
  gap: 0.5rem;
  align-items: center;
  margin-bottom: 0.75rem;
  font-size: 0.95rem;
}
.concept-name { color: var(--read-heading); font-weight: 600; }
.arrow { color: var(--read-text-faint); }
.dim-type { color: var(--read-han); }
.status-pill {
  margin-left: auto;
  padding: 0.15rem 0.5rem;
  border-radius: 3px;
  font-size: 0.7rem;
  text-transform: uppercase;
}
.status-pill.status-open { background: rgba(251, 191, 36, 0.2); color: var(--read-han); }
.status-pill.status-resolved { background: rgba(34, 197, 94, 0.2); color: var(--read-green); }
.status-pill.status-kept_all { background: var(--read-note-bg); color: var(--read-jade-soft); }
.status-pill.status-dismissed { background: var(--read-overlay-hover); color: var(--read-text-dim); }

.mappings {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}
.mapping-option {
  display: flex;
  gap: 0.5rem;
  padding: 0.5rem;
  background: var(--read-overlay-subtle);
  border-radius: 4px;
  cursor: pointer;
}
.mapping-option:hover { background: var(--read-cite-bg); }
.mapping-option input[type="radio"] { margin-top: 0.3rem; cursor: pointer; }
.mapping-content { flex: 1; }
.mapping-head { display: flex; gap: 0.5rem; align-items: center; }
.tier-badge {
  padding: 0.1rem 0.4rem;
  border-radius: 3px;
  font-size: 0.7rem;
  font-weight: 700;
  color: #140f0a;
  min-width: 20px;
  text-align: center;
}
.dim-value { color: var(--read-heading); font-weight: 600; }
.school { color: var(--read-green); font-size: 0.75rem; }
.verified { color: var(--read-green); }
.reasoning {
  margin: 0.4rem 0 0.2rem;
  color: var(--read-text-soft);
  font-size: 0.85rem;
}
.source-quote {
  margin: 0.4rem 0;
  padding: 0.4rem;
  background: rgba(0, 0, 0, 0.25);
  color: var(--read-text-soft);
  font-style: italic;
  font-size: 0.85rem;
  border-radius: 3px;
}
.provenance {
  font-size: 0.75rem;
  color: var(--read-text-faint);
  display: flex;
  gap: 0.5rem;
  flex-wrap: wrap;
}
.provenance .auto { font-family: monospace; }

.actions {
  display: flex;
  gap: 0.5rem;
  margin-top: 0.75rem;
  flex-wrap: wrap;
}
.note-input {
  flex: 1;
  min-width: 200px;
  padding: 0.4rem 0.6rem;
  background: var(--read-overlay-subtle);
  border: 1px solid rgba(255, 255, 255, 0.18);
  color: var(--read-text);
  border-radius: 4px;
}
.actions button {
  padding: 0.4rem 0.85rem;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}
.actions button:disabled { opacity: 0.4; cursor: not-allowed; }
.btn-primary { background: var(--read-han); color: var(--read-btn-fg); font-weight: 600; }
.btn-primary:hover:not(:disabled) { background: var(--read-han); opacity: 0.92; }
.btn-secondary { background: var(--read-note-bg); color: var(--read-jade-soft); }
.btn-secondary:hover:not(:disabled) { background: color-mix(in srgb, var(--read-jade) 22%, transparent); }
.btn-ghost { background: var(--read-overlay-hover); color: var(--read-text-dim); }
.btn-ghost:hover:not(:disabled) { background: var(--read-overlay-hover); }

.resolved-note {
  margin-top: 0.5rem;
  padding: 0.5rem;
  background: rgba(34, 197, 94, 0.05);
  border-radius: 4px;
  font-size: 0.85rem;
  color: var(--read-green);
}
</style>
