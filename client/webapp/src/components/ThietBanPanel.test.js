import { afterEach, beforeEach, expect, it, vi } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";

let app, host, calls;
const tra = (data, ok = true, status = 200) => Promise.resolve({ ok, status, json: () => Promise.resolve(data) });

beforeEach(() => {
  vi.resetModules();
  calls = [];
  vi.stubGlobal("fetch", vi.fn((url, opts) => {
    calls.push([String(url), opts?.body ? JSON.parse(opts.body) : null]);
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1970-06-15T07:30" });
    }
    if (String(url) === "/api/thiet-ban/stats") {
      return tra({ total: 12009, seq_range: [991, 13000] });
    }
    if (String(url) === "/api/thiet-ban/kao-khac") {
      return tra({
        nam_tru: "Giáp Tý",
        que: "Thủy Địa Tỷ",
        ket_qua: "khớp",
        sinh_tieu_du_doan: "蛇 (Rắn)",
        nguon_phu_mau: "hien",
        adr_0002_note: "Lưu ý học thuật: sơ khắc chưa dò ±khắc.",
      });
    }
    if (String(url).startsWith("/api/thiet-ban/verse/")) {
      return tra({ verse: { seq_no: 2472, volume: "子集", zh: "示例条文", vi: "Điều mẫu", do_tin: "đã đối chiếu ảnh sách" } });
    }
    return tra({ status: "ok", ban_menh: { so: 2472 } });
  }));
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  vi.unstubAllGlobals();
});

const cho = async () => { for (let i = 0; i < 6; i += 1) { await new Promise((r) => setTimeout(r, 0)); await nextTick(); } };

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: ThietBanPanel } = await import("./ThietBanPanel.vue");
  app = createApp(ThietBanPanel);
  app.mount(host);
  await cho();
}

it("hiển thị tổng quan bản chính và khung 96/120 Khảo Khắc, dùng token giao diện tối và không tím AI", async () => {
  await mountPanel();
  expect(host.textContent).toContain("12009 (bản chính)");
  expect(host.textContent).toContain("96 / 120 khắc");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  const src = fs.readFileSync(path.resolve(__dirname, "ThietBanPanel.vue"), "utf8");
  expect(src).toContain("muiDangNhap");
  expect(src).not.toMatch(/#fbf8f1|#fffdf8|#f5efe2|#efe7d6|--read-ink|--read-card-bg/);
});

it("không bịa 18.767 ở thẻ thống kê khi DB chưa nạp", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/thiet-ban/stats") return tra({}, false, 404);
    if (String(url) === "/api/tam-thuc-thiet-ban/thiet-ban/overview") {
      return tra({ corpus: { ready: false, tong_dieu_van: 0 } });
    }
    return tra({});
  }));
  await mountPanel();
  const statVal = host.querySelector(".tb-stat-val")?.textContent?.trim();
  expect(statVal).toBe("—");
  const src = fs.readFileSync(path.resolve(__dirname, "ThietBanPanel.vue"), "utf8");
  expect(src).not.toMatch(/db_present|table_present|chi_tiet_corpus/);
});

it("hiển thị tổng kho khi fallback overview báo ready=true", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url) === "/api/thiet-ban/stats") return tra({}, false, 404);
    if (String(url) === "/api/tam-thuc-thiet-ban/thiet-ban/overview") {
      return tra({ corpus: { ready: true, tong_dieu_van: 18767 } });
    }
    return tra({});
  }));
  await mountPanel();
  expect(host.querySelector(".tb-stat-val")?.textContent?.trim()).toBe("18767");
});

it("chuyển sang Khảo Khắc và gửi đúng sinh tiêu cha mẹ kèm đồng hồ nơi sinh", async () => {
  await mountPanel();
  const { nhoMui } = await import("../lib/dongHo.js");
  nhoMui("1970-06-15T07:30", "Etc/GMT-8");
  const tabs = host.querySelectorAll(".tb-tabs button");
  tabs[1].click();
  await cho();
  const birth = host.querySelector(".tb-input-birth");
  birth.value = "1970-06-15T07:30";
  birth.dispatchEvent(new Event("input"));
  await cho();
  const cha = host.querySelector(".tb-select-cha");
  cha.value = "Tỵ";
  cha.dispatchEvent(new Event("change"));
  await cho();
  host.querySelector(".tb-run-btn").click();
  await cho();
  const kkCall = calls.find(([u]) => u === "/api/thiet-ban/kao-khac");
  expect(kkCall?.[1]?.cha_chi).toBe("Tỵ");
  expect(kkCall?.[1]?.timezone).toBe("Etc/GMT-8");
  expect(host.textContent).toContain("Thủy Địa Tỷ");
});

