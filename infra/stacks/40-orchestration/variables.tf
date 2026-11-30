variable "subscription_id_a" {
  description = "Subscription ID của Sub A. CI: TF_VAR_subscription_id_a."
  type        = string
}

variable "tfstate_account" {
  description = "Storage account chứa state. CI: TF_VAR_tfstate_account."
  type        = string
}

variable "sql_admin_login" {
  description = "Login SQL admin của server retail (10-core bước 3.6), dùng cho ls_sql_retail. Mật khẩu lấy từ Key Vault."
  type        = string
}

variable "triggers_on" {
  description = "Bật trigger lịch tr_master_daily của ADF. Giữ false đến khi pl_master chạy tay đạt (docs/devops/06 mục 3, bước 8)."
  type        = bool
  default     = false
}

variable "trigger_end_time" {
  description = "Thời điểm tr_master_daily ngừng gọi pl_master (RFC3339, ví dụ 2026-11-30T05:00:00Z). ADF bỏ hậu tố Z và hiểu giờ này theo time_zone của trigger (giờ VN), không theo UTC. null = chạy hằng ngày không giới hạn."
  type        = string
  default     = null

  validation {
    condition     = var.trigger_end_time == null || can(timeadd(var.trigger_end_time, "0s"))
    error_message = "trigger_end_time phải là thời điểm RFC3339, ví dụ 2026-11-30T05:00:00Z."
  }
}
