import pytest

from copobot.errors import RuntimeErrorCopo


def test_arithmetic(run):
    assert run("mostrar(2 + 3 * 4)") == ["14"]


def test_division_is_float(run):
    assert run("mostrar(7 / 2)") == ["3.5"]


def test_integer_float_formatting(run):
    assert run("mostrar(10 / 2)") == ["5"]


def test_string_concatenation(run):
    assert run('mostrar("a" + "b")') == ["ab"]


def test_variables_and_assignment(run):
    assert run("variavel x = 1\nx = x + 4\nmostrar(x)") == ["5"]


def test_booleans_and_logic(run):
    assert run("mostrar(verdadeiro e falso)") == ["falso"]
    assert run("mostrar(verdadeiro ou falso)") == ["verdadeiro"]
    assert run("mostrar(nao verdadeiro)") == ["falso"]


def test_if_else(run):
    source = 'se 3 > 2 { mostrar("maior") } senao { mostrar("menor") }'
    assert run(source) == ["maior"]


def test_while_loop(run):
    source = "variavel i = 0\nenquanto i < 3 {\n  mostrar(texto(i))\n  i = i + 1\n}"
    assert run(source) == ["0", "1", "2"]


def test_for_each_over_list(run):
    assert run("para x em [1, 2, 3] { mostrar(texto(x)) }") == ["1", "2", "3"]


def test_break_and_continue(run):
    source = (
        "para i em intervalo(5) {\n"
        "  se i == 1 { continue }\n"
        "  se i == 3 { pare }\n"
        "  mostrar(texto(i))\n"
        "}"
    )
    assert run(source) == ["0", "2"]


def test_function_and_recursion(run):
    source = (
        "funcao fib(n) { se n < 2 { retorne n } retorne fib(n-1) + fib(n-2) }\n"
        "mostrar(texto(fib(7)))"
    )
    assert run(source) == ["13"]


def test_closures_capture_environment(run):
    source = (
        "funcao contador(inicio) {\n"
        "  variavel atual = inicio\n"
        "  funcao proximo() {\n"
        "    atual = atual + 1\n"
        "    retorne atual\n"
        "  }\n"
        "  retorne proximo\n"
        "}\n"
        "variavel c = contador(10)\n"
        "mostrar(texto(c()))\n"
        "mostrar(texto(c()))"
    )
    assert run(source) == ["11", "12"]


def test_lexical_scope_isolation(run):
    source = "variavel x = 1\nse verdadeiro { variavel x = 2 }\nmostrar(texto(x))"
    assert run(source) == ["1"]


def test_list_builtins(run):
    source = (
        "variavel l = [1, 2]\nadicionar(l, 3)\nmostrar(texto(tamanho(l)))\nmostrar(texto(l[2]))"
    )
    assert run(source) == ["3", "3"]


def test_division_by_zero_raises(run):
    with pytest.raises(RuntimeErrorCopo):
        run("mostrar(1 / 0)")


def test_undefined_variable_raises(run):
    with pytest.raises(RuntimeErrorCopo) as info:
        run("mostrar(y)")
    assert "nao definida" in info.value.message


def test_index_out_of_range_raises(run):
    with pytest.raises(RuntimeErrorCopo):
        run("mostrar([1][5])")


def test_string_plus_number_raises(run):
    with pytest.raises(RuntimeErrorCopo):
        run('mostrar("a" + 1)')
