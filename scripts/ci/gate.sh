#!/usr/bin/env bash
# Cổng kiểm tra — phải xanh thì mới được build image và đưa lên máy chủ thật.
#
# MỘT chỗ định nghĩa, hai nơi gọi: .github/workflows/ci.yml (mỗi PR / nhánh) và
# .github/workflows/deploy.yml (trước khi build). Chạy tay trên máy cũng được:
#     bash scripts/ci/gate.sh              # dùng `python` đang có trên PATH
#     PYTHON=.venv/bin/python3 bash scripts/ci/gate.sh
#
# Trên CI (`CI=true`) cổng nghiêm hơn chạy tay ở ba điểm: bắt buộc đã build webapp, cấm test bị
# bỏ qua (skip), và chạy thêm bước khởi động thật. Muốn chạy bước khởi động thật trên máy mình:
#     YI_GATE_REAL_STARTUP=1 PYTHON=.venv/bin/python3 bash scripts/ci/gate.sh
set -euo pipefail
cd "$(dirname "$0")/../.."

PY="${PYTHON:-python}"
LIST="tests/gate_files.txt"
# Số tệp trong danh sách — PHẢI khớp đúng. Thêm hay bớt một tệp thì sửa con số này trong cùng
# commit: đổi con số là thao tác có chủ đích, còn danh sách bị cắt cụt hay rụng vài dòng do gộp
# nhánh thì bị chặn ngay (trước đây để sàn 80 cho 88 tệp → rụng 8 tệp, 66 test, cổng vẫn xanh).
EXPECTED_FILES=303

# Trên CI bắt buộc đã build webapp: các test tích hợp về tệp tĩnh (trong đó có test chặn đọc
# tệp ngoài thư mục web) tự bỏ qua khi thiếu dist — bỏ qua lặng lẽ trên CI nghĩa là không ai
# kiểm. Chạy tay trên máy thì không ép.
if [ "${CI:-}" = "true" ] && [ ! -f client/webapp/dist/index.html ]; then
  echo "::error::chưa build webapp (thiếu client/webapp/dist/index.html) — chạy 'npm ci && npm run build' trước cổng"
  exit 1
fi

echo "── [1/3] Khởi động thử: import api.main (bắt NameError/ImportError lúc boot — sự cố 31/07) ──"
"$PY" -c "from api.main import app; print('boot OK —', len(app.openapi()['paths']), 'đường dẫn API')"

echo "── [2/3] Bộ test cổng (danh sách: $LIST) ──"
if [ ! -s "$LIST" ]; then
  echo "::error::$LIST không tồn tại hoặc rỗng"
  exit 1
fi
# Mỗi dòng phải là MỘT tệp test đang tồn tại, không lặp. Các dòng được đưa nguyên cho pytest, nên
# một tuỳ chọn (`--co`, `-k …`, `--deselect=…`) hay một node-id (`tệp::test`) lọt vào đây sẽ làm
# cổng xanh trong khi số test thực chạy co lại — có khi bằng không — mà phép đếm tệp vẫn qua.
FILES=()
while IFS= read -r line; do
  case "$line" in
    tests/test_*.py) ;;
    *)
      echo "::error::$LIST: dòng không phải một tệp test (tests/test_*.py): '$line'"
      exit 1
      ;;
  esac
  if [ ! -f "$line" ]; then
    echo "::error::$LIST: không có tệp '$line'"
    exit 1
  fi
  FILES+=("$line")
done < <(grep -vE '^[[:space:]]*(#|$)' "$LIST" || true)
DUPLICATES="$(printf '%s\n' "${FILES[@]:-}" | sort | uniq -d)"
if [ -n "$DUPLICATES" ]; then
  echo "::error::$LIST có dòng lặp (pytest chỉ chạy một lần nhưng phép đếm tính hai): $DUPLICATES"
  exit 1
