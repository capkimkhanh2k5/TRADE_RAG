# KỊCH BẢN DEMO TOÀN BỘ HỆ THỐNG

> **Mục tiêu:**  Tổng quan điều hành → Xử lý nghiệp vụ XNK (Chứng từ/OCR → Hải quan/HS → Vận đơn → Kho → Giá vốn/LCV → Sự cố) → Trợ lý AI Đa Agent → Quản trị Tri thức DeepRAG & Hot Reload Không Downtime.  

---

## Phần 0 — Checklist Chuẩn bị 5 Phút Trước Giờ

### 1. Reset toàn bộ dữ liệu trước buổi demo

Chạy từ thư mục `frappe-bench/` khi không có người thao tác trên site demo.

**macOS / Linux**

```bash
./scripts/sync-demo-data.sh --with-rag
```

**Windows PowerShell**

```powershell
.\scripts\sync-demo-data.ps1 -WithRag
```

Lệnh sao lưu site hiện tại vào `sites/logistics.local/private/backups/` trong Docker, rồi phục hồi MariaDB cùng tệp công khai và tệp riêng tư từ `backups/latest/`. Lệnh cập nhật mốc ngày demo, phục hồi DeepRAG và đồ thị Apache AGE từ `backups/rag/hs_rag_18bb51f9.dump`, xóa cache DeepRAG và nạp lại snapshot gốc chưa có Chương 91. Chờ dòng **`Demo data is ready.`** trước khi trình diễn. Nếu thiếu snapshot, lệnh dừng và báo tên tệp cần bổ sung.

### 2. Khởi động hoặc đồng bộ một phần

- `docker compose up -d` tự nạp snapshot ERPNext cho site mới. Khi site đã tồn tại, hệ thống chạy lại các bước bổ sung dữ liệu demo và ghi kết quả từng bước bằng `[DEMO OK]` hoặc `[DEMO FAILED]`.
- `./scripts/sync-demo-data.sh` hoặc `.\scripts\sync-demo-data.ps1` chỉ reset ERPNext.
- `./scripts/reset-demo-rag.sh` hoặc `.\scripts\reset-demo-rag.ps1` chỉ reset DeepRAG.

### 3. Chuẩn bị sẵn trên Trình duyệt & Máy tính
* Mở sẵn 4 tab trên Chrome/Edge (đã đăng nhập `capkimkhanh@gmail.com`):
  1. `http://localhost:2828/desk/logistics-wizard/executive-dashboard` (Tổng quan Điều hành)
  2. `http://localhost:2828/desk/logistics-wizard/trade-case-overview?case_id=IMP-2026-0005` (Chi tiết Hồ sơ)
  3. `http://localhost:2828/desk/logistics-wizard/logistics-ai-copilot` (AI Copilot Workspace)
  4. `http://localhost:2828/desk/rag-knowledge-base` (Quản trị Tri thức DeepRAG)
* Chuẩn bị sẵn tệp nạp thử ở Chặng 9: `frappe-bench/DataDemo/TT31_Chuong_91_Dong_Ho_Demo.docx`.
* (Tùy chọn giới thiệu kiến trúc đầu buổi): Mở sơ đồ kiến trúc tại `docsTitleProject/assets/global-trade-architecture.png`.

---

## Phần 1 — Kịch Bản Trình Diễn 9 Chặng End-to-End

---

