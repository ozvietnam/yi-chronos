<template>
  <section v-if="cung.length" class="mhc">
    <h3>Mười hai mặt của đời mình</h3>
    <p class="mhc-dan">
      Mỗi mục là một cung trên lá số. Dưới mỗi cung là lời sách về đúng các sao đang đứng ở đó, đã đổi chữ nghề
      thành lời thường. Bấm vào nguồn để xem nguyên văn.
    </p>

    <details v-for="(c, i) in cung" :key="c.cung" class="mhc-cung" :open="i === 0">
      <summary>
        <span class="mhc-ten">{{ c.ten }}</span>
        <span class="mhc-noi">{{ c.noi_ve }}</span>
        <span class="mhc-sao">{{ dongSao(c) }}</span>
      </summary>

      <div class="mhc-than">
        <p v-if="c.nhac" class="mhc-nhac">{{ c.nhac }}</p>
        <p v-if="c.muon_sao" class="mhc-phu">
          Cung này không có sao chính. Sách dạy lúc đó mượn sao của cung đối diện để đọc: {{ c.sao.join(', ') }}.
        </p>

        <ul v-if="c.cau.length">
          <li v-for="cau in hienRa(c)" :key="cau.atom_id">
            <span class="mhc-rieng">{{ cau.sao }}<template v-if="cau.rieng"> · đúng thế sao của lá này</template></span>
            {{ cau.loi }}
            <small v-if="cau.chua_chac" class="mhc-phu">Máy chưa chắc câu này hợp lá: {{ cau.chua_chac }}.</small>
            <details class="mhc-nguon">
              <summary>{{ cau.la_loi_sach ? '' : 'Diễn giải · ' }}{{ cau.nguon.join(' · ') }}</summary>
              <blockquote>{{ cau.nguyen_van }}</blockquote>
            </details>
          </li>
        </ul>
        <p v-else class="mhc-phu">Sách trong kho chưa có câu nào nói thẳng về người có thế sao này.</p>

        <button v-if="c.cau.length > c.hien" class="mhc-them" @click="mo[c.cung] = !mo[c.cung]">
          {{ mo[c.cung] ? 'Thu gọn' : `Xem thêm ${c.cau.length - c.hien} câu` }}
        </button>
        <details v-if="c.khac.length" class="mhc-nguon mhc-khac">
          <summary>{{ c.khac.length }} câu khác, để nguyên văn</summary>
          <template v-for="n in nhomKhac(c)" :key="n.vi">
            <p>{{ n.ten }}</p>
            <blockquote v-for="k in n.cau" :key="k.atom_id">{{ k.nguyen_van }} <small>({{ k.nguon }})</small></blockquote>
          </template>
        </details>
        <p class="mhc-soi">Tự soi: {{ c.tu_soi }}</p>
      </div>
    </details>

    <p class="mhc-phu">
      Tử Vi mượn khung chẩn, nhân, dứt, đạo của nhà Phật để soi tâm, không phải giáo lý Phật giáo chính thống; lá số không
      thay tu học hay y tế. Câu ở đây là câu sách đã thay chữ nghề theo một bảng cố định; chỗ nào lệch thì theo nguyên văn.
    </p>
  </section>
</template>

<script setup>
import { reactive, watch } from 'vue'

const props = defineProps({ cung: { type: Array, default: () => [] } })
const mo = reactive({})
watch(() => props.cung, () => Object.keys(mo).forEach(k => delete mo[k]))  // đổi lá số thì thu gọn lại

const dongSao = c => (c.sao.length ? c.sao.join(', ') + (c.muon_sao ? ' (mượn)' : '') : 'không có sao chính')
const hienRa = c => (mo[c.cung] ? c.cau : c.cau.slice(0, c.hien))

// Câu không xếp vào phần chính vẫn mở ra xem được, có nói vì sao để riêng.
const VI_SAO = {
  cach_xem: 'Chỉ nói cách xem sao, chưa nói gì về người:',
  phu_co: 'Phú cổ, khó đọc nếu chưa học:',
  benh_nang: 'Lời sách về bệnh nặng, sống chết. Đây là lời cổ về một cấu hình sao, không phải chẩn đoán:',
}
const nhomKhac = c => Object.entries(VI_SAO)
  .map(([vi, ten]) => ({ vi, ten, cau: c.khac.filter(k => k.vi === vi) }))
  .filter(n => n.cau.length)
</script>

<style scoped>
.mhc { margin: 32px 0; padding: 20px; border-radius: 8px; background: var(--read-surface); border: 1px solid var(--read-border); }
.mhc h3 { margin: 0 0 4px; color: var(--read-heading); }
.mhc-dan, .mhc-phu { color: var(--read-text-dim); font-size: 0.92em; }
.mhc-cung { border-top: 1px solid var(--read-rule); }
.mhc-cung > summary { cursor: pointer; padding: 12px 4px; display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; }
.mhc-cung > summary:focus-visible, .mhc-them:focus-visible { outline: 2px solid var(--read-heading); outline-offset: 2px; }
.mhc-ten { font-weight: 700; color: var(--read-heading); }
.mhc-noi { flex: 1 1 180px; }
.mhc-sao { color: var(--read-text-dim); font-size: 0.92em; }
.mhc-than { padding: 0 4px 16px; max-width: 70ch; }
.mhc-than ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 14px; }
.mhc-rieng { display: block; font-size: 0.82em; font-weight: 600; color: var(--read-heading); }
.mhc-nguon { font-size: 0.85em; color: var(--read-text-dim); margin-top: 2px; }
.mhc-nguon > summary { cursor: pointer; }
.mhc-nguon blockquote { margin: 6px 0 0; padding: 8px 12px; background: var(--read-bg-soft); border-radius: 6px; color: var(--read-text); overflow-wrap: anywhere; }
.mhc-khac { margin-top: 12px; }
.mhc-khac p { margin: 10px 0 0; }
.mhc-nhac { background: var(--read-bg-soft); border-radius: 6px; padding: 8px 12px; font-size: 0.92em; }
.mhc-them { margin-top: 12px; min-height: 40px; padding: 6px 14px; border: 1px solid var(--read-border); border-radius: 6px; background: transparent; color: var(--read-text); cursor: pointer; }
.mhc-soi { margin: 14px 0 0; font-style: italic; }
</style>
