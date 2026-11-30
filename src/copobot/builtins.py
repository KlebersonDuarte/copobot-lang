from __future__ import annotations

from collections.abc import Callable
from typing import Any

from copobot.errors import RuntimeErrorCopo


def copo_repr(value: Any) -> str:
    if value is None:
        return "nulo"
    if value is True:
        return "verdadeiro"
    if value is False:
        return "falso"
    if isinstance(value, float):
        return str(int(value)) if value.is_integer() else str(value)
    if isinstance(value, list):
        return "[" + ", ".join(copo_repr(item) for item in value) + "]"
    return str(value)


class BuiltinFunction:
    def __init__(self, name: str, arity: int | None, func: Callable[..., Any]):
        self.name = name
        self.arity = arity
        self.func = func

    def __call__(self, args: list[Any], line: int, column: int) -> Any:
        if self.arity is not None and len(args) != self.arity:
            raise RuntimeErrorCopo(
                f"a funcao {self.name} espera {self.arity} argumento(s), recebeu {len(args)}",
                line,
                column,
            )
        return self.func(*args)


def _tamanho(value: Any) -> float:
    if isinstance(value, (str, list)):
        return float(len(value))
    raise RuntimeErrorCopo("tamanho espera um texto ou uma lista", 0, 0)


def _numero(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise RuntimeErrorCopo(f"nao consegui converter para numero: {value!r}", 0, 0) from exc


def _intervalo(*args: Any) -> list[float]:
    ints = [int(a) for a in args]
    if len(ints) == 1:
        return [float(i) for i in range(ints[0])]
    if len(ints) == 2:
        return [float(i) for i in range(ints[0], ints[1])]
    if len(ints) == 3:
        return [float(i) for i in range(ints[0], ints[1], ints[2])]
    raise RuntimeErrorCopo("intervalo espera de 1 a 3 argumentos", 0, 0)


def _adicionar(lst: Any, value: Any) -> Any:
    if not isinstance(lst, list):
        raise RuntimeErrorCopo("adicionar espera uma lista como primeiro argumento", 0, 0)
    lst.append(value)
    return lst


def make_builtins(
    output: Callable[[str], None], reader: Callable[[str], str]
) -> dict[str, BuiltinFunction]:
    def _mostrar(*args: Any) -> None:
        output(" ".join(copo_repr(a) for a in args))

    def _ler(prompt: Any = "") -> str:
        return reader(copo_repr(prompt))

    return {
        "mostrar": BuiltinFunction("mostrar", None, _mostrar),
        "tamanho": BuiltinFunction("tamanho", 1, _tamanho),
        "texto": BuiltinFunction("texto", 1, copo_repr),
        "numero": BuiltinFunction("numero", 1, _numero),
        "intervalo": BuiltinFunction("intervalo", None, _intervalo),
        "adicionar": BuiltinFunction("adicionar", 2, _adicionar),
        "ler": BuiltinFunction("ler", None, _ler),
    }
