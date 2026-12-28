<template>
  <section v-if="cung.length" class="mhc">
    <h3>Mười hai mặt của đời mình</h3>
    <p class="mhc-dan">
      Mỗi mục là một cung trên lá số. Dưới mỗi cung là lời sách về đúng các sao đang đứng ở đó, đã đổi chữ nghề
      thành lời thường. Bấm vào nguồn để xem nguyên văn. Ý nào nhiều sách cùng nói thì đặt lên trước, sách nào nói
      khác thì để ngay bên cạnh. Cùng nói chưa chắc đã đúng, vì sách sau hay chép sách trước.
    </p>

    <details v-if="cung[0].khung" class="mhc-goc">
      <summary>Vì sao từ các sao lại đọc ra những điều này?</summary>
      <p>
        <b>Mỗi sao là một chữ.</b> Sách gốc gọi mỗi sao chính bằng một chữ: Phá Quân là “hao”, Cự Môn là “ám”, Thiên Lương là
        “ấm” (che chở). Mỗi cung là một câu hỏi về đời mình. Đọc lá số là đem chữ ấy đặt vào câu hỏi: “hao” đặt vào nhà cửa
        thì nhà cửa hay đổi.
      </p>
      <p>
        <b>Các sao đi thành khuôn.</b> Ai có {{ cung[0].khung.sao.join(' và ') }} ở cung {{ cung[0].khung.o }} thì cũng có
        {{ keoTheo(cung[0].khung) }}. Vì thế mười hai cung là một bức tranh, không phải mười hai chuyện rời nhau.
      </p>
      <p>
        <b>Chỗ chưa chứng minh được.</b> Vì sao lúc sinh lại ứng với một khuôn sao thì sách đặt làm tiền đề, chưa có phép đo nào
        xác nhận. Hãy dùng lá số để tự soi, đừng dùng để đoán chắc.
      </p>
    </details>

    <details v-for="(c, i) in cung" :id="`cung-${c.cung}`" :key="c.cung" class="mhc-cung" :open="i === 0">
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

        <div v-if="c.dong_dang?.length" class="mhc-dd">
          <h4>Các sách gặp nhau, và chỗ nói khác</h4>
          <details v-for="d in c.dong_dang" :key="d.y">
            <summary>
              <b>{{ hoaDau(d.y) }}</b> <span class="mhc-phai">{{ aiNoi(d.phai) }}</span>
              <span v-if="d.khac" class="mhc-khacy">Nói khác: {{ d.khac.y }} <span class="mhc-phai">{{ aiNoi(d.khac.phai) }}</span></span>
            </summary>
            <p v-for="t in d.trich" :key="t.phai + t.loi"><span v-if="t.nhan" class="mhc-nhan">{{ t.nhan }}</span>{{ t.loi }} <small>({{ t.nguon }})</small></p>
            <p v-for="v in d.vi_sao || []" :key="v.loi" class="mhc-vs"><b>Vì sao:</b> {{ v.loi }} <small>({{ nguonVs(v) }})</small></p>
            <p v-for="t in d.khac?.trich || []" :key="'khac' + t.phai + t.loi"><span class="mhc-phai">Nói khác:</span> <span v-if="t.nhan" class="mhc-nhan">{{ t.nhan }}</span>{{ t.loi }} <small>({{ t.nguon }})</small></p>
            <p v-for="v in d.khac?.vi_sao || []" :key="'khac' + v.loi" class="mhc-vs"><b>Vì sao có lời khác ấy:</b> {{ v.loi }} <small>({{ nguonVs(v) }})</small></p>
          </details>
        </div>

        <ul v-if="c.cau.length">
          <li v-for="cau in hienRa(c)" :key="cau.atom_id">
            <span class="mhc-rieng">{{ cau.sao }}<template v-if="cau.rieng"> · đúng thế sao của lá này</template></span>
            <span v-if="cau.nhan" class="mhc-nhan">{{ cau.nhan }}</span>
            {{ cau.loi }}
            <small v-if="cau.vi_nam" class="mhc-phu mhc-dong"><b>Vì sao sách nhắc tới năm sinh:</b> {{ cau.vi_nam }}. (Suy ra từ cách an sao, sách không ghi lý do.)</small>
            <small v-if="cau.benh_nang" class="mhc-phu mhc-dong">Lời sách cổ về một thế sao, không phải chẩn đoán. Có dấu hiệu trong người thì đi khám.</small>
            <small v-if="cau.chua_chac" class="mhc-phu">Máy chưa chắc câu này hợp lá: {{ cau.chua_chac }}.</small>
            <details class="mhc-nguon">
              <summary>{{ cau.nguon.join(' · ') }}</summary>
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
            <p v-if="n.vi === 'tu_hai'" class="mhc-giup">
              Nếu lúc này anh chị thấy không muốn sống nữa, xin đừng ở một mình với ý ấy. Hãy nói ngay với một người mình tin, hoặc gọi đường dây nóng
              Ngày Mai <a href="tel:0963061414">096 306 1414</a> (13:00–20:30, thứ Tư đến Chủ nhật). Đang nguy hiểm thì gọi cấp cứu <a href="tel:115">115</a>.
            </p>
            <blockquote v-for="k in n.cau" :key="k.atom_id"><span v-if="k.nhan" class="mhc-nhan">{{ k.nhan }}</span>{{ k.nguyen_van }} <small>({{ k.nguon }})</small></blockquote>
          </template>
        </details>
        <p class="mhc-soi">Tự soi: {{ c.tu_soi }}</p>
      </div>
    </details>

    <p class="mhc-phu">
      Tử Vi mượn khung chẩn, nhân, dứt, đạo của nhà Phật để soi tâm, không phải giáo lý Phật giáo chính thống; lá số không
      thay tu học hay y tế. Câu ở đây là câu sách đã thay chữ nghề theo một bảng cố định; chỗ nào lệch thì theo nguyên văn. Câu có nhãn “Diễn giải”
      là lời tóm lại ý của sách hoặc của video, không phải nguyên văn.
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

