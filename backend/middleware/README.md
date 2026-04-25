# Error Handler Middleware

## Overview

The error handler middleware provides global exception handling for the FastAPI application. It catches all exceptions, logs them with context, and returns appropriate HTTP responses.

## Features

- **SQLAlchemyError Handling**: Returns 503 Service Unavailable with "Database error occurred"
- **HTTPException Handling**: Returns the appropriate status code and detail from the exception
- **Generic Exception Handling**: Returns 500 Internal Server Error with "Internal server error"
- **Contextual Logging**: Logs all errors with request_id, patient_id, visit_id, path, method, and exception details

## Usage

To integrate the middleware into your FastAPI application, add it to your main application file:

```python
from fastapi import FastAPI
from fastapi.middleware.base import BaseHTTPMiddleware
from middleware import error_handler_middleware

app = FastAPI()

# Add the error handler middleware
app.middleware("http")(error_handler_middleware)

# Or using BaseHTTPMiddleware wrapper
# app.add_middleware(BaseHTTPMiddleware, dispatch=error_handler_middleware)
```

## Error Response Format

All errors return a JSON response with the following format:

```json
{
  "detail": "Error message"
}
```

## Status Codes

- **503 Service Unavailable**: Database errors (SQLAlchemyError)
- **4xx/5xx**: HTTP exceptions (status code from HTTPException)
- **500 Internal Server Error**: Generic exceptions

## Logging

The middleware logs errors with the following context:
- `request_id`: From X-Request-ID header
- `patient_id`: From path parameters or query parameters
- `visit_id`: From path parameters or query parameters
- `path`: Request URL path
- `method`: HTTP method
- `status_code`: HTTP status code (for HTTPException)
- `exception_type`: Exception class name (for generic exceptions)

## Testing

Run the test suite:

```bash
pytest tests/test_error_handler.py -v
```

All 14 tests should pass, covering:
- Successful request pass-through
- SQLAlchemy error handling
- HTTP exception handling
- Generic exception handling
- Context extraction and logging
