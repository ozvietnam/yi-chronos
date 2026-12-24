"""Đọc một quẻ Mai Hoa theo đúng thứ tự của sách, mỗi câu là một dòng của bảng data/mai_hoa/cau_sach.json (ADR-0044).

Sách («Mai Hoa Dịch Số», quyển 2, 占卜总诀, tr. 285): gieo xong trước hết xem lời Kinh; rồi xem Thể, Dụng sinh khắc; rồi xem khắc ứng
(điều nghe thấy); sau cùng xét mình đang động hay tĩnh. Mô-đun này không chấm điểm và không tự đặt câu nào."""
from __future__ import annotations

import json
from functools import lru_cache
from itertools import product

from core.loi_kinh import TEN_HAO, bang as bang_kinh, so_que, tep_tinh

_CHUNG_UNG = ("khac_ung.1", "khac_ung.2")        # hai câu chung về điều nghe thấy, quẻ nào cũng hiện
HANH = {"Càn": "Kim", "Đoài": "Kim", "Ly": "Hỏa", "Chấn": "Mộc", "Tốn": "Mộc", "Khảm": "Thủy", "Cấn": "Thổ", "Khôn": "Thổ"}
SINH = {"Kim": "Thủy", "Thủy": "Mộc", "Mộc": "Hỏa", "Hỏa": "Thổ", "Thổ": "Kim"}
KHAC = {"Kim": "Mộc", "Mộc": "Thổ", "Thổ": "Thủy", "Thủy": "Hỏa", "Hỏa": "Kim"}
QUAN_HE = {"ti_hoa": "Thể và Dụng cùng hành", "the_khac_dung": "Thể khắc Dụng", "dung_khac_the": "Dụng khắc Thể",
           "the_sinh_dung": "Thể nuôi Dụng", "dung_sinh_the": "Dụng nuôi Thể"}
TOT = {"ti_hoa", "the_khac_dung", "dung_sinh_the"}         # 用生体及比和,则吉;体生用或克体,则不吉 (tr. 285); 体克用,诸事吉 (tr. 286)
DUONG = {"Càn", "Chấn", "Khảm", "Cấn"}
MUA = {**dict.fromkeys((1, 2), "Xuân"), **dict.fromkeys((4, 5), "Hạ"), **dict.fromkeys((7, 8), "Thu"), **dict.fromkeys((10, 11), "Đông"),
       **dict.fromkeys((3, 6, 9, 12), "tháng cuối mùa")}
# 盛者,如春震巽,秋乾兑,夏离,冬坎,四季之月坤艮是也;衰者,春坤艮,秋震(巽),夏乾兑,冬离,四季之月坎是也 (tr. 286)
MANH = {"Xuân": ("Chấn", "Tốn"), "Hạ": ("Ly",), "Thu": ("Càn", "Đoài"), "Đông": ("Khảm",), "tháng cuối mùa": ("Khôn", "Cấn")}
YEU = {"Xuân": ("Khôn", "Cấn"), "Hạ": ("Càn", "Đoài"), "Thu": ("Chấn", "Tốn"), "Đông": ("Ly",), "tháng cuối mùa": ("Khảm",)}
NOI = {"ti_hoa": "cùng hành với Thể", "the_khac_dung": "bị Thể khắc", "dung_khac_the": "khắc Thể", "the_sinh_dung": "được Thể nuôi",
       "dung_sinh_the": "nuôi Thể"}
# Nghĩa thường của năm thế, rút từ năm câu tr. 286 (chung.1–5): thuận, việc tốt, việc xấu, hao mất, được thêm.
Y = {"ti_hoa": "thuận cho bạn", "the_khac_dung": "bạn giữ được", "dung_khac_the": "gây vướng cho bạn", "the_sinh_dung": "làm bạn hao sức",
     "dung_sinh_the": "thêm sức cho bạn"}
NHAC_Y = "Đây là lời sách cũ, không phải lời chẩn bệnh. Chuyện sức khỏe, thuốc men, sinh nở xin hỏi thầy thuốc, đừng đợi quẻ."
TU_THE = ("nằm", "ngồi", "đứng", "đi", "chạy")
LUC = {"Dụng": "ngay trước mắt", "Hỗ của Thể": "ở giữa, gần mình", "Hỗ của Dụng": "ở giữa, phía việc", "Biến": "về cuối"}   # 用为占之即应,互为中间之应,变为事占之终应 (tr. 296)


@lru_cache(maxsize=1)
def _bang() -> dict:
    return json.loads(tep_tinh("mai_hoa", "cau_sach.json").read_text(encoding="utf-8"))


def cac_viec() -> list[dict]:
    return _bang()["viec"]


