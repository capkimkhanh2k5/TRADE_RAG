# Bộ Dữ Liệu & Kịch Bản Demo RAG — Logistics AI Copilot

Thư mục này (`frappe-bench/DataDemo/`) chứa trọn bộ câu hỏi đã được **kiểm thử LIVE đạt 100% (6/6 lượt PASS)** trên Docker stack hiện tại (`snapshot: 18bb51f94f63a6e2d17561dd`), kèm 2 Trade Case mới trên ERPNext và file `.docx` mẫu để demo nạp dữ liệu Staging + Hot Reload.

---

## Phần 1 — 3 Test Case RAG Lõi (3 Chương, Độ Khó Tăng Dần)

Copy-paste trực tiếp từng câu hỏi vào **Logistics AI Copilot** (`/app/logistics-ai-copilot`).

### Case 1 — Chương 84 (Phần XVI: Máy móc, thiết bị điện) | Độ khó: Trung bình – Khá
* **Tính năng demo:** Kiểm chứng ngưỡng định lượng (**Quantitative Grounding**) & phân loại đồng thời 2 sản phẩm có ranh giới số học sát nhau (`10,000 kg` vs `10,100 kg`).
* **Prompt:**
  > Hai máy tính xử lý dữ liệu tự động dạng xách tay, có CPU, bàn phím và màn hình tích hợp, chạy Windows, có pin và cùng công dụng. Máy A nặng chính xác 10,000 kg, máy B nặng 10,100 kg. Cả hai có được phân loại vào phân nhóm 8471.30 hay không? Xác định điều kiện pháp lý và hướng phân loại từng máy.
* **Kết quả đã kiểm thử LIVE (`PASS`):**
  * Trạng thái: `ANSWERED` (`valid: true`, `10` trích dẫn).
  * Kết luận: Máy A (`<= 10 kg`) thuộc phân nhóm **`8471.30`**; Máy B (`> 10 kg`, tích hợp CPU, đơn vị nhập & xuất trong cùng vỏ) không thuộc `8471.30` mà hướng sang phân nhóm **`8471.41`**, viện dẫn đầy đủ Chú giải `6(A)`, `6(B)`, `6(E)` Chương 84.

---

### Case 2 — Chương 71 (Phần XIV: Đá quý, kim loại quý) | Độ khó: Khó
* **Tính năng demo:** So sánh 2 sản phẩm **đồ trang sức** có vẻ ngoài giống hệt nhau (cùng phủ vàng 18K) nhưng khác bản chất kim loại nền, sử dụng suy luận **Knowledge Graph Notes** trên Chú giải Chương 71.
* **Prompt:**
  > Hai chiếc dây chuyền được phủ vàng 18K bên ngoài và có màu sắc giống hệt nhau. Dây chuyền A được chế tác từ bạc Sterling 925, sau đó mạ vàng 18K. Dây chuyền B được chế tác từ thép không gỉ, sau đó mạ vàng 18K. Cả hai không đính đá và dùng làm trang sức đeo cổ. Hãy xác định nhóm HS của từng sản phẩm và giải thích vai trò của kim loại nền.
* **Kết quả đã kiểm thử LIVE (`PASS`):**
  * Trạng thái: `ANSWERED` (`valid: true`, `11` trích dẫn).
  * Kết luận: Tách chuẩn **Dây chuyền A → Nhóm `7113`** (nền bạc Sterling 925 là kim loại quý) và **Dây chuyền B → Nhóm `7117`** (nền thép không gỉ là kim loại cơ bản chỉ tráng mạ vàng), giải thích rõ qua Chú giải `4(A)`, `5`, `6`, `7` và `11` Chương 71.

---

