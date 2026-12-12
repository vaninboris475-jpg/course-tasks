# Задание 7

Фронтенд и бэкенд из веток `front_code` и `my_backend` [заготовки](https://github.com/phys-dev/kitty-startup-task).

```powershell
docker compose build
docker compose up -d
docker compose ps
curl.exe http://localhost/
docker compose exec -T frontend-app node -e "fetch('http://backend:3000/cat_get').then(async r => { if (!r.ok) throw Error(r.status); console.log(new URL(await r.text()).href) })"
curl.exe --max-time 3 http://localhost:3000/cat_get
```

Сайт открывается на http://localhost. В `ps` наружу проброшен только порт 80. Последний `curl` должен вернуть ошибку подключения.

Остановить: `docker compose down`
