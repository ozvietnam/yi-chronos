import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick, reactive } from 'vue'
import HolisticTuViPanel from './HolisticTuViPanel.vue'

let app
function dung(props) {
  const state = reactive(props)
  const el = document.createElement('div')
  app = createApp({ render: () => h(HolisticTuViPanel, state) })
  app.mount(el)
  return { el, state }
}

const MAU = {
  schema_version: 'tu_vi_holistic_verifier_v1',
  anti_doan_kien_note: 'Chỉ tham khảo tự soi, không gán nhãn định mệnh từ một sao lẻ.',
  tier1_plain_vi: {
    headline: 'Bức tranh toàn cục Tử Vi: Đan xen cân bằng · Tự chủ & Mưu lược.',
    temperament_axes: [
      { key: 'tu_chu', label_vi: 'Tự chủ & dẫn dắt', desc_vi: 'Chủ động quyết định.', share_pct: 30 },
      { key: 'muu_luoc', label_vi: 'Mưu lược & phân tích', desc_vi: 'Tính kỹ đường dài.', share_pct: 25 },
      { key: 'hanh_dong', label_vi: 'Hành động & bứt phá', desc_vi: 'Ưa thử nghiệm.', share_pct: 20 },
      { key: 'thuc_te', label_vi: 'Thực tế & tích lũy', desc_vi: 'Giữ nhịp bền.', share_pct: 15 },
      { key: 'ket_noi', label_vi: 'Kết nối & đồng hành', desc_vi: 'Cân bằng quan hệ.', share_pct: 10 },
    ],
  },
  thanh_troc: {
    mode: 'can_bang_dan_xen',
    label_vi: 'Đan xen cân bằng',
    thanh_ratio: 0.62,
    troc_ratio: 0.38,
    baseline_mean: 0.59,
    has_counterbalance: true,
    vo_chinh_dieu_menh: true,
    has_tuan_triet_menh: false,
    signals_vi: ['Tam phương Tứ chính có cả sao trợ lực lẫn sao ma sát đi kèm.'],
  },
  gio_mat_troi_that: {
    shifted_hour_branch: true,
    boundary_risk: true,
    summary_vi: 'Giờ Mặt Trời thật lệch sang canh giờ kế cận.',
  },
  tier3_classical: {
    sources: ['Tử Vi Đẩu Số Toàn Thư (phạm vi công cộng)'],
    thanh_troc_notes: ['Tam phương Tứ chính: Mệnh (Tý), Tài Bạch (Thân), Quan Lộc (Thìn), Thiên Di (Ngọ)'],
  },
}

afterEach(() => {
  app?.unmount()
  vi.unstubAllGlobals()
})

