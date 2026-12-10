# Lời Thuyết Trình Kiến Trúc Hệ Thống AI


## Phần 1: Luồng điều phối hội thoại AI Copilot

> *"Khi **người dùng gửi câu hỏi**, hệ thống trước hết nạp ngữ cảnh **Phiên hội thoại** từ **MariaDB (`ERP · Session`)**, gồm **6 đến 8 lượt hội thoại gần nhất** (lịch sử tin nhắn thô) và **trạng thái làm việc hiện tại (`Working State`)** — bộ nhớ có cấu trúc lưu câu hỏi gốc đang theo dõi (`active_question`), các thông tin người dùng mới bổ sung (`supplements`), câu hỏi làm rõ đang chờ trả lời (`pending_questions`) và tóm tắt dữ kiện hồ sơ hoặc mã HS gần nhất (`last_facts`).*
>
> *Câu hỏi cùng ngữ cảnh đó đi qua bộ định tuyến nhẹ **`Quyet-1.0-Small`** để phân loại lượt hỏi và chấm độ tin cậy:*
> *- Nếu độ tin cậy **`< 70`**, yêu cầu được đẩy sang **`LLM Confidence Gate`** để thẩm định lại chính xác hơn.*
> *- Khi độ tin cậy **`>= 70`** hoặc đã qua cổng thẩm định, hệ thống xác định **Loại lượt hỏi**: nếu là **`FOLLOW_UP`**, hệ thống ghép câu hỏi đang xét với dữ kiện mới bổ sung; nếu là **`NEW_QUESTION`**, hệ thống đặt lại câu hỏi mới và xóa phần dữ kiện thiếu cũ.*
>
> *Sau khi chuẩn hóa được câu hỏi và ý định, bộ điều phối sẽ **Chọn nhánh xử lý** theo 4 hướng:*
> *- **Nhánh 1 — `DIRECT_CHAT`:** Với các câu hỏi chung hoặc tổng quát, **AI Agent** tiếp nhận và trả lời trực tiếp.*
> *- **Nhánh 2 — `ERP_DATA`:** Với câu hỏi về số liệu hoặc tình trạng hồ sơ, hệ thống đọc và phân tích dữ liệu thật thông qua **Frappe ORM · MariaDB** (và Agent chuyên trách nếu cần), rồi trả phân tích kèm dữ liệu ERP.*
> *- **Nhánh 3 — `DEEP_RAG`:** Với câu hỏi tra cứu quy định pháp lý hoặc mã HS thuần túy, luồng chuyển thẳng sang hệ thống **DeepRAG** để nhận đề xuất mã HS và nguồn trích dẫn.*
> *- **Nhánh 4 — `HYBRID_ERP_RAG`:** Với câu hỏi cần kết hợp cả hồ sơ thực tế lẫn pháp lý hải quan, hệ thống dùng **ERP + DeepRAG** — đọc dữ kiện mặt hàng từ hồ sơ ERP, ghép mô tả để DeepRAG tra mã HS và căn cứ luật, sau đó chuyển cho **AI Agent · Deep** tổng hợp đa nguồn gồm dữ liệu ERP, mã HS, luật và trích dẫn.*
>
> *Cuối cùng, tất cả các nhánh đều **trả kết quả về Copilot**, đồng thời lưu nguồn trích dẫn, lưu lượt hội thoại và ghi nhận các thông tin còn thiếu nếu cần hỏi tiếp."*

---

## Phần 2: Luồng AI nghiệp vụ và hệ sinh thái 8 Agent chuyên biệt

> *"Chuyển sang nửa bên phải là luồng **AI nghiệp vụ và dịch vụ dùng chung**, phục vụ trực tiếp cho các tác vụ chuyên sâu trong quy trình xuất nhập khẩu và logistics.*
>
> *Khi một **tác vụ nghiệp vụ hoặc tác vụ nền** được kích hoạt, yêu cầu đi qua lớp **`Frappe Adapter`** để kiểm soát quyền truy cập ERP theo vai trò người dùng và trích xuất đúng phạm vi dữ liệu hồ sơ an toàn. Từ đây, hệ thống **chọn Agent theo tác vụ** trong 8 Agent chuyên biệt:*
>
> *1. **`Orchestrator` (Tổng hợp Copilot và hải quan):** Tổng hợp câu trả lời từ hội thoại, dữ liệu ERP và căn cứ DeepRAG; đồng thời xếp hạng lại, so sánh mã HS8 và soạn mô tả hàng hóa chuẩn khai báo VNACCS.*
> *2. **`Case Agent` (Hồ sơ xuất nhập khẩu):** Bóc tách hợp đồng hoặc PO để điền nháp thông tin đối tác, điều kiện Incoterms và danh sách mặt hàng; tóm tắt tiến độ, điểm nghẽn và việc cần làm tiếp theo của hồ sơ.*
> *3. **`Document Agent` (Chứng từ):** Bóc tách dữ liệu từ hóa đơn thương mại (CI), phiếu đóng gói (PL) và vận đơn (BL) như số kiện, trọng lượng, số container; tư vấn các chứng từ còn thiếu hoặc cần bổ sung theo Incoterms.*
> *4. **`Tracking Agent` (Vận tải):** Tư vấn hướng xử lý dựa trên dự báo trễ lịch trình và cảnh báo phí lưu container, lưu bãi (`DEM/DET`), đồng thời soạn nháp tin nhắn gửi hãng tàu hoặc đơn vị vận chuyển.*
> *5. **`Costing Agent` (Chi phí):** Giải thích chênh lệch chi phí, đề xuất quy tắc phân bổ giá vốn nhập khẩu (`LCV`), và bóc tách hóa đơn dịch vụ thành các dòng chi phí nháp.*
> *6. **`Warehouse Agent` (Kho):** Đối chiếu số lượng kỳ vọng và thực nhận, phát hiện hàng thiếu hoặc hàng hỏng, rồi soạn nháp phương án xử lý chênh lệch, cách ly hàng và lưu giữ chứng từ.*
> *7. **`Exception Agent` (Sự cố):** Phân tích nguyên nhân sự cố, chỉ ra điểm chặn `Stage Gate`, từ đó đề xuất đầu việc xử lý, phòng ban phụ trách và mức độ ưu tiên.*
> *8. **`Analytics Agent` (Phân tích đa hồ sơ):** Chuyển câu hỏi thống kê quản trị thành kế hoạch truy vấn Frappe ORM chỉ đọc — tuyệt đối không sinh Raw SQL — và diễn giải số liệu sau khi Frappe thực thi truy vấn đúng theo phân quyền.*
>
> *Mỗi Agent sau khi xử lý đều trả ra **Kết quả có cấu trúc (`MD, JSON, HTML`)**, để tầng **Frappe tiếp nhận và xử lý theo nghiệp vụ**: hiển thị rõ ràng và chỉ dừng ở mức **đề xuất bản nháp**, luôn giữ con người ở vòng kiểm soát cuối cùng trước khi xác nhận lưu hay gửi đi."*
