"""Bảng dụng thần điều hầu: mười can ngày × mười hai tháng.

Chép từ phần «Chú thích bảng dụng thần điều hầu» của Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ»,
tr. 391–397 (bảng in ở tr. 389–390 máy đọc không rõ, phần chú thích bằng chữ thì rõ).
Tác giả nói rõ bảng này do một bạn đọc tặng năm 1991 và ông không biết nó lấy từ sách nào
(tr. 388), nên ở đây nó chỉ là bảng tham khảo, đứng cạnh phép chọn dụng thần theo cách cục.

Tệp này do máy tách từ chữ máy đọc rồi người soát; đừng sửa tay từng ô mà không mở trang sách.
Tháng tính theo tiết lệnh: tháng giêng là tháng Dần, tháng mười hai là tháng Sửu.
"""
from __future__ import annotations

import unicodedata

NGUON = "Thiệu Vĩ Hoa, «Dự đoán theo Tứ trụ», tr. 391–397"
LOI_TAC_GIA = ("tôi xin giới thiệu bảng dụng thần điều hầu do một độc giả tặng tôi vào hồi tháng 3 năm 1991 "
               "khi tôi giảng bài ở Xingapo để độc giả tham khảo. Rất đáng tiếc là tôi đã quên không hỏi "
               "bảng này lấy ở sách nào ra.")
TRANG_LOI_TAC_GIA = 388
CHI_CUA_THANG = ("Dần", "Mão", "Thìn", "Tỵ", "Ngọ", "Mùi", "Thân", "Dậu", "Tuất", "Hợi", "Tý", "Sửu")

