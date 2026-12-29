#!/usr/bin/env python3
"""Tải bộ mẫu lịch sử công cộng độc lập N=600 (300 van_nghe + 300 quan_chinh_khoa) từ Wikidata chính thức.

Kiến trúc nhanh & bền (không bao giờ hit 429/timeout nặng):
1. `query.wikidata.org/sparql` lấy pool ứng viên theo từng (nhóm nghề, khoảng thế kỷ) với `wdt:P569`/`wdt:P570`
   (không dùng `FILTER NOT EXISTS` / subquery nặng trong SPARQL; lưu cache JSON tại thư mục tạm hệ điều hành).
2. `www.wikidata.org/w/api.php?action=wbgetentities` (50 Q-ID/lượt, rất nhanh) để xác minh chính xác 100%:
   * `P569` có `precision == 11` & lịch Dương `Q1985727` (Gregorian)
   * `P106` tách bạch tuyệt đối 2 lĩnh vực (`van_nghe` vs `quan_chinh_khoa`)
   * Lấy `peak_year` thật từ `P166/P585` (giải thưởng) hoặc `P39/P580` (nhận chức).
3. Cân bằng tuyệt đối đồng thời:
   * 2 lĩnh vực (`van_nghe`: 300, `quan_chinh_khoa`: 300)
   * 5 thời kỳ sinh (`1750-1799`, `1800-1849`, `1850-1899`, `1900-1924`, `1925-1949`): 60/lĩnh vực/thời kỳ
   * 10 Thiên Can năm sinh (`year % 10 = 0..9`): 6 người/ô `(lĩnh vực, thời kỳ, mod 10)` -> 30/lĩnh vực/Can!

Xuất: `docs/nghien-cuu-tu-vi/cohort-lich-su-600-wikidata.json`.
"""
from __future__ import annotations

import json
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EXISTING_100 = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-100-lien-vien.json"
OUT_JSON = ROOT / "docs" / "nghien-cuu-tu-vi" / "cohort-lich-su-600-wikidata.json"
CACHE_DIR = Path(tempfile.gettempdir()) / "wd_pool_cache"
SPARQL_URL = "https://query.wikidata.org/sparql"
WB_API_URL = "https://www.wikidata.org/w/api.php"
UA = "yi-tu-vi-research/1.0 (https://github.com/ozvietnam/yi-chronos; empirical-cohort)"

ERAS = [
    ("1750-1799", 1750, 1799, 10),
    ("1800-1849", 1800, 1849, 14),
    ("1850-1899", 1850, 1899, 18),
    ("1900-1924", 1900, 1924, 18),
    ("1925-1949", 1925, 1949, 14),
]

DOMAIN_OCCS = {
    "van_nghe": [
        ("Q36834", "composer"),
        ("Q1028181", "painter"),
        ("Q49757", "poet"),
        ("Q6625963", "novelist"),
        ("Q36180", "writer"),
    ],
    "quan_chinh_khoa": [
        ("Q169470", "physicist"),
        ("Q170790", "mathematician"),
        ("Q593644", "chemist"),
        ("Q189290", "military_officer"),
        ("Q82955", "politician"),
    ],
}

EXCL_OCC_QIDS = {
    "van_nghe": {"Q82955", "Q189290", "Q169470", "Q170790", "Q593644", "Q372436", "Q81096", "Q15296811"},
    "quan_chinh_khoa": {"Q36180", "Q49757", "Q36834", "Q1028181", "Q6625963", "Q2526255", "Q33999", "Q177220"},
}


