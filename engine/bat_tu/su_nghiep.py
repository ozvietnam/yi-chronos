"""Sự nghiệp trong lá Tứ Trụ: phép tính của máy + câu sách khớp với lá.

Nguồn: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»: ngành nghề và phương vị theo ngũ hành (tr. 26), mười thần đại
biểu cho việc gì (tr. 83–88), chương 19 «Quan vận» (tr. 531–545), câu chung về vận (tr. 382).

Trong các ví dụ luận trọn lá của sách (chương 23, tr. 583 trở đi), mục «Nghề nghiệp và phương vị» được làm
đúng một cách: lấy hành của dụng thần, tra nghề và phương của hành ấy. Máy làm theo cách đó. Chương «Quan vận»
phần lớn nói phẩm hàm triều đình xưa; sổ chỉ chép những câu xét được bằng phép tính.
"""

from __future__ import annotations

from . import so_luan as S
from .luan_theo_sach import luan_thap_than_pattern
from .ngu_hanh_plain import ngu_hanh_plain_pair
from .so_doi_song import LOI_VAN_DUNG_KY, SACH, TRANG_VAN_DUNG_KY, BoiCanh, goi_muc
from .tai_van import bang_dai_van

METHOD_ID = "bat_tu_su_nghiep_v2"
SOURCE_REF = (f"{SACH}: ngành nghề theo ngũ hành tr. 26, mười thần tr. 83–88, chương 19 «Quan vận» tr. 531–545, "
              "câu về vận tr. 382.")
PARADIGM_GUARD = (
    "Mục này không đoán sẽ thành công nghề nào, lên chức năm nào. Máy tra nghề và phương theo hành của dụng thần "
    "như cách sách làm trong các ví dụ, kê mười thần lộ trên can cùng việc sách nói chúng đại biểu, rồi chép ra "
    "những câu của chương «Quan vận» và chương «Công danh» có điều kiện khớp với lá. Câu trong ngoặc «» là lời sách."
)


def _nghe_theo_hanh(hanh: str | None, vai: str) -> dict | None:
    if not hanh or hanh not in S.NGU_HANH:
        return None
    h = S.NGU_HANH[hanh]
    return {"vai": vai, "element": hanh, "loi_sach": h["nghe"], "trang": S.TRANG_NGHE,
            "nghe_nghiep": list(h["nghe_ds"]), "phuong_vi": h["phuong"],
            "plain_dual": ngu_hanh_plain_pair(hanh),
            "name": f"{vai.capitalize()}: hành {hanh}",
            "narrative": f"Sách viết: «{h['nghe']}» (tr. {S.TRANG_NGHE})."}


def analyze_su_nghiep(bat_tu_state: dict) -> dict:
    """Nghề theo hành dụng thần, mười thần lộ, đại vận, và câu sách (chương 19) khớp với lá."""
    if "tu_tru" not in bat_tu_state:
        raise ValueError("bat_tu_state must contain 'tu_tru' key")
    b = BoiCanh(bat_tu_state)
    cc = bat_tu_state.get("cach_cuc") or {}
    dung, hi, ky = (_nghe_theo_hanh(b.dung, "dụng thần"), _nghe_theo_hanh(b.hi, "hỉ thần"),
                    _nghe_theo_hanh(b.ky, "kỵ thần"))
    # Lá có cách đọc thứ hai thì tra thêm nghề, phương theo hành dụng thần của cách đọc ấy.
    from .doc_hai import la_theo_cach_doc_thu_hai, ten_cach_doc_thu_hai
    st2 = la_theo_cach_doc_thu_hai(bat_tu_state)
    nghe_hai = None
    if st2 is not None:
        d2 = st2["dung_than"]
        nghe_hai = {
            "ten": ten_cach_doc_thu_hai(bat_tu_state),
            "by_dung_than": _nghe_theo_hanh(d2["dung_than_element"], "dụng thần"),
            "by_hy_than": _nghe_theo_hanh(d2["hy_than_element"], "hỉ thần"),
            "from_ky_than": _nghe_theo_hanh(d2["ky_than_element"], "kỵ thần"),
            "trung_dung_than": d2["dung_than_element"] == b.dung,
        }
    # Bảng điều hầu ghi trước nhất một hành khác cả hai cách đọc thì tra thêm nghề, phương của hành ấy.
    dh = (bat_tu_state.get("dung_than") or {}).get("dieu_hau") or {}
    nghe_dieu_hau = None
    if dh.get("hanh_dau") and not dh.get("trung_cach_mot") and not dh.get("trung_cach_hai"):
        nghe_dieu_hau = {**_nghe_theo_hanh(dh["hanh_dau"], "hành đầu của bảng điều hầu"),
                         "can_dau": dh["can_dau"], "trang_bang": dh["trang"]}
    tt = luan_thap_than_pattern(bat_tu_state)
    goi = goi_muc(bat_tu_state, "quan_van", b, "chương 19 «Quan vận»")
    return {
        "method_id": METHOD_ID,
        "source_ref": SOURCE_REF,
        "paradigm_guard": PARADIGM_GUARD,
        "cach_cuc_summary": {
            "name": cc.get("cach_name", ""), "nguon": cc.get("nguon", ""),
            "narrative": (f"Lá thuộc {cc.get('cach_name', 'cách chưa định')} ({cc.get('nguon', '')}). Sách không gắn "
                          "từng cách với một nghề; nghề được tra theo hành của dụng thần, như bên dưới."),
        },
        "recommendations": {
            "by_dung_than": dung, "by_hy_than": hi,
            "narrative": ("Trong các ví dụ luận trọn lá (chương 23), sách lấy hành của dụng thần rồi tra nghề và "
                          "phương của hành ấy ở tr. 26."),
        },
        "nghe_theo_hanh": [x for x in (dung, hi) if x],
        "nghe_cach_doc_thu_hai": nghe_hai,
        "nghe_theo_dieu_hau": nghe_dieu_hau,
        "avoid": {
            "from_ky_than": ky,
            "narrative": (f"Kỵ thần của lá là hành {b.ky}. Sách xếp các nghề sau vào hành này: «{ky['loi_sach']}» "
                          f"(tr. {ky['trang']}). Sách không cấm các nghề ấy; đây chỉ là hành mà lá đã có thừa."
                          if ky else ""),
        },
        "dominant_thap_than_styles": [
            {"name": p["name"], "positions": p["positions"], "dai_bieu": p["dai_bieu"], "trang": p["trang"],
             "narrative": f"Lộ ở {', '.join(p['positions'])}. Sách kê các việc thần này đại biểu: «{p['dai_bieu']}» "
                          f"(tr. {p['trang']})."}
            for p in tt["profiles"]],
        "loi_dan_muoi_than": tt.get("loi_dan", ""),
        **goi,
        "cong_danh": goi_muc(bat_tu_state, "cong_danh", b, "chương 20 «Công danh»"),
        "timing_by_dai_van": bang_dai_van(b, b.hanh_nhom["quan_sat"], "quan sát"),
        "loi_van": {"cau": LOI_VAN_DUNG_KY, "trang": TRANG_VAN_DUNG_KY,
                    "narrative": f"Về vận, sách viết: «{LOI_VAN_DUNG_KY}» (tr. {TRANG_VAN_DUNG_KY}). Bảng bên dưới chỉ "
                                 "ghi mỗi đại vận mang hành gì."},
        "closing": (
            "Sách tra nghề theo hành mà lá đang cần, coi đó là chỗ dễ thuận tay hơn, không coi là nghề duy nhất "
            "làm được. Chọn nghề còn tuỳ sức học, hoàn cảnh và điều mình muốn."),
    }
