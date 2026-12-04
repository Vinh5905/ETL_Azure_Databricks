# AD-BI-10 · Kiểm tra App trên điện thoại

Ngày 30/11/2026, mở `Instacart Analytics` trong Power BI Mobile bằng tài khoản P3. Sáu ảnh gốc chụp năm trang của báo cáo điều hành ở chế độ dọc. Đây là lượt kiểm trước các bản sửa cuối.

| Trang | Quan sát | Minh chứng |
|---|---|---|
| Tổng quan | Thẻ Số món và Doanh thu giả lập hiện dạng rút gọn. Giá trị Đơn hàng bị cắt và ký hiệu cạnh Món mỗi đơn hiện thành ô vuông. | [Ảnh Tổng quan](2026-11-30-mobile-tong-quan.jpg) |
| Thời gian mua | Hai nút chuyển đúng giữa ma trận và biểu đồ ngày. Giá trị Đơn hàng và Số món bị cắt ở cả hai trạng thái. | [Theo giờ](2026-11-30-mobile-thoi-gian-mua-theo-gio.jpg) · [Theo ngày](2026-11-30-mobile-thoi-gian-mua-theo-ngay.jpg) |
| Danh mục | Thẻ yêu cầu chọn một nhóm. Bố cục dọc chưa đặt bộ lọc Nhóm sản phẩm và các điều khiển để mở Chi tiết sản phẩm. | [Ảnh Danh mục](2026-11-30-mobile-danh-muc.jpg) |
| Vận hành | Các thẻ và biểu đồ hiển thị theo chiều dọc. Tại thời điểm chụp có 0 đơn trong 5 phút gần nhất. | [Ảnh Vận hành](2026-11-30-mobile-van-hanh.jpg) |

Sau khi cập nhật App ngày 30/11/2026, bộ lọc Nhóm sản phẩm đã dùng được ở bố cục dọc và drill-through mở được trang Chi tiết sản phẩm. [Ảnh Chi tiết sản phẩm sau drill-through](2026-11-30-mobile-chi-tiet-san-pham.jpg) cho thấy tên sản phẩm và nút **Quay lại**. Ba thẻ trạng thái còn bị cắt chữ ở chiều rộng điện thoại. Truy vấn trên semantic model xác nhận sản phẩm trong ảnh có `off_match_status = no_match` và chưa có `image_url`, Nutri-Score hoặc NOVA.

## Kiểm lại bản đã publish

- [#319](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/319) đặt cỡ chữ giá trị của bốn thẻ Chi tiết sản phẩm thành 18 pt trên Desktop và 10 pt trong bố cục điện thoại. Lượt kiểm trên Desktop với Diced Tomatoes (8670) đọc được cả `Không áp dụng` và `Chưa có dữ liệu`.
- Ngày 04/12/2026, đã mở báo cáo `Instacart - Quản lý ngành hàng` trên Service, lọc `canned goods` ở trang Danh mục và drill-through từ Organic Diced Tomatoes (890). Thẻ Khuyến mãi hiện đủ `Không áp dụng`. Sản phẩm này có NOVA bằng 3 nên không dùng để kiểm trạng thái `Chưa có dữ liệu`.
- Cần chụp lại tối thiểu bốn trang từ bản publish hiện tại trên Power BI Mobile, gồm một ảnh Chi tiết sản phẩm đọc được đầy đủ hai trạng thái trên. Các ảnh ngày 30/11 ghi nhận hiện trạng trước sửa.
