import logging

import pytest

from petstore.validators import ApiValidator

LOGGER = logging.getLogger(__name__)


@pytest.mark.api
class TestOrderOperations:
    @pytest.mark.smoke
    def test_create_order_and_validate_order(
        self, store_service, created_order, order_payload
    ):
        LOGGER.info("Created Petstore order %s", created_order["id"])

        lookup = store_service.get_order(created_order["id"])
        ApiValidator.check_order_lookup(lookup, created_order)

    # def test_created_order_fixture_can_be_retrieved(self, store_service, created_order):
    #     lookup = store_service.get_order(created_order["id"])

    #     ApiValidator.check_order_lookup(lookup, created_order)

    @pytest.mark.authorization
    def test_api_key_header_with_inventory_request(
        self, store_service, api_key
    ):
        response = store_service.inventory()

        ApiValidator.check_inventory(response, api_key)
        LOGGER.info("Validated api_key header on inventory request")
