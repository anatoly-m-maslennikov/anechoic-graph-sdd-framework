"""Run the frozen Atom publication replay."""

from c115_atom_replay_part1 import AtomReplayPart1
from c115_atom_replay_part2 import AtomReplayPart2


class AtomReplay(AtomReplayPart1, AtomReplayPart2):
    def __init__(self, test, request, raw_request):
        self.test = test
        self.request = request
        self.raw_request = raw_request
