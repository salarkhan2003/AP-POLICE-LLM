"""Admin endpoints."""

from fastapi import APIRouter

router = APIRouter()


@router.get("/users")
async def list_users():
    """List all users.

    TODO: Implement user listing with admin authorization
    """
    return {
        "users": [],
        "total": 0,
    }


@router.get("/audit")
async def review_audit_logs():
    """Review audit logs.

    TODO: Implement audit log review with admin authorization
    """
    return {
        "logs": [],
        "total": 0,
        "page": 1,
        "limit": 50,
    }