def quan_he(the: str, kia: str) -> str:
    a, b = HANH[the], HANH[kia]
    if a == b:
        return "ti_hoa"
    return "the_khac_dung" if KHAC[a] == b else "dung_khac_the" if KHAC[b] == a else "the_sinh_dung" if SINH[a] == b else "dung_sinh_the"


def cac_ung() -> list[dict]:
    """Những điều nghe, thấy lúc hỏi mà sách có kê (十应, tr. 291–292), mỗi điều thuộc một quẻ, một hành, hoặc nói thẳng tốt xấu."""
    return _bang()["ung"]


def _xet_ung(ma: str, the: str) -> dict | None:
    r = next((x for x in cac_ung() if x["ma"] == ma), None)
    if not r:
        return None
    if "diem" in r:
        return {**r, "voi_the": "", "tot": {"tot": True, "xau": False}.get(r["diem"])}
    qh = quan_he(the, r.get("que") or next(q for q, h in HANH.items() if h == r["hanh"]))
    return {**r, "hanh": r.get("hanh") or HANH[r["que"]], "voi_the": qh, "noi": NOI[qh], "y": Y[qh], "tot": qh in TOT}


def canh(cast, thang: int | None = None, tu_the: str = "") -> dict:
    """Mọi thứ điều kiện của bảng cần tới, tính một lần từ quẻ đã gieo."""
    c, h, b = ((q.upper_que, q.lower_que) for q in (cast.chinh_quai, cast.ho_quai, cast.bien_quai))
    tren = cast.moving_line >= 4                                       # quẻ có hào động là Dụng, quẻ yên là Thể (体用即动静之说, tr. 285)
    the, dung, bien = (c[1], c[0], b[0]) if tren else (c[0], c[1], b[1])
    ho_the, ho_dung = (h[1], h[0]) if tren else h                      # 体在上则上互为体之互,体卦在下则下互为体之互 (tr. 296)
    khac = [("Dụng", dung), ("Hỗ của Thể", ho_the), ("Hỗ của Dụng", ho_dung), ("Biến", bien)]          # 他卦者,谓用互变也 (tr. 286)
    dang = [q for t, q in khac if t != "Dụng"]
    mua = MUA.get(thang or 0, "")
    quai, hao = [*c, *h, bien], sum(cast.chinh_quai.lines)
    dem = {q: quai.count(q) for q in HANH}
    return {"the": the, "dung": dung, "bien": bien, "khac": khac, "qh": quan_he(the, dung), "que": {c, h, b}, "chinh": c, "hao": cast.moving_line, "dem": dem,
            "mua": mua, "ung": None,
            "dang": {"the": sum(HANH[q] == HANH[the] for q in dang), "dung": sum(HANH[q] == HANH[dung] for q in dang)},
            "tu_the": tu_the, "duong": sum(q in DUONG for q in quai) >= 3 and hao >= 4, "am": sum(q in DUONG for q in quai) <= 2 and hao <= 2}


def _manh(q: str, k: dict) -> bool:
    return q in MANH.get(k["mua"], ())


def _yeu(q: str, k: dict) -> bool:
    return q in YEU.get(k["mua"], ())


