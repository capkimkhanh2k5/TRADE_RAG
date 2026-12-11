# Lời Thuyết Trình Kiến Trúc Hệ Thống AI

## Kiến trúc tích hợp AI theo hướng Multi-Agent Microservices

> *Về mặt kiến trúc tổng thể, đây là mô hình **tích hợp AI theo hướng Multi-Agent Microservices**, kết hợp với lớp **`Frappe Adapter`** — giúp kiểm soát chặt chẽ quyền truy cập dữ liệu ERP theo người dùng, chống rò rỉ dữ liệu, dễ dàng nâng cấp model và mở rộng thêm Agent mới.*

## Phần 1: Luồng điều phối hội thoại AI Copilot

> *Khi **người dùng gửi câu hỏi**, hệ thống nạp ngữ cảnh **Phiên hội thoại** từ **MariaDB (`ERP · Session`)**, gồm **6 đến 8 lượt hội thoại gần nhất** (lịch sử tin nhắn thô) và **trạng thái làm việc hiện tại (`Working State`)** — bộ nhớ có cấu trúc lưu câu hỏi gốc đang theo dõi (`active_question`), các thông tin người dùng mới bổ sung (`supplements`), câu hỏi làm rõ đang chờ trả lời (`pending_questions`) và tóm tắt dữ kiện hồ sơ hoặc mã HS gần nhất (`last_facts`).*
>
> *Câu hỏi cùng ngữ cảnh đó đi qua bộ định tuyến nhẹ **`Quyet-1.0-Small`** để phân loại lượt hỏi và chấm độ tin cậy:*
> *- Nếu độ tin cậy **`< 70`**, yêu cầu được đẩy sang **`LLM Confidence Gate`** để thẩm định lại chính xác hơn.*
> *- Khi độ tin cậy **`>= 70`** hoặc đã qua cổng thẩm định, hệ thống xác định **Loại lượt hỏi**: nếu là **`FOLLOW_UP`**, hệ thống ghép câu hỏi đang xét với dữ kiện mới bổ sung; nếu là **`NEW_QUESTION`**, hệ thống đặt lại câu hỏi mới và xóa phần dữ kiện thiếu cũ.*
>
> *Sau khi chuẩn hóa được câu hỏi và ý định, bộ điều phối sẽ **Chọn nhánh xử lý** theo 4 hướng:*
> *- **Nhánh 1 — `DIRECT_CHAT`:** Với các câu hỏi chung hoặc tổng quát, **AI Agent** tiếp nhận và trả lời trực tiếp.*
> *- **Nhánh 2 — `ERP_DATA`:** Với câu hỏi về số liệu hoặc tình trạng hồ sơ, hệ thống đọc và phân tích dữ liệu thật thông qua **Frappe ORM · MariaDB**, sử dụng Agent chuyên trách hoặc phối hợp nhiều Agent, rồi trả phân tích kèm dữ liệu ERP.*
> *- **Nhánh 3 — `DEEP_RAG`:** Với câu hỏi tra cứu quy định pháp lý hoặc mã HS thuần túy, luồng chuyển thẳng sang hệ thống **DeepRAG** để nhận đề xuất mã HS và nguồn trích dẫn.*
> *- **Nhánh 4 — `HYBRID_ERP_RAG`:** Với câu hỏi cần kết hợp cả hồ sơ thực tế lẫn pháp lý hải quan, hệ thống dùng **ERP + DeepRAG** — đọc dữ kiện mặt hàng từ hồ sơ ERP, ghép mô tả để DeepRAG tra mã HS và căn cứ luật; câu hỏi nghiệp vụ chuyên sâu thì chạy **song song thêm Agent chuyên biệt ERP**, sau đó chuyển cho **Orchestrator** tổng hợp đa nguồn gồm dữ liệu ERP, mã HS, luật và trích dẫn.*
>
> *Cuối cùng, tất cả các nhánh đều **trả kết quả về Copilot**, đồng thời lưu nguồn trích dẫn, lưu lượt hội thoại và ghi nhận các thông tin còn thiếu nếu cần hỏi tiếp.*

---

## Phần 2: Luồng AI nghiệp vụ và hệ sinh thái 8 Agent chuyên biệt


