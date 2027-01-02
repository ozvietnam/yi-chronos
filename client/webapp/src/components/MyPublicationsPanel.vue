<script setup>
/**
 * MyPublicationsPanel — Hồ sơ kết quả sinh thành của user.
 *
 * List tất cả bản đã gen (Phê mệnh sâu, CDK 12 cung, Đại Hạn, Lưu Niên, Tổng đoán, Master).
 * Download PDF/DOCX/MD. Share via token. Archive. View stats.
 */
import { ref, computed, nextTick, onMounted, onBeforeUnmount } from "vue";
import { isOwner, sessionToken } from "../stores/authStore.js";
import { persons, personLabel, relationshipLabel } from "../stores/userDataStore.js";

const data = ref(null);
const shares = ref([]);
const loading = ref(false);
const error = ref("");
const notice = ref("");
const filterPerson = ref("");
const showShareModal = ref(null);
const pubModalRef = ref(null);
const pubModalCloseRef = ref(null);
let pubPrevFocusEl = null;
const shareNote = ref("");
const shareExpiresIn = ref(7);
const shareMaxAccesses = ref(null);
const lastShareLink = ref("");
const confirmArchiveId = ref(null);
const confirmRevokeId = ref(null);
const origin = computed(() => (typeof window !== "undefined" ? window.location.origin : ""));
let loadSeq = 0;
let alive = true;
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

function authHeaders(json = false) {
  const h = json ? { "Content-Type": "application/json" } : {};
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

function showNotice(msg, isError = false) {
  if (isError) { error.value = msg; notice.value = ""; }
  else { notice.value = msg; error.value = ""; setTimeout(() => { if (notice.value === msg) notice.value = ""; }, 3500); }
}

function personDisplayLabel(pk) {
  const hit = (persons.value || []).find((p) => p.person_key === pk);
  if (hit) return personLabel(hit);
  return relationshipLabel(pk);
}

async function loadAll() {
  const seq = ++loadSeq;
  loading.value = true;
  error.value = "";
  try {
    const url = filterPerson.value
      ? `/api/user/publications?person_key=${encodeURIComponent(filterPerson.value)}`
      : '/api/user/publications';
    const r = await fetch(url, { headers: authHeaders(), credentials: 'include' });
    if (!alive || seq !== loadSeq) return;
    if (!r.ok) {
      error.value = r.status === 401
        ? "Phiên đăng nhập chưa hợp lệ hoặc đã hết hạn. Vui lòng đăng nhập lại."
        : `Chưa tải được danh sách bài luận (mã ${r.status}).`;
      return;
    }
    let raw = null;
    try { raw = await r.json(); } catch { raw = null; }
    if (!alive || seq !== loadSeq) return;
    const d = asPlainObj(raw);
    if (!d || !Array.isArray(d.publications)) {
      error.value = "Chưa tải được danh sách bài luận. Xin thử lại.";
      return;
    }
    data.value = {
      ...d,
      publications: d.publications.filter(asPlainObj),
    };
    const sr = await fetch('/api/user/publications/shares/mine', { headers: authHeaders(), credentials: 'include' });
    if (!alive || seq !== loadSeq) return;
    if (sr.ok) {
      let sRaw = null;
      try { sRaw = await sr.json(); } catch { sRaw = null; }
      if (!alive || seq !== loadSeq) return;
      const sd = asPlainObj(sRaw);
      if (sd && Array.isArray(sd.shares)) shares.value = sd.shares.filter(asPlainObj);
    }
  } catch {
    if (alive && seq === loadSeq) error.value = "Mạng bị gián đoạn. Xin thử lại.";
  } finally {
    if (alive && seq === loadSeq) loading.value = false;
  }
}

function fileURL(pubId, fmt) {
  return `/api/user/publications/${encodeURIComponent(pubId)}/file/${encodeURIComponent(fmt)}`;
}

async function downloadFile(pubId, fmt) {
  const url = fileURL(pubId, fmt);
  const r = await fetch(url, { headers: authHeaders(), credentials: 'include' });
  if (!r.ok) {
    showNotice(`Không tải được tệp (mã ${r.status}).`, true);
    return;
  }
  const blob = await r.blob();
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  const cd = r.headers.get('content-disposition');
  let fname = `publication_${pubId}.${fmt}`;
  if (cd) {
    const m = cd.match(/filename="?([^";]+)"?/);
    if (m) fname = m[1];
  }
  a.download = fname;
  a.click();
  URL.revokeObjectURL(a.href);
}

