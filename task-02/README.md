# Задача 2

Генератор текста по цепям Маркова.

```powershell
python generate.py examples/kapitanskaya_dochka.txt 60 --chain 2
python generate.py examples/na_dne.txt 60 --chain 3
python -m unittest
```

 Если у последнего слова нет продолжения, генератор начинает новый фрагмент.
