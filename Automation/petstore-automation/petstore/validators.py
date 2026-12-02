class ApiValidator:
    """Centralize Petstore API response and payload validation."""

    @staticmethod
    def check_status(response, expected_status, operation):
        assert response.status_code == expected_status, (
            "{} returned HTTP {}; expected HTTP {}".format(
                operation, response.status_code, expected_status
            )
        )

    @staticmethod
    def check_user(actual_user, expected_user):
        for field in ("id", "username", "firstName", "lastName", "email", "phone"):
            assert actual_user.get(field) == expected_user[field], (
                "User field {!r} did not match".format(field)
            )

    @classmethod
    def check_login(cls, response):
        cls.check_status(response, 200, "User login")
        message = response.json().get("message", "").lower()
        assert "logged in user session" in message, (
            "Login response did not confirm a user session: {!r}".format(message)
        )

    @staticmethod
    def check_user_status(response, expected_status):
        ApiValidator.check_status(response, 200, "User lookup")
        actual_status = response.json().get("userStatus")
        assert actual_status == expected_status, (
            "User status was {!r}; expected {!r}".format(
                actual_status, expected_status
            )
        )

    @staticmethod
    def check_order(actual_order, expected_order):
        order_id = actual_order.get("id")
        assert order_id is not None, "Created order has no ID"
        assert order_id > 0, "Created order ID must be positive"
        for field in ("petId", "quantity", "status", "complete"):
            assert actual_order.get(field) == expected_order[field], (
                "Order field {!r} did not match".format(field)
            )

    @staticmethod
    def check_order_lookup(response, expected_order):
        ApiValidator.check_status(response, 200, "Order lookup")
        actual_order = response.json()
        for field in ("id", "petId", "quantity", "status", "complete"):
            assert actual_order.get(field) == expected_order[field], (
                "Retrieved order field {!r} did not match".format(field)
            )

    @staticmethod
    def check_inventory(response, expected_api_key):
        ApiValidator.check_status(response, 200, "Inventory lookup")
        sent_api_key = response.request.headers.get("api_key")
        assert sent_api_key == expected_api_key, (
            "Inventory request did not send the configured api_key header"
        )
        assert isinstance(response.json(), dict), (
            "Inventory response must be a JSON object"
        )
