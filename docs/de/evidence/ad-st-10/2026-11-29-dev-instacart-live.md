# ST-10 · Lượt thử dev ngày 29/11/2026

Dùng pipeline cách ly trên Databricks Sub D và Event Hubs Sub B.
Các thời điểm bên dưới theo UTC.

| Mốc | Trạng thái đã quan sát |
| --- | --- |
| 13:59:32 | Deploy dev thành công với `enable_power_bi_push=true` và `stream_continuous=true`. Update `WAITING_FOR_RESOURCES`. |
| 14:08:52 | Lượt continuous đầu đã dừng. Pipeline `IDLE`; hai cờ đều `false`. |
| 14:10:16 | Khởi chạy triggered với hai cờ `false`. |
| 14:17:10 | Lượt triggered `COMPLETED`; pipeline `IDLE`, hai cờ vẫn `false`. |
| 14:18:52 | Lượt continuous thứ hai được triển khai, update `WAITING_FOR_RESOURCES`. |
| 14:25:27 | Lượt continuous thứ hai báo `FAILED`. Đã dừng và triển khai lại. Pipeline `IDLE`; hai cờ đều `false`. |

Lakeflow báo `FOREACH_BATCH_USER_FUNCTION_ERROR` ở flow
`pbi_events_to_sink`. Runtime dùng cơ chế file-based collect và không hỗ trợ
`toLocalIterator()`. Sink đã đi qua lời gọi đọc secret trước khi xảy ra lỗi.
Không có POST từ batch đó. Đã đổi sang `collect()` trên các tổng theo phút
và bỏ qua batch rỗng trước khi đọc secret.

Lượt phát warm thứ hai cũng dừng trước Kafka vì tham số lấy quyền gửi của
Azure CLI. Kiểm lại thành công rule `sim-send` với tham số
`--authorization-rule-name`.

## Lượt sau khi sửa ForeachBatch

- 14:31:46 UTC. Đã tải phiên bản dùng `collect()` lên dev với hai cờ bật. Update ở `WAITING_FOR_RESOURCES`.
- Hết 7 phút chờ. Update chưa vào `RUNNING`. Chưa phát simulator bằng phiên bản sửa.
- 14:40:42 UTC. Đã dừng update và triển khai lại. API xác nhận `IDLE`, update `CANCELED`, `enable_power_bi_push=false` và `stream_continuous=false`.

| Tiêu chí | Kết quả |
| --- | --- |
| Pipeline đọc `kv/pbi-push-url` | Lượt thứ hai đã đi qua lệnh đọc secret trước lỗi `toLocalIterator()`. Chưa xác nhận POST thành công. |
| Card đổi trong 60 giây | Chưa kiểm. |
| Line có điểm MAX đúng theo phút UTC, Card và Line đúng sau replay | Chưa kiểm. Dashboard có tile Line đã ghim. [Ảnh baseline trước khi có dữ liệu](https://github.com/Vinh5905/ETL_Azure_Databricks/blob/docs/p3-power-bi-live/powerbi/evidence/ad-bi-08/2026-11-29-live-line.jpg). |
| Pipeline hoạt động với hai cờ tắt | Đạt trên lượt triggered lúc 14:17:10 UTC. Sau lượt cuối, pipeline trở lại `IDLE` với hai cờ tắt. |

Sau khi đổi sang `collect()`, 19 bài kiểm tra pytest chạy qua với Spark
local. Kết quả dev chưa đủ để đóng ST-10 hoặc BI-08.
