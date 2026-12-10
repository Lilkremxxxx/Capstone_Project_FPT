import { ApiError } from "@/shared/api/http";

const MESSAGES: Record<string, string> = {
  invalid_credentials: "Email hoặc mật khẩu không đúng.",
  account_pending: "Tài khoản đang chờ quản trị viên duyệt.",
  account_inactive: "Tài khoản đã bị vô hiệu hoá.",
  email_taken: "Email này đã được đăng ký.",
  mfa_invalid_code: "Mã không đúng hoặc đã dùng rồi. Thử mã mới.",
  mfa_token_invalid: "Phiên đăng nhập đã hết hạn. Đăng nhập lại từ đầu.",
  mfa_setup_required: "Cần bật xác thực 2 bước trước khi dùng khu vực này.",
  passkey_required: "Tài khoản này đăng nhập bằng passkey. Bấm \"Đăng nhập bằng passkey\".",
  passkey_invalid: "Passkey này chưa được đăng ký ở đây hoặc không xác minh được.",
  passkey_state_invalid: "Bước passkey đã hết hạn. Thử lại.",
  passkey_limit: "Tài khoản đã có quá nhiều passkey. Xoá bớt rồi thử lại.",
  reauth_required: "Cần xác nhận lại: nhập mật khẩu, dùng passkey, hoặc đăng nhập lại (tài khoản đăng nhập bằng Google không có mật khẩu).",
  rate_limited: "Bạn thử quá nhiều lần. Vui lòng đợi một lát rồi thử lại.",
};

export function authErrorMessage(error: unknown, fallback: string): string {
  if (error instanceof ApiError) return (error.code && MESSAGES[error.code]) || error.message || fallback;
  return fallback;
}
