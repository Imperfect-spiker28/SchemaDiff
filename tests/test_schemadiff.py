"""Tests for SchemaDiff."""

from __future__ import annotations

import json
from pathlib import Path

from schemadiff.cli import main
from schemadiff.differ import diff_schemas


def test_backward_compatible_extension_is_non_breaking() -> None:
    v1 = {"type": "object", "required": ["id"], "properties": {"id": {"type": "string"}}}
    v2 = {
        "type": "object",
        "required": ["id"],
        "properties": {"id": {"type": "string"}, "note": {"type": "string"}},
    }
    report = diff_schemas(v1, v2)
    assert report.breaking_count == 0
    assert report.non_breaking_count == 1


def test_detects_breaking_changes_and_cli_gate(tmp_path: Path, capsys) -> None:
    s1 = tmp_path / "v1.json"
    s2 = tmp_path / "v2.json"
    s1.write_text(
        json.dumps(
            {
                "type": "object",
                "required": ["id"],
                "properties": {
                    "id": {"type": "string"},
                    "status": {"type": "string", "enum": ["open", "closed"]},
                },
            }
        ),
        encoding="utf-8",
    )
    s2.write_text(
        json.dumps(
            {
                "type": "object",
                "required": ["id", "org_id"],
                "properties": {
                    "id": {"type": "integer"},
                    "org_id": {"type": "string"},
                },
            }
        ),
        encoding="utf-8",
    )
    rc = main(["diff", str(s1), str(s2), "--fail-on-breaking", "--json"])
    assert rc == 1
    payload = json.loads(capsys.readouterr().out)
    ids = {c["rule_id"] for c in payload["changes"]}
    assert {"SD001", "SD002", "SD003"}.issubset(ids)