def khop(khi: str, k: dict) -> bool:
    """Điều kiện gồm nhiều vế cách nhau bằng dấu cách, vế nào cũng phải đúng. Vế lạ thì báo lỗi, không lặng lẽ trả «không khớp»."""
    nuoi = {q for _, q in k["khac"] if quan_he(k["the"], q) == "dung_sinh_the"}
    bi = {q for _, q in k["khac"] if quan_he(k["the"], q) == "dung_khac_the"}
    dung_kia = [q for t, q in k["khac"] if t != "Dụng"] + [k["the"]]
    for ve in khi.split():
        ten, _, gt = ve.partition(":")
        cac = gt.split(",") if gt else []
        if ten in ("qh", "cuoi_qh"):
            dung = (k["qh"] if ten == "qh" else quan_he(k["the"], k["bien"])) in cac
        elif ten == "sinh":
            dung = bool(nuoi & set(cac))
        elif ten == "khac":
            dung = bool(bi & set(cac))
        elif ten in ("co_sinh", "co_khac", "khong_khac", "khong_sinh_khac", "bi_khac"):
            dung = {"co_sinh": bool(nuoi), "co_khac": bool(bi), "bi_khac": bool(bi), "khong_khac": not bi, "khong_sinh_khac": not (nuoi | bi)}[ten]
        elif ten in ("vuong", "suy"):
            dung = (_manh if ten == "vuong" else _yeu)(k[gt], k)
        elif ten == "dang":                                            # 如卦体是金,而互变皆金,则是体之党多 (tr. 286)
            kia = {"the": "dung", "dung": "the"}[gt]
            dung = k["dang"][gt] >= 2 and k["dang"][gt] > k["dang"][kia] and HANH[k["the"]] != HANH[k["dung"]]
        elif ten in ("dau", "trong", "cuoi", "ung"):
            tot = (k["ung"] or {}).get("tot") if ten == "ung" else quan_he(k["the"], k["bien" if ten == "cuoi" else "dung"]) in TOT
            dung = tot is {"tot": True, "xau": False}[gt]
        elif ten == "chinh":
            dung = "/".join(k["chinh"]) in cac
        elif ten == "hao":
            dung = str(k["hao"]) in cac
        elif ten in ("the", "dung", "bien"):
            dung = k[ten] in cac
        elif ten == "nhieu":                                           # «nhiều»: có từ hai quẻ trở lên trong năm quẻ đơn
            dung = all(k["dem"][q] >= 2 for q in cac)
        elif ten in ("co", "khong"):
            dung = any(k["dem"][q] for q in cac) == (ten == "co")
        elif ten == "que":
            dung = any(tuple(x.split("/")) in k["que"] for x in cac)
        elif ten == "mua":
            dung = k["mua"] in cac
        elif ten == "tu_the":
            dung = k["tu_the"] in cac
        elif ten in ("nhieu_duong", "nhieu_am"):
            dung = k["duong" if ten == "nhieu_duong" else "am"]        # 阴阳卦爻相杂 (lẫn lộn) thì sách không dựa vào quẻ (tr. 288)
        elif ten in ("dung_duoc_sinh", "dung_bi_khac"):
            can = "dung_sinh_the" if ten == "dung_duoc_sinh" else "dung_khac_the"
            dung = any(quan_he(k["dung"], q) == can for q in dung_kia)
        else:
            raise ValueError(f"điều kiện lạ: {ve!r}")
        if not dung:
            return False
    return True


def cau(muc: str, k: dict) -> list[dict]:
    ti = ti_le()
    return [{**{t: r[t] for t in ("ma", "han", "nghia", "trang")}, "nang": bool(r.get("nang")), "ti_le": ti[r["ma"]] if 0 < ti[r["ma"]] < 100 else None}
            for r in _bang()["cau"] if r["muc"] == muc and khop(r["khi"], k)]


def _loi(so: int, hao: int | None = None) -> dict:
    r = bang_kinh()[so]
    m = r["hao"][hao] if hao else r["que"]
    return {"so": so, "ten": r["ten"], "hao": hao, "ten_hao": TEN_HAO[hao] if hao else None, "han": m["han"], "nay": m["nay"],
            "ngo_tat_to": m["nghia"], "trang": m["trang"]}


def doc_que(cast, viec: str = "general", tu_the: str = "", ung: str = "", thang: int | None = None) -> dict:
    """Bài đọc một quẻ. `thang`: tháng âm lịch lúc gieo (mặc định lấy từ `cast.inputs`)."""
    thang = thang or (cast.inputs or {}).get("month")
    k = canh(cast, thang, tu_the if tu_the in TU_THE else "")
    k["ung"] = _xet_ung(ung, k["the"])
    v = next((x for x in cac_viec() if x["ma"] == viec), cac_viec()[0])
    c, b, h = cast.chinh_quai, cast.bien_quai, cast.ho_quai
    so = so_que(c.upper_que, c.lower_que)
    vai = [{"vai": t, "luc": LUC[t], "que": q, "hanh": HANH[q], "voi_the": (qh := quan_he(k["the"], q)),
            "noi": NOI[qh], "y": Y[qh]} for t, q in k["khac"]]
    return {
        "loi_kinh": {"hao": _loi(so, cast.moving_line), "que": _loi(so), "tuong": {**bang_kinh()[so]["tuong"], "so": so},
                     "bien": _loi(so_que(b.upper_que, b.lower_que)), "ho": {"so": (n := so_que(h.upper_que, h.lower_que)), "ten": bang_kinh()[n]["ten"]}},
        "the_dung": {"the": k["the"], "the_hanh": HANH[k["the"]], "dung": k["dung"], "dung_hanh": HANH[k["dung"]], "bien": k["bien"],
                     "quan_he": k["qh"], "quan_he_ten": QUAN_HE[k["qh"]], "mua": k["mua"],
                     "the_suc": "mạnh" if _manh(k["the"], k) else "yếu" if _yeu(k["the"], k) else "thường", "vai": vai,
                     "chung": cau("chung", k), "suc": cau("suc", k), "dien_tien": cau("dien_tien", k), "ung_ky": cau("ung_ky", k), "sinh": cau("sinh", k), "khac": cau("khac", k)},
        "viec": {**v, "cau": cau(v["ma"], k), "nhac": NHAC_Y if v["ma"] in ("benh_tat", "sinh_san") else ""},
        "vi_du": cau("vi_du", k),
        "khac_ung": {"dieu": k["ung"], "cau": cau("khac_ung", k)},
        "dong_tinh": cau("dong_tinh", k),
        "loi_dan": cau("loi_dan", k),
        "nguon": _bang()["nguon"],
    }


