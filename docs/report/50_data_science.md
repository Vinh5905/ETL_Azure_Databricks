# Khai phá tập mục phổ biến và gợi ý giỏ hàng

> Quy tắc chọn champion được ghi trước khi chạy E7.

## Mục tiêu và thiết kế

Thực nghiệm so sánh DApriori, DATID và FP-Growth trên dữ liệu Instacart ở ba cấp product, aisle và department. E1 kiểm tra tính đúng đắn; E2–E5 khảo sát ngưỡng support, quy mô dữ liệu, giới hạn top-N và số core. E7 đo chất lượng luật trên holdout. Lưới và định nghĩa chỉ số nằm ở [docs/ds/04](../ds/04_thuc_nghiem_danh_gia.md); mô tả thuật toán nằm ở [docs/ds/02](../ds/02_thuat_toan_spark.md).

Các lần chạy có thể truy nguyên bằng `run_key` trong `instacart.ml.experiment_runs`; thời gian, bộ nhớ và số tập mục được lấy từ bảng này. Mọi kết quả bên dưới sẽ ghi kèm `run_key` hoặc Databricks run ID.

## Quy tắc chọn champion đăng ký trước E7

Quy tắc đã được cố định trước khi xem kết quả E7:

1. Chỉ xét cấu hình E7 tại `eval_part = 'val'`, `k = 10` và `order_coverage >= 0.5`.
2. Chọn cấu hình có `hit_rate_at_k` cao nhất trên validation. Nếu bằng nhau, chọn cấu hình có ít luật hơn; số luật đếm trong `instacart.ml.association_rules` sau khi lọc `size(consequent) = 1` và `confidence >= min_confidence` của cấu hình.
3. So sánh champion với baseline `run_key = 'popularity'` trên validation. Dù champion không vượt baseline, vẫn đăng ký model và nêu kết luận âm tính rõ ràng.
4. Chỉ dùng `test` để báo cáo đánh giá cuối của champion và baseline; không dùng test để chọn cấu hình.

## Kết quả thực nghiệm

| Thí nghiệm | Chỉ số cần báo cáo | Run keys / bằng chứng | Kết quả |
|---|---|---|---|
| E1 · kiểm đúng đắn | 3 cấp, scale 10%, 321.030 giao dịch mỗi cấp | Job run `832149813436594`; run keys bên dưới | Cả ba cấp: itemsets và luật một vế phải khớp giữa DApriori, DATID và MLlib FP-Growth (`check_passed = true`) |
| E2 · ngưỡng support | thời gian, bộ nhớ, số tập mục và số luật theo thuật toán/cấp | Job `138435865410884`; statement `01f1ec5b-77f7-1094-b7f2-3f3a0f314f2a` | 99/99 lượt `ok` |
| E3 · quy mô | thời gian và bộ nhớ theo scale 10–200% | Job `138435865410884`, lượt sửa `1085529596799469`, statement `01f1ec78-7a61-1ee6-b02d-86c44d18f835` | 42 `ok` và 3 `timeout`, đủ ba lượt cho mỗi cấu hình |
| E4 · top-N | thời gian, bộ nhớ, số tập mục và luật theo giới hạn N | Job `138435865410884`; statement `01f1ec5b-77f7-1094-b7f2-3f3a0f314f2a` | 36/36 lượt `ok` |
| E5 · song song hóa | thời gian, speedup và efficiency theo core | Job `396312325069505`, `19693101770420`; statements `01f1ec6c-cdfc-1d72-a4ed-85bf0e468800`, `01f1ec6c-cf4a-1777-a337-826621ae2a80` | 54/54 lượt `ok`, đủ ba lần đo cho mỗi cấu hình |
| E7 · holdout | HitRate/Precision/Recall@10 và coverage cho cấu hình luật và baseline | Job `746048303698296`, `1086376174301715`, `305984365212896`, statements `01f1ec7c-4407-11b5-9d3f-2895ec4291af`, `01f1ec7c-4be0-15e0-81b5-102559c61346` | Đủ 9 cấu hình val, 2 baseline và 1 kết quả test của champion. |