### CHẶNG 1 (2 phút): Bức tranh Tổng thể & Executive Dashboard
* **URL mở:** `http://localhost:2828/desk/logistics-wizard/executive-dashboard`
* **Thao tác:**
  1. Chỉ nhanh các khối KPI tổng hợp (**`17` Trade Cases** gồm `15 đang chạy · 2 đóng`, `15 Import` + `2 Export`; **`33` sự cố mở** trong đó có `9 Nghiêm trọng`; tổng ngân sách thực tế `$560,495` vs dự toán `$502,330`).
  2. Giới thiệu 3 khối điều hành chuyên sâu vừa nâng cấp trên Executive Dashboard:
     * **Dải 6 thẻ điểm nghẽn vận hành** ngay dưới hàng KPI (*Chứng từ thiếu*, *Đang/kẹt thông quan*, *Mất tín hiệu AIS*, *Chưa chốt LCV/Chi phí*, *Bất thường kho/KCS*, *Công việc tồn/quá hạn*) bấm lọc thẳng sang danh sách nghiệp vụ cần xử lý.
     * Bảng **`Hồ Sơ Cần Chú Ý & Điều Hành Ngay (Priority Watchlist)`** hiển thị Top 6 hồ sơ rủi ro cao nhất kèm nút **`Mở Overview →`**.
     * Nút **`Workload & SLA nhân sự`** ở góc trên-phải mở popup tổng hợp tải công việc & danh sách quá hạn SLA toàn hệ thống (có lọc `Tất cả / Công việc / Sự cố`).
  3. Bấm chuyển đổi bộ lọc **`Chu kỳ`** từ mặc định **`Tất cả (all)` → `Hôm nay (today)`** (chỉ còn 1 hồ sơ trọng điểm hôm nay `IMP-2026-0005`) **`→ 30 ngày (30d)`** (8 hồ sơ) **`→ Tất cả (all)`** (đủ 17 hồ sơ / 33 sự cố mở).
  4. Kéo xuống **Action Radar** (`Top 6 / 33 Vấn đề`) → bấm **"Mở Tờ Khai Hải Quan →"** để chứng minh điều hướng thẳng tới chứng từ xử lý ngay.
* **Kết quả kỳ vọng:** Bộ lọc mượt, không reload trang trắng; Action Radar nhảy thẳng vào đúng hồ sơ/tờ khai cần xử lý.
* **Lời dẫn thuyết trình mẫu:**
  > *"Đây là Trung tâm Điều hành Xuất Nhập Khẩu xây dựng trên nền ERPNext & Logistics Wizard. Thay vì phải rời rạc giữa Excel, email hãng tàu và phần mềm kế toán, ban điều hành nhìn thấy ngay sức khỏe của toàn bộ 17 lô hàng theo thời gian thực — từ 6 điểm nghẽn vận hành, danh sách hồ sơ ưu tiên, tải SLA từng nhân sự cho tới giá vốn nhập kho. Từ Action Radar hoặc Priority Watchlist, người phụ trách có thể đi thẳng vào đúng điểm nghẽn chỉ với một cú nhấp chuột."*

---

### CHẶNG 2 (2 phút): Hồ sơ Trade Case, Chứng từ XNK & AI Auto-OCR / Đối chiếu 3 bên
* **Hồ sơ mở:**
  * Đã đối chiếu xong: `IMP-2026-0004` (`/desk/trade-case-overview?case_id=IMP-2026-0004`)
  * Chờ chạy OCR trực tiếp: `IMP-2026-0002` (`/desk/trade-case-overview?case_id=IMP-2026-0002`)
* **Thao tác:**
  1. Ở tab `IMP-2026-0004`, mở khối **Chứng từ (Trade Document)**, bấm xem một tệp PDF đính kèm (`DOC-CI` / `DOC-BL`) để thấy tài liệu thật mở trực tiếp không lỗi.
  2. Chỉ vào trạng thái **`ocr_status = Extracted`** và **`cross_check_status = Matched`** (đối chiếu 3 bên **PO ↔ Commercial Invoice ↔ Packing List / B/L** bằng thuật toán Python tất định, không giao cho LLM tự so sánh số).
  3. Chuyển sang `IMP-2026-0002`, bấm nút **AI Chạy OCR / Tư vấn Checklist** trên chứng từ đang `Pending` (hoặc upload `test/fixtures/sample_bl_s2_mismatch.pdf`) để show `document_agent` trích xuất JSON tức thì.
* **Kết quả kỳ vọng:** PDF mở bình thường; `document_agent` đọc đúng số kiện, trọng lượng, số tiền, container/seal; nếu phát hiện sai lệch giữa CI/PL/BL sẽ gắn cờ `Mismatch`.
* **Lời dẫn thuyết trình mẫu:**
  > *"Ở tầng chứng từ, mỗi Trade Case tự động sinh checklist theo đúng điều kiện Incoterms CIF, FOB, EXW hay DDP. Khi nhân viên tải PDF hóa đơn hoặc vận đơn lên, Document Agent chạy OCR bóc tách cấu trúc JSON qua hàng đợi nền `queue-short`, rồi bước đối chiếu 3 bên bằng Python sẽ kiểm tra khớp từng con số giữa PO, Invoice, Packing List và Bill of Lading theo sai số chuẩn hóa trước khi gửi khai hải quan."*

