"""Compose graphs from supplied current Atom Subjects, without history."""

from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.\
    subjects.current.current_subject_base \
    import compose_current_graph as compose_current_graph  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.\
    subjects.current.current_subject_narrowing \
    import compose_narrowing_graph as compose_narrowing_graph  # fmt: skip
from FEATURE_PROGRAMMATIC.FEATURE_TOOLS.FEATURE_GROUP_SINGLE_ACTIONS_C31.GENERATE_ENTITY_GRAPH_C37.\
    subjects.current.current_subject_enhanced \
    import (
        compose_enhanced_current_graph as compose_enhanced_current_graph,
    )  # fmt: skip
