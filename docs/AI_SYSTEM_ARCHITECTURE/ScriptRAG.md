# Lời Thuyết Trình Hai Luồng DeepRAG

## Slide 1: Luồng nạp tri thức DeepRAG

> *Luồng bắt đầu khi hệ thống tiếp nhận **tài liệu DOCX** — gồm biểu thuế HS hoặc các văn bản pháp lý, chú giải. Tài liệu lập tức đi qua bước **phân tích và chuẩn hóa** để nhận diện loại tài liệu và tách đoạn theo chiến lược riêng: **biểu thuế HS** được bóc tách theo cấu trúc cây phân cấp giữ nguyên quan hệ cha–con, còn **văn bản pháp lý và chú giải** được tách theo từng điều khoản.*
>
> *Thay vì nạp thẳng vào cơ sở dữ liệu, các đoạn đã tách cùng cấu trúc và kết quả kiểm tra ban đầu được đưa vào **vùng đệm Staging**. Tại đây, người phụ trách sẽ **rà soát** trực tiếp từng đoạn: có thể chỉnh sửa, phê duyệt hoặc loại bỏ.*
>
> *Tiếp theo, hệ thống kiểm tra điều kiện **tạo Snapshot**: nếu vẫn còn đoạn chờ rà soát hoặc chưa có đoạn nào được duyệt, luồng sẽ quay vòng để tiếp tục rà soát. Khi đã đủ điều kiện, hệ thống chỉ lấy các đoạn đã được duyệt để đóng gói thành **Snapshot mới** và đẩy vào luồng nạp tri thức.*
>
> *Ở bước xử lý nạp, hệ thống **gộp dữ liệu cũ đang hoạt động với các đoạn mới đã duyệt và chuẩn bị vector** bằng cách tái sử dụng các vector embedding cũ của những đoạn không thay đổi và chỉ tính toán embedding cho phần còn thiếu. Sau đó, dữ liệu được **ghi chỉ mục và kiểm tra** đồng bộ vào **PostgreSQL** — gồm vector trong `pgvector`, đồ thị phân cấp HS trong `Apache AGE`, và kiểm đếm lại số lượng đoạn.*
>
> *Nếu phát sinh **lỗi trước khi kích hoạt**, hệ thống ghi trạng thái job thất bại và dừng ngay trước bước chuyển đổi để bảo toàn dữ liệu đang chạy. Khi kiểm tra thành công, hệ thống **kích hoạt Snapshot mới** bằng cách cập nhật con trỏ `rag.active`, thực hiện **Hot Reload** nạp Snapshot và đồ thị mới thẳng vào bộ nhớ, đồng thời dọn cache truy vấn cũ trên **Redis** khi Redis khả dụng. Nhờ đó, Copilot ngay lập tức truy xuất và dẫn nguồn theo kho tri thức mới mà không gián đoạn.*

---

## Slide 2: Luồng truy xuất (Retrieval), Graph và Thẩm định

