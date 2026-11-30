from __future__ import annotations

from collections.abc import Callable
from typing import Any

from copobot import ast
from copobot.builtins import BuiltinFunction, make_builtins
from copobot.environment import Environment
from copobot.errors import RuntimeErrorCopo


class CopoFunction:
    def __init__(self, declaration: ast.FunctionDecl, closure: Environment):
        self.declaration = declaration
        self.closure = closure

    @property
    def name(self) -> str:
        return self.declaration.name


class _Return(Exception):
    def __init__(self, value: Any):
        self.value = value


class _Break(Exception):
    pass


class _Continue(Exception):
    pass


class Interpreter:
    def __init__(
        self,
        output: Callable[[str], None] = print,
        reader: Callable[[str], str] | None = None,
    ):
        self.globals = Environment()
        for name, fn in make_builtins(output, reader or (lambda _p: input())).items():
            self.globals.define(name, fn)

    def interpret(self, program: ast.Program) -> None:
        for statement in program.statements:
            self._execute(statement, self.globals)

    # statements
    def _execute(self, node: ast.Node, env: Environment) -> None:
        method = getattr(self, f"_exec_{type(node).__name__}", None)
        if method is None:
            raise RuntimeErrorCopo(
                f"instrucao desconhecida: {type(node).__name__}", node.line, node.column
            )
        method(node, env)

    def _exec_VarDecl(self, node: ast.VarDecl, env: Environment) -> None:
        env.define(node.name, self._evaluate(node.value, env))

    def _exec_Assign(self, node: ast.Assign, env: Environment) -> None:
        env.assign(node.name, self._evaluate(node.value, env), node.line, node.column)

    def _exec_ExprStmt(self, node: ast.ExprStmt, env: Environment) -> None:
        self._evaluate(node.expression, env)

    def _exec_Block(self, node: ast.Block, env: Environment) -> None:
        inner = Environment(env)
        for statement in node.statements:
            self._execute(statement, inner)

    def _exec_If(self, node: ast.If, env: Environment) -> None:
        if self._truthy(self._evaluate(node.condition, env)):
            self._exec_Block(node.then_branch, env)
        elif node.else_branch is not None:
            self._execute(node.else_branch, env)

    def _exec_While(self, node: ast.While, env: Environment) -> None:
        while self._truthy(self._evaluate(node.condition, env)):
            try:
                self._exec_Block(node.body, env)
            except _Break:
                break
            except _Continue:
                continue

    def _exec_ForEach(self, node: ast.ForEach, env: Environment) -> None:
        iterable = self._evaluate(node.iterable, env)
        if not isinstance(iterable, (list, str)):
            raise RuntimeErrorCopo(
                "o laco 'para' espera uma lista ou um texto", node.line, node.column
            )
        for item in iterable:
            inner = Environment(env)
            inner.define(node.variable, item)
            try:
                for statement in node.body.statements:
                    self._execute(statement, inner)
            except _Break:
                break
            except _Continue:
                continue

    def _exec_FunctionDecl(self, node: ast.FunctionDecl, env: Environment) -> None:
        env.define(node.name, CopoFunction(node, env))

    def _exec_Return(self, node: ast.Return, env: Environment) -> None:
        value = self._evaluate(node.value, env) if node.value is not None else None
        raise _Return(value)

    def _exec_Break(self, node: ast.Break, env: Environment) -> None:
        raise _Break()

    def _exec_Continue(self, node: ast.Continue, env: Environment) -> None:
        raise _Continue()

    # expressions
    def _evaluate(self, node: ast.Node, env: Environment) -> Any:
        method = getattr(self, f"_eval_{type(node).__name__}", None)
        if method is None:
            raise RuntimeErrorCopo(
                f"expressao desconhecida: {type(node).__name__}", node.line, node.column
            )
        return method(node, env)

    def _eval_NumberLiteral(self, node: ast.NumberLiteral, env: Environment) -> float:
        return node.value

    def _eval_StringLiteral(self, node: ast.StringLiteral, env: Environment) -> str:
        return node.value

    def _eval_BoolLiteral(self, node: ast.BoolLiteral, env: Environment) -> bool:
        return node.value

    def _eval_NullLiteral(self, node: ast.NullLiteral, env: Environment) -> None:
        return None

    def _eval_ListLiteral(self, node: ast.ListLiteral, env: Environment) -> list[Any]:
        return [self._evaluate(element, env) for element in node.elements]

    def _eval_Identifier(self, node: ast.Identifier, env: Environment) -> Any:
        return env.get(node.name, node.line, node.column)

    def _eval_Unary(self, node: ast.Unary, env: Environment) -> Any:
        operand = self._evaluate(node.operand, env)
        if node.operator == "nao":
            return not self._truthy(operand)
        if node.operator == "-":
            if not isinstance(operand, float):
                raise RuntimeErrorCopo("o operador '-' espera um numero", node.line, node.column)
            return -operand
        raise RuntimeErrorCopo(
            f"operador unario desconhecido: {node.operator}", node.line, node.column
        )

    def _eval_Logical(self, node: ast.Logical, env: Environment) -> Any:
        left = self._evaluate(node.left, env)
        if node.operator == "ou":
            return left if self._truthy(left) else self._evaluate(node.right, env)
        return self._evaluate(node.right, env) if self._truthy(left) else left

    def _eval_Binary(self, node: ast.Binary, env: Environment) -> Any:
        left = self._evaluate(node.left, env)
        right = self._evaluate(node.right, env)
        op = node.operator
        if op == "==":
            return left == right
        if op == "!=":
            return left != right
        if op == "+":
            if isinstance(left, str) and isinstance(right, str):
                return left + right
            if isinstance(left, list) and isinstance(right, list):
                return left + right
            if isinstance(left, str) or isinstance(right, str):
                raise RuntimeErrorCopo(
                    "o operador '+' so junta texto com texto; use a funcao 'texto' para converter",
                    node.line,
                    node.column,
                )
            return self._arith(op, left, right, node)
        if op in ("-", "*", "/", "%", "<", "<=", ">", ">="):
            return self._arith(op, left, right, node)
        raise RuntimeErrorCopo(f"operador desconhecido: {op}", node.line, node.column)

    def _arith(self, op: str, left: Any, right: Any, node: ast.Node) -> Any:
        if not isinstance(left, float) or not isinstance(right, float):
            raise RuntimeErrorCopo(f"o operador '{op}' espera numeros", node.line, node.column)
        if op == "+":
            return left + right
        if op == "-":
            return left - right
        if op == "*":
            return left * right
        if op == "/":
            if right == 0:
                raise RuntimeErrorCopo("divisao por zero", node.line, node.column)
            return left / right
        if op == "%":
            if right == 0:
                raise RuntimeErrorCopo("resto de divisao por zero", node.line, node.column)
            return left % right
        if op == "<":
            return left < right
        if op == "<=":
            return left <= right
        if op == ">":
            return left > right
        if op == ">=":
            return left >= right
        raise RuntimeErrorCopo(f"operador desconhecido: {op}", node.line, node.column)

    def _eval_Index(self, node: ast.Index, env: Environment) -> Any:
        target = self._evaluate(node.target, env)
        index = self._evaluate(node.index, env)
        if not isinstance(target, (list, str)):
            raise RuntimeErrorCopo("so da para indexar listas e textos", node.line, node.column)
        if not isinstance(index, float) or not index.is_integer():
            raise RuntimeErrorCopo("o indice precisa ser um numero inteiro", node.line, node.column)
        position = int(index)
        if position < 0 or position >= len(target):
            raise RuntimeErrorCopo(f"indice fora do intervalo: {position}", node.line, node.column)
        return target[position]

    def _eval_Call(self, node: ast.Call, env: Environment) -> Any:
        callee = self._evaluate(node.callee, env)
        args = [self._evaluate(arg, env) for arg in node.arguments]
        if isinstance(callee, BuiltinFunction):
            return callee(args, node.line, node.column)
        if isinstance(callee, CopoFunction):
            return self._call_function(callee, args, node)
        raise RuntimeErrorCopo("isso nao e uma funcao que da para chamar", node.line, node.column)

    def _call_function(self, function: CopoFunction, args: list[Any], node: ast.Node) -> Any:
        params = function.declaration.params
        if len(args) != len(params):
            raise RuntimeErrorCopo(
                f"a funcao {function.name} espera {len(params)} argumento(s), recebeu {len(args)}",
                node.line,
                node.column,
            )
        call_env = Environment(function.closure)
        for name, value in zip(params, args, strict=True):
            call_env.define(name, value)
        try:
            for statement in function.declaration.body.statements:
                self._execute(statement, call_env)
        except _Return as ret:
            return ret.value
        return None

    @staticmethod
    def _truthy(value: Any) -> bool:
        if value is None or value is False:
            return False
        if value is True:
            return True
        if isinstance(value, float):
            return value != 0
        if isinstance(value, (str, list)):
            return len(value) > 0
        return True