# (can ngày, tháng) → (các can sách nêu, theo thứ tự in; lời chú của sách; trang)
BANG_DIEU_HAU: dict[tuple[str, int], tuple[tuple[str, ...], str, int]] = {
    ("Giáp", 1): (('Bính', 'Quý'), "bính, quý. Bính hoả là chủ, quý thuỷ là phụ.", 391),
    ("Giáp", 2): (('Canh', 'Bính', 'Đinh', 'Mậu', 'Kỷ'), "canh, bính, đinh, mậu, kỉ, kình dương thêm sát, chuyên lấy canh kim làm dụng thần. Nếu không có canh kim thì dùng bính, đinh.", 391),
    ("Giáp", 3): (('Canh', 'Đinh', 'Nhâm'), "canh, đinh, nhâm, dùng canh tất cần có đinh, không có canh thì dùng nhâm.", 391),
    ("Giáp", 4): (('Quý', 'Đinh', 'Canh'), "quý, đinh, canh, nếu điều hầu không tốt thì lấy quý làm dụng thần.", 391),
    ("Giáp", 5): (('Quý', 'Đinh', 'Canh'), "quý, đinh canh. Không có quý thì dùng đinh. Người mộc nhiều thì lấy canh.", 391),
    ("Giáp", 6): (('Quý', 'Canh', 'Đinh'), "quý, canh, đinh. Nửa tháng đầu dùng quý, nửa tháng sau lấy canh, đinh.", 391),
    ("Giáp", 7): (('Canh', 'Đinh', 'Nhâm'), "canh, đinh, nhâm, cách thương quan có thể chuyên dùng nhâm.", 391),
    ("Giáp", 8): (('Canh', 'Đinh', 'Bính'), "canh, đinh, bính. Bính là điều hầu, canh là chủ.", 391),
    ("Giáp", 9): (('Canh', 'Giáp', 'Đinh', 'Nhâm', 'Quý'), "canh, giáp, đinh, nhâm, quý. Thổ nhiều dùng giáp, mộc nhiều dùng canh.", 391),
    ("Giáp", 10): (('Canh', 'Đinh', 'Bính', 'Mậu'), "canh, đinh, bính, mậu. Dùng canh, đinh, bính làm điều hầu, thuỷ nhiều thì dùng mậu.", 391),
    ("Giáp", 11): (('Đinh', 'Canh', 'Bính'), "đinh, canh, bính. Đinh trước, canh sau nếu có tị dần.", 391),
    ("Giáp", 12): (('Đinh', 'Canh', 'Bính'), "đinh, canh, bính. Lấy đinh thông với dần, tị là tốt.", 391),
    ("Ất", 1): (('Bính', 'Quý'), "bính, quý lấy bính làm điều hầu. Quý thuỷ lấy qua là đủ. Nếu hoả nhiều thì lấy quý.", 391),
    ("Ất", 2): (('Bính', 'Quý'), "bính, quý. Lấy giống tháng giêng. Có mão thì kị kim mạnh.", 391),
    ("Ất", 3): (('Quý', 'Bính', 'Mậu'), "quý, bính, mậu, các chi thành thuỷ cục. Người có thuỷ cục phải lấy mậu thổ để chế ngự thuỷ.", 391),
    ("Ất", 4): (('Quý',), "quý. Chuyên lấy quý thuỷ làm điều hầu.", 391),
    ("Ất", 5): (('Quý', 'Bính'), "quý, bính. Thượng tuần lấy quý, hạ tuần lấy cả bính lẫn quý kiêm dùng.", 391),
    ("Ất", 6): (('Quý', 'Bính'), "quý, bính. Trong Tứ trụ nhiều kim thuỷ thì trước hết lấy bính hoả, kị mậu thổ, kỉ hỗn tạp.", 391),
    ("Ất", 7): (('Bính', 'Quý', 'Kỷ'), "bính, quý, kỉ. Có canh thì lấy bính, quý để khắc xì hơi, lấy kỉ thổ để tả bớt (chữ \"tả\" ở đây có nghĩa ngược với chữ \"bổ\").", 392),
    ("Ất", 8): (('Quý', 'Bính', 'Đinh'), "quý, bính, đinh. Thượng tuần lấy quý trước, bính sau, hạ tuần lấy bính trước, quý sau. Không có quý có thể lấy nhâm, các chi thành kim cục thì chuyên lấy đinh.", 392),
    ("Ất", 9): (('Quý', 'Tân'), "quý, tân. Quý, tân kim gặp giáp gọi là dây leo cây tùng, cây bách.", 392),
    ("Ất", 10): (('Bính', 'Mậu'), "bính, mậu. Chuyên dùng bính. Thuỷ nhiều kiêm dùng cả mậu.", 392),
    ("Ất", 11): (('Bính',), "bính. Chuyên dùng bính hoả, kị quý thuỷ.", 392),
    ("Ất", 12): (('Bính',), "Bính. Gỗ ở thung lũng lạnh, chuyên dùng bính hoả.", 392),
    ("Bính", 1): (('Nhâm', 'Canh'), "nhâm, canh. Nhâm thuỷ là dụng thần, canh là tả.", 392),
    ("Bính", 2): (('Nhâm', 'Kỷ'), "nhâm, kỉ. Thuỷ nhiều kiêm dùng mậu.", 392),
    ("Bính", 3): (('Nhâm', 'Giáp'), "nhâm, giáp. Chuyên dùng nhâm thuỷ, đất dày thì lấy giáp để tả.", 392),
    ("Bính", 4): (('Nhâm', 'Canh', 'Quý'), "nhâm, canh, quý. Lấy canh làm tả, kị mậu thổ hỗn tạp. Không có nhâm có thể dùng quý.", 392),
    ("Bính", 5): (('Nhâm', 'Canh'), "nhâm, canh. Người có canh thông với chi thân càng tốt.", 392),
    ("Bính", 6): (('Nhâm', 'Canh'), "nhâm, canh. Giống tháng năm.", 392),
    ("Bính", 7): (('Nhâm', 'Mậu'), "nhâm, mậu. Thuỷ nhiều lấy mậu thổ kiềm chế.", 392),
    ("Bính", 8): (('Nhâm', 'Quý'), "nhâm, quý. Tứ trụ bính nhiều, chỉ có một mình nhâm là tốt, không có nhâm lấy quý.", 392),
    ("Bính", 9): (('Giáp', 'Nhâm'), "giáp, nhâm. Kị thổ nhiều, trước hết lấy giáp.", 392),
    ("Bính", 10): (('Giáp', 'Mậu', 'Canh', 'Nhâm'), "giáp, mậu, canh, nhâm. Thủy nhiều lấy giáp; hoả vượng lấy nhâm, mộc vượng lấy canh.", 392),
    ("Bính", 11): (('Nhâm', 'Mậu', 'Kỷ'), "nhâm, mậu, kỉ. Thủy nhiều thì lấy thổ của mậu, kỉ để kiềm chế.", 392),
    ("Bính", 12): (('Nhâm', 'Giáp'), "nhâm, giáp. Người gặp thổ nhiều phải lấy giáp để bổ tả.", 392),
    ("Đinh", 1): (('Giáp', 'Canh'), "giáp, canh. Dùng giáp mộc phải kiêm dùng cả canh kim.", 392),
    ("Đinh", 2): (('Canh', 'Giáp'), "canh, giáp. Người có ất ưu tiên lấy canh.", 392),
    ("Đinh", 3): (('Giáp', 'Canh', 'Mậu'), "giáp, canh, mậu. Mộc thịnh dùng canh, thuỷ nhiều dùng mậu.", 392),
    ("Đinh", 4): (('Giáp', 'Canh'), "giáp, canh. Người mộc nhiều lấy canh trước.", 393),
    ("Đinh", 5): (('Nhâm', 'Canh', 'Quý'), "nhâm, canh, quý. Người thành hoả cục, thấu cả nhâm và quý là quý cách, người không có nhâm có thể lấy quý", 393),
    ("Đinh", 6): (('Giáp', 'Nhâm', 'Canh'), "giáp, nhâm, canh. Nếu dùng giáp không được thiếu canh.", 393),
    ("Đinh", 7): (('Giáp', 'Canh', 'Bính', 'Mậu'), "giáp, canh, bính, mậu. Người có kỉ, lấy kỉ làm dụng thần.", 393),
    ("Đinh", 8): (('Giáp', 'Canh', 'Bính', 'Mậu'), "giáp, canh, bính, mậu. Nếu có mậu thổ thành cục tức là thương quan bị tổn thương hết.", 393),
    ("Đinh", 9): (('Giáp', 'Canh', 'Mậu'), "giáp, canh, mậu. Cách chọn dụng thần như tháng tám.", 393),
    ("Đinh", 10): (('Giáp', 'Canh'), "giáp, canh. Giáp là chủ, canh là phụ. Còn có thể chọn mậu, quý để hỗ trợ.", 393),
    ("Đinh", 11): (('Giáp', 'Canh'), "giáp, canh. Cách chọn dụng thần giống tháng mười.", 393),
    ("Đinh", 12): (('Giáp', 'Canh'), "giáp, canh. Lấy giống tháng mười.", 393),
    ("Mậu", 1): (('Bính', 'Giáp', 'Quý'), "bính, giáp, quý. Cả ba không thể thiếu. Đầu tiên chọn bính, sau mới đến giáp, đến quý.", 393),
    ("Mậu", 2): (('Bính', 'Giáp', 'Quý'), "bính, giáp, quý. Chọn dụng thần như tháng giêng.", 393),
    ("Mậu", 3): (('Giáp', 'Bính', 'Quý'), "giáp, bính, quý. Nếu thổ đang nắm lệnh thì trước hết chọn giáp, sau đó mới lấy bính, rồi mới đến quý.", 393),
    ("Mậu", 4): (('Giáp', 'Bính', 'Quý'), "giáp, bính, quý. Chọn dụng thần như tháng ba.", 393),
    ("Mậu", 5): (('Nhâm', 'Giáp', 'Bính'), "nhâm, giáp, bính. Điều hầu trước hết chọn nhâm thuỷ, giáp, bính lấy sau.", 393),
    ("Mậu", 6): (('Quý', 'Bính', 'Giáp'), "quý, bính, giáp. Nhâm thuỷ không đủ để điều hầu, nên trước hết chọn quý thuỷ.", 393),
    ("Mậu", 7): (('Bính', 'Quý', 'Giáp'), "bính, quý, giáp. Đầu thu trước hết lấy bính hoả. Người thuỷ nhiều thì trước hết chọn giáp không chọn quý.", 393),
    ("Mậu", 8): (('Bính', 'Quý'), "bính, quý. Giữa thu lấy bính hoả là tốt nhất.", 393),
    ("Mậu", 9): (('Giáp', 'Bính', 'Quý'), "giáp, bính, quý. Người có kim cục, trước hết lấy quý sau nữa mới lấy bính.", 393),
    ("Mậu", 10): (('Giáp', 'Bính'), "giáp, bính. Cả hai đều không thể thiếu, nếu thiếu là người rất tầm thường.", 393),
    ("Mậu", 11): (('Bính', 'Giáp'), "bính, giáp. Chọn bính trước, giáp là phụ.", 393),
    ("Mậu", 12): (('Bính', 'Giáp'), "bính, giáp. Chọn dụng thần giống tháng mười một.", 393),
    ("Kỷ", 1): (('Bính', 'Canh', 'Giáp'), "bính, canh, giáp. Kị nhâm thuỷ có căn. Nếu có thuỷ cục thì phải chọn dụng thần là mậu thổ.", 394),
    ("Kỷ", 2): (('Giáp', 'Quý', 'Bính'), "giáp, quý, bính. Kị giáp kỉ hợp thành thổ cục.", 394),
    ("Kỷ", 3): (('Bính', 'Quý', 'Giáp'), "bính, quý, giáp. Người thổ nhiều thì trước hết chọn giáp.", 394),
    ("Kỷ", 4): (('Quý', 'Bính'), "quý, bính. Điều hầu là trên hết, Quý là tốt nhất.", 394),
    ("Kỷ", 5): (('Quý', 'Bính'), "quý, bính. Chọn dụng thần như tháng tư.", 394),
    ("Kỷ", 6): (('Quý', 'Bính'), "quý, bính. Cách chọn như tháng tư.", 394),
    ("Kỷ", 7): (('Bính', 'Quý'), "bính, quý. Canh kim nắm lệnh thì phải chọn bính hoả để chế ngự.", 394),
    ("Kỷ", 8): (('Bính', 'Quý'), "bính, quý. Cách chọn dụng thần giống tháng bảy, nhưng cũng có thể tùy đó mà chọn tân kim.", 394),
    ("Kỷ", 9): (('Giáp', 'Bính', 'Quý'), "giáp, bính, quý. Thổ thịnh thì chọn giáp, thổ không thành cục thì dùng bính.", 394),
    ("Kỷ", 10): (('Bính', 'Giáp', 'Mậu'), "bính, giáp, mậu. Điều hầu lấy bính làm đầu, nếu nhâm vượng kiêm cả dùng mậu.", 394),
    ("Kỷ", 11): (('Bính', 'Giáp', 'Mậu'), "bính, giáp, mậu. Cách chọn dụng thần giống tháng mười.", 394),
    ("Kỷ", 12): (('Bính', 'Giáp', 'Mậu'), "bính, giáp, mậu. Cách chọn dụng thần giống tháng mười.", 394),
    ("Canh", 1): (('Mậu', 'Giáp', 'Bính', 'Nhâm', 'Đinh'), "mậu, giáp, bính, nhâm, đinh. Hoả nhiều thổ năng, hoả thành cục thì chọn nhâm.", 394),
    ("Canh", 2): (('Đinh', 'Giáp', 'Bính', 'Canh'), "đinh, giáp, bính, canh. Không có đinh có thể dùng bính để thay.", 394),
    ("Canh", 3): (('Giáp', 'Đinh', 'Nhâm', 'Quý'), "giáp, đinh, nhâm, quý. Chi hoả vượng dùng quý, can hoả vượng thì dùng nhâm.", 394),
    ("Canh", 4): (('Nhâm', 'Bính', 'Đinh', 'Mậu'), "nhâm, bính, đinh, mậu. Các chi thành kim cục lấy đinh làm chính.", 394),
    ("Canh", 5): (('Nhâm', 'Quý'), "nhâm, quý. Người mà hoả vượng nhưng không có nhâm, quý thì có thể chọn mậu, kỉ.", 394),
    ("Canh", 6): (('Đinh', 'Giáp'), "đinh, giáp. Các chi thành thổ cục thì trước hết lấy giáp, sau đó mới lấy đinh.", 394),
    ("Canh", 7): (('Đinh', 'Giáp'), "đinh, giáp. Chuyên dùng đinh hoả, nếu không có giáp thì không được chọn ất.", 395),
    ("Canh", 8): (('Đinh', 'Giáp', 'Bính'), "đinh, giáp, bính. Nếu bính hoả không thấu chi thì có thể chọn tạm.", 395),
    ("Canh", 9): (('Giáp', 'Nhâm'), "giáp, nhâm. Người chọn nhâm thì kị gặp kỉ thổ.", 395),
    ("Canh", 10): (('Đinh', 'Bính'), "đinh, bính. Không có giáp có thể chọn giáp mộc.", 395),
    ("Canh", 11): (('Đinh', 'Giáp', 'Bính'), "đinh, giáp, bính. Không thể thiếu bính. Người thiếu bính là người rất tầm thường.", 395),
    ("Canh", 12): (('Bính', 'Đinh', 'Giáp'), "bính, đinh, giáp. Chọn dụng thần như tháng mười một.", 395),
    ("Tân", 1): (('Kỷ', 'Nhâm', 'Canh'), "kỉ, nhâm, canh. Chọn kỉ thổ sinh kim làm chính. Kỉ, nhâm không nên cạnh tranh nhau.", 395),
    ("Tân", 2): (('Nhâm', 'Giáp'), "nhâm, giáp. Kị đinh thấu can, chi.", 395),
    ("Tân", 3): (('Nhâm', 'Giáp'), "nhâm, giáp. Nếu bính, tân hợp thành thuỷ cục thì phải dùng cả bính.", 395),
    ("Tân", 4): (('Nhâm', 'Giáp', 'Quý'), "nhâm, giáp, quý. Người không có mậu là tốt nhất.", 395),
    ("Tân", 5): (('Nhâm', 'Kỷ', 'Quý'), "nhâm, kỉ, quý. Nhâm, kỉ không nên thiên vượng, không có nhâm thì dùng quý, kiêng dùng đinh.", 395),
    ("Tân", 6): (('Nhâm', 'Canh', 'Giáp'), "nhâm, canh, giáp. Kị thổ vượng.", 395),
    ("Tân", 7): (('Nhâm', 'Giáp', 'Mậu'), "nhâm, giáp, mậu. Nhâm thuỷ là tốt nhất, nếu không kị hỗn tạp thì chọn quý thuỷ.", 395),
    ("Tân", 8): (('Nhâm', 'Giáp', 'Đinh'), "nhâm, giáp, đinh. Nếu thổ thịnh trước hết cần chọn giáp, kim vượng nên chọn thêm cả đinh.", 395),
    ("Tân", 9): (('Nhâm', 'Giáp'), "nhâm giáp. Sợ hoả thổ vượng.", 395),
    ("Tân", 10): (('Nhâm', 'Bính'), "nhâm, bính. Là cách các kim thuỷ thuần khiết.", 395),
    ("Tân", 11): (('Bính', 'Mậu', 'Nhâm', 'Giáp'), "bính, mậu, nhâm, giáp. Bính không được thiếu, còn những can chi khác thì tuỳ đó mà chọn.", 395),
    ("Tân", 12): (('Bính', 'Mậu', 'Nhâm', 'Kỷ'), "bính, mậu, nhâm, kỉ. Bính không được thiếu, những can khác tuỳ đó mà chọn.", 395),
    ("Nhâm", 1): (('Canh', 'Bính', 'Mậu'), "canh, bính, mậu. Tỉ kiếp nhiều thì ưu tiên lấy mậu.", 395),
    ("Nhâm", 2): (('Mậu', 'Tân', 'Canh'), "mậu, tân, canh. Có nhiều cách cục thì cũng lấy mậu là tốt nhất.", 395),
    ("Nhâm", 3): (('Giáp', 'Canh', 'Bính'), "giáp, canh, bính. Nếu thành kim cục thì phải dùng cả bính nữa mới tốt.", 396),
    ("Nhâm", 4): (('Nhâm', 'Tân', 'Canh', 'Quý'), "nhâm, tân, canh, quý. Tỉ kiếp phục tàng ở canh tân.", 396),
    ("Nhâm", 5): (('Quý', 'Canh', 'Tân'), "quý, canh, tân. Kị đinh thấu can nào đó chế ngự quý.", 396),
    ("Nhâm", 6): (('Tân', 'Giáp'), "tân, giáp. Gặp thổ nhiều thì chọn giáp trước, thứ nữa mới đến tân.", 396),
    ("Nhâm", 7): (('Mậu', 'Đinh'), "mậu, đinh. Mậu phải đóng ở thìn tuất, đinh phải đóng ở ngọ tuất.", 396),
    ("Nhâm", 8): (('Giáp', 'Canh'), "giáp, canh. Nên chỉ có một ngôi thủy.", 396),
    ("Nhâm", 9): (('Giáp', 'Bính'), "giáp, bính, tuất. Người có hợp thì chọn bính trước, chọn giáp sau.", 396),
    ("Nhâm", 10): (('Mậu', 'Bính', 'Canh'), "mậu, bính, canh. Người mà mộc cục nhiều, nên chọn canh trước.", 396),
    ("Nhâm", 11): (('Mậu', 'Bính'), "mậu, bính. Cả hai không được thiếu cái nào.", 396),
    ("Nhâm", 12): (('Bính', 'Giáp', 'Đinh'), "bính, giáp, đinh. Thượng tuần chọn bính, hạ tuần chọn cả đinh và giáp.", 396),
    ("Quý", 1): (('Tân', 'Bính'), "tân, bính. Người không có tân thì chọn canh. Bính, canh đòi hỏi thế phải ngang nhau.", 396),
    ("Quý", 2): (('Canh', 'Tân'), "canh, tân. Ất, mão hợp với canh nên ưu tiên chọn tân.", 396),
    ("Quý", 3): (('Bính', 'Tân', 'Giáp'), "bính, tân, giáp. Thượng tuần chọn bính, hạ tuần chọn cả tân giáp, không được chọn đinh.", 396),
    ("Quý", 4): (('Tân',), "tân. Có thể chọn canh để thay.", 396),
    ("Quý", 5): (('Canh', 'Tân', 'Quý'), "canh, tân, quý. Kị gặp đinh hoả vượng.", 396),
    ("Quý", 6): (('Canh', 'Tân', 'Quý'), "canh, tân, quý. Cách chọn như tháng năm.", 396),
    ("Quý", 7): (('Đinh',), "đinh. Người có kim cục, đinh phải thông với ngọ, tuất, mùi.", 396),
    ("Quý", 8): (('Tân', 'Bính'), "tân, bính. Người mà cả hai đều có thì thuỷ ấm, kim ôn, nhưng không nên sát liền nhau mà cách một ngôi thì tốt.", 396),
    ("Quý", 9): (('Tân', 'Giáp', 'Quý', 'Nhâm'), "tân, giáp, quý, nhâm. Kị thổ thịnh.", 396),
    ("Quý", 10): (('Canh', 'Tân', 'Mậu', 'Đinh'), "canh, tân, mậu, đinh. Thuỷ nhiều thì chọn mậu trước, kim nhiều chọn đinh trước.", 396),
    ("Quý", 11): (('Bính', 'Tân'), "bính, tân. Bính không thể thiếu, thiếu thì sẽ thành tầm thường.", 396),
    ("Quý", 12): (('Bính', 'Đinh'), "bính, đinh. Nên sinh vào ban đêm. Người mà căn thông với (kỉ) ngọ, mùi, tuất thì quý, nếu có hoả cục thì cần có canh, tân.", 397),
}