fi
if [ "${#FILES[@]}" -ne "$EXPECTED_FILES" ]; then
  echo "::error::$LIST có ${#FILES[@]} tệp nhưng scripts/ci/gate.sh ghi EXPECTED_FILES=303$EXPECTED_FILES — danh sách bị cắt nhầm? Nếu thêm/bớt tệp có chủ đích thì sửa EXPECTED_FILES trong cùng commit."
  exit 1
fi
echo "${#FILES[@]} tệp test"

REPORT_DIR="$(mktemp -d)"
trap 'rm -rf "$REPORT_DIR"' EXIT
REPORT="$REPORT_DIR/gate-junit.xml"
"$PY" -m pytest -q --tb=short -rs --junitxml="$REPORT" "${FILES[@]}"

# pytest "xanh" chưa đủ — đọc lại báo cáo để chặn hai kiểu xanh giả:
#  * Tệp trong danh sách mà không chạy test nào (test bị đổi tên nên không được nhận, hoặc bị loại
#    bằng `-k`/`--deselect` qua pytest.ini hay PYTEST_ADDOPTS): tệp đó coi như đã rời cổng.
#  * Test bị bỏ qua (skip). Trên CI mọi điều kiện đều có đủ (đã build webapp, Linux có fork và
#    symlink), nên một test bị bỏ qua ở đó nghĩa là một phần cổng không còn kiểm gì.
"$PY" - "$REPORT" "${CI:-}" "${FILES[@]}" <<'PYEOF'
import sys
import xml.etree.ElementTree as ET

report, on_ci, files = sys.argv[1], sys.argv[2] == "true", sys.argv[3:]
root = ET.parse(report).getroot()
cases = list(root.iter("testcase"))
ran_modules = {case.get("classname") or "" for case in cases}


def ran_a_test(path):
    module = path[: -len(".py")].replace("/", ".")      # tests/test_x.py → tests.test_x
    return any(name == module or name.startswith(module + ".") for name in ran_modules)


idle = [path for path in files if not ran_a_test(path)]
if idle:
    print(f"::error::{len(idle)} tệp trong danh sách cổng không chạy test nào:")
    for path in idle:
        print("  -", path)
    sys.exit(1)

skipped = [
    f"{case.get('classname')}::{case.get('name')} — {(node.get('message') or '').strip()}"
    for case in cases
    for node in case.findall("skipped")
    if node.get("type") != "pytest.xfail"      # xfail là kỳ vọng đã khai báo, không phải bỏ qua
]
print(f"cổng: {len(cases)} test, {len(skipped)} bị bỏ qua")
if skipped and on_ci:
    print(f"::error::{len(skipped)} test của cổng bị bỏ qua trên CI — cổng không còn kiểm phần đó:")
    for line in skipped:
        print("  -", line)
    sys.exit(1)
PYEOF

# Bước 1 chỉ import; không test nào chạy chuỗi khởi động thật (lifespan: tạo bảng, bật WAL, gieo
# dữ liệu mẫu). Bước này chạy đúng chuỗi đó — hỏng ở đây nghĩa là gunicorn sẽ không lên trên máy
# chủ. Chỉ chạy trên CI (máy dùng một lần) vì nó GHI vào các DB trong data/; chạy tay phải tự bật.
if [ "${CI:-}" = "true" ] || [ "${YI_GATE_REAL_STARTUP:-}" = "1" ]; then
  echo "── [3/3] Khởi động thật: chạy lifespan rồi hỏi /api/health ──"
  "$PY" - <<'PYEOF'
from fastapi.testclient import TestClient

from api.main import app

with TestClient(app) as client:          # `with` = chạy lifespan thật (startup + shutdown)
    response = client.get("/api/health")
assert response.status_code == 200, f"/api/health trả {response.status_code}: {response.text[:300]}"
assert response.json().get("status") == "ok", response.text[:300]
print("khởi động thật OK — /api/health:", response.json())
PYEOF
else
  echo "── [3/3] Khởi động thật: bỏ qua khi chạy tay (đặt YI_GATE_REAL_STARTUP=1 để chạy; bước này ghi vào data/) ──"
fi
