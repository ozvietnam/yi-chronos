"""Chọn trong kho những ý ĐÃ DUYỆT mà cửa vào bài luận chưa nhận, gắn lại thẻ sao và cung → `data/tu_vi/y_mo_cua.json`.

Vì sao (kế hoạch 23/12/2026, đợt 1): `cung_sao_mapping` chỉ nhận ý do hai loại máy cũ tách. Hơn hai vạn ý đã duyệt của cùng
những cuốn ấy đứng ngoài, vì thẻ của chúng lẫn lộn (tên chi ghi vào ô cung, "không rõ" ghi như tên sao). Ở đây KHÔNG tin thẻ máy:
- «Trung Châu» quyển 2: sao và cung lấy từ MỤC SÁCH mà câu đứng trong (`data/tu_vi/muc_trung_chau_q2.json`);
- ba cuốn còn lại: câu phải tự nói rõ sao nào ở cung nào.
Câu nào chỉ là mẩu của ý đã có trong cửa thì bỏ. Luật cố định, không gọi AI, chỉ đọc kho.

    YI_WIKI_DB=/duong/dan/wiki.sqlite3 .venv/bin/python3 scripts/mo_cua_y_da_duyet.py [--ghi]
"""
from __future__ import annotations

import bisect
import collections
import json
import os
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GOC))

from engine.tinh_hoa.loi_de import van_tay  # noqa: E402
from engine.tu_vi.cross_school import _CHINH_TINH, _SUA_THEO_MA_Y  # noqa: E402
from engine.tu_vi.khop_la import TEN_VN  # noqa: E402

DB = Path(os.environ.get("YI_WIKI_DB") or GOC / "data" / "yi_wiki" / "wiki.sqlite3")
RA = GOC / "data" / "tu_vi" / "y_mo_cua.json"
TRUNG_CHAU = "trung-chau-tu-vi-dau-so-2"
CUON = (TRUNG_CHAU, "tu-vi-dau-so-toan-thu-vu-tai-luc", "tu-vi-nghiem-ly-toan-thu-thien-luong", "tu-vi-ham-so")

TEN_CUNG = {
    "menh": "mệnh", "huynh_de": "huynh đệ|bào", "phu_the": "phu thê|phụ thê|phối|thê", "tu_tuc": "tử tức|tử nữ",
    "tai_bach": "tài bạch|tài", "tat_ach": "tật ách|giải ách|tật", "thien_di": "thiên di|di", "no_boc": "nô bộc|giao hữu|nô",
    "quan_loc": "quan lộc|sự nghiệp|quan", "dien_trach": "điền trạch|điền", "phuc_duc": "phúc đức|phúc", "phu_mau": "phụ mẫu",
}
# Tên cung đứng sau chữ "cung", hoặc tên đủ hai chữ viết hoa ("Quan Lộc" chứ không phải "quan lộc" nghĩa thường).
_CUNG = {k: re.compile(rf"(?<!\w)(?:[Cc]ung\s+(?i:{v})|{'|'.join(x.title() for x in v.split('|') if ' ' in x)})(?!\w)".replace("|)", ")"))
         for k, v in TEN_CUNG.items()}
_CUNG["menh"] = re.compile(r"(?<!\w)(?:(?:[Cc]ung|[Tt]ọa|[Tt]hủ|[Tt]ại|ở|cư|giữ)\s+(?i:mệnh)|Mệnh(?=\s+(?:có|là|ở)))(?!\w)")
_CHINH = re.compile(r"(?<!\w)(" + "|".join(TEN_VN[s] for s in sorted(_CHINH_TINH)) + r")(?!\w)")
_MA = {TEN_VN[s]: s for s in _CHINH_TINH}
# Câu nói về năm, về vận; câu lấy ví dụ một lá; bảng liệt kê.
_VAN = re.compile(r"(?<!\w)(?:lưu niên|đại vận|đại hạn|tiểu hạn|cung hạn|vận hạn|niên hạn|lưu nguyệt|vận trình|vận thế|nguyên cục"
                  r"|đến cung|đến vận|gặp vận|hạn (?:đến|gặp)|vận (?:đến|gặp))(?!\w)", re.I)
_HONG = re.compile(r"\.\.\.|…|\(\d{2,3}\)|(?<!\w)(?:[Vv]í dụ|[Vv]í như|[Tt]hí dụ|như trên|nói trên|kể trên|ở trên|dưới đây|sau đây|trường hợp này|lá số này"
                   r"|[Mm]ệnh bàn này|người này là|tinh bàn|\w+\.jpg)(?!\w)|[:?]\s*$|\|")
