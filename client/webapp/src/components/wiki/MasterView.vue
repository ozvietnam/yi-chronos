<script setup>
import { ref, onMounted, computed } from "vue";
import DoGiaiPanel from "./DoGiaiPanel.vue";
import AuspiciousDayPanel from "./AuspiciousDayPanel.vue";
import {
  getStats, getLineage, getAuthor, getConcepts, getMethods, getPassages,
  TIER_COLOR,
} from "../../composables/useWiki.js";

const stats = ref(null);
const tiers = ref([]);
const selectedAuthor = ref(null);
const concepts = ref([]);
const loadingAuthor = ref(false);
const activeSubTab = ref("lineage");  // 'lineage' | 'concepts' | 'methods' | 'passages'
const allMethods = ref([]);
const allPassages = ref([]);
const conceptFilter = ref("");
const schoolFilter = ref("all");
const categoryFilter = ref("all");

const SCHOOL_LABEL = {
  mai_hoa: "🌸 Mai Hoa",
  tu_vi: "⭐ Tử Vi",
  bat_tu: "📅 Bát Tự",
  "mai_hoa+tu_vi": "🌸⭐ Đa phái",
  universal: "🌐 Phổ thông",
};
const SCHOOL_COLOR = {
  mai_hoa: "var(--read-jade)",
  tu_vi: "var(--hanh-thuy)",
  bat_tu: "var(--read-han)",
  "mai_hoa+tu_vi": "var(--read-vermilion-text)",
  universal: "var(--read-text-dim)",
};

async function refresh() {
  [stats.value, tiers.value, concepts.value, allMethods.value, allPassages.value] =
    await Promise.all([getStats(), getLineage(), getConcepts(), getMethods(), getPassages()]);
}

async function onSelectAuthor(authorId) {
  loadingAuthor.value = true;
  try {
    selectedAuthor.value = await getAuthor(authorId);
  } finally {
    loadingAuthor.value = false;
  }
}

const masterAuthor = computed(() => {
  for (const t of tiers.value) {
    if (t.tier === 0 && t.authors.length) return t.authors[0];
  }
  return null;
});

const allSchools = computed(() => {
  const s = new Set(concepts.value.map(c => c.school || "universal"));
  return ["all", ...Array.from(s).sort()];
});

const allCategories = computed(() => {
  const s = new Set(concepts.value.map(c => c.category || "").filter(Boolean));
  return ["all", ...Array.from(s).sort()];
});

const filteredConcepts = computed(() => {
  const q = conceptFilter.value.trim().toLowerCase();
  return concepts.value.filter(c => {
    if (schoolFilter.value !== "all" && (c.school || "universal") !== schoolFilter.value) return false;
    if (categoryFilter.value !== "all" && (c.category || "") !== categoryFilter.value) return false;
    if (!q) return true;
    return c.canonical_vi.toLowerCase().includes(q) ||
      (c.canonical_zh || "").includes(q) ||
      (c.short_note || "").toLowerCase().includes(q);
  });
});

onMounted(async () => {
  await refresh();
  if (masterAuthor.value) await onSelectAuthor(masterAuthor.value.author_id);
});
</script>

