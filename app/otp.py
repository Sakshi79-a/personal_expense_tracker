
import secrets
import hashlib
import hmac
import os

from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")


def generate_otp():
    """Generate a random 6-digit OTP."""
    return str(secrets.randbelow(900000) + 100000)


def hash_otp(otp: str):
    """Securely hash the OTP before storing it."""
    if not SECRET_KEY:
        raise ValueError("SECRET_KEY is missing!")

    return hmac.new(
        SECRET_KEY.encode(),
        otp.encode(),
        hashlib.sha256
    ).hexdigest()


def verify_otp(entered_otp: str, stored_hash: str):
    """Compare entered OTP with stored hash."""
    entered_hash = hash_otp(entered_otp)

    return hmac.compare_digest(
        entered_hash,
        stored_hash
    )
