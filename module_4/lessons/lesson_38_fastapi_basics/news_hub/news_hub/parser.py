"""Парсер стрічки новин rbc.ua: HTML-сторінка → список сирих новин `RawNews`.

Місце в проєкті:

    scraper.py (завантажує HTML) ──► parser.py (розбирає HTML) ──► models.py (перевіряє NewsItem)

Парсер нічого не перевіряє і нічого не перетворює: він лише *дістає рядки* з HTML.
Чи правильна новина (довжина заголовка, домен, мова, час) — вирішує `NewsItem` у `models.py`.

Як працює `parse_rbc_news` — дві стратегії по черзі:

1. `_parse_containers` — шукає блоки новин за відомими CSS-класами (`newsline__item`, `news-item`, …)
   і з кожного блоку дістає заголовок, посилання, категорію, опис і час.
2. `_parse_links` — запасний варіант, якщо сайт змінив верстку і блоків немає: перебирає всі
   посилання з `/news/` в адресі й бере текст посилання як заголовок («21:24 Заголовок»).

Стартовий код — проста функція `parse_rbc_news` без типів.
Рефакторинг кроку 1: анотації типів, `list[dict]` → `list[RawNews]`,
пошук тегів винесено в `_find_tag`; логіку розбору не змінено.
"""
import re
from typing import Callable

from bs4 import BeautifulSoup, Tag
# Pydantic перевіряє TypedDict з typing лише на Python 3.12+; typing_extensions — на будь-якому
from typing_extensions import TypedDict

# Префікс для відносних посилань: "/ukr/news/x.html" → "https://www.rbc.ua/ukr/news/x.html"
BASE_URL = "https://www.rbc.ua"

# Контейнери новини на сторінці: (тег, CSS-клас). Перевіряємо по черзі;
# перший селектор, що знайшов хоч один блок, — використовуємо, решту пропускаємо.
# Кілька варіантів — бо різні сторінки rbc.ua (і різні версії верстки) називають блоки по-різному.
ITEM_SELECTORS: list[tuple[str, str]] = [
    ("div", "newsline__item"),
    ("li", "newsline__item"),
    ("div", "news-feed__item"),
    ("div", "news-item"),
    ("article", "news-item"),
    ("article", "article-item"),
]

# Мінімальна довжина заголовка. Коротший текст — це зазвичай «Ще», «Новини», «Читати» тощо,
# тобто посилання навігації, а не новина.
MIN_TITLE_LENGTH = 10


class RawNews(TypedDict):
    """Одна новина так, як її дає HTML: лише рядки, ще не перевірені.

    `TypedDict` — це звичайний `dict` під час роботи; типи бачать лише mypy та IDE.
    Перевірку й перетворення (рядок часу → `time`, мова з URL тощо) робить `NewsItem.from_raw`.
    """

    title: str        # заголовок, обрізаний від пробілів
    url: str          # абсолютна адреса новини
    category: str     # назва рубрики з HTML; у стрічці rbc.ua зазвичай порожня
    description: str  # короткий опис (лід); порожній, якщо його немає або він дорівнює заголовку
    datetime: str     # як на сторінці: "14:19", ISO-рядок з <time datetime=…> або ""


def _classes(tag: Tag) -> str:
    """CSS-класи тега одним рядком — щоб шукати підрядок: `"categor" in _classes(t)`.

    Аргументи:
        tag: HTML-тег BeautifulSoup.

    Повертає:
        Класи через пробіл, наприклад `"newsline__title link"`; без класів — `""`.
    """
    return " ".join(tag.get_attribute_list("class"))


def _find_tag(item: Tag, match: Callable[[Tag], bool]) -> Tag | None:
    """Перший тег усередині `item`, для якого `match(tag)` повертає True.

    Обгортка над `item.find(...)`: BeautifulSoup може повернути не лише `Tag`, а й текстовий вузол
    (`NavigableString`). Тут гарантуємо для mypy і для коду далі: або `Tag`, або `None`.

    Аргументи:
        item: де шукати (блок однієї новини).
        match: умова, наприклад `lambda t: t.name == "time"`.

    Повертає:
        Знайдений тег або `None`.
    """
    found = item.find(match)
    return found if isinstance(found, Tag) else None


def _absolute(href: str) -> str:
    """Відносне посилання → абсолютне; абсолютне лишається як є.

    Аргументи:
        href: значення атрибута `href`, наприклад `"/ukr/news/x.html"` або `"https://auto.rbc.ua/…"`.

    Повертає:
        Повну адресу: `"https://www.rbc.ua/ukr/news/x.html"`.
    """
    return href if href.startswith("http") else BASE_URL + href


