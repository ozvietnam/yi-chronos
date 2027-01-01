<script setup>
/**
 * AtomVerifyPanel — Bàn duyệt Atoms (owner-only). Anh = chuyên gia duyệt đúng/sai
 * tri thức đã trích từ sách → bước confidence 0.85→0.98 (đúng) / 0.0 (sai). Nâng chất
 * MỌI môn. Wire vào workbench API có sẵn (api/atomization.py). 2026-06-26.
 */
import { ref, computed, onMounted } from "vue";
import { sessionToken } from "../stores/authStore.js";

const stats = ref(null);
const books = ref([]);
const book = ref("");          // book đang chọn
const sections = ref([]);
const section = ref(null);     // section đang chọn
const atoms = ref([]);
const onlyUnverified = ref(true);
const onlyDisputed = ref(false);
const licenseFilter = ref("all"); // all | PUBLIC-DOMAIN | NOI-BO
const loading = ref("");
const bulkBusy = ref(false);
const busyAtoms = ref(new Set());
const err = ref("");
let statsSeq = 0;

function setAtomBusy(id, on) {
  const s = new Set(busyAtoms.value);
  if (on) s.add(id);
  else s.delete(id);
  busyAtoms.value = s;
}

function authHeaders() {
  const h = { "Content-Type": "application/json" };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}
async function api(path, opts = {}) {
  const r = await fetch(`/api/atomization${path}`, {
    headers: authHeaders(), credentials: "include", ...opts,
  });
  if (!r.ok) throw new Error(`Lỗi ${r.status}`);
  const d = await r.json().catch(() => null);
  if (!d || typeof d !== "object") throw new Error("Dữ liệu không hợp lệ.");
  return d;
}

const pct = computed(() => {
  if (!stats.value || !stats.value.n_atomic_questions) return 0;
  const v = (stats.value.founder_verified_count || 0) + (stats.value.founder_rejected_count || 0);
  return Math.round((v / stats.value.n_atomic_questions) * 1000) / 10;
});
const shownAtoms = computed(() =>
  onlyUnverified.value ? atoms.value.filter((a) => a.founder_verified === 0) : atoms.value);
const filteredBooks = computed(() => {
  if (licenseFilter.value === "all") return books.value;
  return books.value.filter((b) => (b.license_scope || "NOI-BO") === licenseFilter.value);
});
const licenseCounts = computed(() => {
  let pd = 0; let nb = 0;
  for (const b of books.value) {
    if ((b.license_scope || "NOI-BO") === "PUBLIC-DOMAIN") pd += 1;
    else nb += 1;
  }
  return { all: books.value.length, pd, nb };
});

const BOOK_VI = {
  "trung-chau-tu-vi-dau-so-2": "Trung Châu Tử Vi — Quyển 2 (Vương Đình Chi)",
  "tu-vi-dau-so-toan-thu-vu-tai-luc": "Tử Vi Đẩu Số Toàn Thư (Vũ Tài Lục)",
  "tu-vi-ham-so": "Tử Vi Hàm Số",
  "tu-vi-nghiem-ly-toan-thu-thien-luong": "Tử Vi Nghiệm Lý (Thiên Lương)",
};
const bookVi = (b) => (typeof b === "object" && b ? (b.title_vi || BOOK_VI[b.book] || b.book) : (BOOK_VI[b] || b));
const isPublicDomain = (b) => (b?.license_scope || "NOI-BO") === "PUBLIC-DOMAIN";
const licenseLabel = (b) => (isPublicDomain(b) ? "Công cộng" : "Nội bộ");
const GHIM_VI = {
  nguyen_van: "Nguyên văn",
  gan_dung: "Gần đúng",
  dien_giai: "Diễn giải",
  khong_thay: "Không thấy",
  mat_neo: "Mất neo",
  rong: "Rỗng",
};
const ghimLabel = (k) => GHIM_VI[k] || "";
const STATUS_VI = { todo: "chưa làm", in_progress: "đang làm", done: "đã trích", verified: "đã duyệt" };

