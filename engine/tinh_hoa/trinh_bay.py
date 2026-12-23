"""Trình bày trang tinh hoa thành chữ cho người đọc: kết luận trước, nguyên văn gấp lại sau.

Nhãn "lời sách / đúc kết" và kết quả điều kiện do MÁY gắn ở đây, không lấy từ chữ AI viết.
"""
from __future__ import annotations

import re

from engine.tinh_hoa.dieu_kien import CHUA_KIEM, DAT, KHONG_DAT, TUY_VAN
from engine.tinh_hoa.kiem import CUNG_GIU_DU_LOI_SACH, CUNG_NHAY_CAM
from engine.tu_vi.viet_names import vi_palace, vi_star

TEN_NGAN = {
    "toan_thu_han": "Toàn Thư (dịch từ chữ Hán)",
    "tan_bien": "Tân Biên",
    "trung_chau": "Trung Châu", "tran_doan": "Trần Đoàn (Vũ Tài Lục)", "tran_doan_zh": "Toàn Thư (bản phiên âm, chưa soát chữ Hán)",
    "thien_luong": "Thiên Lương", "ham_so": "Hàm Số", "tu_vi_bon_ba": "Bôn Ba", "tu_vi_huy_tuan": "Huy Tuấn",
    "nguyet_do_so_menh": "Nguyệt Đồ",
}
DAU_DK = {DAT: "✅ lá này có", KHONG_DAT: "⬜ lá này không có", CHUA_KIEM: "❔ máy chưa kiểm được",
          TUY_VAN: "🕰 tùy năm / vận, không xét trên lá gốc"}
_KHI_DAU = re.compile(r"^\s*khi\s+", re.I)


def _bo_khi(chu: str) -> str:
    """Người soạn hay tự viết "Khi …" — bỏ để khỏi thành "Khi Khi …"."""
    return _KHI_DAU.sub("", (chu or "").strip())


def _chi_dien_giai(ma: list, theo_ma: dict) -> bool:
    """True khi mọi ý được trỏ đều KHÔNG phải lời sách (đúc kết video, diễn giải)."""
    co = [theo_ma[m] for m in ma if m in theo_ma]
    return bool(co) and not any(a["la_loi_sach"] for a in co)


def _ten_phai(p: dict, theo_ma: dict) -> str:
    """Tên phái lấy từ CÁC Ý ĐƯỢC DẪN (máy biết chắc), không lấy chữ người soạn ghi."""
    from collections import Counter
    dem = Counter(theo_ma[m]["phai"] for m in (p.get("atom_ids") or []) if m in theo_ma)
    return dem.most_common(1)[0][0] if dem else (p.get("phai") or "?")


