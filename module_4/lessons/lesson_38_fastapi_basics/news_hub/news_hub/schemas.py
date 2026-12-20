"""Моделі запитів і відповідей HTTP API — контракт між клієнтом і сервером.

Кожен ендпоінт має модель на вході (параметри або тіло) і модель на виході (`response_model`):

| Ендпоінт                | Вхід                    | Вихід            |
|-------------------------|-------------------------|------------------|
| `GET /health`           | —                       | `HealthStatus`   |
| `GET /api/news`         | `NewsQuery` (параметри) | `list[NewsItem]` |
| `GET /api/news/count`   | —                       | `NewsCount`      |
| `GET /api/news/stats`   | —                       | `Stats`          |
| `POST /api/scrape`      | `ScrapeRequest` (тіло)  | `ScrapeReport`   |
| `DELETE /api/news`      | —                       | `DeleteResult`   |

Навіщо моделі навіть для `{"count": 168}`:
- FastAPI перевіряє вхід за моделлю: неправильний запит → `422`, ендпоінт навіть не викликається;
- FastAPI віддає рівно ті поля, що описані у моделі, — зайве не «протече» у відповідь;
- зі схем моделей будується `/openapi.json`, а з нього — Swagger (`/docs`), ReDoc і клієнти.
  Docstring класу стає описом схеми, `Field(description=...)` — описом поля, `examples` — прикладом у Swagger.

Модель новини `NewsItem` — у `models.py` (крок 1), тут її не дублюємо.
"""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, field_validator

from .scraper import PageResult


# ---------------------------------------------------------------------------
# GET /health
# ---------------------------------------------------------------------------

class HealthStatus(BaseModel):
    """Відповідь `GET /health`: сервер запущений і приймає запити."""

    # Literal["ok"]: інших значень сервер не повертає. Не відповів зовсім — сервер не працює.
    status: Literal["ok"] = Field("ok", description="завжди `ok`, якщо сервер відповів", examples=["ok"])


# ---------------------------------------------------------------------------
# GET /api/news — параметри запиту однією моделлю
# ---------------------------------------------------------------------------

class NewsQuery(BaseModel):
    """Фільтри й пагінація `GET /api/news`: `?lang=uk&category=Новини&skip=20&limit=20`.

    Модель підключена як `Annotated[NewsQuery, Query()]`: кожне поле — окремий параметр URL.
    """

    # extra="forbid": параметр з помилкою в назві (`?lnag=uk`) → 422, а не тихо проігнорований фільтр.
    model_config = ConfigDict(extra="forbid")

    # Пагінація: skip ≥ 0, 1 ≤ limit ≤ 1000. `limit=0` чи `limit=5000` → 422.
    skip: int = Field(0, ge=0, description="скільки новин пропустити: для наступних сторінок", examples=[0, 20])
    limit: int = Field(50, ge=1, le=1000, description="скільки новин віддати (1–1000)", examples=[5, 20])

    # Фільтри: порожній рядок / None — фільтр вимкнено. Кілька фільтрів — мають виконатись усі.
    category: str = Field("", description="розділ сайту; порожньо — усі", examples=["Новини", "Економіка"])
    source: str = Field("", description="домен без www; порожньо — усі", examples=["rbc.ua", "auto.rbc.ua"])
    # Literal: `lang=en` → 422 зі списком дозволених значень.
    lang: Literal["uk", "ru"] | None = Field(None, description="мова новини; не задано — усі", examples=["uk"])


# ---------------------------------------------------------------------------
# GET /api/news/count
# ---------------------------------------------------------------------------

class NewsCount(BaseModel):
    """Відповідь `GET /api/news/count`: скільки новин зараз у сховищі."""

    count: int = Field(ge=0, description="кількість новин у сховищі", examples=[168])


# ---------------------------------------------------------------------------
# GET /api/news/stats
# ---------------------------------------------------------------------------

class Stats(BaseModel):
    """Відповідь `GET /api/news/stats`: розподіл новин у сховищі.

    Словники відсортовані від найбільшої групи до найменшої. Порожнє сховище → `total: 0` і порожні словники.
    """

    total: int = Field(ge=0, description="усього новин", examples=[168])
    category: dict[str, int] = Field(description="категорія → кількість новин",
                                     examples=[{"Новини": 120, "Економіка": 30, "Політика": 18}])
    lang: dict[str, int] = Field(description="мова → кількість новин", examples=[{"uk": 150, "ru": 18}])
    source: dict[str, int] = Field(description="джерело (домен) → кількість новин",
                                   examples=[{"rbc.ua": 160, "auto.rbc.ua": 8}])