async function loadStats() {
  const sq = ++statsSeq;
  try {
    const d = await api("/stats");
    if (sq !== statsSeq) return;
    stats.value = !Array.isArray(d) ? d : null;
  } catch (e) { /* noop */ }
}
async function loadBooks() {
  loading.value = "books"; err.value = "";
  try {
    const d = await api("/books");
    if (!Array.isArray(d)) throw new Error("Danh sách sách không hợp lệ.");
    books.value = d;
  }
  catch (e) { err.value = String(e?.message || e); }
  finally { loading.value = ""; }
}
const DISPUTED_GHIMS = new Set(["khong_thay", "mat_neo", "rong"]);
const DEFAULT_LIMIT = 500;
const DISPUTED_LIMIT = 99;
const isDisputedAtom = (a, v = a.founder_verified) => v === -1 || DISPUTED_GHIMS.has(a.atom_ghim_loai);
const isTruncated = computed(() => {
  if (!section.value || loading.value === "atoms") return false;
  const lim = onlyDisputed.value ? DISPUTED_LIMIT : DEFAULT_LIMIT;
  const total = onlyDisputed.value ? (section.value.n_disputed || 0) : (section.value.n_atoms || 0);
  return atoms.value.length >= lim && total > atoms.value.length;
});
const emptyAtomsMsg = computed(() => {
  if (onlyDisputed.value && onlyUnverified.value) return "Không còn ca tranh biện chưa duyệt trong mục này.";
  if (onlyDisputed.value) return "Không có ca tranh biện nào trong mục này.";
  if (onlyUnverified.value) return "Không còn atom nào chưa duyệt trong mục này.";
  return "Không có atom nào trong mục này.";
});

function setLicenseFilter(val) {
  licenseFilter.value = val;
  selected.value = new Set();
  if (book.value && !filteredBooks.value.some((b) => b.book === book.value)) {
    secSeq += 1;
    atomSeq += 1;
    loading.value = "";
    book.value = "";
    sections.value = [];
    section.value = null;
    atoms.value = [];
  }
}
function onToggleUnverified() {
  selected.value = new Set();
}
async function onToggleDisputed() {
  if (onlyDisputed.value) onlyUnverified.value = false;
  await reloadAtoms();
}
function applyVerdictDelta(atom, prev, verdict, targetSec = section.value) {
  if (!targetSec || prev === verdict) return;
  if (prev === 1) targetSec.n_verified = Math.max(0, (targetSec.n_verified || 0) - 1);
  if (verdict === 1) targetSec.n_verified = (targetSec.n_verified || 0) + 1;
  if (prev === -1) targetSec.n_rejected = Math.max(0, (targetSec.n_rejected || 0) - 1);
  if (verdict === -1) targetSec.n_rejected = (targetSec.n_rejected || 0) + 1;
  const wasD = isDisputedAtom(atom, prev);
  const nowD = isDisputedAtom(atom, verdict);
  if (wasD && !nowD) targetSec.n_disputed = Math.max(0, (targetSec.n_disputed || 0) - 1);
  if (!wasD && nowD) targetSec.n_disputed = (targetSec.n_disputed || 0) + 1;
}

