#!/usr/bin/env python3
"""Benchmark chịu tải cục bộ 20× đồng thời (mặc định 20 luồng × 10 lượt = 200 req/tuyến).

Chỉ dùng để đo cục bộ trên máy phát triển (loopback) hoặc máy đích do người vận hành chỉ
định rõ bằng ``--allow-non-local``. Tự dựng ``uvicorn`` cục bộ nhiều worker khi không truyền
``--base-url`` và luôn dọn sạch tiến trình con + SQLite tạm khi thoát.

Ví dụ:
    python3 scripts/bench_load_20x_2027.py
    python3 scripts/bench_load_20x_2027.py --workers 2 --concurrency 20 --rounds 10 --assert-p95 400
    python3 scripts/bench_load_20x_2027.py --base-url http://127.0.0.1:8765 --assert-p95 400
"""
from __future__ import annotations

import argparse
import concurrent.futures
import http.client
import json
import math
import os
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8765
DEFAULT_WORKERS = 2
DEFAULT_CONCURRENCY = 20
DEFAULT_ROUNDS = 10
DEFAULT_WARMUP = 1
DEFAULT_ASSERT_P95_MS = 400.0
DEFAULT_TIMEOUT_SEC = 30.0

LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


@dataclass(frozen=True)
class EndpointSpec:
    name: str
    method: str
    path: str
    body: dict[str, Any] | None = None
    distinct_client_header: bool = False


ENDPOINTS: tuple[EndpointSpec, ...] = (
    EndpointSpec(
        name="GET /api/health",
        method="GET",
        path="/api/health",
    ),
    EndpointSpec(
        name="GET /api/library/restored-books/list",
        method="GET",
        path="/api/library/restored-books/list",
    ),
    EndpointSpec(
        name="GET /api/tu-vi/luu-nien-12-thang",
        method="GET",
        path="/api/tu-vi/luu-nien-12-thang?at=1990-05-15T10:30&gender=nam&year=2027",
    ),
    EndpointSpec(
        name="POST /api/cross-paradigm/tong-van-2027",
        method="POST",
        path="/api/cross-paradigm/tong-van-2027",
        body={
            "birth_datetime_local": "1990-05-15T10:30:00",
            "gender": "nam",
        },
        distinct_client_header=True,
    ),
    EndpointSpec(
        name="GET /api/wiki-12-tang/overview",
        method="GET",
        path="/api/wiki-12-tang/overview",
    ),
    EndpointSpec(
        name="GET /api/yi-wiki/case-studies",
        method="GET",
        path="/api/yi-wiki/case-studies",
    ),
)


@dataclass
class EndpointResult:
    name: str
    n: int
    err: int
    err_5xx: int
    err_429: int
    err_4xx: int
    err_net: int
    p50_ms: float
    p95_ms: float
    max_ms: float
    warmup_ms: list[float] = field(default_factory=list)
    sample_errors: list[str] = field(default_factory=list)


def percentile(values: list[float], pct: float) -> float:
    """Tính phân vị tuyến tính (inclusive) trên danh sách đã có ít nhất 1 phần tử."""
    if not values:
        return 0.0
    ordered = sorted(values)
    if len(ordered) == 1:
        return ordered[0]
    rank = (pct / 100.0) * (len(ordered) - 1)
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return ordered[lo]
    weight = rank - lo
    return ordered[lo] + (ordered[hi] - ordered[lo]) * weight


def is_loopback_url(base_url: str) -> bool:
    parsed = urllib.parse.urlparse(base_url)
    scheme = (parsed.scheme or "").strip().lower()
    host = (parsed.hostname or "").strip().lower()
    return scheme in {"http", "https"} and host in LOOPBACK_HOSTS


def find_free_port(host: str = DEFAULT_HOST) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _make_connection(
    scheme: str,
    host: str,
    port: int,
    timeout: float,
) -> http.client.HTTPConnection:
    if scheme == "https":
        return http.client.HTTPSConnection(host, port, timeout=timeout)
    return http.client.HTTPConnection(host, port, timeout=timeout)


