"""Грамматика учебного конфигурационного языка для парсера Lark."""

GRAMMAR = r"""
    start: statement* value?

    ?statement: const_decl

    const_decl: "def" NAME ":=" value ";"

    ?value: HEX_NUMBER        -> number
          | array
          | const_expr

    array: "{" [value ("." value)* "."?] "}"

    const_expr: "?[" expr_item+ "]"

    ?expr_item: HEX_NUMBER    -> number
              | array
              | NAME          -> var_ref
              | PLUS          -> op_add
              | FUNC_SORT     -> func_sort
              | FUNC_LEN      -> func_len

    PLUS: "+"
    FUNC_SORT.2: "sort()"
    FUNC_LEN.2: "len()"
    HEX_NUMBER: /0[xX][0-9a-fA-F]+/
    NAME: /[_a-z]+/

    COMMENT_SINGLE: /--[^\n]*/
    COMMENT_MULTI: /\(comment[\s\S]*?\)/

    %import common.WS
    %ignore WS
    %ignore COMMENT_SINGLE
    %ignore COMMENT_MULTI
"""