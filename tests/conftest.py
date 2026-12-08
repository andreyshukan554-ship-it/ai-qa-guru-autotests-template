"""Общие фикстуры: клиент API, фабрика данных с уборкой, теги BR в Allure, скриншот при падении UI."""
import allure
import pytest

from tests.support.api_client import BookShelfApi
from tests.support.factories import BookFactory


@pytest.fixture(scope="session")
def api():
    client = BookShelfApi()
    yield client
    client.close()


@pytest.fixture
def books(api):
    factory = BookFactory(api)
    yield factory
    factory.cleanup()


@pytest.fixture(autouse=True)
def requirement_tags(request):
    """Номера правил из маркера req попадают в Allure как теги."""
    marker = request.node.get_closest_marker("req")
    if marker:
        allure.dynamic.tag(*marker.args)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    page = item.funcargs.get("page") if hasattr(item, "funcargs") else None
    if report.when == "call" and report.failed and page is not None:
        allure.attach(page.screenshot(full_page=True), "Скриншот при падении",
                      allure.attachment_type.PNG)
