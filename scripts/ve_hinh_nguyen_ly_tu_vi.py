"""Vẽ hình cho `docs/design/NGUYEN-LY-GOC-vong-5-tu-vi.md`: hai vòng sao cứng, mỗi sao một chữ, đặt lên mười hai câu hỏi.

    PYTHONPATH=. python scripts/ve_hinh_nguyen_ly_tu_vi.py

Chỗ đứng của sao lấy từ phép an sao, chữ của sao lấy từ `data/tu_vi/goc_khi.json`; không gõ tay thứ nào.
"""
from pathlib import Path

from engine.tinh_hoa.goc_khi import _MA, VONG_CUNG, bang
from engine.tu_vi.an_sao import place_14_chinh_tinh
from engine.tu_vi.viet_names import vi_palace

RA = Path("docs/design/nguyen-ly-goc-vong-5-hai-vong-sao.svg")
CHI = ["Tý", "Sửu", "Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi"]
O = {5: (0, 0), 6: (1, 0), 7: (2, 0), 8: (3, 0), 4: (0, 1), 9: (3, 1), 3: (0, 2), 10: (3, 2), 2: (0, 3), 1: (1, 3), 0: (2, 3), 11: (3, 3)}
HOI = {"menh": "mình là ai", "phu_mau": "cha mẹ", "phuc_duc": "lòng có yên", "dien_trach": "nhà cửa", "quan_loc": "việc làm", "no_boc": "bạn bè",
       "thien_di": "ra ngoài", "tat_ach": "thân thể", "tai_bach": "tiền", "tu_tuc": "con cái", "phu_the": "vợ chồng", "huynh_de": "anh chị em"}
NHOM_TU_VI = {"Tử Vi", "Thiên Cơ", "Thái Dương", "Vũ Khúc", "Thiên Đồng", "Liêm Trinh"}
R, C, X0, Y0 = 168, 112, 14, 54


def ve(tu_vi: int = 0) -> str:
    cho = place_14_chinh_tinh(tu_vi)
    menh = cho["Thiên Tướng"]
    x = [f'<svg viewBox="0 0 700 560" role="img" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif"><title>Hai vòng sao đặt lên mười hai câu hỏi</title>'
         '<desc>Lá số có Thiên Tướng ở cung Mệnh. Sáu sao nhóm Tử Vi và tám sao nhóm Thiên Phủ đứng cố định so với nhau, mỗi sao mang một chữ.</desc>'
         '<rect width="700" height="560" fill="#fff"/><text x="14" y="24" font-size="17" font-weight="700" fill="#222">Mỗi sao một chữ, đặt vào mười hai câu hỏi</text>'
         f'<text x="14" y="43" font-size="12.5" fill="#555">Ví dụ: Tử Vi ở {CHI[tu_vi]}, Mệnh ở {CHI[menh]} có Thiên Tướng</text>']
    dem = 0
    for i, (cot, hang) in O.items():
        cung = VONG_CUNG[(i - menh) % 12]
        a, b = X0 + cot * R, Y0 + hang * C
        x.append(f'<rect x="{a}" y="{b}" width="{R}" height="{C}" fill="{"#FFF6DF" if cung == "menh" else "#fff"}" stroke="#777"/>'
                 f'<text x="{a + 8}" y="{b + 18}" font-size="13" font-weight="700" fill="#222">{vi_palace(cung)}</text>'
                 f'<text x="{a + R - 8}" y="{b + 18}" font-size="11.5" text-anchor="end" fill="#777">{CHI[i]}</text>'
                 f'<text x="{a + 8}" y="{b + 34}" font-size="12" fill="#555">{HOI[cung]}?</text>')
        for k, s in enumerate(s for s, j in cho.items() if j == i):
            nen, chu = ("#EEEDFE", "#3C3489") if s in NHOM_TU_VI else ("#E1F5EE", "#085041")
            x.append(f'<rect x="{a + 6}" y="{b + 43 + k * 31}" width="{R - 12}" height="27" rx="5" fill="{nen}"/>'
                     f'<text x="{a + 13}" y="{b + 61 + k * 31}" font-size="13" fill="{chu}">{s}: <tspan font-weight="700">{bang()[_MA[s]]["khi"]}</tspan></text>')
            dem += 1
    assert dem == 14, dem
    g = X0 + R + 16
    dong = [("#EEEDFE", "Vòng Tử Vi: 6 sao, đi ngược"), ("#E1F5EE", "Vòng Thiên Phủ: 8 sao, đi thuận")]
    for k, (m, t) in enumerate(dong):
        x.append(f'<rect x="{g}" y="{Y0 + C + 22 + k * 28}" width="18" height="18" rx="4" fill="{m}" stroke="#777"/><text x="{g + 27}" y="{Y0 + C + 36 + k * 28}" font-size="13.5" fill="#222">{t}</text>')
    for k, t in enumerate(("Trong mỗi vòng, khoảng cách không đổi.", "Hai vòng soi gương nhau qua trục Dần – Thân.", "Mười hai chỗ của Tử Vi × mười hai chỗ của", "Mệnh = 144 khuôn. Ai cũng thuộc một khuôn.")):
        x.append(f'<text x="{g}" y="{Y0 + C + 100 + k * 22}" font-size="13.5" fill="#222">{t}</text>')
    x.append('<text x="14" y="530" font-size="12" fill="#555">Chữ của sao: Tử Vi Đẩu Số Toàn Thư, quyển 1, phần hỏi đáp. Tử Vi, Vũ Khúc, Thiên Phủ, Thất Sát: lấy từ chức của sao,</text>'
             '<text x="14" y="547" font-size="12" fill="#555">sách không dùng chữ “hóa khí” cho bốn sao này.</text></svg>')
    return "".join(x)


if __name__ == "__main__":
    for i in range(12):         # soi gương qua trục Dần – Thân: chỗ Tử Vi + chỗ Thiên Phủ luôn bằng 4 (mod 12)
        c = place_14_chinh_tinh(i)
        assert (c["Tử Vi"] + c["Thiên Phủ"]) % 12 == 4
    RA.write_text(ve(), encoding="utf-8")
    print(RA)
