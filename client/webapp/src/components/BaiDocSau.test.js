import { describe, expect, it } from 'vitest'
import { createApp, h } from 'vue'
import BaiDocSau from './BaiDocSau.vue'

function ve(text) {
  const el = document.createElement('div')
  createApp({ render: () => h(BaiDocSau, { text }) }).mount(el)
  return { el, chu: (sel) => el.querySelector(sel)?.textContent, tat: (sel) => [...el.querySelectorAll(sel)].map((x) => x.textContent) }
}

const CAU = '📜 «Thái Âm ở Tý, gọi là nước trong đài quế.» (太阴居子)\n— Tử Vi Đẩu Số Toàn Thư, quyển 1, trang 48 · cách «Thủy trừng quế ngạc»'

describe('BaiDocSau', () => {
  it('đóng khung câu sách kèm chữ Hán, tên sách, số trang; lời giải nằm ngoài khung', () => {
    const w = ve(`${CAU}\n\nCâu này nói về người sống trong sạch.\n\nAnh thử để ý xem.`)
    expect(w.tat('blockquote')).toHaveLength(1)
    expect(w.chu('.bds-han')).toBe('太阴居子')
    expect(w.chu('cite')).toContain('quyển 1, trang 48')
    expect(w.tat('p')).toEqual(['Câu này nói về người sống trong sạch.', 'Anh thử để ý xem.'])
  })

  it('bài cũ: thơ máy viết không được đóng khung như lời sách', () => {
    const w = ve('📜 Ngũ mươi tám đại vận\nTứ mươi bốn khép mở\n\nDiễn giải.')
    expect(w.tat('blockquote')).toEqual([])
    expect(w.el.textContent).toContain('Diễn giải.')
  })

  it('chữ đậm của máy viết hiện đậm, thẻ HTML thì hiện thành chữ', () => {
    const w = ve('**1. Đại hạn**\nQuãng này <img src=x onerror=alert(1)> nên đi chậm.')
    expect(w.tat('strong')).toEqual(['1. Đại hạn'])
    expect(w.tat('img')).toEqual([])
    expect(w.el.textContent).toContain('<img src=x')
  })

  it('câu không có chữ Hán và bài rỗng đều không vỡ', () => {
    const w = ve('📜 «Cự Môn ở Tý (hoặc Ngọ) là cách tốt.»\n— Trung Châu, trang 535 · nói về cung Mệnh')
    expect(w.tat('.bds-han')).toEqual([])
    expect(w.chu('cite')).toBe('Trung Châu, trang 535 · nói về cung Mệnh')
    expect(ve('').el.textContent).toBe('')
  })
})
