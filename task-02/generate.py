import argparse
import random
import re
from pathlib import Path


def read_words(path):
    """
    >>> from tempfile import TemporaryDirectory
    >>> with TemporaryDirectory() as d:
    ...     p = Path(d) / "words.txt"
    ...     _ = p.write_text("Кот, и кот!", encoding="utf-8-sig")
    ...     read_words(p)
    ['Кот,', 'и', 'кот!']
    """
    text = Path(path).read_text(encoding="utf-8-sig")
    start = re.search(r"^\*{3} START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*$", text, re.M)
    if start:
        text = text[start.end():]
        end = re.search(r"^\*{3} END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*$", text, re.M)
        if end:
            text = text[:end.start()]
    return re.findall(r"[^\W\d_]+(?:[’'-][^\W\d_]+)*(?:[.,!?;:]+)?", text)


def make_chains(words, chain_size):
    """
    >>> make_chains("А Б А В".split(), 2)
    {('А',): ['Б', 'В'], ('Б',): ['А']}
    """
    if chain_size < 2:
        raise ValueError("Длина цепочки должна быть не меньше двух.")
    chains = {}
    context_size = chain_size - 1
    for i in range(len(words) - context_size):
        key = tuple(words[i:i + context_size])
        chains.setdefault(key, []).append(words[i + context_size])
    return chains


def generate(words, length, chain_size=2, seed=None):
    """
    >>> generate(["Кот", "спит"], 5, seed=7)
    'Кот спит Кот спит Кот'
    >>> generate(["Кот"], 2)
    Traceback (most recent call last):
    ...
    ValueError: В исходном тексте слишком мало слов.
    """
    if length <= 0:
        raise ValueError("Длина должна быть больше нуля.")
    if chain_size < 2:
        raise ValueError("Длина цепочки должна быть не меньше двух.")
    if len(words) < chain_size:
        raise ValueError("В исходном тексте слишком мало слов.")

    chains = make_chains(words, chain_size)
    starts = [key for key in chains if key[0][0].isupper()]
    if not starts:
        raise ValueError("Нет начала цепочки со слова с заглавной буквы.")

    rng = random.Random(seed)
    result = list(rng.choice(starts))
    context_size = chain_size - 1
    while len(result) < length:
        key = tuple(result[-context_size:])
        following = chains.get(key)
        if following:
            result.append(rng.choice(following))
        else:
            result.extend(rng.choice(starts))
    return " ".join(result[:length])


def main():
    parser = argparse.ArgumentParser(description="Генерация текста по цепям Маркова")
    parser.add_argument("file", help="исходный текст в UTF-8")
    parser.add_argument("length", type=int, help="сколько слов сгенерировать")
    parser.add_argument("--chain", type=int, default=2,
                        help="размер цепочки слов (не меньше 2)")
    parser.add_argument("--seed", type=int)
    args = parser.parse_args()
    try:
        words = read_words(args.file)
        print(generate(words, args.length, args.chain, args.seed))
    except (OSError, ValueError) as error:
        parser.exit(2, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
