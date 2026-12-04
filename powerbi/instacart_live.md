# Instacart Live (AD-BI-08)

## Mô hình streaming

Đã tạo semantic model `instacart_rt` trong workspace `instacart-bi` ngày
27/11/2026. Trên Power BI Service, chọn **New item → Legacy → Streaming
dataset → API**. Bật **Historic data analysis** và kiểm tra các trường trước
khi tạo.

| Trường | Kiểu trên Power BI | Ý nghĩa |
|---|---|---|
| `minute` | DateTime | Đầu phút theo UTC |
| `orders` | Number | Số đơn của phút |
| `items` | Number | Số món của phút |

Power BI đã báo tạo schema thành công và liệt kê model trong workspace. Nếu
model đã tồn tại, đối chiếu schema hiện có trước khi tạo lại. [Cách tạo
streaming semantic model](https://learn.microsoft.com/power-bi/connect-data/service-real-time-streaming#create-a-streaming-semantic-model)

## Dashboard và tile

Dashboard **Instacart Live** nằm trong workspace `instacart-bi`.

- **Orders – latest minute** dùng Card từ **Custom Streaming Data**,
  chọn `instacart_rt` và trường `orders`. Sink ST-10 gửi phút mới nhất sau cùng.
- **Đơn hàng theo phút – 15 phút gần nhất** là tile **Max of orders** được
  giữ lại và đổi tên. Tile mở report **Instacart Live – Orders by minute**
  kết nối semantic model `instacart_rt` có dữ liệu lịch sử. Trong Line chart,
  chọn `RealTimeData[minute]` cho trục X dưới dạng trường UTC gốc, bỏ Date Hierarchy.
  Chọn `RealTimeData[orders]` ở trục Y và đặt cách tổng hợp **Maximum**.
  Tương đương DAX `MAX ( RealTimeData[orders] )` theo từng phút.
  Đặt bộ lọc **Relative time → in the last → 15 minutes** ngay trên visual.
  Đã xác minh [cấu hình bộ lọc của visual nguồn](evidence/ad-bi-08/instacart-live-line-filter.jpg)
  trước khi đổi tên tile. Khi dọn dashboard không gửi sự kiện mới để đo lại
  thời điểm các điểm rời cửa sổ 15 phút.
- Gỡ tile streaming thử **Orders by minute – last 15 minutes**. Sau khi tải lại,
  dashboard còn Card, một Line và biểu đồ doanh thu batch.
  [Ảnh dashboard sau khi dọn](evidence/ad-bi-08/instacart-live-one-line.jpg).
- Ngày 03/12/2026, dùng **Pin visual** để ghim **Doanh thu giả lập theo tháng**
  từ trang **Tổng quan** của báo cáo `instacart` vào dashboard hiện có. Mở lại
  Instacart Live và xác nhận biểu đồ batch xuất hiện cạnh các tile streaming.
  [Ảnh dashboard sau khi ghim](evidence/ad-bi-08/2026-12-03-live-batch-and-stream.jpg).
- POST thử làm Card hiển thị **6 đơn**. Lượt [AD-ST-10](../docs/de/evidence/ad-st-10/2026-11-29-dev-instacart-live.md)
  xác nhận Card và Line cùng về **17 đơn** sau replay. Ảnh ghim ngày 03/12
  ghi nhận bố cục dashboard và các điểm lịch sử trên Line.

Sink có thể gửi nhiều tổng tích lũy cho cùng một phút hoặc gửi lại một
micro-batch. Với hai dòng cùng phút có 3 và 5 đơn, điểm trên Line là 5.
[Hướng dẫn ghim visual từ push semantic model](https://learn.microsoft.com/power-bi/connect-data/service-real-time-streaming#push-semantic-model)

### Dọn dòng thử trước demo

Đối chiếu lịch sử `RealTimeData` với bốn dòng thử ngày 28/11 trong bảng bên
dưới. API [DeleteRowsInGroup](https://learn.microsoft.com/en-us/rest/api/power-bi/push-datasets/datasets-delete-rows-in-group)
xóa toàn bộ hàng của bảng. Chỉ dùng thao tác này khi đã xác nhận bảng đúng là
bảng thử và chỉ chứa đúng bốn dòng đó. Dừng lượt gửi thử trước khi đối chiếu
và xác nhận bảng rỗng sau khi xóa. Nếu bảng đã có dòng mới hoặc chưa xác minh
được lịch sử, dùng bộ lọc 15 phút trên Line để loại dữ liệu cũ khỏi demo.

## Kiểm tra POST và bàn giao cho ST10

Từ gốc repo, chạy bằng PowerShell 7 để xem payload mẫu:

```powershell
./powerbi/send_instacart_live_sample.ps1 -Orders 2 -Items 5
```

Khi nghiệm thu, thêm `-Send` và dán Push URL của đúng `instacart_rt` vào prompt
ẩn. Kết quả cần có mã HTTP thành công và Card hiển thị `2`. Ghi giờ UTC, mã HTTP
và giá trị tile. Nếu cần kiểm tra Line chart bằng hai điểm khác phút, chọn hai
phút gần thời điểm đo và dùng `-Minute` cùng số đơn phân biệt. Gửi thêm hai
mức tích lũy khác nhau cho cùng phút và kiểm Line lấy mức lớn nhất. Kiểm Card
hiển thị đúng phút mới nhất sau khi gửi lại. Chụp vùng tile và tránh màn hình thông tin tích hợp.

P1 đã lưu Push URL vào Key Vault core dưới tên `pbi-push-url` ngày 29/11/2026.
P3 không cần quyền ghi Key Vault, chỉ cần biết **tên secret**. Push URL là thông
tin xác thực, giữ ngoài Git và chat. ST10 dùng model này sau khi kiểm pipeline
dev đọc được secret qua scope `kv` và POST qua Push URL thành công.

### Kết quả thử ngày 28/11/2026

Gửi một hàng vào bảng `RealTimeData` của `instacart_rt` qua Power BI REST API,
xác thực bằng Microsoft Entra ID. API trả **HTTP 200**. Card **Orders – latest
minute** trên dashboard Instacart Live hiển thị **2** sau lượt gửi.
[Tham chiếu PostRowsInGroup](https://learn.microsoft.com/en-us/rest/api/power-bi/push-datasets/datasets-post-rows-in-group)

| Phút UTC | `orders` | `items` | Card |
|---|---:|---:|---:|
| 2026-11-28 11:49 | 2 | 5 | 2 |
| 2026-11-28 16:44 | 3 | 8 | Chưa kiểm |
| 2026-11-28 16:45 | 4 | 11 | Chưa kiểm |
| 2026-11-28 18:11 | 6 | 14 | 6 |

Lượt đầu xác nhận model nhận dữ liệu và cập nhật Card. Hai dòng bổ sung được
gửi chung trong một POST qua Entra ID và API trả **HTTP 200**. Lúc 01:11 ngày
29/11 theo giờ Việt Nam, lượt cuối gửi một dòng khi dashboard đang mở. API
trả **HTTP 200** và Card hiển thị **6**.
[Ảnh Card ở lượt cuối](evidence/ad-bi-08/2026-11-29-live-card.jpg)
