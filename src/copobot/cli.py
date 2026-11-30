from __future__ import annotations

from pathlib import Path

import typer
from rich.console import Console
from rich.syntax import Syntax

from copobot.errors import CopoError
from copobot.interpreter import Interpreter
from copobot.lexer import Lexer
from copobot.parser import Parser

app = typer.Typer(
    add_completion=False, help="CopoBot: uma linguagem interpretada com palavras em portugues."
)
console = Console()
error_console = Console(stderr=True)


def _read_source(file: Path) -> str:
    try:
        return file.read_text(encoding="utf-8")
    except OSError as exc:
        error_console.print(f"[red]Nao consegui abrir o arquivo:[/red] {exc}")
        raise typer.Exit(code=1) from exc


@app.command()
def run(file: Path = typer.Argument(..., help="Arquivo .cb a executar")) -> None:
    """Executa um programa CopoBot."""
    source = _read_source(file)
    try:
        tokens = Lexer(source, file.name).tokenize()
        program = Parser(tokens, source, file.name).parse()
        Interpreter(output=console.print).interpret(program)
    except CopoError as error:
        error_console.print(f"[red]{error.render(source)}[/red]")
        raise typer.Exit(code=1) from error


@app.command()
def tokens(file: Path = typer.Argument(..., help="Arquivo .cb a analisar")) -> None:
    """Mostra a lista de tokens (analise lexica)."""
    source = _read_source(file)
    try:
        for token in Lexer(source, file.name).tokenize():
            console.print(
                f"[cyan]{token.type.name:<12}[/cyan] {token.value!r} (linha {token.line})"
            )
    except CopoError as error:
        error_console.print(f"[red]{error.render(source)}[/red]")
        raise typer.Exit(code=1) from error


@app.command()
def ast(file: Path = typer.Argument(..., help="Arquivo .cb a analisar")) -> None:
    """Mostra a arvore sintatica (AST) do programa."""
    source = _read_source(file)
    try:
        tokens_list = Lexer(source, file.name).tokenize()
        program = Parser(tokens_list, source, file.name).parse()
        from pprint import pformat

        console.print(Syntax(pformat(program), "python", theme="ansi_dark"))
    except CopoError as error:
        error_console.print(f"[red]{error.render(source)}[/red]")
        raise typer.Exit(code=1) from error


@app.command()
def repl() -> None:
    """Abre o modo interativo (REPL)."""
    interpreter = Interpreter(output=console.print)
    console.print("[bold green]CopoBot REPL[/bold green] - digite 'sair' para encerrar.")
    while True:
        try:
            line = console.input("[cyan]copo>[/cyan] ")
        except (EOFError, KeyboardInterrupt):
            console.print()
            break
        if line.strip() == "sair":
            break
        if not line.strip():
            continue
        try:
            tokens_list = Lexer(line, "<repl>").tokenize()
            program = Parser(tokens_list, line, "<repl>").parse()
            interpreter.interpret(program)
        except CopoError as error:
            error_console.print(f"[red]{error.render(line)}[/red]")


if __name__ == "__main__":
    app()
