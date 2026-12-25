// Disposable manual integration probe, not a unit test. Requires an empty
// temporary directory supplied as argv[1]; creates only probe.duckdb and
// attached.duckdb there.
#include "c202_existing_open.hpp"

#include <cstdio>
#include <cstdlib>
#include <limits.h>
#include <string>
#include <sys/stat.h>

namespace {

bool Query(duckdb_connection connection, const char *sql, duckdb_result *result) {
	*result = {};
	if (duckdb_query(connection, sql, result) == DuckDBSuccess) {
		return true;
	}
	std::fprintf(stderr, "query failed (%s): %s\n", sql, duckdb_result_error(result));
	duckdb_destroy_result(result);
	return false;
}

bool Exec(duckdb_connection connection, const char *sql) {
	duckdb_result result {};
	if (!Query(connection, sql, &result)) {
		return false;
	}
	duckdb_destroy_result(&result);
	return true;
}

} // namespace

int main(int argc, char **argv) {
	if (argc != 2) {
		return 2;
	}
	char directory[PATH_MAX];
	if (!::realpath(argv[1], directory)) {
		return 2;
	}
	const std::string path = std::string(directory) + "/probe.duckdb";
	const std::string attached = std::string(directory) + "/attached.duckdb";
	duckdb_database initial = nullptr;
	if (duckdb_open(path.c_str(), &initial) != DuckDBSuccess) {
		return 3;
	}
	duckdb_close(&initial);
	if (duckdb_open(attached.c_str(), &initial) != DuckDBSuccess) {
		return 3;
	}
	duckdb_connection setup = nullptr;
	if (duckdb_connect(initial, &setup) != DuckDBSuccess) {
		duckdb_close(&initial);
		return 3;
	}
	if (!Exec(setup, "CREATE TABLE cross_fixture (n INTEGER)") ||
	    !Exec(setup, "INSERT INTO cross_fixture VALUES (29)")) {
		duckdb_disconnect(&setup);
		duckdb_close(&initial);
		return 3;
	}
	duckdb_disconnect(&setup);
	duckdb_close(&initial);
	struct stat st {};
	if (::stat(path.c_str(), &st) != 0) {
		return 4;
	}
	duckdb_database db = nullptr;
	char *error = nullptr;
	if (anechoic_c202_open_existing(path.c_str(), static_cast<uint64_t>(st.st_dev),
	                               static_cast<uint64_t>(st.st_ino), &db, &error) != DuckDBSuccess) {
		std::fprintf(stderr, "admitted open failed: %s\n", error ? error : "(no error)");
		duckdb_free(error);
		return 5;
	}
	duckdb_connection connection = nullptr;
	if (duckdb_connect(db, &connection) != DuckDBSuccess) {
		duckdb_close(&db);
		return 6;
	}
	duckdb_result result {};
	const std::string attach_sql = "ATTACH '" + attached + "' AS cross_database";
	if (!Exec(connection, "CREATE TABLE checked_storage (n INTEGER)") ||
	    !Exec(connection, "INSERT INTO checked_storage VALUES (17)") ||
	    !Exec(connection, attach_sql.c_str()) ||
	    !Query(connection, "SELECT checked_storage.n + cross_fixture.n FROM checked_storage CROSS JOIN cross_database.main.cross_fixture", &result)) {
		duckdb_destroy_result(&result);
		duckdb_disconnect(&connection);
		duckdb_close(&db);
		return 7;
	}
	const bool stored = duckdb_row_count(&result) == 1 && duckdb_value_int32(&result, 0, 0) == 46;
	duckdb_destroy_result(&result);
	duckdb_disconnect(&connection);
	duckdb_close(&db);
	if (!stored) {
		return 8;
	}
	if (anechoic_c202_open_existing(path.c_str(), static_cast<uint64_t>(st.st_dev),
	                               static_cast<uint64_t>(st.st_ino), &db, &error) != DuckDBSuccess) {
		std::fprintf(stderr, "reopen failed: %s\n", error ? error : "(no error)");
		duckdb_free(error);
		return 8;
	}
	if (duckdb_connect(db, &connection) != DuckDBSuccess) {
		duckdb_close(&db);
		return 8;
	}
	const bool recovered = Query(connection, "SELECT n FROM checked_storage", &result) &&
	                       duckdb_row_count(&result) == 1 && duckdb_value_int32(&result, 0, 0) == 17;
	duckdb_destroy_result(&result);
	duckdb_disconnect(&connection);
	duckdb_close(&db);
	if (!recovered) {
		return 8;
	}
	if (anechoic_c202_open_existing(path.c_str(), static_cast<uint64_t>(st.st_dev),
	                               static_cast<uint64_t>(st.st_ino) + 1, &db, &error) != DuckDBError || db || !error) {
		duckdb_free(error);
		return 9;
	}
	duckdb_free(error);
	error = nullptr;
	const std::string missing = std::string(directory) + "/missing.duckdb";
	if (anechoic_c202_open_existing(missing.c_str(), static_cast<uint64_t>(st.st_dev),
	                               static_cast<uint64_t>(st.st_ino), &db, &error) != DuckDBError || db || !error) {
		duckdb_free(error);
		return 10;
	}
	duckdb_free(error);
	if (::stat(missing.c_str(), &st) == 0) {
		return 11;
	}
	std::puts("C202 wrapper: existing database, anchored primary/WAL, standard local ATTACH/cross-db SELECT, storage reopen, identity mismatch and missing file passed");
	return 0;
}
