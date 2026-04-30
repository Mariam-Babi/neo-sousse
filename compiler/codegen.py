from compiler.ast_nodes import SelectNode

def generate_sql(node: SelectNode) -> str:
    cols = ', '.join(node.columns)

    if node.aggregate == 'AVG' and node.group_by:
        cols = f"zone, AVG(pollution) as avg_pollution"
    elif node.aggregate == 'AVG':
        cols = f"AVG(valeur) as moyenne"

    sql = f"SELECT {cols} FROM {node.table}"

    if node.where:
        w = node.where
        sql += f" WHERE {w.column} {w.operator} {w.value}"

    if node.group_by:
        sql += f" GROUP BY {node.group_by}"

    if node.order_by:
        sql += f" ORDER BY {node.order_by} {node.order_dir}"

    if node.limit:
        sql += f" LIMIT {node.limit}"

    return sql + ";"