it("tra cứu điều văn theo số và kiểm biên số lỗi", async () => {
  await mountPanel();
  host.querySelectorAll(".tb-tabs button")[3].click();
  await cho();
  const inp = host.querySelector(".tb-input-seq");
  inp.value = "99999";
  inp.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tb-lookup-btn").click();
  await cho();
  expect(host.querySelector(".tb-error")?.textContent).toContain("1–13.000");

  inp.value = "2472";
  inp.dispatchEvent(new Event("input"));
  await cho();
  host.querySelector(".tb-lookup-btn").click();
  await cho();
  expect(host.textContent).toContain("Điều số 2472");
  expect(host.textContent).toContain("Điều mẫu");
  expect(host.textContent).toContain("示例条文");
});

it("hiển thị Bản Mệnh dạng thẻ tiếng Việt (không đổ JSON thô trực tiếp)", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1988-06-05T23:30" });
    }
    if (String(url) === "/api/thiet-ban/stats") return tra({ total: 12009 });
    if (String(url) === "/api/thiet-ban/lap-so") {
      return tra({
        ban_menh: {
          tien_thien_menh_so: 1234,
          ngu_am: "Cung",
          ban_menh_so: 2472,
          ban_menh_dieu_van: { muc: [{ muc: "Bản mệnh", so: 2472, vi: "Tính cách sáng suốt.", dieu_van: "聰明。" }] },
        },
      });
    }
    return tra({});
  }));
  await mountPanel();
  host.querySelector(".tb-run-btn").click();
  await cho();
  expect(host.querySelector(".tb-bm-meta")?.textContent).toContain("2472");
  expect(host.querySelector(".tb-dv-vi")?.textContent).toBe("Tính cách sáng suốt.");
  expect(host.querySelector(".tb-raw-toggle")?.hasAttribute("open")).toBe(false);
});

it("xử lý sạch ban_menh_dieu_van=null, thẻ Cha/Mẹ Khảo Khắc và Bát Quái Gia Tắc", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1988-06-05T23:30" });
    }
    if (String(url) === "/api/thiet-ban/stats") return tra({ total: 12009 });
    if (String(url) === "/api/thiet-ban/lap-so") {
      return tra({ ban_menh: { ban_menh_so: null, ban_menh_dieu_van: null, ghi_chu: "Chưa đủ mật số." } });
    }
    if (String(url) === "/api/thiet-ban/kao-khac") {
      return tra({
        nam_tru: "Mậu Thìn", que: "Khôn", ket_qua: "khớp",
        cha: { vi: "Cha sinh năm Tý mới hợp.", dieu_van_chuan: "父命鼠年生方合。", mat_so: 9003 },
        me: { vi: "Mẹ sinh năm Tý mới hợp.", dieu_van_chuan: "母命鼠年生方合。", mat_so: 9004 },
      });
    }
    if (String(url) === "/api/thiet-ban/bat-quai-gia-tac") {
      return tra({ quai: [{ tru: "Năm", que: "Càn", so: 1111, vi: "Điều gia tắc.", dieu_van: "原文。" }] });
    }
    return tra({});
  }));
  await mountPanel();
  host.querySelector(".tb-run-btn").click();
  await cho();
  expect(host.textContent).toContain("Chưa đủ mật số.");
  expect(host.querySelectorAll(".tb-chip").length).toBe(0);

  host.querySelectorAll(".tb-tabs button")[1].click();
  await cho();
  host.querySelector(".tb-run-btn").click();
  await cho();
  expect(host.textContent).toContain("Cha sinh năm Tý mới hợp.");
  expect(host.textContent).toContain("#9003");

  host.querySelectorAll(".tb-tabs button")[2].click();
  await cho();
  host.querySelector(".tb-run-btn").click();
  await cho();
  expect(host.textContent).toContain("Điều gia tắc.");
  expect(host.querySelector(".tb-raw-toggle")?.hasAttribute("open")).toBe(false);
});

