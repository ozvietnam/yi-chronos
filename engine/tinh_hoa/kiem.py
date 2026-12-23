"""Máy kiểm một trang tinh hoa trước khi cho người đọc. Không phán nghĩa, chỉ kiểm điều kiểm được.

Mức "chan": trang không được dùng (câu không trỏ về sách, trỏ tới ý không có, trích sai chữ).
Mức "xem": để người duyệt nhìn (lời đoán / định mệnh, điều kiện máy không tự kiểm được…).
"""
from __future__ import annotations

import re

from engine.atomization.ghim import chuan
from engine.tinh_hoa.dieu_kien import cac_dieu_kien, co_dieu_kien, hop_le

CHAN, XEM = "chan", "xem"

# Iron Rule #4/#6/#9: những cụm này là dấu hiệu đoán số mệnh / đoán họa → người duyệt phải xem lại.
# So theo ranh giới từ ("tù" không được khớp "tùy").
CUM_DOAN = (
    "chắc chắn", "nhất định sẽ", "sẽ giàu", "sẽ nghèo", "phá sản", "tử vong", "chết", "yểu",
    "định mệnh", "số phận đã định", "số đã định", "lưu danh", "tột bậc", "đại phú", "đại quý",
    "ly hôn", "ly dị", "tai họa", "tai hoạ", "tai ách", "tai nạn", "tù", "ngục", "tù tội",
    "mất mạng", "đoản thọ", "sông nước", "hình thương", "khắc chồng", "khắc vợ", "góa", "goá",
)
_CUM_DOAN_RE = [(c, re.compile(r"(?<!\w)" + re.escape(c) + r"(?!\w)")) for c in CUM_DOAN]
# Ô phải đúng cho MỌI lá có sao này ở cung này → không được dựa vào ý chỉ đúng khi có điều kiện.
O_KHONG_DIEU_KIEN = ("Một câu", "Vận hành")
CHU_TOI_THIEU_MOT_CAU = 20
# Cung nhạy cảm (Iron #9; ADR-0005, phần bổ sung 22/12): sách nói chuyện thân thể và con cái. Trang không được viết những điều đó như
# điều chắc chắn về người đọc; ô nào do người soạn viết thì phải ghi rõ là LỜI SÁCH.
CUNG_NHAY_CAM = {
    "tat_ach": "Cung Tật Ách: sách cổ gắn mỗi sao với một phần cơ thể. Đây là lời sách về một cấu hình sao, cho biết "
               "chỗ nên chăm sóc; không phải chẩn đoán. Chuyện sức khoẻ thì hỏi thầy thuốc.",
    "tu_tuc": "Cung Tử Tức: sách cổ có nói về số con, con trai con gái. Đây là lời sách về một cấu hình sao, không "
              "phải điều sẽ xảy ra; phần đáng soi là cách mình ở bên con.",
}
# CEO quyết 23/12: sách ghi chuyện con cái (số con, trai gái, sinh nở, con nuôi) thì GIỮ, chỉ bỏ khi phản biện được
# là sách sai. Cùng ngày anh quyết luôn cung Tật Ách: câu nói bệnh nặng cũng đưa lên phần chính (ADR-0019).
# Ở các cung này máy không giữ lại câu nào, và trang liệt kê đủ mọi ý sách chưa dùng tới.
CUNG_GIU_DU_LOI_SACH = ("tu_tuc", "tat_ach")
O_NGUOI_SOAN_VIET = ("Một câu", "Vận hành", "Đồng thuận", "Khác biệt")
_GHI_LOI_SACH = re.compile(r"(?<!\w)(sách|cổ thư|cổ nhân|người xưa|các phái|phái|theo cụ|cụ Thiên Lương|Trung Châu|"
                           r"Trần Đoàn|Hàm Số|Bôn Ba|Huy Tuấn|Nguyệt Đồ)(?!\w)", re.I)
_TRICH = re.compile(r"「([^」]{10,})」|“([^”]{10,})”|\"([^\"]{10,})\"")


def _cac_o(trang: dict):
    """(tên ô, chữ, mã ý, bắt buộc có nguồn)."""
    mc = trang.get("mot_cau") or {}
    if (mc.get("text") or "").strip() or mc.get("atom_ids"):
        yield "Một câu", mc.get("text", ""), mc.get("atom_ids") or [], True
    for i, p in enumerate(trang.get("cac_phai") or []):
        yield f"Phái #{i + 1} ({p.get('phai', '?')})", p.get("y", ""), p.get("atom_ids") or [], True
    for k, ten in (("dong_thuan", "Đồng thuận"), ("khac_biet", "Khác biệt")):
        o = trang.get(k)
        if o and (o.get("text") or "").strip():
            yield ten, o.get("text", ""), o.get("atom_ids") or [], True
    for i, dk in enumerate(trang.get("dieu_kien") or []):
        yield f"Điều kiện #{i + 1}", f"{dk.get('khi', '')} {dk.get('thi', '')}", dk.get("atom_ids") or [], True
    vh = trang.get("van_hanh") or {}
    if (vh.get("text") or "").strip():
        yield "Vận hành", vh.get("text", ""), vh.get("atom_ids") or [], True
    ts = trang.get("cau_tu_soi") or {}
    if (ts.get("text") or "").strip():
        yield "Câu tự soi", ts.get("text", ""), ts.get("atom_ids") or [], False


