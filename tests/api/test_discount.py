import allure
import pytest

from tests.support.asserts import assert_status

pytestmark = [allure.epic("BookShelf API"), allure.feature("Скидка")]

# Основной пример из Swagger (1000 и 20% -> 800) ломает учебный баг #1:
# сервис прибавляет процент вместо вычитания. Красный тест - tests/known_bugs/test_practice.py.


@allure.title("Скидка: скидка 0% - итоговая цена равна исходной")
@pytest.mark.req("BS-7")
def test_zero_discount_keeps_price(api):
    response = api.discount(price=1000, percent=0)

    assert_status(response, 200)
    assert response.json()["final_price"] == 1000
