#!/usr/bin/env python3
"""Trích lớp chữ có sẵn của sách trong thư viện về một khuôn theo trang (trang.jsonl), không gọi máy đọc nào.

Bài học MarkItDown (12/05): sách đã có lớp chữ thì đừng quét lại. Tệp này làm ba việc:
  kiem-ke   đọc sổ sách (`books.json`), lấy mẫu ba trang mỗi cuốn, xếp loại: `quet` (không có lớp chữ, phải đưa máy
            đọc), `chu_viet`, `chu_viet_vni` / `chu_viet_tcvn3` (lớp chữ gõ bằng bộ mã cũ, giải mã được),
            `chu_han` (kể cả sách song ngữ Hán – Việt), `it_chu`, `khong_pdf` (doc / docx).
  trich     với cuốn có lớp chữ dùng được: `pdftotext` cả cuốn, cắt theo dấu sang trang, ghi
            <ra>/<tên-sách>/trang.jsonl, mỗi dòng {"trang_pdf", "chu", "nguon": "lop_chu"}. Tệp docx đọc thẳng XML,
            tệp doc nhờ `textutil` của macOS; hai loại này không có trang nên chia theo khối chừng 3.000 ký tự và ghi
            "trang_pdf": null, "khoi": số thứ tự.
            Lớp chữ gõ bằng bộ mã cũ thì giải mã bằng bảng tra cố định (`giai_ma`), theo từng trang: VNI (hai ký tự một
            chữ, "TÖÛ VI" = "TỬ VI") và TCVN3 (một ký tự một chữ, "Thiªn ViÖt" = "Thiên Việt"). Không đoán: ký tự không có
            trong bảng thì để nguyên. Đối chứng bằng bản hai máy Google đọc cùng trang (xem ADR-0010).
  muc-luc   gom mọi cuốn đã có trang.jsonl (trích lớp chữ hoặc máy đọc) thành MUC-LUC.md và muc_luc.json.

Đã cân nhắc: MarkItDown (đang dùng ở engine/yi_lexicon/restoration) cho cả cuốn thành một tệp Markdown, mất số trang;
ở đây cần số trang để ghi nguồn cho từng thuật ngữ nên dùng `pdftotext` của poppler (đã cài sẵn) theo từng trang.

Dùng:
  .venv/bin/python3 scripts/trich_lop_chu.py kiem-ke --ra data/yi_publishing/doc_gg/kiem_ke.json
  .venv/bin/python3 scripts/trich_lop_chu.py trich --kiem-ke data/yi_publishing/doc_gg/kiem_ke.json --ra data/yi_publishing/doc_gg
  .venv/bin/python3 scripts/trich_lop_chu.py muc-luc --ra data/yi_publishing/doc_gg
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
import unicodedata
import zipfile
import zlib
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
DAU_VIET = set("ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệịỉĩọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ")
# Chữ chỉ có trong Unicode dựng sẵn của tiếng Việt: lớp chữ gõ bằng bộ mã cũ không bao giờ sinh ra các chữ này.
CHI_UNICODE = set("ăđơưạảấầẩẫậắằẳẵặẹẻẽếềểễệịỉĩọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹ")
# Ký hiệu chỉ hiện ra khi lớp chữ TCVN3 bị đọc như Unicode ("Thiªn", "®¸nh", "L−¬ng").
DAU_TCVN3 = set("µ¸¶·¹¨»¾¼½©®ª«¬−")


def _bang_vni() -> tuple[dict[str, str], dict[str, str]]:
    """Bảng VNI: (cặp nguyên âm + dấu → một chữ, ký tự lẻ → một chữ). Chỉ ghi dạng chữ thường."""
    dau = {"ù": "\u0301", "ø": "\u0300", "û": "\u0309", "õ": "\u0303", "ï": "\u0323"}  # sắc huyền hỏi ngã nặng
    cap = {}
    for goc, la in (("a", "a"), ("e", "e"), ("o", "o"), ("u", "u"), ("y", "y"), ("ô", "ơ"), ("ö", "ư")):
        for k, d in dau.items():
            cap[goc + k] = unicodedata.normalize("NFC", la + d)
    mu = {"â": "", "á": "\u0301", "à": "\u0300", "å": "\u0309", "ã": "\u0303", "ä": "\u0323"}  # â ấ ầ ẩ ẫ ậ
    for goc, la in (("a", "â"), ("e", "ê"), ("o", "ô")):
        for k, d in mu.items():
            cap[goc + k] = unicodedata.normalize("NFC", la + d)
    for k, d in {"ê": "", "é": "\u0301", "è": "\u0300", "ú": "\u0309", "ü": "\u0303", "ë": "\u0323"}.items():  # ă ắ ằ ẳ ẵ ặ
        cap["a" + k] = unicodedata.normalize("NFC", "ă" + d)
    le = {"ñ": "đ", "ö": "ư", "ô": "ơ", "æ": "ỉ", "ó": "ĩ", "ò": "ị", "î": "ỵ"}
    return cap, le


VNI_CAP, VNI_LE = _bang_vni()
VNI_DAU = set("ùøûõïâáàåãäêéèúüë")
# TCVN3 (ABC): mỗi ký tự một chữ. Viết thành từng cặp "ký tự cũ + chữ đúng" để không lệch hàng.
TCVN3 = {c[0]: c[1] for c in (
    "µà ¸á ¶ả ·ã ¹ạ ¨ă »ằ ¾ắ ¼ẳ ½ẵ Æặ ©â Çầ Êấ Èẩ Éẫ Ëậ ®đ Ìè Ðé Îẻ Ïẽ Ñẹ ªê Òề Õế Óể Ôễ Öệ ×ì Ýí Øỉ Üĩ Þị "
    "ßò ãó áỏ âõ äọ «ô åồ èố æổ çỗ éộ ¬ơ êờ íớ ëở ìỡ îợ ïù óú ñủ òũ ôụ \xadư −ư õừ øứ öử ÷ữ ùự úỳ ýý ûỷ üỹ þỵ "
    "¡Ă ¢Â §Đ £Ê ¤Ô ¥Ơ ¦Ư").split()}
assert len(TCVN3) == 75


def doan_ma(chu: str) -> str:
    """Đoán bộ mã của một trang lớp chữ: "unicode", "vni" hoặc "tcvn3"."""
    uni = sum(c in CHI_UNICODE for c in chu.lower())
    tcvn = sum(c in DAU_TCVN3 for c in chu)
    vni = sum(1 for a, b in zip(chu, chu[1:]) if a.lower() in "aeiouyôö" and b.lower() in VNI_DAU) + sum(c in "ñÑöÖ" for c in chu)
    if max(vni, tcvn) <= 3 or uni >= max(vni, tcvn):
        return "unicode"
    return "vni" if vni >= tcvn else "tcvn3"


def giai_ma_vni(chu: str) -> str:
    ra, i = [], 0
    while i < len(chu):
        c = chu[i]
        d = chu[i + 1] if i + 1 < len(chu) else ""
        moi = VNI_CAP.get(c.lower() + d.lower()) if d and d.lower() in VNI_DAU else None
        if moi:
            ra.append(moi.upper() if c.isupper() else moi)
            i += 2
            continue
        moi = VNI_LE.get(c.lower())
        ra.append((moi.upper() if c.isupper() else moi) if moi else c)
        i += 1
    return "".join(ra)


# Chữ Latin có dấu mà tiếng Việt không dùng: còn sót sau khi giải mã nghĩa là giải nhầm bảng.
CHU_LA = set("äåæçëîïñöøûüþÿðÄÅÆÇËÎÏÑÖØÛÜÞÐßµ¶¸¹¨¼½¾ª¬")


def _chu_la(chu: str) -> int:
    return sum(c in CHU_LA for c in chu)


def _giai_theo(chu: str, ma: str) -> str:
    return giai_ma_vni(chu) if ma == "vni" else "".join(TCVN3.get(c, c) for c in chu)


def giai_ma(chu: str, ma_sach: str | None = None) -> tuple[str, str]:
    """Giải mã một trang theo bộ mã đoán được. Trả (chữ Unicode dựng sẵn, tên bộ mã).

    Trang quá ít chữ để tự đoán (trang chỉ có đề mục) thì theo bộ mã của cả cuốn (`ma_sach`), miễn là trang ấy không
    có chữ nào chỉ Unicode mới có."""
    ma = doan_ma(chu)
    if ma == "unicode" and ma_sach and not any(c in CHI_UNICODE for c in chu.lower()):
        ma = ma_sach
    if ma in ("vni", "tcvn3"):
        # Một trang có thể in bằng hai phông: thân trang một bộ mã, dòng đầu trang bộ mã kia. Dòng nào giải theo bộ mã của
        # trang mà còn sót từ hai chữ lạ trở lên, trong khi giải theo bộ mã kia thì sạch, là dòng của bộ mã kia.
        kia = "tcvn3" if ma == "vni" else "vni"
        dong = []
        for d in chu.split("\n"):
            a = _giai_theo(d, ma)
            if _chu_la(a) >= 2:
                b = _giai_theo(d, kia)
                if _chu_la(b) == 0:
                    a = b
            dong.append(a)
        chu = "\n".join(dong)
    return unicodedata.normalize("NFC", chu), ma

HAN = re.compile(r"[\u3400-\u9fff]")
CO_KHOI = 3000


def ten_tep(ten: str) -> str:
    """Tên thư mục: bỏ dấu, chữ thường, nối bằng gạch ngang."""
    s = unicodedata.normalize("NFD", unicodedata.normalize("NFC", ten).replace("đ", "d").replace("Đ", "D"))
    s = "".join(c for c in s if not unicodedata.combining(c)).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "khong-ten"


def xep_loai(chu: str) -> str:
    """Xếp loại một mẫu chữ lấy từ lớp chữ của PDF."""
    chu = unicodedata.normalize("NFC", chu)
    co = [c for c in chu if not c.isspace()]
    if len(co) < 150:
        return "quet"
    chu, ma = giai_ma(chu)
    han = len(HAN.findall(chu))
    viet = sum(c in DAU_VIET for c in chu.lower())
    if han > 100 and han > viet // 4:
        return "chu_han"
    if viet > 60:
        return "chu_viet" if ma == "unicode" else "chu_viet_" + ma
    return "it_chu"


def so_trang(pdf: Path) -> int:
    ra = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, timeout=60).stdout
    m = re.search(r"Pages:\s+(\d+)", ra)
    return int(m.group(1)) if m else 0


def chu_pdf(pdf: Path, dau: int | None = None, cuoi: int | None = None) -> list[str]:
    """Lớp chữ của PDF, mỗi phần tử một trang (theo dấu sang trang của pdftotext)."""
    lenh = ["pdftotext", "-enc", "UTF-8"]
    if dau:
        lenh += ["-f", str(dau), "-l", str(cuoi or dau)]
    ra = subprocess.run([*lenh, str(pdf), "-"], capture_output=True, text=True, timeout=900).stdout
    trang = ra.split("\f")
    return trang[:-1] if trang and not trang[-1].strip() else trang


def chu_docx(tep: Path) -> str:
    xml = zipfile.ZipFile(tep).read("word/document.xml").decode("utf-8", "replace")
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>|<w:br/>", " ", xml)
    return re.sub(r"<[^>]+>", "", xml).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')


def chu_doc(tep: Path) -> str:
    ra = subprocess.run(["textutil", "-convert", "txt", "-stdout", str(tep)], capture_output=True, text=True, timeout=300)
    return ra.stdout if ra.returncode == 0 else ""


def chia_khoi(chu: str, co: int = CO_KHOI) -> list[str]:
    """Chia văn bản không có trang thành khối chừng `co` ký tự, cắt ở chỗ xuống dòng."""
    khoi, hien = [], ""
    for dong in chu.split("\n"):
        if hien and len(hien) + len(dong) > co:
            khoi.append(hien)
            hien = ""
        hien += dong + "\n"
    if hien.strip():
        khoi.append(hien)
    return khoi


def xep_tep(duong: Path) -> tuple[int, str]:
    """(số trang, loại) của một tệp sách: PDF thì đọc thử ba trang ở 1/5, 1/2, 4/5 cuốn; tệp khác là `khong_pdf`."""
    if duong.suffix.lower() != ".pdf":
        return 0, "khong_pdf"
    n = so_trang(duong)
    mau = "".join(chu_pdf(duong, t, t)[0] if chu_pdf(duong, t, t) else "" for t in sorted({max(1, n // 5), max(1, n // 2), max(1, 4 * n // 5)})) if n else ""
    return n, xep_loai(mau)


def lenh_kiem_ke(a) -> int:
    sach = json.loads(a.so_sach.read_text(encoding="utf-8"))["books"]
    ra, da_co = [], set()
    for s in sach:
        if s.get("deleted"):
            continue
        duong = GOC / (s.get("pdf_path") or "")
        muc = {"book_id": s.get("book_id"), "ten": unicodedata.normalize("NFC", s.get("title_vi") or ""), "tac_gia": s.get("author") or "", "tep": s.get("pdf_path") or "",
               "ngon": s.get("language") or "", "trang": 0, "loai": "khong_thay_tep"}
        goc_ten = ten_tep(muc["ten"])
        muc["thu_muc"] = goc_ten if goc_ten not in da_co else f"{goc_ten}-{len(da_co)}"
        da_co.add(muc["thu_muc"])
        if s.get("pdf_path") and duong.exists():
            n, loai = xep_tep(duong)
            muc.update(trang=n, loai=loai)
        ra.append(muc)
    # Tệp có trên đĩa mà sổ sách chưa ghi: vẫn kiểm kê (ghi `ngoai_so`), để biết thư viện thật có gì.
    trong_so = {unicodedata.normalize("NFC", m["tep"]) for m in ra if m["tep"]}
    for thu_muc in getattr(a, "them_thu_muc", None) or []:
        for duong in sorted(p for p in thu_muc.rglob("*") if p.suffix.lower() in (".pdf", ".docx", ".doc") and not p.name.startswith(".")):
            tep = unicodedata.normalize("NFC", str(duong.relative_to(GOC)) if duong.is_relative_to(GOC) else str(duong))
            if tep in trong_so:
                continue
            ten = unicodedata.normalize("NFC", duong.stem)
            goc_ten = ten_tep(ten)
            if len(goc_ten) < 4 or goc_ten == ten_tep(""):  # tên tệp toàn chữ Hán: không còn gì sau khi bỏ dấu
                goc_ten = f"tep-{zlib.crc32(ten.encode('utf-8')):08x}"
            n, loai = xep_tep(duong)
            muc = {"book_id": None, "ten": ten, "tac_gia": "", "tep": tep, "ngon": "", "trang": n, "loai": loai, "ngoai_so": True,
                   "thu_muc": goc_ten if goc_ten not in da_co else f"{goc_ten}-{len(da_co)}"}
            da_co.add(muc["thu_muc"])
            trong_so.add(tep)
            ra.append(muc)
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    a.ra.write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
    dem = {}
    for m in ra:
        d = dem.setdefault(m["loai"] + ("_ngoai_so" if m.get("ngoai_so") else ""), [0, 0])
        d[0] += 1
        d[1] += m["trang"]
    print(json.dumps({k: {"cuon": v[0], "trang": v[1]} for k, v in sorted(dem.items())}, ensure_ascii=False))
    return 0


def lenh_trich(a) -> int:
    kk = json.loads(a.kiem_ke.read_text(encoding="utf-8"))
    tong = {"cuon": 0, "trang": 0, "ky_tu": 0, "bo_qua": 0}
    for m in kk:
        duong = GOC / m["tep"]
        if getattr(a, "chi_moi", False) and (a.ra / m["thu_muc"] / "trang.jsonl").exists():
            continue
        if m["loai"].startswith(("chu_viet", "chu_han", "it_chu")):
            trang = []
            tho = chu_pdf(duong)
            dem_ma = [doan_ma(t) for t in tho]
            ma_sach = max(("vni", "tcvn3"), key=dem_ma.count) if sum(x != "unicode" for x in dem_ma) > len(tho) / 2 else None
            for i, t in enumerate(tho):
                chu, ma = giai_ma(t, ma_sach)
                trang.append({"trang_pdf": i + 1, "chu": chu.strip(), "nguon": "lop_chu", **({"ma": ma} if ma != "unicode" else {})})
        elif m["loai"] == "khong_pdf":
            chu = chu_docx(duong) if duong.suffix.lower() == ".docx" else chu_doc(duong)
            trang = []
            for i, t in enumerate(chia_khoi(chu)):
                chu_k, ma = giai_ma(t)
                trang.append({"trang_pdf": None, "khoi": i + 1, "chu": chu_k.strip(), "nguon": "lop_chu", **({"ma": ma} if ma != "unicode" else {})})
        else:
            tong["bo_qua"] += 1
            continue
        if not any(t["chu"] for t in trang):
            tong["bo_qua"] += 1
            continue
        thu_muc = a.ra / m["thu_muc"]
        thu_muc.mkdir(parents=True, exist_ok=True)
        (thu_muc / "trang.jsonl").write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in trang) + "\n", encoding="utf-8")
        ma_cu = sorted({t["ma"] for t in trang if t.get("ma")})
        (thu_muc / "sach.json").write_text(json.dumps({**m, "nguon": "lop_chu", "ma_cu": ma_cu, "trang_ma_cu": sum(1 for t in trang if t.get("ma"))},
                                                      ensure_ascii=False, indent=1), encoding="utf-8")
        tong["trang_ma_cu"] = tong.get("trang_ma_cu", 0) + sum(1 for t in trang if t.get("ma"))
        tong["cuon"] += 1
        tong["trang"] += len(trang)
        tong["ky_tu"] += sum(len(t["chu"]) for t in trang)
    print(json.dumps(tong, ensure_ascii=False))
    return 0


def doc_jsonl(tep: Path) -> list[dict]:
    return [json.loads(d) for d in tep.read_text(encoding="utf-8").split("\n") if d.strip()]


def ghep_trang(lop: list[dict], may: list[dict], it: int = 25) -> tuple[list[dict], int]:
    """Cuốn chỉ có lớp chữ ở một phần số trang, phần còn lại là ảnh quét: trang nào lớp chữ có dưới `it` từ mà máy đọc
    ra từ `it` từ trở lên thì lấy chữ máy đọc (giữ nhãn nguồn của máy). Trang đã lấy từ máy ở lần ghép trước thì làm tươi
    theo bản máy đọc hiện có. Trả (các trang, số trang lấy từ máy đọc)."""
    theo_trang = {t.get("trang_pdf"): t for t in may}
    ra, tu_may = [], 0
    for t in lop:
        m = theo_trang.get(t.get("trang_pdf"))
        thieu = t.get("nguon") == "lop_chu" and len(TU.findall(t.get("chu", ""))) < it
        da_ghep = str(t.get("nguon", "")).startswith("gg")
        if t.get("trang_pdf") is not None and m and (da_ghep or (thieu and len(TU.findall(m.get("chu", ""))) >= it)):
            ra.append(dict(m))
            tu_may += 1
        else:
            ra.append(t)
    return ra, tu_may


def lenh_ghep(a) -> int:
    cu = doc_jsonl(a.lop_chu / "trang.jsonl")
    trang, thay = ghep_trang(cu, doc_jsonl(a.may / "trang.jsonl"), a.it)
    if trang != cu:
        (a.lop_chu / "trang.jsonl").write_text("\n".join(json.dumps(t, ensure_ascii=False) for t in trang) + "\n", encoding="utf-8")
        f = a.lop_chu / "sach.json"
        sach = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        f.write_text(json.dumps({**sach, "ghep_may_doc": a.may.name, "trang_may_doc": sum(1 for t in trang if str(t.get("nguon", "")).startswith("gg"))},
                                ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"trang": len(trang), "trang_tu_may_doc": thay}, ensure_ascii=False))
    return 0


CHINH_TINH = ["tử vi", "thiên cơ", "thái dương", "vũ khúc", "thiên đồng", "liêm trinh", "thiên phủ", "thái âm", "tham lang", "cự môn",
              "thiên tướng", "thiên lương", "thất sát", "phá quân"]
TU = re.compile(r"[^\W\d_]+", re.UNICODE)


def dau_van_tay(chu: str, n: int = 8, thua: int = 16) -> set[int]:
    """Dấu vân tay của một cuốn: mã băm các cụm `n` chữ liền nhau, lấy thưa một phần `thua`. Hai cuốn chép của nhau
    (hoặc cùng một sách hai tệp) có chung phần lớn dấu vân tay."""
    tu = [t.lower() for t in TU.findall(chu)]
    ra = set()
    for i in range(len(tu) - n + 1):
        h = zlib.crc32(" ".join(tu[i:i + n]).encode("utf-8"))
        if h % thua == 0:
            ra.add(h)
    return ra


def tim_trung(van_tay: dict[str, set[int]], nguong: float = 0.3) -> dict[str, tuple[str, float]]:
    """Với mỗi cuốn, tìm cuốn khác chứa nhiều dấu vân tay của nó nhất. Trả {cuốn: (cuốn kia, phần của cuốn này nằm trong cuốn kia)}."""
    ra = {}
    for a, va in van_tay.items():
        if len(va) < 50:
            continue
        tot = max(((b, len(va & vb) / len(va)) for b, vb in van_tay.items() if b != a), key=lambda x: x[1], default=None)
        if tot and tot[1] >= nguong:
            ra[a] = (tot[0], round(tot[1], 2))
    return ra


def lenh_muc_luc(a) -> int:
    muc, van_tay = [], {}
    kk = {m["thu_muc"]: m for m in json.loads((a.ra / "kiem_ke.json").read_text(encoding="utf-8"))} if (a.ra / "kiem_ke.json").exists() else {}
    for f in sorted(a.ra.glob("*/trang.jsonl")):
        trang = [json.loads(d) for d in f.read_text(encoding="utf-8").split("\n") if d.strip()]
        sach = json.loads((f.parent / "sach.json").read_text(encoding="utf-8")) if (f.parent / "sach.json").exists() else kk.get(f.parent.name, {})
        bc = json.loads((f.parent / "bao_cao_hop.json").read_text(encoding="utf-8"))["tong"] if (f.parent / "bao_cao_hop.json").exists() else {}
        chu = "\n".join(t.get("chu", "") for t in trang)
        dem_nguon = collections.Counter(t.get("nguon", "") for t in trang)
        so_tu = len(TU.findall(chu))
        thap = chu.lower()
        van_tay[f.parent.name] = dau_van_tay(chu)
        muc.append({"so_tu": so_tu, "chinh_tinh_moi_nghin_tu": round(1000 * sum(thap.count(s) for s in CHINH_TINH) / so_tu, 1) if so_tu else 0.0,
                    "thu_muc": f.parent.name, "book_id": sach.get("book_id"), "ten": sach.get("ten") or f.parent.name, "tac_gia": sach.get("tac_gia", ""),
                    "nguon": " + ".join(f"{k} {v}" if len(dem_nguon) > 1 else k for k, v in dem_nguon.most_common()),
                    "trang": len(trang), "ky_tu": len(chu),
                    "chu_han": len(HAN.findall(chu)), "trang_trong": sum(not t.get("chu", "").strip() for t in trang),
                    "lech": bc.get("lech"), "da_sua": bc.get("da_sua"), "chua_ro": bc.get("chua_ro"),
                    "khop_trung_vi": bc.get("khop_trung_vi"), "trang_khop_duoi_90": bc.get("trang_khop_duoi_90"),
                    "uoc_tu_dung": bc.get("uoc_tu_dung"), "trang_hong": (bc.get("trang_theo_hang") or {}).get("hong")})
    trung = tim_trung(van_tay)
    for m in muc:
        m["trung_voi"], m["phan_trung"] = trung.get(m["thu_muc"], (None, None))
    (a.ra / "muc_luc.json").write_text(json.dumps(muc, ensure_ascii=False, indent=1), encoding="utf-8")
    dong = ["# Mục lục sách đã đọc thành chữ theo trang", "",
            "Máy sinh từ `scripts/trich_lop_chu.py muc-luc`. `lop_chu`: trích lớp chữ sẵn có của PDF / docx. `gg2may`: hai máy Google đọc "
            "ảnh quét rồi đối chiếu (`scripts/doc_sach_gg.py`); cột cờ là số chỗ hai máy lệch nhau mà chưa phân xử được. "
            "«Hai máy khớp»: phần chữ hai máy đọc giống nhau trên một trang; trang khớp dưới 90% là ảnh quét xấu, chữ chỉ để tra. "
            "«Ước từ đọc đúng»: quy đổi từ mức khớp theo thang đo trên 330 trang thử có đáp án (sách tiếng Việt; là ước lượng, "
            "không phải số đo trên chính cuốn ấy). «Trang hỏng»: trang hai máy khớp dưới 50%, chữ không dùng được. "
            "«Chính tinh / 1.000 từ»: số lần gặp tên 14 chính tinh trên một nghìn từ (sách bàn thẳng vào sao thì cao). "
            "«Trùng với»: cuốn khác chứa từ 30% dấu vân tay của cuốn này trở lên (cùng một sách hai tệp, hoặc chép của nhau).", "",
            "| Thư mục | Tên sách | Nguồn chữ | Trang | Ký tự | Chữ Hán | Trang trắng | Lệch | Đã sửa | Cờ | Hai máy khớp (trung vị) | Trang khớp dưới 90% | "
            "Ước từ đọc đúng | Trang hỏng | Chính tinh / 1.000 từ | Trùng với |",
            "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for m in muc:
        dong.append(f"| `{m['thu_muc']}` | {m['ten']} | {m['nguon']} | {m['trang']} | {m['ky_tu']} | {m['chu_han']} | {m['trang_trong']} | "
                    f"{'' if m['lech'] is None else m['lech']} | {'' if m['da_sua'] is None else m['da_sua']} | {'' if m['chua_ro'] is None else m['chua_ro']} | "
                    f"{'' if m['khop_trung_vi'] is None else m['khop_trung_vi']} | {'' if m['trang_khop_duoi_90'] is None else m['trang_khop_duoi_90']} | "
                    f"{'' if m['uoc_tu_dung'] is None else format(m['uoc_tu_dung'], '.1%')} | {'' if m['trang_hong'] is None else m['trang_hong']} | "
                    f"{m['chinh_tinh_moi_nghin_tu']} | {'' if not m['trung_voi'] else '`' + m['trung_voi'] + '` ' + str(int(m['phan_trung'] * 100)) + '%'} |")
    dong += ["", f"Tổng: {len(muc)} cuốn, {sum(m['trang'] for m in muc)} trang, {sum(m['ky_tu'] for m in muc)} ký tự."]
    (a.ra / "MUC-LUC.md").write_text("\n".join(dong) + "\n", encoding="utf-8")
    print(json.dumps({"cuon": len(muc), "trang": sum(m["trang"] for m in muc), "ky_tu": sum(m["ky_tu"] for m in muc)}, ensure_ascii=False))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    con = ap.add_subparsers(dest="viec", required=True)
    k = con.add_parser("kiem-ke", help="xếp loại từng cuốn trong sổ sách")
    k.add_argument("--so-sach", type=Path, default=GOC / "data/yi_publishing/books.json")
    k.add_argument("--ra", type=Path, required=True)
    k.add_argument("--them-thu-muc", type=Path, nargs="*", help="thư mục sách trên đĩa: tệp chưa có trong sổ cũng được kiểm kê (ghi ngoai_so)")
    k.set_defaults(ham=lenh_kiem_ke)
    t = con.add_parser("trich", help="trích lớp chữ các cuốn dùng được")
    t.add_argument("--kiem-ke", type=Path, required=True)
    t.add_argument("--ra", type=Path, required=True)
    t.add_argument("--chi-moi", action="store_true", help="bỏ qua cuốn đã có trang.jsonl")
    t.set_defaults(ham=lenh_trich)
    g = con.add_parser("ghep", help="cuốn nửa lớp chữ nửa ảnh quét: trang thiếu chữ lấy từ bản máy đọc")
    g.add_argument("--lop-chu", type=Path, required=True, help="thư mục cuốn đã trích lớp chữ")
    g.add_argument("--may", type=Path, required=True, help="thư mục cùng cuốn do hai máy đọc")
    g.add_argument("--it", type=int, default=25, help="trang lớp chữ có dưới ngần này từ thì coi là trang ảnh")
    g.set_defaults(ham=lenh_ghep)
    m = con.add_parser("muc-luc", help="gom mọi cuốn đã có trang.jsonl thành mục lục")
    m.add_argument("--ra", type=Path, required=True)
    m.set_defaults(ham=lenh_muc_luc)
    a = ap.parse_args()
    return a.ham(a)


if __name__ == "__main__":
    sys.exit(main())
