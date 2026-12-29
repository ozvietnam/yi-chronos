import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import ONgaySinh from "./ONgaySinh.vue";
import Adr0002PolyphonicCard from "./wiki/Adr0002PolyphonicCard.vue";

async function flush() {
  for (let i = 0; i < 4; i += 1) {
    await Promise.resolve();
    await nextTick();
  }
}

describe("ONgaySinh — chế độ Không rõ giờ sinh (Mốc 6A)", () => {
  let app;
  let host;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: true, status: 200, json: async () => ({}) })));
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
    vi.unstubAllGlobals();
  });

  it("bật 'Không rõ giờ sinh' cho phép bỏ chọn giờ và phát birth_hour_unknown=true", async () => {
    const emittedVals = [];
    const emittedFlags = [];
    const emittedErrors = [];
    app = createApp(ONgaySinh, {
      modelValue: "",
      allowUnknownHour: true,
      "onUpdate:modelValue": (v) => emittedVals.push(v),
      "onHour-unknown": (f) => emittedFlags.push(f),
      onLoi: (e) => emittedErrors.push(e),
    });
    app.mount(host);
    await flush();

    const daySel = host.querySelector('select[aria-label="Ngày sinh"]');
    const monSel = host.querySelector('select[aria-label="Tháng sinh"]');
    const yearIn = host.querySelector('input[aria-label="Năm sinh"]');
    daySel.value = "14"; daySel.dispatchEvent(new Event("change"));
    monSel.value = "3"; monSel.dispatchEvent(new Event("change"));
    yearIn.value = "1990"; yearIn.dispatchEvent(new Event("input"));
    await flush();

    expect(emittedErrors.at(-1)).toContain("Xin chọn giờ sinh");

    const cb = host.querySelector(".ons-no-hour input[type='checkbox']");
    expect(cb).not.toBeNull();
    cb.checked = true;
    cb.dispatchEvent(new Event("change"));
    await flush();

    expect(emittedFlags.at(-1)).toBe(true);
    expect(emittedErrors.at(-1)).toBe("");
    expect(emittedVals.at(-1)).toBe("1990-03-14");
    expect(host.querySelector('select[aria-label="Giờ sinh"]').disabled).toBe(true);
  });
});

describe("Adr0002PolyphonicCard — tỷ lệ nền & đối chiếu đa thanh", () => {
  let app;
  let host;

  beforeEach(() => {
    host = document.createElement("div");
    document.body.appendChild(host);
  });

  afterEach(() => {
    app?.unmount();
    host?.remove();
  });

  it("hiển thị tỷ lệ nền, cảnh báo khác biệt và trích dẫn nguyên văn từng tác giả", async () => {
    app = createApp(Adr0002PolyphonicCard, {
      context: {
        base_rate: {
          base_rate_pct: 42.5,
          band: "pho_bien_nen",
          label_vi: "Phổ biến nền",
          range_label: "> 35%",
          guidance_vi: "Tránh thiên lệch xác nhận.",
        },
        has_divergence: true,
        da_thanh_truong_phai: [
          {
            claim_id: "c1",
            school: "bat_tu",
            school_label_vi: "Bát Tự",
            author_vi: "Nhậm Thiết Tiều",
            era_vi: "Thanh",
            statement_vi: "Luận theo khí thế.",
            source_quote_zh: "能知衰旺之真機",
            source_urn: "trich-thien-tuy:1",
            diverges: true,
          },
        ],
        author_respect_note_vi: "Tôn trọng bối cảnh lịch sử tác giả.",
      },
    });
    app.mount(host);
    await flush();

    expect(host.textContent).toContain("Phổ biến nền");
    expect(host.textContent).toContain("42.5%");
    expect(host.textContent).toContain("khác biệt");
    expect(host.textContent).toContain("能知衰旺之真機");
    expect(host.textContent).toContain("Nhậm Thiết Tiều");
  });
});
