import { afterEach, describe, expect, it } from 'vitest'
import { createApp, h, nextTick, reactive } from 'vue'
import MuoiHaiCung from './MuoiHaiCung.vue'

const cau = (i, them = {}) => ({
  loi: `Lời thường số ${i}.`, nguyen_van: `Nguyên văn ${i}`, nguon: [`Trung Châu, trang ${i}`], sao: 'Thiên Tướng',
  rieng: false, chua_chac: '', nhan: '', atom_id: i, ...them,
})
const doiThuong = (them = {}) => ({
  van_hanh: 'Trong mảng tính cách, bạn thực tế và giữ chữ tín.',
  diem_cang: 'Chỗ dễ mỏi là ngại nhờ vả khi quá tải.',
  viec_hom_nay: 'Chọn một việc nhỏ giao cho người đáng tin.',
  khe_tinh_thuc: 'Trước khi gật đầu, dừng một nhịp thở và hỏi lại mình.',
  ...them,
})
const cung = (them = {}) => ({
  cung: 'menh', ten: 'Mệnh', noi_ve: 'tính cách', sao: ['Thiên Tướng'], muon_sao: false, nhac: '', hien: 5,
  doi_thuong: doiThuong(),
  tu_soi: 'Mình dựa vào điều gì?', cau: [1, 2, 3, 4, 5, 6, 7].map(i => cau(i)), khac: [], ...them,
})

let app
function dung(ds) {
  const props = reactive({ cung: ds })
  const el = document.createElement('div')
  app = createApp({ render: () => h(MuoiHaiCung, props) })
  app.mount(el)
  return { el, props }
}
afterEach(() => app?.unmount())

