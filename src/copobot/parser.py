from copobot import ast
from copobot.errors import ParseError
from copobot.tokens import Token, TokenType

# Binary operators grouped by precedence, lowest first (logical handled separately).
_COMPARISON = {
    TokenType.EQ,
    TokenType.NEQ,
    TokenType.LT,
    TokenType.LTE,
    TokenType.GT,
    TokenType.GTE,
}
_TERM = {TokenType.PLUS, TokenType.MINUS}
_FACTOR = {TokenType.STAR, TokenType.SLASH, TokenType.PERCENT}


class Parser:
    def __init__(self, tokens: list[Token], source: str = "", filename: str = "<string>"):
        self.tokens = tokens
        self.source = source
        self.filename = filename
        self.pos = 0

    def parse(self) -> ast.Program:
        statements: list[ast.Node] = []
        self._skip_newlines()
        while not self._check(TokenType.EOF):
            statements.append(self._statement())
            self._skip_newlines()
        return ast.Program(statements)

    # token helpers
    def _peek(self, offset: int = 0) -> Token:
        return self.tokens[min(self.pos + offset, len(self.tokens) - 1)]

    def _advance(self) -> Token:
        token = self.tokens[self.pos]
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token

    def _check(self, type_: TokenType) -> bool:
        return self._peek().type == type_

    def _check_keyword(self, word: str) -> bool:
        token = self._peek()
        return token.type == TokenType.KEYWORD and token.value == word

    def _match(self, *types: TokenType) -> Token | None:
        if self._peek().type in types:
            return self._advance()
        return None

    def _match_keyword(self, word: str) -> Token | None:
        if self._check_keyword(word):
            return self._advance()
        return None

    def _expect(self, type_: TokenType, message: str) -> Token:
        if self._check(type_):
            return self._advance()
        token = self._peek()
        raise ParseError(message, token.line, token.column, self.filename)

    def _skip_newlines(self):
        while self._check(TokenType.NEWLINE):
            self._advance()

    def _end_statement(self):
        if self._check(TokenType.EOF) or self._check(TokenType.RBRACE):
            return
        self._expect(TokenType.NEWLINE, "esperava uma quebra de linha no fim da instrucao")

    # statements
    def _statement(self) -> ast.Node:
        if self._check_keyword("variavel"):
            return self._var_decl()
        if self._check_keyword("se"):
            return self._if_statement()
        if self._check_keyword("enquanto"):
            return self._while_statement()
        if self._check_keyword("para"):
            return self._for_statement()
        if self._check_keyword("funcao"):
            return self._function_decl()
        if self._check_keyword("retorne"):
            return self._return_statement()
        if self._check_keyword("pare"):
            token = self._advance()
            self._end_statement()
            return ast.Break(line=token.line, column=token.column)
        if self._check_keyword("continue"):
            token = self._advance()
            self._end_statement()
            return ast.Continue(line=token.line, column=token.column)
        return self._expression_or_assignment()

    def _var_decl(self) -> ast.VarDecl:
        keyword = self._advance()
        name = self._expect(TokenType.IDENTIFIER, "esperava o nome da variavel")
        self._expect(TokenType.ASSIGN, "esperava '=' na declaracao da variavel")
        value = self._expression()
        self._end_statement()
        return ast.VarDecl(name.value, value, line=keyword.line, column=keyword.column)

    def _expression_or_assignment(self) -> ast.Node:
        expr = self._expression()
        if isinstance(expr, ast.Identifier) and self._check(TokenType.ASSIGN):
            self._advance()
            value = self._expression()
            self._end_statement()
            return ast.Assign(expr.name, value, line=expr.line, column=expr.column)
        self._end_statement()
        return ast.ExprStmt(expr, line=expr.line, column=expr.column)

    def _block(self) -> ast.Block:
        brace = self._expect(TokenType.LBRACE, "esperava '{' para abrir o bloco")
        statements: list[ast.Node] = []
        self._skip_newlines()
        while not self._check(TokenType.RBRACE) and not self._check(TokenType.EOF):
            statements.append(self._statement())
            self._skip_newlines()
        self._expect(TokenType.RBRACE, "esperava '}' para fechar o bloco")
        return ast.Block(statements, line=brace.line, column=brace.column)

    def _if_statement(self) -> ast.If:
        keyword = self._advance()
        condition = self._expression()
        then_branch = self._block()
        else_branch: ast.Node | None = None
        if self._match_keyword("senao"):
            else_branch = self._if_statement() if self._check_keyword("se") else self._block()
        return ast.If(condition, then_branch, else_branch, line=keyword.line, column=keyword.column)

    def _while_statement(self) -> ast.While:
        keyword = self._advance()
        condition = self._expression()
        body = self._block()
        return ast.While(condition, body, line=keyword.line, column=keyword.column)

    def _for_statement(self) -> ast.ForEach:
        keyword = self._advance()
        variable = self._expect(TokenType.IDENTIFIER, "esperava o nome da variavel do laco")
        if not self._match_keyword("em"):
            token = self._peek()
            raise ParseError(
                "esperava 'em' no laco 'para'", token.line, token.column, self.filename
            )
        iterable = self._expression()
        body = self._block()
        return ast.ForEach(variable.value, iterable, body, line=keyword.line, column=keyword.column)

    def _function_decl(self) -> ast.FunctionDecl:
        keyword = self._advance()
        name = self._expect(TokenType.IDENTIFIER, "esperava o nome da funcao")
        self._expect(TokenType.LPAREN, "esperava '(' depois do nome da funcao")
        params: list[str] = []
        if not self._check(TokenType.RPAREN):
            params.append(self._expect(TokenType.IDENTIFIER, "esperava um parametro").value)
            while self._match(TokenType.COMMA):
                params.append(self._expect(TokenType.IDENTIFIER, "esperava um parametro").value)
        self._expect(TokenType.RPAREN, "esperava ')' depois dos parametros")
        body = self._block()
        return ast.FunctionDecl(name.value, params, body, line=keyword.line, column=keyword.column)

    def _return_statement(self) -> ast.Return:
        keyword = self._advance()
        value = None
        if not self._check(TokenType.NEWLINE) and not self._check(TokenType.RBRACE):
            value = self._expression()
        self._end_statement()
        return ast.Return(value, line=keyword.line, column=keyword.column)

    # expressions (precedence climbing)
    def _expression(self) -> ast.Node:
        return self._logic_or()

    def _logic_or(self) -> ast.Node:
        expr = self._logic_and()
        while self._check_keyword("ou"):
            op = self._advance()
            right = self._logic_and()
            expr = ast.Logical("ou", expr, right, line=op.line, column=op.column)
        return expr

    def _logic_and(self) -> ast.Node:
        expr = self._equality()
        while self._check_keyword("e"):
            op = self._advance()
            right = self._equality()
            expr = ast.Logical("e", expr, right, line=op.line, column=op.column)
        return expr

    def _equality(self) -> ast.Node:
        expr = self._comparison()
        while self._peek().type in (TokenType.EQ, TokenType.NEQ):
            op = self._advance()
            right = self._comparison()
            expr = ast.Binary(op.value, expr, right, line=op.line, column=op.column)
        return expr

    def _comparison(self) -> ast.Node:
        expr = self._term()
        while self._peek().type in _COMPARISON:
            op = self._advance()
            right = self._term()
            expr = ast.Binary(op.value, expr, right, line=op.line, column=op.column)
        return expr

    def _term(self) -> ast.Node:
        expr = self._factor()
        while self._peek().type in _TERM:
            op = self._advance()
            right = self._factor()
            expr = ast.Binary(op.value, expr, right, line=op.line, column=op.column)
        return expr

    def _factor(self) -> ast.Node:
        expr = self._unary()
        while self._peek().type in _FACTOR:
            op = self._advance()
            right = self._unary()
            expr = ast.Binary(op.value, expr, right, line=op.line, column=op.column)
        return expr

    def _unary(self) -> ast.Node:
        if self._check_keyword("nao"):
            op = self._advance()
            return ast.Unary("nao", self._unary(), line=op.line, column=op.column)
        if self._check(TokenType.MINUS):
            op = self._advance()
            return ast.Unary("-", self._unary(), line=op.line, column=op.column)
        return self._postfix()

    def _postfix(self) -> ast.Node:
        expr = self._primary()
        while True:
            if self._check(TokenType.LPAREN):
                expr = self._finish_call(expr)
            elif self._check(TokenType.LBRACKET):
                bracket = self._advance()
                index = self._expression()
                self._expect(TokenType.RBRACKET, "esperava ']' para fechar o indice")
                expr = ast.Index(expr, index, line=bracket.line, column=bracket.column)
            else:
                break
        return expr

    def _finish_call(self, callee: ast.Node) -> ast.Call:
        paren = self._advance()
        args: list[ast.Node] = []
        if not self._check(TokenType.RPAREN):
            args.append(self._expression())
            while self._match(TokenType.COMMA):
                args.append(self._expression())
        self._expect(TokenType.RPAREN, "esperava ')' para fechar a chamada")
        return ast.Call(callee, args, line=paren.line, column=paren.column)

    def _primary(self) -> ast.Node:
        token = self._peek()
        if token.type == TokenType.NUMBER:
            self._advance()
            return ast.NumberLiteral(float(token.value), line=token.line, column=token.column)
        if token.type == TokenType.STRING:
            self._advance()
            return ast.StringLiteral(token.value, line=token.line, column=token.column)
        if token.type == TokenType.IDENTIFIER:
            self._advance()
            return ast.Identifier(token.value, line=token.line, column=token.column)
        if token.type == TokenType.KEYWORD and token.value in ("verdadeiro", "falso"):
            self._advance()
            return ast.BoolLiteral(
                token.value == "verdadeiro", line=token.line, column=token.column
            )
        if token.type == TokenType.KEYWORD and token.value == "nulo":
            self._advance()
            return ast.NullLiteral(line=token.line, column=token.column)
        if token.type == TokenType.LPAREN:
            self._advance()
            expr = self._expression()
            self._expect(TokenType.RPAREN, "esperava ')' para fechar a expressao")
            return expr
        if token.type == TokenType.LBRACKET:
            return self._list_literal()
        raise ParseError(
            f"token inesperado: {token.value!r}", token.line, token.column, self.filename
        )

    def _list_literal(self) -> ast.ListLiteral:
        bracket = self._advance()
        elements: list[ast.Node] = []
        self._skip_newlines()
        if not self._check(TokenType.RBRACKET):
            elements.append(self._expression())
            while self._match(TokenType.COMMA):
                self._skip_newlines()
                elements.append(self._expression())
        self._skip_newlines()
        self._expect(TokenType.RBRACKET, "esperava ']' para fechar a lista")
        return ast.ListLiteral(elements, line=bracket.line, column=bracket.column)