### Đối chiếu với bài báo

| Khía cạnh | Fernandez-Basso et al. (2024) | Đồ án Instacart | Diễn giải sau khi có kết quả |
|---|---|---|---|
| Dữ liệu | Poker (1,025 triệu giao dịch, 78 item), Susy (5 triệu), Higgs (11 triệu), Otto (90.000, 93 item) | Instacart, 49.677 sản phẩm trong chỉ mục prior v1, thêm cấp aisle và department | E3 đo từ 321.030 tới 6.429.748 giao dịch tại cấp product. Mức 200% nhân bản giỏ. |
| Thuật toán | DApriori, DATID và DECLAT tìm đầy đủ tập mục trên RDD, so với YAFIM và PFP | DApriori, DATID và PySpark MLlib FP-Growth | E1 khớp tập mục và luật một vế phải. Trong E2, thứ hạng thời gian thay đổi theo cấp và MinSupport. |
| Độ sâu itemset | Tập item nhỏ trong bài báo | Exhaustive ở aisle/department; product giới hạn `k <= 3` | Nêu đây là giới hạn thiết kế để xử lý catalog lớn |
| Môi trường | Nền tảng và phần cứng theo bài báo | Databricks sandbox, job cluster tối đa 4 vCPU | Không so sánh thời gian tuyệt đối chéo phần cứng/nền tảng |
| Đếm ứng viên | Cách lọc giao dịch của bài báo | DApriori broadcast `bc_items` để bỏ item không nằm trong ứng viên; vẫn quét giao dịch gốc mỗi bậc | Nêu khác biệt cài đặt, không coi là khác biệt thuật toán |

### E1 · Kiểm đúng đắn trên dữ liệu thật

| Cấp | MinSupp | Itemset | Luật một vế phải / mọi dạng | `wall_s` | `peak_mem_mb` | `check_passed` | `run_key` |
|---|---:|---:|---:|---:|---:|---|---|
| Product | 0,005 | 329 | 94 / 94 | 121,84 | 484,6 | true | `e9a57121bb0aabeffd45aa1a0fe3ecd82e1045fd` |
| Aisle | 0,05 | 155 | 176 / 215 | 132,49 | 320,5 | true | `e8df7b63ea0e66ed2fee08a7b17d4f15fc34bbd5` |
| Department | 0,1 | 102 | 137 / 160 | 30,31 | 341,1 | true | `1f690b1370e6e2cf4d093c9e53b725008df15937` |

`check_detail` ở cả ba run ghi `itemsets_equal=True; single_consequent_rules_equal=True`. Để kiểm support bậc 1 ở cấp product, đếm mỗi item một lần cho mỗi giỏ trên toàn bộ 3.214.874 giỏ `prior` v1 rồi nối đầy đủ theo `idx` với `item_index.freq_prior`. Cả 49.677 item khớp tuyệt đối, 0 item lệch và chênh lệch tuyệt đối tối đa bằng 0 (statement `01f1ebed-bbeb-1e78-b1dc-a4549f87ad5f`; số giỏ ở statement `01f1ebed-c3fb-1c02-84d0-e7ba07a9fcad`).

**Tính exhaustive của MLlib:** E1 cho kết quả khớp về itemset và luật một vế phải ở cả ba cấp (`check_passed = true`). Trong phạm vi ba cấu hình ở bảng trên, MLlib FP-Growth cho tập kết quả đầy đủ như DATID và DApriori. Khi tái lập kết quả này trên Instacart, có thể chọn thuật toán theo thời gian và RSS ở cấu hình cần chạy. E2 cho thấy thứ hạng hiệu năng thay đổi theo cấp và MinSupport (statement `01f1ec5b-77f7-1094-b7f2-3f3a0f314f2a`).

