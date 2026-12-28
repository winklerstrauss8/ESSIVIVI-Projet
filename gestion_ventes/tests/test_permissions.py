import pytest
from fastapi import HTTPException

from app.dependencies.auth import require_roles
from app.models.user import UserRole


class FakeUser:
    def __init__(self, role: UserRole):
        self.role = role


def test_gestionnaire_is_authorized():
    dependency = require_roles(
        UserRole.GESTIONNAIRE,
    )

    user = FakeUser(
        UserRole.GESTIONNAIRE,
    )

    result = dependency(user)

    assert result is user


def test_client_is_rejected_for_gestionnaire_route():
    dependency = require_roles(
        UserRole.GESTIONNAIRE,
    )

    user = FakeUser(
        UserRole.CLIENT,
    )

    with pytest.raises(HTTPException) as error:
        dependency(user)

    assert error.value.status_code == 403


def test_agent_is_rejected_for_gestionnaire_route():
    dependency = require_roles(
        UserRole.GESTIONNAIRE,
    )

    user = FakeUser(
        UserRole.AGENT,
    )

    with pytest.raises(HTTPException) as error:
        dependency(user)

    assert error.value.status_code == 403