# Câu dựa vào câu trước, hoặc chỉ tả thế đứng của sao, hoặc xếp loại mà người đọc không biết mình thuộc loại nào.
_TREO = re.compile(r"^[\"“]?(?:Nhưng|Còn|Ngoài ra|Vì vậy|Cho nên|Do đó|Hơn nữa|Đồng thời|Chủ yếu|Đây|Đối với|Trái lại|Tuy nhiên|Có lợi|Thông thường có lợi|Tức là)(?!\w)"
                   r"|^[^.]*(?:thì|lại) càng (?:đúng|nặng|tốt|xấu)(?:\.|$)"
                   r"|(?i:thuộc loại|thuộc tính chất|luận đoán|(?:cần|phải) phân biệt|xem hình|mệnh tạo đối|của mệnh tạo|tinh quyết|(?:cần|phải) chú ý sự|vĩnh viễn"
                   r"|(?:không nên|không ngại|rất ngại|ưa|nên) đến|cùng bay đến|vốn có|đối với (?:“|\"|Tử|Thiên|Thái|Vũ|Liêm|Tham|Cự|Thất|Phá))"
                   r"|(?:Miếu|miếu|vượng|bình|hãm), (?:Tử|Thiên|Thái|Vũ|Liêm|Tham|Cự|Thất|Phá)\w* \w+ (?:miếu|vượng|bình|hãm)")
_THE_DUNG = re.compile(r"đối cung (?:là|vô)|cung tam hợp là|mượn sao an cung", re.I)
_NOI_NGUOI = re.compile(r"(?<!\w)(?:chủ về|người|có thể|dễ|nên|thích hợp|cuộc đời|sự nghiệp|bệnh|hôn nhân|vợ|chồng|cha mẹ|con|bạn|tiền|tài)(?!\w)", re.I)
_IN_HONG = re.compile(r"Tử Vị|Lộc Tổn|có Tinh,|Linh Tỉnh|(?<!\w)cẩn (?:phải|chú)|nghỉ kị")
# Đọc tay ba cuốn sau (23/12): câu chỉ nói một lá số cụ thể, câu nói về môn Tử Vi chứ không về sao Tử Vi, câu cắt cụt,
# câu mất điều kiện đứng trước nó (1050350: sách nói riêng về cách «Mệnh Không, Thân Kiếp»).
BO_TAY = {6685, 1043926, 1044891, 1050350, 1049114, 1049258, 1049909, 1051622, 1051825, 1051919, 1052141, 1052559, 1052567, 1052581, 1052622, 1052666, 1052690, 1054678,
          1054816, 1055096}
# Chương 4 «Trung Châu» (60 thế sao) viết chủ yếu để đọc vận và xếp loại; đọc tay cả 101 câu qua được luật, chỉ giữ các câu này.
GIU_CHUONG_4 = {953, 1518, 2393, 2463, 2515, 2874, 3138, 3144, 1040958, 1040959, 1041055, 1041193, 1041398, 1041416, 1041634, 1041638, 1041724,
                1041867, 1041923, 1041989, 1042047, 1042366, 1042374, 1042572, 1042576, 1042773, 1042788, 1042973, 1043033, 1043034, 1043123,
                1043140, 1043205, 1043270, 1043271, 1043334, 1043349, 1043373, 1043397, 1043435, 1043488, 1043510, 1043539, 1043564, 1043627}
_CHU = re.compile(r"\w+")


def sach(s: str | None) -> str:
    return " ".join(unicodedata.normalize("NFC", s or "").replace("**", "").replace("*", "").split())


def bo_ba(s: str) -> set:
    w = _CHU.findall(sach(s).lower())
    return set(zip(w, w[1:], w[2:]))


def du_cau(q: str) -> bool:
    """Một câu trọn, đọc riêng vẫn hiểu; không phải mẩu, bảng, ví dụ hay lời về vận."""
    dau = q.lstrip("\"“'‘ ")[:1]
    return (60 <= len(q) <= 900 and dau.isupper() and q[-1] in ".!\"”)" and bool(_NOI_NGUOI.search(q))
            and not any(p.search(q) for p in (_HONG, _VAN, _TREO, _THE_DUNG, _IN_HONG)))


def cung_trong(q: str) -> list[str]:
    return [k for k, p in _CUNG.items() if p.search(q)]


def _dau_cau(q: str) -> list[str]:
    """Các sao chính đứng làm chủ ngữ: sao đầu tiên và những sao nối liền sau nó ("Tử Vi, Phá Quân", "Tử Vi và Phá Quân")."""
    m = _CHINH.search(q)
    if not m or m.start() > 40:
        return []
    ra, cuoi = [_MA[m[1]]], m.end()
    while (n := re.match(r"[\"”]?\s*(?:,|và|\+|-)?\s*[\"“]?" + _CHINH.pattern, q[cuoi:])):
        ra.append(_MA[n[1]])
        cuoi += n.end()
    return list(dict.fromkeys(ra))


def _cap_cung_cung(q: str, sao: str) -> list[list[str]]:
    """Câu mở đầu bằng CẶP sao ("“Liêm Trinh, Thiên Tướng” thủ cung…") là nói hai sao cùng một cung. Trả các cặp có `sao`."""
    dau = _dau_cau(q)
    if len(dau) < 2:
        return []
    cap = [dau] + [[_MA[x] for x in _CHINH.findall(m)] for m in re.findall(r"[“\"']([^”\"']{8,60})[”\"']", q)]
    return [list(x) for x in dict.fromkeys(tuple(sorted(c)) for c in cap if len(c) > 1 and sao in c)]


