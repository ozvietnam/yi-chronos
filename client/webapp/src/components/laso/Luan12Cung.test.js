import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick } from 'vue'
import Luan12Cung from './Luan12Cung.vue'

vi.mock('./useTheoLaSo.js', () => ({
  khoaNguoi: () => null,
  hoiTheoNguoi: vi.fn(),
  useTheoLaSo: () => ({ ketQua: null }),
}))

let app
function dung(interpretation) {
  const el = document.createElement('div')
  app = createApp({ render: () => h(Luan12Cung, { laSo: {}, interpretation }) })
  app.mount(el)
  return el
}
afterEach(() => app?.unmount())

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
})
