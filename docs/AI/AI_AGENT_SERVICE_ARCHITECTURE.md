# Kiến trúc tập trung `ai-agent-service` (:8003)

## 1. Ranh giới trách nhiệm

Toàn bộ logic AI (**xây dựng system prompt, JSON schema, nén context, gọi LLM gateway, parse output, render Markdown → HTML an toàn**) được gom tập trung trong `apps/ai_service/` và đóng gói thành FastAPI microservice `ai-agent-service` chạy ở cổng nội bộ `8003` (mạng `frappe_network`).

| Thành phần | `apps/ai_service/` (`ai-agent-service:8003`) | `apps/logistics_wizard/` (ERP Adapter mỏng) |
| :--- | :--- | :--- |
| **Phụ thuộc Frappe** | **Không** (`0` lệnh `import frappe`) | Có (`frappe.whitelist`, RBAC, MariaDB) |
| **Prompt & Schema** | `core/prompt_policy.py`, `ai_agent/*/prompt.py`, `schema.py` | Không chứa `SYSTEM_PROMPT` hay `"role": "system"` |
| **Gọi LLM Provider** | `core/llm_gateway.py` (CLIProxyAPI → Groq multi-key, `total_deadline_s`) | Chỉ gọi `copilot_engine/agent_client.py` qua HTTP v1 |
| **An toàn dữ liệu** | `core/context_compactor.py` (truncate ≤ 400 ký tự + `<erp_facts>`) | Lọc whitelist action từ DB thật, `scoped_signature`, `prepare_action`, zero-trust ORM NLQ |
| **Render HTML** | `core/markdown_renderer.py` (`<h3>/<h4>`, `<ol>`, `<ul>`, `<table>`, XSS escape) | `sanitize_agent_html()` lớp 2 trên `agent_client.py` |

### Bản đồ 8 AI Agents trong `apps/ai_service/ai_agent/`

1. **`orchestrator`**: điều phối tổng hợp chat Copilot (`DIRECT_CHAT`, `ERP_DATA`, `HYBRID_ERP_RAG`), Router Confidence Gate, HS Rerank, HS Compare 8 số và **Customs Description Drafter** (`/v1/customs/draft-description`).
2. **`case_agent`**: Smart Case Onboarding (bóc tách hợp đồng/PO) và Executive Case Digest v5 + rule fallback.
3. **`document_agent`**: Document OCR Entity Extraction (CI/PL/BL) và **Checklist & Incoterms Advisor** (`/v1/document/checklist-advise`).
4. **`tracking_agent`**: **Control Tower Shipment Risk & DEM/DET Advisor** (`/v1/tracking/analyze`), kết hợp tính toán xác định từ `predictive_guardian.py` với phân tích rủi ro và soạn tin nhắn nháp cho hãng tàu/forwarder.
5. **`costing_agent`**: phân tích biến động chi phí & đề xuất phân bổ LCV, và **Cost Invoice Parser** (`/v1/cost/parse-invoice`).
6. **`warehouse_agent`**: phân tích kiểm đếm kho & soạn nháp xử lý chênh lệch kho.
7. **`exception_agent`**: phân tích nguyên nhân sự cố, Stage Gate blocker & điều phối công việc theo phòng ban.
8. **`analytics_agent`**: **Multi-Case NLQ** (`/v1/analytics/plan`, `/v1/analytics/summarize`), chuyển câu hỏi quản trị thành kế hoạch truy vấn ORM whitelisted (tuyệt đối không sinh Raw SQL) để `copilot_engine/analytics_executor.py` thực thi an toàn theo RBAC `frappe.get_list`.

## 2. Phân tầng Model theo Tác vụ (`core/settings.py`)

Mỗi tác vụ đọc cấu hình từ biến môi trường (có thể ghi đè riêng từng tác vụ qua `AI_TASK_<TASK>_MODEL`):

| Tầng (Tier) | Chuỗi Model mặc định | Tác vụ sử dụng | Deadline tổng |
| :--- | :--- | :--- | :--- |
| **`fast`** | `gemini-3.5-flash-lite` → `gemini-3.1-flash-lite` → Groq | `case_digest`, `router_gate`, `chat_direct`, `hs_rerank` (ưu tiên `HS_ADVISOR_LLM_MODEL`), `hs_compare`, `analytics_summarize` | 8–20s |
| **`balanced`** | `gemini-3.8-flash-tiered` → `gemini-3.5-flash-lite` → Groq | `business_cost`, `business_warehouse`, `business_exception`, `case_onboarding`, `doc_ocr`, `chat_erp`, `analytics_plan`, `tracking_analyze`, `cost_invoice_parse`, `doc_checklist_advise`, `customs_draft_desc` | 25–30s |
| **`deep`** | `gemini-4-hydrogen-xhigh` → `gemini-3.8-flash-tiered` → `gemini-3.5-flash-lite` → Groq | `chat_hybrid` (`HYBRID_ERP_RAG` synthesis) | 35s |

