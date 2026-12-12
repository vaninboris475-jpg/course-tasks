# Задача 2

Генератор текста по цепям Маркова. Нужен Python 3, библиотеки не нужны.

```powershell
python generate.py kapitanskaya_dochka.txt 60 --chain 2
python generate.py na_dne.txt 60 --chain 3
python -m unittest
```

Тексты для примеров: [«Капитанская дочка»](https://ilibrary.ru/text/107/index.html) и [«На дне»](https://ilibrary.ru/text/505/index.html). Если у последнего слова нет продолжения, генератор начинает новый фрагмент.
