"""Global error handler middleware for the application."""
import logging
from typing import Union
from fastapi import Request, status
from fastapi.responses import JSONResponse
from fastapi.exceptions import HTTPException
from sqlalchemy.exc import SQLAlchemyError

# Configure logger
logger = logging.getLogger(__name__)


async def error_handler_middleware(request: Request, call_next):
    """
    Global error handler middleware that catches and processes all exceptions.
    
    Handles:
    - SQLAlchemyError: Database errors (503 Service Unavailable)
    - HTTPException: HTTP errors with appropriate status codes
    - Generic exceptions: Internal server errors (500)
    
    Logs all errors with context including request_id, patient_id, visit_id where available.
    
    Args:
        request: FastAPI request object
        call_next: Next middleware or route handler
        
    Returns:
        JSONResponse with appropriate error status and message
    """
    try:
        response = await call_next(request)
        return response
    except SQLAlchemyError as exc:
        # Extract context from request
        context = _extract_error_context(request)
        
        # Log database error with context
        logger.error(
            f"Database error occurred: {str(exc)}",
            extra={
                "request_id": context.get("request_id"),
                "patient_id": context.get("patient_id"),
                "visit_id": context.get("visit_id"),
                "path": request.url.path,
                "method": request.method
            }
        )
        
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"detail": "Database error occurred"}
        )
    except HTTPException as exc:
        # Extract context from request
        context = _extract_error_context(request)
        
        # Log HTTP exception with context
        logger.warning(
            f"HTTP exception: {exc.status_code} - {exc.detail}",
            extra={
                "request_id": context.get("request_id"),
                "patient_id": context.get("patient_id"),
                "visit_id": context.get("visit_id"),
                "path": request.url.path,
                "method": request.method,
                "status_code": exc.status_code
            }
        )
        
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )
    except Exception as exc:
        # Extract context from request
        context = _extract_error_context(request)
        
        # Log generic exception with context
        logger.error(
            f"Internal server error: {str(exc)}",
            extra={
                "request_id": context.get("request_id"),
                "patient_id": context.get("patient_id"),
                "visit_id": context.get("visit_id"),
                "path": request.url.path,
                "method": request.method,
                "exception_type": type(exc).__name__
            },
            exc_info=True
        )
        
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"detail": "Internal server error"}
        )


def _extract_error_context(request: Request) -> dict:
    """
    Extract error context from request including request_id, patient_id, visit_id.
    
    Args:
        request: FastAPI request object
        
    Returns:
        Dictionary with context information
    """
    context = {}
    
    # Extract request_id from headers if available
    context["request_id"] = request.headers.get("X-Request-ID")
    
    # Extract patient_id from path parameters if available
    if "patient_id" in request.path_params:
        context["patient_id"] = request.path_params.get("patient_id")
    
    # Extract visit_id from path parameters if available
    if "visit_id" in request.path_params:
        context["visit_id"] = request.path_params.get("visit_id")
    
    # Try to extract from query parameters as fallback
    if not context.get("patient_id"):
        context["patient_id"] = request.query_params.get("patient_id")
    
    if not context.get("visit_id"):
        context["visit_id"] = request.query_params.get("visit_id")
    
    return context