def _parse_containers(soup: BeautifulSoup, seen_urls: set[str]) -> list[RawNews]:
    """Стратегія 1: знайти блоки новин за CSS-класами і розібрати кожен блок.

    Кроки для кожного блоку:
    1. заголовок — `<a class="…title…">`, інакше `<h2>`/`<h3>`, інакше будь-яке `<a>`;
    2. коротший за `MIN_TITLE_LENGTH` — пропускаємо (це навігація, а не новина);
    3. адреса — `href` заголовка, перетворена на абсолютну; уже бачена — пропускаємо (дублікат);
    4. категорія — тег з класом `categor` / `rubric` / `section`;
    5. опис — перший `<p>` або блок з класом `desc` / `lead` / `anons` / `text`;
       якщо збігається із заголовком — порожній;
    6. час — атрибут `<time datetime=…>` або текст `<time>`, інакше тег з класом `date` / `time` / `ago`.

    Аргументи:
        soup: розібрана сторінка.
        seen_urls: адреси, які вже додано. Функція **доповнює** цю множину — так друга стратегія
            не додасть ті самі новини вдруге.

    Повертає:
        Сирі новини в порядку на сторінці; `[]`, якщо жоден селектор нічого не знайшов.
    """
    # Перший селектор із ITEM_SELECTORS, що знайшов хоч один блок
    items: list[Tag] = []
    for tag, cls in ITEM_SELECTORS:
        found = [t for t in soup.find_all(tag, class_=cls) if isinstance(t, Tag)]
        if found:
            items = found
            break

    news_list: list[RawNews] = []
    for item in items:
        # 1. Заголовок: від найточнішого варіанта до найзагальнішого
        title_tag = (
            _find_tag(item, lambda t: t.name == "a" and "title" in _classes(t))
            or _find_tag(item, lambda t: t.name in ("h2", "h3"))
            or _find_tag(item, lambda t: t.name == "a")
        )
        if title_tag is None:
            continue

        # 2. Занадто короткий текст — не новина
        title = title_tag.get_text(strip=True)
        if len(title) < MIN_TITLE_LENGTH:
            continue

        # 3. Адреса і дублікати
        href = str(title_tag.get("href") or "")
        full_url = _absolute(href)
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        # 4. Категорія (рубрика)
        cat_tag = _find_tag(item, lambda t: t.name in ("span", "div", "a") and any(
            key in _classes(t) for key in ("categor", "rubric", "section")))
        category = cat_tag.get_text(strip=True) if cat_tag else ""

        # 5. Опис: <p> або блок з «описовим» класом; повтор заголовка — не опис
        desc_tag = _find_tag(item, lambda t: t.name == "p") or _find_tag(
            item, lambda t: t.name == "div" and any(k in _classes(t) for k in ("desc", "lead", "anons", "text")))
        description = desc_tag.get_text(strip=True) if desc_tag else ""
        if description == title:
            description = ""

        # 6. Час: машинний атрибут datetime надійніший за видимий текст
        time_tag = _find_tag(item, lambda t: t.name == "time")
        if time_tag:
            dt = str(time_tag.get("datetime") or "") or time_tag.get_text(strip=True)
        else:
            dt_tag = _find_tag(item, lambda t: any(k in _classes(t) for k in ("date", "time", "ago")))
            dt = dt_tag.get_text(strip=True) if dt_tag else ""

        # dt[:19] — ISO-дата без часового поясу й мілісекунд: "2026-12-15T14:19:00"
        news_list.append({"title": title, "url": full_url, "category": category,
                          "description": description, "datetime": dt[:19]})
    return news_list


def _parse_links(soup: BeautifulSoup, seen_urls: set[str]) -> list[RawNews]:
    """Стратегія 2 (запасна): перебрати всі посилання, в адресі яких є `/news/`.

    На стрічці rbc.ua текст такого посилання — «21:24 Заголовок»: час на початку відрізаємо
    від заголовка і кладемо в `datetime`. Категорії й опису тут немає — вони порожні.

    Аргументи:
        soup: розібрана сторінка.
        seen_urls: адреси, які вже додано; функція доповнює множину.

    Повертає:
        Сирі новини в порядку посилань на сторінці.
    """
    news_list: list[RawNews] = []
    for a in soup.find_all("a", href=True):
        if not isinstance(a, Tag):
            continue
        href = str(a.get("href") or "")
        if "/news/" not in href:
            continue                                   # не новина: меню, реклама, рубрики

        # «21:24 Заголовок» → «Заголовок»
        raw_text = a.get_text(separator=" ", strip=True)
        title = re.sub(r"^\d{1,2}:\d{2}\s*", "", raw_text).strip()
        if len(title) < MIN_TITLE_LENGTH:
            continue

        full_url = _absolute(href)
        if full_url in seen_urls:
            continue
        seen_urls.add(full_url)

        # «21:24 Заголовок» → «21:24»; немає часу на початку — ""
        time_match = re.match(r"^(\d{1,2}:\d{2})", raw_text)
        news_list.append({"title": title, "url": full_url, "category": "", "description": "",
                          "datetime": time_match.group(1) if time_match else ""})
    return news_list


def parse_rbc_news(html: str) -> list[RawNews]:
    """HTML сторінки rbc.ua → список сирих новин без дублікатів за адресою.

    Спершу пробує блоки новин (`_parse_containers`); якщо вони нічого не дали —
    сканує посилання (`_parse_links`). Мережі не торкається: HTML передають ззовні
    (`scraper.py` або тест).

    Аргументи:
        html: текст сторінки.

    Повертає:
        `list[RawNews]`; порожній, якщо новин на сторінці не знайшлося.

    Приклад:
        >>> parse_rbc_news('<a href="/ukr/news/x.html">14:19 Уряд затвердив бюджет</a>')
        [{'title': 'Уряд затвердив бюджет', 'url': 'https://www.rbc.ua/ukr/news/x.html', 'category': '', 'description': '', 'datetime': '14:19'}]
    """
    soup = BeautifulSoup(html, "html.parser")
    seen_urls: set[str] = set()                        # спільна для обох стратегій
    # `or`: друга стратегія запускається, лише якщо перша повернула порожній список
    return _parse_containers(soup, seen_urls) or _parse_links(soup, seen_urls)
