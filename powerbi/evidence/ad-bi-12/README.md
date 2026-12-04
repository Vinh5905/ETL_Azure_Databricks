# AD-BI-12 · Chuẩn bị nghiệm thu G4

Checklist đối chiếu [Power BI §9](../../../docs/de/07_power_bi.md#9-checklist-g4) và [DevOps §6.4](../../../docs/devops/06_de_den_dashboard.md#64-g4-dashboard-đạt-rubric). Các kết quả dưới đây đến từ những lượt kiểm đã ghi ngày chạy. Chốt checklist sau khi diễn tập 95/5 và đối soát nguồn cho bản demo.

| Tiêu chí | Minh chứng hiện có | Còn cần |
|---|---|---|
| App, điều hướng, Back, bookmark và drill-through | [Hai audience](../ad-bi-09/README.md), [drill-through và Quay lại](../ad-bi-05/README.md), [kiểm trên điện thoại](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/327) | Kiểm nhanh điều hướng từ App trước khi quay. |
| Ảnh sản phẩm `matched` | Diced Tomatoes (8670) có ảnh tại [lượt kiểm BI-05](../ad-bi-05/README.md). | Chọn lại sản phẩm này trên App khi diễn tập. |
| RLS | [DeptManager theo `produce` và `dairy eggs`, Executive xem toàn bộ](../ad-bi-09/README.md). | Dùng bộ ảnh BI-09 khi gom minh chứng. |
| Mobile | Đã chụp năm trang từ báo cáo đã publish bằng Power BI Mobile. [PR #327](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/327) | Chờ merge để đóng #83 và lấy bộ ảnh từ `main`. |
| Tile live và Auto Page Refresh | [Trang Vận hành tự cập nhật ở dev](../ad-bi-07/README.md), [dashboard đã kiểm tile](../../instacart_live.md). | Quay tile khi phát nốt 5% và kiểm trang Vận hành cùng lượt diễn tập. |
| Độ trễ cùng và khác region | [Lượt đo ST-09](../../../docs/de/evidence/ad-st-09/2026-11-29-region-latency.md) và [biểu đồ trên Trang Vận hành](../ad-bi-07/README.md). | Dùng số liệu ST-09 khi trình bày. |
| Tổng Đơn hàng khớp nguồn | Bản publish hiển thị 3.346.083. [Lượt BI-09](../ad-bi-09/README.md) đã đối soát DAX với bảng nhập. | Đối chiếu giá trị với `SUM(orders)` từ `gold.kpi_daily` trong lượt nghiệm thu G4. |
| PBIP và thông tin đăng nhập | `instacart.pbip` được theo dõi. Kiểm danh sách file và các mẫu thông tin đăng nhập thường gặp trong `powerbi/` ở `aa3917e` chưa thấy `cache.abf`, PBIX, `localSettings.json` hoặc mẫu credential. | Lặp lại kiểm trên diff trước khi mở PR. |
| Benchmark và chi phí | [Benchmark đủ bốn định dạng](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/62). | Gom ảnh chi phí theo tag và quota vCPU vào bộ minh chứng G4. |

## Dọn workspace trước demo

Ngày 04/12/2026, đã kiểm nội dung của hai audience trong App và đối chiếu sơ đồ phụ thuộc trong `instacart-bi`. Dashboard `AD-BI-01 Streaming Test` lấy dữ liệu từ `ad-bi-01-stream-test`. Semantic model `AD-BI-01_DirectQuery_APR_Test` chỉ có report thử cùng tên ở downstream. Dashboard `Instacart Live` lấy dữ liệu từ hai nhánh riêng là `instacart` và `instacart_rt` qua các báo cáo tương ứng.

Đã xóa dashboard `AD-BI-01 Streaming Test`, report và semantic model `AD-BI-01_DirectQuery_APR_Test`, cùng streaming semantic model `ad-bi-01-stream-test`. Kiểm lại danh sách workspace sau khi xóa xác nhận cả bốn mục đã biến mất.

Sau khi tải lại, App `Instacart Analytics` vẫn mở được với hai audience, báo cáo chính `instacart` hiển thị 3.346.083 đơn hàng, và `Instacart Live` vẫn có ba tile **Orders – latest minute**, **Đơn hàng theo phút – 15 phút gần nhất** và **Doanh thu giả lập theo tháng**.

## Diễn tập 95/5

1. Khi #83 đã đóng, đối chiếu trạng thái pipeline và quota với nhóm. Chốt thời điểm chạy đủ cả hai lô trong vòng đời của cùng namespace Event Hubs. Dùng [runbook AD-ST-07](../../../docs/de/06_van_hanh_chay_lai.md#61-phát-lại-toàn-bộ-tập-train-ad-st-07) và [quy trình stream prod](../../../docs/de/04_streaming.md#5-chế-độ-chạy).
2. Kiểm tra generation, lịch triggered `PAUSED` và flow `pbi_events_to_sink` sẵn sàng trước lô 95%. Nếu dùng lại dữ liệu đã nạp, xác định mốc và phạm vi của lượt demo trước khi phát để phân biệt số của lượt mới với dữ liệu cũ.
3. Phát lô chuẩn bị tới `--to-frac 0.95`. Đợi đối soát xác nhận lượng broker đã nhận. Mở tile `Instacart Live` và trang Vận hành trong Desktop ở chế độ Auto Page Refresh.
4. Bắt đầu quay trước khi phát phần `--from-frac 0.95 --to-frac 1.0 --rate 20`. Ghi run ID, update ID, số broker xác nhận, múi giờ và mốc trước/sau khi tile tăng. Giữ cửa sổ video trên dashboard, tránh hiện thông tin đăng nhập.
5. Sau lượt chạy, đối chiếu tổng Đơn hàng với Gold, kiểm trang Vận hành và lưu minh chứng. Khôi phục pipeline về cấu hình thường theo runbook và xác nhận trạng thái Event Hubs theo kế hoạch vận hành của lượt demo.
