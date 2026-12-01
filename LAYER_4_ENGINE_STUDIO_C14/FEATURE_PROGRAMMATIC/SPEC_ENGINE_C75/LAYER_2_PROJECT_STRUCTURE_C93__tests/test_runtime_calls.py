from ..LAYER_2_PROJECT_STRUCTURE_C93.LAYER_2_PROJECT_STRUCTURE_C93__runtime import (
    runtime_call_denial,
)


def test_runtime_call_rank_is_independent_of_code_rank():
    caller = {"runtime": True, "layer": 1, "peer_access": "peer-closed"}
    provider = {"runtime": True}
    components = {
        "C10": {
            "parent": "C00",
            "fields": {"layer": 0, "boundaries": {"process": caller}},
        },
        "C20": {
            "parent": "C00",
            "fields": {"layer": 4, "boundaries": {"process": provider}},
        },
        "C11": {
            "parent": "C00",
            "fields": {
                "boundaries": {
                    "process": {"host": "C10"},
                    "io": {
                        "client": {"query": {"component": "C21"}},
                    },
                }
            },
        },
        "C21": {
            "parent": "C20",
            "fields": {
                "boundaries": {"io": {"server": {"query": {}}}},
            },
        },
    }
    assert runtime_call_denial(components, "C11", "C21", "query") is None
    provider["layer"] = 1
    assert (
        runtime_call_denial(components, "C11", "C21", "query")
        == "sibling Runtime call rank: C10 L1 to C20 L1"
    )
    caller.pop("peer_access")
    assert runtime_call_denial(components, "C11", "C21", "query") is None
    provider["layer"] = 2
    assert (
        runtime_call_denial(components, "C11", "C21", "query")
        == "sibling Runtime call rank: C10 L1 to C20 L2"
    )
    components["C20"]["parent"] = "C30"
    assert runtime_call_denial(components, "C11", "C21", "query") is None
    assert (
        runtime_call_denial(components, "C11", "C21", "write")
        == "undeclared server interface C21.write"
    )
    assert (
        runtime_call_denial(components, "C10", "C21", "query")
        == "undeclared client interface C10 to C21.query"
    )
    assert (
        runtime_call_denial(components, "C11", "C00", "query")
        == "missing Runtime owner"
    )
