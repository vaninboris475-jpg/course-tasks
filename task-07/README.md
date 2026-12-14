# Kitty

Запускаем из этой папки командой `docker compose up -d --build` и открываем http://localhost/. Получаем страницу с фотографией кота.

```mermaid
sequenceDiagram
    actor U as Браузер
    participant F as nginx фронтенда · 80
    participant N as Node.js
    participant B as nginx бэкенда · 3000
    participant P as Gunicorn / Flask
    U->>F: GET /
    F->>N: 1–2. Запрос через frontend.sock
    N->>B: 3. GET /cat_get по HTTP
    B->>P: 4–5. Запрос через backend.sock
    P-->>B: 5–6. URL кота через backend.sock
    B-->>N: 7. URL кота в HTTP-ответе
    N-->>F: 8. HTML с картинкой через frontend.sock
    F-->>U: 9. Страница
```

Каждая пара контейнеров использует отдельный том для своего Unix-сокета. Между парами запрос отправляет Node.js на `http://backend:3000/cat_get`. Python получает URL из TheCatAPI. После получения HTML браузер сам загружает изображение по этому URL.

Проверяем оба сокета, опубликованные порты и результат запроса.

```sh
docker compose exec -T nginx test -S /run/kitty/frontend.sock
docker compose exec -T backend test -S /run/kitty/backend.sock
docker compose ps
curl -fsS http://localhost/
docker compose down
```

В HTML ищем тег `img` со ссылкой на картинку. На хост публикуем только порт 80.
