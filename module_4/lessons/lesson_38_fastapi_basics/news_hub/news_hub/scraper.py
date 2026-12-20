"""Завантаження сторінок rbc.ua: усі одночасно (`asyncio.gather`) або по черзі.

Місце в проєкті:

    api.py (POST /api/scrape) ──► scraper.py (HTTP-запити) ──► parser.py (HTML → RawNews)

Модуль лише завантажує сторінки й рахує час. Він не перевіряє новини (це `models.validate_news`)
і нічого не зберігає (це `store.NewsStore`): результат — звіт `ScrapeOutcome`, що з ним робити,
вирішує ендпоінт.

Два режими з однаковим інтерфейсом `async (pages) -> ScrapeOutcome`:

- `scrape_all_async` — усі сторінки одночасно: загальний час ≈ час найповільнішої сторінки;
- `scrape_sequential` — по черзі, для порівняння: загальний час ≈ сума часу всіх сторінок.

Сторінка, що не завантажилась, не зупиняє збір: її помилка потрапляє в `PageResult.error`,
решта сторінок обробляється далі.

Стартовий код — `app/scraper.py` прототипу.
Рефакторинг кроку 2:
- власний `_parse_page` (друга копія парсера зі своїм словником категорій) → `parse_rbc_news` з кроку 1;
- NLP при парсингі прибрано — аналіз тексту повернеться в кроці 7 (Gemini);
- словники з результатами → моделі `PageResult` / `ScrapeOutcome`.
"""
import asyncio
import time

import aiohttp
from pydantic import BaseModel, Field

from .parser import RawNews, parse_rbc_news

# Заголовки кожного запиту. Чесний User-Agent: сайт бачить, що це навчальний скрапер, а не браузер.
HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; EduScraper/1.0; +educational)",
    "Accept-Language": "uk,en;q=0.9",                # спершу українська версія сторінки
    "Accept": "text/html,application/xhtml+xml",      # просимо HTML, не JSON
}

# Стандартний список сторінок, якщо клієнт не передав свій (`pages=None`):
# головна + стрічки «Новини», «Економіка», «Політика», «Суспільство» російською і українською.
PAGES = [
    "https://www.rbc.ua/",
    "https://www.rbc.ua/rus/news/",
    "https://www.rbc.ua/rus/economic/",
    "https://www.rbc.ua/rus/politics/",
    "https://www.rbc.ua/rus/society/",
    "https://www.rbc.ua/ukr/news/",
    "https://www.rbc.ua/ukr/economic/",
]

# Скільки секунд чекати одну сторінку, перш ніж здатися (з'єднання + відповідь разом)
PAGE_TIMEOUT = 15


class PageResult(BaseModel):
    """Одна сторінка: коли почали й закінчили (с від старту), скільки новин, чи була помилка.

    `start` і `end` рахуються від початку всього збору, а не від початку сторінки. Тому на них
    видно різницю режимів: в `async` усі `start` ≈ 0 (сторінки стартують разом),
    у `sequential` кожен `start` ≈ `end` попередньої сторінки.
    """
    url: str = Field(description="адреса сторінки", examples=["https://www.rbc.ua/ukr/news/"])
    start: float = Field(description="коли почали завантаження, секунд від старту збору", examples=[0.002])
    end: float = Field(description="коли закінчили, секунд від старту збору", examples=[0.913])
    count: int = Field(description="скільки новин знайшов парсер на сторінці", examples=[24])
    error: str | None = Field(None, description="помилка завантаження; null — сторінка завантажилась",
                              examples=[None, "TimeoutError: "])


class ScrapeOutcome(BaseModel):
    """Результат усього збору: звіт по сторінках, усі новини разом і загальний час.

    Новини ще *сирі* (`RawNews`): їх перевірить `validate_news` у ендпоінті `POST /api/scrape`.
    """
    pages: list[PageResult] = Field(description="звіт по кожній сторінці в порядку списку сторінок")
    news: list[RawNews] = Field(description="новини з усіх сторінок без дублікатів за url")
    total_time: float = Field(description="скільки секунд тривав увесь збір")


