import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "../../../..");
const PD_BOOK_IDS = [
  "ky-mon-don-giap-thong-tong-yen-ba-pd",
  "ky-mon-don-giap-dien-nghia-pd",
  "ky-mon-yen-ba-dieu-tau-ca-cu-giai-q703-704-pd",
];

let app;
let host;
let fetchedUrls;

function jsonRes(body, status = 200) {
  return Promise.resolve(
    new Response(JSON.stringify(body), {
      status,
      headers: { "Content-Type": "application/json" },
    }),
  );
}

async function flush(times = 8) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

async function mountPanel() {
  host = document.createElement("div");
  document.body.appendChild(host);
  const { default: KyMonPanel } = await import("./KyMonPanel.vue");
  app = createApp(KyMonPanel);
  app.mount(host);
  await flush();
}

function jaccardTokens(a, b) {
  const tok = (s) =>
    new Set(
      String(s || "")
        .toLowerCase()
        .replace(/[^\p{L}\p{N}\s]+/gu, " ")
        .split(/\s+/)
        .filter((w) => w.length >= 2),
    );
  const sa = tok(a);
  const sb = tok(b);
  if (!sa.size || !sb.size) return 0;
  let inter = 0;
  for (const w of sa) {
    if (sb.has(w)) inter += 1;
  }
  return inter / (sa.size + sb.size - inter);
}

beforeEach(() => {
  vi.resetModules();
  fetchedUrls = [];
});

