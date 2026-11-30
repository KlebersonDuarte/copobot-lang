from copobot.errors import LexError
from copobot.tokens import KEYWORDS, Token, TokenType

_SINGLE = {
    "+": TokenType.PLUS,
    "-": TokenType.MINUS,
    "*": TokenType.STAR,
    "/": TokenType.SLASH,
    "%": TokenType.PERCENT,
    "(": TokenType.LPAREN,
    ")": TokenType.RPAREN,
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ",": TokenType.COMMA,
}

_ESCAPES = {"n": "\n", "t": "\t", "\\": "\\", '"': '"', "r": "\r", "0": "\0"}


class Lexer:
    def __init__(self, source: str, filename: str = "<string>"):
        self.source = source
        self.filename = filename
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: list[Token] = []

    def tokenize(self) -> list[Token]:
        while not self._at_end():
            self._scan_token()
        self._add(TokenType.NEWLINE, "")
        self._add(TokenType.EOF, "")
        return self.tokens

    def _at_end(self) -> bool:
        return self.pos >= len(self.source)

    def _peek(self, offset: int = 0) -> str:
        index = self.pos + offset
        return self.source[index] if index < len(self.source) else ""

    def _advance(self) -> str:
        char = self.source[self.pos]
        self.pos += 1
        if char == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _add(
        self, type_: TokenType, value: str, line: int | None = None, column: int | None = None
    ):
        self.tokens.append(Token(type_, value, line or self.line, column or self.column))

    def _scan_token(self):
        char = self._peek()
        if char in " \t\r":
            self._advance()
        elif char == "\n":
            line, column = self.line, self.column
            self._advance()
            self._add(TokenType.NEWLINE, "\n", line, column)
        elif char == "#":
            while not self._at_end() and self._peek() != "\n":
                self._advance()
        elif char == '"':
            self._string()
        elif char.isdigit():
            self._number()
        elif char.isalpha() or char == "_":
            self._identifier()
        else:
            self._operator()

    def _string(self):
        line, column = self.line, self.column
        self._advance()
        chars: list[str] = []
        while not self._at_end() and self._peek() != '"':
            char = self._advance()
            if char == "\n":
                raise LexError(
                    "texto nao foi fechado antes do fim da linha", line, column, self.filename
                )
            if char == "\\":
                if self._at_end():
                    break
                esc = self._advance()
                if esc not in _ESCAPES:
                    raise LexError(
                        f"sequencia de escape invalida: \\{esc}",
                        self.line,
                        self.column,
                        self.filename,
                    )
                chars.append(_ESCAPES[esc])
            else:
                chars.append(char)
        if self._at_end():
            raise LexError("texto nao foi fechado", line, column, self.filename)
        self._advance()
        self._add(TokenType.STRING, "".join(chars), line, column)

    def _number(self):
        line, column = self.line, self.column
        start = self.pos
        while self._peek().isdigit():
            self._advance()
        if self._peek() == "." and self._peek(1).isdigit():
            self._advance()
            while self._peek().isdigit():
                self._advance()
        self._add(TokenType.NUMBER, self.source[start : self.pos], line, column)

    def _identifier(self):
        line, column = self.line, self.column
        start = self.pos
        while self._peek().isalnum() or self._peek() == "_":
            self._advance()
        text = self.source[start : self.pos]
        type_ = TokenType.KEYWORD if text in KEYWORDS else TokenType.IDENTIFIER
        self._add(type_, text, line, column)

    def _operator(self):
        line, column = self.line, self.column
        char = self._advance()
        two = char + self._peek()
        if two in ("==", "!=", "<=", ">="):
            self._advance()
            mapping = {
                "==": TokenType.EQ,
                "!=": TokenType.NEQ,
                "<=": TokenType.LTE,
                ">=": TokenType.GTE,
            }
            self._add(mapping[two], two, line, column)
            return
        if char == "=":
            self._add(TokenType.ASSIGN, "=", line, column)
        elif char == "<":
            self._add(TokenType.LT, "<", line, column)
        elif char == ">":
            self._add(TokenType.GT, ">", line, column)
        elif char in _SINGLE:
            self._add(_SINGLE[char], char, line, column)
        else:
            raise LexError(f"caractere inesperado: {char!r}", line, column, self.filename)
