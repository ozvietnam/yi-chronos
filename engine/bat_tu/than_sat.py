"""Thần sát của lá Tứ Trụ — mỗi sao một dòng trong sổ, có số trang sách.

Nguồn duy nhất: Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ» (thư viện:
`du-doan-theo-tu-tru-thieu-vi-hoa`), chương "Bàn về cát thần" tr. 294–311, chương "Bàn về
hung sát" tr. 312–326, đối chiếu với phần Nhập môn tr. 136–145 của chính cuốn ấy.

Ba luật của tệp này:

1. Sao nào cũng phải có dòng trong `SO_LUAT`: trang sách, cách tra (lấy trụ nào làm chủ, tra
   sang đâu), và lời sách về ý nghĩa, chép nguyên trong ngoặc «…».
2. Sao không tìm được phép tra trong các sách Tứ Trụ của thư viện thì KHÔNG hiện, và ghi lý do
   ở `SAO_DA_GO` (không nguồn thì im).
3. Chỗ sách in sai mà phân xử được bằng chính phép của sách thì ghi ở `in_sai`.

Lời dẫn của sách cho cả chương (tr. 294): thần sát «là tiêu chí thể hiện một mặt sự việc nào
đó… nhưng nó không phải là cái quyết định vận mệnh hay thay cho vận mệnh».
"""

from __future__ import annotations

import unicodedata
from dataclasses import dataclass

from .constants import EARTHLY_BRANCHES, HEAVENLY_STEMS, STEM_ELEMENT, STEM_POLARITY

SACH = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»"

LOI_DAN_THAN_SAT = (
    "Sách dặn (tr. 294): thần sát «là tiêu chí thể hiện một mặt sự việc nào đó trong thông tin "
    "của con người… nhưng nó không phải là cái quyết định vận mệnh hay thay cho vận mệnh». "
    "Về hung sát (tr. 312): «Hung sát không phải toàn là xấu»."
)

CAC_TRU = ("year", "month", "day", "hour")
TEN_TRU = {"year": "năm", "month": "tháng", "day": "ngày", "hour": "giờ"}

# ─── Sổ luật ────────────────────────────────────────────────────────────────


@dataclass(frozen=True)
class Luat:
    ten: str            # tên hiện cho khách
    the: str            # "lành" | "dữ" | "trung tính"
    trang: str          # số trang trong sách
    cach_tra: str       # lấy gì làm chủ, tra sang đâu
    loi_sach: str       # lời sách về ý nghĩa, chép nguyên trong «…»
    nhan: str           # nhãn ngắn
    in_sai: str = ""    # chỗ sách in sai đã phân xử, nếu có

    @property
    def nguon(self) -> str:
        return f"{SACH}, tr. {self.trang}"


