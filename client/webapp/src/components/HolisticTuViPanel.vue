<script setup>
/** Kiểm chứng toàn cục Tử Vi chống Đoạn kiến (`decisions/0052–0055`, `0-LLM`, Zero-PII).
 * Mặc định đóng gọn; tải lười đúng 1 lần khi mở, tự xóa dữ liệu cũ và chặn phản hồi về trễ khi đổi người xem hoặc hủy trang.
 */
import { computed, onBeforeUnmount, ref, watch } from 'vue'
import { kemTuHoaPhai, phaiTuHoa } from '../composables/useTuHoaPhai.js'
import { resolvePersonTimezone } from '../lib/dongHo.js'

const props = defineProps({
  birthDatetimeLocal: { type: String, default: null },
  timezone: { type: String, default: 'Asia/Ho_Chi_Minh' },
  gender: { type: String, default: 'nam' },
})

const drawerRef = ref(null)
const daTai = ref(false)
const dangTai = ref(false)
const loi = ref('')
const ketQua = ref(null)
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

const khoaLa = computed(() =>
  `${props.birthDatetimeLocal || ''}|${muiHieuLuc.value}|${props.gender || ''}|${phaiTuHoa.value || ''}`,
)

const thanhTroc = computed(() => asPlainObj(ketQua.value?.thanh_troc))
const thanhPct = computed(() => clampPct((Number(thanhTroc.value?.thanh_ratio) || 0) * 100))
const trocPct = computed(() => 100 - thanhPct.value)
const baselinePct = computed(() => clampPct((Number(thanhTroc.value?.baseline_mean) || 0.59) * 100))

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

const signals = computed(() => {
  const raw = thanhTroc.value?.signals_vi
  return Array.isArray(raw) ? raw.filter((s) => typeof s === 'string' && s.trim()) : []
})

const solar = computed(() => asPlainObj(ketQua.value?.gio_mat_troi_that))
const solarAlert = computed(() => Boolean(solar.value?.shifted_hour_branch || solar.value?.boundary_risk))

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
  daTai.value = false
  dangTai.value = false
  loi.value = ''
  ketQua.value = null
  if (drawerRef.value) drawerRef.value.open = false
})

onBeforeUnmount(() => {
  alive = false
  lanGoi += 1
})

async function khiMo(e) {
  if (!e?.target?.open || daTai.value || dangTai.value || !props.birthDatetimeLocal) return
  const phien = ++lanGoi
  dangTai.value = true
  loi.value = ''
  try {
    const body = kemTuHoaPhai({
      birth_datetime_local: props.birthDatetimeLocal,
      timezone: muiHieuLuc.value,
      gender: props.gender,
    })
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
</script>

<template>
  <details v-if="birthDatetimeLocal" ref="drawerRef" class="htv-drawer" @toggle="khiMo">
    <summary class="htv-summary">
      Kiểm chứng toàn cục · Cân đối Thanh–Trọc &amp; 5 trục khí chất
    </summary>
    <div class="htv-body">
      <p v-if="dangTai" class="htv-note">Đang đối chiếu cả Tam phương Tứ chính và giờ Mặt Trời thật…</p>
      <p v-else-if="loi" class="htv-err">{{ loi }}</p>
      <template v-else-if="ketQua && thanhTroc">
        <p v-if="ketQua.tier1_plain_vi?.headline" class="htv-headline">
          {{ ketQua.tier1_plain_vi.headline }}
        </p>

        <div v-if="thanhTroc.has_counterbalance || thanhTroc.vo_chinh_dieu_menh || thanhTroc.has_tuan_triet_menh" class="htv-badges">
          <span v-if="thanhTroc.has_counterbalance" class="htv-badge htv-badge-balance">
            Đan xen cả lực đỡ &amp; lực ma sát
          </span>
          <span v-if="thanhTroc.vo_chinh_dieu_menh" class="htv-badge">
            Mệnh Vô Chính Diệu · đọc kèm đối cung
          </span>
          <span v-if="thanhTroc.has_tuan_triet_menh" class="htv-badge">
            Có Tuần/Triệt tại Mệnh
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
            <template v-if="thanhTroc.label_vi">{{ thanhTroc.label_vi }} · </template>Mốc nền trung bình mẫu tham chiếu: ~{{ baselinePct }}%.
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
  </details>
</template>

<style scoped>
.htv-drawer {
  margin-top: 0.9rem;
  border: 1px solid rgba(94, 126, 108, 0.38);
  border-radius: 10px;
  background: rgba(248, 246, 239, 0.88);
  padding: 0.65rem 0.9rem;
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
.htv-note, .htv-err { font-size: 0.92rem; color: #4f4635; margin: 0.25rem 0; }
.htv-err { color: #8c3b2b; }
.htv-headline {
  margin: 0 0 0.55rem;
  font-size: 0.95rem;
  font-weight: 600;
  line-height: 1.5;
  color: #262e29;
}
.htv-badges { display: flex; flex-wrap: wrap; gap: 0.4rem; margin-bottom: 0.75rem; }
.htv-badge {
  font-size: 0.78rem;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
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
  font-size: 0.76rem;
  font-weight: 700;
  color: #5b4d34;
  text-transform: uppercase;
  letter-spacing: 0.03em;
}
.htv-ratio-txt { font-size: 0.84rem; font-weight: 600; color: #363026; }
.htv-dual-bar {
  display: flex;
  height: 11px;
  border-radius: 999px;
  overflow: hidden;
  background: #e6dfd0;
}
.htv-bar-thanh { background: #3e6b54; height: 100%; }
.htv-bar-troc { background: #b06a34; height: 100%; }
.htv-sub { margin: 0.45rem 0 0; font-size: 0.84rem; color: #544a3a; line-height: 1.45; }
.htv-axes { display: grid; gap: 0.55rem; margin-top: 0.5rem; }
.htv-axis-meta { display: flex; justify-content: space-between; font-size: 0.86rem; color: #2f2a21; }
.htv-axis-name { font-weight: 600; }
.htv-axis-pct { font-variant-numeric: tabular-nums; color: #4f3c20; }
.htv-axis-track { height: 7px; border-radius: 999px; background: #ede6d7; overflow: hidden; margin-top: 0.2rem; }
.htv-axis-fill { height: 100%; background: #8a6a35; border-radius: 999px; }
.htv-axis-desc { margin: 0.15rem 0 0; font-size: 0.8rem; color: #675a45; }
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
.htv-solar p { margin: 0.2rem 0 0; font-size: 0.86rem; color: #363026; line-height: 1.45; }
.htv-signals { margin: 0 0 0.7rem; padding-left: 1.15rem; font-size: 0.87rem; color: #332d22; line-height: 1.48; }
.htv-signals li + li { margin-top: 0.25rem; }
.htv-t3 { margin-top: 0.5rem; border-top: 1px dashed rgba(154, 134, 98, 0.42); padding-top: 0.4rem; }
.htv-t3 > summary { cursor: pointer; font-size: 0.84rem; font-weight: 600; color: #4f4635; }
.htv-t3-list { margin: 0.35rem 0 0; padding-left: 1.15rem; font-size: 0.83rem; color: #4b402f; line-height: 1.45; }
.htv-t3-src { margin: 0.35rem 0 0; font-size: 0.8rem; color: #675a45; }
.htv-disclaimer { margin: 0.7rem 0 0; font-size: 0.81rem; color: #5f5340; font-style: italic; }
</style>