> *Khi nhận một **câu hỏi về mã HS hoặc pháp lý**, hệ thống trước hết kiểm tra **Redis Cache**. Nếu trúng cache, hệ thống trả kết quả ngay lập tức; nếu chưa có, câu hỏi đi vào **`QueryPlanner`** để xác định mục tiêu và mở rộng câu truy vấn.*
>
> *Từ kho dữ liệu **PostgreSQL(`pgvector` và `Apache AGE`)**, quá trình truy xuất chạy song song ba hướng:*
> *- **Hướng thứ nhất** là tìm kiếm **Hybrid 5 kênh** trực tiếp trên bản ghi nguồn: kết hợp `Dense (0,35)` và `Sparse (0,15)` từ `BGE-M3` cùng `BM25 (0,35)`, `FTS (0,05)` và khớp chính xác `Exact (0,1)`, rồi trộn bằng `Weighted RRF`.*
> *- **Hướng thứ hai** là tạo **Context từ Graph**: nối sẵn đoạn nguồn với nhánh HS và các cấp cha trong đồ thị, rồi tìm kiếm trên văn bản đầy đủ ngữ cảnh đó bằng cả **Dense Context** (vector) và **BM25 Context** (từ khóa).*
> *- **Hướng thứ ba** là **mở rộng qua Apache AGE**: lấy **12 nguồn** đầu từ Hybrid 5 kênh và **4 nguồn** đầu từ Dense Context làm hạt giống, đi theo cạnh đồ thị để kéo thêm các node tổ tiên, nhánh HS và chú giải pháp lý liên kết, đồng thời chấm lại độ tương đồng vector cho các nút hàng xóm trước khi đưa vào hợp nhất.*
>
> *Kết quả từ cả bốn nguồn được **hợp nhất theo ID nguồn (tối đa 160 ứng viên)** theo tỉ trọng: Trực tiếp `0,65`, BM25 Context `0,125`, Dense Context `0,125`, và Graph `0,1`.*
>
> *Danh sách 160 ứng viên sau đó đi qua **Cascade Rerank 2 tầng** để cân bằng tốc độ và độ chính xác: tầng 1 dùng **`BGE-reranker-v2-m3`** (Cross-Encoder gọn, nhanh) lọc thô và chấm lại **100 nguồn**, sau đó tầng 2 đưa **30 nguồn tinh nhất** qua **`Qwen3-Reranker-0.6B`** (LLM-based Reranker đọc thêm chỉ dẫn nghiệp vụ hải quan để chấm sâu) trong khi tối đa **70 nguồn** còn lại giữ nguyên thứ hạng, tạo ra **Pool đã xếp hạng tối đa 100 nguồn**.*
>
> *Từ Pool này, hệ thống trích ra **Top 10 nguồn hỗn hợp** (gồm HS, GIR, chú giải, điều khoản) và **Shortlist HS8** (ứng viên mã HS 8 số từ toàn bộ pool), kèm nhãn **`Semantic intent`** được tính từ câu hỏi chỉ đóng vai trò metadata tư vấn; rồi gom toàn bộ **Nguồn chính, nguồn được dẫn và ứng viên HS8** vào **Gói bằng chứng**.*
>
> *Cuối cùng, **LLM soạn câu trả lời theo mục tiêu** dựa trên Gói bằng chứng, rồi đi qua **Thẩm định & Đối chiếu kết quả** gồm hai lớp: **lớp kiểm tra cứng bằng code** (đối chứng mã HS, nhánh phân cấp trên đồ thị, điều kiện; kiểm schema, ID và trích dẫn gốc nguyên văn) và **lớp LLM thẩm định chéo** để đánh giá lập luận đã thuyết phục hay còn thiếu thuộc tính quyết định của hàng hóa. Dựa vào kết quả kiểm tra này, hệ thống rẽ nhánh xử lý:*
> *- Nếu **thiếu nguồn** và còn ngân sách: chạy **truy xuất bổ sung**, có nguồn mới thì cập nhật lại Gói bằng chứng và soạn lại; nếu không có nguồn mới thì báo chưa thể kết luận.*
> *- Nếu **đủ căn cứ**: trả lời hoặc đề xuất mã HS kèm căn cứ và vị trí nguồn.*
> *- Nếu **thiếu dữ kiện**: hỏi thêm đúng thuộc tính hàng hóa còn thiếu.*
> *- Nếu **chưa đủ căn cứ**: báo chưa thể kết luận và nêu rõ phần thiếu hoặc cần rà soát.*
>
> *Kết thúc luồng, hệ thống trả về **kết quả, trích dẫn và trạng thái** cho người dùng.*

---

## Làm rõ hai bộ Vector trong hệ thống (đều tạo từ `BAAI/bge-m3`)


