# Задача 2

Генератор текста по цепям Маркова. Нужен Python 3, библиотеки не нужны.

```powershell
python generate.py corpus/kapitanskaya_dochka.txt 60 --chain 2 --seed 17
python generate.py corpus/kapitanskaya_dochka.txt 60 --chain 3 --seed 17
python generate.py corpus/na_dne.txt 60 --chain 2 --seed 17
python generate.py corpus/na_dne.txt 60 --chain 3 --seed 17
python -m unittest
```

В `corpus/` — полные тексты двух книг, в `examples/` — результаты для цепочек 2 и 3. Цепочка 2 учитывает предыдущее слово, цепочка 3 — два предыдущих. Если продолжения нет, программа начинает новый фрагмент.

Источники: [«Капитанская дочка»](https://lib.ru/LITRA/PUSHKIN/kapitan.txt), [«На дне»](https://avidreaders.ru/book/na-dne.html).