# ---------------------------------------------------------------------------
# POST /api/scrape — тіло запиту і звіт
# ---------------------------------------------------------------------------

class ScrapeRequest(BaseModel):
    """Тіло `POST /api/scrape`: звідки і як зібрати новини. Усі поля необов'язкові: `{}` — живий збір."""

    # Приклади для Swagger: кнопка «Try it out» підставить перший.
    model_config = ConfigDict(json_schema_extra={"examples": [
        {"source": "snapshot"},
        {"source": "live", "mode": "async"},
        {"source": "live", "mode": "sequential", "pages": ["https://www.rbc.ua/ukr/news/"]},
    ]})

    # Literal замість рядка з regex: невідоме значення → 422 зі списком дозволених.
    source: Literal["live", "snapshot"] = Field(
        "live", description="`live` — сторінки rbc.ua (потрібна мережа); `snapshot` — збережений знімок, без мережі")
    mode: Literal["async", "sequential"] = Field(
        "async", description="`async` — сторінки одночасно; `sequential` — по черзі. Лише для `live`")
    # HttpUrl: «не адреса» → 422. max_length=20: більше 20 сторінок → 422.
    pages: list[HttpUrl] | None = Field(
        None, max_length=20, description="свої сторінки rbc.ua (до 20); не задано — стандартний список",
        examples=[["https://www.rbc.ua/ukr/news/", "https://www.rbc.ua/ukr/economic/"]])

    @field_validator("pages")
    @classmethod
    def only_rbc(cls, pages: list[HttpUrl] | None) -> list[HttpUrl] | None:
        """Сервер не ходить на довільні адреси на прохання клієнта: лише rbc.ua і його піддомени."""
        for url in pages or []:
            if not (url.host or "").endswith("rbc.ua"):
                raise ValueError(f"сервер завантажує лише сторінки rbc.ua, а не {url.host}")
        return pages


class ScrapeReport(BaseModel):
    """Відповідь `POST /api/scrape`: що зібрано, що перевірено, що збережено.

    Лічильники завжди в порядку `news_found ≥ news_valid ≥ news_saved`:
    знайдено → пройшли перевірку `NewsItem` → нових (без тих, що вже були у сховищі).
    """

    # Параметри збору — повторюють запит, щоб звіт читався сам по собі.
    source: Literal["live", "snapshot"] = Field(description="звідки зібрано: `live` — сайт; `snapshot` — знімок")
    mode: Literal["async", "sequential"] = Field(description="`async` — сторінки одночасно; `sequential` — по черзі")
    total_time: float = Field(ge=0, description="скільки секунд тривав збір; для `snapshot` — 0", examples=[1.42])

    # Сторінка, що не завантажилась, — не помилка запиту: її помилка тут, у `pages[].error`.
    pages: list[PageResult] = Field(description="кожна сторінка: час, кількість новин, помилка; для `snapshot` — []")

    # Лічильники шляху даних: HTML → RawNews → NewsItem → сховище.
    news_found: int = Field(ge=0, description="усього новин на сторінках (без дублікатів за url)", examples=[168])
    news_valid: int = Field(ge=0, description="пройшли перевірку `NewsItem`", examples=[168])
    news_saved: int = Field(ge=0, description="нових у сховищі; повторний збір → 0", examples=[168])
    news_total: int = Field(ge=0, description="у сховищі після збору", examples=[168])

    # Новина, що не пройшла перевірку, не губиться мовчки: «url: поле: причина».
    rejected: list[str] = Field(description="перші 5 відхилених новин: `url: поле: причина`",
                                examples=[["https://www.rbc.ua/ukr/news/x.html: title: String should have at least "
                                           "10 characters"]])


# ---------------------------------------------------------------------------
# DELETE /api/news
# ---------------------------------------------------------------------------

class DeleteResult(BaseModel):
    """Відповідь `DELETE /api/news`: скільки новин видалено. Скасувати видалення не можна."""

    deleted: int = Field(ge=0, description="скільки новин було у сховищі перед видаленням", examples=[168])