const hoaDau = s => s[0].toUpperCase() + s.slice(1)
const keoTheo = k => k.keo_theo.map(x => `${x.sao.join(', ')} ở ${x.cung}`).join('; ')
const nguonVs = v => (v.bac === 'suy' ? `suy ra từ chữ ấy, sách không nói thẳng; chữ lấy ở ${v.nguon}` : v.nguon)
const aiNoi = p => (p.length > 1 ? `${p.length} phái cùng nói: ${p.join(', ')}` : `theo ${p[0]}`)

// Câu không xếp vào phần chính vẫn mở ra xem được, có nói vì sao để riêng.
const VI_SAO = {
  cach_xem: 'Chỉ nói cách xem sao, chưa nói gì về người:',
  phu_co: 'Phú cổ, khó đọc nếu chưa học:',
  benh_nang: 'Lời sách về bệnh nặng, sống chết. Đây là lời cổ về một cấu hình sao, không phải chẩn đoán:',
  loi_che: 'Lời xưa chê nặng về tính nết, thân phận, theo nếp nghĩ thời ấy. Giữ lại cho đủ sách, không phải lời nhận xét về mình:',
  chuyen_rieng: 'Lời sách về chuyện chăn gối, sức khỏe tình dục. Sách tả một thế sao theo nếp nghĩ thời trước, không phải nhận xét về mình hay về người bạn đời:',
  tu_hai: 'Lời sách nói tới lúc chán sống, tự hại. Sách tả một thế sao, không nói rằng việc ấy sẽ tới, và ai cũng có thể gặp lúc như vậy:',
}
const nhomKhac = c => Object.entries(VI_SAO)
  .map(([vi, ten]) => ({ vi, ten, cau: c.khac.filter(k => k.vi === vi) }))
  .filter(n => n.cau.length)
</script>

