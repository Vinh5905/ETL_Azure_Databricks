# 07 · Power BI: từ bảng gold đến dashboard hoàn chỉnh

**Đầu vào:**
- Các bảng gold đã đạt kiểm tra ([05](05_gold_serving.md)).
- Warehouse `wh-instacart-bi` (host và HTTP path lấy từ output `30-databricks`).
- Workspace `instacart-bi` và giấy phép Pro của P3; người khác xem bằng Desktop hoặc PDF ([devops/06 §5.1](../devops/06_de_den_dashboard.md)).

**Đầu ra:**
- Báo cáo `powerbi/instacart/instacart.pbip` (lưu trong repo, dạng text).
- Semantic model có RLS, 4 trang (+1 trang vận hành) kèm điều hướng và mobile layout.
- Ở G5: thêm trang 6 (luật kết hợp) và trang 7 (thực nghiệm thuật toán) từ view DS ([ds/05 §5](../ds/05_mlflow_serving_bao_cao.md)).
- Dashboard có tile real-time; App "Instacart Analytics".

**Xong khi:** đạt checklist G4 ở mục 9 (trùng với [devops/06 §6.4](../devops/06_de_den_dashboard.md)).

> Tài liệu [devops/06 §5](../devops/06_de_den_dashboard.md) nói **vì sao** chọn cơ chế (giấy phép, giới hạn của Pro, cách phân phối). File này nói **làm từng bước thế nào**.

---

## 1. Kết nối

1. Power BI Desktop → *Get data* → **Azure Databricks**.
2. Điền thông tin kết nối:
   - **Server hostname:** `adb-<id>.<n>.azuredatabricks.net`.
   - **HTTP path:** `/sql/1.0/warehouses/<warehouse_id>`.
3. Chọn *Data connectivity mode* theo từng bảng (mục 2). Lần đầu chọn Import cho mọi bảng, sau đó đổi riêng bảng cần DirectQuery.
4. **Xác thực:** *Microsoft Entra ID* bằng tài khoản P3. Người đó chỉ có quyền đọc `gold` và `ops`, đúng nguyên tắc đặc quyền tối thiểu ([devops/05 bước 5](../devops/05_databricks_platform.md)).
5. Navigator → catalog `instacart` → chọn các bảng ở mục 2. **Không** chọn `fact_order_lines`.

Lưu bằng *File → Save as → Power BI Project (.pbip)* vào `powerbi/instacart/`. Thêm `powerbi/**/.pbi/localSettings.json` và `powerbi/**/cache.abf` vào `.gitignore`.

## 2. Mô hình dữ liệu (star schema)

| Bảng | Chế độ | Vai trò | Ghi chú |
|---|---|---|---|
| `dim_date` | Import | Dim | *Mark as date table* theo cột `date` |
| `dim_department` | Import | Dim, **nơi đặt RLS** | 21 dòng |
| `dim_aisle` | Import | Dim, có RLS | Lấy aisle và ngành tương ứng từ `product_360` |
| `product_360` | Import | Dim sản phẩm + chỉ số | Cột `image_url` đặt *Data category = Image URL* |
| `kpi_daily` | Import | Fact | |
| `kpi_by_dow_hour` | Import | Fact | Không nối `dim_date` (không có ngày) |
| `department_sales` | Import | Fact | Có RLS qua `dim_department` |
| `product_pair_counts` | Import | Fact | |
| `pair_partner` | Import | Fact | Hai hướng từ mỗi cặp Gold. Ghi tên sản phẩm đi kèm và tính độ tin cậy cho từng hướng. |
| `bi_user_access` | Import | Bảng tra RLS | Ẩn khỏi report view, không tạo quan hệ |
| `stream_kpi_1m` | **DirectQuery** | Fact real-time | Trang 5. Bản sao mẫu chỉ dùng Import với CSV |
| `ops.streaming_latency` | **DirectQuery** | Vận hành | Trang 5 |
| `latency_st09` | Import | Đối chiếu độ trễ | Hai lượt continuous của ST-09 |
| `ops.dq_results`, `ops.reconciliation` | Import | Vận hành | Trang 5 |
| `recommendations` (view DS) | Import | Fact | Trang 2: "Gợi ý theo luật" cạnh bảng `product_pair_counts`. Có từ G5 |
| `association_rules` (view DS) | Import | Fact | Trang 6. Không nối `dim_department` nên RLS không lọc bảng này: luật là tri thức chung, không phải số bán theo ngành |
| `experiment_metrics`, `holdout_metrics` (view DS) | Import | Kết quả thực nghiệm | Trang 7. Bảng rời, không quan hệ |

