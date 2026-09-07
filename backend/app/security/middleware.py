"""Security middleware for backend."""

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class SecurityMiddleware(BaseHTTPMiddleware):
    """Security middleware for adding security headers.

    TODO: Implement security middleware:
    - Security headers
    - Rate limiting
    - Input validation
    - Prompt injection detection
    """

    async def dispatch(self, request: Request, call_next):
        """Process request through security middleware.

        Args:
            request: Incoming request.
            call_next: Next handler in chain.

        Returns:
            Response from next handler.
        """
        # Add security headers
        response = await call_next(request)

        # Security headers
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        return response
