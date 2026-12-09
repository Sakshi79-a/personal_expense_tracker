# Personal Expense Tracker

A full-stack web application built using Python, FastAPI, MongoDB, HTML, CSS, and JavaScript to record, manage, and visualize personal expenses.

## Features

- Add and store expenses.
- View recent expense transactions.
- Dashboard showing total expenses and transaction count.
- Monthly expense summary.
- Search expenses by title.
- Filter expenses by category.
- Visual expense breakdown using charts.
- Persistent data storage using MongoDB.


## 📸 Application Screenshots

### Dashboard
![Dashboard](screenshots/dashboard.png)

### Add Expense
![Add Expense](screenshots/add-expense.png)

### Recent Transactions
![Recent Transactions](screenshots/transactions.png)



## Tech Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API development |
| MongoDB | Database |
| PyMongo | MongoDB connectivity |
| HTML | Frontend structure |
| CSS | Styling and layout |
| JavaScript | Frontend functionality |
| Chart.js | Expense visualization |
| Git & GitHub | Version control and code hosting |

## Project Structure

```text
personal_expense_tracker/
│
├── app/
│   ├── main.py
│   └── database.py
│
├── static/
│   └── style.css
│
├── templates/
│   └── index.html
│
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Sakshi79-a/personal_expense_tracker.git
```

### 2. Navigate to the project directory

```bash
cd personal_expense_tracker
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
MONGODB_URI=your_mongodb_connection_string
```

Replace the placeholder with your own MongoDB connection string. Never upload your actual credentials to GitHub.

### 7. Run the application

```bash
uvicorn app.main:app --reload
```

Open the following address in your browser:

```text
http://127.0.0.1:8000/
```

## Future Improvements

- User authentication and individual expense accounts.
- Export expense reports.
- Date-range filtering.
- Improved dashboard analytics.
- Public deployment.

## Author

Sakshi Sunil Gaikwad

GitHub: https://github.com/Sakshi79-a