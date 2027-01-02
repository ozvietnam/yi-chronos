import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick, ref } from 'vue'
import Luan12Cung from './Luan12Cung.vue'

let mockCungReading = null
vi.mock('./useTheoLaSo.js', () => ({
  khoaNguoi: () => null,
  hoiTheoNguoi: vi.fn(),
  useTheoLaSo: () => ({ ketQua: mockCungReading }),
}))

let app
function dung(interpretation) {
  const el = document.createElement('div')
  app = createApp({ render: () => h(Luan12Cung, { laSo: {}, interpretation }) })
  app.mount(el)
  return el
}
afterEach(() => {
  app?.unmount()
  mockCungReading = null
})

describe('Luan12Cung (3 tầng đời thường — decisions/0052)', () => {
  it('Tầng 1 sạch thuật ngữ nghề/meta video/phú cổ; Tầng 2 và Tầng 3 mặc định đóng và bấm không gập hàng cha', async () => {
    const interp = {
      chart_summary: {
        verdict: 'Cân bằng',
        total_polarity_score: 24,
        favorable_palaces: 1,
        mixed_palaces: 0,
        challenging_palaces: 0,
        empty_palaces: 0,
      },
      paradigm_note: '',
      palace_readings: [{
        palace_name: 'Phúc Đức',
        branch: 'Dần',
        polarity_tag: 'empty',
        chinh_tinh: [],
        main_reading: 'Vô Chính Diệu gặp điếu thuốc cuối cùng cũng còn bị ướt — tam hợp Sát Phá Tham hãm.',
        ngu_hanh: [{
          sao: 'Thái Dương',
          am_duong_sao: 'Dương',
          hanh_sao: 'hỏa',
          cung_chi: 'Dần',
          am_duong_cung: 'Dương',
          hanh_cung: 'mộc',
          hoa_khi: 'quý',
          quan_he: { arrow: '→' },
          nhan_dinh: 'Mộc sinh Hỏa.',
        }],
        ngu_uan: {
          goc_tham: 'Bắc Đẩu đế tọa Thọ uẩn tham sân si.',
          can_de_phat_huy: ['Vô Chính Diệu đắc tam không, phú quý khả kỳ. video để ngỏ câu hỏi cho người học.'],
          cau_hoi_tu_soi: 'Kiêu Thần đoạt Thực có làm bạn mỏi?',
          nhac_paradigm: 'Miếu hay hãm chỉ là bối cảnh.',
          sao_dinh_vi: [{ sao: 'Thái Dương' }],
        },
      }],
    }

    const el = dung(interp)
    const row = el.querySelector('.interp-row')
    // Trước khi mở cung: mặt tiền không phơi Vô Chính Diệu / slang / tam hợp
    expect(row.textContent).not.toContain('Vô Chính Diệu')
    expect(row.textContent).not.toContain('điếu thuốc')
    expect(row.textContent).not.toContain('không chính tinh')
    expect(row.querySelector('.interp-stars').textContent).toBe('mảng linh hoạt')

    // Bấm mở cung → Tầng 1 đời thường mở sẵn, Tầng 2 & Tầng 3 đóng sẵn
    row.click()
    await nextTick()
    const t1 = row.querySelector('.l12-t1')
    const t2 = row.querySelector('.l12-t2')
    const t3 = row.querySelector('.l12-t3')
    expect(t1).not.toBeNull()
    expect(t2.open).toBe(false)
    expect(t3.open).toBe(false)

    // Tầng 1 không lọt thuật ngữ nghề hay ghi chú biên tập video
    const t1Txt = t1.textContent
    for (const bad of ['Vô Chính Diệu', 'Bắc Đẩu', 'Thọ uẩn', 'tam không', 'video để ngỏ', 'Kiêu Thần', 'Miếu hay hãm']) {
      expect(t1Txt).not.toContain(bad)
    }
    expect(t1Txt).toContain('Một việc nhỏ hôm nay')
    expect(t1Txt).toContain('Khe tỉnh thức')
    expect(t1Txt).toContain('Lúc rảnh rỗi không phải lo cho ai')

    // Tầng 2 & Tầng 3 vẫn giữ trọn dữ liệu sâu cho học giả và click không gập hàng cha
    expect(t2.textContent).toContain('Vô Chính Diệu')
    expect(t3.textContent).toContain('Xem nguyên văn sách cổ')
    t2.querySelector('summary').click()
    await nextTick()
    expect(row.querySelector('.l12-t1')).not.toBeNull()
    t3.querySelector('summary').click()
    await nextTick()
    expect(row.querySelector('.l12-t1')).not.toBeNull()
  })

  it('lọc câu hỏi tự soi chứa khẩu ngữ đời thường hoặc chữ nghiệp ở Tầng 1', async () => {
    const interp = {
      chart_summary: {
        verdict: 'Cân bằng',
        total_polarity_score: 20,
        favorable_palaces: 0,
        mixed_palaces: 0,
        challenging_palaces: 1,
        empty_palaces: 0,
      },
      paradigm_note: '',
      palace_readings: [
        {
          palace_name: 'Phúc Đức',
          branch: 'Dần',
          polarity_tag: 'challenging',
          chinh_tinh: [],
          main_reading: '',
          ngu_uan: {
            cau_hoi_tu_soi: 'Người yêu thì đá, thằng bạn thân nó phản, đến điếu thuốc cuối cùng cũng còn bị ướt — có phải tại cung phúc đức?',
          },
        },
        {
          palace_name: 'Phụ Mẫu',
          branch: 'Mão',
          polarity_tag: 'mixed',
          chinh_tinh: [],
          main_reading: '',
          ngu_uan: {
            cau_hoi_tu_soi: 'Có phải cái nghiệp từ cha mẹ truyền sang mình?',
          },
        },
      ],
    }

    const el = dung(interp)
    const rows = el.querySelectorAll('.interp-row')
    rows[0].click()
    await nextTick()
    const t1Phuc = rows[0].querySelector('.l12-t1').textContent
    expect(t1Phuc).not.toContain('điếu thuốc')
    expect(t1Phuc).not.toContain('thằng bạn')
    expect(t1Phuc).not.toContain('cung phúc đức')
    expect(t1Phuc).toContain('Lúc rảnh rỗi không phải lo cho ai')

    rows[1].click()
    await nextTick()
    const t1Phu = rows[1].querySelector('.l12-t1').textContent
    expect(t1Phu).not.toContain('cái nghiệp')
    expect(t1Phu).toContain('Điều gì mình vẫn làm theo ý bề trên')
  })

  it('hiển thị Cộng sự thay cho Nô Bộc và giữ đúng chủ đề/câu hỏi tự soi cho cả Nô Bộc, Cộng sự và Cộng Sự', async () => {
    const interp = {
      chart_summary: {
        verdict: 'Cân bằng',
        total_polarity_score: 20,
        favorable_palaces: 1,
        mixed_palaces: 1,
        challenging_palaces: 1,
        empty_palaces: 0,
      },
      paradigm_note: '',
      palace_readings: [
        { palace_name: 'Nô Bộc', branch: 'Tỵ', polarity_tag: 'favorable', chinh_tinh: [], main_reading: '', ngu_uan: {} },
        { palace_name: 'Cộng sự', branch: 'Ngọ', polarity_tag: 'mixed', chinh_tinh: [], main_reading: '', ngu_uan: {} },
        { palace_name: 'Cộng Sự', branch: 'Mùi', polarity_tag: 'challenging', chinh_tinh: [], main_reading: '', ngu_uan: {} },
      ],
    }

    const el = dung(interp)
    expect(el.textContent.toLowerCase()).not.toContain('nô bộc')
    const rows = el.querySelectorAll('.interp-row')
    for (let i = 0; i < rows.length; i += 1) {
      expect(rows[i].querySelector('header strong').textContent).toBe(i === 2 ? 'Cộng Sự' : 'Cộng sự')
      expect(rows[i].querySelector('.interp-reading').textContent).toContain('bạn bè, đồng nghiệp và người cùng làm')
      expect(rows[i].querySelector('.interp-reading').textContent).not.toContain('đời sống hằng ngày của bạn')
      rows[i].click()
      await nextTick()
      const t1 = rows[i].querySelector('.l12-t1')
      expect(t1.textContent.toLowerCase()).not.toContain('nô bộc')
      expect(t1.textContent).toContain('Ai ở bên khiến mình thấy nhẹ lòng và rõ ràng trong công việc?')
    }
  })

  it('xử lý chuỗi NFD, khóa đặc biệt và mở được Tầng 3 qua cungDoc khi r.ngu_uan rỗng và khóa palaces khác nhãn', async () => {
    mockCungReading = ref({
      palaces: {
        'Nô Bộc': { q1_passages: [{ source: 'Q1' }] },
      },
    })
    const interp = {
      chart_summary: {
        verdict: 'Cân bằng',
        total_polarity_score: 20,
        favorable_palaces: 1,
        mixed_palaces: 1,
        challenging_palaces: 0,
        empty_palaces: 1,
      },
      paradigm_note: '',
      palace_readings: [
        { palace_name: 'Cộng sự'.normalize('NFD'), branch: 'Tỵ', polarity_tag: 'favorable', chinh_tinh: [], main_reading: '', ngu_uan: null },
        { palace_name: 'Nô Bộc'.normalize('NFD'), branch: 'Ngọ', polarity_tag: 'mixed', chinh_tinh: [], main_reading: '', ngu_uan: null },
        { palace_name: 'toString', branch: 'Mùi', polarity_tag: 'empty', chinh_tinh: [], main_reading: '', ngu_uan: null },
      ],
    }

    const el = dung(interp)
    expect(el.textContent.normalize('NFC').toLowerCase()).not.toContain('nô bộc')
    const rows = el.querySelectorAll('.interp-row')

    // Dòng NFD "Cộng sự" khớp chéo sang palaces["Nô Bộc"] và mở được Tầng 3 dù ngu_uan=null
    rows[0].click()
    await nextTick()
    expect(rows[0].querySelector('.interp-reading').textContent).toContain('bạn bè, đồng nghiệp và người cùng làm')
    expect(rows[0].querySelector('.l12-t3 .cung-lib-link')).not.toBeNull()

    // Dòng NFD "Nô Bộc" đổi sang "Cộng sự" và khớp chủ đề + Tầng 3
    rows[1].click()
    await nextTick()
    expect(rows[1].querySelector('header strong').textContent).toBe('Cộng sự')
    expect(rows[1].querySelector('.l12-t3 .cung-lib-link')).not.toBeNull()

    // Khóa "toString" không đọc nhầm thuộc tính prototype
    rows[2].click()
    await nextTick()
    expect(rows[2].querySelector('.interp-reading').textContent).toContain('đời sống hằng ngày của bạn')
    expect(rows[2].querySelector('.l12-t1').textContent).toContain('Điều gì trong mảng này đang cần bạn chậm lại lắng nghe?')
    expect(rows[2].querySelector('.l12-t3')).toBeNull()
  })
})