def _sparql(query: str, retries: int = 3) -> list[dict]:
    data_bytes = urllib.parse.urlencode({"query": query}).encode("utf-8")
    for attempt in range(retries):
        try:
            req = urllib.request.Request(
                SPARQL_URL,
                data=data_bytes,
                headers={
                    "User-Agent": UA,
                    "Accept": "application/sparql-results+json",
                    "Content-Type": "application/x-www-form-urlencoded",
                },
            )
            with urllib.request.urlopen(req, timeout=55) as resp:
                return json.loads(resp.read().decode("utf-8"))["results"]["bindings"]
        except Exception as exc:
            print(f"  [sparql retry {attempt+1}/{retries}] {exc}", flush=True)
            time.sleep(3.0 * (attempt + 1))
    return []


def _wb_entities(qids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    for i in range(0, len(qids), 50):
        chunk = qids[i : i + 50]
        params = urllib.parse.urlencode({
            "action": "wbgetentities",
            "ids": "|".join(chunk),
            "props": "claims|labels|sitelinks",
            "languages": "en",
            "format": "json",
        })
        url = f"{WB_API_URL}?{params}"
        for attempt in range(3):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=30) as resp:
                    ents = json.loads(resp.read().decode("utf-8")).get("entities", {})
                out.update(ents)
                break
            except Exception as exc:
                print(f"  [wb retry {attempt+1}/3] {exc}", flush=True)
                time.sleep(2.0 * (attempt + 1))
        time.sleep(0.2)
    return out


def _parse_iso(val: str) -> str | None:
    if not val or val.startswith("-"):
        return None
    s = val.lstrip("+")
    try:
        return date.fromisoformat(s[:10]).isoformat()
    except ValueError:
        return None


def _load_existing_100() -> set[str]:
    raw = json.loads(EXISTING_100.read_text(encoding="utf-8"))
    return {r[1].strip().lower() for r in raw["historical_cohort_40"] + raw["additional_cohort_60"]}


def _fetch_occ_era(occ_qid: str, occ_label: str, y0: int, y1: int, min_sl: int, limit: int = 800) -> list[dict]:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cf = CACHE_DIR / f"{occ_qid}_{y0}_{y1}_{min_sl}.json"
    if cf.exists():
        return json.loads(cf.read_text(encoding="utf-8"))
    q = f"""
SELECT ?item ?itemLabel ?dob ?dod ?sl ?gender WHERE {{
  ?item wdt:P31 wd:Q5 ;
        wdt:P106 wd:{occ_qid} ;
        wdt:P569 ?dob ;
        wdt:P570 ?dod ;
        wikibase:sitelinks ?sl .
  OPTIONAL {{ ?item wdt:P21 ?gender . }}
  FILTER(?sl >= {min_sl})
  FILTER(?dob >= "{y0}-01-01T00:00:00Z"^^xsd:dateTime && ?dob <= "{y1}-12-31T23:59:59Z"^^xsd:dateTime)
  FILTER(?dod <= "2020-12-31T23:59:59Z"^^xsd:dateTime)
  SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
}}
LIMIT {limit}
"""
    rows = _sparql(q)
    parsed = []
    for r in rows:
        qid = r["item"]["value"].rsplit("/", 1)[-1]
        label = r.get("itemLabel", {}).get("value", "").strip()
        dob = _parse_iso(r.get("dob", {}).get("value", ""))
        dod = _parse_iso(r.get("dod", {}).get("value", ""))
        if not label or (label.startswith("Q") and label[1:].isdigit()) or not dob or not dod or dob.endswith("-01-01"):
            continue
        by, dy = int(dob[:4]), int(dod[:4])
        if not (y0 <= by <= y1) or dy <= by + 18 or dy > 2020:
            continue
        g_uri = r.get("gender", {}).get("value", "")
        parsed.append({
            "qid": qid,
            "name": label,
            "birth_date": dob,
            "death_year": dy,
            "gender": "nữ" if g_uri.endswith("Q6581072") else "nam",
            "occupation": occ_label,
            "year_mod_10": by % 10,
            "sitelinks": int(float(r["sl"]["value"])),
        })
    cf.write_text(json.dumps(parsed, ensure_ascii=False), encoding="utf-8")
    time.sleep(1.5)
    return parsed


