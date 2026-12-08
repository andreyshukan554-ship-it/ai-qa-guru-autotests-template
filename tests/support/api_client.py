"""Клиент BookShelf API. Каждый вызов - шаг Allure с запросом и ответом во вложениях."""
import json

import allure
import httpx

from tests.support.config import BASE_URL, TIMEOUT_S


class BookShelfApi:
    def __init__(self, base_url: str = BASE_URL):
        self.http = httpx.Client(base_url=base_url, timeout=TIMEOUT_S)

    def close(self) -> None:
        self.http.close()

    def _call(self, title: str, method: str, path: str, *, body: dict | None = None,
              params: dict | None = None) -> httpx.Response:
        with allure.step(title):
            response = self.http.request(method, path, json=body, params=params)
            request = f"{method} {response.request.url}"
            if body is not None:
                request += "\n\n" + json.dumps(body, ensure_ascii=False, indent=2)
            allure.attach(request, "Запрос", allure.attachment_type.TEXT)
            allure.attach(f"{response.status_code}\n\n{response.text}", "Ответ",
                          allure.attachment_type.TEXT)
            return response

    # --- книги
    def create_book(self, body: dict) -> httpx.Response:
        return self._call(f"Создать книгу \"{body.get('title')}\"", "POST", "/books", body=body)

    def get_book(self, book_id: int) -> httpx.Response:
        return self._call(f"Открыть книгу {book_id}", "GET", f"/books/{book_id}")

    def delete_book(self, book_id: int) -> httpx.Response:
        return self._call(f"Удалить книгу {book_id}", "DELETE", f"/books/{book_id}")

    def search_books(self, text: str) -> httpx.Response:
        return self._call(f"Найти книги по названию \"{text}\"", "GET", "/books",
                          params={"search": text, "limit": 100})

    def list_books(self, **params) -> httpx.Response:
        """Каталог с фильтрами: search, min_price, max_price, in_stock, sort_by, sort_order, skip, limit."""
        shown = ", ".join(f"{k}={v}" for k, v in params.items())
        return self._call(f"Каталог книг ({shown})", "GET", "/books", params=params)

    # --- учебные эндпоинты с багами
    def discount(self, price: float, percent: float) -> httpx.Response:
        return self._call(f"Посчитать цену {price} со скидкой {percent}%", "GET",
                          "/practice/discount", params={"price": price, "percent": percent})

    def login(self, username: str, password: str) -> httpx.Response:
        return self._call(f"Войти с логином \"{username}\"", "POST", "/practice/login",
                          body={"username": username, "password": password})
