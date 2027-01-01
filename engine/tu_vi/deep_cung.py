"""Luận SÂU 1 cung (−10 xu, cache vĩnh viễn) — yêu cầu AppChat #3 (2026-06-24).

Luồng: cache (đã mua cung này → KHÔNG trừ lại) → trừ 10 xu ví trung tâm → máy viết từ câu sách đã tra
(bien_tap) → lưu (cache) → trả {interpretation, xu_balance, cached}. Lỗi LLM → HOÀN xu.
Cache invalidate khi knowledge_version bump (sách/lăng kính mới → luận lại MIỄN PHÍ, không trừ lần 2).
Đọc đồng dạng (mệnh là động từ) — không predict cát/hung.
"""
from __future__ import annotations

import json
import logging
import time
from functools import lru_cache

from sqlalchemy import text

from engine.ai.don_bai import bo_muc_noi_bo
from engine.db import is_postgres, session_scope

logger = logging.getLogger("yi.deep_cung")

DEEP_CUNG_XU = 10
SO_CAU, SO_SAO_PHU = 14, 6   # số câu sách, số sao phụ tối đa đưa cho máy viết

# cung_key canonical → tên Việt (12 cung chức năng)
CUNG_KEYS = {
    "menh": "Mệnh", "huynh_de": "Huynh Đệ", "phu_the": "Phu Thê", "tu_tuc": "Tử Tức",
    "tai_bach": "Tài Bạch", "tat_ach": "Tật Ách", "thien_di": "Thiên Di", "no_boc": "Nô Bộc",
    "quan_loc": "Quan Lộc", "dien_trach": "Điền Trạch", "phuc_duc": "Phúc Đức", "phu_mau": "Phụ Mẫu",
}


def _cached(user_id: int, cung_key: str):
    """Cache vĩnh viễn theo (user, cung) — chỉ vô hiệu khi knowledge_version bump (luận lại free)."""
    cutoff = 0
    try:
        from engine.system_meta import knowledge_version_updated_at
        cutoff = knowledge_version_updated_at()
    except Exception:
        pass
    with session_scope(service=True) as conn:
        row = conn.execute(text(
            """SELECT result_json FROM user_castings WHERE user_id=:u AND method='deep_cung'
               AND question=:q AND created_at>=:c ORDER BY id DESC LIMIT 1"""),
            {"u": user_id, "q": cung_key, "c": cutoff}).fetchone()
    if not row:
        return None
    rj = row[0]
    return rj if isinstance(rj, dict) else (json.loads(rj) if rj else None)


def _store(user_id: int, cung_key: str, interp: str) -> None:
    from engine.algo_version import algo_version
    payload = {"interpretation": interp, "cung_key": cung_key}
    res_expr = "CAST(:res AS JSONB)" if is_postgres() else ":res"
    with session_scope(service=True) as conn:
        conn.execute(text(
            f"""INSERT INTO user_castings (user_id, method, subject_person_key, question,
                    result_json, verdict, tags, note, algo_version, created_at)
                VALUES (:uid,'deep_cung','self',:q,{res_expr},NULL,'deep_cung',NULL,:av,:now)"""),
            {"uid": user_id, "q": cung_key, "res": json.dumps(payload, ensure_ascii=False),
             "av": algo_version("tu_vi"), "now": int(time.time())})


@lru_cache(maxsize=16)
def _doc_cung(birth: str, gender: str, cung_vi: str) -> tuple[dict | None, dict, dict]:
    """(cung ở mục "Mười hai cung", lá dạng máy đối chiếu, lá số). Kho sách lỗi hay thiếu thì cung là None."""
    from engine.tu_vi import cau_sach, khop_la
    from engine.tu_vi.from_birth import cast_la_so_from_birth
    la_so = cast_la_so_from_birth(birth_datetime_local=birth, gender=gender)
    cung, vao = cau_sach._muoi_hai(la_so, birth, gender)
    return next((c for c in cung if c["ten"] == cung_vi), None), khop_la.la_tu_input(vao), la_so