SO_LUAT: dict[str, Luat] = {
    # ── Cát thần (chương 9) ──
    "thien_at": Luat(
        "Thiên Ất Quý Nhân", "lành", "294–296",
        "Lấy can năm rồi can ngày tra bốn chi của Tứ trụ. Quý nhân theo can năm «to hơn», theo "
        "can ngày «nhỏ hơn». Bảng theo «Uyên hải tử bình», là bảng soạn giả dùng.",
        "«Trong Tứ trụ có quý nhân gặp việc có người giúp, gặp tai ách có người giải cứu, là sao "
        "gặp hung hoá thành cát.» Sách cũng ghi: «kị nhất là gặp hình xung khắc hại hoặc đất "
        "không, vong, tử, tuyệt».",
        "Quý nhân",
    ),
    "thai_cuc": Luat(
        "Thái Cực Quý Nhân", "lành", "296–297",
        "Tra như Thiên Ất: lấy can năm, can ngày tra bốn chi.",
        "«Mệnh người gặp được thái cực quý nhân là chủ về thông minh hiếu học»; người gặp nó "
        "«làm việc chuyên chú, có đầu có đuôi».",
        "Thái Cực",
    ),
    "thien_duc": Luat(
        "Thiên Đức Quý Nhân", "lành", "297–298",
        "Lấy tháng sinh làm chủ, xem can chi của năm tháng ngày giờ: tháng giêng thấy Đinh, tháng "
        "hai thấy Thân, tháng ba thấy Nhâm, tháng tư thấy Tân, tháng năm thấy Hợi, tháng sáu thấy "
        "Giáp, tháng bảy thấy Quý, tháng tám thấy Dần, tháng chín thấy Bính, tháng mười thấy Ất, "
        "tháng mười một thấy Tỵ, tháng chạp thấy Canh.",
        "«Được một đức phù hộ thì mọi điều xấu được giải thoát.» Sách cũng ghi: «sợ nhất tự gặp "
        "xung khắc, bị xung khắc tất nhiên vô lực».",
        "Thiên Đức",
    ),
    "nguyet_duc": Luat(
        "Nguyệt Đức Quý Nhân", "lành", "298",
        "Lấy tháng sinh làm chủ, xem can của năm tháng ngày giờ: tháng Dần Ngọ Tuất thấy Bính, "
        "Thân Tý Thìn thấy Nhâm, Hợi Mão Mùi thấy Giáp, Tỵ Dậu Sửu thấy Canh.",
        "«Trong hai đức, thiên đức làm đầu, nguyệt đức thứ hai.» «Được một đức phù hộ thì mọi "
        "điều xấu được giải thoát.»",
        "Nguyệt Đức",
        in_sai="Tr. 298 in «sinh tháng hợi mão mùi thấy thân»; đây là bảng tra CAN (bính, nhâm, "
               "canh), nên chữ đúng là giáp.",
    ),
    "tam_ky": Luat(
        "Tam Kỳ Quý Nhân", "lành", "299–300",
        "Ba can đứng liền theo thứ tự năm–tháng–ngày hoặc tháng–ngày–giờ: Giáp Mậu Canh (trên "
        "trời), Ất Bính Đinh (dưới đất), Nhâm Quý Tân (trong người).",
        "«Phàm mệnh gặp tam kỳ, tinh thần người đó khác thường, hoài bão to lớn». Sách cũng ghi: "
        "«Tam kì phải được phối hợp với mệnh cục và có các quý nhân khác phù trợ».",
        "Tam Kỳ",
    ),
    "phuc_tinh": Luat(
        "Phúc Tinh Quý Nhân", "lành", "300",
        "Lấy can năm hoặc can ngày làm chủ: Giáp, Bính gặp Dần hoặc Tý; Ất, Quý gặp Mão hay Sửu; "
        "Mậu gặp Thân; Kỷ gặp Mùi; Đinh gặp Hợi; Canh gặp Ngọ; Tân gặp Tỵ; Nhâm gặp Thìn.",
        "«Sao này phần nhiều chỉ về bình an, có phúc chứ không chỉ sự giàu sang.»",
        "Phúc Tinh",
    ),
    "van_xuong": Luat(
        "Văn Xương", "lành", "300–301",
        "Lấy can năm, can ngày làm chủ, tra các chi: Giáp Tỵ, Ất Ngọ, Bính Mậu Thân, Đinh Kỷ Dậu, "
        "Canh Hợi, Tân Tý, Nhâm Dần, Quý Mão.",
        "«Văn xương nhập mệnh chủ về thông minh hơn người, gặp hung hóa cát»; «lợi về đường học "
        "hành thi cử».",
        "Văn Xương",
    ),
    "khoi_cuong": Luat(
        "Khôi Cương", "trung tính", "301",
        "Trụ ngày là một trong bốn ngày: Nhâm Thìn, Canh Tuất, Canh Thìn, Mậu Tuất.",
        "«Khôi canh quý nhân chỉ về người có tính cách thông tuệ, ưa sát phạt.» Sách cũng ghi: "
        "«tuy có tài lãnh đạo, tiếng vang sức mạnh, thích quyền bính, hiếu thắng, nhưng việc hôn "
        "nhân thường trắc trở».",
        "Khôi Cương",
    ),
    "quoc_an": Luat(
        "Quốc Ấn", "lành", "302",
        "Lấy can năm hoặc can ngày: Giáp thấy Tuất, Ất Hợi, Bính Sửu, Đinh Dần, Mậu Sửu, Kỷ Dần, "
        "Canh Thìn, Tân Tỵ, Nhâm Mùi, Quý Thân (ngôi thứ chín tính từ lộc).",
        "«Người Tứ trụ có quốc ấn, chủ về thành thực đáng tin, nghiêm túc thanh liêm».",
        "Quốc Ấn",
    ),
    "hoc_duong": Luat(
        "Học Đường", "lành", "302–303",
        "Lấy can năm và can ngày làm chủ, theo hành của can ấy: kim thấy Tỵ, mộc thấy Hợi, thủy "
        "thấy Thân, thổ thấy Thân, hỏa thấy Dần. Trụ ấy đúng là Tân Tỵ, Kỷ Hợi, Giáp Thân, Mậu "
        "Thân, Bính Dần thì gọi là «chính ngôi».",
        "Học đường «chỉ về những việc công danh, học nghiệp». Sách cũng ghi: «Nên được sinh vượng "
        "không nên bị khắc, hại, xung, phá.»",
        "Học Đường",
    ),
    "tu_quan": Luat(
        "Từ Quán", "lành", "302–303",
        "Lấy can năm và can ngày làm chủ, trong Tứ trụ có đúng trụ: Giáp thấy Canh Dần, Bính thấy "
        "Ất Tỵ, Đinh thấy Mậu Ngọ, Mậu thấy Đinh Tỵ, Kỷ thấy Canh Ngọ, Canh thấy Nhâm Thân, Tân "
        "thấy Quý Dậu, Nhâm thấy Quý Hợi, Quý thấy Nhâm Tuất.",
        "«Là những người học vấn tinh thông, văn chương giỏi.»",
        "Từ Quán",
        in_sai="Tr. 302 in «ất thấy tân hợi», lệch với phép của chính trang ấy (từ quán nằm ở "
               "chỗ lâm quan, Ất lâm quan ở Mão). Chưa phân xử được bằng sách nên can Ất để trống.",
    ),
    "duc_quy_nhan": Luat(
        "Đức Quý Nhân", "lành", "303",
        "Lấy tháng sinh làm chủ, xem thiên can trong Tứ trụ: tháng Dần Ngọ Tuất thấy Bính, Đinh; "
        "Thân Tý Thìn thấy Nhâm, Quý, Mậu, Kỷ; Tỵ Dậu Sửu thấy Canh, Tân; Hợi Mão Mùi thấy Giáp, Ất.",
        "«Đức quý nhân là thần giải hung âm dương»; có đức, tú mà «không bị xung, phá, khắc áp "
        "thì tính thông minh, ôn hòa trung hậu».",
        "Đức",
        in_sai="Tr. 303 in «sinh tháng tân mão mùi»; theo ba dòng trên (ba nhóm tam hợp) thì là "
               "hợi mão mùi.",
    ),
    "tu_quy_nhan": Luat(
        "Tú Quý Nhân", "lành", "303",
        "Lấy tháng sinh làm chủ, xem thiên can trong Tứ trụ: tháng Dần Ngọ Tuất thấy Mậu, Quý; "
        "Thân Tý Thìn thấy Bính, Tân, Giáp, Kỷ; Tỵ Dậu Sửu thấy Ất, Canh; Hợi Mão Mùi thấy Đinh, Nhâm.",
        "«tú quý nhân là khí thanh tú của trời đất»; có đức, tú mà «không bị xung, phá, khắc áp "
        "thì tính thông minh, ôn hòa trung hậu».",
        "Tú",
    ),
    "dich_ma": Luat(
        "Dịch Mã", "trung tính", "303–304",
        "Lấy chi năm hoặc chi ngày làm chủ, tra các chi còn lại: Thân Tý Thìn mã ở Dần, Dần Ngọ "
        "Tuất mã ở Thân, Tỵ Dậu Sửu mã ở Hợi, Hợi Mão Mùi mã ở Tỵ. (Bản dịch gọi là «trạch mã».)",
        "«Mã là động, là tượng bôn ba.» «Người Tứ trụ gặp trạch mã là người hiếu động, đi khắp "
        "bốn phương».",
        "Dịch Mã",
    ),
    "hoa_cai": Luat(
        "Hoa Cái", "trung tính", "304–305",
        "Lấy chi năm và chi ngày làm chủ, tra các chi còn lại: Dần Ngọ Tuất thấy Tuất, Hợi Mão "
        "Mùi thấy Mùi, Thân Tý Thìn thấy Thìn, Tỵ Dậu Sửu thấy Sửu.",
        "«Người trong mệnh có sao hoa cái, thường thông minh chăm học, thanh tĩnh, ít ham muốn, "
        "nhưng khó tránh khỏi cô đơn.» «Hoa cái còn là sao nghệ thuật.»",
        "Hoa Cái",
    ),
    "tuong_tinh": Luat(
        "Tướng Tinh", "lành", "305–306",
        "Lấy chi năm hoặc chi ngày để tra các chi còn lại: Dần Ngọ Tuất thấy Ngọ, Tỵ Dậu Sửu thấy "
        "Dậu, Thân Tý Thìn thấy Tý, Hợi Mão Mùi thấy Mão.",
        "«Tướng tinh là ngôi sao quyền lực, có tài tổ chức lãnh đạo, chỉ huy, có uy trong quần "
        "chúng.» Sách cũng ghi: «nếu bị tử tuyệt xung phá thì bất lợi».",
        "Tướng Tinh",
        in_sai="Tr. 305 in «tân mão mùi thấy mão»; là hợi mão mùi.",
    ),
    "kim_du": Luat(
        "Kim Dư", "lành", "306",
        "Lấy can ngày làm chủ, hai ngôi sau lộc: Giáp Thìn, Ất Tỵ, Bính Mậu Mùi, Đinh Kỷ Thân, "
        "Canh Tuất, Tân Hợi, Nhâm Sửu, Quý Dần.",
        "«Kim dư là cát tinh, là xe hoa lệ»; chủ về «tính cách uyển chuyển ôn hòa».",
        "Kim Dư",
    ),
    "kim_than": Luat(
        "Kim Thần", "trung tính", "307",
        "Trụ ngày hoặc trụ giờ là Ất Sửu, Kỷ Tỵ, Quý Dậu.",
        "«thông minh hiếu học, có tài, nhưng tính gấp, mạnh mẽ, khăng khăng làm một mình». Sách "
        "ghi kim thần cần hỏa: «Kim thần gặp hỏa, uy trấn biên cương».",
        "Kim Thần",
    ),
    "thien_y": Luat(
        "Thiên Y", "trung tính", "307–308",
        "Lấy chi tháng tra các chi khác: chi đứng ngay sau chi tháng (tháng Dần thấy Sửu, tháng "
        "Mão thấy Dần… tháng Sửu thấy Tý).",
        "«Thiên y là thần tinh chủ về bệnh tật.» «Nếu sinh vượng và còn có quý nhân phù trợ thì "
        "không những thân thể khỏe mạnh còn rất phù hợp với công việc nghiên cứu y học».",
        "Thiên Y",
        in_sai="Tr. 307 in «sinh tháng ba thấy mùi»; phần Nhập môn tr. 142 ghi rõ «chi tháng thìn "
               "còn gặp mão» và «thiên y là chi sau chi tháng», nên là Mão.",
    ),
    "loc_than": Luat(
        "Lộc Thần", "lành", "308–309",
        "Lấy can ngày làm chủ, tra chi của Tứ trụ: Giáp lộc ở Dần, Ất ở Mão, Bính Mậu ở Tỵ, Đinh "
        "Kỷ ở Ngọ, Canh ở Thân, Tân ở Dậu, Nhâm ở Hợi, Quý ở Tý. Ở chi năm gọi tuế lộc, chi tháng "
        "gọi kiến lộc, chi ngày gọi chuyên lộc, chi giờ gọi quy lộc.",
        "«Lộc là nguồn dưỡng mệnh.» Sách cũng ghi: «Lộc sợ nhất là nhập không vong hoặc bị xung».",
        "Lộc",
    ),
    "cung_loc": Luat(
        "Củng Lộc", "lành", "310",
        "Năm cặp ngày–giờ cùng can, kẹp chi lộc ở giữa: ngày Quý Hợi giờ Quý Sửu, ngày Quý Sửu "
        "giờ Quý Hợi (củng Tý); ngày Đinh Tỵ giờ Đinh Mùi, ngày Kỷ Mùi giờ Kỷ Tỵ (củng Ngọ); ngày "
        "Mậu Thìn giờ Mậu Ngọ (củng Tỵ).",
        "«Củng lộc là củng quý, điền đầy thì xấu.»",
        "Củng Lộc",
    ),
    "thien_xa": Luat(
        "Thiên Xá", "lành", "311",
        "Lấy trụ ngày: sinh tháng Dần Mão Thìn ngày Mậu Dần; tháng Tỵ Ngọ Mùi ngày Giáp Ngọ; tháng "
        "Thân Dậu Tuất ngày Mậu Thân; tháng Hợi Tý Sửu ngày Giáp Tý.",
        "«Thiên xá là ngôi sao gặp hung hóa cát, sao giải tai họa.»",
        "Thiên Xá",
    ),
    # ── Hung sát (chương 10) ──
    "thien_la": Luat(
        "Thiên La", "dữ", "313–314",
        "Lấy chi năm hay chi ngày làm chủ, tra các chi khác: Tuất gặp Hợi, Hợi gặp Tuất.",
        "Người có thiên la địa võng «trong cuộc sống cần cẩn thận, tôn trọng pháp luật». Sách "
        "cũng ghi có khi không gặp tai vạ: «đó là những người trong Tứ trụ có giải cứu hoặc có "
        "thiên đức, nguyệt đức».",
        "Thiên La",
        in_sai="Tr. 313 in «Thìn gặp tị, tị gặp thìn là thiên la»; cùng trang giải «tuất hợi là "
               "thiên la, thìn tị là địa võng» và tr. 145 chép lại như thế, nên thìn–tỵ là địa võng.",
    ),
    "dia_vong": Luat(
        "Địa Võng", "dữ", "313–314",
        "Lấy chi năm hay chi ngày làm chủ, tra các chi khác: Thìn gặp Tỵ, Tỵ gặp Thìn.",
        "Người có thiên la địa võng «trong cuộc sống cần cẩn thận, tôn trọng pháp luật». Sách "
        "cũng ghi có khi không gặp tai vạ: «đó là những người trong Tứ trụ có giải cứu hoặc có "
        "thiên đức, nguyệt đức».",
        "Địa Võng",
    ),
    "kinh_duong": Luat(
        "Kình Dương", "dữ", "315–316",
        "Lấy can ngày làm chủ, tra chi của Tứ trụ (chỗ đế vượng của can ngày): Giáp ở Mão, Ất ở "
        "Dần, Bính Mậu ở Ngọ, Đinh Kỷ ở Tỵ, Canh ở Dậu, Tân ở Thân, Nhâm ở Tý, Quý ở Hợi.",
        "«Thân nhược gặp kình dương có thể giúp thân, thân mạnh gặp kình dương thì cái xấu càng "
        "tăng.» Sách khuyên: «người kị kình dương nên làm việc thiện, kiềm chế mình, tôn trọng "
        "pháp luật».",
        "Kình Dương",
    ),
    "kiep_sat": Luat(
        "Kiếp Sát", "dữ", "317",
        "Lấy chi năm hoặc chi ngày làm chủ: Thân Tý Thìn thấy Tỵ, Dần Ngọ Tuất thấy Hợi, Tỵ Dậu "
        "Sửu thấy Dần, Hợi Mão Mùi thấy Thân.",
        "«Kiếp có nghĩa là đoạt, bị cướp đoạt từ ngoài gọi là kiếp.» Sách cũng ghi: «Nếu là cát "
        "tinh hoặc hỉ thần, dụng thần thì là người hiếu học, cầu tiến bộ».",
        "Kiếp Sát",
    ),
    "tai_sat": Luat(
        "Tai Sát", "dữ", "317–318",
        "Lấy chi năm làm chủ: Dần Ngọ Tuất thấy Tý, Thân Tý Thìn thấy Ngọ, Hợi Mão Mùi thấy Dậu, "
        "Tỵ Dậu Sửu thấy Mão (chi xung với tướng tinh). Sách ghi tai sát «còn có tên là bạch hổ».",
        "«Tai sát sợ khắc, nếu gặp sinh lại tốt.» «nếu có thần phúc cứu trợ, phần nhiều có quyền "
        "lực».",
        "Tai Sát",
        in_sai="Tr. 317 in «tí dậu sửu thấy mão»; là tỵ dậu sửu.",
    ),
    "cau": Luat(
        "Cấu", "dữ", "318",
        "Lấy chi năm làm chủ. Nam sinh năm dương, nữ sinh năm âm: ngôi thứ ba sau chi năm là cấu, "
        "ngôi thứ ba trước là giảo. Nam âm, nữ dương thì ngược lại. (Ví dụ sách: nam năm Canh Ngọ, "
        "Dậu là cấu, Mão là giảo.)",
        "«Cấu nghĩa là liên luỵ, giảo nghĩa là trói buộc». Mệnh gặp hai sát ấy «nhiều cơ mưu».",
        "Cấu",
    ),
    "giao": Luat(
        "Giảo", "dữ", "318",
        "Xem dòng Cấu: cùng một phép, ngôi đối bên kia.",
        "«Cấu nghĩa là liên luỵ, giảo nghĩa là trói buộc». Mệnh gặp hai sát ấy «nhiều cơ mưu».",
        "Giảo",
    ),
    "co_than": Luat(
        "Cô Thần", "dữ", "318–319",
        "Lấy chi năm làm chuẩn: năm Hợi Tý Sửu thấy Dần, Dần Mão Thìn thấy Tỵ, Tỵ Ngọ Mùi thấy "
        "Thân, Thân Dậu Tuất thấy Hợi.",
        "Cô thần, quả tú «chủ về nam nữ hôn nhân không thuận». Sách cũng ghi: «nếu trong Tứ trụ "
        "phối hợp được tốt, còn có quý thần tương phù thì không đến nỗi nguy hại».",
        "Cô Thần",
    ),
    "qua_tu": Luat(
        "Quả Tú", "dữ", "318–319",
        "Lấy chi năm làm chuẩn: năm Hợi Tý Sửu thấy Tuất, Dần Mão Thìn thấy Sửu, Tỵ Ngọ Mùi thấy "
        "Thìn, Thân Dậu Tuất thấy Mùi.",
        "Cô thần, quả tú «chủ về nam nữ hôn nhân không thuận». Sách cũng ghi: «nếu trong Tứ trụ "
        "phối hợp được tốt, còn có quý thần tương phù thì không đến nỗi nguy hại».",
        "Quả Tú",
    ),
    "vong_than": Luat(
        "Vong Thần", "dữ", "320",
        "Lấy chi năm hoặc chi ngày làm chủ, và trong Tứ trụ phải có tam hợp cục ấy: hỏa cục Dần "
        "Ngọ Tuất thấy Tỵ, kim cục Tỵ Dậu Sửu thấy Thân, thủy cục Thân Tý Thìn thấy Hợi, mộc cục "
        "Hợi Mão Mùi thấy Dần. Sách: «không có hợp cục thì không thể dùng» (máy đọc theo nghĩa "
        "chặt: đủ ba chi của cục).",
        "«Vong thần, vong tức là mất, mất từ bên trong gọi là vong.»",
        "Vong Thần",
    ),
    "nguyen_than": Luat(
        "Nguyên Thần", "dữ", "320–321",
        "Lấy chi năm làm chủ, tra chi tháng, ngày, giờ. Nam sinh năm dương, nữ sinh năm âm: chi "
        "đứng sau ngôi xung (năm Tý thấy Mùi). Nam âm, nữ dương: chi đứng trước ngôi xung (năm Tý "
        "thấy Tỵ).",
        "«Nguyên thần còn có tên là đại hao». Sách cũng ghi: «biết được điều xấu, tránh xa phương "
        "của nguyên thần thì có thể vô hại».",
        "Nguyên Thần",
    ),
    "khong_vong": Luat(
        "Không Vong", "trung tính", "321–323",
        "Lấy trụ ngày làm chính: hai chi không có mặt trong tuần mười ngày chứa ngày sinh (tuần "
        "Giáp Tý thiếu Tuất Hợi…). Chi năm, tháng, giờ rơi vào hai chi ấy là bị không vong.",
        "«Sát của tuần không có cát, có hung.» «Cát thần gặp không vong thì mừng gặp hợp, hung "
        "tinh gặp không vong thì kị gặp hợp.»",
        "Không Vong",
    ),
    "thap_ac_dai_bai": Luat(
        "Thập Ác Đại Bại", "dữ", "323–324",
        "Lấy can chi của ngày: Giáp Thìn, Ất Tỵ, Nhâm Thân, Bính Thân, Đinh Hợi, Canh Thìn, Mậu "
        "Tuất, Quý Hợi, Tân Tỵ, Kỷ Sửu (mười ngày mà lộc của can ngày rơi vào không vong).",
        "«Mười ngày này là những ngày không có lộc». Sách cũng ghi: «nếu gặp thiên đức, nguyệt "
        "đức thì không còn là điều kị nữa».",
        "Đại Bại",
    ),
    "dao_hoa": Luat(
        "Đào Hoa", "trung tính", "324–325",
        "Còn gọi hàm trì. Tra cả chi năm và chi ngày sang các chi còn lại: Thân Tý Thìn ở Dậu, Tỵ "
        "Dậu Sửu ở Ngọ, Dần Ngọ Tuất ở Mão, Hợi Mão Mùi ở Tý.",
        "«Phàm người hàm trì thì khéo tay, phong lưu, đẹp, tính nóng nhưng giỏi nhiều nghề». «Vì "
        "vậy không nên nói hàm trì là điềm xấu của nam nữ.»",
        "Đào Hoa",
        in_sai="Tr. 324 dòng đầu in «hợi mão mùi ở tị»; cùng trang giải «mộc cục hợi mão mùi… tí "
               "là mộc dục, nên lấy tí làm hàm trì» và tr. 144 ghi «hợi, mão, mùi gặp tí».",
    ),
    "co_loan": Luat(
        "Cô Loan", "dữ", "325",
        "Lấy ngày, giờ làm chủ: trụ ngày và trụ giờ cùng thuộc tám ngày Ất Tỵ, Đinh Tỵ, Tân Hợi, "
        "Mậu Thân, Nhâm Dần, Mậu Ngọ, Nhâm Tý, Bính Ngọ.",
        "«Cô loan chủ yếu nói về việc hôn nhân không thuận.» Sách cũng ghi: «có người thích dùng "
        "cô loan, có người không thích dùng».",
        "Cô Loan",
    ),
    "am_duong_lech": Luat(
        "Âm Dương Xô Lệch", "dữ", "326",
        "Lấy trụ ngày: Bính Tý, Đinh Sửu, Mậu Dần, Tân Mão, Nhâm Thìn, Quý Tỵ, Bính Ngọ, Đinh Mùi, "
        "Mậu Thân, Tân Dậu, Nhâm Tuất, Quý Hợi.",
        "«Âm dương lệch nhau là tiêu chí thông tin rõ nhất về hôn nhân không thuận».",
        "Xô Lệch",
    ),
    "tu_phe": Luat(
        "Tứ Phế", "dữ", "326",
        "Can chi ngày sinh theo mùa: xuân Canh Thân, Tân Dậu; hạ Nhâm Tý, Quý Hợi; thu Giáp Dần, "
        "Ất Mão; đông Bính Ngọ, Đinh Tỵ.",
        "«Phế là giam nhốt mãi.» «Mệnh gặp tứ phế thì mọi việc không thành, có đầu không có đuôi.»",
        "Tứ Phế",
        in_sai="Tr. 326 in «Đông: bính tị, đinh tị»; Bính là can dương không đi với chi âm Tỵ "
               "trong sáu mươi hoa giáp, và theo mẫu ba mùa kia (can cùng hành đi với hai chi lộc "
               "vượng) thì là Bính Ngọ.",
    ),
}

