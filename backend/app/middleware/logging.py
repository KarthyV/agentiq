"""
Middleware for automatic HTTP request/response logging
"""
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.logger import log_http
import time


class HTTPLoggingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to automatically log all HTTP requests and responses
    """
    
    async def dispatch(self, request: Request, call_next):
        # Start timer
        start_time = time.time()
        
        # Log incoming request
        log_http(f"{request.method} {request.url.path} - Client: {request.client.host}")
        
        # Process request
        try:
            response = await call_next(request)
            
            # Calculate duration
            duration = (time.time() - start_time) * 1000  # milliseconds
            
            # Log response
            log_http(
                f"{request.method} {request.url.path} - "
                f"Status: {response.status_code} | "
                f"Duration: {duration:.2f}ms"
            )
            
            return response
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            log_http(
                f"{request.method} {request.url.path} - "
                f"ERROR: {str(e)} | "
                f"Duration: {duration:.2f}ms"
            )
            raise
