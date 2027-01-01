"""Soạn nháp một trang tinh hoa bằng mô hình miễn phí / rẻ (cơ bắp), máy kiểm ngay sau đó.

Không gọi Claude ở khâu sản xuất (luật khẩu vị token). Chuỗi mặc định: Gemini Flash (miễn phí)
→ DeepSeek (rẻ) → MiniMax (gói trả trước). Nháp lỗi máy chặn → sửa một lần theo danh sách lỗi,
vẫn lỗi thì chuyển mô hình kế.
"""
from __future__ import annotations

import json
import re

from engine.tinh_hoa.kiem import CUNG_NHAY_CAM, bi_chan, kiem_trang
from engine.tinh_hoa.nguyen_lieu import cho_nguoi_soan
from engine.tu_vi.viet_names import vi_palace, vi_star

CHUOI_MAC_DINH = ["gemini", "deepseek", "minimax:MiniMax-M2.7-highspeed", "minimax"]

_LUAT = """Người đọc: người Việt bình thường, KHÔNG học Tử Vi. Họ cần hiểu ngay, không phải thuộc thuật ngữ.

Luật bắt buộc:
1. CHỈ dùng ý có trong NGUYÊN LIỆU. Mỗi ô ghi đúng các mã ý (atom_ids, số nguyên) mà ô đó dựa vào. Không thêm kiến thức ngoài nguyên liệu.
2. Câu ngắn, lời thường. Giữ tên sao, tên cung; thuật ngữ khác (miếu, hãm, giáp, hội chiếu, cách cục…) nếu buộc dùng thì giải thích ngay trong ngoặc.
3. Không chép lại thơ phú cổ. Không đặt câu nào trong ngoặc kép.
4. Đọc đồng dạng, không đoán: không nói "sẽ giàu/nghèo", "chắc chắn", không đoán bệnh tật, tai nạn, tù tội, tan vỡ hôn nhân, kể cả khi sách cổ nói vậy — chuyển thành lời về cấu trúc tâm lý / cách vận hành (ví dụ sách nói "tai ách tù ngục" → "dễ rơi vào thế bị trói buộc, khó xoay xở"). Mệnh là động từ: nói cấu trúc này VẬN HÀNH thế nào, mạnh lên khi nào, vướng khi nào.
5. Ý chỉ đúng KHI CÓ ĐIỀU KIỆN (đồng cung, kẹp hai bên, hội chiếu, sao sáng/tối, đứng ở chi nào, chỉ nam/nữ — kể cả ý có dòng "Điều kiện máy đã biết") → CHỈ đưa vào "dieu_kien". "mot_cau" và "van_hanh" phải đúng cho MỌI người có sao này ở cung này, nên KHÔNG được dẫn các ý đó (máy sẽ chặn).
   Ô "kiem" mô tả điều kiện cho máy kiểm: một đối tượng, hoặc DANH SÁCH đối tượng phải cùng đúng (ví dụ đồng cung Vũ Khúc VÀ đứng ở Dần/Thân → [{{"loai":"dong_cung","sao":["vu_khuc"]}}, {{"loai":"cung_chi","chi":["dan","than"]}}]). Chỉ dùng tên sao chuẩn: {sao_chuan}. Một trong hai sao: "a|b". "giap" = hai cung kề hai bên kẹp lại; "hoi_chieu" = tam phương tứ chính; "xung_chieu" = cung đối. Mức sáng tối: miếu, vượng, đắc, lạc, hãm. Chi: ty (Tý), suu, dan, mao, thin, ti (Tỵ), ngo, mui, than, dau, tuat, hoi. Nam/nữ: {{"loai":"gioi","gioi":"M"|"F"}}. Không mô tả được → "kiem": null.
6. Ý nhãn DIỄN GIẢI/ĐÚC KẾT dùng được nhưng không trình bày như lời sách cổ.
7. Ý chỉ là danh mục cách cục khác, hoặc không thật sự nói về sao này ở cung này → "khong_dua_vao" kèm lý do ngắn.
8. "cau_tu_soi": MỘT câu hỏi mở để người đọc tự soi cảm xúc / trải nghiệm của mình (không hỏi sự kiện để đoán).

Trả về DUY NHẤT một đối tượng JSON, không lời dẫn:
{{
 "mot_cau": {{"text": "1-2 câu, 25-50 chữ: bản chất cấu trúc này + chữ 'vì' nêu cơ chế lấy từ các ý được dẫn; không liệt kê tính từ, không nói sự kiện đời (cưới muộn, xa nhà, giàu…)", "atom_ids": []}},
 "cac_phai": [{{"phai": "mã phái", "y": "1-2 câu phái này nói gì", "atom_ids": []}}],
 "dong_thuan": {{"text": "các phái gặp nhau ở đâu", "atom_ids": []}},
 "khac_biet": {{"text": "các phái khác nhau ở đâu", "atom_ids": []}},
 "dieu_kien": [{{"khi": "lời thường: khi nào", "thi": "lời thường: cấu trúc vận hành ra sao", "atom_ids": [],
   "kiem": {{"loai": "dong_cung|giap|hoi_chieu|xung_chieu|mieu_ham|cung_chi", "sao": [], "muc": [], "chi": []}}}}],
 "van_hanh": {{"text": "2-3 câu: vận hành tốt nhất khi…, dễ vướng khi…", "atom_ids": []}},
 "cau_tu_soi": {{"text": "…?", "atom_ids": []}},
 "khong_dua_vao": [{{"atom_id": 0, "ly_do": "…"}}]
}}
Mã phái: trung_chau, tran_doan, tran_doan_zh, thien_luong, ham_so, tu_vi_bon_ba, tu_vi_huy_tuan, nguyet_do_so_menh.
Mỗi phái có trong nguyên liệu một dòng trong cac_phai. Tối đa 6 điều kiện quan trọng nhất. dong_thuan / khac_biet để null nếu không có."""