# Sao máy từng hiện mà không tìm được phép tra trong bảy cuốn Tứ Trụ của thư viện.
SAO_DA_GO: dict[str, str] = {
    "Hồng Loan": "Sách chỉ nhắc «tin mừng về hồng loan» ở ví dụ (tr. 615, 625), không dạy cách tra.",
    "Thiên Hỷ": "Tr. 293 chỉ nêu các sách tra «thiên hỉ» khác nhau, không chọn phép nào.",
    "Văn Khúc": "Không có phép tra trong sách Tứ Trụ nào của thư viện.",
    "Lưu Hà": "Không có phép tra trong sách Tứ Trụ nào của thư viện.",
    "Tang Môn": "Sách có nhắc tên (tr. 304, 460, 510) nhưng không dạy cách tra.",
    "Điếu Khách": "Sách có nhắc tên (tr. 304, 460) nhưng không dạy cách tra.",
    "Bạch Hổ": "Sách chỉ ghi tai sát «còn có tên là bạch hổ» (tr. 317); nay hiện dưới tên Tai Sát.",
    "Phục Ngâm": "Không phải thần sát; là quan hệ giữa tuế vận với trụ gốc.",
    "Phản Ngâm": "Không phải thần sát; là quan hệ giữa tuế vận với trụ gốc.",
}

