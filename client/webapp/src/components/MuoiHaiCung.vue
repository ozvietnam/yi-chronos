<template>
  <section v-if="cung.length" class="mhc" :class="{ 'mhc-comfort': comfort }">
    <h3>Mười hai mặt của đời mình</h3>
    <p class="mhc-dan">
      Mỗi mục là một mảng đời sống trên lá số, mở sẵn bằng lời thường để đọc hiểu ngay trong nửa phút.
      Muốn xem giải thích vì sao hay đối chiếu nguyên văn sách cổ, anh chị bấm mở hai ngăn bên dưới.
    </p>

    <details v-for="(c, i) in cung" :id="`cung-${c.cung}`" :key="c.cung" class="mhc-cung" :open="i === 0">
      <summary>
        <span class="mhc-ten">{{ hienTenCung(c.ten) }}</span>
        <span class="mhc-noi">{{ hienTenCung(c.noi_ve) }}</span>
        <span class="mhc-sao">{{ dongSao(c) }}</span>
      </summary>

      <div class="mhc-than">
        <!-- Tầng 1 (mở sẵn): 100% tiếng Việt đời thường, 0 thuật ngữ nghề, 0 trích dẫn sách cổ -->
        <div v-if="c.doi_thuong" class="mhc-t1">
          <div v-if="c.hinh_tuong" class="mhc-ht">
            <span class="mhc-t1-lbl">
              Hình ảnh dễ liên tưởng<template v-if="c.muon_sao"> · nét tham khảo</template><template v-else-if="c.sao?.length > 1"> · nét nổi bật</template>
            </span>
            <p class="mhc-ht-dong"><b>Thiên nhiên:</b> {{ c.hinh_tuong.tuong_thien_nhien }}</p>
            <p class="mhc-ht-dong"><b>Khi thuận nhịp:</b> {{ c.hinh_tuong.tuong_hien_dai_thuan }}</p>
            <p class="mhc-ht-dong"><b>Khi quá tải:</b> {{ c.hinh_tuong.tuong_hien_dai_qua_tai }}</p>
            <p v-if="c.hinh_tuong.cach_cam_lai" class="mhc-ht-dong mhc-ht-lai"><b>Cách cầm lái:</b> {{ c.hinh_tuong.cach_cam_lai }}</p>
          </div>
          <div class="mhc-t1-item">
            <span class="mhc-t1-lbl">Vận hành ngoài đời</span>
            <p>{{ c.doi_thuong.van_hanh }}</p>
          </div>
          <div class="mhc-t1-item mhc-t1-cang">
            <span class="mhc-t1-lbl">Chỗ dễ căng hoặc dễ vấp</span>
            <p>{{ c.doi_thuong.diem_cang }}</p>
          </div>
          <div class="mhc-t1-item mhc-t1-viec">
            <span class="mhc-t1-lbl">Một việc nhỏ làm ngay hôm nay</span>
            <p>{{ c.doi_thuong.viec_hom_nay }}</p>
          </div>
          <p v-if="c.doi_thuong.khe_tinh_thuc" class="mhc-khe">
            <b>Khe tỉnh thức:</b> {{ c.doi_thuong.khe_tinh_thuc }}
          </p>
        </div>
        <p v-else class="mhc-phu">
          Mở phần bên dưới để xem giải thích sâu và tài liệu sách cổ cho mảng {{ hienTenCung(c.noi_ve) }}.
        </p>

        <p v-if="coTuHai(c)" class="mhc-giup">
          Nếu lúc này anh chị thấy không muốn sống nữa, xin đừng ở một mình với ý ấy. Hãy nói ngay với một người mình tin, hoặc gọi đường dây nóng
          Ngày Mai <a href="tel:0963061414">096 306 1414</a> (13:00–20:30, thứ Tư đến Chủ nhật). Đang nguy hiểm thì gọi cấp cứu <a href="tel:115">115</a>.
        </p>

        <p class="mhc-soi">Tự soi: <template v-for="(seg, si) in tachDam(c.tu_soi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></p>

        <div class="mhc-actions" role="group" aria-label="Truy xuất nguyên lý và nguồn sách tại chỗ">
          <button
            type="button"
            class="mhc-pill"
            :aria-expanded="Boolean(moNguyenLy[c.cung])"
            @click="moNguyenLy[c.cung] = !moNguyenLy[c.cung]"
          >
            Nguyên lý vận hành
          </button>
          <button
            type="button"
            class="mhc-pill mhc-pill-src"
            @click="moNguonCung(c)"
          >
            Nguồn sách &amp; Trích dẫn gốc
          </button>
        </div>

        <DinhLyInlineDrawer :open="Boolean(moNguyenLy[c.cung])" :context-key="c.cung" :toi-da="2" />

        <!-- Tầng 2 (mặc định đóng): Giải thích sâu vì sao có xu hướng này -->
        <details v-if="c.dong_dang?.length || c.khung || c.nhac || c.muon_sao" class="mhc-tier mhc-t2">
          <summary>Vì sao có xu hướng này?</summary>
          <div class="mhc-tier-body">
            <p v-if="c.nhac" class="mhc-nhac">{{ c.nhac }}</p>
            <p v-if="c.muon_sao" class="mhc-phu">
              Mảng này không có sao chính đóng sẵn, nên tham khảo thêm bộ sao đối diện: {{ c.sao.join(', ') }}.
            </p>
            <div v-if="c.khung" class="mhc-goc">
              <p>
                <b>Mỗi sao là một chữ.</b> Sách gốc gọi mỗi sao chính bằng một chữ (ví dụ Phá Quân là “hao”, Cự Môn là “ám”, Thiên Lương là
                “ấm”). Đem chữ ấy đặt vào câu hỏi của từng mảng đời sẽ thấy xu hướng chính.
              </p>
              <p>
                <b>Các sao đi thành khuôn.</b> Ai có {{ c.khung.sao.join(' và ') }} ở {{ hienTenCung(c.khung.o) }} thì cũng có
                {{ keoTheo(c.khung) }}. Vì thế mười hai mảng là một bức tranh liền mạch.
              </p>
              <p>
                <b>Chỗ chưa chứng minh được.</b> Vì sao lúc sinh ứng với một khuôn sao là tiền đề cổ học, chưa có phép đo nào
                xác nhận. Hãy dùng để tự soi, đừng dùng để đoán chắc.
              </p>
            </div>
            <div v-if="c.dong_dang?.length" class="mhc-dd">
              <h4>Các sách gặp nhau, và chỗ nói khác</h4>
              <p class="mhc-phu">Cùng nói chưa chắc đã đúng, vì sách sau hay chép sách trước.</p>
              <details v-for="d in c.dong_dang" :key="d.y">
                <summary>
                  <b>{{ hoaDau(d.y) }}</b> <span class="mhc-phai">{{ aiNoi(d.phai) }}</span>
                  <span v-if="d.khac" class="mhc-khacy">Nói khác: {{ d.khac.y }} <span class="mhc-phai">{{ aiNoi(d.khac.phai) }}</span></span>
                </summary>
                <p v-for="t in d.trich" :key="t.phai + t.loi"><span v-if="t.nhan" class="mhc-nhan">{{ t.nhan }}</span><template v-for="(seg, si) in tachDam(t.loi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template> <small>({{ t.nguon }})</small></p>
                <p v-for="v in d.vi_sao || []" :key="v.loi" class="mhc-vs"><b>Vì sao:</b> <template v-for="(seg, si) in tachDam(v.loi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template> <small>({{ nguonVs(v) }})</small></p>
                <p v-for="t in d.khac?.trich || []" :key="'khac' + t.phai + t.loi"><span class="mhc-phai">Nói khác:</span> <span v-if="t.nhan" class="mhc-nhan">{{ t.nhan }}</span><template v-for="(seg, si) in tachDam(t.loi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template> <small>({{ t.nguon }})</small></p>
                <p v-for="v in d.khac?.vi_sao || []" :key="'khac' + v.loi" class="mhc-vs"><b>Vì sao có lời khác ấy:</b> <template v-for="(seg, si) in tachDam(v.loi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template> <small>({{ nguonVs(v) }})</small></p>
              </details>
            </div>
          </div>
        </details>

        <!-- Tầng 3 (mặc định đóng): Ngăn kéo nguyên văn sách cổ & số trang -->
        <details v-if="c.cau.length || c.khac.length" class="mhc-tier mhc-t3">
          <summary>📜 Xem nguyên văn sách cổ &amp; số trang</summary>
          <div class="mhc-tier-body">
            <ul v-if="c.cau.length">
              <li v-for="cau in hienRa(c)" :key="cau.atom_id">
                <span class="mhc-rieng">{{ cau.sao }}<template v-if="cau.rieng"> · đúng thế sao của lá này</template></span>
                <span v-if="cau.nhan" class="mhc-nhan">{{ cau.nhan }}</span>
                <template v-for="(seg, si) in tachDam(cau.loi)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template>
                <small v-if="cau.vi_nam" class="mhc-phu mhc-dong"><b>Vì sao sách nhắc tới năm sinh:</b> {{ cau.vi_nam }}. (Suy ra từ cách an sao, sách không ghi lý do.)</small>
                <small v-if="cau.benh_nang" class="mhc-phu mhc-dong">Lời sách cổ về một thế sao, không phải chẩn đoán. Có dấu hiệu trong người thì đi khám.</small>
                <small v-if="cau.chua_chac" class="mhc-phu">Máy chưa chắc câu này hợp lá: {{ cau.chua_chac }}.</small>
                <details class="mhc-nguon">
                  <summary>{{ cau.nguon.join(' · ') }}</summary>
                  <blockquote><template v-for="(seg, si) in tachDam(cau.nguyen_van)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template></blockquote>
                  <button type="button" class="mhc-open-book" @click="moNguonCau(c, cau)">
                    Mở trang sách gốc
                  </button>
                </details>
              </li>
            </ul>
            <p v-else class="mhc-phu">Sách trong kho chưa có câu nào nói thẳng về người có thế sao này.</p>

            <button v-if="c.cau.length > c.hien" type="button" class="mhc-them" @click="mo[c.cung] = !mo[c.cung]">
              {{ mo[c.cung] ? 'Thu gọn' : `Xem thêm ${c.cau.length - c.hien} câu` }}
            </button>
            <details v-if="c.khac.length" class="mhc-nguon mhc-khac">
              <summary>{{ c.khac.length }} câu khác, để nguyên văn</summary>
              <template v-for="n in nhomKhac(c)" :key="n.vi">
                <p>{{ n.ten }}</p>
                <blockquote v-for="k in n.cau" :key="k.atom_id"><span v-if="k.nhan" class="mhc-nhan">{{ k.nhan }}</span><template v-for="(seg, si) in tachDam(k.nguyen_van)" :key="si"><strong v-if="seg.bold">{{ seg.text }}</strong><template v-else>{{ seg.text }}</template></template> <small>({{ k.nguon }})</small></blockquote>
              </template>
            </details>
          </div>
        </details>
      </div>
    </details>

    <p class="mhc-phu">
      Tử Vi mượn khung quán chiếu tâm lý để tự soi, không thay thế tư vấn y tế hay tâm lý chuyên môn.
      Câu có nhãn “Diễn giải” là lời tóm tắt, không phải nguyên văn sách cổ.
    </p>

    <TuViBookSourceModal
      :open="modalSach.open"
      :comfort="comfort"
      :title="modalSach.title"
      :citation="modalSach.citation"
      quote-label="Nguyên văn / ghi chú cung đang xem"
      :quote-text="modalSach.quoteText"
      :book-id="modalSach.bookId"
      :page-hint="modalSach.pageHint"
      :source-note="modalSach.sourceNote"
      :is-pd="modalSach.isPd"
      @close="modalSach.open = false"
    />
  </section>