afterEach(() => {
  app?.unmount();
  app = null;
  host?.remove();
  host = null;
  document.body.innerHTML = "";
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("KyMonPanel — Ngăn kéo Truy Xuất 3 Lớp (decisions/0059)", () => {
  it("gắn TruyXuat3LopDrawer vào kết quả An cục: đọc động tu_tru/cuc/tri_phu_tri_su/quan_he_cua_cung, mở 3 cổ thư PD & đóng Escape", async () => {
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      fetchedUrls.push(u);
      if (u === "/api/ky-mon/wiki") return jsonRes({ wiki: { cung: {} } });
      if (u === "/api/ky-mon/tasks") return jsonRes({ tasks: [{ key: "Xuat-hanh", label: "Xuất hành" }] });
      if (u === "/api/ky-mon/cast") {
        return jsonRes({
          ky_mon_state: {
            method: "chabu",
            tiet_khi_vn: "Đông Chí",
            bai_cuc: { duong_am: "Dương", cuc_so: 1, nguyen: "Thượng nguyên" },
            tu_tru_zh: "乙巳年戊子月甲子日庚午時",
            tu_tru: {
              year: { can: { vn: "Ất" }, chi: { vn: "Tỵ" } },
              month: { can: { vn: "Mậu" }, chi: { vn: "Tý" } },
              day: { can: { vn: "Giáp" }, chi: { vn: "Tý" } },
              hour: { can: { vn: "Canh" }, chi: { vn: "Ngọ" } },
            },
            tri_phu_tri_su: {
              tri_phu_can: ["甲子", "庚"],
              tri_phu_tinh_cung: ["蓬", "乾"],
              tri_su_mon_cung: ["開", "震"],
            },
            mon: [
              { cung_zh: "震", cung_vn: "Chấn", direction: "Đông", cung_ngu_hanh: "Mộc", mon_zh: "開", mon_vn: "Khai", ngu_hanh: "Kim", cat_hung: "đại cát" },
            ],
            cach_cuc_detected: [
              { name: "Thanh Long Hồi Thủ", loai: "đại cát", tom: "Rồng xanh ngoái đầu." },
            ],
            task_analysis: {
              task_label: "Xuất hành",
              huong_tot: [{ cung: "Khảm", direction: "Bắc", score: 5, reasons: ["Khí thuận"] }],
              huong_tranh: [{ cung: "Ly", direction: "Nam", score: -2, reasons: ["Cần thận trọng"] }],
              cach_cuc_relevant: [],
              note: "Quan sát bối cảnh thực tế.",
            },
            paradigm_note: "Đọc đồng dạng.",
          },
        });
      }
      if (u.startsWith("/api/library/restored-books/")) {
        return jsonRes({
          status: "ok",
          title: "Kỳ Môn Độn Giáp Thống Tông",
          public_domain: true,
          source_license_spdx: "PUBLIC-DOMAIN",
          content_md: "## Đề yếu\n\nNội dung đối chiếu phạm vi công cộng.",
        });
      }
      return jsonRes({});
    }));

    await mountPanel();
    const qInput = host.querySelector('.km-question input[type="text"]');
    qInput.value = "Câu hỏi mật riêng tư không được xuất hiện trong drawer";
    qInput.dispatchEvent(new Event("input"));
    await nextTick();

    host.querySelector(".km-actions .btn-primary").click();
    await flush();

    const drawerWrap = host.querySelector('[data-test="km-cast-3layer-drawer"]');
    expect(drawerWrap).not.toBeNull();
    // Đặt giữa trục .km-tri-phu và bảng chi tiết 3x3 .km-grid-details
    expect(drawerWrap.previousElementSibling?.classList.contains("km-tri-phu")).toBe(true);
    expect(drawerWrap.nextElementSibling?.classList.contains("km-grid-details")).toBe(true);

    const t1 = drawerWrap.querySelector('[data-tier="1"]');
    const t2 = drawerWrap.querySelector('[data-tier="2"]');
    const t3 = drawerWrap.querySelector('[data-tier="3"]');
    expect(t1).not.toBeNull();
    expect(t2?.hasAttribute("open")).toBe(false);
    expect(t3?.hasAttribute("open")).toBe(false);

    const t1Text = t1.textContent;
    expect(t1Text).toContain("Đông Chí");
    expect(t1Text).toContain("Dương cục 1");
    expect(t1Text).toContain("môn bách");
    expect(t1Text).not.toContain("Câu hỏi mật riêng tư");
    expect(t1Text).not.toMatch(/[\u4e00-\u9fff]/);
    expect(t1Text).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(t1Text).not.toMatch(/\[object Object\]|undefined|null|NaN/);

    // Không lặp dày với thẻ .km-hero
    const heroText = host.querySelector(".km-hero")?.textContent || "";
    expect(jaccardTokens(heroText, t1Text)).toBeLessThan(0.35);

    const t2Text = t2.textContent;
    expect(t2Text).toContain("Phép Sách Bổ");
    expect(t2Text).toContain("Ất Tỵ · Mậu Tý · Giáp Tý · Canh Ngọ");
    expect(t2Text).toContain("Dương cục 1 — Thượng nguyên");
    expect(t2Text).toContain("Thiên Bồng → Càn");
    expect(t2Text).toContain("Khai → Chấn");
    expect(t2Text).toContain("Cửa Khai (Kim) tại cung Chấn (Mộc)");
    expect(t2Text).toContain("Thanh Long Hồi Thủ");
    expect(t2Text).not.toMatch(/[\u4e00-\u9fff]/);

    // Tầng 3 liệt kê đủ 3 cổ thư phạm vi công cộng và mở modal đọc gốc tại chỗ
    const t3Buttons = [...t3.querySelectorAll(".tx3l-open-btn")];
    expect(t3Buttons).toHaveLength(3);
    expect(t3.textContent).toContain("cổ thư phạm vi công cộng");
    expect(t3.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(t3.textContent).not.toMatch(/[\u4e00-\u9fff]/);

    t3.setAttribute("open", "");
    t3Buttons[0].focus();
    t3Buttons[0].click();
    await flush();

    expect(fetchedUrls).toContain(`/api/library/restored-books/${PD_BOOK_IDS[0]}/content`);
    const dlg = document.body.querySelector('[role="dialog"][aria-modal="true"]');
    expect(dlg).not.toBeNull();
    expect(dlg.textContent).toContain("cổ thư phạm vi công cộng");
    expect(dlg.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);

    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(t3Buttons[0]);

    t3Buttons[1].click();
    await flush();
    expect(fetchedUrls).toContain(`/api/library/restored-books/${PD_BOOK_IDS[1]}/content`);
    document.body.querySelector(".bsm-close").click();
    await flush();

    t3Buttons[2].click();
    await flush();
    expect(fetchedUrls).toContain(`/api/library/restored-books/${PD_BOOK_IDS[2]}/content`);
    document.body.querySelector(".bsm-close").click();
    await flush();
  });

  it("đọc động hourly_3layer nếu /cast trả về và fallback an toàn khi gpan thiếu trường hoặc payload rác", async () => {
    let castPayload = {
      ky_mon_state: {
        method: "zhirun",
        tiet_khi_vn: "Lập Xuân",
        bai_cuc: { duong_am: "Dương", cuc_so: 8, nguyen: "Thượng nguyên" },
        hourly_3layer: {
          layer_1_doi_thuong: {
            tieu_de: "Khung giờ mở đầu gọn nhẹ",
            tom_tat_gio: "Sắp xếp đầu việc rõ ràng trước khi mở rộng.",
            quan_he_cua_cung: "Cung sinh cửa, nhịp hành động được trợ lực.",
            cau_goi_y_mot_cau: "Chọn một đầu việc chính để chốt dứt điểm.",
          },
          layer_2_cau_truc: {
            phuong_phap: { ma: "zhirun", ten_vn: "Phép Trí Nhuận", ghi_chu_da_thanh: "" },
            bai_cuc: { duong_am: "Dương", cuc_so: 8, nguyen: "Thượng nguyên" },
            truc_dieu_hanh: {
              tri_phu_can_vn: "Giáp Tuất",
              tri_phu_tinh_vn: "Thiên Tâm",
              tri_phu_cung_hien_tai_vn: "Càn",
              tri_su_mon_vn: "Khai",
              tri_su_cung_vn: "Càn",
              tri_su_huong: "Tây Bắc",
              tri_su_quan_he_ngu_hanh: "tỷ hòa",
            },
            ghi_chu_ky_thuat: "Ghi rõ phép lập lịch nhuận khi đối chiếu.",
          },
          layer_3_co_truyen: {
            he_quy_chieu: "Cửu Cung Lạc Thư · PUBLIC_DOMAIN",
            thu_tu_doc_co_dien: ["Xác định tiết khí", "Soi cửa và cung"],
            tom_tat_tu_tuong_goc: "Bản đồ thời–không tham chiếu PUBLIC-DOMAIN.",
          },
        },
      },
    };

    vi.stubGlobal("fetch", vi.fn((url) => {
      if (String(url) === "/api/ky-mon/cast") return jsonRes(castPayload);
      return jsonRes({});
    }));

    await mountPanel();
    host.querySelector(".km-actions .btn-primary").click();
    await flush();

    let wrap = host.querySelector('[data-test="km-cast-3layer-drawer"]');
    expect(wrap.textContent).toContain("Khung giờ mở đầu gọn nhẹ");
    expect(wrap.textContent).toContain("Cung sinh cửa, nhịp hành động được trợ lực.");
    expect(wrap.textContent).toContain("Phép Trí Nhuận (zhirun)");
    expect(wrap.textContent).toContain("Thiên Tâm → Càn");
    expect(wrap.textContent).toContain("Xác định tiết khí → Soi cửa và cung");
    expect(wrap.textContent).toContain("cổ thư phạm vi công cộng");
    expect(wrap.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(wrap.textContent).not.toMatch(/\[object Object\]|undefined|null|NaN/);

    // Bàn ngày gpan thiếu tu_tru/tri_phu_tri_su + payload rác
    castPayload = {
      ky_mon_state: {
        method: "gpan",
        bai_cuc: { duong_am: "Âm", cuc_so: NaN },
        hourly_3layer: {
          layer_1_doi_thuong: { tieu_de: { bad: 1 }, quan_he_cua_cung: 42 },
          layer_2_cau_truc: "garbage",
          layer_3_co_truyen: { thu_tu_doc_co_dien: [null, { x: 1 }] },
        },
      },
    };
    host.querySelector(".km-actions .btn-primary").click();
    await flush();

    wrap = host.querySelector('[data-test="km-cast-3layer-drawer"]');
    expect(wrap).not.toBeNull();
    expect(wrap.textContent).toContain("Kim Hàm Ngọc Kính");
    expect(wrap.textContent).toContain("đại hướng trong ngày");
    expect(wrap.querySelectorAll(".tx3l-open-btn")).toHaveLength(3);
    expect(wrap.textContent).not.toMatch(/\[object Object\]|undefined|null|NaN/);
  });

  it("luồng Đọc lá số theo cổ thư giữ nguyên khối #2086 và gắn drawer gọn không lặp Tầng 1 dày", async () => {
    vi.stubGlobal("fetch", vi.fn((url) => {
      const u = String(url);
      fetchedUrls.push(u);
      if (u === "/api/ky-mon/personal-reading") {
        return jsonRes({
          ky_mon_state: {
            tiet_khi_vn: "Mang Chủng",
            bai_cuc: { duong_am: "Dương", cuc_so: 6, nguyen: "Thượng nguyên" },
            tu_tru: {
              year: { can: { vn: "Mậu" }, chi: { vn: "Thìn" } },
              month: { can: { vn: "Mậu" }, chi: { vn: "Ngọ" } },
              day: { can: { vn: "Nhâm" }, chi: { vn: "Thìn" } },
              hour: { can: { vn: "Canh" }, chi: { vn: "Tý" } },
            },
          },
          personal_insights: [
            {
              id: "hourly_1",
              title: "Trục giờ sinh",
              cung: "Khảm",
              category: "cát",
              elements: [],
              trich_dan_co_thu: "Trích cổ thư.",
              goc_nhin: "Góc nhìn tham chiếu.",
              life_application: "Giữ nhịp chắc tay.",
              hourly_3layer: {
                layer_1_doi_thuong: {
                  tieu_de: "Nhịp sinh: Khởi mở từng bước",
                  tom_tat_gio: "Bắt đầu việc nhỏ có kiểm chứng rõ ràng.",
                  quan_he_cua_cung: "Cửa và cung đồng hành, dễ giữ nhịp đều.",
                },
                layer_2_cau_truc: {
                  phuong_phap: { ma: "chabu", ten_vn: "Phép Sách Bổ" },
                  ghi_chu_ky_thuat: "Ghi rõ phái khi so chiếu.",
                },
                layer_3_co_truyen: {
                  he_quy_chieu: "Cửu Cung Lạc Thư",
                  tom_tat_tu_tuong_goc: "Bản đồ thời–không tự soi nhịp ứng xử.",
                },
              },
            },
          ],
        });
      }
      if (u.startsWith("/api/library/restored-books/")) {
        return jsonRes({
          status: "ok",
          title: "Yên Ba Điếu Tẩu Ca Cú Giải",
          public_domain: true,
          content_md: "Trích dẫn nguyên bản.",
        });
      }
      return jsonRes({});
    }));

    await mountPanel();
    host.querySelector(".km-personal-btn").click();
    await flush();

    // Khối #2086 giữ nguyên vị trí ngay trên .km-personal-count
    const km3 = host.querySelector('[data-test="km-3layer"]');
    const countP = host.querySelector(".km-personal-count");
    expect(km3).not.toBeNull();
    expect(km3.nextElementSibling).toBe(countP);

    // Drawer đối chiếu cổ thư đặt gọn dưới .km-personal-footer và không kèm hộp .tx3l-hint trùng ý
    const pDrawer = host.querySelector('[data-test="km-personal-3layer-drawer"]');
    expect(pDrawer).not.toBeNull();
    expect(pDrawer.previousElementSibling?.classList.contains("km-personal-footer")).toBe(true);
    expect(pDrawer.querySelector(".tx3l-hint")).toBeNull();
    expect(pDrawer.textContent).toContain("Mang Chủng");
    expect(pDrawer.textContent).toContain("Mậu Thìn · Mậu Ngọ · Nhâm Thìn · Canh Tý");
    expect(pDrawer.textContent).toContain("Cửa và cung đồng hành, dễ giữ nhịp đều.");
    expect(jaccardTokens(km3.querySelector('[data-tier="1"]').textContent, pDrawer.querySelector('[data-tier="1"]').textContent)).toBeLessThan(0.35);

    const btns = pDrawer.querySelectorAll(".tx3l-open-btn");
    expect(btns).toHaveLength(3);
    btns[2].click();
    await flush();
    expect(fetchedUrls).toContain(`/api/library/restored-books/${PD_BOOK_IDS[2]}/content`);
  });

  it("tuân thủ chuẩn bảo mật, 3 book_id public_domain thật, CSS token & sạch mã nội bộ", () => {
    for (const id of PD_BOOK_IDS) {
      const manifestPath = path.join(REPO_ROOT, "data/restored_books", id, "manifest.json");
      expect(fs.existsSync(manifestPath), `thiếu manifest ${id}`).toBe(true);
      const manifest = JSON.parse(fs.readFileSync(manifestPath, "utf8"));
      expect(manifest.public_domain, `${id} không phải public_domain`).toBe(true);
    }

    const src = fs.readFileSync(path.join(__dirname, "KyMonPanel.vue"), "utf8");
    expect(src).not.toContain("v-html");
    expect(src).not.toMatch(/\bSP_[A-Z0-9_]+\b|urn:yi:/);
    expect(src).not.toMatch(/\b(?:purple|violet|indigo|fuchsia|magenta)\b/i);

    const pdBlockMatch = src.match(/const KY_MON_PD_SOURCES = \[[\s\S]*?\];/);
    expect(pdBlockMatch).not.toBeNull();
    const pdBlock = pdBlockMatch[0];
    expect(pdBlock).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(pdBlock).not.toMatch(/[\u4e00-\u9fff]/);
    for (const id of PD_BOOK_IDS) {
      expect(pdBlock).toContain(id);
    }

    const wrapperCss = (src.match(/\.km-(?:cast|personal)-3layer[^{]*\{[^}]*\}/g) || []).join("\n");
    expect(wrapperCss.length).toBeGreaterThan(0);
    expect(wrapperCss).not.toMatch(/#[0-9a-f]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(|!important/i);
  });
});
