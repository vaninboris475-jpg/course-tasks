# Задача 2

Генератор текста по цепям Маркова. Нужен Python 3, библиотеки не нужны.

```powershell
python generate.py corpus/kapitanskaya_dochka.txt 60 --chain 2 --seed 17
python generate.py corpus/kapitanskaya_dochka.txt 60 --chain 3 --seed 17
python generate.py corpus/na_dne.txt 60 --chain 2 --seed 17
python generate.py corpus/na_dne.txt 60 --chain 3 --seed 17
python -m unittest
```

 Если продолжения нет, программа начинает новый фрагмент.
