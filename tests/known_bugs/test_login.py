"""Учебный баг #3: POST /practice/login принимает пароль короче 8 символов.

По BS-12 и Swagger короткий или пустой пароль - 422, сервис отвечает 200 {"status": "ok"}.
Красные, пока баг не исправлен: это найденный баг. В обычный прогон не входят
(маркер known_bug), запуск - make test-bugs.
"""
import allure
import pytest

from tests.support.asserts import assert_status

pytestmark = [allure.epic("BookShelf API"), allure.feature("Учебные баги")]


@allure.title("Вход: пароль короче 8 символов - ошибка 422")
@allure.issue("https://qahacking.up.railway.app/docs#/", "Учебный баг #3")
@pytest.mark.known_bug
@pytest.mark.req("BS-12")
def test_login_short_password_rejected(api):
    response = api.login("autotest_user", "abc123")

    assert_status(response, 422)


@allure.title("Вход: пароль не заполнен - ошибка 422")
@allure.issue("https://qahacking.up.railway.app/docs#/", "Учебный баг #3")
@pytest.mark.known_bug
@pytest.mark.req("BS-12")
def test_login_empty_password_rejected(api):
    response = api.login("autotest_user", "")

    assert_status(response, 422)
