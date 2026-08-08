import random
from app.core.config import settings

class EmailService:
    @staticmethod
    def generate_otp() -> str:
        return f"{random.randint(100000, 999999)}"

    async def send_otp_email(self, email_to: str, otp_code: str):
        """
        Sends OTP email using SMTP if credentials provided, else logs to console.
        """
        if settings.SMTP_USER and settings.SMTP_PASSWORD:
            try:
                import smtplib
                from email.mime.text import MIMEText
                from email.mime.multipart import MIMEMultipart

                msg = MIMEMultipart()
                msg['From'] = settings.EMAILS_FROM_EMAIL
                msg['To'] = email_to
                msg['Subject'] = f"Mã xác thực OTP của bạn: {otp_code}"

                body = f"Chào bạn,\n\nMã xác thực OTP của bạn cho ứng dụng Image To Video là: {otp_code}\nMã có hiệu lực trong 5 phút.\n\nTrân trọng,"
                msg.attach(MIMEText(body, 'plain'))

                server = smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT)
                server.starttls()
                server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
                server.send_message(msg)
                server.quit()
                print(f"📧 OTP Email sent successfully to {email_to}")
                return
            except Exception as e:
                print(f"❌ Failed to send SMTP email: {e}")

        # Fallback for dev mode
        print(f"==================================================")
        print(f"🔑 [DEV OTP VERIFICATION CODE] Email: {email_to} | CODE: {otp_code}")
        print(f"==================================================")

email_service = EmailService()