<template>
  <div class="master-view">
    <!-- Header -->
    <header class="wv-header">
      <h2>🌌 Tổ sư - Đệ tử: Wiki Thiệu Khang Tiết</h2>
      <div v-if="stats" class="wv-stats">
        <span><b>{{ stats.authors }}</b> tác giả</span>
        <span><b>{{ stats.works }}</b> tác phẩm</span>
        <span><b>{{ stats.methods }}</b> phương pháp</span>
        <span><b>{{ stats.concepts }}</b> khái niệm</span>
        <span><b>{{ stats.passages }}</b> đoạn văn</span>
        <span><b>{{ stats.predictions }}</b> dự đoán</span>
      </div>
    </header>

    <!-- Sub tabs -->
    <nav class="wv-tabs">
      <button :class="{ active: activeSubTab === 'lineage' }" @click="activeSubTab = 'lineage'">
        🌳 Lineage
      </button>
      <button :class="{ active: activeSubTab === 'concepts' }" @click="activeSubTab = 'concepts'">
        📖 Khái niệm ({{ concepts.length }})
      </button>
      <button :class="{ active: activeSubTab === 'methods' }" @click="activeSubTab = 'methods'">
        ⚙️ Phương pháp ({{ allMethods.length }})
      </button>
      <button :class="{ active: activeSubTab === 'passages' }" @click="activeSubTab = 'passages'">
        📜 Đoạn văn ({{ allPassages.length }})
      </button>
      <button :class="{ active: activeSubTab === 'dogiai' }" @click="activeSubTab = 'dogiai'">
        🪷 Đồ Giải (sách số 2)
      </button>
      <button :class="{ active: activeSubTab === 'auspicious' }" @click="activeSubTab = 'auspicious'">
        📅 Chọn Ngày Tốt
      </button>
    </nav>

    <!-- ── LINEAGE ──────────────────────────────────────────────────── -->
    <div v-if="activeSubTab === 'lineage'" class="wv-body">
      <!-- Tree -->
      <aside class="lineage-tree">
        <section v-for="t in tiers" :key="t.tier" class="tier">
          <h3 :style="{ borderLeftColor: TIER_COLOR[t.tier] }">
            Tier {{ t.tier }} · {{ t.name }}
          </h3>
          <ul>
            <li v-for="a in t.authors" :key="a.author_id"
                :class="{ selected: selectedAuthor?.author?.author_id === a.author_id }"
                @click="onSelectAuthor(a.author_id)">
              <span class="dot" :style="{ background: TIER_COLOR[t.tier] }"></span>
              <span class="name">{{ a.name_vi }}</span>
              <span v-if="a.name_zh" class="zh">{{ a.name_zh }}</span>
              <span v-if="a.birth_year" class="years">
                {{ a.birth_year }}–{{ a.death_year || '?' }}
              </span>
            </li>
          </ul>
        </section>
      </aside>

      <!-- Author detail -->
      <main class="author-detail">
        <div v-if="loadingAuthor" class="placeholder">Đang tải…</div>
        <div v-else-if="!selectedAuthor" class="placeholder">Chọn tác giả bên trái</div>
        <template v-else>
          <h2>
            {{ selectedAuthor.author.name_vi }}
            <span v-if="selectedAuthor.author.name_zh" class="zh">
              {{ selectedAuthor.author.name_zh }}
            </span>
          </h2>
          <p class="meta">
            <span class="tier-pill" :style="{ background: TIER_COLOR[selectedAuthor.author.tier] }">
              {{ selectedAuthor.author.tier_name }}
            </span>
            <span v-if="selectedAuthor.author.era">{{ selectedAuthor.author.era }}</span>
            <span v-if="selectedAuthor.author.birth_year">
              ({{ selectedAuthor.author.birth_year }}–{{ selectedAuthor.author.death_year || '?' }})
            </span>
          </p>
          <p v-if="selectedAuthor.author.bio_summary" class="bio">
            {{ selectedAuthor.author.bio_summary }}
          </p>

          <section v-if="selectedAuthor.author.foundational_axioms?.length">
            <h3>Nguyên lý gốc</h3>
            <ul class="axiom-list">
              <li v-for="(ax, i) in selectedAuthor.author.foundational_axioms" :key="i">
                {{ ax }}
              </li>
            </ul>
          </section>

          <section v-if="selectedAuthor.works.length">
            <h3>Tác phẩm ({{ selectedAuthor.works.length }})</h3>
            <ul class="work-list">
              <li v-for="w in selectedAuthor.works" :key="w.work_id">
                <b>{{ w.title_vi }}</b>
                <span v-if="w.title_zh" class="zh">{{ w.title_zh }}</span>
                <span class="role">[{{ w.role }}]</span>
                <span v-if="w.corpus_id" class="corpus">✅ trong thư viện</span>
                <span v-else class="missing">⏳ chưa có</span>
                <div v-if="w.notes" class="note">{{ w.notes }}</div>
              </li>
            </ul>
          </section>

          <section v-if="selectedAuthor.methods.length">
            <h3>Phương pháp ({{ selectedAuthor.methods.length }})</h3>
            <ul class="method-list">
              <li v-for="m in selectedAuthor.methods" :key="m.method_id">
                <b>{{ m.name_vi }}</b>
                <span v-if="m.name_zh" class="zh">{{ m.name_zh }}</span>
                <span class="domain">[{{ m.domain }}]</span>
                <div v-if="m.notes" class="note">{{ m.notes }}</div>
              </li>
            </ul>
          </section>

          <section v-if="selectedAuthor.passages.length">
            <h3>Đoạn văn ({{ selectedAuthor.passages.length }})</h3>
            <ul class="passage-list">
              <li v-for="p in selectedAuthor.passages" :key="p.passage_id">
                <div class="anchor">
                  📜 {{ p.corpus_id }} · trang {{ p.page_start }}<span v-if="p.page_end !== p.page_start">–{{ p.page_end }}</span>
                </div>
                <div class="topic"><b>{{ p.topic }}</b></div>
                <pre>{{ p.raw_text }}</pre>
                <div v-if="p.summary_50w" class="summary">💡 {{ p.summary_50w }}</div>
              </li>
            </ul>
          </section>
        </template>
      </main>
    </div>

    <!-- ── CONCEPTS ─────────────────────────────────────────────────── -->
    <div v-else-if="activeSubTab === 'concepts'" class="wv-concepts">
      <!-- Filter bar -->
      <div class="concept-filters">
        <input v-model="conceptFilter" placeholder="🔍 Tìm theo tên / Hán tự / từ khóa…" class="filter-input" />
        <div class="filter-row">
          <span class="filter-label">Trường phái:</span>
          <button v-for="s in allSchools" :key="s"
                  :class="['school-btn', { active: schoolFilter === s }]"
                  :style="s !== 'all' ? { borderColor: SCHOOL_COLOR[s] || 'var(--read-text-dim)',
                                          color: schoolFilter === s ? 'var(--read-heading)' : (SCHOOL_COLOR[s] || 'var(--read-text-dim)'),
                                          background: schoolFilter === s ? `color-mix(in srgb, ${SCHOOL_COLOR[s] || 'var(--read-text-dim)'} 18%, transparent)` : 'transparent' } : {}"
                  @click="schoolFilter = s">
            {{ s === 'all' ? `Tất cả (${concepts.length})` : `${SCHOOL_LABEL[s] || s} (${concepts.filter(c=>(c.school||'universal')===s).length})` }}
          </button>
        </div>
        <div class="filter-row" v-if="allCategories.length > 2">
          <span class="filter-label">Loại:</span>
          <select v-model="categoryFilter" class="cat-select">
            <option value="all">Tất cả loại</option>
            <option v-for="cat in allCategories.filter(c=>c!=='all')" :key="cat" :value="cat">{{ cat }}</option>
          </select>
          <span class="result-count">{{ filteredConcepts.length }} khái niệm</span>
        </div>
      </div>

      <div class="concept-grid">
        <div v-for="c in filteredConcepts" :key="c.concept_id" class="concept-card"
             :style="{ borderLeftColor: SCHOOL_COLOR[c.school || 'universal'] || 'var(--read-jade)' }">
          <div class="concept-head">
            <b>{{ c.canonical_vi }}</b>
            <span v-if="c.canonical_zh" class="zh">{{ c.canonical_zh }}</span>
            <span v-if="c.school && c.school !== 'universal'"
                  class="school-tag"
                  :style="{ background: `color-mix(in srgb, ${SCHOOL_COLOR[c.school] || 'var(--read-text-dim)'} 14%, transparent)`,
                             color: SCHOOL_COLOR[c.school] || 'var(--read-text-dim)',
                             borderColor: `color-mix(in srgb, ${SCHOOL_COLOR[c.school] || 'var(--read-text-dim)'} 35%, transparent)` }">
              {{ SCHOOL_LABEL[c.school] || c.school }}
            </span>
            <span v-if="c.category" class="cat-tag">{{ c.category }}</span>
          </div>
          <div v-if="c.short_note" class="note">{{ c.short_note }}</div>
        </div>
      </div>
    </div>

    <!-- ── METHODS ──────────────────────────────────────────────────── -->
    <div v-else-if="activeSubTab === 'methods'" class="wv-methods">
      <div v-for="m in allMethods" :key="m.method_id" class="method-card">
        <div class="method-head">
          <b>{{ m.name_vi }}</b>
          <span v-if="m.name_zh" class="zh">{{ m.name_zh }}</span>
          <span class="domain-pill">[{{ m.domain }}]</span>
        </div>
        <div v-if="m.notes" class="note">{{ m.notes }}</div>
      </div>
    </div>

    <!-- ── PASSAGES ─────────────────────────────────────────────────── -->
    <div v-else-if="activeSubTab === 'passages'" class="wv-passages">
      <div v-for="p in allPassages" :key="p.passage_id" class="passage-card">
        <div class="anchor">
          📜 {{ p.corpus_id }} · trang {{ p.page_start }}<span v-if="p.page_end !== p.page_start">–{{ p.page_end }}</span>
        </div>
        <div class="topic"><b>{{ p.topic }}</b></div>
        <pre>{{ p.raw_text }}</pre>
        <div v-if="p.summary_50w" class="summary">💡 {{ p.summary_50w }}</div>
      </div>
    </div>

    <!-- ⭐ Đồ Giải — sách số 2 của Thầy -->
    <div v-else-if="activeSubTab === 'dogiai'" class="wv-dogiai">
      <DoGiaiPanel />
    </div>

    <!-- 📅 Chọn ngày tốt — Bát Tự + Mai Hoa -->
    <div v-else-if="activeSubTab === 'auspicious'" class="wv-auspicious">
      <AuspiciousDayPanel />
    </div>
  </div>
