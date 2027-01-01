import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h, nextTick, reactive } from 'vue'
import TuVi3LayerPanel from './TuVi3LayerPanel.vue'
import { phaiTuHoa } from '../composables/useTuHoaPhai.js'

// Lỗi chỉ lộ ra khi mở trang thật (23/12): khách nữ bị gọi là "anh", tên cung hiện nguyên mã máy, và một câu trả lời lỗi
// của góc nhìn Thiên Lương làm cả trang ngừng vẽ.
const CACH = { slug: 'nhat_chieu', ten: 'Nhật chiếu lôi môn', loai: 'cat', dieu_kien: 'Mệnh ở Mão', loi_doc: 'Sách ghi: «Mặt trời soi cửa Sấm»', nguon: 'Toàn Thư, trang 35', do_hiem: 'khoảng 1 trong 152 lá có cách này', schools: {}, total_atoms: 0 }
const KQ = {
  lop_1_chuyen_ve_anh: '## Chuyện về chị\n\nChị sinh năm Ất Mão.', lop_2_vi_sao: '## Vì sao\n\nNội dung.', muoi_hai_cung: [], warnings: [], highlights: [],
  metadata: { atoms_pulled: 84, schools_count: 5 }, la_so_input: { fn_to_chi: { dien_trach: 'ngo' } },
  lop_3_sach_co: { per_palace: { ngo: { cross_views: {} }, dien_trach: { cross_views: {} } }, to_hop_per_palace: {}, schools_summary: {},
    cach_cuc_named: [CACH, { ...CACH, slug: 'pha', ten: 'Tử Vi cư Ngọ', loai: 'hung', bi_pha: true }] },
}

async function mo(gender) {
  vi.stubGlobal('fetch', vi.fn(async (u) => String(u).includes('from-birth')
    ? new Response(JSON.stringify(KQ), { status: 200 })
    : new Response(JSON.stringify({ detail: 'sai dữ liệu' }), { status: 422 })))
  const el = document.createElement('div')
  const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender }) })
  app.mount(el)
  dang.push(app)
  await vi.waitFor(() => { if (!el.querySelector('.cc-summary') || !el.querySelector('.narrative-err')) throw new Error('chưa vẽ xong') })
  return { chu: (sel) => (sel ? el.querySelector(sel) : el).textContent, el }
}

const dang = []
afterEach(() => { dang.splice(0).forEach((a) => a.unmount()); vi.unstubAllGlobals() })

