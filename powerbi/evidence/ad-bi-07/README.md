# AD-BI-07 · Nghiệm thu trang Vận hành

## DirectQuery và Auto Page Refresh trên Gold

Ngày 03/12/2026, mở PBIP Gold đã lưu trong Power BI Desktop. Hai bảng `stream_kpi_1m` và `streaming_latency` dùng DirectQuery. Sau khi nạp lại model, trang Vận hành hiển thị kết quả vận hành, chất lượng và đối soát từ nguồn Databricks.

| Kiểm tra | Kết quả | Minh chứng |
| --- | --- | --- |
| Mốc KPI trong Desktop và warehouse | `instacart.gold.stream_kpi_1m` có 11 dòng. Mốc cuối **28/11/2026 08:23 UTC** khớp Desktop. Có 0 dòng trong 5 phút gần nhất và thẻ hiển thị 0 đơn. | [Trang Vận hành](2026-12-03-desktop-gold-baseline.jpg) |
| Auto Page Refresh | Bật lịch **5 giây**. Mục **Last refresh** thay đổi trong khi giữ trang mở. Ảnh chụp ghi **Actual rate 3,9 giây** tại thời điểm kiểm. | [Thiết lập và chi tiết lần làm mới](2026-12-03-desktop-auto-page-refresh.jpg) |
| So sánh hai vùng | Biểu đồ hiển thị kết quả [AD-ST-09](../../../docs/de/evidence/ad-st-09/2026-11-29-region-latency.md). Cùng vùng có p50 **2,165 s**, p95 **7,100 s**. Khác vùng có p50 **2,191 s**, p95 **6,377 s**. | [Trang Vận hành](2026-12-03-desktop-gold-baseline.jpg) |

## Nghiệm thu với stream dev

Ngày 03/12/2026, chạy update `26dd1446-6f34-4abc-bf5b-c08a71cced7e` theo chế độ continuous, với generation `g20261203_115903_bi07`. Bản Desktop cục bộ trỏ hai bảng DirectQuery vào schema dev và dùng nguồn Import hiện có cho DQ và đối soát. Giữ trang Vận hành mở với Auto Page Refresh 5 giây, không bấm Refresh trong khi phát.

- [Trước khi phát](2026-12-03-dev-before.jpg), mốc KPI là **01/12/2026 08:37 UTC**. [Sau khi tự cập nhật](2026-12-03-dev-auto-updated.jpg), mốc tiến tới **03/12/2026 12:15 UTC**. Biểu đồ hiện **3 đơn** lúc 12:13 và **5 đơn** lúc 12:15. Hai điểm khớp kết quả truy vấn Gold dev lúc 12:22 UTC. Thẻ 5 phút hiển thị 0 vì mốc mới nhất đã nằm ngoài cửa sổ đó khi chụp.
- Simulator chạy một lần nền rồi chạy lại ở foreground khi nhật ký lượt nền vẫn trống. Lượt foreground ghi đủ **21** xác nhận broker từ 12:14 đến 12:18 UTC và bảng latency ghi **42** dòng cho cùng run ID. Phút 12:15 có **5 đơn, 22 món** trên Gold, khớp lô tương ứng của simulator. Phép thử xác nhận trang nhận phút Gold đã chốt trong khi pipeline chạy.
- [Workflow bật Event Hubs](https://github.com/Vinh5905/ETL_Azure_Databricks/actions/runs/47100298281). Sink đẩy sang dashboard Power BI giữ tắt trong lượt dev này.
- Khôi phục pipeline dev về `IDLE`, chế độ triggered và generation ban đầu. [Workflow tắt Event Hubs](https://github.com/Vinh5905/ETL_Azure_Databricks/actions/runs/47105105823) thành công. Azure CLI xác nhận Sub B còn **0 namespace Event Hubs** lúc **12:26 UTC**.