def _inspect_entity_for_domain(ent: dict, domain: str) -> tuple[bool, int | None, str | None]:
    claims = ent.get("claims", {})
    # 1. Xác minh P569 precision == 11 và Gregorian Q1985727
    dob_claims = [c for c in claims.get("P569", []) if c.get("rank") != "deprecated"]
    if not dob_claims:
        return False, None, None
    pref = [c for c in dob_claims if c.get("rank") == "preferred"] or dob_claims
    dv = pref[0].get("mainsnak", {}).get("datavalue", {}).get("value")
    if not isinstance(dv, dict):
        return False, None, None
    if dv.get("precision") != 11 or not str(dv.get("calendarmodel", "")).endswith("Q1985727"):
        return False, None, None

    # 2. Tách bạch tuyệt đối nghề nghiệp
    occs = set()
    for c in claims.get("P106", []):
        v = c.get("mainsnak", {}).get("datavalue", {}).get("value")
        if isinstance(v, dict) and v.get("id"):
            occs.add(v["id"])
    if occs & EXCL_OCC_QIDS[domain]:
        return False, None, None

    # 3. Trích peak_year thật từ P166/P585 (award) hoặc P39/P580 (office)
    best_award = None
    for c in claims.get("P166", []):
        for pq in c.get("qualifiers", {}).get("P585", []):
            tv = pq.get("datavalue", {}).get("value", {})
            if isinstance(tv, dict) and tv.get("time", "").startswith("+") and tv["time"][1:5].isdigit():
                yr = int(tv["time"][1:5])
                best_award = yr if best_award is None else min(best_award, yr)
    if best_award is not None:
        return True, best_award, "award_P166"

    best_office = None
    for c in claims.get("P39", []):
        for pq in c.get("qualifiers", {}).get("P580", []):
            tv = pq.get("datavalue", {}).get("value", {})
            if isinstance(tv, dict) and tv.get("time", "").startswith("+") and tv["time"][1:5].isdigit():
                yr = int(tv["time"][1:5])
                best_office = yr if best_office is None else min(best_office, yr)
    if best_office is not None:
        return True, best_office, "office_P39"

    return True, None, None


