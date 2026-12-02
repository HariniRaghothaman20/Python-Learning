import logging

import requests

LOGGER = logging.getLogger(__name__)


class ApiClient:
    """Owns the reusable HTTP session and captures sanitized request diagnostics."""

    def __init__(self, base_url, api_key, timeout):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/json",
                "Content-Type": "application/json",
                "api_key": api_key,
            }
        )

    def request(self, method, path, **kwargs):
        url = self.base_url + "/" + path.lstrip("/")
        body = kwargs.get("json")
        if isinstance(body, dict):
            logged_body = {
                key: ("<redacted>" if key.lower() == "password" else value)
                for key, value in body.items()
            }
        else:
            logged_body = body
        LOGGER.info("Request %s %s", method.upper(), url)
        if logged_body is not None:
            LOGGER.debug("Request body: %s", logged_body)

        try:
            response = self.session.request(
                method=method,
                url=url,
                timeout=self.timeout,
                **kwargs
            )
        except requests.RequestException:
            LOGGER.exception("Request failed: %s %s", method.upper(), url)
            raise

        LOGGER.info("Response %s %s: HTTP %s", method.upper(), url, response.status_code)
        LOGGER.debug("Response body: %s", self._safe_response_body(response))
        return response

    @staticmethod
    def _safe_response_body(response):
        try:
            payload = response.json()
        except ValueError:
            return response.text[:2000]
        if isinstance(payload, dict) and "password" in payload:
            payload = payload.copy()
            payload["password"] = "<redacted>"
        return payload

    def close(self):
        self.session.close()
        LOGGER.info("Closed Petstore API session")
