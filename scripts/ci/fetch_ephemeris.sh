#!/usr/bin/env bash
# Tải tệp thiên văn DE440s (~32 MB) của NASA/JPL về data/ephemeris/ — dùng khi kho đệm của
# GitHub Actions trống (lượt đầu trên một nhánh, hoặc sau 7 ngày không ai chạy).
#
# Vì sao không để skyfield tự tải: nó tải GIỮA lúc chạy test và không giới hạn thời gian. NASA
# chậm hay không vào được là cổng đỏ với 4 test hỏng trông như lỗi code; treo thì giữ luôn khoá
# deploy. Ở đây lỗi mạng hiện đúng tên, có thử lại, và tệp được kiểm mã băm trước khi dùng.
#
# Chạy tay cũng được (đã có tệp đúng thì thoát ngay):  bash scripts/ci/fetch_ephemeris.sh
set -euo pipefail
cd "$(dirname "$0")/../.."

URL="https://ssd.jpl.nasa.gov/ftp/eph/planets/bsp/de440s.bsp"
DEST="data/ephemeris/de440s.bsp"
# Mã băm của bản NASA phát hành (32.726.016 byte). Tệp này là sản phẩm cố định; nếu NASA phát
# hành lại thì bước này đỏ với thông báo rõ — đối chiếu rồi cập nhật mã băm.
SHA256="c1c7feeab882263fc493a9d5a5b2ddd71b54826cdf65d8d17a76126b260a49f2"
PY="${PYTHON:-python3}"

sha_of() {
  "$PY" - "$1" <<'PYEOF'
import hashlib
import sys

digest = hashlib.sha256()
with open(sys.argv[1], "rb") as handle:
    for chunk in iter(lambda: handle.read(1 << 20), b""):
        digest.update(chunk)
print(digest.hexdigest())
PYEOF
}

if [ -f "$DEST" ] && [ "$(sha_of "$DEST")" = "$SHA256" ]; then
  echo "ephemeris: đã có $DEST, đúng mã băm — không tải lại"
  exit 0
fi

mkdir -p "$(dirname "$DEST")"
echo "ephemeris: tải $URL"
# Mỗi lần thử tối đa 4 phút; thử lại 5 lần cho mọi loại lỗi (kể cả đứt giữa chừng).
if ! curl -fL --retry 5 --retry-all-errors --retry-delay 5 --connect-timeout 20 --max-time 240 \
     -o "$DEST.part" "$URL"; then
  rm -f "$DEST.part"
  echo "::error::không tải được ephemeris từ NASA ($URL) — lỗi mạng phía NASA/GitHub, không phải lỗi code. Bấm chạy lại lượt này."
  exit 1
fi

GOT="$(sha_of "$DEST.part")"
if [ "$GOT" != "$SHA256" ]; then
  rm -f "$DEST.part"
  echo "::error::ephemeris tải về có mã băm $GOT, khác mã băm đã ghi ($SHA256) — tải hỏng, hoặc NASA đã phát hành lại tệp (đối chiếu rồi cập nhật SHA256 trong scripts/ci/fetch_ephemeris.sh)."
  exit 1
fi
mv "$DEST.part" "$DEST"
echo "ephemeris: tải xong, đúng mã băm"
