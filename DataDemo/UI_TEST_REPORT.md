# Báo Cáo Kiểm Định Trích Xuất DOCX & Kiểm Thử E2E Trên Giao Diện Web (UI)

> **Ngày kiểm thử:** 2026-12-04  
> **Phạm vi:** Kiểm chứng độ chính xác bóc tách `TT31_Chuong_91_Dong_Ho_Demo.docx`, kiểm thử luồng Staging -> Phê duyệt -> Publish Snapshot -> Hot Reload trên `/app/rag-knowledge-base`, kiểm thử truy vấn thực tế sau Hot Reload & Hybrid ERP-RAG trên `/app/logistics-ai-copilot`, và khôi phục KB về trạng thái ban đầu để sẵn sàng demo live.

---

## 1. Xác Nhận Độ Chính Xác Trích Xuất `TT31_Chuong_91_Dong_Ho_Demo.docx`

**Kết luận: ĐÃ TRÍCH XUẤT CHÍNH XÁC 100% (0 lỗi kiểm định — `0 validation issues`).**

File [TT31_Chuong_91_Dong_Ho_Demo.docx](./TT31_Chuong_91_Dong_Ho_Demo.docx) được trích nguyên văn từ Thông tư `31/2022/TT-BTC` (Phần XVIII — Chương 91: Đồng hồ thời gian, đồng hồ cá nhân và các bộ phận của chúng, trang 1255–1258) và xử lý qua `UnifiedDOCXParser.parse_file`:

- **Nhận diện loại tài liệu:** `doc_type = HS_NOMENCLATURE` (độ tin cậy `0.90`).
- **Tổng số node & chunk bóc tách:** `27 AST nodes` -> `26 chunks` sạch sẽ, **không có cảnh báo cấu trúc hay rớt cấp phân cấp**.
- **Chi tiết 26 chunks theo đúng cây phân cấp AHTN:**
  - `1` chunk cấp Chương (`level=2`): Mã `91` — `CHƯƠNG 91 — Đồng hồ thời gian, đồng hồ cá nhân và các bộ phận của chúng` (`Anchor: Chapter-91`).
  - `4` chunks Chú giải (`chunk_type=chapter_note`): Chú giải 1, 2, 3, 4 của Chương 91 giữ nguyên nội dung pháp lý và các loại trừ (ví dụ loại trừ sang `71.13`, `71.17`, `91.14`, Chương 85...).
  - `2` chunks Nhóm 4 số (`level=4`): `91.01` (`9101`) và `91.02` (`9102`).
  - `6` chunks Phân nhóm 6 số (`level=5`): các phân nhóm tương ứng thuộc `91.01` và `91.02`.
  - `13` chunks Mã HS 8 chữ số (`level=8`, đều đạt chuẩn `dash=2` với tiền tố `-- `): từ `9101.11.00` đến `9102.99.00` (`91011100`, `91011900`, `91012100`, `91012900`, `91019100`, `91019900`, `91021100`, `91021200`, `91021900`, `91022100`, `91022900`, `91029100`, `91029900`).

---

## 2. Kết Quả Kiểm Thử Thực Tế E2E Trên Giao Diện Web (`chrome-devtools-mcp`)

