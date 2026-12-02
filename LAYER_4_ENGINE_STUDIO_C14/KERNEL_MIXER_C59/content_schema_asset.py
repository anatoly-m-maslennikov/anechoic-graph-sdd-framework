"""Serialize the compiled Content schema asset."""

import json
from pathlib import Path


class ContentSchemaAsset:
    def asset(self) -> dict[str, object]:
        return {
            "version": 1,
            "content_columns": [
                {
                    "path": list(column.path),
                    "name": column.name,
                    "format": "VARCHAR",
                    "rules": [
                        {
                            "roles": sorted(rule.roles)
                            if rule.roles is not None
                            else None,
                            "forms": sorted(rule.forms)
                            if rule.forms is not None
                            else None,
                            "source": rule.source.asset(),
                            "provenance": [
                                source.asset() for source in rule.provenance
                            ],
                        }
                        for rule in column.rules
                    ],
                }
                for column in self.columns
            ],
            "content_declaration_sources": [
                source.asset() for source in self.sources
            ],
        }

    def write(self, path: Path | None) -> None:
        if path is not None:
            path.write_text(
                json.dumps(self.asset(), ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