_STEM_NORM_MAP: dict[str, str] = {
    unicodedata.normalize("NFC", s).casefold(): s
    for s in ("Giáp", "Ất", "Bính", "Đinh", "Mậu", "Kỷ", "Canh", "Tân", "Nhâm", "Quý")
}
_BRANCH_NORM_MAP: dict[str, str] = {
    unicodedata.normalize("NFC", b).casefold(): b for b in CHI_CUA_THANG
}
_BRANCH_NORM_MAP["tị"] = "Tỵ"


def tra_dieu_hau(can_ngay: str, chi_thang: str) -> dict | None:
    """Ô của bảng cho can ngày và chi tháng; None nếu không có."""
    if not isinstance(can_ngay, str) or not isinstance(chi_thang, str):
        return None
    can_ngay = _STEM_NORM_MAP.get(unicodedata.normalize("NFC", can_ngay).strip().casefold(), can_ngay)
    chi_thang = _BRANCH_NORM_MAP.get(unicodedata.normalize("NFC", chi_thang).strip().casefold(), chi_thang)
    if chi_thang not in CHI_CUA_THANG:
        return None
    thang = CHI_CUA_THANG.index(chi_thang) + 1
    o = BANG_DIEU_HAU.get((can_ngay, thang))
    if not o:
        return None
    return {"can_ngay": can_ngay, "thang": thang, "chi_thang": chi_thang, "cac_can": list(o[0]),
            "loi_sach": o[1], "trang": o[2], "nguon": NGUON}