# ─── Bảng tra (chép từ sách) ────────────────────────────────────────────────

THIEN_AT_QUY_NHAN: dict[str, tuple[str, ...]] = {
    "Giáp": ("Sửu", "Mùi"), "Mậu": ("Sửu", "Mùi"),
    "Ất": ("Tý", "Thân"), "Kỷ": ("Tý", "Thân"),
    "Bính": ("Hợi", "Dậu"), "Đinh": ("Hợi", "Dậu"),
    "Nhâm": ("Mão", "Tỵ"), "Quý": ("Mão", "Tỵ"),
    "Canh": ("Dần", "Ngọ"), "Tân": ("Dần", "Ngọ"),
}

THAI_CUC: dict[str, tuple[str, ...]] = {
    "Giáp": ("Tý", "Ngọ"), "Ất": ("Tý", "Ngọ"),
    "Bính": ("Dậu", "Mão"), "Đinh": ("Dậu", "Mão"),
    "Mậu": ("Thìn", "Tuất", "Sửu", "Mùi"), "Kỷ": ("Thìn", "Tuất", "Sửu", "Mùi"),
    "Canh": ("Dần", "Hợi"), "Tân": ("Dần", "Hợi"),
    "Nhâm": ("Tỵ", "Thân"), "Quý": ("Tỵ", "Thân"),
}

