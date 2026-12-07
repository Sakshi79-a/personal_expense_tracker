
from pathlib import Path
from datetime import datetime
from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field
from bson import ObjectId
from bson.errors import InvalidId


from app.database import client, expenses_collection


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


# MongoDB connection test
@app.get("/db-test")
def test_database():
    try:
        client.admin.command("ping")
        return {"message": "MongoDB Connected Successfully!"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Define the structure of an expense
class Expense(BaseModel):
    title: str
    amount: float = Field(gt=0)
    category: str
    date: datetime = Field(default_factory=datetime.now)


# Add a new expense
@app.post("/expenses")
def add_expense(expense: Expense):
    expense_data = expense.model_dump()
    result = expenses_collection.insert_one(expense_data)

    return {
        "message": "Expense added successfully!",
        "expense_id": str(result.inserted_id)
    }


# Get all expenses
@app.get("/expenses")
def get_expenses():
    expenses = []

    for expense in expenses_collection.find():
        expense["_id"] = str(expense["_id"])
        expenses.append(expense)

    return {"expenses": expenses}


# Update an expense
@app.put("/expenses/{expense_id}")
def update_expense(expense_id: str, expense: Expense):
    try:
        object_id = ObjectId(expense_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid expense ID")

    result = expenses_collection.update_one(
        {"_id": object_id},
        {"$set": expense.model_dump()}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")

    return {"message": "Expense updated successfully!"}


# Delete an expense
@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: str):
    try:
        object_id = ObjectId(expense_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid expense ID")

    result = expenses_collection.delete_one({"_id": object_id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Expense not found")

    return {"message": "Expense deleted successfully!"}
