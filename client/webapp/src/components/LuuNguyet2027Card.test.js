import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick, reactive } from "vue";
import LuuNguyet2027Card from "./LuuNguyet2027Card.vue";

function makeYear(year = 2027, firstPalace = "Nô Bộc") {
  return {
    years: [
      {
        year,
        year_stem: "Đinh",
        months: Array.from({ length: 12 }, (_, idx) => ({
          month: idx + 1,
          month_can_chi: `Tháng ${idx + 1} âm`,
          hoa: {
            "Lộc": { star: "Thiên Lương", branch: "Tỵ", palace: idx === 0 ? firstPalace : "Quan Lộc" },
            "Quyền": { star: "Tử Vi", branch: "Thìn", palace: idx === 0 ? "(phụ tinh)" : "Điền Trạch" },
            "Khoa": { star: "Tả Phù", branch: "Mùi", palace: "Thiên Di" },
            "Kỵ": { star: "Vũ Khúc", branch: "Tý", palace: "Tài Bạch" },
          },
        })),
      },
    ],
  };
}

function jsonResp(body, ok = true, status = 200) {
  return {
    ok,
    status,
    text: async () => JSON.stringify(body),
  };
}

describe("LuuNguyet2027Card", () => {
  let app, host, fetchSpy;
  const flush = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };

  beforeEach(() => {
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    fetchSpy = vi.fn(async () => jsonResp(makeYear(2027)));
    vi.stubGlobal("fetch", fetchSpy);
  });

  afterEach(() => {
    if (app) app.unmount();
    vi.unstubAllGlobals();
  });

  it("không gọi API khi chưa mở; mở thì hiện 12 tháng, đổi Nô Bộc/phụ tinh, không gọi lặp khi đóng mở lại", async () => {
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17 08:30" });
    app.mount(host);
    await flush();
    expect(fetchSpy).not.toHaveBeenCalled();

    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy).toHaveBeenCalledTimes(1);
    expect(fetchSpy.mock.calls[0][0]).toContain("/api/tu-vi/luu-nguyet?");
    expect(fetchSpy.mock.calls[0][0]).toContain("year_start=2027&year_end=2027");
    expect(host.querySelectorAll(".ln27-card")).toHaveLength(12);
    expect(host.textContent).toContain("Cộng sự");
    expect(host.textContent).not.toContain("Nô Bộc");
    expect(host.textContent).toContain("Sao phụ");
    expect(host.textContent).not.toContain("(phụ tinh)");
    expect(host.textContent).toContain("Thuận lợi");
    expect(host.textContent).toContain("Chủ động");
    expect(host.textContent).toContain("Hỗ trợ");
    expect(host.textContent).toContain("Cần giữ nhịp");

    // Đóng rồi mở lại: không gọi API lần 2
    det.open = false;
    det.dispatchEvent(new Event("toggle"));
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();
    expect(fetchSpy).toHaveBeenCalledTimes(1);
  });

  it("hỗ trợ trường hợp backend trả sẵn 'Cộng sự' và gửi tham số mui ADR-0040 cho năm 1970", async () => {
    fetchSpy.mockResolvedValue(jsonResp(makeYear(2027, "Cộng sự")));
  const { nhoMui } = await import("../lib/dongHo.js");
  nhoMui("1970-06-15T07:00", "Etc/GMT-8");
  try {
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1970-06-15T07:00" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy.mock.calls[0][0]).toContain("mui=Etc%2FGMT-8");
    expect(host.textContent).toContain("Cộng sự");
  } finally {
    nhoMui("1970-06-15T07:00", "");
  }
  });

  it("chưa có ngày sinh thì hướng dẫn rõ và không gọi mạng", async () => {
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy).not.toHaveBeenCalled();
    expect(host.querySelector('[data-test="ln27-empty"]')).not.toBeNull();
  });

  it("mở ngăn 3 tầng đời thường gọi /api/tu-vi/luu-nien-12-thang và hiển thị sạch Cộng Sự", async () => {
    fetchSpy.mockImplementation(async (url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        return jsonResp({
          luu_nien: {
            ba_tang_nam: {
              tang_1_doi_thuong: "Năm âm lịch 2027 đặt trọng tâm vào công việc và tiến độ.",
              tang_2_thuc_hanh: {
                mo_co_hoi: "Chủ động chọn lọc cơ hội ở mảng thu chi.",
                kiem_tra_ky: "Kiểm chứng thông tin ở mảng cộng sự.",
              },
              tang_3_nguon_co_hoc: "Lưu Thái Tuế Đinh Mùi tại cung Quan Lộc; Kỵ: Vũ Khúc (Cộng Sự).",
            },
          },
          phuong_an_nhuan: {
            thang_nhuan: 6,
            gan_thang_truoc: { thang_am: 6, cung_luu_nguyet: "Nô Bộc" },
            gan_thang_sau: { thang_am: 7, cung_luu_nguyet: "Quan Lộc" },
          },
          van_12_thang: [
            null,
            [],
            { thang_am: 99, ba_tang_thang: {} },
            { thang_am: 1, ba_tang_thang: [] },
            ...Array.from({ length: 12 }, (_, idx) => ({
              thang_am: idx + 1,
              can_chi_thang: `Canh ${idx + 1}`,
              ba_tang_thang: {
                tang_1_doi_thuong: `Tháng ${idx + 1} hướng chú ý vào công việc thực tế.`,
                tang_2_thuc_hanh: {
                  mo_co_hoi: "Chọn việc tạo giá trị bền.",
                  kiem_tra_ky: "Rà kỹ thỏa thuận với cộng sự.",
                },
                tang_3_nguon_co_hoc: `Tháng ${idx + 1} rọi cung Quan Lộc.`,
              },
            })),
          ],
        });
      }
      return jsonResp(makeYear(2027));
    });
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nữ" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();
    expect(fetchSpy).toHaveBeenCalledTimes(1);

    const bt = host.querySelector('[data-test="ln27-ba-tang"]');
    expect(bt).not.toBeNull();
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    await flush();

    expect(fetchSpy).toHaveBeenCalledTimes(2);
    expect(fetchSpy.mock.calls[1][0]).toContain("/api/tu-vi/luu-nien-12-thang?");
    expect(fetchSpy.mock.calls[1][0]).toContain("year=2027");
    expect(fetchSpy.mock.calls[1][0]).toContain(`gender=${encodeURIComponent("nữ")}`);
    expect(bt.textContent).toContain("Năm âm lịch 2027 đặt trọng tâm vào công việc");
    expect(bt.textContent).toContain("Cộng Sự");
    expect(bt.textContent).not.toContain("Nô Bộc");

    // Ghi chú năm nhuận & lưới 12 tháng 3 tầng (từ cùng 1 lần gọi API, không gọi thêm request)
    const nhuanText = bt.querySelector('[data-test="ln27-nhuan-note"]')?.textContent || "";
    expect(nhuanText).toContain("tháng 6 nhuận");
    expect(nhuanText).toContain("cung Cộng sự");
    expect(nhuanText).toContain("cung Công việc");
    expect(nhuanText).not.toContain("Nô Bộc");
    expect(nhuanText).not.toContain("Quan Lộc");
    const mDet = bt.querySelector('[data-test="ln27-bt-months"]');
    expect(mDet).not.toBeNull();
    expect(mDet.open).toBe(false);
    expect(mDet.querySelectorAll(".ln27-bt-card")).toHaveLength(12);
    expect(mDet.textContent).toContain("Tháng 1 hướng chú ý vào công việc thực tế.");
    expect(mDet.textContent).toContain("Mở cơ hội:");
    expect(mDet.textContent).toContain("Kiểm kỹ:");
    expect(mDet.textContent).toContain("Tháng 12 rọi cung Quan Lộc.");
    expect(fetchSpy).toHaveBeenCalledTimes(2);
  });

  it("ngăn 3 tầng khử trùng request đang bay và phục hồi sau lỗi 500 không lộ mã HTTP", async () => {
    let resolveBaTang;
    let baTangCalls = 0;
    fetchSpy.mockImplementation(async (url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        baTangCalls += 1;
        if (baTangCalls === 1) {
          return new Promise((r) => { resolveBaTang = r; });
        }
        return jsonResp({
          luu_nien: {
            ba_tang_nam: {
              tang_1_doi_thuong: "Bản đồ 3 tầng phục hồi ổn định.",
              tang_2_thuc_hanh: { mo_co_hoi: "Chọn lọc mục tiêu.", kiem_tra_ky: "Rà lại tiến độ." },
              tang_3_nguon_co_hoc: "Lưu Thái Tuế Đinh Mùi.",
            },
          },
        });
      }
      return jsonResp(makeYear(2027));
    });
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nữ" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    const bt = host.querySelector('[data-test="ln27-ba-tang"]');
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    bt.open = false;
    bt.dispatchEvent(new Event("toggle"));
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    await flush();
    expect(baTangCalls).toBe(1);

    resolveBaTang(jsonResp({ detail: "secret-stack" }, false, 500));
    await flush();
    const errText = bt.querySelector('[role="alert"]').textContent;
    expect(errText).not.toContain("500");
    expect(errText).not.toContain("secret-stack");

    bt.querySelector(".ln27-retry").click();
    await flush();
    expect(baTangCalls).toBe(2);
    expect(bt.textContent).toContain("Bản đồ 3 tầng phục hồi ổn định.");
  });

  it("lỗi 500 không lộ mã HTTP, bấm Thử lại phục hồi được dữ liệu", async () => {
    fetchSpy
      .mockResolvedValueOnce(jsonResp({ detail: "boom" }, false, 500))
      .mockResolvedValueOnce(jsonResp(makeYear(2027)));
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    await flush();

    const err = host.querySelector('[role="alert"]').textContent;
    expect(err).not.toContain("500");
    expect(err).not.toContain("boom");

    host.querySelector(".ln27-retry").click();
    await flush();
    expect(host.querySelectorAll(".ln27-card")).toHaveLength(12);
    expect(fetchSpy).toHaveBeenCalledTimes(2);
  });

  it("phản hồi 200 nhưng mảng years rỗng thì hiện thông báo rõ", async () => {
    fetchSpy.mockResolvedValue(jsonResp({ years: [] }));
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    await flush();
    expect(host.querySelector('[data-test="ln27-no-data"]')).not.toBeNull();
  });

  it("đổi birthDatetimeLocal hoặc targetYear khi đang mở thì gọi lại API và đổi nhãn năm", async () => {
    let resolveFirst;
    fetchSpy
      .mockImplementationOnce(() => new Promise((r) => { resolveFirst = r; }))
      .mockImplementationOnce(async () => jsonResp(makeYear(2028, "Tài Bạch")));

    const state = reactive({ birth: "1990-05-17T08:30", year: 2027 });
    app = createApp({
      components: { LuuNguyet2027Card },
      setup: () => ({ state }),
      template: '<LuuNguyet2027Card :birth-datetime-local="state.birth" :target-year="state.year" />',
    });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    await flush();

    state.year = 2028;
    await flush();
    expect(host.querySelector(".ln27-sum").textContent).toContain("năm 2028");
    expect(host.querySelector(".ln27-sum").textContent).not.toContain("Đinh Mùi");

    // Phản hồi cũ về muộn phải bị bỏ qua (luot)
    resolveFirst(jsonResp(makeYear(2027, "Nô Bộc")));
    await flush();
    expect(host.querySelectorAll(".ln27-card")).toHaveLength(12);
    expect(host.textContent).toContain("Tiền bạc");
    expect(host.textContent).not.toContain("Cộng sự");
  });

  it("xóa birthDatetimeLocal về rỗng thì đóng cờ mở ngăn 3 tầng và bỏ qua phản hồi cũ khi đổi gender đang bay", async () => {
    let resolveOldGender;
    let btCalls = 0;
    fetchSpy.mockImplementation((url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        btCalls += 1;
        if (btCalls === 1) {
          return new Promise((r) => { resolveOldGender = r; });
        }
        return Promise.resolve(jsonResp({
          luu_nien: { ba_tang_nam: { tang_1_doi_thuong: "Bản đồ nữ 2027 mới.", tang_3_nguon_co_hoc: "Đinh Mùi" } },
        }));
      }
      return Promise.resolve(jsonResp(makeYear(2027)));
    });

    const state = reactive({ birth: "1990-05-17T08:30", gender: "nam" });
    app = createApp({
      components: { LuuNguyet2027Card },
      setup: () => ({ state }),
      template: '<LuuNguyet2027Card :birth-datetime-local="state.birth" :gender="state.gender" />',
    });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    const bt = host.querySelector('[data-test="ln27-ba-tang"]');
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    await flush();
    expect(btCalls).toBe(1);

    // Đổi gender khi đang bay: phản hồi cũ của 'nam' không được ghi đè 'nữ'
    state.gender = "nữ";
    await flush();
    expect(btCalls).toBe(2);
    resolveOldGender(jsonResp({
      luu_nien: { ba_tang_nam: { tang_1_doi_thuong: "STALE_NAM_2027", tang_3_nguon_co_hoc: "Cũ" } },
    }));
    await flush();
    expect(bt.textContent).toContain("Bản đồ nữ 2027 mới.");
    expect(bt.textContent).not.toContain("STALE_NAM_2027");

    // Xóa birth rồi nhập lại: không tự gọi lại API khi ngăn 3 tầng mới đang đóng
    const callsBeforeClear = btCalls;
    state.birth = "";
    await flush();
    state.birth = "1991-06-18T09:00";
    await flush();
    expect(btCalls).toBe(callsBeforeClear);
  });

  it("maps 'Cộng Sự', fixes 'năm năm' typo, and uses neutral leap-month wording without 'Đằng Sơn'", async () => {
    fetchSpy.mockImplementation(async (url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        return jsonResp({
          luu_nien: {
            ba_tang_nam: {
              tang_1_doi_thuong: "Tóm tắt năm 2025.",
              tang_3_nguon_co_hoc: "Hệ quy chiếu cổ truyền.",
            },
          },
          phuong_an_nhuan: {
            thang_nhuan: 6,
            gan_thang_truoc: { cung_luu_nguyet: "Cộng Sự" },
            gan_thang_sau: { cung_luu_nguyet: "Quan Lộc" },
          },
          van_12_thang: [],
        });
      }
      return jsonResp(makeYear(2025));
    });
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-15T10:30:00", gender: "nam", targetYear: 2025 });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();
    const bt = host.querySelector('[data-test="ln27-ba-tang"]');
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    await flush();
    expect(bt.querySelector(".ln27-bt-sum")?.textContent?.trim()).toBe("Lời giải 3 tầng đời thường năm 2025");
    expect(bt.textContent).not.toContain("năm năm");
    expect(bt.textContent).not.toContain("Đằng Sơn");
    expect(bt.textContent).toContain("cung Cộng sự");
    expect(bt.textContent).toContain("cung Công việc");
  });

  it("cung_luu_nguyet chỉ chứa khoảng trắng không hiện 'cung Chung' và ẩn ghi chú khi phuong_an_nhuan=null", async () => {
    fetchSpy.mockImplementation(async (url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        return jsonResp({
          luu_nien: { ba_tang_nam: { tang_1_doi_thuong: "Năm không nhuận.", tang_3_nguon_co_hoc: "Đinh Mùi" } },
          phuong_an_nhuan: null,
        });
      }
      return jsonResp(makeYear(2027));
    });
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();
    const bt = host.querySelector('[data-test="ln27-ba-tang"]');
    bt.open = true;
    bt.dispatchEvent(new Event("toggle"));
    await flush();
    expect(bt.querySelector('[data-test="ln27-nhuan-note"]')).toBeNull();
    app.unmount();

    // Trường hợp cung chỉ có khoảng trắng -> rơi về câu quy ước truyền thống chung, không bịa "cung Chung"
    fetchSpy.mockImplementation(async (url) => {
      if (String(url).includes("/api/tu-vi/luu-nien-12-thang")) {
        return jsonResp({
          luu_nien: { ba_tang_nam: { tang_1_doi_thuong: "Năm có tháng nhuận.", tang_3_nguon_co_hoc: "Đinh Mùi" } },
          phuong_an_nhuan: {
            thang_nhuan: 6,
            gan_thang_truoc: { thang_am: 6, cung_luu_nguyet: "   " },
            gan_thang_sau: { thang_am: 7, cung_luu_nguyet: "   " },
          },
        });
      }
      return jsonResp(makeYear(2027));
    });
    host.innerHTML = "";
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1990-05-17T08:30" });
    app.mount(host);
    const det2 = host.querySelector('[data-test="luu-nguyet-2027"]');
    det2.open = true;
    det2.dispatchEvent(new Event("toggle"));
    await flush();
    const bt2 = host.querySelector('[data-test="ln27-ba-tang"]');
    bt2.open = true;
    bt2.dispatchEvent(new Event("toggle"));
    await flush();
    const note = bt2.querySelector('[data-test="ln27-nhuan-note"]')?.textContent || "";
    expect(note).toContain("tháng 6 nhuận");
    expect(note).toContain("tham khảo song song");
    expect(note).not.toContain("Đằng Sơn");
    expect(note).not.toContain("cung Chung");
  });

  it("gộp hai biến cùng rơi vào Thiên Di ở Tháng 5 để không lặp nhãn", async () => {
    fetchSpy.mockResolvedValue(jsonResp({
      years: [
        {
          year: 2027,
          year_stem: "Đinh",
          months: [
            {
              month: 5,
              month_can_chi: "Bính Ngọ",
              hoa: {
                "Lộc": { star: "Thiên Đồng", branch: "Ngọ", palace: "Phúc Đức" },
                "Quyền": { star: "Thiên Cơ", branch: "Tý", palace: "Thiên Di" },
                "Khoa": { star: "Văn Xương", branch: "Tý", palace: "Thiên Di" },
                "Kỵ": { star: "Liêm Trinh", branch: "Mão", palace: "Huynh Đệ" },
              },
            },
          ],
        },
      ],
    }));
    app = createApp(LuuNguyet2027Card, { birthDatetimeLocal: "1993-04-18T08:30" });
    app.mount(host);
    const det = host.querySelector('[data-test="luu-nguyet-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await flush();

    const rows = Array.from(host.querySelectorAll('.ln27-card[data-month="5"] .ln27-row'));
    expect(rows).toHaveLength(3);
    const text = rows.map((r) => r.textContent).join(" | ");
    expect(text).toContain("Chủ động · Hỗ trợ");
    expect(text).toContain("Đi xa · mở mang");
    expect(text.match(/Đi xa · mở mang/g)).toHaveLength(1);
    expect(rows.find((r) => r.textContent.includes("Đi xa · mở mang"))?.getAttribute("title")).toBe("Thiên Cơ · Văn Xương");
  });
});
