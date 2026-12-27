"""Đặt vài quẻ gieo cùng dịp cạnh nhau: quẻ chính nào trùng, bên mình (Thể) và bên việc (Dụng) ở mỗi quẻ đứng thế nào.

Chỉ kê những gì tính được. Sách không có phép cộng nhiều quẻ thành một lời đoán, nên không chấm điểm chung (ADR-0044)."""
from __future__ import annotations

from engine.yi_wiki.mai_hoa_sach import doc_que


def dat_canh_nhau(cac_que: list[tuple]) -> dict:
    """`cac_que`: mỗi mục (nhãn, loại việc, quẻ đã gieo)."""
    hang, theo_ten = [], {}
    for nhan, viec, cast in cac_que:
        bai = doc_que(cast, viec=viec)
        t, k = bai["the_dung"], bai["loi_kinh"]
        theo_ten.setdefault(k["que"]["ten"], []).append(nhan)
        hang.append({"label": nhan, "viec": bai["viec"]["ten"], "que": k["que"]["ten"], "hao": cast.moving_line, "loi_hao": k["hao"]["nay"], "bien": k["bien"]["ten"],
                     "the": f"{t['the']} ({t['the_hanh']})", "dung": f"{t['dung']} ({t['dung_hanh']})", "quan_he": t["quan_he_ten"], "cuoi": t["vai"][-1]["noi"]})
    return {"hang": hang, "trung": {ten: nhan for ten, nhan in theo_ten.items() if len(nhan) > 1}}