describe('TuVi3LayerPanel', () => {
  it('gọi đúng giới, đầu đề không lặp', async () => {
    const chu = (await mo('nữ')).chu()
    expect(chu).toContain('Chuyện về chị')
    expect(chu).not.toContain('Chuyện về anh')
    expect(chu.split('Chuyện về chị').length).toBe(2)
    expect((await mo('nam')).chu('.lop-1 h3')).toContain('Chuyện về anh')
  })

  it('tên cung bằng tiếng Việt, không lộ mã máy; góc nhìn Thiên Lương lỗi thì chỉ ẩn phần ấy', async () => {
    const w = await mo('nữ')
    expect(w.chu()).toContain('Cung Điền Trạch (ở Ngọ)')
    expect(w.chu()).toContain('Các sao khi đứng ở Ngọ (cung Điền Trạch)')
    expect(w.chu()).not.toMatch(/dien_trach|atoms/)
    expect(w.el.querySelector('.thien-luong')).toBe(null)
  })

  it('cách cục: hiện lời sách và nguồn, không gắn nhãn HUNG; cách bị phá không lên phần tóm tắt', async () => {
    const w = await mo('nam')
    expect(w.chu()).toContain('Mặt trời soi cửa Sấm')
    expect(w.chu()).toContain('Toàn Thư, trang 35')
    expect(w.chu()).not.toMatch(/HUNG|CÁT/)
    expect(w.chu('.cc-summary')).not.toContain('Tử Vi cư Ngọ')
  })

  // 23/12: đổi người xem mà bài "Đào sâu" của người trước còn nằm lại; bài đang tải dở về trễ cũng rơi vào trang người sau.
  it('đổi người thì quên hết bài của người trước, kể cả bài về trễ', async () => {
    let thaTre
    const tra = (x) => new Response(JSON.stringify(x), { status: 200 })
    vi.stubGlobal('fetch', vi.fn(async (u, o) => {
      const url = String(u), b = o?.body ? JSON.parse(o.body) : {}
      if (url.includes('from-birth')) return tra(KQ)
      if (url.endsWith('/narrative')) {
        if (b.birth_datetime_local.startsWith('1975')) return new Promise((r) => { thaTre = () => r(tra({ narrative: 'BÀI CỦA NGƯỜI MỘT' })) })
        return tra({ narrative: 'BÀI CỦA NGƯỜI HAI' })
      }
      return new Response('{}', { status: 422 })
    }))
    const p = reactive({ birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' })
    const el = document.createElement('div'); const app = createApp({ render: () => h(TuVi3LayerPanel, { ...p }) }); app.mount(el); dang.push(app)
    await vi.waitFor(() => { if (!thaTre) throw new Error('chưa gọi') })
    p.birthDatetimeLocal = '1990-01-05T08:00'
    await vi.waitFor(() => expect(el.textContent).toContain('BÀI CỦA NGƯỜI HAI'))
    thaTre(); await new Promise((r) => setTimeout(r, 20)); await nextTick()
    expect(el.textContent).toContain('BÀI CỦA NGƯỜI HAI')
    expect(el.textContent).not.toContain('BÀI CỦA NGƯỜI MỘT')
  })

  it('đổi bảng Tứ Hóa thì đọc lại, gửi kèm phái đã chọn cho mọi bài', async () => {
    const goi = []
    vi.stubGlobal('fetch', vi.fn(async (u, o) => { goi.push([String(u), o?.body ? JSON.parse(o.body) : null]); return new Response(JSON.stringify(String(u).includes('from-birth') ? KQ : { narrative: 'BÀI RIÊNG' }), { status: 200 }) }))
    const el = document.createElement('div'); const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1990-08-14T10:30', gender: 'nam' }) }); app.mount(el); dang.push(app)
    try {
      await vi.waitFor(() => expect(el.textContent).toContain('BÀI RIÊNG'))
      expect(goi.some(([, b]) => b && 'tu_hoa_phai' in b)).toBe(false)
      goi.length = 0; phaiTuHoa.value = 'trung_chau'
      await vi.waitFor(() => expect(goi.some(([u]) => u.endsWith('/narrative'))).toBe(true))
      const co = goi.filter(([, b]) => b?.birth_datetime_local)
      expect(co.length).toBeGreaterThan(1)
      expect(co.every(([, b]) => b.tu_hoa_phai === 'trung_chau')).toBe(true)
    } finally { phaiTuHoa.value = 'mac_dinh' }
  })

  it('đang đào sâu mà sang chủ đề khác: bài đào sâu về trễ không hiện dưới tên chủ đề mới', async () => {
    let thaTre
    const tra = (x) => new Response(JSON.stringify(x), { status: 200 })
    vi.stubGlobal('fetch', vi.fn(async (u, o) => {
      const url = String(u), b = o?.body ? JSON.parse(o.body) : null
      if (url.includes('from-birth')) return tra(KQ)
      if (!b) return tra({ chu_de: [{ slug: 'a', ten: 'Mục Một' }, { slug: 'b', ten: 'Mục Hai' }] })
      if (url.endsWith('chu-de-sau')) return new Promise((r) => { thaTre = () => r(tra({ narrative: 'ĐÀO SÂU MỤC MỘT' })) })
      if (b.chu_de) return tra({ narrative: b.chu_de === 'a' ? 'BÀI MỤC MỘT' : 'BÀI MỤC HAI' })
      return new Response('{}', { status: 422 })
    }))
    const el = document.createElement('div'); const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) }); app.mount(el); dang.push(app)
    const nut = (t) => vi.waitFor(() => { const n = [...el.querySelectorAll('button')].find((x) => x.textContent.includes(t) && !x.disabled); if (!n) throw new Error(t); n.click() })
    await nut('Mục Một'); await vi.waitFor(() => expect(el.textContent).toContain('BÀI MỤC MỘT'))
    await nut('Đào sâu'); await vi.waitFor(() => { if (!thaTre) throw new Error('chưa gọi') })
    await nut('Mục Hai'); await vi.waitFor(() => expect(el.textContent).toContain('BÀI MỤC HAI'))
    thaTre(); await new Promise((r) => setTimeout(r, 20)); await nextTick()
    expect(el.textContent).not.toContain('ĐÀO SÂU MỤC MỘT')
  })

  it('đồng bộ nhoMui 1943–1975 trên _birthBody (from-birth, narrative) lẫn Thiên Lương và giữ Asia/Tokyo', async () => {
    const { nhoMui } = await import('../lib/dongHo.js')
    const goi = []
    vi.stubGlobal('fetch', vi.fn(async (u, o) => {
      goi.push([String(u), o?.body ? JSON.parse(o.body) : null])
      return new Response(JSON.stringify(String(u).includes('from-birth') ? KQ : { narrative: 'OK' }), { status: 200 })
    }))
    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1970-06-15T01:30', gender: 'nam' }) })
    app.mount(el)
    dang.push(app)
    try {
      await vi.waitFor(() => expect(goi.some(([u]) => u.includes('/from-birth'))).toBe(true))
      goi.length = 0
      nhoMui('1970-06-15T01:30', 'Etc/GMT-8')
      await vi.waitFor(() => expect(goi.some(([u]) => u.endsWith('/narrative'))).toBe(true))
      for (const ep of ['/api/tu-vi/3-layer/from-birth', '/api/tu-vi/3-layer/narrative', '/api/tu-vi/thien-luong']) {
        const hit = goi.find(([u]) => u === ep)
        expect(hit?.[1]?.timezone, ep).toBe('Etc/GMT-8')
      }

      const goi2 = []
      vi.stubGlobal('fetch', vi.fn(async (u, o) => {
        goi2.push([String(u), o?.body ? JSON.parse(o.body) : null])
        return new Response(JSON.stringify(String(u).includes('from-birth') ? KQ : { narrative: 'OK' }), { status: 200 })
      }))
      const el2 = document.createElement('div')
      const app2 = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1970-06-15T01:30', gender: 'nam', timezone: 'Asia/Tokyo' }) })
      app2.mount(el2)
      dang.push(app2)
      await vi.waitFor(() => expect(goi2.some(([u]) => u.endsWith('/narrative'))).toBe(true))
      expect(goi2.find(([u]) => u === '/api/tu-vi/3-layer/from-birth')?.[1]?.timezone).toBe('Asia/Tokyo')
      expect(goi2.find(([u]) => u === '/api/tu-vi/thien-luong')?.[1]?.timezone).toBe('Asia/Tokyo')
    } finally {
      nhoMui('1970-06-15T01:30', '')
    }
  })

  it('xóa result cũ khi đổi sang người lỗi HTTP 502 / 200 non-JSON và không báo đã lưu khi feedback trả 500 (Đợt 296)', async () => {
    let cheDo = '502'
    let goiSau200 = 0
    const tra = (x, s = 200) => new Response(JSON.stringify(x), { status: s })
    vi.stubGlobal('fetch', vi.fn(async (u, o) => {
      const url = String(u), b = o?.body ? JSON.parse(o.body) : null
      if (url.includes('/from-birth')) {
        if (b?.birth_datetime_local?.startsWith('1975')) return tra(KQ)
        return cheDo === '502'
          ? new Response('<html>Bad Gateway</html>', { status: 502 })
          : new Response('<html>SPA fallback</html>', { status: 200 })
      }
      if (cheDo === '200html' && (url.endsWith('/narrative') || url.includes('/thien-luong'))) goiSau200 += 1
      if (url.endsWith('/chu-de') && !b) return tra({ chu_de: [{ slug: 'a', ten: 'Mục Một' }] })
      if (url.endsWith('/chu-de') && b?.chu_de) return tra({ narrative: 'BÀI MỤC MỘT' })
      if (url.endsWith('/gia-vi')) return tra({ cau_hoi: [{ atom_id: 'at-1', sao_vi: 'Tử Vi', cau_hoi: 'Câu soi mẫu?' }] })
      if (url.endsWith('/feedback')) return tra({ detail: 'err' }, 500)
      return tra({ narrative: 'OK' })
    }))

    const p = reactive({ birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' })
    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { ...p }) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.textContent).toContain('Cung Điền Trạch (ở Ngọ)'))

    const bam = (t) => vi.waitFor(() => {
      const n = [...el.querySelectorAll('button')].find((x) => x.textContent.trim() === t)
      if (!n) throw new Error(t)
      n.click()
    })
    await bam('Mục Một')
    await vi.waitFor(() => expect(el.textContent).toContain('BÀI MỤC MỘT'))
    await vi.waitFor(() => {
      const n = [...el.querySelectorAll('button')].find((x) => x.textContent.includes('Soi mình'))
      if (!n) throw new Error('Soi mình')
      n.click()
    })
    await vi.waitFor(() => expect(el.textContent).toContain('Câu soi mẫu?'))
    await bam('Đúng')
    await vi.waitFor(() => expect(el.textContent).toContain('Chưa lưu được phản hồi'))
    expect(el.textContent).not.toContain('đã ghi nhận')

    // Giữ nguyên chữ trong ô trải nghiệm khi POST /feedback trả HTTP 500
    const ta = el.querySelector('textarea')
    ta.value = 'Ghi chú mẫu chưa gửi được'
    ta.dispatchEvent(new Event('input'))
    await nextTick()
    await bam('Gửi')
    await vi.waitFor(() => expect(el.textContent).toContain('Chưa gửi được trải nghiệm'))
    expect(ta.value).toBe('Ghi chú mẫu chưa gửi được')

    // Đổi sang người mới gặp HTTP 502 HTML -> phải xóa sạch state cũ và báo HTTP 502
    p.birthDatetimeLocal = '1990-01-05T08:00'
    await vi.waitFor(() => expect(el.textContent).toContain('HTTP 502'))
    expect(el.textContent).not.toContain('Cung Điền Trạch (ở Ngọ)')

    // Đổi sang người khác gặp HTTP 200 HTML (fallback SPA) -> báo lỗi, không trắng màn hình, không bắn narrative/thien-luong
    cheDo = '200html'
    goiSau200 = 0
    p.birthDatetimeLocal = '1992-03-10T09:00'
    await vi.waitFor(() => expect(el.textContent).toContain('Dữ liệu lá số không hợp lệ'))
    expect(goiSau200).toBe(0)
  })

  it('hiện lỗi khi bấm Viết lại thất bại và cho phép thử lại gia-vi sau HTTP 500 (Đợt 300)', async () => {
    let lanNarr = 0
    let lanGiaVi = 0
    const tra = (x, s = 200) => new Response(JSON.stringify(x), { status: s })
    vi.stubGlobal('fetch', vi.fn(async (u, o) => {
      const url = String(u), b = o?.body ? JSON.parse(o.body) : null
      if (url.includes('/from-birth')) return tra(KQ)
      if (url.endsWith('/narrative')) {
        lanNarr += 1
        return lanNarr === 1 ? tra({ narrative: 'BÀI GỐC ĐÃ CÓ' }) : tra({ detail: 'err' }, 503)
      }
      if (url.endsWith('/chu-de') && !b) return tra({ chu_de: [{ slug: 'a', ten: 'Mục Một' }] })
      if (url.endsWith('/chu-de') && b?.chu_de) return tra({ narrative: 'BÀI MỤC MỘT' })
      if (url.endsWith('/gia-vi')) {
        lanGiaVi += 1
        if (lanGiaVi === 1) return tra({ detail: 'err' }, 500)
        if (lanGiaVi === 2) return new Response('<html>SPA</html>', { status: 200 })
        return tra({ cau_hoi: [{ atom_id: 'at-2', sao_vi: 'Tử Vi', cau_hoi: 'Câu hỏi lần ba?' }] })
      }
      return tra({ detail: 'skip' }, 422)
    }))

    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.textContent).toContain('BÀI GỐC ĐÃ CÓ'))

    const bam = (txt) => vi.waitFor(() => {
      const n = [...el.querySelectorAll('button')].find((x) => x.textContent.includes(txt) && !x.disabled)
      if (!n) throw new Error(txt)
      n.click()
    })

    await bam('Viết lại')
    await vi.waitFor(() => expect(el.textContent).toContain('Chưa viết lại được bài mới lúc này. Dưới đây là bài cũ.'))
    expect(el.textContent).toContain('BÀI GỐC ĐÃ CÓ')

    await bam('Mục Một')
    await vi.waitFor(() => expect(el.textContent).toContain('BÀI MỤC MỘT'))
    await bam('Soi mình')
    await vi.waitFor(() => expect(el.textContent).toContain('HTTP 500'))
    el.querySelector('.mc-sau-err button')?.click()
    await vi.waitFor(() => expect(el.textContent).toContain('Dữ liệu câu hỏi soi mình không hợp lệ.'))
    el.querySelector('.mc-sau-err button')?.click()
    await vi.waitFor(() => expect(el.textContent).toContain('Câu hỏi lần ba?'))
  })

  it('hiện khối Định lý gốc đang vận hành mặc định đóng khi API trả dinh_ly_van_hanh', async () => {
    const kqWithDl = {
      ...KQ,
      dinh_ly_van_hanh: [
        {
          id: 'vo_chinh_dieu',
          mon: 'Tử Vi',
          ten: 'Vô chính diệu linh hoạt',
          ly_do_khop: 'Cung chính không có chính tinh tọa cố định.',
          tom_tat_doi_thuong: 'Linh hoạt mượn điểm tựa xung quanh.',
          tuong_thien_nhien: 'Mặt hồ phẳng đón gió.',
          tuong_hien_dai_thuan: 'Đội nhóm linh hoạt.',
          tuong_hien_dai_qua_tai: 'Dễ đổi hướng liên tục.',
          khe_tinh_thuc: 'Hôm nay giữ một trục chính nào?',
        },
      ],
    }
    vi.stubGlobal('fetch', vi.fn(async (u) => String(u).includes('from-birth')
      ? new Response(JSON.stringify(kqWithDl), { status: 200 })
      : new Response(JSON.stringify({ detail: 'skip' }), { status: 422 })))
    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.querySelector('[data-test="tu-vi-dinh-ly-van-hanh"]')).toBeTruthy())
    const det = el.querySelector('[data-test="tu-vi-dinh-ly-van-hanh"]')
    expect(det.hasAttribute('open')).toBe(false)
    expect(det.textContent).toContain('Vô chính diệu linh hoạt')
    expect(det.textContent).toContain('Mặt hồ phẳng đón gió.')
    expect(det.textContent).not.toContain('vo_chinh_dieu')

    // Âm tính: thiếu hoặc rỗng dinh_ly_van_hanh thì ẩn hẳn khối
    vi.stubGlobal('fetch', vi.fn(async (u) => String(u).includes('from-birth')
      ? new Response(JSON.stringify({ ...KQ, dinh_ly_van_hanh: [] }), { status: 200 })
      : new Response(JSON.stringify({ detail: 'skip' }), { status: 422 })))
    const el2 = document.createElement('div')
    const app2 = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) })
    app2.mount(el2)
    dang.push(app2)
    await vi.waitFor(() => expect(el2.querySelector('.cc-summary')).toBeTruthy())
    expect(el2.querySelector('[data-test="tu-vi-dinh-ly-van-hanh"]')).toBeNull()
  })

  it('che mảng detail Pydantic thô (không JSON.stringify ra màn hình người dùng)', async () => {
    vi.stubGlobal('fetch', vi.fn(async (u) => String(u).includes('from-birth')
      ? new Response(JSON.stringify({ detail: [{ msg: 'Invalid', input: 'CANARY_1990_05_15_PII' }] }), { status: 200 })
      : new Response(JSON.stringify({ detail: 'skip' }), { status: 422 })))
    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.textContent).toContain('Chưa tải được lá số, vui lòng kiểm tra lại ngày giờ sinh.'))
    expect(el.textContent).not.toContain('CANARY_1990_05_15_PII')
  })

  it('rơi về thông báo sạch khi data.detail hoặc Error.message chỉ toàn khoảng trắng', async () => {
    let lan = 0
    vi.stubGlobal('fetch', vi.fn(async (u) => {
      if (!String(u).includes('from-birth')) return new Response(JSON.stringify({ detail: 'skip' }), { status: 422 })
      lan += 1
      if (lan === 1) return new Response(JSON.stringify({ detail: '   ' }), { status: 503 })
      if (lan === 2) return new Response(JSON.stringify({ detail: '   ' }), { status: 200 })
      throw new Error('   ')
    }))
    const el = document.createElement('div')
    const p = reactive({ birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' })
    const app = createApp({ render: () => h(TuVi3LayerPanel, p) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.textContent).toContain('HTTP 503'))
    p.birthDatetimeLocal = '1976-01-03T10:00'
    await vi.waitFor(() => expect(el.textContent).toContain('Chưa tải được lá số, vui lòng kiểm tra lại ngày giờ sinh.'))
    p.birthDatetimeLocal = '1977-02-04T09:00'
    await vi.waitFor(() => expect(el.textContent).toContain('Không thể tải lá số lúc này.'))
  })

  it('hiển thị mã cung no_boc thành "Cộng sự" thay vì "Nô Bộc"', async () => {
    const kqNoBoc = {
      ...KQ,
      la_so_input: { fn_to_chi: { no_boc: 'ty' } },
      lop_3_sach_co: {
        ...KQ.lop_3_sach_co,
        per_palace: { no_boc: { cross_views: {} } },
      },
    }
    vi.stubGlobal('fetch', vi.fn(async (u) => String(u).includes('from-birth')
      ? new Response(JSON.stringify(kqNoBoc), { status: 200 })
      : new Response(JSON.stringify({ detail: 'skip' }), { status: 422 })))
    const el = document.createElement('div')
    const app = createApp({ render: () => h(TuVi3LayerPanel, { birthDatetimeLocal: '1975-11-02T14:30', gender: 'nam' }) })
    app.mount(el)
    dang.push(app)
    await vi.waitFor(() => expect(el.textContent).toContain('Cung Cộng sự (ở Tý)'))
    expect(el.textContent).not.toContain('Nô Bộc')
  })
})
