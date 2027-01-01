import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick, reactive } from 'vue'
import CapTrucPanel from './CapTrucPanel.vue'

let app
function dung(props) {
  const state = reactive(props)
  const el = document.createElement('div')
  app = createApp({ render: () => h(CapTrucPanel, state) })
  app.mount(el)
  return { el, state }
}

const MAU = {
  status: 'ok',
  disclaimer: 'Chỉ tham khảo tự soi.',
  hinh_tuong_chu_dao: {
    tuong_thien_nhien: 'Dòng sông mạnh cắt thẳng qua hai vách núi đá',
    tuong_hien_dai_thuan: 'Trạm thủy điện cao áp',
    tuong_hien_dai_qua_tai: 'Động cơ chạy vạch đỏ',
  },
  chan_dung_thong_nhat: 'Chân dung thống nhất rõ ràng.',
  cap_truc: [{
    id: 'tai_phuc',
    ten_doi_thuong: 'Kiếm tiền và độ yên trong lòng',
    mo_ta_ngan: 'Mối liên hệ tiền bạc và an tâm',
    tang_1: {
      hinh_tuong: {
        tuong_hien_dai_thuan: 'Hệ thống pin sạc cân bằng',
        tuong_hien_dai_qua_tai: 'Bỏ mặc đường làm mát',
      },
      tom_tat: 'Hai mảng kéo nhau trực tiếp.',
      diem_cang: 'Dễ lo ngầm.',
      mot_viec_hom_nay: 'Ghi rõ một khoản ưu tiên.',
      khe_tinh_thuc: 'Hỏi nhẹ mình đang thiếu con số hay sự yên tâm?',
    },
    tang_2: { vi_sao: 'Tài Bạch: Vũ Khúc ↔ Phúc Đức: Liêm Trinh.' },
  }],
}

afterEach(() => {
  app?.unmount()
  vi.unstubAllGlobals()
})

describe('CapTrucPanel (decisions/0053 + 0054)', () => {
  it('mặc định đóng không gọi API; mở ra tải lười 1 lần, Tầng 2 mặc định đóng, đổi người thì xóa dữ liệu cũ và chặn bài về trễ', async () => {
    let thaTre
    const fetchSpy = vi.fn(async (_url, opts) => {
      const b = JSON.parse(opts.body)
      if (b.birth_datetime_local.startsWith('1990')) {
        return new Promise((r) => { thaTre = () => r(new Response(JSON.stringify(MAU), { status: 200 })) })
      }
      return new Response(JSON.stringify({ ...MAU, chan_dung_thong_nhat: 'BẢN NGƯỜI MỚI' }), { status: 200 })
    })
    vi.stubGlobal('fetch', fetchSpy)

    const { el, state } = dung({ birthDatetimeLocal: '1990-05-15T10:30', gender: 'nam' })
    const drawer = el.querySelector('.ctp-drawer')
    expect(drawer.open).toBe(false)
    expect(fetchSpy).not.toHaveBeenCalled()

    drawer.open = true
    await vi.waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(1))
    // Đổi người khi request 1 chưa về
    state.birthDatetimeLocal = '1995-08-20T09:00'
    await nextTick()
    expect(drawer.open).toBe(false)
    thaTre()
    await new Promise((r) => setTimeout(r, 15))
    await nextTick()
    expect(el.textContent).not.toContain('Chân dung thống nhất rõ ràng.')

    // Mở lại cho người mới
    drawer.open = true
    await vi.waitFor(() => expect(el.textContent).toContain('BẢN NGƯỜI MỚI'))
    expect(el.textContent).toContain('Trạm thủy điện cao áp')
    expect(el.textContent).toContain('Chỉ tham khảo tự soi.')
    expect(el.querySelector('.ctp-t2').open).toBe(false)
  })

  it('báo lỗi nhẹ nhàng khi 503 hoặc mảng rỗng, cho thử lại ở lần mở sau', async () => {
    const seq = [
      () => new Response('{}', { status: 503 }),
      () => new Response(JSON.stringify({ status: 'ok', cap_truc: [] }), { status: 200 }),
      () => new Response(JSON.stringify(MAU), { status: 200 }),
    ]
    let i = 0
    const fetchSpy = vi.fn(async () => seq[Math.min(i++, seq.length - 1)]())
    vi.stubGlobal('fetch', fetchSpy)

    const { el } = dung({ birthDatetimeLocal: '1990-05-15T10:30', gender: 'nam' })
    const drawer = el.querySelector('.ctp-drawer')
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelector('.ctp-err')?.textContent).toContain('Chưa tải được'))
    drawer.open = false
    await nextTick()
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelector('.ctp-err')?.textContent).toContain('Chưa tổng hợp được'))
    drawer.open = false
    await nextTick()
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelectorAll('.ctp-card').length).toBe(1))
    expect(fetchSpy).toHaveBeenCalledTimes(3)
  })
})
