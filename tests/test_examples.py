from pathlib import Path

import pytest

from copobot.interpreter import Interpreter
from copobot.lexer import Lexer
from copobot.parser import Parser

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"

EXPECTED = {
    "hello.cb": ["Ola, Kleberson!"],
    "closures.cb": ["11", "12", "13"],
    "fizzbuzz.cb": [
        "1",
        "2",
        "Fizz",
        "4",
        "Buzz",
        "Fizz",
        "7",
        "8",
        "Fizz",
        "Buzz",
        "11",
        "Fizz",
        "13",
        "14",
        "FizzBuzz",
    ],
}


def run_file(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    out: list[str] = []
    tokens = Lexer(source, path.name).tokenize()
    program = Parser(tokens, source, path.name).parse()
    Interpreter(output=out.append).interpret(program)
    return out


@pytest.mark.parametrize(
    "name", ["hello.cb", "closures.cb", "fizzbuzz.cb", "fibonacci.cb", "lists.cb"]
)
def test_example_runs(name):
    out = run_file(EXAMPLES / name)
    assert out  # produced output without raising


@pytest.mark.parametrize("name,expected", EXPECTED.items())
def test_example_output(name, expected):
    assert run_file(EXAMPLES / name) == expected


def test_fibonacci_last_line():
    assert run_file(EXAMPLES / "fibonacci.cb")[-1] == "fib(9) = 34"