> *Khi một yêu cầu được kích hoạt, hệ thống đi qua lớp **`Frappe Adapter`** để kiểm soát quyền truy cập ERP theo vai trò người dùng và trích xuất đúng phạm vi dữ liệu hồ sơ an toàn. Việc **chọn đúng Agent trong 8 Agent chuyên biệt** hoạt động theo hai cơ chế rõ ràng:*
>
> *- **Thứ nhất, từ các nút bấm trong từng nghiệp vụ hoặc tác vụ nền (ánh xạ trực tiếp 1–1):** Mỗi màn hình nghiệp vụ đều gắn thẳng với đúng Agent phụ trách mảng đó qua các API chuyên biệt.*
>
> *- **Thứ hai, khi chat qua Copilot:** Tầng Decision (`Quyet-1.0-Small` / `LLM Confidence Gate`) xác định nhánh xử lý và bật các cờ công cụ cần dùng (`sub_tools`: chi phí, vận tải, chứng từ/hải quan, kho, sự cố). Dựa vào tín hiệu này cùng ngữ cảnh câu hỏi và hồ sơ, bộ điều phối xử lý theo 3 trường hợp:*
> *  + **Hỏi thống kê đa hồ sơ** (không gắn hồ sơ cụ thể): điều phối sang **`Analytics Agent`** lập kế hoạch truy vấn Frappe ORM chỉ đọc.*
> *  + **Hỏi 1 nghiệp vụ trên 1 hồ sơ:** giao thẳng cho **1 Agent chuyên trách** tương ứng xử lý.*
> *  + **Câu hỏi đa nghiệp vụ(Multi-Agent):** bộ điều phối phân loại, tách và **giao nhiệm vụ chạy song song cho tối đa 3 Agent chuyên biệt**, rồi **`Orchestrator`** tổng hợp lại thành **một báo cáo thống nhất**.*
>
> *Cụ thể vai trò của 8 Agent chuyên biệt gồm:*
>
> *1. **`Orchestrator` (Điều phối & Tổng hợp Copilot / Hải quan):** Điều phối, phân giao nhiệm vụ song song cho nhiều Agent chuyên biệt khi câu hỏi liên phòng ban và tổng hợp báo cáo cuối cùng từ hội thoại, dữ liệu ERP và căn cứ DeepRAG; đồng thời xếp hạng lại, so sánh mã HS8 và soạn mô tả hàng hóa chuẩn khai báo VNACCS.*
>
> *2. **`Case Agent` (Hồ sơ xuất nhập khẩu):** Bóc tách hợp đồng hoặc PO để điền nháp thông tin đối tác, điều kiện Incoterms và danh sách mặt hàng; tóm tắt tiến độ, điểm nghẽn và việc cần làm tiếp theo của hồ sơ.*
>
> *3. **`Document Agent` (Chứng từ):** Bóc tách dữ liệu từ hóa đơn thương mại (CI), phiếu đóng gói (PL) và vận đơn (BL) như số kiện, trọng lượng, số container; tư vấn các chứng từ còn thiếu hoặc cần bổ sung theo Incoterms.*
>
> *4. **`Tracking Agent` (Vận tải):** Tư vấn hướng xử lý dựa trên dự báo trễ lịch trình và cảnh báo phí lưu container, lưu bãi (`DEM/DET`), đồng thời soạn nháp tin nhắn gửi hãng tàu hoặc đơn vị vận chuyển.*
>
> *5. **`Costing Agent` (Chi phí):** Giải thích chênh lệch chi phí, đề xuất quy tắc phân bổ giá vốn nhập khẩu (`LCV`), và bóc tách hóa đơn dịch vụ thành các dòng chi phí nháp.*
>
> *6. **`Warehouse Agent` (Kho):** Đối chiếu số lượng kỳ vọng và thực nhận, phát hiện hàng thiếu hoặc hàng hỏng, rồi soạn nháp phương án xử lý chênh lệch, cách ly hàng và lưu giữ chứng từ.*
>
> *7. **`Exception Agent` (Sự cố):** Phân tích nguyên nhân sự cố, chỉ ra điểm chặn `Stage Gate`, từ đó đề xuất đầu việc xử lý, phòng ban phụ trách và mức độ ưu tiên.*
>
> *8. **`Analytics Agent` (Phân tích đa hồ sơ):** Chuyển câu hỏi thống kê quản trị thành kế hoạch truy vấn Frappe ORM chỉ đọc — tuyệt đối không sinh Raw SQL — và diễn giải số liệu sau khi Frappe thực thi truy vấn đúng theo phân quyền.*
>
> *Mỗi Agent sau khi xử lý đều trả ra **Kết quả có cấu trúc (`MD, JSON, HTML`)**, để tầng **Frappe tiếp nhận và xử lý theo nghiệp vụ**: hiển thị rõ ràng và chỉ dừng ở mức **đề xuất bản nháp**, luôn giữ con người ở vòng kiểm soát cuối cùng trước khi xác nhận lưu hay gửi đi.*



# ĐỌC THÊM ĐỂ HIỂU

## Hệ thống Multi Agent

* **Hệ thống (Integrated Multi-Agent):**
  Là kiến trúc **Multi-Agent tích hợp sâu**: bộ phân loại/định tuyến (`Quyet-1.0-Small` + `sub_tools`), bộ điều phối (`Orchestrator`) và dữ liệu/nghiệp vụ (`Frappe Adapter`) được thiết kế khép kín, **code kiểm soát chủ động luồng đi** ngay trong hệ thống Frappe + AI microservices.

