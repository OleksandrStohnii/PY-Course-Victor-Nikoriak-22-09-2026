"""Pydantic-модель новини — межа між «сирим» HTML і рештою застосунку.

Місце в проєкті:

    parser.py (RawNews: лише рядки) ──► models.py (NewsItem: перевірено) ──► store.py / api.py

Усе, що лежить у сховищі й віддається через API, — це `NewsItem`. Створити `NewsItem` з поганих даних
неможливо: замість об'єкта буде `ValidationError`. Тому код далі (сховище, ендпоінти) дані вже
не перевіряє.

Як `NewsItem` перевіряє одну новину — порядок кроків Pydantic:

1. `derive_from_url` (before) — ще до перевірки полів дописує `source`, `lang`, `category`,
   розбираючи URL (у HTML цих даних немає);
2. перевірка полів за анотаціями і `Field`: довжина заголовка, `HttpUrl`, `Literal["uk", "ru"]`,
   `"14:19"` → `time(14, 19)`; рядки обрізаються від пробілів (`str_strip_whitespace`);
3. `only_rbc` (after, для поля `url`) — адреса має бути з rbc.ua.

Рефакторинг кроку 1: замість словника `{"title": ..., "url": ...}` без жодних гарантій —
`NewsItem`, який або перевірений, або не створений (`ValidationError`).
Далі цю модель використовують FastAPI (крок 2), база (крок 3) і LLM (крок 7).
"""
from datetime import time
from typing import Any, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, ValidationError, field_validator, model_validator

from .parser import RawNews

# Розділ сайту в URL → назва категорії: https://www.rbc.ua/ukr/economic/… → «Економіка».
# Невідомий розділ стає назвою з великої літери: /ukr/culture/ → «Culture».
CATEGORIES: dict[str, str] = {
    "news": "Новини", "economic": "Економіка", "economics": "Економіка",
    "politics": "Політика", "society": "Суспільство", "sport": "Спорт",
    "world": "Світ", "technology": "Технології",
}

# Перша частина шляху URL → код мови: /ukr/… → "uk", /rus/… → "ru".
# Іншої частини (/eng/, без префікса) немає в словнику → `lang` не визначиться → помилка «Field required».
LANGS: dict[str, Literal["uk", "ru"]] = {"ukr": "uk", "rus": "ru"}


