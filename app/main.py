from bson.errors import InvalidId
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from bson import ObjectId
from bson.errors import InvalidId
from app.database import users_collection
from app.auth import hash_password, verify_password, create_access_token
from fastapi import Depends
from app.auth import verify_access_token
from app.database import client, expenses_collection
from fastapi import Cookie
import os
from datetime import datetime, timedelta, timezone
from app.database import otp_collection
from app.otp import generate_otp, hash_otp, verify_otp
from app.email_service import send_otp_email

def get_current_user(
    access_token: str = Cookie(default=None)
):
    if not access_token:
        raise HTTPException(
            status_code=401,
            detail="Please log in first"
        )

    try:
        user_id = verify_access_token(access_token)

        existing_user = users_collection.find_one({
            "_id": ObjectId(user_id)
        })

    except InvalidId:
        raise HTTPException(
            status_code=401,
            detail="Invalid user ID"
        )

    if not existing_user:
        return {
        "message": "If the account exists, an OTP has been sent."
    }

    return existing_user

# Create the FastAPI application only once
app = FastAPI()

# Locate project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Serve CSS and other static files
app.mount(
    "/static",
    StaticFiles(directory=str(BASE_DIR / "static")),
    name="static"
)

# Locate HTML templates
templates = Jinja2Templates(
    directory=str(BASE_DIR / "templates")
)


# Homepage
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={}
    )


@app.get("/auth")
def auth_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="auth.html",
        context={}
    )

# Define the structure of an expense
class Expense(BaseModel):
    title: str
    amount: float = Field(gt=0)
    category: str
    date: datetime = Field(default_factory=datetime.now)

class UserSignup(BaseModel):
    name: str = Field(min_length=2, max_length=50)
    email: str
    password: str = Field(min_length=8, max_length=72)

class UserLogin(BaseModel):
    email: str
    password: str

class OTPRequest(BaseModel):
    email: str

class OTPVerify(BaseModel):
    email: str
    otp: str = Field(min_length=6, max_length=6)

@app.post("/request-otp")
def request_otp(data: OTPRequest):

    email = data.email.lower().strip()

    # Check whether the user is registered
    existing_user = users_collection.find_one({
        "email": email
    })

    if not existing_user:
        raise HTTPException(
            status_code=400,
            detail="Unable to send OTP. Check your email address."
        )

    # Check resend cooldown
    existing_otp = otp_collection.find_one({
        "email": email
    })

    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if existing_otp and existing_otp.get("resend_after") > now:
        return {
             "message": "If the account exists, an OTP has been sent."
        }

    # Generate OTP
    otp = generate_otp()

    # Store only the hashed OTP
    otp_hash = hash_otp(otp)

    # Remove previous OTP record
    otp_collection.delete_many({
        "email": email
    })

    # Store new OTP record
    otp_collection.insert_one({
        "email": email,
        "otp_hash": otp_hash,
        "expires_at": now + timedelta(minutes=5),
        "resend_after": now + timedelta(seconds=60),
        "attempts": 0
    })

    # Send OTP through Resend
    try:
        send_otp_email(email, otp)

    except Exception:
        otp_collection.delete_many({
            "email": email
        })

        raise HTTPException(
            status_code=500,
            detail="Unable to send OTP. Please try again."
        )

    return {
        "message": "If the account exists, an OTP has been sent."
    }


@app.post("/verify-otp")
def verify_otp_endpoint(data: OTPVerify, response: Response):

    email = data.email.lower().strip()
    entered_otp = data.otp.strip()

    # Find the OTP record
    otp_record = otp_collection.find_one({
        "email": email
    })

    if not otp_record:
        raise HTTPException(
            status_code=400,
            detail="OTP not found. Please request a new OTP."
        )

    # Check expiration
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    if otp_record["expires_at"] <= now:
        otp_collection.delete_one({
            "_id": otp_record["_id"]
        })

        raise HTTPException(
            status_code=400,
            detail="OTP expired. Please request a new one."
        )

    # Check maximum attempts
    if otp_record["attempts"] >= 5:
        otp_collection.delete_one({
            "_id": otp_record["_id"]
        })

        raise HTTPException(
            status_code=429,
            detail="Too many incorrect attempts. Request a new OTP."
        )

    # Verify entered OTP
    if not verify_otp(entered_otp, otp_record["otp_hash"]):

        otp_collection.update_one(
            {"_id": otp_record["_id"]},
            {"$inc": {"attempts": 1}}
        )

        raise HTTPException(
            status_code=401,
            detail="Incorrect OTP. Please try again."
        )

    # Find registered user
    existing_user = users_collection.find_one({
        "email": email
    })

    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="User account not found."
        )

    # Delete OTP after successful verification
    otp_collection.delete_one({
        "_id": otp_record["_id"]
    })

    # Generate JWT
    access_token = create_access_token({
        "sub": str(existing_user["_id"])
    })

    # Store JWT in secure cookie
    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        secure=os.getenv("ENVIRONMENT") == "production",
        samesite="lax",
        max_age=1800,
        path="/"
    )

    return {
        "message": "Login successful!"
    }