# Chi tháng → can hoặc chi phải thấy.
THIEN_DUC_BY_MONTH: dict[str, str] = {
    "Dần": "Đinh", "Mão": "Thân", "Thìn": "Nhâm", "Tỵ": "Tân", "Ngọ": "Hợi", "Mùi": "Giáp",
    "Thân": "Quý", "Dậu": "Dần", "Tuất": "Bính", "Hợi": "Ất", "Tý": "Tỵ", "Sửu": "Canh",
}

# Bốn nhóm tam hợp.
CUC_CUA_CHI: dict[str, str] = {
    "Dần": "hỏa", "Ngọ": "hỏa", "Tuất": "hỏa",
    "Thân": "thủy", "Tý": "thủy", "Thìn": "thủy",
    "Tỵ": "kim", "Dậu": "kim", "Sửu": "kim",
    "Hợi": "mộc", "Mão": "mộc", "Mùi": "mộc",
}
CHI_CUA_CUC: dict[str, tuple[str, str, str]] = {
    "hỏa": ("Dần", "Ngọ", "Tuất"), "thủy": ("Thân", "Tý", "Thìn"),
    "kim": ("Tỵ", "Dậu", "Sửu"), "mộc": ("Hợi", "Mão", "Mùi"),
}

NGUYET_DUC_THEO_CUC = {"hỏa": "Bính", "thủy": "Nhâm", "mộc": "Giáp", "kim": "Canh"}
DUC_QUY_NHAN_THEO_CUC = {"hỏa": ("Bính", "Đinh"), "thủy": ("Nhâm", "Quý", "Mậu", "Kỷ"),
                         "kim": ("Canh", "Tân"), "mộc": ("Giáp", "Ất")}
TU_QUY_NHAN_THEO_CUC = {"hỏa": ("Mậu", "Quý"), "thủy": ("Bính", "Tân", "Giáp", "Kỷ"),
                        "kim": ("Ất", "Canh"), "mộc": ("Đinh", "Nhâm")}

DICH_MA_THEO_CUC = {"thủy": "Dần", "hỏa": "Thân", "kim": "Hợi", "mộc": "Tỵ"}
HOA_CAI_THEO_CUC = {"hỏa": "Tuất", "mộc": "Mùi", "thủy": "Thìn", "kim": "Sửu"}
TUONG_TINH_THEO_CUC = {"hỏa": "Ngọ", "kim": "Dậu", "thủy": "Tý", "mộc": "Mão"}
KIEP_SAT_THEO_CUC = {"thủy": "Tỵ", "hỏa": "Hợi", "kim": "Dần", "mộc": "Thân"}
TAI_SAT_THEO_CUC = {"hỏa": "Tý", "thủy": "Ngọ", "mộc": "Dậu", "kim": "Mão"}
VONG_THAN_THEO_CUC = {"hỏa": "Tỵ", "kim": "Thân", "thủy": "Hợi", "mộc": "Dần"}
DAO_HOA_THEO_CUC = {"thủy": "Dậu", "kim": "Ngọ", "hỏa": "Mão", "mộc": "Tý"}

# Giữ tên cũ cho nơi khác đang nhập.
DAO_HOA_BY_BRANCH: dict[str, str] = {chi: DAO_HOA_THEO_CUC[cuc] for chi, cuc in CUC_CUA_CHI.items()}

TAM_KY: tuple[tuple[str, tuple[str, str, str]], ...] = (
    ("trên trời", ("Giáp", "Mậu", "Canh")),
    ("dưới đất", ("Ất", "Bính", "Đinh")),
    ("trong người", ("Nhâm", "Quý", "Tân")),
)