---

### CHẶNG 3 (2 phút): Tờ khai Hải quan & Phân loại Mã HS (`Green / Yellow / Red`)
* **Hồ sơ mở:**
  * `IMP-2026-0005` (`CDEC-2026-00017` — Hàng trang sức Air CIF, mã `7113.11.90` & `7117.19.90` đang `Proposed`)
  * `IMP-2026-0004` (`CDEC-2026-00016` — VinFast VF9 CBU, luồng **Vàng `Yellow`**, mã `8703.80.98`)
* **Thao tác:**
  1. Mở Tờ khai `CDEC-2026-00017` (của `IMP-2026-0005`): cho xem 2 dòng hàng tưởng giống nhau (*dây chuyền bạc 925 mạ vàng 18K* → `7113.11.90` vs *dây chuyền thép không gỉ mạ vàng 18K* → `7117.19.90`) kèm phần diễn giải căn cứ GIR & Chú giải Chương 71.
  2. Mở `CDEC-2026-00016` (`IMP-2026-0004`): show trạng thái **Luồng Vàng (`Yellow`)** đang chờ đối chiếu C/O & chứng từ giấy (cùng `Green` và `Red` ở các hồ sơ khác), và bấm nút AI ở góc trên-phải thẻ để soạn mô tả hàng hóa chuẩn VNACCS (`customs_draft_desc`).
* **Kết quả kỳ vọng:** AI trả về mô tả khai báo chuẩn nghiệp vụ + căn cứ pháp lý rõ ràng; hoàn toàn ở trạng thái nháp chờ chuyên viên bấm duyệt (`Zero Auto-Submit`).
* **Lời dẫn thuyết trình mẫu:**
  > *"Với khâu Hải quan, hệ thống quản lý đầy đủ cả ba phân luồng Xanh, Vàng, Đỏ. Ở hồ sơ IMP-2026-0005, hai sản phẩm trang sức đều mạ vàng 18K giống hệt nhau bên ngoài, nhưng AI dựa vào Chú giải Chương 71 tách chuẩn cốt bạc Sterling 925 vào nhóm 7113 còn cốt thép không gỉ vào nhóm 7117, tránh rủi ro bị ấn định thuế và phạt chậm thông quan."*

---

### CHẶNG 4 (2 phút): Theo dõi Vận tải (`Shipment Tracking`) & Cảnh báo Rủi ro DEM/DET
* **Hồ sơ mở:** `IMP-2026-0002` (`SHP-IMP-2026-0002` — Trễ `5` ngày), `IMP-2026-0004` (`SHP-IMP-2026-0004` — Đã cập cảng `ATA` 4 ngày trước, sát hạn `DEM=5`), và `TC-2026-00005` (`ST-TOYOTA-RORO-05` — `Stale` 6 ngày).
* **Thao tác:**
  1. Mở Tracking Hub (`/desk/logistics-wizard/shipment-tracking-hub`) hoặc thẻ Tracking của `IMP-2026-0002`: phần **Trung tâm Ngoại lệ & Cảnh báo** tự động lọc sạch chỉ giữ các sự cố thuần vận tải (`8 sự cố`), loại bỏ nhiễu chứng từ/chi phí/kho; khi chọn một lô (ví dụ `SHP-IMP-2026-0002`), cột phải khoanh vùng đúng theo lô đó kèm nút **`Xem tất cả`**.
  2. Bấm nút **AI Phân tích Tracking** (`tracking_agent`) tại góc trên-phải: xem phân tích nguy cơ phát sinh phí lưu container/lưu bãi (**DEM/DET**), cảnh báo stale/delay, và bản nháp tin nhắn/email gửi hãng tàu xin gia hạn free-time.
