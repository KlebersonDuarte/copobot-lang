# CopoBot Language

[![CI](https://github.com/KlebersonDuarte/copobot-lang/actions/workflows/ci.yml/badge.svg)](https://github.com/KlebersonDuarte/copobot-lang/actions/workflows/ci.yml)

A small interpreted programming language with Portuguese keywords, written from scratch in Python. It has a hand-written lexer, a recursive-descent parser with precedence climbing, and a tree-walking interpreter — no parser generators or `eval`. The goal is to show how a language turns source text into running behaviour.

```
variavel nome = "Kleberson"
mostrar("Ola, " + nome + "!")

funcao fib(n) {
    se n < 2 { retorne n }
    retorne fib(n - 1) + fib(n - 2)
}

para i em intervalo(10) {
    mostrar(texto(fib(i)))
}
```

## Features

- Variables (`variavel`), numbers, strings with escapes, booleans (`verdadeiro`/`falso`) and `nulo`
- Lists with indexing and the builtins `tamanho`, `adicionar`, `intervalo`
- Arithmetic with correct precedence, unary minus, comparisons and the logical operators `e`, `ou`, `nao` (short-circuiting)
- Control flow: `se` / `senao se` / `senao`, `enquanto`, `para ... em ...`, `pare`, `continue`
- Functions with parameters, recursion, closures and lexical scope (`funcao`, `retorne`)
- Builtins: `mostrar`, `tamanho`, `texto`, `numero`, `intervalo`, `adicionar`, `ler`
- Friendly error messages in Portuguese with line, column and a caret under the offending code
- A CLI with `run`, an interactive `repl`, and `tokens` / `ast` for inspecting the pipeline

## How it works

```
source (.cb)
   │
   ▼  Lexer          characters -> tokens (with line/column)
   ▼  Parser         tokens -> AST (precedence climbing)
   ▼  Interpreter    walks the AST, evaluating against an Environment chain
   ▼
output / errors
```

Each stage has one job: the lexer never evaluates, the parser never prints, and the interpreter never rescans text. Scopes are `Environment` objects linked to a parent, which is what makes closures and lexical scoping work.

## Project structure

```
copobot-lang/
├── src/copobot/
│   ├── tokens.py        token types and the keyword set
│   ├── lexer.py         text -> tokens
│   ├── ast.py           AST node definitions (dataclasses)
│   ├── parser.py        tokens -> AST
│   ├── environment.py   variable scopes (chained)
│   ├── builtins.py      native functions and value formatting
│   ├── interpreter.py   tree-walking evaluator
│   └── cli.py           Typer CLI (run / repl / tokens / ast)
├── examples/            sample .cb programs
├── tests/               pytest suite (lexer, parser, interpreter, examples)
└── docs/LANGUAGE.md     grammar (EBNF) and reference
```

## Getting started

Requires Python 3.12 or newer.

```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
```

## Usage

```bash
copobot run examples/fizzbuzz.cb     # run a program
copobot repl                         # interactive session
copobot tokens examples/hello.cb     # show the token stream
copobot ast examples/hello.cb        # show the parsed AST
```

Example output of `copobot run examples/fibonacci.cb`:

```
fib(0) = 0
fib(1) = 1
fib(2) = 1
...
fib(9) = 34
```

## Running tests

```bash
pytest
ruff check .
ruff format --check .
```

## Limitations

- Numbers are all 64-bit floats (no separate integer type)
- No dictionaries/maps, no modules or imports, no exception handling in the language itself
- Lists are indexable but not slice-able, and strings are immutable
- The interpreter is a tree walker, so it is for learning, not for performance

## Roadmap

- Dictionaries and a `para cada chave em ...` form
- `const` / immutable bindings
- A standard library split into importable modules
- Better REPL (multi-line input, history)
