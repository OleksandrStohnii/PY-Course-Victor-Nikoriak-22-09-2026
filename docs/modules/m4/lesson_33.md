# Урок 33. REST API: від проблеми до власного API

В уроці 32 ми були **клієнтом**: надсилали запити до чужого API. Сьогодні пройдемо весь шлях **від проблеми до рішення**:

- нам потрібні дані, яких у нас немає (курс валют, координати міст, прогноз, схід сонця), — беремо їх із **чужих** безкоштовних API;
- нашим даним потрібні програми, яких ми не писали (скрипти, звіти, боти, сервіси інших команд), — даємо їм **свій** API;
- і зводимо все разом: наш API віддає **збагачений** результат — свої телеграми плюс дані з трьох чужих API.

Порядок важливий. **FastAPI з'явиться лише в розділі 5 — як інструмент.** Спершу розберемося, що таке API саме по собі: звертаємось до чужих, проєктуємо свій на папері за домовленостями REST і перевіряємо дизайн звичайною функцією без фреймворку. Дані справжні і лежать у базі SQLite, а кожен ендпоінт робить до неї SQL-запит.

Коли дійдемо до коду, для кожного ендпоінта повторюємо один цикл: **пишемо** → **звертаємось** (браузер, `requests`, `curl`, `/docs`) → **дивимось** на код і тіло відповіді.