* **Kết quả kỳ vọng:** `tracking_agent` nhận diện đúng số ngày trễ, hạn free-days DEM (`5` ngày) / DET (`7` ngày) và đề xuất hành động cụ thể.
* **Lời dẫn thuyết trình mẫu:**
  > *"Tracking Agent hợp nhất thuật toán Predictive Guardian: hệ thống không chỉ báo tàu đang ở đâu trên lộ trình 155 chặng, mà chủ động bắt ba tình huống rủi ro thực tế — tàu trễ 5 ngày ở IMP-2026-0002, mất tín hiệu AIS (Stale) ở TC-2026-00005, và đặc biệt lô IMP-2026-0004 đã cập cảng 4 ngày, chỉ còn 24 giờ nữa là chạm ngưỡng tính phí DEM của hãng tàu."*

---

### CHẶNG 5 (1.5 phút): Kiểm đếm Kho & Xử lý Chênh lệch KCS
* **Hồ sơ mở:** `IMP-2026-0003` (`TWHR-2026-00003` — Vòng bi CNC Busan).
* **Thao tác:**
  1. Mở phiếu nhập kho `TWHR-2026-00003`: chỉ rõ số lượng chứng từ `1.000` kiện, thực nhận **`985`**, thiếu **`15`**, hư hỏng **`10`**, cờ cảnh báo `DISCREPANCY`.
  2. Bấm nút **AI** trên thẻ Kho (`warehouse_agent`): AI phân tích nguyên nhân chênh lệch và soạn sẵn **Biên bản giám định hiện trường / yêu cầu bồi thường bảo hiểm** cho thủ kho (`Lê Hoàng Nam`).
* **Kết quả kỳ vọng:** Đề xuất phương án xử lý KCS, hạch toán nhập kho phần đạt chuẩn và lập Action Item điều tra hàng thiếu/hỏng.
* **Lời dẫn thuyết trình mẫu:**
  > *"Khi hàng về kho tại IMP-2026-0003, thủ kho ghi nhận thiếu 15 kiện và hỏng 10 kiện. Hệ thống lập tức khóa cờ cảnh báo Discrepancy, liên kết thẳng với sự cố của Phòng Kho và dùng Warehouse Agent soạn nhanh biên bản giám định bảo hiểm theo đúng số kiện thực tế."*

---

### CHẶNG 6 (2 phút): Quản trị Giá vốn Nhập khẩu (`LCV`), Lợi nhuận Xuất khẩu & Kiểm soát Chi phí
* **Hồ sơ mở:**
  * Nhập khẩu đã kết chuyển LCV: `TC-2026-00001` (`TCS-TC-2026-00001`)
  * Xuất khẩu có doanh thu & lãi ròng thật: `EXP-2026-0002` (`TCS-2026-00005`)
  * Sai lệch chi phí & tách VAT 1331: `TC-2026-00010` (`+140.6%`) và `IMP-2026-0004` (`TCS-2026-00011`)
* **Thao tác:**
  1. Mở `TCS-TC-2026-00001`: chỉ chứng từ gốc `Purchase Receipt` (`MAT-PRE-2026-00004`) và **`Landed Cost Voucher` (`MAT-LCV-2026-00015`)** đã Submit phân bổ `822,960,000 VND` (`$32,400`) vào giá trị lô iPhone (`$550,000`) → tổng giá vốn nhập kho **`$582,400`**.
  2. Mở `TCS-2026-00005` (`EXP-2026-0002`): show kết nối `Sales Invoice` `ACC-SINV-2026-00002` (`update_stock=1`) cho thấy **Doanh thu `$96,000` · Giá vốn COGS `$60,000` · Chi phí Logistics `$4,800` → Lãi gộp `$36,000` (`37.5%`) · Lãi ròng `$31,200` (`32.5%`)**.
  3. Bấm nút **AI Phân tích Chi phí** (`costing_agent`) trên `IMP-2026-0004` (hoặc `TC-2026-00010`) để show tính năng cảnh báo vượt dự toán và lưu ý **tách riêng thuế VAT (TK 1331 theo VAS 02)** không gộp vào giá vốn LCV.
