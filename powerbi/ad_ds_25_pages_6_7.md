# AD-DS-25 · Chuẩn bị trang Luật kết hợp và Thực nghiệm

Trang 6–7 đọc các view Gold ở chế độ Import. AD-BI-11 (#84) phụ trách đưa các bảng vào semantic model, thêm quan hệ và kiểm refresh/RLS. Các measure dưới đây dùng tên bảng và cột của view. Thêm chúng vào `_Measures` khi bảng đã có trong model.

## Measure và cột phục vụ biểu đồ

Mỗi điểm E2–E5 lấy giá trị của một cấu hình Gold. Dùng bộ lọc Databricks và các chiều cấu hình trong bảng bố cục bên dưới. Các cấu hình timeout toàn bộ giữ giá trị thời gian trống. Tooltip hiển thị `n_ok` và `n_timeout`.

```dax
Số luật = COALESCE ( COUNTROWS ( association_rules ), 0 )

Thời gian cấu hình (s) = SELECTEDVALUE ( experiment_metrics[wall_s] )

Speedup cấu hình = SELECTEDVALUE ( experiment_metrics[speedup] )

Efficiency cấu hình = SELECTEDVALUE ( experiment_metrics[efficiency] )

Ghi trung gian cấu hình (byte) =
VAR MiB = SELECTEDVALUE ( experiment_metrics[spill_mb] )
RETURN IF ( NOT ISBLANK ( MiB ), ROUND ( MiB * 1048576, 0 ) )

Số lượt OK = SUM ( experiment_metrics[n_ok] )

Số lượt timeout = SUM ( experiment_metrics[n_timeout] )
```

E4 dùng cột trục `Số item trên trục E4`. Giá trị 49.677 là kích thước chỉ mục product v1 đã đối soát trong chương DS. Tooltip của điểm đầy đủ ghi `Tất cả`, còn các điểm khác ghi `top_n`.

```dax
Số item trên trục E4 =
IF (
    experiment_metrics[experiment] = "E4",
    COALESCE ( experiment_metrics[top_n], 49677 )
)
```

Ba run E7 v1 dùng chung dữ liệu qua các mức MinConfidence. Tạo bảng rời `E7 Support` làm trục MinSupport, với ánh xạ lấy từ [bằng chứng E7](../docs/ds/evidence/ad-ds-20-e7.md). `holdout_metrics` lưu `run_key` và `min_confidence`. Bảng ánh xạ ghi rõ phạm vi dữ liệu v1 để khi thay lưới có thể đối chiếu lại các khóa.

```dax
E7 Support =
DATATABLE (
    "run_key", STRING, "min_support", DOUBLE,
    {
        { "9886ac6b8989263d93e2d92253ceaabd80e8f0e8", 0.001 },
        { "4d81dd4ed87bb8075998299e6f557bc4a251525b", 0.002 },
        { "3f00aae71c886076d1dc1c551e90ae893b4cdeff", 0.005 }
    }
)

HitRate@10 E7 val =
CALCULATE (
    SELECTEDVALUE ( holdout_metrics[hit_rate_at_k] ),
    holdout_metrics[eval_part] = "val",
    holdout_metrics[k] = 10,
    TREATAS ( VALUES ( 'E7 Support'[run_key] ), holdout_metrics[run_key] )
)

HitRate@10 Popularity val =
CALCULATE (
    SELECTEDVALUE ( holdout_metrics[hit_rate_at_k] ),
    REMOVEFILTERS ( 'E7 Support' ),
    holdout_metrics[run_key] = "popularity",
    holdout_metrics[eval_part] = "val",
    holdout_metrics[k] = 10,
    holdout_metrics[min_confidence] = 0
)

HitRate@10 E7 val · 0,1 =
CALCULATE ( [HitRate@10 E7 val], holdout_metrics[min_confidence] = 0.1 )

HitRate@10 E7 val · 0,2 =
CALCULATE ( [HitRate@10 E7 val], holdout_metrics[min_confidence] = 0.2 )

HitRate@10 E7 val · 0,3 =
CALCULATE ( [HitRate@10 E7 val], holdout_metrics[min_confidence] = 0.3 )
```

Định dạng Efficiency và các measure HitRate theo phần trăm. Để vẽ trên cùng một trục, dùng ba measure theo confidence và một measure popularity.

## Bố cục trang 6–7

| Khu vực | Bố cục desktop | Thứ tự trên mobile |
|---|---|---|
| Trang 6 · Luật kết hợp | Bộ lọc `confidence`, `lift`, `antecedent_size` và thẻ số luật ở trên. Bảng luật bên trái với vế trái, vế phải, Support, Confidence, Lift và mã đích. Scatter bên phải với X là Support, Y là Confidence, cỡ điểm là Lift và chi tiết theo một luật. | Thẻ số luật → ba bộ lọc → bảng luật và nút chi tiết → scatter. Bảng ưu tiên hai vế và Confidence, các chỉ số kia giữ trong tooltip hoặc cột cuộn ngang. |
| Trang 7 · Thực nghiệm | Hàng đầu E2–E3, hàng hai E4–E5, E7 bên dưới, rồi cụm E6. Các nhóm dùng chú giải theo cách cài đặt và hiển thị đơn vị ngay trên trục. | E2 → E3 → E4 → E5 → E7 → E6. Trong cụm E6 đặt thời gian, ghi trung gian và speedup theo chiều dọc. |

| Nhóm | Trục và bộ lọc |
|---|---|
| E2 | X `min_support`, Y thời gian, legend `algo`. Chọn một `grain` để so ngưỡng trong cùng cấp. |
| E3 | X `scale_pct`, Y thời gian, legend `algo`. Giữ product, MinSupport 0,002 và 4 core. |
| E4 | X `Số item trên trục E4` dạng log, Y thời gian, legend `algo`. Tooltip giải thích điểm `Tất cả`. |
| E5 | X `cores`, hai biểu đồ Speedup và Efficiency, legend `algo`. Chọn một `grain` tại mỗi phép so. |
| E7 | X `'E7 Support'[min_support]`, Y HitRate@10, ba đường confidence và đường popularity validation. Tooltip ghi tập `val` và số đơn `n_eval`. |
| E6 · thời gian | Nhóm cột theo `scale_pct`, Y thời gian, legend `algo`. Lọc `experiment = E6`, `sweep = sizeup`, `cores = 8`, platform `local_mapreduce` và `local_spark_yarn`. |
| E6 · ghi trung gian | Cùng trục và bộ lọc với biểu đồ thời gian E6. Dùng measure byte. Tooltip ghi rõ MapReduce lấy byte pha đếm item, Spark lấy byte shuffle. |
| E6 · speedup | X `cores`, Y Speedup, legend `algo`. Lọc `experiment = E6`, `sweep = speedup`, `scale_pct = 100` và hai platform local. Tooltip thêm Efficiency và `n_ok`. |

## Drill-through sang trang 2

1. Dùng quan hệ một chiều từ `product_360[product_id]` phía 1 sang `association_rules[consequent_product_id]` phía nhiều. Giữ `product_360[product_id]` làm trường drill-through hiện có của trang 2.
2. Đưa chính `product_360[product_id]` vào bảng luật trang 6, đặt nhãn hiển thị là **Mã sản phẩm vế phải**. Ngữ cảnh do quan hệ trên cung cấp phải bằng `consequent_product_id` của dòng luật. Đặt nút **Mở chi tiết sản phẩm** với đích là trang 2 và tắt **Keep all filters** để trang đích nhận mã sản phẩm.
3. Kiểm một luật có một mã vế phải, rồi đối chiếu tên và mã trên trang 2. Trên mobile, thử drill-through bằng ô giá trị trong bảng. Kiểm nút **Quay lại** và luồng drill-through từ trang Tổng quan.

## Nghiệm thu sau khi tích hợp #84

- Refresh bốn bảng Gold bằng tài khoản BI. Kiểm kết quả trang 4 với vai DeptManager và Executive.
- Đối chiếu thẻ số luật và bảng gợi ý với Gold. Kiểm điểm E3 timeout hiển thị thiếu số đo và E7 có đúng chín cấu hình với đường baseline.
- Sau khi #100 có kết quả, xác nhận E6 có 27 cấu hình Gold và mỗi cấu hình có `n_ok = 3`. Kiểm speedup tại 1 core bằng 1 cho từng cách cài đặt và đối soát thời gian, byte của cùng cấu hình với `gold.experiment_metrics`.
- Kiểm desktop/mobile, drill-through và hai audience của App sau publish. Lưu ảnh refresh và kết quả trang 2 theo mã vế phải.

[Drill-through trong Power BI](https://learn.microsoft.com/en-us/power-bi/create-reports/desktop-drillthrough) · [Bố cục Power BI mobile](https://learn.microsoft.com/en-us/power-bi/create-reports/power-bi-create-mobile-optimized-report-mobile-layout-view)
