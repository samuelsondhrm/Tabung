import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from dotenv import load_dotenv

load_dotenv()


class EmailService:
    def __init__(self):
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.sender_email = os.getenv("SENDER_EMAIL")
        self.sender_password = os.getenv("SENDER_PASSWORD")
        self.sender_name = os.getenv("SENDER_NAME", "Tabung Finance")

    def send_otp_email(
        self, recipient_email: str, otp_code: str, purpose: str = "VERIFY"
    ) -> bool:
        if not self.sender_email or not self.sender_password:
            print("Email credentials not configured. Check your .env file.")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = self._get_subject(purpose)
            msg["From"] = f"{self.sender_name} <{self.sender_email}>"
            msg["To"] = recipient_email

            html_content = self._create_html_template(otp_code, purpose)
            text_content = self._create_text_template(otp_code, purpose)

            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            msg.attach(part1)
            msg.attach(part2)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            print(f"OTP email sent successfully to {recipient_email}")
            return True

        except smtplib.SMTPAuthenticationError:
            print("Failed to authenticate with email server. Check credentials.")
            return False
        except smtplib.SMTPException as e:
            print(f"SMTP error occurred: {e}")
            return False
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

    def send_support_email(
        self,
        from_email: str,
        category: str,
        subject: str,
        message: str,
    ) -> bool:
        if not self.sender_email or not self.sender_password:
            print("Email credentials not configured. Check your .env file.")
            return False

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"[Support] {subject}"
            msg["From"] = f"{self.sender_name} <{self.sender_email}>"
            msg["To"] = self.sender_email  # kirim ke admin/support

            text_content = (
                "New support request from Tabung user.\n\n"
                f"From: {from_email or '-'}\n"
                f"Category: {category}\n"
                f"Subject: {subject}\n\n"
                f"Message:\n{message}\n"
            )

            html_content = f"""
<!DOCTYPE html>
<html>
<head>
  <style>
    body {{
      font-family: Arial, sans-serif;
      line-height: 1.5;
      color: #333;
    }}
    .container {{
      max-width: 600px;
      margin: 0 auto;
      padding: 20px;
      background: #f9f9f9;
      border-radius: 8px;
    }}
    .header {{
      margin-bottom: 16px;
      border-bottom: 1px solid #ddd;
      padding-bottom: 8px;
    }}
    .label {{
      font-weight: bold;
    }}
    pre {{
      white-space: pre-wrap;
      font-family: inherit;
      background: #fff;
      padding: 12px;
      border-radius: 6px;
      border: 1px solid #ddd;
    }}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h2>New Support Request</h2>
    </div>
    <p><span class="label">From:</span> {from_email or '-'}</p>
    <p><span class="label">Category:</span> {category}</p>
    <p><span class="label">Subject:</span> {subject}</p>
    <p class="label">Message:</p>
    <pre>{message}</pre>
  </div>
</body>
</html>
"""

            part1 = MIMEText(text_content, "plain")
            part2 = MIMEText(html_content, "html")
            msg.attach(part1)
            msg.attach(part2)

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)

            print("Support email sent to admin.")
            return True

        except Exception as e:
            print(f"Failed to send support email: {e}")
            return False

    def _get_subject(self, purpose: str) -> str:
        subjects = {
            "VERIFY": "Verify Your Tabung Account",
            "RESET": "Reset Your Tabung Password",
            "LOGIN": "Your Tabung Login Code",
        }
        return subjects.get(purpose, "Your Tabung Verification Code")

    def _create_text_template(self, otp_code: str, purpose: str) -> str:
        messages = {
            "VERIFY": f"""
Hello,

Thank you for registering with Tabung!

Your verification code is: {otp_code}

This code will expire in 10 minutes.

If you didn't request this code, please ignore this email.

Best regards,
Tabung Finance Team
            """,
            "RESET": f"""
Hello,

You requested to reset your Tabung password.

Your password reset code is: {otp_code}

This code will expire in 10 minutes.

If you didn't request this, please ignore this email and your password will remain unchanged.

Best regards,
Tabung Finance Team
            """,
        }
        return messages.get(
            purpose,
            f"""
Hello,

Your verification code is: {otp_code}

This code will expire in 10 minutes.

Best regards,
Tabung Finance Team
        """,
        )

    def _create_html_template(self, otp_code: str, purpose: str) -> str:
        title = "Verify Your Account" if purpose == "VERIFY" else "Password Reset"
        message = (
            "Thank you for registering with Tabung!"
            if purpose == "VERIFY"
            else "You requested to reset your password."
        )

        return f"""
<!DOCTYPE html>
<html>
<head>
    <style>
        body {{
            font-family: Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            max-width: 600px;
            margin: 0 auto;
            padding: 20px;
        }}
        .container {{
            background-color: #f9f9f9;
            border-radius: 10px;
            padding: 30px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        .header {{
            text-align: center;
            margin-bottom: 30px;
        }}
        .logo {{
            font-size: 32px;
            font-weight: bold;
            color: #12372A;
        }}
        .otp-box {{
            background-color: white;
            border: 2px solid #12372A;
            border-radius: 8px;
            padding: 20px;
            text-align: center;
            margin: 30px 0;
        }}
        .otp-code {{
            font-size: 36px;
            font-weight: bold;
            color: #12372A;
            letter-spacing: 8px;
            font-family: 'Courier New', monospace;
        }}
        .footer {{
            text-align: center;
            margin-top: 30px;
            font-size: 12px;
            color: #666;
        }}
        .warning {{
            color: #d32f2f;
            font-size: 14px;
            margin-top: 20px;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="logo">Tabung</div>
            <h2>{title}</h2>
        </div>
        
        <p>Hello,</p>
        <p>{message}</p>
        
        <div class="otp-box">
            <p style="margin: 0; color: #666;">Your verification code is:</p>
            <div class="otp-code">{otp_code}</div>
        </div>
        
        <p>This code will expire in <strong>10 minutes</strong>.</p>
        
        <p class="warning">
            ⚠️ If you didn't request this code, please ignore this email.
        </p>
        
        <div class="footer">
            <p>Best regards,<br>Tabung Finance Team</p>
            <p style="margin-top: 20px;">
                This is an automated message, please do not reply to this email.
            </p>
        </div>
    </div>
</body>
</html>
        """


email_service = EmailService()
