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

Đã tạo dashboard **Instacart Live** trong cùng workspace. Trong **Edit →
Add a tile → Custom Streaming Data**, chọn `instacart_rt` cho hai tile:

- **Orders – latest minute** dùng Card, trường `orders`.
- **Orders by minute – last 15 minutes** dùng Line chart, trục `minute` và
  giá trị `orders`, phạm vi 15 phút.

Cả hai tile đã xuất hiện trên dashboard. Visual Trang 1 cần ghim thêm sau
khi [AD-BI-04](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/77)
bàn giao. Chọn **Pin visual** từ báo cáo đã publish và ghim vào dashboard này.

## Kiểm tra POST và bàn giao cho ST10

Từ gốc repo, chạy bằng PowerShell 7 để xem payload mẫu:

```powershell
./powerbi/send_instacart_live_sample.ps1 -Orders 2 -Items 5
```

Khi nghiệm thu, thêm `-Send` và dán Push URL của đúng `instacart_rt` vào prompt
ẩn. Kết quả cần có mã HTTP thành công và Card hiển thị `2`. Ghi giờ UTC, mã HTTP
và giá trị tile. Nếu cần kiểm tra Line chart bằng hai điểm khác phút, chọn hai
phút gần thời điểm đo và dùng `-Minute` cùng số đơn phân biệt. Hai tile cần
khớp dữ liệu gửi. Chụp vùng tile và tránh màn hình thông tin tích hợp.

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

Đường Push URL của ST10 còn chờ lượt chạy thử ST-10: pipeline dev đọc
`kv/pbi-push-url` qua scope `kv` và POST qua Push URL. Visual batch Trang 1 vẫn
chờ AD-BI-04.
