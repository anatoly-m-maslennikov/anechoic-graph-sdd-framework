"""Shared C209 SQL request and row shape helpers."""


def rows(value):
    return (
        isinstance(value, dict)
        and isinstance(value.get("column_names"), list)
        and all(isinstance(name, str) for name in value["column_names"])
        and isinstance(value.get("rows"), list)
        and all(
            isinstance(row, list) and len(row) == len(value["column_names"])
            for row in value["rows"]
        )
    )


def statement(sql, parameters):
    if (
        not isinstance(sql, str)
        or not sql
        or not isinstance(parameters, (tuple, list))
    ):
        raise ValueError("Invalid C209 SQL statement")
    return {"sql": sql, "parameters": list(parameters)}
