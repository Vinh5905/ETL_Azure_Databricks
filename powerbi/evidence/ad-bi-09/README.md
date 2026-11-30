# AD-BI-09 · Nghiệm thu Power BI Service

## Chuẩn bị

Ngày 30/11/2026, đã kiểm kê workspace `instacart-bi` trên Power BI Service. Workspace dùng capacity chia sẻ và hiện có report thử. Report chính và semantic model `instacart` chưa xuất hiện trong lần kiểm kê.

## Cấu hình cần kiểm

- Publish report `instacart` và semantic model cùng tên. Đăng nhập Databricks bằng OAuth2 ở phần kết nối của semantic model. Đặt lịch Refresh hằng ngày lúc **04:00 UTC+7**, đối chiếu kết quả lượt chạy theo lịch đầu tiên trong Refresh history.
- Tạo App `Instacart Analytics` với hai audience được chỉ định. Quyền audience của Power BI App áp dụng theo report. Dùng một report cho Quản lý ngành hàng gồm trang 1–4 và một report đầy đủ cho Ban điều hành. Hai report dùng chung semantic model `instacart` để áp chung RLS và một lịch refresh.
- Gán tài khoản trường được xác nhận vào vai trò thích hợp tại **Semantic model → Security**. Với người xem App, giới hạn quyền tại audience và giữ chính sách RLS của mô hình.
- Chụp trang Danh mục khi thử DeptManager A, DeptManager B và Executive. Ghi ngành thấy được trong từng lượt. Hai thành viên xem App bằng tài khoản trường có Pro hoặc trial còn hạn và tự chụp minh chứng.

Trạng thái publish, App, quyền truy cập, ảnh và lịch sử refresh sẽ được ghi sau khi xác minh trên Service.
