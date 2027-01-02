<script setup>
/** Trọn bộ Định Lý Gốc Trung Đạo theo Khuôn 5 Tầng (tải động từ API, `decisions/0052`, `0054`, `0058`).
 * Mặc định đóng gọn trên giao diện, chỉ tải dữ liệu tĩnh khi người đọc bấm mở.
 * Hỗ trợ lọc nhanh theo nhãn môn (`item.mon || 'Tử Vi'`) khi danh sách đa môn.
 */
import { computed, ref } from 'vue'

defineProps({
  comfort: { type: Boolean, default: false },
})

const NHAN_5_TANG = [
  ['bao_toan', 'Phần bù trừ'],
  ['pho_thanh_troc', 'Khi sáng và khi căng'],
  ['tien_trinh_ngu_uan', 'Nhịp cảm xúc → phản ứng'],
  ['dong_khi_chieu_duyen', 'Cách gặp đúng người'],
  ['khe_tinh_thuc', 'Khe tỉnh thức'],
]

const TAT_CA = 'Tất cả'
const MAC_DINH_MON = 'Tử Vi'

const daTai = ref(false)
const dangTai = ref(false)
const loi = ref('')
const danhSach = ref([])
const monChon = ref(TAT_CA)

function nhanMon(item) {
  return (item?.mon || '').trim() || MAC_DINH_MON
}

const nhomMon = computed(() => {
  const dem = new Map()
  for (const item of danhSach.value) {
    const m = nhanMon(item)
    dem.set(m, (dem.get(m) || 0) + 1)
  }
  return [
    { ten: TAT_CA, so: danhSach.value.length },
    ...[...dem.entries()].map(([ten, so]) => ({ ten, so })),
  ]
})

const hienBoLoc = computed(() => nhomMon.value.length > 2)

const danhSachLoc = computed(() => {
  if (monChon.value === TAT_CA) return danhSach.value
  return danhSach.value.filter((item) => nhanMon(item) === monChon.value)
})

async function khiMo(e) {
  if (!e?.target?.open || daTai.value || dangTai.value) return
  dangTai.value = true
  loi.value = ''
  try {
    const res = await fetch('/api/tu-vi/dinh-ly-goc')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json().catch(() => null)
    if (!data || typeof data !== 'object' || Array.isArray(data)) {
      loi.value = 'Dữ liệu quy luật gốc chưa hợp lệ. Bạn thử mở lại sau nhé.'
      return
    }
    const list = Array.isArray(data.dinh_ly) ? data.dinh_ly : []
    if (!list.length) {
      loi.value = 'Chưa có dữ liệu quy luật lúc này. Bạn thử mở lại sau nhé.'
      return
    }
    danhSach.value = list
    monChon.value = TAT_CA
    daTai.value = true
  } catch {
    loi.value = 'Chưa tải được phần giải thích quy luật lúc này. Bạn thử mở lại sau nhé.'
  } finally {
    dangTai.value = false
  }
}
</script>

<template>
  <details class="dlg-drawer" :class="{ 'dlg-comfort': comfort }" @toggle="khiMo">
    <summary class="dlg-summary">
      Vì sao mọi việc trong đời thường đi thành cặp? · {{ danhSach.length ? `${danhSach.length} quy luật gốc` : 'bộ quy luật gốc' }}
    </summary>
    <div class="dlg-body">
      <p v-if="dangTai" class="dlg-note">Đang mở bộ quy luật gốc…</p>
      <p v-else-if="loi" class="dlg-err">{{ loi }}</p>
      <template v-else-if="danhSach.length">
        <div v-if="hienBoLoc" class="dlg-filters" role="group" aria-label="Lọc theo môn">
          <button
            v-for="nhom in nhomMon"
            :key="nhom.ten"
            type="button"
            class="dlg-chip"
            :class="{ 'dlg-chip-active': monChon === nhom.ten }"
            :aria-pressed="monChon === nhom.ten"
            @click="monChon = nhom.ten"
          >
            {{ nhom.ten }} <span class="dlg-chip-count">{{ nhom.so }}</span>
          </button>
        </div>
        <div class="dlg-list">
          <details v-for="item in danhSachLoc" :key="item.id" class="dlg-card">
            <summary class="dlg-card-head">
              <span class="dlg-card-top">
                <strong class="dlg-card-title">{{ item.ten }}</strong>
                <span class="dlg-mon-tag">{{ nhanMon(item) }}</span>
              </span>
              <span class="dlg-card-short">{{ item.tom_tat_doi_thuong }}</span>
            </summary>
            <div v-if="item.tuong_thien_nhien || item.tuong_hien_dai_thuan || item.tuong_hien_dai_qua_tai" class="dlg-ht">
              <p v-if="item.tuong_thien_nhien"><b>Thiên nhiên:</b> {{ item.tuong_thien_nhien }}</p>
              <p v-if="item.tuong_hien_dai_thuan"><b>Khi thuận nhịp:</b> {{ item.tuong_hien_dai_thuan }}</p>
              <p v-if="item.tuong_hien_dai_qua_tai"><b>Khi quá tải:</b> {{ item.tuong_hien_dai_qua_tai }}</p>
            </div>
            <dl class="dlg-tiers">
              <template v-for="[khoa, nhan] in NHAN_5_TANG" :key="khoa">
                <div v-if="item[khoa]" class="dlg-tier" :class="{ 'dlg-tier-khe': khoa === 'khe_tinh_thuc' }">
                  <dt>{{ nhan }}</dt>
                  <dd>{{ item[khoa] }}</dd>
                </div>
              </template>
            </dl>
          </details>
        </div>
      </template>
    </div>
  </details>