describe('Mười hai cung (3 tầng đời thường — decisions/0052)', () => {
  it('mở sẵn cung đầu ở Tầng 1 đời thường; Tầng 2 và Tầng 3 mặc định đóng', async () => {
    const { el } = dung([cung({
      dong_dang: [{ y: 'ngay thẳng', phai: ['Trung Châu', 'Hàm Số'], trich: [], khac: null }],
    }), cung({ cung: 'phu_the', ten: 'Phu Thê' })])
    const [mot, hai] = el.querySelectorAll('.mhc-cung')
    expect(mot.open).toBe(true)
    expect(hai.open).toBe(false)

    // Tầng 1 mở sẵn với đủ 3 ý + Khe tỉnh thức + Tự soi
    const t1 = mot.querySelector('.mhc-t1')
    expect(t1).not.toBeNull()
    expect(t1.textContent).toContain('Vận hành ngoài đời')
    expect(t1.textContent).toContain('Chỗ dễ căng hoặc dễ vấp')
    expect(t1.textContent).toContain('Một việc nhỏ làm ngay hôm nay')
    expect(t1.textContent).toContain('Khe tỉnh thức:')

    // Tầng 2 & Tầng 3 mặc định đóng
    const t2 = mot.querySelector('.mhc-t2')
    const t3 = mot.querySelector('.mhc-t3')
    expect(t2.open).toBe(false)
    expect(t3.open).toBe(false)
    expect(t3.querySelector('summary').textContent).toContain('Xem nguyên văn sách cổ')

    // Mở Tầng 3 vẫn xem đủ câu, nguyên văn & nút Xem thêm
    t3.open = true
    await nextTick()
    expect(t3.querySelectorAll('li')).toHaveLength(5)
    expect(t3.textContent).toContain('Nguyên văn 1')
    mot.querySelector('.mhc-them').click()
    await nextTick()
    expect(t3.querySelectorAll('li')).toHaveLength(7)
  })

  it('vẫn hiển thị gọn khi API cũ chưa có doi_thuong', () => {
    const { el } = dung([cung({ doi_thuong: null })])
    expect(el.querySelector('.mhc-t1')).toBeNull()
    expect(el.querySelector('.mhc-than').textContent).toContain('Mở phần bên dưới')
  })

  it('đổi lá số thì thu gọn lại như lúc đầu', async () => {
    const { el, props } = dung([cung()])
    el.querySelector('.mhc-them').click()
    await nextTick()
    props.cung = [cung()]
    await nextTick()
    await nextTick()
    expect(el.querySelectorAll('li')).toHaveLength(5)
  })

  it('câu để riêng có nói lý do, câu chưa chắc có ghi chú, câu riêng của lá có nhãn', () => {
    const { el } = dung([cung({
      cau: [cau(1, { rieng: true, nhan: 'Diễn giải' }), cau(2, { chua_chac: 'thiếu một sao' })],
      khac: [{ vi: 'benh_nang', nguyen_van: 'Lời cổ về bệnh nặng', nguon: 'Hàm Số, trang 9', nhan: 'Chưa đối chiếu được với trang sách', atom_id: 9 }],
    })])
    expect(el.textContent).toContain('đúng thế sao của lá này')
    const nhan = [...el.querySelectorAll('.mhc-nhan')].map(x => [x.textContent, x.closest('li, blockquote').tagName])
    expect(nhan).toEqual([['Diễn giải', 'LI'], ['Chưa đối chiếu được với trang sách', 'BLOCKQUOTE']])
    expect(el.textContent).toContain('Máy chưa chắc câu này hợp lá: thiếu một sao')
    expect(el.textContent).toContain('không phải chẩn đoán')
    expect(el.textContent).toContain('Lời cổ về bệnh nặng')
  })

  it('câu về tự hại đứng sau lời giúp có số gọi; câu chuyện chăn gối có lời dẫn riêng', () => {
    const khac = [
      { vi: 'chuyen_rieng', nguyen_van: 'Câu chăn gối', nguon: 'Trung Châu', nhan: '', atom_id: 1 },
      { vi: 'tu_hai', nguyen_van: 'Câu tự hại', nguon: 'Trung Châu', nhan: '', atom_id: 2 },
    ]
    const { el } = dung([cung({ khac })])
    expect([...el.querySelectorAll('.mhc-giup a')].map(x => x.getAttribute('href'))).toEqual(['tel:0963061414', 'tel:115'])
    const chu = el.textContent
    expect(chu.indexOf('Ngày Mai')).toBeLessThan(chu.indexOf('Câu tự hại'))
    expect(chu).toContain('không phải nhận xét về mình hay về người bạn đời')
    const { el: thuong } = dung([cung({ khac: [khac[0]] })])
    expect(thuong.querySelector('.mhc-giup')).toBeNull()
  })

  it('nói vì sao: phân biệt lời sách với lời suy ra, và nêu khuôn sao của lá', () => {
    const { el } = dung([cung({
      khung: { sao: ['Thiên Tướng'], o: 'Mệnh', keo_theo: [{ cung: 'Phu Thê', sao: ['Tham Lang'] }, { cung: 'Thiên Di', sao: ['Phá Quân'] }] },
      dong_dang: [{
        y: 'ngay thẳng', phai: ['Trung Châu', 'Hàm Số'], trich: [{ phai: 'Trung Châu', loi: 'Ngay.', nguon: 'Trung Châu, trang 1' }],
        vi_sao: [{ bac: 'sach', loi: 'Sách gốc nói thẳng.', nguon: 'Toàn Thư, trang 32' }],
        khac: { y: 'cong', phai: ['Nguyệt Đồ'], trich: [], vi_sao: [{ bac: 'suy', loi: 'Khí này nén lại.', nguon: 'Toàn Thư, trang 29' }] },
      }],
    })])
    expect(el.querySelector('.mhc-goc').textContent).toContain('Tham Lang ở Phu Thê; Phá Quân ở Thiên Di')
    const [sach, suy] = [...el.querySelectorAll('.mhc-vs')].map(x => x.textContent)
    expect(sach).toContain('(Toàn Thư, trang 32)')
    expect(sach).not.toContain('suy ra')
    expect(suy).toContain('sách không nói thẳng; chữ lấy ở')
  })

  it('không có khung hay lời "vì sao" thì không hiện ô trống', () => {
    const { el } = dung([cung({ dong_dang: [{ y: 'hiền', phai: ['A', 'B'], trich: [], khac: null }] })])
    expect(el.querySelector('.mhc-goc')).toBeNull()
    expect(el.querySelector('.mhc-vs')).toBeNull()
  })

  it('nêu ý nhiều phái cùng nói, để ý nói khác ngay bên cạnh, mở ra có lời trích', () => {
    const { el } = dung([cung({ dong_dang: [{
      y: 'hiền hòa', phai: ['Trung Châu', 'Hàm Số'],
      trich: [{ phai: 'Trung Châu', loi: 'Tính hiền.', nguon: 'Trung Châu, trang 1' }, { phai: 'Hàm Số', loi: 'Hiền.', nguon: 'Hàm Số, trang 2' }],
      khac: { y: 'cứng cỏi', phai: ['Nguyệt Đồ'], trich: [{ phai: 'Nguyệt Đồ', loi: 'Cứng rắn.', nguon: 'Nguyệt Đồ, video số 3' }] },
    }] })])
    const khoi = el.querySelector('.mhc-dd').textContent
    expect(khoi).toContain('Hiền hòa')
    expect(khoi).toContain('2 phái cùng nói: Trung Châu, Hàm Số')
    expect(khoi).toContain('Nói khác: cứng cỏi')
    expect(khoi).toContain('theo Nguyệt Đồ')
    expect(khoi).toContain('Nói khác: Cứng rắn. (Nguyệt Đồ, video số 3)')
    expect(el.textContent).toContain('Cùng nói chưa chắc đã đúng')
  })

  it('không có chỗ gặp nhau thì không hiện khối; câu bệnh nặng có lời nhắc', () => {
    const { el } = dung([cung({ dong_dang: [], cau: [cau(1, { benh_nang: true }), cau(2)] })])
    expect(el.querySelector('.mhc-dd')).toBeNull()
    expect(el.querySelectorAll('.mhc-dong')).toHaveLength(1)
    expect(el.querySelector('.mhc-dong').textContent).toContain('không phải chẩn đoán')
  })

  it('chữ trong sách hiện như chữ, không thành thẻ', () => {
    const { el } = dung([cung({ cau: [cau(1, { loi: '<img src=x onerror=alert(1)>' })] })])
    expect(el.querySelector('img')).toBeNull()
  })

  it('chưa có dữ liệu thì không hiện khung trống', () => {
    expect(dung([]).el.querySelector('section')).toBeNull()
  })

  it('hiển thị thẻ Hình ảnh dễ liên tưởng (decisions/0054) ở đầu Tầng 1 khi có hinh_tuong', () => {
    const { el } = dung([cung({
      hinh_tuong: {
        tuong_thien_nhien: 'Cây cầu đá vững bắc ngang hai bờ sông',
        tuong_hien_dai_thuan: 'Kiến trúc sư trưởng cầm dấu bảo chứng',
        tuong_hien_dai_qua_tai: 'Người đứng giữ cửa nhận hộ việc của mọi phòng ban',
        cach_cam_lai: 'Nói rõ ranh giới phần mình nhận',
      },
    })])
    const t1 = el.querySelector('.mhc-t1')
    const ht = t1.querySelector('.mhc-ht')
    const firstItem = t1.querySelector('.mhc-t1-item')
    expect(ht).not.toBeNull()
    expect(Boolean(ht.compareDocumentPosition(firstItem) & Node.DOCUMENT_POSITION_FOLLOWING)).toBe(true)
    expect(ht.textContent).toContain('Hình ảnh dễ liên tưởng')
    expect(ht.textContent).toContain('Cây cầu đá vững bắc ngang hai bờ sông')
    expect(ht.textContent).toContain('Kiến trúc sư trưởng cầm dấu bảo chứng')
    expect(ht.textContent).toContain('Người đứng giữ cửa nhận hộ việc của mọi phòng ban')
    expect(ht.querySelector('.mhc-ht-lai')?.textContent).toContain('Nói rõ ranh giới phần mình nhận')
    // Cung mượn sao ghi rõ "nét tham khảo"; thiếu cach_cam_lai thì ẩn dòng; không có hinh_tuong thì ẩn gọn
    const { el: muon } = dung([cung({
      muon_sao: true,
      hinh_tuong: {
        tuong_thien_nhien: 'Dòng sông mạnh',
        tuong_hien_dai_thuan: 'Trạm thủy điện cao áp',
        tuong_hien_dai_qua_tai: 'Động cơ chạy vạch đỏ',
      },
    })])
    expect(muon.querySelector('.mhc-ht').textContent).toContain('nét tham khảo')
    expect(muon.querySelector('.mhc-ht-lai')).toBeNull()
    const { el: khong } = dung([cung()])
    expect(khong.querySelector('.mhc-ht')).toBeNull()
  })

  it('đổi Nô Bộc sang Cộng sự và tách **...** trong trích dẫn thành <strong> an toàn (không XSS)', async () => {
    const { el } = dung([cung({
      cung: 'no_boc',
      ten: 'Nô Bộc',
      noi_ve: 'quan hệ Nô Bộc',
      tu_soi: 'Khi gặp **Thiên Tướng** ở Nô Bộc?',
      cau: [cau(1, {
        loi: '**Thiên Tướng** gặp **Cự Môn** ở Nô Bộc.',
        nguyen_van: 'Tinh hệ "**Thiên Tướng**, **Cự Môn**" <img src=x onerror=alert(1)> tại Nô Bộc.',
      })],
      khac: [{ vi: 'phu_co', nguyen_van: '**Liêm Trinh** đồng cung.', nguon: 'Trung Châu', nhan: '', atom_id: 9 }],
    })])
    el.querySelector('.mhc-t3').open = true
    await nextTick()
    expect(el.textContent).not.toContain('Nô Bộc')
    expect(el.querySelector('.mhc-ten').textContent).toBe('Cộng sự')
    expect(el.textContent).not.toContain('**')
    expect(el.querySelector('img')).toBeNull()
    const strongs = [...el.querySelectorAll('.mhc-t3 strong')].map(s => s.textContent)
    expect(strongs).toContain('Thiên Tướng')
    expect(strongs).toContain('Cự Môn')
    expect(strongs).toContain('Liêm Trinh')
  })

  it('nhánh thiếu doi_thuong (v-else) cũng đổi Nô Bộc sang Cộng sự', () => {
    const { el } = dung([cung({ doi_thuong: null, noi_ve: 'Nô Bộc' })])
    const phu = el.querySelector('.mhc-than .mhc-phu')
    expect(phu?.textContent).toContain('mảng Cộng sự')
    expect(phu?.textContent).not.toContain('Nô Bộc')
  })
})
