import logging
import os
import uuid

import pytest

from petstore.client import ApiClient
from petstore.services import StoreService, UserService
from petstore.validators import ApiValidator

LOGGER = logging.getLogger(__name__)
DEFAULT_BASE_URL = "https://petstore.swagger.io/v2"


def pytest_addoption(parser):
    parser.addoption(
        "--base-url",
        action="store",
        default=os.getenv("PETSTORE_BASE_URL", DEFAULT_BASE_URL),
        help="Petstore API base URL",
    )
    parser.addoption(
        "--api-key",
        action="store",
        default=os.getenv("PETSTORE_API_KEY", "special-key"),
        help="Swagger Petstore API key",
    )
    parser.addoption(
        "--api-timeout",
        action="store",
        type=float,
        default=float(os.getenv("PETSTORE_API_TIMEOUT", "15")),
        help="HTTP request timeout in seconds",
    )
def pytest_configure(config):
    config.addinivalue_line("markers", "api: Petstore API tests")
    config.addinivalue_line("markers", "smoke: core user and order workflows")
    config.addinivalue_line(
        "markers", "authorization: tests that exercise API-key authorization"
    )


def pytest_sessionstart(session):
    LOGGER.info("Starting Petstore API test session")


def pytest_sessionfinish(session, exitstatus):
    LOGGER.info("Petstore API test session finished with exit code %s", exitstatus)


def pytest_html_report_title(report):
    report.title = "Swagger Petstore API Automation Report"


def pytest_html_results_summary(prefix, summary, postfix):
    prefix.extend(["<p>API: https://petstore.swagger.io/v2</p>"])


@pytest.fixture(scope="session")
def api_client(request):
    client = ApiClient(
        request.config.getoption("--base-url"),
        request.config.getoption("--api-key"),
        request.config.getoption("--api-timeout"),
    )
    yield client
    client.close()


@pytest.fixture(scope="session")
def api_key(request):
    return request.config.getoption("--api-key")


@pytest.fixture(scope="session")
def user_service(api_client):
    return UserService(api_client)


@pytest.fixture(scope="session")
def store_service(api_client):
    return StoreService(api_client)


@pytest.fixture(params=("cat", "dog"), ids=("cat-user", "dog-user"))
def user_payload(request):
    animal = request.param
    unique = uuid.uuid4().hex[:10]
    return {
        "id": int(unique[:8], 16),
        "username": "petstore_" + animal + "_" + unique,
        "firstName": animal.title(),
        "lastName": "Tester",
        "email": animal + "." + unique + "@example.test",
        "password": "PetstoreTest-" + unique,
        "phone": "5550100",
        "userStatus": 1,
    }


@pytest.fixture
def created_user(user_service, user_payload):
    response = user_service.create(user_payload)
    ApiValidator.check_status(response, 200, "User creation")
    yield user_payload
    cleanup_response = user_service.delete(user_payload["username"])
    if cleanup_response.status_code not in (200, 404):
        LOGGER.warning(
            "User cleanup returned HTTP %s for username %s",
            cleanup_response.status_code,
            user_payload["username"],
        )


@pytest.fixture(
    params=(
        {"quantity": 1, "status": "placed", "complete": False},
        {"quantity": 2, "status": "approved", "complete": True},
    ),
    ids=("single-item-order", "two-item-order"),
)
def order_payload(request):
    order = request.param.copy()
    order.update(
        {
            "petId": 1,
            "shipDate": "2026-01-15T12:00:00.000Z",
        }
    )
    return order


@pytest.fixture
def created_order(store_service, order_payload):
    response = store_service.create_order(order_payload)
    ApiValidator.check_status(response, 200, "Order creation")
    order = response.json()
    ApiValidator.check_order(order, order_payload)
    yield order
    cleanup_response = store_service.delete_order(order["id"])
    if cleanup_response.status_code not in (200, 404):
        LOGGER.warning(
            "Order cleanup returned HTTP %s for order ID %s",
            cleanup_response.status_code,
            order["id"],
        )
