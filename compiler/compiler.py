from compiler.lexer import tokenize
from compiler.parser import Parser
from compiler.codegen import generate_sql

def compile_nl_to_sql(natural_query: str) -> dict:
    """
    Main entry point. Returns dict with:
    - tokens: list of token dicts
    - ast: dict representation of AST
    - sql: generated SQL string
    - error: error message if any
    """
    try:
        tokens = tokenize(natural_query)
        token_dicts = [{'type': t.type, 'value': t.value} for t in tokens]

        parser = Parser(tokens)
        ast = parser.parse()
        ast_dict = {
            'table': ast.table,
            'columns': ast.columns,
            'aggregate': ast.aggregate,
            'where': {
                'column': ast.where.column,
                'operator': ast.where.operator,
                'value': ast.where.value
            } if ast.where else None,
            'order_by': ast.order_by,
            'order_dir': ast.order_dir,
            'limit': ast.limit,
            'group_by': ast.group_by
        }

        sql = generate_sql(ast)
        return {'tokens': token_dicts, 'ast': ast_dict, 'sql': sql, 'error': None}

    except Exception as e:
        return {'tokens': [], 'ast': None, 'sql': None, 'error': str(e)}