# Kitty

Запуск из этой папки: `docker compose up --build`. Откройте http://localhost/.

Браузер обращается к nginx на порту 80. Он передаёт запрос Node.js через frontend.sock. Node запрашивает /cat_get у backend:3000. Второй nginx передаёт запрос Gunicorn с Flask через backend.sock. Python получает ссылку на кота, а Node подставляет её в HTML. У каждой пары свой общий том для файла сокета. Наружу открыт только порт 80.