**Ноутбук заняття:** [Відкрити вправи в Colab](https://colab.research.google.com/github/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_4/lessons/lesson_33_rest_api_design/note_lesson_33_rest_student.ipynb){ .md-button .md-button--primary } [Переглянути розв’язки](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_4/lessons/lesson_33_rest_api_design/note_lesson_33_rest.ipynb){ .solutions-link } — сервер запускається прямо в ноутбуці.

**Презентація уроку:** файл `Від проблеми до API.html` у папці уроку. **Як усе запустити:** [`README.md`](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_4/lessons/lesson_33_rest_api_design/README.md).

Готовий код усіх ендпоінтів в одному файлі: [`stations_api.py`](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_4/lessons/lesson_33_rest_api_design/stations_api.py).

**Що потрібно з попередніх уроків:** словники й функції, SQL: `SELECT`, `INSERT`, `UPDATE`, `DELETE` (урок 30), `requests` і статус-коди (урок 32).

**Після уроку ти зможеш:**

- пояснити, яку проблему розв'язує API і чому парсити HTML-сторінку — погана ідея;
- прочитати документацію чужого API і звернутися до нього з `requests`: погода, фінанси (НБУ, ПриватБанк, Frankfurter, CoinGecko), свята, книжки, GitHub, Вікіпедія;
- пояснити, що спільного між API бібліотеки Python (`json.dumps`) і веб-API, і написати власну міні-бібліотеку над чужим API;
- зібрати з кількох API аналіз із графіками й картою (житло в Європі: Eurostat + НБУ);
- пояснити, що таке REST API, **не згадуючи жодного фреймворку**: ресурси, методи, коди, контракт;
- спроєктувати API на папері: метод, адреса, що відбувається в базі, коди успіху й помилок;
- написати ендпоінт для кожного методу (`GET`, `POST`, `PATCH`, `DELETE`), який робить SQL-запит до бази;
- взяти дані з адреси (`/stations/33345`), з частини після `?` (`?hour=12`) і з тіла запиту (JSON);
- відповісти клієнту правильним кодом: `200`, `201`, `204`, `404`, `409`;
- звернутися до кожного ендпоінта з браузера, `requests`, `curl` і `/docs`;
- за кодом помилки (`404`, `405`, `422`, `500`, `502`) зрозуміти, що саме не так із запитом;
- зробити ендпоінт, який сам звертається до чужих API і віддає збагачений результат;
- написати іншу програму — скрипт чи звіт у pandas — яка користується твоїм API.

## Де читати в книзі { #book }

Цей урок — **огляд**. Повний шлях FastAPI веде книга [News Hub: FastAPI Zero to Hero](https://nikoriakviktor.github.io/news_hub/tutorials/) — для цього уроку це крок 0 Zero to Hero і частина I довідника. Для кожної теми уроку нижче: **практика** — крок маршруту, де ти збираєш той самий код; **як працює** — розділ довідника книги, де пояснено, що відбувається всередині.

| Тема уроку | Практика: Zero to Hero | Як працює: довідник | Що там пояснено |
|---|---|---|---|
| Що таке API, клієнт і сервер | [0 · Клієнт, сервер і план](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/)<br>[0 · Перший API на 13 рядків](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/first_app/) | [Які бувають API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/api_styles/) | навіщо API, перший сервер, REST vs GraphQL vs RPC |
| REST: ідея і дизайн | — | [Принципи REST](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/rest_principles/)<br>[Колекції і пагінація](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/collections/)<br>[Формат помилок](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/errors/)<br>[Версіонування](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/versioning/) | ресурси й адреси, фільтри й пагінація, єдиний формат помилок, v1 → v2 |
| Наш API: архітектура meteo | — | [Архітектура meteo_api](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/meteo_architecture/)<br>[Кейс: API v1 → v2](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/legacy_case/) | як розкладено код REST-сервісу, еволюція API без поломки клієнтів |

**Порядок читання після уроку:**

1. [Крок 0. Що таке API](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/) → [Перевір себе](https://nikoriakviktor.github.io/news_hub/tutorials/00_first_api/readiness/)
2. [Частина I. HTTP і дизайн REST API](https://nikoriakviktor.github.io/news_hub/01_http_and_rest/)

### А як це в Django

Та сама задача в Django-проєкті нотаток (книга [Notes Chat App](https://nikoriakviktor.github.io/notes_chat_app/tutorials/)). «—» означає, що окремого розділу в Django-книзі немає.

| Тема уроку | У Django | Де читати (книга Django) |
|---|---|---|
| REST API | Django REST Framework: `ModelViewSet` + router дають ті самі ресурси й методи | [REST API: DRF](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/drf_rest_api_full/) |
| Пагінація, фільтри, формат помилок | DRF: `pagination_class`, `filter_backends`, помилки валідації — `400` з `{"поле": [...]}` | [DRF](https://nikoriakviktor.github.io/notes_chat_app/06_application_architecture/drf_rest_api_full/) |
| База SQLite під API | Django ORM + міграції замість ручного SQL | [Django ORM](https://nikoriakviktor.github.io/notes_chat_app/03_database_and_orm/django_orm_full/) |

Повна таблиця відповідностей — [Від Django до FastAPI](https://nikoriakviktor.github.io/news_hub/reference/django_to_fastapi/#urls-views) у книзі FastAPI.


## План уроку { #plan }

| Крок | Що робимо | Розділ |
|---|---|---|
| **Проблема** | нам потрібні чужі дані, а нашим даним — чужі програми | 1 |
| **Ми — клієнт** | звертаємось до чужих безкоштовних API: погода (Open-Meteo, Sunrise-Sunset), фінанси (НБУ, ПриватБанк, Frankfurter, CoinGecko), свята, книжки, GitHub, Вікіпедія | 2.1–2.6 |
| **API бібліотек Python** | `json`, `requests`, власна міні-бібліотека `NbuClient`; `yfinance`, `PyGithub` та інші обгортки | 2.7 |
| **Міні-дослідження** | житло в Європі очима українця: індекс цін Eurostat + курси НБУ → таблиця, два графіки й карта | 2.8 |
| **Наші дані** | справжні телеграми 12 метеостанцій України в базі SQLite | 3 |
| **Ідея і дизайн REST API** | адреси, методи, коди; проєктуємо на папері; API як звичайна функція — **без фреймворку** | 4 |
| **Від дизайну до коду** | запускаємо сервер FastAPI | 5 |

Далі кожен рядок дизайну стає ендпоінтом. Для кожного — той самий цикл: **пишемо** → **звертаємось** (браузер, `requests`, `curl`, `/docs`) → **дивимось** на код і тіло відповіді.

| Метод | Адреса нашого API | Що робить | SQL | Розділ |
|---|---|---|---|---|
| `GET` | `/hello` | перевірка, що сервер живий | — | 6 |
| `GET` | `/stations` | список станцій | `SELECT` | 7 |
| `GET` | `/stations/{station_id}` | одна станція | `SELECT ... WHERE` | 8 |
| `GET` | `/stations/{station_id}/observations?hour=12` | спостереження станції, з фільтром | `SELECT ... WHERE ... AND` | 9 |
| `POST` | `/stations` | створити станцію | `INSERT` | 10 |
| `PATCH` | `/stations/{station_id}` | змінити станцію | `UPDATE` | 11 |
| `DELETE` | `/stations/{station_id}` | видалити станцію | `DELETE` | 12 |
| `GET` | `/stations/{station_id}/summary` | **збагачений результат:** наші дані + три чужі API | `SELECT` + чужі API | 13 |
| — | скрипт попереджень, звіт у pandas, клієнт на JavaScript | **інші програми** користуються нашим API | — | 14 |
| `GET` | `/stations/{station_id}/latest` | останнє спостереження | | **Задача 1** |
| `POST` | `/stations/{station_id}/observations` | додати спостереження | | **Задача 2** |
| — | клієнт-функція на `requests` | звіт по станції | | **Задача 3** |
| — | функція до API якості повітря | ще один чужий API | | **Задача 4** |

## 0. Словник на одну хвилину

| Слово | Що означає | Приклад |
|---|---|---|
| **API** | набір адрес, на які програма може надіслати запит і отримати дані | наш метеосервіс |
| **ендпоінт** | одна пара «метод + адреса» і те, що сервер на неї відповідає | `GET /stations` → список станцій |
| **запит** | що надсилає клієнт: метод, адреса, іноді тіло (JSON) | `GET /stations/33345` |
| **відповідь** | що повертає сервер: статус-код і тіло | `200` і `{"id": 33345, "name": "Київ", ...}` |
| **сервер** | програма, що чекає на запити і відповідає | сервер НБУ, наш метеосервіс |
| **клієнт** | програма, що надсилає запити | браузер, `requests`, `curl`, скрипт, бот, інший сервіс |
| **чужий API** | API іншої організації, до якого звертаємося ми | НБУ, Open-Meteo |
| **збагачення** | до своїх даних додати дані з інших джерел | телеграма + координати + прогноз + схід сонця |

| **REST** | звички, за якими називають адреси й обирають методи та коди | `GET /stations/33345` |
| **контракт** | опис API: які адреси, методи, параметри й відповіді | таблиця в розділі 4.3 |

## 1. Проблема: нам потрібні чужі дані, а нашим даним — чужі програми { #problem }

### 1.1 Ситуація

У нас є справжні телеграми 12 метеостанцій: температура, тиск, вітер. Але колеги питають те, чого в телеграмах **немає**:

| Хто питає | Що хоче | Є в наших телеграмах? |
|---|---|---|
| диспетчер | координати й населення міста, щоб поставити станцію на карту | ❌ |
| синоптик | що каже прогнозна модель **зараз** і чи збігається це з виміряним | ❌ |
| дорожня служба | о котрій сьогодні світанок і захід, скільки триває день | ❌ |
| бухгалтерія | курс євро, щоб порахувати ціну нової станції в гривнях | ❌ |

### 1.2 Наївне рішення і чому воно погане

**«Подивлюся на сайті й перепишу».** Для 12 станцій щодня — година ручної роботи і гарантовані одруківки.

**«Хай програма завантажить сторінку сайту й вирізає число з HTML».** Сторінка зроблена для людей. Дизайнер переставить блок — і програма мовчки бере не те число або падає. До того ж сайти часто забороняють так робити.

### 1.3 Рішення: API

Організації, у яких є ці дані, **вже віддають їх програмам**: є адреса, ти надсилаєш запит з параметрами і отримуєш JSON. Це і є API. Ми вже так робили в уроці 32 з `requests`: тут ми **клієнт**.

А тепер дзеркальна ситуація. Наші телеграми потрібні **іншим програмам**: скрипту, що шле попередження про мороз; аналітику з pandas; Telegram-боту; сервісу дорожньої служби. Вони не можуть відкрити нашу базу `meteo.db`: вони на інших комп'ютерах і бувають написані іншими мовами. Їм потрібен **наш** API. Тут ми **сервер**.

```
   ЧУЖІ API (ми — клієнт)            НАШ СЕРВІС                      НАШІ КЛІЄНТИ (інші програми)
   НБУ: курс валют        ─┐                                       ┌─▶ скрипт «попередження про мороз»
   Open-Meteo: координати ─┼─▶  телеграми + чужі дані  ─▶  наш API ─┼─▶ звіт у pandas / CSV
   Open-Meteo: прогноз    ─┤     = збагачений результат             ├─▶ Telegram-бот, інший сервіс
   Sunrise-Sunset: сонце  ─┘                                       └─▶ карта, ноутбук, curl
```

**План уроку:**

1. розділ 2 — ми **клієнт** чужих API: погода, фінанси, календар, книжки, GitHub, Вікіпедія; і API бібліотек Python;
2. розділ 3 — **наші дані**: справжні телеграми в базі SQLite;
3. розділ 4 — **що таке REST API і як його проєктують**, ще без жодного фреймворку;
4. розділи 5–12 — записуємо цей дизайн на **FastAPI** і звертаємось до кожного ендпоінта;
5. розділ 13 — наш API сам ходить до чужих і віддає **збагачений** результат;
6. розділ 14 — **інші програми** користуються нашим API.

## 2. Чужі API: як до них звертатися { #foreign }

Чотири безкоштовні API без ключа й реєстрації:

| API | Що дає | Документація | Приклад адреси (відкрий у браузері) |
|---|---|---|---|
| **НБУ** | офіційний курс валют | [bank.gov.ua/ua/open-data/api-dev](https://bank.gov.ua/ua/open-data/api-dev) | [`…/exchange?valcode=EUR&json`](https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=EUR&json) |
| **Open-Meteo Geocoding** | координати, область, населення міста | [open-meteo.com/en/docs/geocoding-api](https://open-meteo.com/en/docs/geocoding-api) | [`…/search?name=Львів&count=1&language=uk`](https://geocoding-api.open-meteo.com/v1/search?name=Львів&count=1&language=uk&countryCode=UA) |
| **Open-Meteo Forecast** | погода зараз і прогноз за моделлю | [open-meteo.com/en/docs](https://open-meteo.com/en/docs) | [`…/forecast?latitude=49.84&longitude=24.02&current=temperature_2m`](https://api.open-meteo.com/v1/forecast?latitude=49.84&longitude=24.02&current=temperature_2m) |
| **Sunrise-Sunset** | схід і захід сонця, тривалість дня | [sunrise-sunset.org/api](https://sunrise-sunset.org/api) | [`…/json?lat=49.84&lng=24.02&formatted=0`](https://api.sunrise-sunset.org/json?lat=49.84&lng=24.02&formatted=0) |

**Шість питань до документації будь-якого API:**

1. **Базова адреса** — куди слати запит (`https://api.open-meteo.com/v1/forecast`).
2. **Метод** — найчастіше `GET`.
3. **Параметри** — які обов'язкові, які ні (`latitude`, `longitude`, `current=...`).
4. **Ключ** — чи треба реєструватися (у цих чотирьох — ні).
5. **Відповідь** — які поля і в яких одиницях (°C, км/год чи м/с?).
6. **Ліміти** — як часто можна питати (не роби сотні запитів за секунду).

Схема звернення завжди та сама:

```python
response = requests.get(БАЗОВА_АДРЕСА, params={...}, timeout=10)   # timeout — не чекати вічно
response.raise_for_status()                                         # 4xx/5xx → одразу помилка
data = response.json()                                              # JSON → словник/список
```

### 2.1 НБУ: курс валют

**Питання:** нова метеостанція коштує 1 200 євро. Скільки це в гривнях за курсом НБУ на сьогодні?

```python
import requests

response = requests.get(
    "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange",
    params={"valcode": "EUR", "json": ""},   # "json" без значення — так просить документація НБУ
    timeout=10,
)
response.raise_for_status()
print(response.url)       # адреса, яку зібрав requests
print(response.json())    # список з одним словником
```

```
https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=EUR&json=
[{'r030': 978, 'txt': 'Євро', 'rate': 49.0608, 'cc': 'EUR', 'exchangedate': '04.12.2026', 'special': None}]
```

Відповідь — **список** з одним словником. Курс лежить у полі `rate`, дата — у `exchangedate`. Беремо `[0]` і потрібне поле:

```python
eur = response.json()[0]
price_eur = 1200
print(f"Курс НБУ на {eur['exchangedate']}: 1 EUR = {eur['rate']} грн")
print(f"Станція за {price_eur} EUR коштує {price_eur * eur['rate']:,.2f} грн")
```

```
Курс НБУ на 04.12.2026: 1 EUR = 49.0608 грн
Станція за 1200 EUR коштує 58,872.96 грн
```

### 2.2 Open-Meteo Geocoding: де це місто?

**Питання:** у нас є лише назва станції («Львів»). Де вона на карті і скільки там людей?

Спершу дивимось на сиру відповідь, щоб знайти потрібні поля:

```python
response = requests.get(
    "https://geocoding-api.open-meteo.com/v1/search",
    params={"name": "Львів", "count": 1, "language": "uk", "countryCode": "UA"},
    timeout=10,
)
response.raise_for_status()
place = response.json()["results"][0]
print(place)
```

```
{'id': 702550, 'name': 'Львів', 'latitude': 49.83826, 'longitude': 24.02324, 'elevation': 284.0, 'feature_code': 'PPLA', 'country_code': 'UA', 'admin1_id': 702549, 'admin2_id': 12189514, 'admin3_id': 13665176, 'timezone': 'Europe/Kyiv', 'population': 717273, 'country_id': 690791, 'country': 'Україна', 'admin1': 'Львівська Область', 'admin2': 'Lvivskyi Raion', 'admin3': 'Львівська територіальна громада'}
```

Полів багато, нам потрібні чотири: `latitude`, `longitude`, `admin1` (область), `population`. Загортаємо звернення у **функцію**, щоб далі просто писати `geocode("Київ")`.

🔮 Що буде, якщо в назві одруківка («Лввів»)? Геокодер поверне відповідь **без** ключа `results`. Тому беремо його через `.get()` і в такому разі повертаємо `None`.

```python
def geocode(name):
    """Назва міста → координати, область, населення (Open-Meteo Geocoding). Не знайшли → None."""
    response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": name, "count": 1, "language": "uk", "countryCode": "UA"},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("results")
    if not results:
        return None
    place = results[0]
    return {"latitude": place["latitude"], "longitude": place["longitude"],
            "region": place.get("admin1"), "population": place.get("population")}


print(geocode("Львів"))
print(geocode("Лввів"))
```

```
{'latitude': 49.83826, 'longitude': 24.02324, 'region': 'Львівська Область', 'population': 717273}
None
```

### 2.3 Open-Meteo Forecast: що каже модель зараз?

**Питання:** яка зараз температура, вологість і вітер у цій точці за прогнозною моделлю?

У параметрі `current` перелічуємо через кому, що хочемо. `wind_speed_unit=ms` — вітер у м/с, як у наших телеграмах (за замовчуванням Open-Meteo дає км/год, це видно в `current_units`).

```python
response = requests.get(
    "https://api.open-meteo.com/v1/forecast",
    params={"latitude": 49.84, "longitude": 24.02,
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
            "wind_speed_unit": "ms", "timezone": "Europe/Kyiv"},
    timeout=10,
)
response.raise_for_status()
data = response.json()
print(data["current"])
print(data["current_units"])   # одиниці: завжди перевіряй!
```

```
{'time': '2026-12-04T07:30', 'interval': 900, 'temperature_2m': 0.5, 'relative_humidity_2m': 95, 'wind_speed_10m': 2.6}
{'time': 'iso8601', 'interval': 'seconds', 'temperature_2m': '°C', 'relative_humidity_2m': '%', 'wind_speed_10m': 'm/s'}
```

```python
def current_weather(latitude, longitude):
    """Погода «зараз» за прогнозною моделлю (Open-Meteo Forecast)."""
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={"latitude": latitude, "longitude": longitude,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
                "wind_speed_unit": "ms", "timezone": "Europe/Kyiv"},
        timeout=10,
    )
    response.raise_for_status()
    current = response.json()["current"]
    return {"time": current["time"], "temperature": current["temperature_2m"],
            "humidity": current["relative_humidity_2m"], "wind_speed": current["wind_speed_10m"]}


print(current_weather(49.84, 24.02))
```

```
{'time': '2026-12-04T07:30', 'temperature': 0.5, 'humidity': 95, 'wind_speed': 2.6}
```

### 2.4 Sunrise-Sunset: світловий день

**Питання:** о котрій сьогодні схід і захід сонця і скільки годин триває день?

Зверни увагу: тут параметри звуться `lat` і `lng`, а не `latitude` і `longitude`. **У кожного API свої назви, і їх беремо з документації, а не вгадуємо.** `formatted=0` — час у форматі ISO, `day_length` — тривалість дня в секундах.

```python
def sun_times(latitude, longitude):
    """Схід, захід сонця і тривалість дня сьогодні (Sunrise-Sunset)."""
    response = requests.get(
        "https://api.sunrise-sunset.org/json",
        params={"lat": latitude, "lng": longitude, "formatted": 0, "tzid": "Europe/Kyiv"},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json()["results"]
    return {"sunrise": results["sunrise"][11:16],        # '2026-12-04T08:03:12+02:00' → '08:03'
            "sunset": results["sunset"][11:16],
            "day_length_hours": round(results["day_length"] / 3600, 1)}


print(sun_times(49.84, 24.02))
```

```
{'sunrise': '08:03', 'sunset': '16:24', 'day_length_hours': 8.3}
```

### 2.5 Склеюємо три API: перший збагачений результат

Відповідь одного API — вхід для наступного: **назва → (геокодер) → координати → (прогноз, сонце)**.

```python
place = geocode("Львів")
card = {
    "city": "Львів",
    "location": place,
    "forecast_now": current_weather(place["latitude"], place["longitude"]),
    "sun": sun_times(place["latitude"], place["longitude"]),
}
for key, value in card.items():
    print(f"{key:13} {value}")
```

```
city          Львів
location      {'latitude': 49.83826, 'longitude': 24.02324, 'region': 'Львівська Область', 'population': 717273}
forecast_now  {'time': '2026-12-04T07:30', 'temperature': 0.5, 'humidity': 95, 'wind_speed': 2.6}
sun           {'sunrise': '08:03', 'sunset': '16:24', 'day_length_hours': 8.3}
```

Три різні організації, три різні формати відповідей — і одна зрозуміла картка. Це **збагачення**: до того, що знаємо ми, додаємо те, що знають інші.

Але є проблема: кожна програма, якій потрібна така картка, мусить сама знати три чужі API, їхні параметри й одиниці. Краще, щоб це один раз зробив **наш** API, а клієнти просто питали нас. До цього ми дійдемо в розділі 13. А поки подивимось на API з зовсім інших тем — щоб побачити, що всі вони влаштовані однаково.

### 2.6 Ще вісім API: фінанси, календар, книжки, код, енциклопедія

Чотири API вище — про погоду й один курс. Щоб побачити **спільний шаблон**, подивимось на зовсім інші теми. Усі безкоштовні й без ключа.

| API | Тема | Що дає | Документація |
|---|---|---|---|
| **НБУ, курс на дату** | фінанси | офіційний курс за будь-який день | [bank.gov.ua/ua/open-data/api-dev](https://bank.gov.ua/ua/open-data/api-dev) |
| **ПриватБанк** | фінанси | готівковий курс: купівля і продаж | [api.privatbank.ua](https://api.privatbank.ua/#p24/exchange) |
| **Frankfurter** | фінанси | курси Європейського центробанку | [frankfurter.dev](https://frankfurter.dev/) |
| **CoinGecko** | фінанси | ціни криптовалют | [docs.coingecko.com](https://docs.coingecko.com/reference/simple-price) |
| **Nager.Date** | календар | державні свята країн | [date.nager.at/Api](https://date.nager.at/Api) |
| **Open Library** | книжки | пошук книжок і авторів | [openlibrary.org/dev/docs/api/search](https://openlibrary.org/dev/docs/api/search) |
| **GitHub** | код | репозиторії, зірки, issues | [docs.github.com/rest](https://docs.github.com/en/rest/repos/repos#get-a-repository) |
| **Вікіпедія** | знання | короткий зміст статті | [uk.wikipedia.org/api/rest_v1](https://uk.wikipedia.org/api/rest_v1/) |

Щоб не повторювати три рядки щоразу, напишемо маленьку функцію. Вона друкує **код і повну адресу** запиту: адресу можна скопіювати у браузер і побачити ту саму відповідь.

```python
def ask(url, params=None):
    """Запит до чужого API: надрукувати код і адресу, повернути дані (або None, якщо API відмовив)."""
    response = requests.get(url, params=params, timeout=15,
                            headers={"User-Agent": "py-course-lesson-33"})   # деякі API вимагають представитись
    print(response.status_code, response.url)
    if response.status_code != 200:      # наприклад, 429 — забагато запитів
        return None
    return response.json()
```

#### 💰 Фінанси 1. НБУ: курс на будь-яку дату

**Питання:** наскільки змінився долар від 23 лютого 2022 року до сьогодні?

Та сама адреса, що в 2.1, плюс параметр `date` у форматі `РРРРММДД`. Про формат дати каже документація, вгадати його не можна.

```python
NBU = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"

then = ask(NBU, {"valcode": "USD", "date": "20220223", "json": ""})[0]
now = ask(NBU, {"valcode": "USD", "json": ""})[0]

print(then["exchangedate"], then["rate"])
print(now["exchangedate"], now["rate"])
print(f"зміна: {now['rate'] / then['rate'] - 1:+.0%}")
```

```
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&date=20220223&json=
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=USD&json=
23.02.2022 28.9877
04.12.2026 45.3078
зміна: +56%
```

#### 💰 Фінанси 2. ПриватБанк: купівля і продаж

**Питання:** скільки банк заробляє на різниці між купівлею і продажем євро?

Зверни увагу на відповідь: числа приходять **рядками** (`"48.45000"`). Щоб рахувати, їх треба перетворити на `float`. Тип кожного поля — частина контракту API.

```python
rates = ask("https://api.privatbank.ua/p24api/pubinfo", {"exchange": "", "coursid": 5})
print(rates)

for rate in rates:
    buy, sale = float(rate["buy"]), float(rate["sale"])       # рядки → числа
    print(f"{rate['ccy']}: купівля {buy:.2f}, продаж {sale:.2f}, різниця {sale - buy:.2f} грн")
```

```
200 https://api.privatbank.ua/p24api/pubinfo?exchange=&coursid=5
[{'ccy': 'EUR', 'base_ccy': 'UAH', 'buy': '48.45000', 'sale': '49.45000'}, {'ccy': 'USD', 'base_ccy': 'UAH', 'buy': '44.90000', 'sale': '45.50000'}]
EUR: купівля 48.45, продаж 49.45, різниця 1.00 грн
USD: купівля 44.90, продаж 45.50, різниця 0.60 грн
```

#### 💰 Фінанси 3. Frankfurter: курси Європейського центробанку

**Питання:** скільки доларів, злотих і фунтів дають за одне євро?

Тут інші назви параметрів (`base`, `symbols`), а відповідь — **словник у словнику**, а не список.

```python
data = ask("https://api.frankfurter.dev/v1/latest", {"base": "EUR", "symbols": "USD,PLN,GBP"})
print(data)
for currency, rate in data["rates"].items():
    print(f"1 EUR = {rate} {currency}")
```

```
200 https://api.frankfurter.dev/v1/latest?base=EUR&symbols=USD%2CPLN%2CGBP
{'amount': 1.0, 'base': 'EUR', 'date': '2026-12-03', 'rates': {'GBP': 0.834, 'PLN': 4.4325, 'USD': 1.0827}}
1 EUR = 0.834 GBP
1 EUR = 4.4325 PLN
1 EUR = 1.0827 USD
```

#### 💰 Фінанси 4. CoinGecko: криптовалюти

**Питання:** скільки коштує біткоїн у доларах і гривнях?

У безкоштовного CoinGecko суворий **ліміт** запитів. Якщо питати занадто часто, він відповість `429 Too Many Requests`. Тому перевіряємо, чи прийшли дані.

```python
prices = ask("https://api.coingecko.com/api/v3/simple/price",
             {"ids": "bitcoin,ethereum", "vs_currencies": "usd,uah"})
if prices is None:
    print("CoinGecko просить зачекати — спробуй за хвилину")
else:
    for coin, price in prices.items():
        print(f"{coin}: {price['usd']:,} USD = {price['uah']:,} грн")
```

```
200 https://api.coingecko.com/api/v3/simple/price?ids=bitcoin%2Cethereum&vs_currencies=usd%2Cuah
bitcoin: 51,666 USD = 2,343,230 грн
ethereum: 1,566.67 USD = 71,054 грн
```

#### 🧩 Збагачення: три джерела — одна відповідь

**Питання:** наскільки курс у банку відрізняється від офіційного?

Жоден API окремо на це не відповідає. Беремо офіційний курс з НБУ і готівковий з ПриватБанку.

```python
official = {row["cc"]: row["rate"] for row in ask(NBU, {"json": ""})}          # усі валюти НБУ: {"USD": 45.07, ...}
cash = ask("https://api.privatbank.ua/p24api/pubinfo", {"exchange": "", "coursid": 5})

for rate in cash:
    code_ = rate["ccy"]
    sale = float(rate["sale"])
    print(f"{code_}: НБУ {official[code_]:.2f}, продаж у банку {sale:.2f}, націнка {sale / official[code_] - 1:+.1%}")
```

```
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?json=
200 https://api.privatbank.ua/p24api/pubinfo?exchange=&coursid=5
EUR: НБУ 49.06, продаж у банку 49.45, націнка +0.8%
USD: НБУ 45.31, продаж у банку 45.50, націнка +0.4%
```

#### 📅 Nager.Date: державні свята

**Питання:** коли найближчі вихідні свята в Україні?

Тут країна стоїть **у шляху** (`/NextPublicHolidays/UA`), а не після `?`. Заміни `UA` на `PL` — отримаєш свята Польщі. Це той самий прийом, що ми використаємо у своєму API: `/stations/33345`.

```python
holidays = ask("https://date.nager.at/api/v3/NextPublicHolidays/UA")
for holiday in holidays[:4]:
    print(holiday["date"], holiday["localName"])
```

```
200 https://date.nager.at/api/v3/NextPublicHolidays/UA
2026-12-25 Різдво Христове
2027-01-01 Новий Рік
2027-03-08 Міжнародний жіночий день
2027-05-01 День праці
```

#### 📚 Open Library: пошук книжок

**Питання:** які книжки про Python є в каталозі і коли вони вперше вийшли?

Параметри: `q` — що шукати, `limit` — скільки результатів, `fields` — які поля повернути. Відповідь містить і загальну кількість (`numFound`), і список `docs`.

```python
found = ask("https://openlibrary.org/search.json",
            {"q": "python programming", "limit": 3, "fields": "title,author_name,first_publish_year"})
print("усього знайдено:", found["numFound"])
for book in found["docs"]:
    print(book.get("first_publish_year"), "·", book["title"], "·", ", ".join(book.get("author_name", ["?"])))
```

```
200 https://openlibrary.org/search.json?q=python+programming&limit=3&fields=title%2Cauthor_name%2Cfirst_publish_year
усього знайдено: 2559
2016 · Core Python Programming · R. Nageswara Rao
2014 · Black Hat Python · Justin Seitz, Tim Arnold
2006 · Core Python programming · Wesley Chun
```

#### 🐙 GitHub: дані про репозиторій

**Питання:** скільки зірок у FastAPI і якою мовою він написаний?

Адреса `/repos/{власник}/{репозиторій}` — два параметри шляху підряд. А в **заголовках** відповіді GitHub чесно каже, скільки запитів у нас лишилось (без ключа — 60 на годину).

```python
response = requests.get("https://api.github.com/repos/fastapi/fastapi", timeout=15)
print(response.status_code, response.url)
if response.status_code == 200:
    repo = response.json()
    print(repo["full_name"], "·", repo["language"], "·", f"{repo['stargazers_count']:,} зірок")
print("лишилось запитів цієї години:", response.headers.get("X-RateLimit-Remaining"))
```

```
200 https://api.github.com/repos/fastapi/fastapi
fastapi/fastapi · Python · 105,238 зірок
лишилось запитів цієї години: 58
```

#### 📖 Вікіпедія: короткий зміст статті

**Питання:** що Вікіпедія каже про Львів одним абзацом?

Назва статті стоїть у шляху. Вікіпедія просить клієнта **представитись** заголовком `User-Agent` — наша функція `ask` це робить.

```python
article = ask("https://uk.wikipedia.org/api/rest_v1/page/summary/Львів")
print(article["title"], "—", article["description"])
print(article["extract"][:300], "…")
```

```
200 https://uk.wikipedia.org/api/rest_v1/page/summary/%D0%9B%D1%8C%D0%B2%D1%96%D0%B2
Львів — місто на заході України
Львів — місто на заході України, адміністративний центр Львівської області, Львівського району, Львівської міської громади, національно-культурний та освітньо-науковий осередок країни. Великий промисловий центр і транспортний вузол, вважається сучасною столицею Галичини та найбільшим містом на заход …
```

#### Що спільного і що різного

Ми звернулися до одинадцяти сервісів різних організацій. **Спільне** — те, заради чого ми це робили:

| Завжди однаково | |
|---|---|
| метод | `GET` — «дай дані» |
| адреса | базова адреса + шлях, який називає **річ**: `/exchange`, `/forecast`, `/repos/…`, `/page/summary/…` |
| уточнення | параметри після `?` або частина шляху |
| відповідь | код (`200`, `404`, `429`) і JSON |
| що всередині | **невідомо, і нам байдуже** — Java там чи Python, яка база |

**Різне** — те, що доводиться читати в документації кожного:

| Що | Приклади |
|---|---|
| назви параметрів | `valcode` (НБУ), `base` і `symbols` (Frankfurter), `ids` (CoinGecko), `q` (Open Library) |
| де стоїть параметр | після `?` (НБУ) чи у шляху (Nager: `/UA`, GitHub: `/fastapi/fastapi`) |
| форма відповіді | список (НБУ, Приват), словник (Frankfurter), словник зі списком усередині (Open Library) |
| типи | число `45.07` (НБУ) чи рядок `"45.50000"` (Приват) |
| формат дати | `20220223` у запиті і `23.02.2022` у відповіді (НБУ), `2026-12-25` (Nager) |
| ліміти | 60 на годину (GitHub), кілька на хвилину (CoinGecko) |
| вимоги | представитись у `User-Agent` (Вікіпедія) |

> **Висновок для нас як авторів.** Кожна «різниця» в цій таблиці — це хвилини, які клієнт витрачає на документацію. Коли проєктуватимемо свій API (розділ 4), будемо робити **передбачувано**: зрозумілі назви, числа числами, один формат дати.

🔮 **Передбач, потім перевір.** Що поверне НБУ, якщо попросити валюту, якої немає: `valcode=XXX`? Помилку `404`?

```python
print(ask(NBU, {"valcode": "XXX", "json": ""}))
```

```
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?valcode=XXX&json=
[]
```

`200` і порожній список. Для **пошуку** («усі курси з таким кодом») порожній список — чесна відповідь. Так само наш `GET /stations/33393/observations?hour=5` поверне `200` і `[]`, якщо о п'ятій спостережень не було. А от «дай **одну** конкретну річ, якої немає» — це `404`.

### 2.7 API є не лише в мережі: бібліотеки Python

Слово API ти вже чув і до уроку 32: «API бібліотеки `json`», «API pandas». Це **те саме поняття**. API бібліотеки — це її публічні функції й класи: що можна викликати, з якими аргументами і що повернеться.

Ти користуєшся ними щодня, не заглядаючи всередину:

```python
import json, math, statistics
from datetime import datetime

print(math.sqrt(2))                                        # як рахується корінь — не знаємо, і не треба
print(json.dumps({"city": "Львів", "t": -3.5}, ensure_ascii=False))
print(statistics.mean([1.0, -3.5, 4.0]))
print(datetime.fromisoformat("2026-12-01T12:00").strftime("%d.%m.%Y %H:%M"))
```

```
1.4142135623730951
{"city": "Львів", "t": -3.5}
0.5
01.12.2026 12:00
```

«Документація» такого API — підпис функції. Його можна спитати в самого Python:

```python
import inspect

print("json.dumps", inspect.signature(json.dumps))
print()
print(requests.get.__doc__[:200])
```

```
json.dumps (obj, *, skipkeys=False, ensure_ascii=True, check_circular=True, allow_nan=True, cls=None, indent=None, separators=None, default=None, sort_keys=False, **kw)

Sends a GET request.

    :param url: URL for the new :class:`Request` object.
    :param params: (optional) Dictionary, list of tuples or bytes to send
        in the query string for the :class:`Req
```

Порівняй API бібліотеки і веб-API — відмінність лише в тому, **як доставляється виклик**:

| | API бібліотеки | Веб-API |
|---|---|---|
| де живе код | у тому самому процесі, на твоєму комп'ютері | на чужому сервері |
| як викликати | `json.dumps(data, indent=2)` | `GET https://…/exchange?valcode=EUR` |
| «адреса» | ім'я функції: `json.dumps` | метод + шлях: `GET /exchange` |
| параметри | аргументи функції | параметри шляху, запиту, тіло |
| результат | значення, яке повертає `return` | код + JSON |
| помилка | виняток: `ValueError`, `KeyError` | код: `422`, `404` |
| документація | docs.python.org, `help()` | сторінка API, `/docs` |
| хто може викликати | лише Python-програма з цією бібліотекою | будь-яка програма будь-якою мовою |

Помилки теж схожі. Поганий вхід → бібліотека кидає виняток, веб-API повертає код:

```python
for text in ['{"t": 1}', '{"t": 1']:                        # другий рядок — зіпсований JSON
    try:
        print("ок:", json.loads(text))
    except json.JSONDecodeError as error:                    # у веб-API це був би код 422
        print("помилка:", error)

try:
    {"Київ": 1}["Львів"]
except KeyError as error:                                    # у веб-API це був би код 404
    print("немає ключа:", error)
```

```
ок: {'t': 1}
помилка: Expecting ',' delimiter: line 1 column 8 (char 7)
немає ключа: 'Львів'
```

#### Бібліотека як обгортка над веб-API

Багато бібліотек — це зручний Python-інтерфейс до **чужого веб-API**. Усередині вони роблять ті самі HTTP-запити, що й ми.

Сама `requests` — теж обгортка: над модулем `urllib` зі стандартної бібліотеки. Ось той самий запит до НБУ без `requests`:

```python
import urllib.request

with urllib.request.urlopen(NBU + "?valcode=EUR&json", timeout=15) as reply:      # адресу з параметрами склеюємо самі
    print(reply.status, json.loads(reply.read().decode("utf-8"))[0]["rate"])       # байти → текст → JSON самі
```

```
200 49.0608
```

Працює, але рутини більше. `requests.get(url, params=...)` і `.json()` ховають її за зручним API.

Зробимо ще один крок і напишемо **власну** міні-бібліотеку для НБУ. Після цього тому, хто нею користується, не треба знати ні адреси, ні назв параметрів, ні формату дати:

```python
class NbuClient:
    """Міні-бібліотека: Python-API до веб-API НБУ."""

    URL = "https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange"

    def rate(self, currency, day=None):
        """Курс валюти до гривні. day — дата 'РРРР-ММ-ДД' (без неї — сьогодні). Немає валюти → ValueError."""
        params = {"valcode": currency, "json": ""}
        if day:
            params["date"] = day.replace("-", "")            # формат НБУ ховаємо всередині
        response = requests.get(self.URL, params=params, timeout=15)
        response.raise_for_status()
        rows = response.json()
        if not rows:
            raise ValueError(f"НБУ не знає валюти {currency!r}")
        return rows[0]["rate"]

    def convert(self, amount, currency):
        """Сума у валюті → гривні."""
        return round(amount * self.rate(currency), 2)


nbu = NbuClient()
print(nbu.rate("EUR"))
print(nbu.rate("USD", day="2022-02-23"))
print(nbu.convert(1200, "EUR"), "грн")
try:
    nbu.rate("XXX")
except ValueError as error:
    print("помилка:", error)
```

```
49.0608
28.9877
58872.96 грн
помилка: НБУ не знає валюти 'XXX'
```

Ми щойно **спроєктували API**: вирішили, як називаються методи (`rate`, `convert`), які в них аргументи, що вони повертають і що буде при помилці. Порожній список НБУ ми перетворили на зрозумілий виняток.

Так само влаштовані справжні бібліотеки:

| Бібліотека (`pip install …`) | До якого веб-API звертається | Як виглядає виклик |
|---|---|---|
| `yfinance` | Yahoo Finance: котирування акцій | `yfinance.Ticker("AAPL").history(period="5d")` |
| `openmeteo-requests` | Open-Meteo | `client.weather_api(url, params=params)` |
| `PyGithub` | GitHub REST API | `Github().get_repo("fastapi/fastapi").stargazers_count` |
| `python-telegram-bot` | Telegram Bot API | `await bot.send_message(chat_id, "Мороз!")` |
| `boto3` | Amazon Web Services | `boto3.client("s3").list_buckets()` |
| `anthropic`, `openai` | API мовних моделей | `client.messages.create(model=..., messages=[...])` |
| `stripe` | платежі Stripe | `stripe.PaymentIntent.create(amount=1000, currency="uah")` |

Отже, **API — це будь-яка межа з правилами між двома шматками коду**:

```
твоя програма ──виклик функції──▶ бібліотека (yfinance, PyGithub, NbuClient)
                                       │
                                       └──HTTP-запит──▶ веб-API (Yahoo, GitHub, НБУ) ──SQL──▶ база даних
```

На кожній стрілці є контракт: що надіслати і що прийде у відповідь. Далі в уроці ми будуємо **праву** частину цієї схеми: веб-API з базою даних. Почнемо з даних.

### 2.8 Міні-дослідження: житло в Європі очима українця

Досі кожен API відповідав на одне маленьке питання. Тепер зберемо з кількох API **справжній аналіз** з графіками й картою.

**Питання.** Мільйони українців живуть у країнах Європи під тимчасовим захистом. Як із початку 2022 року змінилися ціни на житло там, де їх найбільше? І що це означає для людини, чиї заощадження — у гривні?

Жоден API окремо на це не відповідає. Потрібні три джерела:

| Що потрібно | Звідки | Документація |
|---|---|---|
| індекс цін на житло по країнах | **Eurostat**, набір `prc_hpi_q` | [опис набору](https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table), [опис API](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-detailed-guidelines/api-statistics) |
| скільки українців у кожній країні | **Eurostat**, набір `migr_asytpsm` | [опис набору](https://ec.europa.eu/eurostat/databrowser/view/migr_asytpsm/default/table) |
| курси валют до гривні на дві дати | **НБУ** (вже знаємо з 2.6) | [bank.gov.ua/ua/open-data/api-dev](https://bank.gov.ua/ua/open-data/api-dev) |

> **Що таке індекс цін.** Це не ціна квадратного метра, а число, яке показує **зміну**: 2015 рік = 100. Індекс 229 означає «на 129 % дорожче, ніж у 2015-му». Порівнювати індекси різних країн між собою не можна, а от **зміну** індексу — можна.

Графіки потребують двох бібліотек. У Colab вони вже є; на своєму комп'ютері клітинка поставить їх сама.

```python
import importlib.util, subprocess, sys

for package in ["pandas", "matplotlib", "plotly"]:
    if importlib.util.find_spec(package) is None:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", package], check=True)

import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
```

#### Крок 1. Читаємо відповідь Eurostat

Спершу один маленький запит, щоб побачити форму відповіді: індекс для Польщі за останні чотири квартали.

Адреса: `…/data/{код набору}`. Параметри — це **фільтри**: `geo` — країна, `unit=I15_Q` — індекс «2015 = 100», `purchase=TOTAL` — усе житло, `lastTimePeriod=4` — чотири останні періоди.

```python
EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"

raw = ask(EUROSTAT + "prc_hpi_q", {"format": "JSON", "geo": "PL", "unit": "I15_Q", "purchase": "TOTAL", "lastTimePeriod": 4})

print("назва:   ", raw["label"])
print("оновлено:", raw["updated"])
print("виміри:  ", raw["id"], "розміри:", raw["size"])
print("значення:", raw["value"])
print("час:     ", raw["dimension"]["time"]["category"]["index"])
```

```
200 https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/prc_hpi_q?format=JSON&geo=PL&unit=I15_Q&purchase=TOTAL&lastTimePeriod=4
назва:    House price index - quarterly data
оновлено: 2026-10-01T11:00:00+0200
виміри:   ['freq', 'purchase', 'unit', 'geo', 'time'] розміри: [1, 1, 1, 1, 4]
значення: {'0': 217.54, '1': 220.82, '2': 225.89, '3': 229.22}
час:      {'2025-Q3': 0, '2025-Q4': 1, '2026-Q1': 2, '2026-Q2': 3}
```

Це формат **JSON-stat**, і він не схожий на жоден із попередніх. Значення лежать окремо (`value`: номер → число), а підписи до них окремо (`dimension`). Значення №0 відповідає першому кварталу зі словника `time`, №1 — другому.

Коли вимірів кілька (країна × час), номер рахується як у таблиці, розгорнутій у рядок: спершу всі квартали першої країни, потім усі квартали другої. Це перебирає `itertools.product`.

Напишемо функцію, яка ховає цю незручність і повертає звичний **список словників**. Це та сама ідея, що з `NbuClient` у 2.7: незручний чужий формат один раз загортаємо у зручний свій.

```python
from itertools import product


def eurostat(dataset, **filters):
    """Набір даних Eurostat → список словників: [{"geo": "PL", "time": "2026-Q2", "value": 229.22}, ...]."""
    response = requests.get(EUROSTAT + dataset, params={"format": "JSON", **filters}, timeout=40)
    response.raise_for_status()
    data = response.json()

    # для кожного виміру — його коди в правильному порядку: [["PL", "DE"], ["2026-Q1", "2026-Q2"]]
    codes = [sorted(data["dimension"][name]["category"]["index"], key=data["dimension"][name]["category"]["index"].get)
             for name in data["id"]]

    rows = []
    for number, combination in enumerate(product(*codes)):       # усі поєднання: (PL, 2026-Q1), (PL, 2026-Q2), (DE, …)
        value = data["value"].get(str(number))                    # пропуски у відповіді просто відсутні
        if value is not None:
            rows.append({**dict(zip(data["id"], combination)), "value": value})
    return rows


for row in eurostat("prc_hpi_q", geo=["PL", "DE"], unit="I15_Q", purchase="TOTAL", lastTimePeriod=2):
    print(row)
```

```
{'freq': 'Q', 'purchase': 'TOTAL', 'unit': 'I15_Q', 'geo': 'DE', 'time': '2026-Q1', 'value': 153.1}
{'freq': 'Q', 'purchase': 'TOTAL', 'unit': 'I15_Q', 'geo': 'DE', 'time': '2026-Q2', 'value': 153.5}
{'freq': 'Q', 'purchase': 'TOTAL', 'unit': 'I15_Q', 'geo': 'PL', 'time': '2026-Q1', 'value': 225.89}
{'freq': 'Q', 'purchase': 'TOTAL', 'unit': 'I15_Q', 'geo': 'PL', 'time': '2026-Q2', 'value': 229.22}
```

#### Крок 2. Індекс цін на житло для всієї Європи

Довідник країн: код Eurostat → українська назва, трилітерний код для карти і валюта. Хорватія й Болгарія перейшли на євро за фіксованим курсом, тому рахуємо їх через євро.

```python
COUNTRIES = {
    "DE": ("Німеччина", "DEU", "EUR"), "PL": ("Польща", "POL", "PLN"), "CZ": ("Чехія", "CZE", "CZK"),
    "ES": ("Іспанія", "ESP", "EUR"), "IT": ("Італія", "ITA", "EUR"), "NL": ("Нідерланди", "NLD", "EUR"),
    "IE": ("Ірландія", "IRL", "EUR"), "AT": ("Австрія", "AUT", "EUR"), "BG": ("Болгарія", "BGR", "EUR"),
    "RO": ("Румунія", "ROU", "RON"), "SK": ("Словаччина", "SVK", "EUR"), "HU": ("Угорщина", "HUN", "HUF"),
    "PT": ("Португалія", "PRT", "EUR"), "FR": ("Франція", "FRA", "EUR"), "BE": ("Бельгія", "BEL", "EUR"),
    "LT": ("Литва", "LTU", "EUR"), "LV": ("Латвія", "LVA", "EUR"), "EE": ("Естонія", "EST", "EUR"),
    "FI": ("Фінляндія", "FIN", "EUR"), "SE": ("Швеція", "SWE", "SEK"), "DK": ("Данія", "DNK", "DKK"),
    "NO": ("Норвегія", "NOR", "NOK"), "HR": ("Хорватія", "HRV", "EUR"), "SI": ("Словенія", "SVN", "EUR"),
    "LU": ("Люксембург", "LUX", "EUR"), "CY": ("Кіпр", "CYP", "EUR"), "MT": ("Мальта", "MLT", "EUR"),
}

rows = eurostat("prc_hpi_q", geo=list(COUNTRIES), unit="I15_Q", purchase="TOTAL", sinceTimePeriod="2022-Q1")
hpi = pd.DataFrame(rows).pivot(index="time", columns="geo", values="value")     # рядки — квартали, стовпчики — країни
hpi = hpi.dropna(axis=1)                                                         # лише країни з повним рядом

FIRST, LAST = hpi.index[0], hpi.index[-1]
print(f"кварталів: {len(hpi)} ({FIRST} … {LAST}), країн: {hpi.shape[1]}")
hpi[["PL", "DE", "CZ", "ES"]].tail(4)
```

```
кварталів: 18 (2022-Q1 … 2026-Q2), країн: 27
geo          PL     DE     CZ      ES
time                                 
2025-Q3  217.54  153.7  249.0  184.06
2025-Q4  220.82  153.0  254.1  187.45
2026-Q1  225.89  153.1  259.3  194.06
2026-Q2  229.22  153.5  263.9  200.60
```

#### Крок 3. Де живуть українці

Другий набір Eurostat: кількість людей під тимчасовим захистом на кінець місяця. Фільтр `citizen="UA"` — громадяни України. Функція `eurostat` та сама: формат у всіх наборів однаковий.

Не всі країни встигли подати дані за останній місяць. Тому беремо три останні місяці і для кожної країни лишаємо найсвіжіше значення.

```python
rows = eurostat("migr_asytpsm", citizen="UA", sex="T", age="TOTAL", unit="PER", lastTimePeriod=3)

ukrainians = {}
for row in sorted(rows, key=lambda row: row["time"]):          # від старішого місяця до новішого:
    if row["geo"] in COUNTRIES:                                 # новіше значення перезаписує старіше
        ukrainians[row["geo"]] = row["value"]
MONTH = max(row["time"] for row in rows)

print(f"останній місяць: {MONTH}, країн: {len(ukrainians)}, разом: {sum(ukrainians.values()):,}")
for geo, count in sorted(ukrainians.items(), key=lambda item: -item[1])[:6]:
    print(f"{COUNTRIES[geo][0]:12} {count:>10,}")
```

```
останній місяць: 2026-10, країн: 27, разом: 4,352,930
Німеччина     1,271,510
Польща          846,095
Чехія           391,010
Іспанія         270,035
Румунія         223,745
Словаччина      150,640
```

#### Крок 4. Курси валют на дві дати

Індекс рахується в **місцевій** валюті: у Польщі — у злотих, у Чехії — у кронах. Гривня за цей час подешевшала, тож для людини з гривневими заощадженнями житло подорожчало сильніше, ніж каже індекс.

Беремо в НБУ курси на кінець першого й останнього кварталу. Запит без `valcode` повертає **всі валюти одразу** — два запити замість двадцяти.

```python
def quarter_end(quarter):
    """'2022-Q1' → '20220331' (формат дати НБУ)."""
    year, number = quarter.split("-Q")
    return year + {"1": "0331", "2": "0630", "3": "0930", "4": "1231"}[number]


def nbu_rates(day):
    """Курси всіх валют до гривні на дату: {"EUR": 32.59, "PLN": 6.98, ...}."""
    return {row["cc"]: row["rate"] for row in ask(NBU, {"date": day, "json": ""})}


rates_first = nbu_rates(quarter_end(FIRST))
rates_last = nbu_rates(quarter_end(LAST))

for currency in ["EUR", "PLN", "CZK", "HUF"]:
    change = rates_last[currency] / rates_first[currency] - 1
    print(f"{currency}: {rates_first[currency]:.4f} → {rates_last[currency]:.4f} грн ({change:+.0%})")
```

```
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?date=20220331&json=
200 https://bank.gov.ua/NBUStatService/v1/statdirectory/exchange?date=20260630&json=
EUR: 32.5856 → 51.1669 грн (+57%)
PLN: 6.9806 → 11.9340 грн (+71%)
CZK: 1.3324 → 2.1094 грн (+58%)
HUF: 0.0884 → 0.1444 грн (+63%)
```

#### Крок 5. Зводимо три джерела в одну таблицю

Для кожної країни рахуємо:

- **`local`** — наскільки подорожчало житло в місцевій валюті: `індекс_останній / індекс_перший − 1`;
- **`currency`** — наскільки подорожчала сама валюта до гривні;
- **`uah`** — подорожчання в гривні. Це два множники разом: `(1 + local) × (1 + currency) − 1`.

```python
table = []
for geo in hpi.columns:
    name, iso3, currency = COUNTRIES[geo]
    local = hpi[geo].iloc[-1] / hpi[geo].iloc[0] - 1
    money = rates_last[currency] / rates_first[currency] - 1
    table.append({"geo": geo, "country": name, "iso3": iso3, "currency": currency,
                  "ukrainians": ukrainians.get(geo),
                  "local": round(local * 100, 1), "currency_change": round(money * 100, 1),
                  "uah": round(((1 + local) * (1 + money) - 1) * 100, 1)})

housing = pd.DataFrame(table).sort_values("ukrainians", ascending=False).reset_index(drop=True)
housing[["country", "ukrainians", "currency", "local", "currency_change", "uah"]].head(10)
```

```
      country  ukrainians currency  local  currency_change    uah
0   Німеччина     1271510      EUR   -6.5             57.0   46.9
1      Польща      846095      PLN   43.0             71.0  144.5
2       Чехія      391010      CZK   25.7             58.3   99.0
3     Іспанія      270035      EUR   44.3             57.0  126.5
4     Румунія      223745      RON   30.2             48.2   93.0
5  Словаччина      150640      EUR   35.7             57.0  113.2
6  Нідерланди      143145      EUR   21.7             57.0   91.1
7    Ірландія      120560      EUR   29.5             57.0  103.3
8     Бельгія       95640      EUR   12.3             57.0   76.3
9     Австрія       93195      EUR    6.6             57.0   67.3
```

#### Графік 1. Як рухалися ціни там, де українців найбільше

Щоб лінії різних країн можна було порівняти, перераховуємо кожну так, щоб перший квартал дорівнював 100.

```python
top = housing.dropna(subset=["ukrainians"]).head(6)

figure, axis = plt.subplots(figsize=(10, 5))
STYLES = [("#0072B2", "o"), ("#D55E00", "s"), ("#009E73", "^"), ("#000000", "D"), ("#CC79A7", "v"), ("#6A3E8F", "P")]
for (_, row), (color, marker) in zip(top.iterrows(), STYLES):       # колір І форма маркера: розрізнити можна й без кольору
    series = hpi[row["geo"]] / hpi[row["geo"]].iloc[0] * 100
    axis.plot(series.index, series.values, color=color, marker=marker, markersize=4,
              label=f"{row['country']} ({row['ukrainians']:,.0f} українців)")
    axis.annotate(row["country"], (len(series) - 1, series.iloc[-1]), xytext=(6, 0), textcoords="offset points",
                  va="center", color=color, fontsize=9)       # підпис просто біля кінця лінії
axis.axhline(100, color="gray", linewidth=1, linestyle="--")
axis.set_title(f"Індекс цін на житло, {FIRST} = 100 (місцева валюта)")
axis.set_ylabel("індекс")
axis.set_xticks(range(0, len(hpi), 2))
axis.set_xticklabels(hpi.index[::2], rotation=45)
axis.set_xlim(right=len(hpi) + 1.2)                              # місце для підписів праворуч
axis.grid(alpha=0.3)
axis.legend()
plt.tight_layout()
plt.show()
```

![Лінійний графік: індекс цін на житло з першого кварталу 2022 року в шести країнах, де найбільше українців](img/lesson_33_chart_1.png)

#### Графік 2. Те саме подорожчання — у місцевій валюті і в гривні

Сірий стовпчик — що бачить місцевий житель. Помаранчевий — що бачить людина, яка копить у гривні.

```python
bars = housing.dropna(subset=["ukrainians"]).head(12).sort_values("uah")

figure, axis = plt.subplots(figsize=(10, 6))
positions = range(len(bars))
axis.barh([p + 0.2 for p in positions], bars["local"], height=0.4, color="#5F6B85", label="у місцевій валюті")
axis.barh([p - 0.2 for p in positions], bars["uah"], height=0.4, color="#C9581C", label="у гривні")
axis.set_yticks(list(positions))
axis.set_yticklabels(bars["country"])
for position, (local, uah) in enumerate(zip(bars["local"], bars["uah"])):
    axis.text(max(local, 0) + 1, position + 0.2, f"{local:+.0f}%", va="center", fontsize=9)
    axis.text(max(uah, 0) + 1, position - 0.2, f"{uah:+.0f}%", va="center", fontsize=9)
axis.axvline(0, color="black", linewidth=1)
axis.set_xlim(right=bars["uah"].max() * 1.12)
axis.set_title(f"Подорожчання житла, {FIRST} → {LAST}: 12 країн, де найбільше українців")
axis.set_xlabel("%")
axis.grid(axis="x", alpha=0.3)
axis.legend(loc="lower right")
plt.tight_layout()
plt.show()
```

![Стовпчикова діаграма: подорожчання житла у місцевій валюті і в гривні для дванадцяти країн](img/lesson_33_chart_2.png)

#### Карта. Європа: подорожчання житла в гривні

Колір — подорожчання в гривні. Наведи курсор на країну, щоб побачити всі числа. Карту будує `plotly`: йому досить трилітерного коду країни, межі він знає сам.

```python
figure = px.choropleth(
    housing, locations="iso3", color="uah", scope="europe",
    hover_name="country",
    hover_data={"iso3": False, "ukrainians": ":,.0f", "local": True, "currency_change": True, "uah": True},
    labels={"uah": "у гривні, %", "local": "у місцевій валюті, %", "currency_change": "валюта до гривні, %",
            "ukrainians": "українців під захистом"},
    color_continuous_scale="YlOrRd",
    title=f"Подорожчання житла в гривні, {FIRST} → {LAST}",
)
figure.update_geos(fitbounds="locations", visible=False)
figure.update_layout(margin={"l": 0, "r": 0, "t": 50, "b": 0}, height=560)
figure.show()
```

<iframe src="../img/lesson_33_housing_map.html" title="Карта Європи: подорожчання житла в гривні" width="100%" height="600" style="border:1px solid #ddd;border-radius:8px" loading="lazy"></iframe>

Карта інтерактивна: наведи курсор на країну. Якщо вона не завантажилась, відкрий [карту окремо](img/lesson_33_housing_map.html).

#### Що показав аналіз

```python
with_people = housing.dropna(subset=["ukrainians"])
total = with_people["ukrainians"].sum()
weighted = (with_people["uah"] * with_people["ukrainians"]).sum() / total       # середнє, зважене на кількість людей

leader, cheapest, dearest = with_people.iloc[0], with_people.sort_values("uah").iloc[0], with_people.sort_values("uah").iloc[-1]
print(f"Період: {FIRST} → {LAST}. Українців у цих країнах: {total:,.0f} (останні дані — {MONTH}).")
print(f"Найбільше українців: {leader['country']} — житло {leader['local']:+.0f}% у місцевій валюті, {leader['uah']:+.0f}% у гривні.")
print(f"Найменше подорожчало в гривні: {cheapest['country']} ({cheapest['uah']:+.0f}%).")
print(f"Найбільше подорожчало в гривні: {dearest['country']} ({dearest['uah']:+.0f}%).")
print(f"Для «середнього» українця під захистом житло навколо подорожчало на {weighted:+.0f}% у гривні.")
```

```
Період: 2022-Q1 → 2026-Q2. Українців у цих країнах: 4,352,930 (останні дані — 2026-10).
Найбільше українців: Німеччина — житло -6% у місцевій валюті, +47% у гривні.
Найменше подорожчало в гривні: Фінляндія (+37%).
Найбільше подорожчало в гривні: Болгарія (+175%).
Для «середнього» українця під захистом житло навколо подорожчало на +94% у гривні.
```

**Як це читати і де межі висновків:**

- Індекс — це **зміна**, а не ціна. Він не каже, де житло дешевше, лише де воно дорожчало швидше.
- Індекс — середній по **країні**. У Варшаві чи Празі картина інша, ніж у малому місті.
- Стовпчик «у гривні» має сенс для того, хто заробляє або зберігає в гривні. Для того, хто отримує зарплату в злотих, важить лише «місцева валюта».
- Українців рахуємо лише під **тимчасовим захистом** і лише в країнах, які подавали дані за останні три місяці.
- України в наборі `prc_hpi_q` немає: Eurostat збирає його для країн ЄС і кількох сусідів.

**Що ми зробили з погляду API.** Три запити до двох організацій, одна функція-обгортка над незручним форматом, одна таблиця — і відповідь, якої не дає жоден API окремо. Саме такий «збагачений результат» ми згодом віддаватимемо зі **свого** API (розділ 13).

🔧 **Спробуй сам:** заміни `purchase="TOTAL"` на `"DW_NEW"` (лише нове житло) або `"DW_EXST"` (вторинний ринок) у кроці 2 і виконай клітинки знову. Чи змінилася трійка лідерів?

## 3. Наші дані: база SQLite { #data }

Метеостанції кожні 1–3 години надсилають **телеграму SYNOP** — рядок цифр, у якому закодовано температуру, тиск, вітер. Сайт ogimet.com збирає їх з усього світу. Ми завантажили телеграми 12 станцій України за три доби, розкодували їх і записали в **базу даних SQLite** — файл `meteo_snapshot/meteo.db` (як це зроблено — у розділі 16).

Ось одна сира телеграма — Київ, 1 грудня, 04:00 UTC:

```
AAXX 01041 33345 22/84 /2501 11076 21106 30204 40426 55007 333 60005 70000 91002==
```

Група `11076` — це температура: `1` = «повітря», `1` = «мінус», `076` = 7.6. Тобто −7.6 °C. У базі вона вже лежить звичайним числом.

**Чому база, а не словник у пам'яті?** Так працюють справжні API: дані живуть у базі, а ендпоінт на кожен запит **робить SQL-запит** і повертає результат. Дані не зникають після перезапуску сервера, а фільтрувати й сортувати вміє сама база. SQL ти знаєш з уроку 30. SQLite — та сама мова SQL, тільки база — це один файл, і модуль `sqlite3` уже є в Python: нічого ставити не треба.

У базі дві таблиці:

```sql
CREATE TABLE stations (
    id      INTEGER PRIMARY KEY,   -- номер станції WMO
    name    TEXT NOT NULL,
    region  TEXT NOT NULL
);
CREATE TABLE observations (
    station_id   INTEGER NOT NULL REFERENCES stations(id),
    time         TEXT NOT NULL,     -- строк спостереження, UTC: 2026-12-01T12:00Z
    temperature  REAL NOT NULL,     -- °C
    pressure     REAL,              -- гПа
    wind_speed   REAL,              -- м/с
    humidity     REAL,              -- %
    PRIMARY KEY (station_id, time)
);
```

Наш API змінюватиме дані (`POST`, `PATCH`, `DELETE`), тому працюємо з **копією** бази `meteo_lesson.db`. Оригінал знімка не чіпаємо, і кожен запуск ноутбука починається з тих самих даних. У Colab файлів уроку поруч немає, тож клітинка завантажує базу з GitHub.

```python
import shutil
import sqlite3
from pathlib import Path

DB_PATH = Path("meteo_lesson.db")                       # робоча копія бази
SNAPSHOT_DB = Path("meteo_snapshot") / "meteo.db"       # оригінал знімка
SNAPSHOT_URL = ("https://raw.githubusercontent.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/main/"
                "module_4/lessons/lesson_33_rest_api_design/meteo_snapshot/meteo.db")

if SNAPSHOT_DB.exists():
    shutil.copy(SNAPSHOT_DB, DB_PATH)                   # локально: копіюємо файл
else:
    response = requests.get(SNAPSHOT_URL, timeout=30)   # Colab: завантажуємо з GitHub
    response.raise_for_status()
    DB_PATH.write_bytes(response.content)

print("база:", DB_PATH, "—", DB_PATH.stat().st_size, "байт")
```

```
база: meteo_lesson.db — 49152 байт
```

Заглянемо в базу напряму, звичайним SQL, як в уроці 30:

```python
connection = sqlite3.connect(DB_PATH)
print(connection.execute("SELECT id, name, region FROM stations LIMIT 3").fetchall())
print(connection.execute("SELECT COUNT(*) FROM observations").fetchone())
print(connection.execute("SELECT * FROM observations WHERE station_id = 33345 ORDER BY time LIMIT 1").fetchone())
connection.close()
```

```
[(33135, 'Чернігів', 'Чернігівська'), (33275, 'Суми', 'Сумська'), (33301, 'Рівне', 'Рівненська')]
(383,)
(33345, '2026-12-01T04:00Z', -7.6, 1020.4, 1.0, 79.0)
```

Останній рядок — та сама київська телеграма, вже розкодована: −7.6 °C, тиск 1020.4 гПа.

### Дві функції для роботи з базою

Кожен ендпоінт ходитиме в базу. Щоб не повторювати в кожному відкриття й закриття з'єднання, робимо дві маленькі функції:

| Функція | Для чого | Повертає |
|---|---|---|
| `query(sql, params)` | читання: `SELECT` | список словників — FastAPI одразу зробить з нього JSON |
| `execute(sql, params)` | зміна: `INSERT`, `UPDATE`, `DELETE` | скільки рядків змінилось |

```python
def query(sql, params=()):
    """SELECT → список словників: [{"id": 33345, "name": "Київ", ...}, ...]."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row          # рядок можна перетворити на dict
    rows = connection.execute(sql, params).fetchall()
    connection.close()
    return [dict(row) for row in rows]


def execute(sql, params=()):
    """INSERT / UPDATE / DELETE → скільки рядків змінилось."""
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.execute(sql, params)
    connection.commit()                           # без commit зміни не збережуться
    connection.close()
    return cursor.rowcount


print(query("SELECT id, name, region FROM stations WHERE id = ?", (33345,)))
```

```
[{'id': 33345, 'name': 'Київ', 'region': 'Київська'}]
```

| Рядок | Що означає |
|---|---|
| `sqlite3.connect(DB_PATH)` | відкрити файл бази |
| `row_factory = sqlite3.Row` | рядки результату можна перетворити на словник: `dict(row)` → `{"id": 33345, ...}` |
| `execute(sql, params)` | виконати SQL; замість кожного `?` база підставить значення з `params` по порядку |
| `fetchall()` | забрати всі рядки результату |
| `commit()` | зберегти зміни у файлі (потрібно для `INSERT`, `UPDATE`, `DELETE`) |
| `rowcount` | скільки рядків зачепила зміна |

> ⚠️ **Значення від клієнта — лише через `?`**, ніколи через f-рядок. `f"... WHERE id = {station_id}"` дозволяє клієнту дописати у твій SQL що завгодно (SQL-ін'єкція). З `?` база сприймає значення лише як дані.

## 4. REST API: ідея і дизайн — ще без жодного фреймворку { #design }

Перш ніж писати сервер, розберемося, **що таке API саме по собі**. Жодної бібліотеки для цього не треба: API — це **домовленість** між програмами, а не код.

### 4.1 Що спільного в усіх API, до яких ми щойно зверталися

Розберемо один запит з розділу 2 на частини:

```
GET  https://api.open-meteo.com/v1/forecast?latitude=49.84&longitude=24.02&current=temperature_2m
───  ─────────────────────────── ──────────── ──────────────────────────────────────────────────
метод      базова адреса            шлях                       параметри запиту
```

| Частина | Що це | У нашому прикладі |
|---|---|---|
| **метод** | що зробити | `GET` — прочитати |
| **базова адреса** | де живе сервер | `https://api.open-meteo.com` |
| **шлях** | яка саме «річ» на сервері | `/v1/forecast` |
| **параметри** | уточнення | координати і що саме показати |
| **відповідь** | код + тіло | `200` і JSON з температурою |

НБУ, Open-Meteo і Sunrise-Sunset написані різними людьми, різними мовами, на різних серверах. Ми **не знаємо**, що в них усередині (Python? Java? яка база?), і нам це не потрібно. Нам досить знати п'ять речей з таблиці. Це і є API: **контракт** «надішли такий запит — отримаєш таку відповідь».

Отже, проєктувати API означає вирішити три питання:

1. **Які адреси** існують?
2. **Які методи** кожна адреса приймає?
3. **Що вона відповідає:** який код і яке тіло?

### 4.2 REST: три домовленості, щоб не вигадувати щоразу

Адреси можна називати як завгодно. Але тоді кожен API доводиться вчити з нуля: в одному `/getStations`, у другому `/station_list`, у третьому `/fetchAllStations`. **REST** — це набір звичок, за яких API можна вгадати:

| Домовленість | Що означає | Приклад |
|---|---|---|
| **1. Адреса називає річ** (ресурс) | іменник у множині, без дієслів | `/stations`, `/stations/33345` |
| **2. Метод каже, що зробити** | дій мало, і вони однакові для всіх речей | `GET` читати · `POST` створити · `PATCH` змінити · `DELETE` видалити |
| **3. Код каже, чим закінчилось** | клієнт дивиться на код раніше, ніж на тіло | `200` ок · `201` створено · `204` видалено · `404` немає · `409` вже є · `422` погані дані |

Порівняй «як вийшло» і REST:

| ❌ Як не треба | ✅ REST | Чому |
|---|---|---|
| `GET /getStations` | `GET /stations` | дію вже каже метод |
| `POST /deleteStation?id=33631` | `DELETE /stations/33631` | для видалення є свій метод |
| `GET /station_kyiv`, `GET /station_lviv`, … | `GET /stations/33345` | одна адреса-шаблон на всі станції, id — у шляху |
| `GET /observations_noon` | `GET /stations/33393/observations?hour=12` | фільтр — це параметр, а не нова адреса |
| `200` і `{"error": "не знайдено"}` | `404` і `{"detail": "Станцію не знайдено"}` | код має казати правду |

Чотири правила адрес, яких нам вистачить:

- **іменник у множині:** `/stations`;
- **одна річ — id у шляху:** `/stations/33345`;
- **те, що належить речі, — далі в шляху:** `/stations/33345/observations` («спостереження станції 33345»);
- **фільтри — після `?`:** `?hour=12`.

### 4.3 Проєктуємо наш API на папері

У базі дві таблиці, отже, у нас два **ресурси**: станції і спостереження. Виписуємо, що з ними можна робити. Це і є дизайн API. Його можна віддати колезі, який пише бота чи звіт, ще до першого рядка серверного коду.

| Метод | Адреса | Що робить | Що відбувається в базі | Успіх | Помилки |
|---|---|---|---|---|---|
| `GET` | `/stations` | список станцій | `SELECT ... FROM stations` | `200` | — |
| `GET` | `/stations/{station_id}` | одна станція | `SELECT ... WHERE id = ?` | `200` | `404` немає, `422` id не число |
| `GET` | `/stations/{station_id}/observations?hour=12` | спостереження станції, можна за годиною | `SELECT ... FROM observations WHERE station_id = ?` | `200` (можливо `[]`) | `404`, `422` |
| `GET` | `/stations/{station_id}/latest` | останнє спостереження | `SELECT ... ORDER BY time DESC LIMIT 1` | `200` | `404` |
| `POST` | `/stations` | створити станцію | `INSERT INTO stations` | `201` | `409` вже є, `422` погане тіло |
| `POST` | `/stations/{station_id}/observations` | додати спостереження | `INSERT INTO observations` | `201` | `404`, `422` |
| `PATCH` | `/stations/{station_id}` | змінити назву чи область | `UPDATE stations SET ...` | `200` | `404`, `422` |
| `DELETE` | `/stations/{station_id}` | видалити станцію | `DELETE FROM stations` | `204` | `404` |
| `GET` | `/stations/{station_id}/summary` | усе про станцію + дані чужих API | `SELECT` + три чужі API | `200` | `404`, `502` чужий API не відповів |

Зверни увагу на дві речі:

- **Кожен рядок — це метод + адреса + SQL.** `GET` → `SELECT`, `POST` → `INSERT`, `PATCH` → `UPDATE`, `DELETE` → `DELETE`.
- У таблиці **немає жодного слова про Python чи FastAPI**. Цей самий дизайн можна реалізувати будь-якою мовою.

### 4.4 🔮 Перевір себе, перш ніж іти далі

Спроєктуй сам (метод, адреса, код успіху):

1. Отримати всі станції Львівської області.
2. Видалити одне спостереження станції 33393 за `2026-12-01T12:00Z`.
3. Клієнт просить станцію `abc`. Який код?

??? success "Відповіді"
    1. `GET /stations?region=Львівська` → `200`. Це фільтр списку, тож параметр після `?`, а не нова адреса.
    2. `DELETE /stations/33393/observations/2026-12-01T12:00Z` → `204`. Спостереження належить станції; його «id» — строк.
    3. `422`: адреса правильна, але `abc` не число. `404` був би для числа, якого немає в базі.

### 4.5 API — це функція «запит → відповідь»

Перевіримо дизайн кодом, **без жодного фреймворку**. Напишемо звичайну функцію, яка отримує метод і адресу, ходить у базу і повертає **код і дані**. Реалізуємо перші два рядки нашої таблиці:

```python
def api(method, path):
    """Наш API без фреймворку: (метод, адреса) → (код, дані)."""
    parts = path.strip("/").split("/")          # "/stations/33345" → ["stations", "33345"]

    # GET /stations — список станцій
    if method == "GET" and parts == ["stations"]:
        return 200, query("SELECT id, name, region FROM stations ORDER BY id")

    # GET /stations/{station_id} — одна станція
    if method == "GET" and len(parts) == 2 and parts[0] == "stations":
        if not parts[1].isdigit():
            return 422, {"detail": "id станції має бути числом"}
        rows = query("SELECT id, name, region FROM stations WHERE id = ?", (int(parts[1]),))
        if not rows:
            return 404, {"detail": "Станцію не знайдено"}
        return 200, rows[0]

    return 404, {"detail": "Not Found"}         # такої адреси в нашому дизайні немає


for path in ["/stations/33345", "/stations/99999", "/stations/kyiv", "/weather"]:
    print("GET", path, "→", api("GET", path))

status, stations = api("GET", "/stations")
print("GET /stations →", status, f"({len(stations)} станцій)")
```

```
GET /stations/33345 → (200, {'id': 33345, 'name': 'Київ', 'region': 'Київська'})
GET /stations/99999 → (404, {'detail': 'Станцію не знайдено'})
GET /stations/kyiv → (422, {'detail': 'id станції має бути числом'})
GET /weather → (404, {'detail': 'Not Found'})
GET /stations → 200 (12 станцій)
```

Це вже **працюючий API**, просто без мережі: метод і адреса → SQL-запит → код і дані. Усе, що ми спроєктували (адреси, `404`, `422`), працює у звичайній функції.

Чого бракує, щоб цим скористалася **інша програма**:

| Бракує | Чому це клопіт робити самому |
|---|---|
| **мережі** | хтось має слухати порт, читати HTTP-запит і викликати нашу функцію |
| **розбору адреси й параметрів** | на кожну адресу свій `if`, `split`, `isdigit` — для дев'яти ендпоінтів це вже простирадло |
| **перевірки тіла запиту** | для `POST` треба розібрати JSON і перевірити кожне поле |
| **JSON і заголовків у відповіді** | словник треба перетворити на текст і додати `Content-Type` |
| **документації** | клієнтам потрібен перелік адрес і параметрів |

Саме цю рутину беруть на себе **фреймворки**: FastAPI, Flask, Django REST framework (а в інших мовах — Express, Spring і десятки інших). Дизайн від фреймворку не залежить: таблиця з 4.3 лишається тією самою.

Далі ми запишемо цей дизайн на **FastAPI** — це лише інструмент, щоб наша функція «запит → відповідь» стала доступною через мережу. Порівняй, як зміниться код: `if method == "GET" and parts == [...]` перетвориться на рядок `@app.get("/stations/{station_id}")`, а перевірку `isdigit()` замінить анотація `station_id: int`.

## 5. Від дизайну до коду: FastAPI { #fastapi }

Дизайн готовий (таблиця в 4.3), логіка перевірена звичайною функцією (4.5). Лишилося зробити так, щоб до неї можна було звернутися **через мережу**. Для цього беремо FastAPI: він слухає запити, за методом і адресою знаходить нашу функцію, перевіряє типи і перетворює результат на JSON.

```
клієнт (requests)  ──GET /stations/33345──▶  uvicorn  ──▶  FastAPI шукає ендпоінт  ──▶  get_station(33345)
клієнт (requests)  ◀──200 {"name": "Київ"}──  uvicorn  ◀──  FastAPI робить з dict JSON  ◀──  return {...}
```

- **uvicorn** — сервер: слухає порт і приймає запити з мережі.
- **FastAPI** — бібліотека, яка за методом і адресою знаходить потрібну функцію, викликає її і перетворює результат на JSON.
- **Наша справа** — лише написати функції. Логіка в них та сама, що у функції `api()` з 4.5.

### 5.1 Запускаємо сервер у ноутбуці

Зазвичай API живе у файлі `.py` і запускається командою в терміналі (див. розділ 16). У ноутбуці зручніше запустити сервер **у фоні**: тоді в одній клітинці ми пишемо ендпоінт, а в наступній уже звертаємося до нього.

Клітинку нижче достатньо просто виконати, розбирати її не обов'язково. Що вона робить:

1. ставить `fastapi`, `uvicorn` і `requests`, якщо їх немає (потрібно в Colab);
2. створює застосунок `app = FastAPI()` — до нього ми додаватимемо ендпоінти;
3. запускає сервер на `http://127.0.0.1:8033` в окремому потоці, щоб ноутбук не «завис».

> ⚠️ **Важливо.** Якщо ти **змінив** уже виконану клітинку з ендпоінтом, перезапусти ноутбук (*Kernel → Restart* / *Середовище виконання → Перезапустити*) і виконай клітинки знову зверху вниз. FastAPI запам'ятовує першу версію функції для кожної адреси, а нова версія з тією самою адресою не спрацює.

```python
import importlib.util
import subprocess
import sys

missing = [name for name in ("fastapi", "uvicorn", "requests", "pandas") if importlib.util.find_spec(name) is None]
if missing:
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", *missing], check=True)

import threading
import time

import requests
import uvicorn
from fastapi import FastAPI

PORT = 8033
BASE = f"http://127.0.0.1:{PORT}"            # адреса сервера: до неї дописуємо шлях ендпоінта

if "server" not in globals():                # щоб повторний запуск клітинки не запускав другий сервер
    app = FastAPI(title="Meteo API — урок 33")   # наш застосунок: сюди додаватимемо ендпоінти
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=PORT, log_level="critical"))
    threading.Thread(target=server.run, daemon=True).start()
    while not server.started:
        time.sleep(0.05)

print("Сервер працює:", BASE)
```

```
Сервер працює: http://127.0.0.1:8033
```

## 6. Перший ендпоінт: `GET /hello` { #hello }

### 6.1 Пишемо

Ендпоінт — це звичайна функція Python, над якою стоїть **декоратор** з методом і адресою.

```python
@app.get("/hello")
def hello():
    return {"message": "Привіт! Це наш перший API"}
```

Розберемо кожен рядок:

| Рядок | Що означає |
|---|---|
| `@app.get(...)` | «коли прийде запит з методом **GET**…» |
| `"/hello"` | «…на адресу **/hello**…» |
| `def hello():` | «…виклич цю функцію». Назва функції може бути будь-якою, клієнт її не бачить |
| `return {...}` | що функція поверне, те FastAPI перетворить на **JSON** і надішле клієнту зі статусом `200 OK` |

Методів п'ять, і декоратор для кожного свій: `@app.get`, `@app.post`, `@app.put`, `@app.patch`, `@app.delete`.

### 6.2 Звертаємось

**Спосіб 1 — браузер.** Відкрий у браузері адресу http://127.0.0.1:8033/hello. Браузер завжди надсилає `GET`, тож так можна перевірити лише `GET`-ендпоінти.

> У **Colab** сервер працює на машині Google, і твій браузер його не бачить. Там користуйся способом 2.

**Спосіб 2 — `requests` з Python** (як в уроці 32):

```python
response = requests.get(f"{BASE}/hello")   # BASE + шлях = повна адреса ендпоінта

print(response.status_code)   # статус-код: чи вдалося
print(response.json())        # тіло відповіді: JSON → словник Python
```

```
200
{'message': 'Привіт! Це наш перший API'}
```

**Спосіб 3 — `curl` у терміналі** (якщо сервер запущено локально):

```bash
curl -i http://127.0.0.1:8033/hello
```

```
HTTP/1.1 200 OK
content-type: application/json

{"message":"Привіт! Це наш перший API"}
```

Ключ `-i` показує заголовки. Видно, що сервер сам поставив `content-type: application/json`: FastAPI зробив це за нас.

**Спосіб 4 — `/docs`.** Відкрий http://127.0.0.1:8033/docs. FastAPI сам будує сторінку з усіма ендпоінтами. Натисни на `GET /hello` → **Try it out** → **Execute**. Сторінка надішле запит і покаже відповідь, а також готову команду `curl`. Перезавантажуй `/docs` після кожного нового ендпоінта, і список росте.

### 6.3 🔮 Передбач, потім запусти

Що відповість сервер:

1. на адресу з одруківкою `/helo`?
2. на `POST /hello`? Ендпоінт ми оголосили лише для `GET`.

```python
wrong_address = requests.get(f"{BASE}/helo")
print(wrong_address.status_code, wrong_address.json())

wrong_method = requests.post(f"{BASE}/hello")
print(wrong_method.status_code, wrong_method.json())
```

```
404 {'detail': 'Not Found'}
405 {'detail': 'Method Not Allowed'}
```

- **`404 Not Found`** — такої адреси немає. Найчастіша причина: одруківка в шляху.
- **`405 Method Not Allowed`** — адреса є, але не для цього методу.

Ці два коди FastAPI повертає **сам**, нам нічого писати не треба.

## 7. Список станцій: `GET /stations` { #list }

### 7.1 Пишемо

Перший рядок нашого дизайну: `GET /stations` → `SELECT ... FROM stations` → `200`. У функції `api()` це був `if method == "GET" and parts == ["stations"]`. Тепер умову замінює декоратор:

```python
@app.get("/stations")
def list_stations():
    return query("SELECT id, name, region FROM stations ORDER BY id")   # список словників → JSON-масив
```

### 7.2 Звертаємось

Браузер: http://127.0.0.1:8033/stations

`requests`:

```python
response = requests.get(f"{BASE}/stations")
print(response.status_code)

stations = response.json()          # JSON-масив → список словників
print(type(stations), len(stations))
for station in stations:
    print(station["id"], station["name"])
```

```
200
<class 'list'> 12
33135 Чернігів
33275 Суми
33301 Рівне
33325 Житомир
33345 Київ
33393 Львів
33415 Тернопіль
33429 Хмельницький
33506 Полтава
33837 Одеса
34300 Харків
34504 Дніпро
```

Сервер надіслав текст JSON, а `response.json()` перетворив його назад на звичайний **список словників**. З ним працюємо як завжди: цикл, індекси, ключі.

## 8. Одна станція: `GET /stations/{station_id}` { #one }

### 8.1 Параметр шляху

Другий рядок дизайну: `GET /stations/{station_id}`. Станцій може бути тисяча, тому частина адреси — **змінна**. У функції `api()` ми самі різали адресу (`split("/")`) і перевіряли `isdigit()`. FastAPI зробить це за нас:

```python
from fastapi import HTTPException


@app.get("/stations/{station_id}")
def get_station(station_id: int):
    rows = query("SELECT id, name, region FROM stations WHERE id = ?", (station_id,))
    if not rows:
        raise HTTPException(status_code=404, detail="Станцію не знайдено")
    return rows[0]
```

| Що | Як працює |
|---|---|
| `{station_id}` в адресі | «на цьому місці може стояти що завгодно» |
| `station_id` в аргументах | FastAPI бере шматок адреси і передає у функцію. **Імена мають збігатися** |
| `: int` | у адресі все — текст (`"33345"`). Анотація просить FastAPI перетворити його на число і **перевірити** |
| `raise HTTPException(404, ...)` | «зупинись і відповідай клієнту кодом 404 з цим повідомленням» |

| `query("... WHERE id = ?", (station_id,))` | шукаємо в базі одну станцію. `(station_id,)` — кортеж з одного значення, кома обов'язкова |

**Навіщо перевірка `if not rows`?** Якщо такої станції немає, база поверне порожній список. Без перевірки `rows[0]` кине `IndexError` на сервері. Клієнт тоді отримає `500 Internal Server Error`, тобто «у сервера щось зламалось», хоча насправді просто немає такої станції. `404` чесно каже: «такої станції немає».

### 8.2 Звертаємось

Браузер: http://127.0.0.1:8033/stations/33345

🔮 Перш ніж запускати, передбач коди для трьох запитів: `33345`, `99999` і `kyiv`.

```python
for station_id in ["33345", "99999", "kyiv"]:
    response = requests.get(f"{BASE}/stations/{station_id}")
    print(station_id, "→", response.status_code, response.json())
```

```
33345 → 200 {'id': 33345, 'name': 'Київ', 'region': 'Київська'}
99999 → 404 {'detail': 'Станцію не знайдено'}
kyiv → 422 {'detail': [{'type': 'int_parsing', 'loc': ['path', 'station_id'], 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'kyiv'}]}
```

| Запит | Код | Чому |
|---|---|---|
| `/stations/33345` | `200` | станція є |
| `/stations/99999` | `404` | число правильне, але станції немає. Це наш `HTTPException` |
| `/stations/kyiv` | `422` | `kyiv` не перетворюється на `int`. FastAPI відповів **сам**, функцію навіть не викликав |

Подивись на тіло `422`: `"loc": ["path", "station_id"]` — де помилка (у шляху, параметр `station_id`), `"msg"` — що не так.

### 8.3 Помічник для решти уроку

Щоб не писати щоразу три `print`, зробимо маленьку функцію. Вона друкує метод, шлях, код і тіло відповіді.

```python
def show(response):
    """Надрукувати запит і відповідь одним рядком."""
    path = response.request.url.replace(BASE, "")
    body = response.json() if response.text else "(тіла немає)"
    print(response.request.method, path, "→", response.status_code, body)


show(requests.get(f"{BASE}/stations/33393"))
```

```
GET /stations/33393 → 200 {'id': 33393, 'name': 'Львів', 'region': 'Львівська'}
```

## 9. Спостереження станції і фільтр: `GET /stations/{station_id}/observations?hour=12` { #query }

### 9.1 Дані і вкладена адреса

У кожної станції є спостереження. Адреса це показує: `/stations/33393/observations` — «спостереження **станції 33393**» (Львів).

Вони лежать у таблиці `observations`. Скільки їх у кожної станції, порахує сама база (`GROUP BY`, урок 30):

```python
for row in query("""
    SELECT stations.name, COUNT(*) AS count
    FROM observations JOIN stations ON stations.id = observations.station_id
    GROUP BY stations.name
    ORDER BY count DESC
"""):
    print(row)
```

```
{'name': 'Київ', 'count': 72}
{'name': 'Полтава', 'count': 71}
{'name': 'Чернігів', 'count': 24}
{'name': 'Хмельницький', 'count': 24}
{'name': 'Харків', 'count': 24}
{'name': 'Тернопіль', 'count': 24}
{'name': 'Суми', 'count': 24}
{'name': 'Рівне', 'count': 24}
{'name': 'Одеса', 'count': 24}
{'name': 'Львів', 'count': 24}
{'name': 'Житомир', 'count': 24}
{'name': 'Дніпро', 'count': 24}
```

Київ і Полтава передають телеграму **щогодини**, решта станцій — кожні **3 години** (00, 03, 06 … 21 UTC). Це знадобиться у фільтрі.

### 9.2 Параметр запиту (query)

Хочемо лише спостереження за 12:00. Нову адресу (`/observations_noon`) **не** робимо: це той самий список, лише відфільтрований. Фільтр пишуть **після `?`**: `/stations/33345/observations?hour=12`.

У FastAPI це просто аргумент функції, якого **немає** в адресі:

```python
@app.get("/stations/{station_id}/observations")
def list_observations(station_id: int, hour: int | None = None):
    if not query("SELECT id FROM stations WHERE id = ?", (station_id,)):
        raise HTTPException(status_code=404, detail="Станцію не знайдено")

    sql = "SELECT time, temperature, pressure, wind_speed, humidity FROM observations WHERE station_id = ?"
    params = [station_id]
    if hour is not None:                                   # фільтр передали → додаємо умову в SQL
        sql += " AND strftime('%H', time) = ?"
        params.append(f"{hour:02d}")                       # 12 → '12', 3 → '03'
    return query(sql + " ORDER BY time", params)
```

Як FastAPI розрізняє аргументи:

| Аргумент | Де він в адресі | Чому |
|---|---|---|
| `station_id` | у шляху: `/stations/`**`33345`**`/observations` | ім'я є в `{station_id}` |
| `hour` | після `?`: `?hour=`**`12`** | у шляху такого імені немає → це параметр запиту |
| `= None` | — | значення за замовчуванням = параметр **необов'язковий** |

SQL збираємо по частинах: базовий запит завжди, а умову `AND strftime('%H', time) = ?` — лише коли клієнт передав `hour`. `strftime('%H', time)` дістає з часу `2026-12-01T12:00Z` годину `'12'`.

### 9.3 Звертаємось

Браузер: http://127.0.0.1:8033/stations/33393/observations?hour=12

У `requests` параметри передають словником `params=`. Бібліотека сама допише `?hour=12` і правильно закодує значення:

```python
response = requests.get(f"{BASE}/stations/33393/observations")                # усі — їх багато
observations = response.json()
print(response.status_code, "спостережень:", len(observations))
print("перше:", observations[0])
print()
show(requests.get(f"{BASE}/stations/33393/observations", params={"hour": 12}))  # лише 12:00
show(requests.get(f"{BASE}/stations/33393/observations", params={"hour": 13}))  # 🔮 що буде?
```

```
200 спостережень: 24
перше: {'time': '2026-12-01T06:00Z', 'temperature': -11.1, 'pressure': 997.4, 'wind_speed': 2.0, 'humidity': 88.0}

GET /stations/33393/observations?hour=12 → 200 [{'time': '2026-12-01T12:00Z', 'temperature': -1.2, 'pressure': 996.5, 'wind_speed': 2.0, 'humidity': 59.0}, {'time': '2026-12-02T12:00Z', 'temperature': 1.3, 'pressure': 993.5, 'wind_speed': 0.0, 'humidity': 45.0}, {'time': '2026-12-03T12:00Z', 'temperature': -0.9, 'pressure': 992.1, 'wind_speed': 4.0, 'humidity': 59.0}]
GET /stations/33393/observations?hour=13 → 200 []
```

За `hour=13` прийшло **`200` і порожній список `[]`**, а не `404`. Станція є, просто Львів о 13:00 телеграм не передає (лише кожні 3 години). Порожній результат пошуку — це теж успішна відповідь.

Щоб побачити, яку адресу зібрав `requests`, подивись `response.url`:

```python
response = requests.get(f"{BASE}/stations/33393/observations", params={"hour": 12})
print(response.url)
```

```
http://127.0.0.1:8033/stations/33393/observations?hour=12
```

## 10. Створюємо станцію: `POST /stations` { #post }

### 10.1 Тіло запиту і «форма» для нього

У нашому знімку немає Ужгорода (станція 33631). Додамо його. Щоб створити станцію, клієнт має **надіслати дані**. Вони їдуть не в адресі, а в **тілі** запиту у форматі JSON:

```json
{"id": 33631, "name": "Ужгород", "region": "Закарпатська"}
```

Треба описати серверу, яке тіло ми чекаємо. Для цього пишемо клас-«форму» на основі `BaseModel` з бібліотеки Pydantic (вона ставиться разом із FastAPI). Кожен рядок — поле і його тип:

```python
from pydantic import BaseModel


class StationIn(BaseModel):
    id: int
    name: str
    region: str
```

### 10.2 Пишемо ендпоінт

```python
@app.post("/stations", status_code=201)
def create_station(station: StationIn):
    if query("SELECT id FROM stations WHERE id = ?", (station.id,)):
        raise HTTPException(status_code=409, detail="Станція з таким id уже є")
    execute("INSERT INTO stations (id, name, region) VALUES (?, ?, ?)",
            (station.id, station.name, station.region))
    return query("SELECT id, name, region FROM stations WHERE id = ?", (station.id,))[0]
```

| Що | Як працює |
|---|---|
| `@app.post("/stations", ...)` | та сама адреса, що в списку, але інший **метод**. `GET /stations` читає, `POST /stations` додає |
| `status_code=201` | успішне створення відповідає `201 Created`, а не `200` |
| `station: StationIn` | аргумент з типом-моделлю = «візьми **тіло** запиту, перевір за формою `StationIn` і дай мені об'єкт» |
| `station.id`, `station.name` | поля тіла вже перевірені й мають правильний тип |
| `INSERT INTO stations ... VALUES (?, ?, ?)` | записуємо станцію в базу; значення підставляються замість `?` по порядку |
| `return query(...)[0]` | повертаємо клієнту те, що **справді лежить у базі** після запису |
| `409 Conflict` | дані правильні, але суперечать тому, що вже є: така станція існує |

### 10.3 Звертаємось

Браузер тут **не допоможе**: адреса в рядку браузера завжди надсилає `GET`. Залишаються `requests`, `curl` і `/docs`.

У `requests` тіло передаємо через **`json=`**. Бібліотека сама перетворить словник на JSON і додасть заголовок `Content-Type: application/json`:

```python
new_station = {"id": 33631, "name": "Ужгород", "region": "Закарпатська"}

show(requests.post(f"{BASE}/stations", json=new_station))   # створюємо
show(requests.post(f"{BASE}/stations", json=new_station))   # 🔮 те саме вдруге?
show(requests.get(f"{BASE}/stations/33631"))                # перевіряємо, що з'явилась
```

```
POST /stations → 201 {'id': 33631, 'name': 'Ужгород', 'region': 'Закарпатська'}
POST /stations → 409 {'detail': 'Станція з таким id уже є'}
GET /stations/33631 → 200 {'id': 33631, 'name': 'Ужгород', 'region': 'Закарпатська'}
```

Те саме через `curl`:

```bash
curl -i -X POST http://127.0.0.1:8033/stations \
     -H "Content-Type: application/json" \
     -d '{"id": 33562, "name": "Вінниця", "region": "Вінницька"}'
```

- `-X POST` — метод;
- `-H` — заголовок: кажемо, що в тілі JSON;
- `-d` — саме тіло.

> На Windows у PowerShell лапки працюють інакше. Найпростіше надіслати такий запит через `/docs` (**Try it out**) або з Python.

### 10.4 🔮 Що буде з неправильним тілом?

```python
show(requests.post(f"{BASE}/stations", json={"id": 33562, "name": "Вінниця"}))            # забули region
show(requests.post(f"{BASE}/stations", json={"id": "Вінниця", "name": "Вінниця", "region": "Вінницька"}))  # id не число
```

```
POST /stations → 422 {'detail': [{'type': 'missing', 'loc': ['body', 'region'], 'msg': 'Field required', 'input': {'id': 33562, 'name': 'Вінниця'}}]}
POST /stations → 422 {'detail': [{'type': 'int_parsing', 'loc': ['body', 'id'], 'msg': 'Input should be a valid integer, unable to parse string as an integer', 'input': 'Вінниця'}]}
```

Обидва рази **`422`**, і функцію `create_station` навіть не викликано: FastAPI перевірив тіло за формою `StationIn` і зупинився сам.

- `"type": "missing", "loc": ["body", "region"]` — у тілі бракує поля `region`;
- `"type": "int_parsing", "loc": ["body", "id"]` — поле `id` не число.

### 10.5 Часта помилка клієнта: `data=` замість `json=`

```python
show(requests.post(f"{BASE}/stations", data={"id": 33562, "name": "Вінниця", "region": "Вінницька"}))
```

```
POST /stations → 422 {'detail': [{'type': 'model_attributes_type', 'loc': ['body'], 'msg': 'Input should be a valid dictionary or object to extract fields from', 'input': 'id=33562&name=%D0%92%D1%96%D0%BD%D0%BD%D0%B8%D1%86%D1%8F&region=%D0%92%D1%96%D0%BD%D0%BD%D0%B8%D1%86%D1%8C%D0%BA%D0%B0'}]}
```

`data=` надсилає дані як **HTML-форму** (`id=33562&name=...`), а не як JSON. Сервер чекав JSON-об'єкт і відповів `422`. **Для JSON API завжди `json=`.**

| У `requests` | Куди йдуть дані | Коли |
|---|---|---|
| `params={"hour": 12}` | в адресу після `?` | фільтри для `GET` |
| `json={"name": ...}` | у тіло як JSON | `POST`, `PATCH`, `PUT` |
| `data={...}` | у тіло як HTML-форма | майже ніколи для JSON API |

## 11. Змінюємо станцію: `PATCH /stations/{station_id}` { #patch }

### 11.1 Пишемо

`PATCH` міняє **лише ті поля, які надіслали**. Тому у формі для зміни всі поля необов'язкові (`= None`): клієнт надішле одне, два або всі.

```python
class StationPatch(BaseModel):
    name: str | None = None
    region: str | None = None


@app.patch("/stations/{station_id}")
def update_station(station_id: int, changes: StationPatch):
    if not query("SELECT id FROM stations WHERE id = ?", (station_id,)):
        raise HTTPException(status_code=404, detail="Станцію не знайдено")
    for field, value in changes.model_dump(exclude_unset=True).items():
        execute(f"UPDATE stations SET {field} = ? WHERE id = ?", (value, station_id))
    return query("SELECT id, name, region FROM stations WHERE id = ?", (station_id,))[0]
```

Тут два аргументи з різних місць запиту: `station_id` — з **адреси**, `changes` — з **тіла**.

**`exclude_unset=True`** — «дай лише поля, які клієнт справді надіслав». Без нього `model_dump()` поверне й `"region": None`, і `UPDATE` запише в базу `NULL` замість регіону, хоча його ніхто не чіпав. Перевір сам:

```python
changes = StationPatch(name="Ужгород (аеропорт)")
print(changes.model_dump())                      # усі поля, навіть не надіслані
print(changes.model_dump(exclude_unset=True))    # лише надіслані
```

```
{'name': 'Ужгород (аеропорт)', 'region': None}
{'name': 'Ужгород (аеропорт)'}
```

### 11.2 Звертаємось

```python
show(requests.patch(f"{BASE}/stations/33631", json={"name": "Ужгород (аеропорт)"}))
show(requests.get(f"{BASE}/stations/33631"))   # region не змінився
```

```
PATCH /stations/33631 → 200 {'id': 33631, 'name': 'Ужгород (аеропорт)', 'region': 'Закарпатська'}
GET /stations/33631 → 200 {'id': 33631, 'name': 'Ужгород (аеропорт)', 'region': 'Закарпатська'}
```

> Є ще метод `PUT`: він **замінює весь ресурс** і чекає всі поля. Для зміни кількох полів зручніший `PATCH`. Детальніше — у поглибленні.

## 12. Видаляємо станцію: `DELETE /stations/{station_id}` { #delete }

### 12.1 Пишемо

```python
@app.delete("/stations/{station_id}", status_code=204)
def delete_station(station_id: int):
    if not query("SELECT id FROM stations WHERE id = ?", (station_id,)):
        raise HTTPException(status_code=404, detail="Станцію не знайдено")
    execute("DELETE FROM observations WHERE station_id = ?", (station_id,))   # спершу спостереження станції
    execute("DELETE FROM stations WHERE id = ?", (station_id,))
```

`204 No Content` — «зроблено, і показувати нічого». Функція нічого не повертає, і відповідь буде **без тіла**.

### 12.2 Звертаємось

🔮 Що повернуть два однакові `DELETE` поспіль?

```python
first = requests.delete(f"{BASE}/stations/33631")
print(first.status_code, repr(first.text))   # тіла немає: порожній рядок

show(requests.delete(f"{BASE}/stations/33631"))
show(requests.get(f"{BASE}/stations/33631"))
```

```
204 ''
DELETE /stations/33631 → 404 {'detail': 'Станцію не знайдено'}
GET /stations/33631 → 404 {'detail': 'Станцію не знайдено'}
```

Перший раз `204`, другий `404`: станції вже немає.

> Не викликай `response.json()` на відповіді `204`: тіла немає, і отримаєш помилку `JSONDecodeError`. Спершу перевір `status_code`.

## 13. Наш API звертається до чужих: `GET /stations/{station_id}/summary` { #summary }

### 13.1 Навіщо

Бот, скрипт і звіт хочуть одне й те саме: «все про станцію одним запитом». Якщо кожен клієнт сам ходитиме в геокодер, прогноз і сонце, то логіка дублюється в кожному. А коли Open-Meteo змінить параметр, лагодити доведеться всіх. Тому збагачення робить **наш сервер**:

```
клієнт ──GET /stations/33393/summary──▶ наш API ──▶ SQLite: stations, observations (наші дані)
                                               ├──▶ geocode()          → Open-Meteo Geocoding
                                               ├──▶ current_weather()  → Open-Meteo Forecast
                                               └──▶ sun_times()        → Sunrise-Sunset
клієнт ◀──────── один JSON ─────────────────── наш API
```

Усередині ендпоінта наш сервер сам стає **клієнтом** чужих API. Функції з розділу 2 вже готові, лишилось їх викликати.

### 13.2 Пишемо

```python
COORDS = {}   # кеш: координати міста не змінюються, тож геокодер питаємо один раз на станцію


@app.get("/stations/{station_id}/summary")
def station_summary(station_id: int):
    rows = query("SELECT id, name, region FROM stations WHERE id = ?", (station_id,))
    if not rows:
        raise HTTPException(status_code=404, detail="Станцію не знайдено")
    station = rows[0]
    observed = query("SELECT time, temperature, pressure, wind_speed, humidity FROM observations "
                     "WHERE station_id = ? ORDER BY time DESC LIMIT 1", (station_id,))
    latest = observed[0] if observed else None

    try:
        if station_id not in COORDS:
            COORDS[station_id] = geocode(station["name"])
        place = COORDS[station_id]
        if place is None:
            raise HTTPException(status_code=502, detail="Геокодер не знайшов місто")
        weather = current_weather(place["latitude"], place["longitude"])
        sun = sun_times(place["latitude"], place["longitude"])
    except requests.RequestException:
        raise HTTPException(status_code=502, detail="Зовнішній сервіс не відповідає")

    return {"station": station, "observed": latest, "location": place,
            "forecast_now": weather, "sun": sun}
```

| Рядок | Що означає |
|---|---|
| `query(... ORDER BY time DESC LIMIT 1)` | **наші** дані з бази: останнє спостереження зі справжньої телеграми |
| `COORDS` | кеш: другий запит до тієї ж станції не піде в геокодер |
| `geocode`, `current_weather`, `sun_times` | **чужі** дані: наш сервер звертається до трьох API |
| `except requests.RequestException` | чужий API не відповів (немає мережі, тайм-аут, помилка 5xx) |
| `502 Bad Gateway` | «я посередник, і сервіс, до якого я ходив, мене підвів». Клієнт бачить, що проблема **не в його запиті** |
| `return {...}` | один JSON, у якому склеєно наше й чуже |

### 13.3 Звертаємось

Браузер: http://127.0.0.1:8033/stations/33393/summary

`json.dumps(..., indent=2, ensure_ascii=False)` друкує вкладений JSON красиво і з українськими літерами:

```python
import json

response = requests.get(f"{BASE}/stations/33393/summary", timeout=30)
print(response.status_code)
print(json.dumps(response.json(), indent=2, ensure_ascii=False))
```

??? success "Результат"
    ```
    200
    {
      "station": {
        "id": 33393,
        "name": "Львів",
        "region": "Львівська"
      },
      "observed": {
        "time": "2026-12-04T03:00Z",
        "temperature": -0.1,
        "pressure": 996.9,
        "wind_speed": 2.0,
        "humidity": 97.0
      },
      "location": {
        "latitude": 49.83826,
        "longitude": 24.02324,
        "region": "Львівська Область",
        "population": 717273
      },
      "forecast_now": {
        "time": "2026-12-04T07:30",
        "temperature": 0.5,
        "humidity": 95,
        "wind_speed": 2.6
      },
      "sun": {
        "sunrise": "08:03",
        "sunset": "16:24",
        "day_length_hours": 8.3
      }
    }
    ```

Порівняй `observed` (що **виміряла** станція, час в UTC) і `forecast_now` (що **розрахувала** модель, київський час). Наш знімок телеграм зроблено раніше, тому час може не збігатися. Якщо оновити знімок (розділ 16), можна порівнювати вимір і модель на один момент.

🔮 Що відповість `summary` для станції, якої немає? До чужих API сервер навіть не дійде:

```python
show(requests.get(f"{BASE}/stations/99999/summary"))
```

```
GET /stations/99999/summary → 404 {'detail': 'Станцію не знайдено'}
```

## 14. Клієнти нашого API — інші програми { #clients }

Наш API потрібен не лише сайту. Його клієнти — **будь-які програми**, які вміють надіслати HTTP-запит:

| Клієнт | Що робить | Які ендпоінти бере |
|---|---|---|
| скрипт за розкладом (cron) | щоранку шукає мороз і надсилає попередження | `/stations`, `/stations/{id}/observations` |
| аналітик у pandas | будує таблицю по всіх станціях і зберігає CSV | `/stations`, `/stations/{id}/summary` |
| Telegram-бот (урок 48) | на `/weather Львів` відповідає карткою | `/stations/{id}/summary` |
| сервіс іншої команди | пише на JavaScript, Go, Java — неважливо | будь-які |

Жоден із них не знає, що всередині є SQLite, SQL-запити, ogimet чи Open-Meteo. Вони знають **лише адреси**. Це головна ідея API: межа, за якою можна змінювати що завгодно.

### 14.1 Клієнт 1: скрипт «попередження про мороз»

Окрема програма, якій потрібні тільки наші дані: проходить по всіх станціях і шукає температуру нижче −10 °C.

```python
FROST = -10.0

stations = requests.get(f"{BASE}/stations", timeout=10).json()
for station in stations:
    observations = requests.get(f"{BASE}/stations/{station['id']}/observations", timeout=10).json()
    if not observations:
        continue
    coldest = min(observations, key=lambda obs: obs["temperature"])
    if coldest["temperature"] <= FROST:
        print(f"⚠️ {station['name']}: {coldest['temperature']} °C о {coldest['time']}")
```

```
⚠️ Чернігів: -11.7 °C о 2026-12-01T06:00Z
⚠️ Рівне: -11.0 °C о 2026-12-02T00:00Z
⚠️ Львів: -12.6 °C о 2026-12-02T03:00Z
⚠️ Тернопіль: -15.6 °C о 2026-12-02T06:00Z
⚠️ Хмельницький: -13.5 °C о 2026-12-02T03:00Z
⚠️ Дніпро: -10.4 °C о 2026-12-02T06:00Z
```

### 14.2 Клієнт 2: звіт у pandas по всіх станціях

Друга програма бере збагачений `summary` для кожної станції і складає таблицю. Перший запуск триває кілька секунд: наш сервер для кожної станції ходить у три чужі API. Повторний — швидший, бо координати вже в кеші.

```python
import pandas as pd

rows = []
for station in requests.get(f"{BASE}/stations", timeout=10).json():
    response = requests.get(f"{BASE}/stations/{station['id']}/summary", timeout=60)
    if response.status_code != 200:
        print("пропускаю", station["name"], response.status_code, response.json())
        continue
    summary = response.json()
    rows.append({
        "станція": station["name"],
        "виміряно, °C": summary["observed"]["temperature"],
        "модель зараз, °C": summary["forecast_now"]["temperature"],
        "схід": summary["sun"]["sunrise"],
        "захід": summary["sun"]["sunset"],
        "день, год": summary["sun"]["day_length_hours"],
        "населення": summary["location"]["population"],
    })

report = pd.DataFrame(rows)
report.to_csv("stations_report.csv", index=False)
report
```

??? success "Результат"
    ```
             станція  виміряно, °C  модель зараз, °C   схід  захід  день, год  \
    0       Чернігів           1.0               0.3  07:42  15:47        8.1   
    1           Суми          -3.7              -3.5  07:25  15:36        8.2   
    2          Рівне           0.3               0.2  07:58  16:12        8.2   
    3        Житомир           0.8              -0.2  07:46  16:04        8.3   
    4           Київ           1.0               0.1  07:40  15:55        8.3   
    5          Львів          -0.1               0.5  08:03  16:24        8.3   
    6      Тернопіль           0.7              -0.0  07:56  16:19        8.4   
    7   Хмельницький           0.2              -0.1  07:50  16:14        8.4   
    8        Полтава          -3.6              -3.6  07:20  15:43        8.4   
    9          Одеса          -0.1              -0.4  07:23  16:10        8.8   
    10        Харків          -4.4              -4.2  07:15  15:34        8.3   
    11        Дніпро          -3.5              -2.9  07:13  15:46        8.5   

        населення  
    0      282747  
    1      256474  
    2      243873  
    3      261624  
    4     2952301  
    5      717273  
    6      225238  
    7      274452  
    8      279593  
    9     1010537  
    10    1421125  
    11     968502
    ```

Таблиця збагачена з чотирьох джерел: телеграми ogimet (через **наш** API), координати й населення, модель Open-Meteo, світловий день. Аналітик написав лише цикл із запитами до нас.

### 14.3 Клієнт іншою мовою

Нашому серверу все одно, хто питає. Ось той самий запит з JavaScript (браузер чи Node.js) і з терміналу:

```javascript
const response = await fetch("http://127.0.0.1:8033/stations/33393/summary");
const summary = await response.json();
console.log(summary.station.name, summary.sun.sunrise);
```

```bash
curl http://127.0.0.1:8033/stations/33393/summary
```

## 15. Шпаргалка: створити ↔ звернутися { #cheatsheet }

| Ендпоінт на сервері | Звернення з `requests` | Успіх | Типові помилки |
|---|---|---|---|
| `@app.get("/stations")` | `requests.get(f"{BASE}/stations")` | `200` | — |
| `@app.get("/stations/{station_id}")` | `requests.get(f"{BASE}/stations/33345")` | `200` | `404` немає, `422` не число |
| аргумент `hour: int \| None = None` | `requests.get(url, params={"hour": 12})` | `200`, можливо `[]` | `422` не число |
| `@app.post("/stations", status_code=201)` + `StationIn` | `requests.post(url, json={...})` | `201` | `422` тіло, `409` вже є |
| `@app.patch("/stations/{station_id}")` + `StationPatch` | `requests.patch(url, json={"name": ...})` | `200` | `404`, `422` |
| `@app.delete("/stations/{station_id}", status_code=204)` | `requests.delete(url)` | `204` | `404` |

І що при цьому відбувається в базі:

| Метод | SQL усередині ендпоінта | Код успіху |
|---|---|---|
| `GET` | `SELECT` | `200` |
| `POST` | `INSERT` | `201` |
| `PATCH` | `UPDATE` | `200` |
| `DELETE` | `DELETE` | `204` |

Коли щось пішло не так, дивись на код:

| Код | Що він каже | Що перевірити |
|---|---|---|
| `404` + `"Not Found"` | такої **адреси** немає | одруківка в шляху? |
| `404` + наше повідомлення | адреса є, а **запису** немає | правильний id? |
| `405` | адреса є, **метод** не той | `get` чи `post`? |
| `422` | дані не пройшли перевірку | `loc` у тілі відповіді покаже, яке поле |
| `500` | впала **функція на сервері** | помилка в нашому коді: `IndexError`, помилка в SQL (`sqlite3.OperationalError`) |

Усі ендпоінти, які ми вже додали:

```python
for route in app.routes:
    if hasattr(route, "methods") and not route.path.startswith(("/docs", "/redoc", "/openapi")):
        print(f"{', '.join(sorted(route.methods)):7} {route.path}")
```

```
GET     /hello
GET     /stations
GET     /stations/{station_id}
GET     /stations/{station_id}/observations
POST    /stations
PATCH   /stations/{station_id}
DELETE  /stations/{station_id}
GET     /stations/{station_id}/summary
```

## Практика { #practice }

### Задача 1. Останнє спостереження: `GET /stations/{station_id}/latest`

Напиши тіло ендпоінта:

- немає станції → `404` з `detail="Станцію не знайдено"`;
- станція є, але спостережень немає → `404` з `detail="Спостережень ще немає"`;
- інакше → спостереження з найбільшим `time`.

Підказка: найсвіжіше спостереження дає SQL `... WHERE station_id = ? ORDER BY time DESC LIMIT 1`.

??? example "Розв'язок"
    ```python
    @app.get("/stations/{station_id}/latest")
    def latest_observation(station_id: int):
        if not query("SELECT id FROM stations WHERE id = ?", (station_id,)):
            raise HTTPException(status_code=404, detail="Станцію не знайдено")
        rows = query("SELECT time, temperature, pressure, wind_speed, humidity FROM observations "
                     "WHERE station_id = ? ORDER BY time DESC LIMIT 1", (station_id,))
        if not rows:
            raise HTTPException(status_code=404, detail="Спостережень ще немає")
        return rows[0]
    ```

### Задача 2. Додати спостереження: `POST /stations/{station_id}/observations`

1. Опиши форму `ObservationIn` з полями `time: str` і `temperature: float`.
2. Напиши ендпоінт: немає станції → `404`; інакше додай рядок у таблицю `observations` (`INSERT INTO observations (station_id, time, temperature) VALUES (?, ?, ?)`) і поверни спостереження зі статусом `201`.

??? example "Розв'язок"
    ```python
    class ObservationIn(BaseModel):
        time: str
        temperature: float


    @app.post("/stations/{station_id}/observations", status_code=201)
    def add_observation(station_id: int, observation: ObservationIn):
        if not query("SELECT id FROM stations WHERE id = ?", (station_id,)):
            raise HTTPException(status_code=404, detail="Станцію не знайдено")
        execute("INSERT INTO observations (station_id, time, temperature) VALUES (?, ?, ?)",
                (station_id, observation.time, observation.temperature))
        return observation.model_dump()
    ```

### Задача 3. Тепер ми клієнт: звіт по станції

Напиши функцію `station_report(station_id)`, яка **лише через запити до API** (без доступу до бази напряму) повертає:

```python
{"name": "Київ", "count": 72, "max_temperature": 1.0}
```

Якщо станції немає (`404`), поверни `None`. Якщо спостережень немає, `max_temperature` має бути `None`.

Тобі знадобляться два ендпоінти: `GET /stations/{station_id}` і `GET /stations/{station_id}/observations`.

??? example "Розв'язок"
    ```python
    def station_report(station_id):
        response = requests.get(f"{BASE}/stations/{station_id}")
        if response.status_code == 404:
            return None
        response.raise_for_status()
        station = response.json()

        observations = requests.get(f"{BASE}/stations/{station_id}/observations").json()
        temperatures = [obs["temperature"] for obs in observations]
        return {
            "name": station["name"],
            "count": len(temperatures),
            "max_temperature": max(temperatures) if temperatures else None,
        }
    ```

### Задача 4. Ще один чужий API: якість повітря

Open-Meteo має ще один безкоштовний API — якість повітря: [документація](https://open-meteo.com/en/docs/air-quality-api).

Приклад адреси: https://air-quality-api.open-meteo.com/v1/air-quality?latitude=49.84&longitude=24.02&current=pm10,pm2_5

Напиши функцію `air_quality(latitude, longitude)`, яка повертає словник `{"pm10": ..., "pm2_5": ...}` (мікрограми на м³) з поля `current` відповіді. Користуйся тією самою схемою: `requests.get(..., params=..., timeout=10)` → `raise_for_status()` → `.json()`.

??? example "Розв'язок"
    ```python
    def air_quality(latitude, longitude):
        response = requests.get(
            "https://air-quality-api.open-meteo.com/v1/air-quality",
            params={"latitude": latitude, "longitude": longitude, "current": "pm10,pm2_5"},
            timeout=10,
        )
        response.raise_for_status()
        current = response.json()["current"]
        return {"pm10": current["pm10"], "pm2_5": current["pm2_5"]}
    ```

### Задача 5. Перенеси на іншу тему

Спроєктуй **на папері** (таблиця, як у розділі 4.3) API для бібліотеки: книжки й видачі. Для кожного рядка: метод, адреса, SQL, код успіху, коди помилок. Лише після цього реалізуй два-три ендпоінти і звернись до кожного хоча б двома способами.

## 16. Як це запускають поза ноутбуком { #run }

У справжньому проєкті все те саме лежить у **файлі**. Поруч із ноутбуком є `stations_api.py`: усі ендпоінти цього уроку, включно з розв'язками задач.

1. Відкрий термінал у папці уроку.
2. Запусти сервер:

   ```bash
   uvicorn stations_api:app --reload
   ```

   `stations_api` — ім'я файлу без `.py`, `app` — змінна з `FastAPI()` у ньому. `--reload` перезапускає сервер, коли ти зберігаєш файл, тож перезапускати вручну не треба.
3. Сервер слухає **порт 8000**: http://127.0.0.1:8000/stations і http://127.0.0.1:8000/docs.
4. Звертайся так само, тільки з `BASE = "http://127.0.0.1:8000"`.

Справжній метеосервіс уроку (`meteo_api/app.py`) побудований з **тих самих цеглинок**: декоратор з методом і адресою, параметри шляху, `params`, форми тіла, `HTTPException`. Він лише має більше адрес і бере дані з реальних метеотелеграм:

```python
@app.get("/api/v1/stations/{wmo}/observations")
@app.post("/api/v1/stations/{wmo}/observations", status_code=201)
@app.patch("/api/v1/stations/{wmo}/observations/{moment}")
@app.delete("/api/v1/stations/{wmo}/observations/{moment}", status_code=204)
```

`/api/v1` на початку — просто префікс: «це API, версія 1».

### Як оновити дані { #refresh }

Знімок у `meteo_snapshot/` зроблено двома командами з папки уроку:

```bash
python -m meteo_api.fetch_snapshot --days 3       # 1) завантажити свіжі телеграми з ogimet.com
python -m meteo_api.prepare_lesson_data           # 2) розкодувати їх у базу meteo_snapshot/meteo.db
```

Перша команда — теж клієнт чужого API (урок 32): вона робить по запиту на кожну станцію з паузою між ними, щоб не перевантажувати ogimet. Друга розкодовує телеграми бібліотекою `pymetdecoder` і записує їх у таблиці `stations` і `observations` бази SQLite. Після цього перезапусти ноутбук, і API віддаватиме дані за останні три доби.

```python
server.should_exit = True   # зупинити сервер наприкінці заняття
```

## Підсумок

| Що | Як |
|---|---|
| API | контракт: адреси, методи, параметри, коди й тіла відповідей; від мови й фреймворку не залежить |
| REST | адреса називає річ, метод — дію, код — результат |
| Дизайн | таблиця «метод · адреса · SQL · успіх · помилки» ще до коду |
| Ендпоінт і база | `GET` → `SELECT`, `POST` → `INSERT`, `PATCH` → `UPDATE`, `DELETE` → `DELETE`; значення лише через `?` |
| Створити ендпоінт | `@app.<метод>("/адреса")` над функцією |
| Віддати дані | `return query("SELECT ...")` — список словників → JSON, код `200` |
| Змінна частина адреси | `{station_id}` в адресі + аргумент з тим самим ім'ям |
| Фільтр | аргумент, якого немає в адресі (`hour: int \| None = None`) → `?hour=12` |
| Тіло запиту | аргумент з типом `BaseModel` |
| Інший код успіху | `status_code=201` / `204` у декораторі |
| Помилка для клієнта | `raise HTTPException(status_code=404, detail="...")` |
| Звернутися | браузер (лише `GET`), `requests.get/post/patch/delete`, `curl -X`, `/docs` |
| Дані в запиті з `requests` | `params=` — в адресу, `json=` — у тіло |
| Звернутися до чужого API | документація → `requests.get(адреса, params=..., timeout=10)` → `raise_for_status()` → `.json()` |
| Збагачення | ендпоінт викликає чужі API і склеює їхні відповіді зі своїми даними |
| Чужий API не відповів | `except requests.RequestException` → `HTTPException(502)` |
| Клієнти нашого API | будь-які програми: скрипт, pandas, бот, сервіс іншою мовою; знають лише адреси |

## Самоперевірка

1. Що таке ендпоінт? Назви дві його частини на сервері.
2. Чим відрізняються `@app.get("/stations")` і `@app.post("/stations")`, якщо адреса однакова?
3. Звідки FastAPI знає, що `station_id` треба брати з адреси, а `hour` — з частини після `?`?
4. Чому для `POST` не підходить рядок адреси браузера? Чим тоді звернутися?
5. `requests.post(url, data={...})` повертає `422`. Що виправити?
6. Яка різниця між `404` з `"Not Found"` і `404` з `"Станцію не знайдено"`?
7. Навіщо `exclude_unset=True` у `PATCH`?
8. Чому `DELETE` повертає `204`, і чим це небезпечно для `response.json()`?
9. Чому парсити HTML чужого сайту гірше, ніж звертатися до його API?
10. Які шість питань ставимо до документації чужого API?
11. Навіщо збагачення робить наш сервер (`/summary`), а не кожен клієнт сам?
12. Що означає `502`, і чому в `/summary` ми відповідаємо саме ним, а не `500`?
13. Назви три домовленості REST. Що не так з адресою `POST /deleteStation?id=5`?
14. Що з нашого дизайну (розділ 4.3) залежить від FastAPI, а що — ні?
15. Який SQL стоїть за `GET`, `POST`, `PATCH`, `DELETE`?

??? success "Відповіді"
    1. Метод + адреса (декоратор) і функція, яка відповідає.
    2. Різний метод — різні ендпоінти: перший читає список, другий створює станцію.
    3. `station_id` є в шаблоні адреси `{station_id}`, а `hour` у шаблоні немає, тож це параметр запиту.
    4. Браузер з рядка адреси надсилає лише `GET`. Для `POST` — `requests.post(..., json=...)`, `curl -X POST` або `/docs`.
    5. Замінити `data=` на `json=`.
    6. Перший — немає такої адреси (відповідає FastAPI); другий — адреса є, немає запису (наш `HTTPException`).
    7. Щоб змінити лише надіслані поля і не затерти решту значенням `None`.
    8. `204` означає «без тіла»; `response.json()` на порожньому тілі кидає `JSONDecodeError`.
    9. HTML зроблено для людей: зміниться розмітка — і програма зламається або візьме не те. API — домовленість саме для програм: адреса, параметри, JSON.
    10. Базова адреса, метод, параметри, чи потрібен ключ, що у відповіді (поля й одиниці), ліміти.
    11. Знання про чужі API (адреси, параметри, одиниці) живе в одному місці. Клієнти простіші, а коли чужий API зміниться, лагодимо лише сервер.
    13. Адреса називає річ, метод — дію, код — результат. У `POST /deleteStation?id=5` дія сидить в адресі, метод не той, а id — у параметрі: має бути `DELETE /stations/5`.
    14. Від FastAPI залежить лише спосіб запису (декоратори, анотації типів). Адреси, методи, коди і SQL — це дизайн, він однаковий для будь-якої мови й фреймворку.
    15. `SELECT`, `INSERT`, `UPDATE`, `DELETE`.
    12. `502 Bad Gateway` — «я посередник, і сервіс за мною не відповів». Клієнт бачить, що його запит правильний, а `500` означав би помилку в нашому коді.

## Що далі

- **Ще безкоштовні API для практики:** [Nager.Date](https://date.nager.at/) (державні свята, `…/api/v3/PublicHolidays/2026/UA`), [REST Countries](https://restcountries.com/) (країни), [Open Library](https://openlibrary.org/developers/api) (книжки). Знайди потрібні поля за тими самими шістьма питаннями.
- **[Поглиблення: як проєктувати API](lesson_33_deep.md)** — повтор запитів та ідемпотентність, `PUT` проти `PATCH`, пагінація, однаковий формат помилок, версії, інші типи API. Ноутбук: `note_lesson_33_rest_deep.ipynb`.
- **Урок 37** — Pydantic детально: обмеження полів (`Field(ge=-80, le=60)`), вкладені моделі.
- **Уроки 38–39** — FastAPI з PostgreSQL і SQLAlchemy: ті самі ендпоінти, але замість SQLite-файлу сервер бази даних, а замість ручного SQL — ORM.

## Документація і джерела

- [FastAPI: First Steps](https://fastapi.tiangolo.com/tutorial/first-steps/) — перший ендпоінт і `/docs`.
- [FastAPI: Path Parameters](https://fastapi.tiangolo.com/tutorial/path-params/), [Query Parameters](https://fastapi.tiangolo.com/tutorial/query-params/), [Request Body](https://fastapi.tiangolo.com/tutorial/body/).
- [FastAPI: Handling Errors](https://fastapi.tiangolo.com/tutorial/handling-errors/) — `HTTPException`.
- [Requests: Quickstart](https://requests.readthedocs.io/en/latest/user/quickstart/) — `params=`, `json=`, `response.json()`.
- [MDN: HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status).
- Презентація уроку — `Від проблеми до API.html` у папці уроку (відкрий у браузері): 18 інтерактивних екранів, працює без інтернету.
- Докладна інструкція із запуску — [`README.md`](https://github.com/NikoriakViktor/PY-Course-Victor-Nikoriak-22-09-2026/blob/main/module_4/lessons/lesson_33_rest_api_design/README.md) у папці уроку.
- Чужі API, погода: [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api), [Open-Meteo Forecast](https://open-meteo.com/en/docs), [Open-Meteo Air Quality](https://open-meteo.com/en/docs/air-quality-api), [Sunrise-Sunset](https://sunrise-sunset.org/api).
- Чужі API, фінанси: [НБУ — відкриті дані](https://bank.gov.ua/ua/open-data/api-dev), [ПриватБанк](https://api.privatbank.ua/#p24/exchange), [Frankfurter](https://frankfurter.dev/), [CoinGecko](https://docs.coingecko.com/reference/simple-price).
- Чужі API, нерухомість і міграція: Eurostat — [індекс цін на житло `prc_hpi_q`](https://ec.europa.eu/eurostat/databrowser/view/prc_hpi_q/default/table), [українці під тимчасовим захистом `migr_asytpsm`](https://ec.europa.eu/eurostat/databrowser/view/migr_asytpsm/default/table), [опис API](https://ec.europa.eu/eurostat/web/user-guides/data-browser/api-data-access/api-detailed-guidelines/api-statistics).
- Чужі API, інше: [Nager.Date — свята](https://date.nager.at/Api), [Open Library](https://openlibrary.org/dev/docs/api/search), [GitHub REST API](https://docs.github.com/en/rest), [Вікіпедія REST API](https://uk.wikipedia.org/api/rest_v1/).
- Бібліотеки Python: [`sqlite3`](https://docs.python.org/uk/3/library/sqlite3.html), [`json`](https://docs.python.org/uk/3/library/json.html), [`urllib.request`](https://docs.python.org/uk/3/library/urllib.request.html); обгортки над веб-API: [yfinance](https://ranaroussi.github.io/yfinance/), [PyGithub](https://pygithub.readthedocs.io/), [python-telegram-bot](https://docs.python-telegram-bot.org/), [boto3](https://boto3.amazonaws.com/v1/documentation/api/latest/index.html).
- [ogimet.com](https://www.ogimet.com/) — джерело телеграм SYNOP.
