
---

# 🚀 FastAPI Project – Professional API v2

A modern, fast (high-performance) web framework for building APIs with **Python 3.12**, leveraging standard type hints and following best practices.

---

## 📋 Prerequisites

Ensure the following are installed on your system:

* **Python 3.12**

  ```bash
  python3.12 --version
  ```
- **pip** (Python package manager)
- **Git**
- **Docker** (optional, for containerized execution)

---

## Clone the Repository

```bash
git clone https://shivam.kosta@bitbucket.org/hyblockcapital/professional-api-v2.git
cd professional-api-v2
```

---

## Run the Project

### 🔹 Option 1: With Docker

```bash
docker build -t professional-api-v2:latest .
docker run --env-file .env -it -p 5000:5000 -v $(pwd):/app professional-api-v2:latest
```

### 🔹 Option 2: With Virtual Environment

1. **Create a Virtual Environment**

   ```bash
   python3.12 -m venv venv
   ```

2. **Activate the Environment**

   - On **Linux/macOS**:

     ```bash
     source venv/bin/activate
     ```
   - On **Windows**:

     ```cmd
     venv\Scripts\activate
     ```

3. **Install Project Dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Run the FastAPI Server**

   ```bash
   uvicorn src.app.main:app --reload --port 5000
   ```

---

## Run Unit Tests

> Ensure both `.env` and `.env.test` files exist in the root directory.

1. **Install Testing Dependencies**

   ```bash
   pip install -r requirements.test.txt
   ```

2. **Run All Tests**

   ```bash
   pytest src/test/ -v -p no:warnings
   ```

3. **Run Specific Test File**

   ```bash
   pytest src/test/{path_to_file}.py -v -p no:warnings
   ```

---

## Project Structure

```
├── src/                             # Source code directory
│   ├── app/                         # Main application directory
│   │   ├── api/                     # API-related modules
│   │   │   ├── v2/                  # Version 2 of the API
│   │   │   │   ├── endpoints/       # API endpoint definitions
│   │   │   │   │   ├── indicators/  # Indicator-specific endpoint logic
│   │   │   │   │   ├── tools/       # Tool-specific endpoint logic
│   │   │   │   ├── routers.py       # API route definitions for v2
│   │   ├── controllers/             # Business logic for handling requests
│   │   │   ├── indicators/          # Indicator-related controller logic
│   │   │   ├── tools/               # Tool-related controller logic
│   │   ├── core/                    # Core application utilities and configurations
│   │   │   ├── middleware/          # Custom middleware for request/response processing
│   │   │   ├── utilities/           # Reusable utility functions
│   │   ├── schemas/                 # Data validation schemas (using Pydantic)
│   │   │   ├── indicators/          # Schemas for indicator-related data
│   │   │   ├── tools/               # Schemas for tool-related data
│   │   ├── main.py                  # FastAPI app entry point
│   ├── test/                        # Unit and integration tests
├── requirements.txt                 # Core project dependencies
├── requirements.test.txt            # Dependencies for unit testing
├── .env                             # Environment variables for running the project
├── .env.test                        # Environment variables for unit tests
├── .pre-commit-config.yaml          # Configuration for pre-commit hooks
├── README.md                        # Project documentation (this file)
└── venv/                            # Virtual environment directory
```

---

## Pre-commit Hook Setup (Optional but Recommended)

Ensure code quality with automated checks before each commit:

```bash
pre-commit clean
pre-commit install
pre-commit run --all-files
```

Make sure `.pre-commit-config.yaml` is configured with hooks like `black`, `flake8`, etc.

---
