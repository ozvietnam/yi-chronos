import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { describe, expect, it } from "vitest";
import {
  AWAKENING_SCHEMA,
  AWAKENING_SOURCES,
  DUONG_SINH_24,
  KHE_TINH_THUC_MARKS,
  buildAwakeningMark,
  buildJournalWithAwakening,
  resolveDuongSinhCard,
  sanitizeAwakeningMark,
} from "./tietKhiAwakening0063.js";

describe("tietKhiAwakening0063 (decisions/0063)", () => {
  it("khớp tuyệt đối 24/24 tiết khí với dot7_24_tiet_khi_khi_sac.json và 3/3 Khe Tỉnh Thức với cau_noi_tam_tinh_0062.json", () => {
    const repoRoot = resolve(__dirname, "../../../..");
    const dot7 = JSON.parse(readFileSync(resolve(repoRoot, "data/nhan_tuong/dot7_24_tiet_khi_khi_sac.json"), "utf8"));
    const seed0062 = JSON.parse(readFileSync(resolve(repoRoot, "data/seeds/cau_noi_tam_tinh_0062.json"), "utf8"));

    expect(DUONG_SINH_24).toHaveLength(24);
    expect(DUONG_SINH_24.map((d) => d.term_vi)).toEqual(dot7.terms.map((t) => t.term_vi));
    expect(KHE_TINH_THUC_MARKS.map((m) => [m.id, m.tieu_de, m.cau_nhac])).toEqual(
      seed0062.khe_tinh_thuc_dau_thang.map((k) => [k.id, k.tieu_de, k.cau_nhac]),
    );

    const allText = [
      ...DUONG_SINH_24.flatMap((d) => [d.term_vi, d.breath_vi, d.care_vi, d.rest_vi]),
      ...KHE_TINH_THUC_MARKS.flatMap((m) => [m.tieu_de, m.cau_nhac]),
      ...AWAKENING_SOURCES.map((s) => s.title),
    ].join(" ");
    expect(allText).not.toMatch(/t_now|Iron Rule|Zero-Storage|\bPII\b|FACS|Cheirognomy|ADR-|card-nt-|(?<![\p{L}\p{N}])(?:xu|LLM|token)(?![\p{L}\p{N}])/iu);
  });

  it("chặn media/sinh trắc/enum lạ và giữ nguyên ghi chú cũ khi ghép vào Tầng 9 journal", () => {
    const ok = buildAwakeningMark({
      termVi: "Đông Chí",
      kheId: "mung_1_binh_tam",
      nowIso: "2027-01-02T07:00:00.000Z",
    });
    expect(ok.ok).toBe(true);
    expect(ok.data).toEqual({
      schema: AWAKENING_SCHEMA,
      term_vi: "Đông Chí",
      khe_id: "mung_1_binh_tam",
      marked_at: "2027-01-02T07:00:00.000Z",
    });

    expect(buildAwakeningMark({ termVi: "Không Tồn Tại", kheId: "mung_1_binh_tam" }).ok).toBe(false);
    expect(buildAwakeningMark({ termVi: "Đông Chí", kheId: "la_hoac" }).ok).toBe(false);
    expect(buildAwakeningMark({ termVi: "Đông Chí", kheId: "mung_1_binh_tam", nowIso: "not-a-date" }).ok).toBe(false);

    expect(
      sanitizeAwakeningMark({
        ...ok.data,
        photo: "data:image/png;base64,abc",
      }),
    ).toBeNull();
    expect(sanitizeAwakeningMark({ ...ok.data, schema: "khac" })).toBeNull();
    expect(sanitizeAwakeningMark(null)).toBeNull();

    const merged = buildJournalWithAwakening({
      existingJournal: { note: "Giữ bình tĩnh trước cuộc họp.", living_space_note: "Bàn gần cửa sổ." },
      mark: ok.data,
    });
    expect(merged.ok).toBe(true);
    expect(merged.data).toEqual({
      note: "Giữ bình tĩnh trước cuộc họp.",
      living_space_note: "Bàn gần cửa sổ.",
      awakening: ok.data,
      updated_at: "2027-01-02T07:00:00.000Z",
    });
  });

  it("ưu tiên gợi ý nghỉ ngơi khi pin Tầng 8 đang thấp", () => {
    const low = resolveDuongSinhCard({ termVi: "Đông Chí", batteryStatus: "can_hoi_suc" });
    expect(low.priority_tip_vi).toContain("Pin hôm nay đang thấp");
    expect(low.priority_tip_vi).toContain(low.wellness.rest_vi);
    const normal = resolveDuongSinhCard({ termVi: "Đông Chí", batteryStatus: "nap_day" });
    expect(normal.priority_tip_vi).toBe(normal.wellness.care_vi);
    expect(normal.tier3_sources).toHaveLength(3);
  });
});
