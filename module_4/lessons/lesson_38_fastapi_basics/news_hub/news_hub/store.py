"""Сховище новин у пам'яті процесу.

Місце в проєкті:

    api.py (ендпоінти) ──Depends(get_store)──► store.py (NewsStore) ──► models.py (NewsItem)

Що зберігаємо: лише перевірені `NewsItem` — сирі дані сюди не потрапляють, тому методи
нічого не перевіряють. Ключ — адреса новини (`url`), тож та сама новина двічі не збережеться.

Скільки живуть дані: поки працює процес сервера. `lifespan` в `api.py` створює одне сховище
на старті й очищає його при зупинці; після перезапуску сховище порожнє.

Про HTTP модуль нічого не знає: його можна використовувати з тестів, скриптів, бота.

Рефакторинг кроку 2: у прототипі ендпоінти самі ходили в MongoDB
(`db.news.update_one(..., upsert=True)`, `db.news.find(query)`). Тут той самий контракт
винесено в клас `NewsStore`, а ендпоінти отримують його через `Depends`.
Крок 3 замінить цей клас на SQLAlchemy — з тими самими методами.
"""
from collections import Counter
from collections.abc import Iterable

from .models import NewsItem

# Поля NewsItem, за якими рахує статистику `NewsStore.stats`
STATS_FIELDS: tuple[str, ...] = ("category", "lang", "source")


class NewsStore:
    """Новини в пам'яті: словник `url → NewsItem` у порядку додавання.

    Методи — той самий контракт, що матиме сховище на базі даних в уроці 39:
    `add_many`, `find`, `count`, `stats`, `clear`. Ендпоінти залежать лише від цих методів,
    тож заміна сховища їх не зачепить.

    Приклад:
        >>> store = NewsStore()
        >>> item = NewsItem.model_validate({"title": "Уряд затвердив новий бюджет",
        ...                                 "url": "https://www.rbc.ua/ukr/economic/budget-1.html"})
        >>> store.add_many([item, item])          # друга копія — той самий url
        1
        >>> store.count(), store.find(lang="uk")[0].category
        (1, 'Економіка')
        >>> store.stats()
        {'category': {'Економіка': 1}, 'lang': {'uk': 1}, 'source': {'rbc.ua': 1}}
        >>> store.clear(), store.count()
        (1, 0)
    """

    def __init__(self) -> None:
        """Створити порожнє сховище."""
        # url → новина. Ключ-рядок: той самий url двічі не збережеться.
        # dict зберігає порядок вставки — тому find віддає новини в порядку додавання.
        self._items: dict[str, NewsItem] = {}

    def add_many(self, items: Iterable[NewsItem]) -> int:
        """Додати новини, яких ще немає; наявні (за `url`) не змінюються.

        Як `$setOnInsert` + `upsert` у MongoDB прототипу: вставити, якщо нової адреси ще немає,
        інакше нічого не робити. Тому повторний `POST /api/scrape` нічого не дублює.

        Аргументи:
            items: перевірені новини — список, генератор, будь-який ітерабельний об'єкт.

        Повертає:
            Скільки новин реально додано (для `ScrapeReport.news_saved`); `0`, якщо всі вже були.
        """
        saved = 0
        for item in items:
            key = str(item.url)              # HttpUrl → рядок: ключ словника
            if key not in self._items:
                self._items[key] = item
                saved += 1
        return saved

    def find(self, *, skip: int = 0, limit: int = 50, category: str = "", source: str = "",
             lang: str = "") -> list[NewsItem]:
        """Новини з фільтрами й пагінацією, у порядку додавання.

        Порожній рядок у фільтрі означає «не фільтрувати». Кілька фільтрів — мають виконатись усі (І).
        `*` у сигнатурі: усі аргументи лише за іменем — `find(lang="uk")`, а не `find(0, 5, "", "", "uk")`.

        Аргументи:
            skip: скільки знайдених новин пропустити (для наступних сторінок).
            limit: скільки новин повернути максимум.
            category: точна назва категорії, наприклад `"Економіка"`.
            source: домен без www, наприклад `"auto.rbc.ua"`.
            lang: `"uk"` або `"ru"`.

        Повертає:
            Список новин; `[]`, якщо нічого не знайшлося — це не помилка.
        """
        found = [item for item in self._items.values()
                 if (not category or item.category == category)
                 and (not source or item.source == source)
                 and (not lang or item.lang == lang)]
        # Пагінація після фільтрів: друга сторінка по 20 — skip=20, limit=20 → found[20:40]
        return found[skip:skip + limit]

    def count(self) -> int:
        """Скільки новин зараз у сховищі (без завантаження самих новин)."""
        return len(self._items)

    def stats(self) -> dict[str, dict[str, int]]:
        """Скільки новин у кожній категорії, мові й джерелі.

        Повертає:
            Словник `поле → {значення: кількість}` для полів `STATS_FIELDS`. Значення відсортовані
            від найчастішого до найрідшого (`Counter.most_common`). Порожнє сховище →
            `{"category": {}, "lang": {}, "source": {}}`.
        """
        items = self._items.values()
        return {field: dict(Counter(getattr(item, field) for item in items).most_common())
                for field in STATS_FIELDS}

    def clear(self) -> int:
        """Видалити всі новини.

        Повертає:
            Скільки новин було перед видаленням (для `DeleteResult.deleted`).
        """
        deleted = len(self._items)
        self._items.clear()
        return deleted
