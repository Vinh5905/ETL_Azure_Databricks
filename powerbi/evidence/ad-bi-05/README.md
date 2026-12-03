# AD-BI-05 · Nghiệm thu trên Gold

Ngày 03/12/2026, kiểm tra báo cáo `Instacart-Gold-PR320` trong chế độ đọc của Power BI Service. Báo cáo dùng bản dữ liệu Gold của lượt kiểm PR #320.

| Thao tác | Kết quả | Minh chứng |
| --- | --- | --- |
| Chọn ngành `canned goods`, để nhóm ở `All` | Thẻ **Đơn có sản phẩm trong nhóm** nhắc chọn một nhóm, không cộng số đơn qua nhiều nhóm. | [Ảnh](2026-12-03-no-aisle.jpg) |
| Chọn nhóm `canned jarred vegetables` | Thẻ hiển thị **246.655** đơn. | [Ảnh](2026-12-03-one-aisle.jpg) |
| Chọn Diced Tomatoes (8670), bấm **Mở chi tiết sản phẩm** | Trang Chi tiết hiện đúng tên, ảnh đã khớp và bảng sản phẩm mua cùng. | [Ảnh](2026-12-03-gold-matched-drillthrough.jpg) |
| Bấm **Quay lại** trong báo cáo | Danh mục giữ ngành và nhóm đã chọn, thẻ vẫn hiển thị **246.655**. | [Ảnh](2026-12-03-back-to-category.jpg) |

Ảnh chụp vùng báo cáo ở kích thước gốc. Phép thử dùng báo cáo kiểm chứng của #320. Việc kiểm phát hành qua App thuộc AD-BI-09.
