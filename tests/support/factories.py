"""Тестовые данные: уникальные, с понятным префиксом, удаляются после теста.

Сервис общий для всех, кто его тестирует, поэтому тест не полагается на чужие
данные и не оставляет своих.
"""
import random
import uuid

import allure

from tests.support.config import DATA_PREFIX


def unique_isbn() -> str:
    return "979" + "".join(random.choices("0123456789", k=10))


class BookFactory:
    def __init__(self, api):
        self.api = api
        self.created: list[int] = []

    def payload(self, **overrides) -> dict:
        body = {"title": f"{DATA_PREFIX} {uuid.uuid4().hex[:10]}", "isbn": unique_isbn(),
                "price": 499.0, "stock": 5}
        body.update(overrides)
        return body

    def book(self, **overrides) -> dict:
        """Создать книгу как предусловие теста."""
        response = self.api.create_book(self.payload(**overrides))
        assert response.status_code == 201, f"Предусловие не выполнено: {response.text}"
        book = response.json()
        self.created.append(book["id"])
        return book

    def track(self, book_id: int) -> None:
        """Книгу создал сам тест - удалить ее после теста."""
        self.created.append(book_id)

    def cleanup(self) -> None:
        if not self.created:
            return
        with allure.step("Удалить тестовые данные"):
            for book_id in self.created:
                self.api.delete_book(book_id)
