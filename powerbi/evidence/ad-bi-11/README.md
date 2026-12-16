# AD-BI-11 · Nghiệm thu bản sao Desktop ngày 13/12/2026

Sau Refresh Gold, đã kiểm tra model của bản sao từ commit a4b8a07. Bốn bảng Import khớp số liệu đối chiếu của [#107](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/107).

| Bảng | Số dòng |
|---|---:|
| association_rules | 1.811 |
| recommendations | 1.234 |
| experiment_metrics | 87 |
| holdout_metrics | 12 |

DAX trả về 311 sản phẩm nguồn, 1.234 cặp sản phẩm nguồn và thứ hạng phân biệt, hạng từ 1 đến 10, tối đa 10 gợi ý mỗi sản phẩm. Không có tên hiển thị trống. Lọc Banana qua product_360 trả về 3 gợi ý.

## Kiểm tra Danh mục

Đã chạy lại [quy trình View as của BI-06](../ad-bi-06/README.md) trên Analysis Services local của chính bản Desktop đã refresh. Hai phiên DeptManager đều chỉ trả về một ngành. Mã ngành trên bảng ngành, nhóm và sản phẩm đều khớp phạm vi được cấp. Executive thấy đủ 21 ngành. Cả ba phiên giữ nguyên 3.346.083 đơn trên Tổng quan.

Đã kiểm tra trực tiếp trang Danh mục ở trạng thái không áp vai và khi dùng DeptManager không có ánh xạ. Trường hợp không có ánh xạ trả về bảng sản phẩm trống. DAX trong vai này vẫn đếm được 1.811 luật, 87 cấu hình và 12 kết quả holdout.

Để lặp lại, refresh bản riêng với Gold, chạy [truy vấn đối chiếu](../../ad_bi_11_acceptance.dax) theo từng vai và so với Gold tại cùng thời điểm. Các số trên là kết quả tại ngày kiểm tra. Không lưu định danh hay dữ liệu ánh xạ vào Git.
