from __future__ import annotations

from typing import TYPE_CHECKING

from domain.user import User

if TYPE_CHECKING:
    pass


def get_current_active_user():
    """Get the current_active_user dependency, importing lazily to avoid circular imports."""
    from interfaces.http.app import fastapi_users

    return fastapi_users.current_user(active=True)


# For backwards compatibility, expose current_active_user as a callable that returns the dependency
def _get_current_active_user_dependency():
    """Returns the current_active_user dependency. Use Depends(current_active_user()) in routes."""
    return get_current_active_user()


# Alias for backwards compatibility
current_active_user = _get_current_active_user_dependency


def get_current_user() -> User | None:
    """Get the current user - alias for get_current_active_user for backwards compatibility."""
    return get_current_active_user()