### DS-1 · Một điểm đo trên product

Điểm đo product 25%, MinSupport 0,002, `k <= 3`, một lần mỗi thuật toán, chạy trong job `567283695640036` (statement truy vấn metric `01f1ebd2-cbf8-1cd3-af85-3e4d789efbd7`). Cả ba dùng 803.462 giao dịch, sinh 1.409 itemset và 579 luật.

| Thuật toán | `wall_s` | `rules_s` | `peak_mem_mb` | `run_key` |
|---|---:|---:|---:|---|
| DApriori | 47,31 | 2,26 | 373,4 | `5deb9ddca296b464c65e8149caa1f154b27ae3df` |
| DATID | 49,27 | 1,26 | 352,3 | `dfcd30c31840c6242653705aa5c389ba17d8cb7c` |
| FP-Growth | 169,59 | 2,11 | 538,8 | `7be109675d012ca8e6e8f5152036e8cc868819d6` |

Ở điểm này, DApriori và DATID có thời gian gần nhau; FP-Growth chậm hơn và dùng bộ nhớ tăng thêm lớn hơn. Đây là một điểm đơn trên product 25%, không đủ để xếp hạng tổng thể; E2–E5 sẽ đo các ngưỡng, cấp item, quy mô và số core còn lại.

Hai job DS-1 (E1 và điểm đo) mất khoảng 0,59 giờ elapsed tổng cộng, trong đó phần lớn là khởi động cluster. Dự toán trước khi chạy lưới là **15–20 giờ máy và 6–8 USD VM + DBU**. Đơn giá dựa trên lịch sử chi phí trong [docs/devops/chi_phi_quota.md](../devops/chi_phi_quota.md). Chi phí thực tế cần đối chiếu với billing của Sub C.

**Hiệu năng:** E2–E5 dùng thời gian chạy, bộ nhớ tăng thêm, số itemset và luật, speedup và efficiency theo [docs/ds/04 §8](../ds/04_thuc_nghiem_danh_gia.md). `peak_mem_mb` là RSS đỉnh tăng thêm so với đầu mỗi lượt chạy, tính bằng MiB. `PeakRss` lấy mẫu tổng RSS của JVM Spark và các worker PySpark mà bộ đo nhận diện được trên node, rồi trừ tổng RSS lấy ở đầu lượt. So sánh thời gian trong cùng nền tảng.

### E2 · Tác động của ngưỡng support

![E2: thời gian và RSS tăng thêm theo MinSupport ở ba cấp item](figures/e2-time-memory.png)

![E2: số tập phổ biến theo kích thước k cho từng MinSupport](figures/e2-itemsets-by-size.png)

![E2: số luật một vế phải và tổng số luật theo MinSupport](figures/e2-rule-count.png)

Ở cấp aisle, giảm MinSupport từ 0,02 xuống 0,01 làm số luật tăng từ 1.644 lên 6.763 với cả ba thuật toán. Trung vị thời gian tại 0,02 lần lượt là 131,16 giây (DApriori), 155,82 giây (DATID) và 665,91 giây (FP-Growth). Tại product 25%, MinSupport 0,002, ba thuật toán đều sinh 579 luật. Trung vị thời gian tương ứng là 41,61, 44,36 và 156,90 giây. FP-Growth lại nhanh nhất ở cả ba ngưỡng department đã đo. Thứ hạng thay đổi theo cấp dữ liệu và ngưỡng, vì vậy kết quả trên sandbox chỉ phù hợp với một phần kết luận về tốc độ PFP của bài báo. Nguồn cho cả ba hình và các trung vị là statement `01f1ec5b-77f7-1094-b7f2-3f3a0f314f2a`.

RSS tăng thêm của FP-Growth biến động rõ giữa các cấu hình. JVM Spark và các worker PySpark được nhận diện có thể đã giữ bộ nhớ từ lượt trước, làm thay đổi mốc đầu lượt. Vì vậy, chỉ số thể hiện phần RSS tăng trong lượt đo và cần đọc cùng bối cảnh tái sử dụng tiến trình khi so các thuật toán.

