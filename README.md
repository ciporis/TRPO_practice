# Минисервис публикаций

Django-приложение со списком статей, созданием и редактированием. Используется существующая модель Post, поэтому ранее созданные публикации также доступны в списке. Новая форма содержит только заголовок и текст. Существующие маршруты `/board/` сохранены.

## Запуск

В рабочем Python-окружении с зависимостями из `requirements.txt`:

```powershell
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Подключение к PostgreSQL задаётся в `req_proj/settings.py`. Для входа используйте созданную учётную запись или существующего пользователя. Главная страница перенаправляет на `/articles`.

| Страница | Адрес |
| --- | --- |
| Все статьи | `/articles` |
| Создание | `/articles/create` |
| Редактирование | `/articles/<id>/edit` |

Чтение доступно всем, создание — после входа, редактирование — только автору. Заголовок: от 5 до 100 символов; текст обязателен. Новые маршруты не используют старое ограничение в 4 публикации в сутки.

## Простое JSON API

Адреса без завершающего слеша:

| Метод | Адрес | Результат |
| --- | --- | --- |
| GET | `/api/articles` | `{"articles": [...]}` |
| GET | `/api/articles/<id>` | Одна статья |
| POST | `/api/articles` | Создание, статус 201 |
| PUT | `/api/articles/<id>` | Замена заголовка и текста |
| PATCH | `/api/articles/<id>` | Изменение переданных полей |

Тело POST/PUT: `{"title": "Название статьи", "content": "Текст статьи"}`.
PATCH принимает одно или оба этих поля. Ответ содержит `id`, `title`, `content`, `author`, `created_at`.
Ошибки: 400 — некорректные данные, 401 — требуется вход, 403 — нет прав или CSRF-токена, 404 — статья не найдена, 405 — метод не поддерживается, 415 — неверный Content-Type.

Авторизация использует сессию Django. Для записи нужны cookie сессии, `Content-Type: application/json` и заголовок `X-CSRFToken`. Пример в консоли браузера после входа, на странице `/articles/create`:

```javascript
const response = await fetch('/api/articles', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRFToken': document.querySelector('[name=csrfmiddlewaretoken]').value,
  },
  body: JSON.stringify({title: 'Первая статья', content: 'Текст публикации'}),
});
console.log(await response.json());
```

## Проверки

```powershell
python manage.py check
python manage.py test --settings=req_proj.test_settings
```

Тесты используют отдельную SQLite-базу в памяти и не изменяют рабочую PostgreSQL-базу.
