"""Tách lời quẻ, lời Tượng và 384 lời hào từ «Kinh Dịch trọn bộ» của Ngô Tất Tố thành data/kinh_dich/loi_kinh.json.

Nguồn chữ: data/yi_publishing/doc_gg/kinh-dich-tron-bo-ngo-tat-to/trang.jsonl (không vào git). Chạy lại: python scripts/tach_loi_kinh.py
Chữ Hán lấy từ bảng «易經卦爻詳解» của gói ichingshifa (pip), so với chữ Hán in trong sách. Chỗ sửa nằm ở data/kinh_dich/sua_loi_kinh.json."""
from __future__ import annotations

import importlib.util
import json
import pickle
import re
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC))
SACH = GOC / "data/yi_publishing/doc_gg/kinh-dich-tron-bo-ngo-tat-to/trang.jsonl"
RA = GOC / "data/kinh_dich/loi_kinh.json"
SUA = GOC / "data/kinh_dich/sua_loi_kinh.json"
MOC = r"^D[iịỉ]ch\s*(âm|ám|âni|ngh\S*)"
VI_TRI = {"đầu": 1, "hai": 2, "ba": 3, "tư": 4, "bốn": 4, "năm": 5, "trên": 6, "sơ": 1, "nhị": 2, "tam": 3, "tứ": 4, "ngũ": 5, "thượng": 6}
HET = re.compile(r"^(G\S{2,3}\s*NGH|Gi[aả]i ngh|I?L[OỜ]I KINH|Truy[eệ]n (c[uủ]a )?Tr|B[aả]n ngh[iĩ]a c|KINH D[IỊ]CH|QU[EẺ] )")


def _gon(t: str) -> str:
    t = re.sub(r"\[\d+\]", "", re.sub(r"\s+", " ", t))
    return re.sub(r"\s+([,.;:!?])", r"\1", t).strip(" -–.,") .strip()


def doc_khoi() -> tuple[list[tuple], list[int]]:
    """[(trang, hán, âm, nghĩa)] và trang bắt đầu của 64 quẻ."""
    dong, dau = [], []
    for o in map(json.loads, SACH.read_text(encoding="utf-8").splitlines()):
        for l in unicodedata.normalize("NFC", o["chu"] or "").split("\n"):
            l = l.strip()
            if l and "thuviensach" not in l:
                dong.append((o["trang_pdf"], l))
                if o["trang_pdf"] >= 60 and re.match(r"^QU[EẺ] [A-ZĐÀ-Ỹ ]{2,20}\W*$", l):
                    dau.append(len(dong) - 1)
    khoi, i = [], 0
    while i < len(dong):
        if not re.match(MOC, dong[i][1]):
            i += 1
            continue
        j, phan = i, []
        while j < len(dong) and j - i < 40 and not HET.match(dong[j][1]):
            if re.match(MOC, dong[j][1]):
                phan.append("")
            phan[-1] += " " + dong[j][1]
            j += 1
        h, han = i - 1, []
        while h >= 0 and re.search(r"[\u2e80-\u9fff\uf900-\ufaff]", dong[h][1]):
            han.insert(0, dong[h][1])
            h -= 1
        phan = [re.sub(MOC + r"[ .\-–:]*", "", p.strip()) for p in phan]
        if len(phan) >= 2:
            khoi.append((i, dong[i][0], unicodedata.normalize("NFKC", " ".join(han)), phan[0], " ".join(phan[1:])))
        i = j
    return khoi, dau


def hao_cua(am: str, nghia: str) -> tuple[int, str] | None:
    m = re.match(r"^\W*Hào\s+(Chín|Sáu)\s+(Đầu|Hai|Ba|Tư|Bốn|Năm|Trên)", nghia, re.I)
    if m:
        return VI_TRI[m[2].lower()], "9" if m[1].lower() == "chín" else "6"
    m = re.match(r"^\W*(Sơ|Thượng)\s+(cửu|lục)\b", am, re.I) or re.match(r"^\W*(cửu|lục)\s+(nhị|tam|tứ|ngũ)\b", am, re.I)
    if not m or "viết" in am[:22]:
        return None
    x = [t.lower() for t in m.groups()]
    return next(VI_TRI[t] for t in x if t in VI_TRI), "9" if "cửu" in x else "6"