### E3 · Quy mô giao dịch

![E3: thời gian và RSS tăng thêm theo quy mô giao dịch ở cấp product](figures/e3-transaction-scale.png)

Khi tăng từ 321.030 giao dịch (10%) lên 6.429.748 (200%), trung vị thời gian của DApriori tăng từ 21,80 lên 173,26 giây, còn DATID tăng từ 21,66 lên 201,81 giây. FP-Growth có trung vị 65,07 giây ở 10%. Cả ba lượt FP-Growth ở 200% chạm timeout 30 phút, nên hình để trống trung vị thời gian và bộ nhớ tại điểm này. Mức 200% dùng giỏ nhân bản từ tập prior; phép đo phản ánh tăng số dòng xử lý.

Ở lượt đầu `138435865410884`, FP-Growth tại 200% có một lượt `failed` do lỗi JVM heap, một lượt thiếu dòng kết quả và một lượt `timeout` (statement `01f1ec5a-e0a2-1284-a785-731d48ceff31`). Run `1085529596799469` chỉ chạy lại hai khóa `40955b5b15db1ef012c6e60e5dc9269e0534439a` và `13b9eadafd1c7cbc33cc1828de6c44d122e1ee77` với 64 partition. Cả hai chạm timeout 30 phút. Lượt timeout ban đầu được giữ nguyên. Nguồn số liệu của hình là statement `01f1ec78-7a61-1ee6-b02d-86c44d18f835`.

### E4 · Tác động của top-N

![E4: thời gian và RSS tăng thêm theo số item cho phép](figures/e4-top-n.png)

Ở top-100, còn 587.431 giỏ có ít nhất một item sau lọc, so với 803.462 khi dùng mọi item. Trung vị FP-Growth giảm từ 171,79 giây với mọi item xuống 41,92 giây ở top-100. Cả kích thước danh mục và số giỏ cùng thay đổi, nên phép đo chưa tách riêng được phần tác động của mỗi yếu tố. Điểm “Tất cả” đặt ở mốc danh mục 49.677 loại sản phẩm trên trục log. Số liệu ở statement `01f1ec5b-77f7-1094-b7f2-3f3a0f314f2a`.

### E5 · Speedup và hiệu suất trên 1, 2 và 4 core

![E5: speedup và hiệu suất so với 1 core, theo cấp product và aisle](figures/e5-speedup-efficiency.png)

Ở cấp aisle, ba thuật toán đạt speedup lần lượt **1,78×, 1,75× và 1,21×** trên 4 core, tương ứng hiệu suất **44,4%, 43,8% và 30,3%**. DApriori và DATID ở cấp này nhanh nhất tại 2 core. Nếu dùng mô hình Amdahl với 4 core, phần thời gian hiệu dụng không tăng tốc tính bằng `(4 / S₄ − 1) / 3`, lần lượt xấp xỉ **42%, 43% và 77%**. Tỷ lệ này gộp cả ảnh hưởng điều phối, đồng bộ và xử lý tuần tự. DApriori và DATID có bước sinh ứng viên `apriori_gen` và thu kết quả đếm về driver. Bộ đo thời gian toàn lượt chưa tách phần driver. Ở cấp product 25%, speedup 4 core chỉ đạt **0,91–0,96×**, cho thấy tăng core ở cấu hình này không bù được chi phí phát sinh. Hình và các phép tính dùng trung vị ba lượt từ statement `01f1ec6c-cf4a-1777-a337-826621ae2a80`.

### E6 · MapReduce và Spark trên cụm YARN local

