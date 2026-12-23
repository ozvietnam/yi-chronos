import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { useBaiDocSau } from "./useBaiDocSau.js";
import { lanViDoi } from "../stores/viXu.js";
import { phaiTuHoa } from "./useTuHoaPhai.js";

const XONG = { status: "ok", from_cache: true, phe_menh_sau: { ket_tam_an: "Bài." } };
let tra, goi;
const cho = (ms = 0) => vi.advanceTimersByTimeAsync(ms);

beforeEach(() => {
  vi.useFakeTimers();
  tra = [];
  goi = [];
  vi.stubGlobal("fetch", vi.fn(async (url, o) => {
    goi.push([o?.method || "GET", url]);
    const [ma, d] = tra.shift() ?? [200, { status: "empty" }];
    if (ma === 0) throw new TypeError("mất mạng");
    return { ok: ma < 400, status: ma, json: async () => d };
  }));
});
afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

describe("useBaiDocSau", () => {
  it("bấm viết, hỏi thăm tới khi có bài; bài vừa viết không ghi là bản đã lưu", async () => {
    const b = useBaiDocSau();
    const vi0 = lanViDoi.value;
    tra = [[200, { status: "processing", giay: 0 }], [200, { status: "processing", giay: 6 }], [200, XONG]];
    await b.viet("self");
    expect(b.dangViet.value).toBe(true);
    await cho(6000);
    expect(b.giay.value).toBe(6);
    await cho(6000);
    expect(b.dangViet.value).toBe(false);
    expect(b.bai.value.phe_menh_sau.ket_tam_an).toBe("Bài.");
    expect(b.bai.value.from_cache).toBe(false);
    expect(goi.filter((g) => g[0] === "POST")).toHaveLength(1);
    await cho(60000);
    expect(goi).toHaveLength(3);
    expect(lanViDoi.value).toBe(vi0 + 1);
    tra = [[200, XONG]];
    await b.xem("self");
    expect(lanViDoi.value).toBe(vi0 + 1);          // xem lại không trừ xu nên không phải hỏi lại ví
  });

  it("đã có bài mà viết lại không thành (thiếu xu, mất mạng) thì bài cũ vẫn còn trên màn hình", async () => {
    const b = useBaiDocSau();
    for (const hong of [[200, { status: "error", reason: "insufficient_xu", need: 99, have: 51, message: "Không đủ xu" }], [0]]) {
      tra = [[200, XONG], hong];
      await b.xem("self");
      await b.viet("self", true);
      expect(b.dangViet.value).toBe(false);
      expect(b.bai.value.phe_menh_sau.ket_tam_an).toBe("Bài.");
      expect(b.bai.value.luu_y).toBeTruthy();
      expect(b.bai.value.error).toBeUndefined();
    }
  });

  it("mở lại trang: bài đã có thì hiện ngay, bài đang viết thì chờ tiếp, không gửi POST", async () => {
    const b = useBaiDocSau();
    tra = [[200, XONG]];
    await b.xem("self");
    expect(b.bai.value.from_cache).toBe(true);
    tra = [[200, { status: "processing", giay: 90 }], [200, XONG]];
    await b.xem("self");
    expect([b.dangViet.value, b.giay.value, b.bai.value]).toEqual([true, 90, null]);
    await cho(6000);
    expect(b.bai.value.status).toBe("ok");
    expect(goi.every((g) => g[0] === "GET")).toBe(true);
  });

  it("mất mạng hay máy chủ đang thay bản mới thì hỏi tiếp, không báo hỏng", async () => {
    const b = useBaiDocSau();
    tra = [[200, { status: "processing" }], [0], [502, {}], [200, XONG]];
    await b.viet("self");
    await cho(6000);
    await cho(6000);
    expect(b.dangViet.value).toBe(true);
    expect(b.bai.value).toBe(null);
    await cho(6000);
    expect(b.bai.value.status).toBe("ok");
  });

  it("đổi người đang xem thì bài của người cũ không hiện nhầm", async () => {
    const b = useBaiDocSau();
    tra = [[200, { status: "processing" }], [200, { status: "empty" }], [200, XONG]];
    await b.viet("self");
    await b.xem("me");
    expect([b.dangViet.value, b.bai.value]).toEqual([false, null]);
    await cho(30000);
    expect(goi).toHaveLength(2);
  });

  it("thiếu xu, bài hỏng, hàng đợi hỏng: nói đúng lời máy chủ", async () => {
    const b = useBaiDocSau();
    tra = [[200, { status: "error", reason: "insufficient_xu", need: 99, have: 51, message: "Không đủ xu" }]];
    await b.viet("self");
    expect([b.bai.value.insufficientXu, b.bai.value.need, b.bai.value.have]).toEqual([true, 99, 51]);
    tra = [[503, { detail: "Máy viết bài tạm chưa sẵn sàng, chưa trừ xu." }]];
    await b.viet("self");
    expect(b.bai.value.error).toContain("chưa trừ xu");
    tra = [[200, { status: "processing" }], [200, { status: "error", message: "Bài thiếu phần. Chưa trừ xu." }]];
    await b.viet("self");
    await cho(6000);
    expect([b.dangViet.value, b.bai.value.error]).toEqual([false, "Bài thiếu phần. Chưa trừ xu."]);
  });

  it("gửi bảng Tứ Hóa đang chọn; bài đã mua ở bảng khác thì báo cho khách", async () => {
    phaiTuHoa.value = "trung_chau";
    try {
      const b = useBaiDocSau();
      tra = [[200, { status: "empty", bai_bang_khac: [{ ma: "mac_dinh", ten: "Số đông sách" }] }]];
      await b.xem("self");
      expect(goi[0][1]).toContain("person_key=self&tu_hoa_phai=trung_chau");
      expect(b.bangKhac.value).toEqual([{ ma: "mac_dinh", ten: "Số đông sách" }]);
      tra = [[200, XONG]];
      await b.xem("self");
      expect(b.bangKhac.value).toEqual([]);
    } finally { phaiTuHoa.value = "mac_dinh"; }
  });
});