def _cau_dung_duoc(cung: dict, tu_hoa: dict[str, str]) -> list[dict]:
    """Câu sách hợp lá, nói đúng cung này, đọc hiểu được. Câu quá nặng, lỗi quét, cụt đầu hay nói về sao khác thì không đưa cho máy
    viết; chúng vẫn nằm đủ ở mục Mười hai cung."""
    from engine.tu_vi import bien_tap
    from engine.tu_vi import cau_sach as C
    return [x for x in cung["cau"]
            if x["la_loi_sach"] and not x["chua_chac"] and not x["benh_nang"] and len(v := x["nguyen_van"] or "") >= 40
            and C._gon(v)[0] != "…" and not C._lac_de(v, cung["sao"])
            and not C._trai_do_sang(v, x["sao"], cung["chi"], x.get("nguon")) and not C._hoa_khong_co(v, tu_hoa)
            and not C.co_nang(v) and not any(r.search(v) for r in (C._KE_RIENG, bien_tap.NANG_LOI)) and not C._loi_quet(v)]


def _bo_sung(birth: str, gender: str, cung_vi: str, la: dict, o: int, da_co: set[str]) -> list[str]:
    """Sao chưa có câu nào ở trên thì lấy ý ở kho nội dung sao, đúng cung này, từng câu phải hợp lá."""
    from engine.tu_vi import bien_tap
    from engine.tu_vi.doc_tien_trinh import doc_mot_cung
    ra = []
    for x in doc_mot_cung(birth, gender, cung_vi).get("lop2_sao_tren_cung") or []:
        if x["sao"] not in da_co and (y := bien_tap.loc_y(x["nguon"][0]["dich"], la, cung=cung_vi, o=o, sao=x["sao"])):
            ra.append(f"- {x['sao']}: {y}")
    return ra


def _grounded_block(birth: str, gender: str, cung_vi: str) -> tuple[str, int]:
    """(nguồn cho máy viết, số ý có nguồn). 0 ý thì nơi gọi báo lỗi và hoàn xu, không viết chay."""
    from engine.tu_vi import bien_tap, cau_sach
    try:
        cung, la, la_so = _doc_cung(birth, gender, cung_vi)
        if cung is None:
            return "", 0
        o = cau_sach.IDX_TO_CHI.index(cung["chi"])
        cau = [(x["sao"], y) for x in _cau_dung_duoc(cung, la_so.get("tu_hoa") or {})
               if (y := bien_tap.loc_y(x["nguyen_van"], la, nguon=x.get("nguon"), cung=cung_vi, o=o, sao=x["sao"]))][:SO_CAU]
        them = _bo_sung(birth, gender, cung_vi, la, o, {sao for sao, _ in cau})[:SO_SAO_PHU]
        chu = bien_tap.chu_cua_sao(cung["sao"], cung["cung"])
    except Exception as e:  # kho nguồn chưa đồng bộ hay lỗi: thà hoàn xu
        logger.warning("deep_cung: kho nguồn lỗi (%s) → trả rỗng, hoàn xu", type(e).__name__)
        return "", 0
    so_y = len(cau) + len(them) + len(chu)
    if not cau and not them or so_y < 2:      # một câu lẻ không đủ thành bài: hoàn xu, đừng kéo dài
        return "", 0
    dong = [f"Cung đang đọc: {cung_vi} (nói về {cung['noi_ve']}), ở {cau_sach.CHI_VN[o]}.",
            f"Sao chính ở cung này: {', '.join(cung['sao']) or 'không có'}."]
    if cung["muon_sao"]:
        dong.append("Cung không có sao chính nên đọc theo sao ở cung đối diện.")
    if chu:
        dong += ["\nChất của sao chính:", *chu]
    if cung["dong_dang"]:
        dong.append("\nChỗ nhiều sách cùng nói (nói trước, nói kỹ nhất):")
        for d in cung["dong_dang"]:
            khac = f" Có sách nói khác: {d['khac']['y']}." if d["khac"] else ""
            dong.append(f"- {d['y']}.{khac}")
    if cau:
        dong += ["\nCâu sách hợp lá này:", *(f"- {sao}: {y}" for sao, y in cau)]
    if them:
        dong += ["\nTừng sao ở cung này:", *them]
    if cung["nhac"]:
        dong.append(f"\nLưu ý riêng cho cung này: {cung['nhac']}")
    return "\n".join([*dong, "", cau_sach.bang_nghia()]), so_y


