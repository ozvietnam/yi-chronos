import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, nextTick } from "vue";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import TruyXuat3LopDrawer from "./TruyXuat3LopDrawer.vue";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const mountedApps = [];

function mountDrawer(props) {
  const host = document.createElement("div");
  document.body.appendChild(host);
  const app = createApp(TruyXuat3LopDrawer, props);
  app.mount(host);
  mountedApps.push({ app, host });
  return { host, app };
}

async function flush(times = 5) {
  for (let i = 0; i < times; i += 1) {
    await new Promise((resolve) => setTimeout(resolve, 0));
    await nextTick();
  }
}

function makeResponse({ ok = true, status = 200, jsonImpl } = {}) {
  return {
    ok,
    status,
    json: jsonImpl || (async () => ({})),
  };
}

afterEach(() => {
  while (mountedApps.length) {
    const entry = mountedApps.pop();
    entry.app.unmount();
    entry.host.remove();
  }
  document.body.innerHTML = "";
  vi.restoreAllMocks();
});

describe("TruyXuat3LopDrawer & BookSourceModal (ADR-0059)", () => {
  it("Tầng 1 mở sẵn, Tầng 2/3 đóng mặc định, tự ẩn tầng trống và tôn trọng defaultOpen", async () => {
    const { host } = mountDrawer({
      tieuDe: "Nhận định ngắn trong 10 giây",
      tomTat10s: "Nhịp công việc nên giữ đều và ưu tiên việc chắc tay.",
      goiYHanhDong: "Rà lại 1 đầu việc quan trọng nhất trong tuần.",
      nguyenLy: "Dựa trên tương quan ngũ hành trong tháng đang xét.",
      chiTietNguyenLy: ["Khí thủy vượng cần hướng chảy ổn định."],
      nguonList: [{ title: "Trích Thiên Tủy", era: "Đời Thanh", quote: "Thuận nghịch tương sinh." }],
    });
    await flush(2);

    const l1 = host.querySelector('[data-tier="1"]');
    const l2 = host.querySelector('[data-tier="2"]');
    const l3 = host.querySelector('[data-tier="3"]');
    expect(l1).not.toBeNull();
    expect(l1.textContent).toContain("Nhận định ngắn trong 10 giây");
    expect(l1.textContent).toContain("Rà lại 1 đầu việc");
    expect(l2).not.toBeNull();
    expect(l2.hasAttribute("open")).toBe(false);
    expect(l2.querySelector("summary").textContent).toContain("Nguyên lý vận hành");
    expect(l3).not.toBeNull();
    expect(l3.hasAttribute("open")).toBe(false);
    expect(l3.querySelector("summary").textContent).toContain("Nguồn sách & Trích dẫn gốc");
    expect(l3.querySelector(".tx3l-open-btn")).toBeNull();

    const empty = mountDrawer({
      tieuDe: "Chỉ có tầng 1",
      tomTat10s: "Gọn nhẹ cho người mới.",
    });
    await flush(2);
    expect(empty.host.querySelector('[data-tier="1"]')).not.toBeNull();
    expect(empty.host.querySelector('[data-tier="2"]')).toBeNull();
    expect(empty.host.querySelector('[data-tier="3"]')).toBeNull();

    const opened = mountDrawer({
      tieuDe: "Mở sẵn hai tầng",
      tomTat10s: "Dành cho test.",
      nguyenLy: "Có nguyên lý.",
      nguonList: [{ title: "Sách gốc" }],
      defaultOpenLayer2: true,
      defaultOpenLayer3: true,
    });
    await flush(2);
    expect(opened.host.querySelector('[data-tier="2"]').hasAttribute("open")).toBe(true);
    expect(opened.host.querySelector('[data-tier="3"]').hasAttribute("open")).toBe(true);
  });

  it("bấm 'Mở trang sách gốc →' gọi đúng API chuyên khảo và sách cổ, có nút tải PDF", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
      if (String(url).includes("/api/wiki-12-tang/monographs/")) {
        return makeResponse({
          jsonImpl: async () => ({
            title_vi: "Chuyên khảo Thái Âm tại Tý",
            source_license_spdx: "PUBLIC-DOMAIN",
            summary_vi: "Tổng hợp cấu trúc ánh sáng và nhịp nghỉ.",
            source_quote_zh: "太阴居子",
            discourse_claims: [{ claim_id: "c1", statement_vi: "Ưu tiên chiều sâu tĩnh lặng." }],
          }),
        });
      }
      return makeResponse({
        jsonImpl: async () => ({
          status: "ok",
          title: "Bát Tự Thực Chứng",
          author: "Kho cổ thư",
          subject_label: "Bát Tự",
          public_domain: true,
          source_license_spdx: "PUBLIC_DOMAIN",
          content_md: "## Chương 1\n\nNội dung **quan trọng** <script>alert(1)</script>\n\n> Trích yếu đầu sách.\n\n- Mục kiểm chứng thứ nhất",
        }),
      });
    });

    const { host } = mountDrawer({
      tieuDe: "Kiểm chứng 2 loại nguồn",
      tomTat10s: "Đọc ngay tại chỗ.",
      defaultOpenLayer3: true,
      nguonList: [
        { kind: "monograph", id: "thai-am-ty", title: "Thái Âm tại Tý", license: "PUBLIC-DOMAIN" },
        { kind: "book", id: "bat-tu-tong-hop", title: "Bát Tự Thực Chứng", license: "PUBLIC_DOMAIN" },
      ],
    });
    await flush(2);

    const buttons = host.querySelectorAll(".tx3l-open-btn");
    expect(buttons).toHaveLength(2);

    buttons[0].click();
    await flush();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/wiki-12-tang/monographs/thai-am-ty",
      expect.objectContaining({ method: "GET" }),
    );
    let dialog = document.body.querySelector('[role="dialog"][aria-modal="true"]');
    expect(dialog).not.toBeNull();
    expect(dialog.getAttribute("aria-labelledby")).toBeTruthy();
    expect(dialog.textContent).toContain("Chuyên khảo Thái Âm tại Tý");
    expect(dialog.textContent).toContain("Ưu tiên chiều sâu tĩnh lặng.");
    expect(dialog.textContent).toContain("cổ thư phạm vi công cộng");
    expect(dialog.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(dialog.querySelector('a[href="/api/wiki-12-tang/monographs/thai-am-ty/export-pdf"]')).not.toBeNull();

    dialog.querySelector(".bsm-close").click();
    await flush();

    buttons[1].click();
    await flush();
    expect(fetchSpy).toHaveBeenCalledWith(
      "/api/library/restored-books/bat-tu-tong-hop/content",
      expect.objectContaining({ method: "GET" }),
    );
    dialog = document.body.querySelector('[role="dialog"][aria-modal="true"]');
    const mdRoot = dialog.querySelector(".bsm-md");
    expect(mdRoot).not.toBeNull();
    expect(mdRoot.querySelector("h3")?.textContent).toContain("Chương 1");
    expect(mdRoot.querySelector("blockquote")?.textContent).toContain("Trích yếu đầu sách.");
    expect(mdRoot.querySelector("li")?.textContent).toContain("Mục kiểm chứng thứ nhất");
    expect(mdRoot.textContent).not.toContain("## ");
    expect(mdRoot.textContent).not.toContain("> ");
    expect(mdRoot.querySelector("strong")?.textContent).toBe("quan trọng");
    expect(dialog.querySelector("script")).toBeNull();
    expect(dialog.textContent).toContain("<script>alert(1)</script>");
    expect(dialog.textContent).toContain("cổ thư phạm vi công cộng");
    expect(dialog.textContent).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(dialog.querySelector('a[href="/api/library/restored-books/bat-tu-tong-hop/export-pdf"]')).not.toBeNull();
  });

  it("đóng modal bằng nút Đóng, backdrop và phím Escape, đồng thời trả focus về nút mở", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue(
      makeResponse({
        jsonImpl: async () => ({ title_vi: "Nguồn mẫu", summary_vi: "Tóm tắt mẫu." }),
      }),
    );

    const { host } = mountDrawer({
      tieuDe: "Test đóng hộp",
      tomTat10s: "Đóng mượt và giữ vị trí.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "monograph", id: "nguon-mau", title: "Nguồn mẫu" }],
    });
    await flush(2);

    const triggerBtn = host.querySelector(".tx3l-open-btn");
    triggerBtn.focus();
    triggerBtn.click();
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).not.toBeNull();

    document.body.querySelector(".bsm-close").click();
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(triggerBtn);

    triggerBtn.click();
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).not.toBeNull();
    document.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
    expect(document.activeElement).toBe(triggerBtn);

    triggerBtn.click();
    await flush();
    const backdrop = document.body.querySelector(".bsm-backdrop");
    backdrop.dispatchEvent(new MouseEvent("click", { bubbles: true }));
    await flush();
    expect(document.body.querySelector('[role="dialog"]')).toBeNull();
  });

  it("xử lý dịu khi 404, lỗi mạng, JSON hỏng, status not_found và chặn id path traversal", async () => {
    const fetchSpy = vi.spyOn(globalThis, "fetch");

    fetchSpy.mockResolvedValueOnce(makeResponse({ ok: false, status: 404 }));
    const case404 = mountDrawer({
      tieuDe: "Ca 404",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "monograph", id: "khong-ton-tai", title: "Tư liệu A", quote: "Trích dẫn giữ lại A." }],
    });
    await flush(2);
    case404.host.querySelector(".tx3l-open-btn").click();
    await flush();
    let dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Tư liệu A");
    expect(dialog.textContent).toContain("Trích dẫn giữ lại A.");
    expect(dialog.textContent).toContain("Chưa tìm thấy toàn văn");
    expect(dialog.querySelector('a[href="/thu-vien"]')).not.toBeNull();
    dialog.querySelector(".bsm-close").click();
    await flush();

    fetchSpy.mockRejectedValueOnce(new TypeError("Failed to fetch"));
    const caseOffline = mountDrawer({
      tieuDe: "Ca mất mạng",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "book", id: "sach-offline", title: "Sách B", quote: "Trích dẫn giữ lại B." }],
    });
    await flush(2);
    caseOffline.host.querySelector(".tx3l-open-btn").click();
    await flush();
    dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Sách B");
    expect(dialog.textContent).toContain("Trích dẫn giữ lại B.");
    expect(dialog.textContent).toContain("tạm thời gián đoạn");
    expect(dialog.textContent).not.toContain("{");
    dialog.querySelector(".bsm-close").click();
    await flush();

    fetchSpy.mockResolvedValueOnce(
      makeResponse({
        ok: true,
        status: 200,
        jsonImpl: async () => {
          throw new SyntaxError("Unexpected token");
        },
      }),
    );
    const caseBadJson = mountDrawer({
      tieuDe: "Ca JSON hỏng",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "book", id: "sach-json-hong", title: "Sách C", quote: "Trích dẫn giữ lại C." }],
    });
    await flush(2);
    caseBadJson.host.querySelector(".tx3l-open-btn").click();
    await flush();
    dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Trích dẫn giữ lại C.");
    expect(dialog.textContent).toContain("tạm thời gián đoạn");
    dialog.querySelector(".bsm-close").click();
    await flush();

    fetchSpy.mockResolvedValueOnce(
      makeResponse({
        ok: true,
        status: 200,
        jsonImpl: async () => ({ status: "not_found", reason: "Book missing" }),
      }),
    );
    const caseNotFoundStatus = mountDrawer({
      tieuDe: "Ca status not_found",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "book", id: "sach-mat", title: "Sách D", quote: "Trích dẫn D." }],
    });
    await flush(2);
    caseNotFoundStatus.host.querySelector(".tx3l-open-btn").click();
    await flush();
    dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Chưa tìm thấy toàn văn");
    expect(dialog.textContent).not.toContain("Book missing");
    dialog.querySelector(".bsm-close").click();
    await flush();

    const callsBefore = fetchSpy.mock.calls.length;
    const caseControlChar = mountDrawer({
      tieuDe: "Ca chặn ký tự điều khiển",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "book", id: "sach\nbad", title: "Nguồn lỗi", quote: "Trích dẫn giữ nguyên." }],
    });
    await flush(2);
    caseControlChar.host.querySelector(".tx3l-open-btn").click();
    await flush();
    expect(fetchSpy.mock.calls.length).toBe(callsBefore);
    dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Mã tư liệu chưa hợp lệ");
    expect(dialog.textContent).toContain("Trích dẫn giữ nguyên.");
    dialog.querySelector(".bsm-close").click();
    await flush();

    const caseTraversal = mountDrawer({
      tieuDe: "Ca chặn traversal",
      tomTat10s: "Tóm tắt.",
      defaultOpenLayer3: true,
      nguonList: [{ kind: "book", id: "../etc/passwd", title: "Nguồn lạ", quote: "Trích dẫn an toàn." }],
    });
    await flush(2);
    caseTraversal.host.querySelector(".tx3l-open-btn").click();
    await flush();
    expect(fetchSpy.mock.calls.length).toBe(callsBefore);
    dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Mã tư liệu chưa hợp lệ");
    expect(dialog.textContent).toContain("Trích dẫn an toàn.");
  });

  it("hủy race-condition khi đổi nguồn nhanh để phản hồi cũ không ghi đè nguồn mới", async () => {
    let resolveSlow;
    const slowPromise = new Promise((resolve) => {
      resolveSlow = resolve;
    });
    vi.spyOn(globalThis, "fetch").mockImplementation((url) => {
      if (String(url).includes("nguon-cham")) return slowPromise;
      return Promise.resolve(
        makeResponse({
          jsonImpl: async () => ({ title_vi: "Nguồn nhanh mới nhất", summary_vi: "Nội dung mới." }),
        }),
      );
    });

    const { host } = mountDrawer({
      tieuDe: "Chống ghi đè",
      tomTat10s: "Kiểm soát thứ tự yêu cầu.",
      defaultOpenLayer3: true,
      nguonList: [
        { kind: "monograph", id: "nguon-cham", title: "Nguồn chậm" },
        { kind: "monograph", id: "nguon-nhanh", title: "Nguồn nhanh" },
      ],
    });
    await flush(2);

    const buttons = host.querySelectorAll(".tx3l-open-btn");
    buttons[0].click();
    await flush(2);
    buttons[1].click();
    await flush();

    resolveSlow(
      makeResponse({
        jsonImpl: async () => ({ title_vi: "Nguồn chậm cũ", summary_vi: "Nội dung cũ." }),
      }),
    );
    await flush();

    const dialog = document.body.querySelector('[role="dialog"]');
    expect(dialog.textContent).toContain("Nguồn nhanh mới nhất");
    expect(dialog.textContent).not.toContain("Nguồn chậm cũ");
  });

  it("lọc sạch nhãn phạm vi công cộng tiếng Anh ngay ở Tầng 3", async () => {
    const { host } = mountDrawer({
      tieuDe: "Lọc nhãn",
      tomTat10s: "Kiểm lọc.",
      defaultOpenLayer3: true,
      nguonList: [
        {
          title: "Sách A",
          license: "PUBLIC-DOMAIN",
          quote: "Bản PUBLIC_DOMAIN đối chiếu sạch sẽ.",
        },
        {
          title: "Sách B",
          license: "PUBLIC DOMAIN",
        },
      ],
    });
    await flush(2);

    const text = host.textContent;
    expect(text).not.toMatch(/PUBLIC[-_\s]+DOMAIN/i);
    expect(text).toContain("cổ thư phạm vi công cộng");
  });

  it("tuân thủ rào cản an toàn: không mã màu hex/rgb/hsl, không tím AI, không v-html, không chữ Hán ở nhãn UI", () => {
    const files = ["BookSourceModal.vue", "TruyXuat3LopDrawer.vue"];
    const styleColorRe = /#[0-9a-fA-F]{3,8}\b|\brgba?\s*\(|\bhsla?\s*\(/;
    const aiPurpleRe = /\b(?:purple|violet|indigo|fuchsia|magenta)\b/i;
    const hanRe = /[\u4e00-\u9fff]/;

    for (const file of files) {
      const src = fs.readFileSync(path.join(__dirname, file), "utf8");
      expect(src, `${file} chứa v-html`).not.toContain("v-html");
      expect(src, `${file} chứa mã màu thô`).not.toMatch(styleColorRe);
      expect(src, `${file} chứa màu tím AI`).not.toMatch(aiPurpleRe);

      const uiLabels = [...src.matchAll(/<(?:summary|button)[^>]*>([\s\S]*?)<\/(?:summary|button)>/g)].map(
        (m) => m[1],
      );
      for (const lbl of uiLabels) {
        expect(lbl, `${file} lộ chữ Hán trên nhãn nút/tiêu đề`).not.toMatch(hanRe);
      }
    }

    const modalSrc = fs.readFileSync(path.join(__dirname, "BookSourceModal.vue"), "utf8");
    expect(modalSrc).toMatch(/\.bsm-close\s*\{[\s\S]*min-height:\s*44px/);
  });
});
