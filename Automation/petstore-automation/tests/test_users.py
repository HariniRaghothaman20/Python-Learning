import logging

import pytest

from petstore.validators import ApiValidator

LOGGER = logging.getLogger(__name__)


@pytest.mark.api
@pytest.mark.smoke
class TestUserOperations:
    def test_create_user_and_validate_user(self, user_service, created_user):
        lookup = user_service.get(created_user["username"])
        ApiValidator.check_status(lookup, 200, "User lookup")
        ApiValidator.check_user(lookup.json(), created_user)
        LOGGER.info("Created and validated Petstore user %s", created_user["username"])

    def test_create_login_and_logout(self, user_service, created_user):
        login = user_service.login(
            created_user["username"],
            created_user["password"],
        )

        ApiValidator.check_login(login)

        logout = user_service.logout()
        ApiValidator.check_status(logout, 200, "User logout")
        LOGGER.info("Validated login and logout for %s", created_user["username"])

    @pytest.mark.parametrize(
        "updated_status",
        (2, 3),
        ids=("suspended-user", "verified-user"),
    )
    def test_update_user_and_validate(
        self, user_service, created_user, updated_status
    ):
        updated_user = created_user.copy()
        updated_user["userStatus"] = updated_status
        update = user_service.update(created_user["username"], updated_user)

        ApiValidator.check_status(update, 200, "User update")
        lookup = user_service.get(created_user["username"])
        ApiValidator.check_user_status(lookup, updated_status)
        LOGGER.info("Updated user status to %s", updated_status)
