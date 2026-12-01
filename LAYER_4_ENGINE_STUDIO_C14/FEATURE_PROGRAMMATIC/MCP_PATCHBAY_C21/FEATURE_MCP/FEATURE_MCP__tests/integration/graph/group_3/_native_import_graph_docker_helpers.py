"""Helpers for native import-graph image test cases."""


def launch_archive(root, name, control, g):
    container = (
        g["subprocess"]
        .check_output(
            [
                "docker",
                "run",
                "--detach",
                "--pull=never",
                "--init",
                "--name",
                name,
                "--label",
                "anechoic.test=import-graph-canary",
                "--read-only",
                "--tmpfs",
                "/tmp:rw,nosuid,nodev,size=256m",
                "--pids-limit",
                "128",
                "--cpus",
                "1",
                "--publish",
                "127.0.0.1::8092",
                "--volume",
                f"{root}:/project:rw",
                "--env",
                "ANECHOIC_RUNTIME_NAMESPACE=docker",
                "--env",
                f"ANECHOIC_CONTROL_ROOT={control}",
                "--env",
                g["docker_deadline_env"](),
                g["os"].environ["ANECHOIC_IMAGE"],
                "mcp-http",
            ],
            text=True,
            timeout=g["image_timeout"](60),
        )
        .strip()
    )
    return container


def wait_archive(project, container, g):
    deadline = g["monotonic"]() + 90
    while g["observing"](container, deadline):
        try:
            if g["request"](project.url + g["HEALTH_PATH"]) == (
                200,
                {"state": "ready"},
            ):
                break
        except OSError:
            pass
        g["sleep"](0.2)
    else:
        logs = g["subprocess"].run(
            ["docker", "logs", "--tail", "12", container],
            capture_output=True,
            text=True,
        )
        raise RuntimeError(
            f"Archive Project failed to start: {logs.stdout}{logs.stderr}"
        )


async def create(call, summary):
    created = await call(
        "atom_lifecycle_create_update_atom",
        {
            "header": {
                "atom_family": "TKT",
                "container": {"component": "C00"},
                "context": {"template": "task"},
            },
            "summary": summary,
        },
    )
    draft = created["source"]
    promoted = await call(
        "atom_lifecycle_change_atom_status",
        {"atom_id": draft["ref_id"], "target_status": "active"},
    )
    return promoted["source"]["saved"]


async def assert_ticket_promotion(self, call):
    current = await create(call, "Promotion canary.")
    atom = current["atom_id"]
    sql = (
        'SELECT reference, "header.state.version", "header.state.status" FROM atoms '
        f"WHERE reference = '{atom}' OR reference LIKE '{atom}@%' "
        'ORDER BY "header.state.version", reference'
    )
    revised = await call(
        "atom_lifecycle_create_update_atom",
        {
            "atom_id": current["ref_id"],
            "content": "## Summary\n\nPromotion canary.\n\nRevised.\n",
        },
    )
    published = await call(
        "atom_lifecycle_change_atom_status",
        {"atom_id": revised["source"]["ref_id"], "target_status": "active"},
    )
    self.assertEqual(2, published["source"]["saved"]["version"])
    self._wait_rows(sql, [[atom + "@1", 1, "archived"], [atom, 2, "active"]])


async def assert_archive(self, project, call):
    current = await create(call, "Archive original canary.")
    atom = current["atom_id"]
    exact = current["ref_id"]
    archived = await call(
        "atom_lifecycle_change_atom_status",
        {"atom_id": exact, "target_status": "archived"},
    )
    self.assertEqual("archived", archived["source"]["saved"]["status"])
    sql = (
        'SELECT reference, "header.state.status" FROM atoms '
        f"WHERE reference IN ('{atom}', '{exact}')"
    )
    project._wait_rows(sql, [[exact, "archived"]])
