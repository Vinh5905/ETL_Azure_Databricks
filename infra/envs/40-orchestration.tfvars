# Giá trị không bí mật của stack 40-orchestration.

# Khớp administrator_login của module sql ở 10-core bước 3.6.
sql_admin_login = "sqladmin"

# Trigger tr_master_daily (pl_master 02:00 hằng ngày giờ VN). Tắt: #303 bật cho một lượt 02:00 30/11/2026,
# nhưng trigger bị dừng tay trước giờ chạy nên không có lượt nào; nhóm quyết định không chạy lại (#28).
# Muốn chạy theo lịch: đặt true, và đặt trigger_end_time nếu chỉ cần vài lượt.
triggers_on = false