let secSeq = 0;
let atomSeq = 0;
async function pickBook(b) {
  const s = ++secSeq;
  atomSeq += 1;
  book.value = b; section.value = null; atoms.value = []; sections.value = []; selected.value = new Set();
  loading.value = "sections"; err.value = "";
  try {
    const d = await api(`/books/${encodeURIComponent(b)}/sections`);
    if (s !== secSeq) return;
    if (!Array.isArray(d)) throw new Error("Danh sách mục không hợp lệ.");
    sections.value = d;
  }
  catch (e) { if (s === secSeq) err.value = String(e?.message || e); }
  finally { if (s === secSeq) loading.value = ""; }
}
async function reloadAtoms() {
  if (!book.value || !section.value) return;
  const a = ++atomSeq;
  atoms.value = []; selected.value = new Set();
  loading.value = "atoms"; err.value = "";
  const qs = onlyDisputed.value
    ? `?disputed_only=true&limit=${DISPUTED_LIMIT}`
    : `?limit=${DEFAULT_LIMIT}`;
  try {
    const d = await api(
      `/books/${encodeURIComponent(book.value)}/sections/${encodeURIComponent(section.value.id)}/atoms${qs}`,
    );
    if (a !== atomSeq) return;
    if (!Array.isArray(d)) throw new Error("Danh sách atom không hợp lệ.");
    atoms.value = d;
  }
  catch (e) { if (a === atomSeq) err.value = String(e?.message || e); }
  finally { if (a === atomSeq) loading.value = ""; }
}
async function pickSection(s) {
  section.value = s;
  await reloadAtoms();
}
async function verify(atom, verdict) {
  if (bulkBusy.value || busyAtoms.value.has(atom.atom_id)) return;
  const prev = atom.founder_verified;
  const targetSec = section.value;
  const targetSeq = atomSeq;
  setAtomBusy(atom.atom_id, true);
  atom.founder_verified = verdict;           // optimistic
  try {
    await api(`/verify/${atom.atom_id}?verdict=${verdict}`, { method: "POST" });
    applyVerdictDelta(atom, prev, verdict, targetSec);
    loadStats();
  } catch (e) {
    atom.founder_verified = prev;            // rollback nếu lỗi
    if (atomSeq === targetSeq) err.value = String(e.message || e);
  } finally {
    setAtomBusy(atom.atom_id, false);
  }
}
// Chọn nhiều + duyệt HÀNG LOẠT (ui-ux-pro-max §Data Entry: duyệt từng cái mệt →
// multi-select + bulk action bar). Backend /verify-bulk có sẵn.
const selected = ref(new Set());
function toggleSel(id) {
  const s = new Set(selected.value);
  s.has(id) ? s.delete(id) : s.add(id);
  selected.value = s;
}
async function bulkVerify(verdict) {
  if (bulkBusy.value) return;
  const ids = [...selected.value].filter((id) => !busyAtoms.value.has(id));
  if (!ids.length) return;
  const idSet = new Set(ids);
  const targetSec = section.value;
  const targetSeq = atomSeq;
  const targetAtoms = atoms.value.filter((a) => idSet.has(a.atom_id));
  bulkBusy.value = true;
  try {
    await api(`/verify-bulk?verdict=${verdict}`, { method: "POST", body: JSON.stringify(ids) });
    targetAtoms.forEach((a) => {
      const prev = a.founder_verified;
      a.founder_verified = verdict;
      applyVerdictDelta(a, prev, verdict, targetSec);
    });
    if (atomSeq === targetSeq) selected.value = new Set();
    loadStats();
  } catch (e) {
    if (atomSeq === targetSeq) err.value = String(e.message || e);
  } finally {
    bulkBusy.value = false;
  }
}
const sid = (a) => {
  const s = a.subject_identifiers || {};
  return [s.sao, s.cung, s.chi, s.hoa].filter(Boolean).join(" · ");
};

onMounted(() => { loadStats(); loadBooks(); });
</script>