| Bước | Màn hình / Route | Thao tác thực hiện trên UI | Kết quả quan sát thực tế | Ảnh chụp |
| :---: | :--- | :--- | :--- | :--- |
| **1** | `/app/rag-knowledge-base` | Tải lên `TT31_Chuong_91_Dong_Ho_Demo.docx` qua Wizard 4 bước (`Hierarchy HS`). | Tab **`Vùng đệm Staging (1)`** hiển thị `TT31_Chuong_91_Dong_Ho_Demo`, badge `HS Code`, `• Còn hiệu lực`, `Chờ duyệt (0/26)`, **`26 chunks`**. | [01_staging_uploaded_list.png](./screenshots/01_staging_uploaded_list.png) |
| **2** | `/app/rag-knowledge-base` (Drawer) | Nhấn **`Duyệt Chunks`** mở Slide-over Drawer. | Hiển thị `Trình Duyệt Chunks (26)` (`Hiển thị 26 / 26 Chunks`). Chunk `#1` (`91`, `tariff_entry`) và `#2` (`chapter_note` Chú giải 1) hiển thị đầy đủ nguồn gốc `Phần XVIII > Chương 91`. | [02_staging_review_drawer_chunks.png](./screenshots/02_staging_review_drawer_chunks.png) |
| **3** | `/app/rag-knowledge-base` (Publish) | Nhấn **`Phê duyệt tất cả Chunks`** -> **`Đóng gói Snapshot & Nạp vào KB`**. | `Vùng đệm Staging (0)`, tổng tài liệu tăng lên **`Tất cả (8)`**, toast báo thành công: `Snapshot [79157687] (5993 chunks đang hoạt động)` và Hot Reload `ai-rag-service`. | [03_snapshot_published_hot_reload.png](./screenshots/03_snapshot_published_hot_reload.png) |
| **4** | `/app/logistics-ai-copilot` (Sau Hot Reload) | Gửi câu hỏi Chương 91: *"Đồng hồ đeo tay chạy pin, vỏ bằng thép không gỉ, chỉ hiển thị bằng cơ học thuộc mã HS 8 chữ số nào theo Thông tư 31/2022/TT-BTC?"* | Sidebar hiển thị **`RAG Corpus: 5.993 Chunks (8 văn bản)`**. Copilot suy luận qua 4 tầng trong `190.9s` (`DeepRAG + Apache AGE • 86%`), chọn **`#1 · 9102.11.00 — Phù hợp nhất`**, tự động đối chiếu loại trừ `#2 · 9101.11.00` (vỏ kim loại quý) & `#3 · 9102.12.00` (quang điện tử), kèm `Căn cứ (4 trang): S1–S4`. | [04_copilot_ch91_after_hot_reload.png](./screenshots/04_copilot_ch91_after_hot_reload.png) |
| **5** | `/app/logistics-ai-copilot` (Hybrid ERP + RAG) | Mở hội thoại `[IMP-2026-0004]` (Kịch bản S6 — VinFast VF 9 CBU). | Chế độ **`Hybrid ERP + DeepRAG • 98%`** kết hợp trực tiếp dữ liệu MariaDB (`HMM HANBADA 028W`, `Busan Port -> Hai Phong Port`, cước thực tế `19,170.0 USD`, tổng thực tế `20,820.0 USD`, tờ khai `CDEC-2026-00016` đề xuất `8703.80.98`) với truy xuất RAG (`Căn cứ 7 trang`) và card hỏi làm rõ tương tác. | [05_copilot_hybrid_erp_rag.png](./screenshots/05_copilot_hybrid_erp_rag.png) |

---

## 3. Trạng Thái Khôi Phục KB Để Demo Trực Tiếp (Live Demo Ready)

Sau khi hoàn tất chụp ảnh kiểm thử Bước 4–5:
- Đã xóa file tạm upload test và xóa bản ghi test `TT31_Chuong_91_Dong_Ho_Demo` khỏi bảng `rag.staged_documents`.
- Đã khôi phục `rag.active` về snapshot gốc `18bb51f94f63a6e2d17561dd` (profile `3a2ce6e6d726a0f053748717`), khôi phục cấu hình `selected_retrieval.json` & `unified_retrieval.json`, và gọi `POST http://127.0.0.1:8001/reload` (`reload_seconds: 5.82s`).
- `GET http://127.0.0.1:8001/health` xác nhận `"status":"ok"`, `"ready":true`, `"snapshot":"18bb51f94f63a6e2d17561dd"` — sẵn sàng cho bạn thực hiện lại luồng *"Trước khi nạp -> Upload DOCX -> Hot Reload -> Truy vấn Chương 91"* khi demo thực tế.