| Tên gọi gợi ý | Lấy từ dữ liệu nào? | Lưu ở đâu? | Dùng cho bước nào? |
| :--- | :--- | :--- | :--- |
| **Vector bản ghi gốc** *(Chunk Embedding)* | Encode riêng nội dung **từng chunk đơn lẻ** (mỗi điều khoản luật, chú giải hoặc dòng mô tả mã HS). | Lưu cứng trong **PostgreSQL(`pgvector`)**. | Phục vụ nhánh tìm kiếm **Hybrid 5 kênh** trực tiếp. |
| **Vector ngữ cảnh nối cây** *(Context Embedding)* | Dùng **Graph** nối sẵn văn bản của node đó với **toàn bộ cấp cha đi ngược lên gốc** (chưa kèm chú giải), rồi mới encode chuỗi đầy đủ này. | Cache và nạp thành ma trận trên **RAM**. | Phục vụ kênh **Dense Context** và chấm điểm độ tương đồng cho các nút **hàng xóm kéo từ Apache AGE**. |

### Lời giải thích ngắn khi thuyết trình

> *"Trong hệ thống không chỉ có một bộ vector, mà có hai bộ vector bổ trợ cho nhau, cùng được sinh từ model `BGE-M3`:*
> *- Thứ nhất là **Vector bản ghi gốc**, được tạo từ từng đoạn luật hay từng dòng mã HS đứng riêng lẻ và lưu cứng trong **PGVector** để tìm kiếm trực tiếp.*
> *- Thứ hai là **Vector ngữ cảnh nối cây**, được tạo bằng cách dùng đồ thị nối sẵn nội dung từ cấp cha đến nút lá để bù ngữ nghĩa cho những dòng biểu thuế ngắn hoặc cụt nghĩa (như 'Loại khác'), rồi cache thành file và nạp sẵn lên **RAM**. Nhờ nạp trên RAM, bước **Dense Context** và bước chấm điểm các nhánh **hàng xóm từ Apache AGE** tính toán độ tương đồng gần như tức thì mà không làm phình hay xáo trộn bảng vector gốc trong PostgreSQL."*

### Lý do chọn thiết kế GraphRAG + LLM mà kh xây dựng Đồ thị tri thức suy diễn tự động

"Vì hệ thống ở đây cần cả xử lý cả biểu thuế, bộ luật, các quy tắc, mã phân loại nên sử dụng GraphRAG + LLM. Với bài toán hải quan có mô tả hàng hóa rất tự do và văn bản pháp lý thay đổi thường xuyên, việc xây dựng một Ontology KG suy diễn tự động hoàn toàn là cực kỳ tốn kém và cứng nhắc. Thiết kế Đồ thị tri thức hướng cấu trúc (GraphRAG) + LLM + Kiểm chứng cứng là điểm cân bằng tối ưu: vừa tận dụng khả năng hiểu ngôn ngữ tự nhiên của LLM, vừa giữ được kỷ luật phân cấp và dẫn chứng pháp lý chặt chẽ của đồ thị."

### Lý do dùng Cascade Rerank 2 tầng (`BGE-reranker-v2-m3` → `Qwen3-Reranker-0.6B`)

"Cả hai mô hình đều là Reranker ngữ nghĩa (không phải một cái ngữ nghĩa, một cái từ khóa). Hệ thống chia làm 2 tầng để giải bài toán đánh đổi giữa **Tốc độ** và **Độ chính xác**: `BGE-reranker-v2-m3` là Cross-Encoder gọn nên chấm nhanh được cả **100 ứng viên** để lọc thô; còn `Qwen3-Reranker-0.6B` là LLM-based Reranker có hỗ trợ đọc thêm chỉ dẫn (`instruction`) chuyên ngành hải quan nên đánh giá ngữ nghĩa sâu và chuẩn hơn nhưng chạy nặng hơn nhiều — vì vậy chỉ đưa **30 nguồn tinh nhất** qua Qwen3 chấm sâu, giữ nguyên hạng tối đa 70 nguồn còn lại."