def ve_trang(trang: dict, nguyen_lieu: list[dict], ket_qua_dk: list[str] | None = None,
             rieng: tuple[list[dict], list[dict]] | None = None, khop: set[int] | None = None) -> str:
    """`rieng` = (hiện, giữ) từ `engine.tinh_hoa.rieng.y_rieng_la` — ý sách khớp đúng lá đang đọc.
    `khop` = mã các ý có thẻ điều kiện đạt trên lá, để đánh dấu ở mục "Lời sách khác"."""
    theo_ma = {a["atom_id"]: a for a in nguyen_lieu}
    dong = [f"### {vi_star(trang['sao'])} ở cung {vi_palace(trang['cung'])}", ""]
    if any(x.get("muc_do") == "chan" for x in trang.get("kiem_may") or []):
        dong += ["> ⚠ Trang này CHƯA qua máy kiểm, không dùng cho người đọc.", ""]
    if trang["cung"] in CUNG_NHAY_CAM:   # lời nhắc cố định, không để máy soạn tự viết
        dong += [f"> {CUNG_NHAY_CAM[trang['cung']]}", ""]

    mc = (trang.get("mot_cau") or {}).get("text", "").strip()
    dong += [f"**Một câu.** {mc}" if mc else
             "**Một câu.** *(Sách chưa có câu nào đúng cho mọi lá có sao này ở cung này: các phái chỉ nói theo "
             "từng tổ hợp sao — xem mục Tùy điều kiện.)*", ""]

    phai = trang.get("cac_phai") or []
    if phai:
        dong.append("**Các phái nói gì**")
        for p in phai:
            nhan = " *(đúc kết, không phải lời sách)*" if _chi_dien_giai(p.get("atom_ids") or [], theo_ma) else ""
            ten = _ten_phai(p, theo_ma)
            dong.append(f"- **{TEN_NGAN.get(ten, ten)}**{nhan}: {p.get('y', '').strip()}")
        dong.append("")
    for k, ten in (("dong_thuan", "Gặp nhau"), ("khac_biet", "Khác nhau")):
        o = trang.get(k)
        if o and (o.get("text") or "").strip():
            dong += [f"**{ten}:** {o['text'].strip()}", ""]

    dks = trang.get("dieu_kien") or []
    if dks:
        dong.append("**Tùy điều kiện**" + (" (máy đã đối chiếu lá số)" if ket_qua_dk else ""))
        for i, dk in enumerate(dks):
            dau = f"{DAU_DK[ket_qua_dk[i]]} · " if ket_qua_dk and i < len(ket_qua_dk) else ""
            dong.append(f"- {dau}Khi {_bo_khi(dk.get('khi', ''))}: {dk.get('thi', '').strip()}")
        dong.append("")

    if rieng is not None:
        hien, giu = rieng
        if hien or giu:
            dong.append("**Riêng lá này** *(máy chọn: câu sách có điều kiện khớp đúng lá số, chưa qua người soạn)*")
            for a in hien:
                loai = "lời sách" if a["la_loi_sach"] else "diễn giải"
                nguon = f"{TEN_NGAN.get(a['phai'], a['phai'])}, tr.{a['trang_sach']} · #{a['atom_id']}, {loai}"
                chu = a["van"].strip() if trang["cung"] in CUNG_GIU_DU_LOI_SACH else \
                    (a.get("giai_nghia") or a["van"]).strip()[:260]   # Tử Tức: in nguyên văn, bản tóm làm mất con số
                dong.append(f"- {chu} *({nguon})*")
            if giu:
                dong.append(f"- *{len(giu)} câu khác khớp lá nhưng mang lời đoán họa / bệnh — để người duyệt xem, "
                            f"không hiện ({', '.join('#' + str(a['atom_id']) for a in giu[:6])})*")
            dong.append("")

    vh = (trang.get("van_hanh") or {}).get("text", "").strip()
    if vh:
        dong += [f"**Vận hành** *(diễn giải từ các ý trên)*: {vh}", ""]
    ts = (trang.get("cau_tu_soi") or {}).get("text", "").strip()
    if ts:
        dong += [f"**Tự soi:** {ts}", ""]

    da_dung = []
    for o in [trang.get("mot_cau"), trang.get("dong_thuan"), trang.get("khac_biet"), trang.get("van_hanh")] + \
             list(phai) + list(dks):
        for m in (o or {}).get("atom_ids") or []:
            if m in theo_ma and m not in da_dung:
                da_dung.append(m)
    if da_dung:
        dong.append(f"<details><summary>Nguồn sách ({len(da_dung)} ý)</summary>")
        dong.append("")
        for m in da_dung:
            a = theo_ma[m]
            nguon = f"{TEN_NGAN.get(a['phai'], a['phai'])}, tr.{a['trang_sach']} · #{m}"
            if a["la_loi_sach"]:
                dong.append(f"- 「{a['van'][:300]}」 ({nguon})")
            else:
                dong.append(f"- *(diễn giải, không phải nguyên văn)* {a['van'][:300]} ({nguon})")
        dong += ["", "</details>", ""]
    if trang["cung"] in CUNG_GIU_DU_LOI_SACH:   # sách ghi thì giữ: ý nào trang chưa dùng thì in nguyên văn ở đây
        da_hien = set(da_dung) | {a["atom_id"] for a in (rieng[0] if rieng else [])}
        con = sorted((a for a in nguyen_lieu if a["atom_id"] not in da_hien),
                     key=lambda a: a["atom_id"] not in (khop or set()))
        if con:
            dong += ["**Lời sách khác về cung này** *(nguyên văn, chưa được tóm ở trên; mỗi câu đúng khi có điều kiện "
                     "nêu trong câu)*"]
            for a in con:
                dau = "khớp lá này · " if a["atom_id"] in (khop or set()) else ""
                loai = "lời sách" if a["la_loi_sach"] else "diễn giải"
                dong.append(f"- {dau}{a['van'].strip()} *({TEN_NGAN.get(a['phai'], a['phai'])}, "
                            f"tr.{a['trang_sach']} · #{a['atom_id']}, {loai})*")
            dong.append("")
        return "\n".join(dong)
    bo = trang.get("khong_dua_vao") or []
    if bo:
        dong += [f"*Không đưa vào {len(bo)} ý* (" + "; ".join(
            f"#{x.get('atom_id')}: {x.get('ly_do', '')}" for x in bo[:4]) + ("; …" if len(bo) > 4 else "") + ")", ""]
    return "\n".join(dong)


def ve_hien_nay(cross_view: dict, toi_da: int = 4) -> str:
    """Những gì người đọc đang thấy hôm nay cho sao × cung này (để so trước/sau)."""
    atoms = [a for ds in (cross_view.get("schools") or {}).values() for a in ds]
    dong = [f"*Hiện nay: {len(atoms)} câu trích xếp theo phái. Vài câu đầu:*"]
    for a in atoms[:toi_da]:
        van = (a.get("nguyen_van") or a.get("source_quote") or "").replace("\n", " ").strip()
        gn = (a.get("viet_thuan") or "").replace("\n", " ").strip()
        dong.append(f"> {van[:220]}{'…' if len(van) > 220 else ''}")
        if gn:
            dong.append(f"> → {gn[:200]}{'…' if len(gn) > 200 else ''}")
        dong.append(">")
    return "\n".join(dong).rstrip(">\n")
