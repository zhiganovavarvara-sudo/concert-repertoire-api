# Concert Repertoire API

Серверное REST API приложение для управления музыкальным репертуаром и автоматического составления концертных программ с учётом временного лимита и жанровой направленности.

## Функциональность

Приложение предоставляет следующие эндпоинты:
* `GET /pieces` — получение списка всех музыкальных произведений (поддерживается фильтрация по параметру `genre`).
* `POST /pieces` — добавление нового произведения в репертуар (название, композитор, длительность в секундах, жанр).
* `DELETE /pieces/{piece_id}` — удаление произведения по его идентификатору.
* `POST /concerts/generate` — автоматическое формирование программы концерта под заданный лимит времени (`max_duration_minutes`) и выбранный жанр.

## Стек технологий

* **Python 3.11 + FastAPI** — разработка REST API, валидация данных (Pydantic) и автоматическая генерация спецификации OpenAPI.
* **Pytest + HTTPX** — модульное и интеграционное тестирование эндпоинтов.
* **Docker** — контейнеризация приложения для воспроизводимого развёртывания.
* **GitHub Actions** — автоматизация процессов CI/CD (тестирование при Pull Request, сборка образа и деплой документации при обновлении `main`).
* **GitHub Container Registry (`ghcr.io`)** — хранение и публикация готового Docker-образа.
* **GitHub Pages** — хостинг интерактивной документации Swagger UI.

## Документация API (Swagger UI)

Актуальная интерактивная документация автоматически генерируется из кода и доступна по ссылке в разделе **About** данного репозитория (GitHub Pages).

## Запуск проекта

### 1. Запуск из готового Docker-образа (GHCR)

```bash
docker pull ghcr.io/zhiganovavarvara-sudo/concert-repertoire-api:latest
docker run -p 8000:8000 ghcr.io/zhiganovavarvara-sudo/concert-repertoire-api:latest
```

После запуска локальная документация будет доступна по адресу `http://localhost:8000/docs`.

### 2. Локальный запуск для разработки и тестирования

```bash
# Создание и активация виртуального окружения
python -m venv venv
source venv/bin/activate  # для Windows: venv\Scripts\activate.bat

# Установка зависимостей
pip install -r requirements.txt

# Запуск автоматических тестов
pytest

# Запуск сервера
uvicorn app.main:app --reload
```

## CI/CD пайплайны

* **Run Tests on PR (`.github/workflows/ci-tests.yml`)** — запускается при создании или обновлении Pull Request в ветку `main`. Проверяет корректность работы всех тестов через `pytest`.
* **Build and Deploy (`.github/workflows/cd-deploy.yml`)** — запускается при каждом push в ветку `main`. Собирает Docker-образ и публикует его в `ghcr.io`, а также обновляет схему `openapi.json` и публикует Swagger UI на GitHub Pages.
