#!/usr/bin/env python3
"""Dựng từ điển Tử Vi CÓ NGUỒN từ chữ đã đọc theo trang (trang.jsonl của scripts/trich_lop_chu.py và doc_sach_gg.py).

Việc cơ bắp, không gọi máy ngôn ngữ nào. Luật: có câu sách thì ghi câu + sách + trang, không có thì để trống
(quote-or-silence). Tệp này KHÔNG sửa bảng nào máy luận đang dùng; nó xuất tệp để người duyệt.

  do-sang     đọc các cuốn ghi độ sáng của sao thành danh sách ("− Miếu địa: Tỵ, Ngọ, Dần, Thân"), dựng bảng
              sao × 12 cung cho từng cuốn, mỗi ô kèm câu sách và số trang; rồi so với bảng máy đang dùng
              (data/tu_vi/mieu_vuong_ham.json): khớp, khác mức, trái phía (sáng ↔ tối), sách không nêu.
  thuat-ngu   gom câu định nghĩa kiểu sổ tay ("Sao đơn thủ: Sao đã được an tại một cung, nhưng…") trong mọi cuốn,
              mỗi câu kèm sách + trang; đếm mỗi thuật ngữ đã biết xuất hiện ở cuốn nào, bao nhiêu lần.
  song-ngu    từ sách song ngữ (đoạn chữ Hán đi liền đoạn dịch) rút cặp «chữ Hán ↔ tên Hán Việt» bằng cách đếm
              hai bên cùng xuất hiện; chỉ giữ cặp cùng số chữ, gặp đủ nhiều lần và đi với nhau đủ chặt.

Dùng:
  .venv/bin/python3 scripts/tu_dien_tu_vi.py do-sang --kho data/yi_publishing/doc_gg --ra data/tu_dien_co_nguon
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
CHI_KHAC = {"tí": "Tý", "tị": "Tỵ", "tỵ": "Tỵ", "mẹo": "Mão", **{c.lower(): c for c in CHI}}
MUC = {"miếu địa": "miếu", "vượng địa": "vượng", "đắc địa": "đắc", "bình hòa": "bình", "bình hoà": "bình", "hãm địa": "hãm"}
SANG, TOI = {"miếu", "vượng", "đắc"}, {"hãm", "lạc"}
CHINH_TINH = ["Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh", "Thiên Phủ", "Thái Âm", "Tham Lang",
              "Cự Môn", "Thiên Tướng", "Thiên Lương", "Thất Sát", "Phá Quân"]
PHU_TINH = ["Kình Dương", "Đà La", "Hỏa Tinh", "Linh Tinh", "Địa Không", "Địa Kiếp", "Văn Xương", "Văn Khúc", "Tả Phù", "Hữu Bật",
            "Thiên Khôi", "Thiên Việt", "Lộc Tồn", "Thiên Mã", "Hóa Lộc", "Hóa Quyền", "Hóa Khoa", "Hóa Kỵ", "Thiên Hình", "Thiên Riêu",
            "Thiên Không", "Đại Hao", "Tiểu Hao", "Tang Môn", "Bạch Hổ", "Thiên Khốc", "Thiên Hư", "Thái Tuế"]
TEN_KHAC = {"tử vy": "Tử Vi", "hoả tinh": "Hỏa Tinh", "hoá lộc": "Hóa Lộc", "hoá quyền": "Hóa Quyền", "hoá khoa": "Hóa Khoa",
            "hoá kỵ": "Hóa Kỵ", "hóa kị": "Hóa Kỵ", "hoá kị": "Hóa Kỵ"}
SAO = {**{s.lower(): s for s in CHINH_TINH + PHU_TINH}, **TEN_KHAC}
# Sách ghi độ sáng thành danh sách. Tên thư mục trong kho chữ → tên sách để ghi nguồn.
SACH_DO_SANG = {
    "tu-vi-dau-so-tan-bienphan2": "Tử Vi Đẩu Số Tân Biên (Vân Đằng Thái Thứ Lang), phần 2",
    "luan-giai-cac-chinh-tinh": "Luận giải các chính tinh",
}
MA_PHAI = {"tu-vi-dau-so-tan-bienphan2": "tan_bien", "luan-giai-cac-chinh-tinh": "luan_giai_chinh_tinh"}
DONG_MUC = re.compile(r"^\s*[−\-–•*+]?\s*(Miếu địa|Vượng địa|Đắc địa|Bình h[òo][aà]|Hãm địa)\s*:\s*(.*)$", re.I)


def nfc(s: str) -> str:
    return unicodedata.normalize("NFC", s)


def doc_trang(tep: Path) -> list[dict]:
    return [json.loads(d) for d in tep.read_text(encoding="utf-8").split("\n") if d.strip()]


def ten_sao_dau_dong(dong: str) -> str | None:
    """Dòng đề mục của một sao: tên sao đứng đầu dòng, theo sau là hết dòng hoặc dấu ':' (bỏ số thứ tự, gạch đầu dòng)."""
    d = re.sub(r"^[\s\d.)\-−–•*]+", "", nfc(dong)).strip()
    thap = d.lower()
    for ten in sorted(SAO, key=len, reverse=True):
        if thap.startswith(ten):
            sau = d[len(ten):].strip()
            if not sau or sau[0] in ":–−-(":
                return SAO[ten]
    return None


def tach_chi(chu: str) -> tuple[list[str], list[str]]:
    """Danh sách cung trong một dòng độ sáng. Trả (các chi nhận ra, các chữ lạ). Dừng ở dấu ':' (sau đó là lời tả)."""
    dau = nfc(chu).split(":")[0]
    chi, la = [], []
    for manh in re.split(r"[,;.]|\bvà\b", dau):
        m = manh.strip().strip("()").strip()
        if not m:
            continue
        if m.lower() in CHI_KHAC:
            chi.append(CHI_KHAC[m.lower()])
        else:
            la.append(m)
    return chi, la


def trich_do_sang(trang: list[dict], xa: int = 14, cho_noi: int = 7) -> tuple[list[dict], list[dict]]:
    """Đi hết các dòng của một cuốn, giữ tên sao của đề mục gần nhất. Trả (các ô, các dòng cần người xem).

    Hai kiểu trình bày: (1) nhãn và danh sách cung cùng dòng ("− Miếu địa: Tỵ, Ngọ"); (2) nhãn để trống, danh sách
    cung ở dòng sau, có khi cả cụm nhãn đi trước rồi cả cụm danh sách đi sau (lớp chữ của bảng hai cột). Kiểu (2)
    chỉ nhận khi số nhãn bằng số danh sách; lệch thì không gán, báo cho người xem.

    Danh sách cung dài bị ngắt xuống dòng (có khi sang đầu trang sau): một dòng chỉ gồm tên cung, cách danh sách vừa nhận
    không quá `cho_noi` dòng và không trùng cung nào sao ấy đã có, được nối vào danh sách ấy (ô ghi `noi_dong`)."""
    o, can_xem = [], []
    sao, cach = None, 10 ** 6
    nhan, gia_tri = [], []  # kiểu (2): các nhãn đang chờ và các danh sách cung đã gặp
    noi = None  # danh sách cung vừa nhận ở kiểu (1), còn chờ phần xuống dòng: {"sao", "muc", "dong", "con"}
    da_co = set()  # (sao, chi) đã có ô

    def chot(trang_pdf):
        nonlocal nhan, gia_tri
        if nhan and len(nhan) == len(gia_tri):
            for (muc, goc), (chi, dong) in zip(nhan, gia_tri):
                o.extend({"sao": sao, "chi": c, "muc": muc, "trang_pdf": trang_pdf, "cau": f"{goc} {dong}"[:140]} for c in chi)
        elif nhan and gia_tri:
            can_xem.append({"trang_pdf": trang_pdf, "sao": sao, "dong": " / ".join(g for _, g in nhan)[:160],
                            "vi_sao": f"{len(nhan)} nhãn độ sáng nhưng {len(gia_tri)} danh sách cung"})
        nhan, gia_tri = [], []

    for t in trang:
        if noi:
            noi["con"] = max(noi["con"], 3)  # sang trang: còn tên sách chạy đầu trang và số trang chen vào trước phần nối
        for dong in t.get("chu", "").split("\n"):
            dong = dong.strip()
            if not dong:
                continue
            cach += 1
            m = DONG_MUC.match(dong)
            if noi and not nhan and dong.isdigit():
                continue  # số trang
            if noi and not nhan:
                chi, la = ([], ["nhãn"]) if m or ":" in dong else tach_chi(dong)
                if chi and not la and not any((noi["sao"], c) in da_co for c in chi):
                    # dòng chỉ gồm tên cung, đứng ngay sau một danh sách cung: phần xuống dòng của danh sách ấy
                    o.extend({"sao": noi["sao"], "chi": c, "muc": noi["muc"], "trang_pdf": t.get("trang_pdf"),
                              "cau": f"{noi['dong']} / {dong}"[:140], "noi_dong": True} for c in chi)
                    da_co.update((noi["sao"], c) for c in chi)
                    noi["dong"] = f"{noi['dong']} / {dong}"
                    cach = min(cach, 1)
                    continue
                noi["con"] -= 1
                if m or ten_sao_dau_dong(dong) or noi["con"] <= 0:
                    noi = None
            if nhan and not (m and not m.group(2).strip()):
                chi, la = tach_chi(dong) if not m else ([], ["nhãn"])
                if chi and not la and len(gia_tri) < len(nhan):
                    gia_tri.append((chi, dong))
                    if len(gia_tri) == len(nhan):
                        chot(t.get("trang_pdf"))
                    continue
                chot(t.get("trang_pdf"))
            ten = ten_sao_dau_dong(dong)
            if ten and not m:
                sao, cach = ten, 0
                continue
            if not m:
                continue
            muc, phan = MUC[nfc(m.group(1)).lower()], m.group(2).strip()
            if not phan:
                if gia_tri:
                    chot(t.get("trang_pdf"))
                if sao and cach <= xa + len(nhan):
                    nhan.append((muc, dong))
                continue
            chi, la = tach_chi(phan)
            if not chi:
                continue  # câu nói chung về độ sáng ("Miếu địa: Vị trí tốt đẹp nhất…"), không phải danh sách cung
            if not sao or cach > xa:
                can_xem.append({"trang_pdf": t.get("trang_pdf"), "dong": dong[:160], "vi_sao": "không thấy đề mục sao ở gần"})
                continue
            if la:
                can_xem.append({"trang_pdf": t.get("trang_pdf"), "sao": sao, "dong": dong[:160], "vi_sao": f"chữ lạ trong danh sách cung: {la}",
                                "muc": muc, "chu_la": la})
            o += [{"sao": sao, "chi": c, "muc": muc, "trang_pdf": t.get("trang_pdf"), "cau": dong[:140]} for c in chi]
            da_co.update((sao, c) for c in chi)
            noi = {"sao": sao, "muc": muc, "dong": dong[:100], "con": cho_noi}
    chot(None)
    return o, can_xem


def bang_tu_o(o: list[dict]) -> tuple[dict, list[dict]]:
    """Gom các ô thành bảng {sao: {chi: {muc, trang_pdf, cau}}}. Một ô có hai mức khác nhau thì giữ lần đầu và báo."""
    bang, trung = {}, []
    for x in o:
        hang = bang.setdefault(x["sao"], {})
        cu = hang.get(x["chi"])
        if cu and cu["muc"] != x["muc"]:
            trung.append({"sao": x["sao"], "chi": x["chi"], "muc_1": cu["muc"], "trang_1": cu["trang_pdf"], "muc_2": x["muc"], "trang_2": x["trang_pdf"]})
            continue
        hang.setdefault(x["chi"], {"muc": x["muc"], "trang_pdf": x["trang_pdf"], "cau": x["cau"], **({"noi_dong": True} if x.get("noi_dong") else {})})
    return bang, trung


def dien_loai_tru(bang: dict, can_xem: list[dict]) -> list[dict]:
    """Ô duy nhất còn thiếu của một sao, khi danh sách cung của sao ấy có đúng một chữ in sai.

    Sao đã có 11 trên 12 cung và sách có đúng một dòng độ sáng của sao ấy chứa đúng một chữ không phải tên cung
    (bản in ghi "Dần, mẫu"): cung còn thiếu chỉ có thể là chữ in sai ấy. Ô được điền với `cach_biet = "loai_tru"`
    và giữ nguyên chữ sách in, để người đọc thấy đây là suy ra chứ không phải đọc thẳng. Trả danh sách ô đã điền."""
    ra = []
    for sao, hang in bang.items():
        thieu = [c for c in CHI if c not in hang]
        dong = [x for x in can_xem if x.get("sao") == sao and x.get("chu_la")]
        if len(thieu) == 1 and len(dong) == 1 and len(dong[0]["chu_la"]) == 1:
            x = dong[0]
            hang[thieu[0]] = {"muc": x["muc"], "trang_pdf": x["trang_pdf"], "cau": x["dong"][:140], "cach_biet": "loai_tru", "chu_in": x["chu_la"][0]}
            x["da_dien"] = thieu[0]
            ra.append({"sao": sao, "chi": thieu[0], "muc": x["muc"], "chu_in": x["chu_la"][0], "trang_pdf": x["trang_pdf"]})
    return ra


CHI_MA = {"Tý": "ty", "Sửu": "suu", "Dần": "dan", "Mão": "mao", "Thìn": "thin", "Tỵ": "ti", "Ngọ": "ngo", "Mùi": "mui", "Thân": "than",
          "Dậu": "dau", "Tuất": "tuat", "Hợi": "hoi"}
MUC_V2 = [{"ma": "mieu", "ten": "miếu", "nhan": "Miếu địa (sáng nhất)", "diem": 4}, {"ma": "vuong", "ten": "vượng", "nhan": "Vượng địa (sáng)", "diem": 3},
          {"ma": "dac", "ten": "đắc", "nhan": "Đắc địa (khá)", "diem": 2}, {"ma": "binh", "ten": "bình", "nhan": "Bình hòa (trung tính)", "diem": 0},
          {"ma": "ham", "ten": "hãm", "nhan": "Hãm địa (tối)", "diem": -2}]
CHU_TAT = {"紫": "Tử Vi", "机": "Thiên Cơ", "日": "Thái Dương", "武": "Vũ Khúc", "同": "Thiên Đồng", "贞": "Liêm Trinh", "府": "Thiên Phủ", "月": "Thái Âm",
           "贪": "Tham Lang", "巨": "Cự Môn", "相": "Thiên Tướng", "梁": "Thiên Lương", "杀": "Thất Sát", "破": "Phá Quân"}


def khuon_v2(ma_phai: str, ten_sach: str, tep: str, bang: dict, can_xem: list[dict], loai_tru: list[dict]) -> dict:
    """Bảng độ sáng của một cuốn theo khuôn `tu_vi_do_sang_v2` (khuôn của `data/tu_vi/do_sang_toan_thu_zh.json`, ADR-0010).

    `o` là sự thật: từng ô kèm trang và câu sách. `hinh` dựng lại từ `o` bằng chữ viết tắt một chữ Hán cho mỗi chính tinh,
    chỉ để bộ đọc sẵn có (`engine/tu_vi/mieu_vuong_ham._bang_theo_hinh`) đọc được ngay; sách này không in hình ấy."""
    tat = {v: k for k, v in CHU_TAT.items()}
    hinh = {m["ma"]: {ma: "" for ma in CHI_MA.values()} for m in MUC_V2}
    ma_muc = {m["ten"]: m["ma"] for m in MUC_V2}
    o = {}
    for sao in CHINH_TINH:
        for chi in CHI:
            x = bang.get(sao, {}).get(chi)
            if not x:
                continue
            hinh[ma_muc[x["muc"]]][CHI_MA[chi]] += tat[sao]
            o.setdefault(sao, {})[CHI_MA[chi]] = {"muc": x["muc"], "trang_tep": x["trang_pdf"], "cau": x["cau"],
                                                   **({"cach_biet": "loai_tru", "chu_in": x["chu_in"]} if x.get("cach_biet") else {})}
    thieu = [{"sao": s, "chi": CHI_MA[c], "loai": "khong_ghi", "chi_tiet": "Sách không nêu sao này ở cung này (hoặc máy chưa đọc ra)."}
             for s in CHINH_TINH for c in CHI if s in bang and c not in bang[s]]
    return {"schema_version": "tu_vi_do_sang_v2", "phai": ma_phai, "ten_bang": f"{ten_sach} — danh sách cung theo từng mức sáng ở đề mục mỗi sao",
            "nguon": {"sach": ten_sach, "tep": tep, "cach_chep": "Máy đọc lớp chữ của tệp theo trang (scripts/tu_dien_tu_vi.py do-sang); mỗi ô kèm số trang của tệp và "
                      "nguyên dòng sách. Ô ghi cach_biet = loai_tru là suy ra từ chữ in sai, không phải đọc thẳng.",
                      "ghi_chu": "Sách chia năm mức (miếu, vượng, đắc, bình hòa, hãm); không có mức «lợi» và «bất đắc» của hình Toàn Thư."},
            "muc": MUC_V2, "chu_viet_tat": CHU_TAT, "chinh_tinh": CHINH_TINH, "hinh": hinh, "o": o,
            "suy_ra_loai_tru": loai_tru, "ghi_chu_ban_in": thieu,
            "can_nguoi_xem": [{k: v for k, v in x.items() if k in ("trang_pdf", "sao", "dong", "vi_sao", "da_dien")} for x in can_xem]}


def doc_khuon_v2(d: dict) -> dict:
    """{sao: {chi: tên mức}} từ một tệp khuôn v2 (đọc như `mieu_vuong_ham._bang_theo_hinh`: bỏ ô bản in ghi hai lần hoặc không ghi)."""
    ten_muc = {m["ma"]: m["ten"] for m in d["muc"]}
    chi_ten = {v: k for k, v in CHI_MA.items()}
    bo = {(g["sao"], g["chi"]) for g in d.get("ghi_chu_ban_in", [])}
    bang: dict = {}
    for ma, cot in d["hinh"].items():
        for chi, cac_chu in cot.items():
            for c in cac_chu:
                sao = d["chu_viet_tat"].get(c)
                if sao in CHINH_TINH and (sao, chi) not in bo:
                    bang.setdefault(sao, {})[chi_ten[chi]] = ten_muc[ma]
    return bang


NHOM = {"miếu": "sang", "vượng": "sang", "đắc": "sang", "hãm": "toi", "lạc": "toi", "bất đắc": "toi"}


def so_ba_bang(may: dict, sach: dict, hinh: dict) -> dict:
    """So từng ô của ba bảng {sao: {chi: mức}}: bảng máy đang dùng, bảng của một sách, bảng chép từ hình.

    Mức so theo tên; riêng nhóm sáng / giữa / tối (miếu, vượng, đắc | bình, lợi | hãm, lạc, bất đắc) cho biết hai bảng
    có cùng phía không dù khác tên mức."""
    dem = collections.Counter()
    o = []
    for s in CHINH_TINH:
        for c in CHI:
            a, b, h = may.get(s, {}).get(c), sach.get(s, {}).get(c), hinh.get(s, {}).get(c)
            if b is None or h is None:
                dem["thieu_mot_bang"] += 1
                continue
            na, nb, nh = (NHOM.get(x, "giua") for x in (a, b, h))
            dem["sach_va_hinh_cung_muc" if b == h else "sach_va_hinh_cung_phia" if nb == nh else "sach_va_hinh_trai_phia" if {nb, nh} == {"sang", "toi"}
                else "sach_va_hinh_lech_mot_bac"] += 1
            dem["may_giong_sach" if a == b else "may_khac_sach"] += 1
            dem["may_giong_hinh" if a == h else "may_khac_hinh"] += 1
            if a != b and a != h:
                dem["may_khong_giong_ben_nao"] += 1
                if b == h:
                    dem["may_khac_trong_khi_sach_va_hinh_cung_muc"] += 1
            if na != nb and na != nh and nb == nh and "giua" not in (na,) and {na, nb} == {"sang", "toi"}:
                o.append({"sao": s, "chi": c, "may": a, "sach": b, "hinh": h})
    return {"dem": dict(dem), "may_trai_phia_ca_hai": o}


def so_muc(may: str | None, sach: str | None) -> str:
    if sach is None:
        return "sach_khong_neu"
    if may is None:
        return "may_khong_co"
    if may == sach:
        return "khop"
    if (may in SANG and sach in TOI) or (may in TOI and sach in SANG):
        return "trai_phia"
    return "khac_muc"


def so_voi_may(bang: dict, may: dict) -> dict:
    """So bảng của một cuốn với bảng máy đang dùng, trên 14 chính tinh × 12 cung."""
    dem, o = collections.Counter(), []
    for sao in CHINH_TINH:
        for chi in CHI:
            m = may.get(sao, {}).get(chi)
            s = bang.get(sao, {}).get(chi, {}).get("muc")
            kq = so_muc(m, s)
            dem[kq] += 1
            if kq in ("khac_muc", "trai_phia"):
                o.append({"sao": sao, "chi": chi, "may": m, "sach": s, "loai": kq, "trang_pdf": bang[sao][chi]["trang_pdf"], "cau": bang[sao][chi]["cau"]})
    return {"dem": dict(dem), "lech": o}


def so_hai_sach(b1: dict, b2: dict) -> dict:
    """Hai cuốn có nói cùng một ô thì có cùng mức không (trên 14 chính tinh)."""
    dem, khac = collections.Counter(), []
    for sao in CHINH_TINH:
        for chi in CHI:
            x, y = b1.get(sao, {}).get(chi, {}).get("muc"), b2.get(sao, {}).get(chi, {}).get("muc")
            if x is None or y is None:
                dem["mot_ben_khong_neu"] += 1
            elif x == y:
                dem["khop"] += 1
            else:
                dem["khac"] += 1
                khac.append({"sao": sao, "chi": chi, "sach_1": x, "sach_2": y})
    return {"dem": dict(dem), "khac": khac}


VIET_TAT = {"miếu": "M", "vượng": "V", "đắc": "Đ", "lợi": "Lợi", "bình": "B", "bất đắc": "Bđ", "lạc": "L", "hãm": "H", None: "·"}


def bao_cao_do_sang(ra: dict, may: dict, hinh: dict | None = None, ten_hinh: str = "", ghi_chu_hinh: str = "") -> str:
    """Bản đọc cho người: mỗi sao một bảng nhỏ, hàng máy và hàng từng cuốn, kèm trang nguồn."""
    sach = ra["sach"]
    d = ["# Bảng độ sáng của 14 chính tinh: sách nói gì, máy đang dùng gì", "",
         "Máy sinh từ `scripts/tu_dien_tu_vi.py do-sang`. Chữ sách lấy từ lớp chữ của PDF (đã giải mã bộ mã cũ), mỗi ô trong "
         "`data/tu_dien_co_nguon/do_sang.json` kèm câu sách và số trang PDF. Chưa người duyệt. Tệp này không sửa bảng máy đang dùng "
         "(`data/tu_vi/mieu_vuong_ham.json`).", "",
         "Ký hiệu: M miếu · V vượng · Đ đắc · Lợi lợi ích · B bình hoà · Bđ bất đắc · L lạc · H hãm · «·» sách không nêu. "
         "Ô in đậm là ô sách khác máy; thêm dấu ‼ là trái phía (bên sáng, bên tối). Chữ nghiêng là ô suy ra bằng loại trừ.", "", "## Con số", "",
         "| Nguồn | Sao có danh sách | Ô chính tinh đọc được (trên 168) | Trong đó suy ra bằng loại trừ | Khớp máy | Khác mức | Trái phía | Sách không nêu | Dòng cần người xem |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
    for k, v in sach.items():
        c = v["so_voi_may"]["dem"]
        d.append(f"| {v['ten']} | {v['so_sao']} | {v['o_chinh_tinh']} | {len(v.get('suy_ra_loai_tru', []))} | {c.get('khop', 0)} | {c.get('khac_muc', 0)} | "
                 f"{c.get('trai_phia', 0)} | {c.get('sach_khong_neu', 0)} | {len([x for x in v['can_xem'] if not x.get('da_dien')])} |")
    for k, v in sach.items():
        for x in v.get("suy_ra_loai_tru", []):
            d += ["", f"Ô suy ra bằng loại trừ: {x['sao']} ở {x['chi']} = {x['muc']}. Sách in «{x['chu_in']}» trong danh sách {x['muc']} (trang tệp {x['trang_pdf']}); "
                      f"{x['chi']} là cung duy nhất sao này chưa có."]
    if hinh:
        d += ["", f"## So ba bảng: máy đang dùng, sách, và {ten_hinh}", "",
              "Bảng hình là bản chép từ ảnh quét của sách (ADR-0010, khuôn `tu_vi_do_sang_v2`). " + (ghi_chu_hinh + " " if ghi_chu_hinh else "")
              + "«Cùng phía»: khác tên mức nhưng cùng bên sáng, bên giữa hoặc bên tối.", "",
              "| Sách | Ô cả sách và hình cùng nêu | Sách và hình cùng mức | Cùng phía | Lệch một bậc qua mức giữa | Trái phía | Máy giống sách | Máy giống hình | "
              "Máy không giống bên nào | … trong khi sách và hình cùng mức |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for k, v in sach.items():
            c = v["so_ba_bang"]["dem"]
            chung = 168 - c.get("thieu_mot_bang", 0)
            d.append(f"| {v['ten']} | {chung} | {c.get('sach_va_hinh_cung_muc', 0)} | {c.get('sach_va_hinh_cung_phia', 0)} | {c.get('sach_va_hinh_lech_mot_bac', 0)} | "
                     f"{c.get('sach_va_hinh_trai_phia', 0)} | {c.get('may_giong_sach', 0)} | {c.get('may_giong_hinh', 0)} | {c.get('may_khong_giong_ben_nao', 0)} | "
                     f"{c.get('may_khac_trong_khi_sach_va_hinh_cung_muc', 0)} |")
        for k, v in sach.items():
            o = v["so_ba_bang"]["may_trai_phia_ca_hai"]
            if o:
                d += ["", f"Ô máy đang dùng trái phía với cả «{v['ten']}» lẫn hình ({len(o)} ô): "
                          + "; ".join(f"{x['sao']} ở {x['chi']} (máy {x['may']}, sách {x['sach']}, hình {x['hinh']})" for x in o) + "."]
    ten = list(sach)
    for i in range(len(ten)):
        for j in range(i + 1, len(ten)):
            c = ra["so_hai_sach"][f"{ten[i]}|{ten[j]}"]["dem"]
            d += ["", f"Hai cuốn «{sach[ten[i]]['ten']}» và «{sach[ten[j]]['ten']}» cùng nói về {c.get('khop', 0) + c.get('khac', 0)} ô: "
                      f"{c.get('khop', 0)} ô cùng mức, {c.get('khac', 0)} ô khác mức."]
    d += ["", "## Từng sao", ""]
    for sao in CHINH_TINH:
        d += [f"### {sao}", "", "| | " + " | ".join(CHI) + " | Trang PDF |", "|---|" + "---|" * 12 + "---|",
              "| Máy đang dùng | " + " | ".join(VIET_TAT[may.get(sao, {}).get(c)] for c in CHI) + " | |"]
        if hinh:
            d.append(f"| {ten_hinh.split(' (')[0]} | " + " | ".join(VIET_TAT[hinh.get(sao, {}).get(c)] for c in CHI) + " | |")
        for k, v in sach.items():
            hang, o = v["bang"].get(sao, {}), []
            for c in CHI:
                x, m = hang.get(c, {}).get("muc"), may.get(sao, {}).get(c)
                kq = so_muc(m, x)
                chu = f"*{VIET_TAT[x]}*" if hang.get(c, {}).get("cach_biet") else VIET_TAT[x]
                o.append(f"**{chu}{'‼' if kq == 'trai_phia' else ''}**" if kq in ("khac_muc", "trai_phia") else chu)
            tr = sorted({str(x["trang_pdf"]) for x in hang.values() if x.get("trang_pdf")})
            d.append(f"| {v['ten'].split(' (')[0]} | " + " | ".join(o) + f" | {', '.join(tr)} |")
        d.append("")
    d += ["## Dòng máy không dám gán, cần người xem ảnh trang", ""]
    for k, v in sach.items():
        for x in v["can_xem"]:
            if x.get("da_dien"):
                continue
            d.append(f"- {v['ten']}, trang PDF {x.get('trang_pdf')}{', sao ' + x['sao'] if x.get('sao') else ''}: «{x['dong']}» ({x['vi_sao']})")
    return "\n".join(d) + "\n"


def lenh_do_sang(a) -> int:
    may = json.loads(a.bang_may.read_text(encoding="utf-8"))["table"]
    tep_hinh = getattr(a, "bang_hinh", None)
    d_hinh = json.loads(tep_hinh.read_text(encoding="utf-8")) if tep_hinh and tep_hinh.exists() else None
    hinh = doc_khuon_v2(d_hinh) if d_hinh else None
    ra = {"_ghi_chu": "Máy rút từ chữ sách (scripts/tu_dien_tu_vi.py do-sang). Mỗi ô kèm câu sách và trang PDF. Chưa người duyệt. "
                      "Không thay bảng máy đang dùng (data/tu_vi/mieu_vuong_ham.json).",
          "chi": CHI, "sach": {}}
    for thu_muc, ten in SACH_DO_SANG.items():
        tep = a.kho / thu_muc / "trang.jsonl"
        if not tep.exists():
            print(f"chưa có {tep}", file=sys.stderr)
            continue
        o, can_xem = trich_do_sang(doc_trang(tep))
        bang, trung = bang_tu_o(o)
        loai_tru = dien_loai_tru(bang, can_xem)
        ra["sach"][thu_muc] = {"ten": ten, "so_o": sum(len(h) for h in bang.values()), "so_sao": len(bang),
                               "o_chinh_tinh": sum(len(bang.get(s, {})) for s in CHINH_TINH), "bang": bang, "trung_mau_thuan": trung,
                               "suy_ra_loai_tru": loai_tru, "can_xem": can_xem, "so_voi_may": so_voi_may(bang, may)}
        if hinh:
            ra["sach"][thu_muc]["so_ba_bang"] = so_ba_bang(may, {s: {c: x["muc"] for c, x in h.items()} for s, h in bang.items()}, hinh)
        thong_tin = json.loads((a.kho / thu_muc / "sach.json").read_text(encoding="utf-8")) if (a.kho / thu_muc / "sach.json").exists() else {}
        ma = MA_PHAI.get(thu_muc, thu_muc.replace("-", "_"))
        a.ra.mkdir(parents=True, exist_ok=True)
        (a.ra / f"do_sang_{ma}.json").write_text(
            json.dumps(khuon_v2(ma, ten, thong_tin.get("tep", ""), bang, can_xem, loai_tru), ensure_ascii=False, indent=1), encoding="utf-8")
    ten = list(ra["sach"])
    ra["so_hai_sach"] = {f"{ten[i]}|{ten[j]}": so_hai_sach(ra["sach"][ten[i]]["bang"], ra["sach"][ten[j]]["bang"])
                         for i in range(len(ten)) for j in range(i + 1, len(ten))}
    a.ra.mkdir(parents=True, exist_ok=True)
    (a.ra / "do_sang.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
    if a.bao_cao:
        a.bao_cao.write_text(bao_cao_do_sang(ra, may, hinh, d_hinh.get("ten_bang", "hình trong sách") if d_hinh else "",
                                             getattr(a, "ghi_chu_bang_hinh", None) or ""), encoding="utf-8")
    print(json.dumps({k: {"so_sao": v["so_sao"], "so_o": v["so_o"], "o_chinh_tinh": v["o_chinh_tinh"], "trung_mau_thuan": len(v["trung_mau_thuan"]),
                          "can_xem": len([x for x in v["can_xem"] if not x.get("da_dien")]), "loai_tru": len(v["suy_ra_loai_tru"]),
                          **v["so_voi_may"]["dem"], **({"ba_bang": v["so_ba_bang"]["dem"]} if hinh else {})} for k, v in ra["sach"].items()}, ensure_ascii=False))
    return 0

# ───────────────────────── thuật ngữ: câu định nghĩa có nguồn ─────────────────────────
THUAT_NGU_THEM = ["Miếu địa", "Vượng địa", "Đắc địa", "Hãm địa", "Bình hòa", "tọa thủ", "đơn thủ", "đồng cung", "hội hợp", "xung chiếu",
                  "tam hợp", "nhị hợp", "lục hợp", "giáp cung", "chính diệu", "vô chính diệu", "tam phương tứ chính", "đại hạn", "tiểu hạn",
                  "lưu niên", "Tuần", "Triệt", "Mệnh", "Thân", "Cục", "nhàn cung", "cường cung", "nhược cung", "sát tinh", "cát tinh",
                  "hung tinh", "bại tinh", "Tứ Hóa", "Lục Sát", "Tứ Sát", "Đào Hoa", "nguyên thần", "phi hóa", "tự hóa", "cung khí"]
SAU_DINH_NGHIA = re.compile(r"^\s*(:|–|−|\(|là\b|tức là\b|nghĩa là\b|chủ về\b|chủ\b)", re.I)
DAU_DONG = re.compile(r"^[\s\d.)\-−–•*+]*$")


def ds_thuat_ngu() -> dict[str, str]:
    """Thuật ngữ đã biết: {dạng chữ thường: dạng chuẩn}, gom từ các từ điển sẵn có của kho và danh sách bổ sung ở trên."""
    ra = {t.lower(): t for t in CHINH_TINH + PHU_TINH + THUAT_NGU_THEM}
    tep = GOC / "engine/yi_lexicon/tu_dien_thuan_viet.json"
    if tep.exists():
        for t in json.loads(tep.read_text(encoding="utf-8")).get("tu_dien", {}):
            ra.setdefault(nfc(t).lower(), nfc(t))
    try:
        sys.path.insert(0, str(GOC))
        from engine.tu_vi import concept_dict
        for t in concept_dict.all_terms():
            t = nfc(t).strip()
            if 2 < len(t) <= 40 and "," not in t:
                ra.setdefault(t.lower(), t)
    except Exception:  # noqa: BLE001 — thiếu từ điển khái niệm thì dùng phần còn lại
        pass
    return ra


def tim_dinh_nghia(trang: list[dict], thuat_ngu: dict[str, str], moi_kieu: int = 2) -> tuple[dict, dict]:
    """Trong một cuốn: đếm số lần gặp từng thuật ngữ và nhặt câu định nghĩa. Trả ({thuật ngữ: số lần}, {thuật ngữ: [câu]}).

    Câu định nghĩa: thuật ngữ đứng đầu dòng rồi tới ':' / '–' (kiểu "muc_tu"), hoặc thuật ngữ đi liền "là", "tức là",
    "nghĩa là", "chủ về" (kiểu "cau_la"). Chỉ chép câu sách, không diễn lại."""
    mau = re.compile(r"(?<![\w])(" + "|".join(re.escape(t) for t in sorted(thuat_ngu, key=len, reverse=True)) + r")(?![\w])", re.I)
    dem, cau = collections.Counter(), collections.defaultdict(list)
    for t in trang:
        dong = [d.strip() for d in nfc(t.get("chu", "")).split("\n")]
        for i, d in enumerate(dong):
            for m in mau.finditer(d):
                ten = thuat_ngu.get(m.group(1).lower())
                if not ten:
                    continue  # chữ hoa lạ (İ của tiếng Thổ…) khớp không phân biệt hoa thường nhưng không có trong bảng
                dem[ten] += 1
                sau = d[m.end():]
                if not SAU_DINH_NGHIA.match(sau) or len(sau.strip()) < 18:
                    continue
                kieu = "muc_tu" if DAU_DONG.match(d[:m.start()]) and sau.lstrip()[:1] in ":–−" else "cau_la"
                if kieu == "cau_la" and not (DAU_DONG.match(d[:m.start()]) or d[:m.start()].rstrip().endswith((".", ";", ":"))):
                    continue  # thuật ngữ nằm giữa câu: không phải câu mở đầu định nghĩa
                if sum(1 for c in cau[ten] if c["kieu"] == kieu) >= moi_kieu:
                    continue
                doan = d[m.start():]
                if not doan.rstrip().endswith((".", ";", ":", "!", "?")) and i + 1 < len(dong):
                    doan += " " + dong[i + 1]
                cau[ten].append({"kieu": kieu, "trang_pdf": t.get("trang_pdf"), "khoi": t.get("khoi"), "cau": doan[:240]})
    return dict(dem), dict(cau)


def lenh_thuat_ngu(a) -> int:
    thuat_ngu = ds_thuat_ngu()
    ra = {}
    sach = {}
    for tep in sorted(a.kho.glob("*/trang.jsonl")):
        trang = doc_trang(tep)
        if sum(len(HAN.findall(t.get("chu", ""))) for t in trang) > sum(len(t.get("chu", "")) for t in trang) * 0.6:
            continue  # sách thuần chữ Hán: không tìm thuật ngữ tiếng Việt
        thong = json.loads((tep.parent / "sach.json").read_text(encoding="utf-8")) if (tep.parent / "sach.json").exists() else {}
        sach[tep.parent.name] = thong.get("ten") or tep.parent.name
        dem, cau = tim_dinh_nghia(trang, thuat_ngu)
        for ten, n in dem.items():
            muc = ra.setdefault(ten, {"so_lan": 0, "sach": {}, "dinh_nghia": []})
            muc["so_lan"] += n
            muc["sach"][tep.parent.name] = n
        for ten, ds in cau.items():
            ra[ten]["dinh_nghia"] += [{"sach": tep.parent.name, **c} for c in ds]
    for muc in ra.values():  # mỗi thuật ngữ giữ tối đa `toi_da` câu, ưu tiên kiểu mục từ và mỗi cuốn một câu
        ds = sorted(muc["dinh_nghia"], key=lambda c: (c["kieu"] != "muc_tu", -muc["sach"].get(c["sach"], 0)))
        giu = []
        for luot in (1, 2):  # lượt 1: mỗi cuốn một câu; lượt 2: lấp cho đủ
            for c in ds:
                if len(giu) < a.toi_da and c not in giu and not (luot == 1 and any(x["sach"] == c["sach"] for x in giu)):
                    giu.append(c)
        muc["dinh_nghia"] = giu
        muc["so_sach"] = len(muc["sach"])
    kq = {"_ghi_chu": "Máy nhặt câu sách (scripts/tu_dien_tu_vi.py thuat-ngu). Mỗi câu kèm sách + trang PDF (tệp doc / docx không có trang thì "
                     "ghi số khối). Chưa người duyệt; câu là lời sách, không phải lời của hệ thống.",
          "sach": sach, "thuat_ngu": dict(sorted(ra.items(), key=lambda kv: -kv[1]["so_lan"]))}
    # Bản đầy đủ có nguyên câu sách (sách còn bản quyền): để ngoài git. Bản vào git chỉ có con số và chỗ tra (sách, trang).
    a.ra_cau.mkdir(parents=True, exist_ok=True)
    (a.ra_cau / "thuat_ngu.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    chi_muc = {"_ghi_chu": "Chỉ mục thuật ngữ Tử Vi trong các sách đã đọc thành chữ (scripts/tu_dien_tu_vi.py thuat-ngu). Mỗi thuật ngữ: số lần gặp, "
                           "số cuốn, các cuốn dùng nhiều nhất, và chỗ có câu định nghĩa (thư mục sách + trang PDF; kiểu `muc_tu` là mục từ «X: …», "
                           "`cau_la` là câu «X là …»). Nguyên câu nằm ở bản đầy đủ ngoài git; có thư viện thì tra lại được theo trang.",
               "sach": sach,
               "thuat_ngu": {ten: {"so_lan": m["so_lan"], "so_sach": m["so_sach"],
                                   "sach_dung_nhieu": dict(sorted(m["sach"].items(), key=lambda kv: -kv[1])[:6]),
                                   "cho_co_dinh_nghia": [{k: c[k] for k in ("sach", "trang_pdf", "khoi", "kieu") if c.get(k) is not None} for c in m["dinh_nghia"]]}
                             for ten, m in kq["thuat_ngu"].items()}}
    a.ra.mkdir(parents=True, exist_ok=True)
    (a.ra / "thuat_ngu_chi_muc.json").write_text(json.dumps(chi_muc, ensure_ascii=False, indent=1), encoding="utf-8")
    co = sum(1 for m in ra.values() if m["dinh_nghia"])
    print(json.dumps({"sach": len(sach), "thuat_ngu_da_biet": len(thuat_ngu), "gap_trong_sach": len(ra), "co_cau_dinh_nghia": co,
                      "so_cau": sum(len(m["dinh_nghia"]) for m in ra.values())}, ensure_ascii=False))
    return 0


# ───────────────────────── song ngữ: chữ Hán ↔ tên Hán Việt ─────────────────────────
HAN = re.compile(r"[\u3400-\u9fff]")
CUM_HAN = re.compile(r"[\u3400-\u9fff]+")
TU_VIET = re.compile(r"[^\W\d_]+", re.UNICODE)


def cap_doan_song_ngu(trang: list[dict]) -> list[tuple[str, str, int | None]]:
    """Ghép mỗi cụm dòng chữ Hán với cụm dòng chữ Việt đi liền sau nó (bản dịch). Trả [(Hán, Việt, trang PDF của cụm Hán)]."""
    cap, han, viet, tr = [], [], [], None
    for t in trang:
        for d in nfc(t.get("chu", "")).split("\n"):
            d = d.strip()
            if not d:
                continue
            so_han = len(HAN.findall(d))
            la_han = so_han >= 4 and so_han * 2 >= sum(1 for c in d if not c.isspace() and c.isalnum())
            if la_han:
                if viet:
                    cap.append(("".join(han), " ".join(viet), tr))
                    han, viet = [], []
                if not han:
                    tr = t.get("trang_pdf")
                han.append(d)
            elif han and so_han < 4:
                viet.append(d)
    if han and viet:
        cap.append(("".join(han), " ".join(viet), tr))
    return cap


def cum_n(day: list[str], n: int) -> set:
    return {tuple(day[i:i + n]) for i in range(len(day) - n + 1)}


def rut_cap_han_viet(cap: list[tuple[str, str, int | None]], it_nhat: int = 8, chat: float = 0.5) -> list[dict]:
    """Đếm cụm chữ Hán n chữ và cụm tiếng Việt n tiếng (tiếng đầu viết hoa) cùng xuất hiện trong một cặp đoạn.

    Giữ cặp gặp cùng nhau ít nhất `it_nhat` lần, độ chặt 2·c / (c_hán + c_việt) từ `chat` trở lên, và là lựa chọn
    tốt nhất của nhau theo cả hai chiều. Âm Hán Việt giữ nguyên số tiếng nên chỉ so cụm cùng độ dài (2 tới 4)."""
    dem_h, dem_v, dem_c, vd = collections.Counter(), collections.Counter(), collections.Counter(), {}
    mat = collections.Counter()  # dạng viết hay gặp nhất của cụm tiếng Việt
    tach = []
    for h, v, tr in cap:
        cum_h = set()
        for doan in CUM_HAN.findall(h):
            for n in (2, 3, 4, 5):  # cụm 5 chữ chỉ để biết một cụm ngắn hơn có phải mảnh của cụm dài không
                cum_h |= {doan[i:i + n] for i in range(len(doan) - n + 1)}
        tu = TU_VIET.findall(v)
        cum_v = set()
        for n in (2, 3, 4):
            for i in range(len(tu) - n + 1):
                if tu[i][:1].isupper():
                    khoa = tuple(x.lower() for x in tu[i:i + n])
                    cum_v.add(khoa)
                    mat[(khoa, " ".join(tu[i:i + n]))] += 1
        dem_h.update(cum_h)
        dem_v.update(cum_v)
        tach.append((cum_h, cum_v, tr))
    du_h = {x for x, c in dem_h.items() if c >= it_nhat and len(x) <= 4}
    dai_hon = collections.defaultdict(int)  # cụm Hán → số lần gặp của cụm dài hơn một chữ hay gặp nhất chứa nó
    for x, c in dem_h.items():
        if len(x) >= 3:
            for manh in (x[1:], x[:-1]):
                dai_hon[manh] = max(dai_hon[manh], c)
    du_v = {x for x, c in dem_v.items() if c >= it_nhat}
    for cum_h, cum_v, tr in tach:
        theo_n = collections.defaultdict(list)
        for x in cum_v & du_v:
            theo_n[len(x)].append(x)
        for x in cum_h & du_h:
            for y in theo_n.get(len(x), ()):
                dem_c[(x, y)] += 1
                vd.setdefault((x, y), tr)
    diem = {k: 2 * c / (dem_h[k[0]] + dem_v[k[1]]) for k, c in dem_c.items() if c >= it_nhat}
    nhat_h, nhat_v = {}, {}
    for (x, y), d in diem.items():
        if d > nhat_h.get(x, (0, None))[0]:
            nhat_h[x] = (d, y)
        if d > nhat_v.get(y, (0, None))[0]:
            nhat_v[y] = (d, x)
    dang = {}
    for (khoa, viet), c in mat.items():
        if c > dang.get(khoa, (0, ""))[0]:
            dang[khoa] = (c, viet)
    ra = []
    for (x, y), d in diem.items():
        if d >= chat and nhat_h[x][1] == y and nhat_v[y][1] == x:
            if dai_hon[x] >= 0.8 * dem_h[x]:
                continue  # hầu như lúc nào cũng nằm trong một cụm dài hơn: là mảnh vụn, không phải thuật ngữ
            ra.append({"han": x, "han_viet": dang[y][1], "cung_gap": dem_c[(x, y)], "do_chat": round(d, 3), "so_lan_han": dem_h[x],
                       "so_lan_viet": dem_v[y], "trang_pdf_vi_du": vd[(x, y)]})
    gan_am(ra)
    phan_loai_cap(ra)
    return sorted(ra, key=lambda r: -r["cung_gap"])


HU_TU = set("在则的之或为是有与和及而若如其此不亦即所以于也者乃且但因故凡宜")  # hư từ: có mặt ở đâu cũng là mảnh câu
DONG_TU = set("化入会加遇居守照夹冲同坐")  # đứng cuối: câu bị cắt trước tân ngữ (化禄入, 破军同)
DONG_GIUA = set("入会加遇居守照夹冲坐")  # đứng giữa: một cụm có động từ (禄入兄, 太阳守命)
KHONG_PHAI_MANH = {"天同", "四化", "同宫", "三合", "六合"}


def phan_loai_cap(cap: list[dict]) -> None:
    """Gắn `loai` cho từng cặp: `tu` (một thuật ngữ), `ghep` (ghép từ các cặp ngắn hơn đã có: «Tử Vi Thất Sát»),
    `cum` (cụm có động từ ở giữa: 太阳守命 = «Thái Dương thủ mệnh»), `manh_cau` (mảnh của câu: có hư từ, hoặc kết bằng
    một động từ bị cắt mất tân ngữ, như 天机在 = «Thiên Cơ tại», 化禄入 = «Hóa Lộc nhập»)."""
    chac = {r["han"] for r in cap if r.get("tu_kiem") == "am_khop"}

    def ghep_duoc(h: str) -> bool:
        return any(h[:i] in chac and (h[i:] in chac or ghep_duoc(h[i:])) for i in range(2, len(h) - 1))

    for r in cap:
        h = r["han"]
        if h in KHONG_PHAI_MANH:
            r["loai"] = "tu"
        elif set(h) & HU_TU or h[-1] in DONG_TU:
            r["loai"] = "manh_cau"
        elif set(h[1:-1]) & DONG_GIUA:
            r["loai"] = "cum"
        else:
            r["loai"] = "ghep" if len(h) >= 4 and ghep_duoc(h) else "tu"


def bang_am(cap: list[dict]) -> dict[str, dict]:
    """Từ các cặp đã rút, bỏ phiếu âm đọc cho từng chữ Hán (chữ thứ i ↔ tiếng thứ i). Trả {chữ: {am, so_cap, phieu}}."""
    phieu, so_cap = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for r in cap:
        tieng = r["han_viet"].lower().split()
        if len(tieng) != len(r["han"]):
            continue
        for c, t in zip(r["han"], tieng):
            phieu[c][t] += r["cung_gap"]
            so_cap[c][t] += 1
    return {c: {"am": p.most_common(1)[0][0], "so_cap": so_cap[c][p.most_common(1)[0][0]], "phieu": dict(p.most_common(3))} for c, p in phieu.items()}


def gan_am(cap: list[dict]) -> None:
    """Tự kiểm: âm của từng chữ trong cặp có trùng âm mà đa số các cặp khác bỏ phiếu cho chữ ấy không.

    `am_khop`: mọi chữ trùng âm đa số, và mỗi chữ có ít nhất một cặp khác làm chứng. `am_lech`: có chữ trái âm đa số
    (ghép lệch, hoặc sách dịch nghĩa chứ không phiên âm, như 子女 = Tử Tức). `it_doi_chung`: chưa đủ cặp khác để kiểm."""
    am = bang_am(cap)
    for r in cap:
        tieng = r["han_viet"].lower().split()
        if len(tieng) != len(r["han"]):
            r["tu_kiem"] = "am_lech"
        elif any(am[c]["am"] != t for c, t in zip(r["han"], tieng)):
            r["tu_kiem"] = "am_lech"
        elif all(am[c]["so_cap"] >= 2 for c in r["han"]):
            r["tu_kiem"] = "am_khop"
        else:
            r["tu_kiem"] = "it_doi_chung"


def lenh_song_ngu(a) -> int:
    tat_ca, theo_sach = [], {}
    for thu_muc in a.sach:
        tep = a.kho / thu_muc / "trang.jsonl"
        if not tep.exists():
            print(f"chưa có {tep}", file=sys.stderr)
            continue
        cap = cap_doan_song_ngu(doc_trang(tep))
        theo_sach[thu_muc] = len(cap)
        tat_ca += [(h, v, (thu_muc, tr)) for h, v, tr in cap]
    ds = rut_cap_han_viet(tat_ca, a.it_nhat, a.chat)
    for r in ds:
        sach, tr = r.pop("trang_pdf_vi_du")
        r["vi_du"] = {"sach": sach, "trang_pdf": tr}
    # đối chiếu với các cặp người đã duyệt trong từ điển thuần Việt của kho
    tep = GOC / "engine/yi_lexicon/tu_dien_thuan_viet.json"
    chuan = {e["han"]: nfc(e.get("han_viet") or t) for t, e in json.loads(tep.read_text(encoding="utf-8")).get("tu_dien", {}).items()
             if e.get("han")} if tep.exists() else {}
    khop = sai = 0
    for r in ds:
        if r["han"] in chuan:
            dung = chuan[r["han"]].lower() == r["han_viet"].lower()
            r["doi_chieu_tu_dien"] = "khop" if dung else f"khac: {chuan[r['han']]}"
            khop += dung
            sai += not dung
    kq = {"_ghi_chu": "Máy rút từ sách song ngữ bằng cách đếm cùng xuất hiện (scripts/tu_dien_tu_vi.py song-ngu). Chưa người duyệt. "
                     "`tu_kiem`: am_khop = âm từng chữ trùng âm mà các cặp khác bỏ phiếu; am_lech = ghép lệch hoặc sách dịch nghĩa; "
                     "it_doi_chung = chưa đủ cặp khác để kiểm. `loai`: tu = một thuật ngữ; ghep = ghép từ cặp ngắn hơn; cum = cụm có động từ; "
                     "manh_cau = mảnh câu. "
                     "Dùng làm từ điển thì lấy loai = tu và tu_kiem = am_khop. "
                     "`doi_chieu_tu_dien` so với cặp đã có trong engine/yi_lexicon/tu_dien_thuan_viet.json.",
          "so_cap_doan": theo_sach, "doi_chieu": {"khop": khop, "khac": sai},
          "tu_kiem": dict(collections.Counter(r["tu_kiem"] for r in ds)),
          "loai": dict(collections.Counter(r["loai"] for r in ds)),
          "so_tu_chac": sum(1 for r in ds if r["loai"] == "tu" and r["tu_kiem"] == "am_khop"),
          "am_tung_chu": {c: v for c, v in sorted(bang_am([r for r in ds if r["tu_kiem"] == "am_khop"]).items(), key=lambda kv: -kv[1]["so_cap"])},
          "cap": ds}
    a.ra.mkdir(parents=True, exist_ok=True)
    (a.ra / "han_viet.json").write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"cap_doan": theo_sach, "so_cap_tu": len(ds), "tu_kiem": kq["tu_kiem"], "loai": kq["loai"], "so_tu_chac": kq["so_tu_chac"],
                      "so_chu_co_am": len(kq["am_tung_chu"]), "doi_chieu": kq["doi_chieu"]}, ensure_ascii=False))
    return 0



# ---------------------------------------------------------------- neo cặp Hán – Hán Việt vào một cuốn chữ Hán đã đọc theo trang
# Chữ phồn thể hay gặp trong tên sao, tên cung → chữ giản thể (sách chữ Hán trong kho là bản giản thể). Không có thư viện đổi chữ trong
# môi trường nên bảng này chỉ phủ chữ của nghề; chữ ngoài bảng thì cặp ấy được báo «không gặp», không đoán.
PHON_GIAN = dict(zip("祿機陰陽貞貪門軍殺輔鈴羅馬傷壽權財遷僕宮廟龍鳳閣鸞歲喪貫弔氣書帶臨養長絕時無會見沖對與為則發貴賤災禍離鄉剋虛華蓋鉞"
                     "陣將軍衝紅鸞處孫雙體開關應歸讀號萬與慶習專",
                     "禄机阴阳贞贪门军杀辅铃罗马伤寿权财迁仆宫庙龙凤阁鸾岁丧贯吊气书带临养长绝时无会见冲对与为则发贵贱灾祸离乡克虚华盖钺"
                     "阵将军冲红鸾处孙双体开关应归读号万与庆习专"))


def neo_han(cap: list[dict], trang: list[dict]) -> dict:
    """Ghi vào từng cặp chỗ gặp chữ Hán của nó trong một cuốn chữ Hán: số lần, số trang, trang đầu. Trả về con số tổng."""
    # bỏ khoảng trắng và dấu liệt kê «、»: bản in ngày nay chấm «机、月、同、梁» giữa các tên sao viết tắt
    chu = [(t["trang_pdf"], re.sub(r"[\s、､]+", "", t.get("chu") or "")) for t in trang]
    gap = qua_gian = 0
    for r in cap:
        dang = [r["han"]]
        gian = "".join(PHON_GIAN.get(c, c) for c in r["han"])
        if gian != r["han"]:
            dang.append(gian)
        tot = None
        for d in dang:
            so = so_trang = 0
            dau = None
            for p, t in chu:
                k = t.count(d)
                if k:
                    so, so_trang, dau = so + k, so_trang + 1, dau if dau is not None else p
            if so and (tot is None or so > tot["so_lan"]):
                tot = {"so_lan": so, "so_trang": so_trang, "trang_dau": dau, **({"dang_gian": d} if d != r["han"] else {})}
        r["neo_han"] = tot or {"so_lan": 0}
        gap += bool(tot)
        qua_gian += bool(tot and "dang_gian" in tot)
    return {"so_cap": len(cap), "gap": gap, "trong_do_qua_dang_gian": qua_gian, "khong_gap": len(cap) - gap}


def lenh_neo_han(a) -> int:
    tep = a.ra / "han_viet.json"
    kq = json.loads(tep.read_text(encoding="utf-8"))
    nguon = a.kho / a.sach_han / "trang.jsonl"
    tong = neo_han(kq["cap"], doc_trang(nguon))
    chac = [r for r in kq["cap"] if r["loai"] == "tu" and r["tu_kiem"] == "am_khop"]
    tong["tu_chac_gap"] = sum(1 for r in chac if r["neo_han"]["so_lan"])
    tong["tu_chac"] = len(chac)
    kq["neo_han"] = {"sach": a.sach_han, "ghi_chu": "Mỗi cặp có khoá `neo_han`: số lần và trang đầu gặp chữ Hán ấy trong cuốn chữ Hán này "
                     "(bản máy đọc theo trang, trang tính theo tệp PDF). Cặp viết phồn thể thì thử thêm dạng giản thể theo bảng chữ của nghề. "
                     "«Không gặp» chưa có nghĩa là cặp sai: có thể chữ ấy không thuộc cuốn này hoặc nằm ngoài bảng đổi chữ.", **tong}
    tep.write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(kq["neo_han"] | {"ghi_chu": "…"}, ensure_ascii=False))
    return 0


# ─── Tứ Hóa theo can năm: mỗi sách chép thế nào ──────────────────────────────
# Bài quyết mười câu («甲廉破武阳…») mỗi sách chép một kiểu ở vài can. Rút từ chữ theo trang, ghi trang, so với bảng máy đang dùng.
CAN = ["Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý"]
CAN_HAN = dict(zip("甲乙丙丁戊己庚辛壬癸", CAN))
CAN_VIET = {**{c.lower(): c for c in CAN}, "kỉ": "Kỷ", "quí": "Quý"}
HOA = ["Lộc", "Quyền", "Khoa", "Kỵ"]
SAO_TAT_HAN = {"廉": "Liêm Trinh", "破": "Phá Quân", "武": "Vũ Khúc", "阳": "Thái Dương", "陽": "Thái Dương", "日": "Thái Dương",
               "机": "Thiên Cơ", "機": "Thiên Cơ", "梁": "Thiên Lương", "紫": "Tử Vi", "月": "Thái Âm", "阴": "Thái Âm", "陰": "Thái Âm",
               "同": "Thiên Đồng", "昌": "Văn Xương", "巨": "Cự Môn", "贪": "Tham Lang", "貪": "Tham Lang", "弼": "Hữu Bật",
               "右": "Hữu Bật", "曲": "Văn Khúc", "府": "Thiên Phủ", "左": "Tả Phù", "辅": "Tả Phù", "輔": "Tả Phù", "相": "Thiên Tướng"}
_TEN_DU = ["Liêm Trinh", "Phá Quân", "Vũ Khúc", "Thái Dương", "Thiên Cơ", "Thiên Lương", "Tử Vi", "Thái Âm", "Thiên Đồng", "Văn Xương",
           "Cự Môn", "Tham Lang", "Hữu Bật", "Văn Khúc", "Thiên Phủ", "Tả Phù", "Thiên Tướng"]
SAO_TAT_VIET = {**{t.lower(): t for t in _TEN_DU}, "tử vy": "Tử Vi", "tả phụ": "Tả Phù",
                "liêm": "Liêm Trinh", "phá": "Phá Quân", "vũ": "Vũ Khúc", "dương": "Thái Dương", "nhật": "Thái Dương", "cơ": "Thiên Cơ",
                "lương": "Thiên Lương", "tử": "Tử Vi", "vi": "Tử Vi", "nguyệt": "Thái Âm", "âm": "Thái Âm", "đồng": "Thiên Đồng",
                "xương": "Văn Xương", "cự": "Cự Môn", "tham": "Tham Lang", "bật": "Hữu Bật", "hữu": "Hữu Bật", "hựu": "Hữu Bật", "khúc": "Văn Khúc",
                "phủ": "Thiên Phủ", "tả": "Tả Phù", "phụ": "Tả Phù", "phù": "Tả Phù", "tướng": "Thiên Tướng"}
_SH = "".join(SAO_TAT_HAN)
TU_HOA_HAN = re.compile(rf"([甲乙丙丁戊己庚辛壬癸])[\s:：干年]*([{_SH}])[\s、,，]?([{_SH}])[\s、,，]?([{_SH}])[\s、,，]?([{_SH}])")
_SV = "(?:" + "|".join(re.escape(t) for t in sorted(SAO_TAT_VIET, key=len, reverse=True)) + ")"
_NOI = r"[\s,;:.()/–—]*"
# Sau tên can là một dãy tên sao liền nhau (bốn tới bảy): sách hay chua thêm tên gọi khác của cùng một sao, kiểu «Nguyệt (Âm)».
TU_HOA_VIET = re.compile(rf"(?<![^\W\d_])({'|'.join(CAN_VIET)})(?:\s+(?:an theo|theo|có|là))?{_NOI}((?:{_SV}(?![^\W\d_]){_NOI}){{4,7}})", re.I)
TEN_SAO_VIET = re.compile(rf"{_SV}(?![^\W\d_])", re.I)
CAN_HAY_KHAC = ["Mậu", "Canh", "Nhâm"]   # ba can các sách hay chép khác nhau


def tu_hoa_trong_chu(chu: str) -> list[dict]:
    """Mọi chỗ trong một trang ghi «can + bốn sao hoá» (Lộc, Quyền, Khoa, Kỵ theo thứ tự), viết tắt kiểu chữ Hán hay kiểu Hán Việt."""
    chu = re.sub(r"(?<=\w)[\-‐‑](?=\w)", " ", nfc(chu or ""))
    ra = []
    for m in TU_HOA_HAN.finditer(chu):
        ra.append({"can": CAN_HAN[m.group(1)], "sao": [SAO_TAT_HAN[m.group(i)] for i in range(2, 6)], "kieu": "han",
                   "chu": re.sub(r"\s+", "", m.group(0)), "cho": m.start()})
    for m in TU_HOA_VIET.finditer(chu):
        sao: list[str] = []
        for ten in TEN_SAO_VIET.findall(m.group(2)):
            ten = SAO_TAT_VIET[re.sub(r"\s+", " ", ten.lower())]
            if not sao or sao[-1] != ten:      # hai tên liền nhau cùng chỉ một sao: tên gọi khác, không phải sao thứ hai
                sao.append(ten)
        if len(sao) >= 4:
            ra.append({"can": CAN_VIET[m.group(1).lower()], "sao": sao[:4], "kieu": "viet",
                       "chu": re.sub(r"\s+", " ", m.group(0)).strip()[:60], "cho": m.start()})
    return sorted(ra, key=lambda r: r["cho"])


def tu_hoa_cua_sach(trang: list[dict], it_nhat_can: int = 6) -> dict:
    """Gom theo sách. Trang nêu từ `it_nhat_can` can trở lên (cùng một kiểu chữ) là một lần chép cả bảng; bảng vắt qua hai trang liền
    nhau thì gộp hai trang. Còn lại là chỗ nhắc lẻ."""
    theo_trang = []
    for t in trang:
        ds = tu_hoa_trong_chu(t.get("chu", ""))
        for kieu in ("han", "viet"):
            theo_can: dict[str, list] = {}
            for r in ds:
                if r["kieu"] == kieu and r["sao"] not in [x["sao"] for x in theo_can.setdefault(r["can"], [])]:
                    theo_can[r["can"]].append({"sao": r["sao"], "chu": r["chu"]})
            if theo_can:
                theo_trang.append({"trang_pdf": t.get("trang_pdf"), "kieu": kieu, "can": theo_can})
    bang, nhac, da_gop = [], [], set()
    for i, b in enumerate(theo_trang):
        if i in da_gop:
            continue
        if len(b["can"]) < it_nhat_can:
            ke = next((j for j in range(i + 1, min(i + 3, len(theo_trang))) if theo_trang[j]["kieu"] == b["kieu"]
                       and isinstance(b["trang_pdf"], int) and theo_trang[j]["trang_pdf"] == b["trang_pdf"] + 1
                       and len(theo_trang[j]["can"]) < it_nhat_can and not set(theo_trang[j]["can"]) & set(b["can"])
                       and len(theo_trang[j]["can"]) + len(b["can"]) >= it_nhat_can), None)
            if ke is not None:
                da_gop.add(ke)
                b = {"trang_pdf": b["trang_pdf"], "trang_cuoi": theo_trang[ke]["trang_pdf"], "kieu": b["kieu"],
                     "can": {**b["can"], **theo_trang[ke]["can"]}}
        if len(b["can"]) >= it_nhat_can:
            bang.append(b)
        else:
            nhac += [{"trang_pdf": b["trang_pdf"], "kieu": b["kieu"], "can": c, **x} for c, ds_c in b["can"].items() for x in ds_c]
    doc: dict[str, list] = {}
    for b in bang:
        for c, ds_c in b["can"].items():
            for x in ds_c:
                muc = next((y for y in doc.setdefault(c, []) if y["sao"] == x["sao"]), None)
                if muc is None:
                    doc[c].append(muc := {"sao": x["sao"], "trang_pdf": [], "chu": x["chu"]})
                tr = b["trang_pdf"] if c in theo_can_trang_dau(b, theo_trang) else b.get("trang_cuoi", b["trang_pdf"])
                if tr not in muc["trang_pdf"]:
                    muc["trang_pdf"].append(tr)
    return {"bang": [{"trang_pdf": b["trang_pdf"], **({"trang_cuoi": b["trang_cuoi"]} if "trang_cuoi" in b else {}), "kieu": b["kieu"],
                      "so_can": len(b["can"])} for b in bang],
            "doc": {c: doc[c] for c in CAN if c in doc}, "nhac_le": [r for r in nhac if r["can"] in CAN_HAY_KHAC]}


def theo_can_trang_dau(b: dict, theo_trang: list[dict]) -> set:
    """Các can nằm ở trang đầu của một bảng (bảng vắt hai trang thì phần còn lại nằm ở trang cuối)."""
    if "trang_cuoi" not in b:
        return set(b["can"])
    dau = next(x for x in theo_trang if x["trang_pdf"] == b["trang_pdf"] and x["kieu"] == b["kieu"])
    return set(dau["can"])


def gop_tu_hoa(sach: dict[str, dict], bang_may: dict[str, list[str]]) -> dict:
    """Với mỗi can: các cách chép gặp được, sách nào chép cách nào (chỉ tính sách có chép cả bảng), cách nào trùng bảng máy."""
    theo_can = {}
    for c in CAN:
        cach: list[dict] = []
        for ma, s in sach.items():
            for x in s["doc"].get(c, []):
                muc = next((y for y in cach if y["sao"] == x["sao"]), None)
                if muc is None:
                    cach.append(muc := {"sao": x["sao"], "giong_may": x["sao"] == bang_may.get(c), "sach": []})
                muc["sach"].append({"sach": ma, "trang_pdf": x["trang_pdf"]})
        theo_can[c] = sorted(cach, key=lambda y: -len(y["sach"]))
    return theo_can


def nap_chep_tay(sach: dict[str, dict], chep_tay: dict) -> None:
    """Thêm các bảng chép bằng mắt từ ảnh trang (sách kẻ bảng thành ô, lớp chữ xếp lại theo cột nên máy không rút được)."""
    for ma, s in chep_tay.get("sach", {}).items():
        muc = sach.setdefault(ma, {"ten": s["ten"], "nguon_chu": "chep_tay", "bang": [], "doc": {}, "nhac_le": []})
        muc["ten"] = s["ten"]
        muc["bang"].append({"trang_pdf": s["trang_pdf"][0], **({"trang_cuoi": s["trang_pdf"][-1]} if len(s["trang_pdf"]) > 1 else {}),
                            "kieu": "chep_tay", "so_can": len(s["can"])})
        muc["doc"] = {c: [{"sao": [SAO_TAT_VIET[x.lower()] for x in s["can"][c]], "trang_pdf": s["trang_pdf"], "chu": " ".join(s["can"][c])}]
                      for c in CAN if c in s["can"]}
        muc["nhac_le"] = []          # chỗ máy bắt lẻ trong bảng kẻ ô là đọc sai cột, bỏ
        if s.get("ghi"):
            muc["ghi"] = s["ghi"]


def lenh_tu_hoa(a) -> int:
    sys.path.insert(0, str(GOC))
    from engine.tu_vi.an_sao import TU_HOA_TABLE   # chỉ đọc: bảng máy đang dùng
    bang_may = {c: [TU_HOA_TABLE[c][h] for h in HOA] for c in CAN}
    tep_tay = a.ra / "tu_hoa_chep_tay.json"
    chep_tay = json.loads(tep_tay.read_text(encoding="utf-8")) if tep_tay.exists() else {}
    sach = {}
    for tep in sorted(a.kho.glob("*/trang.jsonl")):
        trang = doc_trang(tep)
        kq = tu_hoa_cua_sach(trang)
        if not kq["bang"] and not kq["nhac_le"]:
            continue
        thong = json.loads((tep.parent / "sach.json").read_text(encoding="utf-8")) if (tep.parent / "sach.json").exists() else {}
        nguon = collections.Counter(t.get("nguon") for t in trang).most_common(1)[0][0]
        ten = re.sub(r"\s*[\(（][^\(（]*(?:V信|月入)[^\)）]*[\)）]", "", thong.get("ten") or tep.parent.name)   # bỏ dòng quảng cáo dính trong tên tệp
        sach[tep.parent.name] = {"ten": ten, "nguon_chu": nguon, **kq}
    nap_chep_tay(sach, chep_tay)
    for ma, ghi in chep_tay.get("ghi_theo_sach", {}).items():
        if ma in sach:
            sach[ma]["ghi"] = ghi
    co_bang = {ma: s for ma, s in sach.items() if s["bang"]}
    theo_can = gop_tu_hoa(co_bang, bang_may)
    da_biet = {c: [y["sao"] for y in theo_can[c]] for c in CAN}
    bo = 0
    for s in sach.values():       # chỗ nhắc lẻ chỉ giữ khi trùng một cách chép đã gặp trong bảng: còn lại phần lớn là máy bắt nhầm
        giu = [r for r in s["nhac_le"] if r["sao"] in da_biet[r["can"]]]
        bo += len(s["nhac_le"]) - len(giu)
        s["nhac_le"] = giu
    sach = {ma: s for ma, s in sach.items() if s["bang"] or s["nhac_le"]}
    ra = {"khuon": "tu_hoa_theo_sach_v1",
          "ghi_chu": "Máy rút từ chữ theo trang (scripts/tu_dien_tu_vi.py tu-hoa): chỗ nào ghi một can kèm bốn sao hoá theo thứ tự Lộc, Quyền, Khoa, Kỵ. "
                     "Trang (hoặc hai trang liền nhau) nêu từ sáu can trở lên tính là một lần chép cả bảng. `chu` là đúng cụm chữ máy bắt được, để soát. "
                     "Sách bản quét thì chữ là máy đọc: chỗ nào quan trọng phải mở ảnh trang; các chỗ đã mở ảnh ghi ở `da_xem_anh`. "
                     "Bảng kẻ ô thì chép bằng mắt (`kieu` = chep_tay, nguồn ở tu_hoa_chep_tay.json). Sách không có tên ở đây chưa chắc là không chép bảng: "
                     "có thể sách ghi tên sao đầy đủ thành câu văn, máy không bắt. Bảng máy chỉ để so, tệp này không sửa máy. "
                     "Chỗ khác nhau có khi là hai phái nói khác nhau, có khi là sách in sai: tệp này chỉ ghi sách chép gì, không phân xử.",
          "thu_tu_hoa": HOA, "bang_may": bang_may, "theo_can": theo_can,
          "tong": {"sach_co_chep_ca_bang": len(co_bang), "sach_chi_nhac_le": len(sach) - len(co_bang), "nhac_le_bo_vi_khong_trung_cach_nao": bo,
                   "can_moi_sach_chep_nhu_nhau": [c for c in CAN if len(theo_can[c]) == 1],
                   "can_co_nhieu_cach_chep": {c: len(theo_can[c]) for c in CAN if len(theo_can[c]) > 1}},
          "da_xem_anh": chep_tay.get("da_xem_anh", []),
          "sach": sach}
    a.ra.mkdir(parents=True, exist_ok=True)
    (a.ra / "tu_hoa_theo_sach.json").write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(ra["tong"], ensure_ascii=False))
    for c in CAN:
        for y in theo_can[c]:
            print(c, " ".join(y["sao"]), "| máy" if y["giong_may"] else "|", len(y["sach"]), "cuốn")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    con = ap.add_subparsers(dest="viec", required=True)
    d = con.add_parser("do-sang", help="bảng độ sáng của sao có nguồn từng ô, so với bảng máy đang dùng")
    d.add_argument("--kho", type=Path, default=GOC / "data/yi_publishing/doc_gg")
    d.add_argument("--bang-may", type=Path, default=GOC / "data/tu_vi/mieu_vuong_ham.json")
    d.add_argument("--ra", type=Path, default=GOC / "data/tu_dien_co_nguon")
    d.add_argument("--bao-cao", type=Path, help="ghi thêm bản đọc Markdown")
    d.add_argument("--bang-hinh", type=Path, default=GOC / "data/tu_vi/do_sang_toan_thu_zh.json",
                   help="bảng chép từ hình trong sách, khuôn tu_vi_do_sang_v2 (có thì so ba bảng; chưa có tệp thì bỏ qua)")
    d.add_argument("--ghi-chu-bang-hinh", help="một câu ghi vào bản đọc: tệp bảng hình lấy ở đâu")
    d.set_defaults(ham=lenh_do_sang)
    t = con.add_parser("thuat-ngu", help="câu định nghĩa có nguồn cho thuật ngữ đã biết, đếm theo sách")
    t.add_argument("--kho", type=Path, default=GOC / "data/yi_publishing/doc_gg")
    t.add_argument("--ra", type=Path, default=GOC / "data/tu_dien_co_nguon", help="chỉ mục (vào git): con số và chỗ tra, không có nguyên câu")
    t.add_argument("--ra-cau", type=Path, default=GOC / "data/yi_publishing/doc_gg/_tu_dien", help="bản đầy đủ có nguyên câu sách (ngoài git)")
    t.add_argument("--toi-da", type=int, default=4, help="số câu giữ lại cho mỗi thuật ngữ")
    t.set_defaults(ham=lenh_thuat_ngu)
    g = con.add_parser("song-ngu", help="rút cặp chữ Hán ↔ tên Hán Việt từ sách song ngữ")
    g.add_argument("--kho", type=Path, default=GOC / "data/yi_publishing/doc_gg")
    g.add_argument("--sach", nargs="+", required=True, help="tên thư mục các cuốn song ngữ")
    g.add_argument("--ra", type=Path, default=GOC / "data/tu_dien_co_nguon")
    g.add_argument("--it-nhat", type=int, default=8)
    g.add_argument("--chat", type=float, default=0.5)
    g.set_defaults(ham=lenh_song_ngu)
    n = con.add_parser("neo-han", help="ghi vào từng cặp Hán – Hán Việt chỗ gặp nó trong một cuốn chữ Hán đã đọc (chạy sau song-ngu)")
    n.add_argument("--kho", type=Path, default=GOC / "data/yi_publishing/doc_gg")
    n.add_argument("--sach-han", default="tuvidauso-zh", help="tên thư mục cuốn chữ Hán")
    n.add_argument("--ra", type=Path, default=GOC / "data/tu_dien_co_nguon")
    n.set_defaults(ham=lenh_neo_han)
    h = con.add_parser("tu-hoa", help="bảng Tứ Hóa theo can năm: mỗi sách chép thế nào, trang nào, so với bảng máy đang dùng")
    h.add_argument("--kho", type=Path, default=GOC / "data/yi_publishing/doc_gg")
    h.add_argument("--ra", type=Path, default=GOC / "data/tu_dien_co_nguon")
    h.set_defaults(ham=lenh_tu_hoa)
    a = ap.parse_args()
    return a.ham(a)


if __name__ == "__main__":
    sys.exit(main())
