<script setup>
/** Tổng hợp 4 Cặp Trục Đời Thường + Hình Tượng Hiện Đại 2027 (`decisions/0053`, `0054`).
 * Mặc định đóng gọn; tải lười đúng 1 lần khi mở, tự xóa dữ liệu cũ và chặn phản hồi về trễ khi đổi người xem.
 */
import { computed, onBeforeUnmount, reactive, ref, watch } from 'vue'
import { kemTuHoaPhai, phaiTuHoa } from '../composables/useTuHoaPhai.js'
import { resolvePersonTimezone } from '../lib/dongHo.js'
import { giaiMaNguonSach } from '../lib/nguonSachTuVi.js'
import DinhLyInlineDrawer from './DinhLyInlineDrawer.vue'
import TuViBookSourceModal from './TuViBookSourceModal.vue'

const props = defineProps({
  birthDatetimeLocal: { type: String, default: null },
  timezone: { type: String, default: 'Asia/Ho_Chi_Minh' },
  gender: { type: String, default: 'nam' },
  birthProvince: { type: String, default: '' },
  comfort: { type: Boolean, default: false },
})

const drawerRef = ref(null)
const daTai = ref(false)
const dangTai = ref(false)
const loi = ref('')
const ketQua = ref(null)
const moNguyenLy = reactive({})
const modalSach = ref({
  open: false,
  title: '',
  citation: '',
  quoteText: '',
  bookId: '',
  pageHint: null,
  sourceNote: '',
  isPd: true,
})
let lanGoi = 0
let alive = true

const muiHieuLuc = computed(() =>
  resolvePersonTimezone({ timezone: props.timezone }, props.birthDatetimeLocal),
)

const khoaLa = computed(() =>
  `${props.birthDatetimeLocal || ''}|${muiHieuLuc.value}|${props.gender || ''}|${phaiTuHoa.value || ''}`,
)

watch(khoaLa, () => {
  lanGoi += 1
  daTai.value = false
  dangTai.value = false
  loi.value = ''
  ketQua.value = null
  Object.keys(moNguyenLy).forEach((k) => delete moNguyenLy[k])
  modalSach.value.open = false
  if (drawerRef.value) drawerRef.value.open = false
})

// Giữ watch(khoaLa) TRƯỚC watch(birthProvince) để khi đổi người cùng tick,
// drawerRef.open được đóng trước khi watcher tỉnh chạy (tránh gọi API thừa).
watch(() => props.birthProvince, (nv, ov) => {
  if (String(nv || '').trim() === String(ov || '').trim()) return
  lanGoi += 1
  daTai.value = false
  dangTai.value = false
  loi.value = ''
  ketQua.value = null
  if (drawerRef.value?.open && props.birthDatetimeLocal) {
    void taiDuLieu()
  }
})

onBeforeUnmount(() => {
  alive = false
  lanGoi += 1
})

async function taiDuLieu() {
  if (!props.birthDatetimeLocal) return
  const phien = ++lanGoi
  dangTai.value = true
  loi.value = ''
  try {
    const base = {
      birth_datetime_local: props.birthDatetimeLocal,
      timezone: muiHieuLuc.value,
      gender: props.gender,
    }
    const prov = String(props.birthProvince || '').trim()
    if (prov) base.birth_province = prov
    const body = kemTuHoaPhai(base)
    const res = await fetch('/api/tu-vi/cap-truc', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    if (!alive || phien !== lanGoi) return
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json().catch(() => null)
    if (!alive || phien !== lanGoi) return
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      loi.value = 'Dữ liệu 4 cặp trục chưa hợp lệ. Bạn thử mở lại sau nhé.'
      return
    }
    const ds = Array.isArray(data.cap_truc) ? data.cap_truc : []
    if (!ds.length) {
      loi.value = 'Chưa tổng hợp được 4 cặp trục lúc này. Bạn thử mở lại sau nhé.'
      return
    }
    ketQua.value = data
    daTai.value = true
  } catch {
    if (alive && phien === lanGoi) {
      loi.value = 'Chưa tải được phần nhìn xuyên suốt lúc này. Bạn thử mở lại sau nhé.'
    }
  } finally {
    if (alive && phien === lanGoi) dangTai.value = false
  }
}

async function khiMo(e) {
  if (!e?.target?.open || daTai.value || dangTai.value || !props.birthDatetimeLocal) return
  await taiDuLieu()
}

function moNguonTruc(truc) {
  const info = giaiMaNguonSach(truc?.tang_2?.nguon || 'Tử Vi Đẩu Số Toàn Thư')
  modalSach.value = {
    open: true,
    title: info.title,
    citation: truc?.tang_2?.nguon || 'Đối chiếu cấu trúc cặp trục theo sách gốc',
    quoteText: truc?.tang_2?.vi_sao || truc?.tang_1?.tom_tat || '',
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: `Cặp trục đang xem: ${truc?.ten_doi_thuong || ''}.`,
    isPd: info.isPd,
  }
}
</script>

