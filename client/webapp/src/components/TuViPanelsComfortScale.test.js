import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { afterEach, describe, expect, it } from 'vitest'
import { createApp, h } from 'vue'
import CapTrucPanel from './CapTrucPanel.vue'
import DinhLyGocPanel from './DinhLyGocPanel.vue'
import HolisticTuViPanel from './HolisticTuViPanel.vue'
import { resolveLifeStage } from '../composables/useLifeStageGenderLens.js'

const readSfc = (name) => readFileSync(resolve(process.cwd(), 'src/components', name), 'utf8')
const apps = []

function dung(Comp, props) {
  const el = document.createElement('div')
  const app = createApp({ render: () => h(Comp, props) })
  app.mount(el)
  apps.push(app)
  return el
}

afterEach(() => {
  while (apps.length) apps.pop()?.unmount()
})

describe('decisions/0060 comfort scale (56+) trên CapTrucPanel, HolisticTuViPanel & DinhLyGocPanel', () => {
  it('mặc định tắt comfort khi không truyền prop; bật đúng class khi comfort=true', () => {
    const ctpOff = dung(CapTrucPanel, { birthDatetimeLocal: '1993-04-18T08:30' })
    expect(ctpOff.querySelector('details.ctp-drawer')?.classList.contains('ctp-comfort')).toBe(false)

    const ctpOn = dung(CapTrucPanel, { birthDatetimeLocal: '1960-04-18T08:30', comfort: true })
    expect(ctpOn.querySelector('details.ctp-drawer')?.classList.contains('ctp-comfort')).toBe(true)

    const htvOff = dung(HolisticTuViPanel, { birthDatetimeLocal: '1993-04-18T08:30' })
    expect(htvOff.querySelector('details.htv-drawer')?.classList.contains('htv-comfort')).toBe(false)

    const htvOn = dung(HolisticTuViPanel, { birthDatetimeLocal: '1960-04-18T08:30', comfort: true })
    expect(htvOn.querySelector('details.htv-drawer')?.classList.contains('htv-comfort')).toBe(true)

    const dlgOff = dung(DinhLyGocPanel, {})
    expect(dlgOff.querySelector('details.dlg-drawer')?.classList.contains('dlg-comfort')).toBe(false)

    const dlgOn = dung(DinhLyGocPanel, { comfort: true })
    expect(dlgOn.querySelector('details.dlg-drawer')?.classList.contains('dlg-comfort')).toBe(true)
  })

  it('mọi khai báo font-size trong 3 panel đều nhân var(--btk-scale, 1) và đặt .comfort sau base', () => {
    for (const [file, baseSel, comfortSel, minCount] of [
      ['CapTrucPanel.vue', '.ctp-drawer {', '.ctp-drawer.ctp-comfort {', 10],
      ['HolisticTuViPanel.vue', '.htv-drawer {', '.htv-drawer.htv-comfort {', 10],
      ['DinhLyGocPanel.vue', '.dlg-drawer {', '.dlg-drawer.dlg-comfort {', 8],
    ]) {
      const sfc = readSfc(file)
      const style = sfc.split('<style scoped>')[1]
      expect(style.indexOf(comfortSel)).toBeGreaterThan(style.indexOf(baseSel))
      expect(style).toContain('--btk-scale: 1;')
      expect(style).toContain('--btk-scale: 1.15;')
      const fontLines = style.split('\n').filter((ln) => ln.includes('font-size:'))
      expect(fontLines.length).toBeGreaterThan(minCount)
      for (const ln of fontLines) {
        expect(ln).toContain('var(--btk-scale, 1)')
      }
    }
  })

  it('TuVi3LayerPanel nối autoLargeFont của resolveLifeStage xuống cả 3 panel phụ và MuoiHaiCung; 3 panel truyền :comfort vào modal', () => {
    const sfc = readSfc('TuVi3LayerPanel.vue')
    expect(sfc).toContain('resolveLifeStage({ birthDatetimeLocal: props.birthDatetimeLocal })?.autoLargeFont')
    expect((sfc.match(/:comfort="tuDongPhongChu"/g) || []).length).toBe(4)
    for (const file of ['MuoiHaiCung.vue', 'CapTrucPanel.vue', 'HolisticTuViPanel.vue']) {
      expect(readSfc(file)).toContain(':comfort="comfort"')
    }
    expect(resolveLifeStage({ birthDatetimeLocal: '1960-04-18T08:30', referenceYear: 2027 }).autoLargeFont).toBe(true)
    expect(resolveLifeStage({ birthDatetimeLocal: '1993-04-18T08:30', referenceYear: 2027 }).autoLargeFont).toBe(false)
  })
})