def _send_once(
    conn_holder: threading.local,
    scheme: str,
    host: str,
    port: int,
    spec: EndpointSpec,
    timeout: float,
    caller_id: str | None = None,
) -> tuple[int, float, str | None]:
    headers: dict[str, str] = {"Accept": "application/json", "Connection": "keep-alive"}
    payload: bytes | None = None
    if spec.body is not None:
        payload = json.dumps(spec.body, separators=(",", ":")).encode("utf-8")
        headers["Content-Type"] = "application/json"
    if caller_id:
        headers["X-Forwarded-For"] = caller_id

    t0 = time.perf_counter()
    for attempt in range(2):
        conn: http.client.HTTPConnection | None = getattr(conn_holder, "conn", None)
        if conn is None:
            conn = _make_connection(scheme, host, port, timeout)
            conn_holder.conn = conn
        try:
            conn.request(spec.method, spec.path, body=payload, headers=headers)
            resp = conn.getresponse()
            resp.read()
            status = resp.status
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            if resp.will_close:
                try:
                    conn.close()
                finally:
                    conn_holder.conn = None
            if status >= 400:
                return status, elapsed_ms, f"HTTP {status}"
            return status, elapsed_ms, None
        except (http.client.RemoteDisconnected, BrokenPipeError, ConnectionResetError) as exc:
            try:
                conn.close()
            except OSError:
                pass
            conn_holder.conn = None
            if attempt == 1:
                elapsed_ms = (time.perf_counter() - t0) * 1000.0
                return 0, elapsed_ms, f"{type(exc).__name__}: {exc}"
        except Exception as exc:
            try:
                conn.close()
            except OSError:
                pass
            conn_holder.conn = None
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return 0, elapsed_ms, f"{type(exc).__name__}: {exc}"
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    return 0, elapsed_ms, "unknown error"


def wait_for_health(base_url: str, timeout_sec: float = 60.0) -> None:
    parsed = urllib.parse.urlparse(base_url)
    scheme = parsed.scheme or "http"
    host = parsed.hostname or DEFAULT_HOST
    port = parsed.port or (443 if scheme == "https" else 80)
    deadline = time.monotonic() + timeout_sec
    last_err = ""
    while time.monotonic() < deadline:
        conn = None
        try:
            conn = _make_connection(scheme, host, port, timeout=3.0)
            conn.request("GET", "/api/health")
            resp = conn.getresponse()
            resp.read()
            if resp.status == 200:
                return
            last_err = f"HTTP {resp.status}"
        except Exception as exc:
            last_err = f"{type(exc).__name__}: {exc}"
        finally:
            if conn is not None:
                try:
                    conn.close()
                except OSError:
                    pass
        time.sleep(0.25)
    raise RuntimeError(f"Server chưa sẵn sàng sau {timeout_sec:.0f}s tại {base_url}: {last_err}")


def benchmark_endpoint(
    base_url: str,
    spec: EndpointSpec,
    *,
    concurrency: int,
    rounds: int,
    warmup: int,
    timeout: float,
    simulate_distinct_clients: bool,
) -> EndpointResult:
    parsed = urllib.parse.urlparse(base_url)
    scheme = parsed.scheme or "http"
    host = parsed.hostname or DEFAULT_HOST
    port = parsed.port or (443 if scheme == "https" else 80)
    total = concurrency * rounds

    warmup_holder = threading.local()
    warmup_ms: list[float] = []
    for idx in range(max(0, warmup)):
        cid = f"bench-warmup-{idx}" if (simulate_distinct_clients and spec.distinct_client_header) else None
        _, elapsed, _ = _send_once(warmup_holder, scheme, host, port, spec, timeout, caller_id=cid)
        warmup_ms.append(round(elapsed, 2))
    wconn = getattr(warmup_holder, "conn", None)
    if wconn is not None:
        try:
            wconn.close()
        except OSError:
            pass

    thread_local = threading.local()
    conns: list[http.client.HTTPConnection] = []
    conns_lock = threading.Lock()

    def _run_one(req_idx: int) -> tuple[int, float, str | None]:
        prev = getattr(thread_local, "conn", None)
        cid = f"bench-vu-{req_idx}" if (simulate_distinct_clients and spec.distinct_client_header) else None
        status, elapsed, err_msg = _send_once(thread_local, scheme, host, port, spec, timeout, caller_id=cid)
        curr = getattr(thread_local, "conn", None)
        if curr is not None and curr is not prev:
            with conns_lock:
                conns.append(curr)
        return status, elapsed, err_msg

    latencies: list[float] = []
    err_5xx = 0
    err_429 = 0
    err_4xx = 0
    err_net = 0
    sample_errors: list[str] = []

    try:
        with concurrent.futures.ThreadPoolExecutor(max_workers=concurrency) as pool:
            futures = [pool.submit(_run_one, i) for i in range(total)]
            for fut in concurrent.futures.as_completed(futures):
                status, elapsed, err_msg = fut.result()
                latencies.append(elapsed)
                if status == 0:
                    err_net += 1
                elif 500 <= status <= 599:
                    err_5xx += 1
                elif status == 429:
                    err_429 += 1
                elif status >= 400:
                    err_4xx += 1
                if err_msg and len(sample_errors) < 5:
                    sample_errors.append(err_msg)
    finally:
        for conn in conns:
            try:
                conn.close()
            except OSError:
                pass

    err_total = err_5xx + err_429 + err_4xx + err_net
    return EndpointResult(
        name=spec.name,
        n=len(latencies),
        err=err_total,
        err_5xx=err_5xx,
        err_429=err_429,
        err_4xx=err_4xx,
        err_net=err_net,
        p50_ms=round(percentile(latencies, 50.0), 2),
        p95_ms=round(percentile(latencies, 95.0), 2),
        max_ms=round(max(latencies) if latencies else 0.0, 2),
        warmup_ms=warmup_ms,
        sample_errors=sample_errors,
    )