def main() -> None:
    t0 = time.time()
    ex_names = _load_existing_100()
    selected: list[dict] = []
    seen_qids: set[str] = set()
    seen_names: set[str] = set(ex_names)

    for domain in ("van_nghe", "quan_chinh_khoa"):
        for era_name, y0, y1, min_sl in ERAS:
            pool_m10: dict[int, list[dict]] = defaultdict(list)
            local_seen: set[str] = set()
            print(f"[fetch] {domain} | {era_name}", flush=True)
            for occ_qid, occ_label in DOMAIN_OCCS[domain]:
                # Chỉ kéo 4 nghề đầu tiên trước nếu đủ, tiết kiệm thời gian
                if occ_label in ("writer", "politician") and all(len(pool_m10[m]) >= 18 for m in range(10)):
                    continue
                lim = 900 if occ_label in ("writer", "politician", "military_officer") else 500
                rows = _fetch_occ_era(occ_qid, occ_label, y0, y1, min_sl, limit=lim)
                print(f"  {occ_label}: {len(rows)} rows", flush=True)
                for r in rows:
                    if r["qid"] in seen_qids or r["qid"] in local_seen or r["name"].lower() in seen_names:
                        continue
                    local_seen.add(r["qid"])
                    pool_m10[r["year_mod_10"]].append({**r, "domain": domain, "era": era_name})

            # Lọc top ứng viên mỗi mod10 bằng wbgetentities (rất nhanh!)
            all_cands: list[dict] = []
            for m10 in range(10):
                # Ưu tiên đa dạng nghề trước khi cắt 20 ứng viên/mod10
                by_occ: dict[str, list[dict]] = defaultdict(list)
                for c in sorted(pool_m10[m10], key=lambda x: (-x["sitelinks"], x["qid"])):
                    by_occ[c["occupation"]].append(c)
                rr: list[dict] = []
                for k in range(12):
                    for ol in by_occ:
                        if k < len(by_occ[ol]):
                            rr.append(by_occ[ol][k])
                all_cands.extend(rr[:24])

            print(f"  [wb] verify {len(all_cands)} Q-IDs for {domain} {era_name}...", flush=True)
            ents = _wb_entities([c["qid"] for c in all_cands])
            verified_m10: dict[int, list[dict]] = defaultdict(list)
            for c in all_cands:
                ent = ents.get(c["qid"])
                if not ent:
                    continue
                ok, pk_yr, pk_src = _inspect_entity_for_domain(ent, domain)
                if not ok:
                    continue
                by = int(c["birth_date"][:4])
                if pk_yr is not None and not (by + 15 <= pk_yr <= c["death_year"]):
                    pk_yr, pk_src = None, None
                verified_m10[c["year_mod_10"]].append({**c, "peak_year": pk_yr, "peak_source": pk_src})

            picked = 0
            for m10 in range(10):
                # Ưu tiên người có peak_year thật + sitelinks cao + tối đa 3/nghề
                cands_ok = sorted(verified_m10[m10], key=lambda x: (x["peak_year"] is None, -x["sitelinks"], x["qid"]))
                chosen: list[dict] = []
                occ_cnt: Counter[str] = Counter()
                for c in cands_ok:
                    if len(chosen) >= 6:
                        break
                    if occ_cnt[c["occupation"]] >= 3 or c["qid"] in seen_qids or c["name"].lower() in seen_names:
                        continue
                    chosen.append(c)
                    occ_cnt[c["occupation"]] += 1
                if len(chosen) < 6:
                    for c in cands_ok:
                        if len(chosen) >= 6:
                            break
                        if c["qid"] in seen_qids or c["name"].lower() in seen_names or c in chosen:
                            continue
                        chosen.append(c)
                if len(chosen) < 6:
                    raise RuntimeError(f"Thiếu mẫu sạch {domain} {era_name} mod10={m10}: {len(chosen)}/6 (ok={len(cands_ok)}, raw={len(pool_m10[m10])})")
                for c in chosen:
                    seen_qids.add(c["qid"])
                    seen_names.add(c["name"].lower())
                    selected.append(c)
                picked += len(chosen)
            print(f"  => selected {picked}/60 for {domain} {era_name}", flush=True)

    assert len(selected) == 600
    n_pk = sum(1 for c in selected if c["peak_year"] is not None)
    payload = {
        "meta": {
            "source": "Wikidata SPARQL + wbgetentities (public historical figures, deceased <= 2020, Gregorian P569 precision=11, cross-domain occupations excluded)",
            "fetched_at": date.today().isoformat(),
            "n_total": len(selected),
            "n_with_peak_year": n_pk,
            "disjoint_from_cohort_100": True,
            "excludes_jan1_placeholders": True,
            "balance_checks": {
                "by_domain": dict(Counter(c["domain"] for c in selected)),
                "by_era_and_domain": {e[0]: dict(Counter(c["domain"] for c in selected if c["era"] == e[0])) for e in ERAS},
                "by_year_mod_10_and_domain": {str(m): dict(Counter(c["domain"] for c in selected if c["year_mod_10"] == m)) for m in range(10)},
                "by_occupation": dict(Counter(c["occupation"] for c in selected)),
                "by_gender_and_domain": {d: dict(Counter(c["gender"] for c in selected if c["domain"] == d)) for d in ("van_nghe", "quan_chinh_khoa")},
            },
        },
        "people": selected,
    }
    OUT_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[done] Wrote {OUT_JSON} ({len(selected)} records, {n_pk} with peak_year, {time.time()-t0:.1f}s).", flush=True)


if __name__ == "__main__":
    main()
