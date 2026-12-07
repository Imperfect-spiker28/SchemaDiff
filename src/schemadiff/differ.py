"""Recursive JSON Schema breaking-change comparator."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class SchemaChange:
    rule_id: str
    breaking: bool
    path: str
    message: str


@dataclass
class DiffReport:
    changes: List[SchemaChange] = field(default_factory=list)

    @property
    def breaking_count(self) -> int:
        return sum(1 for c in self.changes if c.breaking)

    @property
    def non_breaking_count(self) -> int:
        return sum(1 for c in self.changes if not c.breaking)


def _compare_node(old: Dict[str, Any], new: Dict[str, Any], path: str, out: List[SchemaChange]) -> None:
    old_type = old.get("type")
    new_type = new.get("type")
    if old_type != new_type and (old_type is not None or new_type is not None):
        out.append(
            SchemaChange(
                "SD003",
                True,
                path,
                f"Type changed from {old_type!r} to {new_type!r}.",
            )
        )
        return

    old_enum = old.get("enum")
    new_enum = new.get("enum")
    if isinstance(old_enum, list) and isinstance(new_enum, list):
        removed_vals = [v for v in old_enum if v not in new_enum]
        added_vals = [v for v in new_enum if v not in old_enum]
        for val in removed_vals:
            out.append(SchemaChange("SD004", True, path, f"Enum value {val!r} removed."))
        for val in added_vals:
            out.append(SchemaChange("SD005", False, path, f"Enum value {val!r} added."))

    old_props = old.get("properties") if isinstance(old.get("properties"), dict) else {}
    new_props = new.get("properties") if isinstance(new.get("properties"), dict) else {}
    old_req = set(old.get("required") or [])
    new_req = set(new.get("required") or [])

    for prop in sorted(set(old_props.keys()) - set(new_props.keys())):
        out.append(SchemaChange("SD001", True, f"{path}.{prop}", f"Property '{prop}' removed."))

    for prop in sorted(set(new_props.keys()) - set(old_props.keys())):
        is_req = prop in new_req
        out.append(
            SchemaChange(
                "SD002" if is_req else "SD005",
                is_req,
                f"{path}.{prop}",
                f"New {'required' if is_req else 'optional'} property '{prop}' added.",
            )
        )

    for prop in sorted(new_req - old_req):
        if prop in old_props and prop in new_props:
            out.append(SchemaChange("SD002", True, f"{path}.{prop}", f"Existing property '{prop}' became required."))

    for prop in sorted(set(old_props.keys()) & set(new_props.keys())):
        if isinstance(old_props[prop], dict) and isinstance(new_props[prop], dict):
            _compare_node(old_props[prop], new_props[prop], f"{path}.{prop}", out)

    if isinstance(old.get("items"), dict) and isinstance(new.get("items"), dict):
        _compare_node(old["items"], new["items"], f"{path}[]", out)


def diff_schemas(old_schema: Dict[str, Any], new_schema: Dict[str, Any]) -> DiffReport:
    changes: List[SchemaChange] = []
    _compare_node(old_schema, new_schema, "$", changes)
    return DiffReport(changes=changes)
