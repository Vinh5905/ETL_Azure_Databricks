# AD-DS-20 · E7 và đánh giá trên holdout

Ngày 29/11/2026, chạy trên sandbox Sub C với dữ liệu v1. FP-Growth dùng 100% giao dịch ở cấp product, giới hạn k của itemset là 3. Mỗi ngưỡng MinSupport chạy một lần, rồi dùng chung bộ luật đã lưu để chấm ba ngưỡng MinConfidence.

## Bộ luật đã lưu

Run benchmark `746048303698296` hoàn thành cả ba cấu hình.

| MinSupport | Run key | Số dòng trong `ml.association_rules` |
|---:|---|---:|
| 0,001 | `9886ac6b8989263d93e2d92253ceaabd80e8f0e8` | 1.811 |
| 0,002 | `4d81dd4ed87bb8075998299e6f557bc4a251525b` | 590 |
| 0,005 | `3f00aae71c886076d1dc1c551e90ae893b4cdeff` | 92 |

## Chất lượng gợi ý ở k = 10

Run `1086376174301715` chạy `evaluate_holdout --all-e7`. Các dòng validation dùng 62.232 đơn và dòng baseline test dùng 62.132 đơn. Chỉ số dưới đây tính theo phần trăm.

| MinSupport | MinConfidence | Tập | HitRate | Precision | Recall | Coverage đơn | Coverage danh mục | HitRate chỉ dùng luật |
|---:|---:|---|---:|---:|---:|---:|---:|---:|
| 0,001 | 0,1 | val | 24,2432 | 2,9711 | 6,1618 | 74,0616 | 0,1369 | 18,8697 |
| 0,001 | 0,2 | val | 23,2935 | 2,8100 | 5,7893 | 64,9200 | 0,0845 | 8,9841 |
| 0,001 | 0,3 | val | 23,0685 | 2,7801 | 5,7016 | 18,1739 | 0,0604 | 1,7065 |
| 0,002 | 0,1 | val | 23,7161 | 2,8948 | 5,9104 | 64,9087 | 0,0825 | 15,8889 |
| 0,002 | 0,2 | val | 23,0589 | 2,7812 | 5,6948 | 55,7880 | 0,0584 | 6,6493 |
| 0,002 | 0,3 | val | 22,9512 | 2,7659 | 5,6507 | 13,4722 | 0,0483 | 1,1120 |
| 0,005 | 0,1 | val | 23,0235 | 2,7764 | 5,6670 | 46,7268 | 0,0362 | 9,5337 |
| 0,005 | 0,2 | val | 22,9416 | 2,7651 | 5,6488 | 34,3634 | 0,0362 | 3,3777 |
| 0,005 | 0,3 | val | 22,9062 | 2,7590 | 5,6376 | 6,5465 | 0,0362 | 0,4483 |
| Popularity | | val | 22,9062 | 2,7590 | 5,6376 | 0 | 0,0362 | |
| Popularity | | test | 22,9544 | 2,7701 | 5,6444 | 0 | 0,0362 | |

Bốn cấu hình đạt coverage đơn từ 50%. Trong số đó, cặp 0,001 / 0,1 dẫn đầu với HitRate@10 cao hơn popularity 1,34 điểm phần trăm khi có bù món phổ biến. Khi chỉ dùng luật, HitRate@10 của cặp này là 18,87%, thấp hơn popularity 4,04 điểm phần trăm. Việc đăng ký champion và chấm cấu hình đó trên test thuộc #106.

## Đối soát

- Statement `01f1ebec-f767-10d7-a5ea-ef178492eb13` xác nhận 10 dòng validation (9 cấu hình và 1 baseline), 1 dòng baseline test và 11 khóa riêng biệt theo `(run_key, min_confidence, eval_part, k)`.
- Trong MLflow `/Shared/instacart-ds`, cả 11 run holdout có trạng thái `FINISHED` và có `hit_rate_at_10`, `precision_at_10`, `recall_at_10`, `order_coverage`.
- Chạy lại `evaluate_holdout --all-e7` trong job champion `305984365212896`, task run `363980175754390`. Statement `01f1ec7c-4407-11b5-9d3f-2895ec4291af` trả đúng 9 dòng E7 validation, 1 baseline validation, 1 baseline test và 0 khóa trùng theo `(run_key, min_confidence, eval_part, k)`.
