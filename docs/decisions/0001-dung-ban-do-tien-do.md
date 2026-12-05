# ADR-0001: Dựng bản đồ tiến độ (harness) trong kho

- **Ngày:** 2026-12-05
- **Người/AI quyết:** CEO (chọn "dựng ở PR riêng"), Claude soạn
- **Trạng thái:** **đã chốt**

## Bối cảnh
Tiến độ và quyết định của YI-Chronos nằm rải rác: `CLAUDE.md` (luật + lịch sử), nhiều tệp `docs/design/*`, trí nhớ
cục bộ của AI trên Mac. Phiên mới phải đọc nhiều chỗ mới biết "đang ở đâu"; `AGENTS.md` chỉ là khối ghi nhớ tự sinh.

## Các phương án đã cân nhắc
- **A.** Giữ như cũ, dựa vào `CLAUDE.md` + trí nhớ AI.
- **B.** Dựng harness theo bộ mẫu `project-harness` (AGENTS.md + projectbrief + roadmap + activeContext + decisions/).

## Quyết định
B — theo luật chung của CEO (2026-07-30) cho mọi dự án thật.

## Vì sao ⭐
Tri thức dự án phải nằm trong kho (git là một nguồn sự thật), không kẹt trong trí nhớ của một máy hay một AI.
`CLAUDE.md` giữ LUẬT; bản đồ giữ TIẾN ĐỘ và LÝ DO quyết định.

## Hệ quả
- **Được:** đầu phiên đọc 3 tệp là biết mốc hiện tại và việc kế tiếp.
- **Mất / đánh đổi:** phải cập nhật `roadmap.md` + `activeContext.md` cuối mỗi phiên.
- **Ảnh hưởng tới:** `AGENTS.md` (thay khối claude-mem tự sinh bằng giao thức harness).
