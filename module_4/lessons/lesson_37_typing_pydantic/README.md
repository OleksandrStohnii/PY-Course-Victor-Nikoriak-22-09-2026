# Урок 37. Типи і Pydantic

Матеріали уроку: ноутбук, презентація, міст від DRF до Pydantic і перший крок проєкту `news_hub`.
Розбір — [урок 37 у книзі курсу](https://nikoriakviktor.github.io/PY-Course-Victor-Nikoriak-22-09-2026/modules/m4/lesson_37/).

## Що змінилось порівняно з уроком 36

В уроці 36 тіло POST /api/notes/ перевіряли двічі: серіалізатор DRF у `crispy_notes_project` і модель Pydantic
`NoteIn` у `fastapi_notes.py`. Урок 37 бере Pydantic окремо — без FastAPI, без сервера, без бази — і переносить
його на нові дані: новини, які парсить `news_hub`.

| Урок 36 | Урок 37 |
|---|---|
| Pydantic — частина FastAPI-ендпоінта | Pydantic сам по собі: `model_validate`, `ValidationError`, валідатори |
| Дані — нотатки | Ті самі нотатки в мості (`bridge_serializer_vs_pydantic.py`), далі — новини (`NewsItem` у `news_hub`) |
| Типи — для FastAPI | Анотації типів для mypy і для людей: `TypedDict`, `Optional`, `list[...]` |

## Карта коду

| Файл | Роль |
|---|---|
| `bridge_serializer_vs_pydantic.py` | Міст з уроку 36: `NoteInputSerializer` (DRF) і `NoteIn` (Pydantic) на тих самих трьох наборах даних — добрі, погані, із зайвим полем `user`. Друкує, що спільне й що різне |
| [`news_hub/`](news_hub/README.md) | Крок 1 новинного агрегатора: типізований парсер, модель `NewsItem`, тести — інструкція в його README |
| `note_lesson_37_pydantic.ipynb` | Ноутбук уроку (з розв'язками); `…_student.ipynb` — без розв'язків |
| `Як Pydantic перевіряє дані.html` | Презентація — відкрий у браузері |

HTTP-ендпоінтів у мості немає: це скрипт, тож Swagger тут не потрібен.

## Книга

| Тема | Де читати (книга FastAPI News Hub) |
|---|---|
| Анотації типів | [Що читає FastAPI, а що лише mypy](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/type_hints/) |
| Моделі Pydantic 2 | [Моделі Pydantic 2](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/pydantic_models/) |
| `ValidationError` | [Структура помилки і як показати людині](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/validation_error/) |
| Зайві поля, `extra="forbid"` | [`ConfigDict`](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/config_dict/) |
| Де перевіряти дані | [Межа довіри](https://nikoriakviktor.github.io/news_hub/02_typing_and_pydantic/trust_boundary/) |
| Серіалізатор DRF ↔ модель Pydantic | [Від Django до FastAPI: серіалізатори](https://nikoriakviktor.github.io/news_hub/reference/django_to_fastapi/#serializers) |
| Практика на проєкті | [Модель `NewsItem`](https://nikoriakviktor.github.io/news_hub/tutorials/01_typing_pydantic/newsitem_model/) |

## Запуск моста крок за кроком

**1. Перейди в папку уроку** (з кореня репозиторію):

```bash
cd module_4/lessons/lesson_37_typing_pydantic
```

**2. Створи віртуальне середовище:**

```bash
python -m venv .venv
```

**3. Увімкни його.** Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux / macOS:

```bash
source .venv/bin/activate
```

**4. Встанови Pydantic і (для порівняння) Django з DRF:**

```bash
pip install pydantic django djangorestframework
```

Без Django і DRF скрипт теж працює — покаже лише Pydantic.

**5. Спершу передбач результат кожного прикладу, потім запусти:**

```bash
python bridge_serializer_vs_pydantic.py
```

## Що подивитися у виводі

- **Добрі дані:** `"priority": "2"` — рядок; обидва перетворюють його на число. DRF повертає словник
  `validated_data`, Pydantic — об'єкт з атрибутами.
- **Погані дані:** DRF збирає `serializer.errors` (у API це 400), Pydantic кидає `ValidationError` (FastAPI віддасть 422).
- **Зайве поле `user`:** обидва мовчки його відкидають. Як заборонити зайві поля — в останньому рядку виводу.

Проєкт `news_hub` (парсер, `NewsItem`, pytest, mypy) запускається за [його README](news_hub/README.md).