describe('HolisticTuViPanel (Đợt 343)', () => {
  it('mặc định đóng không gọi API; mở ra tải lười 1 lần, chặn phản hồi về trễ khi đổi người và hiển thị đầy đủ 5 trục + Thanh-Trọc', async () => {
    let thaTre
    const fetchSpy = vi.fn(async (_url, opts) => {
      const b = JSON.parse(opts.body)
      if (b.birth_datetime_local.startsWith('1990')) {
        return new Promise((r) => { thaTre = () => r(new Response(JSON.stringify(MAU), { status: 200 })) })
      }
      return new Response(JSON.stringify({
        ...MAU,
        tier1_plain_vi: { ...MAU.tier1_plain_vi, headline: 'BỨC TRANH NGƯỜI MỚI' },
      }), { status: 200 })
    })
    vi.stubGlobal('fetch', fetchSpy)

    const { el, state } = dung({ birthDatetimeLocal: '1990-05-15T10:30', gender: 'nam' })
    const drawer = el.querySelector('.htv-drawer')
    expect(drawer).not.toBeNull()
    expect(drawer.open).toBe(false)
    expect(fetchSpy).not.toHaveBeenCalled()

    drawer.open = true
    await vi.waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(1))
    state.birthDatetimeLocal = '1995-08-20T09:00'
    await nextTick()
    expect(drawer.open).toBe(false)
    thaTre()
    await new Promise((r) => setTimeout(r, 15))
    await nextTick()
    expect(el.textContent).not.toContain('Đan xen cân bằng')

    drawer.open = true
    await vi.waitFor(() => expect(el.textContent).toContain('BỨC TRANH NGƯỜI MỚI'))
    expect(el.textContent).toContain('Thanh 62%')
    expect(el.textContent).toContain('Trọc/phanh 38%')
    expect(el.textContent).toContain('Đan xen cả lực đỡ & lực ma sát')
    expect(el.textContent).toContain('Mệnh Vô Chính Diệu')
    expect(el.textContent).toContain('Tự chủ & dẫn dắt')
    expect(el.querySelectorAll('.htv-axis-row').length).toBe(5)
    expect(el.querySelector('.htv-solar-warn')).not.toBeNull()
    const t3 = el.querySelector('.htv-t3')
    expect(t3).not.toBeNull()
    expect(t3.open).toBe(false)
  })

  it('báo lỗi sạch khi HTTP 503, HTML 200, [] hoặc JSON thiếu trường, và cho phép thử lại', async () => {
    const cases = [
      { res: () => new Response('{}', { status: 503 }), msg: 'Chưa tải được phần kiểm chứng toàn cục' },
      { res: () => new Response('<html>bad gateway</html>', { status: 200, headers: { 'Content-Type': 'text/html' } }), msg: 'chưa hợp lệ' },
      { res: () => new Response('[]', { status: 200 }), msg: 'chưa hợp lệ' },
      { res: () => new Response(JSON.stringify({ thanh_troc: 'bad', tier1_plain_vi: { temperament_axes: [null] } }), { status: 200 }), msg: 'chưa hợp lệ' },
      { res: () => new Response(JSON.stringify(MAU), { status: 200 }), msg: null },
    ]
    let i = 0
    const fetchSpy = vi.fn(async () => cases[Math.min(i++, cases.length - 1)].res())
    vi.stubGlobal('fetch', fetchSpy)

    const { el } = dung({ birthDatetimeLocal: '1990-05-15T10:30', gender: 'nam' })
    const drawer = el.querySelector('.htv-drawer')
    expect(drawer).not.toBeNull()

    for (let k = 0; k < 4; k++) {
      drawer.open = true
      await vi.waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(k + 1))
      await vi.waitFor(() => {
        const err = el.querySelector('.htv-err')
        expect(err).not.toBeNull()
        expect(err.textContent).toContain(cases[k].msg)
      })
      drawer.open = false
      await nextTick()
    }

    drawer.open = true
    await vi.waitFor(() => expect(fetchSpy).toHaveBeenCalledTimes(5))
    await vi.waitFor(() => expect(el.textContent).toContain('Thanh 62%'))
    expect(el.querySelector('.htv-err')).toBeNull()
  })

  it('chọn tỉnh/thành gửi lại birth_province và hiển thị Cặp Hình Tượng Kép cho trục trội', async () => {
    const calls = []
    vi.stubGlobal('fetch', vi.fn(async (_url, opts) => {
      const b = JSON.parse(opts.body)
      calls.push(b)
      return new Response(JSON.stringify({
        ...MAU,
        gio_mat_troi_that: {
          ...MAU.gio_mat_troi_that,
          summary_vi: b.birth_province ? `Đã hiệu chỉnh theo ${b.birth_province}` : MAU.gio_mat_troi_that.summary_vi,
        },
      }), { status: 200 })
    }))

    const emitted = []
    const { el, state } = dung({
      birthDatetimeLocal: '1990-08-14T10:50',
      gender: 'nam',
      onProvinceChange: (v) => emitted.push(v),
    })
    const drawer = el.querySelector('.htv-drawer')
    drawer.open = true
    await vi.waitFor(() => expect(el.textContent).toContain('Thanh 62%'))
    expect(calls[0].birth_province).toBeUndefined()
    expect(el.querySelector('.htv-metaphor')?.textContent).toContain('Đỉnh núi đá đứng riêng giữ trục gió')

    const sel = el.querySelector('#htv-province')
    expect(sel).not.toBeNull()
    sel.value = 'Hồ Chí Minh'
    sel.dispatchEvent(new Event('change'))
    await vi.waitFor(() => expect(calls.length).toBe(2))
    expect(calls[1].birth_province).toBe('Hồ Chí Minh')
    expect(emitted).toEqual(['Hồ Chí Minh'])
    await vi.waitFor(() => expect(el.textContent).toContain('Đã hiệu chỉnh theo Hồ Chí Minh'))

    // Đổi người xem phải reset selectedProvince về '' và phát sự kiện ''
    state.birthDatetimeLocal = '1995-03-01T08:00'
    await nextTick()
    expect(sel.value).toBe('')
    expect(emitted).toEqual(['Hồ Chí Minh', ''])
  })

  it('khi 2 trục bằng điểm thì hinhTuongChinh ưu tiên khóa chữ cái giống backend', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({
      ...MAU,
      tier1_plain_vi: {
        headline: 'Hòa điểm',
        temperament_axes: [
          { key: 'tu_chu', label_vi: 'Tự chủ', share_pct: 30 },
          { key: 'hanh_dong', label_vi: 'Hành động', share_pct: 30 },
          { key: 'ket_noi', label_vi: 'Kết nối', share_pct: 40 - 20 },
          { key: 'muu_luoc', label_vi: 'Mưu lược', share_pct: 10 },
          { key: 'thuc_te', label_vi: 'Thực tế', share_pct: 10 },
        ],
      },
    }), { status: 200 })))
    const { el } = dung({ birthDatetimeLocal: '1990-05-15T10:30', gender: 'nam' })
    el.querySelector('.htv-drawer').open = true
    await vi.waitFor(() => expect(el.querySelector('.htv-metaphor')).not.toBeNull())
    expect(el.querySelector('.htv-metaphor')?.textContent).toContain('Dòng suối mở lối nhanh qua khe đá mới')
  })

  it('hiển thị đúng nhãn mặc định 105,85°E Hà Nội cho múi VN và kinh tuyến chuẩn cho múi ngoài VN', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(MAU), { status: 200 })))
    const { el, state } = dung({ birthDatetimeLocal: '1990-08-14T10:50', timezone: 'Asia/Ho_Chi_Minh', gender: 'nam' })
    const defaultOpt = () => el.querySelector('#htv-province option[value=""]')?.textContent || ''
    expect(defaultOpt()).toContain('105,85°E Hà Nội')

    state.timezone = 'Asia/Tokyo'
    await nextTick()
    expect(defaultOpt()).toContain('kinh tuyến chuẩn')
    expect(defaultOpt()).not.toContain('Hà Nội')

    state.timezone = 'Asia/Bangkok'
    await nextTick()
    expect(defaultOpt()).toContain('kinh tuyến chuẩn')

    state.timezone = 'Etc/GMT-7'
    await nextTick()
    expect(defaultOpt()).toContain('105,85°E Hà Nội')
  })

  it('giải nghĩa đời thường ngay trên nhãn Mệnh Vô Chính Diệu và Tuần/Triệt tại Mệnh', async () => {
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify({
      ...MAU,
      thanh_troc: { ...MAU.thanh_troc, vo_chinh_dieu_menh: true, has_tuan_triet_menh: true },
    }), { status: 200 })))
    const { el } = dung({ birthDatetimeLocal: '1990-08-14T10:50', timezone: 'Asia/Ho_Chi_Minh', gender: 'nam' })
    el.querySelector('.htv-drawer').open = true
    await vi.waitFor(() => expect(el.querySelector('.htv-badges')).not.toBeNull())
    const badges = el.querySelector('.htv-badges')?.textContent || ''
    expect(badges).toContain('Mệnh Vô Chính Diệu (ô Bản mệnh không có sao chính · đọc kèm ô đối diện)')
    expect(badges).toContain('Có Tuần/Triệt tại Mệnh (nhịp chững & lọc lại)')
  })

  it('ưu tiên hiển thị tier1_plain_vi.lines chống Barnum, bỏ trùng headline/solar và vẫn fallback về signals_vi khi thiếu', async () => {
    const withLines = {
      ...MAU,
      tier1_plain_vi: {
        ...MAU.tier1_plain_vi,
        lines: [
          MAU.tier1_plain_vi.headline,
          'Nền hành xử lõi: vững vàng, ưu tiên tích lũy nguồn lực bền.',
          'Trong công việc, nét dễ thấy: dứt khoát khi chốt việc.',
          MAU.gio_mat_troi_that.summary_vi,
        ],
      },
    }
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(withLines), { status: 200 })))
    const { el } = dung({ birthDatetimeLocal: '1990-08-14T10:50', gender: 'nam' })
    el.querySelector('.htv-drawer').open = true
    await vi.waitFor(() => expect(el.querySelector('.htv-signals')).not.toBeNull())
    const items = [...el.querySelectorAll('.htv-signals li')].map((li) => li.textContent.trim())
    expect(items).toEqual([
      'Nền hành xử lõi: vững vàng, ưu tiên tích lũy nguồn lực bền.',
      'Trong công việc, nét dễ thấy: dứt khoát khi chốt việc.',
    ])
    expect(items.join(' ')).not.toContain('Tam phương Tứ chính')
  })

  it('fallback về signals_vi khi tier1_plain_vi.lines thiếu hoặc chỉ chứa phần trùng/rỗng', async () => {
    const emptyLines = {
      ...MAU,
      tier1_plain_vi: {
        ...MAU.tier1_plain_vi,
        lines: ['  ', null, MAU.tier1_plain_vi.headline, MAU.gio_mat_troi_that.summary_vi],
      },
    }
    vi.stubGlobal('fetch', vi.fn(async () => new Response(JSON.stringify(emptyLines), { status: 200 })))
    const { el } = dung({ birthDatetimeLocal: '1990-08-14T10:50', gender: 'nam' })
    el.querySelector('.htv-drawer').open = true
    await vi.waitFor(() => expect(el.querySelector('.htv-signals')).not.toBeNull())
    const items = [...el.querySelectorAll('.htv-signals li')].map((li) => li.textContent.trim())
    expect(items).toEqual(MAU.thanh_troc.signals_vi)
  })
})