<template>
  <div class="atom-verify">
    <header class="av-head">
      <h2>📋 Bàn duyệt Atoms — hiệu chỉnh tri thức</h2>
      <p class="av-sub">Anh là <b>chuyên gia duyệt</b>: đọc tri thức máy trích từ sách → bấm
        <b>Đúng/Sai</b>. Đúng → độ tin cậy lên 0.98 (sage ưu tiên trích); Sai → loại khỏi luận giải.
        Nâng chất <b>mọi môn</b>.</p>
      <div v-if="stats" class="av-stats">
        <span class="av-stat"><b>{{ (stats.founder_verified_count || 0).toLocaleString() }}</b> đúng</span>
        <span class="av-stat av-rej"><b>{{ (stats.founder_rejected_count || 0).toLocaleString() }}</b> sai</span>
        <span class="av-stat av-mut">/ {{ (stats.n_atomic_questions || 0).toLocaleString() }} atoms</span>
        <div class="av-bar"><div class="av-bar-fill" :style="{ width: pct + '%' }"></div></div>
        <span class="av-stat av-mut">{{ pct }}% đã duyệt</span>
      </div>
    </header>

    <p v-if="err" class="av-err" role="alert">⚠ {{ err }}</p>

    <!-- Bộ lọc vách bản quyền + Chọn sách -->
    <div v-if="books.length" class="av-license-filter" role="group" aria-label="Lọc theo phạm vi bản quyền">
      <button type="button" class="av-pill" :class="{ on: licenseFilter === 'all' }" :aria-pressed="licenseFilter === 'all'" @click="setLicenseFilter('all')">
        Tất cả ({{ licenseCounts.all }})
      </button>
      <button type="button" class="av-pill" :class="{ on: licenseFilter === 'PUBLIC-DOMAIN' }" :aria-pressed="licenseFilter === 'PUBLIC-DOMAIN'" @click="setLicenseFilter('PUBLIC-DOMAIN')">
        Công cộng ({{ licenseCounts.pd }})
      </button>
      <button type="button" class="av-pill" :class="{ on: licenseFilter === 'NOI-BO' }" :aria-pressed="licenseFilter === 'NOI-BO'" @click="setLicenseFilter('NOI-BO')">
        Nội bộ ({{ licenseCounts.nb }})
      </button>
    </div>

    <div class="av-books">
      <button v-for="b in filteredBooks" :key="b.book" type="button"
        class="av-book" :class="{ on: book === b.book }" @click="pickBook(b.book)">
        <span class="av-book-top">
          <span class="av-book-ten">{{ bookVi(b) }}</span>
          <span class="av-badge" :class="isPublicDomain(b) ? 'bd-pd' : 'bd-nb'">{{ licenseLabel(b) }}</span>
        </span>
        <span class="av-book-n">
          {{ (b.n_atoms || 0).toLocaleString() }} atoms · {{ b.n_sections }} mục
          <template v-if="b.n_disputed"> · <b class="av-disp">{{ b.n_disputed }} tranh biện</b></template>
        </span>
      </button>
      <span v-if="loading === 'books'" class="av-mut">đang tải sách…</span>
    </div>

    <!-- Chọn mục (section) -->
    <div v-if="book" class="av-sections">
      <span v-if="loading === 'sections'" class="av-mut">đang tải mục…</span>
      <span v-else-if="!sections.length" class="av-mut">
        Nguồn này chưa tách mệnh đề nguyên tử (0 atom) — sẵn sàng nạp sạch theo vách bản quyền.
      </span>
      <button v-for="(s, idx) in sections" :key="`${s.id}-${idx}`" type="button"
        class="av-sec" :class="{ on: section && section.id === s.id, ['st-' + s.status]: true }"
        @click="pickSection(s)">
        <span class="av-sec-ten">{{ s.title || s.id }}</span>
        <span class="av-sec-meta">
          {{ s.n_verified }}✓/{{ s.n_atoms }} · {{ STATUS_VI[s.status] || s.status }}
          <template v-if="s.n_disputed"> · {{ s.n_disputed }} tranh biện</template>
        </span>
      </button>
    </div>

    <!-- Duyệt atoms -->
    <div v-if="section" class="av-atoms">
      <div class="av-atoms-head">
        <h3>{{ section.title || section.id }} — {{ shownAtoms.length }} atom</h3>
        <div class="av-toggles">
          <label class="av-toggle"><input type="checkbox" v-model="onlyDisputed" @change="onToggleDisputed" /> Chỉ xem ca tranh biện (&lt; 100 ca)</label>
          <label class="av-toggle"><input type="checkbox" v-model="onlyUnverified" @change="onToggleUnverified" /> chỉ hiện chưa duyệt</label>
        </div>
      </div>
      <p v-if="isTruncated" class="av-atom-warn">
        Đang hiển thị {{ atoms.length }}/{{ onlyDisputed ? section.n_disputed : section.n_atoms }} atom đầu tiên của mục này.
      </p>
      <div v-if="selected.size" class="av-bulk">
        <span>Đã chọn <b>{{ selected.size }}</b> →</span>
        <button type="button" class="av-ok active" :disabled="bulkBusy" @click="bulkVerify(1)">✓ Đúng tất cả</button>
        <button type="button" class="av-no active" :disabled="bulkBusy" @click="bulkVerify(-1)">✕ Sai tất cả</button>
        <button type="button" class="av-reset" :disabled="bulkBusy" @click="selected = new Set()">bỏ chọn</button>
      </div>
      <p v-if="loading === 'atoms'" class="av-mut">đang tải atoms…</p>
      <p v-else-if="!shownAtoms.length" class="av-mut">{{ emptyAtomsMsg }}</p>

      <article v-for="a in shownAtoms" :key="a.atom_id" class="av-atom"
        :class="{ ok: a.founder_verified === 1, no: a.founder_verified === -1, sel: selected.has(a.atom_id) }">
        <div class="av-atom-top">
          <input type="checkbox" class="av-atom-sel" :checked="selected.has(a.atom_id)"
            @change="toggleSel(a.atom_id)" aria-label="chọn atom để duyệt hàng loạt" />
          <div class="av-atom-q">{{ a.question_text }}</div>
          <span v-if="ghimLabel(a.atom_ghim_loai)" class="av-badge" :class="'gh-' + a.atom_ghim_loai">
            {{ ghimLabel(a.atom_ghim_loai) }}
          </span>
        </div>
        <p v-if="sid(a)" class="av-atom-sid">{{ sid(a) }}</p>
        <blockquote v-if="a.source_quote" class="av-atom-src">“{{ a.source_quote }}”
          <cite v-if="a.page_start">— tr.{{ a.page_start }}</cite></blockquote>
        <p v-if="a.meta_note" class="av-atom-warn">🛈 {{ a.meta_note }}</p>
        <details v-if="a.viet_thuan || a.nguyen_ly || a.vi_du_doi_song || a.cross_school_notes" class="av-atom-com" open>
          <summary>Giải nghĩa chuyên gia{{ a.dang_son_applied ? " · neo nguyên lý Đằng Sơn" : "" }}</summary>
          <p v-if="a.viet_thuan"><b>Nghĩa:</b> {{ a.viet_thuan }}</p>
          <p v-if="a.nguyen_ly" class="av-atom-ly"><b>Nguyên lý:</b> {{ a.nguyen_ly }}</p>
          <p v-if="a.cross_school_notes" class="av-atom-cs"><b>Đối chiếu phái:</b> {{ a.cross_school_notes }}</p>
          <p v-if="a.vi_du_doi_song" class="av-atom-vd"><b>Ví dụ:</b> {{ a.vi_du_doi_song }}</p>
        </details>
        <p v-if="a.iron_rule_warning" class="av-atom-warn">⚠ {{ a.iron_rule_warning }}</p>
        <div class="av-atom-acts">
          <button type="button" class="av-ok" :class="{ active: a.founder_verified === 1 }" :disabled="bulkBusy || busyAtoms.has(a.atom_id)" @click="verify(a, 1)">✓ Đúng</button>
          <button type="button" class="av-no" :class="{ active: a.founder_verified === -1 }" :disabled="bulkBusy || busyAtoms.has(a.atom_id)" @click="verify(a, -1)">✕ Sai</button>
          <button v-if="a.founder_verified !== 0" type="button" class="av-reset" :disabled="bulkBusy || busyAtoms.has(a.atom_id)" @click="verify(a, 0)">↺</button>
        </div>
      </article>
    </div>
  </div>
