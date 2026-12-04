# AD-BI-12 · Nghiệm thu G4

Checklist đối chiếu [Power BI §9](../../../docs/de/07_power_bi.md#9-checklist-g4) và [DevOps §6.4](../../../docs/devops/06_de_den_dashboard.md#64-g4-dashboard-đạt-rubric). [Lượt nghiệm thu lại 95/5](2026-12-04-demo-95-5-retest.md) xác nhận tile tăng và trang Vận hành tự cập nhật trên prod.

| Tiêu chí | Minh chứng hiện có | Còn cần |
|---|---|---|
| App, điều hướng, Back, bookmark và drill-through | Đã kiểm menu App, nút điều hướng, hai bookmark, drill-through và Quay lại bên trong App `Instacart Analytics`. [Drill-through](2026-12-04-app-drill-through.jpg) và [Quay lại](2026-12-04-app-back.jpg). | Đã đạt. |
| Ảnh sản phẩm `matched` | Diced Tomatoes (8670) có ảnh trên báo cáo chính đã publish, đã kiểm [trong App](2026-12-04-app-drill-through.jpg). | Đã đạt. |
| RLS | [DeptManager theo `produce` và `dairy eggs`, Executive xem toàn bộ](../ad-bi-09/README.md). | Đã đạt. |
| Mobile | Đã chụp năm trang từ báo cáo đã publish bằng Power BI Mobile. #327 đã merge và #83 đã đóng. [Bộ ảnh BI-10](../ad-bi-10/README.md) | Đã đạt. |
| Tile live và Auto Page Refresh | Lượt prod gửi đủ 131.209 sự kiện. [Tile tăng từ 5 lên 101](2026-12-04-retest-live.mp4) và [trang Vận hành tự cập nhật mốc từ 14:37 lên 14:51 UTC](2026-12-04-retest-ops.mp4) trong cùng lượt. | Đã đạt. |
| Độ trễ cùng và khác region | [Lượt đo ST-09](../../../docs/de/evidence/ad-st-09/2026-11-29-region-latency.md) và [biểu đồ trên Trang Vận hành](../ad-bi-07/README.md). | Đã đạt. |
| Tổng Đơn hàng khớp nguồn | Thẻ Tổng quan hiển thị **3.346.083** đơn. `SUM(orders)` từ `instacart.gold.kpi_daily` trả **3.346.083** sau diễn tập, lúc 13:58:47 UTC ngày 04/12/2026. [Chi tiết truy vấn](2026-12-04-demo-95-5.md) | Đã đạt. |
| PBIP và thông tin đăng nhập | `instacart.pbip` được theo dõi. Rà lại các file Git theo dõi trong `powerbi/` ngày 04/12 theo tên cache và mẫu chuỗi kết nối, khóa push, JWT và private key. Không tìm thấy mẫu khớp. | Đã đạt. |
| Benchmark và chi phí | [Benchmark đủ bốn định dạng](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/62). [Báo cáo AD-OPS-28](../../../docs/devops/chi_phi_quota.md) có ảnh chi phí theo [stack](../../../docs/devops/evidence/2026-11-26_cost_by_stack.png), [owner](../../../docs/devops/evidence/2026-11-26_cost_by_owner.png), [cost_owner](../../../docs/devops/evidence/2026-11-26_cost_by_cost_owner.png), [chi phí Sub B đến 25/11](../../../docs/devops/evidence/2026-11-25_sub-b_cost_daily.png) và [quota Sub A ngày 26/11](../../../docs/devops/evidence/2026-11-26_quota_vcpu.png). [PR #329](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/329) ghi quota Sub D ở East Asia trước deploy ngày 04/12: 0/6 vCPU, DDSv4 0/4. | Đã đạt. |

## Dọn workspace trước demo

Ngày 04/12/2026, đã kiểm nội dung của hai audience trong App và đối chiếu sơ đồ phụ thuộc trong `instacart-bi`. Dashboard `AD-BI-01 Streaming Test` lấy dữ liệu từ `ad-bi-01-stream-test`. Semantic model `AD-BI-01_DirectQuery_APR_Test` chỉ có report thử cùng tên ở downstream. Dashboard `Instacart Live` lấy dữ liệu từ hai nhánh riêng là `instacart` và `instacart_rt` qua các báo cáo tương ứng.

Đã xóa dashboard `AD-BI-01 Streaming Test`, report và semantic model `AD-BI-01_DirectQuery_APR_Test`, cùng streaming semantic model `ad-bi-01-stream-test`. Kiểm lại danh sách workspace sau khi xóa xác nhận cả bốn mục đã biến mất.

Sau khi tải lại, App `Instacart Analytics` vẫn mở được với hai audience, báo cáo chính `instacart` hiển thị 3.346.083 đơn hàng, và `Instacart Live` vẫn có ba tile **Orders – latest minute**, **Đơn hàng theo phút – 15 phút gần nhất** và **Doanh thu giả lập theo tháng**.

## Kiểm điều hướng và ảnh sản phẩm trong App

- Trong App `Instacart Analytics`, mở báo cáo điều hành. Từ Tổng quan, dùng menu App sang Thời gian mua rồi dùng nút điều hướng trên báo cáo sang Danh mục. Hai bookmark **Theo ngày** và **Theo giờ** lần lượt hiện biểu đồ xu hướng và ma trận đơn theo thứ, giờ.
- Từ Danh mục, chọn `canned goods` và `canned jarred vegetables`. KPI hiện 246.655 đơn. Drill-through tới Diced Tomatoes (8670) thấy ảnh sản phẩm và đọc đầy đủ `Không áp dụng` ở Khuyến mãi, `Chưa có dữ liệu` ở NOVA. Nút **Quay lại** giữ nhóm đã chọn và giá trị 246.655.

## Diễn tập 95/5

Ngày 04/12/2026, simulator đọc hai CSV train và tạo **131.209** sự kiện có ID riêng, chia thành **124.648** và **6.561**. [Workflow bật Event Hubs](https://github.com/Vinh5905/ETL_Azure_Databricks/actions/runs/47340192098) và [PR #329](https://github.com/Vinh5905/ETL_Azure_Databricks/pull/329) chuẩn bị generation `g20261204_130703z`, continuous và Power BI push. [Lượt đầu](2026-12-04-demo-95-5.md) xác định Gold cập nhật theo cửa sổ đã chốt. [Lượt chạy lại](2026-12-04-demo-95-5-retest.md) ghi đủ đối soát broker, SQL và hai video.

1. Xác nhận `de-deploy` prod đã thành công, kiểm lại pipeline và quota trước khi chạy. Chốt thời điểm chạy đủ cả hai lô trong vòng đời của cùng namespace Event Hubs. Dùng [runbook AD-ST-07](../../../docs/de/06_van_hanh_chay_lai.md#61-phát-lại-toàn-bộ-tập-train-ad-st-07) và [quy trình stream prod](../../../docs/de/04_streaming.md#5-chế-độ-chạy).
2. Kiểm tra generation, lịch triggered `PAUSED` và flow `pbi_events_to_sink` sẵn sàng trước lô 95%. Nếu dùng lại dữ liệu đã nạp, xác định mốc và phạm vi của lượt demo trước khi phát để phân biệt số của lượt mới với dữ liệu cũ.
3. Mở trang Vận hành trong Power BI Desktop và xác nhận Auto Page Refresh hoạt động trước khi bắt đầu phát. Mở tile `Instacart Live`. Chọn run ID mới và dùng cùng mã cho hai lô. Phát lô chuẩn bị tới `--to-frac 0.95`, rồi đối soát broker và lượng bản tin đã vào `ops.streaming_latency`.
4. Bắt đầu quay trước khi phát phần `--from-frac 0.95 --to-frac 1.0 --rate 20`. Ghi run ID, update ID, số broker xác nhận và mốc UTC. So sánh hai giá trị của cùng một phút hoặc sự xuất hiện của phút mới có dữ liệu trên biểu đồ. Thẻ **Orders – latest minute** chuyển sang phút khác nên có thể giảm khi chuyển từ lô tốc độ cao sang lô 20 sự kiện/giây.
5. Giữ bản ghi sau khi simulator hoàn tất. Dùng [truy vấn theo phút](rehearsal_reconciliation.sql) để kiểm một phút thuộc lô 5% đã có trong Gold, sau đó xác nhận trang Vận hành tự cập nhật đến phút này. Đợi các lần commit có dữ liệu trước khi kết luận. Lượt 04/12 ghi đủ sự kiện vào bảng latency trước khi Gold chốt các phút đầu của lô 5%.
6. Đối chiếu tổng Đơn hàng với Gold, lưu minh chứng và bàn giao P1 khôi phục pipeline cùng trạng thái Event Hubs theo runbook.
