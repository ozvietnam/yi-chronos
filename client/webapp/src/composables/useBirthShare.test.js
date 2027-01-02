/**
 * Tests for useBirthShare — kabala-style ?birth= URL share contract.
 */

import { describe, expect, it } from "vitest";

import { buildShareLink, encodeBirthSlug, parseBirthSlug, syncBirthInUrl } from "./useBirthShare.js";


describe("parseBirthSlug", () => {
  it("parses canonical kabala format YYYY-MM-DD-HH-nam", () => {
    expect(parseBirthSlug("1995-08-15-10-nam")).toEqual({
      birthDatetimeLocal: "1995-08-15T10:00:00",
      gender: "nam",
      source: "kabala",
    });
  });

  it("parses with female gender 'nu' (normalized to 'nữ')", () => {
    expect(parseBirthSlug("1990-12-31-23-nu")).toEqual({
      birthDatetimeLocal: "1990-12-31T23:00:00",
      gender: "nữ",
      source: "kabala",
    });
  });

  it("parses with female gender 'nữ' verbatim", () => {
    const result = parseBirthSlug("1990-12-31-23-nữ");
    expect(result?.gender).toBe("nữ");
  });

  it("parses without gender suffix (gender=null)", () => {
    expect(parseBirthSlug("2000-01-01-00")).toEqual({
      birthDatetimeLocal: "2000-01-01T00:00:00",
      gender: null,
      source: "kabala",
    });
  });

  it("handles single-digit month/day/hour", () => {
    expect(parseBirthSlug("1995-8-5-9-nam")).toEqual({
      birthDatetimeLocal: "1995-08-05T09:00:00",
      gender: "nam",
      source: "kabala",
    });
  });

  it("parses ISO datetime fallback without gender query param", () => {
    expect(parseBirthSlug("1995-08-15T10:30:00")).toEqual({
      birthDatetimeLocal: "1995-08-15T10:30:00",
      gender: null,
      source: "iso",
    });
  });

  it("parses ISO datetime with explicit gender param (nam / nu / nữ)", () => {
    expect(parseBirthSlug("1988-06-05T23:30", "nam")).toEqual({
      birthDatetimeLocal: "1988-06-05T23:30:00",
      gender: "nam",
      source: "iso",
    });
    expect(parseBirthSlug("1988-06-05T23:30", "nu")).toEqual({
      birthDatetimeLocal: "1988-06-05T23:30:00",
      gender: "nữ",
      source: "iso",
    });
    expect(parseBirthSlug("1988-06-05T23:30", "NỮ")).toEqual({
      birthDatetimeLocal: "1988-06-05T23:30:00",
      gender: "nữ",
      source: "iso",
    });
    expect(parseBirthSlug("1988-06-05T23:30", "male")).toEqual({
      birthDatetimeLocal: "1988-06-05T23:30:00",
      gender: null,
      source: "iso",
    });
  });

  it("keeps parseBirthSlug pure on ISO branch and persists ?gender=nam / ?gender=nu on mount (updating existing profile)", async () => {
    const { vi } = await import("vitest");
    vi.resetModules();
    localStorage.clear();
    try {
      window.history.replaceState({}, "", "/?birth=1988-06-05T23:30&gender=nam");
      const { parseBirthSlug: parseIso, applyBirthFromUrlOnMount } = await import("./useBirthShare.js");
      const { activePerson } = await import("../stores/profileStore.js");
      // parseBirthSlug thuần khiết: không tự đọc window.location.href
      expect(parseIso("1995-08-15T10:30")).toEqual({
        birthDatetimeLocal: "1995-08-15T10:30:00",
        gender: null,
        source: "iso",
      });
      const applied = applyBirthFromUrlOnMount();
      expect(applied).toMatchObject({
        birthDatetimeLocal: "1988-06-05T23:30:00",
        gender: "nam",
        source: "iso",
      });
      expect(activePerson.value).toMatchObject({
        birth_datetime_local: "1988-06-05T23:30:00",
        gender: "nam",
      });
      // Mở lại cùng ngày giờ sinh nhưng đổi ?gender=nu (mô phỏng reload trang) → cập nhật gender hồ sơ URL sẵn có
      vi.resetModules();
      window.history.replaceState({}, "", "/?birth=1988-06-05T23:30&gender=nu");
      const { applyBirthFromUrlOnMount: applyReload } = await import("./useBirthShare.js");
      const { activePerson: activeReload } = await import("../stores/profileStore.js");
      const updated = applyReload();
      expect(updated?.gender).toBe("nữ");
      expect(activeReload.value?.gender).toBe("nữ");
    } finally {
      localStorage.clear();
      window.history.replaceState({}, "", "/");
    }
  });

  it("normalizes ?gender=nu to 'nữ' on ISO URL mount", async () => {
    const { vi } = await import("vitest");
    vi.resetModules();
    localStorage.clear();
    window.history.replaceState({}, "", "/?birth=1992-03-14T08:15&gender=nu");
    const { applyBirthFromUrlOnMount } = await import("./useBirthShare.js");
    const { activePerson } = await import("../stores/profileStore.js");
    const applied = applyBirthFromUrlOnMount();
    expect(applied).toMatchObject({
      birthDatetimeLocal: "1992-03-14T08:15:00",
      gender: "nữ",
      source: "iso",
    });
    expect(activePerson.value?.gender).toBe("nữ");
    expect(activePerson.value?.notes).toContain("liên kết chia sẻ ngày sinh");
    expect(activePerson.value?.notes).not.toContain("Profiles");
    localStorage.clear();
    window.history.replaceState({}, "", "/");
  });

  it("reuses and upgrades legacy 'Khách (từ URL)' profile without duplicating", async () => {
    const { vi } = await import("vitest");
    vi.resetModules();
    localStorage.clear();
    try {
      const { addPerson, activePersonId, persons, activePerson } = await import("../stores/profileStore.js");
      const legacy = addPerson({
        name: "👤 Khách (từ URL)",
        role: "other",
        gender: "nam",
        birth_year: 1990,
        birth_datetime_local: "1990-05-10T09:00:00",
        timezone: "Asia/Ho_Chi_Minh",
      });
      activePersonId.value = legacy.id;
      window.history.replaceState({}, "", "/?birth=1990-05-10-09-nu");
      const { applyBirthFromUrlOnMount, URL_DRIVEN_PERSON_NAME } = await import("./useBirthShare.js");
      const applied = applyBirthFromUrlOnMount();
      expect(applied?.gender).toBe("nữ");
      expect(persons.value.filter((p) => p.birth_datetime_local === "1990-05-10T09:00:00")).toHaveLength(1);
      expect(activePerson.value?.id).toBe(legacy.id);
      expect(activePerson.value?.name).toBe(URL_DRIVEN_PERSON_NAME);
      expect(activePerson.value?.gender).toBe("nữ");
    } finally {
      localStorage.clear();
      window.history.replaceState({}, "", "/");
    }
  });

  it("rejects empty / null", () => {
    expect(parseBirthSlug("")).toBeNull();
    expect(parseBirthSlug(null)).toBeNull();
    expect(parseBirthSlug(undefined)).toBeNull();
  });

  it("rejects malformed year", () => {
    expect(parseBirthSlug("95-08-15-10-nam")).toBeNull();
    expect(parseBirthSlug("19950-08-15-10-nam")).toBeNull();
  });

  it("rejects out-of-range month", () => {
    expect(parseBirthSlug("1995-13-15-10-nam")).toBeNull();
    expect(parseBirthSlug("1995-00-15-10-nam")).toBeNull();
  });

  it("rejects out-of-range hour", () => {
    expect(parseBirthSlug("1995-08-15-24-nam")).toBeNull();
  });

  it("rejects unknown gender token", () => {
    expect(parseBirthSlug("1995-08-15-10-male")).toBeNull();
    expect(parseBirthSlug("1995-08-15-10-xyz")).toBeNull();
  });

  it("parses dash-separated format with minutes and optional gender (YYYY-MM-DD-HH-MM[-nam|nu])", () => {
    expect(parseBirthSlug("1992-08-20-15-45-nu")).toEqual({
      birthDatetimeLocal: "1992-08-20T15:45:00",
      gender: "nữ",
      source: "kabala",
    });
    expect(parseBirthSlug("1992-08-20-15-45")).toEqual({
      birthDatetimeLocal: "1992-08-20T15:45:00",
      gender: null,
      source: "kabala",
    });
    expect(parseBirthSlug("1992-08-20-15-45", "nu")).toEqual({
      birthDatetimeLocal: "1992-08-20T15:45:00",
      gender: "nữ",
      source: "kabala",
    });
    expect(parseBirthSlug("1992-08-20-15-60-nu")).toBeNull();
  });

  it("rejects too few or too many segments", () => {
    expect(parseBirthSlug("1995-08-15")).toBeNull();
    expect(parseBirthSlug("1995-08-15-10-nam-extra")).toBeNull();
    expect(parseBirthSlug("1995-08-15-10-30-nam-extra")).toBeNull();
  });
});