</template>

<style scoped>
.master-view {
  padding: 1rem;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  color: var(--read-text);
}

.wv-header h2 { margin: 0 0 0.4rem; }
.wv-stats {
  display: flex;
  gap: 1rem;
  font-size: 0.85rem;
  color: var(--read-text-dim);
  flex-wrap: wrap;
}
.wv-stats b { color: var(--read-han); }

.wv-tabs {
  display: flex;
  gap: 0.25rem;
  margin: 0.75rem 0;
  border-bottom: 1px solid var(--read-border);
}
.wv-tabs button {
  background: transparent;
  color: var(--read-text-dim);
  border: none;
  padding: 0.5rem 0.85rem;
  cursor: pointer;
  border-bottom: 2px solid transparent;
}
.wv-tabs button.active {
  color: var(--read-han);
  border-bottom-color: var(--read-han);
}

.wv-body {
  display: grid;
  grid-template-columns: 280px 1fr;
  gap: 1rem;
  flex: 1;
  overflow: hidden;
}

.lineage-tree {
  overflow-y: auto;
  padding-right: 0.5rem;
}
.tier { margin-bottom: 1rem; }
.tier h3 {
  font-size: 0.78rem;
  margin: 0 0 0.4rem;
  padding-left: 0.5rem;
  border-left: 3px solid var(--read-border);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--read-text-soft);
}
.tier ul { list-style: none; padding: 0; margin: 0; }
.tier li {
  display: flex;
  align-items: center;
  gap: 0.4rem;
  padding: 0.35rem 0.5rem;
  border-radius: 4px;
  cursor: pointer;
  font-size: 0.85rem;
}
.tier li:hover { background: var(--read-cite-bg); }
.tier li.selected { background: rgba(251, 191, 36, 0.15); }
.dot {
  width: 8px; height: 8px;
  border-radius: 50%;
  flex-shrink: 0;
}
.name { font-weight: 500; }
.zh { color: var(--read-text-dim); font-size: 0.85em; margin-left: 0.3rem; }
.years { color: var(--read-text-faint); font-size: 0.75rem; margin-left: auto; }