* **Kết quả kỳ vọng:** Số liệu LCV, COGS, Margin đồng nhất tuyệt đối với sổ cái ERPNext.
* **Lời dẫn thuyết trình mẫu:**
  > *"Đây là điểm khác biệt cốt lõi so với các tool rời: toàn bộ Trade Cost Sheet hạch toán thẳng vào sổ cái ERPNext. Với lô nhập khẩu TC-2026-00001, chi phí cước, cảng, bảo hiểm được phân bổ trực tiếp qua Landed Cost Voucher vào giá trị tồn kho. Ở chiều xuất khẩu EXP-2026-0002, hệ thống lấy doanh thu từ Sales Invoice và giá vốn xuất kho thực tế để tính đúng lãi ròng 32,5%, đồng thời Costing Agent cảnh báo tách VAT 1331 theo chuẩn VAS 02 thay vì hạch toán nhầm vào giá vốn."*

---

### CHẶNG 7 (2 phút): Điều phối Sự cố, Quick-Assign, Chuyển cấp (`Escalation`) & An toàn Human-in-the-Loop
* **Hồ sơ mở:** `/desk/logistics-wizard/trade-case-overview?case_id=IMP-2026-0003` (chỉ có 2 ca đã `Escalated`: `EXC-2026-00035` ở `IMP-2026-0003` và `EXC-2026-00043` ở `EXP-2026-0001`).
* **Thao tác:**
  1. Trên **Trade Case Overview** của `IMP-2026-0003`, vào phần **Sự cố & Ngoại lệ đang mở**: thẻ chỉ khoanh vùng đúng các sự cố thuộc riêng `IMP-2026-0003` (trên toàn hệ thống hiện có **44 sự cố**, gồm **33 đang mở** [`31 Open` + `2 Escalated`] và `11 Resolved` phân theo 5 phòng ban — có thể mở bảng tổng hợp toàn hệ thống từ nút **`Workload & SLA nhân sự`** trên Executive Dashboard hoặc danh sách `Shipment Exception`).
  2. Chỉ vào sự cố `Critical` đang ở trạng thái **`Escalated`** (`EXC-2026-00035`) lên `capkimkhanh@gmail.com`.
  3. Bấm **Giao việc nhanh** trên header từng thẻ hoặc bấm nút **AI xử lý** (`exception_agent`) để AI tóm tắt nguyên nhân gốc và đề xuất `Trade Action Item` bản nháp; nút **Theo dõi công việc** cuộn thẳng xuống danh sách đầu việc của hồ sơ.
  4. Nhấn mạnh nguyên tắc **Human-in-the-Loop**: người dùng kiểm tra và tự bấm xác nhận, AI **tuyệt đối không tự ý Submit** chứng từ tài chính hay gửi email ra ngoài.
* **Lời dẫn thuyết trình mẫu:**
  > *"Khi chuỗi cung ứng có sự cố, Quick-Assign cho phép giao ngay cho đúng trưởng bộ phận trong 5 phòng ban. Những sự cố nghiêm trọng quá hạn SLA tự động chuyển cấp Escalated lên Giám đốc vận hành. Exception Agent soạn sẵn phương án khắc phục, nhưng hệ thống khóa chặt cơ chế Human-in-the-Loop: mọi thay đổi DB và thao tác Submit vẫn do con người kiểm duyệt cuối cùng."*

---