def kiem_trang(trang: dict, nguyen_lieu: list[dict]) -> list[dict]:
    theo_ma = {a["atom_id"]: a for a in nguyen_lieu}
    loi: list[dict] = []

    def ghi(muc_do, o, thong_bao):
        loi.append({"muc_do": muc_do, "o": o, "loi": thong_bao})

    # Có ý nào đúng cho MỌI lá không? Không có thì "Một câu" / "Vận hành" phải để trống — nói thật là sách chỉ
    # nói theo tổ hợp sao, không ép người soạn rút câu chung từ các ý có điều kiện.
    co_y_chung = any(not co_dieu_kien(a) for a in nguyen_lieu)
    mot_cau = ((trang.get("mot_cau") or {}).get("text") or "").strip()
    van_hanh = ((trang.get("van_hanh") or {}).get("text") or "").strip()
    if co_y_chung and not mot_cau:
        ghi(CHAN, "Một câu", "trang không có câu cốt lõi")
    if not co_y_chung:
        for o, chu in (("Một câu", mot_cau), ("Vận hành", van_hanh)):
            if chu:
                ghi(CHAN, o, "mọi ý nguyên liệu đều có điều kiện — để trống ô này, dồn vào 'dieu_kien'")

    for o, chu, ma, bat_buoc in _cac_o(trang):
        ma = [m for m in ma if isinstance(m, int)]
        if bat_buoc and not ma:
            ghi(CHAN, o, "không trỏ về ý sách nào")
        la = [m for m in ma if m not in theo_ma]
        if la:
            ghi(CHAN, o, f"trỏ tới ý không có trong nguyên liệu: {la}")
        thap = chu.lower()
        for cum, re_cum in _CUM_DOAN_RE:
            if re_cum.search(thap):
                ghi(XEM, o, f"có cụm mang giọng đoán số / đoán họa: '{cum}'")
        if o in O_KHONG_DIEU_KIEN:
            co_dk = [m for m in ma if m in theo_ma and co_dieu_kien(theo_ma[m])]
            if co_dk:
                ghi(CHAN, o, f"dựa vào ý chỉ đúng khi có điều kiện {co_dk} → chuyển sang 'dieu_kien'")
        for m in _TRICH.finditer(chu):
            cau = next(g for g in m.groups() if g)
            nguon = [theo_ma[x] for x in ma if x in theo_ma and theo_ma[x]["la_loi_sach"]]
            if not any(chuan(cau) and chuan(cau) in chuan(a["van"]) for a in nguon):
                ghi(CHAN, o, f"đặt trong ngoặc trích nhưng không khớp chữ sách đã ghim: {cau[:40]}…")

    if trang.get("cung") in CUNG_NHAY_CAM:
        for o, chu, _ma, _bb in _cac_o(trang):
            if (o in O_NGUOI_SOAN_VIET or o.startswith("Điều kiện")) and chu.strip() and not _GHI_LOI_SACH.search(chu):
                ghi(CHAN, o, "cung nhạy cảm: phải ghi rõ đây là lời sách (\"sách ghi…\", \"phái … cho rằng…\"), "
                             "không viết chuyện thân thể / con cái như điều chắc chắn về người đọc")

    so_chu = len(((trang.get("mot_cau") or {}).get("text") or "").split())
    if 0 < so_chu < CHU_TOI_THIEU_MOT_CAU:
        ghi(CHAN, "Một câu", f"quá ngắn ({so_chu} chữ) — nêu bản chất VÀ cơ chế vì sao")

    # Iron Rule #3 (đa phái): lời của phái nào phải trỏ đúng ý của phái đó, không gán nhầm.
    for i, p in enumerate(trang.get("cac_phai") or []):
        phai_ma = {theo_ma[m]["phai"] for m in (p.get("atom_ids") or []) if m in theo_ma}
        o = f"Phái #{i + 1} ({p.get('phai', '?')})"
        if len(phai_ma) > 1:
            ghi(CHAN, o, f"một dòng phái trộn ý của nhiều phái {sorted(phai_ma)} — tách ra")
        elif phai_ma and p.get("phai") not in phai_ma:
            ghi(CHAN, o,
                f"ghi phái '{p.get('phai')}' nhưng các ý dẫn là của '{next(iter(phai_ma))}' — sửa tên phái và lời")

    for i, dk in enumerate(trang.get("dieu_kien") or []):
        ds = cac_dieu_kien(dk.get("kiem"))
        co_the = any(m in theo_ma and co_dieu_kien(theo_ma[m]) for m in (dk.get("atom_ids") or []))
        if not ds and not co_the:
            ghi(XEM, f"Điều kiện #{i + 1}", "máy không tự kiểm được điều kiện này trên lá số")
        elif ds and not all(hop_le(k) for k in ds):
            ghi(XEM, f"Điều kiện #{i + 1}", "mô tả điều kiện sai dạng — máy chỉ dựa vào thẻ của ý sách")
        for k in ds:
            if isinstance(k, dict) and k.get("loai") == "cung_chi" and k.get("sao"):
                ghi(XEM, f"Điều kiện #{i + 1}", "cung_chi không xét danh sách sao — cần thêm dong_cung")

    for x in trang.get("khong_dua_vao") or []:
        if x.get("atom_id") not in theo_ma:
            ghi(XEM, "Không đưa vào", f"mã {x.get('atom_id')} không có trong nguyên liệu")
    return loi


def bi_chan(loi: list[dict]) -> bool:
    return any(x["muc_do"] == CHAN for x in loi)
