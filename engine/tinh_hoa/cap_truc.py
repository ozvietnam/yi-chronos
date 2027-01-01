"""Tổng hợp 4 Cặp Trục Đời Thường (`decisions/0053`, Vòng 2).

Biến 12 mảnh cung rời thành chân dung một con người thống nhất qua 4 cặp trục:
1. `menh_than_chu` — Khởi điểm vs nơi trưởng thành (Mệnh–Thân × Mệnh chủ–Thân chủ)
2. `tai_phuc` — Kiếm tiền vs độ an trong lòng (Tài Bạch ↔ Phúc Đức)
3. `menh_cong_su` — Nhịp làm riêng vs người đồng hành (Mệnh ↔ Nô Bộc / Cộng sự)
4. `quan_phu_the` — Đường nghề vs mái nhà (Quan Lộc ↔ Phu Thê)

Thuần tính toán, không gọi AI, không chứa dữ liệu cá nhân, tách sẵn `tang_1` (100% tiếng Việt đời thường)
và `tang_2` (nền cấu trúc sao–cung cho ngăn 'Vì sao?' mặc định đóng).
"""
from __future__ import annotations

from typing import Any

from engine.cross_paradigm._common import is_strict_int
from engine.hermes_guard import DISCLAIMER
from engine.tinh_hoa.hinh_tuong_hien_dai import (
    lay_hinh_tuong_cap_truc,
    lay_hinh_tuong_sao,
)

# Nét đời thường của 14 sao chính (KHÔNG dùng thuật ngữ Hán–Việt nghề ở Tầng 1)
_NET_SAO: dict[str, dict[str, str]] = {
    "Tử Vi": {"lam": "gánh vai dẫn đầu và giữ uy tín", "cang": "dễ tự ôm hết quyết định", "cach": "giao rõ việc và lắng nghe thêm ý kiến trái chiều"},
    "Thiên Cơ": {"lam": "xoay xở nhanh và tìm phương án mới", "cang": "đầu óc chạy liên tục khó tắt", "cach": "ghi ra giấy một phương án ưu tiên trước khi đổi hướng"},
    "Thái Dương": {"lam": "cho đi nhiệt tình và thích làm sáng rõ mọi việc", "cang": "dễ dốc sức cho người ngoài rồi về nhà cạn pin", "cach": "chừa sẵn khoảng nghỉ riêng mỗi tối"},
    "Vũ Khúc": {"lam": "làm gọn, rõ con số và giữ kỷ luật", "cang": "dễ cứng lời khi người bên cạnh làm chậm nhịp", "cach": "nói rõ mong đợi bằng câu ngắn nhưng dịu giọng"},
    "Thiên Đồng": {"lam": "giữ hòa khí và tìm cách sống dễ thở", "cang": "dễ chần chừ khi phải chọn việc khó", "cach": "bắt tay làm 15 phút đầu thay vì đợi đúng tâm trạng"},
    "Liêm Trinh": {"lam": "giữ nguyên tắc và nhạy với sự đúng–sai", "cang": "dễ giữ ấm ức lâu khi thấy thiếu minh bạch", "cach": "hỏi thẳng để làm rõ thay vì tự suy diễn trong đầu"},
    "Thiên Phủ": {"lam": "tích lũy chắc, che chở và giữ nền ổn định", "cang": "dễ ngại đổi mới dù cách cũ đã chật", "cach": "thử điều chỉnh nhỏ trên phần dư an toàn"},
    "Thái Âm": {"lam": "để ý kỹ, tinh tế và chăm chút hậu phương", "cang": "dễ giấu lo lắng trong lòng không nói ra", "cach": "chia sẻ sớm điều mình bận tâm trước khi dồn lại"},
    "Tham Lang": {"lam": "tò mò, đa năng và hút trải nghiệm mới", "cang": "dễ ôm nhiều hướng cùng lúc rồi tán sức", "cach": "chốt một việc làm tới nơi trước khi mở hướng khác"},
    "Cự Môn": {"lam": "soi kỹ kẽ hở và đặt câu hỏi sắc", "cang": "dễ nói thẳng quá mức hoặc nghi ngại sớm", "cach": "kiểm chứng lại dữ kiện thật trước khi kết luận"},
    "Thiên Tướng": {"lam": "giữ lời, công bằng và lo tròn vai hỗ trợ", "cang": "dễ ngại từ chối nên gánh thay việc của người khác", "cach": "hỏi rõ phần nào thật sự thuộc trách nhiệm của mình"},
    "Thiên Lương": {"lam": "bao bọc, nhắc nhở và hướng tới sự bền vững", "cang": "dễ hay lo xa và muốn sửa thay người thân", "cach": "giữ vai trò lắng nghe thay vì giải hết hộ họ"},
    "Thất Sát": {"lam": "đi thẳng vào việc khó và quyết nhanh", "cang": "dễ tự đẩy mình vào nhịp căng liên tục", "cach": "cài lịch nghỉ chủ động ngay sau mỗi đợt nước rút"},
    "Phá Quân": {"lam": "dám bỏ lối cũ để mở đường mới", "cang": "dễ muốn đập đi làm lại khi vừa mỏi", "cach": "giữ lại phần nền đang tốt trước khi đổi mới"},
}

