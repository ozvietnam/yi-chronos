#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Kiểm chéo 0đ khác họ mô hình cho 144 thẻ 4 tầng `W01..W04` qua cổng 9Router nội bộ.

Quy tắc an toàn bắt buộc:
- Chỉ đọc `OZ_9ROUTER_BASE_URL` / `OZ_9ROUTER_API_KEY` từ biến môi trường hoặc `~/.config/oz/9router.env`
  (TUYỆT ĐỐI cấm ghi cứng địa chỉ mạng nội bộ hay khóa API vào mã nguồn).
- Chỉ gửi dữ liệu `PUBLIC-DOMAIN` và `0-PII`; chặn cứng mọi nhắc tới `Campbell 1931`.
- Giữ nguyên 100% câu trích chữ Hán gốc (`sourceQuote`); chỉ ghi báo cáo JSON và (khi bật `--write-audit`)
  cập nhật nhãn kiểm chéo khi mô hình kiểm thật sự khác họ với `writerModelFamily`.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS_DIR = PROJECT_ROOT / "docs" / "nghien-cuu" / "du-lieu-thi-diem"
DEFAULT_REPORT_PATH = DEFAULT_CORPUS_DIR / "w01-w04-cross-model-audit-0d.json"
DEFAULT_MODEL = "gpu-5060/qwen3.5:9b"
DEFAULT_ENV_PATH = Path.home() / ".config" / "oz" / "9router.env"
_CAMPBELL_RE = re.compile(r"campbell|your[-_ ]days[-_ ]are[-_ ]numbered", re.IGNORECASE)
_JSON_OBJ_RE = re.compile(r"\{.*\}", re.DOTALL)

SYSTEM_PROMPT = (
    "Bạn là kiểm toán viên học thuật Đông phương học độc lập. "
    "Kiểm tra xem phần diễn giải hiện đại của thẻ 4 tầng có: "
    "(1) trung thành với nghĩa cổ văn của sourceQuote (không đảo chiều cát/hung hoặc bỏ sót điều kiện), và "
    "(2) tránh gán ghép tiên tri/thổi phồng vô căn cứ. "
    "CHỈ trả về đúng 1 đối tượng JSON duy nhất, không giải thích ngoài JSON: "
    '{"hanzi_faithful": true, "anachronistic_hype": false, "severity": "ok", "reason_vi": "ngắn gọn <= 25 từ"}. '
    'Giá trị severity thuộc ["ok", "warn", "fail"].'
)


def parse_env_file(env_path: Path) -> dict[str, str]:
    out: dict[str, str] = {}
    if not env_path.is_file():
        return out
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        out[k.strip()] = v.strip().strip('"').strip("'")
    return out


def load_9router_config(env_path: Path = DEFAULT_ENV_PATH) -> tuple[str, str]:
    file_env = parse_env_file(env_path)
    base_url = (os.environ.get("OZ_9ROUTER_BASE_URL") or file_env.get("OZ_9ROUTER_BASE_URL") or "").rstrip("/")
    api_key = os.environ.get("OZ_9ROUTER_API_KEY") or file_env.get("OZ_9ROUTER_API_KEY") or ""
    if not base_url or not api_key:
        raise RuntimeError(
            "Thiếu OZ_9ROUTER_BASE_URL hoặc OZ_9ROUTER_API_KEY (truyền qua biến môi trường hoặc ~/.config/oz/9router.env)."
        )
    return base_url, api_key


def infer_model_family(model_id: str) -> str:
    m = (model_id or "").lower()
    if "qwen" in m:
        return "alibaba-qwen"
    if "gemma" in m or "gemini" in m:
        return "google"
    if "llama" in m:
        return "meta-llama"
    if "glm" in m:
        return "zhipu-glm"
    if "claude" in m:
        return "anthropic"
    return m.split("/")[-1].split(":")[0] or "unknown"


def is_card_safe_for_llm(card: dict[str, Any]) -> tuple[bool, str]:
    if card.get("pinStatus") != "NGUYEN_VAN":
        return False, "pin_status_not_nguyen_van"
    blob = json.dumps(card, ensure_ascii=False)
    if _CAMPBELL_RE.search(blob):
        return False, "campbell_1931_blocked"
    return True, ""