def tach() -> dict[int, dict]:
    khoi, dau = doc_khoi()
    assert len(dau) == 64, len(dau)
    ra = {}
    for q, a in enumerate(dau, 1):
        b = dau[q] if q < 64 else 10**9
        x, dang = {"que": [], "tuong": [], **{v: [] for v in range(1, 7)}}, "que"
        for k in (k for k in khoi if a < k[0] < b):
            h = hao_cua(k[3], k[4])
            if h:
                dang = "nho" if x[h[0]] else h[0]
            elif "彖" in k[2][:4] or re.match(r"^\W*(Lời )?Tho[aá]n", k[3], re.I) or re.match(r"^\W*(Lời )?Thoán", k[4], re.I):
                dang = "nho"
            elif re.match(r"^\W*T[uư][oợơ]ng vi[eế]t", k[3], re.I) or re.match(r"^\W*Lời Tượng", k[4], re.I):
                dang = "tuong" if not x["tuong"] else "nho"
            elif re.match(r"^\W*Dụng ", k[3]) or (q == 1 and dang == "tuong"):
                dang = "nho"
            if dang != "nho":
                x[dang].append(k)
        ra[q] = x
    return ra


def kinh_han() -> dict[int, dict[int, str]]:
    from core.hexagram import list_hexagrams
    P = importlib.util.find_spec("ichingshifa").submodule_search_locations[0]
    bang = pickle.loads(Path(P, "data.pkl").read_bytes())["易經卦爻詳解"]
    thu = "乾坤屯蒙需訟師比小畜履泰否同人大有謙豫隨蠱臨觀噬嗑賁剝復无妄大畜頤大過坎離咸恆遯大壯晉明夷家人睽蹇解損益夬姤萃升困井革鼎震艮漸歸妹豐旅巽兌渙節中孚小過既濟未濟"
    ten, i = [], 0
    while i < len(thu):
        n = 2 if thu[i:i + 2] in ("小畜", "同人", "大有", "噬嗑", "无妄", "大畜", "大過", "大壯", "明夷", "家人", "歸妹", "中孚", "小過", "既濟", "未濟") else 1
        ten.append(thu[i:i + n])
        i += n
    assert len(ten) == 64 == len(list_hexagrams())
    thay = {"无妄": "無妄", "恆": "恒", "遯": "遁", "兌": "兑"}
    return {q: bang.get(t) or bang[thay[t]] for q, t in enumerate(ten, 1)}


def dung() -> dict:
    from core.hexagram import list_hexagrams
    hs = {h.king_wen_index: h for h in list_hexagrams()}
    so = json.loads(SUA.read_text(encoding="utf-8"))
    sua, them = so["sua"], so["them"]
    han, ra = kinh_han(), []
    for khoa, cac in so["sua_han"].items():
        q, k = khoa.split(".")
        i = 0 if k == "que" else int(k)
        for cu, moi in cac:
            assert han[int(q)][i].count(cu) == 1, (khoa, cu, han[int(q)][i])
            han[int(q)][i] = han[int(q)][i].replace(cu, moi).strip()
    for q, x in tach().items():
        def muc(k, h):
            am, ng = _gon(" ".join(b[3] for b in k)), _gon(" ".join(b[4] for b in k))
            am = re.sub(r"^\W*(Sơ|Sở|Cử\w*|Cửu|Lục|Lạc|Lọc|Thượng)\s+(Cửu|Cứu|Lục|Nh\w+|Tam|T\w{0,2}|Ng\w+)\s*[:;,]\s*", "", am, flags=re.I)
            ng = re.sub(r"^\W*Hào\s+(Chín|Sáu)\s+\w+\s*[:;,.]?\s*", "", ng, flags=re.I)
            return {"han": h, "am": am, "nghia": ng[:1].upper() + ng[1:], "trang": k[0][1] if k else None}
        r = {"so": q, "ten": hs[q].name_vi, "que": muc(x["que"], re.sub(r"\s+", "", han[q][0])), "tuong": muc(x["tuong"], None),
             "hao": {str(v): muc(x[v], re.sub(r"^\W*[初上九六][九六二三四五][，：:﹕]\s*", "", re.sub(r"\s+", "", han[q][v]))) for v in range(1, 7)}}
        r["tuong"].pop("han")
        for k, m in {"que": r["que"], "tuong": r["tuong"], **r["hao"]}.items():
            if f"{q}.{k}" in them:
                assert not m["nghia"], (q, k)
                m.update({t: them[f"{q}.{k}"][t] for t in ("am", "nghia", "trang")})
            for truong, (cu, moi) in ((t, s[:2]) for t, *s in sua.get(f"{q}.{k}", [])):
                assert cu and m[truong].count(cu) == 1, (q, k, truong, cu, m[truong])
                m[truong] = m[truong].replace(cu, moi)
        ra.append(r)
    return {"nguon": "Ngô Tất Tố, «Kinh Dịch trọn bộ»; số trang theo tệp số hoá trong thư viện", "que": ra}


if __name__ == "__main__":
    kq = dung()
    RA.parent.mkdir(parents=True, exist_ok=True)
    RA.write_text(json.dumps(kq, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    thieu = [(r["so"], k) for r in kq["que"] for k, m in {"que": r["que"], "tuong": r["tuong"], **r["hao"]}.items() if not m["nghia"]]
    print("đã ghi", RA, "| thiếu", thieu)