# Nét đời thường của 7 sao Mệnh chủ & 7 sao Thân chủ
_NET_CHU: dict[str, str] = {
    "Tham Lang": "khát học hỏi và trải nghiệm thực tế",
    "Cự Môn": "hay tìm hiểu tận gốc mọi điều chưa rõ",
    "Lộc Tồn": "trọng sự vững vàng và giữ lấy nền tảng",
    "Văn Khúc": "nhạy cảm với câu chữ, cảm xúc và sự tinh tế",
    "Liêm Trinh": "đặt nặng ranh giới đúng–sai và lòng tự trọng",
    "Vũ Khúc": "ưa rõ ràng, thực tế và tự đứng bằng sức mình",
    "Phá Quân": "muốn tự thử đường riêng thay vì đi theo lối mòn",
    "Hỏa Tinh": "phản ứng nhanh, bùng năng lượng khi gặp thử thách",
    "Linh Tinh": "bền bỉ âm thầm nhưng dễ nóng ruột ngầm bên trong",
    "Thiên Cơ": "linh hoạt đổi cách làm khi hoàn cảnh thay đổi",
    "Thiên Lương": "mong giữ nếp lành và che chở người quanh mình",
    "Thiên Tướng": "muốn cân bằng công bằng và giữ uy tín lâu dài",
    "Thiên Đồng": "tìm lại nhịp nhẹ nhàng, dễ thở sau mỗi đợt căng",
    "Văn Xương": "chỉnh chu, thích hệ thống hóa điều mình hiểu",
}

_VAI_CUNG_THAN: dict[str, str] = {
    "Mệnh": "tự mình định hướng từ đầu tới cuối, ít bị hoàn cảnh kéo lệch",
    "Phúc Đức": "càng về sau càng coi trọng sự bình an và nếp nghĩ bên trong",
    "Quan Lộc": "càng trưởng thành càng dồn nhiều tâm sức vào công việc và vai trò xã hội",
    "Thiên Di": "lớn lên mạnh hơn khi bước ra ngoài, va chạm môi trường rộng",
    "Tài Bạch": "thực tế hơn qua thời gian, quan tâm nhiều tới cách tự chủ tiền bạc",
    "Phu Thê": "dần đặt nặng sự đồng hành và chất lượng đời sống gia đình",
}

_MAC_DINH_NET = {
    "lam": "thích ứng linh hoạt theo từng hoàn cảnh",
    "cang": "dễ phân tán khi thiếu điểm ưu tiên rõ",
    "cach": "chọn một việc thiết thực nhất để làm gọn hôm nay",
}

_REQUIRED_PALACES = ("Mệnh", "Tài Bạch", "Phúc Đức", "Nô Bộc", "Quan Lộc", "Phu Thê")

