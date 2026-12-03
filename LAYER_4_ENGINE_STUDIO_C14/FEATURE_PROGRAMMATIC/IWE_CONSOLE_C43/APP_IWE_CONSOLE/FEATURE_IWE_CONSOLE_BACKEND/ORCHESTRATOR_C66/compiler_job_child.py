"""Internal bootstrap for C66's exact child and process-group anchor."""

import os
import signal
import sys


def anchor(supervisor_group):
    if os.read(0, 1) != b"D":
        return 1
    os.setpgid(0, supervisor_group)
    os.write(1, b"D")
    if os.read(0, 1) == b"R":
        return 0
    try:
        os.killpg(os.getpid(), signal.SIGKILL)
    except ProcessLookupError:
        pass
    return 1


def start(gate, command):
    try:
        admitted = os.read(gate, 1) == b"A"
    finally:
        os.close(gate)
    if not admitted:
        return 1
    os.execv(command[0], command)


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "anchor":
        raise SystemExit(anchor(int(args[0])))
    if mode == "start":
        raise SystemExit(start(int(args[0]), args[1:]))
    raise SystemExit("Unknown compiler job bootstrap")
