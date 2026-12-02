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


async def draft_ticket(call, summary):
    created = await call(
        "atom_lifecycle_create_update_atom",
        {
            "header": {
                "atom_family": "TKT",
                "container": {"component": "C00"},
                "context": {"template": "task", "label": "Task"},
                "priority": 2,
            },
            "summary": summary,
        },
    )
    return created["source"]


async def change(call, ref, status):
    result = await call(
        "atom_lifecycle_change_atom_status",
        {"atom_id": ref, "target_status": status},
    )
    return result["source"]["saved"]


async def assert_ticket_promotion(self, call):
    draft = await draft_ticket(call, "Promotion canary.")
    current = await change(call, draft["ref_id"], "in_queue")
    atom = current["atom_id"]
    revised = await call(
        "atom_lifecycle_create_update_atom",
        {
            "atom_id": f"{atom}@{draft['version']}",
            "content": "## Summary\n\nPromotion canary.\n\nRevised.\n",
        },
    )
    await change(call, revised["source"]["ref_id"], "in_queue")
    sql = (
        'SELECT reference, "header.state.version", "header.state.status" FROM atoms '
        f"WHERE reference = '{atom}' OR reference LIKE '{atom}@%' "
        'ORDER BY "header.state.version", reference'
    )
    self._wait_rows(sql, [[atom + "@1", 1, "archived"], [atom, 2, "in_queue"]])


async def assert_direct_archive(self, project, call):
    draft = await draft_ticket(call, "Archive canary.")
    current = await change(call, draft["ref_id"], "in_queue")
    atom = current["atom_id"]
    exact = f"{atom}@{current['version']}"
    relations = (
        "SELECT source_ref FROM relations WHERE target_kind = 'Atom' "
        f"AND target_ref IN ('{atom}', '{exact}') "
        "AND relation_type = 'IS_REPLACEMENT_FOR' AND NOT derived"
    )
    self.assertEqual([], project._rows(relations))
    archived = await change(call, exact, "archived")
    self.assertEqual("archived", archived["status"])
    self.assertEqual(exact, archived["ref_id"])
    sql = (
        'SELECT reference, "header.state.status" FROM atoms '
        f"WHERE reference IN ('{atom}', '{exact}')"
    )
    project._wait_rows(sql, [[exact, "archived"]])