async function archive(pubId) {
  if (confirmArchiveId.value !== pubId) {
    confirmArchiveId.value = pubId;
    return;
  }
  confirmArchiveId.value = null;
  const r = await fetch(`/api/user/publications/${encodeURIComponent(pubId)}/archive`, {
    method: 'POST', headers: authHeaders(), credentials: 'include',
  });
  if (r.ok) {
    showNotice("Đã cất bài luận vào kho lưu trữ.");
    loadAll();
  } else {
    showNotice("Không lưu trữ được bản này.", true);
  }
}

async function openShareModal(pub) {
  pubPrevFocusEl = document.activeElement instanceof HTMLElement ? document.activeElement : null;
  showShareModal.value = pub;
  shareNote.value = "";
  shareExpiresIn.value = 7;
  shareMaxAccesses.value = null;
  lastShareLink.value = "";
  await nextTick();
  pubModalCloseRef.value?.focus();
}

function closeShareModal() {
  showShareModal.value = null;
  const prev = pubPrevFocusEl;
  pubPrevFocusEl = null;
  if (prev && typeof prev.focus === "function" && prev.isConnected) {
    nextTick(() => prev.focus());
  }
}

async function createShare() {
  const pub = showShareModal.value;
  if (!pub) return;
  const r = await fetch('/api/user/publications/share', {
    method: 'POST',
    headers: authHeaders(true),
    credentials: 'include',
    body: JSON.stringify({
      publication_id: pub.id,
      expires_in_days: shareExpiresIn.value || null,
      max_accesses: shareMaxAccesses.value || null,
      note: shareNote.value || null,
    }),
  });
  let raw = null;
  try { raw = await r.json(); } catch { raw = null; }
  if (!alive) return;
  const d = asPlainObj(raw);
  if (r.ok && d?.ok && typeof d.token === "string" && d.token.trim()) {
    const fullUrl = `${origin.value}/api/share/${encodeURIComponent(d.token.trim())}`;
    lastShareLink.value = fullUrl;
    loadAll();
  } else {
    const msg = (typeof d?.error === "string" && d.error) || (typeof d?.detail === "string" && d.detail) || r.status;
    showNotice('Không tạo được đường dẫn chia sẻ: ' + msg, true);
  }
}

async function revokeShare(shareId) {
  if (confirmRevokeId.value !== shareId) {
    confirmRevokeId.value = shareId;
    return;
  }
  confirmRevokeId.value = null;
  const r = await fetch(`/api/user/publications/shares/${encodeURIComponent(shareId)}`, {
    method: 'DELETE', headers: authHeaders(), credentials: 'include',
  });
  if (r.ok) {
    showNotice("Đã hủy đường dẫn chia sẻ.");
    loadAll();
  } else {
    showNotice("Không hủy được đường dẫn chia sẻ.", true);
  }
}

function copyLink(url) {
  navigator.clipboard.writeText(url)
    .then(() => showNotice("Đã sao chép đường dẫn chia sẻ."))
    .catch(() => showNotice("Trình duyệt không cho sao chép tự động.", true));
}

function fmtCost(v) {
  const n = Number(v);
  return Number.isFinite(n) ? n.toFixed(4) : "0";
}

function formatDate(unix) {
  if (!unix) return '?';
  return new Date(unix * 1000).toLocaleString('vi-VN');
}

function formatBytes(chars) {
  if (chars > 1000) return `${(chars / 1000).toFixed(1).replace('.', ',')} nghìn chữ`;
  return `${chars} chữ`;
}

const personKeys = computed(() => {
  const set = new Set((data.value?.publications || []).map(p => p.person_key));
  return Array.from(set);
});

const visiblePublications = computed(() => {
  if (!data.value?.publications) return [];
  return filterPerson.value
    ? data.value.publications.filter(p => p.person_key === filterPerson.value)
    : data.value.publications;
});

