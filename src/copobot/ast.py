from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Node:
    line: int = field(default=0, kw_only=True)
    column: int = field(default=0, kw_only=True)


# Expressions
@dataclass
class NumberLiteral(Node):
    value: float


@dataclass
class StringLiteral(Node):
    value: str


@dataclass
class BoolLiteral(Node):
    value: bool


@dataclass
class NullLiteral(Node):
    pass


@dataclass
class ListLiteral(Node):
    elements: list[Node]


@dataclass
class Identifier(Node):
    name: str


@dataclass
class Unary(Node):
    operator: str
    operand: Node


@dataclass
class Binary(Node):
    operator: str
    left: Node
    right: Node


@dataclass
class Logical(Node):
    operator: str
    left: Node
    right: Node


@dataclass
class Index(Node):
    target: Node
    index: Node


@dataclass
class Call(Node):
    callee: Node
    arguments: list[Node]


# Statements
@dataclass
class VarDecl(Node):
    name: str
    value: Node


@dataclass
class Assign(Node):
    name: str
    value: Node


@dataclass
class ExprStmt(Node):
    expression: Node


@dataclass
class Block(Node):
    statements: list[Node]


@dataclass
class If(Node):
    condition: Node
    then_branch: Block
    else_branch: Node | None


@dataclass
class While(Node):
    condition: Node
    body: Block


@dataclass
class ForEach(Node):
    variable: str
    iterable: Node
    body: Block


@dataclass
class FunctionDecl(Node):
    name: str
    params: list[str]
    body: Block


@dataclass
class Return(Node):
    value: Node | None


@dataclass
class Break(Node):
    pass


@dataclass
class Continue(Node):
    pass


@dataclass
class Program(Node):
    statements: list[Node]
