# AD-ST-09 · Đo độ trễ Event Hubs → Bronze trên Sub D

Đo ngày 29/11/2026 trên cùng workspace Databricks Sub D (`eastasia`) và cùng
pipeline dev classic single-node. Hai Event Hubs dùng tier Standard, hub
`orders-stream` và hai partition. Simulator chạy trên cùng máy với cùng dữ liệu
Instacart và cấu hình `--rate 100`. Mỗi lượt gửi 25 sự kiện khởi động bằng run ID
riêng và kiểm đủ 25 ID trước khi gửi lô đo.

Trước buổi đo, trigger `tr_master_daily` của ADF ở trạng thái `Stopped`,
ADF không còn pipeline run đang chạy và [workflow bật Sub B](https://github.com/Vinh5905/ETL_Azure_Databricks/actions/runs/46234634551)
đã thành công.

## Kết quả

| Lượt | Event Hubs → Databricks | Run ID | Broker xác nhận | Hợp lệ, không trùng | p50 (ms) | p95 (ms) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| A · khác region | `koreacentral` → `eastasia` | `st09-cross-20261129-01` | 1.000 | 1.000 | 2.191 | 6.377 |
| B · cùng region | `eastasia` → `eastasia` | `st09-same-20261129-01` | 1.000 | 1.000 | 2.165 | 7.100 |

Truy vấn [`stream_latency_comparison.sql`](../../stream_latency_comparison.sql)
trả `comparable=true` cho cả hai lượt, với statement
`01f1ebc4-9631-1351-9ecd-9e3c0b586de3`.

| Lượt | Giờ máy gửi bắt đầu và kết thúc (UTC) | Thế hệ Kafka | Databricks update ID |
| --- | --- | --- | --- |
| A | 07:08:39–07:09:30 | `g20261129_st09_a` | `74e1d29a-b65d-468a-9df4-fcb875ae2ff0` |
| B | 07:14:01–07:14:35 | `g20261129_st09_b` | `17ec4a69-de43-4069-b9b3-077fbeec8389` |

`--rate 100` là tốc độ cấu hình. Khoảng giờ trên ghi từ lúc gọi simulator
đến khi nhận xác nhận cuối, gồm cả khởi động producer và chờ Kafka.

![Biểu đồ p50 và p95 xuất từ kết quả truy vấn](latency-comparison.png)

## Diễn giải

p50 của lượt khác region cao hơn 26 ms, khoảng 1,2% so với lượt cùng region.
p95 của lượt khác region thấp hơn 723 ms. Độ trễ đo gồm cả thời gian chờ
micro-batch. Hai lượt thử này chưa đủ để tách tác động riêng của khoảng cách
region ra khỏi ảnh hưởng của lịch micro-batch.

## Khôi phục sau đo

Lúc 14:15:40 giờ Việt Nam, pipeline dev `instacart-stream-st09-field`
đã chuyển về `continuous=false`, trạng thái `IDLE`, cấu hình nguồn về
`koreacentral`. Lịch dev giữ trạng thái `PAUSED`. Cả hai update continuous
đã dừng sau khi nhận đủ mẫu. P1 được báo để bật lại ADF, tắt Sub B và dọn hub tạm.