def _cau_in_san(birth: str, gender: str, cung_vi: str) -> list[str]:
    """Hai câu sách thật, có tên sách và số trang, in ở đầu bài. Không có câu đọc riêng được thì không in."""
    from engine.tu_vi import bien_tap, cau_sach
    try:
        cung, la, la_so = _doc_cung(birth, gender, cung_vi)
        ds = cau_sach._tu_cung(cung, tu_hoa=la_so.get("tu_hoa") or {}, vi_tri=la["vi_tri"])
        o = cau_sach.IDX_TO_CHI.index(cung["chi"])
        return [cau_sach.in_cau(c) for c in ds
                if all(bien_tap.cau_hop(x, la, cung=cung_vi, o=o) for x in cau_sach._tach_cau(c["loi"]) if x.strip())][:2]
    except Exception as e:
        logger.info("deep_cung: không lấy được câu in sẵn (%s)", type(e).__name__)
        return []


def _generate(person: dict, cung_key: str) -> str:
    """Luận sâu một cung: mã tra câu sách và in, máy viết nói lại bằng lời thường (ADR-0028)."""
    from engine.tu_vi import bien_tap
    from core.doi_gio import gio_chuan
    birth, gender, cung_vi = gio_chuan(person["birth_datetime_local"], person.get("timezone")), person.get("gender") or "nam", CUNG_KEYS[cung_key]
    block, n_src = _grounded_block(birth, gender, cung_vi)
    if n_src == 0:
        return ""  # chưa đủ nguồn → deep_cung_reading hoàn xu
    dai = "280–450 chữ, ba đến bốn đoạn" if n_src >= 4 else "150–250 chữ, hai đoạn (nguồn ít thì viết ngắn, đừng kéo dài)"
    bai = bien_tap.viet(block, f"Bài đọc kỹ về cung {cung_vi} của người này, {dai}: điều nổi bật nhất của cung; "
                               "nó hiện ra trong đời thường thế nào; chỗ dễ vướng; một hai việc thử làm.")
    if len(bai) < 200:
        return ""  # lọc xong còn quá ngắn thì không bán
    return "\n\n".join([*_cau_in_san(birth, gender, cung_vi), bai])


def deep_cung_reading(user_id: int, person: dict, cung_key: str) -> dict:
    """Trả {interpretation, xu_balance, cached} | {insufficient, need, have} | {error}."""
    if cung_key not in CUNG_KEYS:
        return {"error": "invalid_cung"}
    from engine import xu_wallet
    cached = _cached(user_id, cung_key)
    if cached and cached.get("interpretation"):
        # Bài bán trước 23/12/2026 còn kèm mục nội bộ của máy (GAP, IMPROVE): gỡ lúc mở, không viết lại, không thu thêm.
        return {"interpretation": bo_muc_noi_bo(cached["interpretation"]),
                "xu_balance": xu_wallet.get_balance(user_id), "cached": True}
    spend = xu_wallet.spend(user_id, DEEP_CUNG_XU, f"deep_cung:{cung_key}")
    if not spend["ok"]:
        return {"insufficient": True, "need": DEEP_CUNG_XU, "have": spend.get("have", 0)}
    try:
        interp = _generate(person, cung_key)
    except Exception as e:
        xu_wallet.grant(user_id, DEEP_CUNG_XU, f"refund_deep_cung:{cung_key}")
        logger.info("deep_cung generate lỗi → hoàn xu (%s)", type(e).__name__)
        return {"error": "generation_failed"}
    if not interp or len(interp.strip()) < 30:
        xu_wallet.grant(user_id, DEEP_CUNG_XU, f"refund_deep_cung:{cung_key}")
        return {"error": "empty_answer"}
    _store(user_id, cung_key, interp)
    return {"interpretation": interp, "xu_balance": spend["balance"], "cached": False}