_TRUC_META: tuple[tuple[str, str, str, str, str, str], ...] = (
    (
        "menh_than_chu",
        "Người khởi đầu và người về sau",
        "Mệnh",
        "Thân",
        "Cách bạn bước vào đời và điều bạn dần dồn sức tới khi trưởng thành",
        "Trước khi chốt thay đổi lớn, dừng một nhịp thở và tự hỏi: mình đang hành động vì thói quen cũ hay vì điều mình thật sự coi trọng lâu dài?",
    ),
    (
        "tai_phuc",
        "Kiếm tiền và độ yên trong lòng",
        "Tài Bạch",
        "Phúc Đức",
        "Mối liên hệ giữa cách bạn tạo ra, giữ tiền và cảm giác an tâm thật bên trong",
        "Mỗi khi bận tâm chuyện tiền bạc, thử dừng ba giây và hỏi: mình đang thiếu con số thật hay đang thiếu cảm giác yên tâm?",
    ),
    (
        "menh_cong_su",
        "Nhịp làm riêng và người cùng đi",
        "Mệnh",
        "Nô Bộc",
        "Sự khớp nhịp giữa cách bạn tự làm việc và kiểu đồng đội, bạn bè đứng bên cạnh",
        "Trước khi nhận làm chung hoặc trách người hợp tác, hỏi nhẹ: mình đã nói rõ kỳ vọng và phần việc của từng bên chưa?",
    ),
    (
        "quan_phu_the",
        "Đường nghề và mái nhà",
        "Quan Lộc",
        "Phu Thê",
        "Cách nhịp công việc và trách nhiệm bên ngoài tác động qua lại tới người đồng hành",
        "Cuối ngày làm việc căng, dành năm phút bỏ điện thoại xuống và hỏi người bên cạnh hôm nay họ thấy thế nào.",
    ),
)


def _require_branch_idx(val: Any, label: str) -> int:
    if not is_strict_int(val) or not (0 <= val <= 11):
        raise ValueError(f"{label} phải là số nguyên 0..11, nhận {val!r}")
    return val