const FOCUSABLE_SEL = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';

function onEsc(e) {
  if (!showShareModal.value) return;
  if (e.key === "Escape") {
    e.preventDefault();
    closeShareModal();
    return;
  }
  if (e.key === "Tab" && pubModalRef.value) {
    const items = [...pubModalRef.value.querySelectorAll(FOCUSABLE_SEL)];
    if (!items.length) return;
    const first = items[0];
    const last = items[items.length - 1];
    if (e.shiftKey && (document.activeElement === first || !pubModalRef.value.contains(document.activeElement))) {
      e.preventDefault();
      last.focus();
    } else if (!e.shiftKey && (document.activeElement === last || !pubModalRef.value.contains(document.activeElement))) {
      e.preventDefault();
      first.focus();
    }
  }
}

onMounted(() => {
  document.addEventListener("keydown", onEsc);
  loadAll();
});
onBeforeUnmount(() => {
  alive = false;
  loadSeq += 1;
  document.removeEventListener("keydown", onEsc);
});
</script>

<template>
  <section class="pub-panel reading-surface">
    <header class="pub-head">
      <div>
        <h2>Các bài luận đã lưu</h2>
        <p class="pub-sub">
          Tải về bản PDF, Word hoặc tạo đường dẫn chia sẻ cho người thân.
        </p>
      </div>
      <button class="pub-refresh" @click="loadAll" :disabled="loading">
        {{ loading ? 'Đang tải…' : 'Làm mới' }}
      </button>
    </header>

    <!-- Stats -->
    <div v-if="data?.stats" class="pub-stats">
      <div class="pub-stat-card">
        <small>Tổng bài luận</small>
        <strong>{{ data.stats.publication_count }}</strong>
      </div>
      <div class="pub-stat-card">
        <small>Tổng số chữ</small>
        <strong>{{ data.stats.total_chars > 1000 ? (data.stats.total_chars / 1000).toFixed(1) + 'k' : data.stats.total_chars }}</strong>
      </div>
      <div v-if="isOwner" class="pub-stat-card">
        <small>Tổng chi phí</small>
        <strong>${{ fmtCost(data.stats.total_cost_usd) }}</strong>
      </div>
      <div class="pub-stat-card">
        <small>Người được luận</small>
        <strong>{{ data.stats.person_count }}</strong>
      </div>
    </div>

    <!-- Person filter -->
    <div v-if="personKeys.length > 1" class="pub-filter">
      <span>Lọc theo người:</span>
      <button :class="{ active: !filterPerson }" @click="filterPerson = ''; loadAll()">Tất cả</button>
      <button v-for="pk in personKeys" :key="pk"
              :class="{ active: filterPerson === pk }"
              @click="filterPerson = pk; loadAll()">
        {{ personDisplayLabel(pk) }}
      </button>
    </div>

    <p v-if="loading" class="pub-loading">Đang tải…</p>
    <p v-if="notice" class="pub-notice">{{ notice }}</p>
    <p v-if="error" class="pub-error" role="alert">{{ error }}</p>
    <p v-if="!loading && !visiblePublications.length" class="pub-empty">
      Chưa có bài nào. Hãy mở mục Sổ tay chuyên sâu hoặc Tử Vi để soạn bài đầu tiên.
    </p>

    <!-- Publication cards -->
    <div class="pub-grid">
      <article v-for="pub in visiblePublications" :key="pub.id"
               :class="['pub-card', pub.pub_type === 'master' && 'is-master']">
        <header class="pub-card-head">
          <div>
            <h3>{{ pub.title }}</h3>
            <small>
              {{ personDisplayLabel(pub.person_key) }} ·
              {{ formatBytes(pub.total_chars || 0) }}<template v-if="isOwner"> · ${{ fmtCost(pub.cost_usd) }}</template>
            </small>
          </div>
          <span v-if="pub.pub_type === 'master'" class="pub-master-badge">BẢN TỔNG HỢP</span>
        </header>
        <div class="pub-meta">
          <small>{{ formatDate(pub.generated_at) }}</small>
          <small v-if="isOwner && pub.provider">{{ pub.provider }} ({{ pub.model || '?' }})</small>
          <small v-if="pub.version">{{ pub.version }}</small>
        </div>
        <div class="pub-actions">
          <button v-if="pub.formats?.pdf" class="pub-btn pub-btn-pdf"
                  @click="downloadFile(pub.id, 'pdf')">
            Tải PDF
          </button>
          <button v-if="pub.formats?.docx" class="pub-btn pub-btn-docx"
                  @click="downloadFile(pub.id, 'docx')">
            Tải Word
          </button>
          <button v-if="pub.formats?.md" class="pub-btn pub-btn-md"
                  @click="downloadFile(pub.id, 'md')">
            Markdown
          </button>
          <button v-if="pub.formats?.json" class="pub-btn pub-btn-json"
                  @click="downloadFile(pub.id, 'json')">
            JSON
          </button>
          <button class="pub-btn pub-btn-share" @click="openShareModal(pub)">
            Chia sẻ
          </button>
          <button class="pub-btn pub-btn-archive" @click="archive(pub.id)">
            {{ confirmArchiveId === pub.id ? 'Xác nhận cất' : 'Lưu trữ' }}
          </button>
          <button v-if="confirmArchiveId === pub.id" class="pub-btn" @click="confirmArchiveId = null">
            Hủy
          </button>
        </div>
      </article>
    </div>

    <!-- Active shares -->
    <section v-if="shares.length" class="pub-shares">
      <h3>Đường dẫn đang chia sẻ ({{ shares.length }})</h3>
      <article v-for="s in shares" :key="s.id" class="pub-share-card">
        <div class="pub-share-info">
          <strong>{{ s.pub_title }}</strong>
          <small>{{ personDisplayLabel(s.person_key) }} · {{ s.access_count }} lượt xem{{ s.max_accesses ? '/' + s.max_accesses : '' }}</small>
          <small v-if="s.expires_at">Hết hạn: {{ formatDate(s.expires_at) }}</small>
          <small v-if="s.note">{{ s.note }}</small>
        </div>
        <div class="pub-share-actions">
          <code class="pub-share-link">{{ origin }}{{ s.share_url }}</code>
          <button @click="copyLink(origin + s.share_url)">Sao chép</button>
          <button class="danger" @click="revokeShare(s.id)">
            {{ confirmRevokeId === s.id ? 'Xác nhận hủy' : 'Hủy' }}
          </button>
          <button v-if="confirmRevokeId === s.id" @click="confirmRevokeId = null">Thôi</button>
        </div>
      </article>
    </section>

    <!-- Share modal -->
    <Teleport to="body">
      <div v-if="showShareModal" class="pub-modal-bg" @click.self="closeShareModal">
        <div
          ref="pubModalRef"
          class="pub-modal"
          role="dialog"
          aria-modal="true"
          aria-labelledby="pub-share-modal-title"
        >
          <button ref="pubModalCloseRef" type="button" class="pub-modal-close" aria-label="Đóng" @click="closeShareModal">✕</button>
          <h3 id="pub-share-modal-title">Chia sẻ: {{ showShareModal.title }}</h3>
          <label>Hết hạn sau (ngày):
            <input type="number" v-model.number="shareExpiresIn" min="0" placeholder="7 (mặc định)" />
            <small>Để 0 = không hết hạn</small>
          </label>
          <label>Số lượt xem tối đa:
            <input type="number" v-model.number="shareMaxAccesses" placeholder="Để trống = không giới hạn" />
          </label>
          <label>Ghi chú (tùy chọn):
            <input type="text" v-model="shareNote" placeholder="Ví dụ: Gửi người thân" />
          </label>
          <button class="pub-modal-create" @click="createShare">Tạo đường dẫn chia sẻ</button>
          <div v-if="lastShareLink" class="pub-modal-result">
            <strong>Đã tạo đường dẫn:</strong>
            <code>{{ lastShareLink }}</code>
            <button @click="copyLink(lastShareLink)">Sao chép</button>
          </div>
        </div>
      </div>
    </Teleport>
  </section>
