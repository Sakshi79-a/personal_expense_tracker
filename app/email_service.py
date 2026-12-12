
import os
import resend
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure Resend API key
resend.api_key = os.getenv("RESEND_API_KEY")

EMAIL_FROM = os.getenv("EMAIL_FROM")


def send_otp_email(email: str, otp: str):

    if not resend.api_key:
        raise ValueError("Resend API key is missing!")

    if not EMAIL_FROM:
        raise ValueError("Sender email is missing!")

    params = {
        "from": EMAIL_FROM,
        "to": [email],
        "subject": "Your Expense Tracker Login OTP",
        "html": f"""
            <div style="font-family: Arial, sans-serif; padding: 20px;">
                <h2>Personal Expense Tracker</h2>

                <p>Your login verification code is:</p>

                <h1 style="letter-spacing: 8px;">{otp}</h1>

                <p>This OTP expires in 5 minutes.</p>

                <p>If you did not request this code, please ignore this email.</p>
            </div>
        """
    }

    response = resend.Emails.send(params)

    return response