</template>

<script setup>
import { reactive, ref, watch } from 'vue'
import { giaiMaNguonSach } from '../lib/nguonSachTuVi.js'
import DinhLyInlineDrawer from './DinhLyInlineDrawer.vue'
import TuViBookSourceModal from './TuViBookSourceModal.vue'

const props = defineProps({
  cung: { type: Array, default: () => [] },
  comfort: { type: Boolean, default: false },
})
const mo = reactive({})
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
watch(() => props.cung, () => {
  Object.keys(mo).forEach(k => delete mo[k])
  Object.keys(moNguyenLy).forEach(k => delete moNguyenLy[k])
  modalSach.value.open = false
})  // đổi lá số thì thu gọn lại

function moNguonCau(c, cau) {
  const nguonArr = Array.isArray(cau?.nguon) ? cau.nguon.filter(Boolean) : []
  const info = giaiMaNguonSach(nguonArr[0] || '')
  modalSach.value = {
    open: true,
    title: info.title,
    citation: nguonArr.join(' · ') || 'Nguồn sách cổ đối chiếu',
    quoteText: hienTenCung(cau?.nguyen_van || '').replace(/\*\*([^\n]+?)\*\*/g, '$1'),
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: `Cung ${hienTenCung(c?.ten || '')} · Sao ${cau?.sao || ''}.`,
    isPd: info.isPd,
  }
}