</template>

<style scoped>
.pub-panel {
  padding: 16px 0 24px;
  max-width: 1100px;
  margin: 0 auto;
  background: transparent;
  color: var(--read-text);
}
.pub-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  gap: 14px; margin-bottom: 18px; flex-wrap: wrap;
}
.pub-head h2 { margin: 0; font-family: var(--font-display); color: var(--read-heading); font-size: 1.4rem; }
.pub-sub { margin: 4px 0 0; color: var(--read-text-dim); font-size: 0.9rem; }
.pub-refresh {
  min-height: 40px; padding: 6px 14px;
  background: transparent; color: var(--read-heading);
  border: 1px solid var(--read-border);
  border-radius: 6px; cursor: pointer; font-size: 0.875rem; font-weight: 600;
}
.pub-refresh:hover:not(:disabled) { border-color: var(--read-rule); background: var(--read-cite-bg); }
.pub-stats {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px; margin-bottom: 16px;
}
.pub-stat-card {
  padding: 12px 14px; background: var(--read-surface);
  border: 1px solid var(--read-border); border-radius: 8px;
  text-align: center;
}
.pub-stat-card small { display: block; color: var(--read-text-dim); font-size: 0.8125rem; }
.pub-stat-card strong { display: block; font-family: var(--font-display); color: var(--read-heading); font-size: 1.4rem; margin-top: 4px; font-variant-numeric: tabular-nums; }

