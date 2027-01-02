import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick, ref } from "vue";
import { nhoMui } from "../lib/dongHo.js";
import * as cardPng from "../utils/tongVan2027CardPng.js";
import TongVan2027Card from "./TongVan2027Card.vue";

describe("TongVan2027Card", () => {
  let app, host, fetchMock;
  const cho = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };
  const okResp = (summary = "Tổng vận năm Đinh Mùi 2027 cân đối.") => ({
    ok: true,
    status: 200,
    json: async () => ({
      status: "ok",
      target_year: 2027,
      bat_tu: { year_can_chi: "Đinh Mùi", verdict_label_vi: "nhịp năm trung hòa" },
      ha_lac: { age_2027: 38, tien_thien_quai: "Quải", hau_thien_quai: "Kiền", active_stage: { quai_name_vi: "Quải", line_position: 3 } },
      mai_hoa_tet: { chanh_quai: "Dự", bien_quai: "Tấn", moving_line: 2, the_dung_summary_vi: "Thể khắc Dụng" },
      synthesis: { plain_summary_vi: summary, framing_note_vi: "Khung tham chiếu ba môn." },
    }),
  });

  beforeEach(() => {
    localStorage.clear();
    sessionStorage.clear();
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    fetchMock = vi.fn(async () => okResp());
    vi.stubGlobal("fetch", fetchMock);
  });

  afterEach(() => {
    if (app) app.unmount();
    vi.unstubAllGlobals();
  });

  it("chưa mở ngăn thì không gọi API (tải lười 100%)", async () => {
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nam" });
    app.mount(host);
    await cho();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("chưa có ngày sinh thì hiện hướng dẫn nhập, không gọi API", async () => {
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(host.querySelector('[data-test="tv27-empty"]')).not.toBeNull();
    expect(fetchMock).not.toHaveBeenCalled();
  });

  it("mở ngăn với đủ ngày sinh thì gọi API và hiển thị 3 môn, double-toggle chỉ gọi 1 lần", async () => {
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nữ" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    det.dispatchEvent(new Event("toggle"));
    await cho();
    det.open = false;
    det.dispatchEvent(new Event("toggle"));
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(fetchMock).toHaveBeenCalledTimes(1);
    const [url, opt] = fetchMock.mock.calls[0];
    expect(url).toContain("/api/cross-paradigm/tong-van-2027");
    expect(JSON.parse(opt.body)).toMatchObject({ birth_datetime_local: "1990-05-17T08:30:00", gender: "nữ" });
    expect(host.querySelector('[data-test="tv27-summary"]').textContent).toContain("Đinh Mùi 2027");
    expect(host.querySelectorAll(".tv27-card")).toHaveLength(3);
  });

  it("chuẩn hóa đúng giới tính tiếng Anh 'female' -> 'nữ'", async () => {
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "female" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).gender).toBe("nữ");
  });

  it("lỗi API hiện thông báo dễ hiểu không lộ mã/chi tiết kỹ thuật và bấm Thử lại phục hồi", async () => {
    let shouldFail = true;
    fetchMock.mockImplementation(async () =>
      shouldFail ? { ok: false, status: 500, json: async () => ({ detail: "boom" }) } : okResp("Phục hồi thành công.")
    );
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nam" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    const alertText = host.querySelector('[role="alert"]').textContent;
    expect(alertText).toContain("Thử lại");
    expect(alertText).not.toMatch(/500|boom/);
    shouldFail = false;
    host.querySelector(".tv27-retry").click();
    await cho();
    expect(host.querySelector('[data-test="tv27-summary"]').textContent).toContain("Phục hồi thành công.");
  });

  it("ADR-0040: đổi đồng hồ nơi sinh (nhoMui -> Etc/GMT-8) vô hiệu cache và gọi lại API", async () => {
    nhoMui("1970-06-15T07:00", "Etc/GMT-7");
    const sinh = ref("1970-06-15T07:00");
    app = createApp({
      components: { TongVan2027Card },
      setup: () => ({ sinh }),
      template: '<TongVan2027Card :birth-datetime-local="sinh" gender="nam" />',
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).timezone).toBe("Etc/GMT-7");
    nhoMui("1970-06-15T07:00", "Etc/GMT-8");
    await cho();
    expect(fetchMock).toHaveBeenCalledTimes(2);
    expect(JSON.parse(fetchMock.mock.calls[1][1].body).timezone).toBe("Etc/GMT-8");
  });

  it("đổi hồ sơ khi đang tải thì bỏ phản hồi cũ (guard luot)", async () => {
    let resolveCu;
    fetchMock
      .mockImplementationOnce(() => new Promise((r) => { resolveCu = r; }))
      .mockResolvedValueOnce(okResp("Bản mới nhất."));
    const sinh = ref("1990-05-17T08:30");
    app = createApp({
      components: { TongVan2027Card },
      setup: () => ({ sinh }),
      template: '<TongVan2027Card :birth-datetime-local="sinh" gender="nam" />',
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await nextTick();
    sinh.value = "1992-08-20T09:00";
    await cho();
    resolveCu(okResp("Bản cũ bị bỏ."));
    await cho();
    expect(host.querySelector('[data-test="tv27-summary"]').textContent).toBe("Bản mới nhất.");
  });

  it("truyền múi giờ nước ngoài, tỉnh sinh, kinh độ hợp lệ và vùng miền (Đợt 435)", async () => {
    app = createApp(TongVan2027Card, {
      birthDatetimeLocal: "1990-05-17T08:30",
      gender: "nam",
      timezone: "America/New_York",
      birthProvince: "TP. Hồ Chí Minh",
      birthLongitude: 106.7,
      birthMien: "nam",
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body)).toEqual({
      birth_datetime_local: "1990-05-17T08:30:00",
      gender: "nam",
      timezone: "America/New_York",
      birth_province: "TP. Hồ Chí Minh",
      birth_longitude: 106.7,
      birth_mien: "nam",
    });
  });

  it("lọc kinh độ/vùng miền không hợp lệ và không biến chuỗi rỗng thành 0° (Đợt 435)", async () => {
    app = createApp(TongVan2027Card, {
      birthDatetimeLocal: "1990-05-17T08:30",
      gender: "nam",
      timezone: "Asia/Ho_Chi_Minh",
      birthProvince: "   ",
      birthLongitude: "",
      birthMien: "trung",
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    const body = JSON.parse(fetchMock.mock.calls[0][1].body);
    expect(body).not.toHaveProperty("birth_province");
    expect(body).not.toHaveProperty("birth_longitude");
    expect(body).not.toHaveProperty("birth_mien");
  });

  it("cắt birthProvince quá 80 ký tự khớp max_length=80 phía backend (Đợt 438)", async () => {
    app = createApp(TongVan2027Card, {
      birthDatetimeLocal: "1990-05-17T08:30",
      gender: "nam",
      birthProvince: "A".repeat(120),
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    const body = JSON.parse(fetchMock.mock.calls[0][1].body);
    expect(body.birth_province).toHaveLength(80);
  });

  it("trim timezone chỉ chứa khoảng trắng về muiCua (Đợt 439)", async () => {
    nhoMui("1970-06-15T07:00", "Etc/GMT-8");
    app = createApp(TongVan2027Card, {
      birthDatetimeLocal: "1970-06-15T07:00",
      gender: "nam",
      timezone: "   ",
    });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(JSON.parse(fetchMock.mock.calls[0][1].body).timezone).toBe("Etc/GMT-8");
  });

  it("bấm 'Xuất thẻ ảnh 2027 (PNG)' gọi downloadTongVan2027CardPng và hiện thông báo rõ ràng", async () => {
    const spy = vi
      .spyOn(cardPng, "downloadTongVan2027CardPng")
      .mockResolvedValueOnce({ ok: true, method: "download", filename: "yi-tong-van-dinh-mui-2027.png" });
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nữ" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();

    const btn = host.querySelector('[data-test="tv27-export-png"]');
    expect(btn).not.toBeNull();
    expect(btn.textContent.trim()).toBe("Xuất thẻ ảnh 2027 (PNG)");
    expect(host.textContent).toContain("Vẽ 100% tại máy · Không kèm ngày sinh");

    btn.click();
    await cho();
    expect(spy).toHaveBeenCalledTimes(1);
    expect(spy.mock.calls[0][0]).toMatchObject({
      target_year: 2027,
      bat_tu: { year_can_chi: "Đinh Mùi" },
    });
    expect(host.querySelector('[data-test="tv27-export-status"]').textContent).toContain("Đã tải thẻ ảnh 2027 (PNG)");
    spy.mockRestore();
  });

  it("hiện phản hồi phù hợp khi trình duyệt chưa hỗ trợ xuất PNG", async () => {
    const spy = vi
      .spyOn(cardPng, "downloadTongVan2027CardPng")
      .mockResolvedValueOnce({ ok: false, method: "unsupported", filename: "yi-tong-van-dinh-mui-2027.png" });
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nam" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();

    host.querySelector('[data-test="tv27-export-png"]').click();
    await cho();
    expect(host.querySelector('[data-test="tv27-export-status"]').textContent).toContain("chưa hỗ trợ xuất ảnh PNG");
    spy.mockRestore();
  });
});
