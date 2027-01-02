import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, ref } from 'vue'
import NetGiongLichSu from './NetGiongLichSu.vue'

const mockKetQua = ref({
  matches: [
    {
      pattern_id: 'p1',
      pattern_name: 'Mẫu 1',
      pattern_name_zh: '樣一',
      polarity: 'cát',
      score: 0.9,
      reasons: ['Cùng cung'],
      figures: [],
      lesson_short: 'Bài học ngắn',
      source_ref: {
        primary: 'Quyển 4, trang 199–200',
        secondary: 'Quyển 4, trang 258',
        related: 'Quyển 3, trang 179',
      },
    },
    {
      pattern_id: 'p2',
      pattern_name: 'Mẫu 2',
      pattern_name_zh: '樣二',
      polarity: 'ambiguous_warning',
      score: 0.7,
      reasons: ['Tham chiếu'],
      figures: [],
      lesson_short: 'Hai chiều',
      source_ref: {
        khang_tiet_ref: 'Quyển 3, trang 180',
        q3_reference: 'Quyển 3, trang 195',
        verified_by: 'Đối chiếu Toàn Thư',
      },
    },
    {
      pattern_id: 'p3',
      pattern_name: 'Mẫu 3',
      pattern_name_zh: '樣三',
      polarity: 'cát chí thánh',
      score: 0.8,
      reasons: [],
      figures: [],
      lesson_short: '',
      source_ref: {},
    },
    {
      pattern_id: 'p4',
      pattern_name: 'Mẫu 4',
      pattern_name_zh: '樣四',
      polarity: 'cát dũng mãnh',
      score: 0.8,
      reasons: [],
      figures: [],
      lesson_short: '',
      source_ref: {},
    },
  ],
})

vi.mock('./useTheoLaSo.js', () => ({
  hoiTheoNguoi: vi.fn(),
  useTheoLaSo: () => ({ ketQua: mockKetQua, dangTai: ref(false) }),
}))

let app
afterEach(() => app?.unmount())

describe('NetGiongLichSu — đồng bộ nhãn cực tính và Việt hóa nhãn nguồn dẫn', () => {
  it('hiển thị đúng nhãn cực tính khớp backend và không lộ khóa tiếng Anh source_ref', () => {
    const el = document.createElement('div')
    app = createApp({ render: () => h(NetGiongLichSu, { laSo: {}, hien: true }) })
    app.mount(el)
    const text = el.textContent
    expect(text).toContain('✦ Thuận lợi (tham chiếu)')
    expect(text).toContain('⚠ Hai chiều cần cân nhắc')
    expect(text).toContain('✦ Chí thánh (tham chiếu tích cực)')
    expect(text).toContain('✦ Dũng mãnh (tham chiếu)')
    expect(text).toContain('Nguồn chính:')
    expect(text).toContain('Nguồn bổ trợ:')
    expect(text).toContain('Dẫn chiếu liên quan:')
    expect(text).toContain('Tham chiếu Khang Tiết:')
    expect(text).toContain('Tham chiếu Quyển 3:')
    expect(text).toContain('Đối chiếu:')
    for (const rawKey of ['primary:', 'secondary:', 'related:', 'khang_tiet_ref:', 'q3_reference:', 'verified_by:']) {
      expect(text).not.toContain(rawKey)
    }
    expect(el.querySelector('.cpc-cát')).not.toBeNull()
    expect(el.querySelector('.badge-ambiguous_warning')).not.toBeNull()
    expect(el.querySelector('.cpc-cat-chi-thanh')).not.toBeNull()
    expect(el.querySelector('.cpc-cat-dung-manh')).not.toBeNull()
    expect(el.querySelector('.badge-cat-dung-manh')).not.toBeNull()
  })
})
