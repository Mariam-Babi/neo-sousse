from compiler.lexer import tokenize, Token
from compiler.ast_nodes import SelectNode, WhereNode
from typing import List, Optional
import re

class Parser:
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Optional[Token]:
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self) -> Optional[Token]:
        tok = self.peek()
        self.pos += 1
        return tok

    def has_type(self, *types) -> bool:
        t = self.peek()
        return t is not None and t.type in types

    def find_number(self) -> Optional[int]:
        for tok in self.tokens:
            if tok.type == 'NUMBER':
                return int(float(tok.value))
        return None

    def find_value_after(self, *types) -> Optional[str]:
        for i, tok in enumerate(self.tokens):
            if tok.type in types:
                if i + 1 < len(self.tokens):
                    return self.tokens[i + 1].value
        return None

    def parse(self) -> SelectNode:
        # Detect table
        table = self._detect_table()
        aggregate = self._detect_aggregate()
        columns = self._detect_columns(table, aggregate)
        where = self._detect_where(table)
        limit, order_by, order_dir, group_by = self._detect_extras(table, aggregate)

        return SelectNode(
            columns=columns,
            table=table,
            where=where,
            order_by=order_by,
            order_dir=order_dir,
            limit=limit,
            aggregate=aggregate,
            group_by=group_by
        )

    def _detect_table(self) -> str:
        for tok in self.tokens:
            if tok.type == 'SENSOR':   return 'capteurs'
            if tok.type == 'INTERV':   return 'interventions'
            if tok.type == 'CITIZEN':  return 'citoyens'
            if tok.type == 'VEHICLE':  return 'vehicules'
            if tok.type == 'MEASURE':  return 'mesures'
            if tok.type == 'ROUTE':    return 'trajets'
            if tok.type == 'ZONE':     return 'mesures'
        return 'capteurs'  # default

    def _detect_aggregate(self) -> Optional[str]:
        for tok in self.tokens:
            if tok.type == 'COUNT': return 'COUNT'
            if tok.type == 'AVG':   return 'AVG'
        return None

    def _detect_columns(self, table: str, aggregate: Optional[str]) -> List[str]:
        if aggregate == 'COUNT':
            return ['COUNT(*) as total']
        table_defaults = {
            'capteurs':      ['id', 'nom', 'type', 'zone', 'statut'],
            'interventions': ['id', 'capteur_id', 'statut', 'technicien1', 'date_demande'],
            'citoyens':      ['nom', 'email', 'zone', 'score_ecolo'],
            'vehicules':     ['immatriculation', 'type', 'statut'],
            'mesures':       ['capteur_id', 'timestamp', 'valeur', 'unite', 'zone', 'pollution'],
            'trajets':       ['id', 'vehicule_id', 'depart', 'arrivee', 'economie_co2'],
        }
        return table_defaults.get(table, ['*'])

    def _detect_where(self, table: str) -> Optional[WhereNode]:
        types = [t.type for t in self.tokens]
        values = [t.value for t in self.tokens]

        # Status filter
        if 'STATUS' in types:
            idx = types.index('STATUS')
            status_val = values[idx].replace(' ', '_').upper()
            return WhereNode('statut', '=', f"'{status_val}'")

        # Score filter
        if 'SCORE' in types and 'NUMBER' in types:
            num = self.find_number()
            op = '>'
            if 'LT' in types: op = '<'
            if 'EQ' in types: op = '='
            return WhereNode('score_ecolo', op, num)

        # Pollution filter
        if 'POLLUTION' in types and 'NUMBER' in types:
            num = self.find_number()
            op = '>'
            if 'LT' in types: op = '<'
            return WhereNode('pollution', op, num)

        return None

    def _detect_extras(self, table: str, aggregate: Optional[str]):
        types = [t.type for t in self.tokens]
        limit = None
        order_by = None
        order_dir = 'ASC'
        group_by = None

        num = self.find_number()

        if 'SORT_DESC' in types:
            order_dir = 'DESC'
            if table == 'mesures':
                order_by = 'AVG(pollution)'
                group_by = 'zone'
                if aggregate is None:
                    # Override to AVG aggregate for pollution queries
                    pass
            elif table == 'citoyens':
                order_by = 'score_ecolo'
            elif table == 'trajets':
                order_by = 'economie_co2'

        if 'CO2' in types:
            order_by = 'economie_co2'
            order_dir = 'DESC'
            limit = 1

        # Number implies LIMIT if not used elsewhere
        if num and not limit:
            limit = num

        return limit, order_by, order_dir, group_by