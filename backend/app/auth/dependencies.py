"""Authentication dependencies for FastAPI."""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.auth.jwt import JWTManager, TokenData
from app.core.config import settings

security = HTTPBearer()
jwt_manager = JWTManager(settings.JWT_SECRET_KEY, settings.JWT_ALGORITHM)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> TokenData:
    """Get current authenticated user.

    Args:
        credentials: HTTP authorization credentials.

    Returns:
        TokenData for authenticated user.

    Raises:
        HTTPException: If authentication fails.
    """
    token = credentials.credentials
    token_data = jwt_manager.verify_token(token)

    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return token_data


def require_role(allowed_roles: list[str]):
    """Dependency that requires specific role.

    Args:
        allowed_roles: List of allowed roles.

    Returns:
        Dependency function.
    """

    async def role_checker(
        current_user: TokenData = Depends(get_current_user),
    ) -> TokenData:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return current_user

    return role_checker