PHUC_TINH: dict[str, tuple[str, ...]] = {
    "Giáp": ("Dần", "Tý"), "Bính": ("Dần", "Tý"),
    "Ất": ("Mão", "Sửu"), "Quý": ("Mão", "Sửu"),
    "Mậu": ("Thân",), "Kỷ": ("Mùi",), "Đinh": ("Hợi",),
    "Canh": ("Ngọ",), "Tân": ("Tỵ",), "Nhâm": ("Thìn",),
}

VAN_XUONG: dict[str, str] = {
    "Giáp": "Tỵ", "Ất": "Ngọ", "Bính": "Thân", "Đinh": "Dậu", "Mậu": "Thân",
    "Kỷ": "Dậu", "Canh": "Hợi", "Tân": "Tý", "Nhâm": "Dần", "Quý": "Mão",
}

KHOI_CUONG_DAY_PILLARS: frozenset[str] = frozenset({"Nhâm Thìn", "Canh Tuất", "Canh Thìn", "Mậu Tuất"})

QUOC_AN: dict[str, str] = {
    "Giáp": "Tuất", "Ất": "Hợi", "Bính": "Sửu", "Đinh": "Dần", "Mậu": "Sửu",
    "Kỷ": "Dần", "Canh": "Thìn", "Tân": "Tỵ", "Nhâm": "Mùi", "Quý": "Thân",
}

# Hành của can → (chi phải thấy, trụ "chính ngôi").
HOC_DUONG: dict[str, tuple[str, str]] = {
    "kim": ("Tỵ", "Tân Tỵ"), "mộc": ("Hợi", "Kỷ Hợi"), "thủy": ("Thân", "Giáp Thân"),
    "thổ": ("Thân", "Mậu Thân"), "hỏa": ("Dần", "Bính Dần"),
}

# Can Ất để trống: sách in "tân hợi", lệch phép lâm quan (xem SO_LUAT["tu_quan"].in_sai).
TU_QUAN: dict[str, str] = {
    "Giáp": "Canh Dần", "Bính": "Ất Tỵ", "Đinh": "Mậu Ngọ", "Mậu": "Đinh Tỵ", "Kỷ": "Canh Ngọ",
    "Canh": "Nhâm Thân", "Tân": "Quý Dậu", "Nhâm": "Quý Hợi", "Quý": "Nhâm Tuất",
}

KIM_DU: dict[str, str] = {
    "Giáp": "Thìn", "Ất": "Tỵ", "Bính": "Mùi", "Mậu": "Mùi", "Đinh": "Thân",
    "Kỷ": "Thân", "Canh": "Tuất", "Tân": "Hợi", "Nhâm": "Sửu", "Quý": "Dần",
}

KIM_THAN: frozenset[str] = frozenset({"Ất Sửu", "Kỷ Tỵ", "Quý Dậu"})

LOC_THAN: dict[str, str] = {
    "Giáp": "Dần", "Ất": "Mão", "Bính": "Tỵ", "Mậu": "Tỵ", "Đinh": "Ngọ",
    "Kỷ": "Ngọ", "Canh": "Thân", "Tân": "Dậu", "Nhâm": "Hợi", "Quý": "Tý",
}
TEN_LOC_THEO_TRU = {"year": "tuế lộc", "month": "kiến lộc", "day": "chuyên lộc", "hour": "quy lộc"}

# (trụ ngày, trụ giờ) → chi lộc được kẹp.
CUNG_LOC: dict[tuple[str, str], str] = {
    ("Quý Hợi", "Quý Sửu"): "Tý", ("Quý Sửu", "Quý Hợi"): "Tý",
    ("Đinh Tỵ", "Đinh Mùi"): "Ngọ", ("Kỷ Mùi", "Kỷ Tỵ"): "Ngọ",
    ("Mậu Thìn", "Mậu Ngọ"): "Tỵ",
}

MUA_CUA_CHI_THANG: dict[str, str] = {
    "Dần": "xuân", "Mão": "xuân", "Thìn": "xuân", "Tỵ": "hạ", "Ngọ": "hạ", "Mùi": "hạ",
    "Thân": "thu", "Dậu": "thu", "Tuất": "thu", "Hợi": "đông", "Tý": "đông", "Sửu": "đông",
}
THIEN_XA_THEO_MUA = {"xuân": "Mậu Dần", "hạ": "Giáp Ngọ", "thu": "Mậu Thân", "đông": "Giáp Tý"}
TU_PHE_THEO_MUA = {"xuân": ("Canh Thân", "Tân Dậu"), "hạ": ("Nhâm Tý", "Quý Hợi"),
                   "thu": ("Giáp Dần", "Ất Mão"), "đông": ("Bính Ngọ", "Đinh Tỵ")}

KINH_DUONG: dict[str, str] = {
    "Giáp": "Mão", "Ất": "Dần", "Bính": "Ngọ", "Mậu": "Ngọ", "Đinh": "Tỵ",
    "Kỷ": "Tỵ", "Canh": "Dậu", "Tân": "Thân", "Nhâm": "Tý", "Quý": "Hợi",
}

# Chi năm → (cô thần, quả tú).
CO_QUA: dict[str, tuple[str, str]] = {
    **{c: ("Dần", "Tuất") for c in ("Hợi", "Tý", "Sửu")},
    **{c: ("Tỵ", "Sửu") for c in ("Dần", "Mão", "Thìn")},
    **{c: ("Thân", "Thìn") for c in ("Tỵ", "Ngọ", "Mùi")},
    **{c: ("Hợi", "Mùi") for c in ("Thân", "Dậu", "Tuất")},
}

THAP_AC_DAI_BAI: frozenset[str] = frozenset({
    "Giáp Thìn", "Ất Tỵ", "Nhâm Thân", "Bính Thân", "Đinh Hợi",
    "Canh Thìn", "Mậu Tuất", "Quý Hợi", "Tân Tỵ", "Kỷ Sửu",
})

CO_LOAN: frozenset[str] = frozenset({
    "Ất Tỵ", "Đinh Tỵ", "Tân Hợi", "Mậu Thân", "Nhâm Dần", "Mậu Ngọ", "Nhâm Tý", "Bính Ngọ",
})

AM_DUONG_XO_LECH_DAYS: frozenset[str] = frozenset({
    "Bính Tý", "Đinh Sửu", "Mậu Dần", "Tân Mão", "Nhâm Thìn", "Quý Tỵ",
    "Bính Ngọ", "Đinh Mùi", "Mậu Thân", "Tân Dậu", "Nhâm Tuất", "Quý Hợi",
})


def khong_vong_cua_ngay(day_stem: str, day_branch: str) -> tuple[str, str]:
    """Hai chi không có mặt trong tuần mười ngày chứa ngày ấy (tr. 321–322)."""
    i_can = HEAVENLY_STEMS.index(day_stem)
    i_chi = EARTHLY_BRANCHES.index(day_branch)
    dau_tuan = (i_chi - i_can) % 12          # chi của ngày Giáp đứng đầu tuần
    return EARTHLY_BRANCHES[(dau_tuan + 10) % 12], EARTHLY_BRANCHES[(dau_tuan + 11) % 12]


