# AD-BI-09 · Nghiệm thu Power BI Service

## Chuẩn bị

Ngày 30/11/2026, đã publish báo cáo và semantic model `instacart` vào workspace capacity chia sẻ `instacart-bi`. Kiểm tra qua API xác nhận báo cáo trỏ đúng semantic model. Định nghĩa PBIR đọc lại từ Service có 28 vị trí visual mobile trên đủ 5 trang.

Lượt Refresh đầu tiên trên Service dừng với `ModelRefreshFailed_CredentialsNotSpecified`. Cần cấu hình OAuth2 cho kết nối Databricks của semantic model trước khi đối chiếu KPI Gold hoặc xác nhận lịch refresh. Lịch hiện đang tắt.

## Cấu hình cần kiểm

- Publish report `instacart` và semantic model cùng tên. Đăng nhập Databricks bằng OAuth2 ở phần kết nối của semantic model. Đặt lịch Refresh hằng ngày lúc **04:00 UTC+7**, đối chiếu kết quả lượt chạy theo lịch đầu tiên trong Refresh history.
- Tạo App `Instacart Analytics` với hai audience được chỉ định. Quyền audience của Power BI App áp dụng theo report. Dùng một report cho Quản lý ngành hàng gồm trang 1–4 và một report đầy đủ cho Ban điều hành. Hai report dùng chung semantic model `instacart` để áp chung RLS và một lịch refresh.
- Gán tài khoản trường được xác nhận vào vai trò thích hợp tại **Semantic model → Security**. Với người xem App, giới hạn quyền tại audience và giữ chính sách RLS của mô hình.
- Chụp trang Danh mục khi thử DeptManager A, DeptManager B và Executive. Ghi ngành thấy được trong từng lượt. Hai thành viên xem App bằng tài khoản trường có Pro hoặc trial còn hạn và tự chụp minh chứng.

Kết quả App, quyền truy cập, ảnh trên điện thoại và lịch sử refresh sẽ được ghi sau khi xác minh trên Service.