def _palaces_map(la_so: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw = la_so.get("palaces")
    if not isinstance(raw, list) or not raw:
        raise ValueError("la_so thiếu danh sách palaces hợp lệ")
    out: dict[str, dict[str, Any]] = {}
    for p in raw:
        if not isinstance(p, dict) or not isinstance(p.get("name"), str) or not p["name"]:
            raise ValueError(f"mục palace không hợp lệ: {p!r}")
        idx = _require_branch_idx(p.get("branch_index"), f"palace[{p['name']}].branch_index")
        out[p["name"]] = {**p, "branch_index": idx}
    missing = [name for name in _REQUIRED_PALACES if name not in out]
    if missing:
        raise ValueError(f"la_so thiếu cung bắt buộc: {', '.join(missing)}")
    return out


def _stars_at(star_map: dict[str, int], idx: int) -> list[str]:
    return sorted(s for s, pos in star_map.items() if pos == idx)


def _resolve_palace_stars(chinh_tinh: dict[str, int], idx: int) -> tuple[list[str], bool]:
    own = _stars_at(chinh_tinh, idx)
    if own:
        return own, False
    opp = _stars_at(chinh_tinh, (idx + 6) % 12)
    return opp, True


def _hoa_at_palace(
    tu_hoa: dict[str, str],
    chinh_stars: list[str],
    borrowed: bool,
    aux_stars: list[str],
) -> tuple[list[str], list[str]]:
    """Trả `(hoa_chinh_hoac_phu_tai_cho, hoa_theo_sao_muon)` theo thứ tự dict `tu_hoa`."""
    own_set = set(aux_stars) if borrowed else (set(chinh_stars) | set(aux_stars))
    borrowed_set = set(chinh_stars) if borrowed else set()
    own_hoa = [hoa for hoa, star in tu_hoa.items() if star in own_set]
    bor_hoa = [hoa for hoa, star in tu_hoa.items() if star in borrowed_set]
    return own_hoa, bor_hoa


def _format_hoa(ds: list[str]) -> str:
    return ", ".join(f"Hóa {h}" for h in ds)


def _blend_net(stars: list[str]) -> dict[str, str]:
    if not stars:
        return _MAC_DINH_NET
    n0 = _NET_SAO.get(stars[0], _MAC_DINH_NET)
    if len(stars) == 1:
        return n0
    n1 = _NET_SAO.get(stars[1], _MAC_DINH_NET)
    return {
        "lam": f"{n0['lam']}, đồng thời {n1['lam']}",
        "cang": f"{n0['cang']} và {n1['cang']}",
        "cach": f"{n0['cach']}",
    }


def _ghep_ten_sao(stars: list[str], borrowed: bool) -> str:
    if not stars:
        return "nhịp mở linh hoạt"
    raw = " và ".join(stars)
    return f"{raw} (mượn từ phía đối diện)" if borrowed else raw


def _mo_ta_cap(
    truc_id: str,
    s1: list[str],
    s2: list[str],
    hoa1_all: list[str],
    hoa2_all: list[str],
    la_so: dict[str, Any],
    than_palace_name: str,
) -> tuple[str, str, str]:
    n1 = _blend_net(s1)
    n2 = _blend_net(s2)
    co_ky = ("Kỵ" in hoa1_all) or ("Kỵ" in hoa2_all)
    co_loc = ("Lộc" in hoa1_all) or ("Lộc" in hoa2_all)

    if truc_id == "menh_than_chu":
        mc = str(la_so.get("menh_chu") or "")
        tc = str(la_so.get("than_chu") or "")
        mc_txt = _NET_CHU.get(mc, "tìm hướng đi phù hợp với bản thân")
        tc_txt = _NET_CHU.get(tc, "giữ sự cân bằng khi trưởng thành")
        if than_palace_name == "Mệnh":
            dong_chay = "Từ lúc bắt đầu đến khi trưởng thành, cả hai nhịp đều xoay quanh việc tự mình định hướng, ít bị hoàn cảnh kéo lệch."
        else:
            than_txt = _VAI_CUNG_THAN.get(than_palace_name, "dần ưu tiên sự ổn định và rõ ràng hơn qua trải nghiệm")
            dong_chay = f"Khi bắt đầu việc mới, bạn có xu hướng {n1['lam']}; càng đi lâu, trục sống chuyển sang hướng {than_txt}."
        tom_tat = (
            f"{dong_chay} Nền gốc thầm lặng bên trong là {mc_txt}, còn điều kéo bạn giữ nhịp dài hạn là {tc_txt}."
        )
        diem_cang = f"Điểm dễ mỏi nằm ở chỗ {n1['cang']}." + (
            " Khi thêm áp lực cảm xúc ở mảng này, bạn dễ tự nghi ngờ quyết định mình vừa chốt." if co_ky else ""
        )
        return tom_tat, diem_cang, f"Hôm nay {n1['cach']}."

    if truc_id == "tai_phuc":
        tom_tat = (
            f"Cách kiếm và giữ tiền nghiêng về hướng {n1['lam']}, còn cách lòng bạn tìm sự nghỉ ngơi lại thiên về {n2['lam']}. "
            "Hai mảng này kéo nhau trực tiếp: lúc đầu óc yên thì chi tiêu và tính toán gọn hơn; lúc lo ngầm thì dễ tiêu vội hoặc giữ chặt quá mức."
        )
        diem_cang = f"Chỗ cần để ý là lúc kiếm tiền {n1['cang']}, còn khi nghỉ lại {n2['cang']}."
        if co_ky:
            diem_cang += " Đây là cặp nhạy cảm — càng sốt ruột chuyện kết quả càng dễ mất ngủ hoặc quyết vội."
        elif co_loc:
            diem_cang += " Có điểm thuận về nguồn lực, nhưng nhớ trích sẵn phần nghỉ để khỏi đổi sức lấy con số."
        return tom_tat, diem_cang, f"Hôm nay {n2['cach']}."

    if truc_id == "menh_cong_su":
        tom_tat = (
            f"Bạn tự làm việc theo kiểu {n1['lam']}, trong khi người đồng hành quanh bạn hay mang nét {n2['lam']}. "
            "Nhận ra sự khác nhịp này giúp bạn không ép cộng sự phải giống hệt cách mình nghĩ."
        )
        diem_cang = f"Va chạm thường nảy ra khi bạn {n1['cang']} còn phía bên kia {n2['cang']}."
        if co_ky:
            diem_cang += " Dễ phát sinh hiểu lầm im lặng nếu không viết rõ thỏa thuận và đầu việc từ đầu."
        return tom_tat, diem_cang, "Hôm nay thống nhất rõ một đầu việc và mốc thời gian với người đang phối hợp cùng bạn."

    tom_tat = (
        f"Trong công việc bạn dễ {n1['lam']}, còn ở chuyện gắn bó lứa đôi lại cần kiểu {n2['lam']}. "
        "Mang nguyên tốc độ xử lý công việc về bàn ăn tối dễ khiến người bên cạnh thấy mệt mà không rõ lý do."
    )
    diem_cang = f"Chỗ dễ lệch nhịp là ngoài việc {n1['cang']}, còn về nhà {n2['cang']}."
    if co_ky:
        diem_cang += " Lúc công việc căng, ưu tiên giữ câu chữ dịu lại thay vì tranh thắng thua chuyện nhỏ."
    return tom_tat, diem_cang, f"Hôm nay {n2['cach']}."


def tong_hop_cap_truc(la_so: dict[str, Any]) -> dict[str, Any]:
    """Trả chân dung thống nhất và 4 cặp trục đời thường từ `cast_la_so` dict."""
    if not isinstance(la_so, dict):
        raise ValueError("la_so phải là dict")
    chinh_tinh_raw = la_so.get("chinh_tinh")
    if not isinstance(chinh_tinh_raw, dict):
        raise ValueError("la_so.chinh_tinh phải là dict")
    chinh_tinh = {
        str(k): _require_branch_idx(v, f"chinh_tinh[{k}]")
        for k, v in chinh_tinh_raw.items()
    }
    phu_tinh_raw = la_so.get("phu_tinh")
    if phu_tinh_raw is None:
        phu_tinh: dict[str, int] = {}
    elif isinstance(phu_tinh_raw, dict):
        phu_tinh = {
            str(k): _require_branch_idx(v, f"phu_tinh[{k}]")
            for k, v in phu_tinh_raw.items()
        }
    else:
        raise ValueError("la_so.phu_tinh phải là dict")
    tu_hoa_raw = la_so.get("tu_hoa")
    if tu_hoa_raw is None:
        tu_hoa: dict[str, str] = {}
    elif isinstance(tu_hoa_raw, dict):
        tu_hoa = {str(k): str(v) for k, v in tu_hoa_raw.items()}
    else:
        raise ValueError("la_so.tu_hoa phải là dict")

    palaces = _palaces_map(la_so)
    menh_idx = _require_branch_idx(la_so.get("menh_index"), "menh_index")
    than_idx = _require_branch_idx(la_so.get("than_index"), "than_index")
    than_palace_name = next(
        (name for name, p in palaces.items() if p["branch_index"] == than_idx),
        None,
    )
    if than_palace_name is None:
        raise ValueError(f"than_index={than_idx} không khớp cung nào trong la_so.palaces")

    cap_truc: list[dict[str, Any]] = []
    for truc_id, ten_dt, p1_name, p2_key, mo_ta_truc, khe in _TRUC_META:
        p2_name = than_palace_name if p2_key == "Thân" else p2_key
        idx1 = palaces[p1_name]["branch_index"]
        idx2 = palaces[p2_name]["branch_index"]
        s1, b1 = _resolve_palace_stars(chinh_tinh, idx1)
        s2, b2 = _resolve_palace_stars(chinh_tinh, idx2)
        aux1 = _stars_at(phu_tinh, idx1)
        aux2 = _stars_at(phu_tinh, idx2)
        h1_own, h1_bor = _hoa_at_palace(tu_hoa, s1, b1, aux1)
        h2_own, h2_bor = _hoa_at_palace(tu_hoa, s2, b2, aux2)
        hoa1_all = list(dict.fromkeys([*h1_own, *h1_bor]))
        hoa2_all = list(dict.fromkeys([*h2_own, *h2_bor]))

        tom_tat, diem_cang, viec = _mo_ta_cap(
            truc_id, s1, s2, hoa1_all, hoa2_all, la_so, than_palace_name
        )

        ghi_chu_hoa: list[str] = []
        if h1_own:
            ghi_chu_hoa.append(f"{p1_name} có {_format_hoa(h1_own)}")
        if h1_bor:
            ghi_chu_hoa.append(f"{p1_name} nhận {_format_hoa(h1_bor)} đi theo sao mượn từ phía đối diện")
        if p2_name != p1_name:
            if h2_own:
                ghi_chu_hoa.append(f"{p2_name} có {_format_hoa(h2_own)}")
            if h2_bor:
                ghi_chu_hoa.append(f"{p2_name} nhận {_format_hoa(h2_bor)} đi theo sao mượn từ phía đối diện")

        if truc_id == "menh_than_chu":
            if than_palace_name == "Mệnh":
                vi_sao = (
                    f"Mệnh và Thân đồng cung ({_ghep_ten_sao(s1, b1)}); "
                    f"Mệnh chủ: {la_so.get('menh_chu') or 'chưa rõ'}, Thân chủ: {la_so.get('than_chu') or 'chưa rõ'}."
                )
            else:
                vi_sao = (
                    f"Mệnh ({_ghep_ten_sao(s1, b1)}) nối Thân cư {than_palace_name} ({_ghep_ten_sao(s2, b2)}); "
                    f"Mệnh chủ: {la_so.get('menh_chu') or 'chưa rõ'}, Thân chủ: {la_so.get('than_chu') or 'chưa rõ'}."
                )
        else:
            vi_sao = f"{p1_name}: {_ghep_ten_sao(s1, b1)} ↔ {p2_name}: {_ghep_ten_sao(s2, b2)}."
        if ghi_chu_hoa:
            vi_sao += f" Điểm nhấn: {'; '.join(ghi_chu_hoa)}."

        cap_truc.append({
            "id": truc_id,
            "ten_doi_thuong": ten_dt,
            "mo_ta_ngan": mo_ta_truc,
            "tang_1": {
                "hinh_tuong": lay_hinh_tuong_cap_truc(truc_id),
                "hinh_tuong_sao_dau": lay_hinh_tuong_sao(s1[0]) if s1 else None,
                "tom_tat": tom_tat,
                "diem_cang": diem_cang,
                "mot_viec_hom_nay": viec,
                "khe_tinh_thuc": khe,
            },
            "tang_2": {
                "cung_1": p1_name,
                "cung_2": p2_name,
                "sao_1": s1,
                "sao_2": s2,
                "muon_sao_1": b1,
                "muon_sao_2": b2,
                "hoa_1": hoa1_all,
                "hoa_2": hoa2_all,
                "hoa_muon_1": h1_bor,
                "hoa_muon_2": h2_bor,
                "vi_sao": vi_sao,
            },
        })

    menh_s, _ = _resolve_palace_stars(chinh_tinh, menh_idx)
    net_menh = _blend_net(menh_s)
    mc_txt = _NET_CHU.get(str(la_so.get("menh_chu") or ""), "giữ hướng đi riêng")
    than_txt = _VAI_CUNG_THAN.get(than_palace_name, "dần ưu tiên sự ổn định và rõ ràng hơn")
    chan_dung = (
        f"Nhìn xuyên suốt cả lá, nổi bật lên một người quen {net_menh['lam']}, bên trong lại bền bỉ {mc_txt}, "
        f"và qua thời gian {than_txt}. "
        "Khi biết tách rõ nhịp kiếm tiền với sự yên trong lòng, đồng thời đổi tông từ công việc sang mái nhà đúng lúc, mọi mảng đời sống dễ khớp lại thành một dòng nhẹ nhàng hơn."
    )
    return {
        "status": "ok",
        "disclaimer": DISCLAIMER,
        "hinh_tuong_chu_dao": lay_hinh_tuong_sao(menh_s[0]) if menh_s else None,
        "chan_dung_thong_nhat": chan_dung,
        "cap_truc": cap_truc,
    }
