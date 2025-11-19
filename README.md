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
- `src/dto/` – data transfer objects used to pass structured data between layers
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
.venv\Scripts\Activate.ps1
```

**macOS & Linux**
```bash
source .venv/bin/activate
```

### 5. Install Dependencies
```bash
uv pip install -r requirements.txt
```

### 6. Run the Application
```bash
python src/main.py
```

### 7. Deactivate Virtual Environment
```bash
deactivate
```

## 📥 Adding New Dependencies

```bash
pip install <package-name>
pip freeze > requirements.txt
```

Commit only `requirements.txt`, not the `venv/` folder.

## 👥 Team Workflow Guidelines

- Always activate the virtual environment before development.
- Use clear, semantic commit messages:
  - `feat:` – adds a new feature or functionality to the project.
  - `fix:` – resolves a bug, error, or defect in the code.
  - `docs:` – updates documentation such as README, comments, or guides without changing application logic.
  - `style:` – applies formatting changes (spacing, indentation, code style) that do not affect behavior or logic.
  - `refactor:` – restructures or reorganizes code without adding new features or fixing bugs, usually to improve readability or maintainability.
  - `test:` – adds new test cases, updates existing ones, or fixes broken tests.
  - `chore:` – performs routine maintenance tasks such as updating dependencies, build scripts, configuration files, or cleanup.
- Keep project structure consistent with the DPPL.

## 👥 Authors
| NIM      | Nama                            |
| -------- | ------------------------------- |
| 13524001 | Samuelson Dharmawan Tanuraharja |
| 13524027 | Aufa Rienaldifaza Ahmad         |
| 13524037 | Nicholas Wise Saragih Sumbayak  |
| 13524044 | Narendra Dharma W. M.           |
| 13524056 | Reinhard Alfonzo Hutabarat      |
