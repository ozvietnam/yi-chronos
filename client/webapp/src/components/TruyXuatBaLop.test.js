import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { createApp, h, nextTick, reactive } from "vue";
import BonTheKetQua from "./BonTheKetQua.vue";
import MuoiHaiCung from "./MuoiHaiCung.vue";
import CapTrucPanel from "./CapTrucPanel.vue";
import HolisticTuViPanel from "./HolisticTuViPanel.vue";
import TuViBookSourceModal from "./TuViBookSourceModal.vue";
import { giaiMaNguonSach, resetCacheDinhLy, timDinhLyChoNguCanh } from "../lib/nguonSachTuVi.js";

const DLG_MOCK = {
  dinh_ly: [
    {
      id: "am_duong",
      mon: "Tử Vi",
      ten: "Sáng lộ và nuôi sâu cần đổi ca",
      tom_tat_doi_thuong: "Bề nổi cần nghỉ sâu.",
      bao_toan: "Tổng sức hữu hạn.",
      khe_tinh_thuc: "Dừng một nhịp trước khi gật đầu.",
    },
    {
      id: "tu_hoa_tong_khong",
      mon: "Tử Vi",
      ten: "Bốn chiều biến chuyển luôn tự bù trừ",
      tom_tat_doi_thuong: "Được mặt này sẽ đổi mặt kia.",
      bao_toan: "Tổng bù trừ bằng không.",
      khe_tinh_thuc: "Giữ nhịp cân bằng.",
    },
    {
      id: "loc_kinh_da",
      mon: "Tử Vi",
      ten: "Đà thuận luôn đi kèm ma sát trước và sau",
      tom_tat_doi_thuong: "Cơ hội luôn kẹp áp lực hai bên.",
      bao_toan: "Không có thuận tuyệt đối.",
      khe_tinh_thuc: "Chuẩn bị quỹ dự phòng.",
    },
  ],
};

let app;
let host;

function mountComp(comp, props) {
  const state = reactive(props);
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp({ render: () => h(comp, state) });
  app.mount(host);
  return { host, state };
}

beforeEach(() => {
  resetCacheDinhLy();
});

afterEach(() => {
  app?.unmount();
  host?.remove();
  app = null;
  host = null;
  document.body.querySelectorAll(".bsm-backdrop").forEach((el) => el.remove());
  vi.unstubAllGlobals();
});