### CHẶNG 8 (4 phút): Trợ lý AI Copilot Đa Agent (`ai-router-service` + 8 Agents + DeepRAG)
* **URL mở:** `http://localhost:2828/app/logistics-ai-copilot`
* **Thao tác — Demo 4 kịch bản chứng minh điều phối song song đa chuyên gia & 3 nhánh định tuyến của `Quyet-1.0-Small`:**
  1. **Lượt 1 — `ERP_DATA` Multi-Agent Fan-out (3 chuyên gia chạy song song → `Orchestrator` tổng hợp):**
     > `Phân tích rủi ro DEM/DET, đề xuất phương án phân bổ chi phí LCV và rà soát chứng từ còn thiếu cho hồ sơ IMP-2026-0001`
     * *Quan sát & Nhấn mạnh:*
       * Thanh meta hiển thị các thẻ chuyên gia đã sử dụng: **`Vận tải`** **`Chứng từ`** **`Chi phí`**.
       * Mở **Quá trình suy luận & định tuyến**: hiển thị rõ bước `Multi-Agent Fan-out (3 chuyên gia: tracking_agent, document_agent, costing_agent)` chạy song song theo mô hình 3 pha an toàn luồng với Frappe (*Prepare đọc DB & RBAC trên luồng chính → Parallel HTTP qua `ThreadPoolExecutor` sang `:8003` → Hậu kiểm RBAC & Orchestrator tổng hợp `MULTI_AGENT`*).
       * Câu trả lời tổng hợp đủ 3 mảng nghiệp vụ, giữ nguyên các thao tác nhanh gợi ý từ các chuyên gia (soạn việc, mở vận đơn, chọn thêm chứng từ vào Checklist) cùng **3 nguồn căn cứ**.
  2. **Lượt 2 — `HYBRID_ERP_RAG` Fan-out (Tổng hợp ERPNext + Chuyên gia chạy song song DeepRAG):**
     * *Kịch bản A (Phối hợp DeepRAG + Chuyên gia Vận tải trên `IMP-2026-0001`):*
       > `Phân tích rủi ro DEM/DET và kiểm tra căn cứ pháp lý phân loại mã HS cho mặt hàng của hồ sơ IMP-2026-0001`
       * *Nhấn mạnh:* Thanh meta hiển thị các chuyên gia **`DeepRAG`** **`Vận tải`**, `tracking_agent` chạy song song miễn phí thời gian trong lúc DeepRAG xử lý truy xuất 5 kênh + Apache AGE, giữ nguyên nút thao tác nhanh của `tracking_agent` bên cạnh trích dẫn PDF `[S1]..[Sn]`.
     * *Kịch bản B (Tổng hợp hồ sơ xe điện `IMP-2026-0004`):*
       > `Tóm tắt tình trạng chi phí và vận đơn của hồ sơ IMP-2026-0004, đồng thời xác định mã HS 8 chữ số cho xe điện VinFast VF 9 trong hồ sơ này.`
       * *Nhấn mạnh:* Thinking Steps hiện realtime qua Socket.IO (`Quyet-1.0-Small` → `HYBRID_ERP_RAG`), lấy số liệu thật MariaDB kết hợp DeepRAG chốt `8703.80.98` + trích dẫn PDF `[S1]..[Sn]`.
  3. **Lượt 3 — `ERP_DATA / analytics_agent` (Thống kê đa hồ sơ Zero-Trust ORM):**
     > `Thống kê tổng số hồ sơ Trade Case theo từng điều kiện Incoterms và so sánh chi phí thực tế với dự toán của các lô đang bị vượt ngân sách.`
     * *Nhấn mạnh:* Chạy truy vấn ORM whitelist (`Zero-Trust`, **không cho phép LLM sinh Raw SQL**), tổng hợp đủ cả `CIF`, `FOB`, `EXW`, `DDP` và làm nổi bật ca vượt `+140.6%` (`TC-2026-00010`).
  4. **Lượt 4 — `DEEP_RAG` Multi-turn & Chống Ảo giác (bấm `+ Cuộc hội thoại mới` trước):**
     * *Câu 1 (cố tình thiếu dữ kiện CBU/CKD):*
       > `Tôi cần nhập khẩu xe ô tô con VinFast VF 9, loại SUV 7 chỗ chở người, sử dụng hoàn toàn động cơ điện, dẫn động AWD, công suất 300 kW, pin lithium-ion 123 kWh. Mã HS 8 chữ số chính xác là bao nhiêu?`
     * *Quan sát:* Trả về `MISSING_PRODUCT_INFO` — **từ chối đoán bừa mã HS**, chỉ hỏi đúng điều kiện phân nhánh trong PDF (nhập nguyên chiếc CBU hay linh kiện rời CKD).
     * *Câu 2 (bổ sung thông tin ngay trong phiên):*
       > `Xe được nhập khẩu nguyên chiếc hoàn chỉnh (CBU), tình trạng mới 100%, không phải dạng CKD, khối lượng toàn bộ theo thiết kế 3,2 tấn.`
     * *Quan sát:* Hệ thống giữ nguyên ngữ cảnh lượt 1, kết hợp Cascade Reranking + Product Review để chốt mã **`8703.80.98`** cùng trích dẫn trang PDF gốc.

