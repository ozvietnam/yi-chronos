// Dựng trang "Vũ trụ hiện tại" từ đúng thứ máy chủ trả (tệp mẫu được test máy chủ giữ cho khớp),
// để bắt tên trường gõ sai trong template: `vite build` không bắt được loại lỗi này.
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, ref } from "vue";

import mau from "./mau_luc.json";

const DIR = path.dirname(fileURLToPath(import.meta.url));

const nguoi = ref(null);
const chupLuc = vi.fn();

vi.mock("../../stores/userDataStore.js", () => ({
  get activePerson() {
    return nguoi;
  },
  persons: ref([]),
  updateMyPerson: vi.fn(),
}));
vi.mock("../../lib/api", () => ({ chupLuc: (...a) => chupLuc(...a) }));

const { default: VuTruLucNay } = await import("./VuTruLucNay.vue");

const universe = {
  luc: mau.nay.luc,
  sky: mau.nay.sky,
  yi_state: { hexagram_name: "Cấu", transformed_hexagram_name: "Tụng" },
};

async function ve(props = {}) {
  const el = document.createElement("div");
  const batTab = vi.fn();
  createApp({
    render: () =>
      h(VuTruLucNay, { universe, now: new Date("2026-12-23T14:30:00Z"), onMoTab: batTab, ...props }, {
        "khong-gian": () => h("div", { class: "gia-3d" }, "hình 3D"),
        "ban-do-sao": () => h("div", { class: "gia-ban-do" }, "bản đồ sao"),
      }),
  }).mount(el);
  for (let i = 0; i < 4; i += 1) await nextTick();
  await Promise.resolve();
  await nextTick();
  return { el, batTab, chu: () => el.textContent.replace(/\s+/g, " "), tat: (sel) => [...el.querySelectorAll(sel)] };
}

beforeEach(() => {
  nguoi.value = null;
  chupLuc.mockReset();
});