def format_table(results: list[EndpointResult]) -> str:
    header = "endpoint | n | err | p50_ms | p95_ms | max_ms"
    sep = "--- | ---: | ---: | ---: | ---: | ---:"
    lines = [header, sep]
    for r in results:
        lines.append(
            f"{r.name} | {r.n} | {r.err} | {r.p50_ms:.2f} | {r.p95_ms:.2f} | {r.max_ms:.2f}"
        )
    return "\n".join(lines)


def evaluate_results(results: list[EndpointResult], assert_p95_ms: float | None) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    for r in results:
        if r.err_5xx > 0 or r.err_net > 0:
            reasons.append(
                f"{r.name}: có {r.err_5xx} lỗi 5xx, {r.err_net} lỗi mạng (mẫu: {r.sample_errors})"
            )
        if r.err_4xx > 0:
            reasons.append(f"{r.name}: có {r.err_4xx} lỗi 4xx (mẫu: {r.sample_errors})")
        if r.err_429 > 0:
            reasons.append(f"{r.name}: có {r.err_429} lỗi 429 (rate-limit)")
        if assert_p95_ms is not None and r.p95_ms >= assert_p95_ms:
            reasons.append(f"{r.name}: p95={r.p95_ms:.2f}ms >= {assert_p95_ms:.2f}ms")
    return (len(reasons) == 0), reasons