async def fetch_one(session: aiohttp.ClientSession, url: str, t0: float) -> tuple[PageResult, list[RawNews]]:
    """Завантажити одну сторінку й розібрати її парсером.

    Помилки мережі (немає з'єднання, 404/500, тайм-аут) **не** кидаються далі: вони записуються
    в `PageResult.error`, а новин для цієї сторінки — `[]`. Так одна погана сторінка
    не зриває збір решти (особливо важливо для `asyncio.gather`).

    Аргументи:
        session: спільна HTTP-сесія aiohttp — одна на весь збір, щоб перевикористовувати з'єднання.
        url: адреса сторінки.
        t0: момент старту всього збору (`time.perf_counter()`), від нього рахуються `start` і `end`.

    Повертає:
        Пару `(звіт по сторінці, новини зі сторінки)`.
    """
    start = time.perf_counter() - t0
    error = None
    items: list[RawNews] = []
    try:
        async with session.get(url, headers=HEADERS, timeout=aiohttp.ClientTimeout(total=PAGE_TIMEOUT)) as resp:
            resp.raise_for_status()                   # 4xx/5xx → aiohttp.ClientResponseError
            html = await resp.text()                  # await: поки чекаємо, працюють інші сторінки
        items = parse_rbc_news(html)
    except (aiohttp.ClientError, asyncio.TimeoutError) as e:
        error = f"{type(e).__name__}: {e}"            # "TimeoutError: ", "ClientResponseError: 503, …"
    end = time.perf_counter() - t0
    return PageResult(url=url, start=round(start, 3), end=round(end, 3), count=len(items), error=error), items


def _outcome(results: list[tuple[PageResult, list[RawNews]]], t0: float) -> ScrapeOutcome:
    """Зібрати результати всіх сторінок в один `ScrapeOutcome`.

    Та сама новина часто є на кількох сторінках (головна + стрічка розділу), тому новини
    об'єднуються без дублікатів за `url`; лишається перша зустрінута.

    Аргументи:
        results: пари `(PageResult, новини)` від `fetch_one`, у порядку сторінок.
        t0: момент старту збору — для `total_time`.

    Повертає:
        Звіт по сторінках, унікальні новини й загальний час.
    """
    news: list[RawNews] = []
    seen: set[str] = set()
    for _, items in results:
        for item in items:
            if item["url"] not in seen:
                seen.add(item["url"])
                news.append(item)
    return ScrapeOutcome(pages=[page for page, _ in results], news=news,
                         total_time=round(time.perf_counter() - t0, 3))


async def scrape_all_async(pages: list[str] | None = None) -> ScrapeOutcome:
    """Усі сторінки одночасно: загальний час ≈ час найповільнішої.

    `asyncio.gather` запускає всі `fetch_one` разом: поки одна сторінка чекає відповіді сервера,
    інші вже завантажуються. Порядок результатів — такий самий, як порядок `pages`.

    Аргументи:
        pages: адреси сторінок; `None` або `[]` — стандартний список `PAGES`.

    Повертає:
        `ScrapeOutcome` з усіма сторінками й новинами.
    """
    t0 = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        results = await asyncio.gather(*(fetch_one(session, url, t0) for url in pages or PAGES))
    return _outcome(list(results), t0)


async def scrape_sequential(pages: list[str] | None = None) -> ScrapeOutcome:
    """По черзі — для порівняння: загальний час ≈ сума всіх.

    Наступна сторінка починається лише після того, як попередня завантажилась. Сервер при цьому
    не блокується (функція все одно `async`), але сам збір іде довше.

    Аргументи:
        pages: адреси сторінок; `None` або `[]` — стандартний список `PAGES`.

    Повертає:
        `ScrapeOutcome` з усіма сторінками й новинами.
    """
    t0 = time.perf_counter()
    async with aiohttp.ClientSession() as session:
        results = [await fetch_one(session, url, t0) for url in pages or PAGES]
    return _outcome(results, t0)