describe("encodeBirthSlug", () => {
  it("encodes with male gender", () => {
    expect(encodeBirthSlug({
      birthDatetimeLocal: "1995-08-15T10:30:00",
      gender: "nam",
    })).toBe("1995-08-15-10-nam");
  });

  it("encodes with female gender as 'nu' (URL-safe ASCII)", () => {
    expect(encodeBirthSlug({
      birthDatetimeLocal: "1995-08-15T10:00:00",
      gender: "nữ",
    })).toBe("1995-08-15-10-nu");
  });

  it("encodes without gender", () => {
    expect(encodeBirthSlug({
      birthDatetimeLocal: "1995-08-15T10:00:00",
    })).toBe("1995-08-15-10");
  });

  it("returns null for malformed datetime", () => {
    expect(encodeBirthSlug({ birthDatetimeLocal: "" })).toBeNull();
    expect(encodeBirthSlug({ birthDatetimeLocal: "invalid" })).toBeNull();
    expect(encodeBirthSlug({})).toBeNull();
  });
});

describe("round-trip encode → parse", () => {
  it("preserves all fields for common cases", () => {
    const cases = [
      { birthDatetimeLocal: "1995-08-15T10:00:00", gender: "nam" },
      { birthDatetimeLocal: "2000-01-01T00:00:00", gender: "nữ" },
      { birthDatetimeLocal: "1985-12-31T23:00:00", gender: "nam" },
    ];
    for (const original of cases) {
      const slug = encodeBirthSlug(original);
      const parsed = parseBirthSlug(slug);
      expect(parsed.birthDatetimeLocal).toBe(original.birthDatetimeLocal);
      expect(parsed.gender).toBe(original.gender);
    }
  });

  it("buildShareLink preserves minutes, gender, and timezone for round-trip (Ca 396)", async () => {
    const { vi } = await import("vitest");
    vi.resetModules();
    localStorage.clear();
    try {
      window.history.replaceState({}, "", "/");
      const link = buildShareLink({
        birthDatetimeLocal: "1992-08-20T15:45",
        gender: "nữ",
        timezone: "Asia/Tokyo",
      });
      const parsedUrl = new URL(link);
      expect(parsedUrl.searchParams.get("birth")).toBe("1992-08-20T15:45");
      expect(parsedUrl.searchParams.get("gender")).toBe("nu");
      expect(parsedUrl.searchParams.get("tz")).toBe("Asia/Tokyo");

      window.history.replaceState({}, "", parsedUrl.search);
      const { applyBirthFromUrlOnMount } = await import("./useBirthShare.js");
      const { activePerson } = await import("../stores/profileStore.js");
      const applied = applyBirthFromUrlOnMount();
      expect(applied).toMatchObject({
        birthDatetimeLocal: "1992-08-20T15:45:00",
        gender: "nữ",
        timezone: "Asia/Tokyo",
        source: "iso",
      });
      expect(activePerson.value).toMatchObject({
        birth_datetime_local: "1992-08-20T15:45:00",
        gender: "nữ",
        timezone: "Asia/Tokyo",
      });

      // syncBirthInUrl chuyển sang hồ sơ giờ tròn: giữ kabala slug, dọn gender cũ, cập nhật tz
      syncBirthInUrl({
        birthDatetimeLocal: "1990-05-10T09:00:00",
        gender: "nam",
        timezone: "Etc/GMT-8",
      });
      const afterSwitch = new URL(window.location.href);
      expect(afterSwitch.searchParams.get("birth")).toBe("1990-05-10-09-nam");
      expect(afterSwitch.searchParams.get("gender")).toBeNull();
      expect(afterSwitch.searchParams.get("tz")).toBe("Etc/GMT-8");
    } finally {
      localStorage.clear();
      window.history.replaceState({}, "", "/");
    }
  });

  it("rejects numeric offset timezones (+07:00, -05:00) unsupported by Python ZoneInfo", async () => {
    const { vi } = await import("vitest");
    vi.resetModules();
    localStorage.clear();
    try {
      window.history.replaceState({}, "", "/");
      for (const badTz of ["+07:00", "-05:00", " +09:00 "]) {
        const link = buildShareLink({
          birthDatetimeLocal: "1992-08-20T15:45",
          gender: "nữ",
          timezone: badTz,
        });
        const parsedUrl = new URL(link);
        expect(parsedUrl.searchParams.get("tz")).toBeNull();
        expect(parsedUrl.searchParams.get("timezone")).toBeNull();
      }

      window.history.replaceState({}, "", "/?birth=1992-08-20T15:45&gender=nu&tz=%2B07%3A00");
      const { applyBirthFromUrlOnMount } = await import("./useBirthShare.js");
      const { activePerson } = await import("../stores/profileStore.js");
      const applied = applyBirthFromUrlOnMount();
      expect(applied?.timezone).toBeUndefined();
      expect(activePerson.value?.timezone).toBe("Asia/Ho_Chi_Minh");

      window.history.replaceState({}, "", "/?birth=1992-08-20T15:45&gender=nu&tz=Asia%2FTokyo");
      syncBirthInUrl({
        birthDatetimeLocal: "1992-08-20T15:45:00",
        gender: "nữ",
        timezone: "-05:00",
      });
      const afterSync = new URL(window.location.href);
      expect(afterSync.searchParams.get("tz")).toBeNull();
      expect(afterSync.searchParams.get("timezone")).toBeNull();
    } finally {
      localStorage.clear();
      window.history.replaceState({}, "", "/");
    }
  });
});
