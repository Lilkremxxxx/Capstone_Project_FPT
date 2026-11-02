# FinSTAR Console — Frontend

Giao diện web của FinSTAR Console (React 18 + Vite 6 + TypeScript + Tailwind), kế thừa khung Linux-Dashboard và áp thiết kế T06 Ocean Depth (`../design/DESIGN.md`).
Phase 1: đăng nhập/đăng ký, duyệt tài khoản, quản trị, bảo mật và khung điều hướng; các mục Thị trường, Dự báo, MLOps, Dữ liệu, Pipeline là trang giữ chỗ cho các phase sau.
Dev: `pnpm install && pnpm dev` (cổng 5180, proxy `/api` → `127.0.0.1:8945`). Kiểm tra: `pnpm typecheck`, `pnpm lint`, `pnpm test`, `pnpm build`.

## Nguyên tắc

- route và state boundaries ở `src/app`; code theo tính năng ở `src/modules/*`; hạ tầng dùng chung ở `src/shared`
- access token chỉ giữ trong bộ nhớ; refresh session nằm trong secure cookie do API quản lý
