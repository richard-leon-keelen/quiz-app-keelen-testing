# FastAPI Quiz App

A modern, async quiz application built with FastAPI, PostgreSQL, SQLAlchemy 2.0, and background task email notifications.

## Features

- **Quiz Management**: Create and list quizzes with multiple questions and options
- **Quiz Attempts**: Users can start quiz attempts and submit answers
- **Instant Scoring**: Automatic scoring with percentage calculation and feedback
- **Async Email Notifications**: Background task for sending quiz results via email
- **User Tracking**: Track user attempts and view statistics
- **Repository Pattern**: Clean separation with service layer and repository pattern
- **Fully Async**: All database operations are async using asyncpg driver
- **Comprehensive Tests**: Full test coverage for scoring, feedback, and email features

## Tech Stack

- **Framework**: FastAPI 0.110
- **Python**: 3.12+
- **Database**: PostgreSQL with asyncpg driver
- **ORM**: SQLAlchemy 2.0 (async)
- **Validation**: Pydantic v2
- **Testing**: pytest + pytest-asyncio
- **Async Tasks**: FastAPI BackgroundTasks

## Project Structure

```
quiz_app/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── config.py            # Configuration settings
│   ├── database.py          # Database connection & session management
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── base.py
│   │   ├── quiz.py          # Quiz, Question, Option models
│   │   ├── user.py          # User model
│   │   └── attempt.py       # QuizAttempt, Answer, Notification models
│   ├── schemas/             # Pydantic schemas
│   │   ├── quiz.py
│   │   ├── user.py
│   │   └── attempt.py
│   ├── repositories/        # Data access layer
│   │   ├── quiz_repository.py
│   │   ├── user_repository.py
│   │   ├── attempt_repository.py
│   │   └── notification_repository.py
│   ├── services/            # Business logic layer
│   │   ├── quiz_service.py
│   │   ├── attempt_service.py
│   │   └── email_service.py
│   └── routers/             # API endpoints
│       ├── quiz.py
│       └── attempt.py
├── tests/                   # Test suite
│   ├── conftest.py
│   ├── test_scoring.py
│   ├── test_feedback.py
│   └── test_async_email.py
├── seed.py                  # Database seeding script
├── requirements.txt
├── .env                     # Environment variables (create from .env.example)
└── README.md
```

## Prerequisites

- Python 3.12 or higher
- PostgreSQL 12+ installed and running
- PowerShell (Windows) or bash (Linux/macOS)

## Setup Instructions

### 1. Clone and Setup Virtual Environment

```powershell
# Navigate to project directory
cd E:\Assignment\claude_quizAPP

# Create virtual environment
python -m venv .venv

# Activate virtual environment (PowerShell)
.venv\Scripts\Activate.ps1
```

### 2. Install Dependencies

```powershell
.venv\Scripts\pip.exe install -r requirements.txt
```

### 3. Configure Environment

Create a `.env` file (or edit the existing one) with your database connection:

```
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/quiz_app
```

Replace `username` and `password` with your PostgreSQL credentials.

### 4. Create PostgreSQL Database

```powershell
# Connect to PostgreSQL
psql -U postgres

# Create database
CREATE DATABASE quiz_app;
\q
```

### 5. Seed the Database

```powershell
.venv\Scripts\python.exe seed.py
```

This will create 2 sample quizzes with multiple questions.

### 6. Run the Application

```powershell
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

The API will be available at:
- **API**: http://localhost:8000
- **Interactive Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Quiz Endpoints (`/api/v1/quizzes`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/quizzes` | List all quizzes with summary info |
| GET | `/api/v1/quizzes/{quiz_id}` | Get quiz details with questions and options |
| POST | `/api/v1/quizzes` | Create a new quiz |

### Attempt Endpoints (`/api/v1/attempts`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/attempts/start?quiz_id={id}` | Start a new quiz attempt |
| POST | `/api/v1/attempts/{attempt_id}/submit` | Submit answers and get results |
| GET | `/api/v1/attempts/user/{user_id}` | Get all attempts for a user |
| GET | `/api/v1/attempts/{attempt_id}` | Get detailed results of an attempt |
| GET | `/api/v1/attempts/user/{user_id}/stats` | Get user statistics |

## API Examples

### 1. List Quizzes

```http
GET /api/v1/quizzes
```

Response:
```json
[
  {
    "id": "uuid",
    "title": "Python Basics",
    "description": "Test your knowledge",
    "question_count": 6,
    "total_points": 7,
    "is_active": true
  }
]
```

### 2. Get Quiz Details

```http
GET /api/v1/quizzes/{quiz_id}
```

Response:
```json
{
  "id": "uuid",
  "title": "Python Basics",
  "description": "Test your knowledge",
  "question_count": 6,
  "total_points": 7,
  "is_active": true,
  "questions": [
    {
      "id": "uuid",
      "text": "What is 2+2?",
      "points": 1,
      "options": [
        {"id": "uuid", "text": "3"},
        {"id": "uuid", "text": "4"},
        {"id": "uuid", "text": "5"}
      ]
    }
  ]
}
```

Note: The `is_correct` field is intentionally excluded from public API responses.

### 3. Start Quiz Attempt

```http
POST /api/v1/attempts/start?quiz_id={quiz_id}
Content-Type: application/json

{
  "user_name": "John Doe",
  "user_email": "john@example.com"
}
```