it("đồng bộ ngày giờ sinh từ activeBirthDatetime, Việt hóa huy hiệu và chú âm Hán-Việt đủ bảng Thiết Bản", async () => {
  const { ref } = await import("vue");
  const mockBirth = ref("1988-06-05T23:30:00");
  const mockPerson = ref({ person_key: "p1", name: "Hồ sơ mẫu", gender: "nữ", birth_datetime_local: "1988-06-05T23:30:00" });
  vi.doMock("../stores/userDataStore.js", async (importOriginal) => {
    const actual = await importOriginal();
    return {
      ...actual,
      activeBirthDatetime: mockBirth,
      activePerson: mockPerson,
    };
  });
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1988-06-05T23:30" });
    }
    if (String(url) === "/api/thiet-ban/stats") return tra({ total: 12009 });
    if (String(url) === "/api/thiet-ban/lap-so") {
      return tra({
        ban_menh: {
          tien_thien_menh_so: 6,
          ngu_am: "徵",
          ban_menh_so: 2472,
          thap_nhi_tich_quai: "姤",
          khao_khac: "初刻",
        },
      });
    }
    return tra({});
  }));

  await mountPanel();
  expect(host.querySelector(".tb-badge")?.textContent?.trim()).toBe("Cổ thư phạm vi công cộng · Đọc cấu trúc");
  expect(host.textContent).not.toContain("PUBLIC-DOMAIN");
  expect(host.textContent).not.toMatch(/MinerU|qwen2\.5-VL/i);
  expect(host.querySelector(".tb-input-birth")?.value).toBe("1988-06-05T23:30");
  expect(host.querySelector(".tb-select-gender")?.value).toBe("nữ");

  host.querySelector(".tb-run-btn").click();
  await cho();
  const metaText = host.querySelector(".tb-bm-meta")?.textContent || "";
  expect(metaText).toContain("Chủy (徵)");
  expect(metaText).toContain("Cấu (姤)");
  expect(metaText).toContain("Sơ khắc (初刻)");

  // Đổi sang hồ sơ khác → tự cập nhật ô ngày sinh và giới tính
  mockBirth.value = "1992-11-12T06:15";
  mockPerson.value = { person_key: "p2", name: "Hồ sơ hai", gender: "nam", birth_datetime_local: "1992-11-12T06:15" };
  await cho();
  expect(host.querySelector(".tb-input-birth")?.value).toBe("1992-11-12T06:15");
  expect(host.querySelector(".tb-select-gender")?.value).toBe("nam");

  // Kiểm phủ đủ bảng 5 Ngũ âm, 12 Tích quái và 2 Khảo khắc chính trong mã nguồn
  const src = fs.readFileSync(path.resolve(__dirname, "ThietBanPanel.vue"), "utf8");
  for (const ch of ["宫", "商", "角", "徵", "羽", "复", "临", "泰", "大壮", "夬", "乾", "姤", "遁", "否", "观", "剥", "坤", "初刻", "正刻"]) {
    expect(src).toContain(`"${ch}"`);
  }
  vi.doUnmock("../stores/userDataStore.js");
});

it("Ca 304d: hiển thị nhãn Việt cho nguon_phu_mau và ghi chú chờ dịch khi thiếu vi", async () => {
  vi.stubGlobal("fetch", vi.fn((url) => {
    if (String(url).startsWith("/api/gio-sinh/doi-gio")) {
      return tra({ tru: 0, can_hoi: false, lua_chon: [], khac: [], lap_la: "1988-06-05T23:30" });
    }
    if (String(url) === "/api/thiet-ban/stats") return tra({ total: 12009 });
    if (String(url) === "/api/thiet-ban/kao-khac") {
      return tra({
        nam_tru: "Mậu Thìn",
        que: "Thiên Thủy Tụng",
        ket_qua: "khớp",
        sinh_tieu_du_doan: "龙 (Rồng)",
        nguon_phu_mau: "hien",
        adr_0002_note: "Lưu ý học thuật: ở sơ khắc chưa dò ±khắc.",
      });
    }
    if (String(url) === "/api/thiet-ban/bat-quai-gia-tac") {
      return tra({
        quai: [{ tru: "năm", que: "Tiết", so: 1353, dieu_van: "深谋远虑，多作敢为。", vi: null }],
      });
    }
    return tra({});
  }));

  await mountPanel();
  const tabs = Array.from(host.querySelectorAll("button"));
  tabs.find((b) => b.textContent.includes("Khảo Khắc"))?.click();
  await cho();
  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  expect(host.textContent).toContain("(chính văn)");
  expect(host.textContent).not.toContain("(hien)");
  expect(host.textContent).not.toContain("ADR-0002");

  const tabs2 = Array.from(host.querySelectorAll("button"));
  tabs2.find((b) => b.textContent.includes("Bát Quái Gia Tắc"))?.click();
  await cho();
  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  expect(host.textContent).toContain("Bản dịch tiếng Việt đang chờ đối chiếu");
  const pdfLink = host.querySelector('a[href="/api/library/restored-books/thiet-ban-ky-mon-thuc-chung-tong-hop/export-pdf"]');
  expect(pdfLink?.textContent).toContain("Thiết Bản & Kỳ Môn Thực Chứng v1.0");
  expect(pdfLink?.getAttribute("target")).toBe("_blank");
  expect(pdfLink?.getAttribute("rel")).toBe("noopener noreferrer");
});