<template>
  <details v-if="birthDatetimeLocal" ref="drawerRef" class="ctp-drawer" :class="{ 'ctp-comfort': comfort }" @toggle="khiMo">
    <summary class="ctp-summary">
      Nhìn xuyên suốt cả lá · 4 cặp trục đời sống
    </summary>
    <div class="ctp-body">
      <p v-if="dangTai" class="ctp-note">Đang ghép bức tranh tổng thể…</p>
      <p v-else-if="loi" class="ctp-err">{{ loi }}</p>
      <template v-else-if="ketQua">
        <div v-if="ketQua.hinh_tuong_chu_dao" class="ctp-lead-ht">
          <span class="ctp-lbl">Hình ảnh chủ đạo dễ liên tưởng</span>
          <p v-if="ketQua.hinh_tuong_chu_dao.tuong_thien_nhien"><b>Thiên nhiên:</b> {{ ketQua.hinh_tuong_chu_dao.tuong_thien_nhien }}</p>
          <p v-if="ketQua.hinh_tuong_chu_dao.tuong_hien_dai_thuan"><b>Khi thuận nhịp:</b> {{ ketQua.hinh_tuong_chu_dao.tuong_hien_dai_thuan }}</p>
          <p v-if="ketQua.hinh_tuong_chu_dao.tuong_hien_dai_qua_tai"><b>Khi quá tải:</b> {{ ketQua.hinh_tuong_chu_dao.tuong_hien_dai_qua_tai }}</p>
          <p v-if="ketQua.hinh_tuong_chu_dao.cach_cam_lai" class="ctp-lai"><b>Cách cầm lái:</b> {{ ketQua.hinh_tuong_chu_dao.cach_cam_lai }}</p>
        </div>

        <p v-if="ketQua.chan_dung_thong_nhat" class="ctp-portrait">
          {{ ketQua.chan_dung_thong_nhat }}
        </p>

        <div class="ctp-grid">
          <article v-for="truc in ketQua.cap_truc" :key="truc.id" class="ctp-card">
            <h5 class="ctp-card-title">{{ truc.ten_doi_thuong }}</h5>
            <p class="ctp-card-sub">{{ truc.mo_ta_ngan }}</p>

            <div v-if="truc.tang_1?.hinh_tuong" class="ctp-mini-ht">
              <span class="ctp-lbl">Hình ảnh ví von</span>
              <p v-if="truc.tang_1.hinh_tuong.tuong_thien_nhien"><b>Thiên nhiên:</b> {{ truc.tang_1.hinh_tuong.tuong_thien_nhien }}</p>
              <p v-if="truc.tang_1.hinh_tuong.tuong_hien_dai_thuan"><b>Thuận nhịp:</b> {{ truc.tang_1.hinh_tuong.tuong_hien_dai_thuan }}</p>
              <p v-if="truc.tang_1.hinh_tuong.tuong_hien_dai_qua_tai"><b>Quá tải:</b> {{ truc.tang_1.hinh_tuong.tuong_hien_dai_qua_tai }}</p>
              <p v-if="truc.tang_1.hinh_tuong.cach_cam_lai" class="ctp-lai"><b>Cách cầm lái:</b> {{ truc.tang_1.hinh_tuong.cach_cam_lai }}</p>
            </div>

            <p class="ctp-row"><b>Bức tranh chung:</b> {{ truc.tang_1?.tom_tat }}</p>
            <p class="ctp-row"><b>Chỗ dễ căng:</b> {{ truc.tang_1?.diem_cang }}</p>
            <p class="ctp-row"><b>Một việc hôm nay:</b> {{ truc.tang_1?.mot_viec_hom_nay }}</p>
            <p class="ctp-khe"><b>Khe tỉnh thức:</b> {{ truc.tang_1?.khe_tinh_thuc }}</p>

            <div class="ctp-actions" role="group" aria-label="Truy xuất nguyên lý và nguồn sách cặp trục">
              <button
                type="button"
                class="ctp-pill"
                :aria-expanded="Boolean(moNguyenLy[truc.id])"
                @click="moNguyenLy[truc.id] = !moNguyenLy[truc.id]"
              >
                Nguyên lý vận hành
              </button>
              <button
                type="button"
                class="ctp-pill ctp-pill-src"
                @click="moNguonTruc(truc)"
              >
                Nguồn sách &amp; Trích dẫn gốc
              </button>
            </div>

            <DinhLyInlineDrawer :open="Boolean(moNguyenLy[truc.id])" :context-key="truc.id" :toi-da="2" />

            <details v-if="truc.tang_2?.vi_sao" class="ctp-t2">
              <summary>Vì sao có sự liên hệ này?</summary>
              <p class="ctp-t2-body">{{ truc.tang_2.vi_sao }}</p>
            </details>
          </article>
        </div>

        <p v-if="ketQua.disclaimer" class="ctp-disclaimer">{{ ketQua.disclaimer }}</p>
      </template>
    </div>

    <TuViBookSourceModal
      :open="modalSach.open"
      :comfort="comfort"
      :title="modalSach.title"
      :citation="modalSach.citation"
      quote-label="Diễn giải liên hệ cặp trục (không phải nguyên văn cổ thư)"
      :quote-text="modalSach.quoteText"
      :book-id="modalSach.bookId"
      :page-hint="modalSach.pageHint"
      :source-note="modalSach.sourceNote"
      :is-pd="modalSach.isPd"
      @close="modalSach.open = false"
    />
  </details>
