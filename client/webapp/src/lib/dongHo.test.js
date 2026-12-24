import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";
import fs from "node:fs";
import path from "node:path";

const cho = async () => { for (let i = 0; i < 6; i++) { await new Promise((r) => setTimeout(r)); await nextTick(); } };
const HAI_MIEN = [{ nhan: "Miền Nam, từ vĩ tuyến 17 trở vào", timezone: "Etc/GMT-8" }, { nhan: "Miền Bắc, từ vĩ tuyến 17 trở ra", timezone: "Etc/GMT-7" }];

// Trả lời như máy chủ thật (tests/test_gio_sinh_doi_gio_api.py giữ cho hai bên khớp)
function mayChu(url) {
  const q = new URL(url, "http://x").searchParams;
  const luc = q.get("luc"), mui = q.get("timezone"), nguon = ["«Tử Vi Hàm Số», Nguyễn Phát Lộc, tr. 8–9"];
  const lui = (n) => { const d = new Date(`${luc}:00Z`); d.setUTCHours(d.getUTCHours() - n); return d.toISOString().slice(0, 16); };
  if (luc.startsWith("1944")) return { tru: 1, can_hoi: false, lua_chon: [], ly_do: "Cả Đông Dương vặn đồng hồ.", khac: [], lap_la: lui(1), nguon };
  const tru = mui === "Etc/GMT-8" ? 1 : 0;
  return { tru, can_hoi: !mui.startsWith("Etc/"), lua_chon: HAI_MIEN, ly_do: "Miền Nam vặn đồng hồ.", khac: [], lap_la: lui(tru), nguon };
}

