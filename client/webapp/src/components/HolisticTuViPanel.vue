<script setup>
/** Kiểm chứng toàn cục Tử Vi chống Đoạn kiến (`decisions/0052–0055`, `0-LLM`, Zero-PII).
 * Mặc định đóng gọn; tải lười đúng 1 lần khi mở, tự xóa dữ liệu cũ và chặn phản hồi về trễ khi đổi người xem hoặc hủy trang.
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { kemTuHoaPhai, phaiTuHoa } from '../composables/useTuHoaPhai.js'
import { resolvePersonTimezone } from '../lib/dongHo.js'
import { giaiMaNguonSach } from '../lib/nguonSachTuVi.js'
import DinhLyInlineDrawer from './DinhLyInlineDrawer.vue'
import TuViBookSourceModal from './TuViBookSourceModal.vue'

const props = defineProps({
  birthDatetimeLocal: { type: String, default: null },
  timezone: { type: String, default: 'Asia/Ho_Chi_Minh' },
  gender: { type: String, default: 'nam' },
  comfort: { type: Boolean, default: false },
})
const emit = defineEmits(['province-change'])

const TINH_THANH_OPTIONS = [
  'Điện Biên', 'Lào Cai', 'Sơn La', 'Cà Mau', 'Cần Thơ',
  'Hà Nội', 'Thanh Hóa', 'Nghệ An', 'Hải Phòng',
  { label: 'TP. Hồ Chí Minh', value: 'Hồ Chí Minh' },
  'Bình Dương', 'Đồng Nai', 'Thừa Thiên Huế', 'Lâm Đồng',
  'Đắk Lắk', 'Đà Nẵng', 'Quảng Ngãi', 'Khánh Hòa', 'Bình Định', 'Phú Yên',
].map((item) => (typeof item === 'string' ? { label: item, value: item } : item))

const HINH_TUONG_TRUC_2027 = {
  tu_chu: {
    thien_nhien: 'Đỉnh núi đá đứng riêng giữ trục gió',
    thuan: 'Hệ thống điều hành có tiêu chuẩn rõ và tự ra quyết định nhanh',
    qua_tai: 'Bộ xử lý gánh một mình mọi việc nên dễ cứng nhịp khi cần phối hợp',
    cam_lai: 'Chốt rõ hai việc phải tự giữ, phần còn lại giao theo chuẩn đo được.',
  },
  muu_luoc: {
    thien_nhien: 'Mặt hồ tĩnh soi rõ bóng mây trước khi đổ mưa',
    thuan: 'Bản đồ phân tích nhiều kịch bản giúp chọn đường đi ít hao sức',
    qua_tai: 'Vòng lặp cân nhắc quá lâu làm trễ nhịp hành động thực tế',
    cam_lai: 'Đặt hạn chót thu thập thông tin rồi thử ngay ở quy mô nhỏ.',
  },
  hanh_dong: {
    thien_nhien: 'Dòng suối mở lối nhanh qua khe đá mới',
    thuan: 'Đội xung kích thử nghiệm nhanh, biến ý tưởng thành bản chạy thật',
    qua_tai: 'Xe tăng tốc liên tục mà thiếu khoảng kiểm phanh nên dễ lệch hướng',
    cam_lai: 'Gắn một mốc rà soát ngắn sau mỗi chặng nước rút.',
  },
  thuc_te: {
    thien_nhien: 'Đất phù sa bồi lớp đều qua nhiều mùa mưa nắng',
    thuan: 'Chuỗi vận hành bền bỉ, giữ chắc chất lượng và nguồn lực tích lũy',
    qua_tai: 'Thói quen giữ nguyên lối cũ khiến bỏ lỡ cơ hội điều chỉnh kịp thời',
    cam_lai: 'Dành một phần nhỏ nguồn lực để thử phương án mới có kiểm soát.',
  },
  ket_noi: {
    thien_nhien: 'Rặng cây đan rễ giữ nhau vững trước gió mùa',
    thuan: 'Mạng lưới điều phối kết nối đúng người, tạo đồng thuận êm',
    qua_tai: 'Bộ thu tín hiệu mở quá rộng dễ mệt vì ôm kỳ vọng của mọi phía',
    cam_lai: 'Nói rõ giới hạn hỗ trợ và giữ khoảng tĩnh định kỳ cho mình.',
  },
}

const drawerRef = ref(null)
const selectedProvince = ref('')
const daTai = ref(false)
const dangTai = ref(false)
const loi = ref('')
const ketQua = ref(null)
const moNguyenLy = ref(false)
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

function asPlainObj(v) {
  return v && typeof v === 'object' && !Array.isArray(v) ? v : null
}

function clampPct(v) {
  const n = Number(v)
  if (!Number.isFinite(n)) return 0
  return Math.max(0, Math.min(100, Math.round(n)))
}

const muiHieuLuc = computed(() =>
  resolvePersonTimezone({ timezone: props.timezone }, props.birthDatetimeLocal),
)

const isVnDefaultTz = computed(() => {
  const tz = String(muiHieuLuc.value || '').trim().toLowerCase()
  return !tz || tz === 'asia/ho_chi_minh' || tz === 'asia/saigon' || tz === 'etc/gmt-7'
})

const defaultProvinceLabel = computed(() =>
  isVnDefaultTz.value
    ? 'Mặc định (lập lá giờ dân sự · hiển thị 105,85°E Hà Nội)'
    : 'Mặc định (neo theo kinh tuyến chuẩn của múi giờ đang chọn)',
)

const khoaLa = computed(() =>
  `${props.birthDatetimeLocal || ''}|${muiHieuLuc.value}|${props.gender || ''}|${phaiTuHoa.value || ''}`,
)

const thanhTroc = computed(() => asPlainObj(ketQua.value?.thanh_troc))
const thanhPct = computed(() => clampPct((Number(thanhTroc.value?.thanh_ratio) || 0) * 100))
const trocPct = computed(() => 100 - thanhPct.value)
const baselinePct = computed(() => {
  const raw = thanhTroc.value?.baseline_mean
  return clampPct((typeof raw === 'number' && Number.isFinite(raw) ? raw : 0.59) * 100)
})
const labelViTrimmed = computed(() => (typeof thanhTroc.value?.label_vi === 'string' ? thanhTroc.value.label_vi.trim() : ''))

const axes = computed(() => {
  const raw = ketQua.value?.tier1_plain_vi?.temperament_axes
  if (!Array.isArray(raw)) return []
  return raw.filter(asPlainObj).map((ax) => ({
    key: String(ax.key || ''),
    label_vi: String(ax.label_vi || ''),
    desc_vi: String(ax.desc_vi || ''),
    share_pct: clampPct(ax.share_pct),
  }))
})

const hinhTuongChinh = computed(() => {
  if (!axes.value.length) return null
  const top = [...axes.value].sort((a, b) => (b.share_pct - a.share_pct) || a.key.localeCompare(b.key))[0]
  const key = top?.key
  if (!key || !Object.hasOwn(HINH_TUONG_TRUC_2027, key)) return null
  return { axisLabel: top.label_vi, sharePct: top.share_pct, ...HINH_TUONG_TRUC_2027[key] }
})

const solar = computed(() => asPlainObj(ketQua.value?.gio_mat_troi_that))
const solarAlert = computed(() => Boolean(solar.value?.shifted_hour_branch || solar.value?.boundary_risk))

const signals = computed(() => {
  const headline = String(ketQua.value?.tier1_plain_vi?.headline || '').trim()
  const solarSum = String(solar.value?.summary_vi || '').trim()
  const t1Lines = ketQua.value?.tier1_plain_vi?.lines
  if (Array.isArray(t1Lines)) {
    const clean = t1Lines
      .filter((s) => typeof s === 'string' && s.trim())
      .map((s) => s.trim())
      .filter((s) => s !== headline && s !== solarSum)
    if (clean.length) return clean
  }
  const raw = thanhTroc.value?.signals_vi
  return Array.isArray(raw) ? raw.filter((s) => typeof s === 'string' && s.trim()) : []
})

const tier3 = computed(() => asPlainObj(ketQua.value?.tier3_classical))
const tier3Notes = computed(() => {
  const raw = tier3.value?.thanh_troc_notes
  return Array.isArray(raw) ? raw.filter((s) => typeof s === 'string' && s.trim()) : []
})
const tier3Sources = computed(() => {
  const raw = tier3.value?.sources
  return Array.isArray(raw) ? raw.filter((s) => typeof s === 'string' && s.trim()) : []
})

watch(khoaLa, () => {
  lanGoi += 1
  selectedProvince.value = ''
  emit('province-change', '')
  daTai.value = false
  dangTai.value = false
  loi.value = ''
  ketQua.value = null
  moNguyenLy.value = false
  modalSach.value.open = false
  if (drawerRef.value) drawerRef.value.open = false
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
    const prov = selectedProvince.value.trim()
    if (prov) base.birth_province = prov
    const body = kemTuHoaPhai(base)
    const res = await fetch('/api/tu-vi/holistic-verify', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
    if (!alive || phien !== lanGoi) return
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    let raw = null
    try {
      raw = await res.json()
    } catch {
      raw = null
    }
    if (!alive || phien !== lanGoi) return
    const data = asPlainObj(raw)
    const tt = asPlainObj(data?.thanh_troc)
    const t1 = asPlainObj(data?.tier1_plain_vi)
    const rawAxes = Array.isArray(t1?.temperament_axes) ? t1.temperament_axes.filter(asPlainObj) : []
    if (
      !data ||
      !tt ||
      !t1 ||
      rawAxes.length === 0 ||
      typeof tt.thanh_ratio !== 'number' ||
      !Number.isFinite(tt.thanh_ratio) ||
      tt.thanh_ratio < 0 ||
      tt.thanh_ratio > 1
    ) {
      loi.value = 'Dữ liệu kiểm chứng toàn cục chưa hợp lệ. Bạn thử mở lại sau nhé.'
      return
    }
    ketQua.value = data
    daTai.value = true
  } catch {
    if (alive && phien === lanGoi) {
      loi.value = 'Chưa tải được phần kiểm chứng toàn cục lúc này. Bạn thử mở lại sau nhé.'
    }
  } finally {
    if (alive && phien === lanGoi) dangTai.value = false
  }
}

async function khiMo(e) {
  if (!e?.target?.open || daTai.value || dangTai.value || !props.birthDatetimeLocal) return
  await taiDuLieu()
}

async function doiTinh() {
  emit('province-change', selectedProvince.value.trim())
  daTai.value = false
  await taiDuLieu()
}

function moNguonToanCuc() {
  const dau = tier3Sources.value[0] || 'Tử Vi Đẩu Số Toàn Thư'
  const info = giaiMaNguonSach(dau)
  modalSach.value = {
    open: true,
    title: info.title,
    citation: tier3Sources.value.join(' · ') || 'Đối chiếu Tam phương Tứ chính và sách gốc',
    quoteText: tier3Notes.value.join(' · ') || ketQua.value?.tier1_plain_vi?.headline || '',
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: 'Kiểm chứng toàn cục cân đối Thanh–Trọc & 5 trục khí chất.',
    isPd: info.isPd,
  }
}
</script>

<template>
  <details v-if="birthDatetimeLocal" ref="drawerRef" class="htv-drawer" :class="{ 'htv-comfort': comfort }" @toggle="khiMo">
    <summary class="htv-summary">
      Kiểm chứng toàn cục · Cân đối Thanh–Trọc &amp; 5 trục khí chất
    </summary>
    <div class="htv-body">
      <div class="htv-prov-row">
        <label class="htv-prov-label" for="htv-province">Tỉnh/thành nơi sinh (hiệu chỉnh Giờ Mặt Trời thật):</label>
        <select id="htv-province" v-model="selectedProvince" class="htv-prov-select" :disabled="dangTai" @change="doiTinh">
          <option value="">{{ defaultProvinceLabel }}</option>
          <option v-for="tinh in TINH_THANH_OPTIONS" :key="tinh.value" :value="tinh.value">{{ tinh.label }}</option>
        </select>
      </div>
      <p v-if="dangTai" class="htv-note">Đang đối chiếu cả Tam phương Tứ chính và giờ Mặt Trời thật…</p>
      <p v-else-if="loi" class="htv-err">{{ loi }}</p>
      <template v-else-if="ketQua && thanhTroc">
        <p v-if="ketQua.tier1_plain_vi?.headline" class="htv-headline">
          {{ ketQua.tier1_plain_vi.headline }}
        </p>

        <section v-if="hinhTuongChinh" class="htv-metaphor">
          <span class="htv-lbl">Hình ảnh đời thường cho nét trội · {{ hinhTuongChinh.axisLabel }} ({{ hinhTuongChinh.sharePct }}%)</span>
          <p><b>Thiên nhiên:</b> {{ hinhTuongChinh.thien_nhien }}</p>
          <p><b>Khi thuận nhịp:</b> {{ hinhTuongChinh.thuan }}</p>
          <p><b>Khi quá tải:</b> {{ hinhTuongChinh.qua_tai }}</p>
          <p class="htv-cam-lai"><b>Cách cầm lái:</b> {{ hinhTuongChinh.cam_lai }}</p>
        </section>

        <div v-if="thanhTroc.has_counterbalance || thanhTroc.vo_chinh_dieu_menh || thanhTroc.has_tuan_triet_menh" class="htv-badges">
          <span v-if="thanhTroc.has_counterbalance" class="htv-badge htv-badge-balance">
            Đan xen cả lực đỡ &amp; lực ma sát
          </span>
          <span v-if="thanhTroc.vo_chinh_dieu_menh" class="htv-badge">
            Mệnh Vô Chính Diệu (ô Bản mệnh không có sao chính · đọc kèm ô đối diện)
          </span>
          <span v-if="thanhTroc.has_tuan_triet_menh" class="htv-badge">
            Có Tuần/Triệt tại Mệnh (nhịp chững &amp; lọc lại)
          </span>
        </div>

        <section class="htv-block">
          <div class="htv-block-head">
            <span class="htv-lbl">Tỷ trọng trợ lực · ma sát (Tam phương Tứ chính)</span>
            <span class="htv-ratio-txt">Thanh {{ thanhPct }}% · Trọc/phanh {{ trocPct }}%</span>
          </div>
          <div class="htv-dual-bar" role="img" :aria-label="`Trợ lực ${thanhPct}%, ma sát ${trocPct}%`">
            <div class="htv-bar-thanh" :style="{ width: `${thanhPct}%` }"></div>
            <div class="htv-bar-troc" :style="{ width: `${trocPct}%` }"></div>
          </div>
          <p class="htv-sub">
            <template v-if="labelViTrimmed">{{ labelViTrimmed }} · </template>Mốc nền trung bình mẫu tham chiếu: ~{{ baselinePct }}%.
          </p>
        </section>

        <section v-if="axes.length" class="htv-block">
          <span class="htv-lbl">Phổ khí chất 5 trục (tổng 100%)</span>
          <div class="htv-axes">
            <div v-for="ax in axes" :key="ax.key" class="htv-axis-row">
              <div class="htv-axis-meta">
                <span class="htv-axis-name">{{ ax.label_vi }}</span>
                <span class="htv-axis-pct">{{ ax.share_pct }}%</span>
              </div>
              <div class="htv-axis-track">
                <div class="htv-axis-fill" :style="{ width: `${ax.share_pct}%` }"></div>
              </div>
              <p v-if="ax.desc_vi" class="htv-axis-desc">{{ ax.desc_vi }}</p>
            </div>
          </div>
        </section>

        <section v-if="solar?.summary_vi" class="htv-solar" :class="{ 'htv-solar-warn': solarAlert }">
          <span class="htv-lbl">Giờ Mặt Trời thật</span>
          <p>{{ solar.summary_vi }}</p>
        </section>

        <ul v-if="signals.length" class="htv-signals">
          <li v-for="(sig, idx) in signals" :key="idx">{{ sig }}</li>
        </ul>

        <div class="htv-actions" role="group" aria-label="Truy xuất nguyên lý và nguồn sách toàn cục">
          <button
            type="button"
            class="htv-pill"
            :aria-expanded="moNguyenLy"
            @click="moNguyenLy = !moNguyenLy"
          >
            Nguyên lý vận hành
          </button>
          <button
            type="button"
            class="htv-pill htv-pill-src"
            @click="moNguonToanCuc"
          >
            Nguồn sách &amp; Trích dẫn gốc
          </button>
        </div>

        <DinhLyInlineDrawer :open="moNguyenLy" context-key="toan_cuc" :toi-da="2" />

        <details v-if="tier3Notes.length || tier3Sources.length" class="htv-t3">
          <summary>Chi tiết căn cứ cổ điển (Tầng 3)</summary>
          <ul v-if="tier3Notes.length" class="htv-t3-list">
            <li v-for="(n, idx) in tier3Notes" :key="idx">{{ n }}</li>
          </ul>
          <p v-if="tier3Sources.length" class="htv-t3-src">
            Nguồn tham chiếu: {{ tier3Sources.join(' · ') }}
          </p>
        </details>

        <p v-if="ketQua.anti_doan_kien_note" class="htv-disclaimer">
          {{ ketQua.anti_doan_kien_note }}
        </p>
      </template>
    </div>

    <TuViBookSourceModal
      :open="modalSach.open"
      :comfort="comfort"
      :title="modalSach.title"
      :citation="modalSach.citation"
      quote-label="Ghi chú tổng hợp toàn cục (không phải nguyên văn cổ thư)"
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
.htv-drawer {
  --btk-scale: 1;
  font-size: calc(1rem * var(--btk-scale, 1));
  margin-top: 0.9rem;
  border: 1px solid rgba(94, 126, 108, 0.38);
  border-radius: 10px;
  background: rgba(248, 246, 239, 0.88);
  padding: 0.65rem 0.9rem;
}
.htv-drawer.htv-comfort {
  --btk-scale: 1.15;
}
.htv-summary {
  cursor: pointer;
  font-weight: 600;
  color: #31453a;
  list-style: none;
}
.htv-summary::-webkit-details-marker { display: none; }
.htv-summary::before { content: '▸ '; color: #4d735d; }
.htv-drawer[open] > .htv-summary::before { content: '▾ '; }
.htv-body { margin-top: 0.75rem; }
.htv-prov-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.45rem 0.65rem;
  margin-bottom: 0.65rem;
}
.htv-prov-label { font-size: calc(0.82rem * var(--btk-scale, 1)); font-weight: 600; color: #433a2b; }
.htv-prov-select {
  font-size: calc(0.84rem * var(--btk-scale, 1));
  padding: 0.28rem 0.55rem;
  border: 1px solid rgba(138, 106, 53, 0.42);
  border-radius: 6px;
  background: #fffdf7;
  color: #2f2a21;
}
.htv-metaphor {
  padding: 0.55rem 0.8rem;
  border-left: 3px solid #9a7438;
  background: #fffdf7;
  border-radius: 0 8px 8px 0;
  margin-bottom: 0.7rem;
}
.htv-metaphor p { margin: 0.2rem 0 0; font-size: calc(0.86rem * var(--btk-scale, 1)); line-height: 1.45; color: #352d20; }
.htv-cam-lai {
  margin-top: 0.3rem;
  padding-top: 0.25rem;
  border-top: 1px dashed rgba(180, 150, 95, 0.38);
  color: #4f3c20;
}
.htv-note, .htv-err { font-size: calc(0.92rem * var(--btk-scale, 1)); color: #4f4635; margin: 0.25rem 0; }
.htv-err { color: #8c3b2b; }
.htv-headline {
  margin: 0 0 0.55rem;
  font-size: calc(0.95rem * var(--btk-scale, 1));
  font-weight: 600;
  line-height: 1.5;
  color: #262e29;
}
.htv-badges { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.75rem; }
.htv-badge {
  font-size: calc(0.78rem * var(--btk-scale, 1));
  line-height: 1.35;
  padding: 0.22rem 0.6rem;
  border-radius: 10px;
  border: 1px solid rgba(154, 116, 56, 0.4);
  background: #fffdf7;
  color: #4f3c20;
}
.htv-badge-balance {
  border-color: rgba(62, 107, 84, 0.45);
  background: rgba(232, 241, 235, 0.85);
  color: #2c523e;
}
.htv-block {
  padding: 0.65rem 0.8rem;
  border: 1px solid rgba(168, 152, 122, 0.3);
  border-radius: 8px;
  background: #fffdf9;
  margin-bottom: 0.7rem;
}
.htv-block-head {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  gap: 0.4rem;
  margin-bottom: 0.45rem;
}
.htv-lbl {
  font-size: calc(0.76rem * var(--btk-scale, 1));
  font-weight: 700;
  color: #5b4d34;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.htv-ratio-txt { font-size: calc(0.84rem * var(--btk-scale, 1)); font-weight: 600; color: #363026; }
.htv-dual-bar {
  display: flex;
  height: 11px;
  border-radius: 999px;
  overflow: hidden;
  background: #e6dfd0;
}
.htv-bar-thanh { background: #3e6b54; height: 100%; }
.htv-bar-troc { background: #b06a34; height: 100%; }
.htv-sub { margin: 0.45rem 0 0; font-size: calc(0.84rem * var(--btk-scale, 1)); color: #544a3a; line-height: 1.45; }
.htv-axes { display: grid; gap: 0.55rem; margin-top: 0.5rem; }
.htv-axis-meta { display: flex; justify-content: space-between; font-size: calc(0.86rem * var(--btk-scale, 1)); color: #2f2a21; }
.htv-axis-name { font-weight: 600; }
.htv-axis-pct { font-variant-numeric: tabular-nums; color: #4f3c20; }
.htv-axis-track { height: 7px; border-radius: 999px; background: #ede6d7; overflow: hidden; margin-top: 0.2rem; }
.htv-axis-fill { height: 100%; background: #8a6a35; border-radius: 999px; }
.htv-axis-desc { margin: 0.15rem 0 0; font-size: calc(0.8rem * var(--btk-scale, 1)); color: #675a45; }
.htv-solar {
  padding: 0.5rem 0.75rem;
  border-left: 3px solid #4d735d;
  background: #f5f8f5;
  border-radius: 0 6px 6px 0;
  margin-bottom: 0.7rem;
}
.htv-solar-warn {
  border-left-color: #b06a34;
  background: #fdf6ee;
}
.htv-solar p { margin: 0.2rem 0 0; font-size: calc(0.86rem * var(--btk-scale, 1)); color: #363026; line-height: 1.45; }
.htv-signals { margin: 0 0 0.7rem; padding-left: 1.15rem; font-size: calc(0.87rem * var(--btk-scale, 1)); color: #332d22; line-height: 1.48; }
.htv-signals li + li { margin-top: 0.25rem; }
.htv-actions { display: flex; flex-wrap: wrap; gap: 0.45rem; margin: 0.55rem 0 0.25rem; }
.htv-pill {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 0.35rem 0.72rem;
  border: 1px solid rgba(94, 126, 108, 0.42);
  border-radius: 7px;
  background: #f2f6f3;
  color: #2c4336;
  font-size: calc(0.84rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.htv-pill-src {
  border-color: rgba(154, 116, 56, 0.42);
  background: #f4ece0;
  color: #5b4628;
}
.htv-t3 { margin-top: 0.5rem; border-top: 1px dashed rgba(154, 134, 98, 0.42); padding-top: 0.4rem; }
.htv-t3 > summary { cursor: pointer; font-size: calc(0.84rem * var(--btk-scale, 1)); font-weight: 600; color: #4f4635; }
.htv-t3-list { margin: 0.35rem 0 0; padding-left: 1.15rem; font-size: calc(0.83rem * var(--btk-scale, 1)); color: #4b402f; line-height: 1.45; }
.htv-t3-src { margin: 0.35rem 0 0; font-size: calc(0.8rem * var(--btk-scale, 1)); color: #675a45; }
.htv-disclaimer { margin: 0.7rem 0 0; font-size: calc(0.81rem * var(--btk-scale, 1)); color: #5f5340; font-style: italic; }
</style>