* **Còn nếu dùng MCP (Standardized Tool Gateway):**
  MCP đóng vai trò là **cổng chuẩn dùng chung**: phía Server khai báo sẵn tập công cụ và **phân quyền theo user**, để **bất kỳ AI Agent/Client nào** kết nối vào cũng có thể **tự nhìn thấy các tool trong quyền hạn, tự chọn tool phù hợp và tự gọi để thực hiện tác vụ** (không cần lập trình cứng quy trình rẽ nhánh riêng cho từng app).

**So sánh 1 câu cho dễ nhớ khi thuyết trình:**
> *Cách hiện tại của mình là **"Nhà máy tự động hóa khép kín"** (quy trình cố định, bảo mật RBAC cao, tốc độ tối ưu cho đúng ERP này); còn MCP là **"Ổ cắm chuẩn USB-C"** (mở cổng có phân quyền để mọi AI bên ngoài tự cắm vào chọn tool và thao tác).*

---

## Cấu tạo 1 Agent & Vai trò cổng gác `Frappe Adapter`

* **4 mảnh ghép tạo nên một AI Agent:**
  1. **LLM phân tầng** (`fast` / `balanced` / `deep`) làm bộ não xử lý.
  2. **System Prompt + Schema** để định hình chuyên môn nghiệp vụ và ép chuẩn JSON đầu ra.
  3. **Memory từ MariaDB** (`Working State` + `6–8 lượt chat`) để giữ mạch hội thoại nhiều lượt (riêng các nút nghiệp vụ chạy *stateless*).
  4. **Tools / Dữ liệu nghiệp vụ:** Không cho LLM tự gọi trực tiếp vào API của ERPNext. Toàn bộ việc truy xuất dữ liệu ERPNext (qua Frappe ORM theo đúng quyền RBAC của người dùng) và tra cứu pháp lý (qua DeepRAG) đều đi qua lớp **`Frappe Adapter`** kiểm soát rồi mới nạp vào cho Agent phân tích.

* **`Frappe Adapter` là gì?**
  Là lớp cổng gác bảo mật nằm ngay phía ERP: nó trực tiếp dùng **Frappe ORM** để kiểm tra phân quyền, gom đúng dữ liệu được phép xem từ ERPNext rồi mới đẩy sang cho AI phân tích —> nhờ vậy AI có đủ ngữ cảnh nghiệp vụ để xử lý mà tuyệt đối không thể tự ý gọi API hay đụng thẳng vào database ERPNext.

---

## Cách tương tác qua lại giữa ERPNext và Hệ thống AI

Hai bên **không dùng chung database** và **AI không tự chọc vào MariaDB của ERPNext**. Luồng tương tác diễn ra theo mô hình **ERPNext chủ động đẩy dữ liệu đi – AI phân tích – ERPNext hậu kiểm & giữ quyền ghi**:

1. **Bước 1 — ERPNext chuẩn bị & gác cổng (`Frappe Adapter`):**
   Khi người dùng chat hoặc bấm nút nghiệp vụ trên ERPNext, `Frappe Adapter` kiểm tra quyền RBAC của người dùng đó, dùng Frappe ORM đọc các chứng từ/hồ sơ liên quan (PO, SO, LCV, Trade Case, Vận đơn, Phiếu kho, Sự cố…) và phiên hội thoại, nén thành gói JSON sạch (`facts`) rồi gửi qua HTTP nội bộ (kèm token `X-AI-Agent-Token`) sang `ai-agent-service`.
2. **Bước 2 — Hệ thống AI xử lý độc lập (`ai-router` / `ai-agent-service` / `DeepRAG`):**
   Hệ thống AI nhận gói dữ kiện đã lọc sẵn, kết hợp thêm tra cứu từ **DeepRAG** (nếu cần mã HS/luật), phân tích bằng LLM theo Prompt + Schema rồi trả về kết quả JSON có cấu trúc (phân tích HTML/Markdown, đề xuất bản nháp, hoặc kế hoạch truy vấn ORM dạng JSON đối với `Analytics Agent`).
3. **Bước 3 — ERPNext hậu kiểm & chỉ lưu khi người dùng xác nhận (`Human-in-the-loop`):**
   `Frappe Adapter` nhận kết quả, kiểm tra chữ ký dữ liệu (`scoped_signature` đảm bảo hồ sơ chưa bị sửa trong lúc AI chạy) và lọc HTML an toàn. Cuối cùng, ERPNext hiển thị kết quả dưới dạng **đề xuất bản nháp** — chỉ khi người dùng bấm xác nhận, ERPNext mới ghi chính thức vào cơ sở dữ liệu.


