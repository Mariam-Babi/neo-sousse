from dataclasses import dataclass, field
from typing import Optional, List, Any

@dataclass
class SelectNode:
    columns: List[str]
    table: str
    where: Optional['WhereNode'] = None
    order_by: Optional[str] = None
    order_dir: str = 'ASC'
    limit: Optional[int] = None
    aggregate: Optional[str] = None  # COUNT, AVG, SUM
    group_by: Optional[str] = None

@dataclass
class WhereNode:
    column: str
    operator: str   # =, >, <, >=, <=, !=
    value: Any