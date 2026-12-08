import allure
import pytest

from tests.support.asserts import assert_status

pytestmark = [allure.epic("BookShelf API"), allure.feature("Вход")]

# Граница "короче 8 символов" сломана на сервисе (учебный баг #3):
# красные тесты - tests/known_bugs/test_login.py.


@allure.title("Вход: пароль ровно 8 символов - статус ok")
@pytest.mark.req("BS-12")
def test_login_min_length_password_accepted(api):
    response = api.login("autotest_user", "abcd1234")

    assert_status(response, 200)
    assert response.json()["status"] == "ok"


@allure.title("Вход: пароль длиннее 8 символов - статус ok")
@pytest.mark.req("BS-12")
def test_login_long_password_accepted(api):
    response = api.login("autotest_user", "abcd1234efgh5678")

    assert_status(response, 200)
    assert response.json()["status"] == "ok"
