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

const MAU_API = {
  status: 'ok',
  dinh_ly: [{
    id: 'tu_hoa_tong_khong',
    ten: 'Bốn chiều biến chuyển luôn tự bù trừ',
    tom_tat_doi_thuong: 'Được thêm ở một mảng thì cần trả giá ở một mảng khác.',
    tuong_thien_nhien: 'Hạt giống nảy đều khi đất đủ ấm',
    tuong_hien_dai_thuan: 'Máy chủ đặt trong phòng điều hòa đúng ngưỡng',
    tuong_hien_dai_qua_tai: 'Điện thoại nóng dưới nắng gắt tự hạ sáng',
    bao_toan: 'Không có giai đoạn nào toàn mở rộng.',
    pho_thanh_troc: 'Dùng cơ hội để tích lũy năng lực thật.',
    tien_trinh_ngu_uan: 'Gặp biến động -> thấy hứng thú -> gán nhãn.',
    dong_khi_chieu_duyen: 'Chấp nhận được-mất đi cùng nhau.',
    khe_tinh_thuc: 'Tự hỏi nhẹ: mình đang rút sức từ mảng nào?',
  }],
}

afterEach(() => {
  app?.unmount()
  vi.unstubAllGlobals()
})

describe('DinhLyGocPanel (decisions/0052)', () => {
  it('mặc định đóng và không gọi mạng khi mới dựng; mở ra tải lười đúng 1 lần và hiển thị 5 tầng đời thường', async () => {
    const fetchSpy = vi.fn(async () => new Response(JSON.stringify(MAU_API), { status: 200 }))
    vi.stubGlobal('fetch', fetchSpy)

    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    expect(drawer.open).toBe(false)
    expect(fetchSpy).not.toHaveBeenCalled()
    expect(drawer.querySelector('.dlg-summary').textContent).toContain('bộ quy luật gốc')
    expect(drawer.querySelector('.dlg-summary').textContent).not.toContain('63 quy luật gốc')

    drawer.open = true
    drawer.dispatchEvent(new Event('toggle'))
    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(1))
    expect(fetchSpy).toHaveBeenCalledTimes(1)
    expect(fetchSpy).toHaveBeenCalledWith('/api/tu-vi/dinh-ly-goc')

    const card = el.querySelector('.dlg-card')
    card.open = true
    await nextTick()
    expect(card.open).toBe(true)

    const txt = card.textContent
    expect(txt).toContain('Máy chủ đặt trong phòng điều hòa đúng ngưỡng')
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

  it('báo lỗi nhẹ nhàng khi API lỗi 503 hoặc trả mảng rỗng, và cho thử lại ở lần mở sau', async () => {
    const responses = [
      () => new Response('{}', { status: 503 }),
      () => new Response(JSON.stringify({ status: 'ok', dinh_ly: [] }), { status: 200 }),
      () => new Response(JSON.stringify(MAU_API), { status: 200 }),
    ]
    let idx = 0
    const fetchSpy = vi.fn(async () => responses[Math.min(idx++, responses.length - 1)]())
    vi.stubGlobal('fetch', fetchSpy)

    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    // Lần 1: 503 (happy-dom tự phát sự kiện toggle khi đổi drawer.open)
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelector('.dlg-err')?.textContent).toContain('Chưa tải được'))
    expect(fetchSpy).toHaveBeenCalledTimes(1)

    // Lần 2: mảng rỗng [] vẫn không khóa daTai=true
    drawer.open = false
    await nextTick()
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelector('.dlg-err')?.textContent).toContain('Chưa có dữ liệu'))
    expect(fetchSpy).toHaveBeenCalledTimes(2)

    // Lần 3: thử lại thành công
    drawer.open = false
    await nextTick()
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(1))
    expect(fetchSpy).toHaveBeenCalledTimes(3)
  })

  it('ẩn khối .dlg-ht gọn gàng khi mục không có hình tượng 2027', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({
      status: 'ok',
      dinh_ly: [{
        id: 'tuan_triet',
        ten: 'Khoảng chững để lọc lại',
        tom_tat_doi_thuong: 'Chững lại để bớt đi quá đà.',
        bao_toan: 'Giảm cường độ thừa.',
        pho_thanh_troc: 'Rà lại nền móng.',
        tien_trinh_ngu_uan: 'Gặp cản trở -> thấy hụt -> dừng lại.',
        dong_khi_chieu_duyen: 'Sàng lọc mối quan hệ.',
        khe_tinh_thuc: 'Tạm hoãn quyết định lớn 1 ngày.',
      }],
    }), { status: 200 })))
    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    drawer.open = true
    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(1))
    expect(el.querySelector('.dlg-ht')).toBeNull()
  })

  it('hiện khối .dlg-ht ngay cả khi chỉ có 1 trường tuong_thien_nhien (khóa điều kiện ||)', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({
      status: 'ok',
      dinh_ly: [{
        id: 'thu_nghiem_1_truong',
        ten: 'Quy luật thử một trường',
        tom_tat_doi_thuong: 'Chỉ cần một trường hình tượng vẫn hiển thị gọn.',
        tuong_thien_nhien: 'Mây che mặt trăng rồi cũng trôi qua.',
        bao_toan: 'Giữ nhịp quan sát.',
        pho_thanh_troc: 'Bớt vội kết luận.',
        tien_trinh_ngu_uan: 'Thấy lạ -> tò mò -> tạm dừng.',
        dong_khi_chieu_duyen: 'Dễ nghe người khác.',
        khe_tinh_thuc: 'Đếm ba nhịp thở.',
      }],
    }), { status: 200 })))
    const el = dung()
    el.querySelector('.dlg-drawer').open = true
    await vi.waitFor(() => expect(el.querySelector('.dlg-ht')).not.toBeNull())
    expect(el.querySelector('.dlg-ht').textContent).toContain('Mây che mặt trăng rồi cũng trôi qua.')
    expect(el.querySelector('.dlg-ht').textContent).not.toContain('Khi thuận nhịp:')
    expect(el.querySelector('.dlg-filters')).toBeNull()
  })

  it('lọc nhanh theo môn khi dữ liệu có từ 2 nhãn môn trở lên và khóa aria-pressed đầy đủ', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({
      status: 'ok',
      dinh_ly: [
        ...MAU_API.dinh_ly,
        {
          id: 'bat_tu_dieu_hau',
          mon: 'Bát Tự',
          ten: 'Cân bằng nóng lạnh theo mùa',
          tom_tat_doi_thuong: 'Thiếu nghỉ thì dễ căng quá mức.',
          bao_toan: 'Giữ cân bằng nhiệt.',
          pho_thanh_troc: 'Nói vừa đủ.',
          tien_trinh_ngu_uan: 'Mệt -> nóng ruột -> đổi nhịp.',
          dong_khi_chieu_duyen: 'Thở nhẹ với người nhà.',
          khe_tinh_thuc: 'Uống một ngụm nước ấm.',
        },
        {
          id: 'ky_mon_mon_cua_sang',
          mon: 'Kỳ Môn',
          ten: 'Luôn còn một lối mở khác',
          tom_tat_doi_thuong: 'Đừng dồn sức vào cửa đang kẹt.',
          bao_toan: 'Giữ linh hoạt.',
          pho_thanh_troc: 'Xoay góc nhìn.',
          tien_trinh_ngu_uan: 'Bí -> bực -> tìm đường khác.',
          dong_khi_chieu_duyen: 'Nhóm dễ phối hợp.',
          khe_tinh_thuc: 'Ghi hai cách nhỏ.',
        },
      ],
    }), { status: 200 })))
    const el = dung()
    el.querySelector('.dlg-drawer').open = true
    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(3))

    const chips = [...el.querySelectorAll('.dlg-chip')]
    expect(chips.map((c) => c.textContent.replace(/\s+/g, ' ').trim())).toEqual([
      'Tất cả 3',
      'Tử Vi 1',
      'Bát Tự 1',
      'Kỳ Môn 1',
    ])
    expect(chips.map((c) => c.getAttribute('aria-pressed'))).toEqual(['true', 'false', 'false', 'false'])

    chips[2].click()
    await nextTick()
    expect(el.querySelectorAll('.dlg-card').length).toBe(1)
    expect(el.querySelector('.dlg-card-title').textContent).toContain('Cân bằng nóng lạnh theo mùa')
    expect(el.querySelector('.dlg-mon-tag').textContent).toBe('Bát Tự')
    expect(chips.map((c) => c.getAttribute('aria-pressed'))).toEqual(['false', 'false', 'true', 'false'])

    chips[0].click()
    await nextTick()
    expect(el.querySelectorAll('.dlg-card').length).toBe(3)
    expect(el.querySelector('.dlg-mon-tag').textContent).toBe('Tử Vi')
    expect(chips.map((c) => c.getAttribute('aria-pressed'))).toEqual(['true', 'false', 'false', 'false'])
  })

  it('hiển thị số lượng động sau khi tải 128 quy luật gốc và không hiện số cứng khi đang mở', async () => {
    let giaiPhong
    const fetchSpy = vi.fn(() => new Promise((resolve) => {
      giaiPhong = resolve
    }))
    vi.stubGlobal('fetch', fetchSpy)

    const el = dung()
    const drawer = el.querySelector('.dlg-drawer')
    expect(drawer.querySelector('.dlg-summary').textContent).toContain('bộ quy luật gốc')

    drawer.open = true
    drawer.dispatchEvent(new Event('toggle'))
    await vi.waitFor(() => expect(el.querySelector('.dlg-note')?.textContent).toContain('Đang mở bộ quy luật gốc…'))
    expect(el.querySelector('.dlg-note').textContent).not.toContain('63')

    const mau128 = Array.from({ length: 128 }, (_, i) => ({
      ...MAU_API.dinh_ly[0],
      id: `dl_${i + 1}`,
      ten: `Quy luật ${i + 1}`,
    }))
    giaiPhong(new Response(JSON.stringify({ status: 'ok', dinh_ly: mau128 }), { status: 200 }))

    await vi.waitFor(() => expect(el.querySelectorAll('.dlg-card').length).toBe(128))
    expect(drawer.querySelector('.dlg-summary').textContent).toContain('128 quy luật gốc')
    expect(drawer.querySelector('.dlg-summary').textContent).not.toContain('bộ quy luật gốc')
  })
})
