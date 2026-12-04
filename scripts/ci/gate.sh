#!/usr/bin/env bash
# Cổng kiểm tra — phải xanh thì mới được build image và đưa lên máy chủ thật.
#
# MỘT chỗ định nghĩa, hai nơi gọi: .github/workflows/ci.yml (mỗi PR / nhánh) và
# .github/workflows/deploy.yml (trước khi build). Chạy tay trên máy cũng được:
#     bash scripts/ci/gate.sh              # dùng `python` đang có trên PATH
#     PYTHON=.venv/bin/python3 bash scripts/ci/gate.sh
set -euo pipefail
cd "$(dirname "$0")/../.."

PY="${PYTHON:-python}"
LIST="tests/gate_files.txt"
# Danh sách hiện có 87 tệp. Con số dưới đây chỉ để bắt trường hợp tệp bị cắt cụt hay ghi đè
# nhầm (khi đó pytest không nhận tệp nào và sẽ lặng lẽ chạy sai phạm vi) — không nhằm cấm bớt
# một vài tệp có chủ đích.
MIN_FILES=80

# Trên CI bắt buộc đã build webapp: các test tích hợp về tệp tĩnh (trong đó có test chặn đọc
# tệp ngoài thư mục web) tự bỏ qua khi thiếu dist — bỏ qua lặng lẽ trên CI nghĩa là không ai
# kiểm. Chạy tay trên máy thì không ép.
if [ "${CI:-}" = "true" ] && [ ! -f client/webapp/dist/index.html ]; then
  echo "::error::chưa build webapp (thiếu client/webapp/dist/index.html) — chạy 'npm ci && npm run build' trước cổng"
  exit 1
fi

echo "── [1/2] Khởi động thử: import api.main (bắt NameError/ImportError lúc boot — sự cố 31/07) ──"
"$PY" -c "from api.main import app; print('boot OK —', len(app.openapi()['paths']), 'đường dẫn API')"

echo "── [2/2] Bộ test cổng (danh sách: $LIST) ──"
if [ ! -s "$LIST" ]; then
  echo "::error::$LIST không tồn tại hoặc rỗng"
  exit 1
fi
FILES=()
while IFS= read -r line; do
  FILES+=("$line")
done < <(grep -vE '^[[:space:]]*(#|$)' "$LIST" || true)
if [ "${#FILES[@]}" -lt "$MIN_FILES" ]; then
  echo "::error::$LIST chỉ còn ${#FILES[@]} tệp (tối thiểu $MIN_FILES) — danh sách bị cắt nhầm?"
  exit 1
fi
echo "${#FILES[@]} tệp test"
"$PY" -m pytest -q --tb=short "${FILES[@]}"
