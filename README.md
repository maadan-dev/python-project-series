# Python Project Series

[![Invoice API CI](https://github.com/maadan-dev/python-project-series/actions/workflows/ci.yml/badge.svg)](https://github.com/maadan-dev/python-project-series/actions/workflows/ci.yml)

Five Python projects built progressively during the Learn2Earn AI Engineering Fellowship. Each project introduces concepts from the previous one, moving from foundational programming to backend development and API design.

Each project has its own README covering setup instructions, implementation decisions, what I learned, and the problems I encountered.

Write-up and project timeline: [maadan.dev/fellowship](https://maadan.dev/fellowship)

## Projects

| # | Project | What it is | Core concepts |
|---|---------|------------|---------------|
| 01 | [Contact Book](01-contact-book) | CLI contact manager | Dictionaries, JSON persistence, validation, CRUD operations |
| 02 | [Study Planner](02-study-planner) | CLI conversational agent using Groq | LLM API integration, conversation history, JSON persistence, environment variables |
| 03 | [Invoice Generator](03-invoice-generator) | CLI invoice manager with PDF export | OOP, classes, object serialization, JSON storage, ReportLab |
| 04 | [Sudoku](04-sudoku-game) | Desktop Sudoku game built with Flet | Recursion, backtracking, solution counting, GUI, event handling |
| 05 | [Invoice API](05-invoice-api) | REST API for invoice management and PDF generation | FastAPI, Pydantic, SQLite, relational data, transactions, Docker, Pytest |

## Project 05: Invoice API

The fifth project moves the series into backend API development.

```mermaid
flowchart LR
    Client["HTTP Client / Swagger UI"] --> API["FastAPI Routes (main.py)"]
    API --> Val["Pydantic Models (models.py)"]
    Val --> DB["SQLite Transactions (PRAGMA foreign_keys = ON)"]
    DB --> PDF["ReportLab Generator (pdf_generator.py)"]
    PDF --> Client
```

Built with FastAPI, Pydantic and SQLite, it supports:

- Creating invoices with multiple line items.
- Retrieving invoices by ID.
- Generating and downloading invoice PDFs.
- Request validation with Pydantic.
- Persistent storage using SQLite and relational tables.
- Automated `pytest` `TestClient` suite (in CI) and a production `Dockerfile`.

The API is deployed on Render: [invoice-api.maadan.dev](https://invoice-api.maadan.dev).

See the [Invoice API documentation](05-invoice-api/README.md) for endpoints, setup instructions, Docker usage, and tests.

## Running a Project

Every project is self-contained. Open its directory and follow the instructions in its README. Each project uses its own virtual environment.

```bash
git clone https://github.com/maadan-dev/python-project-series.git
cd python-project-series/<project-folder>
```

## What I Learned

Across the projects, I encountered recurring engineering problems that went beyond syntax:

- **State ownership:** deciding which object or component should own and modify data.
- **Types:** understanding what values and objects are actually being passed between functions.
- **Execution flow:** knowing when functions execute, how callbacks behave, and how state changes propagate.

These lessons influenced how I approached subsequent projects, particularly type hints, separation of concerns and validation.

## What's Next

I've intentionally paused the series after Project 5 to consolidate my understanding rather than continue adding projects without sufficient depth.

The next stage will focus on strengthening my Python fundamentals, backend engineering and independent implementation.
