import allure
import pytest
from playwright.sync_api import expect

from tests.support.pages.library_page import LibraryPage

pytestmark = [allure.epic("Витрина /library"), allure.feature("Каталог")]


@allure.title("Витрина: поиск по названию книги, созданной через API - найдена только она")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.req("BS-1", "BS-4")
def test_search_finds_book_created_via_api(page, books):
    book = books.book()
    library = LibraryPage(page).open()

    library.search(book["title"])

    expect(library.cards).to_have_count(1)
    expect(library.card(book["title"])).to_contain_text(book["isbn"])


@allure.title("Витрина: книга с остатком 0 - нет в наличии, купить нельзя")
@pytest.mark.req("BS-5")
def test_out_of_stock_book_cannot_be_bought(page, books):
    book = books.book(stock=0)
    library = LibraryPage(page).open()

    library.search(book["title"])

    card = library.card(book["title"])
    expect(card.locator(".stock")).to_have_class("stock out")
    expect(library.buy_button(card)).to_be_disabled()


@allure.title("Витрина: поиск - в журнале запросов виден GET /books с текстом поиска")
@pytest.mark.req("BS-6")
def test_search_request_is_logged(page, books):
    book = books.book()
    library = LibraryPage(page).open()

    library.search(book["title"])

    expect(library.log_row("GET", "search=")).not_to_have_count(0)