def the_trung_chau(q: str, trang: int, muc: list[dict], het: int) -> dict | None:
    if trang > het:
        return None
    dau = _dau_cau(q)
    if not dau:
        return None
    trangs = [m["trang"] for m in muc]
    i = bisect.bisect_right(trangs, trang) - 1
    ung = [muc[j] for j in range(max(0, bisect.bisect_left(trangs, trang) - 1), i + 1)] if i >= 0 else []
    for m in reversed(ung):           # trang có tiêu đề mới thì câu có thể thuộc mục trước hoặc mục sau: sao đầu câu quyết
        if "cung" in m:
            khac = [c for c in cung_trong(q) if c != m["cung"]]
            if m["sao"][0] in dau and not khac:
                cap = _cap_cung_cung(q, m["sao"][0])
                return {"sao": m["sao"], "cung": m["cung"], "muc": m["muc"], **({"cap": cap} if cap else {})}
        elif set(m["sao"]) == set(dau) and not [c for c in cung_trong(q) if c != "menh"]:
            return {"sao": m["sao"], "cung": "menh", "chi": m["chi"], "muc": m["muc"]}
    return None


def the_tu_noi(q: str) -> dict | None:
    """Câu tự nói rõ: mở đầu bằng sao, và cả câu chỉ nhắc đúng một cung."""
    dau, cung = _dau_cau(q), cung_trong(q)
    return {"sao": dau, "cung": cung[0]} if dau and len(cung) == 1 else None


def chon(conn: sqlite3.Connection) -> tuple[dict, collections.Counter]:
    bang = json.loads((GOC / "data" / "tu_vi" / "muc_trung_chau_q2.json").read_text(encoding="utf-8"))
    rows = conn.execute(f"""
        SELECT a.atom_id, c.book_corpus_id, a.extracted_by, a.source_quote, c.page_start, a.founder_verified, g.ghim
          FROM atomic_questions a JOIN chunks_v2 c ON c.chunk_id = a.chunk_id LEFT JOIN atom_ghim g ON g.atom_id = a.atom_id
         WHERE c.book_corpus_id IN ({','.join('?' * len(CUON))}) ORDER BY length(a.source_quote) DESC, a.atom_id""", CUON).fetchall()
    co: dict = collections.defaultdict(set)
    for _, b, may, q, p, _fv, _g in rows:
        if may.startswith("sub-agent"):
            co[(b, p)] |= bo_ba(q)
    dem: collections.Counter = collections.Counter()
    y = {}
    for ma, b, may, goc, p, fv, g in rows:
        if may.startswith("sub-agent") or fv != 1:
            continue
        dem["đã duyệt, ngoài cửa"] += 1
        goc_sua = goc
        if b == TRUNG_CHAU and ma in _SUA_THEO_MA_Y:
            for cu, dung in _SUA_THEO_MA_Y[ma]:
                goc_sua = goc_sua.replace(cu, dung)
        q = sach(goc_sua)
        if ma in BO_TAY:
            dem["bỏ: đọc tay thấy không dùng được"] += 1
            continue
        if g not in ("nguyen_van", "gan_dung"):
            dem["bỏ: không khớp nguyên văn sách"] += 1
            continue
        if not du_cau(q):
            dem["bỏ: mẩu câu, ví dụ, bảng, hoặc nói về vận"] += 1
            continue
        the = the_trung_chau(q, p, bang["muc"], bang["het"]) if b == TRUNG_CHAU else the_tu_noi(q)
        if not the:
            dem["bỏ: chưa rõ sao nào ở cung nào"] += 1
            continue
        if the.get("muc", "").startswith("4") and ma not in GIU_CHUONG_4:
            dem["bỏ: đọc tay thấy không dùng được"] += 1
            continue
        t = bo_ba(q)
        if len(t & set().union(*(co[(b, x)] for x in (p - 1, p, p + 1)))) >= 0.6 * len(t):
            dem["bỏ: đã có trong ý khác"] += 1
            continue
        co[(b, p)] |= t
        y[str(ma)] = {"van": van_tay(goc), **the}
        dem["mở cửa: " + b] += 1
    return y, dem


def main() -> int:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    y, dem = chon(conn)
    for k, v in dem.most_common():
        print(f"{v:6} {k}")
    if "--ghi" in sys.argv:
        dong = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in sorted(y.items(), key=lambda x: int(x[0])))
        RA.write_text('{\n "ghi_chu": "Ý đã duyệt được mở cửa vào bài luận, thẻ sao × cung lấy theo mục sách hoặc theo lời câu. Máy sinh từ '
                      'scripts/mo_cua_y_da_duyet.py. van là dấu vân của câu gốc.",\n "y": {\n' + dong + "\n }\n}\n", encoding="utf-8")
        print("ghi", RA.relative_to(GOC), len(y), "ý")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
