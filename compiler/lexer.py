import re
from dataclasses import dataclass
from typing import List

TOKEN_PATTERNS = [
    ('NUMBER',     r'\d+(\.\d+)?'),
    ('STRING',     r"'[^']*'"),
    ('SHOW',       r'\b(affiche|montre|donne-moi|liste|donne moi|show|get)\b'),
    ('COUNT',      r'\b(combien de|nombre de|count)\b'),
    ('AVG',        r'\b(moyenne de|average of|avg)\b'),
    ('TOP',        r'\b(top|les? \d+ premiers?|les? \d+ plus)\b'),
    ('FILTER',     r'\b(qui ont|avec|ayant|where|dont|qui sont)\b'),
    ('SORT_DESC',  r'\b(plus pollu[eé]es?|les? plus|order desc|décroissant)\b'),
    ('SORT_ASC',   r'\b(order asc|croissant|moins)\b'),
    ('SENSOR',     r'\bcapteurs?\b'),
    ('INTERV',     r'\binterventions?\b'),
    ('CITIZEN',    r'\bcitoyens?\b'),
    ('VEHICLE',    r'\bvéhicules?|vehicules?\b'),
    ('MEASURE',    r'\bmesures?\b'),
    ('ROUTE',      r'\btrajets?\b'),
    ('STATUS',     r'\b(statut|état|status|hors service|hors_service|actif|inactif|signalé|en_maintenance|en maintenance|en_route|en route|stationné|arrivé|terminé|en_panne)\b'),
    ('ZONE',       r'\bzones?\b'),
    ('POLLUTION',  r'\bpollution\b'),
    ('SCORE',      r'\bscore[_\s]?écolo(gique)?\b'),
    ('CO2',        r'\bco2\b'),
    ('GT',         r'\b(supérieur à|supérieur|greater than|>|plus grand que)\b'),
    ('LT',         r'\b(inférieur à|inférieur|less than|<|plus petit que)\b'),
    ('EQ',         r'\b(égal à|égal|equal to|=)\b'),
    ('LIMIT',      r'\b(limit[eé]|seulement|only|maximum)\b'),
    ('WORD',       r'[a-zA-ZÀ-ÿ_\-]+'),
    ('PUNCT',      r'[^\w\s]'),
    ('WHITESPACE', r'\s+'),
]

@dataclass
class Token:
    type: str
    value: str

def tokenize(text: str) -> List[Token]:
    tokens = []
    text = text.lower().strip()
    pos = 0
    while pos < len(text):
        match = None
        for tok_type, pattern in TOKEN_PATTERNS:
            regex = re.compile(pattern, re.IGNORECASE)
            m = regex.match(text, pos)
            if m:
                if tok_type != 'WHITESPACE':
                    tokens.append(Token(tok_type, m.group(0).strip()))
                pos = m.end()
                match = True
                break
        if not match:
            pos += 1
    return tokens