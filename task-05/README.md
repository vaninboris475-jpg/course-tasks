# Задание 5. Работа с долгоиграющими процессами

Подключаемся к Ubuntu по SSH. Запускаем [скрипт](alive.sh) в панели `tmux`. Скрипт раз в секунду пишет `I am still alive`.

```bash
tmux new-session -s task05 /usr/bin/bash ./alive.sh
```

Для проверки в записи выводим PID перед запуском. Затем запускаем скрипт через `exec`, чтобы сохранить этот PID:

```bash
tmux new-session -s task05 /usr/bin/bash -c 'printf "PID before disconnect: %s\n" "$$"; exec /usr/bin/bash ./alive.sh'
```

Разрываем SSH-соединение через `~.` в начале строки. Подключаемся повторно и проверяем процесс:

```bash
pid=$(tmux display-message -p -t task05:0.0 '#{pane_pid}')
ps -p "$pid" -o pid,ppid,tty,stat,etimes,lstart,args
```

При закрытии управляющего терминала связанный с ним процесс может получить `SIGHUP`. По умолчанию этот сигнал завершает процесс. В нашем случае SSH держит клиент `tmux`, а скрипт работает в отдельном псевдотерминале, которым управляет сервер `tmux`. При разрыве SSH клиент отключается, но сервер сохраняет панель. Скрипту в панели `SIGHUP` от закрытия SSH-терминала не приходит.

В записи до разрыва видим PID `1695`. После повторного входа получаем тот же PID:

```text
    PID    PPID TT       STAT ELAPSED                  STARTED COMMAND
   1695    1694 pts/6    Ss+       30 Sun Dec 13 02:53:17 2026 /usr/bin/bash ./alive.sh
```

Снова подключаемся к панели через `tmux attach-session -t task05` и видим новые строки `I am still alive`.

Скачиваем [task05.cast](task05.cast) и открываем через `asciinema play task05.cast`.
