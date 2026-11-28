"""The concrete Local release flow with fake release operations."""

import unittest

from LAYER_2_LOCAL_RELEASE_C63.LAYER_2_LOCAL_RELEASE_C63__tests import (
    _simple_release_four_cases_1 as cases1,
    _simple_release_four_cases_2 as cases2,
    LAYER_2_LOCAL_RELEASE_C63__tests__shared as shared,
)


class SimpleLocalReleaseTests(
    cases1.SimpleReleaseFourCases1,
    cases2.SimpleReleaseFourCases2,
    shared.SimpleReleaseFixture,
    unittest.TestCase,
):
    pass


if __name__ == "__main__":
    unittest.main()
