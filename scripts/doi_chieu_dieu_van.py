#!/usr/bin/env python3
"""Đối chiếu bảng điều văn trong kho với chữ hai máy Google đọc từ ảnh quét (chỉ đọc kho, không sửa gì).

Bảng điều văn (`tabular_verses`) là bảng tra của máy Thiết Bản; mỗi điều là một dòng chữ Hán ngắn. Hai máy đọc ảnh quét
độc lập với lần dựng bảng. Với từng điều:
- `khop_hai_may`: cả hai máy đều có nguyên văn điều ấy → ba bản như nhau;
- `khop_mot_may`: một máy có nguyên văn, máy kia đọc khác → bảng đứng về phía đa số;
- `hai_may_cung_khac`: không máy nào có nguyên văn, nhưng hai máy cùng đọc ra MỘT dòng gần giống (lệch không quá
  `--xa` chữ) → nhiều khả năng bảng chép sai, kèm cách đọc của hai máy để người soát;
- `ba_ban_ba_kieu`: ba bản khác nhau cả → người xem ảnh;
- `mot_may_gan`: chỉ một máy có dòng gần giống;
- `khong_thay`: không máy nào có dòng nào gần (điều ấy không nằm trong cuốn này, hoặc trang bị đọc hỏng).

Dùng:
  doi_chieu_dieu_van.py --bo thiet-ban-than-so --tho data/yi_publishing/doc_gg/thiet-ban-than-so-gg/tho --ra <tệp.json> [--bao-cao <tệp.md>]
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sqlite3
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
HAN = re.compile(r"[\u3400-\u9fff]")


def chi_han(s: str) -> str:
    return "".join(HAN.findall(s or ""))


def khoang_cach(a: str, b: str, toi_da: int) -> int:
    """Số lần thêm, bớt, đổi chữ để a thành b; quá `toi_da` thì trả `toi_da + 1` (dừng sớm)."""
    if abs(len(a) - len(b)) > toi_da:
        return toi_da + 1
    truoc = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        nay = [i]
        for j, y in enumerate(b, 1):
            nay.append(min(truoc[j] + 1, nay[j - 1] + 1, truoc[j - 1] + (x != y)))
        if min(nay) > toi_da:
            return toi_da + 1
        truoc = nay
    return truoc[-1]


class MayDoc:
    """Chữ một máy đọc cả cuốn: các dòng chữ Hán theo trang, và chỉ mục cụm ba chữ để tìm dòng gần giống."""

    def __init__(self, trang: dict[int, str]):
        self.dong: list[tuple[int, str]] = []
        for n in sorted(trang):
            for d in trang[n].split("\n"):
                h = chi_han(d)
                if len(h) >= 3:
                    self.dong.append((n, h))
        self.ca_cuon = "\u3000".join(h for _, h in self.dong)  # dấu ngăn để một điều không khớp vắt qua hai dòng
        self.lien = {n: chi_han(trang[n]) for n in trang}  # chữ liền cả trang: điều bị ngắt xuống dòng vẫn tìm thấy
        self.cum = collections.defaultdict(set)
        for i, (_, h) in enumerate(self.dong):
            for k in range(len(h) - 2):
                self.cum[h[k:k + 3]].add(i)

    def co_nguyen_van(self, z: str) -> int | None:
        """Trang đầu tiên có nguyên văn `z` (trong một dòng, hoặc liền qua chỗ xuống dòng của một trang)."""
        if z in self.ca_cuon:
            return next(n for n, h in self.dong if z in h)
        return next((n for n, lien in self.lien.items() if z in lien), None)

    def dong_gan(self, z: str, xa: int) -> tuple[int, str, int] | None:
        """Dòng gần `z` nhất: (trang, đoạn chữ dài bằng z gần nhất trong dòng ấy, số chữ lệch)."""
        dem = collections.Counter()
        for k in range(len(z) - 2):
            dem.update(self.cum.get(z[k:k + 3], ()))
        tot = None
        for i, _ in dem.most_common(12):
            n, h = self.dong[i]
            # Dòng thường dài hơn điều (dính số thứ tự viết bằng chữ Hán, dính điều bên cạnh): trượt cửa sổ dài xấp xỉ điều.
            # Hoà điểm thì lấy cửa sổ dài đúng bằng điều, rồi cửa sổ đứng trước: hai máy đọc cùng chữ sẽ ra cùng một đoạn.
            for dai in sorted(range(max(3, len(z) - xa), len(z) + xa + 1), key=lambda L: abs(L - len(z))):
                for k in range(max(1, len(h) - dai + 1)):
                    c = h[k:k + dai]
                    d = khoang_cach(z, c, xa)
                    if d <= xa and (tot is None or d < tot[2]):
                        tot = (n, c, d)
        return tot


def doi_chieu(dieu: list[dict], may: dict[str, MayDoc], xa: int = 2) -> list[dict]:
    ra = []
    for v in dieu:
        z = chi_han(v["zh"])
        if len(z) < 4:
            ra.append({**v, "ket_qua": "qua_ngan"})
            continue
        co = {ten: m.co_nguyen_van(z) for ten, m in may.items()}
        n_co = sum(t is not None for t in co.values())
        muc = {**v, "trang_may": {k: t for k, t in co.items() if t is not None}}
        if n_co == len(may):
            muc["ket_qua"] = "khop_hai_may"
        else:
            gan = {ten: m.dong_gan(z, xa) for ten, m in may.items() if co[ten] is None}
            gan = {k: g for k, g in gan.items() if g}
            muc["may_doc"] = {k: {"trang": g[0], "chu": g[1], "lech": g[2]} for k, g in gan.items()}
            if n_co == 1:
                muc["ket_qua"] = "khop_mot_may"
            elif len(gan) == len(may) and len({g[1] for g in gan.values()}) == 1:
                muc["ket_qua"] = "hai_may_cung_khac"
            elif len(gan) == len(may):
                muc["ket_qua"] = "ba_ban_ba_kieu"
            elif gan:
                muc["ket_qua"] = "mot_may_gan"
            else:
                muc["ket_qua"] = "khong_thay"
        ra.append(muc)
    return ra


def doc_may(tho: Path) -> dict[str, MayDoc]:
    may = {}
    for ten in ("docai", "vision"):
        trang = {int(f.name[1:5]): json.loads(f.read_text(encoding="utf-8")).get("chu", "") for f in sorted(tho.glob(f"t*.{ten}.json"))}
        if trang:
            may[ten] = MayDoc(trang)
    return may


def bao_cao(kq: list[dict], ten_bo: str, so_trang: int, liet_ke: int | None = None) -> str:
    dem = collections.Counter(x["ket_qua"] for x in kq)
    co = len(kq) - dem["qua_ngan"]
    d = [f"# Đối chiếu bảng điều văn `{ten_bo}` với hai máy Google đọc ảnh quét", "",
         "Máy sinh từ `scripts/doi_chieu_dieu_van.py` (chỉ đọc kho, không sửa bảng). Hai máy đọc độc lập với lần dựng bảng, "
         f"trên {so_trang} trang ảnh quét. Một điều «khớp» là có nguyên văn chữ Hán của điều ấy trong chữ máy đọc.", "",
         "| Kết quả | Số điều | Phần |", "|---|---:|---:|"]
    nhan = {"khop_hai_may": "Cả hai máy có nguyên văn (ba bản như nhau)", "khop_mot_may": "Một máy có nguyên văn, máy kia đọc khác",
            "hai_may_cung_khac": "Hai máy cùng đọc ra một dòng khác bảng (bảng có thể chép sai)", "ba_ban_ba_kieu": "Ba bản ba kiểu",
            "mot_may_gan": "Chỉ một máy có dòng gần giống", "khong_thay": "Không máy nào có dòng gần giống"}
    for k, ten in nhan.items():
        d.append(f"| {ten} | {dem[k]} | {dem[k] / max(1, co):.1%} |")
    d += ["", f"Tổng {co} điều đem so (bỏ {dem['qua_ngan']} điều dưới bốn chữ).", "",
          "## Điều hai máy cùng đọc khác bảng", "",
          "Mỗi dòng: số điều · chữ trong bảng → chữ hai máy cùng đọc (trang ảnh). Đây là danh sách để người soát với ảnh, máy không tự sửa.", ""]
    khac = [x for x in kq if x["ket_qua"] == "hai_may_cung_khac"]
    for x in khac[:liet_ke]:
        g = next(iter(x["may_doc"].values()))
        d.append(f"- {x.get('volume') or ''} {x.get('seq_no')}: {x['zh']} → {g['chu']} (trang {g['trang']}, lệch {g['lech']} chữ)")
    if liet_ke is not None and len(khac) > liet_ke:
        d += ["", f"(Còn {len(khac) - liet_ke} điều nữa trong tệp kết quả.)"]
    return "\n".join(d) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--kho", type=Path, default=GOC / "data/yi_wiki/wiki.sqlite3")
    ap.add_argument("--bo", required=True, help="book_corpus_id của bảng điều văn")
    ap.add_argument("--tho", type=Path, required=True, help="thư mục tho/ của hai máy đọc")
    ap.add_argument("--xa", type=int, default=2, help="số chữ lệch tối đa để coi là cùng một điều")
    ap.add_argument("--ra", type=Path, required=True)
    ap.add_argument("--bao-cao", type=Path)
    ap.add_argument("--liet-ke", type=int, help="chỉ liệt kê ngần này điều trong báo cáo (mặc định: tất cả)")
    a = ap.parse_args()
    con = sqlite3.connect(f"file:{a.kho}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    dieu = [dict(r) for r in con.execute("select verse_id, volume, seq_no, zh, page_pdf from tabular_verses where book_corpus_id=? and zh is not null and zh!='' "
                                         "order by verse_id", (a.bo,))]
    may = doc_may(a.tho)
    if len(may) < 2:
        print("cần đủ hai máy đọc trong thư mục tho/", file=sys.stderr)
        return 1
    kq = doi_chieu(dieu, may, a.xa)
    dem = collections.Counter(x["ket_qua"] for x in kq)
    a.ra.parent.mkdir(parents=True, exist_ok=True)
    a.ra.write_text(json.dumps({"bo": a.bo, "dem": dict(dem), "dieu": [x for x in kq if x["ket_qua"] not in ("khop_hai_may", "qua_ngan")]},
                               ensure_ascii=False, indent=1), encoding="utf-8")
    if a.bao_cao:
        a.bao_cao.write_text(bao_cao(kq, a.bo, len(may["docai"].lien), a.liet_ke), encoding="utf-8")
    print(json.dumps(dict(dem), ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