function moNguonCung(c) {
  const dau = Array.isArray(c?.cau) && c.cau.length ? c.cau[0] : null
  if (dau) {
    moNguonCau(c, dau)
    return
  }
  const info = giaiMaNguonSach('Tử Vi Đẩu Số Toàn Thư')
  modalSach.value = {
    open: true,
    title: info.title,
    citation: `Đối chiếu cung ${hienTenCung(c?.ten || '')}`,
    quoteText: c?.doi_thuong?.van_hanh || '',
    bookId: info.bookId,
    pageHint: info.pageHint,
    sourceNote: 'Kho sách chưa ghi câu trực tiếp riêng cho thế sao này; mở bản đối chiếu để tra cứu thêm.',
    isPd: info.isPd,
  }
}

const hienTenCung = s => String(s ?? '').replace(/nô bộc/gi, 'Cộng sự')
const tachDam = text => {
  const s = hienTenCung(text)
  if (!s.includes('**')) return [{ text: s, bold: false }]
  const parts = []
  const re = /\*\*([^\n]+?)\*\*/g
  let last = 0
  let m
  while ((m = re.exec(s)) !== null) {
    if (m.index > last) parts.push({ text: s.slice(last, m.index), bold: false })
    parts.push({ text: m[1], bold: true })
    last = re.lastIndex
  }
  if (last < s.length) parts.push({ text: s.slice(last), bold: false })
  return parts.length ? parts : [{ text: s, bold: false }]
}
const dongSao = c => (c.sao.length ? c.sao.join(', ') + (c.muon_sao ? ' (mượn)' : '') : 'không có sao chính')
const hienRa = c => (mo[c.cung] ? c.cau : c.cau.slice(0, c.hien))
const coTuHai = c => (c.khac || []).some(k => k.vi === 'tu_hai')