.pub-filter {
  display: flex; gap: 6px; flex-wrap: wrap; align-items: center;
  margin-bottom: 14px; font-size: 0.875rem;
}
.pub-filter span { color: var(--read-text-dim); }
.pub-filter button {
  min-height: 36px; padding: 4px 12px; background: transparent;
  color: var(--read-text); border: 1px solid var(--read-border);
  border-radius: 6px; cursor: pointer; font-size: 0.84rem;
}
.pub-filter button.active {
  background: var(--read-cite-bg); color: var(--read-heading);
  border-color: var(--read-rule); font-weight: 600;
}

.pub-loading, .pub-error, .pub-empty, .pub-notice {
  padding: 12px 14px; text-align: center;
  color: var(--read-text-dim); font-size: 0.9rem;
}
.pub-error { color: var(--read-red); background: var(--read-vermilion-soft); border-radius: 6px; }
.pub-notice { color: var(--read-green); background: var(--read-note-bg); border-radius: 6px; }

.pub-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 14px;
}
.pub-card {
  padding: 16px; background: var(--read-surface);
  border: 1px solid var(--read-border); border-radius: 8px;
  transition: border-color 160ms ease;
}
.pub-card:hover { border-color: var(--read-rule); }
.pub-card.is-master {
  border-color: var(--read-rule); border-width: 1px;
  border-left: 3px solid var(--accent-gold);
  background: var(--read-cite-bg);
}
.pub-card-head {
  display: flex; justify-content: space-between; align-items: flex-start;
  gap: 8px; margin-bottom: 8px;
}
.pub-card h3 { margin: 0; font-family: var(--font-display); color: var(--read-heading); font-size: 1.05rem; line-height: 1.35; }
.pub-card-head small { color: var(--read-text-dim); font-size: 0.8125rem; }
.pub-master-badge {
  padding: 2px 8px; background: var(--read-btn-bg); color: var(--read-btn-fg);
  border-radius: 4px; font-size: 0.72rem; font-weight: 700;
}
.pub-meta {
  display: flex; gap: 12px; flex-wrap: wrap;
  margin-bottom: 12px; font-size: 0.8125rem;
  color: var(--read-text-dim); font-variant-numeric: tabular-nums;
}
.pub-actions {
  display: flex; flex-wrap: wrap; gap: 6px;
}
.pub-btn {
  min-height: 36px; padding: 5px 11px; border-radius: 6px; cursor: pointer;
  font-size: 0.84rem; font-weight: 600;
  background: transparent; color: var(--read-text);
  border: 1px solid var(--read-border);
  transition: border-color 140ms ease, background-color 140ms ease;
}
.pub-btn:hover { border-color: var(--read-rule); background: var(--read-cite-bg); }
.pub-btn-pdf { color: var(--read-heading); border-color: var(--read-rule); }
.pub-btn-docx { color: var(--read-text); }
.pub-btn-md { color: var(--read-text); }
.pub-btn-json { color: var(--read-text-dim); }
.pub-btn-share { background: var(--read-btn-bg); color: var(--read-btn-fg); border-color: var(--read-btn-bg); }
.pub-btn-archive { color: var(--read-text-dim); }