# MongoDB connection test
@app.get("/db-test")
def test_database():
    try:
        client.admin.command("ping")
        return {"message": "MongoDB Connected Successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    
@app.post("/login")
def login(user: UserLogin, response: Response):

    # Find user by email
    existing_user = users_collection.find_one({
        "email": user.email.lower().strip()
    })

    # Check whether account exists
    if not existing_user:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(
        user.password,
        existing_user["password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Generate JWT token
    access_token = create_access_token({
         "sub": str(existing_user["_id"])
    })

    # Store token in an HttpOnly cookie
    response.set_cookie(
         key="access_token",
        value=access_token,
        httponly=True,
        secure=os.getenv("ENVIRONMENT") == "production",
        samesite="lax",
        max_age=1800,
        path="/"
    )

    return {
    "message": "Login successful!"
    }

@app.post("/logout")
def logout(response: Response):

    response.delete_cookie(
        key="access_token",
        httponly=True,
        secure=os.getenv("ENVIRONMENT") == "production",
        samesite="lax",
        path="/"
    )

    return {
        "message": "Logged out successfully!"
    }

@app.post("/signup")
def signup(user: UserSignup):

    # Check whether email already exists
    existing_user = users_collection.find_one({
        "email": user.email.lower().strip()
    })

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash the password
    hashed_password = hash_password(user.password)

    # Prepare user data
    user_data = {
        "name": user.name,
        "email": user.email.lower().strip(),
        "password": hashed_password
    }

    # Save user in MongoDB
    users_collection.insert_one(user_data)

    return {
        "message": "Account created successfully!"
    }

# Add a new expense
@app.post("/expenses")
def add_expense(
    expense: Expense,
    current_user: dict = Depends(get_current_user)
):
    expense_data = expense.model_dump()

    # Associate this expense with the logged-in user
    expense_data["user_id"] = str(current_user["_id"])

    result = expenses_collection.insert_one(expense_data)

    return {
        "message": "Expense added successfully!",
        "expense_id": str(result.inserted_id)
    }


# Get all expenses
@app.get("/expenses")
def get_expenses(
    current_user: dict = Depends(get_current_user)
):
    expenses = []

    for expense in expenses_collection.find({
        "user_id": str(current_user["_id"])
    }):
        expense["_id"] = str(expense["_id"])
        expenses.append(expense)

    return {"expenses": expenses}


# Update an expense
@app.put("/expenses/{expense_id}")
def update_expense(
    expense_id: str,
    expense: Expense,
    current_user: dict = Depends(get_current_user)
):
    try:
        object_id = ObjectId(expense_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid expense ID"
        )

    result = expenses_collection.update_one(
        {
            "_id": object_id,
            "user_id": str(current_user["_id"])
        },
        {
            "$set": expense.model_dump()
        }
    )

    if result.matched_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return {"message": "Expense updated successfully!"}


# Delete an expense
@app.delete("/expenses/{expense_id}")
def delete_expense(
    expense_id: str,
    current_user: dict = Depends(get_current_user)
):
    try:
        object_id = ObjectId(expense_id)
    except InvalidId:
        raise HTTPException(
            status_code=400,
            detail="Invalid expense ID"
        )

    result = expenses_collection.delete_one({
        "_id": object_id,
        "user_id": str(current_user["_id"])
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Expense not found"
        )

    return {"message": "Expense deleted successfully!"}