E6 đếm cặp sản phẩm trên cùng tập giỏ prior v1 trong HDFS với MinSupport 0,001. Ba bản cài đặt gồm Hadoop MapReduce, Spark DataFrame và Spark RDD. Mỗi cấu hình đo ba lần trên cùng một máy. Nhánh quy mô dùng 8 core và các mức 10%, 25%, 50%, 100%, 200%. Mức 200% gồm hai bản sao của tập 100%. Nhánh speedup giữ quy mô 100% và thay đổi 1, 2, 4, 8 core. Hai nhánh đo độc lập tại 100%/8 core. Mỗi lượt đối chiếu số cặp và count của từng cặp với hai bản còn lại.

| Nhóm biểu đồ | Trục và phép đo |
|---|---|
| Quy mô dữ liệu | Trung vị thời gian đầu cuối theo quy mô ở 8 core. Mỗi đường ứng với một cách cài đặt trên cùng máy. |
| Speedup và hiệu suất | Trung vị thời gian ở 1 core chia cho trung vị tại n core, trong cùng cách cài đặt ở quy mô 100%. Hiệu suất bằng speedup chia cho n. |
| Ghi đĩa trung gian | So các cấu hình cùng nhánh và số core. MapReduce lấy `FILE_BYTES_WRITTEN` cộng `HDFS_BYTES_WRITTEN` của pha đếm item. Spark lấy tổng `shuffleWriteBytes` của các stage hoàn tất. Các số đếm phản ánh phạm vi ghi khác nhau của hai hệ thống. |

Phép kiểm bổ sung chạy AprioriMR và DApriori trên cùng đầu vào với `k ≤ 3`, đối chiếu tập mục cùng count theo từng bậc. AprioriMR ghi đầu ra mỗi bậc vào HDFS để bậc sau đọc. DApriori đọc giỏ qua RDD, phân phối ứng viên và thực hiện shuffle để cộng count. Số byte HDFS trung gian của AprioriMR lấy từ các bậc trước bậc cuối đã chạy. Số byte Spark lấy từ History của ứng dụng DApriori. Khi báo cáo, ghi rõ job ID theo bậc, Spark application ID và cấu hình máy cho phép tái lập. Cách đo chi tiết nằm ở [hướng dẫn Hadoop local](../ds/03_hadoop_mapreduce_local.md).