Response:
```json
{
  "id": "attempt-uuid",
  "user_id": "user-uuid",
  "quiz_id": "quiz-uuid",
  "started_at": "2025-03-18T10:30:00",
  "message": "Attempt started"
}
```

### 4. Submit Answers

```http
POST /api/v1/attempts/{attempt_id}/submit
Content-Type: application/json

[
  {
    "question_id": "question-uuid-1",
    "selected_option_ids": ["option-uuid-correct"]
  },
  {
    "question_id": "question-uuid-2",
    "selected_option_ids": ["option-uuid-wrong"]
  }
]
```

Response:
```json
{
  "id": "attempt-uuid",
  "user_id": "user-uuid",
  "quiz_id": "quiz-uuid",
  "started_at": "2025-03-18T10:30:00",
  "completed_at": "2025-03-18T10:35:00",
  "score": 1,
  "total_points": 3,
  "percentage": "33.3%",
  "feedback": "Keep practicing! You scored 33.3%. Review the material and try again.",
  "answers": [
    {
      "question_id": "question-uuid-1",
      "question_text": "What is 2+2?",
      "selected_option_ids": ["option-uuid-4"],
      "is_correct": true,
      "correct_options": ["option-uuid-4"],
      "options": [
        {"id": "uuid", "text": "3", "is_correct": false},
        {"id": "uuid", "text": "4", "is_correct": true},
        {"id": "uuid", "text": "5", "is_correct": false}
      ]
    }
  ]
}
```

### 5. Get User Stats

```http
GET /api/v1/attempts/user/{user_id}/stats
```

Response:
```json
{
  "user_id": "user-uuid",
  "total_attempts": 5,
  "average_score": 12.5,
  "average_percentage": "75.0%",
  "best_score": 15,
  "best_percentage": "100.0%"
}
```

## Database Schema

### Tables

#### `quizzes`
- `id` (UUID, PK)
- `title` (VARCHAR)
- `description` (TEXT)
- `is_active` (BOOLEAN)
- `created_at` (TIMESTAMP)

#### `questions`
- `id` (UUID, PK)
- `quiz_id` (UUID, FK to quizzes)
- `text` (TEXT)
- `points` (INTEGER)

#### `options`
- `id` (UUID, PK)
- `question_id` (UUID, FK to questions)
- `text` (TEXT)
- `is_correct` (BOOLEAN)

#### `users`
- `id` (UUID, PK)
- `name` (VARCHAR)
- `email` (VARCHAR, unique)
- `is_active` (BOOLEAN)
- `created_at` (TIMESTAMP)

#### `quiz_attempts`
- `id` (UUID, PK)
- `user_id` (UUID, FK to users)
- `quiz_id` (UUID, FK to quizzes)
- `started_at` (TIMESTAMP)
- `completed_at` (TIMESTAMP)
- `score` (INTEGER)
- `total_points` (INTEGER)
- `percentage` (VARCHAR)
- `feedback` (TEXT)

#### `answers`
- `id` (UUID, PK)
- `attempt_id` (UUID, FK to quiz_attempts)
- `question_id` (UUID, FK to questions)
- `selected_option_ids` (TEXT - comma-separated UUIDs)
- `is_correct` (BOOLEAN)

#### `notifications`
- `id` (UUID, PK)
- `attempt_id` (UUID, FK to quiz_attempts)
- `user_email` (VARCHAR)
- `user_name` (VARCHAR)
- `quiz_title` (VARCHAR)
- `status` (ENUM: pending, sent, failed)
- `sent_at` (TIMESTAMP)
- `error_message` (TEXT)

## Running Tests

```powershell
# Run all tests
.venv\Scripts\python.exe -m pytest -v

# Run specific test files
.venv\Scripts\python.exe -m pytest tests/test_scoring.py -v
.venv\Scripts\python.exe -m pytest tests/test_feedback.py -v
.venv\Scripts\python.exe -m pytest tests/test_async_email.py -v
```

## Design Decisions

1. **Repository Pattern**: All database access is abstracted behind repository classes, making it easy to swap implementations or add caching.

2. **Service Layer**: Business logic is separated from data access, making it testable and maintainable.

3. **Async Everything**: The entire stack is async from database to endpoints, ensuring high concurrency.

4. **Background Tasks**: Email notifications are sent asynchronously using FastAPI's BackgroundTasks, ensuring they don't block the response.

5. **UUID Primary Keys**: All tables use UUIDs for security and distributed system compatibility.

6. **Plain Text Storage**: No rich text formatting - keeps the application simple and portable.

7. **Explicit Type Hints**: Every function and method has complete type annotations.

8. **Specific Exception Handling**: No bare `except:` blocks - all exceptions are caught explicitly and logged.

## Notes

- **Email Notifications**: Currently implemented as a mock that logs to console. The infrastructure is in place to integrate with real email services (SMTP, SendGrid, etc.)
- **Authentication**: No authentication is implemented. In production, you'd add JWT or OAuth2.
- **Rich Text**: Questions and options store plain text only. Rich text support would require Markdown or HTML rendering.
- **Database Migrations**: Currently tables are created at startup. For production, consider using Alembic for migrations.
- **Multi-select**: The current implementation assumes single-correct answers. Multi-select can be added by allowing multiple correct options per question.

## License

This project is created for educational purposes.
