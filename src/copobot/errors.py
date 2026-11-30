class CopoError(Exception):
    """Base error with a source location and a friendly Portuguese message."""

    kind = "Erro"

    def __init__(self, message: str, line: int, column: int, filename: str = "<string>"):
        super().__init__(message)
        self.message = message
        self.line = line
        self.column = column
        self.filename = filename

    def render(self, source: str | None = None) -> str:
        location = f"{self.filename}, linha {self.line}, coluna {self.column}"
        header = f"{self.kind} em {location}:\n  {self.message}"
        if source is None:
            return header
        lines = source.splitlines()
        if 1 <= self.line <= len(lines):
            offending = lines[self.line - 1]
            caret = " " * (self.column - 1) + "^"
            return f"{header}\n\n  {offending}\n  {caret}"
        return header


class LexError(CopoError):
    kind = "Erro de leitura"


class ParseError(CopoError):
    kind = "Erro de sintaxe"


class RuntimeErrorCopo(CopoError):
    kind = "Erro de execucao"