Các hình và kết luận định lượng chờ 81 phép đo đã đối soát ở [AD-DS-15](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/100) và hai số đo byte của [AD-DS-16](https://github.com/Vinh5905/ETL_Azure_Databricks/issues/101). Kết luận thời gian E6 dùng các lượt chạy trên cùng cụm local. Các kết luận E1–E5 dùng dữ liệu Databricks.

### E7 · Chất lượng gợi ý trên holdout

Ba lượt FP-Growth product 100% tạo 1.811, 590 và 92 dòng luật ở các MinSupport 0,001, 0,002 và 0,005. Từ ba bộ luật này, chấm 9 tổ hợp trên 62.232 đơn validation. Baseline popularity được chấm trên cùng 62.232 đơn validation và 62.132 đơn test.

| Cấu hình | Tập | HitRate@10 (%) | Precision@10 (%) | Recall@10 (%) | Coverage đơn (%) |
|---|---|---:|---:|---:|---:|
| Luật 0,001 / 0,1 có bù món phổ biến | val | 24,2432 | 2,9711 | 6,1618 | 74,0616 |
| Popularity | val | 22,9062 | 2,7590 | 5,6376 | 0 |
| Champion 0,001 / 0,1 có bù món phổ biến | test | 24,3433 | 2,9811 | 6,1530 | 73,8750 |
| Champion 0,001 / 0,1 chỉ dùng luật | test | 18,9806 | 2,3426 | 4,2481 | — |
| Popularity | test | 22,9544 | 2,7701 | 5,6444 | 0 |

![HitRate@10 và Precision@10 theo MinConfidence và MinSupport trên validation, với đường baseline popularity](figures/ds-e7-validation.png)

Hình E7 dùng số liệu từ run holdout `1086376174301715` trên 62.232 đơn validation. Hai trục tung dùng khoảng hẹp quanh baseline để thấy chênh lệch giữa các cấu hình.

Cặp 0,001 / 0,1, run key `9886ac6b8989263d93e2d92253ceaabd80e8f0e8`, dẫn đầu trong bốn cấu hình đạt coverage đơn từ 50%. HitRate@10 có bù món phổ biến cao hơn baseline **1,34 điểm phần trăm** trên validation. Chỉ dùng luật cho HitRate@10 **18,87%**, thấp hơn popularity **4,04 điểm phần trăm**. Hai số đo lần lượt phản ánh hành vi API và đóng góp riêng của luật.

Job `305984365212896` đăng ký cấu hình này thành `instacart.ml.basket_rules@champion`, phiên bản 1. Trên cùng 62.132 đơn test, HitRate@10 của champion có bù món phổ biến cao hơn popularity **1,39 điểm phần trăm**. Khi chỉ dùng luật, champion thấp hơn popularity **3,97 điểm phần trăm HitRate@10**, **0,43 điểm Precision@10** và **1,40 điểm Recall@10**. Đối chiếu dùng các cột `rule_only_*` của champion và các chỉ số chính của dòng popularity tại `eval_part = 'test'`, `k = 10`, statement `01f1ecb1-0872-16e4-bc4d-2d0df3974832`. Lượt chạy lại đánh giá E7 giữ đúng 9 dòng validation và 2 dòng baseline, với 0 khóa trùng ở statement `01f1ec7c-4407-11b5-9d3f-2895ec4291af`.

Sau khi triển khai `main` có #314 trên sandbox Sub C, run `359907498817795` hoàn tất. Task champion `594314014172610` tải model theo URI phiên bản **2** và dự đoán đúng 10 sản phẩm khác nhau cho giỏ mẫu trước khi ghi bảng champion và chuyển alias. Unity Catalog xác nhận `@champion` trỏ phiên bản **2**. Statement `01f1f20a-f36c-1ae3-aa68-be97aab79bd3` xác nhận `ml.champion` có đúng **một dòng**, cùng run key `9886ac6b8989263d93e2d92253ceaabd80e8f0e8` và MinConfidence 0,1. Statement `01f1f20a-f5a0-1ea2-b7eb-ab4e862abd1f` xác nhận các chỉ số validation và test trong bảng trên giữ nguyên.

### Cách tổng hợp lưới E2–E5

- Tính trung vị trên các lần `ok`, ghi riêng số lần `timeout` trong ba lần lặp để thể hiện giới hạn. Với lưới aisle ở MinSupport thấp và k không giới hạn, số lần timeout giúp đối chiếu tác động của ngưỡng với bài báo.
- E2 vẽ thời gian, bộ nhớ, tập mục và luật theo MinSupport ở từng cấp. E3 vẽ thời gian và bộ nhớ theo số giao dịch. E4 đặt trục theo top-N và ghi riêng trường hợp giữ mọi item.
- E5 đối chiếu cùng thuật toán, cấp, dữ liệu và ngưỡng. Lấy trung vị thời gian ở 1 core chia cho trung vị ở n core để tính speedup. Hiệu suất bằng speedup chia cho n. Nếu thiếu lượt `ok` để tính một tỷ lệ, hiển thị trạng thái thiếu.

## Giới hạn và hướng mở rộng

- Các job chạy tuần tự trong quota sandbox 4 vCPU; số đo phản ánh cấu hình này.
- Hướng mở rộng gồm DECLAT và YAFIM như mô tả trong [tổng quan DS](../ds/00_tong_quan_ds.md).

## Tài liệu tham khảo

C. Fernandez-Basso, M. D. Ruiz và M. J. Martin-Bautista (2024), *New Spark solutions for distributed frequent itemset and association rule mining algorithms*. Cluster Computing 27, 1217–1234. [DOI 10.1007/s10586-023-04014-w](https://doi.org/10.1007/s10586-023-04014-w).