def loi_nhac(sao: str, cung: str, nguyen_lieu: list[dict]) -> str:
    from engine.tinh_hoa.dieu_kien import SAO_BIET
    dau = f"Soạn TRANG TINH HOA cho: sao {vi_star(sao)} ở cung {vi_palace(cung)}.\n\n"
    from engine.tinh_hoa.dieu_kien import co_dieu_kien
    luu_y = ""
    if nguyen_lieu and all(co_dieu_kien(a) for a in nguyen_lieu):
        luu_y = ("\n\nLƯU Ý: MỌI ý nguyên liệu đều có điều kiện → để TRỐNG \"mot_cau\" và \"van_hanh\" "
                 "(text \"\", atom_ids []); đưa các ý vào \"cac_phai\" và \"dieu_kien\".")
    if cung in CUNG_NHAY_CAM:
        luu_y += ("\n\nLƯU Ý CUNG NHẠY CẢM: cung này sách nói chuyện "
                  + ("thân thể, bệnh tật" if cung == "tat_ach" else "con cái (số con, trai gái)")
                  + ". KHÔNG viết như điều chắc chắn về người đọc. Mọi ô \"mot_cau\", \"van_hanh\", \"dong_thuan\", "
                  "\"khac_biet\" và phần \"thi\" của mỗi điều kiện PHẢI mở bằng chữ ghi rõ là lời sách, ví dụ "
                  "\"Sách gắn sao này với…\", \"Sách ghi rằng…\", \"Phái Trung Châu cho rằng…\". "
                  + ("Nói về phần cơ thể sách nhắc tới như chỗ nên chăm sóc; không nêu tên bệnh nặng, không nói mức độ."
                     if cung == "tat_ach" else
                     "Sách ghi thì GIỮ: nêu đúng số con, trai gái, chuyện sinh nở như sách ghi, kèm tên phái; không nói chung "
                     "chung kiểu \"phân bố khác nhau\", không bỏ vì thấy nhạy cảm. Ý chỉ đúng khi có điều kiện thì đưa vào "
                     "\"dieu_kien\", không đưa vào \"khong_dua_vao\"; ở cung này được viết tới 10 điều kiện.")
                  + " \"cau_tu_soi\" hỏi về cách chăm sóc hoặc cách ở bên con, không hỏi triệu chứng.")
    return (dau + _LUAT.format(sao_chuan=", ".join(sorted(SAO_BIET))) + luu_y
            + "\n\nNGUYÊN LIỆU:\n" + cho_nguoi_soan(nguyen_lieu))


