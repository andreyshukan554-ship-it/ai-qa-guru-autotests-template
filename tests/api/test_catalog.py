from decimal import Decimal

import allure
import pytest

from tests.support.asserts import assert_status, assert_validation_error

pytestmark = [allure.epic("BookShelf API"), allure.feature("Каталог")]


@allure.title("Каталог: limit за границей 1..100 - ошибка 422 по полю limit")
@pytest.mark.req("BS-8")
@pytest.mark.parametrize("limit", [0, 101])
def test_limit_outside_range_rejected(api, limit):
    response = api.list_books(limit=limit)

    assert_validation_error(response, "limit")


@allure.title("Каталог: цена ровно на границах фильтра - книги в выдаче")
@pytest.mark.req("BS-9")
def test_price_filter_bounds_inclusive(api, books):
    token = books.payload()["title"]
    for price in (100, 200, 300):
        books.book(title=f"{token} {price}", price=price)

    response = api.list_books(search=token, min_price=100, max_price=200, limit=100)

    assert_status(response, 200)
    prices = sorted(Decimal(str(item["price"])) for item in response.json()["items"])
    assert prices == [Decimal("100"), Decimal("200")]
