# Kiến trúc tập trung `ai-agent-service` (:8003)

## 1. Ranh giới trách nhiệm

Toàn bộ logic AI (**xây dựng system prompt, JSON schema, nén context, gọi LLM gateway, parse output, render Markdown → HTML an toàn**) được gom tập trung trong `apps/ai_service/` và đóng gói thành FastAPI microservice `ai-agent-service` chạy ở cổng nội bộ `8003` (mạng `frappe_network`).

| Thành phần | `apps/ai_service/` (`ai-agent-service:8003`) | `apps/logistics_wizard/` (ERP Adapter mỏng) |
| :--- | :--- | :--- |
| **Phụ thuộc Frappe** | **Không** (`0` lệnh `import frappe`) | Có (`frappe.whitelist`, RBAC, MariaDB) |
| **Prompt & Schema** | `core/prompt_policy.py`, `ai_agent/*/prompt.py`, `schema.py` | Không chứa `SYSTEM_PROMPT` hay `"role": "system"` |
| **Gọi LLM Provider** | `core/llm_gateway.py` (CLIProxyAPI → Groq multi-key, `total_deadline_s`) | Chỉ gọi `copilot_engine/agent_client.py` qua HTTP v1 |
| **An toàn dữ liệu** | `core/context_compactor.py` (truncate ≤ 400 ký tự + `<erp_facts>`) | Lọc whitelist action từ DB thật, `scoped_signature`, `prepare_action` |
| **Render HTML** | `core/markdown_renderer.py` (`<h3>/<h4>`, `<ol>`, `<ul>`, `<table>`, XSS escape) | `sanitize_agent_html()` lớp 2 trên `agent_client.py` |

## 2. Phân tầng Model theo Tác vụ (`core/settings.py`)

Mỗi tác vụ đọc cấu hình từ biến môi trường (có thể ghi đè riêng từng tác vụ qua `AI_TASK_<TASK>_MODEL`):

| Tầng (Tier) | Chuỗi Model mặc định | Tác vụ sử dụng | Deadline tổng |
| :--- | :--- | :--- | :--- |
| **`fast`** | `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → Groq | `case_digest`, `router_gate`, `chat_direct`, `hs_rerank` (ưu tiên `HS_ADVISOR_LLM_MODEL`), `hs_compare` | 8–20s |
| **`balanced`** | `gemini-3.8-flash-tiered` → `gemini-3.5-flash-lite` → Groq | `business_cost` (M4), `business_warehouse` (M5), `business_exception` (M6), `case_onboarding` (M1), `doc_ocr` (M3), `chat_erp` | 25–30s |
| **`deep`** | `gemini-4-hydrogen-xhigh` → `gemini-3.8-flash-tiered` → `gemini-3.5-flash-lite` → Groq | `chat_hybrid` (`HYBRID_ERP_RAG` synthesis) | 35s |

> `ai-router-service:8002` (`Quyet-1.0-Small`) và `ai-rag-service:8001` (`BGE-M3` + `bge-reranker-v2-m3` + `Qwen3-Reranker-0.6B` + Apache AGE) vẫn giữ nguyên kiến trúc sidecar hiện hữu.

## 3. Hợp đồng HTTP nội bộ (`contract_version="v1"`)

- Xác thực qua header `X-AI-Agent-Token` (so sánh hằng thời gian `hmac.compare_digest` với `AI_AGENT_SERVICE_TOKEN`).
- Endpoints:
  - `GET /health` — liveness & danh sách task tiers
  - `POST /v1/business/analyze` — phân tích M4 (`cost`), M5 (`warehouse`), M6 (`exception`), stateless hoàn toàn (không tạo/ghi `AI Copilot Session`)
  - `POST /v1/case/digest` — Executive Case Digest v5 + rule fallback
  - `POST /v1/case/onboarding` — bóc tách hợp đồng/PO (M1)
  - `POST /v1/document/ocr` — bóc tách thực thể CI/PL/BL (M3)
  - `POST /v1/chat/synthesize` — tổng hợp câu trả lời `DIRECT_CHAT`, `ERP_DATA`, `HYBRID_ERP_RAG`
  - `POST /v1/router/gate` — LLM Confidence Gate fallback
  - `POST /v1/hs/rerank` & `POST /v1/hs/compare` — rerank và so sánh 8 số HS

## 4. Quy trình thêm Agent AI mới

1. Tạo package con trong `apps/ai_service/ai_agent/<ten_agent>/` gồm `prompt.py` (kế thừa `core/prompt_policy.py`), `schema.py` (Pydantic v2) và `agent.py` (dùng `core/context_compactor.py` + `core/llm_gateway.py`).
2. Khai báo `TaskProfile` vào `TASK_PROFILES` trong `apps/ai_service/core/settings.py`.
3. Đăng ký Pydantic contract và route `/v1/...` trong `apps/ai_service/api/contracts.py` và `api/main.py`.
4. Thêm hàm gọi HTTP tương ứng trong `apps/logistics_wizard/logistics_wizard/copilot_engine/agent_client.py` và viết test độc lập ở `apps/ai_service/tests/` cùng test adapter ở `test/`.
