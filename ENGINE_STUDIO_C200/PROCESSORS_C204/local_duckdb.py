"""DuckDB execution for the local Studio builder and verification entry points."""


def query_rows(statement, parameters):
    import duckdb

    with duckdb.connect() as connection:
        return connection.execute(statement, parameters).fetchall()