> `ai-router-service:8002` (`Quyet-1.0-Small`) và `ai-rag-service:8001` (`BGE-M3` + `bge-reranker-v2-m3` + `Qwen3-Reranker-0.6B` + Apache AGE) vẫn giữ nguyên kiến trúc sidecar hiện hữu.

## 3. Hợp đồng HTTP nội bộ (`contract_version="v1"`)

- Xác thực qua header `X-AI-Agent-Token` (so sánh hằng thời gian `hmac.compare_digest` với `AI_AGENT_SERVICE_TOKEN`).
- Endpoints:
  - `GET /health` — liveness & danh sách task tiers
  - `POST /v1/business/analyze` — phân tích Chi phí, Kho, Sự cố (stateless, không tạo/ghi `AI Copilot Session`)
  - `POST /v1/case/digest` & `POST /v1/case/onboarding` — Executive Case Digest v5 & bóc tách hợp đồng/PO
  - `POST /v1/document/ocr` & `POST /v1/document/checklist-advise` — OCR chứng từ & tư vấn checklist theo Incoterms
  - `POST /v1/tracking/analyze` — phân tích rủi ro hành trình, DEM/DET & tin nhắn nháp
  - `POST /v1/cost/parse-invoice` — bóc tách hóa đơn chi phí sang dòng nháp `Trade Cost Item`
  - `POST /v1/customs/draft-description` — chuẩn hóa mô tả khai báo VNACCS & gợi ý kiểm tra chuyên ngành
  - `POST /v1/analytics/plan` & `POST /v1/analytics/summarize` — lập kế hoạch ORM whitelisted & tổng hợp NLQ đa hồ sơ
  - `POST /v1/chat/synthesize`, `POST /v1/router/gate`, `POST /v1/hs/rerank`, `POST /v1/hs/compare`

## 4. Quản trị Prompt & Quy tắc An toàn

- Tất cả system prompt đều dùng `core/prompt_policy.py` (`COMMON_ERP_POLICY` / `NO_TECHNICAL_LEAKAGE_RULE`), **tuyệt đối không rò rỉ tên biến kỹ thuật, khóa JSON hay ký hiệu giai đoạn nội bộ (`M1`–`M7`)** vào câu trả lời cho người dùng.
- Toàn bộ kết quả AI đều là **tham khảo / bản nháp (Human-in-the-Loop)**: không tự submit chứng từ, không tự gửi email/tin nhắn ra ngoài, không sinh hoặc chạy Raw SQL.

## 5. Luồng kích hoạt 2 kênh (Page Shortcuts + Chat Specialist Dispatch)

- **Lối tắt trực tiếp trên từng Page/Form:** Các nút bấm nghiệp vụ trên `Trade Case`, `Shipment Tracking`, `Trade Document`, `Customs Declaration`, `Trade Cost Sheet`, `Trade Warehouse Receipt`, `Shipment Exception` gọi thẳng agent chuyên biệt tương ứng để tối ưu độ trễ.
- **Điều phối qua Chat Copilot (`orchestrator.py` + `specialist_dispatch.py`):** Mọi câu chat đều qua Tầng 0 (`Quyet-1.0-Small` + Confidence Gate). Trên nhánh `ERP_DATA`:
  - Câu hỏi thống kê/liệt kê **đa hồ sơ** (không gắn `case_id`) → điều phối sang **`analytics_agent`** (`analytics_executor.py`).
  - Câu hỏi chuyên sâu **1 hồ sơ** → `select_specialist_agent()` điều phối sang đúng chuyên gia (`tracking_agent`, `costing_agent`, `warehouse_agent`, `exception_agent`, `document_agent`, `customs_drafter`, `case_agent`); nếu đa miền hoặc thiếu chứng từ nền sẽ fallback mượt về tổng hợp `ERP_DATA` của `orchestrator`.

## 6. Quy trình thêm/mở rộng Agent AI mới

1. Tạo hoặc mở rộng package trong `apps/ai_service/ai_agent/<ten_agent>/` gồm prompt (kế thừa `core/prompt_policy.py`, không gắn nhãn `M1–M7`), schema (Pydantic v2) và runner (dùng `core/context_compactor.py` + `core/llm_gateway.py`).
2. Khai báo `TaskProfile` vào `TASK_PROFILES` trong `apps/ai_service/core/settings.py`.
3. Đăng ký Pydantic contract và route `/v1/...` trong `apps/ai_service/api/contracts.py` và `api/main.py`.
4. Thêm hàm gọi HTTP tương ứng trong `apps/logistics_wizard/logistics_wizard/copilot_engine/agent_client.py` và viết test độc lập ở `apps/ai_service/tests/` cùng test adapter ở `test/`.