<style scoped>
.mhc { margin: 28px 0; padding: 20px 0 0; border-top: 1px solid var(--read-border); background: transparent; color: var(--read-text); }
.mhc h3 { margin: 0 0 6px; font-family: var(--font-display); font-size: 1.25rem; color: var(--read-heading); }
.mhc-dan, .mhc-phu { color: var(--read-text-dim); font-size: 0.9375rem; line-height: 1.6; }
.mhc-giup { padding: 10px 12px; border-left: 2px solid var(--read-heading); color: var(--read-text); background: var(--read-cite-bg); }
.mhc-giup a { color: var(--read-heading); font-weight: 600; white-space: nowrap; }
.mhc-cung { border-top: 1px solid var(--read-border); }
.mhc-cung:last-of-type { border-bottom: 1px solid var(--read-border); }
.mhc-cung > summary { cursor: pointer; padding: 14px 4px; display: flex; flex-wrap: wrap; gap: 4px 12px; align-items: baseline; }
.mhc-cung > summary:focus-visible, .mhc-them:focus-visible { outline: 2px solid var(--read-rule); outline-offset: 2px; }
.mhc-ten { font-family: var(--font-display); font-size: 1.05rem; font-weight: 700; color: var(--read-heading); }
.mhc-noi { flex: 1 1 180px; }
.mhc-sao { color: var(--read-text-dim); font-size: 0.9rem; }
.mhc-than { padding: 0 4px 18px; max-width: 70ch; }
.mhc-than ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 14px; }
.mhc-dd { margin: 0 0 18px; padding: 12px 14px; border-left: 2px solid var(--read-rule); background: var(--read-bg-soft); border-radius: 0 6px 6px 0; }
.mhc-dd h4 { margin: 0 0 6px; font-family: var(--font-display); font-size: 0.95rem; color: var(--read-heading); }
.mhc-dd summary { cursor: pointer; padding: 6px 0; }
.mhc-dd p { margin: 4px 0 8px; padding-left: 16px; font-size: 0.92em; overflow-wrap: anywhere; }
.mhc-dd .mhc-vs { margin-left: 16px; padding: 6px 10px; background: var(--read-cite-bg); border-radius: 4px; }
.mhc-goc { margin: 0 0 16px; padding: 6px 0 6px 14px; border-left: 2px solid var(--read-border); }
.mhc-goc > summary { cursor: pointer; padding: 6px 0; font-weight: 600; color: var(--read-heading); }
.mhc-goc p { max-width: 70ch; }
.mhc-phai { color: var(--read-text-dim); font-size: 0.88em; }
.mhc-khacy { display: block; padding-left: 16px; }
.mhc-dong { display: block; }
.mhc-rieng { display: block; font-size: 0.82em; font-weight: 600; color: var(--read-heading); }
.mhc-nhan { display: inline-block; margin-right: 6px; padding: 0 6px; border: 1px solid var(--read-border); border-radius: 4px; font-size: 0.78em; color: var(--read-text-dim); }
.mhc-nguon { font-size: 0.875rem; color: var(--read-text-dim); margin-top: 2px; }
.mhc-nguon > summary { cursor: pointer; }
.mhc-nguon blockquote { margin: 6px 0 0; padding: 8px 12px; background: var(--read-bg-soft); border-left: 2px solid var(--read-cite-accent); border-radius: 0 4px 4px 0; color: var(--read-text); overflow-wrap: anywhere; }
.mhc-khac { margin-top: 12px; }
.mhc-khac p { margin: 10px 0 0; }
.mhc-nhac { background: var(--read-note-bg); border-left: 2px solid var(--read-note-accent); border-radius: 0 4px 4px 0; padding: 8px 12px; font-size: 0.92em; }
.mhc-them { margin-top: 12px; min-height: 40px; padding: 6px 14px; border: 1px solid var(--read-border); border-radius: 6px; background: transparent; color: var(--read-text); cursor: pointer; }
.mhc-them:hover { border-color: var(--read-rule); color: var(--read-heading); }
.mhc-soi { margin: 14px 0 0; font-style: italic; }
</style>
