"""Authorization service."""

from enum import Enum
from typing import Optional


class UserRole(str, Enum):
    """User roles in the system."""

    CONSTABLE = "constable"
    SI = "si"
    INSPECTOR = "inspector"
    SP_DSP = "sp_dsp"
    ADMIN = "admin"


# Role hierarchy (higher index = more permissions)
ROLE_HIERARCHY = {
    UserRole.CONSTABLE: 0,
    UserRole.SI: 1,
    UserRole.INSPECTOR: 2,
    UserRole.SP_DSP: 3,
    UserRole.ADMIN: 4,
}

# Feature permissions by role
FEATURE_PERMISSIONS = {
    "knowledge_search": [UserRole.CONSTABLE, UserRole.SI, UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "sop_search": [UserRole.CONSTABLE, UserRole.SI, UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "legal_references": [UserRole.CONSTABLE, UserRole.SI, UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "fir_drafting": [UserRole.CONSTABLE, UserRole.SI, UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "report_drafting": [UserRole.SI, UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "investigation_support": [UserRole.INSPECTOR, UserRole.SP_DSP, UserRole.ADMIN],
    "admin_features": [UserRole.ADMIN],
    "audit_review": [UserRole.SP_DSP, UserRole.ADMIN],
    "user_management": [UserRole.ADMIN],
}


class AuthService:
    """Service for authorization checks.

    TODO: Implement authorization service:
    - Role-based access control
    - Feature permissions
    - Data classification filtering
    """

    def __init__(self):
        self.role_hierarchy = ROLE_HIERARCHY
        self.feature_permissions = FEATURE_PERMISSIONS

    def check_feature_access(
        self,
        user_role: str,
        feature: str,
    ) -> bool:
        """Check if user has access to a feature.

        Args:
            user_role: User's role.
            feature: Feature to check.

        Returns:
            True if access is allowed.
        """
        try:
            role = UserRole(user_role)
        except ValueError:
            return False

        allowed_roles = self.feature_permissions.get(feature, [])
        return role in allowed_roles

    def get_max_classification(self, user_role: str) -> str:
        """Get maximum data classification a user can access.

        Args:
            user_role: User's role.

        Returns:
            Maximum classification level.
        """
        classification_map = {
            UserRole.CONSTABLE: "public",
            UserRole.SI: "internal",
            UserRole.INSPECTOR: "internal",
            UserRole.SP_DSP: "sensitive",
            UserRole.ADMIN: "sensitive",
        }

        try:
            role = UserRole(user_role)
            return classification_map.get(role, "public")
        except ValueError:
            return "public"