</template>

<style scoped>
.ctp-drawer {
  --btk-scale: 1;
  font-size: calc(1rem * var(--btk-scale, 1));
  margin-top: 1.25rem;
  border: 1px solid rgba(168, 134, 78, 0.42);
  border-radius: 10px;
  background: rgba(251, 247, 239, 0.8);
  padding: 0.65rem 0.9rem;
}
.ctp-drawer.ctp-comfort {
  --btk-scale: 1.15;
}
.ctp-summary {
  cursor: pointer;
  font-weight: 600;
  color: #4f3c20;
  list-style: none;
}
.ctp-summary::-webkit-details-marker { display: none; }
.ctp-summary::before { content: '▸ '; color: #9a7438; }
.ctp-drawer[open] > .ctp-summary::before { content: '▾ '; }
.ctp-body { margin-top: 0.75rem; }
.ctp-note, .ctp-err { font-size: calc(0.92rem * var(--btk-scale, 1)); color: #5b4628; margin: 0.25rem 0; }
.ctp-err { color: #8c3b2b; }
.ctp-lead-ht {
  padding: 0.6rem 0.8rem;
  border-left: 3px solid #9a7438;
  background: #fffdf7;
  border-radius: 0 8px 8px 0;
  margin-bottom: 0.75rem;
}
.ctp-lead-ht p, .ctp-mini-ht p { margin: 0.2rem 0 0; font-size: calc(0.9rem * var(--btk-scale, 1)); line-height: 1.48; color: #362c1e; }
.ctp-lead-ht .ctp-lai, .ctp-mini-ht .ctp-lai {
  margin-top: 0.35rem;
  padding-top: 0.3rem;
  border-top: 1px dashed rgba(180, 150, 95, 0.38);
  color: #4f3c20;
}
.ctp-lbl { font-size: calc(0.78rem * var(--btk-scale, 1)); font-weight: 700; color: #7b5d2b; text-transform: uppercase; letter-spacing: 0.03em; }
.ctp-portrait {
  margin: 0 0 0.85rem;
  font-size: calc(0.95rem * var(--btk-scale, 1));
  line-height: 1.58;
  color: #2f2618;
}
.ctp-grid { display: grid; gap: 0.75rem; }
.ctp-card {
  border: 1px solid rgba(180, 150, 95, 0.3);
  border-radius: 8px;
  background: #fffdf9;
  padding: 0.7rem 0.85rem;
}
.ctp-card-title { margin: 0; font-size: calc(0.98rem * var(--btk-scale, 1)); color: #3c2f1c; }
.ctp-card-sub { margin: 0.15rem 0 0.55rem; font-size: calc(0.85rem * var(--btk-scale, 1)); color: #6e5c42; }
.ctp-mini-ht {
  padding: 0.45rem 0.65rem;
  background: rgba(245, 238, 223, 0.6);
  border-radius: 6px;
  margin-bottom: 0.5rem;
}
.ctp-row { margin: 0.3rem 0; font-size: calc(0.9rem * var(--btk-scale, 1)); line-height: 1.5; color: #2f281d; }
.ctp-khe {
  margin: 0.45rem 0 0;
  padding: 0.4rem 0.65rem;
  border-left: 3px solid #8a6a35;
  background: rgba(242, 234, 216, 0.55);
  border-radius: 0 6px 6px 0;
  font-size: calc(0.88rem * var(--btk-scale, 1));
  line-height: 1.48;
  color: #3a2e1d;
}
.ctp-actions { display: flex; flex-wrap: wrap; gap: 0.45rem; margin-top: 0.55rem; }
.ctp-pill {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0.35rem 0.72rem;
  border: 1px solid rgba(154, 116, 56, 0.4);
  border-radius: 7px;
  background: #f7f1e5;
  color: #3c2f1c;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.ctp-pill-src { background: #f2ead8; color: #6b5026; }
.ctp-t2 { margin-top: 0.5rem; border-top: 1px dashed rgba(180, 150, 95, 0.4); padding-top: 0.35rem; }
.ctp-t2 > summary { cursor: pointer; font-size: calc(0.85rem * var(--btk-scale, 1)); font-weight: 600; color: #6b5431; }
.ctp-t2-body { margin: 0.3rem 0 0; font-size: calc(0.86rem * var(--btk-scale, 1)); line-height: 1.45; color: #4b3e2a; }
.ctp-disclaimer { margin: 0.75rem 0 0; font-size: calc(0.82rem * var(--btk-scale, 1)); color: #6e5c42; font-style: italic; }
</style>
