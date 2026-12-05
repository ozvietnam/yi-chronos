"""scripts/ci/stepclock.py — công cụ soát tay tìm test đỏ ngẫu nhiên vì đọc đồng hồ thật hai lần.

Công cụ không chạy trong cổng kiểm tra; các test này chỉ giữ cho nó còn dùng được: dựng một tệp test
mẫu trong thư mục tạm, chạy pytest thật với `-p stepclock`, rồi xem ca nào xanh, ca nào đỏ.
"""
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN_DIR = ROOT / "scripts" / "ci"

_SAMPLE = textwrap.dedent(
    '''
    import time
    from datetime import datetime, timezone


    def test_hai_lan_doc_cung_phut():
        truoc = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        sau = datetime.now(timezone.utc).replace(second=0, microsecond=0)
        assert truoc == sau


    def test_hai_lan_doc_cung_giay():
        assert int(time.time()) == int(time.time())


    def test_khong_doc_dong_ho():
        assert 1 + 1 == 2
    '''
)


def _run(tmp_path, mode, unit="60", k="1"):
    """Chạy tệp mẫu dưới plugin; trả (số ca xanh, tên các ca đỏ, số lần đọc đồng hồ của từng ca)."""
    case = tmp_path / f"{mode}-{unit}-{k}"
    case.mkdir()
    (case / "test_mau.py").write_text(_SAMPLE, encoding="utf-8")
    reads_file = case / "reads.json"
    report = case / "report.xml"
    env = {name: value for name, value in os.environ.items() if name != "PYTEST_ADDOPTS"}
    env.update(
        PYTHONPATH=str(PLUGIN_DIR), PYTHONDONTWRITEBYTECODE="1", YI_STEP_PREIMPORT="0",
        YI_STEP_MODE=mode, YI_STEP_UNIT=unit, YI_STEP_K=k, YI_STEP_OUT=str(reads_file),
    )
    run = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "stepclock", "-p", "no:cacheprovider",
         f"--basetemp={case / 'tmp'}", f"--junitxml={report}", "test_mau.py"],
        cwd=case, env=env, capture_output=True, text=True, timeout=120,
    )
    assert report.exists(), f"pytest không chạy tới nơi:\n{run.stdout}\n{run.stderr}"
    import xml.etree.ElementTree as ET

    cases = ET.parse(report).getroot().iter("testcase")
    outcome = {c.get("name"): (c.find("failure") is None and c.find("error") is None) for c in cases}
    assert len(outcome) == 3, outcome
    reads = {key.split("::")[-1]: value for key, value in json.loads(reads_file.read_text(encoding="utf-8")).items()}
    failed = sorted(name for name, ok in outcome.items() if not ok)
    return sum(outcome.values()), failed, reads


def test_count_mode_changes_nothing_and_counts_clock_reads(tmp_path):
    _, failed, reads = _run(tmp_path, "count")
    # Chế độ count để đồng hồ THẬT chạy: hai ca mẫu so hai lần đọc có thể đỏ nếu đồng hồ thật vừa sang
    # giây/phút giữa hai lần đọc — đúng loại chập chờn công cụ này đi tìm. Chỉ khẳng định ca không đọc
    # đồng hồ thì xanh, và số lần đọc đếm đúng.
    assert "test_khong_doc_dong_ho" not in failed
    assert reads == {"test_hai_lan_doc_cung_phut": 2, "test_hai_lan_doc_cung_giay": 2, "test_khong_doc_dong_ho": 0}


def test_once_mode_puts_a_minute_boundary_between_the_first_two_reads(tmp_path):
    passed, failed, _ = _run(tmp_path, "once", unit="60", k="1")
    # sang phút mới thì cũng sang giây mới → cả hai ca so hai lần đọc đều đỏ; ca không đọc đồng hồ vẫn xanh
    assert failed == ["test_hai_lan_doc_cung_giay", "test_hai_lan_doc_cung_phut"]
    assert passed == 1


def test_once_mode_at_second_granularity_catches_the_same_second_assumption(tmp_path):
    _, failed, _ = _run(tmp_path, "once", unit="1", k="1")
    # mốc giây chỉ trùng mốc phút 1 lần trong 60 → không khẳng định gì về ca "cùng phút"
    assert "test_hai_lan_doc_cung_giay" in failed
    assert "test_khong_doc_dong_ho" not in failed


def test_once_mode_k_reads_stay_before_the_boundary(tmp_path):
    passed, failed, _ = _run(tmp_path, "once", unit="60", k="2")
    assert (passed, failed) == (3, [])                # mỗi ca chỉ đọc 2 lần, cả hai đều trước mốc


def test_every_mode_puts_each_read_in_a_new_unit(tmp_path):
    _, failed, _ = _run(tmp_path, "every", unit="60")
    assert failed == ["test_hai_lan_doc_cung_giay", "test_hai_lan_doc_cung_phut"]