const hoaDau = s => s[0].toUpperCase() + s.slice(1)
const keoTheo = k => k.keo_theo.map(x => `${x.sao.join(', ')} ở ${hienTenCung(x.cung)}`).join('; ')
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
.mhc {
  --btk-scale: 1;
  font-size: calc(1rem * var(--btk-scale, 1));
  margin: 28px 0;
  padding: 22px 0 0;
  border-top: 1.5px solid var(--read-border-strong);
  background: transparent;
  color: var(--read-text);
}
.mhc.mhc-comfort {
  --btk-scale: 1.15;
}
.mhc h3 {
  margin: 0 0 8px;
  font-family: var(--font-display);
  font-size: calc(1.3rem * var(--btk-scale, 1));
  font-weight: 800;
  color: var(--read-heading);
}
.mhc-dan,
.mhc-phu {
  color: var(--read-text-dim);
  font-size: calc(0.9375rem * var(--btk-scale, 1));
  line-height: 1.65;
}
.mhc-giup {
  padding: 10px 14px;
  border-left: 3px solid var(--read-vermilion);
  border-radius: 0 4px 4px 0;
  color: var(--read-heading);
  background: var(--read-vermilion-soft);
}
.mhc-giup a {
  color: var(--read-vermilion-text);
  font-weight: 700;
  white-space: nowrap;
}
.mhc-cung {
  border-top: 1px solid var(--read-border);
  transition: background-color 160ms var(--ease-out-quart);
}
.mhc-cung:last-of-type {
  border-bottom: 1px solid var(--read-border);
}
.mhc-cung[open] {
  border-top-color: var(--read-border-strong);
  background: linear-gradient(180deg, var(--read-overlay-subtle) 0%, transparent 72px);
}
.mhc-cung > summary {
  cursor: pointer;
  padding: 14px 8px;
  display: flex;
  flex-wrap: wrap;
  gap: 4px 12px;
  align-items: baseline;
  border-left: 2.5px solid transparent;
  transition: background-color 150ms var(--ease-out-quart), border-color 150ms var(--ease-out-quart);
}
.mhc-cung > summary:hover {
  background: var(--read-overlay-subtle);
}
.mhc-cung[open] > summary {
  border-left-color: var(--read-han);
}
.mhc-cung > summary:focus-visible,
.mhc-them:focus-visible {
  outline: 2px solid var(--read-rule);
  outline-offset: 2px;
}
.mhc-ten {
  font-family: var(--font-display);
  font-size: calc(1.08rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-heading);
}
.mhc-noi {
  flex: 1 1 180px;
  color: var(--read-text-soft);
}
.mhc-sao {
  color: var(--read-han);
  font-family: var(--font-display);
  font-size: calc(0.9rem * var(--btk-scale, 1));
}
.mhc-than {
  padding: 4px 10px 20px 14px;
  max-width: 70ch;
}
.mhc-than ul {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 15px;
}
.mhc-dd {
  margin: 0 0 18px;
  padding: 13px 16px;
  border-top: 1px solid var(--read-border-strong);
  border-left: 2.5px solid var(--read-rule);
  background: var(--read-bg-soft);
  border-radius: 0 4px 4px 0;
}
.mhc-dd h4 {
  margin: 0 0 6px;
  font-family: var(--font-display);
  font-size: calc(0.96rem * var(--btk-scale, 1));
  color: var(--read-heading);
}
.mhc-dd summary {
  cursor: pointer;
  padding: 6px 0;
  color: var(--read-heading);
}
.mhc-dd p {
  margin: 4px 0 8px;
  padding-left: 16px;
  font-size: 0.92em;
  overflow-wrap: anywhere;
  color: var(--read-text-soft);
}
.mhc-dd .mhc-vs {
  margin-left: 16px;
  padding: 7px 11px;
  background: var(--read-cite-bg);
  border-left: 2px solid var(--read-cite-accent);
  border-radius: 0 4px 4px 0;
  color: var(--read-text);
}
.mhc-goc {
  margin: 0 0 16px;
  padding: 8px 12px 8px 16px;
  border-left: 2px solid var(--read-border-strong);
  background: var(--read-overlay-subtle);
  border-radius: 0 4px 4px 0;
}
.mhc-goc > summary {
  cursor: pointer;
  padding: 6px 0;
  font-family: var(--font-display);
  font-weight: 700;
  color: var(--read-heading);
}
.mhc-goc p {
  max-width: 70ch;
  color: var(--read-text-soft);
}
.mhc-phai {
  color: var(--read-text-dim);
  font-size: 0.88em;
}
.mhc-khacy {
  display: block;
  padding-left: 16px;
  color: var(--read-text-soft);
}
.mhc-dong {
  display: block;
}
.mhc-rieng {
  display: block;
  font-family: var(--font-display);
  font-size: 0.84em;
  font-weight: 700;
  color: var(--read-han);
}
.mhc-nhan {
  display: inline-block;
  margin-right: 6px;
  padding: 0 6px;
  border: 1px solid var(--read-border-strong);
  border-radius: 3px;
  background: var(--read-cite-bg);
  font-size: 0.78em;
  color: var(--read-text-soft);
}
.mhc-nguon {
  font-size: calc(0.875rem * var(--btk-scale, 1));
  color: var(--read-text-dim);
  margin-top: 4px;
}
.mhc-nguon > summary {
  cursor: pointer;
}
.mhc-nguon > summary:hover {
  color: var(--read-han);
}
.mhc-nguon blockquote {
  margin: 6px 0 0;
  padding: 10px 14px;
  background: var(--read-cite-bg);
  border-top: 1px solid var(--read-border);
  border-left: 2.5px solid var(--read-cite-accent);
  border-radius: 0 4px 4px 0;
  font-family: var(--font-display);
  color: var(--read-heading);
  line-height: 1.65;
  overflow-wrap: anywhere;
}
.mhc-nguon blockquote::before {
  content: "«";
  color: var(--read-han);
  margin-right: 2px;
}
.mhc-nguon blockquote::after {
  content: "»";
  color: var(--read-han);
  margin-left: 2px;
}
.mhc-khac {
  margin-top: 12px;
}
.mhc-khac p {
  margin: 10px 0 0;
  color: var(--read-text-soft);
}
.mhc-nhac {
  background: var(--read-note-bg);
  border-left: 2.5px solid var(--read-note-accent);
  border-radius: 0 4px 4px 0;
  padding: 9px 13px;
  font-size: 0.92em;
  color: var(--read-text);
}
.mhc-them {
  margin-top: 14px;
  min-height: 40px;
  padding: 6px 14px;
  border: 1px solid var(--read-border-strong);
  border-radius: 5px;
  background: transparent;
  color: var(--read-heading);
  cursor: pointer;
  transition: border-color 150ms var(--ease-out-quart), background-color 150ms var(--ease-out-quart), color 150ms var(--ease-out-quart);
}
.mhc-them:hover {
  border-color: var(--read-rule);
  background: var(--read-overlay-hover);
  color: var(--read-han);
}
.mhc-t1 {
  display: grid;
  gap: 10px;
  margin: 8px 0 4px;
}
.mhc-t1-item {
  padding: 10px 13px;
  background: var(--read-bg-soft);
  border: 1px solid var(--read-border);
  border-left: 2.5px solid var(--read-han);
  border-radius: 0 5px 5px 0;
}
.mhc-t1-cang { border-left-color: var(--read-rule); }
.mhc-t1-viec { border-left-color: var(--read-note-accent); background: var(--read-note-bg); }
.mhc-t1-lbl {
  display: block;
  margin-bottom: 3px;
  font-family: var(--font-display);
  font-size: calc(0.78rem * var(--btk-scale, 1));
  font-weight: 700;
  letter-spacing: 0.03em;
  text-transform: uppercase;
  color: var(--read-text-dim);
}
.mhc-t1-item p {
  margin: 0;
  font-size: calc(0.96rem * var(--btk-scale, 1));
  line-height: 1.6;
  color: var(--read-text);
}
.mhc-khe {
  margin: 2px 0 0;
  padding: 9px 13px;
  background: var(--read-cite-bg);
  border-left: 2.5px solid var(--read-cite-accent);
  border-radius: 0 5px 5px 0;
  font-size: calc(0.93rem * var(--btk-scale, 1));
  line-height: 1.6;
  color: var(--read-heading);
}
.mhc-ht {
  margin: 0 0 8px;
  padding: 9px 13px;
  background: var(--read-cite-bg);
  border: 1px solid var(--read-border);
  border-left: 3px solid var(--read-cite-accent);
  border-radius: 0 6px 6px 0;
}
.mhc-ht-dong {
  margin: 3px 0 0;
  font-size: calc(0.92rem * var(--btk-scale, 1));
  line-height: 1.5;
  color: var(--read-text);
}
.mhc-ht-lai {
  margin-top: 6px;
  padding-top: 5px;
  border-top: 1px dashed var(--read-border);
  color: var(--read-heading);
}
.mhc-tier {
  margin-top: 12px;
  border-top: 1px solid var(--read-border);
  padding-top: 6px;
}
.mhc-tier > summary {
  cursor: pointer;
  padding: 6px 0;
  font-family: var(--font-display);
  font-size: calc(0.92rem * var(--btk-scale, 1));
  font-weight: 700;
  color: var(--read-text-soft);
}
.mhc-tier > summary:hover { color: var(--read-han); }
.mhc-tier > summary:focus-visible { outline: 2px solid var(--read-rule); outline-offset: 2px; }
.mhc-tier-body { padding: 6px 0 4px 2px; }
.mhc-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 10px;
}
.mhc-pill,
.mhc-open-book {
  display: inline-flex;
  align-items: center;
  min-height: 44px;
  padding: 6px 12px;
  border-radius: 7px;
  border: 1px solid var(--read-border-strong);
  background: var(--read-bg-soft);
  color: var(--read-heading);
  font: inherit;
  font-size: calc(0.86rem * var(--btk-scale, 1));
  font-weight: 600;
  cursor: pointer;
}
.mhc-pill-src,
.mhc-open-book {
  background: var(--read-cite-bg);
  color: var(--read-han);
}
.mhc-open-book {
  margin-top: 8px;
}
.mhc-pill:hover,
.mhc-pill:focus-visible,
.mhc-open-book:hover,
.mhc-open-book:focus-visible {
  border-color: var(--read-rule);
  outline: 2px solid var(--read-rule);
  outline-offset: 1px;
}
.mhc-soi {
  margin: 16px 0 0;
  padding-top: 10px;
  border-top: 1px dashed var(--read-border);
  font-family: var(--font-display);
  font-style: italic;
  color: var(--read-text-soft);
}
@media (prefers-reduced-motion: reduce) {
  .mhc-cung,
  .mhc-cung > summary,
  .mhc-them {
    transition: none;
  }
}
</style>
