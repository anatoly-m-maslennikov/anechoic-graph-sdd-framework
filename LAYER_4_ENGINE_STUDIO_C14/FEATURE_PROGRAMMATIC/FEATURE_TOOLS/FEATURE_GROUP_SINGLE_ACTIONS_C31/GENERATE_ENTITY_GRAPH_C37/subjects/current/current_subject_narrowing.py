"""Compose the declared-only Current narrowing graph."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.\
    subjects.current.current_subject_narrowing_collect \
    import NarrowingCollection  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.\
    subjects.current.current_subject_narrowing_resolve \
    import NarrowingResolution  # fmt: skip


class _Narrowing(NarrowingCollection, NarrowingResolution):
    pass


def compose_narrowing_graph(carriers):
    """Compose a declared-only NARROWER_THAN tree from Current carriers."""
    graph = _Narrowing()
    graph.collect(carriers)
    graph.claim_edges()
    graph.native_edges()
    return graph.finish()