**Quan hệ** (đều là một-nhiều, lọc một chiều):

```
dim_date[date]                  1 ─→ * kpi_daily[order_date]
dim_date[date]                  1 ─→ * department_sales[order_date]
dim_department[department_id]   1 ─→ * department_sales[department_id]
dim_department[department_id]   1 ─→ * product_360[department_id]
dim_aisle[aisle_id]             1 ─→ * department_sales[aisle_id]
dim_aisle[aisle_id]             1 ─→ * product_360[aisle_id]
product_360[product_id]         1 ─→ * product_pair_counts[p1]      (active)
product_360[product_id]         1 ─→ * product_pair_counts[p2]      (inactive)
product_360[product_id]         1 ─→ * pair_partner[product_id]
product_360[product_id]         1 ─→ * recommendations[product_id]                       (G5)
product_360[product_id]         1 ─→ * association_rules[consequent_product_id]          (G5, drill-through)
```

Ẩn mọi cột khóa ở phía nhiều. Ẩn các cột kỹ thuật (`dup_cnt`, `n`, `off_match_score`).

## 3. Measure DAX

Tạo bảng rỗng `_Measures` để chứa các measure:

```dax
Orders          = SUM ( kpi_daily[orders] )
Items           = SUM ( kpi_daily[items] )
Revenue (sim)   = SUM ( kpi_daily[revenue_sim] )
Avg Basket Size = DIVIDE ( [Items], [Orders] )
Reorder Rate    = DIVIDE ( SUMX ( kpi_daily, kpi_daily[reorder_rate] * kpi_daily[items] ), [Items] )

Revenue MoM % =
VAR cur  = [Revenue (sim)]
VAR prev = CALCULATE ( [Revenue (sim)], DATEADD ( dim_date[date], -1, MONTH ) )
RETURN DIVIDE ( cur - prev, prev )

-- Theo ngành hàng (department_sales)
Dept Revenue      = SUM ( department_sales[revenue_sim] )
Dept Items        = SUM ( department_sales[items] )
Dept Reorder Rate = DIVIDE ( SUM ( department_sales[reordered_items] ), [Dept Items] )
Promo Item Share  = DIVIDE ( SUM ( department_sales[promo_items] ), [Dept Items] )
Dept Orders (có mặt ngành) =
IF ( HASONEVALUE ( department_sales[aisle_id] ), SUM ( department_sales[orders] ) )

-- Gold lưu p1 < p2. Sau khi đảo hướng, sản phẩm ở p2 có ID lớn hơn đối tác.
Pair Count as P2 =
CALCULATE ( SUM ( pair_partner[pair_count] ), pair_partner[product_id] > pair_partner[partner_id] )

-- Real-time
Orders last 5 min =
VAR AsOf = UTCNOW ()
RETURN COALESCE (
    CALCULATE ( SUM ( stream_kpi_1m[orders] ),
                stream_kpi_1m[minute] >= AsOf - TIME ( 0, 5, 0 ),
                stream_kpi_1m[minute] <= AsOf ),
    0
)
Stream Updated Through = MAX ( stream_kpi_1m[minute] )
DQ Fail Rate =
DIVIDE ( SUM ( dq_results[failed] ), SUM ( dq_results[passed] ) + SUM ( dq_results[failed] ) )
```

**Bẫy cộng dồn sai:** `department_sales[orders]` là số đơn **có món** của aisle đó. Một đơn mua ở 3 aisle sẽ được đếm 3 lần khi cộng qua các aisle. Vì vậy:
- Tổng số đơn **luôn** lấy từ `kpi_daily`.
- `Dept Orders` chỉ trả số khi `HASONEVALUE` xác nhận bộ lọc còn đúng một aisle.

`UTCNOW()` dùng cùng múi giờ UTC với `stream_kpi_1m[minute]` trên Desktop và Service.

## 4. Năm trang G4 và điều hướng