describe("decisions/0059 — Truy xuất 3 lớp tại chỗ", () => {
  it("giaiMaNguonSach phân biệt PD vs tham khảo và bóc số trang; timDinhLyChoNguCanh chọn sát ngữ cảnh", () => {
    expect(giaiMaNguonSach("Toàn Thư, trang 32")).toEqual({
      bookId: "tu-vi-dau-so-toan-thu-viet",
      title: "Tử Vi Đẩu Số Toàn Thư (Bản đối chiếu Hán–Việt)",
      isPd: true,
      pageHint: 32,
    });
    expect(giaiMaNguonSach("Trung Châu, tr.18").isPd).toBe(false);
    expect(giaiMaNguonSach("Trung Châu, tr.18").pageHint).toBe(18);
    expect(giaiMaNguonSach("Tử Vi Nghiệm Lý Toàn Thư (Thiên Lương)")).toEqual({
      bookId: "tu-vi-nghiem-ly-toan-thu-thien-luong",
      title: "Tử Vi Nghiệm Lý (Tham khảo đối chiếu)",
      isPd: false,
      pageHint: null,
    });
    expect(giaiMaNguonSach("Trung Châu Tử Vi Đẩu Số Toàn Thư").bookId).toBe("trung-chau-tu-vi-dau-so-2");
    expect(giaiMaNguonSach("Trung Châu Tử Vi Đẩu Số Toàn Thư").isPd).toBe(false);
    expect(giaiMaNguonSach("Chieu Dom Kinh").bookId).toBe("chieu-dom-nhap-cot-q4");
    expect(giaiMaNguonSach("phep an sao").bookId).toBe("so-tay-phep-an-tu-vi");
    expect(giaiMaNguonSach("La Hồng Tiên 1550").bookId).toBe("tu-vi-dau-so-toan-thu-la-hong-tien-pd");

    const picked = timDinhLyChoNguCanh("tai_phuc", [null, {}, ...DLG_MOCK.dinh_ly], 2);
    expect(picked.map((x) => x.id)).toEqual(["loc_kinh_da", "tu_hoa_tong_khong"]);
  });

  it("BookSourceModal mở tại chỗ, thoát XSS, báo lịch sự khi 403 non-PD và đóng bằng Escape", async () => {
    const fetchSpy = vi.fn(async (url) => {
      if (String(url).includes("trung-chau")) return new Response("{}", { status: 403 });
      return new Response(
        JSON.stringify({
          status: "ok",
          title: "Toàn Thư",
          public_domain: true,
          page: 12,
          content_md: "Trích trang 12 <img src=x onerror=alert(1)> sạch sẽ.",
        }),
        { status: 200 },
      );
    });
    vi.stubGlobal("fetch", fetchSpy);

    let closed = 0;
    const { state } = mountComp(TuViBookSourceModal, {
      open: true,
      title: "Toàn Thư",
      citation: "Toàn Thư, trang 12",
      quoteText: "Nguyên văn gốc",
      bookId: "tu-vi-dau-so-toan-thu-viet",
      pageHint: 12,
      isPd: true,
      onClose: () => { closed += 1; },
    });

    await vi.waitFor(() => {
      expect(document.body.querySelector(".bsm-pre")?.textContent).toContain("Trích trang 12");
    });
    expect(document.body.querySelector(".bsm-pre img")).toBeNull();
    expect(document.body.querySelector(".bsm-dialog")?.getAttribute("aria-modal")).toBe("true");
    expect(fetchSpy.mock.calls[0][0]).toContain("?page=12");

    // Kiểm 403 sách tham khảo không phải PD
    state.bookId = "trung-chau-tu-vi-dau-so-2";
    state.isPd = false;
    state.pageHint = 5;
    await vi.waitFor(() => {
      expect(document.body.querySelector(".bsm-info")?.textContent).toContain("tài liệu tham khảo đối chiếu");
    });

    window.dispatchEvent(new KeyboardEvent("keydown", { key: "Escape" }));
    expect(closed).toBe(1);
  });

  it("BookSourceModal tự fallback bản đầy đủ khi trang chưa tách (not_found), khóa Sau khi hết trang & chặn phản hồi cũ", async () => {
    let resolveSlow;
    const fetchSpy = vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("chieu-dom-nhap-cot-q4") && u.includes("?page=12")) {
        return new Response(JSON.stringify({ status: "not_found" }), { status: 200 });
      }
      if (u.includes("chieu-dom-nhap-cot-q4")) {
        return new Response(JSON.stringify({ status: "ok", title: "Chiếu Đởm", public_domain: true, content_md: "Toàn văn Chiếu Đởm." }), { status: 200 });
      }
      if (u.includes("slow-book")) {
        return new Promise((r) => { resolveSlow = () => r(new Response(JSON.stringify({ status: "ok", public_domain: true, content_md: "CŨ BỊ CHẶN" }), { status: 200 })); });
      }
      if (u.includes("dao-tang") && u.includes("?page=50")) {
        return new Response(JSON.stringify({ status: "not_found" }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", public_domain: false, page: 49, content_md: "Trang 49 cuối." }), { status: 200 });
    });
    vi.stubGlobal("fetch", fetchSpy);

    const { state } = mountComp(TuViBookSourceModal, {
      open: true,
      title: "Chiếu Đởm",
      quoteLabel: "Tóm tắt đang xem (không phải nguyên văn cổ thư)",
      quoteText: "Tóm tắt thử",
      bookId: "chieu-dom-nhap-cot-q4",
      pageHint: 12,
      isPd: true,
    });
    await vi.waitFor(() => {
      expect(document.body.querySelector(".bsm-pre")?.textContent).toContain("Toàn văn Chiếu Đởm.");
    });
    expect(document.body.querySelector(".bsm-quote-lbl")?.textContent).toContain("không phải nguyên văn cổ thư");
    expect(document.body.querySelector(".bsm-trunc")?.textContent).toContain("chưa tách riêng trang 12");

    // Kiểm badge PD theo API & hetTrang khi bấm Sau vượt biên
    state.bookId = "dao-tang-tu-vi-dau-so";
    state.pageHint = 49;
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-pre")?.textContent).toContain("Trang 49 cuối."));
    expect(document.body.querySelector(".bsm-badge")?.textContent).toBe("Tham khảo đối chiếu");
    const sauBtn = [...document.body.querySelectorAll(".bsm-page-btn")].find((b) => b.textContent.includes("Sau"));
    sauBtn.click();
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-info")?.textContent).toContain("Không còn trang 50"));
    expect(sauBtn.disabled).toBe(true);

    // Kiểm reqSeq chặn phản hồi chậm về trễ
    state.bookId = "slow-book";
    state.pageHint = null;
    await vi.waitFor(() => expect(typeof resolveSlow).toBe("function"));
    state.bookId = "chieu-dom-nhap-cot-q4";
    state.pageHint = 12;
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-pre")?.textContent).toContain("Toàn văn Chiếu Đởm."));
    resolveSlow();
    await new Promise((r) => setTimeout(r, 15));
    await nextTick();
    expect(document.body.querySelector(".bsm-pre")?.textContent).not.toContain("CŨ BỊ CHẶN");
  });

  it("BonTheKetQua bung Nguyên lý vận hành tại chỗ & mở BookSourceModal không mất sự kiện xem-cung", async () => {
    const fetchSpy = vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/dinh-ly-goc")) {
        return new Response(JSON.stringify(DLG_MOCK), { status: 200 });
      }
      return new Response(
        JSON.stringify({ status: "ok", title: "Toàn Thư", public_domain: true, content_md: "Đoạn gốc." }),
        { status: 200 },
      );
    });
    vi.stubGlobal("fetch", fetchSpy);

    const tomTat = {
      nam_am: "Canh Ngọ",
      cuc: "Thổ Ngũ Cục",
      bon_the: [
        { ma: "cot_cach", tieu_de: "Tính cách", cung_goc: "menh", tom_tat: ["Tự chủ"], tu_soi: "Hỏi?", nguon: ["Toàn Thư, trang 10"] },
      ],
    };
    let cungChon = "";
    const { host: el } = mountComp(BonTheKetQua, { tomTat, onXemCung: (c) => { cungChon = c; } });
    await nextTick();

    const drawers = el.querySelectorAll(".btk-drawer");
    expect(drawers).toHaveLength(2);
    expect(drawers[0].open).toBe(false);
    expect(drawers[1].open).toBe(false);

    drawers[0].open = true;
    drawers[0].dispatchEvent(new Event("toggle"));
    await vi.waitFor(() => expect(el.textContent).toContain("Sáng lộ và nuôi sâu cần đổi ca"));

    drawers[1].open = true;
    drawers[1].dispatchEvent(new Event("toggle"));
    await nextTick();
    el.querySelector(".btk-pill-src").click();
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-dialog")).not.toBeNull());
    expect(document.body.querySelector(".bsm-cite")?.textContent).toContain("Toàn Thư, trang 10");

    el.querySelector(".btk-link").click();
    expect(cungChon).toBe("menh");
  });

  it("MuoiHaiCung mở Nguyên lý vận hành và nút Mở trang sách gốc trong Tầng 3", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      if (String(url).includes("/api/tu-vi/dinh-ly-goc")) {
        return new Response(JSON.stringify(DLG_MOCK), { status: 200 });
      }
      return new Response(
        JSON.stringify({ status: "ok", title: "Toàn Thư", public_domain: true, page: 22, content_md: "Nội dung trang 22" }),
        { status: 200 },
      );
    }));

    const cung = [{
      cung: "menh", ten: "Mệnh", noi_ve: "tính cách", sao: ["Thiên Tướng"], muon_sao: false, nhac: "", hien: 5,
      doi_thuong: { van_hanh: "Vững.", diem_cang: "Căng.", viec_hom_nay: "Nghỉ.", khe_tinh_thuc: "Dừng." },
      tu_soi: "Mình là ai?",
      cau: [{ atom_id: 1, sao: "Thiên Tướng", loi: "Chính trực", nguyen_van: "Nguyên văn câu 1", nguon: ["Toàn Thư, trang 22"] }],
      khac: [],
    }];
    const { host: el } = mountComp(MuoiHaiCung, { cung });
    await nextTick();

    el.querySelector(".mhc-pill").click();
    await vi.waitFor(() => expect(el.textContent).toContain("Sáng lộ và nuôi sâu cần đổi ca"));

    el.querySelector(".mhc-t3").open = true;
    await nextTick();
    el.querySelector(".mhc-nguon").open = true;
    await nextTick();
    el.querySelector(".mhc-open-book").click();
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-quote")?.textContent).toContain("Nguyên văn câu 1"));
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-pre")?.textContent).toContain("Nội dung trang 22"));
  });

  it("CapTrucPanel & HolisticTuViPanel đều có 2 nút truy xuất tại chỗ", async () => {
    vi.stubGlobal("fetch", vi.fn(async (url) => {
      const u = String(url);
      if (u.includes("/api/tu-vi/dinh-ly-goc")) return new Response(JSON.stringify(DLG_MOCK), { status: 200 });
      if (u.includes("/api/tu-vi/cap-truc")) {
        return new Response(JSON.stringify({
          status: "ok",
          cap_truc: [{
            id: "tai_phuc",
            ten_doi_thuong: "Tiền và độ yên",
            mo_ta_ngan: "Trục tiền – tâm",
            tang_1: { tom_tat: "Cân đối.", diem_cang: "Lo.", mot_viec_hom_nay: "Ghi.", khe_tinh_thuc: "Thở." },
            tang_2: { vi_sao: "Tài Bạch ↔ Phúc Đức" },
          }],
        }), { status: 200 });
      }
      if (u.includes("/api/tu-vi/holistic-verify")) {
        return new Response(JSON.stringify({
          thanh_troc: { thanh_ratio: 0.6, baseline_mean: 0.59, label_vi: "Cân bằng" },
          tier1_plain_vi: { headline: "Toàn cục cân bằng", temperament_axes: [{ key: "tu_chu", label_vi: "Tự chủ", share_pct: 40 }] },
          tier3_classical: { sources: ["Toàn Thư"], thanh_troc_notes: ["Ghi chú cổ"] },
        }), { status: 200 });
      }
      return new Response(JSON.stringify({ status: "ok", title: "Toàn Thư", public_domain: true, content_md: "Văn bản gốc" }), { status: 200 });
    }));

    const cap = mountComp(CapTrucPanel, { birthDatetimeLocal: "1990-05-15T10:30", gender: "nam" });
    cap.host.querySelector(".ctp-drawer").open = true;
    await vi.waitFor(() => expect(cap.host.querySelectorAll(".ctp-pill")).toHaveLength(2));
    cap.host.querySelector(".ctp-pill").click();
    await vi.waitFor(() => expect(cap.host.textContent).toContain("Đà thuận luôn đi kèm ma sát"));
    app.unmount();
    host.remove();

    const hol = mountComp(HolisticTuViPanel, { birthDatetimeLocal: "1990-05-15T10:30", gender: "nam" });
    hol.host.querySelector(".htv-drawer").open = true;
    await vi.waitFor(() => expect(hol.host.querySelectorAll(".htv-pill")).toHaveLength(2));
    hol.host.querySelector(".htv-pill").click();
    await vi.waitFor(() => expect(hol.host.textContent).toContain("Bốn chiều biến chuyển luôn tự bù trừ"));
    hol.host.querySelectorAll(".htv-pill")[1].click();
    await vi.waitFor(() => expect(document.body.querySelector(".bsm-quote")?.textContent).toContain("Ghi chú cổ"));
  });
});
