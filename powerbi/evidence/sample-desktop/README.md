# Kiểm tra Power BI bằng dữ liệu mẫu

Tạo bản PBIP CSV theo [hướng dẫn](../../README.md#dựng-báo-cáo-bằng-dữ-liệu-mẫu).
Trong Power BI Desktop, chọn **Home → Refresh**. Bộ lọc, số đo và bố cục dùng
dữ liệu mẫu. Ảnh điện thoại trong thư mục này là chế độ Mobile layout của
Desktop.

| Trang | Desktop trước Numerro | Desktop sau Numerro | Mobile layout trước Numerro | Mobile layout sau Numerro |
| --- | --- | --- | --- | --- |
| Tổng quan | [Ảnh](../redesign/before-desktop-overview.png) · [Bảng sản phẩm](desktop-overview-products.png) | [Ảnh](../redesign/after-desktop-overview.png) | [Ảnh](../redesign/before-mobile-overview.png) | [Ảnh](../redesign/after-mobile-overview.png) |
| Chi tiết sản phẩm | [Ảnh](../redesign/before-desktop-product.png) | [Ảnh sau drill-through](../redesign/after-desktop-product.png) | [Ảnh](../redesign/before-mobile-product.png) | [Ảnh](../redesign/after-mobile-product.png) |
| Thời gian mua | [Theo giờ](../redesign/before-desktop-shopping-time.png) · [Theo ngày](desktop-daily.png) | [Ảnh](../redesign/after-desktop-shopping-time.png) | [Theo giờ](../redesign/before-mobile-shopping-time-hour.png) · [Theo ngày](../redesign/before-mobile-shopping-time-day.png) | [Theo giờ](../redesign/after-mobile-shopping-time-hour.png) · [Theo ngày](../redesign/after-mobile-shopping-time-day.png) |
| Danh mục | [Ảnh](../redesign/before-desktop-category.png) | [Ảnh](../redesign/after-desktop-category.png) | [Ảnh](../redesign/before-mobile-category.png) | [Ảnh](../redesign/after-mobile-category.png) |
| Vận hành | [Ảnh](../redesign/before-desktop-operations.png) | [Ảnh](../redesign/after-desktop-operations.png) | [Ảnh](../redesign/before-mobile-operations.png) | [Ảnh](../redesign/after-mobile-operations.png) |

Bản mẫu trả 200 đơn và 696 món. Hai bookmark trên trang Thời gian mua đổi
giữa ma trận 24 giờ và đường đơn hàng theo ngày. Điều hướng Chi tiết dùng
drill-through từ Tổng quan hoặc Danh mục.

Tài khoản không có ánh xạ xem Danh mục không có doanh thu hay sản phẩm.
[Ảnh RLS của #289](rls-no-mapping.png)

Đối chiếu với tài khoản Gold và ảnh trên ứng dụng Power BI Mobile sẽ thực
hiện khi nghiệm thu.
