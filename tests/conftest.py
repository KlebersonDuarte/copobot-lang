from __future__ import annotations

import pytest

from copobot.interpreter import Interpreter
from copobot.lexer import Lexer
from copobot.parser import Parser


@pytest.fixture
def run():
    def _run(source: str) -> list[str]:
        out: list[str] = []
        tokens = Lexer(source).tokenize()
        program = Parser(tokens, source).parse()
        Interpreter(output=out.append).interpret(program)
        return out

    return _run
