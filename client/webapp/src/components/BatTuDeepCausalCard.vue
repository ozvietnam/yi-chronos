<script>
let cardUidCounter = 0;
</script>

<script setup>
import { computed, ref, watch } from "vue";
import BookSourceModal from "./BookSourceModal.vue";

const props = defineProps({
  luanSau: { type: Object, default: null },
  heading: { type: String, default: "Mạch nhân quả ba mắt xích" },
});

const PUBLIC_DOMAIN_RE = /PUBLIC[-_\s]+DOMAIN/gi;
const MARKDOWN_BOLD_RE = /\*{2,}/g;
const CJK_RE = /[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]+/g;
const SAFE_BOOK_ID_RE = /^[a-z0-9-]+$/;
const MAX_BOOK_ID_LEN = 160;
const SELF_DESCRIBED_DAI_VAN_RE = /^(?:chưa|đã qua)(?:\s|$)/iu;

const DEFAULT_STEP_LABELS = Object.freeze({
  1: "Gốc khí",
  2: "Phản xạ hành xử",
  3: "Điểm vấp & chuyển hóa",
});

cardUidCounter += 1;
const instanceId = `btdc-${cardUidCounter}`;
const headingId = `${instanceId}-heading`;
const yearHeadingId = `${instanceId}-year-heading`;

function asPlainObj(val) {
  return val && typeof val === "object" && !Array.isArray(val) ? val : null;
}

