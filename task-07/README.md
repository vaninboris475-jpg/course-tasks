Фронтенд и бэкенд 
```powershell
docker compose build
docker compose up -d
docker compose ps
curl.exe http://localhost/
docker compose exec -T frontend-app node -e "fetch('http://backend:3000/cat_get').then(async r => { if (!r.ok) throw Error(r.status); console.log(new URL(await r.text()).href) })"
curl.exe --max-time 3 http://localhost:3000/cat_get
```
 Последний `curl` должен вернуть ошибку подключения.
Остановка: `docker compose down`
