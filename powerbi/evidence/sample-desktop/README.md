# Kiểm tra Power BI bằng dữ liệu mẫu

Tạo bản PBIP CSV theo [hướng dẫn](../../README.md#dựng-báo-cáo-bằng-dữ-liệu-mẫu).
Trong Power BI Desktop, chọn **Home → Refresh**. Bộ lọc, số đo và bố cục dùng
dữ liệu mẫu. Ảnh điện thoại trong thư mục này là chế độ Mobile layout của
Desktop.

| Trang | Desktop mẫu | Mobile trong Desktop trước lượt chỉnh #291 |
| --- | --- | --- |
| Tổng quan | [Hai trang đầu](desktop-overview.png) · [Có bảng sản phẩm](desktop-overview-products.png) | [Ảnh](mobile-overview.png) |
| Chi tiết sản phẩm | [Drill-through từ Tổng quan](desktop-product.png) | [Ảnh](mobile-product.png) |
| Thời gian mua | [Theo giờ](desktop-shopping-time.png) · [Theo ngày](desktop-daily.png) | [Ảnh](mobile-shopping-time.png) |
| Danh mục | [Ảnh](desktop-category.png) | [Ảnh](mobile-category.png) |
| Vận hành | [Ảnh sau cập nhật #290](desktop-operations.png) | [Ảnh](mobile-operations.png) |

Bản mẫu trả 200 đơn và 696 món. Hai bookmark trên trang Thời gian mua đổi
giữa ma trận 24 giờ và đường đơn hàng theo ngày. Điều hướng Chi tiết dùng
drill-through từ Tổng quan hoặc Danh mục.

Tài khoản không có ánh xạ xem Danh mục không có doanh thu hay sản phẩm.
[Ảnh RLS của #289](rls-no-mapping.png)

Đối chiếu với tài khoản Gold và ảnh trên ứng dụng Power BI Mobile sẽ thực
hiện khi nghiệm thu.
