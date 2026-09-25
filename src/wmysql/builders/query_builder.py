import re
from typing import Any, Dict, List, Optional, Tuple, Union
from wmysql.exceptions import QueryError, SQLInjectionError
from wmysql.types.sql_types import get_sql_type


def validate_identifier(identifier: str) -> None:
    """Validate SQL identifier to prevent SQL injection."""
    if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", identifier):
        raise SQLInjectionError(f"Invalid identifier: {identifier}")


class QueryBuilder:
    def __init__(self):
        self._query_parts: Dict[str, Any] = {
            "select": [],
            "from": None,
            "join": [],
            "where": [],
            "group_by": [],
            "having": [],
            "order_by": [],
            "limit_val": None,
            "offset_val": None,
            "insert_values": [],
            "update_values": {},
            "set": [],
        }
        self._params: List[Any] = []

    def select(self, *columns: str) -> "QueryBuilder":
        if not columns:
            self._query_parts["select"] = ["*"]
        else:
            self._query_parts["select"] = list(columns)
        return self

    def from_table(self, table: str) -> "QueryBuilder":
        self._query_parts["from"] = table
        return self

    def join(
        self, table: str, condition: str, join_type: str = "INNER"
    ) -> "QueryBuilder":
        self._query_parts["join"].append(
            {
                "type": join_type,
                "table": table,
                "condition": condition,
            }
        )
        return self

    def left_join(self, table: str, condition: str) -> "QueryBuilder":
        return self.join(table, condition, "LEFT")

    def right_join(self, table: str, condition: str) -> "QueryBuilder":
        return self.join(table, condition, "RIGHT")

    def where(self, condition: str, *params: Any) -> "QueryBuilder":
        if params and "=" not in condition and ">" not in condition and "<" not in condition and "LIKE" not in condition.upper() and "IS" not in condition.upper() and "IN" not in condition.upper():
            if len(params) == 1:
                cond_str = f"{condition} = %s"
                val = params[0]
            elif len(params) == 2 and params[0] in ("=", ">", "<", ">=", "<=", "!=", "LIKE"):
                cond_str = f"{condition} {params[0]} %s"
                val = params[1]
            else:
                cond_str = f"{condition} = %s"
                val = params[0]
            self._query_parts["where"].append(cond_str)
            self._params.append(val)
        else:
            self._query_parts["where"].append(condition)
            self._params.extend(params)
        return self

    def where_and(self, condition: str, *params: Any) -> "QueryBuilder":
        if self._query_parts["where"]:
            self._query_parts["where"][-1] += f" AND {condition}"
            self._params.extend(params)
        return self

    def where_or(self, condition: str, *params: Any) -> "QueryBuilder":
        if self._query_parts["where"]:
            self._query_parts["where"][-1] += f" OR {condition}"
            self._params.extend(params)
        return self

    def group_by(self, *columns: str) -> "QueryBuilder":
        self._query_parts["group_by"] = list(columns)
        return self

    def having(self, condition: str, *params: Any) -> "QueryBuilder":
        self._query_parts["having"].append(condition)
        self._params.extend(params)
        return self

    def order_by(self, column: str, direction: str = "ASC") -> "QueryBuilder":
        self._query_parts["order_by"].append(f"{column} {direction}")
        return self

    def limit(self, count: int, offset: Optional[int] = None) -> "QueryBuilder":
        self._query_parts["limit_val"] = count
        if offset is not None:
            self._query_parts["offset_val"] = offset
        return self

    def offset(self, offset: int) -> "QueryBuilder":
        self._query_parts["offset_val"] = offset
        return self

    def insert(self, table: str, data: Dict[str, Any]) -> "QueryBuilder":
        self._action = "INSERT"
        self._query_parts["from"] = table
        self._query_parts["insert_values"] = [data]
        return self

    def bulk_insert(
        self, table: str, data_list: List[Dict[str, Any]]
    ) -> "QueryBuilder":
        self._action = "INSERT"
        self._query_parts["from"] = table
        self._query_parts["insert_values"] = data_list
        return self

    def update(self, table: str, data: Dict[str, Any]) -> "QueryBuilder":
        self._action = "UPDATE"
        self._query_parts["from"] = table
        self._query_parts["update_values"] = data
        return self

    def delete(self, table: Optional[str] = None) -> "QueryBuilder":
        self._action = "DELETE"
        if table:
            self._query_parts["from"] = table
        return self

    def build(self) -> str:
        action = getattr(self, "_action", "SELECT")
        if action == "INSERT":
            query, _ = self.build_insert()
            return query
        elif action == "UPDATE":
            query, _ = self.build_update()
            return query
        elif action == "DELETE":
            query, _ = self.build_delete()
            return query
        query, _ = self.build_select()
        return query

    def build_select(self) -> Tuple[str, List[Any]]:
        query_parts = []
        select_cols = ", ".join(self._query_parts["select"])
        query_parts.append(f"SELECT {select_cols}")

        if self._query_parts["from"]:
            query_parts.append(f"FROM {self._query_parts['from']}")

        for join in self._query_parts["join"]:
            query_parts.append(
                f"{join['type']} JOIN {join['table']} ON {join['condition']}"
            )

        if self._query_parts["where"]:
            where_str = " AND ".join(self._query_parts["where"])
            query_parts.append(f"WHERE {where_str}")

        if self._query_parts["group_by"]:
            query_parts.append(f"GROUP BY {', '.join(self._query_parts['group_by'])}")

        if self._query_parts["having"]:
            having_str = " AND ".join(self._query_parts["having"])
            query_parts.append(f"HAVING {having_str}")

        if self._query_parts["order_by"]:
            query_parts.append(f"ORDER BY {', '.join(self._query_parts['order_by'])}")

        if self._query_parts["limit_val"]:
            query_parts.append(f"LIMIT {self._query_parts['limit_val']}")
            if self._query_parts["offset_val"]:
                query_parts.append(f"OFFSET {self._query_parts['offset_val']}")

        return " ".join(query_parts), self._params.copy()

    def build_insert(self) -> Tuple[str, List[Any]]:
        if not self._query_parts["insert_values"]:
            raise ValueError("No values to insert")

        data = self._query_parts["insert_values"][0]
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["%s"] * len(data))
        values = list(data.values())

        query = f"INSERT INTO {self._query_parts['from']} ({columns}) VALUES ({placeholders})"
        return query, values

    def build_bulk_insert(self) -> Tuple[str, List[Any]]:
        if not self._query_parts["insert_values"]:
            raise ValueError("No values to insert")

        data_list = self._query_parts["insert_values"]
        columns = ", ".join(data_list[0].keys())
        placeholders_list = []
        values = []

        for data in data_list:
            placeholders_list.append("(" + ", ".join(["%s"] * len(data)) + ")")
            values.extend(data.values())

        placeholders = ", ".join(placeholders_list)
        query = (
            f"INSERT INTO {self._query_parts['from']} ({columns}) VALUES {placeholders}"
        )
        return query, values

    def build_update(self) -> Tuple[str, List[Any]]:
        if not self._query_parts["update_values"]:
            raise ValueError("No values to update")

        set_parts = [f"{key} = %s" for key in self._query_parts["update_values"].keys()]
        set_clause = ", ".join(set_parts)
        values = list(self._query_parts["update_values"].values())
        values.extend(self._params)

        query = f"UPDATE {self._query_parts['from']} SET {set_clause}"
        if self._query_parts["where"]:
            where_str = " AND ".join(self._query_parts["where"])
            query += f" WHERE {where_str}"

        return query, values

    def build_delete(self) -> Tuple[str, List[Any]]:
        query = f"DELETE FROM {self._query_parts['from']}"
        if self._query_parts["where"]:
            where_str = " AND ".join(self._query_parts["where"])
            query += f" WHERE {where_str}"
        return query, self._params.copy()

    def build_count(self) -> Tuple[str, List[Any]]:
        query_parts = ["SELECT COUNT(*) as count"]
        query_parts.append(f"FROM {self._query_parts['from']}")

        if self._query_parts["where"]:
            where_str = " AND ".join(self._query_parts["where"])
            query_parts.append(f"WHERE {where_str}")

        return " ".join(query_parts), self._params.copy()

    def reset(self) -> None:
        self._query_parts = {
            "select": [],
            "from": None,
            "join": [],
            "where": [],
            "group_by": [],
            "having": [],
            "order_by": [],
            "limit_val": None,
            "offset_val": None,
            "insert_values": [],
            "update_values": {},
            "set": [],
        }
        self._params = []


__all__ = ["QueryBuilder"]
