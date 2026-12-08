"""Ассерт-хелперы. Ожидание передает тест (из требования), хелпер только сравнивает."""
import allure


def assert_status(response, expected: int) -> None:
    with allure.step(f"Проверить код ответа {expected}"):
        assert response.status_code == expected, (
            f"Ожидали {expected}, получили {response.status_code}: {response.text[:500]}")


def assert_validation_error(response, field: str) -> None:
    """422 с ошибкой валидации, которая указывает на поле."""
    assert_status(response, 422)
    with allure.step(f"Проверить, что ошибка указывает на поле {field}"):
        fields = [item.get("loc", [])[-1] for item in response.json().get("detail", [])]
        assert field in fields, f"Ошибка не про поле {field}: {response.text[:500]}"