# ─── Dò sao trên lá ─────────────────────────────────────────────────────────


class _Gom:
    """Gom sao tìm được; một sao ở một trụ chỉ ghi một lần, nhiều cách tra thì nối lại."""

    def __init__(self) -> None:
        self._theo_khoa: dict[tuple[str, str], dict] = {}

    def them(self, ma: str, tru: str, thay: str, tra_tu: str, ghi_them: str = "") -> None:
        luat = SO_LUAT[ma]
        khoa = (ma, tru)
        cu = self._theo_khoa.get(khoa)
        if cu is not None:
            if tra_tu not in cu["tra_tu"].split(" và "):
                cu["tra_tu"] += " và " + tra_tu
            if ghi_them and ghi_them not in cu["ghi_them"]:
                cu["ghi_them"] = (cu["ghi_them"] + " " + ghi_them).strip()
            return
        self._theo_khoa[khoa] = {
            "ma": ma,
            "name": luat.ten,
            "short_tag": luat.nhan,
            "polarity": luat.the,
            "found_at_pillar": tru,
            "branch_or_stem": thay,
            "tra_tu": tra_tu,
            "ghi_them": ghi_them,
            "loi_sach": luat.loi_sach,
            "cach_tra": luat.cach_tra,
            "nguon": luat.nguon,
            "trang": luat.trang,
        }

    def ket_qua(self) -> list[dict]:
        thu_tu = {ma: i for i, ma in enumerate(SO_LUAT)}
        vi_tri = {t: i for i, t in enumerate(CAC_TRU)}
        out = sorted(self._theo_khoa.values(),
                     key=lambda s: (thu_tu[s["ma"]], vi_tri[s["found_at_pillar"]]))
        for s in out:
            # Lời hiện cho khách: chỗ tìm thấy + lời sách + số trang.
            dau = f"Tra từ {s['tra_tu']}. " if s["tra_tu"] else ""
            them = f"{s['ghi_them']} " if s["ghi_them"] else ""
            s["description"] = f"{dau}{them}Sách ghi: {s['loi_sach']} ({SACH}, tr. {s['trang']})"
        return out