describe("đồng hồ nơi sinh 1943–1975", () => {
  let host, app, M, H, goi;
  beforeEach(async () => {
    vi.resetModules();
    localStorage.clear();
    goi = [];
    vi.stubGlobal("fetch", vi.fn(async (u) => { goi.push(String(u)); return { ok: true, status: 200, json: async () => mayChu(String(u)) }; }));
    M = await import("./dongHo.js");
    H = await import("../stores/profileStore.js");
    host = document.createElement("div"); document.body.appendChild(host);
  });
  afterEach(() => { app?.unmount(); app = null; host.remove(); vi.unstubAllGlobals(); });
  const dung = async (sinh, thuoc = {}) => {
    const C = (await import("../components/GioDongHo.vue")).default;
    app = createApp({ render: () => h(C, { sinh: sinh.value, ...thuoc }) }); app.mount(host); await cho();
  };

  it("sinh ngoài quãng ấy: không hỏi, không gọi máy chủ, lời gọi giữ nguyên", async () => {
    await dung(ref("1988-06-05T23:30"));
    expect(host.textContent).toBe(""); expect(goi.filter((u) => u.includes("doi-gio"))).toEqual([]);
    const than = { birth_datetime_local: "1988-06-05T23:30", gender: "nam" };
    expect(M.kemMui(than)).toBe(than);
  });

  it("hai miền khác nhau: hỏi, nói rõ đang tạm theo giờ trên giấy; trả lời thì báo giờ lập lá và ghi vào hồ sơ", async () => {
    const p = H.addPerson({ name: "A", role: "self", gender: "nam", birth_datetime_local: "1970-06-15T00:30" }); H.setActivePerson(p.id);
    await dung(ref("1970-06-15T00:30"));
    expect(host.textContent).toContain("Chưa chọn thì lá số tạm lập theo đúng giờ trên giấy.");
    host.querySelector('input[value="Etc/GMT-8"]').click(); await cho();
    expect(H.persons.value[0].timezone).toBe("Etc/GMT-8");
    expect(host.textContent).toContain("Lúc ấy đồng hồ chạy sớm 1 giờ. Giấy ghi 0 giờ 30 thì lá số lập theo 23 giờ 30 ngày 14/6/1970.");
    expect(host.querySelector("fieldset")).toBe(null);
    expect(M.kemMui({ birth1: "1970-06-15T00:30:00", birth2: "1990-01-01T07:00" })).toEqual({ birth1: "1970-06-15T00:30:00", birth2: "1990-01-01T07:00", timezone1: "Etc/GMT-8" });
    // sửa sang ngày sinh khác: câu trả lời cũ hết hiệu lực
    H.updatePerson(p.id, { birth_datetime_local: "1971-06-15T00:30" });
    expect(H.persons.value[0].timezone).toBe("Asia/Ho_Chi_Minh"); expect(M.muiCua("1971-06-15T00:30")).toBe("Asia/Ho_Chi_Minh");
  });

  it("đang ở ô nhập thì chỉ nhớ, chưa đụng tới hồ sơ", async () => {
    const p = H.addPerson({ name: "A", role: "self", gender: "nam", birth_datetime_local: "1970-06-15T07:30" }); H.setActivePerson(p.id);
    await dung(ref("1970-06-15T07:30"), { chiNho: true });
    host.querySelector('input[value="Etc/GMT-8"]').click(); await cho();
    expect(H.persons.value[0].timezone).toBe("Asia/Ho_Chi_Minh");
    expect(M.muiDeLuu("1970-06-15T07:30", "Asia/Ho_Chi_Minh")).toBe("Etc/GMT-8");
    expect(M.muiDeLuu("1970-06-15T07:30", "Asia/Tokyo")).toBe("Asia/Tokyo");
    expect(host.querySelectorAll("input[type=radio]")).toHaveLength(2);
    // hồ sơ đã nói miền Bắc mà trong ô nhập vừa chọn miền Nam rồi bỏ: lá số vẫn theo hồ sơ
    H.updatePerson(p.id, { timezone: "Etc/GMT-7" });
    expect(M.muiCua("1970-06-15T07:30")).toBe("Etc/GMT-7"); expect(M.muiDangNhap("1970-06-15T07:30")).toBe("Etc/GMT-8");
  });

  it("cả nước cùng sớm một giờ: không hỏi, chỉ báo giờ lập lá", async () => {
    await dung(ref("1944-06-15T07:30"));
    expect(host.querySelector("fieldset")).toBe(null);
    expect(host.textContent).toContain("Giấy ghi 7 giờ 30 thì lá số lập theo 6 giờ 30.");
    expect((await M.lucSinhThat("1944-06-15T07:30")).toISOString()).toBe("1944-06-14T23:30:00.000Z");
  });

  it("máy chủ hỏng: nói cho khách biết, không im lặng", async () => {
    vi.stubGlobal("fetch", vi.fn(async () => ({ ok: false, status: 500, json: async () => ({}) })));
    await dung(ref("1970-06-15T07:30"));
    expect(host.querySelector("[role=alert]").textContent).toContain("Chưa tra được đồng hồ năm ấy");
  });
});

describe("quét mã: chỗ nào gửi ngày sinh cũng phải gửi kèm đồng hồ nơi sinh", () => {
  const goc = path.resolve(__dirname, "..");
  const tep = (d) => fs.readdirSync(d, { withFileTypes: true }).flatMap((f) => (f.isDirectory() ? tep(path.join(d, f.name)) : /\.(vue|js)$/.test(f.name) && !/\.test\.js$/.test(f.name) ? [path.join(d, f.name)] : []));
  it("mỗi tệp có fetch và có ngày sinh trong thân lời gọi đều dùng lib/dongHo.js hoặc múi giờ của hồ sơ", () => {
    const sai = tep(goc).filter((f) => {
      const s = fs.readFileSync(f, "utf8");
      return /fetch\(/.test(s) && /\b(birth_datetime_local|birth_iso|birth_solar|birth1|person_a_birth|birth_con):/.test(s)
        && !/dongHo\.js/.test(s) && !/\.timezone\b/.test(s);
    }).map((f) => path.relative(goc, f));
    expect(sai).toEqual([]);
  });
});