class NewsItem(BaseModel):
    """Перевірена новина rbc.ua: створена — отже, всі поля правильні.

    Приклад:
        >>> item = NewsItem.model_validate({"title": "Уряд затвердив новий бюджет",
        ...                                 "url": "https://www.rbc.ua/ukr/economic/budget-1.html",
        ...                                 "published_time": "14:19"})
        >>> item.source, item.lang, item.category, item.published_time
        ('rbc.ua', 'uk', 'Економіка', datetime.time(14, 19))
    """

    # str_strip_whitespace — "  Заголовок  " → "Заголовок" для всіх рядкових полів;
    # frozen — після створення новину змінити не можна (item.title = … → ValidationError),
    # тож перевірені дані не зіпсуються пізніше.
    model_config = ConfigDict(str_strip_whitespace=True, frozen=True)

    # --- з HTML (через RawNews) ---
    title: str = Field(min_length=10, max_length=300, description="заголовок, 10–300 символів",
                       examples=["НБУ встановив офіційний курс гривні на 15 грудня"])
    # HttpUrl: лише http/https і правильний формат адреси; інакше — помилка поля url
    url: HttpUrl = Field(description="адреса новини на rbc.ua; за нею сховище відсіює дублікати",
                         examples=["https://www.rbc.ua/ukr/news/nbu-vstanoviv-ofitsiyniy-kurs-1765782000.html"])

    # --- виведені з URL у derive_from_url ---
    source: str = Field(description="домен без www, з url", examples=["rbc.ua", "auto.rbc.ua"])
    # Literal: лише "uk" або "ru"; будь-яке інше значення → помилка поля lang
    lang: Literal["uk", "ru"] = Field(description="мова з першої частини шляху: /ukr/ → uk, /rus/ → ru",
                                      examples=["uk"])
    category: str = Field(description="розділ сайту з шляху: /ukr/news/ → «Новини»", examples=["Новини"])

    # --- з HTML, з перетворенням типу ---
    # "14:19" → time(14, 19); "25:99" → помилка; поле необов'язкове: стрічка часу може не мати
    published_time: time | None = Field(None, description="час публікації зі стрічки (HH:MM); дати стрічка не дає",
                                        examples=["14:35:00"])

    @model_validator(mode="before")
    @classmethod
    def derive_from_url(cls, data: Any) -> Any:
        """Дописати `source`, `lang` і `category`, яких немає в HTML, — розбираючи URL, а не рядком.

        `mode="before"`: працює з *сирими* вхідними даними, до перевірки полів. Тому поля,
        які він дописав, далі перевіряються як звичайні (`lang` — проти `Literal["uk", "ru"]`).

        Розбір через `urlsplit`, а не `"rbc.ua" in url`: так `https://rbc.ua.evil.com/…` дасть
        домен `rbc.ua.evil.com`, а не «схоже на rbc.ua».

        Аргументи:
            data: те, що передали в `model_validate` — зазвичай `dict`.

        Повертає:
            Новий словник: виведені поля + передані. Передане значення **перемагає** виведене,
            але порожні (`None`, `""`) не перекривають виведене — так порожня `category`
            з HTML не затре категорію з URL. Якщо `data` не словник або без рядка `url` —
            повертає `data` без змін, і помилки покаже звичайна перевірка полів.
        """
        if not isinstance(data, dict) or not isinstance(data.get("url"), str):
            return data
        parts = urlsplit(data["url"])
        # "/ukr/economic/budget-1.html" → ["ukr", "economic", "budget-1.html"]
        path = [segment for segment in parts.path.split("/") if segment]
        derived: dict[str, Any] = {"source": (parts.hostname or "").removeprefix("www.")}
        if path and path[0] in LANGS:
            derived["lang"] = LANGS[path[0]]          # перша частина шляху — мова
        if len(path) > 1:
            derived["category"] = CATEGORIES.get(path[1], path[1].capitalize())   # друга — розділ
        # Оператор | для словників: праві ключі перекривають ліві
        return derived | {key: value for key, value in data.items() if value not in (None, "")}

    @field_validator("url")
    @classmethod
    def only_rbc(cls, url: HttpUrl) -> HttpUrl:
        """Пропускати лише новини з rbc.ua та його піддоменів (`auto.rbc.ua`).

        `field_validator` без `mode` — це `after`: отримує вже перевірений `HttpUrl`,
        тож `url.host` гарантовано є.

        Аргументи:
            url: адреса новини.

        Повертає:
            Ту саму адресу без змін.

        Викидає:
            ValueError: домен не rbc.ua. Pydantic перетворить його на помилку поля `url`
                з текстом «Value error, очікуємо новину з rbc.ua».
        """
        if not (url.host or "").endswith("rbc.ua"):
            raise ValueError("очікуємо новину з rbc.ua")
        return url

    @classmethod
    def from_raw(cls, raw: RawNews) -> "NewsItem":
        """Сирий рядок парсера → модель. Поле datetime зі стрічки — це лише «HH:MM».

        Перейменовує ключі парсера в поля моделі (`datetime` → `published_time`) і відкидає
        `description` — модель його не зберігає.

        Аргументи:
            raw: одна новина з `parse_rbc_news` або зі знімка.

        Повертає:
            Перевірену `NewsItem`.

        Викидає:
            ValidationError: зі списком усіх помилок новини (не лише першої).
        """
        return cls.model_validate({"title": raw["title"], "url": raw["url"],
                                   "category": raw["category"], "published_time": raw["datetime"]})


class Rejected(BaseModel):
    """Новина, яку не пропустила перевірка, і чому.

    Зберігає сирі дані повністю — щоб можна було подивитися, що саме прийшло з сайту.
    """
    raw: RawNews = Field(description="новина так, як її дав парсер")
    errors: list[str] = Field(description="помилки у форматі «поле: повідомлення», наприклад "
                                          "«title: String should have at least 10 characters»")


def validate_news(raw_items: list[RawNews]) -> tuple[list[NewsItem], list[Rejected]]:
    """Розділяє сирі новини на перевірені й відхилені — нічого не губиться мовчки.

    Одна погана новина не зупиняє обробку решти: її `ValidationError` перехоплюється
    і перетворюється на `Rejected` з причинами.

    Аргументи:
        raw_items: новини з парсера або знімка.

    Повертає:
        Пару `(valid, rejected)`: `len(valid) + len(rejected) == len(raw_items)`, порядок збережено.
    """
    valid: list[NewsItem] = []
    rejected: list[Rejected] = []
    for raw in raw_items:
        try:
            valid.append(NewsItem.from_raw(raw))
        except ValidationError as error:
            # loc ("url",) → "url"; помилка всієї моделі (порожній loc) → "item"
            messages = [f"{'.'.join(map(str, e['loc'])) or 'item'}: {e['msg']}" for e in error.errors()]
            rejected.append(Rejected(raw=raw, errors=messages))
    return valid, rejected
