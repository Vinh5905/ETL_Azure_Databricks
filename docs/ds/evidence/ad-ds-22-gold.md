# AD-DS-22 · Đối soát view Gold trên Sub C

Ngày 30/11/2026, task `publish_gold` thành công trong lượt chạy lại E3 `1085529596799469` và trong job champion `305984365212896` (task run `1082076490784392`). Đối soát sau job champion dùng vai DS.

| View | Bảng nguồn theo logic của view | Số dòng nguồn | Số dòng view |
|---|---|---:|---:|
| `gold.association_rules` | `ml.association_rules` lọc theo run key và MinConfidence của champion | 1.811 | 1.811 |
| `gold.recommendations` | Luật 1→1 của champion, nối `ds_data.item_index` product v1 và lấy tối đa 10 gợi ý mỗi sản phẩm | 1.234 | 1.234 |
| `gold.experiment_metrics` | `ml.experiment_runs` nhóm theo cấu hình và bỏ `SMOKE` | 87 | 87 |
| `gold.holdout_metrics` | `ml.holdout_metrics` | 12 | 12 |

- Statement `01f1ec7d-0013-14ea-9516-2158793a6940` trả chênh lệch bằng 0 cho cả bốn view.
- Statement `01f1ec7d-0913-1404-996a-556bec54a3ea` xác nhận 78 cấu hình E2–E5 có `n_ok + n_timeout = 3`.
- Statement `01f1ec7d-0a5e-1a1e-bd31-26543ea47ed1` xác nhận tối đa 10 gợi ý mỗi sản phẩm, 0 nhóm vượt giới hạn và 0 nhóm có rank trùng hoặc ngoài khoảng 1–10.

Warehouse sandbox đã dừng sau khi đối soát. Còn chờ tài khoản mang vai BI đọc bốn view để xác nhận quyền truy cập.