@lru_cache(maxsize=1)
def ti_le() -> dict[str, float]:
    """Mỗi câu hiện ở bao nhiêu phần trăm số quẻ: đếm hết 8 × 8 × 6 quẻ, mỗi quẻ xét ở năm mùa."""
    from engine.yi_wiki.cast import cast_tu_quai
    dem, tong = {r["ma"]: 0 for r in _bang()["cau"]}, 0
    for (t, d), v, m in product(product(HANH, HANH), range(1, 7), (1, 4, 7, 10, 3)):
        k, tong = canh(cast_tu_quai(t, d, v), m), tong + 1
        for r in _bang()["cau"]:
            dem[r["ma"]] += khop(r["khi"], k)
    return {a: round(100 * n / tong, 1) for a, n in dem.items()}


@lru_cache(maxsize=1)
def _tuong_loai() -> dict:
    return json.loads(tep_tinh("seeds", "mai_hoa_tuong_loai_van_vat.json").read_text(encoding="utf-8"))["quẻ"]


def tuong_loai(que: str) -> dict | None:
    """Vật, người, chỗ, bộ phận thân thể thuộc một quẻ (bảng của Thiệu Vĩ Hoa)."""
    return _tuong_loai().get(que)


def _dong(cac: list[dict]) -> list[str]:
    return [f"  > {c['nghia']} (tr. {c['trang']})" for c in cac if not c["nang"]]


def van_ban(bai: dict, cau_hoi: str = "") -> str:
    """Bài đọc ở dạng chữ cho máy viết: chỉ những gì trang cũng bày ra, không có gì thêm. Câu nói nặng không đưa vào, chữ Hán cũng
    không: có chữ Hán thì máy tự dịch lại lời Kinh ("giữ điều ngay" thành "giữ điều nguyên")."""
    l, t, v, u = bai["loi_kinh"], bai["the_dung"], bai["viec"], bai["khac_ung"]
    dong = [f"Quẻ chính: {l['que']['ten']} (số {l['que']['so']}), {l['hao']['ten_hao']} động. Quẻ hỗ: {l['ho']['ten']}. Quẻ biến: {l['bien']['ten']}.",
            "1. Lời Kinh Dịch (sách dặn: đây là phần chính)",
            f"  > Lời hào động: {l['hao']['nay']}", f"  > Lời quẻ {l['que']['ten']}: {l['que']['nay']}",
            f"  > Lời Tượng: {l['tuong']['nay']}", f"  > Lời quẻ biến {l['bien']['ten']}: {l['bien']['nay']}",
            f"2. Thể và Dụng. Thể là {(v['the'] or 'bạn').replace('bạn', 'người hỏi')}: quẻ {t['the']} ({t['the_hanh']}), mùa này {'không mạnh không yếu' if t['the_suc'] == 'thường' else 'đang ' + t['the_suc']}. Dụng là {v['dung'] or 'việc đang hỏi'}: "
            f"quẻ {t['dung']} ({t['dung_hanh']}). {t['quan_he_ten']}."]
    dong += [f"  - {x['vai']}, ứng {x['luc']}: quẻ {x['que']} ({x['hanh']}), {x['noi']}, tức {x['y']}." for x in t["vai"]]
    dong += _dong([*t["chung"], *t["suc"], *t["dien_tien"], *t["sinh"], *t["khac"]])
    if v["ma"] != "general":
        dong += [f"Sách nói riêng về việc «{v['ten']}»:", *_dong(v["cau"])]
    dong += _dong(bai["vi_du"])
    if u["dieu"]:
        dong += [f"3. Điều nghe thấy lúc hỏi: {u['dieu']['ten']} ({u['dieu']['noi'].rstrip('.')}{', tức ' + u['dieu']['y'] if u['dieu'].get('y') else ''}).", *_dong([c for c in u["cau"] if c["ma"] not in _CHUNG_UNG])]
    if bai["dong_tinh"]:
        dong += ["4. Dáng người lúc hỏi:", *_dong(bai["dong_tinh"])]
    return "\n".join(dong)