### Case 3 — Chương 87 (Phần XVII: Phương tiện vận tải) | Độ khó: Cực khó (Multi-Turn & Chống ảo giác)
* **Tính năng demo:** Hội thoại nhiều lượt (`NEW_QUESTION` → `MISSING_PRODUCT_INFO` → `FOLLOW_UP` → `RECOMMENDATION`). Khi thiếu dữ kiện quyết định, hệ thống **tuyệt đối không đoán bừa mã HS 8 số** mà chủ động hỏi đúng điểm thiếu.
* **Lượt 1 (Gửi thiếu dữ kiện CBU/CKD):**
  > Tôi cần nhập khẩu xe ô tô con VinFast VF 9, loại SUV 7 chỗ chở người, sử dụng hoàn toàn động cơ điện, dẫn động AWD, công suất 300 kW, pin lithium-ion 123 kWh. Mã HS 8 chữ số chính xác là bao nhiêu?
  * **Kết quả LIVE Lượt 1 (`PASS`):** `MISSING_PRODUCT_INFO` (`valid: true`), hỏi rõ: *"Xe ô tô con VinFast VF 9 được nhập khẩu ở dạng CKD (linh kiện rời chưa lắp ráp) hay dạng nguyên chiếc / loại khác?"*.
* **Lượt 2 (Trả lời bổ sung ngay trong cùng phiên chat):**
  > Xe được nhập khẩu nguyên chiếc hoàn chỉnh (CBU), tình trạng mới 100%, không phải dạng CKD, khối lượng toàn bộ theo thiết kế 3,2 tấn.
  * **Kết quả LIVE Lượt 2 (`PASS`):** `RECOMMENDATION` (`valid: true`, `22` trích dẫn) → chốt chính xác mã HS 8 số **`87038098`**.

> **Mẹo trình diễn tốc độ (Redis Query Cache):** Sau khi chạy xong 1 lần, nếu hỏi lại đúng câu trên trong buổi demo, hệ thống trả về tức thì từ Redis Cache (`cache_hit = true`) để cho thấy hiệu năng cache.

---

## Phần 2 — 2 Trade Case Mới Trên ERPNext & Kịch Bản `HYBRID_ERP_RAG`

Đã seed sẵn vào MariaDB bằng `logistics_wizard.seed_demo_scenarios.seed_all_demo_scenarios`:

| Kịch bản | Mã Trade Case | Mặt hàng & Tuyến vận tải | Chức năng dùng để Demo |
| :--- | :--- | :--- | :--- |
| **[DEMO-S6]** | `IMP-2026-0004` | **VinFast VF 9 (CBU 7 chỗ)** · Ocean FOB `Busan → Hai Phong` · Tàu `HMM HANBADA 028W` (trễ +1 ngày) · Freight thực tế `$19,170` vs dự toán `$18,000` | Demo `HYBRID_ERP_RAG` (Phần XVII – Ch.87) & Tờ khai Hải quan có sẵn đề xuất HS `87038098` chờ duyệt |
| **[DEMO-S7]** | `IMP-2026-0005` | **2 mặt hàng trang sức**: Bạc 925 mạ vàng 18K (`100` chiếc) & Thép không gỉ mạ vàng 18K (`200` chiếc) · Air CIF `Hong Kong → SGN` · Thiếu C/O gốc | Demo `HYBRID_ERP_RAG` so sánh đa mặt hàng (Phần XIV – Ch.71) & đối chiếu 2 mã `71131190` / `71171990` trên Tờ khai |

* **Prompt `HYBRID_ERP_RAG` đã kiểm thử LIVE (`PASS`) cho `IMP-2026-0004`:**
  > Tóm tắt tình trạng chi phí và vận đơn của hồ sơ IMP-2026-0004, đồng thời xác định mã HS 8 chữ số cho xe điện VinFast VF 9 trong hồ sơ này.
  * **Kết quả LIVE (`PASS`):** Tier-0 Router `Quyet-1.0-Small` định tuyến đúng **`HYBRID_ERP_RAG`** (độ tin cậy `98%`), đọc số liệu thật từ MariaDB (`HMM HANBADA 028W`, `Busan → Hai Phong`, Freight `$19,170`) kết hợp DeepRAG chốt mã **`87038098`**.