describe("VuTruLucNay", () => {
  it("chưa có dữ liệu thì chỉ báo đang đo, không vỡ", async () => {
    const w = await ve({ universe: null, loading: true });
    expect(w.chu()).toContain("Đang đo bầu trời");
    expect(w.tat("section")).toHaveLength(0);
  });

  it("mở đầu gọi tên ngày âm và nói ba điều trên trời bằng lời thường", async () => {
    const w = await ve();
    expect(w.el.querySelector("h2").textContent).toBe("Ngày rằm tháng Mười một năm Bính Ngọ");
    expect(w.chu()).toContain("Mặt trời đang ở tiết Đông chí, ngày thứ 2. Trăng tròn");
    expect(w.tat(".hom-nay > div")).toHaveLength(4);
    expect(w.tat(".qua-ty")).toHaveLength(0);
  });

  it("đủ bảy phần theo đúng mạch kể, mỗi phần có tiêu đề", async () => {
    const w = await ve();
    expect(w.tat("section h3").map((x) => x.textContent)).toEqual([
      "Ba vòng quay có thật",
      "Bốn trụ của phút này",
      "Mười hai quẻ đi theo Mặt trời",
      "Mỗi môn đọc phút này theo cách riêng",
      "Lúc bạn sinh và lúc này",
      "Hệ Mặt trời lúc này",
      "Đặt tám môn lên cùng một vòng, thấy gì?",
    ]);
  });

  it("ba vòng quay đều vẽ ra hình có lời tả cho người dùng trình đọc màn hình", async () => {
    const w = await ve();
    const ta = w.tat(".ba-vong svg[role=img]").map((x) => x.getAttribute("aria-label"));
    expect(ta).toHaveLength(3);
    expect(ta[0]).toContain("tiết Đông chí");
    expect(ta[1]).toContain("rằm âm lịch");
    expect(ta[2]).toContain("giờ Hợi");
  });

  it("bốn trụ hiện đúng can chi máy chủ tính; trụ có sách thì kèm câu và số trang, trụ ngày thì không bịa nguồn", async () => {
    const w = await ve();
    const the = w.tat(".tru");
    expect(the.map((x) => x.querySelector(".tru-chu").textContent)).toEqual(mau.nay.luc.bon_tru.map((t) => t.can_chi));
    const coSach = the.map((x) => !!x.querySelector("blockquote"));
    expect(coSach).toEqual(mau.nay.luc.bon_tru.map((t) => !!t.cau));
    expect(coSach).toEqual([true, true, false, true]);
    for (const x of the.filter((t) => t.querySelector("cite"))) expect(x.querySelector("cite").textContent).toMatch(/trang \d+/);
  });

  it("mười hai quẻ xếp từ tháng Mười một; tháng này được đánh dấu và hiện câu sách của nó", async () => {
    const w = await ve();
    const cot = w.tat(".que-cot");
    expect(cot.map((x) => x.querySelector("b").textContent)).toEqual(
      ["Phục", "Lâm", "Thái", "Đại Tráng", "Quải", "Kiền", "Cấu", "Độn", "Bĩ", "Quán", "Bác", "Khôn"],
    );
    expect(cot.filter((x) => x.classList.contains("thang-nay")).map((x) => x.querySelector("b").textContent)).toEqual(["Phục"]);
    expect(w.el.querySelector(".que-loi blockquote").textContent).toBe(mau.nay.luc.mat_troi.que_thang.cau);
    expect(w.el.querySelector(".que-loi cite").textContent).toContain("trang 419");
  });

  it("bấm một tháng khác thì đọc được câu sách của tháng ấy", async () => {
    const w = await ve();
    w.tat(".que-cot")[6].click(); // Cấu, tháng Năm
    await nextTick();
    const cau = mau.nay.luc.muoi_hai_que.find((q) => q.thang_am === 5);
    expect(w.el.querySelector(".que-loi blockquote").textContent).toBe(cau.cau);
    expect(w.el.querySelector(".que-loi").textContent).toContain("quẻ Cấu");
    expect(w.tat(".que-do")).toHaveLength(0); // số đo hôm nay chỉ đi với tháng này
  });

  it("phần Mai Hoa viết phép tính ra, kèm lời dặn không có việc thì không xem", async () => {
    const w = await ve();
    expect(w.tat(".mh-buoc li")).toHaveLength(3);
    expect(w.chu()).toContain("năm Ngọ 7 + tháng 11 + ngày 15 = 33");
    expect(w.chu()).toContain("Ra quẻ Cấu, biến sang Tụng");
    expect(w.chu()).toContain("Bất động bất chiêm");
  });

  it("nút của từng môn mở đúng trang môn ấy", async () => {
    const w = await ve();
    for (const nut of w.tat(".mon button")) nut.click();
    expect(w.batTab.mock.calls.map((c) => c[0])).toEqual(["bat-tu", "tu-vi", "maihoa", "western"]);
  });

  it("mục chiêm nghiệm: bấm nút 3D thì báo các vành cần bật và cuộn tới cảnh 3D", async () => {
    const xem = vi.fn();
    const cuon = vi.fn();
    const w = await ve({ onXemVanh: xem });
    w.el.querySelector(".khong-gian").scrollIntoView = cuon;
    w.tat(".xem")[2].click();
    expect(xem).toHaveBeenCalledWith(["kinh_dich", "hoang_cuc"]);
    expect(cuon).toHaveBeenCalledOnce();
  });

  it("khách chưa nhập ngày sinh: mời nhập, không gọi máy chủ", async () => {
    const w = await ve();
    expect(w.chu()).toContain("Nhập ngày giờ sinh để đặt bức ảnh lúc bạn chào đời bên cạnh");
    expect(chupLuc).not.toHaveBeenCalled();
    w.el.querySelector(".chua-co button").click();
    expect(w.batTab).toHaveBeenCalledWith("trang-chu");
  });

  it("có ngày sinh: đặt hai bức ảnh cạnh nhau và chỉ nêu điều đo được", async () => {
    nguoi.value = { person_key: "p1", name: "Mai", birth_datetime_local: "1990-05-17T08:30", timezone: "Asia/Ho_Chi_Minh" };
    chupLuc.mockResolvedValue(mau.sinh);
    const w = await ve();
    expect(chupLuc).toHaveBeenCalledWith({ at: "1990-05-17T08:30", timezone: "Asia/Ho_Chi_Minh" });
    expect(w.tat(".ss-hang")).toHaveLength(7);
    expect(w.chu()).toContain("lúc Mai sinh (17/05/1990, 08:30)");
    expect(w.chu()).toContain("tiết Lập hạ");
    expect(w.chu()).toContain("năm nay Mai 37 tuổi");
    expect(w.chu()).toContain("dân gian gọi là năm tuổi");
    expect(w.chu()).toContain("Đây là điều đo được, chưa phải lời luận");
  });

  it("đổi người giữa chừng thì bỏ câu trả lời về trễ của người trước", async () => {
    let traLoiCu;
    chupLuc.mockImplementationOnce(() => new Promise((xong) => { traLoiCu = xong; }));
    nguoi.value = { person_key: "cu", name: "Người cũ", birth_datetime_local: "1975-01-01T00:30" };
    const w = await ve();
    chupLuc.mockResolvedValue(mau.sinh);
    nguoi.value = { person_key: "moi", name: "Mai", birth_datetime_local: "1990-05-17T08:30" };
    for (let i = 0; i < 4; i += 1) await nextTick();
    const nham = structuredClone(mau.sinh);
    nham.luc.luc.dia_phuong = "1975-01-01T00:30:00+07:00";
    traLoiCu(nham);
    for (let i = 0; i < 4; i += 1) await nextTick();
    expect(w.chu()).toContain("lúc Mai sinh (17/05/1990, 08:30)");
    expect(w.chu()).not.toContain("01/01/1975");
  });

  it("máy chủ lỗi thì báo bằng lời thường, không hiện mã lỗi", async () => {
    nguoi.value = { person_key: "p1", name: "Mai", birth_datetime_local: "1990-05-17T08:30" };
    chupLuc.mockRejectedValue(new Error("HTTP 500"));
    const w = await ve();
    expect(w.chu()).toContain("Chưa tính được bầu trời lúc sinh");
    expect(w.chu()).not.toContain("HTTP");
  });

  it("không có số đo từ trường thì bỏ hẳn ô từ trường, không điền số giả", async () => {
    const w = await ve({ universe: { ...universe, luc: { ...mau.nay.luc, tu_truong: null } } });
    expect(w.tat(".hom-nay > div")).toHaveLength(3);
    expect(w.chu()).not.toContain("Kp");
  });

  it("sau 23 giờ nói rõ tờ lịch treo tường còn ghi ngày cũ", async () => {
    const luc = structuredClone(mau.nay.luc);
    luc.luc.qua_gio_ty = { ngay_am_tren_lich: 15, thang_am_tren_lich: 11 };
    luc.mat_trang.ngay_am = 16;
    const w = await ve({ universe: { ...universe, luc } });
    expect(w.el.querySelector(".qua-ty").textContent.replace(/\s+/g, " ")).toContain("Tờ lịch treo tường vẫn ghi ngày rằm tháng Mười một");
  });

  it("danh sách hành tinh gọi tên tiếng Việt, đủ mười thiên thể, ghi rõ hành tinh đang đi lùi", async () => {
    const w = await ve();
    const dong = w.tat(".hanh-tinh li");
    expect(dong).toHaveLength(10);
    expect(dong[0].textContent).toContain("Mặt trời");
    expect(dong.filter((x) => x.querySelector("small")).length).toBe(mau.nay.sky.bodies.filter((b) => b.is_retrograde).length);
    expect(w.tat(".gia-3d")).toHaveLength(1);
    expect(w.tat("details.ban-do-sao .gia-ban-do")).toHaveLength(1);
  });

  it("Ca 410: 0 rule CSS hay nhãn JS nhanLaSo dưới 12px / 0.75rem trong UniverseCore.vue", () => {
    const src = fs.readFileSync(path.resolve(DIR, "../UniverseCore.vue"), "utf8");
    const styleIdx = src.indexOf("<style");
    const style = styleIdx >= 0 ? src.slice(styleIdx) : "";
    const hits = [];
    for (const m of style.matchAll(/font-size\s*:\s*([^;}]+)/gi)) {
      const raw = m[1].replace(/\s*!important\s*/gi, "").trim();
      const plain = raw.match(/^([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)$/i);
      const scaled = raw.match(/^calc\(\s*([0-9]*\.?[0-9]+)\s*(px|rem|em|pt)\s*\*\s*var\([^)]+\)\s*\)$/i);
      const mm = plain || scaled;
      if (!mm) continue;
      const unit = mm[2].toLowerCase();
      const val = Number(mm[1]);
      const basePx = unit === "px" ? val : unit === "pt" ? val * (4 / 3) : val * 16;
      const effPx = scaled ? basePx * 0.9 : basePx;
      if (effPx < 12) hits.push(raw);
    }
    expect(hits).toEqual([]);
    // Kiểm thật đối số thứ 3 (cỡ chữ) của mọi lời gọi nhanLaSo(...) — kể cả ternary (? a : b), Math.max(a, ...), và lời gọi 3 đối số.
    const badCalls = [];
    const callRe = /nhanLaSo\s*\(/g;
    for (let cm; (cm = callRe.exec(src)) !== null; ) {
      const start = cm.index + cm[0].length;
      if (/function\s+$/.test(src.slice(Math.max(0, cm.index - 12), cm.index))) continue;
      let depth = 1;
      let i = start;
      let cur = "";
      const args = [];
      for (; i < src.length && depth > 0; i++) {
        const ch = src[i];
        if (ch === "(" || ch === "[" || ch === "{") depth++;
        else if (ch === ")" || ch === "]" || ch === "}") {
          depth--;
          if (depth === 0) { args.push(cur.trim()); break; }
        }
        if (ch === "," && depth === 1) { args.push(cur.trim()); cur = ""; }
        else cur += ch;
      }
      if (args.length < 3) continue;
      const sizeArg = args[2];
      const maxMatch = sizeArg.match(/Math\.max\(\s*([0-9]*\.?[0-9]+)/);
      if (maxMatch) {
        if (Number(maxMatch[1]) < 12) badCalls.push(sizeArg);
      } else {
        for (const nm of sizeArg.matchAll(/(?:^|[?:,])\s*([0-9]*\.?[0-9]+)\s*(?=$|[:,)])/g)) {
          if (Number(nm[1]) < 12) badCalls.push(sizeArg);
        }
      }
    }
    expect(badCalls).toEqual([]);
    expect(style).toMatch(/\.view-controls button\s*\{[^}]*min-height:\s*44px\s*;/);
    expect(style).toMatch(/\.hang-nut button\s*\{[^}]*min-height:\s*44px\s*;/);
  });
});
