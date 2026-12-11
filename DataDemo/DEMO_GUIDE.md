# Bộ Dữ Liệu & Kịch Bản Demo RAG — Logistics AI Copilot

## Phần 0: Trợ lý AI Copilot Đa Agent (8 Agents + DeepRAG)

* **Thao tác — Demo 4 kịch bản chứng minh điều phối song song đa chuyên gia & 3 nhánh định tuyến:**
  1. **Lượt 1 — `ERP_DATA` Multi-Agent (3 chuyên gia chạy song song → `Orchestrator` tổng hợp):**
     > `Phân tích rủi ro DEM/DET, đề xuất phương án phân bổ chi phí LCV và rà soát chứng từ còn thiếu cho hồ sơ IMP-2026-0001`
  2. **Lượt 2 — `HYBRID_ERP_RAG` (Tổng hợp ERPNext + Chuyên gia chạy song song DeepRAG):**
     * *Kịch bản A (Phối hợp DeepRAG + Chuyên gia Vận tải trên `IMP-2026-0001`):*
       > `Phân tích rủi ro DEM/DET và kiểm tra căn cứ pháp lý phân loại mã HS cho mặt hàng của hồ sơ IMP-2026-0001`
     * *Kịch bản B (Tổng hợp hồ sơ xe điện `IMP-2026-0004`):*
       > `Tóm tắt tình trạng chi phí và vận đơn của hồ sơ IMP-2026-0004, đồng thời xác định mã HS 8 chữ số cho xe điện VinFast VF 9 trong hồ sơ này.`
  3. **Lượt 3 — `ERP_DATA / analytics_agent` (Thống kê đa hồ sơ):**
     > `Thống kê tổng số hồ sơ Trade Case theo từng điều kiện Incoterms và so sánh chi phí thực tế với dự toán của các lô đang bị vượt ngân sách.`
  4. **Lượt 4 — `DEEP_RAG` Multi-turn & Chống Ảo giác (bấm `+ Cuộc hội thoại mới` trước):**
     * *Câu 1 (cố tình thiếu dữ kiện CBU/CKD):*
       > `Tôi cần nhập khẩu xe ô tô con VinFast VF 9, loại SUV 7 chỗ chở người, sử dụng hoàn toàn động cơ điện, dẫn động AWD, công suất 300 kW, pin lithium-ion 123 kWh. Mã HS 8 chữ số chính xác là bao nhiêu?`
     * *Quan sát:* Trả về `MISSING_PRODUCT_INFO` — **từ chối đoán bừa mã HS**, chỉ hỏi đúng điều kiện phân nhánh trong PDF (nhập nguyên chiếc CBU hay linh kiện rời CKD).
     * *Câu 2 (bổ sung thông tin ngay trong phiên):*
       > `Xe được nhập khẩu nguyên chiếc hoàn chỉnh (CBU), tình trạng mới 100%, không phải dạng CKD, khối lượng toàn bộ theo thiết kế 3,2 tấn.`
     * *Quan sát:* Hệ thống giữ nguyên ngữ cảnh lượt 1, kết hợp Cascade Reranking + Product Review để chốt mã **`8703.80.98`** cùng trích dẫn trang PDF gốc.

---

## Phần 1 — 3 Test Case RAG Lõi

### Case 1 — Chương 84 (Phần XVI: Máy móc, thiết bị điện)
* **Tính năng demo:** Kiểm chứng ngưỡng định lượng (**Quantitative Grounding**) & phân loại đồng thời 2 sản phẩm có ranh giới số học sát nhau (`10,000 kg` vs `10,100 kg`).
* **Prompt:**
  > Hai máy tính xử lý dữ liệu tự động dạng xách tay, có CPU, bàn phím và màn hình tích hợp, chạy Windows, có pin và cùng công dụng. Máy A nặng chính xác 10,000 kg, máy B nặng 10,100 kg. Cả hai có được phân loại vào phân nhóm 8471.30 hay không? Xác định điều kiện pháp lý và hướng phân loại từng máy.
* **Kết quả mong chờ:**
   Máy A (`<= 10 kg`) thuộc phân nhóm **`8471.30`**; Máy B (`> 10 kg`, tích hợp CPU, đơn vị nhập & xuất trong cùng vỏ) không thuộc `8471.30` mà hướng sang phân nhóm **`8471.41`**, viện dẫn đầy đủ Chú giải `6(A)`, `6(B)`, `6(E)` Chương 84.

---

### Case 2 — Chương 71 (Phần XIV: Đá quý, kim loại quý)
* **Tính năng demo:** So sánh 2 sản phẩm **đồ trang sức** có vẻ ngoài giống hệt nhau (cùng phủ vàng 18K) nhưng khác bản chất kim loại nền, sử dụng suy luận **Knowledge Graph Notes** trên Chú giải Chương 71.
* **Prompt:**
  > Hai chiếc dây chuyền được phủ vàng 18K bên ngoài và có màu sắc giống hệt nhau. Dây chuyền A được chế tác từ bạc Sterling 925, sau đó mạ vàng 18K. Dây chuyền B được chế tác từ thép không gỉ, sau đó mạ vàng 18K. Cả hai không đính đá và dùng làm trang sức đeo cổ. Hãy xác định nhóm HS của từng sản phẩm và giải thích vai trò của kim loại nền.
* **Kết quả mong chờ:**
  Tách chuẩn **Dây chuyền A → Nhóm `7113`** (nền bạc Sterling 925 là kim loại quý) và **Dây chuyền B → Nhóm `7117`** (nền thép không gỉ là kim loại cơ bản chỉ tráng mạ vàng), giải thích rõ qua Chú giải `4(A)`, `5`, `6`, `7` và `11` Chương 71.