def doc_json(chu: str) -> dict | None:
    chu = re.sub(r"^```(?:json)?|```$", "", chu.strip(), flags=re.M).strip()
    dau, cuoi = chu.find("{"), chu.rfind("}")
    if dau < 0 or cuoi <= dau:
        return None
    try:
        d = json.loads(chu[dau:cuoi + 1])
    except json.JSONDecodeError:
        return None
    return d if isinstance(d, dict) else None


def soan_trang(sao: str, cung: str, nguyen_lieu: list[dict], chuoi: list[str] | None = None,
               goi=None) -> dict:
    """Trả trang (dict) kèm 'kiem_may' và 'nguon_model'. `goi(messages, provider_name) -> (chữ, model)`
    thay được trong test; mặc định gọi qua registry."""
    goi = goi or _goi_registry
    tin = [{"role": "user", "content": loi_nhac(sao, cung, nguyen_lieu)}]
    nhat_ky: list[str] = []
    trang_chan = None
    for ten in (chuoi or CHUOI_MAC_DINH):
        hoi = list(tin)
        for _ in range(2):
            try:
                chu, model = goi(hoi, ten)
            except Exception as e:  # noqa: BLE001 — mô hình trục trặc → sang mô hình kế
                nhat_ky.append(f"{ten}: {type(e).__name__}")
                break
            trang = doc_json(chu)
            if trang is None:
                nhat_ky.append(f"{ten}: không đọc được JSON")
                hoi = hoi + [{"role": "assistant", "content": chu[:4000]},
                             {"role": "user", "content": "Chỉ trả về MỘT đối tượng JSON hợp lệ theo mẫu."}]
                continue
            trang.update({"sao": sao, "cung": cung})   # máy kiểm cần biết cung (luật cung nhạy cảm)
            loi = kiem_trang(trang, nguyen_lieu)
            trang.update({"nguon_model": model, "kiem_may": loi})
            if not bi_chan(loi):
                return trang
            nhat_ky.append(f"{ten}: máy chặn {sum(x['muc_do'] == 'chan' for x in loi)} lỗi")
            trang_chan = trang
            sua = "\n".join(f"- {x['o']}: {x['loi']}" for x in loi if x["muc_do"] == "chan")
            hoi = hoi + [{"role": "assistant", "content": json.dumps({k: v for k, v in trang.items()
                                                                       if k not in ("kiem_may", "nguon_model")},
                                                                      ensure_ascii=False)[:6000]},
                         {"role": "user", "content": f"Máy kiểm báo lỗi, sửa rồi trả lại toàn bộ JSON:\n{sua}"}]
    if trang_chan is not None:
        trang_chan["nhat_ky_soan"] = nhat_ky
        return trang_chan  # vẫn bị chặn — giữ để người duyệt xem lỗi, KHÔNG dùng cho người đọc
    raise RuntimeError(f"Không soạn được trang {sao}×{cung}: {' | '.join(nhat_ky)}")


def _goi_registry(messages: list[dict], ten: str) -> tuple[str, str]:
    """`ten` = "provider" hoặc "provider:model" (vd "minimax:MiniMax-M2.7-highspeed")."""
    from engine.ai.registry import get_registry
    ten_nha, _, model = ten.partition(":")
    prov = get_registry().first_configured([ten_nha])
    if getattr(prov, "name", "") != ten_nha:
        raise RuntimeError("chưa cấu hình")
    # MiniMax là mô hình suy luận: ngân sách token bị phần nghĩ thầm ăn trước (đo 20/12: M3 nghĩ
    # hết 16.000 token rồi trả rỗng với lời nhắc 9.500 token) → trần cao.
    tran = 24000 if ten_nha == "minimax" else 8000
    r = prov.chat(messages=messages, model=model or None, temperature=0.3, max_tokens=tran)
    if not (r.content or "").strip():
        raise RuntimeError("trả rỗng")
    return r.content, f"{r.provider}:{r.model}"
