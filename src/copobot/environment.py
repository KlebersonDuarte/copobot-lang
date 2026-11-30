from __future__ import annotations

from typing import Any

from copobot.errors import RuntimeErrorCopo


class Environment:
    def __init__(self, parent: Environment | None = None):
        self.values: dict[str, Any] = {}
        self.parent = parent

    def define(self, name: str, value: Any) -> None:
        self.values[name] = value

    def get(self, name: str, line: int, column: int) -> Any:
        env: Environment | None = self
        while env is not None:
            if name in env.values:
                return env.values[name]
            env = env.parent
        raise RuntimeErrorCopo(f"variavel nao definida: {name}", line, column)

    def assign(self, name: str, value: Any, line: int, column: int) -> None:
        env: Environment | None = self
        while env is not None:
            if name in env.values:
                env.values[name] = value
                return
            env = env.parent
        raise RuntimeErrorCopo(f"variavel nao definida: {name}", line, column)
