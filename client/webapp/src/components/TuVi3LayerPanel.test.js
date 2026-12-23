import { afterEach, describe, expect, it, vi } from 'vitest'
import { createApp, h } from 'vue'
import TuVi3LayerPanel from './TuVi3LayerPanel.vue'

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
})
