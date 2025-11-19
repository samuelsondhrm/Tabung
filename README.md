# Tabung - Personal Finance Tracker  
### IF2150 Software Engineering — Group 11

Tabung is a desktop personal finance application built using **Python 3.12** and **Flet**.  
This repository contains its overview, initial setup, project structure, and team workflow guidelines.

## 🚀 Project Overview

Tabung helps users manage their financial activities, including:

- User authentication (registration, login, OTP verification)  
- Financial profile setup  
- Adding and tracking transactions  
- Dashboard insights and financial reports  
- Alerts and notifications  

This project follows an MVC-inspired architecture based on the Software Design Document.

## 📦 Project Structure

- `src/main.py` – the main entry point of the application
- `src/app.py` – contains the Flet configuration and routing between pages
- `src/views/` – the GUI layer (login, dashboard, transactions, reports, profile)
- `src/controllers/` – use-case logic that connects the views with the models
- `src/models/` – data representation and SQLite database access
- `src/services/` – technical utilities such as OTP generation, email handling, and password hashing
- `doc/` – implementation documentation and UI screenshots for reporting
- `img/` – visual assets such as icons or images used by the application

## 🛠️ Development Environment Setup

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

### 6. Install Pre-Commit Hooks
```bash
uv run pre-commit install
```

### 6. Deactivate Virtual Environment
```bash
deactivate
```
