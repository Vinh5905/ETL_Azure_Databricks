# AD-BI-06 · Nghiệm thu RLS trên Gold

Ngày 30/11/2026, Power BI Desktop Refresh PBIP từ `main` qua `wh-instacart-bi`. Truy vấn dưới đây chỉ xuất số lượng từ bảng `bi_user_access` vừa nhập từ Gold.

```dax
EVALUATE
ROW (
    "Người dùng", DISTINCTCOUNT ( bi_user_access[user_email] ),
    "Ngành hàng", DISTINCTCOUNT ( bi_user_access[department_id] )
)
```

Kết quả có **2 người dùng khác nhau thuộc 2 ngành hàng**, `produce` và `dairy eggs`.

## View as cho hai tài khoản Gold

Thực hiện phép thử `View as` bằng kết nối Analysis Services local tới chính mô hình Power BI Desktop vừa Refresh. Mỗi kết nối áp dụng vai `DeptManager` và định danh từ `bi_user_access`, rồi truy vấn các trường ngành hàng, nhóm sản phẩm, bảng sản phẩm và measure `Dept Revenue` dùng ở trang **Danh mục**.

| Ngành được cấp | Ngành duy nhất trả về | Số nhóm sản phẩm | Số sản phẩm | Doanh thu giả lập |
|---|---|---:|---:|---:|
| `produce` (4) | `produce` (4) | 5 | 1.684 | 21.229.263,15 |
| `dairy eggs` (16) | `dairy eggs` (16) | 10 | 3.449 | 31.937.858,04 |

Ở mỗi lượt, toàn bộ nhóm và sản phẩm trả về có đúng mã ngành được cấp. Khi bỏ vai trò, mô hình có 21 ngành và 49.688 sản phẩm. Measure `[Orders]` dùng ở **Tổng quan** vẫn trả **3.346.083** ở cả hai lượt.

```dax
EVALUATE
ROW (
    "Ngành hàng", SELECTEDVALUE ( dim_department[department] ),
    "Mã ngành", SELECTEDVALUE ( dim_department[department_id] ),
    "Số ngành", COUNTROWS ( dim_department ),
    "Mã ngành của nhóm", SELECTEDVALUE ( dim_aisle[department_id] ),
    "Số nhóm", COUNTROWS ( dim_aisle ),
    "Mã ngành của sản phẩm", SELECTEDVALUE ( product_360[department_id] ),
    "Số sản phẩm", COUNTROWS ( product_360 ),
    "Doanh thu", [Dept Revenue],
    "Tổng đơn", [Orders]
)
```

Minh chứng là kết quả truy vấn từ mô hình đang chạy. Có thể lặp lại trong giao diện Desktop ở **Danh mục → Modeling → View as**, chọn **DeptManager** và nhập từng định danh Gold vào **Other user**.

## Đối soát khóa `dim_aisle[aisle_id]`

Power Query tạo `dim_aisle` bằng cách lấy các bộ ba phân biệt `(aisle_id, aisle, department_id)` từ `product_360`. Đối chiếu trực tiếp trên Gold ngày 30/11/2026 để phát hiện một `aisle_id` gắn với nhiều tên hoặc ngành:

```sql
WITH aisles AS (
    SELECT DISTINCT aisle_id, aisle, department_id
    FROM instacart.gold.product_360
)
SELECT COUNT(*) AS aisle_rows,
       COUNT(DISTINCT aisle_id) AS distinct_aisle_ids,
       COUNT_IF(aisle_id IS NULL) AS null_aisle_ids
FROM aisles;
```

Kết quả **134 dòng, 134 khóa phân biệt, 0 khóa rỗng**. Lượt Refresh Desktop dùng cho phép thử DeptManager đã nạp mô hình và truy vấn được `dim_aisle` qua quan hệ của trang Danh mục.

## View as Executive

Mở bản PBIX tải từ Power BI Service sau khi semantic model `instacart` Refresh Gold thành công. Kiểm lại hai tài khoản DeptManager trên bản này và thu được cùng kết quả ở trên. Kết nối Analysis Services local với riêng vai `Executive` trả về **21 ngành, 134 nhóm sản phẩm và 49.688 sản phẩm**. Doanh thu giả lập là **149.545.597,50** và tổng đơn hàng là **3.346.083**, khớp số liệu toàn bộ mô hình.

Phép thử trong mục này dùng chế độ View as trên mô hình Desktop. Kiểm tra vai trò và người xem App trên Service thuộc AD-BI-09.
