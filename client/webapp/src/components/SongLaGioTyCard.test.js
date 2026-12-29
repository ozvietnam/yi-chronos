import { afterEach, expect, it } from "vitest";
import fs from "node:fs";
import path from "node:path";
import { createApp, nextTick } from "vue";
import SongLaGioTyCard from "./SongLaGioTyCard.vue";

let app, host;

const SAMPLE_SONG_LA = {
  trong_khung_da_ty: true,
  la_a: {
    nhan: "Lá A — Sang ngày mới (早子時 · dayDivide: forward)",
    quy_uoc: "sang_ngay_moi",
    ngay_am: "Ngày 22 tháng 4 năm Mậu Thìn",
    cuc_name: "Thổ Ngũ Cục",
    menh_branch: "Tỵ",
    than_branch: "Tỵ",
    tu_vi_branch: "Mão",
  },
  la_b: {
    nhan: "Lá B — Giữ ngày gốc (晚子時 · dayDivide: current)",
    quy_uoc: "giu_ngay_goc",
    ngay_am: "Ngày 21 tháng 4 năm Mậu Thìn",
    cuc_name: "Thổ Ngũ Cục",
    menh_branch: "Tỵ",
    than_branch: "Tỵ",
    tu_vi_branch: "Tuất",
  },
  phe_c_tham_chieu: {
    cuc_name: "Hỏa Lục Cục",
    menh_branch: "Ngọ",
    than_branch: "Thìn",
    tu_vi_branch: "Dần",
    doi_cuc_so_voi_a: true,
  },
  so_sanh: {
    chinh_tinh_trung_nhau: 0,
    chinh_tinh_tong: 14,
    cung_chinh_doi_chieu: [
      { cung: "Mệnh", sao_a: ["Thiên Tướng"], sao_b: ["Thiên Đồng"] },
      { cung: "Quan Lộc", sao_a: [], sao_b: ["Thiên Cơ", "Cự Môn"] },
    ],
  },
  cau_hoi_hieu_chuan: [
    {
      id: "q1_su_nghiep",
      truc: "Mệnh · Quan Lộc",
      cau_hoi: "Câu hỏi đối chiếu 1",
      goi_y_a: "Thiên Tướng",
      goi_y_b: "Thiên Đồng",
      lua_chon: [
        { ma: "A", nhan: "Gần Lá A" },
        { ma: "B", nhan: "Gần Lá B" },
        { ma: "khong_ro", nhan: "Chưa rõ" },
      ],
    },
    {
      id: "q2_gia_dinh_doi_tac",
      truc: "Phu Thê · Phụ Mẫu",
      cau_hoi: "Câu hỏi đối chiếu 2",
      goi_y_a: "Tử Vi + Tham Lang",
      goi_y_b: "Thái Âm + Thái Dương",
      lua_chon: [
        { ma: "A", nhan: "Gần Lá A" },
        { ma: "B", nhan: "Gần Lá B" },
        { ma: "khong_ro", nhan: "Chưa rõ" },
      ],
    },
    {
      id: "q3_diem_nong_tu_hoa",
      truc: "Hóa Lộc · Hóa Kỵ",
      cau_hoi: "Câu hỏi đối chiếu 3",
      goi_y_a: "Lộc tại Quan",
      goi_y_b: "Kỵ tại Tài",
      lua_chon: [
        { ma: "A", nhan: "Gần Lá A" },
        { ma: "B", nhan: "Gần Lá B" },
        { ma: "khong_ro", nhan: "Chưa rõ" },
      ],
    },
  ],
  epistemic_note: "Kinh nghiệm cổ nhân đối chiếu quá khứ — không phải phán định số phận.",
};

afterEach(() => {
  app?.unmount();
  host?.remove();
});

async function mountCard(onSelect) {
  host = document.createElement("div");
  document.body.appendChild(host);
  app = createApp(SongLaGioTyCard, {
    songLa: SAMPLE_SONG_LA,
    onSelectConvention: onSelect,
  });
  app.mount(host);
  await nextTick();
}

it("hiển thị Song Lá Giờ Dạ Tý 0/14 trùng, biên Phe C và dùng token giao diện tối sạch tím AI", async () => {
  await mountCard(() => {});
  expect(host.textContent).toContain("0/14");
  expect(host.textContent).toContain("Ngày 22 tháng 4");
  expect(host.textContent).toContain("Ngày 21 tháng 4");
  expect(host.textContent).toContain("Hỏa Lục Cục");
  expect(host.innerHTML.toLowerCase()).not.toMatch(/#6366f1|#8b5cf6|#a855f7|#7c3aed|#c4b5fd/);
  const src = fs.readFileSync(path.resolve(__dirname, "SongLaGioTyCard.vue"), "utf8");
  expect(src).not.toMatch(/#[0-9a-fA-F]{3,8}|--read-ink|--read-card-bg/);
});

it("chấm điểm 3 câu hiệu chuẩn quá khứ (A, A, B -> Lá A) và phát sự kiện select-convention", async () => {
  const picked = [];
  await mountCard((v) => picked.push(v));

  for (const sel of [".sl-radio-1-A", ".sl-radio-2-A", ".sl-radio-3-B"]) {
    const el = host.querySelector(sel);
    el.checked = true;
    el.dispatchEvent(new Event("change"));
  }
  await nextTick();
  expect(host.textContent).toContain("Lá A: 2/3");
  expect(host.textContent).toContain("Lá B: 1/3");
  expect(host.textContent).toContain("Nghiêng về Lá A");

  host.querySelector(".sl-choose-a").click();
  await nextTick();
  expect(picked).toEqual(["sang_ngay_moi"]);
});

it("báo chưa đủ bằng chứng khi hòa điểm (A, B, khong_ro)", async () => {
  await mountCard(() => {});
  for (const sel of [".sl-radio-1-A", ".sl-radio-2-B", ".sl-radio-3-khong_ro"]) {
    const el = host.querySelector(sel);
    el.checked = true;
    el.dispatchEvent(new Event("change"));
  }
  await nextTick();
  expect(host.textContent).toContain("Chưa đủ bằng chứng phân biệt");
});