function sanitizeText(raw) {
  if (typeof raw !== "string" && typeof raw !== "number") return "";
  if (typeof raw === "number" && !Number.isFinite(raw)) return "";
  return String(raw)
    .replace(PUBLIC_DOMAIN_RE, "cổ thư phạm vi công cộng")
    .replace(MARKDOWN_BOLD_RE, "")
    .replace(CJK_RE, "")
    .replace(/\(\s*\)/g, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

function formatDaiVanPill(label) {
  if (!label) return "";
  return SELF_DESCRIBED_DAI_VAN_RE.test(label.normalize("NFC"))
    ? label
    : `Đại vận: ${label}`;
}

function isValidBookId(raw) {
  if (typeof raw !== "string") return false;
  if (!raw || raw.length > MAX_BOOK_ID_LEN) return false;
  return SAFE_BOOK_ID_RE.test(raw);
}

const payload = computed(() => asPlainObj(props.luanSau));

const cleanHeading = computed(
  () => sanitizeText(props.heading) || "Mạch nhân quả ba mắt xích",
);

const cleanMetaphor = computed(() =>
  sanitizeText(payload.value?.hinh_tuong_doi_song),
);

const cleanChain = computed(() => {
  const rawList = Array.isArray(payload.value?.mach_nhan_qua)
    ? payload.value.mach_nhan_qua
    : [];
  return rawList
    .map((item, idx) => {
      const obj = asPlainObj(item);
      if (!obj) return null;
      const noiDung = sanitizeText(obj.noi_dung);
      if (!noiDung) return null;
      const parsedStep = Number(obj.buoc);
      const buoc =
        Number.isInteger(parsedStep) && parsedStep > 0 ? parsedStep : idx + 1;
      const nhan =
        sanitizeText(obj.nhan) || DEFAULT_STEP_LABELS[buoc] || `Mắt xích ${buoc}`;
      return {
        key: `${instanceId}-step-${buoc}-${idx}`,
        buoc,
        nhan,
        noi_dung: noiDung,
      };
    })
    .filter(Boolean);
});

const hasContent = computed(
  () => Boolean(cleanMetaphor.value) || cleanChain.value.length > 0,
);

const yearDrop = computed(() => {
  const raw = asPlainObj(payload.value?.diem_roi_2027);
  if (!raw) return null;
  const canChiNam = sanitizeText(raw.can_chi_nam);
  const daiVanLabel = sanitizeText(raw.dai_van_label);
  const tuongTac = sanitizeText(raw.tuong_tac);
  const huongChuyenHoa = sanitizeText(raw.huong_chuyen_hoa);
  if (!canChiNam && !daiVanLabel && !tuongTac && !huongChuyenHoa) return null;
  const rawYear = raw.reference_year;
  const parsedYear =
    typeof rawYear === "number" ||
    (typeof rawYear === "string" && rawYear.trim() !== "")
      ? Number(rawYear)
      : Number.NaN;
  const referenceYear =
    Number.isInteger(parsedYear) && parsedYear >= 1 && parsedYear <= 9999
      ? parsedYear
      : null;
  return {
    reference_year: referenceYear,
    can_chi_nam: canChiNam,
    dai_van_label: daiVanLabel,
    dai_van_pill: formatDaiVanPill(daiVanLabel),
    tuong_tac: tuongTac,
    huong_chuyen_hoa: huongChuyenHoa,
  };
});

const cleanSources = computed(() => {
  const rawList = Array.isArray(payload.value?.trich_dan_goc)
    ? payload.value.trich_dan_goc
    : [];
  return rawList
    .map((item, idx) => {
      const obj = asPlainObj(item);
      if (!obj || !isValidBookId(obj.book_id)) return null;
      return {
        key: `${instanceId}-src-${obj.book_id}-${idx}`,
        book_id: obj.book_id,
        title_vi: sanitizeText(obj.title_vi) || "Cổ thư tham chiếu",
        ly_do_lien_ket: sanitizeText(obj.ly_do_lien_ket),
      };
    })
    .filter(Boolean);
});

const modalOpen = ref(false);
const activeSource = ref(null);

watch(
  () => props.luanSau,
  () => {
    modalOpen.value = false;
    activeSource.value = null;
  },
);

function openSource(item) {
  if (!item || !isValidBookId(item.book_id)) return;
  activeSource.value = {
    kind: "book",
    id: item.book_id,
    title: item.title_vi,
    quote: item.ly_do_lien_ket,
    license: "cổ thư phạm vi công cộng",
  };
  modalOpen.value = true;
}

function closeModal() {
  modalOpen.value = false;
}
</script>

<template>
  <section
    v-if="hasContent"
    class="btdc-card"
    data-test="btdc-card"
    :aria-labelledby="headingId"
  >
    <header class="btdc-head">
      <p class="btdc-eyebrow">Đọc sâu nhân quả</p>
      <h3 :id="headingId" class="btdc-heading">{{ cleanHeading }}</h3>
    </header>

    <figure
      v-if="cleanMetaphor"
      class="btdc-metaphor"
      data-test="btdc-metaphor"
    >
      <figcaption class="btdc-label">Hình tượng đời sống</figcaption>
      <blockquote class="btdc-metaphor-quote">
        {{ cleanMetaphor }}
      </blockquote>
    </figure>

    <ol
      v-if="cleanChain.length"
      class="btdc-chain"
      data-test="btdc-chain"
    >
      <li
        v-for="step in cleanChain"
        :key="step.key"
        class="btdc-step"
        :data-step="step.buoc"
      >
        <span class="btdc-step-num" aria-hidden="true">{{ step.buoc }}</span>
        <div class="btdc-step-body">
          <p class="btdc-step-label">{{ step.nhan }}</p>
          <p class="btdc-step-text">{{ step.noi_dung }}</p>
        </div>
      </li>
    </ol>

    <section
      v-if="yearDrop"
      class="btdc-year-drop"
      data-test="btdc-year-drop"
      :aria-labelledby="yearHeadingId"
    >
      <div class="btdc-year-head">
        <h4 :id="yearHeadingId" class="btdc-year-title">
          {{
            yearDrop.reference_year !== null
              ? `Điểm rơi ${yearDrop.reference_year}`
              : "Điểm rơi theo năm"
          }}
        </h4>
        <div class="btdc-year-pills">
          <span v-if="yearDrop.can_chi_nam" class="btdc-pill">
            Lưu niên: {{ yearDrop.can_chi_nam
            }}<template v-if="yearDrop.reference_year !== null">
              · {{ yearDrop.reference_year }}</template
            >
          </span>
          <span v-if="yearDrop.dai_van_pill" class="btdc-pill btdc-pill-soft">
            {{ yearDrop.dai_van_pill }}
          </span>
        </div>
      </div>

      <p v-if="yearDrop.tuong_tac" class="btdc-year-text">
        {{ yearDrop.tuong_tac }}
      </p>

      <p v-if="yearDrop.huong_chuyen_hoa" class="btdc-turn-note">
        <span class="btdc-turn-label">Hướng chuyển hóa:</span>
        {{ yearDrop.huong_chuyen_hoa }}
      </p>
    </section>

    <details
      v-if="cleanSources.length"
      class="btdc-sources"
      data-test="btdc-sources"
    >
      <summary class="btdc-sources-toggle">
        Nguồn cổ thư phạm vi công cộng ({{ cleanSources.length }})
      </summary>
      <div class="btdc-sources-body">
        <ul class="btdc-source-list">
          <li
            v-for="src in cleanSources"
            :key="src.key"
            class="btdc-source-item"
          >
            <div class="btdc-source-copy">
              <strong class="btdc-source-title">{{ src.title_vi }}</strong>
              <p v-if="src.ly_do_lien_ket" class="btdc-source-reason">
                {{ src.ly_do_lien_ket }}
              </p>
            </div>
            <button
              type="button"
              class="btdc-source-btn"
              @click="openSource(src)"
            >
              Mở trích dẫn gốc →
            </button>
          </li>
        </ul>
      </div>
    </details>

    <BookSourceModal
      :open="modalOpen"
      :source="activeSource"
      @close="closeModal"
    />
  </section>
</template>

<style scoped>
.btdc-card {
  border: 1px solid var(--read-border);
  border-radius: 14px;
  background: var(--read-surface);
  color: var(--read-text);
  box-shadow: var(--read-shadow-card);
  overflow: hidden;
  overflow-wrap: break-word;
}

.btdc-head {
  padding: 1.05rem 1.05rem 0.65rem;
}

.btdc-eyebrow {
  margin: 0 0 0.25rem;
  font-size: 0.78rem;
  font-weight: 600;
  letter-spacing: 0.04em;
  color: var(--read-accent);
}

.btdc-heading {
  margin: 0;
  font-family: var(--font-display);
  font-size: clamp(1.08rem, 2.2vw, 1.24rem);
  line-height: 1.38;
  color: var(--read-heading);
}

.btdc-metaphor {
  margin: 0 1.05rem 1rem;
  padding: 0.85rem 1rem;
  border-left: 3px solid var(--read-accent);
  border-radius: 0 10px 10px 0;
  background: var(--read-cite-bg);
}

.btdc-label {
  margin: 0 0 0.3rem;
  font-size: 0.78rem;
  font-weight: 600;
  color: var(--read-cite-accent);
}

.btdc-metaphor-quote {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1rem;
  line-height: 1.72;
  color: var(--read-heading);
}

.btdc-chain {
  list-style: none;
  margin: 0 1.05rem 1.1rem;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
}

.btdc-step {
  position: relative;
  display: grid;
  grid-template-columns: 2rem minmax(0, 1fr);
  gap: 0.75rem;
  align-items: start;
  padding: 0.85rem 0.95rem;
  border: 1px solid var(--read-border);
  border-radius: 10px;
  background: var(--read-surface-elevated);
}

.btdc-step-num {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 2rem;
  height: 2rem;
  border-radius: 999px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-cite-bg);
  color: var(--read-accent);
  font-size: 0.88rem;
  font-weight: 700;
  line-height: 1;
}

.btdc-step-body {
  min-width: 0;
}

.btdc-step-label {
  margin: 0 0 0.3rem;
  font-size: 0.92rem;
  font-weight: 700;
  line-height: 1.38;
  color: var(--read-heading);
}

.btdc-step-text {
  margin: 0;
  font-size: 0.96rem;
  line-height: 1.72;
  color: var(--read-text);
}

.btdc-year-drop {
  margin: 0 1.05rem 1.1rem;
  padding: 0.95rem 1rem;
  border: 1px solid var(--read-border-strong);
  border-radius: 12px;
  background: var(--read-bg-soft);
}

.btdc-year-head {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
  margin-bottom: 0.65rem;
}

.btdc-year-title {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.02rem;
  line-height: 1.35;
  color: var(--read-heading);
}

.btdc-year-pills {
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}

.btdc-pill {
  display: inline-flex;
  align-items: center;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  border: 1px solid var(--read-border);
  background: var(--read-cite-bg);
  color: var(--read-text-soft);
  font-size: 0.78rem;
  font-weight: 600;
  line-height: 1.35;
}

.btdc-pill-soft {
  background: var(--read-note-bg);
  color: var(--read-note-accent);
}

.btdc-year-text {
  margin: 0;
  font-size: 0.96rem;
  line-height: 1.7;
  color: var(--read-text);
}

.btdc-turn-note {
  margin: 0.75rem 0 0;
  padding: 0.65rem 0.85rem;
  border-left: 3px solid var(--read-note-accent);
  border-radius: 0 8px 8px 0;
  background: var(--read-note-bg);
  color: var(--read-text-soft);
  font-size: 0.93rem;
  line-height: 1.65;
}

.btdc-turn-label {
  font-weight: 700;
  color: var(--read-note-accent);
  margin-right: 0.3rem;
}

.btdc-sources {
  border-top: 1px solid var(--read-border);
  background: var(--read-bg-soft);
}

.btdc-sources-toggle {
  display: flex;
  align-items: center;
  min-height: 44px;
  padding: 0.7rem 1.05rem;
  cursor: pointer;
  font-size: 0.92rem;
  font-weight: 600;
  color: var(--read-heading);
  list-style: none;
  user-select: none;
  transition: background 0.16s var(--ease-out-quart);
}

.btdc-sources-toggle::-webkit-details-marker {
  display: none;
}

.btdc-sources-toggle::after {
  content: "+";
  margin-left: auto;
  padding-left: 0.75rem;
  font-size: 1.1rem;
  color: var(--read-accent);
}

.btdc-sources[open] > .btdc-sources-toggle::after {
  content: "−";
}

.btdc-sources-toggle:hover,
.btdc-sources-toggle:focus-visible {
  background: var(--read-overlay-subtle);
  outline: 2px solid var(--read-link);
  outline-offset: -2px;
}

.btdc-sources-body {
  padding: 0 1.05rem 1.05rem;
}

.btdc-source-list {
  list-style: none;
  margin: 0.2rem 0 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.7rem;
}

.btdc-source-item {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.8rem 0.9rem;
  border: 1px solid var(--read-border);
  border-radius: 10px;
  background: var(--read-surface-elevated);
}

.btdc-source-copy {
  min-width: 0;
  flex: 1 1 200px;
}

.btdc-source-title {
  display: block;
  font-size: 0.94rem;
  line-height: 1.4;
  color: var(--read-heading);
}

.btdc-source-reason {
  margin: 0.3rem 0 0;
  font-size: 0.86rem;
  line-height: 1.55;
  color: var(--read-text-dim);
}

.btdc-source-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 44px;
  padding: 0 0.9rem;
  border-radius: 8px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-surface);
  color: var(--read-link);
  font: inherit;
  font-size: 0.88rem;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.16s var(--ease-out-quart);
}

.btdc-source-btn:hover,
.btdc-source-btn:focus-visible {
  background: var(--read-overlay-hover);
  outline: 2px solid var(--read-link);
  outline-offset: 2px;
}

@media (min-width: 640px) {
  .btdc-head {
    padding: 1.25rem 1.35rem 0.75rem;
  }

  .btdc-metaphor,
  .btdc-chain,
  .btdc-year-drop {
    margin-left: 1.35rem;
    margin-right: 1.35rem;
  }

  .btdc-sources-toggle {
    padding-left: 1.35rem;
    padding-right: 1.35rem;
  }

  .btdc-sources-body {
    padding-left: 1.35rem;
    padding-right: 1.35rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  .btdc-sources-toggle,
  .btdc-source-btn {
    transition: none;
  }
}
</style>