</template>

<style scoped>
.atom-verify { max-width: 960px; margin: 0 auto; color: var(--read-fg, inherit); }
.av-head h2 { margin-bottom: .2rem; }
.av-sub { color: var(--read-muted, #888); font-size: .9rem; line-height: 1.6; }
.av-stats { display: flex; gap: .7rem; align-items: center; flex-wrap: wrap; margin-top: .7rem; font-size: .9rem; }
.av-stat b { font-size: 1.05rem; }
.av-rej b { color: var(--read-han); }
.av-mut { color: var(--read-muted, #999); }
.av-bar { flex: 1; min-width: 120px; height: 8px; border-radius: 4px; background: var(--read-border, #e5e5e5); overflow: hidden; }
.av-bar-fill { height: 100%; background: linear-gradient(90deg, #16a34a, #65a30d); }
.av-err { color: var(--read-han); background: var(--read-cite-bg); padding: .5rem .7rem; border-radius: 6px; }
.av-license-filter { display: flex; gap: .45rem; flex-wrap: wrap; margin: .9rem 0 .2rem; }
.av-pill { padding: .32rem .75rem; border-radius: 999px; border: 1px solid var(--read-border, #ccc);
  background: transparent; color: inherit; cursor: pointer; font-size: .82rem; font-weight: 500;
  transition: border-color 160ms ease, background-color 160ms ease; }
.av-pill.on { border-color: var(--read-jade); background: var(--read-note-bg); font-weight: 600; }
.av-books { display: flex; gap: .5rem; flex-wrap: wrap; margin: .7rem 0 1rem; }
.av-book { text-align: left; display: flex; flex-direction: column; gap: .18rem; cursor: pointer;
  border: 1px solid var(--read-border, #ccc); border-radius: 10px; padding: .55rem .8rem; background: transparent; color: inherit;
  transition: border-color 160ms ease, background-color 160ms ease; }
.av-book.on { border-color: var(--read-jade); background: var(--read-note-bg); }
.av-book-top { display: flex; align-items: center; gap: .45rem; flex-wrap: wrap; }
.av-book-ten { font-weight: 600; font-size: .92rem; }
.av-book-n { font-size: .78rem; color: var(--read-muted, #999); }
.av-disp { color: var(--read-han); font-weight: 600; }
.av-badge { font-size: .7rem; font-weight: 600; padding: .12rem .45rem; border-radius: 999px;
  border: 1px solid var(--read-border, #ccc); white-space: nowrap; flex: 0 0 auto; }
.bd-pd, .gh-nguyen_van { color: var(--read-jade); border-color: var(--read-jade); background: var(--read-note-bg); }
.bd-nb, .gh-gan_dung, .gh-dien_giai { color: var(--read-muted, #666); border-color: var(--read-border-strong, #aaa); background: var(--read-overlay-subtle); }
.gh-khong_thay, .gh-mat_neo, .gh-rong { color: var(--read-han); border-color: var(--read-han); background: var(--read-cite-bg); }
.av-toggles { display: flex; gap: .85rem; flex-wrap: wrap; align-items: center; }
.av-sections { display: flex; gap: .4rem; flex-wrap: wrap; margin-bottom: 1rem; }
.av-sec { text-align: left; cursor: pointer; border: 1px solid var(--read-border, #ddd); border-radius: 8px;
  padding: .35rem .6rem; background: transparent; color: inherit; display: flex; flex-direction: column; gap: .1rem; }
.av-sec.on { border-color: var(--read-jade); background: var(--read-note-bg); }
.av-sec.st-verified { border-left: 3px solid var(--read-jade); }
.av-sec.st-done { border-left: 3px solid var(--read-border-strong); }
.av-sec-ten { font-size: .85rem; font-weight: 500; }
.av-sec-meta { font-size: .72rem; color: var(--read-muted, #999); }
.av-atoms-head { display: flex; justify-content: space-between; align-items: center; gap: 1rem; flex-wrap: wrap; margin-bottom: .5rem; }
.av-atoms-head h3 { margin: 0; font-size: 1.05rem; }
.av-toggle { font-size: .85rem; color: var(--read-muted, #888); cursor: pointer; }
.av-bulk { display: flex; align-items: center; gap: .55rem; flex-wrap: wrap; margin-bottom: .6rem;
  padding: .5rem .8rem; border-radius: 8px; background: var(--read-note-bg); border: 1px solid var(--read-border-strong); font-size: .9rem; }
.av-bulk button { padding: .35rem .8rem; }
.av-atom-top { display: flex; align-items: flex-start; gap: .6rem; }
.av-atom-top .av-atom-q { flex: 1; }
.av-atom-sel { margin-top: .25rem; width: 18px; height: 18px; cursor: pointer; flex: 0 0 auto; }
.av-atom.sel { background: var(--read-note-bg); border-color: var(--read-jade); }
.av-atom { border: 1px solid var(--read-border, #ddd); border-radius: 10px; padding: .8rem 1rem; margin-bottom: .7rem;
  background: var(--read-bg, transparent); }
.av-atom.ok { border-left: 3px solid var(--read-jade); }
.av-atom.no { border-left: 3px solid var(--read-border-strong); opacity: .7; }
.av-atom-q { font-weight: 600; line-height: 1.6; }
.av-atom-sid { font-size: .78rem; color: var(--read-muted, #888); margin: .25rem 0; }
.av-atom-src { margin: .5rem 0; padding: .4rem .7rem; border-left: 2px solid var(--read-border, #ccc);
  font-size: .9rem; line-height: 1.65; color: var(--read-fg, inherit); background: var(--read-overlay-subtle); }
.av-atom-src cite { display: block; font-size: .76rem; color: var(--read-muted, #999); font-style: normal; margin-top: .2rem; }
.av-atom-com { margin: .4rem 0; font-size: .88rem; }
.av-atom-com summary { cursor: pointer; color: var(--read-muted, #888); }
.av-atom-com p { line-height: 1.65; margin: .35rem 0; }
.av-atom-vd { color: var(--read-muted, #777); font-style: italic; }
.av-atom-ly { border-left: 2px solid var(--read-jade, #16a34a); padding-left: .55rem; }
.av-atom-cs { color: var(--read-muted, #777); font-size: .85rem; }
.av-atom-warn { font-size: .82rem; color: var(--read-han); margin: .35rem 0; }
.av-atom-acts { display: flex; gap: .5rem; margin-top: .6rem; }
.av-ok, .av-no, .av-reset { padding: .4rem .9rem; border-radius: 8px; cursor: pointer; font-weight: 600; font-size: .9rem;
  border: 1px solid var(--read-border, #ccc); background: transparent; color: inherit; }
.av-ok.active { background: #16a34a; color: #fffaf0; border-color: transparent; }
.av-no.active { background: #c2410c; color: #fffaf0; border-color: transparent; }
.av-ok:hover { border-color: var(--read-jade); }
.av-no:hover { border-color: var(--read-border-strong); }
</style>