.author-detail {
  overflow-y: auto;
  background: var(--read-overlay-subtle);
  border-radius: 6px;
  padding: 1rem;
}
.author-detail h2 { margin: 0 0 0.3rem; color: var(--read-text); }
.author-detail .meta {
  display: flex;
  gap: 0.6rem;
  margin: 0 0 0.6rem;
  color: var(--read-text-dim);
  font-size: 0.85rem;
  align-items: center;
}
.tier-pill {
  padding: 0.15rem 0.5rem;
  border-radius: 3px;
  color: #140f0a;
  font-weight: 600;
  font-size: 0.75rem;
}
.bio {
  color: var(--read-text-soft);
  font-size: 0.9rem;
  margin: 0 0 1rem;
  line-height: 1.5;
}
.author-detail h3 {
  font-size: 0.85rem;
  color: var(--read-han);
  margin: 0.75rem 0 0.4rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}
.axiom-list, .work-list, .method-list, .passage-list {
  list-style: none;
  padding: 0;
  margin: 0;
}
.axiom-list li {
  padding: 0.4rem 0.75rem;
  background: rgba(251, 191, 36, 0.08);
  border-left: 2px solid var(--read-han);
  margin-bottom: 0.3rem;
  border-radius: 3px;
  color: #fef3c7;
  font-size: 0.88rem;
}
.work-list li, .method-list li {
  padding: 0.5rem 0.75rem;
  background: var(--read-overlay-subtle);
  border-radius: 4px;
  margin-bottom: 0.35rem;
  font-size: 0.88rem;
}
.role, .domain {
  font-size: 0.75rem;
  color: var(--read-text-dim);
  margin-left: 0.3rem;
}
.corpus { color: var(--read-green); font-size: 0.75rem; margin-left: 0.5rem; }
.missing { color: var(--read-red); font-size: 0.75rem; margin-left: 0.5rem; }
.note {
  color: var(--read-text-dim);
  font-size: 0.8rem;
  margin-top: 0.2rem;
  font-style: italic;
}
.passage-list li {
  padding: 0.6rem 0.75rem;
  background: var(--read-overlay-subtle);
  border-radius: 4px;
  margin-bottom: 0.5rem;
}
.anchor { font-size: 0.75rem; color: var(--read-text-faint); margin-bottom: 0.2rem; }
.topic { color: var(--read-text-soft); margin-bottom: 0.4rem; }
pre {
  white-space: pre-wrap;
  font-family: inherit;
  font-size: 0.85rem;
  color: var(--read-text);
  background: transparent;
  margin: 0;
}
.summary {
  margin-top: 0.4rem;
  color: var(--read-jade-soft);
  font-size: 0.82rem;
  font-style: italic;
}

