# AD-BI-04 · Nghiệm thu Gold trong Power BI Desktop

Ngày 30/11/2026, mở PBIP từ `main`, nối `wh-instacart-bi` bằng Entra ID và Refresh một lượt. Trong mô hình vừa nạp, `[Orders]` và `SUM(kpi_daily[orders])` cùng trả về **3.346.083**.

| Thao tác | Kết quả | Ảnh |
|---|---|---|
| Mở **Tổng quan** sau khi Refresh | Thẻ Đơn hàng hiển thị đầy đủ `3,346,083` theo locale của Desktop. | [Thẻ Đơn hàng](2026-11-30-gold-orders.png) |
| Chọn nút **Theo ngày** và nhấn `Ctrl+Enter` | Biểu đồ đường xu hướng đơn hàng theo ngày hiện lên. | [Theo ngày](2026-11-30-bookmark-theo-ngay.png) |
| Chọn nút **Theo giờ** và nhấn `Ctrl+Enter` | Ma trận đơn hàng theo thứ × giờ hiện lại. | [Theo giờ](2026-11-30-bookmark-theo-gio.png) |

Ảnh được cắt theo vùng báo cáo trong Power BI Desktop.
