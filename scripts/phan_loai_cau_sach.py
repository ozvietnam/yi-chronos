"""Phân loại câu sách cho phần "Mười hai cung" (ADR-0017): nói về NGƯỜI, chỉ nói CÁCH XEM, hay là PHÚ cổ.

Máy rẻ chỉ chọn một trong ba nhãn, không viết chữ nào cho khách đọc. Nhãn sai thì câu chuyển chỗ (vẫn nằm ở phần dẫn chứng),
không mất và không đổi nghĩa.

Máy này dùng CHUNG hạn mức với trang thật: gọi ít lượt cùng lúc, và hết hạn mức thì dừng cả lượt (chạy lại là làm tiếp).

    python scripts/phan_loai_cau_sach.py     # chạy lại thì chỉ làm phần còn thiếu
"""
import argparse
import json
import os
import re
import sqlite3
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from engine.tinh_hoa import loi_de  # noqa: E402

DB = Path(__file__).resolve().parents[1] / "data" / "yi_wiki" / "wiki.sqlite3"
HET = threading.Event()
MAY = os.environ.get("YI_PHAN_LOAI_MAY", "minimax:MiniMax-M2.7-highspeed")

LUAT = """Phân loại từng câu trong sách Tử Vi cho người KHÔNG học Tử Vi đọc. Mỗi câu một nhãn:
"nguoi": câu cho biết một điều về người có lá số hay người thân của họ: tính nết, dáng vẻ, công việc, tiền bạc, nhà cửa, hôn nhân, con cái, thân thể, được mất, hoàn cảnh sống.
"nghe": câu chỉ nói cách xem: sao đứng ở đâu, sao nào đối với sao nào, tên cách cục, cách an sao, sao sáng hay tối, sách này sách kia, mà không nói điều đó dẫn tới gì trong đời người.
"phu": câu phú cổ bằng âm Hán Việt, hoặc câu cụt, câu vỡ chữ, người Việt bình thường đọc không hiểu.
Vừa có cách xem vừa có điều nói về người thì là "nguoi".
Trả về DUY NHẤT mảng JSON đủ mọi mục: [{"id": 1, "ve": "nguoi"}, …]

"""


def lay(ma: list[int]) -> list[dict]:
    """Câu ĐƯA RA cho khách (bản Vũ Tài Lục được sửa chữ in sai lúc đọc kho), để dấu vân khớp lúc hiển thị."""
    from engine.tu_vi.cross_school import _fetch_atom_details
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.row_factory = sqlite3.Row
    return [{"id": r["atom_id"], "cau": " ".join((r["source_quote"] or "").split())}
            for k in range(0, len(ma), 800) for r in _fetch_atom_details(conn, ma[k:k + 800])]


def moi_y() -> list[int]:
    from engine.tinh_hoa.doc_cung import CUNG
    from engine.tu_vi.cross_school import SCHOOL_MAP, SCHOOL_NAMES
    from engine.tu_vi.cung_sao_mapping import build_mapping
    from engine.tu_vi.khop_la import IDX_TO_CHI, TEN_VN
    cho = {c for c, *_ in CUNG} | set(IDX_TO_CHI)
    return sorted({it["atom_id"] for (sao, cung), ds in build_mapping()[0].items() if sao in TEN_VN and cung in cho
                   for it in ds if not it.get("is_case_study") and SCHOOL_MAP.get(it["school"]) in SCHOOL_NAMES})


def goi(chu: str) -> dict[int, str]:
    from engine.ai.registry import get_registry
    nha, _, model = MAY.partition(":")
    for _ in range(3):
        try:
            r = get_registry().first_configured([nha]).chat(messages=[{"role": "user", "content": chu}], model=model, temperature=0.1, max_tokens=12000)
            chu = re.sub(r"<think>.*?</think>", "", r.content or "", flags=re.S)
            if kq := {int(i): ve for i, ve in re.findall(r'"id"\s*:\s*"?(\d+)"?\s*,\s*"ve"\s*:\s*"(\w+)"', chu)}:
                return kq
            raise ValueError("trả lời không có nhãn nào")
        except Exception as e:  # noqa: BLE001 — mạng hay máy trục trặc thì thử lại, không làm hỏng cả lượt
            if "429" in str(e):
                HET.set()
                return {}
            print("   gọi hỏng:", str(e)[:100], flush=True)
            time.sleep(3)
    return {}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ma", help="tệp danh sách mã ý; bỏ trống = mọi ý mà phần Mười hai cung có thể đưa ra")
    ap.add_argument("--lo", type=int, default=35)
    ap.add_argument("--song-song", type=int, default=3)
    a = ap.parse_args()
    try:
        cu = json.loads(loi_de.TEP.read_text(encoding="utf-8"))["y"]
    except (OSError, KeyError, ValueError):
        cu = {}
    ds = [y for y in lay(json.loads(Path(a.ma).read_text()) if a.ma else moi_y()) if cu.get(str(y["id"]), {}).get("van") != loi_de.van_tay(y["cau"])]
    lo = [ds[i:i + a.lo] for i in range(0, len(ds), a.lo)]

    def lam(x):
        if HET.is_set():
            return {}
        d = goi(LUAT + "\n".join(f"[id {y['id']}] {y['cau'][:600]}" for y in x))
        return {str(y["id"]): {"van": loi_de.van_tay(y["cau"]), "ve": d[y["id"]]} for y in x
                if d.get(y["id"]) in ("nguoi", "nghe", "phu")}

    with ThreadPoolExecutor(a.song_song) as ex:
        for kq in ex.map(lam, lo):
            cu.update(kq)
            loi_de.TEP.write_text(
                '{"ghi_chu": "Nhãn câu sách cho phần Mười hai cung (ADR-0017). van là dấu vân của câu gốc.", "y": {\n'
                + ",\n".join(f'"{i}": {json.dumps(m)}' for i, m in sorted(cu.items(), key=lambda x: int(x[0]))) + "\n}}\n", encoding="utf-8")
    print(f"cần {len(ds)} câu, nay có nhãn {len(cu)}" + (" · DỪNG vì hết hạn mức, chạy lại sau" if HET.is_set() else ""))


if __name__ == "__main__":
    main()
