# Giá trị không bí mật của stack 30-databricks. tfstate_account đi qua TF_VAR_tfstate_account,
# tài khoản Entra của thành viên đi qua TF_VAR_member_upns (secret).

# Vai trò → key của member_upns (docs/devops/05 bước 2 và bảng quyền ở bước 5).
# bi chỉ đọc gold: để người chỉ có vai bi (không thuộc de) thì mới thử được "không đọc được bronze".
roles = {
  de = ["p1", "p2", "p3"]
  ds = ["p1", "p4"]
  bi = ["p4"]
}

# Người giữ quyền MANAGE trên catalog, storage credential, external location, để xóa được chúng khi
# SP CI cũ mất đăng nhập lúc chuyển subscription (docs/devops/chuyen_sang_sub_d.md §4).
uc_managers = ["p1"]

# AD-DE-23 (#59): SP sp-test-bi chỉ có vai bi, vì không thành viên nào chỉ có vai bi. Đã thử hai lần:
# 29/11 cho #59 (gold đọc được, silver bị chặn) và 12/12 cho AD-DS-22 #107 (bốn view DS trong gold
# đọc được, ml.experiment_runs bị chặn). Tắt để gỡ SP và grant (docs/devops/05_databricks_platform.md
# bước 5). Lưu ý khi bật lại: rule set tạo cùng lượt apply với SP có thể lỗi "Not authorized" lần
# đầu vì vai Manager của CI chưa kịp có hiệu lực; chạy lại job thất bại là qua.
enable_bi_test_sp = false