.pub-shares {
  margin-top: 22px; padding-top: 16px;
  border-top: 1px solid var(--read-border);
}
.pub-shares h3 { font-family: var(--font-display); color: var(--read-heading); font-size: 1.1rem; margin: 0 0 10px; }
.pub-share-card {
  padding: 12px 14px; margin-bottom: 8px;
  background: var(--read-surface);
  border: 1px solid var(--read-border); border-radius: 8px;
  display: flex; justify-content: space-between; align-items: center;
  gap: 10px; flex-wrap: wrap;
}
.pub-share-info strong { display: block; color: var(--read-heading); font-size: 0.9rem; }
.pub-share-info small { display: block; color: var(--read-text-dim); font-size: 0.8125rem; }
.pub-share-actions { display: flex; gap: 6px; align-items: center; }
.pub-share-link {
  padding: 4px 8px; background: var(--read-bg-soft);
  color: var(--read-text); font-size: 0.8125rem; border-radius: 4px;
  font-family: ui-monospace, monospace; max-width: 240px; overflow: hidden;
  text-overflow: ellipsis; white-space: nowrap;
}
.pub-share-actions button {
  min-height: 34px; padding: 4px 10px; background: transparent; color: var(--read-heading);
  border: 1px solid var(--read-border); border-radius: 5px;
  font-size: 0.8125rem; cursor: pointer;
}
.pub-share-actions button.danger {
  color: var(--read-red); border-color: var(--read-red);
}

.pub-modal-bg {
  position: fixed; inset: 0; background: rgba(0,0,0,0.72);
  display: flex; align-items: center; justify-content: center;
  z-index: 9999; padding: 16px;
}
.pub-modal {
  background: var(--read-surface); padding: 24px; border-radius: 10px;
  max-width: 500px; width: 100%;
  border: 1px solid var(--read-border);
  color: var(--read-text);
  position: relative;
}
.pub-modal-close {
  position: absolute; top: 10px; right: 12px;
  background: transparent; color: var(--read-text-dim);
  border: none; font-size: 20px; cursor: pointer;
}
.pub-modal h3 { font-family: var(--font-display); color: var(--read-heading); margin: 0 0 14px; font-size: 1.15rem; }
.pub-modal label {
  display: block; margin-bottom: 12px;
  color: var(--read-text-dim); font-size: 0.875rem;
}
.pub-modal label small {
  display: block; color: var(--read-text-faint);
  font-size: 0.78rem; margin-top: 2px;
}
.pub-modal input {
  width: 100%; margin-top: 4px; min-height: 40px;
  padding: 6px 10px; background: var(--read-bg-soft);
  color: var(--read-text); border: 1px solid var(--read-border);
  border-radius: 6px; font-size: 0.9rem;
}
.pub-modal-create {
  width: 100%; min-height: 44px; padding: 10px;
  background: var(--read-btn-bg);
  color: var(--read-btn-fg); font-weight: 700; border: 1px solid var(--read-btn-bg);
  border-radius: 8px; cursor: pointer; margin-top: 6px;
}
.pub-modal-result {
  margin-top: 14px; padding: 10px 12px;
  background: var(--read-note-bg);
  border-left: 2px solid var(--read-note-accent); border-radius: 0 6px 6px 0;
}
.pub-modal-result strong { display: block; color: var(--read-note-accent); font-size: 0.875rem; }
.pub-modal-result code {
  display: block; padding: 6px 8px; margin: 6px 0;
  background: var(--read-bg-soft); color: var(--read-text);
  border-radius: 4px; font-size: 0.8125rem; word-break: break-all;
}
.pub-modal-result button {
  padding: 6px 12px; background: var(--read-btn-bg); color: var(--read-btn-fg);
  border: none; border-radius: 5px; font-size: 0.84rem; font-weight: 600; cursor: pointer;
}
</style>
