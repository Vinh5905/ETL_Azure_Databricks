# AD-DS-23 · Nghiệm thu Model Serving trên Sub C

Ngày 30/11/2026, bundle target `sandbox` triển khai endpoint `instacart-basket-rules` với champion v1, workload Small và bật scale-to-zero. Endpoint báo `READY` và `NOT_UPDATING` trước khi thử. Giỏ mẫu `[24852, 13176]` với `k=10` trả HTTP 200 và 10 sản phẩm phân biệt.

| Phép đo | Thời gian từ máy gọi đến khi nhận phản hồi |
|---|---:|
| Lượt nóng 1 | 0,201 s |
| Lượt nóng 2 | 0,172 s |
| Lượt nóng 3 | 0,169 s |
| Lượt sau 35 phút không gửi request | 100,638 s |
| Lượt `curl` kiểm lại sau phép đo idle | 0,614 s |

Ba lượt nóng đều dưới 2 giây. Các lượt nóng và lượt sau idle được đo qua PowerShell HTTPS. Lần `curl` gửi cùng payload và kiểm đủ 10 product ID. Khoảng 35 phút được tính từ lần cuối tiến trình thử gửi request; thời gian trong bảng gồm cả mạng và thời gian endpoint xử lý.

![Kết quả thực tế của lần gọi curl](ad-ds-23-curl.png)