def _stop_process(proc: subprocess.Popen[bytes]) -> None:
    if proc.poll() is not None:
        return
    try:
        if os.name == "posix":
            os.killpg(os.getpgid(proc.pid), signal.SIGTERM)
        else:
            proc.terminate()
    except ProcessLookupError:
        return
    try:
        proc.wait(timeout=10)
    except subprocess.TimeoutExpired:
        try:
            if os.name == "posix":
                os.killpg(os.getpgid(proc.pid), signal.SIGKILL)
            else:
                proc.kill()
        except ProcessLookupError:
            pass
        proc.wait(timeout=5)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Benchmark chịu tải cục bộ 20× đồng thời cho 6 tuyến lõi YI-Chronos."
    )
    parser.add_argument(
        "--base-url",
        default=None,
        help="URL máy chủ đang chạy sẵn (vd http://127.0.0.1:8765). Bỏ trống để tự chạy uvicorn cục bộ.",
    )
    parser.add_argument(
        "--allow-non-local",
        action="store_true",
        help="Cho phép trỏ --base-url ra ngoài loopback (mặc định chặn để tránh bắn tải lên production).",
    )
    parser.add_argument("--workers", type=int, default=DEFAULT_WORKERS, help="Số worker uvicorn tạm (mặc định 2).")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="Cổng uvicorn tạm (0 để chọn tự động).")
    parser.add_argument("--concurrency", type=int, default=DEFAULT_CONCURRENCY, help="Số luồng đồng thời.")
    parser.add_argument("--rounds", type=int, default=DEFAULT_ROUNDS, help="Số lượt mỗi luồng (tổng = concurrency × rounds).")
    parser.add_argument("--warmup", type=int, default=DEFAULT_WARMUP, help="Số request warm-up mỗi tuyến trước khi đo.")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SEC, help="Timeout HTTP mỗi request (giây).")
    parser.add_argument(
        "--assert-p95",
        type=float,
        default=DEFAULT_ASSERT_P95_MS,
        help="Ngưỡng p95 (ms) bắt buộc < giá trị này để trả exit 0 (mặc định 400).",
    )
    parser.add_argument(
        "--no-distinct-clients",
        action="store_true",
        help="Không gắn X-Forwarded-For giả lập người dùng riêng trên loopback cho tuyến có rate-limit.",
    )
    parser.add_argument(
        "--only",
        default=None,
        help="Lọc chạy một phần các tuyến theo chuỗi con tên (ngăn cách bằng dấu phẩy).",
    )
    parser.add_argument(
        "--json-out",
        default=None,
        help="Đường dẫn file JSON tuỳ chọn để lưu kết quả thô.",
    )
    parser.add_argument(
        "--python",
        default=sys.executable,
        help="Trình thông dịch Python để chạy uvicorn tạm.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    if args.concurrency < 1 or args.rounds < 1:
        print("concurrency và rounds phải >= 1", file=sys.stderr)
        return 2

    specs = list(ENDPOINTS)
    if args.only:
        filters = [tok.strip().lower() for tok in args.only.split(",") if tok.strip()]
        specs = [s for s in specs if any(f in s.name.lower() for f in filters)]
        if not specs:
            print(f"Không khớp tuyến nào với --only={args.only!r}", file=sys.stderr)
            return 2

    base_url = args.base_url
    if base_url and not is_loopback_url(base_url) and not args.allow_non_local:
        print(
            f"Từ chối chạy tải vào địa chỉ không phải loopback ({base_url}). "
            "Chỉ dùng --allow-non-local khi có phê duyệt rõ ràng.",
            file=sys.stderr,
        )
        return 2

    simulate_distinct = (not args.no_distinct_clients) and (
        base_url is None or is_loopback_url(base_url)
    )

    proc: subprocess.Popen[bytes] | None = None
    tmp_ctx: tempfile.TemporaryDirectory[str] | None = None
    log_file = None
    try:
        if base_url is None:
            port = find_free_port(DEFAULT_HOST) if args.port == 0 else args.port
            base_url = f"http://{DEFAULT_HOST}:{port}"
            tmp_ctx = tempfile.TemporaryDirectory(prefix="yi_bench_20x_")
            tmp_dir = Path(tmp_ctx.name)
            db_path = tmp_dir / "bench.sqlite3"
            log_path = tmp_dir / "uvicorn.log"
            log_file = open(log_path, "wb")
            env = os.environ.copy()
            env.setdefault("PYTHONPATH", str(REPO_ROOT))
            env["YI_CHRONOS_DATABASE_URL"] = f"sqlite:///{db_path}"
            env["YI_PROJECT_ROOT"] = str(REPO_ROOT)
            # Tránh chờ timeout 300ms khi Redis cục bộ không bật.
            env.setdefault("REDIS_URL", "")
            env.setdefault("CELERY_BROKER_URL", "")
            cmd = [
                args.python,
                "-m",
                "uvicorn",
                "api.main:app",
                "--host",
                DEFAULT_HOST,
                "--port",
                str(port),
                "--workers",
                str(max(1, args.workers)),
                "--log-level",
                "warning",
            ]
            print(f"Khởi động uvicorn tạm: {base_url} (workers={max(1, args.workers)}) ...", flush=True)
            proc = subprocess.Popen(
                cmd,
                cwd=str(REPO_ROOT),
                env=env,
                stdout=log_file,
                stderr=subprocess.STDOUT,
                start_new_session=(os.name == "posix"),
            )
            wait_for_health(base_url, timeout_sec=90.0)
        else:
            wait_for_health(base_url, timeout_sec=15.0)

        results: list[EndpointResult] = []
        for spec in specs:
            res = benchmark_endpoint(
                base_url,
                spec,
                concurrency=args.concurrency,
                rounds=args.rounds,
                warmup=args.warmup,
                timeout=args.timeout,
                simulate_distinct_clients=simulate_distinct,
            )
            results.append(res)

        print()
        print(format_table(results))
        print()

        for r in results:
            if r.warmup_ms:
                print(f"[warmup] {r.name}: {r.warmup_ms} ms")
            if r.err:
                print(
                    f"[errors] {r.name}: 5xx={r.err_5xx}, 429={r.err_429}, "
                    f"4xx={r.err_4xx}, net={r.err_net}, sample={r.sample_errors}"
                )

        if args.json_out:
            out_path = Path(args.json_out)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            payload = {
                "base_url": base_url,
                "workers": args.workers if proc is not None else None,
                "concurrency": args.concurrency,
                "rounds": args.rounds,
                "warmup": args.warmup,
                "assert_p95_ms": args.assert_p95,
                "simulate_distinct_clients": simulate_distinct,
                "results": [r.__dict__ for r in results],
            }
            out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        ok, reasons = evaluate_results(results, args.assert_p95)
        if not ok:
            print("\nKHÔNG ĐẠT:", file=sys.stderr)
            for reason in reasons:
                print(f"  - {reason}", file=sys.stderr)
            return 1
        print(f"ĐẠT: 0 lỗi và mọi tuyến p95 < {args.assert_p95:.0f} ms.")
        return 0
    except Exception as exc:
        print(f"LỖI chạy benchmark: {exc}", file=sys.stderr)
        if tmp_ctx is not None:
            log_path = Path(tmp_ctx.name) / "uvicorn.log"
            if log_path.exists():
                tail = log_path.read_text(encoding="utf-8", errors="replace")[-2000:]
                if tail.strip():
                    print("--- uvicorn log tail ---", file=sys.stderr)
                    print(tail, file=sys.stderr)
        return 1
    finally:
        if proc is not None:
            _stop_process(proc)
        if log_file is not None:
            log_file.close()
        if tmp_ctx is not None:
            tmp_ctx.cleanup()


if __name__ == "__main__":
    raise SystemExit(main())
