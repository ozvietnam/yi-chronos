# Vendored Dependencies — engine/ky_mon

## kinqimen 0.0.6.6

- **Source**: https://github.com/kentang2017/kinqimen
- **PyPI**: https://pypi.org/project/kinqimen/
- **Author**: kentang2017
- **License**: MIT
- **Vendored on**: 2026-05-27 (YI-Chronos commit batch)

### Why vendored

1. Original package has bug `import config` (Python 2 style, không namespaced) → fail Python 3.x import. Vendoring cho phép patch local mà không touch upstream.
2. Original package declares `ephem` dependency mà `ephem` chưa build được trên Python 3.14 Mac M-series. Vendored copy chạy được `--no-deps`.

### Local patches applied

- `kinqimen.py` line 9: `import config` → `from . import config`
- `config.py` (24/12/2026, ADR-0039): trụ năm, trụ tháng và tiết khí lấy ở `core/tiet_khi.py`, theo đúng phút giao tiết và giờ Việt Nam.
  Bản gốc đổi trụ tháng từ đầu ngày, và so giờ nhập với giờ Bắc Kinh nên tiết khí (kéo theo cục) đổi trễ một giờ.
  Đã bỏ phần dò kinh độ Mặt trời bằng `ephem`, `find_lunar_month`, `lunar_date_d` vì không còn ai gọi.
- `config.py`, `kinqimen.py` (24/12/2026, ADR-0039 bổ sung 2): `pan_minute` lập cả bàn bằng MỘT cục (dương 1, 7, 4; âm 9, 3, 6 theo chi giờ)
  như bản tác giả sửa năm 2026; bản cũ trộn hai cục nên báo lỗi ở chừng 18% thời điểm. Can thiên bàn đi theo sao (`thien_ban`), thay hai hàm
  xoay vòng cũ; ô trung cung không còn bỏ trống. Đã bỏ tham số `option` của bàn theo khắc và các hàm mồ côi.
- Added `__init__.py` to expose `Qimen` class
- Removed `__pycache__/`

### Usage

```python
from engine.ky_mon.vendored.kinqimen import Qimen
qm = Qimen(year, month, day, hour, minute)
result = qm.pan(1)  # Chabu method, returns structured dict
```

Wrapped by `engine.ky_mon.cast` (TQ→Việt translation + paradigm enforcement).
