import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick } from 'vue'
import DinhLyGocPanel from './DinhLyGocPanel.vue'

let app
function dung() {
  const el = document.createElement('div')
  app = createApp({ render: () => h(DinhLyGocPanel) })
  app.mount(el)
  return el
}

afterEach(() => {
  app?.unmount()
  vi.unstubAllGlobals()
})

describe('DinhLyGocPanel (decisions/0052)', () => {
  it('mặc định đóng và không gọi mạng khi mới dựng; mở ra tải lười đúng 1 lần và hiển thị 5 tầng đời thường', async () => {
    const fetchSpy = vi.fn(async () => new Response(JSON.stringify({
      status: 'ok',
      dinh_ly: [{
        id: 'tu_hoa_tong_khong',
        ten: 'Bốn chiều biến chuyển luôn tự bù trừ',
        tom_tat_doi_thuong: 'Được thêm ở một mảng thì cần trả giá ở một mảng khác.',
        bao_toan: 'Không có giai đoạn nào toàn mở rộng.',
        pho_thanh_troc: 'Dùng cơ hội để tích lũy năng lực thật.',
        tien_trinh_ngu_uan: 'Gặp biến động -> thấy hứng thú -> gán nhãn.',
        dong_khi_chieu_duyen: 'Chấp nhận được-mất đi cùng nhau.',
        khe_tinh_thuc: 'Tự hỏi nhẹ: mình đang rút sức từ mảng nào?',
      }],
    }), { status: 200 }))
    vi.stubGlobal('fetch', fetchSpy)

    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    expect(drawer.open).toBe(false)
    expect(fetchSpy).not.toHaveBeenCalled()
    expect(drawer.querySelector('.dlg-summary').textContent).toContain('6 quy luật gốc')

    drawer.open = true
    drawer.dispatchEvent(new Event('toggle'))
    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(1))
    expect(fetchSpy).toHaveBeenCalledTimes(1)
    expect(fetchSpy).toHaveBeenCalledWith('/api/tu-vi/dinh-ly-goc')

    const txt = el.textContent
    expect(txt).toContain('Được thêm ở một mảng thì cần trả giá ở một mảng khác.')
    expect(txt).toContain('Khe tỉnh thức')
    expect(txt).toContain('Tự hỏi nhẹ: mình đang rút sức từ mảng nào?')

    // Đóng rồi mở lại không gọi API lần 2
    drawer.open = false
    drawer.dispatchEvent(new Event('toggle'))
    await nextTick()
    drawer.open = true
    drawer.dispatchEvent(new Event('toggle'))
    await nextTick()
    expect(fetchSpy).toHaveBeenCalledTimes(1)
  })

  it('báo lỗi nhẹ nhàng khi API lỗi, không sập trang', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response('{}', { status: 503 })))
    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    drawer.open = true
    drawer.dispatchEvent(new Event('toggle'))
    await vi.waitFor(() => expect(el.querySelector('.dlg-err')).not.toBeNull())
    expect(el.querySelector('.dlg-err').textContent).toContain('Chưa tải được')
  })
})
