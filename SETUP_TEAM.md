# Hướng Dẫn Cài Đặt & Chạy Toàn Bộ Hệ Thống RAG + ERPNext Cho Thành Viên Nhóm

> Tài liệu này hướng dẫn từng bước để các thành viên mới clone repo về máy và build + chạy **đầy đủ 100%** cả ERPNext lẫn stack AI RAG (`postgres` pgvector + Apache AGE, `cliproxyapi`, `ai-router-service`, `ai-rag-service`).

---

## 1. Yêu cầu hệ thống trước khi bắt đầu

- **Docker Desktop** (macOS / Windows WSL2 / Linux):
  - **RAM cấp cho Docker:** Tối thiểu **12 GB** (khuyến nghị **16 GB** — `ai-rag-service` nạp 3 model cùng lúc: `BGE-M3`, `BGE-reranker-v2-m3`, `Qwen3-Reranker-0.6B`).
  - **Dung lượng ổ cứng trống:** Tối thiểu **25 GB**.
- **Git**, **Python 3.10+**, và quyền chạy `docker compose`.

---

## 2. Cách A — Cài đặt nhanh bằng gói Offline (`Team_RAG_Offline_Bundle.tar.gz`)

*(Khuyên dùng trong nhóm nội bộ: không cần đợi tải ~7.5 GB model từ HuggingFace, không cần dump thủ công DB).*

### Bước 1: Clone repo và giải nén gói Offline cùng cấp với `frappe-bench`
```bash
git clone <URL_REPO>
cd CSHTTT_Project
tar -xzf Team_RAG_Offline_Bundle.tar.gz
cd frappe-bench
```

### Bước 2: Chạy script tự động chuẩn bị `.env`, `cliproxyapi`, file dump và nạp sẵn 4 model AI
- **Trên macOS / Linux:**
  ```bash
  ./scripts/setup-team.sh --bundle-dir ../Team_RAG_Offline_Bundle
  ```
- **Trên Windows (PowerShell):**
  ```powershell
  .\scripts\setup-team.ps1 -BundleDir ..\Team_RAG_Offline_Bundle
  ```
*(Script sẽ tự copy `.env`, `apps/ai_service/ai_rag/.env`, `config/cliproxyapi/local/*`, `backups/rag/hs_rag_18bb51f9.dump`, và nạp 4 model AI vào Docker volume `hf-cache` cũng như OAuth token nếu có).*

### Bước 3: Khởi động PostgreSQL và nạp Vector + Knowledge Graph (`hs_rag`)
```bash
DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0 docker compose up -d --build postgres
./scripts/restore-rag-db.sh
```
*(Trên Windows PowerShell dùng `.\scripts\restore-rag-db.ps1` thay cho `./scripts/restore-rag-db.sh`).*

### Bước 4: Build & chạy toàn bộ hệ thống
```bash
DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0 docker compose up -d --build
```
*(Lần đầu chạy `create-site` sẽ mất ~2–4 phút để tạo site ERPNext, seed 7 Trade Cases demo và build assets frontend).*

---

## 3. Cách B — Cài đặt từ GitHub + file Dump DB (Không dùng gói Offline)

Dành cho thành viên chỉ clone GitHub và tải riêng `hs_rag_18bb51f9.dump` từ **GitHub Releases** (hoặc Google Drive nhóm):

1. Đặt file `hs_rag_18bb51f9.dump` vào đúng đường dẫn `frappe-bench/backups/rag/hs_rag_18bb51f9.dump`.
2. Chạy script khởi tạo mặc định:
   ```bash
   ./scripts/setup-team.sh        # hoặc .\scripts\setup-team.ps1 trên Windows
   ```
3. Build Postgres và restore dữ liệu RAG:
   ```bash
   DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0 docker compose up -d --build postgres
   ./scripts/restore-rag-db.sh
   ```
4. Build & bật toàn bộ stack (lần đầu sẽ tải ~7.5 GB model từ HuggingFace Hub — mất 10–25 phút tùy mạng):
   ```bash
   DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0 docker compose up -d --build
   ```
5. **Kết nối LLM Provider cho `cliproxyapi` (Bắt buộc nếu chưa dùng gói Offline):**
   - Mở <http://localhost:8317/management.html>.
   - Lấy giá trị `MANAGEMENT_PASSWORD` trong file `apps/ai_service/ai_rag/config/cliproxyapi/local/credentials.env` để đăng nhập.
   - Vào **Auth files & OAuth → Antigravity** để đăng nhập Google OAuth (hoặc nhập Gemini API key trong **AI providers**).
   - *(Tuỳ chọn backup Groq)*: điền thêm `GROQ_API_KEYS=...` trong `apps/ai_service/ai_rag/.env`.

---

## 4. Kiểm tra hệ thống sau khi chạy

Đợi các container ổn định, chạy lệnh kiểm tra (trên macOS/Linux dùng `--noproxy '*'` nếu máy có proxy nội bộ):

| Dịch vụ | Lệnh / URL kiểm tra | Kết quả chuẩn |
| :--- | :--- | :--- |
| **ERPNext + Logistics Wizard** | <http://localhost:2828> | Đăng nhập `Administrator` / `admin` |
| **RAG Service (`8001`)** | `curl --noproxy '*' http://127.0.0.1:8001/health` | `"status":"ok","ready":true,"snapshot":"18bb51f94f63a6e2d17561dd"` |
| **Decision Router (`8002`)** | `curl --noproxy '*' http://127.0.0.1:8002/health` | `"status":"ok","model_loaded":true` |
| **CLIProxyAPI (`8317`)** | <http://localhost:8317/management.html> | Truy cập được giao diện và thấy provider đang active |
| **Trạng thái container** | `docker compose ps` | `backend`, `frontend`, `postgres`, `cliproxyapi`, `ai-router-service`, `ai-rag-service` đều `Up / healthy` |

---

## 5. Xử lý sự cố thường gặp

- **Build lỗi trên Docker Desktop mới (`buildx / cache`):** Luôn thêm prefix `DOCKER_BUILDKIT=0 COMPOSE_DOCKER_CLI_BUILD=0` (trên Windows: `$env:DOCKER_BUILDKIT=0; $env:COMPOSE_DOCKER_CLI_BUILD=0`).
- **Container `ai-rag-service` bị `Exited (137)`:** Thiếu RAM — vào Docker Desktop → **Settings → Resources** tăng Memory lên tối thiểu **12 GB–16 GB**.
- **Lỗi `ModuleNotFoundError` hoặc `ValueError: Unified retrieval policy differs from active source/profile`:** Đảm bảo bạn đã chạy `./scripts/restore-rag-db.sh` sau khi `postgres` khởi tạo, và gọi `curl --noproxy '*' -X POST http://127.0.0.1:8001/reload`.
- **TUYỆT ĐỐI KHÔNG dùng `docker compose down -v`** khi khởi động lại, vì `-v` sẽ xóa toàn bộ database ERPNext, database RAG và model đã tải.
