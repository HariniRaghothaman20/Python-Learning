import logging
from urllib.parse import quote

LOGGER = logging.getLogger(__name__)


class ResourceService:
    """Base service centralizing the shared HTTP client dependency."""

    def __init__(self, client):
        self.client = client

    def _request(self, method, path, **kwargs):
        LOGGER.debug("%s service operation: %s %s", self.__class__.__name__, method, path)
        return self.client.request(method, path, **kwargs)


class UserService(ResourceService):
    def create(self, user):
        return self._request("POST", "/user", json=user)

    def get(self, username):
        return self._request("GET", "/user/" + quote(username, safe=""))

    def update(self, username, user):
        return self._request("PUT", "/user/" + quote(username, safe=""), json=user)

    def delete(self, username):
        return self._request("DELETE", "/user/" + quote(username, safe=""))

    def login(self, username, password):
        return self._request(
            "GET",
            "/user/login",
            params={"username": username, "password": password},
        )

    def logout(self):
        return self._request("GET", "/user/logout")


class StoreService(ResourceService):
    def create_order(self, order):
        return self._request("POST", "/store/order", json=order)

    def get_order(self, order_id):
        return self._request("GET", "/store/order/" + str(order_id))

    def delete_order(self, order_id):
        return self._request("DELETE", "/store/order/" + str(order_id))

    def inventory(self):
        return self._request("GET", "/store/inventory")
