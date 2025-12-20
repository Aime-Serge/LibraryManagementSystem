# Library Management System

This document provides an overview of the Library Management System backend, including its structure, API, and potential areas for improvement.

## Project Structure

The project is a Django application with three main apps:

-   `users`: Manages user accounts, including roles (student, teacher, librarian, admin).
-   `books`: Manages the library's book inventory.
-   `loans`: Manages the borrowing and returning of books.

## Data Models

-   **User**: Extends the default Django `User` model with a `role`, `date_of_membership`, and `is_active` status.
-   **Book**: A standard model with `title`, `author`, `isbn`, `published_date`, and `copies_available`.
-   **Loan**: Connects `User` and `Book` models, tracking `borrowed_at`, `due_date`, `returned_at`, and the loan `status`.

## API

The project uses Django Rest Framework to expose a RESTful API for managing users, books, and loans.

### API Endpoints

-   `POST /api/auth/token/`: Obtain authentication token.
-   `GET, POST /api/users/`: List or create users.
-   `GET, PUT, DELETE /api/users/<int:pk>/`: Retrieve, update, or delete a user.
-   `GET, POST /api/books/`: List or create books.
-   `GET, PUT, DELETE /api/books/<int:pk>/`: Retrieve, update, or delete a book.
-   `GET /api/loans/`: List a user's loans.
-   `POST /api/loans/borrow/`: Borrow a book.
-   `POST /api/loans/<int:pk>/return/`: Return a book.

## Business Logic

-   **Borrowing**: When a book is borrowed, the number of available copies is decremented, and a `due_date` is set for 14 days in the future.
-   **Returning**: When a book is returned, the number of available copies is incremented.

## Potential Areas for Improvement

-   **Permissions**: Implement a more granular, role-based permission system.
-   **Error Handling**: Provide more specific and helpful error messages.
-   **Testing**: Add unit and integration tests to ensure code quality.
-   **Overdue Loans**: Implement a system to handle overdue loans.
-   **API Documentation**: Generate API documentation for easier consumption.
-   **User Roles**: Enhance business logic to account for different user roles (e.g., borrowing limits for students).
-   **Concurrency**: Address the race condition in the book borrowing process to prevent over-borrowing.
