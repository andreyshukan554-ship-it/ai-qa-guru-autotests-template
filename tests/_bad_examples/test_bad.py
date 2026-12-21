"""Каждый тест нарушает одно правило. Линтер должен найти все."""
import time

import allure
import httpx
import pytest


# expect: T001
@allure.title("Витрина: открытие - сетка книг видна")
@pytest.mark.req("BS-4")
def test_waits_by_time(page):
    page.goto("https://qahacking.up.railway.app/library")
    page.wait_for_timeout(3000)
    assert page.locator("#grid").is_visible()


# expect: T001
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_sleeps(api):
    time.sleep(1)
    assert api.get_book(999_999_999).status_code == 404


# expect: T002
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_assert_true(api):
    api.get_book(999_999_999)
    assert True


# expect: T003
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_swallowed_failure(api):
    try:
        assert api.get_book(999_999_999).status_code == 404
    except AssertionError:
        pass


# expect: T004
@allure.title("Книга: несуществующий id - ошибка 404")
def test_without_requirement(api):
    assert api.get_book(999_999_999).status_code == 404


# expect: T005
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-99")
def test_unknown_requirement(api):
    assert api.get_book(999_999_999).status_code == 404


# expect: T006
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_without_check(api):
    api.get_book(999_999_999)


# expect: T007
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_conditional(api):
    response = api.get_book(999_999_999)
    if response.status_code != 404:
        assert response.status_code == 404


# expect: T008
@allure.title("Книга: проверка корректности работы - успешно")
@pytest.mark.req("BS-2")
def test_forbidden_words(api):
    assert api.get_book(999_999_999).status_code == 404


# expect: T009
@allure.title("Получение книги")
@pytest.mark.req("BS-2")
def test_title_without_formula(api):
    assert api.get_book(999_999_999).status_code == 404


# expect: T010
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_direct_http_client():
    assert httpx.get("https://qahacking.up.railway.app/books/999999999").status_code == 404


# expect: T011
@pytest.mark.req("BS-2")
def test_without_title(api):
    assert api.get_book(999_999_999).status_code == 404


# expect: T012
@allure.title("Книга: несуществующий id - ответ 404 или 422")
@pytest.mark.req("BS-2")
def test_assert_with_or(api):
    code = api.get_book(999_999_999).status_code
    assert code == 404 or code == 422


# expect: T013
@allure.title("Книга: книга 1 - читается")
@pytest.mark.req("BS-1")
def test_someone_elses_data(api):
    assert api.get_book(1).status_code == 200


# expect: T014
@allure.title("Витрина: открытие - сетка книг видна")
@pytest.mark.req("BS-4")
def test_xpath_locator(page):
    page.goto("https://qahacking.up.railway.app/library")
    assert page.locator("//div[@id='grid']").is_visible()


# expect: T015
@allure.title("Книга: создание и удаление - статус 201")
@pytest.mark.req("BS-1")
def test_two_actions(api, books):
    body = books.payload()
    created = api.create_book(body)
    books.track(created.json()["id"])
    assert created.status_code == 201
    assert api.delete_book(created.json()["id"]).status_code == 204


# expect: T016
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_whole_json_compared(api):
    response = api.get_book(999_999_999)
    assert response.json() == {"detail": "Not Found"}