it("hiển thị lưu ý tỷ lệ nền thực chứng cho Lập Số và Khảo Khắc 60 Hoa Giáp", async () => {
  await mountPanel();
  const lapSoNote = host.querySelector('[data-test="thiet-ban-lap-so-base-rate"]');
  expect(lapSoNote).toBeTruthy();
  expect(lapSoNote.textContent).toContain("750");
  expect(lapSoNote.textContent).toContain("1.500");
  expect(lapSoNote.textContent).toContain("88,89%");
  expect(lapSoNote.textContent).toContain("11,11%");

  host.querySelectorAll(".tb-tabs button")[1].click();
  await cho();
  const kkNote = host.querySelector('[data-test="thiet-ban-kao-khac-base-rate"]');
  expect(kkNote).toBeTruthy();
  expect(kkNote.textContent).toContain("27/64");
  expect(kkNote.textContent).toContain("42,19%");
  expect(kkNote.textContent).toContain("50,00%");
  expect(kkNote.textContent).toContain("15,97%");
  expect(kkNote.textContent).toContain("6,25%");
});

it("sao chép tóm tắt Bản Mệnh Thiết Bản không kèm ngày/giờ sinh cá nhân và có aria-live", async () => {
  const origClip = navigator.clipboard;
  const copied = [];
  try {
    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async (t) => { copied.push(t); }) },
    });
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url) === "/api/thiet-ban/lap-so") {
        return tra({
          ban_menh: {
            tien_thien_menh_so: 1234,
            ngu_am: "宫",
            ban_menh_so: 5678,
            thap_nhi_tich_quai: "復",
            khao_khac: "正一刻",
          },
        });
      }
      return tra({});
    }));

    await mountPanel();
    host.querySelector("button.tb-run-btn")?.click();
    await cho();

    const btn = host.querySelector('[data-test="tb-copy-btn"]');
    expect(btn).toBeTruthy();
    btn.click();
    await cho();

    expect(copied.length).toBe(1);
    expect(copied[0]).toContain("Tiên thiên: 1234");
    expect(copied[0]).toContain("Bản mệnh số: 5678");
    expect(copied[0]).toContain("kinhdich.online");
    expect(copied[0]).not.toMatch(/\d{4}-\d{2}-\d{2}|birth|person_key|Asia\/Ho_Chi_Minh|gender/i);

    const status = host.querySelector('[data-test="tb-copy-status"]');
    expect(status?.getAttribute("role")).toBe("status");
    expect(status?.getAttribute("aria-live")).toBe("polite");

    host.querySelectorAll(".tb-tabs button")[1].click();
    await cho();
    expect(host.querySelector('[data-test="tb-copy-status"]')).toBeNull();
  } finally {
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
  }
});

it("ẩn nút sao chép khi ban_menh rỗng và báo lỗi thân thiện khi từ chối clipboard", async () => {
  const origClip = navigator.clipboard;
  try {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url) === "/api/thiet-ban/lap-so") return tra({ ban_menh: {} });
      return tra({});
    }));
    await mountPanel();
    host.querySelector("button.tb-run-btn")?.click();
    await cho();
    expect(host.querySelector('[data-test="tb-copy-btn"]')).toBeNull();

    Object.defineProperty(navigator, "clipboard", {
      configurable: true,
      value: { writeText: vi.fn(async () => { throw new Error("denied"); }) },
    });
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url) === "/api/thiet-ban/lap-so") return tra({ ban_menh: { ban_menh_so: 5678 } });
      return tra({});
    }));
    host.querySelector("button.tb-run-btn")?.click();
    await cho();
    host.querySelector('[data-test="tb-copy-btn"]').click();
    await cho();
    expect(host.querySelector('[data-test="tb-copy-status"]')?.textContent).toContain("chưa cho phép sao chép");
  } finally {
    Object.defineProperty(navigator, "clipboard", { configurable: true, value: origClip });
  }
});

