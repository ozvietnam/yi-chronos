# Đợt 10: Vòng tổng hợp phản hồi ẩn danh `SPRT` & `Wilson 95%`

- **Mô-đun:** [`engine/yi_wiki/sprt_feedback_rollup.py`](../../engine/yi_wiki/sprt_feedback_rollup.py) (`0-LLM`, `Zero-PII`, fail-closed).
- **Kiểm thử:** [`tests/test_sprt_feedback_rollup.py`](../../tests/test_sprt_feedback_rollup.py).

## Nguyên tắc bảo mật & thống kê
1. **Chặn cứng `PII` (`Luật 91/2025/QH15`):** chỉ chấp nhận 3 khóa `(outcome, zi_convention, count)`; phát hiện `user_id`, `person_key`, `note`, `email`, `phone`, `birth_date`, `name`, `ip` lập tức ném `ValueError`.
2. **Tách riêng `dang_theo_doi`:** không trộn các ca chưa ngã ngũ vào mẫu số tỷ lệ đúng.
3. **Khóa mẫu nhỏ (`N_resolved < 30`):** trả `status="chua_du_mau"`, `rate=None`, `low_95=None`, `high_95=None` để không gây ngộ nhận.
4. **`Wilson 95%` & `Wald SPRT` hiệu chỉnh `Bonferroni` `6` miền:** `alpha_adj = 0,05 / 6 = 0,008333`, `beta = 0,10`, giả thuyết nền `p0 = 0,50` vs `p1 = 0,65`.

> **Đợt 9 (Campbell 1931):** vẫn khóa cứng tuyệt đối tới `2027-01-01T00:00:00Z` (`check_campbell_1931_gate.py`).
