
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Load environment variables from .env
load_dotenv()

# Read MongoDB connection URI
MONGODB_URI = os.getenv("MONGODB_URI")

# Check whether the URI exists
if not MONGODB_URI:
    raise ValueError("MongoDB URI not found!")

# Create MongoDB client
client = MongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

# Select database
db = client["ExpenseTracker"]

# Select collection
expenses_collection = db["expenses"]

users_collection = db["users"]
otp_collection = db["otps"]

# Automatically remove expired OTP records
otp_collection.create_index(
    "expires_at",
    expireAfterSeconds=0
)

# Quickly find OTP records by email
otp_collection.create_index("email")