it("gập lưu ý tỷ lệ nền vào <details> đóng sẵn và ẩn mục điều văn rỗng #2180 (YICHRONOS-344-P2-03/P3-01)", async () => {
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url) === "/api/thiet-ban/lap-so") {
      return tra({
        ban_menh: {
          ban_menh_so: 5678,
          ban_menh_dieu_van: {
            muc: [
              { muc: "Tính cách", so: 1001, dieu_van: "Câu gốc", vi: "Lời dịch" },
              { muc: "Tài năng & tiền trình", so: 2180, dieu_van: null, vi: null },
            ],
          },
        },
      });
    }
    return tra({});
  }));
  await mountPanel();
  const drawer = host.querySelector('[data-test="thiet-ban-lap-so-base-rate-drawer"]');
  expect(drawer?.tagName).toBe("DETAILS");
  expect(drawer?.getAttribute("data-tier")).toBe("3");
  expect(drawer?.hasAttribute("open")).toBe(false);
  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  const txt = host.textContent || "";
  expect(txt).toContain("#1001");
  expect(txt).not.toContain("#2180");

  // Đổi sang tab Khảo Khắc kiểm ngăn kéo đóng sẵn + data-tier="3"
  const kkTab = Array.from(host.querySelectorAll("button")).find((b) => b.textContent?.includes("Khảo Khắc"));
  expect(kkTab).toBeTruthy();
  kkTab.click();
  await cho();
  const kkDrawer = host.querySelector('[data-test="thiet-ban-kao-khac-base-rate-drawer"]');
  expect(kkDrawer?.tagName).toBe("DETAILS");
  expect(kkDrawer?.getAttribute("data-tier")).toBe("3");
  expect(kkDrawer?.hasAttribute("open")).toBe(false);
});

it("rơi về ghi_chu khi toàn bộ muc điều văn rỗng/khoảng trắng (không vẽ tb-dv-list rỗng)", async () => {
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url) === "/api/thiet-ban/lap-so") {
      return tra({
        ban_menh: {
          ban_menh_so: 5678,
          ghi_chu: "Chưa có điều văn đối chiếu.",
          ban_menh_dieu_van: {
            muc: [
              { muc: "Tài năng", so: 2180, dieu_van: "   ", vi: null },
              { muc: "Tài vận", so: 2181, dieu_van: null, vi: "" },
            ],
          },
        },
      });
    }
    return tra({});
  }));
  await mountPanel();
  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  expect(host.querySelector(".tb-dv-list")).toBeNull();
  expect(host.textContent).toContain("Chưa có điều văn đối chiếu.");
});

it("hiển thị Cặp Hình Tượng Kép (0054) cho trụ ngày (chữ thường đúng backend) ở Bát Quái Gia Tắc", async () => {
  let step = 0;
  vi.stubGlobal("fetch", vi.fn(async (url) => {
    if (String(url) === "/api/thiet-ban/bat-quai-gia-tac") {
      step += 1;
      if (step === 1) {
        return tra({
          quai: [
            { tru: "năm", que: "Thuần Càn", upper: "Càn", lower: "Càn", so: 1001, vi: "Mẫu năm" },
            { tru: "ngày", que: "Thủy Hỏa Ký Tế", upper: "Khảm", lower: "Ly", so: 2472, vi: "Mẫu ngày" },
          ],
        });
      }
      if (step === 2) {
        return tra({
          quai: [
            { tru: "ngày", que: "Thuần Khôn", upper: "Khôn", lower: "Khôn", so: 3384, vi: "Mẫu gộp" },
          ],
        });
      }
      return tra({
        quai: [
          { tru: "   ", que: "Chặn số", upper: "1", lower: 8, so: 4000, vi: "Số Lạc Thư" },
        ],
      });
    }
    return tra({});
  }));
  await mountPanel();
  Array.from(host.querySelectorAll("button")).find((b) => b.textContent.includes("Bát Quái Gia Tắc"))?.click();
  await cho();
  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  let cards = host.querySelectorAll('[data-test="thiet-ban-dual-imagery"] .tb-dual-card');
  expect(cards.length).toBe(2);
  expect(cards[0].textContent).toContain("Ngày · Quẻ Thượng · Quẻ Khảm");
  expect(cards[1].textContent).toContain("Ngày · Quẻ Hạ · Quẻ Ly");

  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  cards = host.querySelectorAll('[data-test="thiet-ban-dual-imagery"] .tb-dual-card');
  expect(cards.length).toBe(1);
  expect(cards[0].textContent).toContain("Ngày · Thượng & Hạ cùng quẻ · Quẻ Khôn");

  host.querySelector("button.tb-run-btn")?.click();
  await cho();
  expect(host.querySelector('[data-test="thiet-ban-dual-imagery"]')).toBeNull();
});

it("không lặp thẻ h2 với TabIntro trong App.vue nhưng vẫn giữ tiêu đề hiển thị .tb-title", async () => {
  await mountPanel();
  expect(host.querySelectorAll("h2")).toHaveLength(0);
  const title = host.querySelector(".tb-title");
  expect(title?.tagName).toBe("P");
  expect(title?.textContent?.trim()).toBe("Thiết Bản Thần Số");
});
