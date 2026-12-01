"""Start the Database Server through its declared CLI."""

from .analysis_sql.query.query_engine import connect as connect
from .analysis_sql.query.query_settings import result_ttl as result_ttl
from .realization_support.model import (
    analysis_projection as analysis_projection,
)

from .database_server import (
    create_app as create_app,
    main,
    open_database as open_database,
)


if __name__ == "__main__":
    main()
