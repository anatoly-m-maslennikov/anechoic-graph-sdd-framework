"""Project the resolved AST paths without using their Python verdict."""


def project(checker, outcomes):
    return [
        {
            "resolved": not path.uncertain,
            "failed": bool(path.failure or path.exit in {"error", "cancel"}),
            "returned": path.exit == "return",
            "process_exit": checker.delivery == "process_exit",
            "confirmed_effects": path.committed,
            "unknown_effects": path.unknown_effect,
            "reply": sorted(path.returned) if path.exit == "return" else [],
            "events": list(path.events),
        }
        for path in outcomes
    ]
