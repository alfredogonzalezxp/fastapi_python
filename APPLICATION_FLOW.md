# FastAPI Application Flow

This document outlines the architectural flow of the application, detailing how requests are processed from entry to database interaction.

## High-Level Architecture

The application follows a **layered architecture** to separate concerns:
1.  **Presentation Layer (API)**: Handles HTTP requests, routing, and input validation.
2.  **Service Layer (Business Logic)**: Enforces business rules and coordinates operations.
3.  **Repository Layer (Data Access)**: Abstractions for database interactions.
4.  **Database Layer**: Persists data using SQLAlchemy.

## Request Lifecycle

### 1. Entry Point (`run.py` & `main.py`)
-   **`run.py`**: The script starts the `uvicorn` server, pointing to `app.main:app`.
-   **`app/main.py`**:
    -   Initializes the `FastAPI` application.
    -   Configures the database (creating tables if needed).
    -   Includes the main API router (`api_router`) with the prefix `/api`.

### 2. Routing (`app/api/v1/router.py`)
-   The main router aggregates sub-routers for different resources.
-   **Routes**:
    -   `/users` -> handled by `app/api/v1/endpoints/users.py`
    -   `/courses` -> handled by `app/api/v1/endpoints/courses.py`
    -   `/health` -> handled by `app/api/v1/endpoints/health.py`

### 3. Dependencies & Security (`app/api/deps.py`)
-   Endpoints often require dependencies injected by FastAPI.
-   **`get_db`**: Creates and closes a database session for each request.
-   **`get_current_user`**:
    -   Extracts the JWT token from the `Authorization` header.
    -   Decodes and validates the token.
    -   Retrieves the user from the database and ensures they exist.
    -   If invalid, raises `401 Unauthorized`.

### 4. Endpoints (Controllers)
-   Located in `app/api/v1/endpoints/`.
-   **Responsibility**:
    -   Define HTTP methods (GET, POST, PUT, DELETE).
    -   Validate request data using **Schemas** (`app/schemas/`).
    -   Call the appropriate **Service** to handle logic.
    -   Return the response (serialized by Pydantic schemas).

### 5. Service Layer
-   Located in `app/services/`.
-   **Responsibility**:
    -   Contains the core business logic (e.g., checking if a user email already exists before creation).
    -   Calls **Repositories** to perform data operations.
    -   Example: `user_service.create_user` checks for existing email, then calls `user_repo.create_user`.

### 6. Repository Layer
-   Located in `app/repositories/`.
-   **Responsibility**:
    -   Direct interaction with the database using SQLAlchemy.
    -   Performs CRUD operations (Create, Read, Update, Delete).
    -   Example: `user_repo.get_user_by_email` executes a `SELECT` query.

### 7. Database Models
-   Located in `app/models/`.
-   SQLAlchemy classes that map to database tables (e.g., `User`, `Course`).

---

## Example Flow: Create User

1.  **Request**: `POST /api/users/` with JSON body `{ "email": "test@test.com", "password": "123" }`.
2.  **Router**: `app/api/v1/router.py` directs it to `users.router`.
3.  **Endpoint**: `create_user` in `app/api/v1/endpoints/users.py` is triggered.
    -   `deps.get_db` injects a DB session.
    -   `UserCreate` schema validates the JSON body.
4.  **Service**: Calls `user_service.create_user`.
    -   Checks if "test@test.com" already exists.
    -   Hashes the password.
5.  **Repository**: Calls `user_repo.create_user`.
    -   Adds the new `User` object to the session.
    -   Commits the transaction to the database.
6.  **Response**: Returns the created user object, serialized by `UserResponse` schema.