Báo cáo dùng [Numerro Theme 1 – Light](../../powerbi/README.md#mở-dự-án-instacart).
Các panel trắng bo góc trên nền `#F6F8FC`. Màu xanh `#4E7CFF` dành cho số chính,
màu đỏ `#F65164` đánh dấu ô DQ có lỗi và màu cam `#DC7653` phân biệt phân vị p95.
KPI có icon nằm trên cùng, biểu đồ chính đặt giữa, biểu đồ phụ bên phải và bảng ở dưới.

| Trang | Visual chính | Bộ lọc / tương tác |
|---|---|---|
| **1 · Tổng quan** | Năm thẻ chỉ số, đường doanh thu giả lập theo tháng, cột đơn theo nguồn và bảng **Sản phẩm mua nhiều · toàn kỳ** ở dưới | Bộ lọc khoảng ngày, drill-through từ bảng sản phẩm |
| **2 · Chi tiết sản phẩm** | Bốn thẻ giá hiện hành, khuyến mãi, Nutri-Score, NOVA. Bảng sản phẩm hay mua kèm theo `lift` bên cạnh ảnh `image_url` | Mở theo `product_360[product_id]`. Chọn một dòng trong bảng mua cùng để mở ảnh và bốn chỉ số của sản phẩm đó qua `pair_partner[partner_id]`. |
| **3 · Thời gian mua** | Thẻ Đơn hàng và Số món. Ma trận nhiệt theo thứ và giờ hoặc đường đơn hàng theo ngày | Bộ lọc ngày, bookmark **Theo giờ** và **Theo ngày** |
| **4 · Danh mục** | Thẻ đơn, doanh thu và tỷ trọng món khuyến mãi. Hai biểu đồ thanh ngang top 8, bảng sản phẩm và nút mở chi tiết ở dưới | **Ngành hàng** và **Nhóm sản phẩm** giới hạn lựa chọn của nhau theo mã ngành. Cả hai biểu đồ đều có thể lọc bảng sản phẩm. |
| **5 · Vận hành** | Đơn trong 5 phút, mốc cập nhật UTC, đường đơn theo phút `HH:mm`, hai biểu đồ độ trễ, bảng DQ có dòng **Tổng** và bảng đối soát | Dropdown **Lượt phát lại**, Auto page refresh (mục 6) |
| 6 · Luật kết hợp (G5) | Bảng luật (vế trái → vế phải, support, confidence, lift); scatter support × confidence, cỡ điểm theo lift; thẻ số luật | Slicer `confidence`, `lift`, `antecedent_size`; drill-through sang trang 2 theo `consequent_product_id` |
| 7 · Thực nghiệm thuật toán (G5) | Thời gian theo MinSupp / quy mô / số item; speedup và efficiency theo core; MapReduce và Spark; HitRate@10 kèm baseline | Slicer `experiment`, `grain`, `platform`, `algo`; bookmark "Hiệu năng" / "Chất lượng luật". Danh sách biểu đồ ở [ds/04 §8](../ds/04_thuc_nghiem_danh_gia.md) |

**Điều hướng** (rubric yêu cầu ≥ 4 report và có điều hướng):
1. Thanh bên trái có nút điều hướng đến Tổng quan, Thời gian mua, Danh mục và Vận hành. Trang Chi tiết sản phẩm mở qua drill-through.
2. Trên trang 2, chọn một dòng rồi dùng **Mở chi tiết sản phẩm mua cùng**. Nút **Quay lại** trở về sản phẩm trước. Hai luồng drill-through chỉ truyền mã sản phẩm để bộ lọc từ trang trước không làm trống chi tiết.
3. Bookmark: trên trang 3 tạo 2 bookmark (hiện ma trận giờ / hiện đường theo ngày). Hai nút gán *Action → Bookmark*.
4. Tooltip page (tùy chọn): rê chuột lên một sản phẩm ở trang 4 thì hiện ảnh và giá.
5. Bố cục điện thoại đặt KPI lên đầu. Trang Danh mục có thêm bộ lọc, bảng và nút mở chi tiết. Trang Thời gian mua giữ cả hai nút bookmark.
6. Sau khi bấm thanh biểu đồ, giữ **Ctrl** khi chọn dòng trong bảng để giữ vùng chọn ngành. Khi dùng bàn phím, đặt tiêu điểm vào dòng rồi bấm **Ctrl+Space**. Các dropdown **Ngành hàng** và **Nhóm sản phẩm** giữ bộ lọc khi bấm thường vào bảng. Có thể dùng **Chế độ tập trung** của bảng để xem nhiều dòng hơn.

## 5. Bảo mật mức dòng (RLS)

*Modeling → Manage roles*:

| Role | Bảng lọc | Biểu thức DAX |
|---|---|---|
| `DeptManager` | `dim_department`, `dim_aisle`, `bi_user_access` | Lọc theo người đang xem |
| `Executive` | (không lọc) | — |

```dax
-- Role DeptManager, bộ lọc trên dim_department và dim_aisle
[department_id]
    IN CALCULATETABLE (
        VALUES ( bi_user_access[department_id] ),
        bi_user_access[user_email] = USERPRINCIPALNAME ()
    )
```

**Vì sao lọc trên `dim_department` mà không tạo quan hệ tới `bi_user_access`:**
- Bộ lọc đi theo quan hệ một chiều từ dim sang fact (`department_sales`, `product_360`), không cần bật lọc hai chiều.
- `dim_aisle` cũng có bộ lọc theo ngành để slicer chỉ hiện những nhóm được cấp quyền.
- `bi_user_access` chỉ hiện dòng của chính người xem trong vai trò DeptManager.
- `Pair Count as P2` dùng quan hệ hoạt động từ `product_360` tới `pair_partner` để giữ bộ lọc RLS.

**Phạm vi:**
- Các thẻ KPI và biểu đồ Tổng quan lấy số toàn hệ thống từ `kpi_daily`. Ma trận Thời gian mua lấy số toàn hệ thống từ `kpi_by_dow_hour`. Bảng sản phẩm trên Tổng quan chịu RLS theo ngành, giống bảng sản phẩm trên trang Danh mục.
- `pair_partner` được lọc theo sản phẩm đang xem (`product_id`). DeptManager vẫn có thể thấy tên sản phẩm đi kèm thuộc ngành khác (`partner_id`) và các chỉ số của cặp. Nhóm chấp nhận phạm vi này để bảng mua kèm đủ ngữ cảnh.
- Khi mở chi tiết sản phẩm mua cùng, tên, ảnh và chỉ số lấy từ `product_360` theo mã sản phẩm đã chọn. RLS trên `product_360` vẫn áp dụng. Sản phẩm thuộc ngành ngoài phạm vi của DeptManager hiện **Chi tiết không khả dụng**.
- Nếu muốn lọc cả các trang đó, phải thêm `department_id` vào grain của hai bảng ở [05 §2.2](05_gold_serving.md).

**Kiểm tra:**
- Trong Desktop: *Modeling → View as → DeptManager + Other user = <email người A>*. Trang 4 chỉ còn department được cấp.
- Trên Service: *Semantic model → Security*, thêm email người A, B vào `DeptManager` và một email vào `Executive`, rồi *Test as role → Now viewing as* từng người (họ không cần Pro). Chụp màn hình 2 người thấy 2 bộ số khác nhau.

**Lưu ý:** RLS chỉ áp với người có quyền **Viewer**. Thành viên Admin/Member/Contributor của workspace thấy hết. Vì vậy workspace chỉ có P3, và nếu sau này có người xem có Pro thì phân phối qua **App**, không thêm họ vào workspace.

## 6. Cập nhật gần thời gian thực

Có ba lớp, chi tiết vì sao ở [devops/06 §5.3](../devops/06_de_den_dashboard.md):

**a. Push semantic model (tile vài giây):**
1. Workspace → *New → Streaming semantic model → API*. Tên `instacart_rt`.
2. Thêm các trường:
   - `minute` kiểu DateTime.
   - `orders`, `items` kiểu Number.
3. Bật *Historic data analysis*.
4. Copy **Push URL** rồi lưu vào Key Vault:
   ```bash
   az keyvault secret set --vault-name <kv> --name pbi-push-url --value '<url>'
   ```
   URL chứa khóa, không dán vào code hay chat.
5. Pipeline stream gửi dữ liệu vào ([04 §4.5](04_streaming.md)).
6. Tạo Card `orders` từ *Custom streaming data*. Với Line chart, dùng
   `minute` trên trục thời gian và giá trị lớn nhất của `orders` trong phút.
   Nếu trình tạo streaming tile không có phép Max, dựng Line chart trong
   report dùng dữ liệu lịch sử của `instacart_rt` rồi ghim vào dashboard.
   Kiểm tra cả hai tile khi gửi lại cùng một giá trị cho cùng phút.
7. Ghim thêm các visual của trang 1 (*Pin visual*) để dashboard có cả số batch và số real-time.

**b. DirectQuery + auto page refresh (trang 5):**
- Trang 5 → *Format page → Page refresh* → bật, chọn 5 giây (chạy được trong Desktop khi trình chiếu).
- Trên Service (workspace Pro) giá trị tối thiểu bị giới hạn, khoảng 30 phút. Ghi rõ trong báo cáo.

**c. Import theo lịch:** các trang 1–4, xem mục 7.

## 7. Làm mới dữ liệu sau mỗi lần pipeline chạy

| Cách | Thiết lập | Khi dùng |
|---|---|---|
| **Scheduled refresh** (mặc định) | *Semantic model → Settings → Data source credentials* (OAuth2, tài khoản P3) → *Refresh* hằng ngày 04:00 | Luôn bật. `pl_master` chạy 02:00, xong trước 03:30 |
| Refresh qua API sau job | Task `refresh_bi` gọi `POST https://api.powerbi.com/v1.0/myorg/groups/{workspaceId}/datasets/{datasetId}/refreshes` | Chỉ khi tenant cho phép service principal gọi API (spike 3.6) |

Task `refresh_bi` chạy sau `reconcile` thành công và ghi một dòng Delta vào
`ops.pipeline_runs` theo Databricks job run ID, kèm `adf_run_id`, số check, số dòng và trạng thái refresh.
Lượt đối soát đỏ chạy nhánh audit `record_failed_batch` với lý do `upstream_failed`.

`enable_power_bi_refresh=false` là mặc định. Job ghi `skipped / refresh_disabled`, để lịch
Power BI đảm nhiệm việc làm mới. Chỉ bật qua cấu hình deploy sau khi job có đối soát G4 và
tenant cho phép service principal truy cập semantic model. Nếu chưa có check fact G4 đúng
run ID, task ghi `skipped / gold_reconciliation_missing`. Nếu Power BI trả HTTP 403, task ghi
`skipped / power_bi_permission_denied`.

Khi bật API, P1 cấu hình Key Vault scope `kv` với các key `power-bi-tenant-id`,
`power-bi-client-id`, `power-bi-client-secret`, `power-bi-workspace-id` và
`power-bi-dataset-id`. Job lấy token Entra rồi gửi POST vào REST API. HTTP 202 ghi
`requested` kèm request ID, biểu thị yêu cầu đã được nhận. Xem Refresh history để biết
kết quả import. Repair cập nhật cùng một hàng; nếu trạng thái gửi chưa xác định, kiểm
tra Refresh history trước khi thử lại.

[Power BI REST API](https://learn.microsoft.com/en-us/rest/api/power-bi/datasets/refresh-dataset-in-group).

## 8. Mobile layout, publish và chia sẻ

1. **Mobile layout:** với từng trang, chọn *View → Mobile layout*.
   - Kéo các thẻ KPI lên trên, xếp dọc, rồi đến 1–2 biểu đồ chính.
   - Bỏ visual phụ.
   - Page navigator dạng dọc.
2. **Publish:** *Home → Publish → instacart-bi*. Đặt tên semantic model `instacart`.
3. **App:** *Workspace → Create app → Instacart Analytics*.
   - Thêm audience *Quản lý ngành hàng* (thấy trang 1–4) và *Ban điều hành* (thấy cả trang 5). Từ G5, cả hai audience thấy thêm trang 6–7.
   - Chỉ người có Pro mới mở được App; ở dự án này P3 dùng App để kiểm, người khác nhận PDF (*File → Export → PDF*).
4. **Không** dùng *Publish to web*, vì RLS sẽ mất ([devops/06 §5.1](../devops/06_de_den_dashboard.md)).
5. Mở app Power BI Mobile, đăng nhập bằng tài khoản của P3 và chụp màn hình từng trang.

## 9. Checklist G4

- [ ] App có ≥ 4 trang. Page navigator, nút Back, bookmark và drill-through sang trang 2 đều hoạt động.
- [ ] Ảnh sản phẩm hiện trên trang 2 cho các sản phẩm `matched`.
- [ ] Người A (DeptManager, produce) và người B (DeptManager, dairy eggs) thấy trang 4 khác nhau; giảng viên (Executive) thấy hết. Có ảnh chụp.
- [ ] Mobile layout cho cả 4 trang, có ảnh chụp trên điện thoại.
- [ ] Demo 95/5: tile `Instacart Live` tăng sau khi phát nốt; trang 5 cập nhật với auto page refresh trong Desktop.
- [ ] Trang 5 hiển thị độ trễ cùng / khác region từ `ops.streaming_latency`.
- [ ] Tổng Orders trên trang 1 = `SELECT sum(orders) FROM gold.kpi_daily` (khớp số liệu nguồn).
- [ ] File `powerbi/*.pbip` đã commit, không có `cache.abf` hay thông tin đăng nhập.

Trang 6–7 không thuộc G4; chúng được kiểm ở checklist G5 ([ds/05 §6](../ds/05_mlflow_serving_bao_cao.md)).
