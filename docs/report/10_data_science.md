# Chương 4 · Khai phá tập mục phổ biến và gợi ý giỏ hàng

> Bản khung được lập trước khi chạy E7 để cố định quy tắc chọn champion. Các ô ghi **Chờ số liệu** sẽ được điền từ run/statement thực tế; E6/Hadoop local được để cho đợt sau.

## 4.1 Mục tiêu và thiết kế

Thực nghiệm so sánh DApriori, DATID và FP-Growth trên dữ liệu Instacart ở ba cấp product, aisle và department. E1 kiểm tra tính đúng đắn; E2–E5 khảo sát ngưỡng support, quy mô dữ liệu, giới hạn top-N và số core. E7 đo chất lượng luật trên holdout. Lưới và định nghĩa chỉ số nằm ở [docs/ds/04](../ds/04_thuc_nghiem_danh_gia.md); mô tả thuật toán nằm ở [docs/ds/02](../ds/02_thuat_toan_spark.md).

Các lần chạy có thể truy nguyên bằng `run_key` trong `instacart.ml.experiment_runs`; thời gian, bộ nhớ và số tập mục được lấy từ bảng này. Mọi kết quả bên dưới sẽ ghi kèm `run_key` hoặc Databricks run ID.

## 4.2 Quy tắc chọn champion — đăng ký trước E7

Quy tắc đã được cố định trước khi xem kết quả E7:

1. Chỉ xét cấu hình E7 tại `eval_part = 'val'`, `k = 10` và `order_coverage >= 0.5`.
2. Chọn cấu hình có `hit_rate_at_k` cao nhất trên validation. Nếu bằng nhau, chọn cấu hình có ít luật hơn; số luật đếm trong `instacart.ml.association_rules` sau khi lọc `size(consequent) = 1` và `confidence >= min_confidence` của cấu hình.
3. So sánh champion với baseline `run_key = 'popularity'` trên validation. Dù champion không vượt baseline, vẫn đăng ký model và nêu kết luận âm tính rõ ràng.
4. Chỉ dùng `test` để báo cáo đánh giá cuối của champion và baseline; không dùng test để chọn cấu hình.

## 4.3 Kết quả thực nghiệm

| Thí nghiệm | Chỉ số cần báo cáo | Run keys / bằng chứng | Kết quả |
|---|---|---|---|
| E1 · kiểm đúng đắn | số tập phổ biến, số luật, `check_passed` theo 3 cấp | Chờ số liệu | Chờ số liệu |
| E2 · ngưỡng support | thời gian, bộ nhớ, số tập mục và số luật theo thuật toán/cấp | Chờ số liệu | Chờ số liệu |
| E3 · quy mô | thời gian và bộ nhớ theo scale 10–200% | Chờ số liệu | Chờ số liệu |
| E4 · top-N | thời gian, bộ nhớ, số tập mục và luật theo giới hạn N | Chờ số liệu | Chờ số liệu |
| E5 · song song hóa | thời gian, speedup và efficiency theo core | Chờ số liệu | Chờ số liệu |
| E7 · holdout | HitRate/Precision/Recall@10 và coverage cho champion/baseline trên val và test | Chờ số liệu | Chờ số liệu |

### 4.3.1 Đối chiếu với bài báo

| Khía cạnh | Fernandez-Basso et al. (2024) | Đồ án Instacart | Diễn giải sau khi có kết quả |
|---|---|---|---|
| Dữ liệu | Otto Group, 93 item | Instacart, xấp xỉ 49.688 sản phẩm; thêm cấp aisle và department | Chờ số liệu |
| Thuật toán | YAFIM, DATID và PFP/FP-Growth | DApriori, DATID và PySpark MLlib FP-Growth | Chờ E1 và E2 |
| Độ sâu itemset | Tập item nhỏ trong bài báo | Exhaustive ở aisle/department; product giới hạn `k <= 3` | Nêu đây là giới hạn thiết kế để xử lý catalog lớn |
| Môi trường | Nền tảng và phần cứng theo bài báo | Databricks sandbox, job cluster tối đa 4 vCPU | Không so sánh thời gian tuyệt đối chéo phần cứng/nền tảng |
| Đếm ứng viên | Cách lọc giao dịch của bài báo | DApriori broadcast `bc_items` để bỏ item không nằm trong ứng viên; vẫn quét giao dịch gốc mỗi bậc | Nêu khác biệt cài đặt, không coi là khác biệt thuật toán |

**Tính exhaustive của MLlib:** E1 sẽ so sánh itemset và luật một vế phải của MLlib FP-Growth với DApriori/DATID. Chỉ kết luận MLlib exhaustive nếu `check_passed = true` cho cả ba cấp; khi đó cần đánh giá lại nhận định trong bài báo rằng PFP không trả đủ luật và hệ quả đối với vai trò của DATID.

**Hiệu năng:** E2–E5 sẽ được phân tích bằng thời gian driver, bộ nhớ tăng thêm, số itemset/luật, speedup và efficiency theo định nghĩa ở [docs/ds/04 §8](../ds/04_thuc_nghiem_danh_gia.md). `peak_mem_mb` là mức tăng so với baseline trong JVM dùng chung, không phải tổng bộ nhớ tiến trình. Không so sánh trực tiếp thời gian giữa các nền tảng khác nhau.

**E7 và kết luận:** điền metric val/test của champion và popularity, run key được chọn, số luật và kết luận hơn/kém baseline sau khi job `ds_champion` hoàn tất. Kể cả kết quả âm tính sẽ được báo cáo nguyên trạng.

## 4.4 Giới hạn và hướng mở rộng

- Các job chạy tuần tự trong quota sandbox 4 vCPU; số đo phản ánh cấu hình này.
- E6 (Hadoop MapReduce/Spark on YARN local) đang tạm gác; chưa đưa so sánh E6 vào kết luận hiện tại.
- Hướng mở rộng gồm DECLAT và YAFIM như mô tả trong [tổng quan DS](../ds/00_tong_quan_ds.md).

## Tài liệu tham khảo

Fernandez-Basso et al. (2024), *Frequent Itemset Mining Algorithms for Big Data: A Comparative Study*, DOI: [10.1007/s10586-023-04014-w](https://doi.org/10.1007/s10586-023-04014-w).
