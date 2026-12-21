# Форма тестов

## API

```python
@allure.title("Книга: несуществующий id - ошибка 404")
@pytest.mark.req("BS-2")
def test_unknown_book_returns_404(api):
    response = api.get_book(999_999_999)

    assert_status(response, 404)
```

## UI

```python
@allure.title("Витрина: книга с остатком 0 - нет в наличии, купить нельзя")
@pytest.mark.req("BS-5")
def test_out_of_stock_book_cannot_be_bought(page, books):
    book = books.book(stock=0)                    # данные готовит API
    library = LibraryPage(page).open()

    library.search(book["title"])                 # одно действие

    card = library.card(book["title"])
    expect(card.locator(".stock")).to_have_class("stock out")   # проверка из BS-5
    expect(library.buy_button(card)).to_be_disabled()
```

## Известный баг сервиса

Тест в `tests/known_bugs/`, маркер `@pytest.mark.known_bug`, ожидание - из требования. В обычный прогон не входит, запуск - `make test-bugs`.

Имя теста - по-английски, `test_<объект>_<условие>_<результат>`.
