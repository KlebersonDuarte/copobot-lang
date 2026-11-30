import pytest

from copobot import ast
from copobot.errors import ParseError
from copobot.lexer import Lexer
from copobot.parser import Parser


def parse(source: str) -> ast.Program:
    return Parser(Lexer(source).tokenize(), source).parse()


def test_precedence_multiplication_before_addition():
    program = parse("2 + 3 * 4")
    expr = program.statements[0].expression
    assert isinstance(expr, ast.Binary)
    assert expr.operator == "+"
    assert isinstance(expr.right, ast.Binary)
    assert expr.right.operator == "*"


def test_parentheses_override_precedence():
    program = parse("(2 + 3) * 4")
    expr = program.statements[0].expression
    assert expr.operator == "*"
    assert isinstance(expr.left, ast.Binary)
    assert expr.left.operator == "+"


def test_unary_minus():
    program = parse("-5")
    expr = program.statements[0].expression
    assert isinstance(expr, ast.Unary)
    assert expr.operator == "-"


def test_logical_lower_than_comparison():
    program = parse("a < b e c > d")
    expr = program.statements[0].expression
    assert isinstance(expr, ast.Logical)
    assert expr.operator == "e"
    assert isinstance(expr.left, ast.Binary)


def test_var_declaration():
    program = parse("variavel x = 1")
    assert isinstance(program.statements[0], ast.VarDecl)
    assert program.statements[0].name == "x"


def test_assignment_vs_equality():
    assign = parse("x = 1").statements[0]
    assert isinstance(assign, ast.Assign)
    equality = parse("x == 1").statements[0].expression
    assert isinstance(equality, ast.Binary)
    assert equality.operator == "=="


def test_if_else_chain():
    program = parse("se a { } senao se b { } senao { }")
    node = program.statements[0]
    assert isinstance(node, ast.If)
    assert isinstance(node.else_branch, ast.If)


def test_function_declaration():
    program = parse("funcao soma(a, b) { retorne a + b }")
    fn = program.statements[0]
    assert isinstance(fn, ast.FunctionDecl)
    assert fn.params == ["a", "b"]


def test_call_and_index_chain():
    program = parse("f(1)[0]")
    expr = program.statements[0].expression
    assert isinstance(expr, ast.Index)
    assert isinstance(expr.target, ast.Call)


def test_missing_paren_raises():
    with pytest.raises(ParseError):
        parse("mostrar(1")


def test_unclosed_block_raises():
    with pytest.raises(ParseError):
        parse("se verdadeiro {")
