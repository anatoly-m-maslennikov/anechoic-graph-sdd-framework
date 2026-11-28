"""Open journal sources and serve the private socket."""


def _open_sources(s, args, parser):
    native = args.journal_storage == "duckdb"
    root = args.project_root
    if native and root is None:
        parser.error("DuckDB Journal storage requires --project-root")
    if args.journal_relative is not None and root is None:
        parser.error("--journal-relative requires --project-root")
    file_journal = (
        (root, args.journal_relative)
        if args.journal_relative is not None
        else None
    )
    if file_journal is not None:
        s._file_binding(*file_journal)
    connection = s.open_database(
        args.database_path,
        args.manifest_sha256,
        args.instance_id,
        root if native else None,
        file_journal=file_journal,
    )
    journal_sync = None
    if native:
        journal_sync = s.partial(s.sync_journal, connection, root)
    elif file_journal is not None:
        journal_sync = s.partial(
            s.sync_file_journal, connection, *file_journal
        )
    saved_queries = (
        s.SavedQueryJournal(
            connection, root, args.journal_relative, native=native
        )
        if root is not None
        else None
    )
    return (connection, journal_sync, saved_queries)


def _serve(
    s, connection, socket, args, ttl, journal_sync, saved_queries, level
):
    s.os.umask(63)
    bound = False
    try:
        with s.unix_socket.socket(s.unix_socket.AF_UNIX) as listener:
            listener.bind(str(socket))
            bound = True
            listener.listen(128)
            app = s.create_app(
                connection,
                args.instance_id,
                args.manifest_sha256,
                args.project_root,
                ttl,
                journal_sync,
                saved_queries,
            )
            server = s.uvicorn.Server(
                s.uvicorn.Config(
                    app,
                    log_level=level.lower(),
                    access_log=False,
                    log_config=s.http_log_config(),
                )
            )
            server.run(sockets=[listener])
    finally:
        connection.close()
        if bound:
            socket.unlink(missing_ok=True)
