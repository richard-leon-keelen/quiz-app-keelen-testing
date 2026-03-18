# FastAPI Quiz App - Project Memory

## Stack Decisions
- **OS**: Windows with PowerShell
- **Language**: Python 3.12
- **Virtual Environment**: `.venv` at project root
- **Framework**: FastAPI with Pydantic v2
- **Database**: PostgreSQL with SQLAlchemy 2.0 async and asyncpg driver
- **Async notifications**: FastAPI BackgroundTasks (no Redis, ARQ, or Celery)
- **No Docker**
- **Testing**: pytest with pytest-asyncio

## Architecture
- **Pattern**: Repository pattern with service layer
- **Dependency Injection**: FastAPI Depends
- **Structure**: Clean separation between routes, services, repositories, and schemas

## Database Configuration
- **Database Name**: quiz_app
- **Host**: localhost
- **Port**: 5432
- **Connection**: Async SQLAlchemy with asyncpg driver
- **Primary Keys**: All tables use UUID

## Configuration Rules
- **Config Loading**: Read `DATABASE_URL` directly from environment
- **No env_prefix**: Use straightforward environment variable reading
- **Pydantic Config**: `extra="ignore"`
- **Environment File**: `.env` with `DATABASE_URL` (see `.env.example`)

## Python Environment
- **Always use**: `.venv/Scripts/python.exe`
- **Never use**: System Python
- **PowerShell commands**: Use PowerShell syntax, not bash or Linux paths

## Router Rules
- Prefix defined in router files
- `main.py` uses only `prefix="/api/v1"`
- All routers are mounted under this prefix

## Import Rule
Before writing any import, read the source file and list existing class names - never invent names.

## `__init__.py` Rule
- `schemas/__init__.py`, `repositories/__init__.py`, `services/__init__.py` contain only a docstring
- Never import anything in these `__init__.py` files

## Windows/PowerShell Rules
- Always use PowerShell syntax for commands
- Never use bash or Linux paths
- Use Windows-style paths only when necessary (prefer forward slashes in Python)
- venv activation: `.venv/Scripts/Activate.ps1`
- Python executable: `.venv/Scripts/python.exe`

## Build Commands
```powershell
# Create virtual environment
python -m venv .venv

# Activate virtual environment
.venv\Scripts\Activate.ps1

# Install dependencies
.venv\Scripts\pip.exe install -r requirements.txt

# Run development server
.venv\Scripts\python.exe -m uvicorn main:app --reload

# Run tests
.venv\Scripts\python.exe -m pytest
```

## Database URL Format
```
postgresql+asyncpg://username:password@localhost:5432/quiz_app
```

## Project Structure (Expected)
```
quiz_app/
├── .venv/
├── app/
│   ├── __init__.py (only docstring)
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── routers/
│   │   ├── __init__.py (only docstring)
│   │   └── quiz.py
│   ├── schemas/
│   │   ├── __init__.py (only docstring)
│   │   └── quiz.py
│   ├── repositories/
│   │   ├── __init__.py (only docstring)
│   │   └── quiz.py
│   └── services/
│       ├── __init__.py (only docstring)
│       └── quiz.py
├── .env
├── .env.example
├── requirements.txt
├── Claude.md (this file)
└── README.md
```


## Code Quality Standards
- All functions must have type hints
- Never use bare except - always catch specific exceptions
- Log errors before handling them
- Return plain dicts from services - not Pandatic model instances
- Never expose is_correct filed in any public API response
- UUID conversion: always use UUID(str(raw_id))