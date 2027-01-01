import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import TongVan2027Card from "./TongVan2027Card.vue";

describe("TongVan2027Card", () => {
  let app, host, fetchMock;
  const cho = async () => {
    for (let i = 0; i < 6; i += 1) {
      await new Promise((r) => setTimeout(r, 0));
      await nextTick();
    }
  };

  beforeEach(() => {
    document.body.innerHTML = "";
    host = document.createElement("div");
    document.body.appendChild(host);
    fetchMock = vi.fn(async () => ({
      ok: true,
      status: 200,
      json: async () => ({
        status: "ok",
        target_year: 2027,
        bat_tu: { year_can_chi: "Đinh Mùi", verdict_label_vi: "nhịp năm trung hòa" },
        ha_lac: { age_2027: 38, tien_thien_quai: "Quải", hau_thien_quai: "Kiền", active_stage: { quai_name_vi: "Quải", line_position: 3 } },
        mai_hoa_tet: { chanh_quai: "Dự", bien_quai: "Tấn", moving_line: 2, the_dung_summary_vi: "Thể khắc Dụng" },
        synthesis: { plain_summary_vi: "Tổng vận năm Đinh Mùi 2027 cân đối.", framing_note_vi: "Khung tham chiếu ba môn." },
      }),
    }));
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

  it("mở ngăn với đủ ngày sinh thì gọi API và hiển thị 3 môn", async () => {
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nữ" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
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

  it("lỗi API hiện thông báo dễ hiểu và nút Thử lại", async () => {
    fetchMock.mockResolvedValue({ ok: false, status: 500, json: async () => ({ detail: "boom" }) });
    app = createApp(TongVan2027Card, { birthDatetimeLocal: "1990-05-17T08:30", gender: "nam" });
    app.mount(host);
    const det = host.querySelector('[data-test="tong-van-2027"]');
    det.open = true;
    det.dispatchEvent(new Event("toggle"));
    await cho();
    expect(host.querySelector('[role="alert"]').textContent).toContain("Thử lại");
  });
});