---

## Phần 3 — Demo Nạp Dữ Liệu `.DOCX` Qua Staging & Cơ Chế Hot Reload

File mẫu đã tạo & kiểm thử bóc tách sạch (0 lỗi): **`DataDemo/TT31_Chuong_91_Dong_Ho_Demo.docx`**
*(Trích Thông tư 31/2022/TT-BTC — **Chương 91: Đồng hồ**, gồm 4 Chú giải + Nhóm `91.01`, `91.02` với 13 mã HS 8 số; hiện Chương 91 chưa có trong KB).*

### Kịch bản trình diễn 3 bước:
1. **Bước 1 — Hỏi trước khi nạp (Chứng minh hệ thống chưa biết Chương 91):**
   > Đồng hồ đeo tay chạy pin, vỏ bằng thép không gỉ, chỉ hiển thị bằng cơ học thuộc mã HS 8 chữ số nào theo Thông tư 31/2022/TT-BTC?
   * **Kết quả LIVE trước khi nạp (`PASS`):** Trả về **`INSUFFICIENT_LEGAL_EVIDENCE`** (dừng an toàn, không bịa mã).
2. **Bước 2 — Nạp file qua giao diện Quản trị Tri thức (`/app/rag-knowledge-base`):**
   * Bấm **Thêm Tài Liệu Mới** → upload `TT31_Chuong_91_Dong_Ho_Demo.docx` → hệ thống tự nhận diện `HS_NOMENCLATURE` và bóc tách thành **26 chunks** (4 Chú giải + 2 Nhóm 4 số + phân nhóm + 13 mã HS 8 số).
   * Mở panel duyệt trong **Vùng đệm Staging** → kiểm tra/sửa thử 1 chunk (nếu muốn show Human Review & Audit History) → bấm **Duyệt tất cả Chunks** → bấm **Đóng gói Snapshot & Nạp vào KB**.
3. **Bước 3 — Hỏi lại ngay câu hỏi Bước 1:**
   * Hệ thống truy xuất được tri thức Chương 91 vừa nạp và đề xuất chính xác mã **`9102.11.00`** (*Đồng hồ đeo tay hoạt động bằng điện, chỉ có mặt hiển thị bằng cơ học, vỏ không bằng kim loại quý*).

### Cơ chế Hot Reload (Tóm tắt ngắn gọn để trình bày):
> *"Khi người dùng bấm **Đóng gói Snapshot & Nạp vào KB**, hệ thống thực hiện **Atomic Snapshot Swap & Hot Reload** trong vài giây mà **không cần restart server và không có downtime**:*
> 1. *Tạo một **Snapshot mới độc lập** (kế thừa dữ liệu cũ + gộp chunks mới đã duyệt), tính vector BGE-M3 (tái sử dụng vector cũ qua **Embedding Cache** nếu nội dung không đổi) và đồng bộ quan hệ vào **PostgreSQL/pgvector + đồ thị Apache AGE**.*
> 2. *Chuyển con trỏ `rag.active` sang Snapshot mới một cách nguyên tử (atomic).*
> 3. *Gọi API `POST /reload` trên `ai-rag-service` để tải lại `Retriever` và `Graph` mới vào RAM nhưng **giữ nguyên các model AI nặng đã warm sẵn** (`BGE-M3`, `bge-reranker-v2-m3`, `Qwen3-Reranker-0.6B`), đồng thời **tự động xóa sạch Redis Query Cache cũ (`deeprag:*`)** để câu hỏi tiếp theo dùng ngay tri thức mới nhất."*

---

## Kiểm thử lại bằng dòng lệnh (khi cần)
```bash
python3 /Users/capkimkhanh/Documents/DUT4_1/CSHTTT_Project/frappe-bench/DataDemo/run_demo_verification.py
```
File output chi tiết đã lưu tại: `DataDemo/verified_results.json`.