---

### CHẶNG 9 — CAO TRÀO (3 phút): Quản trị Tri thức DeepRAG & Hot Reload Không Downtime
* **URL mở:** Tab Copilot (`/app/logistics-ai-copilot`) + Tab Quản trị Tri thức (`/app/rag-knowledge-base`)
* **Thao tác 3 bước:**
  1. **Bước 1 — Chứng minh trước khi nạp (Chưa có Chương 91 trong KB):**
     * Trong Copilot (gõ `/new`), hỏi:
       > `Đồng hồ đeo tay chạy pin, vỏ bằng thép không gỉ, chỉ hiển thị bằng cơ học thuộc mã HS 8 chữ số nào theo Thông tư 31/2022/TT-BTC?`
     * *Kết quả:* Trả về **`INSUFFICIENT_LEGAL_EVIDENCE`** (*Safe Abstention* — từ chối an toàn vì Chương 91 chưa có trong kho tri thức, tuyệt đối không bịa mã).
  2. **Bước 2 — Nạp tài liệu `.docx` qua Staging & Human Review:**
     * Chuyển sang `/app/rag-knowledge-base` → bấm **Thêm Tài Liệu Mới** → upload `DataDemo/TT31_Chuong_91_Dong_Ho_Demo.docx`.
     * Hệ thống tự bóc tách cấu trúc **26 chunks** (4 Chú giải + Nhóm `91.01`, `91.02` + 13 mã HS 8 số).
     * Mở **Vùng đệm Staging**, duyệt nhanh 1 chunk để minh họa Human-in-the-Loop Review → bấm **Duyệt tất cả Chunks** → bấm **Đóng gói Snapshot & Nạp vào KB**.
  3. **Bước 3 — Hỏi lại ngay câu Bước 1:**
     * Quay lại Copilot (gõ `/new`) và gửi lại nguyên văn câu hỏi đồng hồ đeo tay.
     * *Kết quả:* Trả về ngay mã chính xác **`9102.11.00`** (*Đồng hồ đeo tay hoạt động bằng điện, chỉ có mặt hiển thị bằng cơ học, vỏ không bằng kim loại quý*) kèm trích dẫn nguồn vừa nạp!
* **Lời dẫn giải thích cơ chế kỹ thuật (gây ấn tượng mạnh với Hội đồng):**
  > *"Quá trình vừa diễn ra gọi là **Atomic Snapshot Swap & Hot Reload** không downtime: hệ thống tạo một Snapshot độc lập mới gộp tri thức Chương 91, tận dụng Embedding Cache để không phải tính lại 5.967 vector cũ, đồng bộ vào PostgreSQL pgvector và đồ thị Apache AGE, rồi tráo con trỏ `rag.active` nguyên tử. Ngay lập tức API `/reload` cập nhật lại Retriever trên RAM trong vài giây mà giữ nguyên các mô hình BGE-M3 và Qwen3-Reranker đang warm sẵn, đồng thời tự xóa Redis Cache cũ để câu trả lời tiếp theo cập nhật tức thì."*

---

## Phần 2 — Xử lý Nhanh Nếu Gặp Sự Cố Khi Trình Diễn (Plan B)

| Tình huống phát sinh | Cách xử lý trong 30 giây |
| :--- | :--- |
| DeepRAG báo quá tải LLM / timeout do mạng | Kiểm tra `./scripts/reset-demo-rag.sh` hoặc gửi lại câu hỏi (lượt thành công trước đã được lưu trên Redis Cache `deeprag:v7:*` phản hồi `< 100ms`) |
| Muốn chạy lại từ đầu phần demo Chương 91 giữa các lượt chấm | Chạy `./scripts/reset-demo-rag.sh` (~15 giây), quay lại tab Copilot gõ `/new` |
| Cần đồng bộ máy mới cho thành viên trước khi lên bục | Chạy `./scripts/sync-demo-data.sh --with-rag` (macOS/Linux) hoặc `.\scripts\sync-demo-data.ps1 -WithRag` (Windows) |
