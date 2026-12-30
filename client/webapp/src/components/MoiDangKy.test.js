import { afterEach, describe, expect, it } from "vitest";
import { createApp, nextTick } from "vue";
import MoiDangKy from "./MoiDangKy.vue";

describe("MoiDangKy — bản xem trước mẫu P1-04 cho khách vãng lai", () => {
  let app;
  let host;

  afterEach(() => {
    app?.unmount();
    host?.remove();
  });

  it("hiện cấu trúc xem trước mẫu cho tu-vi, bat-tu và chan-dung (không dữ liệu cá nhân)", async () => {
    const cases = [
      ["tu-vi", "Lá số Tử Vi đầy đủ", "Lá số Tử Vi 12 cung", "Cung Mệnh (mẫu)"],
      ["bat-tu", "Bát Tự và Hà Lạc", "Bát Tự Tứ Trụ & Hà Lạc", "Hai quẻ Hà Lạc"],
      ["chan-dung", "Chân dung", "Chân dung đa phái", "Điểm đồng thuận"],
    ];
    for (const [muc, ten, badge, cardTitle] of cases) {
      host = document.createElement("div");
      document.body.appendChild(host);
      app = createApp(MoiDangKy, { muc, ten, gi: "Mô tả ngắn." });
      app.mount(host);
      await nextTick();
      expect(host.querySelector(".mdk-mau")).not.toBeNull();
      expect(host.textContent).toContain(badge);
      expect(host.textContent).toContain(cardTitle);
      expect(host.textContent).toContain("không chứa dữ liệu cá nhân");
      expect(host.querySelectorAll(".mdk-the").length).toBe(3);
      app.unmount();
      host.remove();
    }
  });

  it("rút gọn bình thường khi không có muc xem trước (dùng chung NhatKyVanPanel)", async () => {
    host = document.createElement("div");
    document.body.appendChild(host);
    app = createApp(MoiDangKy, { ten: "Nhật ký của bạn", gi: "Ghi lại việc đã xảy ra." });
    app.mount(host);
    await nextTick();
    expect(host.querySelector(".mdk-mau")).toBeNull();
    expect(host.textContent).toContain("Xem lá số không cần đăng ký");
  });
});
