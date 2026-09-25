from typing import Any, Dict, Type


class SQLType:
    pass


class Integer(SQLType):
    pass


class BigInteger(SQLType):
    pass


class SmallInteger(SQLType):
    pass


class TinyInteger(SQLType):
    pass


class Decimal(SQLType):
    pass


class Float(SQLType):
    pass


class Double(SQLType):
    pass


class Boolean(SQLType):
    pass


class Text(SQLType):
    pass


class String(SQLType):
    pass


class Char(SQLType):
    pass


class VarChar(SQLType):
    pass


class Date(SQLType):
    pass


class DateTime(SQLType):
    pass


class Timestamp(SQLType):
    pass


class Time(SQLType):
    pass


class Blob(SQLType):
    pass


class Json(SQLType):
    pass


class Enum(SQLType):
    pass


class Set(SQLType):
    pass


SQL_TYPE_MAP: Dict[Type[SQLType], str] = {
    Integer: "INT",
    BigInteger: "BIGINT",
    SmallInteger: "SMALLINT",
    TinyInteger: "TINYINT",
    Decimal: "DECIMAL(10,2)",
    Float: "FLOAT",
    Double: "DOUBLE",
    Boolean: "TINYINT(1)",
    Text: "TEXT",
    String: "VARCHAR(255)",
    Char: "CHAR(255)",
    VarChar: "VARCHAR(255)",
    Date: "DATE",
    DateTime: "DATETIME",
    Timestamp: "TIMESTAMP",
    Time: "TIME",
    Blob: "BLOB",
    Json: "JSON",
    Enum: "ENUM",
    Set: "SET",
}

PYTHON_TO_SQL_TYPE: Dict[str, str] = {
    "int": "INT",
    "bigint": "BIGINT",
    "smallint": "SMALLINT",
    "tinyint": "TINYINT",
    "float": "FLOAT",
    "double": "DOUBLE",
    "bool": "TINYINT(1)",
    "str": "VARCHAR(255)",
    "bytes": "BLOB",
    "date": "DATE",
    "datetime": "DATETIME",
    "time": "TIME",
    "list": "JSON",
    "dict": "JSON",
    "tuple": "JSON",
    "set": "JSON",
}


def get_sql_type(python_type: Any) -> str:
    if hasattr(python_type, "annotation"):
        annotation = python_type.annotation
        description = str(getattr(python_type, "description", "") or "").upper()
        sql = map_pydantic_to_sql(annotation)
        if sql in ("INT", "INTEGER"):
            sql = "INTEGER"
        elif sql in ("BOOL", "TINYINT(1)", "TINYINT"):
            sql = "TINYINT"
        if "PRIMARY KEY" in description:
            sql += " PRIMARY KEY"
        if "UNIQUE" in description:
            sql += " UNIQUE"
        return sql

    if isinstance(python_type, type):
        type_name = python_type.__name__.lower()
    else:
        type_name = type(python_type).__name__.lower()
    if type_name in ("int", "integer"):
        return "INTEGER"
    elif type_name in ("bool", "boolean"):
        return "TINYINT"
    return PYTHON_TO_SQL_TYPE.get(type_name, "VARCHAR(255)")


def map_pydantic_to_sql(annotation: Any) -> str:
    from typing import Union, get_args, get_origin
    from datetime import datetime

    origin = get_origin(annotation)
    if origin is Union:
        args = [a for a in get_args(annotation) if a is not type(None)]
        if args:
            return map_pydantic_to_sql(args[0])

    if annotation is int:
        return "INT"
    elif annotation is str:
        return "VARCHAR(255)"
    elif annotation is float:
        return "FLOAT"
    elif annotation is bool:
        return "TINYINT(1)"
    elif annotation is datetime:
        return "DATETIME"
    return "VARCHAR(255)"


__all__ = [
    "SQLType",
    "Integer",
    "BigInteger",
    "SmallInteger",
    "TinyInteger",
    "Decimal",
    "Float",
    "Double",
    "Boolean",
    "Text",
    "String",
    "Char",
    "VarChar",
    "Date",
    "DateTime",
    "Timestamp",
    "Time",
    "Blob",
    "Json",
    "Enum",
    "Set",
    "SQL_TYPE_MAP",
    "PYTHON_TO_SQL_TYPE",
    "get_sql_type",
    "map_pydantic_to_sql",
]
