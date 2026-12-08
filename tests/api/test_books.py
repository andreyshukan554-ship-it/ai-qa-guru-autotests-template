from decimal import Decimal

import allure
import pytest

from tests.support.asserts import assert_status, assert_validation_error

pytestmark = [allure.epic("BookShelf API"), allure.feature("Книги")]


@allure.title("Книга: создание с обязательными полями - сохраняется и читается по id")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.req("BS-1")
def test_created_book_is_readable_by_id(api, books):
    body = books.payload(price=499.9, stock=3)

    created = api.create_book(body)
    assert_status(created, 201)
    books.track(created.json()["id"])

    fetched = api.get_book(created.json()["id"])
    assert_status(fetched, 200)
    book = fetched.json()
    assert (book["title"], book["isbn"], book["stock"]) == (body["title"], body["isbn"], 3)
    assert Decimal(book["price"]) == Decimal("499.9")


@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_unknown_book_returns_404(api):
    response = api.get_book(999_999_999)

    assert_status(response, 404)


@allure.title("Книга: ISBN из 3 цифр - ошибка 422 по полю isbn")
@pytest.mark.req("BS-3")
def test_short_isbn_rejected(api, books):
    response = api.create_book(books.payload(isbn="123"))

    assert_validation_error(response, "isbn")
