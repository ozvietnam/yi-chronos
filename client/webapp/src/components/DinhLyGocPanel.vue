<script setup>
/** Trọn bộ 42 Định Lý Gốc Trung Đạo theo Khuôn 5 Tầng (`decisions/0052`, `0054`).
 * Mặc định đóng gọn trên giao diện, chỉ tải dữ liệu tĩnh khi người đọc bấm mở.
 */
import { ref } from 'vue'

const NHAN_5_TANG = [
  ['bao_toan', 'Phần bù trừ'],
  ['pho_thanh_troc', 'Khi sáng và khi căng'],
  ['tien_trinh_ngu_uan', 'Nhịp cảm xúc → phản ứng'],
  ['dong_khi_chieu_duyen', 'Cách gặp đúng người'],
  ['khe_tinh_thuc', 'Khe tỉnh thức'],
]

const daTai = ref(false)
const dangTai = ref(false)
const loi = ref('')
const danhSach = ref([])

async function khiMo(e) {
  if (!e?.target?.open || daTai.value || dangTai.value) return
  dangTai.value = true
  loi.value = ''
  try {
    const res = await fetch('/api/tu-vi/dinh-ly-goc')
    if (!res.ok) throw new Error(`HTTP ${res.status}`)
    const data = await res.json()
    const list = Array.isArray(data?.dinh_ly) ? data.dinh_ly : []
    if (!list.length) {
      loi.value = 'Chưa có dữ liệu quy luật lúc này. Bạn thử mở lại sau nhé.'
      return
    }
    danhSach.value = list
    daTai.value = true
  } catch {
    loi.value = 'Chưa tải được phần giải thích quy luật lúc này. Bạn thử mở lại sau nhé.'
  } finally {
    dangTai.value = false
  }
}
</script>

<template>
  <details class="dlg-drawer" @toggle="khiMo">
    <summary class="dlg-summary">
      Vì sao mọi việc trong đời thường đi thành cặp? · {{ danhSach.length || 42 }} quy luật gốc
    </summary>
    <div class="dlg-body">
      <p v-if="dangTai" class="dlg-note">Đang mở 42 quy luật gốc…</p>
      <p v-else-if="loi" class="dlg-err">{{ loi }}</p>
      <div v-else-if="danhSach.length" class="dlg-list">
        <details v-for="item in danhSach" :key="item.id" class="dlg-card">
          <summary class="dlg-card-head">
            <strong class="dlg-card-title">{{ item.ten }}</strong>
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
    </div>
  </details>
</template>

<style scoped>
.dlg-drawer {
  margin-top: 1.25rem;
  border: 1px solid rgba(180, 150, 95, 0.35);
  border-radius: 10px;
  background: rgba(250, 246, 238, 0.72);
  padding: 0.65rem 0.9rem;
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
.dlg-note, .dlg-err { font-size: 0.92rem; color: #5b4628; margin: 0.25rem 0; }
.dlg-err { color: #8c3b2b; }
.dlg-list { display: grid; gap: 0.6rem; }
.dlg-card {
  border: 1px solid rgba(180, 150, 95, 0.28);
  border-radius: 8px;
  background: #fffdf9;
  padding: 0.55rem 0.8rem;
}
.dlg-card-head { cursor: pointer; display: flex; flex-direction: column; gap: 0.2rem; }
.dlg-card-title { color: #3c2f1c; font-size: 0.95rem; }
.dlg-card-short { color: #594b36; font-size: 0.9rem; line-height: 1.45; }
.dlg-tiers { margin: 0.65rem 0 0.15rem; display: grid; gap: 0.45rem; }
.dlg-ht {
  margin-top: 0.55rem;
  padding: 0.45rem 0.65rem;
  background: rgba(245, 238, 223, 0.6);
  border-radius: 6px;
}
.dlg-ht p { margin: 0.15rem 0; font-size: 0.87rem; line-height: 1.45; color: #362c1e; }
.dlg-tier dt { font-size: 0.8rem; font-weight: 700; color: #7b5d2b; margin-bottom: 0.1rem; }
.dlg-tier dd { margin: 0; font-size: 0.88rem; color: #2f281d; line-height: 1.5; }
.dlg-tier-khe {
  border-left: 3px solid #8a6a35;
  padding-left: 0.6rem;
  background: rgba(242, 234, 216, 0.55);
  border-radius: 0 6px 6px 0;
  padding-top: 0.3rem;
  padding-bottom: 0.3rem;
}
</style>
