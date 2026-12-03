# AD-BI-09 · Nghiệm thu Power BI Service

## Chuẩn bị

Ngày 30/11/2026, đã publish báo cáo và semantic model `instacart` vào workspace capacity chia sẻ `instacart-bi`. Kiểm tra qua API xác nhận báo cáo trỏ đúng semantic model. Định nghĩa PBIR đọc lại từ Service có 28 vị trí visual mobile trên đủ 5 trang.

Lượt Refresh đầu tiên trên Service dừng với `ModelRefreshFailed_CredentialsNotSpecified`. Sau khi đăng nhập OAuth2 cho nguồn Databricks, lượt Refresh qua API hoàn tất lúc **09:58:14 ngày 30/11/2026 (UTC+7)**. Truy vấn DAX trực tiếp từ Service xác nhận:

| KPI | Measure trên Service | Tổng từ `kpi_daily` | Kết quả |
|---|---:|---:|---|
| Đơn hàng | 3.346.083 | 3.346.083 | Khớp |
| Số món | 33.819.106 | 33.819.106 | Khớp |
| Doanh thu giả lập | 149.545.597,50 | 149.545.597,50 | Khớp |

`product_360` có **49.688 sản phẩm**. Lượt đối soát này là refresh theo yêu cầu.

## Lịch refresh và App

Đã bật lịch refresh **04:00 UTC+7 hằng ngày** cho semantic model `instacart`. Đọc lại cấu hình Service xác nhận lịch bật, một khung giờ 04:00, múi giờ `SE Asia Standard Time` và đủ bảy ngày. Refresh history ghi ba lượt Scheduled đều Completed từ 01/12 đến 03/12. Lượt 03/12 bắt đầu **04:02:08** và hoàn tất **04:17:45 (UTC+7)**. [Ảnh lịch sử refresh](2026-12-03-scheduled-refresh.jpg).

Đã phát hành `Instacart Analytics` dưới dạng **Org app** trong `instacart-bi`. Service liệt kê hai audience **Quản lý ngành hàng** và **Ban điều hành**. Bản Quản lý ngành hàng có bốn trang Tổng quan, Chi tiết sản phẩm, Thời gian mua và Danh mục, dùng chung semantic model Gold `instacart` với báo cáo đầy đủ.

## Cấu hình cần kiểm

- Publish report `instacart` và semantic model cùng tên. Đăng nhập Databricks bằng OAuth2 ở phần kết nối của semantic model. Đặt lịch Refresh hằng ngày lúc **04:00 UTC+7**, đối chiếu kết quả lượt chạy theo lịch đầu tiên trong Refresh history.
- Tạo App `Instacart Analytics` với hai audience được chỉ định. Quyền audience của Power BI App áp dụng theo report. Dùng một report cho Quản lý ngành hàng gồm trang 1–4 và một report đầy đủ cho Ban điều hành. Hai report dùng chung semantic model `instacart` để áp chung RLS và một lịch refresh.
- Gán tài khoản trường được xác nhận vào vai trò thích hợp tại **Semantic model → Security**. Với người xem App, giới hạn quyền tại audience và giữ chính sách RLS của mô hình.
- Chụp trang Danh mục khi thử DeptManager A, DeptManager B và Executive. Ghi ngành thấy được trong từng lượt. P3 thực hiện Test as role trong Service với các vai trò cần kiểm. Các thành viên còn lại có thể xem bằng Desktop hoặc PDF theo phân việc hiện hành.

## Kiểm chứng App và RLS trên Service ngày 03/12/2026

- [Ảnh workspace](2026-12-03-app-audiences.jpg) xác nhận Org app **Instacart Analytics** và hai audience **Quản lý ngành hàng** và **Ban điều hành**. [Ảnh Manage access](workspace-manage-access.jpg) xác nhận workspace chỉ có **P3 (Admin)**. Thông tin email không xuất hiện trong ảnh.
- [Ảnh Test as role DeptManager](2026-12-03-role-dairy-eggs.jpg) cho thấy người đang đăng nhập chỉ thấy ngành **dairy eggs** ở trang Danh mục. [Ảnh Test as role Executive](2026-12-03-role-executive.jpg) cho thấy trang Danh mục có nhiều ngành và doanh thu toàn hệ thống.
- Gán người được ánh xạ vào **produce** vào vai **DeptManager** trong Security. [Ảnh Test as person](2026-12-03-role-produce.jpg) cho thấy bộ lọc Ngành hàng chỉ có **produce**. Service xác nhận **Assigned roles: DeptManager** và **Effective permission: None** cho tài khoản thử. Phép thử dùng mô phỏng của quản trị viên. Chưa cấp quyền mở App trực tiếp, quyền Build hoặc thành viên workspace.
- Ảnh trên điện thoại thuộc AD-BI-10.