def detect_than_sat(pillars: dict, day_master_stem: str | None = None,
                    gender: str | None = None) -> list[dict]:
    """Dò mọi thần sát trong `SO_LUAT` có mặt trên lá.

    `gender` ("nam" / "nữ") cần cho Cấu, Giảo, Nguyên Thần; không truyền thì ba sao ấy bỏ qua.
    Mỗi kết quả có: name, short_tag, polarity, description, found_at_pillar, branch_or_stem,
    tra_tu, loi_sach, cach_tra, nguon, trang, ma.
    """
    g = _Gom()
    can = {t: pillars[t]["stem"] for t in CAC_TRU}
    chi = {t: pillars[t]["branch"] for t in CAC_TRU}
    tru = {t: f"{can[t]} {chi[t]}" for t in CAC_TRU}
    can_ngay = day_master_stem or can["day"]
    chu_can = (("year", "can năm"), ("day", "can ngày"))
    chu_chi = (("year", "chi năm"), ("day", "chi ngày"))
    cuc_thang = CUC_CUA_CHI[chi["month"]]
    mua = MUA_CUA_CHI_THANG[chi["month"]]

    # ── Tra từ CAN (năm, ngày) sang bốn chi ──
    for goc, ten_goc in chu_can:
        c = can_ngay if goc == "day" else can[goc]
        for t in CAC_TRU:
            if chi[t] in THIEN_AT_QUY_NHAN[c]:
                g.them("thien_at", t, chi[t], ten_goc,
                       "Sách gọi quý nhân theo can năm là to, theo can ngày là nhỏ.")
            if chi[t] in THAI_CUC[c]:
                g.them("thai_cuc", t, chi[t], ten_goc)
            if chi[t] in PHUC_TINH[c]:
                g.them("phuc_tinh", t, chi[t], ten_goc)
            if chi[t] == VAN_XUONG[c]:
                g.them("van_xuong", t, chi[t], ten_goc)
            if chi[t] == QUOC_AN[c]:
                g.them("quoc_an", t, chi[t], ten_goc)
            chi_hd, chinh_ngoi = HOC_DUONG[STEM_ELEMENT[c]]
            if chi[t] == chi_hd:
                g.them("hoc_duong", t, chi[t], ten_goc,
                       "Đúng chính ngôi." if tru[t] == chinh_ngoi else "")
            if c in TU_QUAN and tru[t] == TU_QUAN[c]:
                g.them("tu_quan", t, tru[t], ten_goc)

    # ── Tra từ can NGÀY sang bốn chi ──
    for t in CAC_TRU:
        if chi[t] == KIM_DU[can_ngay]:
            g.them("kim_du", t, chi[t], "can ngày")
        if chi[t] == LOC_THAN[can_ngay]:
            g.them("loc_than", t, chi[t], "can ngày", f"Ở chi {TEN_TRU[t]} gọi là {TEN_LOC_THEO_TRU[t]}.")
        if chi[t] == KINH_DUONG[can_ngay]:
            g.them("kinh_duong", t, chi[t], "can ngày")

    # ── Tra từ CHI THÁNG ──
    dich = THIEN_DUC_BY_MONTH[chi["month"]]
    for t in CAC_TRU:
        if dich in (can[t], chi[t]):
            g.them("thien_duc", t, dich, "chi tháng")
        if can[t] == NGUYET_DUC_THEO_CUC[cuc_thang]:
            g.them("nguyet_duc", t, can[t], "chi tháng")
        if can[t] in DUC_QUY_NHAN_THEO_CUC[cuc_thang]:
            g.them("duc_quy_nhan", t, can[t], "chi tháng")
        if can[t] in TU_QUY_NHAN_THEO_CUC[cuc_thang]:
            g.them("tu_quy_nhan", t, can[t], "chi tháng")
    chi_thien_y = EARTHLY_BRANCHES[(EARTHLY_BRANCHES.index(chi["month"]) - 1) % 12]
    for t in ("year", "day", "hour"):
        if chi[t] == chi_thien_y:
            g.them("thien_y", t, chi[t], "chi tháng")

    # ── Tam kỳ: ba can liền nhau theo thứ tự ──
    for bo in (("year", "month", "day"), ("month", "day", "hour")):
        ba_can = tuple(can[t] for t in bo)
        for ten_ky, mau in TAM_KY:
            if ba_can == mau:
                g.them("tam_ky", bo[0], " ".join(mau), "ba can " + "–".join(TEN_TRU[t] for t in bo),
                       f"Tam kỳ {ten_ky}.")

    # ── Trụ ngày, trụ giờ ──
    if tru["day"] in KHOI_CUONG_DAY_PILLARS:
        g.them("khoi_cuong", "day", tru["day"], "trụ ngày")
    for t in ("day", "hour"):
        if tru[t] in KIM_THAN:
            g.them("kim_than", t, tru[t], "trụ " + TEN_TRU[t])
    if (tru["day"], tru["hour"]) in CUNG_LOC:
        loc = CUNG_LOC[(tru["day"], tru["hour"])]
        day_roi = loc in chi.values()
        g.them("cung_loc", "day", f"{tru['day']} – {tru['hour']}", "trụ ngày và trụ giờ",
               f"Kẹp lộc {loc} ở giữa." + (f" Trong Tứ trụ đã có chi {loc}, sách gọi là điền đầy."
                                           if day_roi else ""))
    if tru["day"] == THIEN_XA_THEO_MUA[mua]:
        g.them("thien_xa", "day", tru["day"], "trụ ngày theo mùa sinh")
    if tru["day"] in THAP_AC_DAI_BAI:
        g.them("thap_ac_dai_bai", "day", tru["day"], "trụ ngày")
    if tru["day"] in CO_LOAN and tru["hour"] in CO_LOAN:
        g.them("co_loan", "day", f"{tru['day']} – {tru['hour']}", "trụ ngày và trụ giờ")
    if tru["day"] in AM_DUONG_XO_LECH_DAYS:
        g.them("am_duong_lech", "day", tru["day"], "trụ ngày")
    if tru["day"] in TU_PHE_THEO_MUA[mua]:
        g.them("tu_phe", "day", tru["day"], "trụ ngày theo mùa sinh")

    # ── Tra từ CHI (năm, ngày) sang các chi còn lại ──
    for goc, ten_goc in chu_chi:
        cuc = CUC_CUA_CHI[chi[goc]]
        con_lai = [t for t in CAC_TRU if t != goc]
        for t in con_lai:
            if chi[t] == DICH_MA_THEO_CUC[cuc]:
                g.them("dich_ma", t, chi[t], ten_goc)
            if chi[t] == HOA_CAI_THEO_CUC[cuc]:
                g.them("hoa_cai", t, chi[t], ten_goc)
            if chi[t] == TUONG_TINH_THEO_CUC[cuc]:
                g.them("tuong_tinh", t, chi[t], ten_goc)
            if chi[t] == KIEP_SAT_THEO_CUC[cuc]:
                g.them("kiep_sat", t, chi[t], ten_goc)
            if chi[t] == DAO_HOA_THEO_CUC[cuc]:
                g.them("dao_hoa", t, chi[t], ten_goc)
            # Thiên la: Tuất gặp Hợi, Hợi gặp Tuất. Địa võng: Thìn gặp Tỵ, Tỵ gặp Thìn.
            if {chi[goc], chi[t]} == {"Tuất", "Hợi"}:
                g.them("thien_la", t, chi[t], ten_goc)
            if {chi[goc], chi[t]} == {"Thìn", "Tỵ"}:
                g.them("dia_vong", t, chi[t], ten_goc)
        # Vong thần: chỉ dùng khi Tứ trụ đủ tam hợp cục của chi làm chủ.
        if set(CHI_CUA_CUC[cuc]) <= set(chi.values()):
            for t in con_lai:
                if chi[t] == VONG_THAN_THEO_CUC[cuc]:
                    g.them("vong_than", t, chi[t], ten_goc, f"Tứ trụ đủ {cuc} cục.")

    # ── Tra từ CHI NĂM ──
    cuc_nam = CUC_CUA_CHI[chi["year"]]
    i_nam = EARTHLY_BRANCHES.index(chi["year"])
    co, qua = CO_QUA[chi["year"]]
    for t in ("month", "day", "hour"):
        if chi[t] == TAI_SAT_THEO_CUC[cuc_nam]:
            g.them("tai_sat", t, chi[t], "chi năm")
        if chi[t] == co:
            g.them("co_than", t, chi[t], "chi năm")
        if chi[t] == qua:
            g.them("qua_tu", t, chi[t], "chi năm")
    norm_gender = unicodedata.normalize("NFC", gender).strip().casefold() if isinstance(gender, str) else ""
    if norm_gender in ("nam", "nữ"):
        nam_duong = STEM_POLARITY[can["year"]] == "dương"
        thuan = (norm_gender == "nam") == nam_duong          # nam dương, nữ âm
        chi_cau = EARTHLY_BRANCHES[(i_nam + (3 if thuan else -3)) % 12]
        chi_giao = EARTHLY_BRANCHES[(i_nam + (-3 if thuan else 3)) % 12]
        chi_nguyen = EARTHLY_BRANCHES[(i_nam + 6 + (1 if thuan else -1)) % 12]
        for t in ("month", "day", "hour"):
            if chi[t] == chi_cau:
                g.them("cau", t, chi[t], "chi năm")
            if chi[t] == chi_giao:
                g.them("giao", t, chi[t], "chi năm")
            if chi[t] == chi_nguyen:
                g.them("nguyen_than", t, chi[t], "chi năm")

    # ── Không vong: theo tuần của trụ ngày ──
    kv = khong_vong_cua_ngay(can["day"], chi["day"])
    loi_theo_tru = {
        "year": "Trên chi năm, sách ghi: «thứ nhất là tổ nghiệp không có gì».",
        "month": "Trên chi tháng, sách ghi: «phần nhiều chỉ không có anh chị em hoặc có anh chị "
                 "em nhưng không nương tựa được».",
        "hour": "Trên chi giờ, sách ghi: «sau khi kết hôn không thể có con ngay».",
    }
    for t in ("year", "month", "hour"):
        if chi[t] in kv:
            g.them("khong_vong", t, chi[t], "trụ ngày", loi_theo_tru[t])

    return g.ket_qua()


def gom_theo_sao(than_sat: list[dict]) -> list[dict]:
    """Mỗi sao một dòng, kèm mọi trụ có sao ấy — để màn hình gọn, lời sách chỉ in một lần."""
    theo_ma: dict[str, dict] = {}
    for s in than_sat:
        muc = theo_ma.get(s["ma"])
        if muc is None:
            luat = SO_LUAT[s["ma"]]
            muc = theo_ma[s["ma"]] = {
                "ma": s["ma"], "name": s["name"], "polarity": s["polarity"],
                "loi_sach": luat.loi_sach, "cach_tra": luat.cach_tra, "nguon": luat.nguon,
                "trang": luat.trang, "in_sai": luat.in_sai, "vi_tri": [],
            }
        muc["vi_tri"].append({
            "tru": s["found_at_pillar"], "ten_tru": TEN_TRU[s["found_at_pillar"]],
            "thay": s["branch_or_stem"], "tra_tu": s["tra_tu"], "ghi_them": s["ghi_them"],
        })
    return list(theo_ma.values())


def so_luat_than_sat() -> list[dict]:
    """Cả sổ luật, để hiện ở trang giải thích và để báo cáo rà soát."""
    return [
        {"ma": ma, "ten": l.ten, "the": l.the, "trang": l.trang, "nguon": l.nguon,
         "cach_tra": l.cach_tra, "loi_sach": l.loi_sach, "in_sai": l.in_sai}
        for ma, l in SO_LUAT.items()
    ]
