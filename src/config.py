"""Трансляция конфигурации варианта 23 в TOML."""

import argparse
import json
from pathlib import Path

from lark import Lark, Transformer, UnexpectedInput, v_args
from lark.exceptions import VisitError

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr", maybe_placeholders=False)


@v_args(inline=True)
class Evaluator(Transformer):
    """Вычисляет выражения, запоминая объявления в порядке появления."""

    def __init__(self):
        super().__init__()
        self.constants = {}

    def number(self, token):
        return int(token)

    def array(self, *items):
        return list(items)

    def reference(self, name):
        if name not in self.constants:
            raise ValueError(f"неизвестная константа {name}")
        return self.constants[name]

    def declaration(self, name, value):
        if name in self.constants:
            raise ValueError(f"повторное объявление {name}")
        self.constants[str(name)] = value

    def add(self, left, right):
        return integer(left) + integer(right)

    def minimum(self, left, right):
        return min(integer(left), integer(right))

    def absolute(self, value):
        return abs(integer(value))


def integer(value):
    """Проверяет тип аргумента арифметической операции."""
    if not isinstance(value, int):
        raise ValueError("операция ожидает число")
    return value


def translate(source):
    """Возвращает TOML с вычисленными значениями объявлений."""
    evaluator = Evaluator()
    try:
        evaluator.transform(PARSER.parse(source))
    except UnexpectedInput as error:
        raise ValueError(
            f"строка {error.line}, столбец {error.column}: ошибка синтаксиса"
        ) from error
    except VisitError as error:
        raise ValueError(str(error.orig_exc)) from error
    return "".join(f"{key} = {json.dumps(value)}\n"
                   for key, value in evaluator.constants.items())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", required=True, type=Path)
    args = parser.parse_args()
    try:
        print(translate(args.input.read_text("utf-8-sig")), end="")
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")


if __name__ == "__main__":
    main()
