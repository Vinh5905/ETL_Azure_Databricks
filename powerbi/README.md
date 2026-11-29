# Power BI

Dự án Power BI lưu dạng **PBIP** (văn bản, review được qua PR). Không commit `.pbix`.
4 report, RLS, mobile layout, tile real-time: xem docs/devops/06, mục 5.

## Mở dự án Instacart

Báo cáo dùng **Numerro Toolkit · Theme 1 – Light** từ tệp JSON do nhóm cung cấp.
Bố cục tham chiếu trang 1 của tài liệu `Theme 01.pdf`. Xem [đánh giá và bố cục](design_brief.md)
và [bằng chứng mẫu trước và sau](evidence/redesign/README.md).
Tệp đăng ký giữ màu và kiểu của Numerro. Tên nội bộ được đồng bộ với tên tài
nguyên PBIR `Theme 1 - Light.json`.

Mở [dự án Instacart](instacart/instacart.pbip) trong Power BI Desktop. Dự án liên kết báo cáo `instacart.Report`
với mô hình dữ liệu `instacart.SemanticModel` bằng đường dẫn tương đối, nên các tệp có
thể mở từ một bản checkout Git mới. Git bỏ qua `localSettings.json` và `cache.abf`.

## Dựng báo cáo bằng dữ liệu mẫu

`prepare_sample.py` điền `image_url` trong bản sao mẫu bằng ảnh minh họa cục bộ
theo mã sản phẩm. Ảnh được tạo cho dữ liệu mẫu trong `sample_product_images/`.

Từ gốc repo, tạo bản sao mẫu vào một thư mục chưa tồn tại:

```powershell
python powerbi/prepare_sample.py data/powerbi-sample
```

Mở `data/powerbi-sample/instacart.pbip`, giữ `DbxServer=(sample)` và chọn **Home → Refresh**.
Hai bảng real-time của bản sao dùng CSV Import. Mốc cuối được dịch đến 10 phút trước lúc Refresh để minh họa dữ liệu đã cũ.
Mẫu gồm 61 ngày từ tháng 10 đến tháng 11/2026, 3 ngành, 9 sản phẩm và
2 vai quản lý ngành để kiểm tra biểu đồ và bộ lọc. Nguồn ngày, đơn, món,
cặp sản phẩm và bảng doanh số đều là dữ liệu giả lập.

## Nghiệm thu AD-BI-02

- Sau khi AD-DE-23 bàn giao Gold trên Sub D, mở **Connection details** của
  `wh-instacart-bi` trong workspace Databricks hiện hành để lấy **Server Hostname**
  và **HTTP Path**. Trong **Transform data → Manage parameters**, điền lần lượt
  `DbxServer`, `DbxHttpPath`, `Catalog` và `Schema`. Với prod hiện hành,
  catalog là `instacart` và schema là `gold`.
- Đăng nhập Microsoft Entra ID bằng tài khoản vai BI khi connector yêu cầu.
  Áp dụng thay đổi, Refresh và đối chiếu danh sách bảng với
  [hướng dẫn Power BI](../docs/de/07_power_bi.md#2-mô-hình-dữ-liệu-star-schema).
- Giữ **Auto date/time** tắt ở cấp dự án. Dùng `dim_date[date]` khi cấu hình
  bảng ngày sau khi nạp mô hình Gold.
- Trong Power BI Service, xác nhận P3 có Pro hoặc trial còn hạn đến buổi demo.
  Ghi hạn trial nếu có. P1 xác nhận mở được báo cáo thử bằng Desktop hoặc
  bản PDF (P2, P4 xem cùng cách, không cần xác nhận). [Quy định giấy phép và chia sẻ](../docs/devops/06_de_den_dashboard.md#51-giấy-phép-và-phân-phối).
- Trước khi commit, rà soát tệp dự án để loại trừ thông tin đăng nhập và kiểm tra
  `localSettings.json`, `cache.abf` nằm ngoài các tệp Git theo dõi.

## Nghiệm thu trang Vận hành

Dự án gốc dùng DirectQuery cho `stream_kpi_1m` và `streaming_latency`.
`dq_results` và `reconciliation` dùng Import. Các bảng ops đọc schema cùng
tiền tố với Gold. Ví dụ, `Schema=gold` dùng `ops`, còn `Schema=p3_gold` dùng `p3_ops`.

1. Khi nghiệm thu, mở dự án gốc rồi cấu hình nguồn và Entra ID theo mục trên.
2. Kiểm trang Vận hành với **Page refresh** ở chế độ cố định 5 giây trong Desktop.
   Cửa sổ của biểu đồ theo phút là 60 phút UTC. Power BI Service Pro có giới hạn
   tối thiểu 30 phút theo [hướng dẫn Microsoft](https://learn.microsoft.com/power-bi/create-reports/desktop-automatic-page-refresh).
3. Dùng Performance Analyzer của Desktop và Query History của warehouse để đối chiếu
   DirectQuery, đặc biệt kiểm `PERCENTILE.INC` được tính ở đâu. Kiểm chọn lượt phát lại,
   bao gồm phép lọc chỉ số độ trễ không âm.
4. Đối chiếu mốc cập nhật UTC và số đơn 5 phút. Nếu không có đơn gần đây, thẻ số đơn
   hiển thị 0 và mốc cập nhật giúp nhận biết dữ liệu đã cũ.
5. Biểu đồ vận hành gồm thời gian chờ lịch triggered 15 phút của prod. So sánh
   theo vùng dùng hai lượt continuous trong [bằng chứng ST-09](../docs/de/evidence/ad-st-09/2026-11-29-region-latency.md).
   Bảng DQ giữ lượt mới nhất của từng pipeline. Bảng đối soát hiển thị ngày và tầng.
