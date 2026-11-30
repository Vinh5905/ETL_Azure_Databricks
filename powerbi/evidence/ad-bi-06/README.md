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