/* Concepts grid */
.wv-concepts { flex: 1; overflow-y: auto; }
.concept-filters { margin-bottom: 0.75rem; }
.filter-input {
  width: 100%;
  padding: 0.5rem 0.75rem;
  background: var(--read-overlay-subtle);
  border: 1px solid var(--read-border);
  color: var(--read-text);
  border-radius: 4px;
  margin-bottom: 0.5rem;
  box-sizing: border-box;
}
.filter-row {
  display: flex; align-items: center; gap: 0.4rem; flex-wrap: wrap;
  margin-bottom: 0.4rem;
}
.filter-label { font-size: 0.7rem; color: var(--read-text-dim); white-space: nowrap; }
.school-btn {
  font-size: 0.7rem; padding: 0.15rem 0.5rem; border-radius: 3px;
  border: 1px solid rgba(255,255,255,0.2); color: var(--read-text-dim);
  background: transparent; cursor: pointer;
  transition: background 0.15s, color 0.15s;
}
.school-btn.active { border-color: var(--read-rule); color: var(--read-han); background: var(--read-cite-bg); }
.cat-select {
  font-size: 0.7rem; padding: 0.15rem 0.4rem;
  background: var(--read-overlay-subtle); border: 1px solid var(--read-border-strong);
  color: var(--read-text); border-radius: 3px; cursor: pointer;
}
.result-count { font-size: 0.65rem; color: var(--read-text-faint); margin-left: auto; }
.concept-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 0.5rem;
}
.concept-card {
  background: var(--read-overlay-subtle);
  border-radius: 4px;
  padding: 0.6rem 0.75rem;
  border-left: 2px solid var(--read-rule);
}
.concept-head { display: flex; align-items: center; flex-wrap: wrap; gap: 0.3rem; margin-bottom: 0.25rem; }
.concept-head b { color: var(--read-text); }
.school-tag, .cat-tag {
  font-size: 0.6rem; padding: 0.1rem 0.35rem; border-radius: 2px;
  border: 1px solid; white-space: nowrap;
}
.cat-tag { background: var(--read-overlay-hover); color: var(--read-text-dim); border-color: var(--read-border); }
.source { font-size: 0.7rem; color: var(--read-text-faint); margin-top: 0.3rem; }

/* Methods grid */
.wv-methods, .wv-passages { flex: 1; overflow-y: auto; }
.method-card, .passage-card {
  background: var(--read-overlay-subtle);
  padding: 0.75rem;
  border-radius: 4px;
  margin-bottom: 0.5rem;
}
.method-head { margin-bottom: 0.3rem; }
.domain-pill {
  display: inline-block;
  padding: 0.1rem 0.4rem;
  background: var(--read-cite-bg);
  color: var(--read-jade-soft);
  border-radius: 3px;
  font-size: 0.7rem;
  margin-left: 0.4rem;
}

.placeholder {
  padding: 2rem;
  text-align: center;
  color: var(--read-text-faint);
}
</style>
