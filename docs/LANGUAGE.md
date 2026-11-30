# CopoBot Language Reference

CopoBot is a small dynamically typed language. Keywords are in Portuguese; everything is
case-sensitive. Statements are separated by line breaks.

## Types

| Type | Examples |
|------|----------|
| number | `10`, `3.14`, `-7` (all 64-bit floats) |
| text | `"ola"`, `"linha\nnova"` |
| boolean | `verdadeiro`, `falso` |
| null | `nulo` |
| list | `[1, 2, 3]`, `[]` |

## Operators

Precedence, from lowest to highest:

1. `ou`
2. `e`
3. `==`, `!=`
4. `<`, `<=`, `>`, `>=`
5. `+`, `-`
6. `*`, `/`, `%`
7. unary `nao`, unary `-`
8. call `f(...)`, index `lista[i]`

`+` adds numbers, concatenates two texts, or joins two lists. Mixing text and number raises
an error; convert first with `texto(...)` or `numero(...)`. `e` and `ou` short-circuit.

## Statements

```
variavel nome = valor          # declaration
nome = valor                   # assignment (variable must exist)

se condicao { ... }
senao se condicao { ... }
senao { ... }

enquanto condicao { ... }
para item em lista { ... }
pare                           # break
continue                       # continue

funcao nome(a, b) { ... retorne valor }
retorne valor
```

Comments start with `#` and run to the end of the line.

## Builtins

| Function | Description |
|----------|-------------|
| `mostrar(...)` | prints its arguments separated by spaces |
| `tamanho(x)` | length of a text or list |
| `texto(x)` | converts a value to text |
| `numero(x)` | converts a value to a number |
| `intervalo(fim)` / `intervalo(inicio, fim[, passo])` | list of numbers |
| `adicionar(lista, valor)` | appends to a list, returns the list |
| `ler(prompt)` | reads a line from standard input |

## Grammar (EBNF)

```ebnf
program     = { statement } ;
statement   = var_decl | assignment | if | while | for | func_decl
            | return | "pare" | "continue" | expr_stmt ;
var_decl    = "variavel" IDENT "=" expression NEWLINE ;
assignment  = IDENT "=" expression NEWLINE ;
if          = "se" expression block [ "senao" ( if | block ) ] ;
while       = "enquanto" expression block ;
for         = "para" IDENT "em" expression block ;
func_decl   = "funcao" IDENT "(" [ params ] ")" block ;
params      = IDENT { "," IDENT } ;
return      = "retorne" [ expression ] NEWLINE ;
block       = "{" { statement } "}" ;

expression  = logic_or ;
logic_or    = logic_and { "ou" logic_and } ;
logic_and   = equality { "e" equality } ;
equality    = comparison { ( "==" | "!=" ) comparison } ;
comparison  = term { ( "<" | "<=" | ">" | ">=" ) term } ;
term        = factor { ( "+" | "-" ) factor } ;
factor      = unary { ( "*" | "/" | "%" ) unary } ;
unary       = ( "nao" | "-" ) unary | postfix ;
postfix     = primary { call | index } ;
call        = "(" [ arguments ] ")" ;
index       = "[" expression "]" ;
primary     = NUMBER | STRING | IDENT | "verdadeiro" | "falso" | "nulo"
            | "(" expression ")" | list ;
list        = "[" [ expression { "," expression } ] "]" ;
```
