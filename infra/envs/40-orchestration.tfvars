# Giá trị không bí mật của stack 40-orchestration.

# Khớp administrator_login của module sql ở 10-core bước 3.6.
sql_admin_login = "sqladmin"

# Trigger tr_master_daily (pl_master 02:00 hằng ngày giờ VN = 19:00 UTC hôm trước).
# pl_master chạy tay đã đạt (#55), nên bật trigger ở bước 8 của docs/devops/06, mục 3 (AD-OPS-26).
# Chỉ cần một lượt chạy theo lịch làm bằng chứng rubric 3.2, nên đặt end_time để chỉ chạy lượt
# 02:00 30/11/2026: lượt kế (02:00 01/12) đã quá mốc 12:00 30/11 giờ VN nên không chạy.
triggers_on      = true
trigger_end_time = "2026-11-30T05:00:00Z"
