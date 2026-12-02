# Swagger Petstore API Automation

A pytest API framework for the public Swagger Petstore v2
service (`https://petstore.swagger.io/v2`). It covers user creation, lookup,
login/logout and update, plus order creation, lookup and cleanup. Class-based
test suites use service objects and a shared `requests.Session`.

The project applies encapsulation through the API client, inheritance through
the common resource service, and dependency injection through pytest fixtures.
Session-scoped fixtures share the configured HTTP client and service objects;
parameterized fixtures provide multiple user and order cases.
Response and payload checks are centralized in `petstore/validators.py`, keeping
assertions out of test methods and fixture setup.

## Setup and run

From this directory, install dependencies and run the test suite:

```powershell
python -m pip install -r requirements.txt
python -m pytest
```

The suite creates `report.html` and `pytest.log`.

## Select test cases

Run all tests or select by marker:

```powershell
python -m pytest
python -m pytest -m api
python -m pytest -m smoke
python -m pytest -m authorization
```

The GitHub Actions workflow runs all tests for pushes and pull requests that
change this project. To choose a subset, open **Actions > Petstore API tests >
Run workflow** and select `all`, `api`, `smoke`, or `authorization`. The HTML
report and log are uploaded as run artifacts.

## Options

```powershell
python -m pytest --base-url https://petstore.swagger.io/v2 --api-key special-key
python -m pytest --api-timeout 30
```

Options can also be supplied through `PETSTORE_BASE_URL`, `PETSTORE_API_KEY`,
and `PETSTORE_API_TIMEOUT`.

The Petstore specification does not require credentials for user or order
operations. The inventory test verifies that the configured key is sent in the
documented `api_key` request header. The public Petstore endpoint currently
returns HTTP 200 even when the key is missing or invalid, so it cannot be used
to verify server-side key enforcement. The default `special-key` is the public
sample key documented by Swagger Petstore, not a private secret.