def build_card_prompt(card: dict[str, Any]) -> str:
    ir = card.get("mechanismIr") or {}
    draft = card.get("modernDraft") or {}
    payload = {
        "id": card.get("id"),
        "sourceQuote": card.get("sourceQuote"),
        "khiMechanism": (ir.get("khiMechanism") or {}).get("description", ""),
        "tamMechanism": ir.get("tamMechanism", ""),
        "polarity": ir.get("polarity", ""),
        "modernExplanation": draft.get("modernExplanation", ""),
        "modernExample": draft.get("modernExample", ""),
    }
    return "Đánh giá thẻ 4 tầng sau:\n" + json.dumps(payload, ensure_ascii=False)


def parse_verdict_json(raw_text: str) -> dict[str, Any]:
    cleaned = (raw_text or "").strip()
    m = _JSON_OBJ_RE.search(cleaned)
    if not m:
        return {"hanzi_faithful": False, "anachronistic_hype": False, "severity": "warn", "reason_vi": "phản hồi không đúng JSON"}
    try:
        data = json.loads(m.group(0))
    except json.JSONDecodeError:
        return {"hanzi_faithful": False, "anachronistic_hype": False, "severity": "warn", "reason_vi": "lỗi phân tích JSON"}
    sev = str(data.get("severity") or "warn").lower()
    if sev not in ("ok", "warn", "fail"):
        sev = "warn"
    hype_raw = data.get("anachronistic_hype")
    return {
        "hanzi_faithful": data.get("hanzi_faithful") is True,
        "anachronistic_hype": hype_raw is True or str(hype_raw).strip().lower() == "true",
        "severity": sev,
        "reason_vi": str(data.get("reason_vi") or "").strip()[:180],
    }


