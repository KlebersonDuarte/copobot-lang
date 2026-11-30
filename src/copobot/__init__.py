from copobot.interpreter import Interpreter
from copobot.lexer import Lexer
from copobot.parser import Parser

__version__ = "0.1.0"
__all__ = ["Lexer", "Parser", "Interpreter", "run_source"]


def run_source(source: str, filename: str = "<string>") -> None:
    tokens = Lexer(source, filename).tokenize()
    program = Parser(tokens, source, filename).parse()
    Interpreter().interpret(program)
