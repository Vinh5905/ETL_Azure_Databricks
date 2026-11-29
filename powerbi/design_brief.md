# Thiết kế Instacart theo Numerro Theme 1 – Light

Mẫu `Theme 01.pdf` dùng thanh điều hướng dọc, hàng KPI có icon và các panel
trắng bo góc trên nền xanh xám rất nhạt. Báo cáo dùng cùng cách phân cấp
này trên canvas 1.280 × 720. Nội dung chính bắt đầu ở x = 176, các panel
cách nhau 16 px. Chữ dùng Segoe UI, nhãn và tiêu đề viết bằng tiếng Việt.

Điểm trước thiết kế là số tiêu chí đạt trong năm tiêu chí gồm điều hướng,
phân cấp, bố cục, màu và dễ đọc.

| Trang | Điểm trước | Vấn đề quan sát | Bố cục sau |
| --- | --- | --- | --- |
| Tổng quan | 2/5 | Bộ lọc ngày dài, bảng sản phẩm thiếu mô tả phạm vi. | KPI trên cùng, doanh thu ở giữa, nguồn đơn bên phải, bảng toàn kỳ bên dưới. |
| Thời gian mua | 3/5 | Thanh điều hướng ngang, các nút bookmark thiếu tương phản. | Đơn và món trên cùng. Ma trận giờ và xu hướng ngày dùng chung vùng bên dưới, chuyển bằng hai nút bookmark. |
| Danh mục | 1/5 | Treemap nhiều màu và khuyến mãi khó đọc. | Hai dropdown, KPI, thanh ngang top 8 ngành, bảng sản phẩm và nút drill-through. |
| Chi tiết sản phẩm | 2/5 | Thiếu ảnh trong dữ liệu mẫu, bảng mua kèm chưa nổi bật. | Bốn KPI, bảng mua kèm ở giữa và ảnh sản phẩm bên phải. |
| Vận hành | 2/5 | Trục phút chưa rõ, slicer dài, bảng DQ thiếu dòng Tổng. | Hai KPI cạnh dropdown lượt phát lại, đơn theo phút UTC và độ trễ ở giữa, DQ và đối soát bên dưới. |

Xanh `#4E7CFF` dùng cho số chính, cam `#DC7653` phân biệt phân vị p95 cần theo
dõi và đỏ `#F65164` cho DQ lỗi. Phần nền dùng `#F6F8FC` và `#FFFFFF`.
Các thẻ hiển thị số đầy đủ và giữ định dạng gốc theo từng measure. Nút trái
dùng tên trang, trạng thái đang xem có nền nhạt và chữ đậm. Drill-through
giữ `product_id` để trình bày đúng sản phẩm được chọn.

Trên điện thoại, KPI lên đầu cùng tối đa hai visual chính. Trang Thời gian
mua giữ hai nút bookmark và vùng hiển thị dùng chung cho hai trạng thái.
