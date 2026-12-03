# AD-BI-07 · Nghiệm thu trang Vận hành

## DirectQuery và Auto Page Refresh trên Gold

Ngày 03/12/2026, mở PBIP Gold đã lưu trong Power BI Desktop. Hai bảng `stream_kpi_1m` và `streaming_latency` dùng DirectQuery. Sau khi nạp lại model, trang Vận hành hiển thị kết quả vận hành, chất lượng và đối soát từ nguồn Databricks.

| Kiểm tra | Kết quả | Minh chứng |
| --- | --- | --- |
| Mốc KPI trong Desktop và warehouse | `instacart.gold.stream_kpi_1m` có 11 dòng. Mốc cuối **28/11/2026 08:23 UTC** khớp Desktop. Có 0 dòng trong 5 phút gần nhất và thẻ hiển thị 0 đơn. | [Trang Vận hành](2026-12-03-desktop-gold-baseline.jpg) |
| Auto Page Refresh | Bật lịch **5 giây**. Mục **Last refresh** thay đổi trong khi giữ trang mở. Ảnh chụp ghi **Actual rate 3,9 giây** tại thời điểm kiểm. | [Thiết lập và chi tiết lần làm mới](2026-12-03-desktop-auto-page-refresh.jpg) |
| So sánh hai vùng | Biểu đồ hiển thị kết quả [AD-ST-09](../../../docs/de/evidence/ad-st-09/2026-11-29-region-latency.md). Cùng vùng có p50 **2,165 s**, p95 **7,100 s**. Khác vùng có p50 **2,191 s**, p95 **6,377 s**. | [Trang Vận hành](2026-12-03-desktop-gold-baseline.jpg) |

## Còn cần nghiệm thu

Trong lần kiểm trên, namespace Event Hubs ở Sub B không tồn tại và pipeline ở `IDLE`. Cần quan sát trang Desktop tự nhận một phút KPI mới khi pipeline dev xử lý một lô thật. Ghi mốc phát, mốc KPI mới và kết quả đối chiếu warehouse vào cùng thư mục bằng chứng.