</template>

<style scoped>
.dlg-drawer {
  --btk-scale: 1;
  font-size: calc(1rem * var(--btk-scale, 1));
  margin-top: 1.25rem;
  border: 1px solid rgba(180, 150, 95, 0.35);
  border-radius: 10px;
  background: rgba(250, 246, 238, 0.72);
  padding: 0.65rem 0.9rem;
}
.dlg-drawer.dlg-comfort {
  --btk-scale: 1.15;
}
.dlg-summary {
  cursor: pointer;
  font-weight: 600;
  color: #5b4628;
  list-style: none;
}
.dlg-summary::-webkit-details-marker { display: none; }
.dlg-summary::before { content: '▸ '; color: #9a7438; }
.dlg-drawer[open] > .dlg-summary::before { content: '▾ '; }
.dlg-body { margin-top: 0.75rem; }
.dlg-note, .dlg-err { font-size: calc(0.92rem * var(--btk-scale, 1)); color: #5b4628; margin: 0.25rem 0; }
.dlg-err { color: #8c3b2b; }
.dlg-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  margin-bottom: 0.75rem;
}
.dlg-chip {
  display: inline-flex;
  align-items: center;
  gap: 0.28rem;
  min-height: 36px;
  padding: 0.35rem 0.72rem;
  border-radius: 999px;
  border: 1px solid rgba(154, 116, 56, 0.38);
  background: #fffdf9;
  color: #5b4628;
  font-size: calc(0.8rem * var(--btk-scale, 1));
  cursor: pointer;
}
.dlg-chip:hover { background: #f4ecdc; }
.dlg-chip-active {
  background: #6b5026;
  border-color: #6b5026;
  color: #fffaf0;
}
.dlg-chip-count {
  font-size: calc(0.74rem * var(--btk-scale, 1));
  opacity: 0.82;
}
.dlg-list { display: grid; gap: 0.6rem; }
.dlg-card {
  border: 1px solid rgba(180, 150, 95, 0.28);
  border-radius: 8px;
  background: #fffdf9;
  padding: 0.55rem 0.8rem;
}
.dlg-card-head { cursor: pointer; display: flex; flex-direction: column; gap: 0.2rem; }
.dlg-card-top {
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.4rem;
}
.dlg-card-title { color: #3c2f1c; font-size: calc(0.95rem * var(--btk-scale, 1)); }
.dlg-mon-tag {
  font-size: calc(0.72rem * var(--btk-scale, 1));
  font-weight: 600;
  color: #7b5d2b;
  background: rgba(242, 234, 216, 0.75);
  border: 1px solid rgba(180, 150, 95, 0.3);
  border-radius: 999px;
  padding: 0.08rem 0.5rem;
  white-space: nowrap;
}
.dlg-card-short { color: #594b36; font-size: calc(0.9rem * var(--btk-scale, 1)); line-height: 1.45; }
.dlg-tiers { margin: 0.65rem 0 0.15rem; display: grid; gap: 0.45rem; }
.dlg-ht {
  margin-top: 0.55rem;
  padding: 0.45rem 0.65rem;
  background: rgba(245, 238, 223, 0.6);
  border-radius: 6px;
}
.dlg-ht p { margin: 0.15rem 0; font-size: calc(0.87rem * var(--btk-scale, 1)); line-height: 1.45; color: #362c1e; }
.dlg-tier dt { font-size: calc(0.8rem * var(--btk-scale, 1)); font-weight: 700; color: #7b5d2b; margin-bottom: 0.1rem; }
.dlg-tier dd { margin: 0; font-size: calc(0.88rem * var(--btk-scale, 1)); color: #2f281d; line-height: 1.5; }
.dlg-tier-khe {
  border-left: 3px solid #8a6a35;
  padding-left: 0.6rem;
  background: rgba(242, 234, 216, 0.55);
  border-radius: 0 6px 6px 0;
  padding-top: 0.3rem;
  padding-bottom: 0.3rem;
}
</style>