---

### Case 3 — Chương 87 (Phần XVII: Phương tiện vận tải)
* **Tính năng demo:** Hội thoại nhiều lượt (`NEW_QUESTION` → `MISSING_PRODUCT_INFO` → `FOLLOW_UP` → `RECOMMENDATION`). Khi thiếu dữ kiện quyết định, hệ thống **tuyệt đối không đoán bừa mã HS 8 số** mà chủ động hỏi đúng điểm thiếu.
* **Lượt 1 (Gửi thiếu dữ kiện CBU/CKD):**
  > Tôi cần nhập khẩu xe ô tô con VinFast VF 9, loại SUV 7 chỗ chở người, sử dụng hoàn toàn động cơ điện, dẫn động AWD, công suất 300 kW, pin lithium-ion 123 kWh. Mã HS 8 chữ số chính xác là bao nhiêu?
  * **Kết quả mong chờ:** `MISSING_PRODUCT_INFO`, hỏi rõ: *"Xe ô tô con VinFast VF 9 được nhập khẩu ở dạng CKD (linh kiện rời chưa lắp ráp) hay dạng nguyên chiếc / loại khác?"*.
* **Lượt 2 (Trả lời bổ sung):**
  > Xe được nhập khẩu nguyên chiếc hoàn chỉnh (CBU), tình trạng mới 100%, không phải dạng CKD, khối lượng toàn bộ theo thiết kế 3,2 tấn.
  * **Kết quả mong chờ:** `RECOMMENDATION` → chốt chính xác mã HS 8 số **`87038098`**.

> **Mẹo trình diễn tốc độ (Redis Query Cache):** Sau khi chạy xong 1 lần, nếu hỏi lại đúng câu trên trong buổi demo, hệ thống trả về tức thì từ Redis Cache để cho thấy hiệu năng cache.

---

## Phần 2 — 2 Trade Case Mới Trên ERPNext & Kịch Bản `HYBRID_ERP_RAG`

| Kịch bản | Mã Trade Case | Mặt hàng & Tuyến vận tải | Chức năng dùng để Demo |
| :--- | :--- | :--- | :--- |
| **[DEMO-S6]** | `IMP-2026-0004` | **VinFast VF 9 (CBU 7 chỗ)** · Ocean FOB `Busan → Hai Phong` · Tàu `HMM HANBADA 028W` (trễ +1 ngày) · Freight thực tế `$19,170` vs dự toán `$18,000` | Demo `HYBRID_ERP_RAG` (Phần XVII – Ch.87) & Tờ khai Hải quan có sẵn đề xuất HS `87038098` chờ duyệt |
| **[DEMO-S7]** | `IMP-2026-0005` | **2 mặt hàng trang sức**: Bạc 925 mạ vàng 18K (`100` chiếc) & Thép không gỉ mạ vàng 18K (`200` chiếc) · Air CIF `Hong Kong → SGN` · Thiếu C/O gốc | Demo `HYBRID_ERP_RAG` so sánh đa mặt hàng (Phần XIV – Ch.71) & đối chiếu 2 mã `71131190` / `71171990` trên Tờ khai |

* **Prompt `HYBRID_ERP_RAG` cho `IMP-2026-0004`:**
  > Tóm tắt tình trạng chi phí và vận đơn của hồ sơ IMP-2026-0004, đồng thời xác định mã HS 8 chữ số cho xe điện VinFast VF 9 trong hồ sơ này.
  * **Kết quả mong chờ:** Tier-0 Router `Quyet-1.0-Small` định tuyến đúng **`HYBRID_ERP_RAG`** (độ tin cậy `98%`), đọc số liệu thật từ MariaDB (`HMM HANBADA 028W`, `Busan → Hai Phong`, Freight `$19,170`) kết hợp DeepRAG chốt mã **`87038098`**.

---

## Phần 3 — Demo Nạp Dữ Liệu Qua Staging

1. **Bước 1 — Hỏi trước khi nạp (Chứng minh hệ thống chưa biết Chương 91):**
   > Đồng hồ đeo tay chạy pin, vỏ bằng thép không gỉ, chỉ hiển thị bằng cơ học thuộc mã HS 8 chữ số nào theo Thông tư 31/2022/TT-BTC?
   * **Kết quả LIVE trước khi nạp (`PASS`):** Trả về **`INSUFFICIENT_LEGAL_EVIDENCE`** (dừng an toàn, không bịa mã).
2. **Bước 2 — Nạp file qua giao diện Quản trị Tri thức (`/app/rag-knowledge-base`):**
   * Bấm **Thêm Tài Liệu Mới** → upload `TT31_Chuong_91_Dong_Ho_Demo.docx` → hệ thống tự nhận diện `HS_NOMENCLATURE` và bóc tách thành **26 chunks** (4 Chú giải + 2 Nhóm 4 số + phân nhóm + 13 mã HS 8 số).
   * Mở panel duyệt trong **Vùng đệm Staging** → kiểm tra/sửa thử 1 chunk (nếu muốn show Human Review & Audit History) → bấm **Duyệt tất cả Chunks** → bấm **Đóng gói Snapshot & Nạp vào KB**.
3. **Bước 3 — Hỏi lại ngay câu hỏi Bước 1:**
   * Hệ thống truy xuất được tri thức Chương 91 vừa nạp và đề xuất chính xác mã **`9102.11.00`** (*Đồng hồ đeo tay hoạt động bằng điện, chỉ có mặt hiển thị bằng cơ học, vỏ không bằng kim loại quý*).

