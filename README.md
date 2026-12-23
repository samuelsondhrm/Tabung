# Tabung - Personal Finance Tracker  

Tabung is a desktop personal finance application built using **Python 3.12** and **Flet**.  

<p align="center"><img src="doc/preview.gif" alt="Tabung dashboard, adding an expense, then the updated statistics, budget and saving goals reports" width="860"></p>

*Recorded with demo data, with the app served in Flet's web mode.*

<p align="center">
  <img src="./img/header.png" />
</p>

### IF2150 Software Engineering

## 🚀 Project Overview

Tabung helps users manage their financial activities, including:

- User authentication (registration, login, OTP verification)  
- Financial profile setup  
- Adding and tracking transactions  
- Dashboard insights and financial reports  
- Alerts and notifications  

This project follows an MVC-inspired architecture in object oriented Python.

## 🛠️ How to Run

### 1. Clone the Repository
```bash
git clone https://github.com/nicholaswisee/IF2150-2025-K01-G11-Tabung.git
cd IF2150-2025-K01-G11-Tabung
```

### 2. Install uv
```bash
pip install uv
```

### 3. Create a Virtual Environment
```bash
uv venv .venv --python 3.12
```

### 4. Activate the Virtual Environment

**Windows (PowerShell)**
```bash
.venv\Scripts\activate
```

**macOS & Linux**
```bash
source .venv/bin/activate
```

### 5. Install Dependencies
```bash
uv sync --all-extras --dev
```

### 6. Fill in Necessary Environment Variables
```bash
SMTP_SERVER=smpt.gmail.com # keep this
SMTP_PORT=587 # keep this
SENDER_EMAIL= 
SENDER_PASSWORD=
SENDER_NAME=Tabung Finance
```

### 7. Run the application
```bash
cd src
flet run
```


## 📦 Project Structure

```
IF2150-2025-K01-G11-Tabung/
├── src/
│   ├── controllers/        # Use-case logic connecting views with models
│   ├── models/             # Data representation and SQLite database access
│   ├── views/              # GUI layer (Flet UI components)
│   └── utils/              # Helper utilities
├── doc/                    # Documentation and screenshots
├── img/                    # Visual assets (icons, images)
├── font/                   # Custom fonts
├── pyproject.toml          # Project dependencies
├── pyproject.toml          # Project dependencies
└── .env.example            # Example for .env file

```

## 📋 Implemented Modules

| Module Name | Contributor(s) | Description |
|------------|----------------|-------------|
| `auth_controller.py` | 13524037 | User authentication (login, registration, OTP verification) |
| `profile_controller.py` | 13524056 | User profile and financial account management |
| `transaction_controller.py` | 13524001, 13524044 | Transaction creation, retrieval, and management |
| `report_controller.py` | 13524056 | Financial reports and analytics generation |
| `alert_controller.py` | 13524056 | Budget alerts and notifications |
| `notification_controller.py` | 13524056 | Notification scheduling and delivery |
| `support_controller.py` | 13524037 | User support and feedback management |
| `user_controller.py` | 13524037 | User account operations |
| `database.py` | 13524037 | SQLite database initialization and schema |
| `auth_model.py` | 13524037 | Authentication data operations |
| `profile_model.py` | 13524056 | Profile and financial account data operations |
| `transaction_model.py` | 13524001, 13524044 | Transaction data operations |
| `goal_budget_model.py` | 13524027 | Budget and savings goal data operations |
| `alert_model.py` | 13524027 | Alert data operations |
| `notification_model.py` | 13524027 | Notification data operations |
| `support_model.py` | 13524037 | Support ticket data operations |
| `report_service.py` | 13524027 | Report data aggregation and analysis |
| `login_view.py` | 13524037 | Login page UI |
| `registration_view.py` | 13524037 | Registration page UI |
| `otp_verification_view.py` | 13524037 | OTP verification page UI |
| `forgot_password_view.py` | 13524037 | Password recovery page UI |
| `reset_password_view.py` | 13524037 | Password reset page UI |
| `dashboard_view.py` | 13524001, 13524044 | Main dashboard UI |
| `transactions_view.py` | 13524001, 13524044 | Transaction list and management UI |
| `reports_view.py` | 13524027 | Financial reports UI |
| `profile_view.py` | 13524056 | User profile settings UI |
| `support_view.py` | 13524037 | Support and feedback UI |
| `add_transaction_dialog.py` | 13524001, 13524044 | Transaction creation dialog |
| `add_item_dialog.py` | 13524027 | Budget/goal creation dialog |
| `email_service.py` | 13524027 | Email sending service |
| `password_hasher.py` | 13524027 | Password hashing utilities |
| `auth_utils.py` | 13524037 | Authentication helper functions |

## 🗄️ Database Schema

| Table Name | Attributes | Description |
|-----------|------------|-------------|
| `users` | user_id (PK), email, password_hash, name, is_verified, is_default, created_at, verified_at, updated_at, last_login_at | User account information |
| `otp_codes` | code (PK), email, purpose, issued_at, expires_at, attempts, consumed | OTP verification codes |
| `sessions` | session_id (PK), user_id (FK), issued_at, expired_at, revoked | User login sessions |
| `profiles` | user_id (PK, FK), monthly_budget, target_savings, created_at, updated_at | User financial profiles |
| `financial_accounts` | account_id (PK), user_id (FK), name, type, balance, account_number, is_default, created_at | User bank accounts and wallets |
| `transactions` | transaction_id (PK), user_id (FK), account_id (FK), category, type, amount, note, date, time, goal_id (FK), created_at | Financial transactions |
| `alerts` | alert_id (PK), user_id (FK), message, trigger_condition, triggered_at | Budget and financial alerts |
| `notifications` | notif_id (PK), user_id (FK), message, schedule, category, is_sent, created_at | Scheduled notifications |
| `category_budgets` | budget_id (PK), user_id (FK), category, limit_amount, image_path, created_at | Category-based budget limits |
| `saving_goals` | goal_id (PK), user_id (FK), name, target_amount, current_amount, image_path, created_at | Savings goals and progress |


## 👥 Authors
### K01-G11
| NIM      | Nama                            |
| -------- | ------------------------------- |
| 13524001 | Samuelson Dharmawan Tanuraharja |
| 13524027 | Aufa Rienaldifaza Ahmad         |
| 13524037 | Nicholas Wise Saragih Sumbayak  |
| 13524044 | Narendra Dharma W. M.           |
| 13524056 | Reinhard Alfonzo Hutabarat      |