def call_9router_chat(
    *,
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 180,
    timeout_sec: float = 30.0,
) -> tuple[str, int]:
    t0 = time.monotonic()
    body = json.dumps(
        {
            "model": model,
            "stream": False,
            "temperature": 0.0,
            "max_tokens": int(max_tokens),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        ensure_ascii=False,
    ).encode("utf-8")
    req = urllib.request.Request(
        f"{base_url}/chat/completions",
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace").strip()
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:300]
        raise RuntimeError(f"9Router HTTP {exc.code}: {detail}") from exc
    elapsed_ms = int((time.monotonic() - t0) * 1000)
    try:
        payload = json.loads(raw_body)
    except json.JSONDecodeError:
        # Fallback nếu proxy trả nhiều dòng JSON / SSE `data: {...}`
        first_json = next((ln.removeprefix("data:").strip() for ln in raw_body.splitlines() if ln.strip().startswith(("{", "data:")) and "[DONE]" not in ln), "")
        if not first_json:
            raise RuntimeError(f"9Router phản hồi không phải JSON: {raw_body[:200]}")
        payload = json.loads(first_json)
    choice = ((payload.get("choices") or [{}])[0]).get("message") or {}
    return str(choice.get("content") or ""), elapsed_ms


def run_audit(
    *,
    corpus_dir: Path = DEFAULT_CORPUS_DIR,
    report_path: Path | None = DEFAULT_REPORT_PATH,
    model: str = DEFAULT_MODEL,
    limit: int | None = None,
    dry_run: bool = False,
    write_audit: bool = False,
    timeout_sec: float = 30.0,
    max_tokens: int = 180,
) -> dict[str, Any]:
    judge_family = infer_model_family(model)
    card_files = sorted(corpus_dir.glob("yi-corpus-w0[1-4]-4-tang-cards.json"))
    results: list[dict[str, Any]] = []
    counts = {"ok": 0, "warn": 0, "fail": 0, "blocked": 0, "error": 0}
    total_ms = 0
    processed = 0

    base_url = ""
    api_key = ""
    if not dry_run:
        base_url, api_key = load_9router_config()

    for fp in card_files:
        doc = json.loads(fp.read_text(encoding="utf-8"))
        if doc.get("licenseSpdx") != "PUBLIC-DOMAIN":
            continue
        changed_file = False
        cards = doc.get("cards") or []
        for card in cards:
            if limit is not None and processed >= limit:
                break
            processed += 1
            if not dry_run and (processed == 1 or processed % 24 == 0):
                print(f"[audit] {processed} cards processed (ok={counts['ok']} warn={counts['warn']} fail={counts['fail']} err={counts['error']})", flush=True)
            safe, reason = is_card_safe_for_llm(card)
            if not safe:
                counts["blocked"] += 1
                results.append({"file": fp.name, "id": card.get("id"), "severity": "blocked", "reason_vi": reason})
                continue

            if dry_run:
                counts["ok"] += 1
                results.append({"file": fp.name, "id": card.get("id"), "severity": "dry_run", "reason_vi": "sẵn sàng kiểm"})
                continue

            try:
                raw_reply, elapsed_ms = call_9router_chat(
                    base_url=base_url,
                    api_key=api_key,
                    model=model,
                    system_prompt=SYSTEM_PROMPT,
                    user_prompt=build_card_prompt(card),
                    max_tokens=max_tokens,
                    timeout_sec=timeout_sec,
                )
                total_ms += elapsed_ms
                verdict = parse_verdict_json(raw_reply)
            except Exception as exc:
                counts["error"] += 1
                results.append({"file": fp.name, "id": card.get("id"), "severity": "error", "reason_vi": str(exc)[:180]})
                continue

            sev = verdict["severity"]
            if not verdict["hanzi_faithful"] or verdict["anachronistic_hype"]:
                if sev == "ok":
                    sev = "warn"
                verdict["severity"] = sev
            counts[sev] += 1

            audit = card.get("audit") if isinstance(card.get("audit"), dict) else {}
            writer_family = str(audit.get("writerModelFamily") or "").lower()
            is_cross_family = bool(writer_family) and (judge_family not in writer_family) and (writer_family not in judge_family)
            results.append(
                {
                    "file": fp.name,
                    "id": card.get("id"),
                    "writerModelFamily": writer_family,
                    "judgeModel": model,
                    "judgeModelFamily": judge_family,
                    "isCrossFamily": is_cross_family,
                    "elapsedMs": elapsed_ms,
                    **verdict,
                }
            )
            if write_audit and is_cross_family:
                audit["externalCrossFamilyJudge"] = {
                    "model": model,
                    "family": judge_family,
                    "auditedAt": date.today().isoformat(),
                    "severity": sev,
                    "hanziFaithful": verdict["hanzi_faithful"],
                    "anachronisticHype": verdict["anachronistic_hype"],
                    "reasonVi": verdict["reason_vi"],
                }
                if sev == "ok" and verdict["hanzi_faithful"] and not verdict["anachronistic_hype"]:
                    audit["judgeModelFamily"] = f"{judge_family}-via-9router-0d"
                    audit["crossFamilyPendingExternalJudge"] = False
                    audit.setdefault("checks", {})["crossFamilyOk"] = True
                else:
                    audit["crossFamilyPendingExternalJudge"] = True
                card["audit"] = audit
                changed_file = True

        if changed_file:
            stats = doc.setdefault("stats", {})
            stats["crossFamilyPendingExternalJudgeCount"] = sum(
                1 for c in cards if (c.get("audit") or {}).get("crossFamilyPendingExternalJudge") is not False
            )
            fp.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        if limit is not None and processed >= limit:
            break

    report = {
        "policy": "PUBLIC-DOMAIN / 0-PII / 0đ internal 9Router",
        "auditedAt": date.today().isoformat(),
        "judgeModel": model,
        "judgeModelFamily": judge_family,
        "dryRun": dry_run,
        "totalAudited": processed,
        "totalElapsedMs": total_ms,
        "counts": counts,
        "flagged": [r for r in results if r["severity"] in ("warn", "fail", "error", "blocked")],
        "results": results,
    }
    if report_path is not None and not dry_run:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Kiểm chéo 0đ khác họ mô hình cho 144 thẻ W01..W04")
    parser.add_argument("--corpus-dir", type=Path, default=DEFAULT_CORPUS_DIR)
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT_PATH)
    parser.add_argument("--model", type=str, default=DEFAULT_MODEL)
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--timeout", type=float, default=30.0)
    parser.add_argument("--max-tokens", type=int, default=180)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--write-audit", action="store_true")
    args = parser.parse_args()

    rep = run_audit(
        corpus_dir=args.corpus_dir,
        report_path=args.report,
        model=args.model,
        limit=args.limit,
        dry_run=args.dry_run,
        write_audit=args.write_audit,
        timeout_sec=args.timeout,
        max_tokens=args.max_tokens,
    )
    print(json.dumps({k: v for k, v in rep.items() if k != "results"}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
