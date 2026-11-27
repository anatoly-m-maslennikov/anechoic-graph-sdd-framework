"""Mock a running container across interrupted release attempts."""

import json
import subprocess


def running_container(test, runner, row, argv, cwd):
    observed = runner(argv, cwd)
    identifier = "e" * 64
    if argv[:2] == ("docker", "run"):
        return _start(test, row, argv, cwd, identifier)
    if row and (
        argv[:2] == ("docker", "ps")
        or argv[:3] == ("docker", "container", "ls")
    ):
        labels = {
            f"label={name}={value}"
            for name, value in row["Config"]["Labels"].items()
        }
        matched = all(
            arg in labels for arg in argv if arg.startswith("label=")
        )
        return subprocess.CompletedProcess(
            argv, 0, identifier if matched else "", ""
        )
    if row and argv[:3] == ("docker", "container", "inspect"):
        test.assertEqual(identifier, argv[-1])
        output = (
            row
            if argv[-2] == "{{json .}}"
            else {
                "Image": row["Image"],
                "Config": row["Config"],
                "State": {"Running": True, "Status": "running"},
            }
        )
        return subprocess.CompletedProcess(argv, 0, json.dumps(output), "")
    return observed


def _start(self, row, argv, cwd, identifier):
    self.assertFalse(row, "resume tried to start a second container")
    self.assertEqual((self.image_id, "mcp-http"), argv[-2:])
    labels = dict(
        argv[index + 1].split("=", 1)
        for index, argument in enumerate(argv)
        if argument == "--label"
    )
    row.update(
        Id=identifier,
        Image=self.image_id,
        Config={"Labels": labels},
        State={
            "Running": True,
            "Status": "running",
            "Health": {"Status": "healthy"},
        },
        NetworkSettings={
            "Ports": {
                "8092/tcp": [{"HostIp": "127.0.0.1", "HostPort": "12345"}]
            }
        },
        Mounts=[
            {
                "Type": "bind",
                "Source": str(cwd),
                "Destination": "/project",
                "RW": True,
            },
            {
                "Type": "volume",
                "Name": "anechoic-framework-db",
                "Destination": "/var/lib/anechoic",
                "RW": True,
            },
        ],
    )
    return subprocess.CompletedProcess(argv, 0, identifier, "")
