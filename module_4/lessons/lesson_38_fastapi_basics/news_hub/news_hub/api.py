"""HTTP API агрегатора: FastAPI поверх парсера й моделі з кроку 1.

Основа — `app/main.py` прототипу (618 рядків: скрапінг, MongoDB, NLP,
архів, тренди). Рефакторинг кроку 2 лишає ядро — `/health`, `GET /api/news` з фільтрами,
`/api/news/count`, `/api/news/stats`, `POST /api/scrape`, `DELETE /api/news` — і змінює:
- `NewsItem` у відповіді — модель з кроку 1, а не друга копія полів;
- MongoDB у кожному ендпоінті → `NewsStore` через `Depends` (крок 3 підставить базу);
- `@app.on_event("startup")` (застарів) → `lifespan`;
- відповіді-словники → моделі `schemas.py`: у кожного ендпоінта модель на вході й на виході;
- рядки з regex (`pattern="^(async|sequential)$"`) → `Literal`;
- `POST /api/scrape` приймав будь-які URL → лише сторінки rbc.ua; `source="snapshot"` — знімок.

Запуск: uvicorn news_hub.api:app --reload  →  http://127.0.0.1:8000/docs
"""
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, Query, Request

from .DOCS.api_docs import (
    API_DESCRIPTION,
    DELETE_ALL_NEWS_DOC,
    HEALTH_DOC,
    LIST_NEWS_DOC,
    NEWS_COUNT_DOC,
    NEWS_STATS_DOC,
    OPENAPI_TAGS,
    SCRAPE_DOC,
)
from .models import NewsItem, validate_news
from .schemas import DeleteResult, HealthStatus, NewsCount, NewsQuery, ScrapeReport, ScrapeRequest, Stats
from .scraper import ScrapeOutcome, scrape_all_async, scrape_sequential
from .snapshot import load_snapshot
from .store import NewsStore

# Скрапер — будь-яка async-функція «список сторінок (або None) → ScrapeOutcome».
# Тести підставляють сюди фальшивий скрапер без мережі.
Scraper = Callable[[list[str] | None], Awaitable[ScrapeOutcome]]


# ---------------------------------------------------------------------------
# Життєвий цикл застосунку
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Код до `yield` — один раз при старті сервера, після `yield` — один раз при зупинці."""
    app.state.store = NewsStore()        # до першого запиту: одне сховище на весь процес
    yield                                # тут сервер працює й приймає запити
    app.state.store.clear()              # після зупинки (Ctrl+C)


# Тексти для /docs — у DOCS/api_docs.py; моделі запитів і відповідей — у schemas.py.
app = FastAPI(
    title="news_hub API",
    description=API_DESCRIPTION,
    version="0.2.0",
    lifespan=lifespan,
    openapi_tags=OPENAPI_TAGS,
)


# ---------------------------------------------------------------------------
# Залежності: звідки ендпоінт бере сховище і скрапер
# ---------------------------------------------------------------------------

def get_store(request: Request) -> NewsStore:
    """Сховище, яке створив `lifespan`. Урок 39 замінить його на сесію бази — ендпоінти не зміняться."""
    store: NewsStore = request.app.state.store
    return store


def get_scrapers() -> dict[str, Scraper]:
    """Режим збору → функція. Тест підміняє цю залежність через `app.dependency_overrides`."""
    return {"async": scrape_all_async, "sequential": scrape_sequential}


# `store: StoreDep` у параметрах ендпоінта = «виклич get_store і передай результат».
StoreDep = Annotated[NewsStore, Depends(get_store)]
ScrapersDep = Annotated[dict[str, Scraper], Depends(get_scrapers)]


# ---------------------------------------------------------------------------
# Ендпоінти. У кожного: вхід — модель (або нічого), вихід — response_model.
# ---------------------------------------------------------------------------

@app.get("/health", response_model=HealthStatus, tags=["system"], summary="Сервер працює",
         description=HEALTH_DOC)
async def health() -> HealthStatus:
    """Нічого не читає й не змінює: відповів — отже, сервер живий."""
    return HealthStatus(status="ok")


@app.get("/api/news", response_model=list[NewsItem], tags=["news"], summary="Список новин",
         description=LIST_NEWS_DOC)
async def list_news(store: StoreDep, query: Annotated[NewsQuery, Query()]) -> list[NewsItem]:
    """Новини з фільтрами й пагінацією: `?lang=uk&limit=5`.

    `Annotated[NewsQuery, Query()]` — усі параметри URL однією моделлю: FastAPI збирає їх у `NewsQuery`
    і перевіряє (`limit=0`, `lang=en` → 422) ще до виклику функції.
    """
    return store.find(skip=query.skip, limit=query.limit, category=query.category, source=query.source,
                      lang=query.lang or "")


@app.get("/api/news/count", response_model=NewsCount, tags=["news"], summary="Кількість новин",
         description=NEWS_COUNT_DOC)
async def news_count(store: StoreDep) -> NewsCount:
    """Лише число — без завантаження самих новин."""
    return NewsCount(count=store.count())


@app.get("/api/news/stats", response_model=Stats, tags=["news"], summary="Статистика новин",
         description=NEWS_STATS_DOC)
async def news_stats(store: StoreDep) -> Stats:
    """Скільки новин у кожній категорії, мові й джерелі."""
    return Stats(total=store.count(), **store.stats())


@app.post("/api/scrape", response_model=ScrapeReport, tags=["scrape"], summary="Зібрати новини",
          description=SCRAPE_DOC)
async def scrape(request: ScrapeRequest, store: StoreDep, scrapers: ScrapersDep) -> ScrapeReport:
    """Завантажує сторінки (або знімок), перевіряє кожну новину моделлю `NewsItem`, зберігає нові.

    `request` уже перевірений: тіло, що не пройшло `ScrapeRequest`, отримало 422 і сюди не дійшло.
    """
    # 1. Сирі новини: зі збереженого знімка або з сайту.
    if request.source == "snapshot":
        outcome = ScrapeOutcome(pages=[], news=load_snapshot(), total_time=0.0)
    else:
        pages = [str(url) for url in request.pages] if request.pages else None
        outcome = await scrapers[request.mode](pages)

    # 2. Перевірка: RawNews → NewsItem; погані — у rejected з причиною.
    valid, rejected = validate_news(outcome.news)

    # 3. Збереження: новини з тим самим url вдруге не додаються.
    saved = store.add_many(valid)

    # 4. Звіт за моделлю ScrapeReport.
    return ScrapeReport(
        source=request.source, mode=request.mode, total_time=outcome.total_time, pages=outcome.pages,
        news_found=len(outcome.news), news_valid=len(valid), news_saved=saved, news_total=store.count(),
        rejected=[f"{r.raw['url']}: {'; '.join(r.errors)}" for r in rejected[:5]],
    )


@app.delete("/api/news", response_model=DeleteResult, tags=["news"], summary="Видалити всі новини",
            description=DELETE_ALL_NEWS_DOC)
async def delete_all_news(store: StoreDep) -> DeleteResult:
    """Очищає сховище й повертає, скільки новин було. Скасувати не можна."""
    return DeleteResult(deleted=store.clear())
