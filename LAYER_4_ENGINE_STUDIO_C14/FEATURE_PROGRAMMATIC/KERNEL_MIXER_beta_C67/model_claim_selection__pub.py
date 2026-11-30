"""Select staged Model Claim names in the previous beta image."""

import json
import sys

from FEATURE_PROGRAMMATIC.KERNEL_MIXER_beta_C67.DATABASE_SERVER_beta_C71.analysis_sql.query.query_engine import (
    connect,
)


def select_filenames(values):
    connection = connect(":memory:")
    try:
        connection.execute(
            (
                "CREATE TABLE model_sources (filename VARCHAR, status "
                "VARCHAR, subject VARCHAR)"
            )
        )
        if values:
            connection.executemany(
                "INSERT INTO model_sources VALUES (?, ?, ?)", values
            )
        selected = connection.execute(
            (
                "SELECT filename FROM model_sources WHERE status = 'active' "
                "AND subject IS NOT NULL ORDER BY filename"
            )
        ).fetchall()
        return [name for (name,) in selected]
    finally:
        connection.close()


if __name__ == "__main__":
    print(json.dumps(select_filenames(json.load(sys.stdin))))
