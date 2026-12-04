# AD-BI-10 · Kiểm tra App trên điện thoại

Ngày 30/11/2026, mở `Instacart Analytics` trong Power BI Mobile bằng tài khoản P3. Sáu ảnh gốc chụp năm trang của báo cáo điều hành ở chế độ dọc. Đây là lượt kiểm trước các bản sửa cuối.

| Trang | Quan sát | Minh chứng |
|---|---|---|
| Tổng quan | Thẻ Số món và Doanh thu giả lập hiện dạng rút gọn. Giá trị Đơn hàng bị cắt và ký hiệu cạnh Món mỗi đơn hiện thành ô vuông. | [Ảnh Tổng quan](2026-11-30-mobile-tong-quan.jpg) |
| Thời gian mua | Hai nút chuyển đúng giữa ma trận và biểu đồ ngày. Giá trị Đơn hàng và Số món bị cắt ở cả hai trạng thái. | [Theo giờ](2026-11-30-mobile-thoi-gian-mua-theo-gio.jpg) · [Theo ngày](2026-11-30-mobile-thoi-gian-mua-theo-ngay.jpg) |
| Danh mục | Thẻ yêu cầu chọn một nhóm. Bố cục dọc chưa đặt bộ lọc Nhóm sản phẩm và các điều khiển để mở Chi tiết sản phẩm. | [Ảnh Danh mục](2026-11-30-mobile-danh-muc.jpg) |
| Vận hành | Các thẻ và biểu đồ hiển thị theo chiều dọc. Tại thời điểm chụp có 0 đơn trong 5 phút gần nhất. | [Ảnh Vận hành](2026-11-30-mobile-van-hanh.jpg) |

Sau khi cập nhật App ngày 30/11/2026, bộ lọc Nhóm sản phẩm đã dùng được ở bố cục dọc và drill-through mở được trang Chi tiết sản phẩm. [Ảnh Chi tiết sản phẩm sau drill-through](2026-11-30-mobile-chi-tiet-san-pham.jpg) cho thấy tên sản phẩm và nút **Quay lại**. Ba thẻ trạng thái còn bị cắt chữ ở chiều rộng điện thoại. Truy vấn trên semantic model xác nhận sản phẩm trong ảnh có `off_match_status = no_match` và chưa có `image_url`, Nutri-Score hoặc NOVA.

## Nghiệm thu bản đã publish ngày 04/12/2026

- [#319](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/319) đặt cỡ chữ giá trị của bốn thẻ Chi tiết sản phẩm thành 18 pt trên Desktop và 10 pt trong bố cục điện thoại. Lượt kiểm trên Desktop với Diced Tomatoes (8670) đọc được cả `Không áp dụng` và `Chưa có dữ liệu`.
- Ngày 04/12/2026, đã mở báo cáo `Instacart - Quản lý ngành hàng` trên Service, lọc `canned goods` ở trang Danh mục và drill-through từ Organic Diced Tomatoes (890). Thẻ Khuyến mãi hiện đủ `Không áp dụng`. Sản phẩm này có NOVA bằng 3 nên không dùng để kiểm trạng thái `Chưa có dữ liệu`.
- Đã mở báo cáo `instacart` đã publish trong workspace `instacart-bi` bằng Power BI Mobile trên điện thoại Android của P3. Ảnh chụp trực tiếp ở 720 × 1600 px.

| Trang | Kết quả kiểm trên điện thoại | Minh chứng |
|---|---|---|
| Tổng quan | Đọc được 3.346.083 đơn hàng, các KPI còn lại và biểu đồ doanh thu theo tháng. | [Tổng quan](2026-12-04-mobile-tong-quan.png) |
| Chi tiết sản phẩm | Drill-through từ Danh mục đến `Spinach Peas & Pear Stage 2 Baby Food`. Thẻ Khuyến mãi hiện đủ `Không áp dụng`, hai thẻ Nutri-Score và NOVA hiện đủ `Chưa có dữ liệu`. Nút **Quay lại** đưa về Danh mục. | [Chi tiết sản phẩm](2026-12-04-mobile-chi-tiet-san-pham.png) |
| Thời gian mua | Hai nút bookmark đổi giữa ma trận theo giờ và biểu đồ theo ngày. KPI Đơn hàng hiện đủ chữ số. | [Theo giờ](2026-12-04-mobile-thoi-gian-mua-theo-gio.png) · [Theo ngày](2026-12-04-mobile-thoi-gian-mua-theo-ngay.png) |
| Danh mục | Lọc `baby food formula`, đọc được KPI và bảng sản phẩm. Chọn một dòng để mở Chi tiết sản phẩm. | [Danh mục](2026-12-04-mobile-danh-muc.png) |
| Vận hành | KPI hiển thị 0 đơn trong 5 phút gần nhất và biểu đồ độ trễ đã tải. | [Vận hành](2026-12-04-mobile-van-hanh.png) |

Đủ bốn trang yêu cầu có bố cục mobile trong PBIP và ảnh từ bản publish trên điện thoại. Lượt kiểm này tập trung vào hiển thị và điều hướng. Việc xác nhận dữ liệu stream tự cập nhật thuộc diễn tập G4.
