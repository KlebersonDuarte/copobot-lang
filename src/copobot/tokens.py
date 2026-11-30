from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    NUMBER = auto()
    STRING = auto()
    IDENTIFIER = auto()
    KEYWORD = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    ASSIGN = auto()
    EQ = auto()
    NEQ = auto()
    LT = auto()
    LTE = auto()
    GT = auto()
    GTE = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COMMA = auto()
    NEWLINE = auto()
    EOF = auto()


KEYWORDS = {
    "variavel",
    "verdadeiro",
    "falso",
    "nulo",
    "se",
    "senao",
    "enquanto",
    "para",
    "em",
    "funcao",
    "retorne",
    "pare",
    "continue",
    "e",
    "ou",
    "nao",
}


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    line: int
    column: int
