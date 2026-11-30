import pytest

from copobot.errors import LexError
from copobot.lexer import Lexer
from copobot.tokens import TokenType


def types(source: str) -> list[TokenType]:
    return [t.type for t in Lexer(source).tokenize() if t.type != TokenType.NEWLINE]


def test_numbers_and_operators():
    assert types("10 + 5") == [TokenType.NUMBER, TokenType.PLUS, TokenType.NUMBER, TokenType.EOF]


def test_float_literal():
    tokens = Lexer("3.14").tokenize()
    assert tokens[0].value == "3.14"


def test_keywords_vs_identifiers():
    tokens = [t for t in Lexer("variavel x").tokenize() if t.type != TokenType.NEWLINE]
    assert tokens[0].type == TokenType.KEYWORD
    assert tokens[1].type == TokenType.IDENTIFIER


def test_string_with_escapes():
    tokens = Lexer(r'"linha\nnova"').tokenize()
    assert tokens[0].type == TokenType.STRING
    assert tokens[0].value == "linha\nnova"


def test_two_char_operators():
    assert types("a == b != c <= d >= f") == [
        TokenType.IDENTIFIER,
        TokenType.EQ,
        TokenType.IDENTIFIER,
        TokenType.NEQ,
        TokenType.IDENTIFIER,
        TokenType.LTE,
        TokenType.IDENTIFIER,
        TokenType.GTE,
        TokenType.IDENTIFIER,
        TokenType.EOF,
    ]


def test_comments_are_ignored():
    assert types("1 # isto some\n2") == [TokenType.NUMBER, TokenType.NUMBER, TokenType.EOF]


def test_line_and_column_tracking():
    token = Lexer("\n  x").tokenize()[1]
    assert token.line == 2
    assert token.column == 3


def test_unterminated_string_raises():
    with pytest.raises(LexError):
        Lexer('"sem fim').tokenize()


def test_invalid_escape_raises():
    with pytest.raises(LexError):
        Lexer(r'"\q"').tokenize()


def test_unexpected_character_raises():
    with pytest.raises(LexError) as info:
        Lexer("@").tokenize()
    assert info.value.line == 1
