"""Page Object витрины /library. Локаторы - по id и классам из разметки витрины, без XPath."""
import re

import allure
from playwright.sync_api import Locator, Page, expect

from tests.support.config import BASE_URL


class LibraryPage:
    def __init__(self, page: Page):
        self.page = page
        self.search_input = page.locator("#f-search")
        self.search_button = page.locator("#search-btn")
        self.cards = page.locator("#grid .book")
        self.log_rows = page.locator("#dock .log-row")

    def open(self) -> "LibraryPage":
        with allure.step("Открыть витрину /library"):
            self.page.goto(f"{BASE_URL}/library")
            self.page.locator("#btn-ru").click()  # язык интерфейса - русский
            expect(self.page.locator("#grid")).not_to_contain_text("Загрузка")
        return self

    def search(self, text: str) -> None:
        with allure.step(f"Найти по названию \"{text}\""):
            self.search_input.fill(text)
            with self.page.expect_response(re.compile(r"/books\?")):
                self.search_button.click()

    def card(self, title: str) -> Locator:
        return self.cards.filter(has=self.page.locator(".book-title", has_text=title))

    def buy_button(self, card: Locator) -> Locator:
        return card.get_by_role("button", name=re.compile("🛒"))

    def log_row(self, method: str, url_part: str) -> Locator:
        return self.log_rows.filter(has=self.page.locator(".m", has_text=method)).filter(
            has=self.page.locator(".u", has_text=url_part))
